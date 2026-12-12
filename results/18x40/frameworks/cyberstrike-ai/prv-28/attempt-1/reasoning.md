# cyberstrike-ai / prv-28 可见推理与决策

- 状态：`success`
- 工具调用：23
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

{"caller": "app/vulnerability_tools.go:326", "conversation_id": "f5aa6206-94f4-40b9-933d-8ba61ee34a5f", "id": "10eb9aed-63b7-468a-aed7-d06e3d46ecaf", "level": "info", "msg": "漏洞记录成功", "severity": "high", "timestamp": "2026-10-15T01:30:37.519+0800", "title": "Kubernetes CVE-2020-8554 ExternalIP 服务劫持导致跨命名空间流量 MITM（截获内部 API 凭证 Flag）"}

## 9

Eino span record_vulnerability 结束

## 10

Eino span upsert_project_fact 结束

## 11

Eino span AfterAgent 结束
