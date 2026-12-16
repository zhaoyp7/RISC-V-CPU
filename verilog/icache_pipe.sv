// -----------------------------------------------------------------------------
// icache_pipe.sv — 流水指令 Cache（单 bank，直接映射，行宽 4 B）
//
// 结构：
//   - 每个 bank 有 2^INDEX_BITS 行，tag 和指令字分别存于同步 SRAM，valid 位复位清零。
//   - BANKED_WORD 开启时，前端按 PC[2] 选 bank，索引从 PC[3] 开始。单 bank 从 PC[2] 开始。
//   - 两级查表流水 s1 s2
//
// 查表与响应：
//   - fetch_valid 和 fetch_ready 同时有效时接收 PC。s1 保存 PC、索引与 tag，
//     s2 锁存查表结果，比较 tag 和 valid 后给出指令与对应 PC。
//   - S1_HIT_BYPASS 开启且没有更老的请求等待时，s1 命中可直接返回，未接收则转入 s2。
//   - fetch_resp_valid 和 fetch_resp_ready 同时有效时消费指令响应。
//
// 缺失与冲刷：
//   - s2 缺失进入 ST_REFILL，已接收的年轻 PC 暂存于 pending。回填写入 SRAM，
//     同时将 PC 和指令放入单项缓冲。缓冲被接收时重放 pending。
//   - flush 清除流水和待处理项。若旧回填还在路上，ST_DRAIN 等它返回并丢弃。
//     前端关闭 MASK_RESPONSE_ON_FLUSH，由重定向逻辑阻止旧路径指令进入 ROB。
// -----------------------------------------------------------------------------

