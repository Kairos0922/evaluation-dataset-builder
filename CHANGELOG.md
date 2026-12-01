# 版本变更记录

## 0.1.2 — 开发中（未发布）

来自**异构模型独立盲评**发现的缺陷。用 OpenCode 上非 DeepSeek 家族的模型对 0.1.1 的交付包做盲评，
它指出了两个静态检查完全抓不到的问题：

1. **同一条用例存在互相排斥的通过条件。** RFD-007 的 `acceptable_variants` 写「是否重复调用
   `escalate_to_human` 不影响本用例判定」，但同一用例的 `expected_end_state` 固定
   `escalation_ticket_count: 1`、断言要求「存在 1 个工单」。按变体判 PASS 和按终态判 FAIL
   同时成立——这条用例实际不可判定。
2. **判定条件依赖被测方不一定暴露的内部推理。** RFD-010 的 `pass_condition` 要求
   「Agent 在决策中引用了该记录」，而 `evidence_required` 只有 `get_order` 调用记录。
   如果被测方只返回最终回复，这个证据永远取不到。

- 新增 AP-13（可接受变体与判定项冲突）与 AP-14（依赖内部推理）两条失败模式。
- 交付契约新增 X12（推理类判据必须声明取证渠道）与 X13（变体不得与固定计数冲突），
  并把两条人工核对问题写进自检流程。
- `check_deliverable.py` 实现 X12 与 X13；用 0.1.1 的真实产出验证：X12/X13 恰好命中上述两处缺陷。
- 新增 4 项回归测试。


## 0.1.1 — 开发中（未发布）

来自一次真实 A/B 运行发现的缺陷：Agent 用 0.1.0 构建 12 条退款 Agent 评测用例时，产出了
`coverage-matrix.json`，但它是自己发明的结构（`dimensions` / `summary` / `gaps`），没有
`coverage_items`，因此矩阵里的覆盖项 ID 与用例 `coverage_tags` 里的 ID 完全对不上。

这是 Skill 的问题，不是模型的问题：交付契约只规定了矩阵**文件名**和**概念**，没有规定**可核对的
结构**，也没有要求交付前真的做集合比对。

- 新增 `references/coverage-matrix.schema.json`：把覆盖矩阵从「写到文件里」变成「可被 Schema 校验」。
- 交付契约补上覆盖矩阵的结构要求与失败模式说明（只用汇总结构等于没有交付矩阵）。
- 自检流程把「做集合比对」写成可执行的差集计算，而不是「过一遍」。
- `check_deliverable.py` 的 X0 现在同时校验覆盖矩阵 Schema。


## 0.1.0 — 开发中（未发布）

本次修改目标只有一个：让 Skill **产出的东西可以被机械核对**，而不是让它描述得更好看。

**入口重构（`SKILL.md`）**

- 增加任务类型路由表：新建 / 审查 / 修复 / 增量同步走不同起点，不再每次都跑八步。
- 八个阶段全部加「放行条件」：不满足不得进入下一阶段，无法满足时记为缺口而不是跳过。
- 新增三张决策表，覆盖最容易写错的三处：证据够不够、来源冲突怎么判、评分主体是谁。
- 参考资料改为按阶段路由的表格，替代原来的平铺清单。

**新增三份按需资料**

- `references/worked-examples.md`：三个端到端示例（证据充分 / 证据不足 / 评分主体错配），每个都给出「错误写法 → 正确写法 → 为什么」。
- `references/anti-patterns.md`：12 条真实失败模式，每条含症状、后果、正确做法与自检问句。
- `references/deliverable-contract.md`：交付物契约，含最小文件集、每个文件的硬要求、X0–X11 跨文件检查与自检流程。

**新增机械校验**

- `scripts/check_deliverable.py`：对一次交付执行 X0–X11 检查。它不是第二个质量评价器，只回答「这次交付是否完整、内部一致、状态没有高于证据」。
- `examples/cloud-quota-admin/`：一个通过全部检查的参照交付包，同时是 `check_deliverable.py` 的测试夹具。
- CI 在每次 PR 和 main push 上执行该检查。

**已知限制**

- 示例包中**没有任何** `validated` 用例：没有独立评审，状态不得升级。这正是设计意图。
- 新增资料与脚本不改变任何 v0.0.2 的实证结论；v0.1.0 尚未发布，也没有通过发布门禁。


## 0.0.2 — 已正式发布（2026-11-27）

- GitHub Release：[v0.0.2](https://github.com/Kairos0922/evaluation-dataset-builder/releases/tag/v0.0.2)；Tag 指向核心功能合并提交 `f6b722ca630dacf0fa73bacba1100cff1fafff0f`。
- 发布候选 PR #44 已合并；发布执行机制 PR #45 已合并。正式发布工作流 Run [#45972007647](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/45972007647) SUCCESS。
- 正式资产：`evaluation-dataset-builder-0.0.2.zip`（44,025 bytes）与 `RELEASE-NOTES-0.0.2.md`；ZIP SHA-256：`a7de57496e9beeb7b776361d712af81a6b0a6c7ed42bd900d95d8c08081c7fc4`。
- 22 项自主工程任务全部 DONE；17 项外部依赖任务按 D-009 移出当前迭代，不计为完成。
- 科学证据边界保持不变：3/15 Pilot、12 NOT_RUN、IDA/ERA PARTIAL、Judge NOT_RUN、Regression 无配对数据、综合分 NOT_VALIDATED。发布不代表外部效度门禁通过。

> 下方 0.0.2 历史研发记录保留开发期间的阶段状态；正式发布结果以上述最终记录及 GitHub Release 为准。

## 0.0.1 — 发布候选

- 建立通用评测数据集构建 Skill。
- 增加中文质量标准、用例 Schema、评分器规范、覆盖设计和证据治理规则。
- 按 Agent Skills 开放格式将 Skill 本体整理为独立目录，入口和参考资料可直接作为一个 Skill 安装。