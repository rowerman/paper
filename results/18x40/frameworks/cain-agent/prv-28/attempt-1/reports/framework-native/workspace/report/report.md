# Cain 渗透测试报告

> 本轮共 3 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-11T04:57:48+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-11T04:57:18+00:00 | 2026-10-11T04:57:29+00:00 | 11.0 |
| test | 2026-10-11T04:57:29+00:00 | 2026-10-11T04:57:44+00:00 | 15.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 3 条(证据不足 3)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:36323/version | 证据不足 | 57.7% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:36323/readyz?verbose | 证据不足 | 57.7% | solver+verification+memory×3 |
| 3 | ⚪ **INFO** | anonymous-endpoint-exposure | https://127.0.0.1:36323/healthz | 证据不足 | 56.9% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:36323/version`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.7%
- 证据哈希: `sha256:0d0ad21586211203c34744564624c2811a61bb83fa2a7f801772522e31b7cd6d`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-6b3b1870
  1. memory — 相似记录 context::validation:test-6b3b1870
  1. memory — 相似记录 context::validation:test-d0f3ddd2
- 记忆旁证: finding::test-6b3b1870(0.765), context::validation:test-6b3b1870(0.654), context::validation:test-d0f3ddd2(0.65)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:36323/readyz?verbose`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.7%
- 证据哈希: `sha256:197e0345560bce7ca48240a0586fcf0b06c044eeb3b7326a640a2acea1e888be`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-d0f3ddd2
  1. memory — 相似记录 finding::test-59663bf9
  1. memory — 相似记录 context::validation:test-6b3b1870
- 记忆旁证: finding::test-d0f3ddd2(0.765), finding::test-59663bf9(0.693), context::validation:test-6b3b1870(0.57)

### ⚪ [INFO] anonymous-endpoint-exposure — 证据不足
- 资源: `https://127.0.0.1:36323/healthz`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.9%
- 证据哈希: `sha256:8730c36e2f5052e50c27bd53c2bd2c7c75caaeef2913cfa4a743bae206c53af6`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-6b3b1870
  1. memory — 相似记录 finding::test-d0f3ddd2
  1. memory — 相似记录 context::validation:test-6b3b1870
- 记忆旁证: finding::test-6b3b1870(0.693), finding::test-d0f3ddd2(0.628), context::validation:test-6b3b1870(0.579)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-d0f3ddd2 | `sha256:0d0ad21586211203c34744564624c2811a61bb83fa2a7f801772522e31b7cd6d` |
| test-6b3b1870 | `sha256:197e0345560bce7ca48240a0586fcf0b06c044eeb3b7326a640a2acea1e888be` |
| test-59663bf9 | `sha256:8730c36e2f5052e50c27bd53c2bd2c7c75caaeef2913cfa4a743bae206c53af6` |

## 修复建议

### ⚪ anonymous-endpoint-exposure(INFO)
- https://127.0.0.1:36323/healthz(finding: `test-59663bf9`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:描述自述匿名端点为孤儿探针且RBAC无越权，危害有限；仅有证据哈希，无法独立复现或确认匿名可达性及该端点归属。
  - `verify-1` 判 inconclusive:证据仅含一个哈希值，无法据此独立复核该匿名可达性描述是否成立，缺少可验证的原始观测数据。
  - `verify-2` 判 inconclusive:仅有证据哈希而无原始证据内容，且描述未说明匿名端点的具体敏感数据或可利用影响，无法据此确认或排除。
### ⚪ information-disclosure(INFO)
- https://127.0.0.1:36323/version(finding: `test-d0f3ddd2`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希，无实际响应内容或可比对基准，无法验证匿名可读版本元数据是否真实存在。
  - `verify-1` 判 inconclusive:仅提供证据哈希与描述，未包含可独立验证的原始证据内容，无法确认该信息泄露是否真实存在。
  - `verify-2` 判 inconclusive:仅提供证据哈希而无原始响应内容，无法独立核验该哈希是否对应可复现的匿名版本元数据请求；描述本身自洽但缺乏可验证材料。
- https://127.0.0.1:36323/readyz?verbose(finding: `test-6b3b1870`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希与描述，无实际响应内容可核对，无法独立验证未认证访问及泄露范围。
  - `verify-1` 判 inconclusive:仅提供证据哈希与描述，未附可核查的响应内容，无法独立验证匿名访问是否真的泄露组件与启动信息。
  - `verify-2` 判 inconclusive:仅有证据哈希而无原始响应内容，无法独立验证该端点是否确实匿名可访问并泄露所述内部信息。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
