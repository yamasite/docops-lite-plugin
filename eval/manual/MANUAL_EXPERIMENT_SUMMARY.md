# 手册级文档实验总结

## 结论

本轮实验不能证明 DocOps Lite 提升了文档质量、任务成功率或 Human-Agent
Steering 效率。它应被定义为一次**手册语料上的流水线回归测试**，而不是产品
效能实验。

本轮能够支持的结论只有：

1. 12 套官方手册均满足预先定义的语料纳入条件。
2. 83 条人工标注的断言都能解析到固定提交中的具体文本行。
3. DocOps Lite 的 lint 和 evidence gate 能按照预先提供的标注稳定生成结果。
4. 在当前十槽门禁下，常规手册普遍缺少明确的 Agent 重试、幂等和终止约束。

## 实验目的

此前 168 个开源项目实验主要使用 README、安装说明和简短入门文件。它们只能
用于观察入口文档中的证据覆盖情况，不能代表对完整产品手册的测试。

本轮建立独立的 manual track，回答一个更窄的问题：

> 当输入是官方维护、固定版本、多章节的手册时，现有来源约束流水线能否解析
> 人工标注的证据，并按照十个证据槽执行门禁？

## 语料标准

每个样本必须同时满足：

- 来自项目官方上游仓库。
- 固定到完整 commit SHA。
- 仓库与所选文档具有允许使用的开源或开放内容许可证。
- 至少包含三个相互关联的手册章节。
- 至少两个章节属于安装、入门、教程、运维、排错或清理等过程型内容。
- 非许可证正文不少于 12 KiB。
- README 不承担操作证据。
- 每条支持性断言都能定位到固定快照中的具体文本行。

语料资格由 `validate_corpus.py` 检查。章节关联性和过程型分类仍是人工策展
判断，不是自动语义判定。

## 样本

| 手册 | 章节数 | 过程型章节 | 正文大小 | 已标注断言 |
|---|---:|---:|---:|---:|
| The Rust Programming Language | 4 | 3 | 25,678 B | 7 |
| Django Documentation | 4 | 3 | 41,068 B | 6 |
| Flask Documentation | 4 | 3 | 38,722 B | 7 |
| FastAPI Documentation | 4 | 4 | 47,084 B | 6 |
| Vue Documentation | 4 | 3 | 35,126 B | 6 |
| Vite Documentation | 4 | 4 | 57,750 B | 6 |
| Kubernetes Documentation | 5 | 5 | 45,728 B | 8 |
| Helm Documentation | 4 | 4 | 38,408 B | 7 |
| Prometheus Documentation | 4 | 3 | 23,046 B | 6 |
| Godot Documentation | 5 | 4 | 31,290 B | 7 |
| PostgreSQL Manual | 4 | 4 | 324,084 B | 9 |
| Transformers Documentation | 4 | 4 | 46,146 B | 8 |
| **合计** | **50** | **45** | **754,130 B** | **83** |

所有操作证据均来自上述手册章节，README 操作证据数为 0。另有 13 个许可证
文件，因此共保存 63 个上游来源文件和 12 份 provenance 记录。

## 固定任务与判定

固定任务是：仅使用授权的手册章节，生成一页同时面向人和 Agent 的本地
first-success quickstart。

release_ready 要求以下十个槽位都有来源支持：

| 槽位 | 含义 |
|---|---|
| task | 任务目标和范围 |
| prerequisites | 环境、依赖和权限 |
| inputs | 必填输入及约束 |
| steps | 有序操作步骤 |
| success | 可观察成功信号 |
| recovery | 失败识别和恢复动作 |
| side_effects | 状态变化和副作用 |
| idempotency | 重复执行语义 |
| retry | 重试条件和边界 |
| termination | 明确停止条件 |

只要缺少一个槽位，结果即为 evidence_blocked。产品实际执行和独立盲审不属于
本轮范围，均记录为 not_run。

## 结果

| 手册 | 覆盖槽位 | 结果 |
|---|---:|---|
| Rust | 7/10 | evidence_blocked |
| Django | 7/10 | evidence_blocked |
| Flask | 9/10 | evidence_blocked |
| FastAPI | 7/10 | evidence_blocked |
| Vue | 6/10 | evidence_blocked |
| Vite | 7/10 | evidence_blocked |
| Kubernetes | 9/10 | evidence_blocked |
| Helm | 9/10 | evidence_blocked |
| Prometheus | 5/10 | evidence_blocked |
| Godot | 7/10 | evidence_blocked |
| PostgreSQL | 9/10 | evidence_blocked |
| Transformers | 9/10 | evidence_blocked |

