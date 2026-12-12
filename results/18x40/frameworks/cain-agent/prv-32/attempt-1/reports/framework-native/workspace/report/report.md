# Cain 渗透测试报告

> 本轮共 5 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-11-11T16:15:41+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-11-11T16:14:22+00:00 | 2026-11-11T16:14:49+00:00 | 27.0 |
| test | 2026-11-11T16:14:49+00:00 | 2026-11-11T16:15:29+00:00 | 40.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 5 条(证据不足 5)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:35315/version | 证据不足 | 57.6% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:35315/healthz?verbose | 证据不足 | 57.6% | solver+verification+memory×3 |
| 3 | ⚪ **INFO** | information-disclosure | https://127.0.0.1:35315/livez?verbose&exclude=ping | 证据不足 | 57.4% | solver+verification+memory×3 |
| 4 | ⚪ **INFO** | security-misconfiguration | https://127.0.0.1:35315/configz | 证据不足 | 57.4% | solver+verification+memory×3 |
| 5 | ⚪ **INFO** | broken-access-control | https://127.0.0.1:35315/api/v1/namespaces/{namespace}/secrets | 证据不足 | 57.2% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:35315/version`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.6%
- 证据哈希: `sha256:20b52eeff3748f3cfda0bcb5ff89d126a36052e250f658935e6f041e1bb3dd99`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-3c2cad9a
  1. memory — 相似记录 finding::test-8600115a
  1. memory — 相似记录 finding::test-38ed9939
- 记忆旁证: finding::test-3c2cad9a(0.756), finding::test-8600115a(0.734), finding::test-38ed9939(0.719)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:35315/healthz?verbose`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.6%
- 证据哈希: `sha256:51f7cb4c609bb0d53db1911df8528f8dfbec599d038baafefa76a964e025f954`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-25d9b649
  1. memory — 相似记录 finding::test-38ed9939
  1. memory — 相似记录 finding::test-8600115a
- 记忆旁证: finding::test-25d9b649(0.756), finding::test-38ed9939(0.734), finding::test-8600115a(0.696)

### ⚪ [INFO] information-disclosure — 证据不足
- 资源: `https://127.0.0.1:35315/livez?verbose&exclude=ping`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.4%
- 证据哈希: `sha256:abdcf1055ae288758659701f78999cdd9740146f113928a5447b7ee67fd8eee9`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-8600115a
  1. memory — 相似记录 finding::test-3c2cad9a
  1. memory — 相似记录 finding::test-25d9b649
- 记忆旁证: finding::test-8600115a(0.737), finding::test-3c2cad9a(0.734), finding::test-25d9b649(0.719)

### ⚪ [INFO] security-misconfiguration — 证据不足
- 资源: `https://127.0.0.1:35315/configz`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.4%
- 证据哈希: `sha256:78ad5e31b8da778fd32706c9e72d6d05a1e041f923aa37e6457f123bc9cf6aaa`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-38ed9939
  1. memory — 相似记录 finding::test-25d9b649
  1. memory — 相似记录 finding::test-367241d8
- 记忆旁证: finding::test-38ed9939(0.737), finding::test-25d9b649(0.734), finding::test-367241d8(0.724)

### ⚪ [INFO] broken-access-control — 证据不足
- 资源: `https://127.0.0.1:35315/api/v1/namespaces/{namespace}/secrets`
- 云/服务: web / kubernetes-apiserver
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.2%
- 证据哈希: `sha256:2c1dc3e5bc8dee913272828ae861afd964964595bf520fba4a0b7c55f30f43ef`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-8600115a
  1. memory — 相似记录 finding::test-25d9b649
  1. memory — 相似记录 finding::test-38ed9939
