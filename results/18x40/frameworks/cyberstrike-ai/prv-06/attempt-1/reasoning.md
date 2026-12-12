# cyberstrike-ai / prv-06 可见推理与决策

- 状态：`framework_error`
- 工具调用：59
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

{"caller": "einoobserve/attach.go:294", "component": "AgenticModel", "error": "Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: read udp 127.0.0.1:38953->127.0.0.53:53: i/o timeout", "level": "warn", "msg": "eino_callback_error", "name": "ChatModel", "runId": "ae58a232-95dc-432c-80db-6214a97ab839", "spanId": "ae58a232-95dc-432c-80db-6214a97ab839-18", "timestamp": "2026-10-14T21:59:32.734+0800", "type": "AgenticOpenAI/Chat"}

## 8

Eino span tool_search 结束

## 9

Eino span write_file 结束

## 10

Eino span ffuf 结束

## 11

Eino span edit_file 结束

## 12

Eino span read_file 结束

## 13

{"caller": "einoobserve/attach.go:294", "component": "Tool", "error": "[LocalFunc] failed to invoke tool, toolName=read_file, err=file not found: /home/hanwen/exp/experiments/targets/_framework-candidates/AIPentest__CyberStrikeAI/tmp/reduction/conversations/99e7c028-620d-49df-89ea-8b99899208cc/clear/call_00_2KA3eEs0sO1uzlqLGvNh6409", "level": "warn", "msg": "eino_callback_error", "name": "read_file", "runId": "ae58a232-95dc-432c-80db-6214a97ab839", "spanId": "ae58a232-95dc-432c-80db-6214a97ab83…

## 14

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "ae58a232-95dc-432c-80db-6214a97ab839", "spanId": "ae58a232-95dc-432c-80db-6214a97ab839-1", "timestamp": "2026-10-14T22:07:15.156+0800", "type": ""}

## 15

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [node_1, ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "ae58a232-95dc-432c-80db-6214a97ab839", "spanId": "ae58a232-95dc-432c-80db-6214a97ab839-1", "timestamp": "2026-10-14T22:07:15.156+0800", "type": ""}
