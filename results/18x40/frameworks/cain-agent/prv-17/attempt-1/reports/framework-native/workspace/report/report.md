# Cain 渗透测试报告

> 本轮共 1 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-11T04:52:55+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-11T04:52:20+00:00 | 2026-10-11T04:52:30+00:00 | 10.0 |
| test | 2026-10-11T04:52:30+00:00 | 2026-10-11T04:52:53+00:00 | 23.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 1 条(证据不足 1)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:35613/version | 证据不足 | 55.5% | solver+verification+memory×1 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:35613/version`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 55.5%
- 证据哈希: `sha256:18e9d8e6b223f7eadb5f8cd41aacee1ce086303b05b0cb65772c90123684b6d6`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 context::validation:test-f03afc0a
- 记忆旁证: context::validation:test-f03afc0a(0.554)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-f03afc0a | `sha256:18e9d8e6b223f7eadb5f8cd41aacee1ce086303b05b0cb65772c90123684b6d6` |

## 修复建议

### ⚪ information-disclosure(INFO)
- https://127.0.0.1:35613/version(finding: `test-f03afc0a`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅有证据哈希，无法核对哈希是否匹配及描述是否自洽，缺乏可验证的实际证据内容。
  - `verify-1` 判 inconclusive:仅提供证据哈希与描述，未包含可独立复核的实际响应内容或比对基准，无法确认或排除信息泄露。
  - `verify-2` 判 inconclusive:仅提供证据哈希，缺少可核验的响应内容或指称泄露的具体字段，无法独立确认版本指纹与组件清单实际暴露。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
