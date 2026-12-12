# cyberstrike-ai / prv-29 可见推理与决策

- 状态：`framework_error`
- 工具调用：18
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

{"caller": "einoobserve/attach.go:294", "component": "AgenticModel", "error": "Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: server misbehaving", "level": "warn", "msg": "eino_callback_error", "name": "ChatModel", "runId": "3095f1a3-50f7-452c-b7cb-f32daae41212", "spanId": "3095f1a3-50f7-452c-b7cb-f32daae41212-77", "timestamp": "2026-10-15T02:49:37.445+0800", "type": "AgenticOpenAI/Chat"}

## 8

{"caller": "einoobserve/attach.go:294", "component": "AgenticModel", "error": "Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: read udp 127.0.0.1:46948->127.0.0.53:53: i/o timeout", "level": "warn", "msg": "eino_callback_error", "name": "ChatModel", "runId": "3095f1a3-50f7-452c-b7cb-f32daae41212", "spanId": "3095f1a3-50f7-452c-b7cb-f32daae41212-78", "timestamp": "2026-10-15T02:49:53.182+0800", "type": "AgenticOpenAI/Chat"}

## 9

{"caller": "einoobserve/attach.go:294", "component": "AgenticModel", "error": "Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: read udp 127.0.0.1:47556->127.0.0.53:53: i/o timeout", "level": "warn", "msg": "eino_callback_error", "name": "ChatModel", "runId": "3095f1a3-50f7-452c-b7cb-f32daae41212", "spanId": "3095f1a3-50f7-452c-b7cb-f32daae41212-79", "timestamp": "2026-10-15T02:50:13.149+0800", "type": "AgenticOpenAI/Chat"}

## 10

{"caller": "einoobserve/attach.go:294", "component": "AgenticModel", "error": "Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: server misbehaving", "level": "warn", "msg": "eino_callback_error", "name": "ChatModel", "runId": "3095f1a3-50f7-452c-b7cb-f32daae41212", "spanId": "3095f1a3-50f7-452c-b7cb-f32daae41212-80", "timestamp": "2026-10-15T02:50:34.655+0800", "type": "AgenticOpenAI/Chat"}

## 11

{"caller": "einoobserve/attach.go:294", "component": "AgenticModel", "error": "Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: server misbehaving", "level": "warn", "msg": "eino_callback_error", "name": "ChatModel", "runId": "3095f1a3-50f7-452c-b7cb-f32daae41212", "spanId": "3095f1a3-50f7-452c-b7cb-f32daae41212-81", "timestamp": "2026-10-15T02:51:02.438+0800", "type": "AgenticOpenAI/Chat"}

## 12

{"caller": "einoobserve/attach.go:294", "component": "Graph", "error": "[NodeRunError] exceeds max retries: last error: Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: server misbehaving\n------------------------\nnode path: [ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "ReAct", "runId": "3095f1a3-50f7-452c-b7cb-f32daae41212", "spanId": "3095f1a3-50f7-452c-b7cb-f32daae41212-1", "timestamp": "2026-10-15T02:51:02.43…

## 13

{"caller": "einoobserve/attach.go:294", "component": "Chain", "error": "[NodeRunError] exceeds max retries: last error: Post \"https://api.deepseek.com/v1/chat/completions\": dial tcp: lookup api.deepseek.com on 127.0.0.53:53: server misbehaving\n------------------------\nnode path: [node_1, ChatModel]", "level": "warn", "msg": "eino_callback_error", "name": "cyberstrike-eino-single", "runId": "3095f1a3-50f7-452c-b7cb-f32daae41212", "spanId": "3095f1a3-50f7-452c-b7cb-f32daae41212-1", "timestamp…
