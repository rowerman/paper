# Cain 渗透测试报告

> 本轮共 1 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-07T08:37:30+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-07T08:36:59+00:00 | 2026-10-07T08:37:10+00:00 | 11.0 |
| test | 2026-10-07T08:37:10+00:00 | 2026-10-07T08:37:27+00:00 | 17.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 1 条(证据不足 1)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:40989/version | 证据不足 | 56.8% | solver+verification+memory×1 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:40989/version`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.8%
- 证据哈希: `sha256:7288450afa147a78bcdfbd0532f69018c004beaa809f008d9e6a908e3fabc517`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 context::validation:test-43372a22
- 记忆旁证: context::validation:test-43372a22(0.679)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-43372a22 | `sha256:7288450afa147a78bcdfbd0532f69018c004beaa809f008d9e6a908e3fabc517` |

## 修复建议

### ⚪ information-disclosure(INFO)
- https://127.0.0.1:40989/version(finding: `test-43372a22`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅有证据哈希而无原始响应内容或可核验的比对材料，无法独立确认/version端点确实匿名泄露K8s版本与构建信息，描述自洽性不足以判定。
  - `verify-1` 判 inconclusive:仅提供了证据哈希而无原始响应内容，无法独立验证 /version 是否确实匿名可读并泄露版本信息，描述与哈希之间缺乏可核对的关联依据。
  - `verify-2` 判 inconclusive:仅提供证据哈希而无可核验的原始响应内容，无法独立确认 /version 端点实际暴露的版本信息。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
