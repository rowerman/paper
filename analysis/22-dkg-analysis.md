# DKG 分析：实现达成度与云场景实证

- 分析日期：2026-09-19
- 核心问题：DKG 是否如设计意图那样，把环境/节点信息组织成「图」，并真正让 LLM 获得云环境的全局视角
- 证据来源：`Darwin/darwin/dkg.py`、`Darwin/darwin/core/belief.py`、`Darwin/darwin/orchestration/*.py`、`Darwin/experiment/result/*.md`

## 1. 实现事实（设计目标侧）

| 能力 | 实现证据 | 判定 |
|---|---|---|
| 图结构 | `networkx.MultiDiGraph`，线程安全，带 `revision()` 版本号 `[file:Darwin/darwin/dkg.py:243-276]` | ✅ 已实现 |
| 类型化节点 | `NODE_TYPES` 含 Host/Service/Endpoint/Vulnerability/ExploitPrimitive/Credential/Session/Flag/Plan/Analysis + 云原生类型（CloudAccount/IAMRole/IAMPolicy/K8sCluster/K8sPod/K8sSA/TrustRelationship/VPC/Subnet/S3/RDS/Ingress/RoleBinding…）`[file:Darwin/darwin/dkg.py:23-60]` | ✅ 已实现，云类型齐全 |
| 属性规范化 | 每种节点有 canonical 字段表，别名自动改写并记录未知键 `[file:Darwin/darwin/dkg.py:62-86]`、`[file:Darwin/darwin/dkg.py:408-450]` | ✅ 已实现 |
| Provenance | `add_node(..., source=, evidence=, timestamp=)` 写入嵌套 `provenance` 字典；`get_provenance()` 读取 `[file:Darwin/darwin/dkg.py:328-390]`、`[file:Darwin/darwin/dkg.py:450-464]` | ✅ 已实现 |
| 事实版本与去重 | `_version` 自增；Endpoint 同 (method,url) 自动归并 `[file:Darwin/darwin/dkg.py:391-407]` | ✅ 已实现 |
| 语义约束 | `edge_semantic_violation()` / `semantic_violations()` 校验边两端类型组合 `[file:Darwin/darwin/dkg.py:708-742]` | ✅ 已实现 |
| 脱敏 | `_redact_sensitive()` 过滤密钥类字段 `[file:Darwin/darwin/dkg.py:473-481]` | ✅ 已实现 |
| 作用域隔离 | `set_scope()/validate_scope()` 记录 engagement/目标范围 `[file:Darwin/darwin/dkg.py:277-296]` | ✅ 已实现 |
| 持久化 | `to_dict/from_dict/save/load`，`_persist()` 增量落盘 `[file:Darwin/darwin/dkg.py:1072-1160]` | ✅ 已实现 |
| 攻击路径载体 | `upsert_attack_path()` + `attack_path_states()` + `attack_path_summary()` `[file:Darwin/darwin/dkg.py:297-327]`、`[file:Darwin/darwin/dkg.py:902-1002]` | ✅ 已实现 |

## 2. 谁在写图（写入者地图）

`add_node/upsert_edge/add_edge` 调用点统计（排除 `.bak-*`）：

| 模块 | 调用点 | 语义 |
|---|---|---|
| `darwin/cloud_topology.py` | 55 | CTAGE：pods / RBAC / IAM / 云资源 |
| `darwin/orchestration/recon.py` | 39 | 主机、服务、端点、环境分类 |
| `darwin/orchestration/research.py` | 13 | CVE/服务研究结论 |
| `darwin/orchestration/execution.py` | 9 | 利用原语、flag、会话、凭据 |
| `darwin/dkg.py` | 9 | 内部（攻击路径、端点归并等） |
| `darwin/cteg.py` | 5 | 跨任务凭据回写 |
| `darwin/topology_analysis.py` | 4 | 关系变化 |
| `darwin/orchestration/planning.py` | 4 | 计划与凭据抽取 |

结论：DKG 不是"日志仓库"，而是多阶段共享的写读中枢，写入者覆盖侦察/研究/利用/云拓扑四层。

## 3. 谁在读图（是否真的进了 LLM 提示词）

1. **每轮认知快照**：`LifecycleCoordinator._belief_context()` 调用 `render_belief_snapshot(state=..., vulnerabilities=..., plan=..., defense=..., rationale_entries=...)`，统一供「任务执行 / 计划评审 / 计划生成 / 上下文压缩」四个入口使用 `[file:Darwin/darwin/orchestration/lifecycle.py:995-1031]`；渲染分区见 `[file:Darwin/darwin/core/belief.py:97-356]`。
2. **云拓扑上下文**：仅当 `classification.cloud_enabled` 为真时追加 `## Cloud Topology Context`（节点/边覆盖、省略项、provider）`[file:Darwin/darwin/orchestration/lifecycle.py:1013-1031]`，数据来自 `dkg.topology_context(view="cloud")` `[file:Darwin/darwin/dkg.py:810-893]`。
3. **截断保护**：上下文接近阈值时用 `truncation_context()` 把 flags/credentials/sessions/非 HTTP 服务/漏洞以结构化文本重新注入 `[file:Darwin/darwin/core/context.py:126-190]`。
4. **Provenance 摘要**：`provenance_summary()` 把 Endpoint/Credential/Vulnerability/Session 的来源渲染给 replan LLM `[file:Darwin/darwin/orchestration/lifecycle.py:1269]`。

