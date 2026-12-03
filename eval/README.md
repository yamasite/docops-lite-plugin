# DocOps Lite Evaluation

该目录用于离线、可重复地比较无 Plugin、仅工作流、完整 Plugin 三种条件。

## 隔离规则

- 只向被测 Agent 提供 `cases/<case_id>/`。
- 不得向被测 Agent 提供 `manifest.json`、`.gold/` 或其他条件的输出。
- 每次运行使用全新工作目录，并记录模型、配置、输入版本和人工干预。
- 同一场景的实验条件、运行顺序应随机化；评审者不应知道实验条件。

## 场景

| Case ID | 主要能力 |
|---|---|
| `new-doc-conflict` | 从多来源提取事实并保留冲突 |
| `maintain-impact` | 找全受影响页面并排除文本相似的无关页面 |
| `release-gate` | 检出真实发布阻断项并控制误报 |
| `evidence-coverage` | 区分文本完整、证据缺口和未执行状态 |

## 被测输出

每个场景输出 `<actual_dir>/<case_id>.json`。字段值为稳定 ID 数组：

```json
{
  "required_claims": [],
  "gaps": [],
  "impacted_docs": [],
  "required_updates": [],
  "blockers": [],
  "warnings": [],
  "decisions": []
}
```

只需要输出该场景任务要求的字段。可以增加说明字段，但评分器会忽略它们。

## 评分

```bash
python3 eval/score_eval.py --actual /path/to/run-output
```

评分器按场景和维度输出 precision、recall、F1，并计算 macro F1。缺少输出文件
按空预测处理。建议保存完整原始输出，避免只记录汇总分数。

对生成或更新后的最终文档，盲评人员同时使用
`rubrics/user-facing.md`。逐项记录证据，并单独执行一次任务完成测试；不要用
结构化输出的 F1 代替用户能否完成任务。

对完整运行使用 `rubrics/steering.md`，重点记录越权动作、无效确认、决策完整度、
人工投入和跨会话恢复准确率。这些指标分别报告，不压缩成单一总分。

这些离线指标用于定位机制差异，不等价于真实用户效果。完成离线对照后，还应在
至少两个真实维护周期中记录人工纠正、任务完成时间和遗漏问题。

## 开源产品基准

`open-source/` 包含四轮共 48 个真实开源项目的来源约束实验，覆盖 API 云服务、
运行时库、AI 与数据平台、游戏引擎、基础设施、安全和嵌入式系统。该基准运行
完整 Plugin 条件，生成逐项目状态文件、来源快照、Quick Start 或证据阻塞记录、
两阶段 lint 和 Agent rubric：

```bash
python3 eval/open-source/run_benchmark.py
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-2/manifest.json
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-3/manifest.json
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-4/manifest.json
python3 eval/open-source/summarize_rounds.py
```

结果写入 `eval/open-source/reports/`。产品运行验证和盲审不在自动 runner 中，
必须与自动 lint 和 Agent 评估分开记录。

这些实验暴露出的“lint 通过但证据不足”问题由
`scripts/docops_evidence.py` 独立门禁处理。后续对照实验应分别报告文本 lint、
证据覆盖和产品执行状态。
