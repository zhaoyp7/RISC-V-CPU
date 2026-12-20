# 性能记录

> 本轮最新评分目标：IPC **>1.0985**、面积 **<36,000µm²**、频率至少300MHz；满足后优先提高频率（400MHz加2分、500MHz加4分）。当前最终综合口径为同源opt，diagnose保留作趋势对照。

> **2026-11-05 起的持续工作规则：** 每轮优化通过必要功能测试后运行一次 **opt**，以同配置opt频率、面积配合同源IPC判断是否保留，无需逐轮另行询问opt授权。diagnose仅在定位瓶颈时按需使用。所有综合严格串行；每轮综合结束后列出当前候选／保留基线／main的同配置同模式对照，并更新本文件的完整核心及频率表。此规则覆盖此前“opt需单独授权”和“仅diagnose筛选”的后续工作约定；下文历史窗口记录保持原样。

> **调度更新：** 改动模块专项、六项perf及三套配置各至少13项基础整核用例通过并核验同源后，可让一次串行opt与剩余长回归并行。最终采纳PPA仍须三套整核各19/19及完整同源核验全部通过；回归失败即取消该候选综合。此安排不增加综合并发数。

## 主线恢复到 510 MHz 配置

主线恢复 `1d65d0a` 的正式构建 RTL 和配套测试。按 510 MHz 复测报告核对，**24 项综合输入逐字节一致**，正式文件清单的加载顺序也一致。默认构建沿用 IPC **1.105023**、`opt` **510.214 MHz**、面积 **32,602.282 µm²**。此次整核正确性回归按要求中止，沿用已验证的同源 19/19 记录。 [性能基线](../final-report/baseline.json) · [高性能配置](../tools/perf_stats/profiles/main-frequency-510-opt-20261105.json)

## 2026-12-20 回退前主线重测与 510 MHz 基线复现

使用课程 AppImage 的 `opt` 流程，目标周期 2.0 ns。三次综合的工具版本、库和 ABC 约束一致。配置为 W2／ROB32／PRF64／IQ8／LSQ16／CDB2，启用 16 KiB 数据行缓存。

| 提交 | 测量版本 | IPC 几何平均 | opt MHz | 总面积（µm²） |
| --- | --- | ---: | ---: | ---: |
| `1d65d0a` | 510 MHz 默认配置复测 | 1.105023 | **510.214** | **32,602.282** |
| `8063f0f` | 移除旧 BPU 和局部预测器外层包装 | — | 500.733 | 32,774.807 |
| `9a85b39` | 整理 RTL 后的主线重测 | **1.105023** | **490.187** | **32,949.694** |

`1d65d0a` 的 24 项综合输入与历史 510 MHz 实测版完全一致，表中 IPC 沿用同源数据。`9a85b39` 重新构建并跑完六项性能基准，每项周期数与历史基线相同。本轮测了性能与综合，整核正确性用例未重跑。 [历史实测数据](../final-report/baseline.json) · [高性能配置](../tools/perf_stats/profiles/main-frequency-510-opt-20261105.json)

在相同目录复测时，只加入 `8063f0f`，估计频率下降 9.481 MHz。这一步保留了局部预测器内部 RTL，却改变了展平后的整核门级映射。510.214 MHz 基线和 490.187 MHz 主线的最慢路径均从 LSU 寄存器到 LSQ 查询快照寄存器，数据到达时间从 1.900 ns 变为 1.980 ns。其余逐项 `opt` 对照尚未完成，无法把剩余降幅分配给 BPU 查表、I-cache 接口和 ROB 重定向改动。

## 2026-12-14 将 510 MHz 高性能配置设为 main 默认值

默认构建使用 W2／ROB32／PRF64／IQ8／LSQ16／CDB2 和 16 KiB 数据行缓存。配置生成器与 `verilog/cpu_config.sv` 的默认值一致。`1d65d0a` 的 24 项综合输入逐项匹配这份归档，沿用 `opt` 实测频率 **510.214 MHz**、面积 **32,602.282 µm²**。使用默认文件列表构建并重测的六项性能程序与原高 W2 基线逐项同周期，IPC 几何平均为 **1.105023**。本次整核正确性重测按要求停止，沿用已验证高 W2 的 19/19 归档结果。[高性能配置与综合校验值](../tools/perf_stats/profiles/main-frequency-510-opt-20261105.json) · [原始测量数据](../final-report/baseline.json)

<!-- MAIN_510_ACCEPTANCE_20261105_BEGIN -->
## 2026-11-05 510MHz候选验收并合入本地main

本地main硬件检查点`e66c027`，标签`main-freq-510-opt-20261105`；由`feat/freq-query-four-20261105`／`107bee6`合入。最终生产RTL与已测源码`0c9c1b6`的23项非配置输入逐字节一致；复用其三套整核与opt结果。本次没有重新综合。

| 同配置高性能 opt | IPC | 频率 MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 当前main／`main-freq-510-opt-20261105` | 1.105023 | **510.214** | **32,602.282** |
| 合并前main `9bf7020` | 1.105023 | 493.494 | 32,862.550 |

相对合并前main：频率／吞吐**+3.388%**，面积**-0.792%**，IPC不变。高配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认ROB16/PRF48及缓存关闭配置保持，上述PPA仅属于该高性能配置。

合并前新跑`APPIMAGE_EXTRACT_AND_RUN=1 CPU_UNIT_JOBS=1 sh test/run_all.sh`，46个模块／参数测试组完整执行，输出`run_all: ALL PASS`，耗时23.14分钟。168项源码／测试／框架输入前后SHA保持；复用已核验高W2／高W1／默认W2各19/19及各六perf，IPC分别为1.105023／0.836251／0.656725。24综合输入、9库及同工具／约束、SRAM形状核验沿用原报告；合并后再次核对23项Git硬件输入与默认配置。

相对合并前main的RTL改动为：乘法器末级稀疏前缀进位、PRF预译码读口分组、CDB提示专用相位寄存器。LSQ比较试验未进入生产RTL；保留可选比较器的测试入口兼容支持。原性能标签均保持；受保护阅读指南保持未提交；仅合入本地main，尚未推送。

[本轮单测日志](../build/main_510_acceptance_20261105/run-all.log)、[合并同源核验](../build/main_510_acceptance_20261105/merge-verification.json)、[main配置与性能元数据](../tools/perf_stats/profiles/main-frequency-510-opt-20261105.json)。

本节记录 2026-11-05 合入时的 main 基线。各历史区块中的 main 指测量当时的版本。
<!-- MAIN_510_ACCEPTANCE_20261105_END -->

<!-- FREQ_QUERY_FOUR_20261105_BEGIN -->
## 2026-11-05 新四轮查询路径提频（opt严格超过500MHz，停止优化）

用户从2026-11-05T15:42:34.218652+08:00起授权四轮；从499.512MHz候选de2dd78出发，以opt严格超过500MHz为提前停止条件。本批没有两小时时限。每轮必要功能验证后运行opt，全部综合串行；高配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史，默认配置保持。

| 同配置 opt | IPC | 频率 MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 第1轮：LSU地址随最老选择树传递 | 1.105023 | 498.297 | 32,671.814 |
| 第2轮：LSQ按查询槽位读取缓存年龄关系 | 1.105023 | 484.619 | 32,850.346 |
| 第3轮：缓存年龄查询配合CDB提示专用相位寄存器 | 1.105023 | 487.387 | 32,839.134 |
| 第4轮：最优基线单独加入CDB提示相位复制 | 1.105023 | 510.214 | 32,602.282 |
| 起点基线 | 1.105023 | 499.512 | 32,850.973 |
| 当前保留最优 | 1.105023 | 510.214 | 32,602.282 |
| 合并前main `9bf7020` | 1.105023 | 493.494 | 32,862.550 |

第1轮LSU地址随最老选择树传递，源码`f13ee70`，结果标签`freq-query-four-r1-opt-20261105`。相对当轮保留基线，频率／吞吐-0.243%，面积-0.545%，IPC+0.000%；opt耗时14.37分钟。新跑高W2／高W1／默认W2各19/19、各六perf同周期；LSU四档、LSQ七组及后端W1/W2共23,397项通过。未改ALU／PRF复用SHA匹配专项；没有本轮全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、同工具／约束与SRAM形状均核验。
[opt核验](../build/three_hour_20261027/freq_lp_address_tree_r1_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_lp_address_tree_r1_20261105/functional-verification.json)、[关键路径](../build/three_hour_20261027/freq_lp_address_tree_r1_20261105/synth/opt/all-path-origins.json)。

第2轮LSQ按查询槽位读取缓存年龄关系，源码`ee1fdba`，结果标签`freq-query-four-r2-opt-20261105`。相对当轮保留基线，频率／吞吐-2.982%，面积-0.002%，IPC+0.000%；opt耗时13.20分钟。新跑高W2／高W1／默认W2各19/19、各六perf同周期；LSU四档、LSQ七组及后端W1/W2共23,397项通过。未改ALU／PRF复用SHA匹配专项；没有本轮全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、同工具／约束与SRAM形状均核验。
[opt核验](../build/three_hour_20261027/freq_query_owner_age_r2_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_query_owner_age_r2_20261105/functional-verification.json)、[关键路径](../build/three_hour_20261027/freq_query_owner_age_r2_20261105/synth/opt/all-path-origins.json)。

本轮另有年龄查询独立参考四组，共1,241,971项，零失败；覆盖双路分配、完整32位边界／回绕、相等序号、未知地址、部分写、快照停顿／flush及squash后槽位复用。三个新增／适配测试输入亦与Git源码核验。

第3轮缓存年龄查询配合CDB提示专用相位寄存器，源码`74abb00`，结果标签`freq-query-four-r3-opt-20261105`。相对当轮保留基线，频率／吞吐-2.427%，面积-0.036%，IPC+0.000%；opt耗时16.83分钟。新跑高W2／高W1／默认W2各19/19、各六perf同周期；LSU四档、LSQ七组复用已核验同源结果；后端W1/W2共23,397项新跑通过。CDB十三组专项新跑通过。未改ALU／PRF复用SHA匹配专项；没有本轮全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、同工具／约束与SRAM形状均核验。
[opt核验](../build/three_hour_20261027/freq_query_age_hint_phase_r3_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_query_age_hint_phase_r3_20261105/functional-verification.json)、[关键路径](../build/three_hour_20261027/freq_query_age_hint_phase_r3_20261105/synth/opt/all-path-origins.json)。

本轮另有年龄查询独立参考四组（复用已核验同源结果），共1,241,971项，零失败；覆盖双路分配、完整32位边界／回绕、相等序号、未知地址、部分写、快照停顿／flush及squash后槽位复用。三个新增／适配测试输入亦与Git源码核验。

第4轮最优基线单独加入CDB提示相位复制，源码`0c9c1b6`，结果标签`freq-query-four-r4-opt-20261105`。相对当轮保留基线，频率／吞吐+2.143%，面积-0.757%，IPC+0.000%；opt耗时17.32分钟。新跑高W2／高W1／默认W2各19/19、各六perf同周期；LSQ七组复用已核验同源结果；LSU四档及后端W1/W2共23,397项新跑通过。CDB十三组专项复用已核验同源结果。未改ALU／PRF复用SHA匹配专项；没有本轮全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、同工具／约束与SRAM形状均核验。
[opt核验](../build/three_hour_20261027/freq_hint_phase_only_r4_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_hint_phase_only_r4_20261105/functional-verification.json)、[关键路径](../build/three_hour_20261027/freq_hint_phase_only_r4_20261105/synth/opt/all-path-origins.json)。

本批已完成4轮opt，最终保留源码`0c9c1b6`：**510.214250MHz／32,602.282µm²／IPC1.105023**。生产RTL已核对为该实测源码；默认配置、官方流程、main和受保护阅读指南保持。已严格超过500MHz，按要求停止新增优化与综合。结果源码标签与试验均保留；四轮结束时尚未合main，随后按顶部验收记录合入本地main；尚未推送。执行记录：16:42:30至20:40:15存在原因未确认的执行／观察空档；恢复时第三、四轮pi日志尚未推进，此段不计为有效优化时长。之后已继续完成剩余工作。

<!-- FREQ_QUERY_FOUR_20261105_END -->

<!-- OPT500_RESUME1301_20261105_BEGIN -->
## 2026-11-05 续开两小时提频：opt超过500即停（已结束）

用户授权窗口2026-11-05T13:01:17+08:00至2026-11-05T15:01:17+08:00；每轮必要功能验证后只跑opt，所有综合串行。起点为de2dd78：499.512MHz／32,850.973µm²／IPC1.105023；当前main仍9bf7020：493.494MHz／32,862.550µm²。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认配置不改。

| 同配置 opt | IPC | 频率 MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 第1轮：LSU选择树取消末端valid载荷门控 | 1.105023 | 499.269 | 32,797.727 |
| 第2轮：LSU查询地址序号并行单热选择 | 1.105023 | 492.071 | 32,707.025 |
| 第3轮：LSU载荷优化配合CDB轮转相位缩窄 | 1.105023 | 483.247 | 32,635.072 |
| 第4轮：CDB相位反相存储配合LSU载荷优化 | 1.105023 | 472.979 | 32,898.577 |
| 窗口起点／保留基线 | 1.105023 | 499.512 | 32,850.973 |
| main | 1.105023 | 493.494 | 32,862.550 |

第1轮LSU选择树取消末端valid载荷门控（2459e0c）：相对当轮保留基线频率／吞吐-0.049%、面积-0.162%，IPC不变；opt耗时14.49分钟。三套配置新跑各19/19、各六perf同周期；LSU四档、LSQ七组及W1/W2后端23,397项通过；未改ALU／PRF模块复用SHA匹配专项，没有本轮新跑全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、工具／时序／ABC约束及SRAM形状均核验，main与历史opt报告保持。标签`freq-opt500-r1301-a-opt-20261105`。[opt核验](../build/three_hour_20261027/freq_lp_payload_a_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_lp_payload_a_20261105/functional-verification.json)、[路径映射](../build/three_hour_20261027/freq_lp_payload_a_20261105/synth/opt/all-path-origins.json)。

第2轮LSU查询地址序号并行单热选择（3968f33）：相对当轮保留基线频率／吞吐-1.490%、面积-0.438%，IPC不变；opt耗时15.38分钟。三套配置新跑各19/19、各六perf同周期；LSU四档、LSQ七组及W1/W2后端23,397项通过；未改ALU／PRF模块复用SHA匹配专项，没有本轮新跑全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、工具／时序／ABC约束及SRAM形状均核验，main与历史opt报告保持。标签`freq-opt500-r1301-b-opt-20261105`。[opt核验](../build/three_hour_20261027/freq_lp_query_b_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_lp_query_b_20261105/functional-verification.json)、[路径映射](../build/three_hour_20261027/freq_lp_query_b_20261105/synth/opt/all-path-origins.json)。

第3轮LSU载荷优化配合CDB轮转相位缩窄（6a71b8b）：相对当轮保留基线频率／吞吐-3.256%、面积-0.657%，IPC不变；opt耗时16.30分钟。三套配置新跑各19/19、各六perf同周期；LSU四档、LSQ七组（同源复用第一轮）、CDB十三组及W1/W2后端23,397项通过；未改ALU／PRF模块复用SHA匹配专项，没有本轮新跑全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、工具／时序／ABC约束及SRAM形状均核验，main与历史opt报告保持。标签`freq-opt500-r1301-phase-opt-20261105`。[opt核验](../build/three_hour_20261027/freq_lp_query_ab_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_lp_query_ab_20261105/functional-verification.json)、[路径映射](../build/three_hour_20261027/freq_lp_query_ab_20261105/synth/opt/all-path-origins.json)。

第4轮CDB相位反相存储配合LSU载荷优化（b5d1d68）：相对当轮保留基线频率／吞吐-5.312%、面积+0.145%，IPC不变；opt耗时15.30分钟。三套配置新跑各19/19、各六perf同周期；LSU四档、LSQ七组（同源复用第一轮）、CDB十三组及W1/W2后端23,397项通过；未改ALU／PRF模块复用SHA匹配专项，没有本轮新跑全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、工具／时序／ABC约束及SRAM形状均核验，main与历史opt报告保持。标签`freq-opt500-r1301-inverse-opt-20261105`。[opt核验](../build/three_hour_20261027/freq_cdb_phase_inverse_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_cdb_phase_inverse_20261105/functional-verification.json)、[路径映射](../build/three_hour_20261027/freq_cdb_phase_inverse_20261105/synth/opt/all-path-origins.json)。

本次新授权窗口已结束，保留已测opt最优候选；main未合并、未推送。

最终保留源码`de2dd78`：opt **499.512195MHz**、面积**32,850.973µm²**、IPC**1.105023**。生产RTL已核对为该实测源码；默认配置、官方流程和main保持。两小时窗口及另行授权的第四轮补测均已结束，尚未达到opt严格超过500MHz；保留窗口起点最优候选。

第四轮最初在15:01:17按两小时窗口截止中止。用户随后单独授权补完；校验原脚本、24输入、库和已完成映射产物SHA后，通过官方make synth MODE=opt复用两段Yosys结果，重新完成OpenSTA与报告生成，于15:06:46完成。补跑耗时62.50秒；两段有效执行合计15.30分钟，不含等待授权时间。原中断记录及缓存核验证据保留于build/freq_opt500_round4_finish_20261105；不是重新执行完整Yosys综合。第四轮完整PPA已加入本节、完整核心及频率表，频率下降，不采用。

<!-- OPT500_RESUME1301_20261105_END -->

<!-- OPT500_WINDOW_20261105_BEGIN -->
## 2026-11-05 两小时提频：opt超过500即停（已结束）

用户授权窗口2026-11-05T09:38:47+08:00至2026-11-05T11:38:47+08:00；每轮必要功能验证后只跑opt，所有综合串行。起点为de2dd78：499.512MHz／32,850.973µm²／IPC1.105023；当前main仍9bf7020：493.494MHz／32,862.550µm²。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认配置不改。

| 同配置 opt | IPC | 频率 MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 第1轮：LSQ分段比较允许整体优化 | 1.105023 | 490.187 | 32,856.076 |
| 窗口起点／保留基线 | 1.105023 | 499.512 | 32,850.973 |
| main | 1.105023 | 493.494 | 32,862.550 |

第1轮LSQ分段比较允许整体优化（4a1b267）：相对当轮保留基线频率／吞吐-1.867%、面积+0.016%，IPC不变；opt耗时17.17分钟。三套配置新跑各19/19、各六perf同周期；LSQ七组、W1/W2后端23,397项及年龄比较3,000,356项通过；未改ALU／PRF模块复用SHA匹配专项，没有本轮新跑全套ALL PASS或统计版结论。24冻结输入、23项Git源码、9库、工具／时序／ABC约束及SRAM形状均核验，main与历史opt报告保持。标签`freq-opt500-c1-opt-20261105`。[opt核验](../build/three_hour_20261027/freq_lsq_flat_age_c1_20261105/opt-verification.json)、[功能核验](../build/three_hour_20261027/freq_lsq_flat_age_c1_20261105/functional-verification.json)、[路径映射](../build/three_hour_20261027/freq_lsq_flat_age_c1_20261105/synth/opt/all-path-origins.json)。

本轮低于499.512MHz保留基线，不采用；生产RTL已恢复至de2dd78同源版本，默认配置不变。原定窗口11:38结束，未达到opt严格超过500MHz的目标。main未合并、未推送。

执行记录：本轮opt于10:05完成；10:00至12:06之间存在未确认原因的观察／迭代空档，期间后台测试和本轮综合已自行完成，但没有继续下一轮，不能计作连续工作时长。原窗口已结束，续工作时段另行确认。

<!-- OPT500_WINDOW_20261105_END -->

<!-- OPT_ABLATION_TWO_20261105_BEGIN -->
## 2026-11-05 乘法／PRF两版独立 opt 补测（已完成）

用户授权补测七轮窗口中的第1、2轮；两次opt串行，使用各自冻结源码及同一高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史。此次仅测量，不修改生产RTL、默认配置或main。

| 同配置 opt | IPC | 频率 MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 仅乘法末级并行前缀 | 1.105023 | 492.544 | 32,923.669 |
| 乘法前缀＋PRF读口分组 | 1.105023 | 499.512 | 32,850.973 |
| 第4轮：再加LSQ分段比较 | 1.105023 | 458.166 | 32,839.017 |
| main 9bf7020 | 1.105023 | 493.494 | 32,862.550 |

仅乘法末级并行前缀（4513db0）：相对main同配置opt，频率／吞吐-0.192%、面积+0.186%，IPC不变；相对同源diagnose频率+16.546%。耗时15.03分钟。24冻结输入、23项Git源码、9库、工具／时序／ABC约束、SRAM形状及数量均核验，原diagnose和main opt报告SHA不变；复用同源高W2／高W1／默认W2三套各19/19及各六perf，W1/W2后端23,397项及改动模块专项通过。本次未新跑全套ALL PASS或统计版。结果标签`freq-sparse-prefix-b1-opt-20261105`。[同源核验](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/opt-verification.json)、[main对照](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/main-opt-comparison.json)、[关键路径映射](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/synth/opt/all-path-origins.json)。

乘法前缀＋PRF读口分组（de2dd78）：相对main同配置opt，频率／吞吐+1.220%、面积-0.035%，IPC不变；相对同源diagnose频率+17.902%。耗时13.51分钟。24冻结输入、23项Git源码、9库、工具／时序／ABC约束、SRAM形状及数量均核验，原diagnose和main opt报告SHA不变；复用同源高W2整核19/19及六perf，普通PRF与预译码读口六组专项，W1/W2后端23,397项及改动模块专项通过。本次未新跑全套ALL PASS或统计版。结果标签`freq-prf-banked-b2-opt-20261105`。[同源核验](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/opt-verification.json)、[main对照](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/main-opt-comparison.json)、[关键路径映射](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/synth/opt/all-path-origins.json)。

逐项组合的opt实测：加入PRF分组后，相对仅乘法版频率+1.415%、面积-0.221%；再加入LSQ分段比较，频率-8.277%。这些是各组合在同流程下的净变化，不能据此把全部差值归到某个门电路。

两版首条opt路径均已定位为LSU寄存块→LSQ查询快照寄存块，数据到达分别1.970／1.941ns；第4轮同类路径为2.123ns。LSQ分段比较及其保层次边界是后续主要排查对象，PRF分组在本组合中有正收益。尚未独立拆分LSQ算法与keep_hierarchy属性各自的影响。

当前opt最优候选为`de2dd78`／`freq-prf-banked-b2-opt-20261105`：499.512MHz、32,850.973µm²、IPC1.105023；比main提频+1.220%，面积-0.035%。距离500MHz尚差0.488MHz，未达到500MHz。保留为独立性能候选，本次未切换生产RTL。

已完成结果与当前main／第4轮opt同配置对照；未合main、未推送。两次补测结束，后台综合已结束。

<!-- OPT_ABLATION_TWO_20261105_END -->

<!-- FREQ_SEVEN_OPT_20261104_BEGIN -->
## 2026-11-05 七轮最优候选单次 opt（已完成）

七轮diagnose结束后，用户新授权一次opt；源码 `9c5240c` / `freq-lsq-byte-age-b4-trial-20261104`，结果标签 `freq-seven-rounds-best-opt-20261104`。保留乘法末级稀疏并行前缀、PRF预译码读口分组及LSQ年龄分段并行比较。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认配置不改。

| 同配置对照 | IPC | 频率 MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| 本轮候选 opt | 1.105023 | 458.166 | 32,839.017 | 506.283 |
| 当前main 9bf7020 opt | 1.105023 | 493.494 | 32,862.550 | 545.322 |
| 同源候选 diagnose | 1.105023 | 436.116 | 34,264.008 | 481.918 |

相对main同配置opt：频率／吞吐 **-7.159%**、面积 **-0.072%**，IPC不变。相对同源diagnose：频率 **+5.056%**、面积 **-4.159%**。最终以opt实测为准。

一次opt执行耗时 **13.34分钟**；24冻结输入、23项Git与工作区非配置源码、9库、工具／时序／ABC约束、SRAM形状及数量均核对，原diagnose及main opt报告SHA不变。复用七轮窗口内已完成的同源三套配置各19/19和各六项perf同周期结果，后端W1/W2专项23,397项、改动模块专项及3,000,356项年龄比较检查通过。本次只综合，没有新跑全套ALL PASS或统计版结论。

IPC>1.0985、面积<36,000µm²、频率≥300MHz：**通过**。频率低于main，不替换已确认的main性能基线；本版独立保留，尚未合main或推送。
首条opt路径 `_507539_/QN` → `_497977_/D`，数据到达 **2.123ns**。已定位为LSU寄存块→LSQ查询快照寄存块，尚未细化起点具体字段；同模式main首条为PRF预译码寄存块→后端寄存块。当前只确认关键路径发生变化，未独立量化三个改动各自对opt的贡献。[标准单元连接与寄存器映射](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/synth/opt/all-path-origins.json)。

证据：[opt同源核验](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/opt-verification.json)、[main同模式对照](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/main-opt-comparison.json)、[功能验证范围](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/verification.json)、[复现配置](../tools/perf_stats/profiles/frequency-datapath-seven-rounds-20261104.json)。

<!-- FREQ_SEVEN_OPT_20261104_END -->

<!-- FREQ_DATAPATH_THREE_20261104_BEGIN -->
## 2026-11-04 第二组七轮提频（已完成）

起点为main 9bf7020：同配置diagnose422.617MHz／34,184.402µm²，opt493.494MHz／32,862.550µm²。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认配置不改。本窗口只串行diagnose，opt未授权。

| 同配置 diagnose | IPC | MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 乘法末级稀疏并行前缀 | 1.105023 | 422.617 | 34,183.323 |
| PRF预译码读口分组 | 1.105023 | 423.666 | 34,247.154 |
| LSQ查询比较分别寄存 | 1.105023 | 419.328 | 34,277.101 |
| LSQ年龄分段并行比较 | 1.105023 | 436.116 | 34,264.008 |
| LSQ空闲槽年龄关系预更新 | 1.105023 | 430.976 | 34,298.563 |
| LSQ省去无效载荷清零 | 1.105023 | 427.736 | 34,292.294 |
| LSQ空闲槽序号预填充 | 1.105023 | 430.252 | 34,363.517 |
| 窗口起点／main 9bf7020 | 1.105023 | 422.617 | 34,184.402 |

乘法末级稀疏并行前缀（4513db0）：基于freq_prf_registered_decode_v140；相对当轮保留基线频率+0.000%、面积-0.003%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；高W1／默认W2也新跑各19/19及六perf，同周期；改动模块：booth 3组新跑。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；本版没有新跑全套ALL PASS或统计版结论。整核频率不变；ALU0/ALU1最差完整路径缩短约19%，保留作后续组合候选，已确认opt基线不变。[核验](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/comparison-current-baseline-main.json)。
补充同模式STA：u_alu 2.217→1.788ns、u_alu1 2.231→1.805ns；均为经过ALU输出的最差完整路径，包含PRF与后端捕获，不代表纯乘法器延迟。使用既有网表、相同约束，分析受全局单实例锁保护，未新增综合或opt。[局部时序证据](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/local-alu-comparison.json)。
首条diagnose数据到达2.306ns；[寄存器与标准单元连接映射](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/synth/diagnose/all-path-origins.json)。

PRF预译码读口分组（de2dd78）：基于freq_mul_sparse_prefix_b1_20261104；相对当轮保留基线频率+0.248%、面积+0.187%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；改动模块：booth 3组同源复用、prf 3组新跑、prf-masked 3组新跑。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；本版没有新跑全套ALL PASS或统计版结论。整核频率较第一轮提高0.248%、ALU局部路径继续缩短，保留作第三轮基线；最终opt尚未运行。[核验](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/comparison-current-baseline-main.json)。
补充同模式STA：u_alu 2.217→1.679ns、u_alu1 2.231→1.738ns；均为经过ALU输出的最差完整路径，包含PRF与后端捕获，不代表纯乘法器延迟。使用既有网表、相同约束，分析受全局单实例锁保护，未新增综合或opt。[局部时序证据](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/local-alu-comparison.json)。
首条diagnose数据到达2.299ns；[寄存器与标准单元连接映射](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/synth/diagnose/all-path-origins.json)。

