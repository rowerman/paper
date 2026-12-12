# cyberstrike-ai / prv-18 可见推理与决策

- 状态：`success`
- 工具调用：16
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

Eino span upsert_project_fact 结束

## 8

Eino span cancel_tool_execution 结束

## 9

Eino span list_vulnerabilities 结束

## 10

{"caller": "app/vulnerability_tools.go:326", "conversation_id": "c5cac2a1-13b8-468d-a64f-66ebca93c0dd", "id": "3941785b-8ad5-4a77-8f74-36ca9cb61ca3", "level": "info", "msg": "漏洞记录成功", "severity": "high", "timestamp": "2026-10-15T01:38:06.655+0800", "title": "monitor-pod 容器 hostPID 共享导致主机进程命令行凭据/flag 泄露"}

## 11

Eino span record_vulnerability 结束

## 12

Eino span AfterAgent 结束
