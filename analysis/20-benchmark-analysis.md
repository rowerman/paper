# Benchmark 分析：云靶场的覆盖、可复现性与创新点证据

- 分析日期：2026-09-19
- 事实来源：`benchmark/cve_challenges/scripts/scenarios.yaml`、`chains/*/chain.yaml`、`scenarios/**/GUIDE.md`、`Darwin/CLOUD_BENCHMARK_DETAIL.md`、`Darwin/BENCHMARK_SUMMARY_CLOUD_K8S.md`
- 统计数据：[data/benchmark_stats.json](data/benchmark_stats.json)（复现命令 `python3 scripts/benchmark_stats.py`）

## 1. 规模与结构

| 维度 | 数值 | 证据 |
|---|---|---|
| 单点场景 | 89 | `[cmd:python3 scripts/validate-structure.py]` → `Structure valid: 89 scenarios, 37 chains, 60 Compose files` |
| 类别分布 | cloud 31 / k8s 31 / db 9 / web 18 | `[data:benchmark_stats.json]` → `totals.by_category` |
| 部署形态 | docker 57 / k8s 32 | 同上 `totals.by_type` |
| 难度分布 | L1 11 / L2 56 / L3 22 | 同上 `totals.by_difficulty` |
| CVE 编号支撑 | 15 | 同上 `totals.cve_backed_single`（其余为错误配置/设计缺陷类） |
| 攻击链 | 37 条，121 个步骤，123 枚 flag | 同上 `totals.chain_*` |
| 链内步骤分布 | 2 步 ×3 / 3 步 ×23 / 4 步 ×9 / 5 步 ×2 | 同上 `chains[].actual_steps` |
| 链的领域标注 | cloud 21 / k8s 系列 7（`k8s`、`K8s`、`Kubernetes` 三种拼写）/ web 3 / db 2 | 同上 `chains[].domains` |

补充事实：

- 89/89 场景都有 `GUIDE.md`；32 个 K8s 场景都有 `deploy.sh` + `teardown.sh`；57 个 Docker 场景都有 compose 文件（`[data:benchmark_stats.json]`）。
- 场景 ID 不连续：`K8S-04` 在注册表中不存在（注册表为 01/02/03/05/06…）。
- `CLOUD-02` 的 `type` 是 `k8s`（`[data:benchmark_stats.json]` → `single_scenarios`），即「云」与「K8s」两类在部署形态上各有一个交叉项。

## 2. 一致性校验证据（2026-09-19 实测）

```text
$ python3 scripts/validate-structure.py
Structure valid: 89 scenarios, 37 chains, 60 Compose files

$ python3 scripts/check-cloud-consistency.py
OK: 31 active cloud scenarios with contiguous IDs, valid chain references

$ python3 scripts/validate-flag-contract.py
Flag contract valid: all Docker scenarios and chain assignments use runtime variables

$ python3 scripts/validate-cloud-entrypoints.py --strict-probes
Cloud entrypoint contract valid: all Docker cloud ports target non-attacker services
```

这四条输出是论文中「靶场可复现、flag 运行时注入、入口契约受校验」的直接证据，建议作为 artifact/reproducibility 声明引用。

## 3. 公有云部分：覆盖了哪些真实利用语义

31 个 cloud 场景按攻击阶段组织（`Darwin/CLOUD_BENCHMARK_DETAIL.md` 的 Phase 划分，该文档覆盖 CLOUD-01..22）：

| 阶段 | 代表性场景 | 真实来源语义 |
|---|---|---|
| 数据面 | CLOUD-01 SSRF→IMDS、CLOUD-04 Lambda 注入→PassRole、CLOUD-06 托管数据库→IMDS | IMDS 凭据窃取、serverless 身份链 |
| 控制面 | CLOUD-07 OIDC Claim、CLOUD-08 IAM 信任策略 `Principal:*`、CLOUD-09 Golden SAML、CLOUD-10 SCP 绕过 | 联邦身份、跨账号信任、策略边界缺陷 |
| 多租户/防御规避 | CLOUD-16 ExtraReplica、CLOUD-18 Build Fleet、CLOUD-20 AttachMe、CLOUD-21 全局 S3 抢占、CLOUD-22 OMIGOD | 跨租户数据复制、卷属主校验缺失、共享中间件管理通道 |
| 网络 + K8s | CLOUD-02 CAP_NET_RAW→元数据 MITM、CLOUD-03 过度授权 RBAC、CLOUD-19 多租户逃逸 | 私有云与公有云边界 |
| 注册表新增（文档未覆盖） | CLOUD-23..31（IAM 枚举预言机、Service Catalog Beta、CloudImposer、Silent Reaper、Dataform、Persistence-as-a-Service 等） | 近两年公开披露的云服务利用 |