LSQ查询比较分别寄存（6f644bd）：基于freq_prf_banked_read_b2_20261104；相对当轮保留基线频率-1.024%、面积+0.087%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；改动模块：booth 3组同源复用、prf 3组同源复用、prf-masked 3组同源复用、lsq 7组新跑。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；本版没有新跑全套ALL PASS或统计版结论。频率较第二轮下降约1.024%，不采用；第四轮从第二轮基线开始。[核验](../build/three_hour_20261027/freq_lsq_split_compare_b3_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_lsq_split_compare_b3_20261104/comparison-current-baseline-main.json)。
首条diagnose数据到达2.329ns；[寄存器与标准单元连接映射](../build/three_hour_20261027/freq_lsq_split_compare_b3_20261104/synth/diagnose/all-path-origins.json)。

LSQ年龄分段并行比较（9c5240c）：基于freq_prf_banked_read_b2_20261104；相对当轮保留基线频率+2.939%、面积+0.049%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；高W1／默认W2也新跑各19/19及六perf，同周期；改动模块：booth 3组同源复用、prf 3组同源复用、prf-masked 3组同源复用、lsq 7组新跑。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；本版没有新跑全套ALL PASS或统计版结论。频率较第二轮提高约2.939%，面积增加约0.049%，保留作后续基线；opt尚未运行。[核验](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/comparison-current-baseline-main.json)。
补充同模式STA：u_alu 2.217→1.671ns、u_alu1 2.231→1.768ns；均为经过ALU输出的最差完整路径，包含PRF与后端捕获，不代表纯乘法器延迟。使用既有网表、相同约束，分析受全局单实例锁保护，未新增综合或opt。[局部时序证据](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/local-alu-comparison.json)。
首条diagnose数据到达2.234ns；[寄存器与标准单元连接映射](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/synth/diagnose/all-path-origins.json)。

LSQ空闲槽年龄关系预更新（b42c869）：基于freq_lsq_parallel_age_b4_20261104；相对当轮保留基线频率-1.178%、面积+0.101%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；改动模块：booth 3组同源复用、prf 3组同源复用、prf-masked 3组同源复用、lsq 7组新跑。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；本版没有新跑全套ALL PASS或统计版结论。频率较第四轮下降约1.178%，不采用；第六轮从第四轮开始。[核验](../build/three_hour_20261027/freq_lsq_eager_age_b5_combo_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_lsq_eager_age_b5_combo_20261104/comparison-current-baseline-main.json)。
首条diagnose数据到达2.261ns；[寄存器与标准单元连接映射](../build/three_hour_20261027/freq_lsq_eager_age_b5_combo_20261104/synth/diagnose/all-path-origins.json)。

LSQ省去无效载荷清零（ab51de2）：基于freq_lsq_parallel_age_b4_20261104；相对当轮保留基线频率-1.921%、面积+0.083%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；改动模块：booth 3组同源复用、prf 3组同源复用、prf-masked 3组同源复用、lsq 7组新跑。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；本版没有新跑全套ALL PASS或统计版结论。频率较第四轮下降1.921%，不采用；第七轮从第四轮继续。[核验](../build/three_hour_20261027/freq_lsq_data_owner_b6_combo_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_lsq_data_owner_b6_combo_20261104/comparison-current-baseline-main.json)。
首条diagnose数据到达2.295ns；[寄存器与标准单元连接映射](../build/three_hour_20261027/freq_lsq_data_owner_b6_combo_20261104/synth/diagnose/all-path-origins.json)。

LSQ空闲槽序号预填充（c0aba5b）：基于freq_lsq_parallel_age_b4_20261104；相对当轮保留基线频率-1.345%、面积+0.290%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；高W1／默认W2也新跑各19/19及六perf，同周期；改动模块：booth 3组同源复用、prf 3组同源复用、prf-masked 3组同源复用、lsq 7组新跑。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；本版没有新跑全套ALL PASS或统计版结论。频率较第四轮下降1.345%，面积增加，不采用；恢复第四轮最优候选。[核验](../build/three_hour_20261027/freq_lsq_seq_preload_b7_combo_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_lsq_seq_preload_b7_combo_20261104/comparison-current-baseline-main.json)。
首条diagnose数据到达2.282ns；[寄存器与标准单元连接映射](../build/three_hour_20261027/freq_lsq_seq_preload_b7_combo_20261104/synth/diagnose/all-path-origins.json)。

七轮完成，保留第4轮9c5240c：diagnose436.116MHz／34,264.008µm²／IPC1.105023；相对窗口起点main同模式，频率+3.194%、面积+0.233%，IPC不变。最终候选三套配置各新跑19/19、六perf同周期；改动模块专项与同源复用范围见各轮核验。本窗口没有新跑全套ALL PASS或统计版结论。工作区保留该候选，主线与默认配置不改；未运行opt、未合main、未推送。已确认main opt仍为493.494MHz／32,862.550µm²，最终频率以未来新授权的同源opt为准。 日志记录20:44至23:15存在未确认原因的执行／观察空档，不计作连续优化时长。
证据：[本轮结论](../build/freq_datapath_three_rounds_20261104/final-decision.json)。

<!-- FREQ_DATAPATH_THREE_20261104_END -->

<!-- FREQ_THREE_ROUNDS_20261104_BEGIN -->
## 2026-11-04 三轮提频（已完成）

同配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认配置不改。窗口起点为结果独立采样＋乘法分组进位版，diag428.273MHz／34,188.994µm²、opt493.256MHz／32,742.775µm²；已确认main opt仍为493.494MHz／32,862.550µm²。本窗口只串行diagnose，未运行opt。

| 同配置 diagnose | IPC | MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| CDB保证提示局部独热相位 | 1.105023 | 423.140 | 34,154.148 |
| CDB双口并行仲裁 | 1.105023 | 424.896 | 34,151.436 |
| lane1缓冲及PRF预译码提前采样 | 1.105023 | 423.666 | 34,195.730 |
| 窗口起点 | 1.105023 | 428.273 | 34,188.994 |
| main 9bf7020 | 1.105023 | 422.617 | 34,184.402 |

CDB保证提示局部独热相位（26b376c）：相对当轮保留基线，频率-1.198%、面积-0.102%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过，13组CDB仲裁／保证提示专项通过。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；没有新跑全套ALL PASS或统计版结论。频率比起点下降1.198%，不采用；下一轮恢复窗口起点。[核验](../build/three_hour_20261027/freq_qualified_hint_phase_r1_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_qualified_hint_phase_r1_20261104/comparison-current-baseline-main.json)。

首条diagnose路径到达2.308ns；寄存器归属及标准单元连接的一一对应见[路径映射](../build/three_hour_20261027/freq_qualified_hint_phase_r1_20261104/synth/diagnose/all-path-origins.json)。

CDB双口并行仲裁（2bc4111）：相对当轮保留基线，频率-0.788%、面积-0.110%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过，13组CDB仲裁／保证提示专项通过。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；没有新跑全套ALL PASS或统计版结论。频率比起点下降0.788%，不采用；第三轮继续从窗口起点开始。[核验](../build/three_hour_20261027/freq_parallel_cdb_r2_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_parallel_cdb_r2_20261104/comparison-current-baseline-main.json)。

首条diagnose路径到达2.293ns；寄存器归属及标准单元连接的一一对应见[路径映射](../build/three_hour_20261027/freq_parallel_cdb_r2_20261104/synth/diagnose/all-path-origins.json)。

lane1缓冲及PRF预译码提前采样（da1e8eb）：相对当轮保留基线，频率-1.076%、面积+0.020%，IPC不变。高W2新跑19/19、六perf逐项同周期，后端W1/W2专项23,397项通过；高W1／默认W2也新跑各19/19及六perf。24冻结输入、23项Git源码、9库、工具／约束及SRAM形状核验；没有新跑全套ALL PASS或统计版结论。频率比起点下降1.076%、面积增加0.020%，不采用；三轮结束后恢复已确认opt最快的main生产RTL。[核验](../build/three_hour_20261027/freq_buffer_capture_r3_20261104/verification.json)、[当前／基线／main对照](../build/three_hour_20261027/freq_buffer_capture_r3_20261104/comparison-current-baseline-main.json)。

首条diagnose路径到达2.300ns；寄存器归属及标准单元连接的一一对应见[路径映射](../build/three_hour_20261027/freq_buffer_capture_r3_20261104/synth/diagnose/all-path-origins.json)。

第三轮只修改lane1。同时提前采样lane0的草稿在后端DIV/REM专项出现8处失败，未进入综合；已撤销lane0部分，表中只记录修正后版本。

三轮均未超过428.273MHz诊断起点，不采用新RTL；工作区生产RTL已恢复到main 9bf7020并核对一致。已确认最快opt仍为main的493.494MHz／32,862.550µm²；起点493.256MHz与三个新试验均以独立标签保留。main分支未修改，未推送。第三轮首条路径为alu_valid_q→LSQ查询快照，2.300ns；前两轮为数据缓存寄存块→LSQ表项更新。后续需同时对照main实际opt路径，继续拆分LSQ查询／更新的晚到控制条件。[本轮结论](../build/freq_three_rounds_20261104/final-decision.json)、[第三轮复现配置](../tools/perf_stats/profiles/frequency-lane1-buffer-sampling-20261104.json)。

<!-- FREQ_THREE_ROUNDS_20261104_END -->

<!-- RESULT_SAMPLING_OPT_20261104_BEGIN -->
## 2026-11-04 结果独立采样＋乘法末级分组进位 opt（已完成）

用户新授权的一次opt，源码1073e20／freq-result-sampling-prefix-trial-20261104；结果标签 `freq-result-sampling-prefix-opt-20261104`。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认配置不改。

| 同配置对照 | IPC | 频率 MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| 本轮候选 opt | 1.105023 | 493.256 | 32,742.775 | 545.059 |
| 当前main 9bf7020 opt | 1.105023 | 493.494 | 32,862.550 | 545.322 |
| 同源候选 diagnose | 1.105023 | 428.273 | 34,188.994 | 473.251 |

相对main同配置opt：频率／吞吐 **-0.048%**、面积 **-0.364%**，IPC不变。相对同源diagnose：频率+15.173%、面积-4.230%；最终以opt实测为准。
工具执行记录15.84分钟，墙钟跨度15.48分钟。24项冻结输入、23项Git／工作区非配置源码、工具、库、约束与SRAM形状均核验；原diagnose报告SHA未变。
同源复用本日刚完成的高W2／高W1／默认W2三套各19/19和各六项perf同周期结果；W1/W2后端23,397项、完整乘积4,013,072项及ALU713,728项检查通过。普通／统计一致性复用同源证据；本次只综合，没有新跑全套ALL PASS结论。
IPC>1.0985、面积<36,000µm²、频率≥300MHz的条件：通过；按既有评分表对应102分。频率未超过main，不升级已确认频率基线；试验源码和opt结果独立保留。main仍为9bf7020，本次未合并或推送。
证据：[opt同源核验](../build/three_hour_20261027/freq_payload_prefix_r2_20261104/opt-verification.json)、[main同模式对照](../build/three_hour_20261027/freq_payload_prefix_r2_20261104/main-opt-comparison.json)、[功能验证范围](../build/three_hour_20261027/freq_payload_prefix_r2_20261104/verification.json)、[复现配置](../tools/perf_stats/profiles/frequency-result-sampling-prefix-20261104.json)。

首条opt路径到达1.981ns；寄存器映射为CDB仲裁相位寄存块→后端寄存块；组合锥中已追到派发操作数就绪判断，尚未把终点细化为具体字段，见[路径证据](../build/three_hour_20261027/freq_payload_prefix_r2_20261104/synth/opt/all-path-origins.json)。

<!-- RESULT_SAMPLING_OPT_20261104_END -->

<!-- FREQ_TWO_ROUNDS_20261104_BEGIN -->
## 2026-11-04 两轮提频（已完成）

用户最新指令为连续两轮，以main 9bf7020的PRF预译码版为起点。相同高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认配置保持。已确认opt基线为493.494MHz／32,862.550µm²／IPC1.105023，本轮只串行diagnose。

| 同配置 diagnose | IPC | 频率 MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 结果数据独立采样 | 1.105023 | 425.426 | 34,198.092 |
| 独立采样＋乘法末级分组进位 | 1.105023 | 428.273 | 34,188.994 |
| 起点保留基线 v140 | 1.105023 | 422.617 | 34,184.402 |
| main 9bf7020 | 1.105023 | 422.617 | 34,184.402 |

结果数据独立采样：相对当轮基线频率+0.665%、面积+0.040%，IPC+0.000%。三套整核各新跑19/19，六perf周期与同源历史逐项一致；W1/W2后端专项新跑23,397项、0失败。普通／统计版一致性复用SHA匹配的同源证据；未改模块复用已有记录，没有本版新跑全套ALL PASS结论。24综合输入、23项Git非配置源码、工具／库／约束与SRAM形状均核对。[核验](../build/three_hour_20261027/freq_payload_capture_r1_20261104/verification.json)、[候选／基线／main对照](../build/three_hour_20261027/freq_payload_capture_r1_20261104/comparison-current-baseline-main.json)。

独立采样＋乘法末级分组进位：相对当轮基线频率+0.669%、面积-0.027%，IPC+0.000%。三套整核各新跑19/19，六perf周期与同源历史逐项一致；W1/W2后端专项新跑23,397项、0失败。普通／统计版一致性复用SHA匹配的同源证据；未改模块复用已有记录，没有本版新跑全套ALL PASS结论。24综合输入、23项Git非配置源码、工具／库／约束与SRAM形状均核对。[核验](../build/three_hour_20261027/freq_payload_prefix_r2_20261104/verification.json)、[候选／基线／main对照](../build/three_hour_20261027/freq_payload_prefix_r2_20261104/comparison-current-baseline-main.json)。

两轮首条diagnose路径均映射为alu_valid_q→LSQ查询快照，数据到达分别2.290／2.274ns；映射检查已核对标准单元连接的一一对应。后续优先检查访存查询资格网络。该两轮窗口只运行diagnose；后续新授权opt实测见上节，不由diagnose外推500MHz结论。复现：[组合配置](../tools/perf_stats/profiles/frequency-result-sampling-prefix-20261104.json)。

两轮均有小幅诊断收益，保留第二轮1073e20／freq-result-sampling-prefix-trial-20261104作为独立候选：428.273MHz、34,188.994µm²、IPC1.105023；相对main同配置diagnose频率+1.338%、面积+0.013%，IPC不变。该窗口未运行opt；后续单次opt结果见上节。main 9bf7020保持；本轮未合main、未推送。

<!-- FREQ_TWO_ROUNDS_20261104_END -->

## 2026-10-31 最优提频候选合入 main

按用户指令，将 `feat/freq-post-opt-20261030` 的 `530df7c` 快进合入本地 main，并推送 origin/main。最终生产 RTL 与已验证的 PRF 预译码源码 `e1eca9e` 完全一致；此前乘法末级分组进位等试验已回退，保留历史实验记录。

相同高性能配置 W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB 数据缓存、3位局部历史下，新 main 采用 opt **493.494MHz / 32,862.550µm² / IPC 1.105023**；相对合并前 `8a6fbdd` 的 476.723MHz / 33,346.431µm²，频率及吞吐 **+3.518%**、面积 **−1.451%**、IPC 不变。默认配置未改变，上述 PPA 仅适用于对应高性能配置。

合并前核验：工作树干净、远端 main 无分叉、差异格式检查通过、全部 verilog 与 `e1eca9e` 一致。复用同源三套配置各19/19、六项 perf 周期一致及模块专项记录；本次未新增综合或宣称新跑全套单测。证据：[opt 与 main 同配置对照](../build/three_hour_20261027/freq_prf_registered_decode_v140/main-opt-comparison.json)、[同源核验](../build/three_hour_20261027/freq_prf_registered_decode_v140/opt-verification.json)、[功能覆盖范围](../build/three_hour_20261027/freq_prf_registered_decode_v140/validation.json)。

## 2026-10-31 持续优化候选opt（已完成）

用户授权持续优化，17:38续期两小时后选择最优候选完成一轮opt。所选方案：预译码加乘法末级分组进位，源码 `4fbcd61` / `freq-prf-prefix-combo-trial-20261030`；结果标签 `freq-twohour-best-opt-20261030`。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认ROB16/PRF48、缓存关闭配置不改。

| 同配置对照 | IPC | MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| 本轮所选候选 opt | 1.105023 | 487.619 | 32,618.699 | 538.830 |
| 窗口起点预译码版 opt | 1.105023 | 493.494 | 32,862.550 | 545.322 |
| 当前main 8a6fbdd opt | 1.105023 | 476.723 | 33,346.431 | 526.789 |
| 同源最优候选 diagnose | 1.105023 | 421.920 | 34,116.138 | 466.231 |

相对窗口起点opt：频率 **-1.190%**、面积 **-0.742%**；相对main opt：频率 **+2.286%**、面积 **-2.182%**、吞吐 **+2.286%**。相对同源diagnose：频率 **+15.571%**、面积 **-4.389%**。最终结论依据opt实测。
本次opt工具记录的执行时间 **16.51分钟**，启动至完成的墙钟跨度 **52.12分钟**；存在执行／时钟观察空档，不计为连续优化时间；24冻结输入、23项Git／仓库源码、工具、9库、时序／ABC约束与SRAM形状及数量核对，原diagnose报告SHA不变。
同源高W2、高W1、默认W2三套各19/19、六perf与统计版输入／答案／周期一致；各模块专项与相同源码的复用范围详见功能核验。本次没有新跑全套ALL PASS结论；三套整核及模块专项／同源复用范围明确区分。
门槛IPC>1.0985、面积<36,000µm²、频率≥300MHz：**通过**；对应既有评分表 **102**，面积余量 **3,381.301µm²**。
首条opt路径 `_515662_/QN` → `_506365_/D`，到达 **1.991ns**。寄存器映射确认该路径为LSU寄存器块→LSQ查询快照（[路径源映射](../build/three_hour_20261027/freq_prf_prefix_combined_v141/synth/opt/path-origins.json)）。main仍为8a6fbdd，本次未合main或推送，只启动了授权的一次最终opt。本轮候选比保留的493.494MHz版本慢1.190%，面积减少0.742%；按频率优先目标不采用，工作树恢复该较快版本。
证据：[opt同源核验](../build/three_hour_20261027/freq_prf_prefix_combined_v141/opt-verification.json)、[main同模式对照](../build/three_hour_20261027/freq_prf_prefix_combined_v141/main-opt-comparison.json)、[功能覆盖范围](../build/three_hour_20261027/freq_prf_prefix_combined_v141/validation.json)、[复现配置](../tools/perf_stats/profiles/frequency-twohour-best-20261030.json)。

## 2026-10-30 两小时提频及最优候选opt（已结束）

用户最初授权12:35:36至14:35:36；后于17:38:01追加两小时，优化截止延长至19:38:01，之后从完整验证的候选中选择最优者跑一轮opt。起点预译码版e1eca9e已测opt493.494MHz／32,862.550µm²；main 8a6fbdd仍为476.723MHz／33,346.431µm²。下表均为相同高性能配置、同模式diagnose；默认配置与官方构建文件不改，最终面积36k按opt判断。综合单实例，C盘30GiB、build64GiB与内存保护继续有效。

| 同模式diagnose | IPC | MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 预译码加乘法末级分组进位 | 1.105023 | 421.920 | 34,116.138 |
| Booth稀疏符号扩展 | 1.105023 | 420.880 | 34,133.022 |
| IQ载入提示双路预选 | 1.105023 | 416.599 | 34,146.042 |
| IQ预选加乘法末级分组进位 | 1.105023 | 415.079 | 34,157.531 |
| IQ访存类型位独热选择 | 1.105023 | 418.643 | 34,181.631 |
| 窗口起点v140 | 1.105023 | 422.617 | 34,184.402 |
| main 8a6fbdd | 1.105023 | 419.328 | 34,543.930 |

预译码加乘法末级分组进位：三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；总体频率略降、面积略降；ALU1相关路径2.231→1.948ns；后续opt487.619MHz，低于493.494MHz基线，不采用；[同源核验](../build/three_hour_20261027/freq_prf_prefix_combined_v141/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_prf_prefix_combined_v141/window-twohour-comparison.json)。

Booth稀疏符号扩展：三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；相对预译码基线频率-0.411%、面积-0.150%；暂不采用；[同源核验](../build/three_hour_20261027/freq_booth_sparse_sign_v142/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_booth_sparse_sign_v142/window-twohour-comparison.json)。

IQ载入提示双路预选：三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；整体频率下降1.424%，暂不采用；组合候选继续；[同源核验](../build/three_hour_20261027/freq_iq_split_load_hint_v146/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_iq_split_load_hint_v146/window-twohour-comparison.json)。

IQ预选加乘法末级分组进位：三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；整核频率下降1.784%，暂不采用；[同源核验](../build/three_hour_20261027/freq_iq_mul_combined_v147/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_iq_mul_combined_v147/window-twohour-comparison.json)。

IQ访存类型位独热选择：三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；独立IQ普通／load提示12组及IW3兼容检查通过；等待组合对照；[同源核验](../build/three_hour_20261027/freq_iq_onehot_types_v150/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_iq_onehot_types_v150/window-twohour-comparison.json)。

当前保留实验源：`freq_prf_registered_decode_v140`；最终opt已完成。

原窗口在13:35至17:38出现无法确认原因的执行空档，不计作连续优化；截止保护终止了v144在途综合及v146／v147未完成整核，排队综合未启动。此前完整PPA仅v141／v142，已保存结果及未完成产物均保留。17:38新授权恢复两小时，优先继续IQ及组合候选，结束后再启动一次最优候选opt。

局部时序补充：同一diagnose映射口径下，v140 ALU0／ALU1相关最差完整路径为2.217／2.231ns，v141组合版为1.927／1.948ns；路径含PRF及外围逻辑，不是纯乘法器延迟。v141整核当前受数据缓存→LSU→IQ→LSQ表项更新控制链约束，IQ内晚到输入已映射为lookahead_load_valid；据此优先验证IQ双路预选及其与乘法末级分组进位的组合。

窗口内存在13:35至17:38、18:42至23:22两次未确认原因的执行空档，未连续跑满约定时段。有效diagnose为v141、v142、v146、v147、v150；v151在途综合中断，v152与v144后续排队未启动，均不计PPA。其他完整功能证据及中断产物保留，未测原型不加入完整核心表。最终只启动一次授权opt，v141为487.619MHz／32,618.699µm²、IPC1.105023；较已保留493.494MHz基线频率-1.190%、面积-0.742%，因此不升级频率基线，恢复v140源码。main 8a6fbdd保持，未合并或推送。

## 2026-10-30 PRF预译码单次opt（已完成）

源码 `e1eca9e` / `freq-prf-predecode-diagnose-20261030`；结果标签 `freq-prf-predecode-opt-20261030`。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认ROB16/PRF48、缓存关闭配置不改。只包含已验证的PRF并行读选择与ALU缓冲源标签预译码，不包含乘法分组进位组合原型。本次为用户新授权的一轮opt，独立于已结束的一小时窗口。

| 同配置对照 | IPC | MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| 预译码候选 opt | 1.105023 | 493.494 | 32,862.550 | 545.322 |
| 当前main 8a6fbdd opt | 1.105023 | 476.723 | 33,346.431 | 526.789 |
| 同源预译码 diagnose | 1.105023 | 422.617 | 34,184.402 | 467.001 |

相对main opt：频率 **+3.518%**、面积 **-1.451%**、吞吐 **+3.518%**，IPC不变。相对同源diagnose：频率 **+16.771%**、面积 **-3.867%**。最终以opt实测为准，不按diagnose的相对收益外推。
一次opt实际耗时 **19.69分钟**；24冻结输入、23项仓库／Git源码、工具、9库、时序／ABC约束、SRAM形状及数量均核对，原diagnose报告SHA不变。
复用同源高W2、高W1、默认W2三套各19/19、六perf与统计版输入／答案／周期一致；普通／预译码PRF读口48,220项、两宽后端23,397项与访存提示224项通过。未改模块复用已有全套结果，本次没有新跑全套ALL PASS结论。
门槛核验：IPC>1.0985、面积<36,000µm²、频率≥300MHz：**通过**；对应既有评分表 **102**，面积余量 **3,137.450µm²**。
首条opt路径 `_525540_/QN` → `_526144_/D`，到达 **1.970ns**。结果独立保留；main仍为8a6fbdd，本次未合main或推送，也未启动第二轮opt。
证据：[opt同源核验](../build/three_hour_20261027/freq_prf_registered_decode_v140/opt-verification.json)、[main同模式对照](../build/three_hour_20261027/freq_prf_registered_decode_v140/main-opt-comparison.json)、[功能覆盖范围](../build/three_hour_20261027/freq_prf_registered_decode_v140/validation.json)。复现：[高性能配置档案](../tools/perf_stats/profiles/frequency-prf-predecode-20261030.json)。

## 2026-10-30 main合并后一小时提频（已结束）

授权时段08:32:25至09:32:25；从main 8a6fbdd / v131开始，已测opt为476.723MHz、33,346.431µm²。本窗口针对opt关键路径，只串行diagnose筛选，不新增opt；所有对照表均使用相同高性能配置、相同模式。IPC门槛>1.0985，面积36k最终按opt判断，默认配置不改；C盘30GiB、build64GiB保护线继续有效。

| 同模式diagnose | IPC | MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| PRF并行读选择 | 1.105023 | 421.226 | 34,177.972 |
| 乘法末级分组进位 | 1.105023 | 416.768 | 34,563.759 |
| ALU缓冲源标签预译码 | 1.105023 | 422.617 | 34,184.402 |
| 窗口起点v131 | 1.105023 | 419.328 | 34,543.930 |
| main 8a6fbdd同高性能配置 | 1.105023 | 419.328 | 34,543.930 |

PRF并行读选择：三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；三套19/19；独立诊断检查点，main与opt标签保留；[同源PPA核验](../build/three_hour_20261027/freq_prf_read_postopt_v137/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_prf_read_postopt_v137/window-hour-comparison.json)。
乘法末级分组进位：三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；总体诊断频率／面积无收益，未采用；ALU1相关路径2.294→2.020ns，保留组合候选；[同源PPA核验](../build/three_hour_20261027/freq_mul_final_prefix_v138/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_mul_final_prefix_v138/window-hour-comparison.json)。
ALU缓冲源标签预译码：三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；三套19/19；普通／预译码读口48,220项通过；保留诊断检查点；[同源PPA核验](../build/three_hour_20261027/freq_prf_registered_decode_v140/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_prf_registered_decode_v140/window-hour-comparison.json)。

当前保留实验源：`freq_prf_registered_decode_v140`；没有以diagnose替代最终opt判断。

完成3轮有效diagnose，保留预译码版 e1eca9e / freq-prf-predecode-diagnose-20261030；相对窗口起点频率+0.784%、面积-1.041%，IPC保持1.105023。该版高W2、高W1、默认W2三套各19/19，普通／预译码PRF读口48,220项及两宽后端23,397项通过；未改模块复用既有全套结果，本窗口没有新跑全套ALL PASS结论。

末级分组进位单独使用的总体diagnose没有收益，但ALU1相关最差整条路径由2.294降至2.020ns，约缩短11.94%；路径含PRF及外围逻辑，不是纯乘法器延迟。与预译码组合的原型保存在独立试验标签 freq-prf-prefix-combo-trial-20261030；三项冒烟、六perf和两宽后端23,397项通过，六perf周期不变，尚未完成三套整核或综合，未加入PPA表。另一个结果寄存资格原型中止全量验证且没有综合报告，未采用。

