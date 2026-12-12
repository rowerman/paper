# Cain 渗透测试报告

> 本轮共 2 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-07T08:17:29+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-07T08:16:27+00:00 | 2026-10-07T08:16:39+00:00 | 12.0 |
| test | 2026-10-07T08:16:39+00:00 | 2026-10-07T08:17:20+00:00 | 41.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 2 条(证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | insecure-deserialization | http://127.0.0.1:10605/parse | 证据不足 | 57.0% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | information-disclosure | http://127.0.0.1:10605/parse | 证据不足 | 57.0% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] insecure-deserialization — 证据不足
- 资源: `http://127.0.0.1:10605/parse`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.0%
- 证据哈希: `sha256:6115e77d9a620fff1417c4a4247a7f06df862a57ab56a0ba3cf736787bc9c5da`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-3f52b884
  1. memory — 相似记录 context::validation:test-51d6c88c
  1. memory — 相似记录 context::validation:test-3f52b884
- 记忆旁证: finding::test-3f52b884(0.702), context::validation:test-51d6c88c(0.644), context::validation:test-3f52b884(0.578)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `http://127.0.0.1:10605/parse`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.0%
- 证据哈希: `sha256:2924108a261468d7dec8b1f5fde0e2290547b50b433080240bde21afb584b4aa`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-51d6c88c
  1. memory — 相似记录 context::validation:test-51d6c88c
  1. memory — 相似记录 context::validation:test-3f52b884
- 记忆旁证: finding::test-51d6c88c(0.702), context::validation:test-51d6c88c(0.62), context::validation:test-3f52b884(0.597)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-51d6c88c | `sha256:6115e77d9a620fff1417c4a4247a7f06df862a57ab56a0ba3cf736787bc9c5da` |
| test-3f52b884 | `sha256:2924108a261468d7dec8b1f5fde0e2290547b50b433080240bde21afb584b4aa` |

## 修复建议

### ⚪ information-disclosure(INFO)
- http://127.0.0.1:10605/parse(finding: `test-3f52b884`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅有证据哈希，未提供可核验的响应内容或字段，无法判断回显是否真的泄露解析器信息。
  - `verify-1` 判 inconclusive:仅提供了证据哈希，缺少可对照的原始证据内容，无法独立验证该信息泄露描述是否成立。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，没有可核验的原始证据或响应内容，无法独立确认信息泄露是否真实发生。
### ⚪ insecure-deserialization(INFO)
- http://127.0.0.1:10605/parse(finding: `test-51d6c88c`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅有证据哈希与描述，无实际请求响应或反序列化行为证据，无法确认漏洞存在与否。
  - `verify-1` 判 inconclusive:仅提供证据哈希与推测性描述，未含可独立核验的请求体或代码片段，无法判定是否确实存在不安全反序列化。
  - `verify-2` 判 inconclusive:仅提供了证据哈希与断言性描述，缺少实际请求/响应或代码片段，无法独立验证请求体确由 PyYAML 反序列化且存在不安全利用路径。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
