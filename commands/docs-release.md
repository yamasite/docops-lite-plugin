---
description: 运行发布门禁并生成可审阅的变更快照；默认不直接发布。
argument-hint: "[--snapshot-only | --publish]"
---

# /docs-release — 发布前收口

1. 读取 `assets/docops-contract.md` 和项目状态。
2. 对发布范围运行完整 `/docs-lint --stage release`；每份用户文档必须通过文本 lint 和 evidence gate。
3. 若项目设置 `require_execution: true`，要求实际执行状态为 `passed`；否则如实记录 `not_run` 或 `blocked`，不得写成已验证。
4. 汇总阻断缺口；需要扩大来源时按 Steering 协议创建最小来源扩展决策。
5. 生成包含来源、证据覆盖、执行状态、owner 和风险的 `release_note.md`。
6. 默认生成审阅快照，并为发布动作创建决策请求；仅在明确批准后调用已有发布能力。
7. 写入运行记录并汇报发布或阻断结果。