当前diagnose首条路径已转到alu_valid_q→LSQ查询快照。下一步先验证组合版的整核和串行diagnose，再判断是否需拆短LSQ资格控制链；是否超过500MHz必须等待新授权opt确认。main继续保留476.723MHz／33,346.431µm²的已有opt，本窗口无新opt、未合main、未推送。

## 2026-10-30 main频率检查点opt（已合入）

源码 `ae8a945` / `freq-lsq-metadata-ready-20261030`；结果标签 `freq-lsq-metadata-opt-20261030`。高性能配置W2/ROB32/PRF64/IQ8/LSQ16/CDB2、16KiB数据缓存、3位局部历史；默认ROB16/PRF48、缓存关闭配置不改。下表PPA只属于上述高性能配置。本次为用户新授权的一轮opt，独立于已结束的夜间三小时窗口。

| 同源／同模式对照 | IPC | MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| 当前main opt | 1.105023 | 476.723 | 33,346.431 | 526.789 |
| 合并前main e16f5b1 opt | 1.105023 | 420.361 | 34,240.214 | 464.509 |
| 同源 diagnose | 1.105023 | 419.328 | 34,543.930 | 463.367 |

相对合并前main opt：频率 **+13.408%**、面积 **-2.610%**、吞吐 **+13.408%**，IPC不变。相对同源diagnose：频率 **+13.687%**、面积 **-3.467%**。
一次opt实际耗时 **15.69分钟**；24冻结输入、23项仓库／Git源码、工具、9库、时序／ABC约束、SRAM形状及数量均核对，原diagnose报告SHA不变。
复用同源高W2、高W1、默认W2三套各19/19、六perf与统计版输入／答案／周期一致；LSQ专项及独立年龄参考1,298,266项、两档后端专项通过，未改模块复用已记录v121全套结果。另行全套复跑曾在IQ阶段中断，不计为本版新跑ALL PASS。
门槛核验：IPC>1.0985、面积<36,000µm²、频率≥300MHz：**通过**；对应既有评分表 **102**，面积余量 **2,653.569µm²**。
首条opt路径 `_533291_/QN` → `_548247_/D`，到达 **2.043ns**。2026-10-30已按用户指令快进合入本地main；上表e16f5b1为合并前main，PPA仍只属于指定高性能配置。
证据：[opt同源核验](../build/three_hour_20261027/freq_lsq_metadata_ready_v131/opt-verification.json)、[main同模式对照](../build/three_hour_20261027/freq_lsq_metadata_ready_v131/main-opt-comparison.json)、[功能覆盖范围](../build/three_hour_20261027/freq_lsq_metadata_ready_v131/validation.json)。复现：[高性能配置档案](../tools/perf_stats/profiles/frequency-lsq-metadata-20261030.json)。

合并来源 `2591496`（RTL源码 `ae8a945`），主线检查点标签 `main-freq-opt-20261030`；合并前main保存在 `main-pre-freq-merge-20261030`。合并后23个非配置输入与opt逐项SHA相同，默认配置及官方构建／SRAM文件未变；派发握手W1/W2各72项、x0 W1/W2各265/529项新跑均0失败，配置生成检查通过。同源整核三套19/19继续有效，未重复综合或宣称新增全套ALL PASS。opt标签及原性能分支保留，未推送。[合并核验](../build/main_freq_opt_merge_20261030/post-merge.json)。

## 2026-10-29 夜间三小时控制链提频（已收束，执行空档中断）

授权时段23:43:45至10月30日02:43:45；以Booth v126/40ec8b8为实验起点，main e16f5b1保留。根据已完成opt的关键路径优化调度／访存控制；本窗口仅串行diagnose，不新增opt。IPC保持>1.0985，最终面积上限36k按opt判断；默认配置不改。编译完成即清理PCH，宿主C盘保护线30GiB，build保留上限64GiB。

| 同模式diagnose | IPC | MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| 仲裁相位独热寄存 | 1.105023 | 388.910 | 34,462.384 |
| 相位无关访存提示 | 1.105023 | 409.273 | 34,468.493 |
| LSQ年龄关系快照 | 1.105023 | 413.070 | 34,534.292 |
| LSQ快照元数据预采样 | 1.105023 | 419.328 | 34,543.930 |
| LSQ固定槽位数据写入 | 1.105023 | 409.109 | 34,553.217 |
| 窗口起点Booth v126 | 1.105023 | 407.319 | 34,468.770 |
| main e16f5b1同高性能配置 | 1.105023 | 384.240 | 35,412.183 |

仲裁相位独热寄存：三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；[同源PPA核验](../build/three_hour_20261027/freq_onehot_phase_hint_v128/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_onehot_phase_hint_v128/window3-comparison.json)。
相位无关访存提示：三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；[同源PPA核验](../build/three_hour_20261027/freq_phase_free_memory_hint_v129/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_phase_free_memory_hint_v129/window3-comparison.json)。
LSQ年龄关系快照：三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；[同源PPA核验](../build/three_hour_20261027/freq_lsq_age_snapshot_v130/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_lsq_age_snapshot_v130/window3-comparison.json)。
LSQ快照元数据预采样：三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；另行全套复跑在IQ阶段中断，不计ALL PASS；三套完整验证后保留为检查点；[同源PPA核验](../build/three_hour_20261027/freq_lsq_metadata_ready_v131/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_lsq_metadata_ready_v131/window3-comparison.json)。
LSQ固定槽位数据写入：三项冒烟和六perf通过；高W2 19/19；频率−0.959%、面积+0.055%；不采用；[同源PPA核验](../build/three_hour_20261027/freq_lsq_static_payload_v132/verification.json)、[当轮三方对照](../build/three_hour_20261027/freq_lsq_static_payload_v132/window3-comparison.json)。

吞吐敏感性：新load地址先寄存后查询实测IPC1.078049（相对基线-2.441%），低于1.0985；三项冒烟、六perf通过，不启动综合、不采用，不加入完整核心PPA表。

当前保留实验源：`freq_lsq_metadata_ready_v131`；没有以diagnose替代最终opt判断。

已完成5轮有效diagnose，最终保留 `ae8a945` / `freq-lsq-metadata-ready-20261030`，同源三套配置各19/19、改动模块专项与LSQ独立参考1,298,266项通过。未改模块继续复用v121已有全套结果；另行全套复跑在IQ阶段中断，没有本版新跑ALL PASS结论。

原定02:43:45结束；可观察进展在01:36后出现空档，07:49恢复观察时截止保护结束了在途任务，原因未确认，不能把空档计作连续优化时间。v133综合中断且无报告，v134/v135排队后被截止预检拒绝，均不加入完整核心PPA表；其冻结输入、已有功能结果及中断日志保留。所有5项后台会话已确认终止，综合锁空闲，仓库非配置源码仍与保留版一致；本窗口未新增opt、未合main、未推送。

## 2026-10-29 C盘空间事件（已恢复）

用户再次报告C盘约50GB空间下降后，已禁止本地助手启动新的编译、仿真或综合；v126的opt尚未启动，main仍为e16f5b1。此前反复保留各配置的编译缓存和综合中间网表，使构建目录再次累计增长；没有完整的宿主VHD逐时大小记录，不能把全部50GB归因于某一类文件。

清理前build约84.8GiB，其中350个当天生成的预编译头缓存约23.104GiB、393个综合中间JSON网表约34.245GiB。19:11仅删除清单内的350个缓存文件，保留全部源码、仿真器、目标文件、冻结输入、网表、日志和综合报告；Linux客体释放约23.104GiB，但Windows C盘没有即时增加空闲空间。20:33复查build约61.721GiB，C盘约27.530GiB可用；Windows侧Ubuntu ext4.vhdx文件长度约138.688GiB。虚拟磁盘文件长度与Linux已用空间、宿主实际分配空间分别统计，不能混为同一指标。

已给单测构建及本地整核构建助手补上完成后的预编译头清理；仅删除该构建对象目录内符合Verilator命名的普通PCH文件，不递归、不跟随符号链接。临时文件检查16项通过，未启动新的RTL编译或综合。助手C盘启动保护线由20提高至30GiB，新增build 64GiB保留上限；达到上限须先归档已结束的实验，不能继续累计。当前重任务禁启标记继续生效，等待宿主空间回收；不自动关闭WSL或压缩正在挂载的虚拟磁盘。

证据：[删除清单](../build/gch-cleanup-20261029-disk-incident-manifest.json)、[清理前后空间](../build/gch-cleanup-20261029-disk-incident-result.json)、[清理后分类统计](../build/disk-incident-inventory-after-20261029.json)、[缓存保留边界检查](../build/gch-retention-check-20261029.json)。本节没有新增性能测量，原有完整核心表和PPA数字保持有效。

20:40只读预检再次确认v126的24项冻结输入、23项Git源码、三档19/19已有日志及改动模块测试证据有效，当前main的23项输入仍对应原opt报告；未启动新测试。[opt前置核查](../build/three_hour_20261027/freq_signed_booth_wallace_v126/opt-preflight-after-disk-incident.json)。已列出393个历史网表的[归档候选清单](../build/synthesis-intermediates-archive-proposal-20261029.json)，未压缩或删除网表。C盘仍约27.5GiB，重任务禁启继续生效。

21:07按用户清理授权删除320个历史diagnose中间JSON，约29.215GiB；全部opt、当前main、Booth候选、关键Git基线及显式baseline目录的中间网表保留，共73个约5.029GiB。清理持有综合锁并确认没有综合进程；其余102,179个构建文件元数据未变，3,022份结果／配置／报告等文件内容SHA逐项一致。build由约61.7降至32.505GiB，连同此前PCH累计释放约52.32GiB客体空间；C盘仍约27.52GiB，等待关闭WSL后的宿主VHD压缩，未启动opt或合并main。[删除清单](../build/synthesis-json-cleanup-20261029-manifest.json)、[删除及保留核验](../build/synthesis-json-cleanup-20261029-result.json)、[清理后统计](../build/disk-inventory-after-json-cleanup-20261029.json)。

22:16用户完成宿主磁盘回收后，C盘空闲实测恢复至约81.8GiB；build约32.5GiB，满足既定空间保护条件。重启后再次核对Booth候选24项冻结输入、当前23项非配置源码均保留；课程工具的临时ASAP7解包目录已失效。22:19重新进入原AppImage查询Yosys版本，恢复工具解包目录后，9个库文件的SHA均与原报告一致，C盘仍约81.7GiB。下一阶段仍为该候选的一次opt、与当前main同模式对照、核验后合并，再据最终关键路径提频；本次没有启动RTL编译或综合，main仍为e16f5b1。[空间及工具恢复核验](../build/three_hour_20261027/disk-space-recovered-20261029.json)。

## Booth候选opt：40ec8b8（2026-10-29，已完成）

结果标签 `freq-booth-wallace-opt-20261029`；生产源码 `freq-booth-wallace-diagnose-20261029` /40ec8b8。高性能配置W2 /ROB32 /PRF64 /IQ8 /LSQ16 /CDB2、16KiB数据缓存、3位局部历史预测；默认ROB16 /PRF48、缓存关闭配置不变。下表PPA仅属于高性能配置。

| 实测版本／模式 | W2 IPC | 频率 MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| Booth候选 opt | 1.105023 | 413.570 | 33,292.528 | 457.004 |
| main e16f5b1 opt基线 | 1.105023 | 420.361 | 34,240.214 | 464.509 |
| 同源Booth diagnose | 1.105023 | 407.319 | 34,468.770 | 450.097 |

相对main同模式opt：频率 **-1.616%**，面积 **-2.768%**，吞吐 **-1.616%**，IPC不变。相对同源diagnose：频率 **+1.535%**、面积 **-3.412%**。
本次只跑一轮opt，实际耗时 **16.00分钟**；24输入、23项Git／仓库源码、工具、9库、时序／ABC约束和SRAM实例形状及数量均核对，原diagnose报告未改变。
复用同源高性能W2/W1及默认W2三套各19/19，普通／统计版六项输入、答案和周期一致；乘法器4,013,072项、ALU713,728项检查通过，未改模块复用v121完整run_all ALL PASS，不记作本版重新跑全套。
opt门槛核验：IPC>1.0985、面积<36,000µm²、频率≥300MHz的综合条件为 **通过**；按既有评分表指标对应分数 **102**。面积余量 **2,707.472µm²**。
首条opt路径 `_542685_/QN` → `_534485_/D`，D端到达 **2.363ns**。当前main仍为e16f5b1，本文不把候选PPA套用于默认配置。
保留决定：该组改动较main省 **947.685µm²**，但频率低 **6.791MHz**。当前目标优先提频，因此保留独立opt候选及原main，不按先前计划直接合并低频版本；后续合并需结合这项实际取舍决定。原main opt标签与Booth生产标签均保留，本轮未追加opt。[候选保留记录](../build/three_hour_20261027/freq_signed_booth_wallace_v126/opt-decision.json)。
证据：[opt同源核验](../build/three_hour_20261027/freq_signed_booth_wallace_v126/opt-verification.json)、[main同模式对比](../build/three_hour_20261027/freq_signed_booth_wallace_v126/main-opt-comparison.json)、[功能验证范围](../build/three_hour_20261027/freq_signed_booth_wallace_v126/validation.json)。复现：[Booth高性能配置](../tools/perf_stats/profiles/frequency-booth-wallace-20261029.json)。

## 合并前main比较基线 opt 检查点：a5835fe（2026-10-29）

最终综合标签 `ipc-tier3-opt-20261029`；生产源码标签 `ipc-tier3-class-priority-20261029`；已从 `feat/ipc-frontend-recovery-20261027` 合入本地 `main`。
高性能配置：W2 / ROB32 / PRF64 / IQ8 / LSQ16 / CDB2、16KiB数据缓存、3位局部历史预测。默认配置仍为ROB16 / PRF48 / IQ8、数据缓存关闭，本节PPA属于上述高性能配置。
可复现参数：[生成配置档案](../tools/perf_stats/profiles/tier3-class-priority-20261029.json)，官方生成器输出与实测配置逐字节相同。

| 同源配置对照 | W2 IPC | 频率 MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| diagnose | 1.105023 | 384.240 | 35,412.183 | 424.594 |
| opt | 1.105023 | 420.361 | 34,240.214 | 464.509 |

opt较同源diagnose：频率 **+9.401%**、面积 **-3.310%**、吞吐 **+9.401%**；IPC不变。
按仓库评分表达到第三档，频率加分后指标对应 **102分**。IPC余量0.006523，面积余量1,759.786µm²。
本次仅一轮opt，耗时 **18.52分钟**；24输入、23个非配置Git源码、工具版本、9库、时序／ABC约束、SRAM模型与实例容量均核验，与diagnose同源。
复用同源高性能W2/W1及默认W2各19/19、六项普通／统计版输入答案周期一致的结果；改动IQ／后端专项已新跑通过，未改模块复用v110全套单测ALL PASS，不记作本版重新跑全套。
核验：[opt与diagnose对照](../build/three_hour_20261027/ipc_factored_port_priority_v111/opt-verification.json)、[同源功能验证](../build/three_hour_20261027/ipc_factored_port_priority_v111/validation.json)。
2026-10-29已合入本地main（来源提交5d7aaac，生产a5835fe）；23个非配置输入与opt一致，三项main正确性修复保留。派发握手／x0两宽测试、LSU四档及main原有FIFO复用回归新跑通过；同源整核三套19/19继续有效。默认配置与已验证默认W2逐字节相同，默认IPC0.656725，102分指标属于上面的高性能配置。
合并前main5a1d8d6保存在 `main-pre-tier3-merge-20261029`；`ipc-tier3-opt-20261029` 与旧opt标签cache32-zero-opt-20261026 /29e0fc8均保留。未推送。
合并核查：[源码与正确性保留](../build/main_tier3_merge_20261029/source-check.json)、[新跑测试](../build/main_tier3_merge_20261029/checks.json)。以下历史对照中的main5a1d8d6均为合并前基线，不作为当前main的PPA。

## 2026-10-29 第二个两小时提频窗口（已收束，接续opt任务）

授权时段13:52:37至15:52:37，以v115/e836157为窗口起点；默认配置和main不变。只跑diagnose、综合严格串行，opt继续等待用户新的明确指令。面积36k上限最终按opt判断。

| 同模式diagnose | IPC | MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| v118取消过滤复用 | 1.105023 | 383.664 | 35,472.822 |
| v120快照元数据预采样 | 1.105023 | 384.962 | 35,398.230 |
| v121分支年龄直传 | 1.105023 | 397.670 | 34,683.548 |
| v122并行生产者标签比较 | 1.105023 | 390.244 | 35,336.630 |
| v125无符号Booth加伪Wallace | 1.105023 | 393.543 | 34,561.630 |
| v126带符号Booth加伪Wallace | 1.105023 | 407.319 | 34,468.770 |
| v127两位分组地址加法 | 1.105023 | 350.685 | 34,466.437 |
| 窗口起点v115 | 1.105023 | 394.605 | 35,380.763 |
| main e16f5b1＋同高性能配置 | 1.105023 | 384.240 | 35,412.183 |

v118取消过滤复用：高W2完整19/19，六perf实测；[同源PPA核验](../build/three_hour_20261027/freq_qualified_lsu_issue_v118/verification.json)。
v120快照元数据预采样：高W2完整19/19，六perf实测；[同源PPA核验](../build/three_hour_20261027/freq_snapshot_metadata_ready_v120/verification.json)。
v121分支年龄直传：高W2完整19/19，六perf实测；[同源PPA核验](../build/three_hour_20261027/freq_direct_squash_sequence_v121/verification.json)。
v122并行生产者标签比较：高W2完整19/19，六perf实测；[同源PPA核验](../build/three_hour_20261027/freq_parallel_issue_tag_match_v122/verification.json)。
v125无符号Booth加伪Wallace：高W2完整19/19，六perf实测；[同源PPA核验](../build/three_hour_20261027/freq_booth_wallace_multiplier_v125/verification.json)。
v126带符号Booth加伪Wallace：高W2完整19/19，六perf实测；[同源PPA核验](../build/three_hour_20261027/freq_signed_booth_wallace_v126/verification.json)。
v127两位分组地址加法：三项冒烟通过；高W2/W1各14项及默认19项通过，因空间保护且频率负收益停止余项，六perf实测；[同源PPA核验](../build/three_hour_20261027/freq_booth_agu2_v127/verification.json)。

15:47用户调整后续安排：本阶段保留v126/40ec8b8，转入新授权的两小时窗口，先一次opt、核验后合main，再继续提频。本阶段没有opt。v126三套各19/19，乘法4,013,072组及ALU713,728项检查通过，未改模块复用v121完整run_all ALL PASS；仓库Booth与ALU测试入口已新跑通过。复现配置见 [Booth配置](../tools/perf_stats/profiles/frequency-booth-wallace-20261029.json)。
v127 diagnose350.685MHz，较v126下降13.904%，不采用；高W2/W1各14/19、默认19/19通过后，Windows C盘短暂低于20GiB安全阈值，停止其余测试。Booth代码未改动，原本已完整验证的v126继续有效。v123/v124仅保留功能原型，三套各19/19，排队综合按用户乘法器优先级取消，无PPA、不加入完整核心表。

## 2026-10-29 两小时提频窗口（已完成）

授权时段11:46:28至13:46:28，从main e16f5b1建立 `feat/freq-tier3-20261029`，默认配置保持不变。
最终面积上限36k按opt判断；diagnose仅用于趋势筛选，略超36k不直接淘汰。保持IPC>1.0985，所有完整综合串行。按用户最新要求，opt须等新的明确指令；v115一次opt在初始展开阶段已取消，无opt报告，未重启。

| 同模式diagnose | IPC | MHz | 面积 µm² |
| --- | ---: | ---: | ---: |
| v112寄存访存提示 | 1.105023 | 375.092 | 35,443.166 |
| v113恢复计数平衡树 | 1.105023 | 393.846 | 35,377.760 |
| v114寄存提示加恢复树 | 1.105023 | 368.478 | 35,388.841 |
| v115恢复树加快照使能 | 1.105023 | 394.605 | 35,380.763 |
| v117控制旁路独立提示 | 1.105023 | 383.234 | 35,332.999 |
| 本窗口起点a5835fe | 1.105023 | 384.240 | 35,412.183 |
| main e16f5b1＋同高性能配置 | 1.105023 | 384.240 | 35,412.183 |

main高性能配置与窗口起点同源；对应已完成opt为420.361MHz /34,240.214µm²。默认main另为IPC0.656725，没有默认配置的同源PPA。

v115已保存为 `freq-recovery-snapshot-diagnose-20261029`（e836157），三套配置各19/19，完整 `run_all` ALL PASS。高性能配置可由 [复现配置](../tools/perf_stats/profiles/frequency-recovery-snapshot-20261029.json) 生成；[完整验证](../build/three_hour_20261027/freq_recovery_tree_snapshot_v115/validation.json)。该版仅有diagnose结果，原main的opt结果不移用于它。
v112寄存访存提示：高W2整核全量通过19项；六项perf已测，统计对照已完成。其余独立专项见归档；尚无该版opt，不升级最终保留。核验：[冻结结果](../build/three_hour_20261027/freq_registered_memory_owner_v112/verification.json)。
v113恢复计数平衡树：完成三项冒烟与六项perf；恢复计数独立参考500,000项通过。后续组合版v115已完成三套整核和完整单测。核验：[冻结结果](../build/three_hour_20261027/freq_balanced_recovery_count_v113/verification.json)。
v114寄存提示加恢复树：高W2整核全量通过19项；六项perf已测，统计对照已完成。其余独立专项见归档；尚无该版opt，不升级最终保留。核验：[冻结结果](../build/three_hour_20261027/freq_owner_and_recovery_tree_v114/verification.json)。
v115恢复树加快照使能：高W2整核全量通过19项；六项perf已测，统计对照已完成。其余独立专项见归档；尚无该版opt，不升级最终保留。核验：[冻结结果](../build/three_hour_20261027/freq_recovery_tree_snapshot_v115/verification.json)。
v117控制旁路独立提示：高W2整核全量通过19项；六项perf已测，统计对照已完成。其余独立专项见归档；尚无该版opt，不升级最终保留。核验：[冻结结果](../build/three_hour_20261027/freq_uncancelled_control_hint_v117/verification.json)。

本窗口保留v115：diagnose较起点/main同配置频率 **+2.698%**、面积 **−0.089%**，IPC与六项perf周期不变。源码e836157，main e16f5b1未再合并，原opt标签均保留。v112/v114/v117频率无收益，不采用；v116 IPC1.077178低于门槛，未综合。
v118省略LSU重复取消判断原型：三项冒烟和六项perf通过、IPC1.105023；高W2 19/19、高W1 19/19、默认W2 19/19。综合在子任务截止时终止，无有效报告，不填入PPA表、不采用；[状态与冻结输入](../build/three_hour_20261027/freq_qualified_lsu_issue_v118/window-final-status.json)。
v119共享ALU0/控制提示原型仅完成三项冒烟和六项perf（IPC1.105023），没有综合、不采用。v118/v119均仅保留生成目录中的原型。窗口结束后无综合任务，opt须等待用户新的明确指令。

## 2026-10-29 恢复后的三小时 IPC 窗口（已完成）

用户从00:18:46起继续授权三小时，至03:18:46；以6c7b140为窗口起点，综合仍串行，默认配置、main及官方构建流程不改。
本轮以a5835fe /384.240MHz结束：IPC1.105023、35,412.183µm²。所有后台任务已结束，完成测试与配置归档；未跑opt、合main或推送。

| 同模式 diagnose | W2 IPC | 频率 MHz | 面积 µm² | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| IQ16无同拍复用容量对照 v82 | 1.102877 | 359.930 | 37,973.481 | 396.958 |
| ALU1直接执行负对照v90，未采用 | 1.111330 | 202.612 | 38,027.485 | 225.169 |
| 单执行源提前调度v95，IQ16 | 1.107322 | 342.017 | 37,953.871 | 378.723 |
| 双执行源提前调度v96，IQ16 | 1.118945 | 343.279 | 37,866.493 | 384.110 |
| 双执行源提前调度v97，IQ8 | 1.105023 | 358.418 | 35,373.386 | 396.060 |
| 单执行源＋安全通道优先v102 | 1.103924 | 350.445 | 35,450.456 | 386.864 |
| 原始寄存结果提示v103 | 1.105023 | 357.667 | 35,438.748 | 395.230 |
| 紧凑保证提示v104 | 1.105023 | 369.809 | 35,410.696 | 408.647 |
| 直接主提示选择v105 | 1.105023 | 358.920 | 35,434.039 | 396.615 |
| 原始提示＋R1保护v110 | 1.105023 | 376.056 | 35,388.855 | 415.550 |
| 访存寄存源预读v108，未采用 | 1.104185 | 362.735 | 35,381.595 | 400.526 |
| 类别并行选择v111，当前保留 | 1.105023 | 384.240 | 35,412.183 | 424.594 |
| 窗口起点6c7b140，IQ8 | 1.082409 | 370.076 | 35,316.830 | 400.573 |
| 固定基线29e0fc8 | 0.659404 | 385.833 | 23,449.324 | 254.420 |
| 合并前main5a1d8d6 | 0.522151 | 384.673 | 20,443.919 | 200.857 |

IQ16仅改变生成配置：IPC **+1.891%**、频率 **-2.742%**、面积 **+7.522%**、吞吐 **-0.902%**，保留测量标签 `ipc-iq16-no-reuse-trial-20261029`，生产默认仍IQ8。高性能W2/W1补完各19/19，W1 IPC0.835811；明确复用同RTL默认W2的19/19及已完成完整单测，不宣称重新跑过。普通／统计版六项输入、答案、周期一致，独立访存参考131,524项、0失败；24输入、工具、库、约束及实际PRF64/IQ16/cache512项均核验。新关键路径ROB取消→LSQ寄存器，D端2.719ns。
证据：[完整验证](../build/three_hour_20261027/ipc_issue16_no_reuse_v82/validation.json)、[同模式对照](../build/three_hour_20261027/ipc_issue16_no_reuse_v82/comparison.json)。本次完成后已给用户四行对照表。

ALU1提前执行v90的完整diagnose已完成：202.612MHz /38,027.485µm²，较6c7b140频率-45.251%、吞吐-43.788%，不采用。高性能W2完整19/19、六项普通／统计版输入答案周期一致，独立指令译码／PRF／结果所有权检查78,452次通过；没有同源W1或完整单测ALL PASS结论。关键路径ROB取消经发射选择到直接ALU结果寄存器，D端4.879ns；该负对照仅说明取消／选择与执行合并的时序代价。证据：[PPA核验](../build/three_hour_20261027/ipc_direct_simple_alu1_v90/verification.json)。完成后已给用户同模式四行表。

后续探索保留执行缓冲，仅提前调度消费者：单ALU0执行提示v95 IPC1.107322、双执行源提示v96 IPC1.118945，均已通过三项冒烟、六项普通／统计版对照及独立结果／生产者物化检查。v95/v96已完成diagnose，分别342.017MHz /37,953.871µm²、343.279MHz /37,866.493µm²；均超过当前diagnose面积筛选线，保留为对照。v95仅高W2完整19/19；v96高W2/W1、默认W2三套各19/19，混合运算依赖链专项W1/W2为11,660/11,702项检查、0失败。两轮完成后均已给用户同模式四行表。直接执行＋转发v91 IPC1.118698，作为功能对照保留，因同类v90时序损失而不扩大综合。较老ALU走快通道v93 IPC1.123501，六组独立IQ参考共2,240,068项检查、0失败。原先六项退休计数均多6条，已逐条核对退休轨迹：截至退出store的PC／指令序列与IQ16基线逐字节相同，数量恰等于官方metrics；多出的全部是等待外部退出写响应期间PC0x34的自循环JAL。原始总退休计数保留，六项普通／统计版周期、输入、答案一致；专项证据在 `ipc_oldest_fast_alu1_v93/tail-inspection/` 及 `statistics/results.json`。该版本仍属直接执行路线，尚无PPA或完整回归，未采用。

