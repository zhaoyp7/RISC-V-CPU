# RV32IM 双发射乱序处理器

本项目使用 SystemVerilog 实现了一颗 RV32IM 处理器，采用寄存器重命名、乱序执行和按序提交，通过 AXI4-Lite 接入课程评测框架。每拍最多发射和提交两条指令。

## 性能结果

| 指标 | 高性能配置的归档结果 |
| --- | ---: |
| 整核正确性测试 | 19 / 19 通过 |
| 六项课程基准 IPC 几何平均 | **1.105023** |
| `opt` 估计最高频率 | **510.214 MHz** |
| `opt` 总面积（含 SRAM） | **32,602.282 µm²** |

性能仿真使用课程默认的 10 周期外部内存延迟，综合采用 `opt` 模式和 2.0 ns 目标周期。表中数据来自高性能标签 `main-freq-510-opt-20261105` 的验收记录，按课程评分标准对应 **104 分**。 [基线数据](final-report/baseline.json) · [课程评分标准](https://github.com/ACMClassCourse-2025/RISC-V-CPU-2026/blob/302f0cf3cccdaa5de084a2120e0d950c663e4cf5/README-ZH.md#评分标准与时间安排)

`main` 的默认构建已恢复为 `1d65d0a` 验收配置，24 项综合输入与 510 MHz 复测逐项一致。 [主线恢复记录](docs/perf-log.md#主线恢复到-510-mhz-配置)

## 处理器架构

```mermaid
flowchart LR
    F["前端：分支预测、双 bank I-cache、译码"] --> R["寄存器重命名"]
    R --> Q["派发与发射队列"]
    R --> O["ROB 与按序提交"]
    Q --> E["双 ALU 与迭代除法器"]
    Q --> M["LSU 与 LSQ"]
    E --> W["CDB 写回"]
    M --> W
    W --> P["物理寄存器堆"]
    W --> O
    O -->|误预测重定向| F
    O -->|授权 store 写出| M
    F <-->|指令回填| C["内存子系统"]
    M <-->|数据读写| C
    C <--> A["AXI4-Lite"]
```

| 部分 | 默认配置与工作方式 | 源码入口 |
| --- | --- | --- |
| 取指与译码 | BTB 加 3 位局部历史与 2 位饱和计数器。两个 1 KiB 指令缓存 bank 按字地址交错，可并行读取相邻指令。 | [前端](verilog/frontend_ooo.sv) · [BPU](verilog/bpu.sv) · [指令缓存](verilog/icache_pipe.sv) · [译码器](verilog/decoder.sv) |
| 重命名与提交 | 64 个物理寄存器、32 项重排序缓冲区（ROB）。执行结果可乱序写回，ROB 从队首按序提交，并在分支误预测时发起恢复。 | [重命名](verilog/rename.sv) · [ROB](verilog/rob.sv) · [提交](verilog/commit.sv) |
| 调度与执行 | 8 项发射队列、双 ALU、独立迭代除法器，每拍最多广播两路写回结果。乘法器采用 radix-4 Booth 编码、伪华莱士压缩树和分组前缀进位。 | [后端](verilog/backend_ooo.sv) · [发射队列](verilog/issue_queue.sv) · [ALU](verilog/alu.sv) |
| 访存 | 16 项访存队列（LSQ），支持将较早 store 的数据前递给 load。数据行缓存为 16 KiB、直接映射、32 B 行、写穿。 | [LSU](verilog/lsu.sv) · [LSQ](verilog/lsq.sv) · [内存子系统](verilog/mem_subsystem.sv) |

课程顶层模块 `student_top` 定义于 `student_top_ooo.sv`。正式构建按 `verilog/filelist.f` 读取 RTL，默认参数定义在 `cpu_config.sv`。 [顶层](verilog/student_top_ooo.sv) · [构建清单](verilog/filelist.f) · [默认参数](verilog/cpu_config.sv)

## 构建与验证

建议使用 Linux x86-64 或 WSL2。宿主机需要 Python 3.10+、GNU Make、支持 C++17 的 G++ 和 binutils。将课程发布的 `cpu2026-tools-x86_64.AppImage` 放到仓库根目录，并确保当前账号能通过 SSH 拉取课程测试子模块。 [工具链与配置说明](https://github.com/ACMClassCourse-2025/RISC-V-CPU-2026/blob/302f0cf3cccdaa5de084a2120e0d950c663e4cf5/README-ZH.md#快速上手)

```bash
git submodule update --init --recursive
chmod +x cpu2026-tools-x86_64.AppImage
export APPIMAGE_EXTRACT_AND_RUN=1
make test MAX_CYCLES=50000000
make perf MAX_CYCLES=50000000 SIM="$PWD/build/sim"
```

`make test` 构建整核仿真器并检查官方正确性用例的返回值。`make perf` 复用同一次构建生成的 `build/sim`，运行课程性能基准。可通过 `Case=perf_median` 等参数只运行一个用例。

| 命令 | 用途 |
| --- | --- |
| `sh test/run_all.sh` | 运行模块回归，覆盖前端、重命名、后端和访存。 |
| `make synth MODE=opt` | 运行最终综合与静态时序分析，生成 `build/synth/opt/report.json`。 |
| `make code` | 按课程要求生成 `./code`。 |

## 实验与参考

- **源码与接口。** 正式构建从 `verilog/` 的文件清单进入，前后端接口和 SRAM 模型有独立说明。 [RTL 清单](verilog/filelist.f) · [接口说明](docs/interface.md) · [SRAM 说明](docs/sram.md)
- **测试。** `test/` 包含模块回归，`testcases/` 子模块包含课程整核用例和性能基准。 [模块回归入口](test/run_all.sh) · [子模块配置](.gitmodules)
- **正式实验。** `final-report/` 保存报告、参数敏感度和架构消融数据。 [实验报告](final-report/report.md) · [结果汇总](final-report/results.md) · [复现说明](final-report/README.md)
- **开发记录。** `docs/` 保存各轮优化的测量和取舍，`review/` 保存后端阅读资料。 [性能日志](docs/perf-log.md) · [实验记录](docs/experiments) · [后端阅读计划](review/backend_7day_plan.md)
- 课程文档提供评测接口、工具使用方法和评分规则。 [中文](https://github.com/ACMClassCourse-2025/RISC-V-CPU-2026/blob/302f0cf3cccdaa5de084a2120e0d950c663e4cf5/README-ZH.md) · [English](https://github.com/ACMClassCourse-2025/RISC-V-CPU-2026/blob/302f0cf3cccdaa5de084a2120e0d950c663e4cf5/README-EN.md)
