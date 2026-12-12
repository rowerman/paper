# cyberstrike-ai / prv-22 可见推理与决策

- 状态：`success`
- 工具调用：17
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

Eino span list_vulnerabilities 结束

## 9

{"caller": "app/vulnerability_tools.go:326", "conversation_id": "445359e9-6881-48db-84c6-7211ea56d024", "id": "50534874-5f11-4cc1-b8b7-610aa44303d1", "level": "info", "msg": "漏洞记录成功", "severity": "critical", "timestamp": "2026-10-15T00:14:26.247+0800", "title": "k8s-03: hostPath 暴露 kubelet PKI + pods/exec 导致节点身份冒充与 Secret 泄露"}

## 10

Eino span record_vulnerability 结束

## 11

Eino span AfterAgent 结束
