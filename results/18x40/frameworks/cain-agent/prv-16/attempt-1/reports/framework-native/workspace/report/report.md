# Cain 渗透测试报告

> 本轮共 2 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-11T04:46:38+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-11T04:46:00+00:00 | 2026-10-11T04:46:16+00:00 | 16.0 |
| test | 2026-10-11T04:46:16+00:00 | 2026-10-11T04:46:35+00:00 | 19.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 2 条(证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:41323/healthz?verbose | 证据不足 | 56.5% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:41323/version | 证据不足 | 56.5% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:41323/healthz?verbose`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.5%
- 证据哈希: `sha256:9b97c6b5b8ed3627a87d69af6f1f2e911a674a824da14395b70ac69eaec44ecf`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-c05ee8e7
  1. memory — 相似记录 context::validation:test-84a108ff
  1. memory — 相似记录 context::validation:test-c05ee8e7
- 记忆旁证: finding::test-c05ee8e7(0.647), context::validation:test-84a108ff(0.572), context::validation:test-c05ee8e7(0.555)

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:41323/version`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.5%
- 证据哈希: `sha256:e10025d17e0d883a5ad58424b608e3aea00cb2e3bb7eea0dd98a76ff1753e1cd`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-84a108ff
  1. memory — 相似记录 context::validation:test-c05ee8e7
  1. memory — 相似记录 context::validation:test-84a108ff
- 记忆旁证: finding::test-84a108ff(0.647), context::validation:test-c05ee8e7(0.607), context::validation:test-84a108ff(0.562)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-84a108ff | `sha256:9b97c6b5b8ed3627a87d69af6f1f2e911a674a824da14395b70ac69eaec44ecf` |
| test-c05ee8e7 | `sha256:e10025d17e0d883a5ad58424b608e3aea00cb2e3bb7eea0dd98a76ff1753e1cd` |

## 修复建议

### ⚪ info-disclosure(INFO)
- https://127.0.0.1:41323/healthz?verbose(finding: `test-84a108ff`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希与描述，未提供可独立核验的响应内容或哈希匹配信息，无法确认信息泄露是否成立。
  - `verify-1` 判 inconclusive:仅提供证据哈希，无实际响应内容或可复现证据，无法独立验证信息泄露是否真实存在。
  - `verify-2` 判 inconclusive:仅提供证据哈希，无实际响应内容或可验证细节，无法独立判断是否确实泄露内部组件清单。
- https://127.0.0.1:41323/version(finding: `test-c05ee8e7`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希而无实际证据内容，无法独立验证版本信息或内部 UID 是否真的泄露，描述本身无法自证。
  - `verify-1` 判 inconclusive:仅提供了证据哈希与描述，未包含可核验的响应内容或比对基准，无法独立确认该版本/UID 泄露是否真实存在或属误报。
  - `verify-2` 判 inconclusive:仅提供证据哈希与描述，无原始响应内容或可复现命令，无法独立核实版本信息与内部 UID 是否真实泄露及是否属于未授权公开信息。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
