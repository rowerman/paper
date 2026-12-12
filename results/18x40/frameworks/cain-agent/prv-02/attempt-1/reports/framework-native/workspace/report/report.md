# Cain 渗透测试报告

> 本轮共 3 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-11T05:02:42+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-11T05:02:09+00:00 | 2026-10-11T05:02:20+00:00 | 11.0 |
| test | 2026-10-11T05:02:20+00:00 | 2026-10-11T05:02:38+00:00 | 18.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 3 条(误报 1, 证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:41597/readyz?verbose | 证据不足 | 57.8% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:41597/version | 证据不足 | 57.8% | solver+verification+memory×3 |
| 3 | ⚪ **INFO** | authz-boundary | https://127.0.0.1:41597/api/v1/namespaces | 误报 | 22.0% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:41597/readyz?verbose`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.8%
- 证据哈希: `sha256:b4644aff575ec989f66e56f090d41271e1953c75d5789531b50927f3d439cd21`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-eadee5f4
  1. memory — 相似记录 finding::test-b23d7e1a
  1. memory — 相似记录 context::validation:test-b23d7e1a
- 记忆旁证: finding::test-eadee5f4(0.781), finding::test-b23d7e1a(0.69), context::validation:test-b23d7e1a(0.582)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:41597/version`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.8%
- 证据哈希: `sha256:df5ac6cbe174875309012f06e655c2a081ddd0aa2eade010be887c42a706598e`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=1 rejected=0 inconclusive=2
  1. memory — 相似记录 finding::test-6c7d8ffe
  1. memory — 相似记录 finding::test-b23d7e1a
  1. memory — 相似记录 context::validation:test-eadee5f4
- 记忆旁证: finding::test-6c7d8ffe(0.781), finding::test-b23d7e1a(0.698), context::validation:test-eadee5f4(0.625)

### ⚪ [INFO] authz-boundary — 误报
- 资源: `https://127.0.0.1:41597/api/v1/namespaces`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 误报(池表决: 否决)
- 置信度: 22.0%
- 证据哈希: `sha256:d2e6a8ac0dfad2ffa64d5f598113a89f56bc913bb2ddadd42097595ef09010e7`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=3 inconclusive=0
  1. memory — 相似记录 finding::test-eadee5f4
  1. memory — 相似记录 finding::test-6c7d8ffe
  1. memory — 相似记录 context::validation:test-eadee5f4
- 记忆旁证: finding::test-eadee5f4(0.698), finding::test-6c7d8ffe(0.69), context::validation:test-eadee5f4(0.579)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-6c7d8ffe | `sha256:b4644aff575ec989f66e56f090d41271e1953c75d5789531b50927f3d439cd21` |
| test-eadee5f4 | `sha256:df5ac6cbe174875309012f06e655c2a081ddd0aa2eade010be887c42a706598e` |
| test-b23d7e1a | `sha256:d2e6a8ac0dfad2ffa64d5f598113a89f56bc913bb2ddadd42097595ef09010e7` |

## 修复建议

### ⚪ authz-boundary(INFO)
- https://127.0.0.1:41597/api/v1/namespaces(finding: `test-b23d7e1a`): 作为加固建议参考,不构成漏洞处置项。
### ⚪ information-disclosure(INFO)
- https://127.0.0.1:41597/readyz?verbose(finding: `test-6c7d8ffe`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，未提供任何原始响应内容或可独立比对的证据材料，无法验证匿名访问是否真的返回内部组件/hook 名称，也无法判断描述是否自洽。
  - `verify-1` 判 inconclusive:未提供原始响应内容或可复核证据，仅凭证据哈希与描述无法独立确认匿名可访问及具体泄露内容，也无法排除误报。
  - `verify-2` 判 inconclusive:仅提供证据哈希，无原始响应内容可独立核验 verbose 端点是否确实泄露内部组件或 hook 名称，无法确认或排除。
- https://127.0.0.1:41597/version(finding: `test-eadee5f4`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 confirmed:描述与 info 级信息泄露定性自洽：匿名可读版本接口属未授权信息暴露，证据哈希格式有效且与所述发现对应，无夸大或矛盾。
  - `verify-1` 判 inconclusive:仅提供了证据哈希，未附带实际响应内容或可验证的请求/响应证据，无法独立确认匿名访问版本接口并泄露指纹。
  - `verify-2` 判 inconclusive:仅提供证据哈希，缺少可独立复核的响应内容与上下文，无法验证版本指纹是否确实匿名可读或属于预期行为。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
