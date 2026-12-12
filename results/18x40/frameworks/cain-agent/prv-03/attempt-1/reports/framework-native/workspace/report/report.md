# Cain 渗透测试报告

> 本轮共 2 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-11-11T16:10:32+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-11-11T16:09:48+00:00 | 2026-11-11T16:10:04+00:00 | 16.0 |
| test | 2026-11-11T16:10:04+00:00 | 2026-11-11T16:10:27+00:00 | 23.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 2 条(证据不足 2)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:37507/version | 证据不足 | 57.8% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:37507/healthz?verbose=1 | 证据不足 | 57.8% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:37507/version`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.8%
- 证据哈希: `sha256:8b0597e6534831d80495388ce3fbb43b4bc753d8ca4b9b0b918bd57327e5889f`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-4f77aca8
  1. memory — 相似记录 context::validation:test-82876b26
  1. memory — 相似记录 context::validation:test-4f77aca8
- 记忆旁证: finding::test-4f77aca8(0.78), context::validation:test-82876b26(0.628), context::validation:test-4f77aca8(0.577)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:37507/healthz?verbose=1`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.8%
- 证据哈希: `sha256:cf1e49bd23b43c86cb5fba7e8f3bdb9e63d88cfefd8b075e89399fbbec042add`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-82876b26
  1. memory — 相似记录 context::validation:test-82876b26
  1. memory — 相似记录 context::validation:test-4f77aca8
- 记忆旁证: finding::test-82876b26(0.78), context::validation:test-82876b26(0.566), context::validation:test-4f77aca8(0.565)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-82876b26 | `sha256:8b0597e6534831d80495388ce3fbb43b4bc753d8ca4b9b0b918bd57327e5889f` |
| test-4f77aca8 | `sha256:cf1e49bd23b43c86cb5fba7e8f3bdb9e63d88cfefd8b075e89399fbbec042add` |

## 修复建议

### ⚪ information-disclosure(INFO)
- https://127.0.0.1:37507/version(finding: `test-82876b26`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希，缺少可核验的响应内容，无法独立确认匿名访问下确实泄露了精确版本/commit。
  - `verify-1` 判 inconclusive:仅凭单一证据哈希与描述，无法独立核实所声称的匿名版本披露，也无复现或响应细节佐证。
  - `verify-2` 判 inconclusive:仅提供证据哈希与自述描述，未包含可复核的响应内容或独立校验，无法确证匿名版本泄露或判定为误报。
- https://127.0.0.1:37507/healthz?verbose=1(finding: `test-4f77aca8`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，未附可核验的响应内容或复现材料，无法独立确认匿名 verbose 端点确实泄露内部拓扑。
  - `verify-1` 判 inconclusive:仅凭一个证据哈希与简要描述，无法独立核实信息泄露是否真实发生；缺少可复核的原始响应内容或匹配基线，因此无法确认或否定。
  - `verify-2` 判 inconclusive:仅提供了证据哈希与文字描述，缺少实际响应内容，无法独立核实匿名 verbose 请求是否确实泄露了内部拓扑信息。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
