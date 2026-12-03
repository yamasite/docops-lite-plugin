---
name: docops-wiki
description: 管理 DocOps Lite 的项目状态、资产、来源、任务、缺口、人工决策和质检结果。适用于初始化、恢复上下文、追踪变更或查看需要人处理的事项。
author: 王璐
---

# docops-wiki

## 规范

开始前读取 `assets/docops-contract.md`。状态、ID、来源、时间、验证结果和
写入纪律以该文件为准，本 Skill 不另行定义。
涉及人工决策时读取 `assets/steering-protocol.md`。

## 初始化

1. 使用 `DOCOPS_WIKI_PATH`，未设置时使用 `./docops-wiki/`。
2. 从 `assets/state-templates/` 复制五个主状态模板。
3. 填写用户已确认的信息；未知值保留为 `unknown`。
4. 只盘点用户授权的文档范围。

## 恢复与更新

1. 开始任务时只读取五个主状态文件。
2. 从 `inventory.md` 和当前输入确定需要读取的素材。
3. 按规范更新来源、任务、缺口和状态转换。
4. 维护用户文档与 evidence map 的对应关系，并检查 evidence map 引用的
   `source_id` 是否存在于 `inventory.md`。
5. 优先恢复 `queue.md` 中的待决策事项，尤其是来源扩展决策，并把结果写入决策日志。
6. 对创建、维护、完整 lint 和发布操作，从
   `assets/templates/run-record.md` 创建 `runs/<run_id>.md`。
7. 状态写入后检查 ID 引用完整性，汇报证据覆盖、执行状态、本次变更和未决项。
