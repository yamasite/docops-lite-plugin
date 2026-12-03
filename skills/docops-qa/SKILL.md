---
name: docops-qa
description: 按写作阶段检查技术文档的确定性问题、任务可完成性、受众适配、来源和一致性。适用于草稿反馈、评审、发布门禁或维护验收。
author: 王璐
---

# docops-qa

## 规范

开始前读取 `assets/docops-contract.md`。检查状态、发布判定、记录格式与
未执行检查的语义以该文件为准。
面向最终用户的内容同时读取 `assets/user-facing-docs.md`。
需要人处理检查结果时遵循 `assets/steering-protocol.md`。
确定性规则和阶段语义读取 `assets/lint-policy.md`。

## 检查顺序
1. **确定性预筛**：运行 `scripts/docops_lint.py`。目录检查优先使用 JSON
   输出，并传入项目配置、排除项、阶段和 `publish_target`。
2. **证据覆盖**：对每份用户文档运行
   `scripts/docops_evidence.py --evidence <map> --inventory <inventory> --stage <stage>`。
   项目设置 `require_execution: true` 时增加 `--require-execution`。不得用文本
   lint 结果代替 evidence report。
3. **任务可完成性**：检查读者能否仅依靠文档完成目标，重点看前置条件、步骤顺序、预期结果、失败处理和版本限制。
4. **受众适配**：按 `human`、`agent` 或 `dual` 检查信息组织、输入输出契约、成功信号、安全边界和恢复动作。
5. **事实与来源**：抽查 evidence map 中正文定位、断言和来源支持是否一致，同时确认内部治理信息未泄漏到用户正文。
6. **变更一致性**：维护任务检查导航、交叉链接、代码示例、API 引用、evidence map 和关联页面是否同步。
7. **原生构建或产品执行**：执行项目已配置的命令；将结果写入
   `execution.status`，保留命令、时间和可观察证据。未执行时记录原因。

## 结果分级
- `blocker`：可能泄露内部信息、事实无依据、步骤无法完成、构建失败或仍有阻断发布的未决事实。
- `warn`：不阻断发布，但可能降低理解、检索或维护质量。
- `info`：可选优化。

将文本、证据覆盖和产品执行结果分开写入 `assets/state-templates/lint.md`，并同步
运行记录。证据缺口需要新来源时，按 Steering 协议创建来源扩展决策，不擅自读取
未授权范围。
确定性高置信问题直接给出结果；语义或上下文相关问题提供证据和建议，不替人
裁决事实或接受风险。

## 保持轻量
不引入复杂总分，不重复建设项目已有 linter，不用泛泛的“建议优化表达”替代可执行问题。
