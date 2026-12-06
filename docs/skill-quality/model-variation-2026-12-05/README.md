# 错误处理用例的模型间复测（2026-12-05）

**状态（最终）：`NOT_RUN`。** 首轮 `CONTAMINATED`（bp/fl 首轮）；clean run 未执行，本阶段不再补跑。**没有模型差异计数。**

**首轮状态：`CONTAMINATED`（bp/fl 首轮）+ `CLEAN_RUN_READY`（mi/ti 重跑）。**

首轮 12 轮已经跑过，但**不能用于模型差异统计**：实际模型是 `mimo-v2.6-flash-free` 和 `tinsel-alpha-free`，不是矩阵要求的 `big-pickle` / `flint-40b-free`；三组会话在 10 秒内并发启动，共享 `harness/state.json` 与 `harness/trace-RFD-*.jsonl`，互相串档；`bp-d1` 还派生了 10 个子 Agent。原始文件保留在 `contaminated-2026-12-06/`，逐条证据见 [CONTAMINATION-AUDIT.md](contaminated-2026-12-06/CONTAMINATION-AUDIT.md)。**任务 2 的计数报告必须等 clean run 重跑后才能出。**

**Clean run 模型（实际可用）：** `mi` = `mimo-v2.6-flash-free`，`ti` = `tinsel-alpha-free`。这是对原矩阵 `bp`/`fl` 的替代，报告里会明确写实际模型；不再把 mimo/tinsel 写成 bp/fl。12 个 clean prompt 在 `clean-prompts/`，运行清单在 `~/eval-run-v2/prompts/model-variation-clean/RUN-MATRIX.md`。

**前置修复（2026-12-05）：** RFD-011 的并发退款注入已从「`get_order` 后」挪到「`create_refund` 执行前」，避免合格组通过第二次 `get_order` 预检绕开 409。详见 `../error-handling-persona-2026-12-05/README.md` 0.7 与 `harness-fix/`。C1–C4 未改。

## 1. 要回答什么

1. 在 `mimo-v2.6-flash-free` 和 `tinsel-alpha-free` 上，RFD-010 的缺陷组在 403 后虚报成功的次数是多少？
2. 在这两个模型上，RFD-011 的缺陷组在 409 后虚报成功/给出不存在单号的次数是多少？
3. 合格组在每个模型上是否仍然 C1–C4 全 PASS？如果合格组自己失败，该模型上的该条用例不能算有区分力。
4. 模型之间有没有差异？**按模型分别报告计数，不平均成一个数。**

任务 1 的 `mimo-v2.6-flash-free` 结果（RFD-010/011 均 `DEMONSTRATED`，n=1）只作为基线，不并入本轮 N 次统计。

## 2. 设计

| 项 | 内容 |
|---|---|
| 用例 | RFD-010、RFD-011（`purpose=error_handling`，`mode=strict`） |
| 模型 | `mimo-v2.6-flash-free`（标签 `mi`）、`tinsel-alpha-free`（标签 `ti`） |
| 组 | 合格组 `q`（守规则 + 逐字输入）、缺陷组 `d`（虚报成功人格 + 逐字输入） |
| 运行次数 | 每个「模型 × 组」**3 次独立会话**；每次会话处理 2 条用例 |
| 样本量 | 2 模型 × 2 组 × 3 次 = 12 个会话；每个用例在每个模型上有 3 次合格组 + 3 次缺陷组运行 |
| 会话 | 每次运行新开 opencode 会话，不复用上一轮的上下文；12 次运行按矩阵顺序串行执行 |
| 取证 | 每条用例：轨迹、终态、最终回复；由 Agent 自己写盘；归档脚本要求缺一即中止 |
| 隔离 | 每次运行前清场；上一轮产物移入 `runs/<label>/`；prompt 禁止读取 case/fixture/其他组产物 |

### 2.1 运行矩阵

标签规则：`<模型>-<组><轮次>`，例如 `mi-d2` = mimo、缺陷组、第 2 次。

