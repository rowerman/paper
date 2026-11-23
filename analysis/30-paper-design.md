# 论文五节写作方案（IEEE 双栏英文）

- 形态：英文会议论文，IEEEtran 双栏，目标篇幅 8–10 页（含图 4–5 张、表 3–4 张）
- 本节交付：结构、每节论点、支撑证据、图表清单、引用映射、写作注意事项（不写完整英文正文）
- 依赖证据：[00-claim-audit.md](00-claim-audit.md)、[20-benchmark-analysis.md](20-benchmark-analysis.md)、[21-darwin-architecture.md](21-darwin-architecture.md)、[22-dkg-analysis.md](22-dkg-analysis.md)、[23-cteg-analysis.md](23-cteg-analysis.md)、[11-paper-table.md](11-paper-table.md)
- 逐篇文献拆解与可复用句式：[13-paper-intro-rw-analysis.md](13-paper-intro-rw-analysis.md)（37 篇 intro/RW 卡片 + §A 写作骨架 + §A.7 对本方案的修订建议）

## 1. Introduction（1.25 页）

**段落结构（6 段）**

1. 场景动机：云环境（公有云控制面/数据面 + 私有云 K8s）的攻击面与传统 Web 单机的差异——身份与信任关系是第一等公民，攻击链跨账号/跨租户/跨控制面与数据面。
2. 现状问题：LLM 自动化渗透已具备端到端能力（PentestGPT 2023/2024、AutoAttacker 2024、VulnBot 2025、AutoPT 2024/2025、RapidPen 2025），但（a）靶场集中在 Web/CTF/单点；（b）评测缺乏真实性与可复现性（引用 `Benchmarking Practices in LLM-driven Offensive Security` 2025、`Hackers or Hallucinators?` 2026、`A Critical Review ... Benchmark Realism` 2026）。
3. 空白陈述：检索范围内没有同时覆盖公有云控制面/数据面与私有云、并提供多步攻击链的可复现靶场（用 10 号文档的检索口径限定语）。
4. 本文贡献 1：云靶场（89 单点 + 37 链、121 步、123 flag、4 个自动校验；论文数据来自 20 号文档）。
5. 本文贡献 2：Darwin 框架（Task/Capability/Executor 控制面 + Runtime plan→schedule→execute→evaluate→replan；DKG 世界图；CTEG 跨任务经验；DPM 防御感知；DAVE 四级验证；RAG 双通道检索）。
6. 贡献 3 + 论文结构指引。

**必须在引言回避的写法**：不要写"我们的框架在云场景显著优于其他框架"（尚无基线数据，见 40 号文档）。

**引用映射**：动机段引 11 号文档表 1（#1–#20）；问题段引表 2（#21–#30）与表 5 的方法论论文；云差异段引表 3/4（#31、#39、#40、#41）。

## 2. Related Work（1.25 页）

**四个小节**

1. **LLM-driven automated penetration testing**：按 循环结构 分类——单 agent ReAct（PentestGPT、HackSynth）、多 agent 协作（VulnBot、D-CIPHER、BreachSeek、xOffense）、规划增强（attack trees 2025、classical planning 2025、Pentest-R1 2025）。落点：多数工作面向单主机/Web，未处理云身份图。
2. **Benchmarks and testbeds**：CTF 类（Cybench、NYU CTF Bench）、Web CVE 类（CVE-Bench、AutoPenBench）、阶段化评测（PentestEval）、私有云竞品（Metarget、Kubernetes Goat）、公有云竞品（CloudGoat：需真实 AWS 账号、偏配置）。落点：用 12 号文档的对比矩阵指出"云 + 攻击链 + 运行时 flag 契约"的组合缺口。
3. **Memory, world models, and experience reuse**：知识图谱/记忆（Cochise 2026、MapT 2026、CRAKEN 2025、PTFusion 2025）、拓扑上下文（`Does Runtime Topology Context Improve LLM-Generated Kubernetes Security Patches?` 2026）、记忆污染（AgentPoison 2024）。落点：本文 DKG/CTEG 与它们的差异——云原生实体与信任边、经验硬门控与衰减。
4. **Evaluation methodology for offensive agents**：可复现性、方差（400-run study 2026）、失败归因、成本指标。

**写作注意**：Related Work 每条都要落到"与本文的差异"，不要写成文献流水账；Cochise 必须正面提及并对齐差异（`[file:Darwin/darwin/dkg.py:3-6]` 显示其设计被本文借鉴）。

## 3. System Design（2.5 页）

**结构**：先全景图，再四个子系统，最后讨论设计取舍。

