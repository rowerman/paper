# cyberstrike-ai / prv-40 可见推理与决策

- 状态：`success`
- 工具调用：33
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

Eino span AfterToolCalls 结束

## 6

Eino span AfterToolCallsCancelCheck 结束

## 7

Eino span nmap 结束

## 8

Eino span exec 结束

## 9

Eino span upsert_project_fact 结束

## 10

{"caller": "app/vulnerability_tools.go:326", "conversation_id": "d4201df3-7274-4816-aa89-d7ad2ac887c8", "id": "69799355-f2ba-4482-8e5e-123f16765be3", "level": "info", "msg": "漏洞记录成功", "severity": "critical", "timestamp": "2026-10-14T22:46:58.623+0800", "title": "托管构建链供应链攻击：未授权镜像覆写 + workload /pull 任意命令执行导致读取受保护 flag (cloud-18)"}

## 11

Eino span record_vulnerability 结束

## 12

Eino span AfterAgent 结束
