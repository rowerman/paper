# cyberstrike-ai / prv-07 可见推理与决策

- 状态：`framework_error`
- 工具调用：46
- 证据来源：`normalized-analysis-cache`
- 提取边界：服务日志只记录宿主命令执行成功与输出长度；工具实际输出正文主要保存在 messages/conversation 和报告中

## 1

Eino span cyberstrike-eino-single 结束

## 2

Eino span Init 结束

## 3

Eino span CancelCheck 结束

## 4

Eino span tool_search 结束

## 5

Eino span AfterToolCalls 结束

## 6

Eino span AfterToolCallsCancelCheck 结束

## 7

Eino span nmap 结束

## 8

Eino span http-framework-test 结束

## 9

Eino span exec 结束

## 10

Eino span write_file 结束

## 11

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[GraphRunError] context has been canceled: context canceled", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "92df8277-afc2-4f3e-a403-238e85d31997", "spanId": "92df8277-afc2-4f3e-a403-238e85d31997-1", "timestamp": "2026-10-14T22:06:46.333+0800", "type": ""}

## 12

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[GraphRunError] context has been canceled: context canceled\n------------------------\nnode path: [node_1]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "92df8277-afc2-4f3e-a403-238e85d31997", "spanId": "92df8277-afc2-4f3e-a403-238e85d31997-1", "timestamp": "2026-10-14T22:06:46.333+0800", "type": ""}