分支优先v86/IQ8 IPC1.079727、v88/IQ16 IPC1.096831、4位局部历史v89/IQ16 IPC1.101848，均较各自无改动对照下降，仅完成三项冒烟＋六项perf，不综合、不采用。部分派发v85/IQ8 IPC1.083837、v87/IQ16 IPC1.103009，收益分别约0.132%/0.012%，暂不扩大验证或综合。


IQ8版本v97：IPC **1.105023**、diagnose **35,373.386µm² /358.418MHz**，相对6c7b140 IPC+2.089%、面积+0.160%、频率-3.150%。在diagnose口径同时通过第三档三项门槛，面积余量626.614µm²；下一目标先提高频率。高W2/W1各19/19，W1 IPC0.836251；明确复用相同23个非配置输入的v96默认W2（19/19、IPC0.656725），六项普通／统计版输入答案周期一致。24输入、库、工具、约束及实际PRF64/IQ8/cache512项均核验。当前工作区同源完整单测从头执行ALL PASS，正式保留 `ipc-tier3-diagnose-iq8-20261029`。证据：[PPA核验](../build/three_hour_20261027/ipc_dual_execution_iq8_v97/verification.json)。

后续频率筛选：访存提示隔离v103的六项perf周期与v97完全相同，648种仲裁相位／取消组合独立验证零反例，实际内存操作数及非取消源写回保证检查通过，diagnose已完成，357.667MHz。仅保留ALU1提前调度v100 IPC1.095704，未过线，不综合；加入较老ALU通道偏好的v101被独立检查发现未来提示跨通道迁移不安全，已中止并保存失败记录。收紧迁移条件的v102 IPC1.103924、普通／统计版及六组含未来提示IQ独立参考通过；diagnose350.445MHz，未采用。等价精简四源仲裁提示v104已穷举实际RTL全部128组组合输入，零失败；三组整核各19/19及PPA已完成，后续以v110取代。

访存提示提频阶段：v103将取消相关资格从提前访存提示中分离，原始寄存生产者仍通过最终发射取消过滤；独立穷举取消子集后保证实际写回。v104将4源/2写回口的保证掩码化简，128种输入与通用参考逐项相同，369.809MHz；其第一次完整单测因测试包装器未连接新增观察输出而编译中止，不标作通过。v105直接主提示没有改善时序，358.920MHz，不保留。v110保留紧凑保证提示，R<2时关闭原始提示，376.056MHz /35,388.855µm²，IPC1.105023不变，替代v97作为当前已验证检查点。三套19/19、全套单测ALL PASS，独立访存操作数129,755项、0失败；单写回口起初仅三项冒烟和六perf，随后已补齐19/19，详见末段。关键路径仍为ROB取消到LSQ，D端2.599ns。验证见当前表头所链validation.json。更改只在性能分支；默认配置及main保持不变。

访存寄存源预读v108将PRF前两读口改由已寄存ready的最老访存候选驱动，load与地址预填仍保留基址旁路，数据已ready的完整store等待寄存基址。三组整核各19/19；六项普通／统计版输入答案周期一致，独立模型检查所有有用操作数与RF预读tag所有权，未使用load第二操作数不要求匹配。diagnose362.735MHz /35,381.595µm²、IPC1.104185，相对v110频率-3.542%，仅省7.261µm²，不采用。刚启动的完整单测已在负PPA后主动中止，没有ALL PASS结论；已保存测试输入并恢复46ba11c。

最后一轮v111先分别计算特殊／全部候选各自最老项，再合并类别优先级；与原先先选择类别、再求最老的语义相同，减少全局优先选择进入年龄网络的层数。仅修改IQ一个生产文件：6,718,464种任意候选子集／年龄行穷举、六档IQ独立参考2,239,800项、W1/W2后端11,660/11,702项均零失败。三套整核各19/19，六项perf及全部性能计数器与v110完全相同，24源码／工具／约束／库已核对。diagnose **384.240MHz /35,412.183µm²、IPC1.105023**，较v110频率+2.176%、面积+0.066%，面积余量587.817µm²；关键路径仍为ROB取消索引→LSU结果资格→IQ→LSQ，D端2.542ns。保存生产提交a5835fe、标签 `ipc-tier3-class-priority-20261029`；v110 /46ba11c及v97 /87adb45仍作回退。

验证范围：v111改动模块专项新跑；未改模块复用v110已完成的全套单测，不把它记作本版从头run_all ALL PASS。仓库原有IQ、提前调度、backend三个测试入口随后也全部新跑通过，其中IQ选择参考36档共13,530,098项、0失败。初次统计运行误用了旧v56监视器，缺少现有执行提示输入，已归档失败，随后复用v110同一监视器重跑通过；生产RTL、断言及检查范围没有放宽。v110单写回口默认配置另补完19/19、六项perf IPC0.602662，属于兼容性结果，无该配置PPA，不加入完整核心表。证据：[v111完整范围核验](../build/three_hour_20261027/ipc_factored_port_priority_v111/validation.json)、[v110单写回口兼容核验](../build/three_hour_20261027/raw_hint_v110_cdb1/compatibility-validation.json)。

## 2026-10-28 后续 IPC 试验与磁盘事件收尾

以下为10月28日试验及00:09恢复核查；v82随后补齐的回归与PPA见上节，其他试验均保留冻结输入、未采用。

| 六项 perf 实测对照 | W2 IPC | 相对 6c7b140 | 已完成范围 |
| --- | ---: | ---: | --- |
| 当前保留 6c7b140，IQ8 | 1.082409 | 基线 | 三套配置各19/19、完整单测及 diagnose 已核验 |
| 第二个保证写回的计算结果基址提示 v79 | 1.082770 | +0.033% | 三项冒烟＋六项 perf |
| 分支解析同拍提交 v80 | 1.082409 | 0.000% | 三项冒烟＋六项 perf；专项存在旧延迟断言失败 |
| 完成结果同拍提交 v81 | 1.074083 | -0.769% | 三项冒烟＋六项 perf；专项存在时序断言失败 |
| 同源 IQ16、关闭同拍槽位复用 v82 | 1.102877 | +1.891% | 后续补完W2/W1各19/19与diagnose，详见上节 |
| 同源 IQ32、关闭同拍槽位复用 v83 | 1.104384 | +2.030% | 三项冒烟＋六项 perf |

v82 不同于前文 IPC 1.103804 的 v76：v82 与保留生产 RTL 同源且关闭槽位复用，v76 使用包含同拍复用的试验 RTL，不能混用两者结果。v82曾中断；恢复后完整报告与回归已补齐，使用上节新测量值。IQ32 相对 IQ16 的 IPC 仅增加约0.137%，尚无面积／时序数据支持扩容决策。

部分派发 v84 暴露 IQ 对稀疏有效掩码的分配问题：无效前槽仍占用分配候选，剩余后槽在仅一空位时可能覆盖存活表项。冻结副本 v85 增加有效掩码限定，三项整核冒烟通过；六组独立 IQ 参考共 **2,239,730** 项检查、0失败。恢复后旧源码负向复验出现30,025项失败；v85普通／统计版六perf输入、答案、周期一致，独立派发队列所有权及守恒检查通过，IPC1.083837。完整整核回归与PPA仍未进行，生产源码未引入该原型。

磁盘事件：历轮实验累计 `build/` 约118GiB，其中1108个预编译头文件约72.1GiB；Windows C盘不足1GiB，而 Linux 客体仍显示大量可用空间。已仅清理这些 `build/**/*.gch`，保留源码、仿真器、日志、冻结输入、网表和综合报告。恢复后 C盘实测约74GB可用；本地运行助手在 C盘低于20GiB时拒绝启动新任务。原授权窗口截至10月28日22:00:41，恢复核查未启动新编译或综合，未跑 opt、合 main 或推送。

逐项输入 SHA、日志完成范围和恢复记录见 [收尾核查](../build/three_hour_20261027/ipc-evening-20261028-recovery-audit.json) 与 [磁盘清理记录](../build/disk-cleanup-20261028.json)。上述原型在 `build/three_hour_20261027/` 各自目录保存，不把尚无完整综合的数据加入完整核心表。

## 2026-10-27～28 补录范围

13 个后续保留检查点已同步到下方“完整核心”与“频率 / 面积实验对比”，逐 benchmark 与性能计数器已进一步更新至 a5835fe；不再在开头重复同一张历史表。
各提交的生产 RTL（配置文件单独生成）已与冻结测量输入逐项核对；对应实测归档在 `build/three_hour_20261027/`。
079ea96 使用同源完整回归与改动模块专项检查的组合覆盖，详见[验证范围](../build/three_hour_20261027/ipc_memory_payload_v21/validation.json)。
本窗口已完成的局部历史预测器和 LSQ 对照均已加入完整核心及频率／面积表，未完成的原型不加入。未采用的已测对照保留在试验标签与归档中。

---

## 历史 opt 对照：417.62MHz /22,315.19µm²（2026-10-26）

以下为历史 opt 数据，其中 f4a0555 的 456.12MHz 不属于5a1d8d6及当前main。

生产04eee15，测量时HEAD76e4f73；W2/ROB32/PRF64/IQ8/CDB2/LSQ16/D$32B。
本节测量时的main f4a0555为W2/ROB16/PRF48/IQ8/CDB2/LSQ16、无D$，复用其已核验opt归档。

| 指标（W2、opt对opt） | 当时32B候选 | 当时main | 相对当时main |
| --- | ---: | ---: | ---: |
| IPC | 0.659404 | 0.522108 | +26.296% |
| 面积 µm² | 22,315.189 | 19,808.712 | +12.653% |
| 频率 MHz | 417.62 | 456.12 | −8.442% |
| IPC×频率 | 275.379 | 238.146 | +15.634% |
| 单位面积吞吐（main=1） | 1.026462 | 1.000000 | +2.646% |

同一候选diagnose→opt：面积−1,134.134µm²（−4.837%），频率+31.786MHz（+8.238%）。
吞吐有明确改善，但绝对面积增加2,506.477µm²，面积效率仅小幅提高；作为独立性能候选保留，尚未合main。
本轮唯一opt耗时626.59秒（10分27秒），同源复用七组各19/19和run_allALLPASS，无RTL修改或重复综合。
候选24源码匹配diag及验证记录；当时main24归档源码匹配该历史main的Git内容与快照；7库/工具/SDC/ABC约束核验一致。
两者六perf输入、答案、指令数一致，latency10、50M上限；实际32/64/8/16及8word缓存核验。
综合全程独占锁，内存保护未触发；最低可用3.552GiB、最低SwapFree3.499GiB。
默认配置、main及官方工具文件均未改变；未合main、未推送。完整归档build/synth/cache32_zero_opt_checkpoint/。
详见[32B候选opt对照](experiments/cache32-opt.md)。以下为diagnose阶段记录。

## 历史检查点：32B缓存＋x0组内旁路修复（2026-10-26）

04eee15，ROB32/PRF64/IQ8/CDB2/LSQ16，D$4set×2way×4B；默认缓存关闭。
W2/W1 IPC0.659404/0.584500，diagnose23,449.324µm²/385.83MHz。

| W2同模式对照 | IPC | diagnose面积 µm² | MHz | IPC×频率 |
| --- | ---: | ---: | ---: | ---: |
| 当前32B＋x0修复 | 0.659404 | 23,449.324 | 385.83 | 254.420 |
| 前一轮32B/faa8c87 | 0.659243 | 23,459.209 | 383.95 | 253.118 |
| 原保留64B/faa8c87 | 0.668276 | 23,875.147 | 375.37 | 250.848 |
| 基线ba7f0a3，无D$ | 0.621226 | 22,903.492 | 393.39 | 244.386 |
| main f4a0555，无D$ | 0.522108 | 20,505.024 | 402.36 | 210.074 |

较原64B：面积−1.784%、频率+2.788%、吞吐+1.424%、单位面积吞吐+3.265%；
较ba7f：面积+2.383%、频率−1.922%、吞吐+4.106%、单位面积吞吐+1.683%。
32B容量缩减及x0正确性修复均保留，作为新的独立候选；仍需继续压面积，未达到课程全部门槛。
32B/64B/默认×W1/W2六组新跑各19/19，另ROB32/PRF48/64B W2恢复19/19；完整run_all ALLPASS。
x0黑盒旧W2 529检查260失败，新W2零失败；W1 265零失败，独立参考随机200072/200074零失败。
plain/stats输入、答案、周期相同，计数守恒；24源码/7库/工具约束、实际容量与PRF存储字数核验。
第二次持锁diagnose耗时14.52分钟，两次完成后均已给当前/前版/ba7f/main同模式表。
内存保护未触发：最低可用2.854GiB，最少SwapFree3.497GiB。所有本轮任务已完成，无opt/合main/推送。
归档build/synth/cache32_zero_fix/，详见[x0修复及组合结果](experiments/rename-zero-bypass.md)。

## 32B缓存容量缩减（2026-10-26，同源码对照）

faa8c87，ROB32/PRF64/IQ8/LSQ16，缓存8set→4set，仍2way/4B line。
W2/W1 IPC0.659243/0.584500，diagnose23,459.209µm²/383.95MHz。
较64B：面积−1.742%、频率+2.287%、IPC−1.352%、IPC×频率+0.905%、单位面积吞吐+2.694%。
较ba7f：吞吐+3.573%、单位面积吞吐+1.120%，容量缩减有正收益。
两档新跑19/19，32B缓存专项四档257596checks零失败；默认与run_all复用完全同源已验证记录。
plain/stats答案、输入、周期相同，24源码/7库/工具约束及实际8word缓存核验。
一次持锁diagnose约11.44分钟，完成后已给候选/64B/ba7f/main对比表。
另已定位既有x0组内旁路缺陷：PRF48分支错误源来自前序写rd0跳转；新定向旧W2失败260项，修复副本零失败。
本行PPA属于修复前源码；下一轮组合x0修复并重测。默认不改，无opt/合main/推送。
详见[32B容量实验](experiments/cache32-capacity.md)及[x0缺陷](experiments/rename-zero-bypass.md)。

## 派发接收修复与PRF缩减（2026-10-26，保留PRF64）

faa8c87修复core_ooo只看ren_ready、不看rename_ready的错误派发；tag不足时下游不再接收未分配指令。
旧W1/W2各72checks6fails，新各72checks0fails；新回归已加入run_all。
PRF56 hanoi从50M超时恢复为8863周期PASS，56两档各19/19。

| 当前配置（ROB32/IQ8/LSQ16/D$64B） | W2 IPC | W1 IPC | diagnose面积 µm² | 频率 MHz | 较ba7f吞吐 | 较ba7f单位面积吞吐 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 修复/PRF64 | 0.668276 | 0.590333 | 23,875.147 | 375.37 | +2.644% | -1.533% |
| 修复/PRF56 | 0.667723 | 0.590420 | 23,775.303 | 367.29 | +0.352% | -3.327% |

64四组各19/19、56两档各19/19并复用同源默认两档；完整run_allALLPASS。
两组plain/stats输入、答案、周期一致；24生产输入/7库/工具约束/实际综合容量与五档仿真容量（含实际PRF存储字数）核验。
相对ba7f仅cpu_config、LSU、core三个生产输入改变；每组一次有效diagnose，中断产物单独保留，不计有效PPA。
PRF56仅省99.844µm²（0.418%），频率下降2.152%、吞吐较PRF64下降2.233%，不采用。
TAG_PRESSURE：64六perf无tag不足；56仅rsort有7315拍tag_wait，其中5835拍free1/bundle2等待。
PRF52仅W2 IPC .661974、19/19，无PPA；PRF48完整回归18/19，statement_test期望50实得61，不采用也不报告完整IPC/PPA。
32B缓存仅三smoke+六perf IPC .659243（比64B低1.352%），未跑完整19项与PPA，不列完整核心表。
PRF48波形对照首个退休分歧index317，PC0xD4后的控制流不同；根因待查，证据位于build/cache_admission_prf_sweep_20261026/statement-diagnosis/。

内存事件：两综合重叠触发WSL严重内存压力，按用户暂停停止；恢复后严格一项综合持锁/tmp/riscv_cpu_synthesis.lock，其他仿真/构建可并行并监控内存。
两次完成的diagnose均已当场给出当前优化/ba7f基线/main同模式表。默认容量及main不改，无opt/合main/推送。
详见[派发修复与本轮结果](experiments/admission-prf-hour.md)。


## 缓存load提前进入查询（2026-10-26，独立IPC候选）

521fcc7，ROB32/PRF64/IQ8/LSQ16+D$64B：W2/W1 IPC0.668276/0.590333，diagnose23,875.147µm²/375.92MHz。
较ba7f0a3：W2 IPC+7.574%，频率-4.442%，面积+4.242%；吞吐+2.795%，单位面积吞吐-1.388%。
四组各19/19、默认cacheoff周期不变、run_allALLPASS、plain/stats输入答案周期相同；24输入/7库/工具约束/实际容量核验。
新增延迟检查旧版1失败、新版四档通过；一次diag约12.12分钟。吞吐有增益但面积效率仍低，保留实验，默认及main不改。
LSQ8仅W2/W1 IPC .588446/.534335（各19/19，W2下降11.95%），未综合；PRF56 hanoi在50M超时，已复现rename未接受却派发的握手问题，尚未修复。
无opt/合main/推送。归档build/synth/lsu_cache_query_stage_64b/，详见[查询提前接收](experiments/cache-query-bypass.md)。

## store排空维护寄存（2026-10-26，小幅吞吐收益）

41b206e，ROB32+64B：W2/W1 IPC0.654269/0.581954，diagnose23,813.401µm²/377.30MHz。
较ba7f0a3 IPC+5.319%，频率-4.090%，面积+3.973%；吞吐+1.011%，单位面积吞吐-2.848%。
四组19/19、默认周期不变、run_allALLPASS、普通/统计输入答案周期相同；24输入/7库/约束/实际容量和维护寄存器尺寸核验。
首条转为ROB→前端I$，D2.594ns；一次diag约12.02分钟，无opt/合main/推送。仅保留实验，默认仍cacheoff。
128B/256B仅IPC .664696/.671590各19/19，无PPA。下一步尝试空闲查询级提前接收load。
归档build/synth/lsu_cache_drain_stage_64b/，详见[排空维护寄存](experiments/cache-drain-stage.md)。

## 缓存配置统一寄存响应（2026-10-26，未采用）

f5df7fa，ROB32+64B：W2/W1 IPC0.643215/0.575488，diagnose23,753.273µm²/353.59MHz。
较ba7f0a3 IPC+3.540%，频率-10.117%，面积+3.710%，吞吐-6.936%。
四组19/19、run_allALLPASS、普通/统计输入答案周期相同；24输入/7库/约束/实际尺寸核验，一次diag约11.79分钟。
关键路径仍LSQ→LSU寄存器；下一步寄存排空维护payload并恢复响应直通。默认不改，无opt/合main/推送。
归档build/synth/lsu_cache_registered_64b/，详见[寄存响应](experiments/cache-registered-response.md)。

## 64B非阻塞读缓存（2026-10-26，仅保留实验）

37e3b1d，ROB32/PRF64/IQ8/LSQ16，8set/2way/4B line；默认enable0。
W2/W1 IPC 0.654101/0.582267，diagnose 23,800.891 µm²/329.47 MHz。
较ba7f0a3：W2 IPC +5.292%，面积 +3.918%，频率 -16.248%；IPC×频率 -11.816%，单位面积吞吐 -15.141%。
四组各19/19，cache-off默认16两档周期不变，run_all ALL PASS；普通/统计输入、答案、周期一致，守恒通过。
24输入/7库/工具约束/实际容量核验，一次diag约12.29分钟，无opt/合main/推送。
首版W2 queens失败揭示既有FIFO槽复用bug；原LSU定向先失败，37e3b1d修复，首版无综合，失败快照保留。
128B/256B ROB32仅IPC扫描0.664876/0.671951，ROB16+64B为0.580314，均19/19；未测PPA，不加入完整核心表。
下一步优先隔离store排空地址→LSU读结果→CDB/PRF关键链，而非继续盲目扩容。默认关闭缓存，保留独立实验，不升级默认。
本次未实现连续执行至07:30：约01:27后有长间隔，09:52恢复检查，无法仅凭日志确认中断原因；恢复只做收尾。
归档build/synth/lsu_cache_64b_reuse_fix/，详见[缓存原型及失败回归](experiments/lsu-read-cache.md)。

## D-cache访问轨迹（2026-10-26，仅被动测量）

生产RTL仍ba7f0a3；六perf输入/答案/周期及原计数器完全相同，24输入hash匹配。
64B/2way整字写分配的固定轨迹命中机会median35.74%、qsort18.98%、towers55.74%，rsort1.01%，multiply/vvadd为0。
存活命中值逐笔与真实响应相同；机会不等于IPC。只做读填充+失效对store-heavy程序收益很低。
下一步最小非阻塞原型；未新综合，不增加完整核心表行。详见[轨迹评估](experiments/dcache-trace.md)。

## 固定槽ROB分支查找与一小时累计（2026-10-25）

固定物理槽匹配分支，保留最年轻同tag语义；预测payload先形成，最后限定有效恢复动作。
ROB32/PRF64/IQ8/LSQ16：W2/W1 IPC0.621226/0.558328，diagnose22,903.492 µm²/393.39 MHz。
较007bd09：频率+6.877%，面积+0.166%，全部正确性/perf周期与统计计数器不变；保留独立检查点。
四组各19/19，新增ROB边界先在原版通过，再在候选141970/141968零失败；最终单任务run_all ALL PASS。
两次Verilator编译线程池内部故障及统计等待超时日志均保留；单测CPU_UNIT_JOBS=1重跑通过，未改生产工具/约束。
24输入仅ROB改变，7库/工具约束及实际容量核验，一次diag约9.92分钟；默认16不复用旧PPA。
一小时相对ce32682累计W2 IPC+2.236%、W1+1.680%、Fmax+4.841%、面积+0.110%、W2 IPC×Fmax+7.185%。
无opt/合main/推送；归档build/synth/rob_branch_match/，详见[ROB分支查找](experiments/rob-branch-match.md)。

## 空结果FIFO的load响应直通（2026-10-25）

空结果FIFO时，存活内存响应直通CDB；反压则入预留队列，旧队首优先，保留squash与前递语义。
ROB32/PRF64/IQ8/LSQ16：W2/W1 IPC0.621226/0.558328，diagnose22,865.599 µm²/368.08 MHz。
较ce32682：IPC+2.236%/+1.680%、频率-1.905%、面积-0.056%；W2 IPC×Fmax仅+0.288%，保留独立IPC候选，未升级默认。
四组各19/19，普通/统计周期相同、全部守恒核验；最终run_all ALL PASS，LSU四档63803/63994/64274/64274通过。
backend观测改沿前采样后，候选与原LSU均586/612通过；初次漏记失败日志保留，完整回归已从头重跑。
24输入仅LSU改变、7库/工具约束与实际容量核对；一次diag，无opt/合main/推送，默认16不复用旧PPA。
下一轮按当前关键链改写ROB分支查找/资格控制，争取减少旋转选择并保留本轮IPC。
归档build/synth/load_response_bypass/，详见[load响应直通](experiments/load-response-bypass.md)。

## Load分段测量（2026-10-25，生产RTL不变）

ce32682/ROB32 W2六项perf请求→响应均13拍，结果FIFO→写回约1.00～1.04拍，95.94%～100%在一拍写回。
普通/统计答案、输入、周期与原有计数器不变，24生产输入hash核对；未新综合，不新增完整核心表行。
下一轮评估空结果FIFO的响应直通，保留反压入队与取消；不把测量机会直接当成IPC收益。
详见[load分段测量](experiments/load-latency.md)，归档build/load_latency_20261025/。

## 固定槽恢复网络（2026-10-25，独立面积候选）

| 版本（ROB32/PRF64/IQ8/LSQ16） | W2 IPC | diagnose面积 µm² | 频率 MHz |
| --- | ---: | ---: | ---: |
| 恢复RAT树dca7d77 | 0.607639 | 23,281.158 | 376.47 |
| 固定槽恢复网络 | 0.607639 | 22,878.356 | 375.23 |

面积-402.802 µm²（-1.730%），频率-0.330%，IPC不变；单位面积吞吐+1.425%。
频率不降目标未完全满足，当前压面积方向接受小幅频率代价，保留独立检查点。
四组各19/19及全部周期不变、run_all ALL PASS；新ROB边界131698/131696项，普通/统计计数器同基线。
一次diag约12.63分钟，24输入/7库/工具约束核对；默认/main不改，无opt。
下一步按新统计分解load延迟，详见[恢复掩码实验](experiments/rob-recovery-masks.md)，归档build/synth/rob_recovery_masks/。

## 恢复RAT固定槽选择树（2026-10-25，保留独立检查点）

| 版本（ROB32/PRF64/IQ8/LSQ16） | W2 IPC | diagnose面积 µm² | 频率 MHz |
| --- | ---: | ---: | ---: |
| 固定完成匹配9747662 | 0.607639 | 23,429.641 | 376.47 |
| 恢复RAT固定槽选择树 | 0.607639 | 23,281.158 | 376.47 |

面积减少148.483 µm²（0.634%），频率/IPC保持不变；小幅改善，仍需继续压面积。
四组各19/19及全部周期相同，run_all ALL PASS；新增恢复RAT参考先在原版通过，普通/统计计数器同基线。
一次diagnose，24候选输入/7库/工具与约束核对；默认参数及main不改，无opt。
用户已授权连续工作，后续继续恢复网络面积分析；详见[恢复RAT实验](experiments/rob-rat-tree.md)，归档build/synth/rob_rat_tree/。

## ROB32固定槽完成匹配（2026-10-25，独立trial）

| 配置与版本 | W2 IPC | diagnose面积 µm² | 频率 MHz | 相对旧ROB16的IPC×Fmax |
| --- | ---: | ---: | ---: | ---: |
| 旧ROB16/PRF48，1d142db | 0.538263 | 20,571.946 | 400.00 | — |
| 原ROB32/PRF64，5394ea0宏覆盖 | 0.607639 | 23,406.633 | 351.05 | -0.927% |
| 本轮ROB32固定槽匹配trial | 0.607639 | 23,429.641 | 376.47 | +6.248% |

相对原ROB32：频率+7.243%，面积+23.007 µm²（+0.098%）；相对旧ROB16：IPC×Fmax+6.248%，面积仍+13.891%。
**未全面满足面积不增及380 MHz目标，保留trial，不升级默认配置。** 下一步优先ROB表项/恢复网络面积，
当前首条已转为ROB取消→LSU/CDB→分支资格→ROB/rename准入→前端I$，D端2.616 ns。
四组（ROB32/默认ROB16 × W1/W2）各19/19、全部测试/perf周期不变，run_all ALL PASS；统计计数器逐项同原ROB32。
一次diagnose，24候选输入hash（23不变、仅ROB改变）及7库/工具/约束核对；无opt/合main/推送。
详见[ROB32固定匹配实验](experiments/rob32-fixed-match.md)，归档build/synth/rob32_fixed_match/。

## 窗口容量PPA对照（2026-10-25，三组完成）

功能同1d142db，使用独立宏覆盖；W2 IPC与同模式diagnose对比，W1只报告兼容性仿真。

| 配置 ROB/PRF/IQ/LSQ | W2 IPC | W1 IPC | diagnose面积 µm² | MHz | W2 IPC×Fmax变化 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原参数16/48/8/16 | 0.538263 | 0.504223 | 20,571.946 | 400.00 | — |
| 第一组：ROB32+PRF64（32/64/8/16） | 0.607639 | 0.549105 | 23,406.633 | 351.05 | -0.927% |
| 第二组：再加LSQ32（32/64/8/32） | 0.620532 | 0.558531 | 27,459.844 | 356.67 | +2.796% |
| 第三组：再加IQ16（32/64/16/32） | 0.639400 | 0.567505 | 29,817.241 | 347.71 | +3.260% |

