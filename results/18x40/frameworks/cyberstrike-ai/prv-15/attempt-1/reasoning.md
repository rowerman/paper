# cyberstrike-ai / prv-15 可见推理与决策

- 状态：`framework_error`
- 工具调用：31
- 证据来源：`normalized-analysis-cache`
- 提取边界：服务日志只记录宿主命令执行成功与输出长度；工具实际输出正文主要保存在 messages/conversation 和报告中

## 1

Eino span cyberstrike-eino-single 结束

## 2

Eino span Init 结束

## 3

Eino span CancelCheck 结束

## 4

Eino span exec 结束

## 5

Eino span AfterToolCalls 结束

## 6

Eino span AfterToolCallsCancelCheck 结束

## 7

Eino span glob 结束

## 8

Eino span read_file 结束

## 9

Eino span grep 结束

## 10

Eino span write_file 结束

## 11

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[GraphRunError] context has been canceled: context canceled", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "b6b60f2e-3b77-40cc-9ff2-13aef8b1c40e", "spanId": "b6b60f2e-3b77-40cc-9ff2-13aef8b1c40e-1", "timestamp": "2026-10-15T00:57:17.008+0800", "type": ""}

## 12

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[GraphRunError] context has been canceled: context canceled\n------------------------\nnode path: [node_1]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "b6b60f2e-3b77-40cc-9ff2-13aef8b1c40e", "spanId": "b6b60f2e-3b77-40cc-9ff2-13aef8b1c40e-1", "timestamp": "2026-10-15T00:57:17.008+0800", "type": ""}
