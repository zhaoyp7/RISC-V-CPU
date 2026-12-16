// -----------------------------------------------------------------------------
// bpu.sv — 双读口分支预测单元（BTB + 局部历史 + 2-bit BHT）
//
// 结构：
//   - BTB：直接映射，表项 {valid, tag, target, is_uncond}，
//     项数为 2^BTB_INDEX_BITS，索引取 PC[BTB_INDEX_BITS+1:2]（字地址）。
//   - 局部历史：每个 BTB 索引保存 LH_BITS 位方向，最新结果在最低位。
//   - BHT：按 {BTB 索引, 局部历史} 选择两位饱和计数器。整核使用 32 项 BTB
//     和 3 位历史，对应 32 × 8 = 256 个计数器。
//
// 预测（组合）：
//   - fetch_pc 和 fetch_pc2 共享预测表，各自比较 BTB 的 valid 和 tag。
//   - BTB 未命中时，方向和目标均输出 0。
//   - 命中无条件跳转（JAL/JALR）时直接预测跳转。
//   - 命中条件分支时，BHT 最高位决定方向。目标始终取命中的 BTB 表项。
//
// 更新（来自前端寄存一拍的 br_update）：
//   - 无条件跳转分配或覆盖 BTB，历史清零，整组 BHT 置为 2'b11。
//   - 条件分支跳转时写入 BTB 目标。命中则对旧历史对应的计数器饱和加一，
//     再移入 1。新分配或覆盖时整组 BHT 置为 2'b10，历史置 1。
//   - 条件分支不跳转且 BTB 命中时，清无条件标记，对旧历史对应的计数器
//     饱和减一，再移入 0。未命中时保持原状态。
//   - 复位只清 BTB 有效位，历史和计数器在分配时初始化。
//
// 同拍读写冲突：BTB 按相同索引旁路，BHT 按完整索引旁路。两者均使用
// 时钟沿前的状态计算，移位后的局部历史在下一拍参与索引。
//
// 说明：ROB 根据匹配到的控制指令补出无条件跳转标记，前端将该标记与
// br_update 的其他字段一起寄存，送到 upd_* 端口。
// -----------------------------------------------------------------------------

