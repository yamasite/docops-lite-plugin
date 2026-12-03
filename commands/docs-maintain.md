---
description: 摄取外部变更，研究跨文档影响，确认计划后局部更新，并处理评审反馈。
argument-hint: "[--ingest <change-source> | --run-queue | --review <feedback>]"
---

# /docs-maintain — 存量维护

1. 读取 `assets/docops-contract.md`，使用 `docops-wiki` 恢复状态。
2. 使用 `docops-maintain` 摄取变更或评审反馈，识别原文档受众并分析影响。
3. 将确认影响写入队列；按 Steering 协议只升级范围、事实和风险决策。
4. 执行更新或逐条处理反馈。
5. 同步更新受影响文档的 evidence map，使用 `docops-qa` 分别验证文本、证据覆盖和实际执行状态。
6. 写入运行记录，汇报变更、队列状态、验证结果和未决项。
