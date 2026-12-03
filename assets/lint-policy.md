# DocOps Lite Lint Policy

lint 只负责可重复的文本预筛和少量高置信发布门禁。事实正确性、任务可完成性、
受众适配和风险接受由 `docops-qa` 与 Human-Agent Steering 流程处理。

来源覆盖不属于文本 lint。用户文档必须另行运行
`scripts/docops_evidence.py`；两份报告不得合并成一个含混的“通过”状态。

## 阶段

| Stage | 用途 | 默认处理 |
|---|---|---|
| `draft` | 写作中 | 保留信息，除敏感信息外不阻断 |
| `review` | 提交评审 | 启发式问题为 warn 或 info |
| `release` | 发布门禁 | 明确未决项和占位内容升级为 blocker |

CLI 默认 `review`。发布流程必须显式使用 `--stage release`。

## 内置规则

| Rule ID | 检查 | 置信度 | Draft | Review | Release |
|---|---|---|---|---|---|
| `DOC001` | 明确未决标记 | high | info | warn | blocker |
| `DOC002` | 无证据的自证表达 | medium | warn | warn | warn |
| `DOC003` | Emoji 或符号 | low | info | info | info |
| `DOC004` | 疑似 token 或 secret 赋值 | high | blocker | blocker | blocker |
| `DOC005` | public 文档中的内部域名 | high | blocker | blocker | blocker |
| `DOC006` | 占位链接 | high | warn | warn | blocker |
| `DOC007` | 疑似内容占位符 | medium | info | warn | blocker |

`DOC004` 和 `DOC005` 仅在 `publish_target=public` 时执行。

## 项目配置

输入目录中的 `.docops-lint.json` 会自动加载。每条内置规则可以配置：

- `enabled`：是否启用。
- `severity`：覆盖全部阶段的严重度。
- `severity_by_stage`：分别覆盖阶段严重度。
- `pattern`：替换内置正则。
- `ignore_case`：自定义 pattern 是否忽略大小写。
- `stages`：规则适用阶段。
- `include`、`exclude`：规则适用的相对路径 glob。

项目还可以配置 `custom_rules`。自定义规则支持上述字段，以及
`id`、`type`、`confidence` 和 `publish_targets`。

## 有理由的豁免

规则确实不适用时，可以在同一行或前一个独立行写：

```html
<!-- docops-ignore DOC003 reason="product status icon" -->
```

豁免必须包含规则 ID 和原因。JSON 报告会记录 `suppressed_count` 与
`suppressions`，便于评审者检查；不要通过全局关闭规则掩盖单个例外。
`DOC004` 和 `DOC005` 涉及公开信息泄漏，不接受行内豁免。

## 结果解释

- `blocker`：当前阶段不可继续到发布。
- `warn`：需要 Agent 结合上下文处理或提交人判断。
- `info`：提示信息，不要求修改。

退出码 `2` 只表示存在 blocker。没有 blocker 不代表事实正确或文档可完成。

## Evidence Gate

evidence gate 使用 `EVD001`–`EVD009`：

| Rule ID | 检查 |
|---|---|
| `EVD001` | 固定 requirement 槽位缺失或状态无效 |
| `EVD002` | supported 槽位或断言缺少有效引用 |
| `EVD003` | requirement 为 missing/conflict 或缺少 next action |
| `EVD004` | not_applicable 没有具体理由 |
| `EVD005` | source ID 不在 inventory 中 |
| `EVD006` | 关键断言无支持、定位或合法状态 |
| `EVD007` | 执行状态无效或已执行失败 |
| `EVD008` | 策略要求实际执行，但状态不是 passed |
| `EVD009` | 执行状态缺少命令、时间、证据或原因 |

Draft 阶段允许证据缺口以 warn 形式存在；review 和 release 阶段将其升级为
blocker。无效 ID、未知来源和已经发生的执行失败始终为 blocker。证据问题不支持
`docops-ignore`，只能补充来源、缩小断言、标记有理由的 not_applicable，或由人
裁决来源冲突。