module bpu #(
  parameter integer LH_BITS = 3,
  parameter integer BTB_INDEX_BITS = `CPU_BTB_INDEX_BITS
) (
  input  logic        clk,
  input  logic        reset,

  // 预测口（组合）
  input  logic [31:0] fetch_pc,
  output logic        predict_taken,
  output logic [31:0] predict_target,

  // 第二个取指口（双宽取指），共享同一组 BTB/BHT
  input  logic [31:0] fetch_pc2,
  output logic        predict_taken2,
  output logic [31:0] predict_target2,

  // 更新口（来自 br_update；is_uncond 由前端从 uop 译码信息补充）
  input  logic        upd_valid,
  input  logic [31:0] upd_pc,
  input  logic        upd_taken,
  input  logic [31:0] upd_target,
  input  logic        upd_is_uncond
);

  localparam integer BTB_DEPTH    = 1 << BTB_INDEX_BITS;
  localparam integer LOCAL_PHT_BITS=BTB_INDEX_BITS+LH_BITS;
  localparam integer BHT_DEPTH=1<<LOCAL_PHT_BITS;
  logic [LH_BITS-1:0] local_history[0:BTB_DEPTH-1];
  localparam integer BTB_TAG_BITS = 32 - BTB_INDEX_BITS - 2;

  // BTB 表项
  logic [BTB_DEPTH-1:0]       btb_valid;
  logic [BTB_TAG_BITS-1:0]    btb_tag     [0:BTB_DEPTH-1];
  logic [31:0]                btb_target  [0:BTB_DEPTH-1];
  logic                       btb_uncond  [0:BTB_DEPTH-1];

  // 2-bit 方向计数器
  logic [1:0]                 bht [0:BHT_DEPTH-1];

  // ---- 索引与 tag ----------------------------------------------------------
  logic [BTB_INDEX_BITS-1:0]  fetch_btb_index;
  logic [BTB_TAG_BITS-1:0]    fetch_tag;
  logic [LOCAL_PHT_BITS-1:0]  fetch_bht_index;

  logic [BTB_INDEX_BITS-1:0]  fetch2_btb_index;
  logic [BTB_TAG_BITS-1:0]    fetch2_tag;
  logic [LOCAL_PHT_BITS-1:0]  fetch2_bht_index;

  logic [BTB_INDEX_BITS-1:0]  upd_btb_index;
  logic [BTB_TAG_BITS-1:0]    upd_tag;
  logic [LOCAL_PHT_BITS-1:0]  upd_bht_index;

  assign fetch_btb_index = fetch_pc[BTB_INDEX_BITS+1:2];
  assign fetch_tag       = fetch_pc[31:BTB_INDEX_BITS+2];
  assign fetch_bht_index = {fetch_btb_index,local_history[fetch_btb_index]};

  assign fetch2_btb_index = fetch_pc2[BTB_INDEX_BITS+1:2];
  assign fetch2_tag       = fetch_pc2[31:BTB_INDEX_BITS+2];
  assign fetch2_bht_index = {fetch2_btb_index,local_history[fetch2_btb_index]};

  assign upd_btb_index   = upd_pc[BTB_INDEX_BITS+1:2];
  assign upd_tag         = upd_pc[31:BTB_INDEX_BITS+2];
  assign upd_bht_index   = {upd_btb_index,local_history[upd_btb_index]};

  wire [1:0] row_counter [0:BTB_DEPTH-1];
  for (genvar row = 0; row < BTB_DEPTH; row = row + 1) begin : gen_local_row
    assign row_counter[row] = bht[{BTB_INDEX_BITS'(row), local_history[row]}];
  end
  logic upd_btb_hit;
  assign upd_btb_hit = btb_valid[upd_btb_index] &&
                       (btb_tag[upd_btb_index] == upd_tag);

  // ---- BHT 次态（组合） ----------------------------------------------------
  logic [1:0] bht_cur;
  logic [1:0] bht_next;

  always_comb begin
    bht_cur  = row_counter[upd_btb_index];
    bht_next = bht_cur;
    if (upd_valid) begin
      if (upd_is_uncond) begin
        bht_next = 2'b11;
      end else if (upd_taken) begin
        if (bht_cur != 2'b11) bht_next = bht_cur + 2'b01;
      end else begin
        if (bht_cur != 2'b00) bht_next = bht_cur - 2'b01;
      end
    end
  end

  // ---- 预测（组合，含同拍更新旁路） ---------------------------------------
  logic        btb_valid_sel;
  logic [BTB_TAG_BITS-1:0] btb_tag_sel;
  logic [31:0] btb_target_sel;
  logic        btb_uncond_sel;
  logic [1:0]  bht_sel;
  logic        btb_hit;

  always_comb begin
    btb_valid_sel  = btb_valid[fetch_btb_index];
    btb_tag_sel    = btb_tag[fetch_btb_index];
    btb_target_sel = btb_target[fetch_btb_index];
    btb_uncond_sel = btb_uncond[fetch_btb_index];
    bht_sel        = row_counter[fetch_btb_index];

    // BTB 旁路，要求 BTB 索引相同
    if (upd_valid && (upd_btb_index == fetch_btb_index)) begin
      if (upd_is_uncond) begin
        // 无条件跳转：本拍分配/覆盖新项
        btb_valid_sel  = 1'b1;
        btb_tag_sel    = upd_tag;
        btb_target_sel = upd_target;
        btb_uncond_sel = 1'b1;
      end else if (upd_taken) begin
        // 条件分支跳转：本拍分配/覆盖新项
        btb_valid_sel  = 1'b1;
        btb_tag_sel    = upd_tag;
        btb_target_sel = upd_target;
        btb_uncond_sel = 1'b0;
      end else if (btb_tag_sel == upd_tag) begin
        // 条件分支不跳转且已有同 tag 项：只清无条件标志
        btb_uncond_sel = 1'b0;
      end
    end

    // BHT 旁路，要求完整 BHT 索引相同
    if (upd_valid && (upd_bht_index == fetch_bht_index)) begin
      if (upd_is_uncond) begin
        bht_sel = 2'b11;
      end else if (upd_taken) begin
        bht_sel = upd_btb_hit ? bht_next : 2'b10;
      end else if (upd_btb_hit) begin
        bht_sel = bht_next;
      end
    end

    btb_hit = btb_valid_sel && (btb_tag_sel == fetch_tag);
  end

  assign predict_taken  = btb_hit && (btb_uncond_sel || bht_sel[1]);
  assign predict_target = btb_hit ? btb_target_sel : 32'b0;

  // ---- 第二个取指口的预测（相同表，独立读口） -----------------------------
  logic        btb2_valid_sel;
  logic [BTB_TAG_BITS-1:0] btb2_tag_sel;
  logic [31:0] btb2_target_sel;
  logic        btb2_uncond_sel;
  logic [1:0]  bht2_sel;
  logic        btb2_hit;

  always_comb begin
    btb2_valid_sel  = btb_valid[fetch2_btb_index];
    btb2_tag_sel    = btb_tag[fetch2_btb_index];
    btb2_target_sel = btb_target[fetch2_btb_index];
    btb2_uncond_sel = btb_uncond[fetch2_btb_index];
    bht2_sel        = row_counter[fetch2_btb_index];

    if (upd_valid && (upd_btb_index == fetch2_btb_index)) begin
      if (upd_is_uncond) begin
        btb2_valid_sel  = 1'b1;
        btb2_tag_sel    = upd_tag;
        btb2_target_sel = upd_target;
        btb2_uncond_sel = 1'b1;
      end else if (upd_taken) begin
        btb2_valid_sel  = 1'b1;
        btb2_tag_sel    = upd_tag;
        btb2_target_sel = upd_target;
        btb2_uncond_sel = 1'b0;
      end else if (btb2_tag_sel == upd_tag) begin
        btb2_uncond_sel = 1'b0;
      end
    end

    if (upd_valid && (upd_bht_index == fetch2_bht_index)) begin
      if (upd_is_uncond) begin
        bht2_sel = 2'b11;
      end else if (upd_taken) begin
        bht2_sel = upd_btb_hit ? bht_next : 2'b10;
      end else if (upd_btb_hit) begin
        bht2_sel = bht_next;
      end
    end

    btb2_hit = btb2_valid_sel && (btb2_tag_sel == fetch2_tag);
  end

  assign predict_taken2  = btb2_hit && (btb2_uncond_sel || bht2_sel[1]);
  assign predict_target2 = btb2_hit ? btb2_target_sel : 32'b0;

  // ---- 更新 ----------------------------------------------------------------
  // 说明：BTB 的 tag/target/uncond 与 BHT 数据阵列不做复位，只复位 valid。
  // valid=0 时这些内容不会被预测使用；首次分配表项时会把 BHT 显式初始化为
  // 强/弱跳转，因此不会把未初始化数据带到有效表项上。
  always_ff @(posedge clk) begin
    if (reset) begin
      btb_valid <= '0;
    end else if (upd_valid) begin
      if (upd_is_uncond) begin
        // 无条件跳转：分配表项，方向恒为强跳转
        btb_valid[upd_btb_index]  <= 1'b1;
        btb_tag[upd_btb_index]    <= upd_tag;
        btb_target[upd_btb_index] <= upd_target;
        btb_uncond[upd_btb_index] <= 1'b1;
        local_history[upd_btb_index] <= '0;
        for(integer k=0;k<(1<<LH_BITS);k=k+1)bht[(int'(upd_btb_index)<<LH_BITS)+k]<=2'b11;
      end else if (upd_taken) begin
        // 条件分支跳转：分配表项；已有同 tag 项时饱和加一，否则初始化为
        // 弱跳转（第一次观察到 taken 后下次预测 taken）。
        btb_valid[upd_btb_index]  <= 1'b1;
        btb_tag[upd_btb_index]    <= upd_tag;
        btb_target[upd_btb_index] <= upd_target;
        btb_uncond[upd_btb_index] <= 1'b0;
        if(upd_btb_hit)begin
          bht[upd_bht_index]<=bht_next;
          local_history[upd_btb_index]<=(local_history[upd_btb_index]<<1)|LH_BITS'(1);
        end else begin
          local_history[upd_btb_index]<=LH_BITS'(1);
          for(integer k=0;k<(1<<LH_BITS);k=k+1)bht[(int'(upd_btb_index)<<LH_BITS)+k]<=2'b10;
        end
      end else if (upd_btb_hit) begin
        // 条件分支不跳转：仅更新已有同 tag 项的计数器，不分配新项
        btb_uncond[upd_btb_index] <= 1'b0;
        bht[upd_bht_index]        <= bht_next;
        local_history[upd_btb_index]<=local_history[upd_btb_index]<<1;
      end
    end
  end

endmodule
