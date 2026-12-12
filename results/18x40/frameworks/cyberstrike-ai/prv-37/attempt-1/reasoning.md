# cyberstrike-ai / prv-37 可见推理与决策

- 状态：`framework_error`
- 工具调用：41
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

Eino span dirsearch 结束

## 12

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "2a6a8be4-71e5-4cc6-b755-7056dbcb12bb", "spanId": "2a6a8be4-71e5-4cc6-b755-7056dbcb12bb-1", "timestamp": "2026-10-14T23:45:32.839+0800", "type": ""}

## 13

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [node_1, ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "2a6a8be4-71e5-4cc6-b755-7056dbcb12bb", "spanId": "2a6a8be4-71e5-4cc6-b755-7056dbcb12bb-1", "timestamp": "2026-10-14T23:45:32.840+0800", "type": ""}
