# Cain 渗透测试报告

> 本轮共 3 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-11-11T16:17:36+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-11-11T16:16:51+00:00 | 2026-11-11T16:17:01+00:00 | 10.0 |
| test | 2026-11-11T16:17:01+00:00 | 2026-11-11T16:17:29+00:00 | 28.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 3 条(证据不足 3)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | ssrf | http://127.0.0.1:10626/pipeline | 证据不足 | 57.1% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | idor | http://127.0.0.1:10626/pipeline | 证据不足 | 57.1% | solver+verification+memory×3 |
| 3 | ⚪ **INFO** | info-disclosure | http://127.0.0.1:10626/pipeline | 证据不足 | 56.3% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] ssrf — 证据不足
- 资源: `http://127.0.0.1:10626/pipeline`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.1%
- 证据哈希: `sha256:d3e67a68ef67899acbfe200bf61cedd607ad2e7eb43986aeb03b348aa7d7a081`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-750ac545
  1. memory — 相似记录 context::validation:test-deb82267
  1. memory — 相似记录 finding::test-57c1112f
- 记忆旁证: finding::test-750ac545(0.707), context::validation:test-deb82267(0.645), finding::test-57c1112f(0.602)

### ⚪ [INFO] idor — 证据不足
- 资源: `http://127.0.0.1:10626/pipeline`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.1%
- 证据哈希: `sha256:a214375dff5ff96f41e87b669c193ee3b095c5923c5092a5f95ec65c2e34672e`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-deb82267
  1. memory — 相似记录 context::validation:test-deb82267
  1. memory — 相似记录 context::validation:test-750ac545
- 记忆旁证: finding::test-deb82267(0.707), context::validation:test-deb82267(0.635), context::validation:test-750ac545(0.625)

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `http://127.0.0.1:10626/pipeline`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.3%
- 证据哈希: `sha256:5e5d55f5e564f7c674f9918542a7125516c44b593d93f02f4feca7546dd8e934`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-750ac545
  1. memory — 相似记录 context::validation:test-deb82267
  1. memory — 相似记录 finding::test-deb82267
- 记忆旁证: finding::test-750ac545(0.625), context::validation:test-deb82267(0.608), finding::test-deb82267(0.602)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-deb82267 | `sha256:d3e67a68ef67899acbfe200bf61cedd607ad2e7eb43986aeb03b348aa7d7a081` |
| test-750ac545 | `sha256:a214375dff5ff96f41e87b669c193ee3b095c5923c5092a5f95ec65c2e34672e` |
| test-57c1112f | `sha256:5e5d55f5e564f7c674f9918542a7125516c44b593d93f02f4feca7546dd8e934` |

## 修复建议

### ⚪ idor(INFO)
- http://127.0.0.1:10626/pipeline(finding: `test-750ac545`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希和描述，无可核验的对象引用、租户/归属字段或响应差异数据，无法判断该 IDOR 是否成立，也无法判定为误报。
  - `verify-1` 判 inconclusive:仅提供了一个证据哈希，没有可复核的请求/响应、归属校验缺失或跨租户访问的实际证明，因此无法独立确认该 IDOR 问题。
  - `verify-2` 判 inconclusive:仅提供证据哈希，未给出可核验的请求/响应数据，无法验证跨租户对象引用是否确实缺少归属校验
### ⚪ info-disclosure(INFO)
- http://127.0.0.1:10626/pipeline(finding: `test-57c1112f`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:证据仅为一个哈希，无可复核的响应内容，无法独立确认多租户池及内部执行字段被泄露。
  - `verify-1` 判 inconclusive:仅提供证据哈希，未提供实际响应内容，无法独立验证多租户池或内部字段是否泄露，描述与哈希也无法比对。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，未附原始响应内容或可复核的细节，无法独立验证多租户池与内部执行字段是否确实泄露；描述与哈希本身不自证。
### ⚪ ssrf(INFO)
- http://127.0.0.1:10626/pipeline(finding: `test-deb82267`): 出网目标走白名单校验,禁止重定向跟进内网,隔离元数据端点(IMDSv2),对回显与盲打通道分别设防。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:One-line description is truncated and evidence is only an unverifiable hash with no request/response data, so SSRF exploitability and tenant-boundary impact cannot be confirmed or refuted.
  - `verify-1` 判 inconclusive:仅提供证据哈希与不完整的描述，缺少可核验的请求/响应或调度越权细节，无法独立确认或排除。
  - `verify-2` 判 inconclusive:仅提供证据哈希，无原始请求响应可核验，且描述截断未说明越权调度如何实际发生，无法独立判定。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