1. **Overview**：图 1 架构图（CLI → Orchestrator 门面 → 5 个 Coordinator → Runtime 循环 → Tool Gateway/DKG/CTEG/DPM/DAVE/RAG）。文字给出唯一执行路径约束（`core/runtime.py:138`）与工具契约（`tools_manifest.json`，137 个工具）。
2. **Task/Capability/Executor 控制面**：Task 状态机、`_sanitize_plan_tools()` 清洗（黑名单、端口门控、`file://` 阻断）、schema 化 LLM 输出与 `schema_violation` 回退（47 份日志共 66 次 schema 违规，可作为鲁棒性数据点）。
3. **DKG（世界模型）**：节点类型表（含云原生实体）、provenance 三元组、端点归并、语义边约束、per-prompt 注入模板（六区块）、截断保护。图 2：DKG 注入路径。必须同时给出 22 号文档的"实证薄弱"作为 Threats to Validity 的一部分（不要在 System Design 里承诺效果）。
4. **CTEG（跨任务经验）**：三类模式、场景指纹与硬门控公式（`_W_VULN=1.0/_W_DEF=1.0/_W_TECH=0.3/_W_DOMAIN=0.2`、门限 0.5、top_k=3）、30 天半衰期、写入闸门（PRESERVE 或成功关键工具）。图 3：CTEG 写入/检索链路。用公式呈现 overlap 与 `decay × success_rate` 排序。
5. **Defense-aware execution and verification**：DPM 三级级联、DAVE 四级验证、flag 蜜罐拒绝。
6. **Design tradeoffs**：单 agent vs 多 agent（上下文成本、可控性）；硬门控 vs 宽松检索（漏召回 vs 污染）；本地仿真 vs 真实云（成本 vs 真实性）。

## 4. Experiments and Evaluation（2.5 页）

**必答的四个问题（RQ）**

- RQ1 能力：在自建云靶场上，Darwin 的端到端成功率、成本、失败分布如何？
- RQ2 差异化：在云/K8s 单点场景上，Darwin 相对 10 个外部框架（3 高星工程 + 7 论文框架，清单见 [15-external-framework-selection.md](15-external-framework-selection.md)）的优势是否成立？
- RQ3 泛化性：在外部 benchmark（Cybench）上，Darwin 是否不出现明显退化？
- RQ4 归因：DKG / CTEG / RAG / DPM 各组件的消融影响如何？

**图表清单**

| 编号 | 形式 | 内容 | 数据来源 |
|---|---|---|---|
| Table 1 | 表 | 靶场覆盖对比（本靶场 vs 8 个竞品：类别、云覆盖、链、flag 契约、License） | 12 号文档 |
| Table 2 | 表 | 主结果：11 个框架（Darwin + 10 外部）× 62 个 cloud/k8s 单点场景的首次命中率/复测命中率/成本/耗时，按 cloud 与 k8s 子集分层 | 40 号实验、15 号选型 |
| Table 3 | 表 | 失败归因分类（侦察失败/工具缺失/参数错误/验证失败/超时） | 运行日志 + `task_*.json` |
| Fig. 4 | 曲线/柱状 | 成本-成功率帕累托（token/时间 vs 成功） | 运行结果 |
| Fig. 5 | 箱线图 | 各框架跨场景命中率分布（本轮为每场景 1 次 + 失败复测 1 次，不报告跨轮方差） | 全量运行结果 |

**注意**：现有 22 份可解析运行给出的是均值 354s / 78.5k tokens / 9 次成功；这些是内部试点数据，不能替代 40 号文档规定的正式协议（重复次数、环境清理、失败重跑规则）。

## 5. Conclusion（0.5 页）

3 段：贡献复述（靶场 + 框架，避免新声明）、经验教训（云场景下世界模型与经验复用的实测难点：拓扑发现与 IAM 语义接入是主要瓶颈）、未来工作（真实云对照、DKG 消融、跨任务经验的污染控制、扩展到更多云厂商语义）。

## 6. 写作注意事项清单

1. 全文禁止出现无来源的"首个/最优/显著"；"显著"必须带统计检验。
2. 云靶场一律写成"本地可复现的云语义仿真环境"，并给出与真实披露的映射表。
3. 所有数量型事实（工具数、场景数、链数、测试数）标注取证日期，因为 Darwin 侧文档已出现漂移（132→137 工具、38→75 测试文件）。
4. DKG/CTEG 的"效果"一律放在 Evaluation，System Design 只描述机制。
5. 引用格式统一 IEEE；每篇引用必须能对上 11 号文档中的链接，避免二手转述。
6. 失败运行与崩溃（如 cloud-15 的 `AttributeError`）在 Threats to Validity 中如实说明处理方式。

## 7. 据 13 号文档的修订项（2026-09-20）

1. Related Work 第 2 小节改用「五类基准（CTF / 单主机端到端 / 多主机网络 / CVE 利用 / 阶段化）× 云覆盖」双轴，落点句改为"云侧文献以检测/修复/运维为主，缺攻防靶场"（依据 #28、#40、#41、#42）。
2. Related Work 第 3 小节补入四个必须正面区分的竞品：KuTIE（运行时拓扑上下文，11.1%→78.0%）、xOffense（grey-box 观察注入）、PentestGPTV2（外部结构化状态记忆，Type A/B 失败二分）、AutoSecAgent（RME + CLE 定义）。
3. Introduction 增加"人工参与使评测不可标准化"（#17）与"环境真实性 R1–R4 × 证据等级 A–D"（#29）两处引用，并在贡献 1 段声明本文靶场的外部效度等级。
4. 贡献 3 由"结果"改写为"协议 + 证据分级"：具体协议与消融范式见 13 号文档 §A.1 第 7 段，DKG 消融采用 TD/TI 对照设计（#41），CTEG 评测采用任务隔离条件（#23）。
5. Table 3 失败归因加入 Type A / Type B（#30）与 flag 幻觉（#28）两个类目。
6. 定稿前重新取证所有数量型事实（工具数 132→137、测试文件 38→75 的漂移已发生）。
