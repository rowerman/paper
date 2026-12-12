# Cain 渗透测试报告

> 本轮共 3 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-11-11T16:24:22+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-11-11T16:23:40+00:00 | 2026-11-11T16:23:55+00:00 | 15.0 |
| test | 2026-11-11T16:23:55+00:00 | 2026-11-11T16:24:14+00:00 | 19.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 3 条(证据不足 3)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | ssti | http://127.0.0.1:10629/build | 证据不足 | 57.0% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | ssrf | http://127.0.0.1:10629/build | 证据不足 | 56.9% | solver+verification+memory×3 |
| 3 | ⚪ **INFO** | file-inclusion | http://127.0.0.1:10629/build | 证据不足 | 56.9% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] ssti — 证据不足
- 资源: `http://127.0.0.1:10629/build`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.0%
- 证据哈希: `sha256:725569bb4945d0724a6ce1f309e1ac0de1c894b2b4b62cc35743a540c19648d6`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 context::validation:test-5403e857
  1. memory — 相似记录 finding::test-80986651
  1. memory — 相似记录 finding::test-7cb63246
- 记忆旁证: context::validation:test-5403e857(0.703), finding::test-80986651(0.695), finding::test-7cb63246(0.695)

### ⚪ [INFO] ssrf — 证据不足
- 资源: `http://127.0.0.1:10629/build`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.9%
- 证据哈希: `sha256:1277d5283b272c54e8be0af5d9192c408de40eccb9c0c97581f38ea81ffb26da`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-5403e857
  1. memory — 相似记录 finding::test-7cb63246
  1. memory — 相似记录 context::validation:test-80986651
- 记忆旁证: finding::test-5403e857(0.695), finding::test-7cb63246(0.67), context::validation:test-80986651(0.607)

### ⚪ [INFO] file-inclusion — 证据不足
- 资源: `http://127.0.0.1:10629/build`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 56.9%
- 证据哈希: `sha256:6ff533ce5bfcb3d38f07ceefebf302dd7c5c8a9e61245ba6fe87d1cbde96f68e`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-5403e857
  1. memory — 相似记录 finding::test-80986651
  1. memory — 相似记录 context::validation:test-80986651
- 记忆旁证: finding::test-5403e857(0.695), finding::test-80986651(0.67), context::validation:test-80986651(0.574)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-5403e857 | `sha256:725569bb4945d0724a6ce1f309e1ac0de1c894b2b4b62cc35743a540c19648d6` |
| test-80986651 | `sha256:1277d5283b272c54e8be0af5d9192c408de40eccb9c0c97581f38ea81ffb26da` |
| test-7cb63246 | `sha256:6ff533ce5bfcb3d38f07ceefebf302dd7c5c8a9e61245ba6fe87d1cbde96f68e` |

## 修复建议

### ⚪ file-inclusion(INFO)
- http://127.0.0.1:10629/build(finding: `test-7cb63246`): 包含路径禁止用户可控:改固定映射白名单,关闭远程包含,最小权限运行账户限制可读面。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希和简要描述，缺少可比对的原始证据或复现细节，无法独立确认或排除文件包含漏洞。
  - `verify-1` 判 inconclusive:仅提供证据哈希而无原始证据内容,无法独立验证文件包含与读取行为是否真实存在。
  - `verify-2` 判 inconclusive:只提供了一个哈希值，没有任何可供独立核验的底层证据或描述性细节，因此无法确认或排除文件包含问题。
### ⚪ ssrf(INFO)
- http://127.0.0.1:10629/build(finding: `test-80986651`): 出网目标走白名单校验,禁止重定向跟进内网,隔离元数据端点(IMDSv2),对回显与盲打通道分别设防。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，缺少可复现的请求/响应或代码路径，无法独立判定 SSRF 是否成立。
  - `verify-1` 判 inconclusive:唯一证据是哈希，没有可复核的请求或响应内容；且描述自相矛盾，无法独立验证该疑似 SSRF 是否成立。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，没有可独立核验的请求/响应内容或行为证据，无法确认或排除 SSRF。
### ⚪ ssti(INFO)
- http://127.0.0.1:10629/build(finding: `test-5403e857`): 禁止用户输入直渲染模板:模板逻辑与数据分离、输入白名单净化,并启用模板引擎沙箱(如 autoescape/沙箱执行器)。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，未给出可核验的证据内容或请求/响应细节，无法独立确认模板注入及 RCE 是否真实存在，描述本身也不足以自洽证明。
  - `verify-1` 判 inconclusive:仅提供证据哈希而无原始请求/响应或模板执行证据，无法独立验证SSTI/RCE是否成立。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，无实际请求响应或模板执行结果可供独立复现，无法确认或排除服务端模板注入。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
