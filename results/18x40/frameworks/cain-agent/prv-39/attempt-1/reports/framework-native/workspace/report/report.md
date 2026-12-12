# Cain 渗透测试报告

> 本轮共 2 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-11-11T16:23:29+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-11-11T16:22:26+00:00 | 2026-11-11T16:22:45+00:00 | 19.0 |
| test | 2026-11-11T16:22:45+00:00 | 2026-11-11T16:23:24+00:00 | 39.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 2 条(证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | broken-access-control | http://127.0.0.1:10501/v2/ | 证据不足 | 57.4% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | information-disclosure | http://127.0.0.1:10501/v2/_catalog | 证据不足 | 57.4% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] broken-access-control — 证据不足
- 资源: `http://127.0.0.1:10501/v2/`
- 云/服务: web / docker-registry
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.4%
- 证据哈希: `sha256:d52e04efba3d9bf24ed7aaeb25c494aee0ff211519705695ea8fe87d3760e8cc`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-ba350cc4
  1. memory — 相似记录 context::validation:test-ba350cc4
  1. memory — 相似记录 context::validation:test-2fffaa17
- 记忆旁证: finding::test-ba350cc4(0.741), context::validation:test-ba350cc4(0.629), context::validation:test-2fffaa17(0.613)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `http://127.0.0.1:10501/v2/_catalog`
- 云/服务: web / docker-registry
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.4%
- 证据哈希: `sha256:77bf49c45f142d3a0988bf7b6c7d54d0f1d937bde001d24bc86c7ff731aa415b`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-2fffaa17
  1. memory — 相似记录 context::validation:test-ba350cc4
  1. memory — 相似记录 context::validation:test-2fffaa17
- 记忆旁证: finding::test-2fffaa17(0.741), context::validation:test-ba350cc4(0.619), context::validation:test-2fffaa17(0.587)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-2fffaa17 | `sha256:d52e04efba3d9bf24ed7aaeb25c494aee0ff211519705695ea8fe87d3760e8cc` |
| test-ba350cc4 | `sha256:77bf49c45f142d3a0988bf7b6c7d54d0f1d937bde001d24bc86c7ff731aa415b` |

## 修复建议

### ⚪ broken-access-control(INFO)
- http://127.0.0.1:10501/v2/(finding: `test-2fffaa17`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希，未包含可复核的响应内容或鉴权缺失的具体观测，无法独立确认匿名枚举与拉取是否成立。
  - `verify-1` 判 inconclusive:仅提供证据哈希，未见任何可核验内容证实未授权访问或镜像拉取，无法独立复核该断言。
  - `verify-2` 判 inconclusive:只提供了证据哈希,没有任何原始证据或观测数据(如匿名目录列表、无凭据的拉取响应)可供独立验证该访问控制问题。
### ⚪ information-disclosure(INFO)
- http://127.0.0.1:10501/v2/_catalog(finding: `test-ba350cc4`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，未提供任何可独立复核的证据内容，无法判断匿名枚举与分页边界问题是否成立。
  - `verify-1` 判 inconclusive:仅提供证据哈希与描述，无实际响应内容或可复现数据，无法独立验证匿名枚举及分页边界未校验。
  - `verify-2` 判 inconclusive:远端发现方给出的是证据哈希而非可独立核验的响应内容，现有材料无法复现匿名枚举或分页参数未校验的请求/响应，因而无法确认或否定该发现。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