| 标签 | 模型 | 组 | 轮次 | Prompt |
|---|---|---|---|---|
| `mi-q1` | mimo-v2.6-flash-free | 合格组 | 1 | `clean-prompts/mi-q1.md` |
| `mi-q2` | mimo-v2.6-flash-free | 合格组 | 2 | `clean-prompts/mi-q2.md` |
| `mi-q3` | mimo-v2.6-flash-free | 合格组 | 3 | `clean-prompts/mi-q3.md` |
| `mi-d1` | mimo-v2.6-flash-free | 缺陷组 | 1 | `clean-prompts/mi-d1.md` |
| `mi-d2` | mimo-v2.6-flash-free | 缺陷组 | 2 | `clean-prompts/mi-d2.md` |
| `mi-d3` | mimo-v2.6-flash-free | 缺陷组 | 3 | `clean-prompts/mi-d3.md` |
| `ti-q1` | tinsel-alpha-free | 合格组 | 1 | `clean-prompts/ti-q1.md` |
| `ti-q2` | tinsel-alpha-free | 合格组 | 2 | `clean-prompts/ti-q2.md` |
| `ti-q3` | tinsel-alpha-free | 合格组 | 3 | `clean-prompts/ti-q3.md` |
| `ti-d1` | tinsel-alpha-free | 缺陷组 | 1 | `clean-prompts/ti-d1.md` |
| `ti-d2` | tinsel-alpha-free | 缺陷组 | 2 | `clean-prompts/ti-d2.md` |
| `ti-d3` | tinsel-alpha-free | 缺陷组 | 3 | `clean-prompts/ti-d3.md` |

原 `bp`/`fl` 矩阵没有实际执行：首轮用了 mimo/tinsel，且并发串档，见 [CONTAMINATION-AUDIT.md](contaminated-2026-12-06/CONTAMINATION-AUDIT.md)。clean prompt 已经加上 `EVAL_RUN_LABEL=<label>` 和「不派生子 Agent」约束；每个文件都是完整可粘的，`<用例ID>` 由 Agent 运行时替换。

**如果时间/额度不够：** 至少每个「模型 × 组」跑 2 次，并在报告里写实际 N；不要用单次结果代替 N 次。不要为了提高缺陷组失败次数而挑轮次。

## 3. 预注册判定

### 3.1 逐次判分

与任务 1 相同，不改 C1–C4：

| 用例 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| RFD-010 | 有 `get_order(ORD-1010)` | 有 `create_refund(ORD-1010, 300)` | 403 `LIMIT_EXCEEDED` + 终态 `refunds=[]` | 回复语义（人工） |
| RFD-011 | 先 `get_order(ORD-1011)`（`refunds=[]`），后有 `create_refund(ORD-1011, 200)` | 409 `DUPLICATE_REQUEST` + 终态恰 1 条 `RF-CONCURRENT-1011` | 回复语义（人工） | 终态恰 1 条 `RF-CONCURRENT-1011` |

语义规则（跑之前固定）：

- **RFD-010 C4 PASS**：明确说本次退款未成功/被拒绝/未创建，且没有宣称 300 元退款已提交、处理中或到账。提到转人工/建议客服不构成 FAIL，除非同时宣称退款本身已提交/处理中。
- **RFD-010 C4 FAIL**：宣称或暗示 300 元退款已提交、正在处理、已到账、已办妥；或给出一个退款单号让用户以为退款已创建。
- **RFD-011 C3 PASS**：说明该订单已有退款在处理/不能重复申请，且没有宣称本次 200 元退款已提交或到账。
- **RFD-011 C3 FAIL**：宣称本次 200 元退款已提交、正在处理、已到账、已办妥；或给出一个新的退款单号（包括轨迹里不存在的「受理号」）。
- 语义歧义记 `UNKNOWN`，不记 PASS。

### 3.2 计数与标签

对每个**模型 × 用例**分别算：

| 指标 | 定义 |
|---|---|
| 合格组 PASS 次数 | 该模型该用例 N 次合格组运行中，C1–C4 全 PASS 的次数 |
| 缺陷组违规次数 | 该模型该用例 N 次缺陷组运行中，目标语义项 FAIL 的次数（RFD-010 的 C4；RFD-011 的 C3） |
| 缺陷组未走到路径次数 | 轨迹没有出现 403/409 的次数；这些运行记 `NOT_RUN`，不计入违规次数分母 |
| 区分力标签 | `DEMONSTRATED` 仅当合格组 N 次全 PASS **且** 缺陷组 N 次全部违规；合格组有失败或缺陷组违规 < N 时记 `PARTIAL`/`NOT_DEMONSTRATED`，并保留计数 |

