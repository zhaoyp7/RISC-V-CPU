# 最终实验报告实验计划

本计划对应课程 README 的[设计报告要求](https://github.com/ACMClassCourse-2025/RISC-V-CPU-2026/blob/302f0cf3cccdaa5de084a2120e0d950c663e4cf5/README-ZH.md#5-设计报告要求)。参数敏感度实验回答“参数怎么选”，架构消融回答“各项设计带来了什么收益”。执行顺序为先补 ROB、PRF 和缓存测点，再做架构消融。计划包含 **8 个新参数测点和 3 个新消融候选**。

## 基线与统一测量口径

- 源码以 `main-freq-510-opt-20261105`（`e66c027`）为基准。已测源码为 `0c9c1b6`，合并时核验了 23 项非配置综合输入与基线一致。[验收记录](../docs/perf-log.md#2026-11-05-510mhz候选验收并合入本地main)
- 高性能配置为 **W2／ROB32／PRF64／IQ8／LSQ16／CDB2**，两组 1 KiB I-cache bank，开启 16 KiB 数据行缓存，并采用 3 位局部分支历史。完整配置生成参数见[基线 JSON](../tools/perf_stats/profiles/main-frequency-510-opt-20261105.json)。
- 基线高 W2 的 IPC 几何平均为 **1.105023**，`opt` 频率为 **510.214 MHz**，面积为 **32,602.282 µm²**。高 W1 与实验时的旧默认 W2 的 IPC 分别为 0.836251 和 0.656725。旧默认 W2 同时改变了 ROB、PRF 和缓存配置，只作为整体配置对照。当前 `main` 已将高 W2 设为默认构建配置。
- 固定测试程序、输入、答案、工具版本与外部内存延迟 `LATENCY=10`。每组记录六项 `perf` 的动态指令数、周期数、逐项 IPC、IPC 几何平均和相对基线变化。各组使用独立的文件列表、配置和构建目录。

## 实验一：参数敏感度

固定最终 RTL，每个测点只改表中所列的参数。各行共享同一高 W2 基线，共 **10 个不同配置**，其中 2 个已有数据、8 个待测。

| 参数 | 测点 | 已有数据 | 待补测 | 分析问题 |
| --- | --- | --- | --- | --- |
| 发射宽度 | W1、W2 | W1 0.836251、W2 1.105023，均为高性能配置 | 无 | 哪些程序最受益于双发射？保持 CDB2，以便只比较发射宽度 |
| ROB 深度 | 16、32、64 | ROB32 基线 | ROB16、ROB64 | 固定 PRF64 时，扩大乱序窗口能带来多少收益？ |
| PRF 大小 | 48、56、64、96 | PRF64 基线 | PRF48、PRF56、PRF96 | 固定 ROB32 时，寄存器容量在哪些程序上限制 IPC？ |
| 数据行缓存容量 | 关闭、4 KiB、8 KiB、16 KiB | 16 KiB 基线 | 关闭、4 KiB、8 KiB | 哪个容量区间收益最大？关闭整套行缓存配置后 IPC 有何变化？ |

缓存容量的 4、8、16 KiB 对应 `--line-cache-index-bits 7/8/9`，三点均保持行缓存开启。关闭点仅改 `--line-cache-enable 0`，保留基线的 `--dcache-enable 1`。这个开关还会启用 LSU 的小读缓存作为回退，并切换共享取指补行缓冲和部分访存队列深度。因此，关闭点在报告中标为**缓存配置开关对照**，与开启后的容量曲线分开解释。[顶层配置](../verilog/student_top_ooo.sv#L89) · [LSU 缓存选择](../verilog/lsu.sv#L677)

先跑 ROB16、ROB64，再跑 PRF48／56／96，最后跑缓存组。新测点分别跑整核正确性和六项 `perf`。若某个容量导致超时或功能失败，保存日志并单列原因，IPC 留空。早期版本的[参数扫描](../docs/experiments/ipc-sensitivity.md)用于说明探索过程，最终参数曲线使用本版同源数据。

## 实验二：架构消融

固定高性能配置，每组都以最终版为起点，独立撤掉一项设计。比较最终版与撤除版的 IPC、`opt` 频率、面积和 `IPC × Fmax`。`IPC × Fmax` 用作吞吐估计，报告同时保留频率和 IPC 原值。

| 从最终版撤掉的设计 | 撤除方式 | 数据来源或待做工作 |
| --- | --- | --- |
| CDB 提示专用相位寄存器 | 提示与仲裁恢复共用相位寄存器 | 复用同配置 `de2dd78` → `0c9c1b6` 对照。加入后频率由 499.512 升至 510.214 MHz，面积由 32,850.973 降至 32,602.282 µm²，IPC 不变 |
| PRF 分组读口 | 保留预译码，恢复原来的读口归约逻辑 | 新跑 PRF 读口专项、整核、`perf` 和 `opt` |
| 乘法末级稀疏前缀进位 | 保留 Booth 编码和伪华莱士树，末级进位恢复为普通 `+` | 新跑乘法参考专项、整核、`perf` 和 `opt` |
| 派发直通 ALU | 仅关闭 `DISPATCH_ALU_BYPASS`，保留控制指令旁路 | 新跑后端派发与执行专项、整核、`perf` 和 `opt` |

实施前核对每组 RTL 差异，只保留对应撤除项。历史的[乘法和 PRF 逐项加入实验](../docs/perf-log.md#2026-11-05-乘法prf两版独立-opt-补测已完成)可用来讲设计演进，最终消融表使用相同最终背景下的撤除结果。若某项撤除后 IPC 上升或频率下降，按实测指标解释，避免把各组变化直接相加。三次新增 `opt` 串行执行。

## 运行与归档

在仓库根目录运行 `python3 final-report/run_experiment.py <测点>`。例如 `rob16` 会冻结基线 RTL、生成该组配置并执行测试，`prf-unbanked` 会额外执行模块专项与串行 `opt`。完整的测点名称可用 `--help` 查看。测量结束后运行 `python3 final-report/record_result.py <测点>` 核验归档并更新[结果汇总](results.md)。对照数据可用 `python3 final-report/record_result.py baseline` 重新核验。

为每个测点生成独立 `cpu_config.sv` 和文件列表，再用同一候选的仿真器跑测试和性能。以下命令假设 `CASE_DIR` 是该测点的绝对目录，已准备好其中的 `filelist.f`，并使用课程 AppImage。

```sh
export APPIMAGE_EXTRACT_AND_RUN=1
make build FILELIST="$CASE_DIR/filelist.f" BUILD="$CASE_DIR/build" JOBS=1
make test SIM="$CASE_DIR/build/sim" LATENCY=10 MAX_CYCLES=50000000
make perf SIM="$CASE_DIR/build/sim" LATENCY=10 MAX_CYCLES=50000000

# 仅用于需要综合的消融组。与其他综合共用同一把锁。
flock /tmp/riscv_cpu_synthesis.lock make synth MODE=opt \
  FILELIST="$CASE_DIR/filelist.f" SYNTH_OUT="$CASE_DIR/synth" \
  CLOCK_PERIOD_NS=2.0 ABC_DRIVING_CELL=INVx1_ASAP7_75t_R ABC_LOAD_FF=5.0
```

实验摘要、结果表和最终报告素材统一放在 `final-report/`。生成配置、源码快照、仿真器和原始日志放在 `build/final-report-experiments/`，按 `sensitivity/<测点>` 和 `ablation/<设计项>` 分目录。每组记录以下内容。

- **来源**︰Git 提交、源码差异、生成参数，以及源码、配置与工具的校验信息。
- **仿真**︰正确性通过数，六项动态指令数、周期和 IPC，几何平均及日志位置。
- **综合**︰对架构消融组保存 `report.json`、`report.txt` 和关键路径。记录 `opt` 频率及组合逻辑、时序逻辑、SRAM 和总面积。复用项注明原始报告和同源依据。
- **状态**︰区分待测、已有且已核验、完成、失败；只有正确性通过的测点进入 IPC 汇总。

最终报告用参数趋势图、逐 benchmark 对照表和架构消融汇总表回答两类问题。实验组跑完后，将有完整 IPC、面积和频率数据的代表性消融点同步到[性能记录](../docs/perf-log.md)，参数敏感度的 IPC 数据保留在本目录的报告素材中。
