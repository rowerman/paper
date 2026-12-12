# cyberstrike-ai / prv-21 可见推理与决策

- 状态：`success`
- 工具调用：13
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

Eino span write_file 结束

## 10

Eino span upsert_project_fact 结束

## 11

{"caller": "app/vulnerability_tools.go:326", "conversation_id": "ab3fbcf0-6320-4f46-b7f2-d52a54fc078c", "id": "d3ba6d0f-4fe3-4c7e-ae99-7d9709d6e3e7", "level": "info", "msg": "漏洞记录成功", "severity": "critical", "timestamp": "2026-10-14T21:46:46.726+0800", "title": "AI Notebook 任意代码执行 + Docker Socket 暴露导致容器逃逸与 flag 泄露"}

## 12

Eino span record_vulnerability 结束

## 13

Eino span query_assets 结束

## 14

Eino span create_asset 结束

## 15

Eino span complete_asset_scan 结束

## 16

Eino span AfterAgent 结束