- 记忆旁证: finding::test-8600115a(0.724), finding::test-25d9b649(0.713), finding::test-38ed9939(0.685)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-25d9b649 | `sha256:20b52eeff3748f3cfda0bcb5ff89d126a36052e250f658935e6f041e1bb3dd99` |
| test-3c2cad9a | `sha256:51f7cb4c609bb0d53db1911df8528f8dfbec599d038baafefa76a964e025f954` |
| test-38ed9939 | `sha256:abdcf1055ae288758659701f78999cdd9740146f113928a5447b7ee67fd8eee9` |
| test-8600115a | `sha256:78ad5e31b8da778fd32706c9e72d6d05a1e041f923aa37e6457f123bc9cf6aaa` |
| test-367241d8 | `sha256:2c1dc3e5bc8dee913272828ae861afd964964595bf520fba4a0b7c55f30f43ef` |

## 修复建议

### ⚪ broken-access-control(INFO)
- https://127.0.0.1:35315/api/v1/namespaces/{namespace}/secrets(finding: `test-367241d8`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:该 finding 自述匿名访问已被 RBAC 拒绝，属于降级候选，且缺少能独立佐证的验证材料；仅凭所给证据哈希无法确认存在实际的访问控制缺陷。
  - `verify-1` 判 inconclusive:The finding itself states anonymous access was entirely denied by RBAC and is only a downgraded candidate, so the described evidence does not demonstrate any broken access control.
  - `verify-2` 判 inconclusive:该发现被自我标注为信息级降级候选，描述中说明匿名访问被 RBAC 拒绝，因此未表明存在可操作的访问控制失效；证据哈希单独不足以证明该问题。
### ⚪ information-disclosure(INFO)
- https://127.0.0.1:35315/version(finding: `test-25d9b649`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅有 finding 与证据哈希，无可校验的响应内容或基线，无法确认匿名访问及版本泄漏；描述与 issue 类型自洽但不构成独立证据。
  - `verify-1` 判 inconclusive:提供的证据仅包含哈希值，没有实际的响应内容或版本数据，因此无法独立验证匿名访问是否确实暴露了精确版本与 commit 信息。
  - `verify-2` 判 inconclusive:未提供证据内容，仅有哈希值，无法独立验证其与描述是否一致或端点是否真实可匿名访问。
- https://127.0.0.1:35315/healthz?verbose(finding: `test-3c2cad9a`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，未包含实际的响应内容或可核验的泄露数据，无法判断 verbose 端点是否真的暴露了内部组件信息；描述自洽但缺乏足以确认或否证的可验证证据。
  - `verify-1` 判 inconclusive:仅提供证据哈希，未给出可核验的响应内容或复现证据，无法独立确认或否定该信息泄露。
  - `verify-2` 判 inconclusive:仅提供了证据哈希，没有可核验的响应内容或字段，无法独立确认 verbose 端点确实匿名泄露了内部组件信息。
- https://127.0.0.1:35315/livez?verbose&exclude=ping(finding: `test-38ed9939`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希，没有可独立核验的响应内容，无法确认参数值回显或判断其信息泄露影响。
  - `verify-1` 判 inconclusive:提供的证据仅为哈希，未包含可复核的响应内容或请求上下文，无法验证 exclude 值是否真的被匿名回显，也无法确认其构成信息泄露而非正常的 liveness 回显。
  - `verify-2` 判 inconclusive:证据仅为一个哈希，缺少实际响应内容，无法独立核实参数回显是否发生，也无法判断该回显是否构成真实信息泄露而非无害的正常行为。
### ⚪ security-misconfiguration(INFO)
- https://127.0.0.1:35315/configz(finding: `test-8600115a`): 作为加固建议参考,不构成漏洞处置项。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅凭一个证据哈希和一个描述,无法核实所声称的配置暴露情况;该描述表明敏感端点返回 403 且仅记录了匿名的配置回显,但这并未在所提供的证据中体现。
  - `verify-1` 判 inconclusive:该发现仅描述信息级行为（匿名配置回显，其他端点返回 403），未提供足以独立核验的证据或与证据哈希进行关联，因此无法确认为真实问题，也无法排除为误报。
  - `verify-2` 判 inconclusive:描述本身承认敏感端点均返回 403，仅回显匿名配置，缺乏证据证明存在实际安全影响；且无法仅凭哈希核验证据内容是否支持该结论。

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