判定：**"LLM 结合结构化世界状态推理"在设计上已闭环**，DKG 不只是内部数据结构，确实进入每一轮提示词。

## 4. 运行实证（22–33 份实验日志）

| 指标 | 数值 | 证据 |
|---|---|---|
| 打印结果摘要的运行 | 22 份，每份 `Hosts discovered = 1`（全部是 localhost） | `[result:experiment/result/*.md]` 汇总统计 |
| 服务数 / 端点数 | 38 个服务、101 个端点（均值 4.59 端点/次） | 同上 |
| 漏洞假设 | 76 条（均值 8.44），其中 55 条被测试 | 同上 |
| CTAGE 拓扑（33 次运行） | 30 次为 `0 pods, 0 RBAC bindings, 0 IAM roles`；3 次非零（12 pods/76 RBAC、10 pods/62 RBAC ×2），且 **IAM 角色始终 0** | `[cmd:grep -h "CTAGE: cloud topology mapped" experiment/result/*.md]` |
| 非零拓扑的运行 | 仅 `cloud-02`、`k8s-01`、`k8s-02`（均为 KIND 集群场景） | `[result:experiment/result/cloud-02.md]` 等 |
| 攻击路径推理 | 19 次有输出的运行中，privilege escalation / lateral movement / cross-account / container escape / cloud data-plane **全部为 0 条** | `[cmd:grep -h "CTAGE Reasoner: found" experiment/result/*.md | sort | uniq -c]` |

## 5. 与预期的差距（核心结论）

| 设计预期 | 实证结论 | 证据强度 |
|---|---|---|
| 环境信息形成图，供 LLM 全局理解 | 设计闭环成立，且每轮注入提示词 | 强（代码路径完整） |
| 云场景比 web/db 更复杂，因此需要 DKG | 试点运行全部是单主机 localhost（1 host、≤5 端点），**多节点云拓扑优势未被实际触发** | 强（22/22 运行摘要） |
| CTAGE 提供云侧全局视角 | 30/33 次运行拓扑为空；即便在 KIND 场景拿到 10–12 pods、62–76 RBAC，IAM 角色仍为 0，攻击路径推理仍为 0 条 | 强 |
| 世系/证据可追溯 | 代码支持 provenance，但运行日志中未输出 provenance 细节，无法从日志核验 | 中（只能核验代码） |

需要特别指出的实现细节：`recon.py:1016` 的日志把「未启用云发现」与「发现结果为空」打印成同一条 `0 pods, 0 RBAC bindings, 0 IAM roles`，因此在实证层面无法区分二者。这是**日志可诊断性缺陷**，不是功能缺陷，但会直接削弱论文中「DKG 在云场景生效」的证据链。

## 6. 论文口径建议（与 00 号审计一致）

- 可以写：「Darwin 维护一个带 provenance 的类型化世界图，覆盖主机/服务/端点/漏洞/凭据/会话以及云原生实体（IAM、K8s Pod/SA、信任关系、VPC 等），并以固定模板在每轮 LLM 调用中注入结构化状态。」
- 不要写：「DKG 已证明能显著提升云环境全局掌控能力」——现有试点日志不支持（拓扑空、IAM 0、路径 0）。
- 若要支撑后者，需要的最小实验补充（写入 40 号实验设计）：在至少 3 个 KIND 云场景 + 3 个 Docker 云场景上，报告「拓扑节点/边数、IAM 角色数、攻击路径数、DKG 注入轮次」四类指标，并给出 DKG 开关的消融对比。

## 7. 改进建议（本轮不实施）

1. 拆分日志语义：分别打印 `cloud_enabled`、`topology_attempted`、`topology_nodes`，避免 0 值歧义。
2. 让 CTAGE 读取靶场已有的 `infra/cloud/{iam-trust,oidc-idp,shared-nat,audit-log}` 模拟器，把 IAM 信任关系写入 DKG，否则云原生节点类型长期为空。
3. 目前 55 条「已测试」漏洞假设没有回写验证结论（confirmed/refuted）到图：建议补 `verification_status` 字段，供 `belief.py` 的 `_render_beliefs` 区分假设与事实。
4. 攻击路径推理在 19 次运行中恒为 0，需要单独排查 `cloud_attack_path.py` 的 BFS 前置条件是否与 `topology_analysis` 产出的关系类型匹配。
