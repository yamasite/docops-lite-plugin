---
name: docops-new
description: 从受控来源创建面向人类或 Agent 的可评审技术文档，并按风险请求人工决策。适用于从零编写 Quick Start、教程、指南、API 文档或 FAQ。
author: 王璐
---

# docops-new

## 规范

开始前读取 `assets/docops-contract.md`。本 Skill 只定义新文档研究与写作；
状态、证据、验证和运行记录使用统一规范。
面向最终用户的内容同时读取 `assets/user-facing-docs.md`。
需要确认或授权时遵循 `assets/steering-protocol.md`。

## 输入与输出
输入可以是 PRD、代码/仓库、API 定义、变更说明、讨论记录或附件。

默认输出：
- `doc_update_plan.md`：范围、读者任务、章节、来源、验收标准与待确认项。
- `drafts/<doc_type>_draft.md`：可评审草稿。
- `drafts/<doc_type>_draft.evidence.json`：requirement 槽位到断言和来源的映射。
- `docops-wiki/gaps.md`：证据缺口和 SME 问题。

## 工作流
1. **研究上下文**
   - 从用户指定素材和已授权范围提取读者目标、前置条件、关键行为、边界条件、示例、版本信息和来源。
   - 将事实关联到来源 ID，将冲突交给统一缺口机制。

2. **规划任务**
   - 简单文档直接给出更新计划；跨模块或多文件任务同时在 `queue.md` 拆成 3–7 个可验证步骤。
   - `doc_update_plan.md` 至少写明：文档类型、`audience`、用户任务、章节结构、每章来源、固定 evidence requirement 槽位、明确不做的范围、验收标准和 SME 问题。
   - 仅在 Steering 门禁触发时创建决策请求；已授权范围内的可逆工作自动推进。

3. **撰写草稿**
   - 按 `assets/templates/` 中最接近的模板组织内容，不机械填充空章节。
   - 按 `audience` 应用用户文档最佳实践，并以用户任务而非产品模块组织正文。
   - 从 `assets/templates/evidence-map.json` 创建同名 evidence map；将每个关键断言定位到正文，并关联有效 `source_id`。
   - 证据不足时将槽位标记为 `missing` 或 `conflict`，记录精确 `next_action`，不得先写无来源结论再让 lint 放行。
   - 治理 ID 和审阅过程只写入 DocOps 状态，不写入最终用户正文。

4. **验证与交付**
   - 使用 `docops-qa` skill 分别运行文本 lint、evidence gate 和语义检查。
   - 若证据门禁阻塞且解决需要扩大授权范围，按 Steering 协议提交最小来源扩展决策。
   - 更新运行记录，输出草稿路径、来源覆盖、未决问题和建议审阅人。

## 轻量原则
先确保结构正确、事实可追溯、读者能完成任务；不追求一次写到完美，也不为单篇文档建设重型术语库。
