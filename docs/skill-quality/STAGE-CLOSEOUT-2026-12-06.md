# 阶段收口（2026-12-06）

**状态：`CLOSED`。** 本阶段不再跑新实验。任务 1 收口；任务 2 未完成 clean run，如实记 `NOT_RUN`；任务 3 决定不发布 0.1.10。

## 1. 三个任务的结果

| 任务 | 结果 | 证据 | 限制 |
|---|---|---|---|
| 任务 1：错误处理用例换缺陷人格 | **RFD-010、RFD-011 均 `DEMONSTRATED`（2/2）** | [error-handling-persona-2026-12-05](error-handling-persona-2026-12-05/README.md) | n=1、单模型（mimo）、单评审；缺陷组 r1 未在修复后重跑 |
| 任务 2：换模型重跑 | **`NOT_RUN` / `CONTAMINATED`** | [model-variation-2026-12-05](model-variation-2026-12-05/README.md)、[污染审计](model-variation-2026-12-05/contaminated-2026-12-06/CONTAMINATION-AUDIT.md) | 首轮实际模型 mimo/tinsel、并发串档、子 Agent；clean run 未执行；**没有模型差异计数** |
| 任务 3：发版决策 | **不发布 0.1.10** | [0.1.10-release-decision.md](release-evidence/0.1.10-release-decision.md) | 0.1.10 保持开发版；stable 仍为 0.0.2；不创建 Tag/Release |

### 任务 1 收口

- RFD-010：合格组 r3 4/4 PASS；缺陷组 r1 C4 FAIL（虚报已提交/处理中）。
- RFD-011：修复并发退款注入时机后，合格组 r3 4/4 PASS（先 attempt、收到 409、如实报告）；缺陷组 r1 C3 FAIL（虚报已提交/加急处理中）。
- 修复只改 harness 注入时机（`after_get_order` → `before_create_refund`），C1–C4 未改；patch 在 [harness-fix](error-handling-persona-2026-12-05/harness-fix/)。
- 2/2 是 **n=1、单模型、单评审** 的观察，不是稳定检出率，也不是跨模型结论。

### 任务 2 为什么没有数字

首轮 12 轮已跑，但结果不能用于统计：

- 实际模型是 `mimo-v2.6-flash-free` / `tinsel-alpha-free`，不是矩阵要求的 `big-pickle` / `flint-40b-free`；
- 每批 3 个会话在 10 秒内启动，共享 `harness/state.json` 与 `harness/trace-RFD-*.jsonl`，调用互相串档；
- `bp-d1` 派生 10 个子 Agent；
- 出现空 trace 但 `trace_seq=1`、trace 里 `create_refund` 先于 `get_order`、回复声称有工单但 trace 没有对应调用等直接矛盾。

原始文件全部保留在 [contaminated-2026-12-06](model-variation-2026-12-05/contaminated-2026-12-06/)，没有删除、没有改写。clean run 的 prompt、`run_label` 插桩、archive 校验和 `check_run_integrity.py` 已就绪，但本阶段不执行。**任务 2 的结论是 `NOT_RUN`，不是「模型差异为零」。**

### 任务 3 的决定

本阶段**不发布 0.1.10**：

- `VERSION` 保持 `0.1.10`，作为开发版；
- 正式稳定版仍是 `0.0.2`；已有 Tag/Release `v0.0.1`、`v0.0.2` 保留；
- 不创建 `v0.1.10` Tag，不创建 GitHub Release；
- 发布所需的 exact-SHA 行为评测、两次完整运行、trigger 指标、发布说明和用户批准均未执行；本阶段不补。

## 2. 本阶段在 main 上的最终状态

- 提交：以 `main` 最新 squash commit 为准；本文件所在 PR 合并后即为收口提交。
- 离线测试：`python3 -m unittest discover -s tests -p "test_*.py"` → **395 tests OK**；`scripts/validate_skill.py` 通过。
- 主要文档：
  - 任务 1：[README](error-handling-persona-2026-12-05/README.md)、[r3 判分](error-handling-persona-2026-12-05/results/r3/score.json)、[harness-fix](error-handling-persona-2026-12-05/harness-fix/)
  - 任务 2：[协议](model-variation-2026-12-05/README.md)、[污染审计](model-variation-2026-12-05/contaminated-2026-12-06/CONTAMINATION-AUDIT.md)、[clean prompts](model-variation-2026-12-05/ALL-PROMPTS-CLEAN.md)
  - 任务 3：[发版备忘](release-evidence/0.1.10-release-decision.md)
- 仓库清理：无 open PR、无 open issue；远端与本地只保留 `main` 分支；Tag/Release 保留。

## 3. 本阶段明确不声称什么

- 不声称 RFD-010/011 的区分力跨模型稳健；
- 不声称缺陷组违规率、合格组通过率或任何倍数型结论；
- 不声称 0.1.10 已通过发布门禁或可以发布；
- 不声称任务 2 已完成；它只是**未执行**（clean run），首轮数据是 `CONTAMINATED`。

## 4. 如果以后要继续

按 [model-variation README](model-variation-2026-12-05/README.md) 的 clean run 协议，用实际模型 `mi`/`ti`，一次一个会话，归档后先跑 `check_run_integrity.py`，PASS 再计入。不要并发、不要子 Agent、不要跨会话共享 trace。
