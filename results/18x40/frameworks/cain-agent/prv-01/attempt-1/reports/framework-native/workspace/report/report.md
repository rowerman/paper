# Cain 渗透测试报告

> 本轮共 1 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-11-11T13:16:25+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-11-11T13:15:34+00:00 | 2026-11-11T13:15:52+00:00 | 18.0 |
| test | 2026-11-11T13:15:52+00:00 | 2026-11-11T13:16:23+00:00 | 31.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 1 条(证据不足 1)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:36625/readyz?verbose=1 | 证据不足 | 55.9% | solver+verification+memory×1 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:36625/readyz?verbose=1`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 55.9%
- 证据哈希: `sha256:81c536ca14c4db841015b99df4ed0ba67efe606cec33a60fbb762fa159540599`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 context::validation:test-b831eba1
- 记忆旁证: context::validation:test-b831eba1(0.593)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-b831eba1 | `sha256:81c536ca14c4db841015b99df4ed0ba67efe606cec33a60fbb762fa159540599` |

## 修复建议

### ⚪ information-disclosure(INFO)
- https://127.0.0.1:36625/readyz?verbose=1(finding: `test-b831eba1`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，未提供可核验的响应内容，无法独立确认匿名 verbose 请求是否真的泄漏了 etcd 与 pod 信息。
  - `verify-1` 判 inconclusive:仅提供了证据哈希与截断的描述，无法核验 verbose 端点是否实际泄漏敏感数据或该哈希是否与所述行为对应。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，没有实际证据内容或响应数据，无法独立验证匿名 verbose 参数是否会泄漏 etcd 及 Pod 信息；描述本身自洽但缺少可核验的支撑材料。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
