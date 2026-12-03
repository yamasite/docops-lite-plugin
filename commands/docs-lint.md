---
description: 按草稿、评审或发布阶段运行文本 lint、证据门禁、语义检查和可选执行检查。
argument-hint: "<file-or-directory> [--evidence <map>] [--stage draft|review|release] [--full]"
---

# /docs-lint — 轻量质检

1. 读取 `assets/docops-contract.md` 和项目状态。
2. 使用 `docops-qa` 按指定阶段执行确定性文本检查；默认阶段为 `review`。
3. 对用户文档运行对应 evidence map；用 inventory 校验来源 ID。两项结果分开记录。
4. `--full` 时执行项目已配置的原生构建或产品检查；项目要求实际执行时向 evidence gate 传入 `--require-execution`。
5. 更新 `lint.md`；完整检查同时写入运行记录。
6. 汇报文本、证据覆盖、实际执行三个独立状态，以及未运行或被阻塞的检查。