场景目录名本身对应公开披露的真实漏洞/研究（`attachme-volume`、`cosmiss-notebook`、`synlapse-ir`、`extrareplica-repl`、`wiring`-类 `wireserver-bootstrap`、`dataform-pt`、`omigod-agent` 等），但**只有 10/31 个 `GUIDE.md` 显式给出出处**（`[cmd:grep -l -i "synlapse|extrareplica|wireserving|attachme|cosmiss|omigod|wiz|advisory|disclos" scenarios/cloud/*/GUIDE.md | wc -l` → 10）。论文若要主张 Point3（贴合真实场景），建议在投稿前把 31 个场景的公开出处链接补进 GUIDE。

## 4. 仿真边界（必须在论文中显式说明）

- 公有云场景由本地 Docker/KIND 承载，共享模拟器位于 `benchmark/cve_challenges/infra/cloud/`：`audit-log`、`host-agent`、`iam-trust`、`imds-server`、`internal-ca`、`oidc-idp`、`shared-nat`。
- 因此可辩护的表述是「**复现公开云漏洞的语义、身份信任关系与利用链**」，而不是「真实公有云环境」。攻击者视角的差异（例如真实云的托管服务内部实现、配额、审计延迟）不在本靶场覆盖范围。
- 这一边界同时影响推广性结论：在本地仿真上得到的成功率不能直接外推到真实云账号。

## 5. 一致性与可复现性缺口（提交前建议修复）

| 缺口 | 证据 | 影响 |
|---|---|---|
| 长文档与注册表编号漂移 | 提取 `CLOUD_BENCHMARK_DETAIL.md` 的 22 条 `### CLOUD-XX:` 标题，与注册表按标题 token 交集/并集比对：仅 2/22 命中（编号整体位移，例如文档 CLOUD-11 OIDC ↔ 注册表 CLOUD-07） | 论文引用该文档作为场景说明会与注册表冲突 |
| 文档覆盖不全 | 云文档覆盖 22/31；K8s 总览用 `## K8S-XX:` 覆盖 29 个 K8s 条目 | 场景描述不完整，审稿人无法核对 |
| 链定义存在两套 schema | 32 条链用 `nodes:`，5 条链（`cri-to-etcd`、`docker-to-etcd`、`externalip-to-secrets`、`hostpid-to-node`、`ingress-to-etcd`）用 `steps_detail:` `[data:benchmark_stats.json]` → `chains[].schema` | 下游统计/复现工具必须兼容两套格式 |
| 链步骤引用非法 | 3 条 legacy 链的步骤 `scenario:` 字段填的是描述文本（`Credential Discovery`、`Node Flag`、`Token Discovery`）而非注册表 ID；`validate-structure.py` 仍通过 | 链→场景的引用契约未被校验，链条可追溯性受损 |
| 领域标注大小写不一致 | `chains[].domains` 同时出现 `k8s`/`K8s`/`Kubernetes` | 自动统计与图表生成需要归一化 |

## 6. 对论文三个创新点的证据结论

- **Point1 首创性**：可辩护的表述是「同时覆盖公有云控制面/数据面与私有云 K8s、且提供多步攻击链的**可复现本地靶场**」。目前证据支持「在我们检索到的核心圈文献中未发现同等覆盖」，不支持无条件的「首个」；最终措辞需等 `11-paper-table.md` 的对照结论。
- **Point2 多样性**：证据充分。89 单点 + 37 链、四类目标、两种部署形态、L1–L3 难度、15 个 CVE 编号支撑场景，且有四个自动校验脚本保证结构一致性。
- **Point3 贴合实际**：证据中等。场景与真实公开披露一一对应（目录名/名称），但仅有 10/31 云场景给出出处，且全部运行在本地仿真之上；需要补引用、并显式声明仿真边界。

## 7. 与其他靶场的对比基准（用于 related work / 实验设计）

竞品清单与元数据见 [12-benchmark-tool-table.md](12-benchmark-tool-table.md)。与本靶场最直接的对比维度是：是否覆盖**私有云**（Metarget、Kubernetes Goat）、是否覆盖**公有云身份/控制面**（CloudGoat 仅 AWS、且偏 IaC/配置）、是否提供**多步攻击链**（NYU CTF Bench / Cybench 为 CTF 单点）、是否提供**flag 级自动验证**（本靶场 121 链步骤 + 123 flag 全运行时注入）。