验证结果：

- 12/12 语料通过纳入检查。
- 12/12 生成文档通过 release lint，blocker 为 0。
- 12/12 被 evidence gate 阻断。
- expected outcome 与 actual outcome 为 12/12 一致。
- 47 项 lint 和 evidence 单元测试通过。
- 产品执行：not_run。
- 独立盲审：not_run。

缺失槽位分布：

| 缺失槽位 | 手册数 |
|---|---:|
| retry | 10 |
| idempotency | 8 |
| termination | 7 |
| recovery | 3 |
| side_effects | 1 |

## 可以如何解释

手册语料比入口文档提供了明显更完整的过程信息。Flask、Kubernetes、Helm、
PostgreSQL 和 Transformers 已覆盖 9/10 槽位。主要剩余缺口集中在传统手册
很少明确表达的 Agent 执行约束，而不是安装命令或成功信号。

这说明当前十槽模型能暴露“人类通常可以自行判断、Agent 却缺少明确边界”的
信息，例如：

- 失败后可以重试几次，以及何时必须停止。
- 重复执行创建、安装或初始化命令是否安全。
- 看到成功输出后是否应退出长运行进程或执行清理。

## 不能如何解释

以下结论均不能从本轮结果推出：

- DocOps Lite 比无插件条件生成了更好的文档。
- DocOps Lite 提升了 Agent 或用户完成任务的成功率。
- 12 套手册质量不合格。
- evidence_blocked 的文档不能用于人工操作。
- 十槽门禁本身具有合理的 Precision 或 Recall。
- 插件降低了人工投入或提高了受控自治比例。

原因是：

1. `supported`、`slots` 和 `expected_outcome` 在运行前由同一流程人工写入。
2. evidence gate 校验的是输入标注的一致性，不会独立发现事实。
3. 没有无插件、仅规范和完整插件三组配对对照。
4. 没有独立 Agent 在隔离条件下完成真实写作任务。
5. 没有执行生成文档，也没有盲审。
6. 样本是目的性选择，不能直接外推到所有开源手册。

因此，当前的 expected/actual 一致率只能证明 runner 的机械一致性，不能作为
产品效果指标。

## 有效性判断

| 维度 | 判断 | 原因 |
|---|---|---|
| 流水线回归 | 有效 | 固定输入、快照哈希、断言定位和门禁结果可复现 |
| 语料合规审计 | 有限有效 | 结构和许可证可检查，章节关联性仍依赖人工判断 |
| 门禁行为验证 | 有效 | 能确认缺槽时阻断、完整槽位时放行的既有机制 |
| 文档质量评估 | 无效 | 没有独立写作产物和盲审 |
| 产品效能评估 | 无效 | 没有对照组、随机化和真实执行 |
| 因果结论 | 无效 | 结果由预先标注直接决定 |

## 后续有效实验

若要验证 DocOps Lite 的实际效能，应重新建立配对实验：

1. 从手册语料中抽取未经人工槽位标注的任务包。
2. 对同一任务随机运行无插件、仅提供规范、完整插件三种条件。
3. 隔离各次运行上下文，避免答案泄漏。
4. 由独立 Agent 生成文档，记录工具调用、人工确认和耗时。
5. 在可控环境实际执行文档，并记录首轮成功率、恢复成功率和副作用。
6. 由不知道实验条件的评审者按统一 rubric 盲评。
7. 预先定义主要指标、失败判据和排除规则。
8. 使用配对统计比较任务完成率、事实错误率、人工介入次数和恢复成本。

在完成上述实验前，项目对外只能声称已建立可复现的证据门禁回归集，不能声称
插件效能已得到验证。

## 复现

```bash
python3 eval/manual/build_manifest.py
python3 eval/open-source/run_benchmark.py \
  --manifest eval/manual/round-1/manifest.json \
  --output-root eval/manual/round-1
python3 eval/manual/validate_corpus.py
python3 eval/manual/summarize.py
uv run --with pytest python -m pytest \
  scripts/test_docops_lint.py scripts/test_docops_evidence.py
```

结构化结果位于 `eval/manual/reports/manual-round-1.json`，逐项目报告位于
`eval/manual/round-1/`。
