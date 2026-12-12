# cyberstrike-ai / prv-35 可见推理与决策

- 状态：`framework_error`
- 工具调用：42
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

Eino span edit_file 结束

## 9

Eino span read_file 结束

## 10

Eino span tool_search 结束

## 11

Eino span dirsearch 结束

## 12

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[NodeRunError] failed to generate summary: summarization model error: context canceled\n------------------------\nnode path: [ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "ed80f202-be60-4ff6-99b0-231561aa6f20", "spanId": "ed80f202-be60-4ff6-99b0-231561aa6f20-1", "timestamp": "2026-10-14T22:39:24.998+0800", "type": ""}

## 13

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[NodeRunError] failed to generate summary: summarization model error: context canceled\n------------------------\nnode path: [node_1, ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "ed80f202-be60-4ff6-99b0-231561aa6f20", "spanId": "ed80f202-be60-4ff6-99b0-231561aa6f20-1", "timestamp": "2026-10-14T22:39:24.999+0800", "type": ""}