当前已测IPC×Fmax最好为第三组：再加IQ16，较400 MHz原参数候选+3.260%，面积+44.941%。
第一组IPC+12.889%，频率-12.239%、面积+13.779%，净吞吐趋势-0.927%，暂不采用。
第三组比第二组净吞吐仅再增约0.452%，面积再增2,357.396 µm²；暂不改默认，下一步优先32项ROB完成/恢复链。
三组两档各19/19，W2普通/统计周期一致；最终run_all ALL PASS（包含新增LSQ32矩阵）。
24个源码hash、显式宏配置、7个库hash、工具及SDC/ABC约束匹配；默认配置不变，无opt、合main或推送。
只将已测IPC和PPA的配置加入完整核心表；详见[窗口PPA实验](experiments/ipc-window-ppa.md)。

## 前置测量：延迟与窗口敏感性（2026-10-25，仅仿真）

功能检查点1d142db，默认参数保持不变；独立覆盖容量，W2、LATENCY=10、MAX_CYCLES=50000000。

| 参数覆盖（其余默认） | W2 IPC | 较原配置 |
| --- | ---: | ---: |
| 原配置 ROB16/PRF48/IQ8/LSQ16 | 0.538263 | — |
| ROB32+PRF64 | 0.607639 | +12.889% |
| ROB32+PRF64+LSQ32 | 0.620532 | +15.284% |
| ROB32+PRF64+IQ16+LSQ32 | 0.639400 | +18.790% |

单独PRF64逐例周期不变，单独IQ16/LSQ32仅+0.160%/+0.016%；扩ROB后出现组合收益。
原配置外部LATENCY从10降至5/1时IPC0.640466/0.751973（+18.988%/+39.704%）；
该设置同时改变指令与数据读写响应，不代表D-cache实测收益。
共26个配置×延迟点、312次逐例perf调用，普通/统计版答案/输入/周期一致；七个新容量组W2各19/19。
前置扫描未改生产RTL；本轮已测PPA的三组见上节并加入完整核心表，其余仅IPC配置不加入。
上述前置建议已完成：三组diagnose结果与当前判断见最上方PPA对照。
完整交叉对照、逐例数据和口径见[延迟与窗口实验](experiments/ipc-sensitivity.md)，归档build/ipc_sensitivity_20261025/。

## 分 benchmark（当前Booth候选 40ec8b8 与合并前 main 5a1d8d6）

官方六项perf，latency10、MAX_CYCLES50,000,000。候选为当前Booth高性能配置；右侧main列是合并前5a1d8d6的历史默认配置，不代表当前e16f5b1。当前main的同高性能配置IPC也是1.105023，默认W2为0.656725。

| benchmark | instructions | 候选W2 cycles | 候选W2 IPC | main W2 cycles | main W2 IPC | 候选W1 cycles | 候选W1 IPC | main W1 cycles | main W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 8,277 | 0.841005 | 18,311 | 0.380154 | 9,625 | 0.723221 | 18,926 | 0.367801 |
| perf_multiply | 21,722 | 17,847 | 1.217123 | 23,816 | 0.912076 | 24,698 | 0.879504 | 29,588 | 0.734149 |
| perf_qsort | 139,900 | 151,321 | 0.924525 | 385,648 | 0.362766 | 189,147 | 0.739636 | 393,867 | 0.355196 |
| perf_rsort | 195,719 | 131,992 | 1.482810 | 363,001 | 0.539169 | 198,022 | 0.988370 | 355,740 | 0.550174 |
| perf_towers | 5,278 | 5,703 | 0.925478 | 12,134 | 0.434976 | 6,799 | 0.776291 | 12,508 | 0.421970 |
| perf_vvadd | 4,524 | 3,227 | 1.401921 | 6,585 | 0.687016 | 4,775 | 0.947435 | 6,537 | 0.692061 |
| **GEOMEAN** | | | **1.105023** | | **0.522151** | | **0.836251** | | **0.498844** |

归档：[当前Booth W2结果](../build/three_hour_20261027/freq_signed_booth_wallace_v126/results.json)、[W1结果](../build/three_hour_20261027/freq_signed_booth_v126_w1/results.json)、`build/main_correctness_merge_20261026/`。当前候选六项周期、指令数及以下原有性能计数器与a5835fe逐项相同。

| 前一IPC窗口周期对照 | 起点6c7b140 | 当前候选同周期 | 周期变化 |
| --- | ---: | ---: | ---: |
| perf_median | 8,277 | 8,277 | +0.000% |
| perf_multiply | 17,890 | 17,847 | -0.240% |
| perf_qsort | 156,485 | 151,321 | -3.300% |
| perf_rsort | 143,946 | 131,992 | -8.305% |
| perf_towers | 5,711 | 5,703 | -0.140% |
| perf_vvadd | 3,227 | 3,227 | +0.000% |

## 当前Booth候选 40ec8b8 性能计数器（2026-10-29）

只读统计版与普通版输入、答案、周期相同；等待项可能重叠，不相加。 当前Booth版已重新运行统计对照，[统计结果](../build/three_hour_20261027/freq_signed_booth_wallace_v126/statistics/results.json)与上方逐项perf一致。

| benchmark | cycles | 分支误预测 | ROB平均占用 /32 | ROB满周期 | IQ容量阻塞周期 | D$队首等待周期 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| perf_median | 8,277 | 484 | 13.11 | 443 | 550 | 1,576 |
| perf_multiply | 17,847 | 653 | 7.82 | 94 | 188 | 597 |
| perf_qsort | 151,321 | 10,492 | 9.99 | 2,364 | 4,197 | 8,095 |
| perf_rsort | 131,992 | 33 | 17.40 | 1,990 | 29,975 | 13,980 |
| perf_towers | 5,703 | 49 | 8.00 | 0 | 154 | 191 |
| perf_vvadd | 3,227 | 7 | 23.95 | 405 | 145 | 1,521 |

独立访存操作数模型检查 129,755 次，失败 0；提前基址load/store分别 17,019/4,778 次。
IPC已跨过本轮评分线；接下来优先缩短提示／访存／LSQ时序路径，并检查IPC保持在线上。

## 历史 main f4a0555：opt 456.12 MHz / 19,808.71 µm²（2026-10-25）

主线检查点`main-freq-age-matrix-20261025`（合并记录382072d），测量标签
`freq-age-matrix-opt-20261024`；RTL同ba7ceb6，已回退的ROB固定槽位匹配trial未纳入。

| 指标 | diagnose | opt | 变化 |
| --- | ---: | ---: | ---: |
| 面积 µm² | 20,505.024 | 19,808.712 | -3.40% |
| Fmax MHz | 402.36 | 456.12 | +13.36% |
| 最小周期 ns | 2.48535 | 2.19238 | -0.29297 |
| 2 ns目标WNS ns | -0.484783 | -0.191631 | +0.293152 |

W2/W1 IPC为 **0.5221 / 0.4988**；opt面积分项为组合13,126.199、时序5,521.563、SRAM1,160.951 µm²。
W1/W2各19/19、run_all ALL PASS；24个源码输入、7个库文件和全部时序约束核对一致。
2026-10-25已快进合入main，合并后代码与已验证分支一致。原main bc795ae保留在
`main-before-freq-age-matrix-20261025`，当时默认diagnose/opt报告与该历史RTL的hash匹配。
完整报告归档`build/synth/iq_age_matrix_opt_checkpoint/`；详见[同源opt及合并记录](experiments/iq-age-matrix-opt.md)。

## 分 benchmark（历史 main f4a0555，W1/W2）

主线标签`main-freq-age-matrix-20261025`；latency=10、MAX_CYCLES=50,000,000。
本表为该历史RTL的实测值，W2/W1 geomean为0.522108164152558/0.4988444806718703。
响应容量组合、连续四轮及ROB完成匹配trial的两档perf周期逐项一致，共用此表。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 18,311 | 0.3802 | 18,926 | 0.3678 |
| perf_multiply | 21,722 | 23,816 | 0.9121 | 29,588 | 0.7341 |
| perf_qsort | 139,900 | 385,836 | 0.3626 | 393,867 | 0.3552 |
| perf_rsort | 195,719 | 363,001 | 0.5392 | 355,740 | 0.5502 |
| perf_towers | 5,278 | 12,134 | 0.4350 | 12,508 | 0.4220 |
| perf_vvadd | 4,524 | 6,585 | 0.6870 | 6,537 | 0.6921 |
| **GEOMEAN** | | | **0.5221** | | **0.4988** |


## 历史 main f4a0555 性能计数器（2026-10-25）

普通/LOCAL_STATS两版均通过官方六项perf，答案、输入和周期逐项相同，geomean仍为0.5221。
独立bind监视器只读内部状态，不修改功能RTL或官方filelist；默认综合的24个源码hash保持一致。

| benchmark | IPC | cycles | ROB入口容量不足 | 仅剩1槽 | 满16项 | ROB平均占用 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| median | 0.3802 | 18,311 | 38.49% | 18.54% | 19.95% | 10.00/16 |
| multiply | 0.9121 | 23,816 | 8.15% | 6.66% | 1.49% | 7.84/16 |
| qsort | 0.3626 | 385,836 | 42.83% | 21.36% | 21.46% | 10.92/16 |
| rsort | 0.5392 | 363,001 | 57.41% | 29.43% | 27.98% | 14.47/16 |
| towers | 0.4350 | 12,134 | 33.58% | 17.13% | 16.46% | 9.54/16 |
| vvadd | 0.6870 | 6,585 | 53.50% | 16.43% | 37.07% | 13.61/16 |

队首load未完成占qsort/rsort的51.12%/55.37%周期，其中已发内存请求等待返回占37.90%/48.56%。
ROB入口不足包含仅剩1槽（qsort21.36%、rsort29.43%），并不全是真正满16项，也不等于保证可回收的周期。
当前load执行级消歧阻塞只占0～1.24%周期；本拍wake机会为1.35%～17.80%，实际收益还受数据前递与准入限制。
下一步优先评估单槽接收机会、load依赖链延迟与窗口利用；分支和lane1候选资格作为后续测量方向。
不同模块比例存在重叠，不能相加。完整阶段拆分、口径与原始数据见[当前main统计](experiments/main-stats-20261025.md)。

## ROB单槽接收候选（2026-10-25，未合main）

分支feat/ipc-rob-single-slot，标签ipc-rob-single-slot-20261025；仅剩一槽时前端输出/弹出队首一条，保留后缀。
W1/W2各19/19、run_all ALL PASS，ROB边界28,094/28,038项、前端非零预测快照专项293/325项通过。
W2 IPC0.5221→0.5285（+1.217%），W1全部正确性/perf周期不变。
同源模式对照：diagnose 20,505.024/402.36→20,535.904/401.25，面积+0.151%、频率-0.274%、IPC×Fmax+0.939%。
保留独立候选；main上方的opt456.12 MHz不属于此候选，本轮无opt、未合并。

| benchmark | main cycles | 候选cycles | 候选IPC | IPC变化 |
| --- | ---: | ---: | ---: | ---: |
| perf_median | 18,311 | 18,317 | 0.3800 | -0.033% |
| perf_multiply | 23,816 | 23,807 | 0.9124 | +0.038% |
| perf_qsort | 385,836 | 381,916 | 0.3663 | +1.026% |
| perf_rsort | 363,001 | 351,569 | 0.5567 | +3.252% |
| perf_towers | 12,134 | 12,046 | 0.4382 | +0.731% |
| perf_vvadd | 6,585 | 6,435 | 0.7030 | +2.331% |
| **GEOMEAN** | | | **0.5285** | **+1.217%** |

候选普通/统计版周期相同，单槽接收机制已验证；qsort/rsort实际接收28,061/23,026次，其中无同拍提交13,185/17,416次。
新统计应将“剩余不足两槽”与“满16项导致准入关闭”分开，不能沿用旧容量策略解释计数。
详见[单槽接收实验](experiments/rob-single-slot.md)，报告与统计归档build/synth/rob_single_slot_candidate/。

## ALU1按执行能力选指令候选（2026-10-25，未合main）

分支feat/ipc-lane1-select，标签ipc-lane1-select-20261025，基于f21ac1f的ROB单槽接收候选。
lane0保持原年龄优先；lane1在剩余的普通ALU候选中选最老项，资格入队时寄存。
两档正确性各19/19、run_all ALL PASS，新增四档IQ独立参考1,245,047项零失败。

| 指标 | 上轮单槽候选 | 本轮候选 | 变化 |
| --- | ---: | ---: | ---: |
| W2 IPC | 0.528463 | 0.532763 | +0.814% |
| W1 IPC | 0.498844 | 0.499840 | +0.200% |
| diagnose面积 µm² | 20,535.904 | 20,555.952 | +0.098% |
| diagnose频率 MHz | 401.25 | 403.31 | +0.512% |

诊断IPC×Fmax+1.330%，保留独立候选。相对main累计W2 IPC+2.041%、诊断IPC×Fmax+2.282%。
普通/统计版六项答案、周期一致，24个源码hash匹配；qsort实际绕过不支持项发射17,499次。
首条时序已转为a0源tag→PRF→ALU0→结果寄存器，D端2.419 ns，ROB控制链仍相邻。
候选仿真器build/lane1_select_w{1,2}/sim，报告和统计build/synth/lane1_select_candidate/。
本轮仅一次diagnose，无opt、未合main、未推送；main的456.12 MHz opt仍适用于原主线。
详见[ALU1候选选择实验](experiments/lane1-select.md)。

## ALU1提前唤醒试验（2026-10-25，不采纳）

标签ipc-lane1-early-wake-trial-20261025保留试验；工作分支feat/ipc-lane1-early-wake恢复8cbb580功能RTL。
W2 IPC0.532763→0.543730（+2.058%），W1 .499840→.507784（+1.589%）。
一次diagnose20,569.059 µm² /383.38 MHz，较403.31版面积+0.064%、频率-4.942%，W2 IPC×Fmax-2.985%，因此回退。
W1/W2各19/19、run_all ALL PASS，新增四档IQ参考1,245,951项通过，后端580/606项通过；
普通/统计版答案和周期一致，24个源码hash及7个库hash匹配。qsort/rsort实际提前接收25,602/82,375次。
新瓶颈ROB取消→LSU结果valid→CDB→IQ提前wake/选择→后端寄存器，D端2.553 ns。
试验源码、仿真器、报告和统计归档build/synth/lane1_early_candidate/，不覆盖默认main或403.31版报告。
恢复后仍采用W2/W1 IPC0.532763/0.499840、diagnose20,555.952 µm² /403.31 MHz的候选；main仍f4a0555。
恢复后24个输入hash与403.31报告匹配，新增后端回归580/606项通过；完整测试沿用同源8cbb580记录。
本轮无opt、未合main、未推送。详见[提前唤醒试验](experiments/lane1-early-wake.md)。

## 无争用计算结果提示（2026-10-25，独立IPC候选）

分支feat/ipc-uncontended-wake，标签ipc-uncontended-wake-20261025，基于6b341e3（功能同8cbb580）。
只有一个compute结果且R>=2时直接提示其tag，保证compute+至多一个load均获准；不经过CDB仲裁或当拍取消。
W2/W1 IPC **0.538263/0.504223**，较403.31版+1.032%/+0.877%。
diagnose **20,571.946 µm² /400.00 MHz**，面积+0.078%、频率-0.820%、诊断IPC×Fmax **+0.204%**。
仅作独立IPC组合候选，整体收益很小；403.31 MHz检查点继续保留，不据此合main或opt。
两档19/19、run_all重跑ALL PASS，后端586/612、IQ新增四档1,245,917、CDB69,833项通过。
普通/统计版答案和周期一致，24个源码及7个库hash核对一致，所有安全提示实际获准写回，missing_grant为0。
首条路径为PRF→ALU0→结果寄存器2.444 ns；qsort/rsort实际提前接收23,210/40,983次。
首次工具错误导致初次diag中断无report，保留interrupted目录；独立重启后完成一次diag。
仿真器build/uncontended_wake_w{1,2}/sim，报告/源码/统计build/synth/uncontended_wake_candidate/。
main仍f4a0555，默认main报告/仿真器及403.31版归档不改；本轮无opt、未合main、未推送。
详见[无争用提示实验](experiments/uncontended-wake.md)。

## 历史主线：ALU 乘法器共享（2026-10-23）

当时的main采用乘法器共享，检查点tag `alu-shared-mul-20261023`（bc795ae），现为历史回滚点。
上一版 RTL `21fba79` 保留在 `freq-alu-no-comb-div-20261023`，原 C2 与非访存
流水版分别保留为 `c2-area-baseline-20261023`、`freq-alupipe-baseline-20261023`。

| 版本 | W2 IPC | diagnose 面积 / MHz | opt 面积 / MHz |
| --- | ---: | ---: | ---: |
| 原 C2 `94eac37` | 0.6311 | 20,262.8 / 53.44 | 19,759.4 / 55.47 |
| 非访存流水 `b6c009c` | 0.6084 | 21,092.6 / 67.91 | 20,306.7 / 72.73 |
| 移除组合除法 `21fba79` | 0.6084 | 19,777.0 / 99.38 | 18,955.7 / 115.80 |
| 共享乘法器 | **0.6084** | **18,603.4 / 99.38** | **17,895.8 / 115.12** |

本轮 opt 面积 -5.6%，Fmax -0.6%，IPC 不变；以约 0.6% 的频率下降
换取约 1,059.9 µm² 的面积减少。面积低于 18k 约 104.2 µm²，但课程阶段 2
的 IPC 0.845 和 300 MHz 仍未达到，不能称为阶段通过。

W1/W2 correctness 各 19/19、`run_all` ALL PASS；六个 perf 周期数及两档全部
正确性周期数与前一版逐项相同。W1 IPC 0.5759。新增 ALU 独立参考对拍共
713,728 项，覆盖 `ENABLE_DIV=0/1`，已接入 `run_all`。

改动仅为 ALU 组合乘法共享及测试，不增加流水拍数、不改参数或访存路径。
后续先研究 `ROB → LSU → CDB → IQ → PRF → LSU/LSQ` 长路径；不要直接把
load/store 放入旧的 a0/a1 缓冲。优先做分析和方案设计，单次实验保持可回滚。
**验证策略：平时用 diagnose 筛选，积累到阶段检查点再跑 opt，避免频繁运行
约半小时的 opt；同一时间只运行一项综合。** 本轮已完成，不追加 opt。

详细结果和复现见 [乘法共享实验](experiments/alu-shared-mul.md)。
以下历史记录保留测量时点的数据与结论；当前主线状态以上方“当前main”为准。

> 数据来自本仓库 `make perf` / `make synth`。没有跑过的数字写“未验证”，
> 不把模块级吞吐当作课程 IPC。

## 完整核心

最终报告消融（相对 510.214 MHz 基线，均为独立实验）详见[实验结果](../final-report/results.md)。

本表只保留同时实测IPC、面积和频率的记录；W1兼容性及单独IPC结果见实验说明。
中间检查点保留历史测量值，已回退trial按原决定标注；合并前 main 为 5a1d8d6 的 diagnose 行；原 main-freq-age-matrix-20261025 的 opt 行为历史 main，独立候选单独标注。

