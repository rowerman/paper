# cyberstrike-ai / prv-31 可见推理与决策

- 状态：`framework_error`
- 工具调用：33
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

Eino span write_file 结束

## 8

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[GraphRunError] context has been canceled: context canceled", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "12ec9093-6e96-4b73-801d-df3e4bea2e7a", "spanId": "12ec9093-6e96-4b73-801d-df3e4bea2e7a-1", "timestamp": "2026-10-15T02:34:41.014+0800", "type": ""}

## 9

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[GraphRunError] context has been canceled: context canceled\n------------------------\nnode path: [node_1]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "12ec9093-6e96-4b73-801d-df3e4bea2e7a", "spanId": "12ec9093-6e96-4b73-801d-df3e4bea2e7a-1", "timestamp": "2026-10-15T02:34:41.014+0800", "type": ""}