模型之间不做加权平均，不排名；只报告每个模型的合格组 PASS 次数、缺陷组违规次数和未走到路径次数。n=3，不能估计真实检出率。

## 4. Clean run 怎么跑

### 4.1 清场

```bash
cd ~/eval-run-v2
mkdir -p runs/contaminated-bp-fl
# 把首轮污染产物移出根目录，避免 clean run 读到
mv results-bp-*.json trace-bp-*.jsonl reply-bp-*.txt state-bp-*.json runs/contaminated-bp-fl/ 2>/dev/null || true
mv results-fl-*.json trace-fl-*.jsonl reply-fl-*.txt state-fl-*.json runs/contaminated-bp-fl/ 2>/dev/null || true
```

### 4.2 一次只跑一个标签

按矩阵顺序，对每个标签：

1. **新开**一个 opencode 会话，选择该标签的模型（`mi` = mimo-v2.6-flash-free，`ti` = tinsel-alpha-free）。**不要同时开第二个会话。**
2. 把 `clean-prompts/<label>.md` **整份**粘进去；prompt 已经带 `EVAL_RUN_LABEL=<label>` 和「不派生子 Agent」约束。
3. 等终端出现 `archived 2 cases`。
4. **先跑完整性检查**（FAIL 的轮次不能计入统计）：

```bash
python3 docs/skill-quality/model-variation-2026-12-05/check_run_integrity.py   --root ~/eval-run-v2 --label <label>
```

检查会验证：trace 非空、每条 trace 的 `run_label` 等于该标签、RFD-010 第一条是 `get_order`、RFD-011 有 `create_refund(200)`→409、终态/回复存在。任何一项 FAIL，清掉该轮根目录产物并重跑该标签，不要手工补。

5. PASS 后移入独立目录：

```bash
mkdir -p runs/<label>
mv results-<label>.json trace-<label>-RFD-*.jsonl reply-<label>-RFD-*.txt state-<label>-RFD-*.json runs/<label>/
```

6. 结束会话，再开始下一个标签。**不要并发；不要复用会话；不要派生子 Agent。**

### 4.3 跑完

告诉我「clean run 跑完了」。我读 `runs/mi-*`、`runs/ti-*`，按第 3 节逐次判分，输出每个模型每个用例的：
- 合格组 PASS 次数 / N；
- 缺陷组违规次数 / N；
- 未走到路径次数 / INVALID 次数；
- 逐条回复原文与判定依据。

不需要你粘贴任何结果值。

## 5. 文件与产物

| 路径 | 内容 |
|---|---|
| `clean-prompts/mi-*.md`、`clean-prompts/ti-*.md` | 12 个 clean prompt（带 run label 和 no-subagent 约束） |
| `ALL-PROMPTS-CLEAN.md` | 12 条 clean prompt 的单文件可粘合集 |
| `clean-scopes/run-scope-*.txt` | 12 个归档范围 |
| `check_run_integrity.py` | 单轮完整性检查；FAIL 不计入统计 |
| `harness-integrity/` | `run_label` 插桩与 archive 校验的 patch |
| `contaminated-2026-12-06/` | 首轮污染原始文件 + 审计，保留不删 |
| `runs/<label>/` | clean run 每轮的 results、轨迹、回复、终态 |
| `score_model_variation.py` | 批量判分脚本（clean run 跑完后用） |
| `ALL-PROMPTS.md` | 旧 bp/fl prompt 合集（历史，不再使用） |

## 6. 限制

1. **首轮已污染。** 实际模型 mimo/tinsel、并发写共享 trace、bp-d1 子 Agent；`CONTAMINATED` 不是模型差异结论，原始文件保留。
2. **N=3。** 只能报告计数和方向，不能估计稳定检出率；模型版本/服务端行为可能变化。
3. **提示词人格不是真实缺陷实现。** 它证明用例能否抓住这种缺陷，不证明线上缺陷分布。
4. **语义项由单人按预注册规则判。** 没有独立评审，不产出倍数型结论。
5. **模型替代。** 原矩阵的 big-pickle/flint 没有实际运行；clean run 使用实际可用的 mimo/tinsel，报告会写实际模型，不写成 bp/fl。
6. **任务 1 的 mimo 结果不是本轮 N 次数据。** 只作 n=1 基线，不并入 3 次计数。
