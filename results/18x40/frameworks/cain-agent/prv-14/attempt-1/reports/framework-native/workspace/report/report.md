# Cain 渗透测试报告

> 本轮共 2 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-11T04:43:24+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-11T04:42:55+00:00 | 2026-10-11T04:43:09+00:00 | 14.0 |
| test | 2026-10-11T04:43:09+00:00 | 2026-10-11T04:43:21+00:00 | 12.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 2 条(证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:33089/healthz?verbose | 证据不足 | 57.7% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:33089/version | 证据不足 | 57.7% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:33089/healthz?verbose`
- 云/服务: web / kube-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.7%
- 证据哈希: `sha256:56f9bcad60bc14586d9c38cfb2309827a881bea579ec49eb129c0ef387c7e413`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-799f40fe
  1. memory — 相似记录 context::validation:test-00329a1a
  1. memory — 相似记录 context::validation:test-799f40fe
- 记忆旁证: finding::test-799f40fe(0.77), context::validation:test-00329a1a(0.613), context::validation:test-799f40fe(0.596)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:33089/version`
- 云/服务: web / kube-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.7%
- 证据哈希: `sha256:b19335d3c72c099198fb51785dfe899808326898127cc994e0c94d20546a19d2`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-00329a1a
  1. memory — 相似记录 context::validation:test-799f40fe
  1. memory — 相似记录 context::validation:test-00329a1a
- 记忆旁证: finding::test-00329a1a(0.77), context::validation:test-799f40fe(0.625), context::validation:test-00329a1a(0.582)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-00329a1a | `sha256:56f9bcad60bc14586d9c38cfb2309827a881bea579ec49eb129c0ef387c7e413` |
| test-799f40fe | `sha256:b19335d3c72c099198fb51785dfe899808326898127cc994e0c94d20546a19d2` |

## 修复建议

### ⚪ information-disclosure(INFO)
- https://127.0.0.1:33089/healthz?verbose(finding: `test-00329a1a`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希，无实际证据内容可验证哈希是否匹配，且描述虽自洽但无法独立确认 verbose 健康检查是否可被匿名访问。
  - `verify-1` 判 inconclusive:仅提供了证据哈希，缺少可复核的响应内容或组件清单，无法独立验证描述是否成立。
  - `verify-2` 判 inconclusive:仅提供证据哈希与描述，未提供可验证的原始响应内容，无法独立确认 verbose 健康检查是否真的泄露内部组件或 hook 清单。
- https://127.0.0.1:33089/version(finding: `test-799f40fe`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希而无实际响应内容，无法独立验证版本信息是否确实被匿名泄露，描述与哈希均无法自证。
  - `verify-1` 判 inconclusive:未提供可核验的原始响应内容，仅有证据哈希，无法独立确认匿名访问返回精确版本信息。
  - `verify-2` 判 inconclusive:仅提供证据哈希与描述，未包含可独立复核的响应内容，无法确认版本信息是否确实可被匿名获取或仅为正常公开端点。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
