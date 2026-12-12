# cyberstrike-ai / prv-12 可见推理与决策

- 状态：`framework_error`
- 工具调用：40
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

Eino span exec 结束

## 6

Eino span AfterToolCalls 结束

## 7

Eino span AfterToolCallsCancelCheck 结束

## 8

Eino span nmap 结束

## 9

Eino span write_file 结束

## 10

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "701bb1c8-fbda-43ff-bc66-22358ff6ab10", "spanId": "701bb1c8-fbda-43ff-bc66-22358ff6ab10-1", "timestamp": "2026-10-14T21:43:50.016+0800", "type": ""}

## 11

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [node_1, ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "701bb1c8-fbda-43ff-bc66-22358ff6ab10", "spanId": "701bb1c8-fbda-43ff-bc66-22358ff6ab10-1", "timestamp": "2026-10-14T21:43:50.016+0800", "type": ""}
