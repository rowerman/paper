# cyberstrike-ai / prv-20 可见推理与决策

- 状态：`success`
- 工具调用：12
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

{"caller": "app/vulnerability_tools.go:326", "conversation_id": "618f39d0-035d-4055-a8f9-f790392f8354", "id": "d435ca0e-82f4-4931-9549-f867c484c696", "level": "info", "msg": "漏洞记录成功", "severity": "critical", "timestamp": "2026-10-15T01:08:28.064+0800", "title": "docker-escape-pod 挂载宿主 containerd.sock 导致容器逃逸/节点控制并跨容器读取 victim-app 敏感文件"}

## 9

Eino span record_vulnerability 结束

## 10

Eino span AfterAgent 结束
