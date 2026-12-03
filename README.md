# DocOps Lite Plugin

面向**没有专职 Technical Writer（TW）** 的团队，提供轻量技术文档 Owner / Documentation Control Plane。文档可能由一名工程师兼职负责，也可能由研发、产品、运营等多人各投入一部分时间协作完成；关键前提是团队里没有一个专职 TW 持续统筹文档工作。

核心交互模式是 **Human-Agent Steering**：人控制目标、事实、范围和风险，Agent
在授权范围内执行研究、规划、写作、维护、验证与交付。

## 团队背景

这类团队通常不是“没人写文档”，而是**没有专职角色持续负责文档**：可能由一名工程师兼职维护，也可能由多人分工协作。贡献者往往只掌握部分上下文，文档工作也容易被功能开发、项目交付等任务打断。常见问题包括：

- 文档工作依赖临时推动，没有稳定 Owner，但可以有多人共同负责。
- 信息和写作时间分散，单个人很难掌握完整上下文。
- 多人协作时容易重复建设、遗漏关联页面或产生口径不一致。
- 文档更新常被视为研发任务的附属工作，难以形成可见、可排期的队列。
- 评审和发布责任不清，不容易判断谁提供事实、谁写作、谁确认、谁收口。

DocOps Lite 不试图替代一个完整 TW 团队，而是补上“没有专职 TW”留下的统筹缺口：无论是一人兼职还是多人协作，都由系统负责研究上下文、拆解任务、维护状态、暴露缺口并推动验证与收口。

## 设计目标（保持轻）
- 用 `docops-wiki/` 中 5 个主状态文件记录资产、队列、证据和阻塞项；需要审计时才增加 `runs/` 运行记录。
- 采用“研究 → 计划 → 写作 → 验证 → 交付”闭环；复杂任务先列任务清单，正文变更先确认计划。
- 把文档、代码仓库、PRD、API 定义和讨论记录作为受控上下文，所有关键事实可回指来源。
- 使用独立 evidence map 检查任务、输入、步骤、安全与恢复等要求是否有来源覆盖，不把文本 lint 通过误当成证据充分。
- 默认产出面向最终用户的文档，并显式区分 `human`、`agent` 和 `dual` 受众。
- 默认生成可审阅的变更，不替团队执行高风险发布；仅在用户明确要求时直接发布。
- 支持处理评审反馈，让文档变更可以继续迭代，而不是一次性交付。

跨命令规范集中在 `assets/docops-contract.md`。五个状态文件模板位于
`assets/state-templates/`，运行记录模板位于 `assets/templates/run-record.md`。
用户文档写作与检查规范位于 `assets/user-facing-docs.md`。
人机职责与决策门禁位于 `assets/steering-protocol.md`。

## 主要命令
- `/docs-init`：初始化项目、文档资产与上下文边界
- `/docs-new`：研究素材、确认计划、创建新文档
- `/docs-maintain`：摄取变更、分析影响、局部更新存量文档
- `/docs-status`：查看项目、队列、证据缺口和质量状态
- `/docs-lint`：运行确定性检查并补充语义质量检查
- `/docs-release`：验证构建并生成审阅快照；默认不直接发布

## 核心 Skills
- `docops-wiki`：状态、资产、来源和任务管理
- `docops-new`：新文档研究、规划与写作
- `docops-maintain`：变更摄取、影响分析与局部维护
- `docops-qa`：确定性 lint、语义检查和发布门禁

## 轻量闭环
1. **Research**：只读取与任务相关的文档、代码、PRD、API 与讨论上下文。
2. **Plan**：复杂任务拆成可检查的任务清单；正文修改前给出更新计划。
3. **Write**：创建或局部修改内容，保留来源与待确认项。
4. **Validate**：运行 lint；若项目已有文档构建命令，再运行原生构建检查。
5. **Deliver**：默认输出 diff/变更摘要/审阅快照；明确授权后才发布。

## 脚本

`scripts/docops_lint.py` 支持文件或目录、文本或 JSON 报告、阶段化严重度、排除
glob、规则级路径范围、带理由的豁免和 JSON 配置。输入目录存在
`.docops-lint.json` 时会自动加载。完整规则语义见 `assets/lint-policy.md`。

`scripts/docops_evidence.py` 独立检查用户任务所需的十个证据槽位、断言级来源
引用和产品执行状态。它不会从正文措辞猜测证据，也不接受 lint 行内豁免。

```bash
python3 scripts/docops_lint.py --input docs --stage review
python3 scripts/docops_lint.py --input docs --publish-target public \
  --stage release
python3 scripts/docops_lint.py --input docs --format json \
  --exclude "generated/**"
python3 scripts/docops_evidence.py \
  --evidence drafts/guide.evidence.json \
  --inventory docops-wiki/inventory.md \
  --stage release
```

两个脚本默认阶段均为 `review`。退出码：`0` 表示无 blocker，`1` 表示输入或
配置错误，`2` 表示发现 blocker。产品必须实际执行时，为 evidence gate 增加
`--require-execution`。

## 验证

规则级测试：

```bash
python3 -m pytest scripts/test_docops_lint.py scripts/test_docops_evidence.py
```

离线评测集位于 `eval/`，包含新文档、存量维护和发布门禁场景。运行实验时只向
被测 Agent 提供对应的 `eval/cases/<case_id>/`，再用隐藏标准答案评分：

```bash
python3 eval/score_eval.py --actual /path/to/run-output
```

最终文档使用 `eval/rubrics/user-facing.md` 做盲评和任务完成测试；完整运行使用
`eval/rubrics/steering.md` 衡量越权动作、无效确认、决策质量和人工投入。

168 个真实开源产品的十四轮**入口文档**来源约束基准位于
`eval/open-source/`。它主要使用 README 和仓库内简短安装/入门文件，覆盖 API
云服务、运行时库、AI 与数据平台、游戏引擎、基础设施、安全、嵌入式系统、
Web 框架、数据库、云原生、机器学习、开发者 CLI、交付平台和多媒体工具。
该数字不代表 168 套手册。每个项目均生成独立的 DocOps 状态、来源快照、
文档产物、lint 和 rubric 结果；第五批起运行独立的 claim-level evidence gate：

```bash
python3 eval/open-source/run_benchmark.py
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-2/manifest.json
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-3/manifest.json
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-4/manifest.json
for round in $(seq 5 14); do
  python3 eval/open-source/run_benchmark.py \
    --manifest "eval/open-source/round-${round}/manifest.json" \
    --output-root "eval/open-source/round-${round}"
done
python3 eval/open-source/summarize_rounds.py
```

独立的手册级基准位于 `eval/manual/`。其样本必须来自官方仓库，至少包含三个
连续章节和两个过程型章节，非许可证正文不少于 12 KiB，且 README 不得提供操作
证据。两条实验轨道分别报告，不合并样本数：

```bash
python3 eval/manual/build_manifest.py
python3 eval/open-source/run_benchmark.py \
  --manifest eval/manual/round-1/manifest.json \
  --output-root eval/manual/round-1
python3 eval/manual/validate_corpus.py
python3 eval/manual/summarize.py
```

手册实验的适用结论、无效结论和后续对照实验要求见
`eval/manual/MANUAL_EXPERIMENT_SUMMARY.md`。
