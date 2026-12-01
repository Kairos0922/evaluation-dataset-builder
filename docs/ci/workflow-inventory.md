# CI 工作流清单

**更新日期：** 2026-12-02
**原则：** Actions 侧边栏只应列出 main 分支中真实存在的工作流。历史实验留下的一次性 workflow 不再列出，但其运行记录与 artifact 仍可通过下方 URL 直接访问。

## 当前有效工作流

| 文件 | 触发 | 用途 |
|---|---|---|
| `validate.yml` | main push / PR / dispatch | 主门禁：actionlint、Skill 包、Benchmark、轨迹链、数据集 IDA、全量离线测试 |
| `pilot-production.yml` | 仅 dispatch | 受保护的真实 Builder 生产与 WebApp Testing Pilot 链；不自动运行 |
| `package-release-candidate.yml` | PR | 从 `VERSION` 生成运行时 Skill 包并校验归档内容 |
| `behavioral-eval.yml` | 仅 dispatch | 绑定精确候选 SHA 的重复行为评测与对照基线 |
| `judge-calibration.yml` | 指定路径 push / dispatch | 独立 Judge 校准；缺少凭证时报告 NOT_RUN |
| `dsh-smoke.yml` | 见文件 | DSH 冒烟 |
| `dsh-l3-eval.yml` | 见文件 | DSH L3 资产到数据集评测 |
| `dsh-l4-mutation.yml` | 见文件 | DSH L4 变异区分度 |
| `general-agent-benchmark-pilot.yml` | see file | Safety / Robustness 数据集 Pilot |

## 已退役工作流

这些 workflow 文件已从 main 删除，GitHub 侧已注销记录（Actions 列表从 30 项降到 11 项）。**运行记录仍可用 `https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/<id>` 访问**（2026-12-02 用 run 45972007647 与 45189512695 验证）。

### 有意保留在 Actions 列表中的证据锚点

以下两个工作流不在 main 的文件树中，但被刻意保留在列表里，作为可被外部核查的发布 / Pilot 证据入口：

| 工作流 | 记录的运行 |
|---|---|
| `publish-release-v0.0.2.yml` | `45972007647` — v0.0.2 正式发布运行 |
| `publish-release.yml` | `45443113681` — v0.0.1 发布相关运行 |
| `validate-existing-builder-artifact.yml` | `44968128127`（独立验证）、`45291624154`（Pilot 后重验证） |
| `replay-webapp-testing.yml` | `44980451933` — WB-02 / WB-10 试运行 |
| `round4-wb12-deepseek-retry.yml` | `45189512695` / artifact `14824967038` — WB-12 定向重试 |

### 一次性实验脚手架（无被引用证据，已注销）

`adjudicate-archived-pilot.yml`、`adjudicate-existing-pilot.yml`、`adjudicate-round3-pilot.yml`、
`check-deepseek-balance.yml`、`cleanup-invalid-pilot-artifact.yml`、`gold-oracle-replay.yml`、
`local-dsh-ollama-smoke.yml`、`offline-re-adjudicate-pilot.yml`、`openrouter-preflight.yml`、
`oracle-offline-replay.yml`、`pilot-runner-preflight.yml`（722 次运行）、
`probe-alternative-llm-credentials.yml`、`remaining-pilot-dry-run.yml`、`replay-webapp-testing.yml`、
`resume-builder-pilot.yml`、`retry-wb12-only.yml`、`round4-wb12-free-retry.yml`、
`webapp-testing-asset-audit.yml`

## 为什么需要 Tombstone 提交

GitHub 只在**默认分支**删除 workflow 文件时注销该 workflow 记录。上述工作流多在各自实验分支上被删除，因此记录一直残留。2026-12-02 通过「重新加入 → 下一提交删除」两次提交触发注销。

## 不再新建的 CI

在取得新的真实外部证据之前，不再为一次性实验新增 workflow。新的真实运行应复用 `pilot-production.yml` 或直接在用户控制的 Harness 中执行。
