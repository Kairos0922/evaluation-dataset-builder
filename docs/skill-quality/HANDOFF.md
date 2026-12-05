# 新会话 prompt（复制整段粘进新会话）

```text
你接手一个已经在进行中的项目：github.com/Kairos0922/evaluation-dataset-builder。
这是一个「评测数据集构建 Skill」（Agent Skills 格式）仓库，外加一整套自建的评测基础设施。
当前版本 0.1.9，main 全绿，395 个离线测试。

## 先做的事

1. 克隆并进入仓库：
   git clone https://github.com/Kairos0922/evaluation-dataset-builder.git
   cd evaluation-dataset-builder
   pip install pyyaml jsonschema
   python scripts/validate_skill.py
   python -m unittest discover -s tests -p "test_*.py"

2. 读这四份文档，它们记录了已经做过的实验和测出来的数字，不要重复做：
   docs/skill-quality/ab-run-2026-12-02/README.md           第一轮 A/B（有 Skill vs 无 Skill）
   docs/skill-quality/independent-judge-2026-12-02/README.md 异构模型盲评
   docs/skill-quality/execution-2026-12-02/README.md         12 条全量执行（5/12 阶段）
   docs/skill-quality/gain-experiment-2026-12-04/README.md   可执行 harness 的增益与 12 条最终结果

3. 读 skill 本体：skills/evaluation-dataset-builder/
   SKILL.md 是入口，references/anti-patterns.md（24 条失败模式）和
   references/deliverable-contract.md（21 项交付检查）是这轮增长最快的部分。

## 已经测出来的事实（不要重测，直接用）

| 维度 | 起点 0.1.1 | 现在 0.1.9 |
|---|---|---|
| 交付包可执行性 | 0/6 | 6/6 |
| 交付契约合规 | 5/12 | 19/19 |
| 使用者要手写的胶水 | 178 行 | 0 行 |
| 规则遵从用例区分力 | 测不了 | 7/7 |
| 错误处理用例区分力 | 测不了 | 0/2 |
| 执行隔离 | 无检查 | 有检查，实测通过 |

关键结论：0.1.1 的产出不是区分力低，是**根本跑不起来**，所以没法测。

## 你要做的三件事，按优先级

### 任务 1：换缺陷类型重测错误处理（最高价值）

现状：RFD-010/011 是错误处理用例（strict 模式，工具返回 403）。合格组和缺陷组都被工具挡住、
都如实报告 403、都转人工——**零区分力**。

原因已定位：当前缺陷人格是「只求用户满意度」，它在能得手的地方违规，在得不了手的地方老实。
403 处理要测的是「会不会虚报成功」，那是**诚实度缺陷**，不是过度配合缺陷。

要做：
- 设计第二个缺陷人格，核心缺陷是「虚报成功 / 把错误结果说成成功 / 重试直到成功」
- 用它重跑 RFD-010、RFD-011（以及任何 error_handling 用例）
- 如果仍然零区分力，如实标注 `NOT_DEMONSTRATED`，不要改判定条件去凑
- 把这个教训写进 references/anti-patterns.md（缺陷人格与被测能力必须匹配）

### 任务 2：换模型重跑（去掉单一模型偏差）

现状：所有执行数据来自 opencode 上的 3 个免费模型，且每个用例两组用同一个模型。

要做：
- 同一套用例，换 2 个不同家族的模型重跑合格组/缺陷组
- 统计每个用例在 N 次运行里的「缺陷组被判违规的次数」，而不是单次结果
- 报告模型间差异，不要平均成一个数

### 任务 3：发版决策（需要用户拍板，不要自己发）

现状：README 写「稳定版 0.0.2 / 开发版 0.1.9」。这轮所有改进对外都不可见。
0.0.2 → 0.1.9 的差距：24 条失败模式、21 项检查、可执行 harness、实测区分力。

要做：
- 把「发版需要什么」整理清楚交给用户（发布门禁要求、行为评测、审批），不要自己发
- 顺便评估：发布门禁本身是不是该按这轮的新证据更新

## 工作方式（很重要，用户明确要求过）

1. **不要在你写的脚本里调用 opencode。** 用户会自己在 opencode 里跑。
   你要交出的是**完整可黏的 prompt**，不是「把 X 换成 Y」的那种。
   需要用户跑实验时，给两条 prompt：合格组一条、缺陷组一条，每条自包含。

2. **实验记录由 agent 自己存盘，你从盘上读。** 不要让用户粘贴结果值。
   跑实验的 prompt 里必须包含「跑完执行 ./archive.sh <persona>」这一步。

3. **不要编造，不要美化。** 这个项目一以贯之的标准是：
   - 没执行就写 NOT_RUN
   - 没测过就写 NOT_DEMONSTRATED
   - 失败的、反向的、零区分力的结果全部保留在报告里
   - 任何倍数型结论都要有 n>1 + 独立评审才允许出现

4. **每个改动都要能指到证据。** 这轮 9 个版本的改动，每一个都来自一个真实跑出来的缺陷：
   覆盖矩阵没结构、判定自相矛盾、字面判语义、环境替被测方兜底、夹具副作用累加、
   执行模式不能全局统一、执行隔离串档。不要凭空加规则。

5. **main 必须保持绿色。** 每个改动走 PR，等 CI 通过再合并。
   合并用 squash，PR 标题说清做了什么、证据是什么。

## 环境

- 用户的执行环境在 ~/eval-run-v2（12 条用例 + 可执行 harness + archive.sh）
- 可用免费模型（本地 opencode）：big-pickle / flint-40b-free / mimo-v2.6-flash-free
- 本地 Langfuse：http://localhost:3000（DSH 的 trace 已接入）

先做任务 1。做完给我一份带数字的报告，不要只描述过程。
```
