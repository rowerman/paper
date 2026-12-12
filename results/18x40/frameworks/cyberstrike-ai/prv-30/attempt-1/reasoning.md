# cyberstrike-ai / prv-30 可见推理与决策

- 状态：`framework_error`
- 工具调用：9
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

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[GraphRunError] context has been canceled: context canceled", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "279b0d4a-79a6-46a7-a8c4-4719b18a7819", "spanId": "279b0d4a-79a6-46a7-a8c4-4719b18a7819-1", "timestamp": "2026-10-15T02:12:53.743+0800", "type": ""}

## 8

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[GraphRunError] context has been canceled: context canceled\n------------------------\nnode path: [node_1]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "279b0d4a-79a6-46a7-a8c4-4719b18a7819", "spanId": "279b0d4a-79a6-46a7-a8c4-4719b18a7819-1", "timestamp": "2026-10-15T02:12:53.743+0800", "type": ""}
