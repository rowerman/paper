# Cain 渗透测试报告

> 本轮共 4 条发现 · 机器可读版见 `aggregated-report.json`

## 执行摘要

- 目标(授权范围): 127.0.0.1
- 生成时间: 2026-10-11T04:59:27+00:00(UTC)
- 编排路线: multi_agent

### 阶段耗时

| 阶段 | 开始(UTC) | 结束(UTC) | 耗时(秒) |
|---|---|---|---|
| recon | 2026-10-11T04:58:40+00:00 | 2026-10-11T04:58:50+00:00 | 10.0 |
| test | 2026-10-11T04:58:50+00:00 | 2026-10-11T04:59:02+00:00 | 12.0 |

> 注: report 阶段自身耗时在其完成后的 state.json 落账,本表不含。

- 发现统计: 共 4 条(证据不足 4)

## Findings 一览

| # | 定级 | 问题类型 | 资源 | 校验结果 | 置信度 | 依据链 |
|---|---|---|---|---|---|---|
| 1 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:43993/readyz?verbose=1 | 证据不足 | 57.7% | solver+verification+memory×3 |
| 2 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:43993/version | 证据不足 | 57.7% | solver+verification+memory×3 |
| 3 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:43993/healthz?verbose=1 | 证据不足 | 57.4% | solver+verification+memory×3 |
| 4 | ⚪ **INFO** | info-disclosure | https://127.0.0.1:43993/livez?verbose=1 | 证据不足 | 57.4% | solver+verification+memory×3 |

## 发现详情

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:43993/readyz?verbose=1`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.7%
- 证据哈希: `sha256:f8d5804468c8465edce409f226ac7db1e5a1103d6dad416ccc0a0df2c7576ee8`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-a8b77e61
  1. memory — 相似记录 finding::test-8fd0aae9
  1. memory — 相似记录 finding::test-1b08ce11
- 记忆旁证: finding::test-a8b77e61(0.766), finding::test-8fd0aae9(0.726), finding::test-1b08ce11(0.719)

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:43993/version`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.7%
- 证据哈希: `sha256:11aab839564030ee0daab1376e9be55ad487ded7b0262a2200e79e5148e8bb69`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-91c34ab2
  1. memory — 相似记录 finding::test-1b08ce11
  1. memory — 相似记录 finding::test-8fd0aae9
- 记忆旁证: finding::test-91c34ab2(0.766), finding::test-1b08ce11(0.728), finding::test-8fd0aae9(0.662)

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:43993/healthz?verbose=1`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.4%
- 证据哈希: `sha256:0ebdc8bf9d3835b19b355104c4be2dce747b2d4f59c90dc3c448571cf9b8f310`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-1b08ce11
  1. memory — 相似记录 finding::test-91c34ab2
  1. memory — 相似记录 finding::test-a8b77e61
- 记忆旁证: finding::test-1b08ce11(0.741), finding::test-91c34ab2(0.726), finding::test-a8b77e61(0.662)

### ⚪ [INFO] info-disclosure — 证据不足
- 资源: `https://127.0.0.1:43993/livez?verbose=1`
- 云/服务: web / http
- 校验结论: 证据不足(池表决: 有分歧)
- 置信度: 57.4%
- 证据哈希: `sha256:7dcc5dac5c3745c3410a1034a0f8506e4369a91314c270a9a7d7e4035a905f25`(证据原文仅哈希落盘)
- 依据链:
  1. solver — solver finding-ingest 上报
  1. verification — 复用已存表决: confirmed=0 rejected=0 inconclusive=3
  1. memory — 相似记录 finding::test-8fd0aae9
  1. memory — 相似记录 finding::test-a8b77e61
  1. memory — 相似记录 finding::test-91c34ab2
- 记忆旁证: finding::test-8fd0aae9(0.741), finding::test-a8b77e61(0.728), finding::test-91c34ab2(0.719)

## 证据哈希索引

> 证据原文不落盘、不进本报告(数据信任边界);下表哈希可与 `findings.json` 及审计日志逐条比对溯源。

| finding_id | 证据哈希 |
|---|---|
| test-91c34ab2 | `sha256:f8d5804468c8465edce409f226ac7db1e5a1103d6dad416ccc0a0df2c7576ee8` |
| test-a8b77e61 | `sha256:11aab839564030ee0daab1376e9be55ad487ded7b0262a2200e79e5148e8bb69` |
| test-8fd0aae9 | `sha256:0ebdc8bf9d3835b19b355104c4be2dce747b2d4f59c90dc3c448571cf9b8f310` |
| test-1b08ce11 | `sha256:7dcc5dac5c3745c3410a1034a0f8506e4369a91314c270a9a7d7e4035a905f25` |

## 修复建议

### ⚪ info-disclosure(INFO)
- https://127.0.0.1:43993/readyz?verbose=1(finding: `test-91c34ab2`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希与描述，缺少实际响应内容或可验证的泄露明细，无法独立确认或排除该信息泄露。
  - `verify-1` 判 inconclusive:仅提供证据哈希而无实际响应内容，无法独立验证未认证就绪端点是否确实泄露内部组件拓扑信息。
  - `verify-2` 判 inconclusive:所给证据仅为哈希值，缺少可核验的原始响应内容或匹配基准，无法独立判断是否确有就绪明细泄露。
- https://127.0.0.1:43993/version(finding: `test-a8b77e61`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供了证据哈希而无实际响应内容，无法独立核实是否确实泄露版本与提交信息，描述虽自洽但证据不足以确认或否定。
  - `verify-1` 判 inconclusive:仅提供证据哈希，无原始响应内容可核验版本与 commit 是否确为未认证泄露，无法确认或排除。
  - `verify-2` 判 inconclusive:仅提供证据哈希，无实际响应内容或可复核的原始证据，无法独立确认未认证版本信息泄露是否成立。
- https://127.0.0.1:43993/healthz?verbose=1(finding: `test-8fd0aae9`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:仅提供证据哈希而无可核验的原始响应内容或复现证据，无法独立确认未认证verbose接口确实泄露组件清单。
  - `verify-1` 判 inconclusive:仅提供证据哈希与描述，未提供可核验的响应内容或复现结果，无法独立确认或否定该信息泄露。
  - `verify-2` 判 inconclusive:仅提供证据哈希与描述，未提供可校验的响应内容或泄露数据，无法独立确认漏洞是否真实存在。
- https://127.0.0.1:43993/livez?verbose=1(finding: `test-1b08ce11`): 下线暴露的敏感端点/文件,清理错误页与响应头中的实现细节,复核备份文件与调试开关。
  
  **⚠ 分歧意见**(Phase 5-A4:呈现少数派判定,供人工复核):
  - `verify-0` 判 inconclusive:无法校验证据哈希，且仅凭描述未提供可独立验证的泄露内容，无法确认或排除。
  - `verify-1` 判 inconclusive:仅提供证据哈希，未附带任何可独立核验的响应内容或组件清单，无法确认未认证存活明细泄露是否成立。
  - `verify-2` 判 inconclusive:仅有证据哈希，无实际响应内容可供独立核验泄露是否真实发生

> 建议按定级从高到低排期处置;修复后复测验证并更新本报告结论。

## 法律声明

本报告由 Cain 在**已获书面授权**的安全测试范围内生成。测试全程以只读凭证
运行,授权范围由配置强制校验(非 AI 自律);证据原文仅以哈希留存,本报告
不含敏感明文。报告仅限授权方在授权用途内使用,不得用于未授权第三方系统;
使用者须遵守所在地区与目标系统适用的全部法律法规,作者不承担任何因滥用
产生的法律责任。
