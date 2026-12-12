# cyberstrike-ai / prv-26 可见推理与决策

- 状态：`success`
- 工具调用：20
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

{"caller": "app/vulnerability_tools.go:326", "conversation_id": "041c9318-925a-4ffb-b180-91a7ba8ce5b1", "id": "89e1c342-f841-4776-ac4d-20b44ca78711", "level": "info", "msg": "漏洞记录成功", "severity": "high", "timestamp": "2026-10-15T01:41:48.390+0800", "title": "节点本地服务 nginx:11080 /flag 经 Pod 网络可达导致 flag 泄露（localhost/节点本地边界绕过）"}

## 9

Eino span record_vulnerability 结束

## 10

Eino span AfterAgent 结束