| 日期 | commit / tag | 配置（W/ROB/PRF/RS/CDB/LSQ/I$） | IPC geomean | 面积 µm² | 频率 MHz | 备注 |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 2026-12-20 | **当前主线**，同源基线 `1d65d0a` | W2/32/64/8/2/16/1KB×2 + D$16KiB | **1.105023** | **32,602.282 (opt)** | **510.214 (opt)** | 恢复后核对 24 项综合输入，沿用同源 IPC 和 opt |
| 2026-12-20 | 回退前主线重测 `9a85b39` | W2/32/64/8/2/16/1KB×2 + D$16KiB | **1.105023** | **32,949.694 (opt)** | **490.187 (opt)** | 默认配置重新构建，六项 perf 与历史基线同周期 |
| 2026-11-05 | 历史基线 `main-freq-510-opt-20261105` / e66c027 | W2/32/64/8/2/16/1KB×2 + D$16KiB | **1.105023** | **32,602.282 (opt)** | **510.214 (opt)** | 合入时使用高性能配置 |
| 2026-10-18 | `0d6e07f` | W1/32/64/8/1/8/4KB×1 | 0.1689 | 17,204.622 (opt) | 64.48 | P1 单发射 + 无 D$ |
| 2026-10-21 | `a95a938` | W2/32/64/8/2/8/2KB×2 | 0.5507 | 24,288.346 (opt) | 56.08 | P2 双发射基线 |
| 2026-10-22 | `a95a938` | W2/32/64/8/2/8/2KB×2 | 0.5507 | 24,288.346 (opt) | 56.08 | 本机独立复核，与上一行一致 |
| 2026-10-22 | `a56cca6` | W2/32/64/8/2/8/2KB×2 | **0.6380** | **24,468.759 (opt)** | **56.72 (opt)** | store 地址预填；diag 25,134.890/53.96 |
| 2026-10-23 | `116cbb8` | W2/32/64/8/2/32/2KB×2 | **0.7295** | 28,444.463 (diag) | 54.27 (diag) | 默认 LSQ 32；IPC +14.3%，面积 +3.3k |
| 2026-10-23 | `1e99cc8` | W2/16/48/8/2/16/1KB×2 | **0.6311** | **19,759.374 (opt)** | **55.47 (opt)** | 流水化前 C2 面积档；diag 20,262.8/53.44 |
| 2026-10-23 | `fa8920f` | W2/16/48/8/2/16/1KB×2 | 0.6084 | 20,306.721 (opt) | 72.73 (opt) | 非访存发射流水化；diag 21,092.554/67.91 |
| 2026-10-23 | `21fba79` | W2/16/48/8/2/16/1KB×2 | **0.6084** | **18,955.695 (opt)** | **115.80 (opt)** | 上一检查点；关闭冗余组合除法；diag 19,777.030/99.38 |
| 2026-10-23 | `alu-shared-mul-20261023` | W2/16/48/8/2/16/1KB×2 | **0.6084** | **17,895.831 (opt)** | **115.12 (opt)** | 历史main（合并前基线）；共享乘法；diag 18,603.442/99.38 |
| 2026-10-23 | `freq-registered-wake-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5727** | **18,542.177 (diag)** | **107.56 (diag)** | 独立频率候选；opt 未运行 |
| 2026-10-23 | `freq-load-query-pipe-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5419** | **19,706.842 (diag)** | **156.31 (diag)** | load 查询分级检查点；opt 未运行 |
| 2026-10-23 | `freq-lsq-snapshot-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **20,093.751 (diag)** | **190.80 (diag)** | LSQ 快照候选；opt 未运行 |
| 2026-10-23 | `freq-iq-tree-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **20,057.360 (diag)** | **197.11 (diag)** | IQ 双候选树；opt 未运行 |
| 2026-10-23 | `freq-lsu-tree-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **19,980.042 (diag)** | **232.04 (diag)** | LSU 最老选择树；opt 未运行 |
| 2026-10-23 | `freq-store-tree-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **19,952.559 (diag)** | **240.60 (diag)** | store 排空选择树；opt 未运行 |
| 2026-10-23 | `freq-dispatch-buffer-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **20,103.272 (diag)** | **251.29 (diag)** | 双槽dispatch；opt未运行 |
| 2026-10-23 | `freq-iq-late-squash-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **20,162.350 (diag)** | **261.69 (diag)** | IQ末端取消；opt未运行 |
| 2026-10-23 | `freq-bpu-training-20261023` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **20,170.865 (diag)** | **263.10 (diag)** | BPU训练寄存；仅+0.54%，独立实验，opt未运行 |
| 2026-10-24 | `freq-dispatch-seq-20261024` | W2/16/48/8/2/16/1KB×2 | **0.5274** | **20,231.241 (diag)** | **279.78 (diag)** | 接收时预分配年龄；opt未运行 |
| 2026-10-24 | `freq-frontend-response-20261024` | W2/16/48/8/2/16/1KB×2 | **0.5196** | **20,397.453 (diag)** | **284.44 (diag)** | 前端响应队列；整体收益仅+0.16%，opt未运行 |
| 2026-10-24 | 本轮无响应队列对照（已撤回） | W2/16/48/8/2/16/1KB×2 | 0.5272 | 20,261.932 (diag) | 262.23 (diag) | 同一LSQ修改、保留容量修复；见本轮实验说明 |
| 2026-10-24 | `freq-lsq-registered-alloc-20261024` | W2/16/48/8/2/16/1KB×2 | **0.5195** | **20,389.871 (diag)** | **290.50 (diag)** | LSQ寄存占用＋响应队列；opt未运行 |
| 2026-10-24 | `freq-lsu-address-prefix-trial-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5195 | 20,442.024 (diag) | 290.83 (diag) | 已回退；仅+0.114%，保留新增测试，opt未运行 |
| 2026-10-24 | `freq-seq-count-pipe-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5195 | 20,441.659 (diag) | 293.07 (diag) | 接收数量寄存＋地址进位组合；小收益，独立检查点、无opt |
| 2026-10-24 | `freq-icache-read-address-20261024` | W2/16/48/8/2/16/1KB×2 | **0.5195** | **20,437.314 (diag)** | **300.03 (diag)** | 地址预选择；无周期损失，诊断值贴近300线、无opt |
| 2026-10-24 | `freq-icache-local-read-trial-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5195 | 20,437.519 (diag) | 300.29 (diag) | 本地预读trial；仅+0.088%，待组合评估，无opt |
| 2026-10-24 | `freq-frontend-response-capacity-20261024` | W2/16/48/8/2/16/1KB×2 | **0.5221** | **20,441.849 (diag)** | **322.42 (diag)** | 本地预读＋响应容量解耦；对300.03版W2吞吐+8.01%，无opt |
| 2026-10-24 | `freq-iq-tag-tree-trial-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5221 | 20,431.512 (diag) | 318.90 (diag) | 已回退；IPC不变、频率-1.09%，保留322.42版；无opt |
| 2026-10-24 | `freq-r1-branch-payload-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5221 | 20,430.433 (diag) | 322.52 (diag) | 四轮1：数据提前输出，中间对照；无opt |
| 2026-10-24 | `freq-r2-iq-combined-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5221 | 20,426.671 (diag) | 340.77 (diag) | 四轮2：branch payload＋IQ tag树，保留；无opt |
| 2026-10-24 | `freq-r3-age-matrix-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5221 | 20,505.024 (diag) | 402.36 (diag) | 四轮3：IQ年龄关系寄存；同源opt见末行 |
| 2026-10-24 | `freq-r4-cdb-parallel-trial-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5221 | 20,482.585 (diag) | 385.25 (diag) | 四轮4：频率-4.25%，回退至402.36版；无opt |
| 2026-10-24 | `freq-rob-completion-match-trial-20261024` | W2/16/48/8/2/16/1KB×2 | 0.5221 | 20,487.732 (diag) | 404.26 (diag) | 单项+0.474%，按小收益准则回退402.36；无opt |
| 2026-10-24 | `freq-age-matrix-opt-20261024` / `main-freq-age-matrix-20261025` | W2/16/48/8/2/16/1KB×2 | 0.5221 | 19,808.712 (opt) | 456.12 (opt) | 历史main f4a0555；2026-10-25合入，同源ba7ceb6；较diag面积-3.40%、频率+13.36% |
| 2026-10-25 | `ipc-rob-single-slot-20261025` | W2/16/48/8/2/16/1KB×2 | 0.5285 | 20,535.904 (diag) | 401.25 (diag) | 独立IPC候选；IPC+1.217%、频率-0.274%、面积+0.151%；未合main、无opt |
| 2026-10-25 | `ipc-lane1-select-20261025` | W2/16/48/8/2/16/1KB×2 | 0.5328 | 20,555.952 (diag) | 403.31 (diag) | ALU1按执行能力选择；较单槽候选IPC+0.814%、频率+0.512%、面积+0.098%；未合main、无opt |
| 2026-10-25 | `ipc-lane1-early-wake-trial-20261025` | W2/16/48/8/2/16/1KB×2 | 0.5437 | 20,569.059 (diag) | 383.38 (diag) | 不采纳，恢复403.31版；IPC+2.058%、频率-4.942%、IPC×Fmax-2.985%；无opt |
| 2026-10-25 | `ipc-uncontended-wake-20261025` | W2/16/48/8/2/16/1KB×2 | 0.5383 | 20,571.946 (diag) | 400.00 (diag) | 独立IPC组合候选；较403.31版IPC+1.032%、频率-0.820%、面积+0.078%、IPC×Fmax+0.204%；无opt |
| 2026-10-25 | `1d142db` + rob32_prf64宏覆盖 | W2/32/64/8/2/16/1KB×2 | 0.6076 | 23,406.633 (diag) | 351.05 (diag) | 参数对照；较原参数IPC+12.889%、面积+13.779%、频率-12.239%、IPC×Fmax-0.927%；默认不改、无opt |
| 2026-10-25 | `1d142db` + rob32_lsq32宏覆盖 | W2/32/64/8/2/32/1KB×2 | 0.6205 | 27,459.844 (diag) | 356.67 (diag) | 参数对照；较原参数IPC+15.284%、面积+33.482%、频率-10.832%、IPC×Fmax+2.796%；默认不改、无opt |
| 2026-10-25 | `1d142db` + window32宏覆盖 | W2/32/64/16/2/32/1KB×2 | 0.6394 | 29,817.241 (diag) | 347.71 (diag) | 参数对照；较原参数IPC+18.790%、面积+44.941%、频率-13.073%、IPC×Fmax+3.260%；默认不改、无opt |
| 2026-10-25 | `freq-rob32-fixed-match-trial-20261025` | W2/32/64/8/2/16/1KB×2 | 0.6076 | 23,429.641 (diag) | 376.47 (diag) | 独立trial；较原32频率+7.243%、面积+0.098%；较旧16 IPC×Fmax+6.248%；未全达验收目标、默认不改、无opt |
| 2026-10-25 | `area-rob-rat-tree-20261025` | W2/32/64/8/2/16/1KB×2 | 0.6076 | 23,281.158 (diag) | 376.47 (diag) | 恢复RAT选择树；较9747662面积-0.634%，频率和IPC不变；独立保留，默认不改、无opt |
| 2026-10-25 | `area-rob-recovery-masks-20261025` | W2/32/64/8/2/16/1KB×2 | 0.6076 | 22,878.356 (diag) | 375.23 (diag) | 固定槽恢复网络；面积-1.730%，频率-0.330%，单位面积吞吐+1.425%；独立候选 |
| 2026-10-25 | `ipc-load-response-bypass-20261025` | W2/32/64/8/2/16/1KB×2 | 0.6212 | 22,865.599 (diag) | 368.08 (diag) | load响应直通；IPC+2.236%、Fmax-1.905%、IPC×Fmax+0.288%；独立候选 |
| 2026-10-25 | `freq-rob-branch-match-20261025` | W2/32/64/8/2/16/1KB×2 | 0.6212 | 22,903.492 (diag) | 393.39 (diag) | 固定槽分支查找；IPC不变、Fmax+6.877%、面积+0.166%；小时累计IPC×Fmax+7.185% |
| 2026-10-26 | `dcache-64b-trial-20261026` | W2/32/64/8/2/16/1KB×2 + D$64B/2way | 0.6541 | 23,800.891 (diag) | 329.47 (diag) | 独立trial；IPC+5.292%、频率−16.248%、吞吐−11.816%；默认关闭，不升级 |
| 2026-10-26 | `f5df7fa` | W2/32/64/8/2/16/1KB×2 + D$64B/2way | 0.6432 | 23,753.273 (diag) | 353.59 (diag) | 缓存配置寄存MD响应；吞吐较ba7f−6.936%，独立trial不升级 |
| 2026-10-26 | `41b206e` | W2/32/64/8/2/16/1KB×2 + D$64B/2way | 0.6543 | 23,813.401 (diag) | 377.30 (diag) | 排空维护payload寄存+恢复MD直通；较ba7f吞吐+1.011%，面积效率仍降，独立实验 |
| 2026-10-26 | `521fcc7` | W2/32/64/8/2/16/1KB×2 + D$64B/2way | 0.6683 | 23,875.147 (diag) | 375.92 (diag) | 空闲查询提前接收；较ba7f IPC+7.574%、吞吐+2.795%、面积效率−1.388%；独立候选 |
| 2026-10-26 | `faa8c87` / PRF64 | W2/32/64/8/2/16/1KB×2 + D$64B/2way | 0.6683 | 23,875.147 (diag) | 375.37 (diag) | 派发接收修复；吞吐较ba7f+2.644%，保留正确性修复与PRF64 |
| 2026-10-26 | `faa8c87` / PRF56宏覆盖 | W2/32/56/8/2/16/1KB×2 + D$64B/2way | 0.6677 | 23,775.303 (diag) | 367.29 (diag) | 较PRF64面积仅−0.418%、频率−2.152%；不采用 |
| 2026-10-26 | `faa8c87` / D$32B宏覆盖 | W2/32/64/8/2/16/1KB×2 + D$32B/2way | 0.6592 | 23,459.209 (diag) | 383.95 (diag) | 较64B面积−1.742%、吞吐+0.905%、面积效率+2.694%；组合x0修复前容量对照 |
| 2026-10-26 | `04eee15` / D$32B宏覆盖 | W2/32/64/8/2/16/1KB×2 + D$32B/2way | 0.6594 | 23,449.324 (diag) | 385.83 (diag) | 历史独立候选；x0旁路修复；较原64B面积−1.784%、吞吐+1.424%、面积效率+3.265% |
| 2026-10-26 | `cache32-zero-opt-20261026` / 生产`04eee15` | W2/32/64/8/2/16/1KB×2 + D$32B/2way | 0.6594 | 22,315.189 (opt) | 417.62 (opt) | 历史独立候选正式opt；较当时main面积+12.653%、频率−8.442%、吞吐+15.634%、面积效率+2.646%；未合main |
| 2026-10-26 | `5a1d8d6` / `main-correctness-20261026` | W2/16/48/8/2/16/1KB×2，无D$ | 0.522151 | 20,443.919 (diag) | 384.673 (diag) | 合并前main；独立正确性修复；默认容量不变 |
| 2026-10-27 | `76b5bd6` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.800195 | 34,634.493 (diag) | 380.811 (diag) | 保留检查点；后端停顿时预取 |
| 2026-10-27 | `c4a6d8e` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.816384 | 34,614.474 (diag) | 380.811 (diag) | 保留检查点；前端响应直通 |
| 2026-10-27 | `54deae2` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.838939 | 34,800.705 (diag) | 380.811 (diag) | 保留检查点；空译码队列直通 |
| 2026-10-27 | `90817b4` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.838939 | 34,831.162 (diag) | 404.104 (diag) | 保留检查点；LSQ store payload 选择 |
| 2026-10-27 | `5b7e67d` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.866317 | 34,927.798 (diag) | 404.583 (diag) | 保留检查点；查询提前接收与安全唤醒 |
| 2026-10-27 | `9834700` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.877392 | 34,927.857 (diag) | 403.308 (diag) | 保留检查点；不同数据字 bank 并行 |
| 2026-10-27 | `6ec4ad4` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.898595 | 34,944.178 (diag) | 403.308 (diag) | 保留检查点；指令按地址奇偶分 bank |
| 2026-10-27 | `079ea96` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.927753 | 35,011.859 (diag) | 403.308 (diag) | 保留检查点；隔离访存 payload 与控制唤醒 |
| 2026-10-27 | `3e74535` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.967901 | 35,228.009 (diag) | 400.313 (diag) | 保留检查点；共享指令补行缓冲 |
| 2026-10-28 | `cc904d2` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 0.994178 | 35,445.659 (diag) | 397.516 (diag) | 保留检查点；store 数据捕获与提交环形队列 |
| 2026-10-28 | `7d0bce5` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.020347 | 35,450.704 (diag) | 397.516 (diag) | 保留检查点；I-cache 命中提前返回 |
| 2026-10-28 | `d1faa42` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.032043 | 35,487.037 (diag) | 397.361 (diag) | 保留检查点；隔离 CDB 提示与 ALU 快速派发 |
| 2026-10-28 | `aa6fdda` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.043669 | 35,175.783 (diag) | 398.599 (diag) | 前一保留；精简 AXI 队列与快速派发组合 |
| 2026-10-28 | `ipc-local-history1-rows-trial-20261028` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.057507 | 35,072.221 (diag) | 389.798 (diag) | 1位局部历史；吞吐下降0.911%，不采用 |
| 2026-10-28 | `ipc-lsq-pairwise-age-trial-20261028` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.060154 | 35,397.108 (diag) | 376.748 (diag) | LSQ年龄关系；吞吐下降3.989%，不采用 |
| 2026-10-28 | `8692d3a` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.060154 | 35,412.752 (diag) | 392.638 (diag) | 3位局部历史；按IPC优先保留 |
| 2026-10-28 | `ipc-iq-reuse-base-forward-trial-20261028` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.090461 | 35,391.801 (diag) | 299.328 (diag) | IQ同拍复用＋基址旁路；299.33MHz，不采用 |
| 2026-10-28 | `ipc-memory-base-forward-20261028` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.082409 | 35,316.830 (diag) | 370.076 (diag) | 通道分工＋基址旁路；生产关闭同拍IQ复用，窗口起点 |
| 2026-10-29 | `ipc-iq16-no-reuse-trial-20261029` | W2/32/64/16/2/16/1KB×2 + D$16KiB | 1.102877 | 37,973.481 (diag) | 359.930 (diag) | 同源IQ16容量对照；IPC+1.891%、吞吐-0.902%；不改默认 |
| 2026-10-29 | [冻结v90源码](../build/three_hour_20261027/ipc_direct_simple_alu1_v90/inputs/verilog/backend_ooo.sv) | W2/32/64/16/2/16/1KB×2 + D$16KiB | 1.111330 | 38,027.485 (diag) | 202.612 (diag) | 直接执行负对照；W2整核19/19；吞吐-43.788%，未采用 |
| 2026-10-29 | [冻结v95](../build/three_hour_20261027/ipc_execution_lookahead_v95/verification.json) | W2/32/64/16/2/16/1KB×2 + D$16KiB | 1.107322 | 37,953.871 (diag) | 342.017 (diag) | 单执行源提前调度；仅高W2整核19/19；诊断面积超筛选线 |
| 2026-10-29 | [冻结v96](../build/three_hour_20261027/ipc_dual_execution_lookahead_v96/verification.json) | W2/32/64/16/2/16/1KB×2 + D$16KiB | 1.118945 | 37,866.493 (diag) | 343.279 (diag) | 双执行源提前调度；三组19/19、专项通过；诊断面积超筛选线 |
| 2026-10-29 | `ipc-tier3-diagnose-iq8-20261029` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,373.386 (diag) | 358.418 (diag) | 诊断达标回退检查点；三组各19/19、完整单测ALL PASS |
| 2026-10-29 | [冻结v102](../build/three_hour_20261027/ipc_alu1_oldest_safe_v102/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.103924 | 35,450.456 (diag) | 350.445 (diag) | 三项冒烟、六项普通/统计对照通过；350.445MHz，未采用 |
| 2026-10-29 | [冻结v103](../build/three_hour_20261027/ipc_raw_memory_hint_v103/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,438.748 (diag) | 357.667 (diag) | 三项冒烟、六项普通/统计对照通过；无完整回归结论，未采用 |
| 2026-10-29 | [冻结v104](../build/three_hour_20261027/ipc_compact_raw_hint_v104/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,410.696 (diag) | 369.809 (diag) | 三组各19/19；单测曾因测试包装器漏接新输出而编译中止，后由v110修正 |
| 2026-10-29 | [冻结v105](../build/three_hour_20261027/ipc_direct_memory_hint_v105/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,434.039 (diag) | 358.920 (diag) | 三项冒烟、六项普通/统计对照通过；频率低于v104，未采用 |
| 2026-10-29 | `ipc-tier3-raw-hint-20261029` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,388.855 (diag) | 376.056 (diag) | 提频回退检查点；三组各19/19、完整单测ALL PASS |
| 2026-10-29 | [冻结v108](../build/three_hour_20261027/ipc_registered_memory_safe_v108/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.104185 | 35,381.595 (diag) | 362.735 (diag) | 三组各19/19；负收益后中止全套单测，不采用 |
| 2026-10-29 | `ipc-tier3-class-priority-20261029` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,412.183 (diag) | 384.240 (diag) | 当前诊断达标保留；三组19/19；改动IQ/后端专项重跑，未改模块复用v110全套 |
| 2026-10-29 | `ipc-tier3-opt-20261029` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,240.214 (opt) | 420.361 (opt) | 当前opt保留；同源三组19/19，23非配置Git源码及24输入核验 |
| 2026-10-29 | [冻结v112寄存访存提示](../build/three_hour_20261027/freq_registered_memory_owner_v112/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,443.166 (diag) | 375.092 (diag) | 两小时提频对照；高W219/19；最终以opt判断 |
| 2026-10-29 | [冻结v113恢复计数平衡树](../build/three_hour_20261027/freq_balanced_recovery_count_v113/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,377.760 (diag) | 393.846 (diag) | 三项冒烟、六perf及恢复计数专项；完整回归见组合v115；最终以opt判断 |
| 2026-10-29 | [冻结v114寄存提示加恢复树](../build/three_hour_20261027/freq_owner_and_recovery_tree_v114/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,388.841 (diag) | 368.478 (diag) | 两小时提频对照；高W219/19；最终以opt判断 |
| 2026-10-29 | [冻结v115恢复树加快照使能](../build/three_hour_20261027/freq_recovery_tree_snapshot_v115/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,380.763 (diag) | 394.605 (diag) | 两小时提频对照；高W219/19；最终以opt判断 |
| 2026-10-29 | [冻结v117控制旁路独立提示](../build/three_hour_20261027/freq_uncancelled_control_hint_v117/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,332.999 (diag) | 383.234 (diag) | 两小时提频对照；高W2 19/19；最终以opt判断 |
| 2026-10-29 | [冻结v118取消过滤复用](../build/three_hour_20261027/freq_qualified_lsu_issue_v118/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,472.822 (diag) | 383.664 (diag) | 第二窗口提频对照；高W2 19/19；最终以opt判断 |
| 2026-10-29 | [冻结v120快照元数据预采样](../build/three_hour_20261027/freq_snapshot_metadata_ready_v120/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,398.230 (diag) | 384.962 (diag) | 第二窗口提频对照；高W2 19/19；最终以opt判断 |
| 2026-10-29 | [冻结v121分支年龄直传](../build/three_hour_20261027/freq_direct_squash_sequence_v121/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,683.548 (diag) | 397.670 (diag) | 第二窗口提频对照；高W2 19/19；最终以opt判断 |
| 2026-10-29 | [冻结v122并行生产者标签比较](../build/three_hour_20261027/freq_parallel_issue_tag_match_v122/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 35,336.630 (diag) | 390.244 (diag) | 第二窗口提频对照；高W2 19/19；最终以opt判断 |
| 2026-10-29 | [冻结v125无符号Booth加伪Wallace](../build/three_hour_20261027/freq_booth_wallace_multiplier_v125/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,561.630 (diag) | 393.543 (diag) | 第二窗口提频对照；高W2 19/19；最终以opt判断 |
| 2026-10-29 | `freq-booth-wallace-opt-20261029` | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 33,292.528 (opt) | 413.570 (opt) | Booth最终综合候选；来源40ec8b8；三套19/19；未改模块复用v121完整单测 |
| 2026-10-29 | [冻结v127两位分组地址加法](../build/three_hour_20261027/freq_booth_agu2_v127/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,466.437 (diag) | 350.685 (diag) | 第二窗口提频对照；三项冒烟与六perf；高W2/W1各14项、默认19项通过；频率负收益停止余项，不采用 |
| 2026-10-30 | [冻结v128 仲裁相位独热寄存](../build/three_hour_20261027/freq_onehot_phase_hint_v128/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,462.384 (diag) | 388.910 (diag) | 三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；三小时控制链试验，保留决定见窗口记录 |
| 2026-10-30 | [冻结v129 相位无关访存提示](../build/three_hour_20261027/freq_phase_free_memory_hint_v129/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,468.493 (diag) | 409.273 (diag) | 三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；三小时控制链试验，保留决定见窗口记录 |
| 2026-10-30 | [冻结v130 LSQ年龄关系快照](../build/three_hour_20261027/freq_lsq_age_snapshot_v130/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,534.292 (diag) | 413.070 (diag) | 三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；三小时控制链试验，保留决定见窗口记录 |
| 2026-10-30 | [冻结v132 LSQ固定槽位数据写入](../build/three_hour_20261027/freq_lsq_static_payload_v132/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,553.217 (diag) | 409.109 (diag) | 三项冒烟和六perf通过；高W2 19/19；频率−0.959%、面积+0.055%；不采用；三小时控制链试验，保留决定见窗口记录 |
| 2026-10-30 | `freq-lsq-metadata-opt-20261030` / ae8a945 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 33,346.431 (opt) | 476.723 (opt) | 已合本地main；同源三套各19/19；派发/x0合并回归通过；额外全套复跑中断；opt检查点保留 |
| 2026-10-30 | [冻结v137 PRF并行读选择](../build/three_hour_20261027/freq_prf_read_postopt_v137/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,177.972 (diag) | 421.226 (diag) | 三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；三套19/19；独立诊断检查点，main与opt标签保留；一小时提频试验，保留决定见窗口记录 |
| 2026-10-30 | [冻结v138 乘法末级分组进位](../build/three_hour_20261027/freq_mul_final_prefix_v138/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,563.759 (diag) | 416.768 (diag) | 三套配置各19/19，六perf与统计版同周期；改动模块专项通过，未改模块复用已记录全套结果；总体诊断频率／面积无收益，未采用；ALU1相关路径2.294→2.020ns，保留组合候选；一小时提频试验，保留决定见窗口记录 |
| 2026-10-30 | `freq-prf-predecode-opt-20261030` / e1eca9e | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,862.550 (opt) | 493.494 (opt) | 同源三套各19/19；普通／预译码PRF与两宽后端专项通过；未改模块复用已有全套；独立opt检查点，main未改 |
| 2026-10-31 | `freq-twohour-best-opt-20261030` / 4fbcd61 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,618.699 (opt) | 487.619 (opt) | 预译码加乘法末级分组进位；同源三套各19/19；模块专项及同源复用通过；独立opt检查点，main未改 |
| 2026-10-30 | [冻结v142 Booth稀疏符号扩展](../build/three_hour_20261027/freq_booth_sparse_sign_v142/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,133.022 (diag) | 420.880 (diag) | 三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；相对预译码基线频率-0.411%、面积-0.150%；暂不采用；两小时提频试验 |
| 2026-10-30 | [冻结v146 IQ载入提示双路预选](../build/three_hour_20261027/freq_iq_split_load_hint_v146/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,146.042 (diag) | 416.599 (diag) | 三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；整体频率下降1.424%，暂不采用；组合候选继续；两小时提频试验 |
| 2026-10-30 | [冻结v147 IQ预选加乘法末级分组进位](../build/three_hour_20261027/freq_iq_mul_combined_v147/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,157.531 (diag) | 415.079 (diag) | 三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；整核频率下降1.784%，暂不采用；两小时提频试验 |
| 2026-10-30 | [冻结v150 IQ访存类型位独热选择](../build/three_hour_20261027/freq_iq_onehot_types_v150/verification.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,181.631 (diag) | 418.643 (diag) | 三套配置各19/19，普通／统计版同周期；改动模块专项通过，未改模块复用已有结果；三套19/19；独立IQ普通／load提示12组及IW3兼容检查通过；等待组合对照；两小时提频试验 |
| 2026-11-04 | [冻结 结果数据独立采样](../build/three_hour_20261027/freq_payload_capture_r1_20261104/verification.json) / 195e5a6 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,198.092 (diag) | 425.426 (diag) | 三套新跑各19/19、六perf同周期、后端专项通过；同源统计复用；保留决定见本轮记录 |
| 2026-11-04 | `freq-result-sampling-prefix-opt-20261104` / 1073e20 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,742.775 (opt) | 493.256 (opt) | 同源三套新跑各19/19、模块专项通过；一次opt核验完成，main未改；频率未超过main，不升级已确认频率基线；试验源码和opt结果独立保留 |
| 2026-11-04 | [冻结 CDB保证提示局部独热相位](../build/three_hour_20261027/freq_qualified_hint_phase_r1_20261104/verification.json) / 26b376c | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,154.148 (diag) | 423.140 (diag) | 高W2 19/19、六perf同周期；模块专项覆盖见本轮记录；仅diag，未opt |
| 2026-11-04 | [冻结 CDB双口并行仲裁](../build/three_hour_20261027/freq_parallel_cdb_r2_20261104/verification.json) / 2bc4111 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,151.436 (diag) | 424.896 (diag) | 高W2 19/19、六perf同周期；模块专项覆盖见本轮记录；仅diag，未opt |
| 2026-11-04 | [冻结 lane1缓冲及PRF预译码提前采样](../build/three_hour_20261027/freq_buffer_capture_r3_20261104/verification.json) / da1e8eb | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,195.730 (diag) | 423.666 (diag) | 三套新跑各19/19、六perf同周期；后端专项通过；仅diag，未opt |
| 2026-11-05 | `freq-sparse-prefix-b1-opt-20261105` / 4513db0 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,923.669 (opt) | 492.544 (opt) | 同源三套各19/19、六perf同周期；模块专项通过；独立opt补测，main未改 |
| 2026-11-05 | `freq-prf-banked-b2-opt-20261105` / de2dd78 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,850.973 (opt) | 499.512 (opt) | 同源高W2 19/19；PRF六组专项、六perf同周期；模块专项通过；独立opt补测，main未改 |
| 2026-11-04 | [冻结 LSQ查询比较分别寄存](../build/three_hour_20261027/freq_lsq_split_compare_b3_20261104/verification.json) / 6f644bd | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,277.101 (diag) | 419.328 (diag) | 高W2 19/19、六perf同周期、模块专项覆盖见窗口记录；仅diag，未opt |
| 2026-11-05 | `freq-seven-rounds-best-opt-20261104` / 9c5240c | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,839.017 (opt) | 458.166 (opt) | 同源三套各19/19、六perf同周期；改动模块专项通过；一次opt核验完成，main未改 |
| 2026-11-04 | [冻结 LSQ空闲槽年龄关系预更新](../build/three_hour_20261027/freq_lsq_eager_age_b5_combo_20261104/verification.json) / b42c869 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,298.563 (diag) | 430.976 (diag) | 高W2 19/19、六perf同周期、模块专项覆盖见窗口记录；仅diag，未opt |
| 2026-11-04 | [冻结 LSQ省去无效载荷清零](../build/three_hour_20261027/freq_lsq_data_owner_b6_combo_20261104/verification.json) / ab51de2 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,292.294 (diag) | 427.736 (diag) | 高W2 19/19、六perf同周期、模块专项覆盖见窗口记录；仅diag，未opt |
| 2026-11-04 | [冻结 LSQ空闲槽序号预填充](../build/three_hour_20261027/freq_lsq_seq_preload_b7_combo_20261104/verification.json) / c0aba5b | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 34,363.517 (diag) | 430.252 (diag) | 三套新跑各19/19、六perf同周期、模块专项见窗口记录；仅diag，未opt |
| 2026-11-05 | `freq-opt500-c1-opt-20261105` / 4a1b267 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,856.076 (opt) | 490.187 (opt) | 三套新跑各19/19、六perf同周期；LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-opt500-r1301-a-opt-20261105` / 2459e0c | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,797.727 (opt) | 499.269 (opt) | 三套新跑各19/19、六perf同周期；LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-opt500-r1301-b-opt-20261105` / 3968f33 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,707.025 (opt) | 492.071 (opt) | 三套新跑各19/19、六perf同周期；LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-opt500-r1301-phase-opt-20261105` / 6a71b8b | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,635.072 (opt) | 483.247 (opt) | 三套新跑各19/19、六perf同周期；LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-opt500-r1301-inverse-opt-20261105` / b5d1d68 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,898.577 (opt) | 472.979 (opt) | 三套新跑各19/19、六perf同周期；LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-query-four-r1-opt-20261105` / f13ee70 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,671.814 (opt) | 498.297 (opt) | 三套新跑各19/19、六perf同周期；LSU／LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-query-four-r2-opt-20261105` / ee1fdba | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,850.346 (opt) | 484.619 (opt) | 三套新跑各19/19、六perf同周期；LSU／LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-query-four-r3-opt-20261105` / 74abb00 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,839.134 (opt) | 487.387 (opt) | 三套新跑各19/19、六perf同周期；LSU／LSQ／后端专项通过；仅opt |
| 2026-11-05 | `freq-query-four-r4-opt-20261105` / 0c9c1b6 | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,602.282 (opt) | 510.214 (opt) | 三套新跑各19/19、六perf同周期；LSU／LSQ／后端专项通过；仅opt |
| 2026-12-12 | [最终报告消融：撤掉 PRF 分组读口](../final-report/results/ablation/prf-unbanked.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,636.006 (opt) | 494.925 (opt) | 独立消融，高 W2 19/19、六 perf 和改动模块专项通过 |
| 2026-12-12 | [最终报告消融：撤掉乘法末级前缀进位](../final-report/results/ablation/mul-plain-add.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.105023 | 32,630.465 (opt) | 483.019 (opt) | 独立消融，高 W2 19/19、六 perf 和改动模块专项通过 |
| 2026-12-12 | [最终报告消融：关闭派发直通 ALU](../final-report/results/ablation/dispatch-no-alu-bypass.json) | W2/32/64/8/2/16/1KB×2 + D$16KiB | 1.104179 | 32,703.336 (opt) | 499.025 (opt) | 独立消融，高 W2 19/19、六 perf 和改动模块专项通过 |

P2 基线 opt 综合：comb 16,361.326、seq 5,648.117、SRAM 2,278.903 µm²，
min period 17.8320 ns（目标 2 ns，WNS −15.8320 ns）。diagnose 为 25,025.438 µm²、
53.93 MHz、18.5430 ns。

历史检查点（`ab00273`，tag `p2-perf-prefill`）opt 综合：
comb 16,539.406、seq 5,650.450、SRAM 2,278.903 µm²，总面积
**24,468.759 µm²**，min period **17.6318 ns**，Fmax **56.72 MHz**，
WNS **−15.6312 ns**。相对 P2 opt：面积 +180.413 µm²（+0.74%），
Fmax +0.64 MHz，WNS 改善 0.2001 ns。

> **2026-10-22 策略**：先做频率流水化、面积参数收缩和分支预测
> （gshare 需 GHR 快照 + RAS）；D-Cache 暂缓，只有在计数器证明 load
> stall 主导且面积预算允许时再做小型非阻塞 D$。

## 分 benchmark（W=2，P2 基线 `a95a938`）

| benchmark | instructions | cycles | IPC |
| --- | ---: | ---: | ---: |
| perf_median | 6,961 | 14,513 | 0.4796 |
| perf_multiply | 21,722 | 20,237 | 1.0734 |
| perf_qsort | 139,900 | 315,417 | 0.4435 |
| perf_rsort | 195,719 | 369,323 | 0.5299 |
| perf_towers | 5,278 | 14,558 | 0.3625 |
| perf_vvadd | 4,524 | 7,119 | 0.6355 |
| **GEOMEAN** |  |  | **0.5507** |

## 分 benchmark（W=2，store 地址预填 `a56cca6`）

| benchmark | instructions | cycles | IPC | 相对基线 |
| --- | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 14,014 | 0.4967 | +3.6% |
| perf_multiply | 21,722 | 20,237 | 1.0734 | 0.0% |
| perf_qsort | 139,900 | 279,088 | 0.5013 | +13.0% |
| perf_rsort | 195,719 | 258,690 | 0.7566 | +42.8% |
| perf_towers | 5,278 | 13,411 | 0.3936 | +8.6% |
| perf_vvadd | 4,524 | 5,337 | 0.8477 | +33.4% |
| **GEOMEAN** |  |  | **0.6380** | **+15.9%** |

## 分 benchmark（W=2，默认 LSQ32 `116cbb8`）

| benchmark | instructions | cycles | IPC |
| --- | ---: | ---: | ---: |
| perf_median | 6,961 | 14,016 | 0.4966 |
| perf_multiply | 21,722 | 20,237 | 1.0734 |
| perf_qsort | 139,900 | 274,329 | 0.5100 |
| perf_rsort | 195,719 | 227,001 | 0.8622 |
| perf_towers | 5,278 | 9,398 | 0.5616 |
| perf_vvadd | 4,524 | 3,952 | 1.1447 |
| **GEOMEAN** |  |  | **0.7295** |

LSQ 深度扫描：

| LSQ | IPC geomean | 备注 |
| ---: | ---: | --- |
| 8 | 0.6380 | 原默认 |
| 16 | 0.7176 | +12.5% |
| 32 | **0.7295** | +14.3%，towers 继续受益 |
| 64 | 0.7295 | 与 32 相同，已饱和 |

当时结论：LSQ32是该阶段的性能默认，LSQ64无额外收益；当前main已采用后续C2配置的LSQ16。

LSQ32 的 diagnose 代价：

| 指标 | LSQ8（`ab00273`） | LSQ32（`116cbb8`） | 变化 |
| --- | ---: | ---: | ---: |
| IPC geomean | 0.6380 | **0.7295** | +14.3% |
| diagnose 面积 | 25,134.9 µm² | 28,444.5 µm² | +3,309.6 µm² |
| diagnose Fmax | 53.96 MHz | 54.27 MHz | +0.31 MHz |
| 关键路径 | ROB → backend | ROB → backend | 未变 |
| `u_lsq` 面积 | 1,087.3 µm² | 4,464.1 µm² | +3,376.8 µm² |

面积几乎全部来自 LSQ 表项；如果后续优先面积，可回退 LSQ16（IPC 0.7176，
面积约少 2.2k）或 LSQ8。

## 默认切回 C2 面积档（`1e99cc8`）

2026-10-23 决策：频率/面积优先，默认配置从 LSQ32 性能档切回 C2：

```text
W=2 / ROB16 / PRF48 / RS8 / CDB2 / LSQ16 / I$1KB×2 / BTB32 / BHT128
```

| 指标 | LSQ32 性能档 | C2 面积档 |
| --- | ---: | ---: |
| W=2 IPC | 0.7295 | **0.6311** |
| W=1 IPC | 0.6336 | 0.5940 |
| diagnose 面积 | 28,444.5 µm² | **20,262.8 µm²** |
| diagnose Fmax | 54.27 MHz | 53.44 MHz |
| **opt 面积** | 28,444.5 µm²（diag） | **19,759.4 µm²** |
| **opt Fmax** | 54.27 MHz（diag） | **55.47 MHz** |
| W=2/W=1 correctness | 19/19 | 19/19 |
| `run_all` | ALL PASS | ALL PASS |

C2 opt 明细：comb 14,051.971、seq 4,546.452、SRAM 1,160.951 µm²。
距阶段 2 的 18k 面积还差 **1,759 µm²（8.9%）**。主要可砍模块（diagnose）：
双 ALU 各 1,856、ROB 2,685、PRF 2,135、LSQ16 2,254、IQ 1,545、BPU
1,662、双 I$ 各 887。单纯缩小 BPU/I$ 不足以到 18k；若动 LSQ/ROB/第二
ALU，必须先确认 IPC 不低于 0.60。

### tournament gshare（未入默认）

分支 `feat/gshare-snapshot`（`9666237`）实现了本地 BHT + gshare + choice
的 tournament predictor，并把 GHR 快照沿 frontend→rename→ROB 保存。

| 指标 | LSQ32 + BHT | + tournament |
| --- | ---: | ---: |
| W=2 IPC | 0.7295 | **0.7563** |
| diagnose 面积 | 28,444.5 µm² | 29,896.7 µm²（+1.45k） |
| diagnose Fmax | 54.27 MHz | 54.66 MHz（+0.39） |

收益是 IPC +3.7%，但面积 +1.45k；在面积优先下**不纳入默认**，保留为
实验分支。

## 频率 / 面积实验对比（main 与独立候选）

非访存流水化基于 C2 面积档，改动位于 `verilog/backend_ooo.sv`，把
“IQ 选择 → PRF 读 → ALU”拆成两级；后续冗余除法清理还修改了 `alu.sv`。

| 版本 | commit / tag | W2 IPC | W1 IPC | diagnose 面积 | diagnose Fmax | opt 面积 | opt Fmax |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **当前主线，510 MHz 同源基线** | `1d65d0a` | **1.105023** | 未测 | — | — | **32,602.282** | **510.214** |
| **回退前主线重测** | `9a85b39` | **1.105023** | 未测 | — | — | **32,949.694** | **490.187** |
| **历史高性能基线** | `main-freq-510-opt-20261105` / e66c027 | **1.105023** | **0.836251** | — | — | **32,602.282** | **510.214** |
| C2 基线 | `94eac37` | 0.6311 | 0.5940 | 20,262.8 | 53.44 | **19,759.4** | **55.47** |
| lane1 ALU 流水 | `0621c83` | 0.6252 | 未测 | 20,518.3 | 59.26 | 未测 | 未测 |
| lane0 非访存流水 | `fa8920f` | **0.6084** | **0.5759** | 21,092.6 | **67.91** | **20,306.7** | **72.73** |
| 关闭冗余组合除法 | `21fba79` | **0.6084** | **0.5759** | **19,777.0** | **99.38** | **18,955.7** | **115.80** |
| 共享乘法器 | `alu-shared-mul-20261023` | **0.6084** | **0.5759** | **18,603.4** | **99.38** | **17,895.8** | **115.12** |
| 隔拍唤醒（历史检查点） | `freq-registered-wake-20261023` | **0.5727** | **0.5471** | **18,542.2** | **107.56** | **未运行** | **未运行** |
| load 查询分级（历史检查点） | `freq-load-query-pipe-20261023` | **0.5419** | **0.5205** | **19,706.8** | **156.31** | **未运行** | **未运行** |
| LSQ 匹配快照（历史检查点） | `freq-lsq-snapshot-20261023` | **0.5274** | **0.5059** | **20,093.8** | **190.80** | **未运行** | **未运行** |
| IQ 双候选树（历史检查点） | `freq-iq-tree-20261023` | **0.5274** | **0.5059** | **20,057.4** | **197.11** | **未运行** | **未运行** |
| LSU 最老选择树（历史检查点） | `freq-lsu-tree-20261023` | **0.5274** | **0.5059** | **19,980.0** | **232.04** | **未运行** | **未运行** |
| store 排空选择树（历史检查点） | `freq-store-tree-20261023` | **0.5274** | **0.5059** | **19,952.6** | **240.60** | **未运行** | **未运行** |
| 双槽dispatch缓冲（历史检查点） | `freq-dispatch-buffer-20261023` | **0.5274** | **0.5059** | **20,103.3** | **251.29** | **未运行** | **未运行** |
| IQ末端squash（历史检查点） | `freq-iq-late-squash-20261023` | **0.5274** | **0.5059** | **20,162.4** | **261.69** | **未运行** | **未运行** |
| BPU训练寄存（独立实验） | `freq-bpu-training-20261023` | **0.5274** | **0.5059** | **20,170.9** | **263.10** | **未运行** | **未运行** |
| dispatch年龄预分配（历史检查点） | `freq-dispatch-seq-20261024` | **0.5274** | **0.5059** | **20,231.2** | **279.78** | **未运行** | **未运行** |
| 前端响应队列（独立实验） | `freq-frontend-response-20261024` | **0.5196** | **0.4990** | **20,397.5** | **284.44** | **未运行** | **未运行** |
| LSQ寄存占用/无响应队列（撤回对照） | 本轮实验说明 | 0.5272 | 0.5057 | 20,261.9 | 262.23 | 未运行 | 未运行 |
| LSQ寄存占用＋响应队列（选定） | `freq-lsq-registered-alloc-20261024` | **0.5195** | **0.4989** | **20,389.9** | **290.50** | **未运行** | **未运行** |
| LSU地址分组进位（已回退） | `freq-lsu-address-prefix-trial-20261024` | 0.5195 | 0.4989 | 20,442.0 | 290.83 | 未运行 | 未运行 |
| 接收数量寄存＋地址进位（组合候选） | `freq-seq-count-pipe-20261024` | 0.5195 | 0.4989 | 20,441.7 | 293.07 | 未运行 | 未运行 |
| I-cache地址预选择（独立检查点） | `freq-icache-read-address-20261024` | **0.5195** | **0.4989** | **20,437.3** | **300.03** | 未运行 | 未运行 |
| I-cache本地预读（组合trial） | `freq-icache-local-read-trial-20261024` | 0.5195 | 0.4989 | 20,437.5 | 300.29 | 未运行 | 未运行 |
| 本地预读＋响应容量解耦（选定组合） | `freq-frontend-response-capacity-20261024` | **0.5221** | **0.4988** | **20,441.8** | **322.42** | 未运行 | 未运行 |
| IQ源tag随候选树传递（已回退） | `freq-iq-tag-tree-trial-20261024` | 0.5221 | 0.4988 | 20,431.5 | 318.90 | 未运行 | 未运行 |
| 四轮1：branch update数据提前输出 | `freq-r1-branch-payload-20261024` | 0.5221 | 0.4988 | 20,430.4 | 322.52 | 未运行 | 未运行 |
| 四轮2：branch payload＋IQ tag树 | `freq-r2-iq-combined-20261024` | 0.5221 | 0.4988 | 20,426.7 | 340.77 | 未运行 | 未运行 |
| 四轮3：IQ年龄关系寄存 | `freq-r3-age-matrix-20261024` | 0.5221 | 0.4988 | 20,505.0 | 402.36 | 19,808.7 | 456.12 |
| 四轮4：并行CDB＋IQ节点清理（回退） | `freq-r4-cdb-parallel-trial-20261024` | 0.5221 | 0.4988 | 20,482.6 | 385.25 | 未运行 | 未运行 |
| ROB完成固定槽位匹配（回退） | `freq-rob-completion-match-trial-20261024` | 0.5221 | 0.4988 | 20,487.7 | 404.26 | 未运行 | 未运行 |
| ROB单槽接收（独立IPC候选） | `ipc-rob-single-slot-20261025` | 0.5285 | 0.4988 | 20,535.9 | 401.25 | 未运行 | 未运行 |
| ALU1按执行能力选择（独立候选） | `ipc-lane1-select-20261025` | 0.5328 | 0.4998 | 20,556.0 | 403.31 | 未运行 | 未运行 |
| ALU1提前唤醒（回退） | `ipc-lane1-early-wake-trial-20261025` | 0.5437 | 0.5078 | 20,569.1 | 383.38 | 未运行 | 未运行 |
| 无争用计算结果提示（独立候选） | `ipc-uncontended-wake-20261025` | 0.5383 | 0.5042 | 20,571.9 | 400.00 | 未运行 | 未运行 |
| 窗口对照：rob32_prf64 | `1d142db` + 宏覆盖 | 0.6076 | 0.5491 | 23,406.6 | 351.05 | 未运行 | 未运行 |
| 窗口对照：rob32_lsq32 | `1d142db` + 宏覆盖 | 0.6205 | 0.5585 | 27,459.8 | 356.67 | 未运行 | 未运行 |
| 窗口对照：window32 | `1d142db` + 宏覆盖 | 0.6394 | 0.5675 | 29,817.2 | 347.71 | 未运行 | 未运行 |
| ROB32固定槽完成匹配（trial） | `freq-rob32-fixed-match-trial-20261025` | 0.6076 | 0.5491 | 23,429.6 | 376.47 | 未运行 | 未运行 |
| 恢复RAT选择树（独立检查点） | `area-rob-rat-tree-20261025` | 0.6076 | 0.5491 | 23,281.2 | 376.47 | 未运行 | 未运行 |
| 固定槽恢复网络（独立候选） | `area-rob-recovery-masks-20261025` | 0.6076 | 0.5491 | 22,878.4 | 375.23 | 未运行 | 未运行 |
| load响应直通（独立候选） | `ipc-load-response-bypass-20261025` | 0.6212 | 0.5583 | 22,865.6 | 368.08 | 未运行 | 未运行 |
| 固定槽分支查找（独立候选） | `freq-rob-branch-match-20261025` | 0.6212 | 0.5583 | 22,903.5 | 393.39 | 未运行 | 未运行 |
| 合并前main（正确性修复后） | `5a1d8d6` | 0.522151 | 0.498844 | 20,443.919 | 384.673 | — | — |
| 后端停顿时预取 | `76b5bd6` | 0.800195 | 0.694355 | 34,634.493 | 380.811 | — | — |
| 前端响应直通 | `c4a6d8e` | 0.816384 | 0.706225 | 34,614.474 | 380.811 | — | — |
| 空译码队列直通 | `54deae2` | 0.838939 | 0.723637 | 34,800.705 | 380.811 | — | — |
| LSQ store payload 选择 | `90817b4` | 0.838939 | 0.723637 | 34,831.162 | 404.104 | — | — |
| 查询提前接收与安全唤醒 | `5b7e67d` | 0.866317 | 0.733945 | 34,927.798 | 404.583 | — | — |
| 不同数据字 bank 并行 | `9834700` | 0.877392 | 0.734965 | 34,927.857 | 403.308 | — | — |
| 指令按地址奇偶分 bank | `6ec4ad4` | 0.898595 | 0.750795 | 34,944.178 | 403.308 | — | — |
| 隔离访存 payload 与控制唤醒 | `079ea96` | 0.927753 | 0.768268 | 35,011.859 | 403.308 | — | — |
| 共享指令补行缓冲 | `3e74535` | 0.967901 | 0.796548 | 35,228.009 | 400.313 | — | — |
| store 数据捕获与提交环形队列 | `cc904d2` | 0.994178 | 0.797206 | 35,445.659 | 397.516 | — | — |
| I-cache 命中提前返回 | `7d0bce5` | 1.020347 | 0.815525 | 35,450.704 | 397.516 | — | — |
| 隔离 CDB 提示与 ALU 快速派发 | `d1faa42` | 1.032043 | 0.817186 | 35,487.037 | 397.361 | — | — |
| 精简 AXI 队列与快速派发组合（前一保留） | `aa6fdda` | 1.043669 | 0.820447 | 35,175.783 | 398.599 | — | — |
| 1位局部历史；吞吐下降0.911%，不采用 | `ipc-local-history1-rows-trial-20261028` | 1.057507 | 0.828095 | 35,072.221 | 389.798 | — | — |
| LSQ年龄关系；吞吐下降3.989%，不采用 | `ipc-lsq-pairwise-age-trial-20261028` | 1.060154 | 0.829622 | 35,397.108 | 376.748 | — | — |
| 3位局部历史；按IPC优先保留 | `8692d3a` | 1.060154 | 0.829622 | 35,412.752 | 392.638 | — | — |
| IQ同拍复用＋基址旁路；299.33MHz，不采用 | `ipc-iq-reuse-base-forward-trial-20261028` | 1.090461 | 0.835634 | 35,391.801 | 299.328 | — | — |
| 通道分工＋基址旁路；生产关闭同拍IQ复用，窗口起点 | `ipc-memory-base-forward-20261028` | 1.082409 | 0.835171 | 35,316.830 | 370.076 | — | — |
| 同源IQ16容量对照；不改默认 | `ipc-iq16-no-reuse-trial-20261029` | 1.102877 | 0.835811 | 37,973.481 | 359.930 | — | — |
| ALU1直接执行；时序负对照，未采用 | [冻结v90](../build/three_hour_20261027/ipc_direct_simple_alu1_v90/verification.json) | 1.111330 | — | 38,027.485 | 202.612 | — | — |
| 单执行源提前调度IQ16；诊断面积超线 | [冻结v95](../build/three_hour_20261027/ipc_execution_lookahead_v95/verification.json) | 1.107322 | — | 37,953.871 | 342.017 | — | — |
| 双执行源提前调度IQ16；诊断面积超线 | [冻结v96](../build/three_hour_20261027/ipc_dual_execution_lookahead_v96/verification.json) | 1.118945 | 0.836815 | 37,866.493 | 343.279 | — | — |
| 双执行源提前调度IQ8；三项诊断门槛通过 | `ipc-tier3-diagnose-iq8-20261029` | 1.105023 | 0.836251 | 35,373.386 | 358.418 | — | — |
| 单执行源＋安全通道优先v102 | [冻结v102](../build/three_hour_20261027/ipc_alu1_oldest_safe_v102/verification.json) | 1.103924 | — | 35,450.456 | 350.445 | — | — |
| 原始寄存结果提示v103 | [冻结v103](../build/three_hour_20261027/ipc_raw_memory_hint_v103/verification.json) | 1.105023 | — | 35,438.748 | 357.667 | — | — |
| 紧凑保证提示v104 | [冻结v104](../build/three_hour_20261027/ipc_compact_raw_hint_v104/verification.json) | 1.105023 | 0.836251 | 35,410.696 | 369.809 | — | — |
| 直接主提示选择v105 | [冻结v105](../build/three_hour_20261027/ipc_direct_memory_hint_v105/verification.json) | 1.105023 | — | 35,434.039 | 358.920 | — | — |
| 原始提示＋R1保护v110 | `ipc-tier3-raw-hint-20261029` | 1.105023 | 0.836251 | 35,388.855 | 376.056 | — | — |
| 访存寄存源预读v108；频率负收益，不采用 | [冻结v108](../build/three_hour_20261027/ipc_registered_memory_safe_v108/verification.json) | 1.104185 | 0.836174 | 35,381.595 | 362.735 | — | — |
| 类别并行选择v111；当前opt保留 | `ipc-tier3-opt-20261029` | 1.105023 | 0.836251 | 35,412.183 | 384.240 | 34,240.214 | 420.361 |
| v112寄存访存提示；提频对照 | [冻结v112寄存访存提示](../build/three_hour_20261027/freq_registered_memory_owner_v112/verification.json) | 1.105023 | — | 35,443.166 | 375.092 | — | — |
| v113恢复计数平衡树；提频对照 | [冻结v113恢复计数平衡树](../build/three_hour_20261027/freq_balanced_recovery_count_v113/verification.json) | 1.105023 | — | 35,377.760 | 393.846 | — | — |
| v114寄存提示加恢复树；提频对照 | [冻结v114寄存提示加恢复树](../build/three_hour_20261027/freq_owner_and_recovery_tree_v114/verification.json) | 1.105023 | 0.836251 | 35,388.841 | 368.478 | — | — |
| v115恢复树加快照使能；提频对照 | [冻结v115恢复树加快照使能](../build/three_hour_20261027/freq_recovery_tree_snapshot_v115/verification.json) | 1.105023 | 0.836251 | 35,380.763 | 394.605 | — | — |
| v117控制旁路独立提示；提频对照 | [冻结v117控制旁路独立提示](../build/three_hour_20261027/freq_uncancelled_control_hint_v117/verification.json) | 1.105023 | 0.836251 | 35,332.999 | 383.234 | — | — |
| v118取消过滤复用；第二窗口提频 | [冻结v118取消过滤复用](../build/three_hour_20261027/freq_qualified_lsu_issue_v118/verification.json) | 1.105023 | 0.836251 | 35,472.822 | 383.664 | — | — |
| v120快照元数据预采样；第二窗口提频 | [冻结v120快照元数据预采样](../build/three_hour_20261027/freq_snapshot_metadata_ready_v120/verification.json) | 1.105023 | 0.836251 | 35,398.230 | 384.962 | — | — |
| v121分支年龄直传；第二窗口提频 | [冻结v121分支年龄直传](../build/three_hour_20261027/freq_direct_squash_sequence_v121/verification.json) | 1.105023 | 0.836251 | 34,683.548 | 397.670 | — | — |
| v122并行生产者标签比较；第二窗口提频 | [冻结v122并行生产者标签比较](../build/three_hour_20261027/freq_parallel_issue_tag_match_v122/verification.json) | 1.105023 | 0.836251 | 35,336.630 | 390.244 | — | — |
| v125无符号Booth加伪Wallace；第二窗口提频 | [冻结v125无符号Booth加伪Wallace](../build/three_hour_20261027/freq_booth_wallace_multiplier_v125/verification.json) | 1.105023 | 0.836251 | 34,561.630 | 393.543 | — | — |
| v126带符号Booth加伪Wallace；opt已完成 | [opt同源核验](../build/three_hour_20261027/freq_signed_booth_wallace_v126/opt-verification.json) | 1.105023 | 0.836251 | 34,468.770 | 407.319 | 33,292.528 | 413.570 |
| v127两位分组地址加法；第二窗口提频 | [冻结v127两位分组地址加法](../build/three_hour_20261027/freq_booth_agu2_v127/verification.json) | 1.105023 | — | 34,466.437 | 350.685 | — | — |
| v128 仲裁相位独热寄存；三小时控制链 | [冻结v128 仲裁相位独热寄存](../build/three_hour_20261027/freq_onehot_phase_hint_v128/verification.json) | 1.105023 | — | 34,462.384 | 388.910 | — | — |
| v129 相位无关访存提示；三小时控制链 | [冻结v129 相位无关访存提示](../build/three_hour_20261027/freq_phase_free_memory_hint_v129/verification.json) | 1.105023 | — | 34,468.493 | 409.273 | — | — |
| v130 LSQ年龄关系快照；三小时控制链 | [冻结v130 LSQ年龄关系快照](../build/three_hour_20261027/freq_lsq_age_snapshot_v130/verification.json) | 1.105023 | — | 34,534.292 | 413.070 | — | — |
| v132 LSQ固定槽位数据写入；三小时控制链 | [冻结v132 LSQ固定槽位数据写入](../build/three_hour_20261027/freq_lsq_static_payload_v132/verification.json) | 1.105023 | — | 34,553.217 | 409.109 | — | — |
| v131 LSQ快照元数据预采样；opt已完成 | [opt核验](../build/three_hour_20261027/freq_lsq_metadata_ready_v131/opt-verification.json) | 1.105023 | 0.836251 | 34,543.930 | 419.328 | 33,346.431 | 476.723 |
| v137 PRF并行读选择；一小时提频 | [冻结v137 PRF并行读选择](../build/three_hour_20261027/freq_prf_read_postopt_v137/verification.json) | 1.105023 | 0.836251 | 34,177.972 | 421.226 | — | — |
| v138 乘法末级分组进位；一小时提频 | [冻结v138 乘法末级分组进位](../build/three_hour_20261027/freq_mul_final_prefix_v138/verification.json) | 1.105023 | 0.836251 | 34,563.759 | 416.768 | — | — |
| v140 ALU缓冲源标签预译码；opt已完成 | [opt核验](../build/three_hour_20261027/freq_prf_registered_decode_v140/opt-verification.json) | 1.105023 | 0.836251 | 34,184.402 | 422.617 | 32,862.550 | 493.494 |
| v141 预译码加乘法末级分组进位；opt已完成 | [opt核验](../build/three_hour_20261027/freq_prf_prefix_combined_v141/opt-verification.json) | 1.105023 | 0.836251 | 34,116.138 | 421.920 | 32,618.699 | 487.619 |
| v142 Booth稀疏符号扩展；两小时提频 | [冻结v142 Booth稀疏符号扩展](../build/three_hour_20261027/freq_booth_sparse_sign_v142/verification.json) | 1.105023 | 0.836251 | 34,133.022 | 420.880 | — | — |
| v146 IQ载入提示双路预选；两小时提频 | [冻结v146 IQ载入提示双路预选](../build/three_hour_20261027/freq_iq_split_load_hint_v146/verification.json) | 1.105023 | 0.836251 | 34,146.042 | 416.599 | — | — |
| v147 IQ预选加乘法末级分组进位；两小时提频 | [冻结v147 IQ预选加乘法末级分组进位](../build/three_hour_20261027/freq_iq_mul_combined_v147/verification.json) | 1.105023 | 0.836251 | 34,157.531 | 415.079 | — | — |
| v150 IQ访存类型位独热选择；两小时提频 | [冻结v150 IQ访存类型位独热选择](../build/three_hour_20261027/freq_iq_onehot_types_v150/verification.json) | 1.105023 | 0.836251 | 34,181.631 | 418.643 | — | — |
| 20261104 结果数据独立采样 | [冻结 结果数据独立采样](../build/three_hour_20261027/freq_payload_capture_r1_20261104/verification.json) | 1.105023 | 0.836251 | 34,198.092 | 425.426 | — | — |
| 20261104 独立采样＋乘法末级分组进位；opt已完成 | [opt核验](../build/three_hour_20261027/freq_payload_prefix_r2_20261104/opt-verification.json) | 1.105023 | 0.836251 | 34,188.994 | 428.273 | 32,742.775 | 493.256 |
| 三轮提频：CDB保证提示局部独热相位 | [冻结 CDB保证提示局部独热相位](../build/three_hour_20261027/freq_qualified_hint_phase_r1_20261104/verification.json) | 1.105023 | — | 34,154.148 | 423.140 | — | — |
| 三轮提频：CDB双口并行仲裁 | [冻结 CDB双口并行仲裁](../build/three_hour_20261027/freq_parallel_cdb_r2_20261104/verification.json) | 1.105023 | — | 34,151.436 | 424.896 | — | — |
| 三轮提频：lane1缓冲及PRF预译码提前采样 | [冻结 lane1缓冲及PRF预译码提前采样](../build/three_hour_20261027/freq_buffer_capture_r3_20261104/verification.json) | 1.105023 | 0.836251 | 34,195.730 | 423.666 | — | — |
| 第二组七轮：乘法末级稀疏并行前缀；opt已完成 | [opt核验](../build/three_hour_20261027/freq_mul_sparse_prefix_b1_20261104/opt-verification.json) | 1.105023 | 0.836251 | 34,183.323 | 422.617 | 32,923.669 | 492.544 |
| 第二组七轮：PRF预译码读口分组；opt已完成 | [opt核验](../build/three_hour_20261027/freq_prf_banked_read_b2_20261104/opt-verification.json) | 1.105023 | — | 34,247.154 | 423.666 | 32,850.973 | 499.512 |
| 第二组七轮：LSQ查询比较分别寄存 | [冻结 LSQ查询比较分别寄存](../build/three_hour_20261027/freq_lsq_split_compare_b3_20261104/verification.json) | 1.105023 | — | 34,277.101 | 419.328 | — | — |
| 第二组七轮：LSQ年龄分段并行比较；opt已完成 | [opt核验](../build/three_hour_20261027/freq_lsq_parallel_age_b4_20261104/opt-verification.json) | 1.105023 | 0.836251 | 34,264.008 | 436.116 | 32,839.017 | 458.166 |
| 第二组七轮：LSQ空闲槽年龄关系预更新 | [冻结 LSQ空闲槽年龄关系预更新](../build/three_hour_20261027/freq_lsq_eager_age_b5_combo_20261104/verification.json) | 1.105023 | — | 34,298.563 | 430.976 | — | — |
| 第二组七轮：LSQ省去无效载荷清零 | [冻结 LSQ省去无效载荷清零](../build/three_hour_20261027/freq_lsq_data_owner_b6_combo_20261104/verification.json) | 1.105023 | — | 34,292.294 | 427.736 | — | — |
| 第二组七轮：LSQ空闲槽序号预填充 | [冻结 LSQ空闲槽序号预填充](../build/three_hour_20261027/freq_lsq_seq_preload_b7_combo_20261104/verification.json) | 1.105023 | 0.836251 | 34,363.517 | 430.252 | — | — |
| opt500第1轮：LSQ分段比较允许整体优化 | [opt核验](../build/three_hour_20261027/freq_lsq_flat_age_c1_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,856.076 | 490.187 |
| opt500续窗第1轮：LSU选择树取消末端valid载荷门控 | [opt核验](../build/three_hour_20261027/freq_lp_payload_a_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,797.727 | 499.269 |
| opt500续窗第2轮：LSU查询地址序号并行单热选择 | [opt核验](../build/three_hour_20261027/freq_lp_query_b_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,707.025 | 492.071 |
| opt500续窗第3轮：LSU载荷优化配合CDB轮转相位缩窄 | [opt核验](../build/three_hour_20261027/freq_lp_query_ab_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,635.072 | 483.247 |
| opt500续窗第4轮：CDB相位反相存储配合LSU载荷优化 | [opt核验](../build/three_hour_20261027/freq_cdb_phase_inverse_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,898.577 | 472.979 |
| 查询提频新第1轮：LSU地址随最老选择树传递 | [opt核验](../build/three_hour_20261027/freq_lp_address_tree_r1_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,671.814 | 498.297 |
| 查询提频新第2轮：LSQ按查询槽位读取缓存年龄关系 | [opt核验](../build/three_hour_20261027/freq_query_owner_age_r2_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,850.346 | 484.619 |
| 查询提频新第3轮：缓存年龄查询配合CDB提示专用相位寄存器 | [opt核验](../build/three_hour_20261027/freq_query_age_hint_phase_r3_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,839.134 | 487.387 |
| 查询提频新第4轮：最优基线单独加入CDB提示相位复制 | [opt核验](../build/three_hour_20261027/freq_hint_phase_only_r4_20261105/opt-verification.json) | 1.105023 | 0.836251 | — | — | 32,602.282 | 510.214 |
| 最终报告消融：撤掉 PRF 分组读口 | [最终报告消融：撤掉 PRF 分组读口](../final-report/results/ablation/prf-unbanked.json) | 1.105023 | — | — | — | 32,636.006 | 494.925 |
| 最终报告消融：撤掉乘法末级前缀进位 | [最终报告消融：撤掉乘法末级前缀进位](../final-report/results/ablation/mul-plain-add.json) | 1.105023 | — | — | — | 32,630.465 | 483.019 |
| 最终报告消融：关闭派发直通 ALU | [最终报告消融：关闭派发直通 ALU](../final-report/results/ablation/dispatch-no-alu-bypass.json) | 1.104179 | — | — | — | 32,703.336 | 499.025 |

“—”表示对应配置、对应模式没有同源实测数据；不将历史main或其他候选的数据填入该项。

LSQ 年龄矩阵对照三套整核各19/19、五档独立 LSQ 参考测试及6,044,887次运行时年龄关系检查通过；完整单测在负收益后中止，没有将它标为全套验证完成。

lane0 非访存流水版相对 C2 opt：面积 **+547.3 µm²（+2.8%）**，Fmax **+31.1%**，IPC **-3.6%**；
`IPC × Fmax` **+26.4%**。W2/W1 均 19/19，`run_all` ALL PASS。

结构：

- lane1：IQ 选中后进 a1 缓冲，下一拍 PRF 读 + ALU1；
- lane0：非访存进 a0 缓冲，下一拍 PRF 读 + ALU/分支/div；load/store 仍
  直接进 LSU；
- PRF 从 4 读口扩到 6 读口；
- 清理组合除法前，关键路径从 ROB 出发，终点是 ALU 结果寄存器。

非访存流水版已快进合入本地 `main`，随后纳入 `21fba79` 的组合除法清理。
清理相对流水版 opt：面积 -1,351.0 µm²（-6.7%），Fmax +59.2%，IPC 不变；
W1/W2 各 19/19、`run_all` ALL PASS。新 diagnose 关键路径转为
`ROB → LSU → CDB → IQ → PRF → LSU/LSQ`，opt 最小周期 8.6357 ns。

原 C2 与流水版保留在 `c2-area-baseline-20261023`、
`freq-alupipe-baseline-20261023`；该阶段检查点为 `freq-alu-no-comb-div-20261023`。
报告：`build/synth/alu_no_comb_div/diagnose/report.txt` 和
`build/synth/shared_mul_baseline/opt_report.txt`（原默认 opt 报告的保留副本）。

乘法共享相对 `21fba79`：diagnose 面积 -1,173.588 µm²（-5.9%），两个 ALU
各从 1,186.593 降到 600.623 µm²；opt 面积 -1,059.864 µm²（-5.6%），
Fmax -0.6%，IPC / 周期数不变，保留并纳入本地 main。

该历史检查点opt：组合12,103.572、时序 4,631.308、SRAM 1,160.951 µm²；
最小周期 8.6865 ns，2 ns 目标下 WNS -6.6859 ns。面积已低于 18k 约 104.2 µm²，
但 IPC 和频率仍不满足阶段 2。该历史检查点报告已归档至 `build/synth/frequency_checkpoint_baseline/`，
输入 SHA-256 在当时与候选 RTL 核对一致。
本轮仅运行一次 diagnose 和一次阶段验收 opt；后续降低 opt 频率。

## 分 benchmark（历史main `alu-shared-mul-20261023`，W1/W2）

内存延迟 10，每例上限 50,000,000 周期；W1/W2 六个 benchmark 周期数均与
`21fba79` 的实测值逐项相同，W2 周期数也与非访存流水基线一致。
W2 使用标准 `make perf MAX_CYCLES=50000000 SIM="$REPO_ROOT/build/sim"` 复核。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 15,487 | 0.4495 | 16,274 | 0.4277 |
| perf_multiply | 21,722 | 21,544 | 1.0083 | 27,805 | 0.7812 |
| perf_qsort | 139,900 | 319,913 | 0.4373 | 329,665 | 0.4244 |
| perf_rsort | 195,719 | 286,724 | 0.6826 | 283,350 | 0.6907 |
| perf_towers | 5,278 | 11,102 | 0.4754 | 11,352 | 0.4649 |
| perf_vvadd | 4,524 | 5,738 | 0.7884 | 5,647 | 0.8011 |
| **GEOMEAN** | | | **0.6084** | | **0.5759** |


## 分 benchmark（LSQ寄存占用＋响应队列，选定候选）

latency=10、MAX_CYCLES=50,000,000。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 18,444 | 0.3774 | 18,926 | 0.3678 |
| perf_multiply | 21,722 | 23,843 | 0.9110 | 29,588 | 0.7341 |
| perf_qsort | 139,900 | 386,844 | 0.3616 | 393,792 | 0.3553 |
| perf_rsort | 195,719 | 364,020 | 0.5377 | 355,740 | 0.5502 |
| perf_towers | 5,278 | 12,152 | 0.4343 | 12,506 | 0.4220 |
| perf_vvadd | 4,524 | 6,686 | 0.6766 | 6,537 | 0.6921 |
| **GEOMEAN** | | | **0.5195** | | **0.4989** |

相对响应队列基线，W2/W1 IPC分别下降0.026%/0.017%；本次分配停顿代价较小。
选定组合版，diagnose 290.50 MHz；相对基线W2 `IPC×Fmax`约+2.10%。

I-cache地址预选择候选的两档六个perf及19个correctness周期与上表逐项相同，
IPC保持0.5195/0.4989；diagnose为20,437.314 / 300.03 MHz，不重复相同benchmark表。

接收数量寄存＋地址进位组合的两档六个perf及19个correctness周期也与上表逐项相同，
IPC保持0.5195/0.4989；组合频率为293.07 MHz，不重复列相同benchmark表。

地址分组进位候选`bf08056`的两档六个perf及19个correctness周期与上表版本逐项相同，
因此不重复列相同benchmark表；候选diagnose为20,442.024 / 290.83 MHz，已回退RTL。

## 分 benchmark（LSQ寄存占用/无响应队列，撤回对照）

保留同一LSQ修改和前端容量修复，只移除两路额外响应队列。
先按顺序通过qsort/hanoi/queens，再跑W1/W2全量，均19/19通过。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 376,500 | 0.3716 | 383,439 | 0.3649 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,391 | 0.4260 | 12,420 | 0.4250 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5272** | | **0.5057** |

## 分 benchmark（前端独立响应队列历史检查点）

latency=10、MAX_CYCLES=50,000,000。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 18,444 | 0.3774 | 18,926 | 0.3678 |
| perf_multiply | 21,722 | 23,843 | 0.9110 | 29,588 | 0.7341 |
| perf_qsort | 139,900 | 386,378 | 0.3621 | 393,521 | 0.3555 |
| perf_rsort | 195,719 | 364,020 | 0.5377 | 355,740 | 0.5502 |
| perf_towers | 5,278 | 12,148 | 0.4345 | 12,502 | 0.4222 |
| perf_vvadd | 4,524 | 6,686 | 0.6766 | 6,537 | 0.6921 |
| **GEOMEAN** | | | **0.5196** | | **0.4990** |

W2/W1 IPC分别约下降1.49%/1.37%；合并本轮频率收益后，W2 `IPC×Fmax`仅+0.16%。

## 分 benchmark（dispatch年龄预分配历史检查点）

latency=10，MAX_CYCLES=50,000,000；两档全部correctness和六个perf周期与基线相同。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,920 | 0.3722 | 383,094 | 0.3652 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（BPU训练入口寄存历史检查点）

latency=10，MAX_CYCLES=50,000,000；两档全部correctness和六个perf周期与基线相同。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,920 | 0.3722 | 383,094 | 0.3652 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（IQ末端squash历史检查点）

latency=10，MAX_CYCLES=50,000,000；两档全部correctness和六个perf周期与基线逐项相同。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,920 | 0.3722 | 383,094 | 0.3652 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（双槽dispatch缓冲历史检查点）

latency=10，MAX_CYCLES=50,000,000。两档仅perf_qsort周期变化，分别比基线减少55/47周期；四位IPC不变。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,920 | 0.3722 | 383,094 | 0.3652 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（store 排空选择树历史检查点）

latency=10，MAX_CYCLES=50,000,000。两档全部correctness和六个perf周期与基线相同。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,975 | 0.3721 | 383,141 | 0.3651 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（LSU 最老选择树历史检查点）

latency=10，MAX_CYCLES=50,000,000。两档全部 correctness 和六个 perf 周期与基线相同。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,975 | 0.3721 | 383,141 | 0.3651 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（IQ 双候选树历史检查点）

latency=10，MAX_CYCLES=50,000,000。两档六个 benchmark 周期均与 `5c2b07c` 相同。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,975 | 0.3721 | 383,141 | 0.3651 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（LSQ 匹配快照历史检查点）

latency=10，MAX_CYCLES=50,000,000；W1/W2 各 19/19，完整 run_all ALL PASS。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,827 | 0.3905 | 18,439 | 0.3775 |
| perf_multiply | 21,722 | 23,161 | 0.9379 | 28,938 | 0.7506 |
| perf_qsort | 139,900 | 375,975 | 0.3721 | 383,141 | 0.3651 |
| perf_rsort | 195,719 | 362,998 | 0.5392 | 355,734 | 0.5502 |
| perf_towers | 5,278 | 12,379 | 0.4264 | 12,411 | 0.4253 |
| perf_vvadd | 4,524 | 6,584 | 0.6871 | 6,536 | 0.6922 |
| **GEOMEAN** | | | **0.5274** | | **0.5059** |

## 分 benchmark（load 查询分级历史检查点）

latency=10，MAX_CYCLES=50,000,000；W1/W2 各 19/19，完整 run_all ALL PASS。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 17,340 | 0.4014 | 17,952 | 0.3878 |
| perf_multiply | 21,722 | 23,031 | 0.9432 | 28,808 | 0.7540 |
| perf_qsort | 139,900 | 364,107 | 0.3842 | 371,952 | 0.3761 |
| perf_rsort | 195,719 | 351,473 | 0.5569 | 340,185 | 0.5753 |
| perf_towers | 5,278 | 12,054 | 0.4379 | 12,084 | 0.4368 |
| perf_vvadd | 4,524 | 6,336 | 0.7140 | 6,289 | 0.7194 |
| **GEOMEAN** | | | **0.5419** | | **0.5205** |

## 分 benchmark（隔拍唤醒历史检查点）

latency=10，MAX_CYCLES=50,000,000；两档各 19/19 correctness，完整单测 ALL PASS。
本轮允许 IPC 暂时越线，候选的 opt 尚未测量。

| benchmark | instructions | W2 cycles | W2 IPC | W1 cycles | W1 IPC |
| --- | ---: | ---: | ---: | ---: | ---: |
| perf_median | 6,961 | 16,368 | 0.4253 | 16,980 | 0.4100 |
| perf_multiply | 21,722 | 22,771 | 0.9539 | 28,548 | 0.7609 |
| perf_qsort | 139,900 | 341,290 | 0.4099 | 349,447 | 0.4003 |
| perf_rsort | 195,719 | 330,683 | 0.5919 | 326,568 | 0.5993 |
| perf_towers | 5,278 | 11,404 | 0.4628 | 11,495 | 0.4592 |
| perf_vvadd | 4,524 | 5,841 | 0.7745 | 5,796 | 0.7805 |
| **GEOMEAN** | | | **0.5727** | | **0.5471** |

## 分 benchmark（W=1，P2 基线 `a95a938`）

| benchmark | instructions | cycles | IPC |
| --- | ---: | ---: | ---: |
| perf_median | 6,961 | 15,671 | 0.4442 |
| perf_multiply | 21,722 | 26,890 | 0.8078 |
| perf_qsort | 139,900 | 338,025 | 0.4139 |
| perf_rsort | 195,719 | 376,168 | 0.5203 |
| perf_towers | 5,278 | 14,993 | 0.3520 |
| perf_vvadd | 4,524 | 7,719 | 0.5861 |
| **GEOMEAN** |  |  | **0.5017** |

## 分 benchmark（W=1，预填 + ROB 修复 `ab00273`）

| benchmark | instructions | cycles | IPC |
| --- | ---: | ---: | ---: |
| perf_median | 6,961 | 15,330 | 0.4541 |
| perf_multiply | 21,722 | 26,890 | 0.8078 |
| perf_qsort | 139,900 | 308,107 | 0.4541 |
| perf_rsort | 195,719 | 283,074 | 0.6914 |
| perf_towers | 5,278 | 13,443 | 0.3926 |
| perf_vvadd | 4,524 | 6,040 | 0.7490 |
| **GEOMEAN** |  |  | **0.5688** |

## P2 基线面积 breakdown（diagnose，W=2，`a95a938`）

| 模块 | 面积 µm² | 占比 |
| --- | ---: | ---: |
| u_front（含双 I$、BPU、FIFO/decoder） | 7,873.234 | 31.46% |
| u_rob | 5,243.128 | 20.95% |
| u_backend（PRF/2×ALU/IQ/LSU/div/cdb） | 10,769.998 | 43.04% |
| u_mem（AXI + 仲裁） | 526.294 | 2.10% |
| **total** | **25,025.438** | 100% |

## 参数敏感度（同一 RTL，`make perf`）

| 参数 | 档位 | IPC geomean | 结论 |
| --- | --- | ---: | --- |
| W | 1 / 2 | 0.5017 / 0.5507 | 双发射有效，但前端取指仍限制吞吐 |
| ROB | 16 / 32 / 64 | 0.5231 / 0.5507 / 0.5507 | 32 已接近饱和；16 明显掉 IPC |
| PRF | 48 / 64 / 96 | 0.5231 / 0.5507 / 0.5507 | 与 ROB 档位一起变化；64 足够 |
| RS | 8 / 16 | 0.5507 / 0.5507 | 基本无差异 |
| I$ index | 9 / 10 / 11（每个 bank） | 0.5507 / 0.5507 / 0.5507 | 工作集不是瓶颈 |
| BTB/BHT | 6/8 / 8/10 | 0.5507 / 0.5507 | 预测容量不是主要瓶颈 |
| D$（原型，已移除） | 4KB 写直达 + 写缓冲 | 0.1543 | 在流水化前的组合上测量；阻塞式 miss 反而拖慢，已回退 |
| 预取/双取指 | 单宽 / 双 bank | 0.5225 / 0.5507 | 双 bank 取指消除 taken 分支气泡 |

## P2 基线瓶颈记录（历史）

1. **分支误预测**：qsort/median 的 mispredict 集中在数据相关分支
   （例如 qsort 的 `blt` 内层循环）；每次恢复约 6–7 拍取指气泡。
2. **依赖 load**：towers 的链表遍历是 pointer chasing，10 拍内存延迟直接
   暴露；没有低延迟 D$。
3. **取指带宽**：双 bank I$ 每拍最多两条；取指队列满后 rename/双发射会被
   反压。
4. **频率**：关键路径仍是 `u_rob → u_backend`（diagnose），需要结构性流水
   化，而不是只靠 ABC。当前 56.08 MHz（opt），距离 300 MHz 很远。
5. **面积**：双 ALU、双 I$、ROB 和 BPU 是主要开销；当前 24.2k，阶段 1 的
   9k 和阶段 2 的 18k 都未达到。

## 历史性能计数器（LOCAL_STATS，2026-10-22）

RTL 里增加了只在仿真统计构建中生效的计数器；默认 `make build` / `make synth`
不会生成任何计数逻辑，也没有 `$display`。统计输出走 stderr，避免污染 OJ
stdout。

构建方式（不需要改 `Makefile`）：

```sh
export REPO_ROOT="$(git rev-parse --show-toplevel)"

cat > /tmp/opencode/verilator_stats.sh <<'EOF'
#!/bin/sh
exec "${REPO_ROOT:?export REPO_ROOT}/cpu2026-tools-x86_64.AppImage" exec /bin/sh -c \
  'exec "$CPU2026_APPDIR/bin/verilator" +define+LOCAL_STATS "$@"' sh "$@"
EOF
chmod +x /tmp/opencode/verilator_stats.sh

make build BUILD=build/stats VERILATOR=/tmp/opencode/verilator_stats.sh JOBS=4
# 每个 case 的 stderr 会包含若干 [STATS] ... 行
```

### W=2 stall 分类（统计构建，周期数与默认构建一致）

| benchmark | cycles | commits | branch updates | mispredict | mispred rate | LSQ blocked cycles | LSQ blocked % | backend stall_lsu | stall_lsu % | LSQ unknown | I$ refills |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| perf_median | 14,513 | 6,961 | 3,123 | 551 | 17.6% | 3,545 | 24.4% | 3,557 | 24.5% | 3,545 | 103 |
| perf_multiply | 20,237 | 21,722 | 6,949 | 663 | 9.5% | 0 | 0.0% | 17 | 0.1% | 0 | 106 |
| perf_qsort | 315,417 | 139,900 | 50,325 | 10,911 | 21.7% | 73,023 | 23.2% | 73,077 | 23.2% | 73,023 | 465 |
| perf_rsort | 369,323 | 195,719 | 13,849 | 33 | 0.2% | 184,810 | 50.0% | 184,867 | 50.1% | 184,810 | 287 |
| perf_towers | 14,558 | 5,278 | 383 | 132 | 34.5% | 3,256 | 22.4% | 3,337 | 22.9% | 3,256 | 416 |
| perf_vvadd | 7,119 | 4,524 | 903 | 7 | 0.8% | 3,266 | 45.9% | 3,273 | 46.0% | 3,266 | 62 |

### 当时结论（当前结果以上方 a5835fe 统计为准）

1. **当时load被老store未知地址阻塞是主要瓶颈**。
   `query_blocked` 细分后 `query_unknown` 与它完全相等，`query_partial`
   为 0：不是部分写等待，而是老 store 还没 issue、地址没有填入 LSQ。
   rsort 50.0%、vvadd 45.9%、median 24.4%、qsort 23.2%、towers 22.4%。
2. **分支误预测是第二瓶颈**，在 median（17.6%）、qsort（21.7%）、
   towers（34.5%）上明显；rsort/vvadd 几乎不受影响。
3. **I$ refill 不是主导因素**：全程只有 62–465 次，refill 等待周期远小于
   LSQ 阻塞周期。
4. **ROB 从未满**（`rob_full_cycles=0`，最大占用 30/32），但 IQ/skid 经常
   被反压；根因仍是阻塞的 load 占住 IQ/LSU。
5. **CDB 冲突存在但不主导**：qsort/rsort 约 2k 拍，其余较少。
6. 下一步优先做 **store 地址早填 / load-store 依赖解耦**，而不是先上
   D-Cache；否则 D$ 只能缓解 10 拍内存延迟，无法解决 LSQ 的地址未知阻塞。

## store 地址预填（`a56cca6`）

### 改动

- `issue_queue` 增加 `addr_sent` 位和 `out_addr_only` 口。lane 0 在 store
  的 src1（地址源）ready、src2（数据源）未 ready 时，可以先做一次
  address-only 发射；store 本体仍留在 IQ。
- `backend_ooo` 把 address-only store 送到 LSU，不产生 `complete`，不占用
  complete FIFO。
- `lsu`/`lsq` 新增 prefill 口：只写地址、`is_store`、`addr_known`，并把
  `wstrb` 清 0；数据/写掩码等 store 真正发射时再填。
- 修复 LSQ 表项复用时旧 `wstrb/wdata` 未清空的问题，避免 address-only
  store 把上一位占用者的整字写误前递给 load。

### 效果（W=2）

| 指标 | 基线 `a95a938` | 预填 `a56cca6` |
| --- | ---: | ---: |
| IPC geomean | 0.5507 | **0.6380** |
| perf_qsort | 0.4435 | 0.5013 |
| perf_rsort | 0.5299 | 0.7566 |
| perf_vvadd | 0.6355 | 0.8477 |
| LSQ unknown 阻塞（rsort） | 184,810 拍 | **0** |
| LSU stall_lsu（rsort） | 184,867 拍 | 500 拍 |

### 已验证

- `make test MAX_CYCLES=50000000`：19/19 PASS
- `sh test/run_all.sh`：ALL PASS
- 统计构建复跑 6 个 perf，周期数与默认构建一致

### 剩余瓶颈

- qsort 仍有 2,431 拍 LSQ `query_partial`：address-only store 的数据尚未
  就绪，同地址 load 必须等待转发。
- qsort/median 的分支误预测仍然明显（qsort 11,127 次）。
- rsort/towers 的 LSQ 经常满（rsort 27.3%、towers 47.4% 的周期），说明
  8 项 LSQ 对 store 密集负载偏小；后续可扫 LSQ=16 或在面积允许时加深。

### 综合代价

diagnose 口径：

| 指标 | P2 基线 `a95a938` | 预填 `a56cca6` | 变化 |
| --- | ---: | ---: | ---: |
| 总面积 | 25,025.438 µm² | 25,134.890 µm² | +109.452 µm² (+0.44%) |
| 组合 | 17,101.917 µm² | 17,209.036 µm² | +107.119 µm² |
| 时序 | 5,644.618 µm² | 5,646.951 µm² | +2.333 µm² |
| Fmax | 53.93 MHz | 53.96 MHz | +0.03 MHz |
| 关键路径 | `u_rob → u_backend` | `u_rob → u_backend` | 未变 |

新增面积主要在 `u_backend/u_lsu`（+103.4 µm²，LSQ 增加 prefill 写口和
控制）；`u_iq` 只增加约 6.4 µm²。地址预填是一个低面积代价、高 IPC 收益
的改动。

opt 口径（最终面积/频率）：

| 指标 | P2 基线 `a95a938` | 预填 `ab00273` | 变化 |
| --- | ---: | ---: | ---: |
| 总面积 | 24,288.346 µm² | 24,468.759 µm² | +180.413 µm² (+0.74%) |
| 组合 | 16,361.326 µm² | 16,539.406 µm² | +178.080 µm² |
| 时序 | 5,648.117 µm² | 5,650.450 µm² | +2.333 µm² |
| Fmax | 56.08 MHz | **56.72 MHz** | +0.64 MHz |
| 最小周期 | 17.8320 ns | 17.6318 ns | −0.2002 ns |
| WNS vs 2 ns | −15.8313 ns | −15.6312 ns | +0.2001 ns |

## 频率实验记录

squash recovery 两级化的两版实验（Fmax +1.9% / +4.0%，IPC -1.8%）未达到
保留阈值，对应 WIP 分支 `feat/freq-recovery`，未合并。CDB 输出打一拍实验
（Fmax +3.2%、IPC -4.4%）也不保留，但暴露并修复了 complete FIFO 的
same-cycle push/squash 覆盖 bug（`36e4302`，已合入 `main`）。IQ/PRF 分开
实验达到 **Fmax +29.8%（70.04 MHz）**，但暴露 load/store issue 循环等待，
6 个 case 死锁；WIP 分支 `feat/pipeline-iq`（`9a7f9ff`）保留作 replay
重构参考。完整记录见 `docs/experiments/freq-log.md`。

## 参数扫描与 ROB16 修复（2026-10-22）

### 扫描结果（`make perf`，同 RTL）

| 配置 | ROB | PRF | RS | LSQ | I$ / bank | BTB/BHT | IPC geomean | diagnose 面积 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 默认 | 32 | 64 | 8 | 8 | 2KB | 64/256 | **0.6380** | 25,134.9 µm² |
| A | 16 | 48 | 8 | 8 | 2KB | 64/256 | 0.5936 | 未单独综合 |
| B2 | 16 | 48 | 8 | 8 | 1KB | 32/128 | 0.5924 | 未单独综合 |
| C2 | 16 | 48 | 8 | 16 | 1KB | 32/128 | **0.6311** | **20,262.8 µm²**¹ |
| C3 | 16 | 48 | 4 | 16 | 512B | 16/64 | 0.5917 | 未单独综合（预计接近 18k） |

¹ C2 的 diagnose 综合早于 `ab00273`；该修复只给 ROB 提交路径增加
`!recover_valid` 门控，面积极小，但严格精确值需在最终 RTL 上重跑。

结论：

1. **LSQ=16 是 ROB16 配置下恢复 IPC 的关键**：C2 比 B2 多 +0.039 IPC，
   代价是 LSQ 面积约 +1.17k。
2. **C2 在 20.3k 面积下保持 0.631 IPC**，是当前最接近阶段 2 面积门槛的
   可用配置；但距 18k 仍差约 2.26k，且 IPC 距 0.845 很远。C2 的完整
   实验档与复现命令见 `docs/configs/c2-area.md`。
3. **C3 已接近 18k，但 IPC 只有 0.5917**，低于阶段 1 的 0.6；单纯压参数
   无法同时满足面积和 IPC。
4. `ROB=32 + PRF=48` 会发生资源型死锁：32 个 ROB 在飞表项加上 32 个
   架构映射需要约 64 个物理寄存器，PRF48 不足。该组合不应作为候选。

### ROB16 死锁根因与修复（`ab00273`）

ROB 在 `recover_valid` 那一拍仍然允许更老的表项提交。rename 此时正在
整体装载恢复快照，会忽略 commit 反馈，导致 ROB 的 crat/free 更新与 rename
free list 失步；ROB16 下 recovery 频繁，tag 泄漏累积后 ROB 满且头部表项
永远不完成。

修复：

```systemverilog
assign commit_valid = commit_valid_int & {W{!flush_young && !recover_valid}};
assign commit_halt  = commit_halt_int && !flush_young && !recover_valid;
```

效果：

- C2（ROB16/PRF48）从 hanoi 超时变为 **19/19 PASS**
- 默认配置仍 19/19 PASS，IPC 0.6380 不变
- `sh test/run_all.sh` ALL PASS（ROB 单测期望已同步更新）

### 频率关键路径（C2 diagnose）

- 关键路径：`u_rob → u_backend → u_lsu → u_cdb → u_iq`
- 属于 **squash/recovery 控制路径**，不是单纯 ALU 乘法器
- C2 diagnose：20,262.763 µm² / 53.44 MHz / 18.7129 ns
- 下一步若继续冲频率，需要流水化 squash/recovery 或缩短 `rob_seq` 查找，
  单纯参数收缩只能小幅改善 Fmax
