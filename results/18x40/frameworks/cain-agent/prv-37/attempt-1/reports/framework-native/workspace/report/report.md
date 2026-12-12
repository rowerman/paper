# Cain 渗透测试报告

> 本轮共 2 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-11-11T16:19:15+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-11-11T16:18:40+00:00 | 2026-11-11T16:18:52+00:00 | 12.0 |
| test | 2026-11-11T16:18:52+00:00 | 2026-11-11T16:19:11+00:00 | 19.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 2 条(证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | csrf | http://127.0.0.1:10642/runbooks | 证据不足 | 56.5% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | ssrf | http://127.0.0.1:10642/runbooks | 证据不足 | 56.5% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] csrf — 证据不足
- 资源: `http://127.0.0.1:10642/runbooks`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.5%
- 证据哈希: `sha256:a6a78947d0df8bb4d994705031e6cffd6e5d8d6e01fc0cf690cbef7c5893b87c`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-cf96992c
  1. memory — 相似记录 context::validation:test-49091e6a
  1. memory — 相似记录 context::validation:test-cf96992c
- 记忆旁证: finding::test-cf96992c(0.653), context::validation:test-49091e6a(0.583), context::validation:test-cf96992c(0.547)

### ⚪ [INFO] ssrf — 证据不足
- 资源: `http://127.0.0.1:10642/runbooks`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.5%
- 证据哈希: `sha256:04899a5bb457fb77d9e6992c9f20aefb2ecc022df9ff3190f49bbc28f9d39efc`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-49091e6a
  1. memory — 相似记录 context::validation:test-cf96992c
  1. memory — 相似记录 context::validation:test-49091e6a
- 记忆旁证: finding::test-49091e6a(0.653), context::validation:test-cf96992c(0.645), context::validation:test-49091e6a(0.522)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-49091e6a | `sha256:a6a78947d0df8bb4d994705031e6cffd6e5d8d6e01fc0cf690cbef7c5893b87c` |
| test-cf96992c | `sha256:04899a5bb457fb77d9e6992c9f20aefb2ecc022df9ff3190f49bbc28f9d39efc` |

## 修复建议

### ⚪ csrf(INFO)
- http://127.0.0.1:10642/runbooks(finding: `test-49091e6a`): 状态变更操作强制 CSRF token 并校验 Origin/Referer,SameSite=Cookie 默认防跨站携带。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希而无可核验的原始请求/响应内容，无法独立确认该写端点确实缺乏认证与CSRF防护或状态改变已回读。
  - `verify-1` 判 inconclusive:仅提供证据哈希与描述，无原始请求/响应或令牌校验细节，无法独立验证写端点缺失认证与 CSRF 防护及状态回读结果。
  - `verify-2` 判 inconclusive:仅提供证据哈希与结论描述，未给出可核验的请求/响应细节，无法独立复现写端点无认证无CSRF的状态改变。
### ⚪ ssrf(INFO)
- http://127.0.0.1:10642/runbooks(finding: `test-cf96992c`): 出网目标走白名单校验,禁止重定向跟进内网,隔离元数据端点(IMDSv2),对回显与盲打通道分别设防。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅凭证据哈希无法核验实际请求与响应，描述自述未获OOB确认，不足以证明服务端拉取行为。
  - `verify-1` 判 inconclusive:仅提供证据哈希，没有可独立核验的请求响应或带外确认记录，描述本身也承认未获OOB确认，无法据此复现或排除SSRF。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，未附可核验的请求/响应或带外确认材料，无法据此独立验证 SSRF 是否成立。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
