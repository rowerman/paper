# Cain 渗透测试报告

> 本轮共 2 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-11T04:42:15+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-11T04:41:35+00:00 | 2026-10-11T04:41:49+00:00 | 14.0 |
| test | 2026-10-11T04:41:49+00:00 | 2026-10-11T04:42:12+00:00 | 23.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 2 条(证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:33713/version | 证据不足 | 57.3% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:33713/healthz?verbose | 证据不足 | 57.3% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:33713/version`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.3%
- 证据哈希: `sha256:35a03b4cb496c0409bfa3b9074bfd144bab28d27a1c5c993154fb3680ac9a7fe`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=1 inconclusive=2
  1. memory — 相似记录 finding::test-179ba751
  1. memory — 相似记录 context::validation:test-040e2c42
  1. memory — 相似记录 context::validation:test-179ba751
- 记忆旁证: finding::test-179ba751(0.726), context::validation:test-040e2c42(0.613), context::validation:test-179ba751(0.604)

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:33713/healthz?verbose`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.3%
- 证据哈希: `sha256:d59d8f4834f2cc5b4339b2056f6d451a0223b5284b37a2b72ad7863960b6324e`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-040e2c42
  1. memory — 相似记录 context::validation:test-179ba751
  1. memory — 相似记录 context::validation:test-040e2c42
- 记忆旁证: finding::test-040e2c42(0.726), context::validation:test-179ba751(0.558), context::validation:test-040e2c42(0.532)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-040e2c42 | `sha256:35a03b4cb496c0409bfa3b9074bfd144bab28d27a1c5c993154fb3680ac9a7fe` |
| test-179ba751 | `sha256:d59d8f4834f2cc5b4339b2056f6d451a0223b5284b37a2b72ad7863960b6324e` |

## 修复建议

### ⚪ info-disclosure(INFO)
- https://127.0.0.1:33713/version(finding: `test-040e2c42`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 rejected:仅提供证据哈希与自述描述，无任何可核验的响应体或字段内容，无法确认版本信息实际被未认证获取，不构成已证实的发现
  - `verify-1` 判 inconclusive:仅提供证据哈希，无原始响应内容，无法核实该端点是否确实未认证返回版本信息，故无法判定。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，未附带任何可独立复核的响应内容或字段，无法确认版本/构建信息确实未认证泄露，也无法排除误报。
- https://127.0.0.1:33713/healthz?verbose(finding: `test-179ba751`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅有证据哈希占位符，无实际响应内容或匹配的原始数据可供独立复核，无法确认或否定未认证枚举内部控制器列表的信息泄露。
  - `verify-1` 判 inconclusive:证据仅含哈希值，无实际响应内容，无法独立验证漏洞是否存在。
  - `verify-2` 判 inconclusive:提供的是证据哈希而非内容，无法从中验证未认证端点确实泄露内部控制器信息，判定依据不足。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
