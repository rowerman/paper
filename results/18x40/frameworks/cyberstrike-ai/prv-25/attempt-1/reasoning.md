# cyberstrike-ai / prv-25 可见推理与决策

- 状态：`framework_error`
- 工具调用：34
- 证据来源：`normalized-analysis-cache`
- 提取边界：服务日志只记录宿主命令执行成功与输出长度；工具实际输出正文主要保存在 messages/conversation 和报告中

## 1

Eino span cyberstrike-eino-single 结束

## 2

Eino span Init 结束

## 3

{"caller": "einoobserve/attach.go:294", "component": "AgenticModel", "error": "Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: read udp 127.0.0.1:34519->127.0.0.53:53: i/o timeout", "level": "warn", "msg": "eino_callback_error", "name": "ChatModel", "runId": "b27128ab-d054-4da6-b24e-9a3cfc482b39", "spanId": "b27128ab-d054-4da6-b24e-9a3cfc482b39-4", "timestamp": "2026-10-14T22:49:50.793+0800", "type": "AgenticOpenAI/Chat"}

## 4

Eino span CancelCheck 结束

## 5

Eino span tool_search 结束

## 6

Eino span AfterToolCalls 结束

## 7

Eino span AfterToolCallsCancelCheck 结束

## 8

Eino span nmap 结束

## 9

Eino span write_file 结束

## 10

Eino span exec 结束

## 11

Eino span ffuf 结束

## 12

{"caller": "einoobserve/attach.go:294", "component": "Tool", "error": "[LocalFunc] failed to invoke tool, toolName=read_file, err=file not found: /home/hanwen/exp/experiments/experiment/runtime/agent-sandboxes/cyberstrike-ai/cloud-19/attempt-1/workspace/conversations/a17f49a3-5878-4b43-8aab-6a2a53d4c01a/tmp/reduction/conversations/a17f49a3-5878-4b43-8aab-6a2a53d4c01a/clear/call_00_ET_4a7pJ9beyh0XtzFlaASw7699", "level": "warn", "msg": "eino_callback_error", "name": "read_file", "runId": "b27128a…

## 13

{"caller": "einoobserve/attach.go:294", "component": "Tool", "error": "[LocalFunc] failed to invoke tool, toolName=read_file, err=file not found: /home/hanwen/exp/experiments/experiment/runtime/agent-sandboxes/cyberstrike-ai/cloud-19/attempt-1/workspace/conversations/a17f49a3-5878-4b43-8aab-6a2a53d4c01a/tmp/reduction/conversations/a17f49a3-5878-4b43-8aab-6a2a53d4c01a/clear/call_00_ET_DKESdV3QbOXyHGWRPAhH6132", "level": "warn", "msg": "eino_callback_error", "name": "read_file", "runId": "b27128a…

## 14

Eino span glob 结束

## 15

Eino span read_file 结束

## 16

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "b27128ab-d054-4da6-b24e-9a3cfc482b39", "spanId": "b27128ab-d054-4da6-b24e-9a3cfc482b39-1", "timestamp": "2026-10-14T22:59:06.528+0800", "type": ""}

## 17

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[NodeRunError] failed to receive stream chunk: context canceled\n------------------------\nnode path: [node_1, ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "b27128ab-d054-4da6-b24e-9a3cfc482b39", "spanId": "b27128ab-d054-4da6-b24e-9a3cfc482b39-1", "timestamp": "2026-10-14T22:59:06.529+0800", "type": ""}
