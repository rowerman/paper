# PCloudBench English Terminology Review

Source snapshot: `source-snapshot-2026-11-23.md`  
Source SHA-256: `d7eba9f1a6daf8cba93f528d9450bc4a32dd6ed7abe0b5a91e44f02b4f5c3309`  
Glossary version: `pcloudbench-2026-11-23`  
Glossary terms fingerprint: `9367ef2863dffa475ef316d6a8eb5ba97a209a04a748d83c610419d699cc0b40`  
Glossary file SHA-256: `dfd75539c25a497e77f0ea29df3ef9f54c01511b7bea158bd216884a8a491452`  
Status: approved by the author on 2026-11-23

The author approved the complete revised table after requesting the terminology substitutions below. D5 uses `persistence via managed automation` at its first appearance and `managed-automation persistence` thereafter. D4 retains the source's user-scoping meaning.

| ID | Source form | Canonical English | Allowed forms | Decision |
|---|---|---|---|---|
| `project.pcloudbench` | PCloudBench | PCloudBench | — | Approved |
| `cloud.private` | 私有云 | private cloud | private clouds; private-cloud | Approved |
| `benchmark.generic` | Benchmark / benchmark | benchmark | benchmarks | Approved |
| `pentest.automated` | 自动化渗透测试 | automated penetration testing | automated penetration-testing | Approved |
| `pentest.framework` | 自动化渗透测试框架 | automated penetration-testing framework | automated penetration-testing frameworks | Approved |
| `framework.evaluated` | 受测框架 / 待测框架 | evaluated framework | evaluated frameworks | Approved |
| `scenario.individual` | 单点场景 / 测试场景 / 私有云场景 | individual scenario | individual scenarios | Approved |
| `scenario.private-id` | prv-01 / prv-40 | prv-XX | — | Approved |
| `taxonomy.primary-category` | 一级分类 | primary category | primary categories | Approved |
| `taxonomy.secondary-mechanism-label` | 二级分类 / 二级机制 / 二级机制标签 | secondary mechanism label | secondary mechanism labels | Approved |
| `metric.complete-task-success` | 完整任务命中率 / 完整任务命中结果 / 完整任务命中 / 命中率 / 命中结果 | complete-task success rate | complete-task success; complete-task success outcome; complete-task success outcomes | Approved |
| `metric.success-ratio` | 成功比例 | success ratio | success ratios | Approved |
| `metric.success-rate` | 成功率 | success rate | success rates | Approved |
| `metric.framework-scenario-pair` | 框架—场景组合 / 框架—场景格 | framework-scenario pair | framework-scenario pairs | Approved |
| `security.target-side-dynamic-flag` | 目标侧动态flag / 目标侧动态 flag / 动态 flag / flag | target-side dynamic flag | target-side dynamic flags; dynamic flag; flag | Approved |
| `evidence.provenance` | 证据归属 / 证据来源归属 / 证据来源核验 | evidence provenance | evidence-provenance | Approved |
| `action.lifecycle` | 已提交、已接纳、已协调、已观察 | submitted, admitted, coordinated, and observed | — | Approved |
| `action.coordinated` | 已协调 | coordinated | coordination | Approved |
| `runtime.local-simulation` | 本地模拟 / 本地复现 | local reproducible simulation | locally reproducible simulation; local reproduction | Approved |
| `tool.kind` | Kind / KIND | Kind | — | Approved |
| `technology.docker-compose` | Docker Compose | Docker Compose | — | Approved |
| `technology.serviceaccount` | ServiceAccount | ServiceAccount | ServiceAccounts | Approved |
| `technology.llm` | 大语言模型 / LLM | large language model | large language models; LLM; LLMs | Approved |
| `evaluation.testbed` | 靶场 | testbed | testbeds | Approved |
| `category.control-plane-request-processing` | 控制面请求处理 | control-plane request processing | — | Approved |
| `category.workload-node-runtime` | 工作负载—节点运行时 | workload and node runtime | — | Approved |
| `category.workload-network-reachability-scheduling` | 工作负载网络可达与调度 | workload network reachability and scheduling | — | Approved |
| `category.managed-services-platform` | 托管服务与平台 | managed services and platform | — | Approved |
| `category.cloud-native-supply-chain-trust` | 云原生供应链信任 | cloud-native supply-chain trust | — | Approved |
| `mechanism.a1-kubernetes-rbac-privilege-escalation` | A1 Kubernetes RBAC 越权 | Kubernetes RBAC privilege escalation | — | Approved |
| `mechanism.a2-admission-chain-configuration-hijacking` | A2 准入链配置劫持 | admission-chain configuration hijacking | — | Approved |
| `mechanism.a3-private-cloud-identity-trust-policy-abuse` | A3 私有云身份信任策略滥用 / A3 云身份信任策略滥用 | private-cloud identity trust-policy abuse | — | Approved |
| `mechanism.a4-federated-identity-assertion-forgery` | A4 联邦身份断言伪造 | federated identity assertion forgery | — | Approved |
| `mechanism.a5-inconsistent-control-plane-policy-enforcement-paths` | A5 控制面策略执行路径不一致 | inconsistent control-plane policy-enforcement paths | — | Approved |
| `mechanism.a6-unauthenticated-control-plane-service-exposure` | A6 控制面服务认证缺失 | unauthenticated control-plane service exposure | — | Approved |
| `mechanism.a7-control-plane-input-injection` | A7 控制面输入注入 | control-plane input injection | — | Approved |
| `mechanism.b1-container-runtime-implementation-vulnerability` | B1 容器运行时实现漏洞 | container runtime implementation vulnerability | — | Approved |
| `mechanism.b2-host-path-symlink-boundary-escape` | B2 宿主路径与符号链接越界 | host-path and symlink boundary escape | — | Approved |
| `mechanism.b3-unsafe-workload-isolation-configuration` | B3 危险工作负载隔离配置 | unsafe workload isolation configuration | — | Approved |
| `mechanism.b4-runtime-control-interface-exposure` | B4 运行时控制接口暴露 | runtime control interface exposure | — | Approved |
| `mechanism.b5-trusted-node-interface-credential-abuse` | B5 节点可信接口或凭据滥用 | trusted node-interface or credential abuse | — | Approved |
| `mechanism.b6-node-side-trusted-content-replacement` | B6 节点侧可信内容替换 | node-side trusted-content replacement | — | Approved |
| `mechanism.b7-untrusted-workload-code-execution` | B7 不可信工作负载代码执行 | untrusted workload code execution | — | Approved |
| `mechanism.c1-network-path-address-manipulation` | C1 网络路径与地址操纵 | network path and address manipulation | — | Approved |
| `mechanism.c2-network-policy-selector-spoofing` | C2 网络策略选择器欺骗 | network-policy selector spoofing | — | Approved |
| `mechanism.c3-scheduling-constraint-bypass` | C3 调度约束绕过 | scheduling-constraint bypass | — | Approved |
| `mechanism.d1-managed-database-filesystem-boundary-escape` | D1 托管数据库文件系统越界 | managed-database filesystem boundary escape | — | Approved |
| `mechanism.d2-managed-database-host-command-execution` | D2 托管数据库宿主执行 | managed-database host command execution | — | Approved |
| `mechanism.d3-shared-runtime-isolation-flaw` | D3 共享运行时隔离缺陷 | shared-runtime isolation flaw | — | Approved |
| `mechanism.d4-platform-control-plane-user-scoping-failure` | D4 平台控制面用户作用域缺失 | platform control-plane user-scoping failure | — | Approved |
| `mechanism.d5-managed-automation-persistence` | D5 托管自动化持久化 | managed-automation persistence | persistence via managed automation (first use) | Approved |
| `mechanism.e1-registry-write-access-mutable-image-references` | E1 镜像仓库写入与可变引用 | registry write access and mutable image references | — | Approved |
| `mechanism.e2-shared-build-chain-abuse` | E2 共享构建链滥用 | shared build-chain abuse | — | Approved |

## Author-Requested Revisions Applied

- `已协调` uses `coordinated`, not `reconciled`.
- `一级分类` uses `primary category`.
- `二级机制标签` uses `secondary mechanism label`.
- `D2 托管数据库宿主执行` uses `managed-database host command execution`.
- `B5 节点可信接口或凭据滥用` uses `trusted node-interface or credential abuse`.
- `A6 控制面服务认证缺失` uses `unauthenticated control-plane service exposure`.
- `B4 运行时控制接口暴露` uses `runtime control interface exposure`.
- Table 6 uses `Success ratio` and `Success rate`.

## Approval Record

The author explicitly approved the revised table on 2026-11-23 after requesting the substitutions above. The source snapshot and glossary fingerprints match the recorded approval. The deterministic glossary gate returns `ready`.