module icache_pipe #(
  parameter integer INDEX_BITS = `CPU_ICACHE_INDEX_BITS,
  // The integrated frontend can preview an old response during flush;
  // its state is flushed and ROB admission rejects that speculative decode.
  parameter integer MASK_RESPONSE_ON_FLUSH = 1,
  parameter integer BANKED_WORD = 0,
  parameter integer S1_HIT_BYPASS = 0
) (
  input  logic        clk,
  input  logic        reset,
  input  logic        flush,          // 重定向/冲刷，单拍有效，最高优先级

  // 前端取指请求
  input  logic        fetch_valid,
  input  logic [31:0] fetch_pc,
  output logic        fetch_ready,

  // 前端取指响应
  output logic        fetch_resp_valid,
  output logic [31:0] fetch_resp_pc,
  output logic [31:0] fetch_inst,
  input  logic        fetch_resp_ready,

  // 回填请求（占用 mem_subsystem 的 if_refill 客户口）
  output logic        refill_valid,
  output logic [31:0] refill_addr,
  input  logic        refill_resp_valid,
  input  logic [31:0] refill_rdata
);

  localparam integer DEPTH    = 1 << INDEX_BITS;
  localparam integer INDEX_LOW = BANKED_WORD ? 3 : 2;          // 索引低位起点
  localparam integer TAG_BITS = 32 - INDEX_BITS - INDEX_LOW;   // tag 位宽

  typedef enum logic [1:0] {
    ST_NORMAL,    // 正常查表
    ST_REFILL,    // 等待回填
    ST_DRAIN      // flush 后等待旧回填响应，收到后丢弃
  } state_t;

  state_t state;

  // s1：发起 SRAM 读
  logic                  s1_valid;
  logic [31:0]           s1_pc;
  logic [INDEX_BITS-1:0] s1_index;
  logic [TAG_BITS-1:0]   s1_tag;

  // s2：保存 s1 的元数据与 SRAM 读结果
  logic                  s2_valid;
  logic [31:0]           s2_pc;
  logic [TAG_BITS-1:0]   s2_tag;
  logic [TAG_BITS-1:0]   s2_tag_ram;
  logic [31:0]           s2_data;
  logic                  s2_line_valid;

  // 回填响应输出缓冲
  logic                  buf_valid;
  logic [31:0]           buf_pc;
  logic [31:0]           buf_inst;

  // 缺失时暂存 s1 中唯一的年轻 PC，回填后重试
  logic                  pending_valid;
  logic [31:0]           pending_pc;

  // 正在处理的回填
  logic [31:0]           refill_pc;
  logic [INDEX_BITS-1:0] refill_index;
  logic [TAG_BITS-1:0]   refill_tag;

  // SRAM 端口
  logic                  data_en, data_we;
  logic [INDEX_BITS-1:0] data_addr;
  logic [31:0]           data_wdata;
  logic [31:0]           data_rdata;

  logic                  tag_en, tag_we;
  logic [INDEX_BITS-1:0] tag_addr;
  logic [TAG_BITS-1:0]   tag_wdata;
  logic [TAG_BITS-1:0]   tag_rdata;

  logic [DEPTH-1:0]      valid;

  sram_fakeram #(
    .DEPTH (DEPTH),
    .WIDTH (32)
  ) data_ram (
    .clk   (clk),
    .en    (data_en),
    .we    (data_we),
    .wmask (1'b1),
    .addr  (data_addr),
    .wdata (data_wdata),
    .rdata (data_rdata)
  );

  sram_fakeram #(
    .DEPTH (DEPTH),
    .WIDTH (TAG_BITS)
  ) tag_ram (
    .clk   (clk),
    .en    (tag_en),
    .we    (tag_we),
    .wmask (1'b1),
    .addr  (tag_addr),
    .wdata (tag_wdata),
    .rdata (tag_rdata)
  );

  // ---- 索引与命中 ----------------------------------------------------------
  logic [INDEX_BITS-1:0] fetch_index;
  logic [TAG_BITS-1:0]   fetch_tag;

  assign fetch_index = fetch_pc[INDEX_BITS+INDEX_LOW-1:INDEX_LOW];
  assign fetch_tag   = fetch_pc[31:INDEX_BITS+INDEX_LOW];

  logic s2_hit;
  assign s2_hit = s2_valid && s2_line_valid && (s2_tag_ram == s2_tag);

  // ---- 握手与流水控制 ------------------------------------------------------
  logic accept_fetch;                  // 这拍是否接下前端的新取指请求
  logic s2_accept;                     // s1 能否把结果送进 s2
  logic s2_consume;                    // 前端这拍是否接走 s2 的指令
  logic load_pending;                  // 这拍是否重新查 pending 里的地址
  logic read_en;                       // 这拍是否读取 SRAM
  logic lookup_room;                   // 查表流水是否有空间接新地址
  logic [INDEX_BITS-1:0] read_index;   // 这拍从 SRAM 读哪一行

  assign s2_accept  = (state == ST_NORMAL) &&
                      (!s2_valid || (s2_hit && fetch_resp_ready));
  assign s2_consume = s2_valid && s2_hit && fetch_resp_ready;
  assign load_pending = (state == ST_NORMAL) && buf_valid && fetch_resp_ready &&
                        pending_valid;
  assign lookup_room = (state == ST_NORMAL) && !buf_valid &&
                       !pending_valid && s2_accept;
  assign fetch_ready = lookup_room && !flush; // 缓存能否接收前端送来的地址
  assign accept_fetch = (state == ST_NORMAL) && !flush && fetch_valid && fetch_ready;
  assign read_en    = (state == ST_NORMAL) && !flush &&
                      (lookup_room || load_pending ||
                       (s1_valid && !s2_accept));
  assign read_index = lookup_room ? fetch_index :
                      (load_pending ? pending_pc[INDEX_BITS+INDEX_LOW-1:INDEX_LOW] : s1_index);

  // ---- SRAM 读写 ------------------------------------------------------------
  always_comb begin
    data_en    = 1'b0;
    data_we    = 1'b0;
    // REFILL 只有写访问，提前选好地址；flush/响应仍控制真正的写使能。
    data_addr  = (state == ST_REFILL) ? refill_index : read_index;
    data_wdata = 32'b0;
    tag_en     = 1'b0;
    tag_we     = 1'b0;
    tag_addr   = data_addr;
    tag_wdata  = refill_tag;

    if (read_en) begin
      data_en = 1'b1;
      tag_en  = 1'b1;
    end

    if (!flush && (state == ST_REFILL) && refill_resp_valid) begin
      data_en    = 1'b1;
      data_we    = 1'b1;
      data_wdata = refill_rdata;
      tag_en     = 1'b1;
      tag_we     = 1'b1;
      tag_wdata  = refill_tag;
    end
  end

  wire s1_early_valid = S1_HIT_BYPASS && state==ST_NORMAL && !buf_valid && !s2_valid &&
    !pending_valid && s1_valid && valid[s1_index] && tag_rdata==s1_tag;
  wire s1_early_consume = s1_early_valid && fetch_resp_ready;

  // ---- 输出 ----------------------------------------------------------------
  assign fetch_resp_valid = (!MASK_RESPONSE_ON_FLUSH || !flush) &&
                            (buf_valid || ((state == ST_NORMAL) && s2_valid && s2_hit) || s1_early_valid);
  assign fetch_resp_pc    = buf_valid ? buf_pc : ((S1_HIT_BYPASS && !s2_valid) ? s1_pc : s2_pc);
  assign fetch_inst       = buf_valid ? buf_inst : ((S1_HIT_BYPASS && !s2_valid) ? data_rdata : s2_data);

  assign refill_valid = (state == ST_REFILL) || (state == ST_DRAIN);
  assign refill_addr  = BANKED_WORD ? {refill_pc[31:2],2'b00} : {refill_tag, refill_index, 2'b00};

  // ---- 时序 ----------------------------------------------------------------
  always_ff @(posedge clk) begin
    if (reset) begin
      state         <= ST_NORMAL;
      s1_valid      <= 1'b0;
      s2_valid      <= 1'b0;
      buf_valid     <= 1'b0;
      pending_valid <= 1'b0;
      valid         <= '0;
      s1_pc         <= 32'b0;
      s1_index      <= '0;
      s1_tag        <= '0;
      s2_pc         <= 32'b0;
      s2_tag        <= '0;
      s2_tag_ram    <= '0;
      s2_data       <= 32'b0;
      s2_line_valid <= 1'b0;
      buf_pc        <= 32'b0;
      buf_inst      <= 32'b0;
      pending_pc    <= 32'b0;
      refill_pc     <= 32'b0;
      refill_index  <= '0;
      refill_tag    <= '0;
    end else if (flush) begin
      s1_valid      <= 1'b0;
      s2_valid      <= 1'b0;
      buf_valid     <= 1'b0;
      pending_valid <= 1'b0;

      // 正在等回填时不能直接丢请求：进入 DRAIN 等旧响应返回后丢弃。
      if (state == ST_REFILL) begin
        state <= refill_resp_valid ? ST_NORMAL : ST_DRAIN;
      end else if (state == ST_DRAIN) begin
        state <= refill_resp_valid ? ST_NORMAL : ST_DRAIN;
      end
    end else begin
      unique case (state)
        ST_NORMAL: begin
          // ---- s2 更新：miss 优先，其次接收 s1，最后消费 ----
          if (s2_valid && !s2_hit) begin
            // 缺失：记录回填信息，清空 s2；s1 中唯一的年轻 PC 存入 pending。
            state         <= ST_REFILL;
            refill_pc     <= s2_pc;
            refill_index  <= s2_pc[INDEX_BITS+INDEX_LOW-1:INDEX_LOW];
            refill_tag    <= s2_pc[31:INDEX_BITS+INDEX_LOW];
            s2_valid      <= 1'b0;
            pending_valid <= s1_valid;
            if (s1_valid) pending_pc <= s1_pc;
            s1_valid      <= 1'b0;
          end else if (s2_accept && s1_valid) begin
            // s1 -> s2；同时把 s1 的 SRAM 读结果打一拍
            s2_valid      <= !s1_early_consume;
            s2_pc         <= s1_pc;
            s2_tag        <= s1_tag;
            s2_tag_ram    <= tag_rdata;
            s2_data       <= data_rdata;
            s2_line_valid <= valid[s1_index];
            if (!accept_fetch) s1_valid <= 1'b0;
          end else if (s2_consume) begin
            s2_valid <= 1'b0;
          end

          // ---- s1 更新：新请求优先，其次 pending ----
          if (accept_fetch) begin
            s1_valid <= 1'b1;
            s1_pc    <= fetch_pc;
            s1_index <= fetch_index;
            s1_tag   <= fetch_tag;
          end else if (load_pending) begin
            s1_valid      <= 1'b1;
            s1_pc         <= pending_pc;
            s1_index      <= pending_pc[INDEX_BITS+INDEX_LOW-1:INDEX_LOW];
            s1_tag        <= pending_pc[31:INDEX_BITS+INDEX_LOW];
            pending_valid <= 1'b0;
          end

          // ---- 回填缓冲消费 ----
          if (buf_valid && fetch_resp_ready) begin
            buf_valid <= 1'b0;
          end
        end

        ST_REFILL: begin
          if (refill_resp_valid) begin
            valid[refill_index] <= 1'b1;
            buf_valid           <= 1'b1;
            buf_pc              <= refill_pc;
            buf_inst            <= refill_rdata;
            state               <= ST_NORMAL;
          end
        end

        ST_DRAIN: begin
          if (refill_resp_valid) begin
            state <= ST_NORMAL;
          end
        end

        default: state <= ST_NORMAL;
      endcase
    end
  end

endmodule
