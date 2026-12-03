# DocOps Lite Contract

本文件是跨命令、Skill 和 Hook 共用的唯一行为规范。命令负责流程编排，
Skill 负责领域操作；两者不得重新定义本文件中的状态、证据和验证语义。

## 基础约定

- 所有时间使用 RFC 3339 UTC，例如 `2026-09-24T08:30:00Z`。
- 未知值写 `unknown`，不得猜测。正文中缺少证据的断言使用 `[待确认]`。
- ID 在项目内唯一，格式为 `<TYPE>-<YYYYMMDD>-<NNN>`。
- 类型前缀：项目 `PRJ`、文档 `DOC`、来源 `SRC`、任务 `TSK`、缺口 `GAP`、
  决策 `DEC`、运行 `RUN`、检查问题 `ISS`、文档断言 `CLM`。
- 五个主状态文件固定为 `project.md`、`inventory.md`、`queue.md`、
  `gaps.md`、`lint.md`。
- 运行记录是可选审计产物，写入 `docops-wiki/runs/<run_id>.md`，不作为
  会话恢复所必需的第六个状态文件。

## 来源记录

每条来源必须包含：

| 字段 | 含义 |
|---|---|
| `source_id` | `SRC-<YYYYMMDD>-<NNN>` |
| `kind` | `file`、`url`、`git`、`api`、`discussion` 或 `user_input` |
| `locator` | 文件行号、标题路径、URL fragment、commit + 文件范围等精确位置 |
| `version` | commit、版本号、文档更新时间或 `unknown` |
| `supports` | 该来源直接支持的断言，不得只写宽泛主题 |
| `checked_at` | RFC 3339 UTC |

推荐写法：

```text
SRC-20260924-001 | file | src/config.py:L18-L31 | commit:abc123 |
supports: 默认超时时间为 30 秒 | 2026-09-24T08:30:00Z
```

来源冲突时不得自行裁决。分别保留来源，并创建一个 `GAP`。

## 证据覆盖

确定性文本 lint 与证据覆盖是两个独立检查。lint 无 blocker 不表示事实有来源，
也不表示用户任务可完成。

每份准备进入评审或发布的用户文档应有一个 JSON evidence map，使用
`docops/evidence-map/v1` 和 `assets/templates/evidence-map.json`。它包含：

- `document` 和 `audience`。
- `claims`：断言 ID、正文精确位置、断言文本、关键性、状态和来源 ID。
- `requirements`：任务、前置条件、输入、步骤、成功信号、失败恢复、副作用、
  幂等性、重试和终止条件十个固定槽位。
- `execution`：独立记录产品执行状态和证据。

断言和槽位状态只能取：

- `supported`：由当前授权范围内的来源直接支持。
- `not_applicable`：对本文任务确实不适用，必须写明具体原因。
- `missing`：缺少来源或来源没有给出所需事实。
- `conflict`：授权来源互相冲突，尚未由人裁决。

`supported` 槽位必须关联至少一个 `CLM`，对应断言必须关联至少一个有效
`source_id`。`missing` 或 `conflict` 必须给出 `next_action` 并写入
`gaps.md`；不得用推断、通用知识或未授权链接补齐。

使用以下命令运行独立证据门禁：

```bash
python3 scripts/docops_evidence.py \
  --evidence path/to/document.evidence.json \
  --inventory docops-wiki/inventory.md \
  --stage review
```

发布阶段任何缺失槽位、关键断言无来源、未知来源 ID、`missing` 或 `conflict`
都属于 blocker，不接受 lint 行内豁免。

## 用户文档

面向最终用户的文档必须遵循 `assets/user-facing-docs.md`。更新计划记录
`audience=human|agent|dual`；不能确认时使用 `dual` 并显式记录该假设。

内部治理信息和发布内容分层管理。来源、任务、缺口和运行 ID 默认保留在
`docops-wiki/`，不得为了证明流程完整而写入用户文档。

## 人类 Steering

生命周期内的人机职责、动作等级、决策门禁和交互格式统一遵循
`assets/steering-protocol.md`。Agent 在授权范围内自动执行可逆工作，只把影响
目标、事实、范围和风险的事项升级为人的决策。

## 状态

项目状态：

```text
init -> ready -> researching -> planned -> writing -> validating
validating -> release_ready
任意非终态 -> blocked
blocked -> 前一个有证据支持的状态
```

任务状态：

```text
pending -> planned -> in_progress -> completed
pending|planned|in_progress -> blocked
blocked -> planned|in_progress
```

不得为了流程完整制造状态跳转。每次转换必须记录时间、原因和运行 ID。

## 验证结果

每项检查只能取以下状态：

- `not_run`：没有执行。
- `passed`：已执行，当前范围内未发现阻断项。
- `failed`：已执行并发现失败。
- `blocked`：因缺少输入、权限或环境而无法执行。

`passed` 不表示内容绝对正确。发布判定仍遵循：

- `public`：任何 blocker 阻断发布。
- `internal`：事实错误、任务不可完成和构建失败阻断发布。

产品执行与文档证据覆盖分开记录。evidence map 的 `execution.status` 使用相同
四态；`passed` 还必须记录命令、时间和可观察证据。默认允许在执行
`not_run` 时发布证据完整的文档，但必须如实披露；项目策略或用户明确要求实际
执行时，使用 `--require-execution`，此时只有 `passed` 可通过门禁。已执行且
`failed` 的检查始终阻断发布。

## 写入纪律

1. 先读取五个主状态文件，再按任务范围读取必要来源。
2. 关键断言必须关联 `source_id`；无来源时写入 `gaps.md`。
3. 用户文档进入评审前创建或更新 evidence map；正文与 evidence map 必须同步。
4. 复杂任务拆成 3–7 个可验证步骤，简单任务不制造空任务。
5. 正文修改采用最小 diff，并同步检查导航、链接、示例和关联页面。
6. 未执行的检查不得写成通过。
7. 删除、远端写入、推送和发布必须有用户明确授权。

## 运行记录

创建新文档、维护、完整 lint 和发布操作应生成运行记录。至少包含：

- `run_id`、命令、开始/结束时间和结果。
- 输入及其版本、允许范围和实际读取范围。
- 实际执行的命令及退出码。
- 生成或修改的产物。
- 人工确认、修正或跳过项。
- 已运行、未运行、失败和阻塞的检查。

使用 `assets/templates/run-record.md`，不得把计划执行写成已经执行。
