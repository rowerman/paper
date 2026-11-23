# 逐篇 Introduction / Related Work 拆解（X-1）

- 分析日期：2026-09-20
- 输入：`paper_write/reference-papers/paper-index.csv` 与描述性文件名的 PDF，文本抽取见 [scripts/extract_paper_sections.py](../scripts/extract_paper_sections.py)，抽取结果落在 [analysis/data/paper-sections/](data/paper-sections/)（`-sections.txt` 为原文片段，`index.md` 为章节检出索引）
- 覆盖：本文件的历史卡片覆盖 37/42；截至 2026-10-21，Cybench 已补入，仍缺 14、32、35、37，见 §C
- 每篇卡片字段：**定位**（与本文的关系）/ **Intro 段序**（逐段功能）/ **RW 组织**（小节分类与落点）/ **可借鉴写法**（可迁移到本文的具体句式或结构）
- 引用标注：`(p.N)` 为抽取文本中的 PDF 页码，便于回溯

> 说明：本文件 §A 是可直接用于写作的综合结论，§B 是逐篇证据卡片，§C 是缺口与本轮未覆盖项。
>
> 注（2026-09-23）：文中提到的"2×2 对比实验"为初版设计；最终锁定的实验协议为「自建靶场 62 个 cloud+k8s 单点场景 × 11 个框架（Darwin + 10 个外部框架）」，见 [15-external-framework-selection.md](15-external-framework-selection.md) 与 [40-experiment-design.md](40-experiment-design.md)。

## A. 综合结论（写作可直接采用）

### A.1 Introduction 推荐骨架（8 段 + Scope 段）

下列段序综合了 37 篇中 intro 结构的共性（"场景动机 → 现状进展 → 空白 → 本文构件 → 结果 → 边界"），并按本文"云靶场 + Darwin"两条主线改写。每段后标注**可引用的支撑文献编号**（见 §B）与**本文可用证据**。

| 段 | 功能 | 写作要点 | 支撑引用 | 本文证据 |
|---|---|---|---|---|
| 1 | 云场景动机 | 云与服务计算把授权关系跨提供方串联，产生**只在系统层面显现的提权路径**（#38 原文论点）；身份与信任关系（OIDC/AssumeRole/IMDS、RBAC/ServiceAccount）是第一等公民；攻击面同时存在于 control plane 与 data plane，并横跨账号/租户/集群 | #38、#41、#39 | 靶场四大类与 cloud control/data plane 划分（20 号文档） |
| 2 | 渗透测试成本与评测必要性 | 人力缺口与成本数字，并指出**人工介入使评测不可标准化、跨研究不可比**（#17 关键论点）；引入"评测真实性分级"意识（#29） | #28、#19、#3、#30、#17、#29 | 89 单点 + 37 链 + 121 步 + 123 flag 契约 + 4 个自动校验脚本 |
| 3 | LLM 自动化现状与进展 | 从 PentestGPT 到多 agent / 图结构 / 训练优化 / 抽象解耦的演进线；给可核验数字（如 Incalmo 37/40，PentestGPTV2 XBOW 89% 均值） | #1、#4、#7、#8、#16、#30 | 21 号文档的检索口径与时间窗 |
| 4 | 三重空白（编号列举） | (a) **靶场侧**：现有基准以 CTF / Web / 单主机为主，云侧只有框架没有可执行的攻防靶场；(b) **评测侧**：协议不一致、缺运行时契约与自动校验，人工参与不可标准化；(c) **框架侧**：缺云环境的全局状态视图与跨任务经验机制，云场景的"复杂性壁垒"未被解决 | #21、#23、#24、#25、#27、#28、#40、#41、#30、#34 | 12 号文档竞品矩阵；22/23 号文档的实测结论 |
| 5 | 贡献 1：云靶场 | 规模与覆盖数字 + 一句边界声明（本地可复现的云语义仿真，复现公开披露漏洞的语义与利用链，不模拟厂商内部实现/配额/审计延迟） | #29（真实性分级）、#24（参考解法保证正确性）、#27（Top10 条目模糊，故用具体语义+校验） | 89 / 37 / 121 / 123 / 4 校验脚本，10 个 GUIDE 有公开出处（须补出处，见 00 号文档 §4） |
| 6 | 贡献 2：Darwin 框架 | 只描述机制：Task/Capability/Executor 控制面 + runtime 循环 + DKG / CTEG / DPM / DAVE / RAG；**不写效果** | #31（前作与定位）、#26（工具接口贡献写法）、#10（模块逐条对应 gap） | 21 号文档架构证据；22/23 号文档机制描述 |
| 7 | 贡献 3：评测与发现 | 写"我们设计并报告"：2×2 对比协议 + 组件消融（DKG 用 TD/TI 式对照、CTEG 用 on/off 与隔离条件），并说明失败归因口径（Type A/B + 验证失败/超时） | #41（因子设计范式）、#20（上下文作为 RQ）、#16（失败归因）、#30（Type A/B）、#39（威胁模型） | 40 号文档协议；33 份运行摘要与 47 份任务日志 |
| 8 | 论文结构 | 2–3 句，不做额外声明 | — | — |
| Scope | 边界与伦理（可并入第 5 段或独立短段） | 本地隔离执行、不接触真实云账号、破坏性动作与配额限制、公开数据与许可 | #2（Scope 段）、#6（沙箱+防火墙）、#39（威胁模型） | 靶场 infra/cloud 模拟器与 kind/docker 部署方式 |

**三条硬性约束**

1. 引言中出现的每个规模数字必须与 20 号文档或 40 号文档一致，并标注取证日期（Darwin 侧文档已出现 132→137 工具、38→75 测试文件的漂移）。
2. 不写"显著优于其他框架"：现状是 Cloud 31/31、K8s 1/32、Web 0/18、DB 0/9、链 0/37，缺基线（见 TASK.md 风险登记）。
3. "首创性"必须带检索范围限定（3 个数据库、24 条检索式、2023-09～2026-09），措辞采用 00 号文档 §2 的可辩护表述。

### A.2 Related Work 推荐结构（4 小节 + 汇总对比表）

| 小节 | 分类轴（怎么分） | 应覆盖的文献 | **落点句（与本文差异）** |
|---|---|---|---|
| RW-1 LLM 驱动的自动化渗透测试 | 按**抽象层级与协作结构**：单 agent 循环 → 多 agent 角色分工 → 图/计划结构化 → 领域微调与 RL → 规划/执行解耦 | #1、#2、#3、#4、#5、#6、#7、#9、#10、#11、#12、#13、#15、#16、#17、#18、#19、#8、#26 | 这些系统面向单主机、CTF 或通用企业网，**没有把云身份/信任关系与跨控制面-数据面依赖当作一等建模对象**；其"环境表示"要么是提示级摘要（#15 grey-box），要么是任务/攻击树（#4、#18） |
| RW-2 靶场与评测基准 | 按**评测形态**五分类（#28）：CTF / 单主机端到端 / 多主机网络 / CVE 利用 / 阶段化；再按**私有云 vs 公有云**补充 | #21、#23、#24、#25、#26、#11、#27、#29、#39、#40、#41、#42、#8（MHBench） | 现有基准的云覆盖是"缺位"而非"不足"：K8s 侧文献以**检测/修复/运维**为目标（#40、#41、#42），多主机基准（#8 MHBench）不含云身份与控制面语义 |
| RW-3 记忆、世界模型与跨任务经验 | 按**状态载体的位置**：上下文内摘要 → 外部结构化状态/记忆 → 运行时拓扑图 → 外部知识库（RAG）→ 跨任务经验库 | #8、#30、#31、#33、#36、#41、#7、#34、#28、#15、#4 | DKG 与它们的差别：记录**本任务运行时观测到的、带 provenance 的类型化云实体-关系图**并增量更新，而不是外部静态知识库（#33）、提示级观察摘要（#15）、静态清单重建的拓扑（#41）或压缩摘要（#36）；CTEG 与 #7 的"成功案例复用"差别在硬门控与写入闸门，与 #34/#28 揭示的污染与负收益问题正面回应 |
| RW-4 攻防 agent 的评测方法学 | 按**证据强度与实验设计要素**：协议一致性、样本量、指标、真实性分级、失败归因 | #27、#29、#17、#16、#20、#28、#39、#23 | 本文的运行时 flag 契约 + 自动校验 + 零人工介入正是对"人工参与不可标准化"（#17）与"协议不一致导致不可比"（#27）的回应；并将明确声明本文靶场的外部效度等级（#29） |

**对比表建议**：RW-2 末尾放一张 Table 1（本靶场 vs 8–10 个竞品：类别 / 云覆盖 / 单点 vs 链 / flag 契约 / 自动校验 / License / 可本地部署），列设计参考 #9 Table I、#21 Table 1、#33 Table 1；表内容取自 12 号文档。

### A.3 可复用的句式模板（按用途）

1. **场景差异句**（源自 #38）："在服务计算范式下，云资源通过标准 API 暴露并跨组织边界动态组合，其授权关系跨提供方串联，产生只在系统层面显现的提权路径。" → 本文改写后作为第 1 段核心论点。
2. **研究问题句**（#1、#2、#11、#17）："To what extent can ...?" / "How far are we from ...?" → 本文可用"云环境下的端到端攻击链在多大程度上可被自主 agent 完成？"
3. **空白陈述句**（#24）："Existing benchmarks focus on X. In contrast, exploiting Y requires Z, which prior work does not capture." → 用于 RW-2 落点。
4. **人工参与妨碍评测句**（#17）："Human intervention hinders rigorous and unbiased evaluation because the extent of human involvement is difficult to standardize, leading to inconsistent assessments across studies." → 用于第 2 段与 RW-4。
5. **首发声明句（带范围限定）**（#8、#18、#19）："To our knowledge, this is the first systematic assessment of X in Y scenarios." → 本文必须补"in our search scope (3 databases, 24 queries, 2023-09–2026-09)"。
6. **贡献-模块映射句**（#10、#3）：先列 (a)–(d) 缺口，再列 i)–v) 模块逐条对应 → 用于第 4/6 段。
7. **边界声明句**（#2 Scope、#39 威胁模型）："We scope this work to ..., and we do not claim ..." → 用于第 5 段与 Threats to Validity。
8. **谦逊结果句**（#7 "While our system is still in the early stages..., we validate..."、#36 "presented as a research prototype... does not claim exhaustive coverage"）→ 与本文"效应待评估"的处理完全一致，建议直接采用其语气。
9. **失败模式命名句**（#41 functional blast radius、#30 Type A/Type B、#36 CLE）：为本文观察命名（如"云拓扑观测覆盖度""经验污染率"），便于后续引用与讨论。
10. **评测真实性分级句**（#29）："Environment realism is graded R1–R4; this work operates at level Rn and therefore claims ..." → 本文对"本地云仿真"的定位声明。

### A.4 引言/相关工作需要用到的关键数字（附出处）

| 数字 | 用途 | 出处 |
|---|---|---|
| 渗透测试平均 80 小时、典型评估 >2 周、单次 $2,500–50,000、7 天 $10,080 案例 | 成本动机 | #3、#10、#19、#28 |
| 全球安全岗位缺口约 280 万 / 470 万 | 人力动机 | #28、#30 |
| 2024 年 NVD 新增 CVE > 29,000、同比 +38% | 攻击面扩张 | #15 |
| Incalmo 37/40 环境成功、12–54 分钟、≤$15 | SOTA 能力参照 | #8 |
| PentestGPTV2 XBOW 89% 均值（91% 峰值，相对基线 +49%） | SOTA 能力参照 | #30 |
| Pentest-R1：AutoPenBench 24.2%、Cybench unguided 15.0% | 外部基准期望值（为本文 2×2 实验设定合理区间） | #16 |
| AutoPenBench：全自主 21% SR（in-vitro 27% / real-world 9%），人机协作 64% | 外部基准参照与"人机对比"设计 | #23 |
| 13 框架比较：83.3% 卡在链式漏洞发现/组合利用，8/13 出现 flag 幻觉 | 失败归因与 DAVE 动机 | #28 |
| 拓扑上下文使拓扑依赖项正确率 11.1% → 78.0%，无关项 ∆=0 | DKG 消融的对外参照与设计范式 | #41 |
| AgentPoison：投毒 <0.1% 即可达 82% 检索成功率、63% 端到端攻击成功率 | CTEG 污染风险量化依据 | #34 |

### A.5 写作纪律清单（必做 / 必禁）

**必做**

1. 每个数量型事实标注出处与取证日期；引用竞品性能数字时附证据等级（#29 的 A–D 分级思路）。
2. Related Work 每条文献都要落到"与本文差异"，不写文献流水账（#12 是反面样本）。
3. 必须在 RW-3 正面提及 **Cochise（#31）**（本文 DKG/CTEG 的设计来源）与 **KuTIE（#41）/xOffense（#15）/PentestGPTV2（#30）**（拓扑/观察摘要/外部状态记忆三个最接近的竞品）。
4. 必须在 RW-2 说明"云侧文献以检测/修复/运维为主，而非攻防靶场"（#40、#41、#42）。
5. 必须在 Threats to Validity 引用 #27（协议与样本量）、#29（真实性与证据分级）、#23（跨任务记忆损害评测效度）、#28（flag 幻觉与知识库负收益）。

**必禁**

1. 无据的 "first / 最优 / 显著"（"显著"必须带统计检验；现状缺基线）。
2. 把云靶场写成"真实公有云"——统一写作"本地可复现的云语义仿真环境（复现公开披露漏洞的攻击语义与身份/信任结构）"。
3. 在 System Design 里承诺 DKG/CTEG 的效果：DKG 现状为 30/33 次云拓扑为空、IAM 恒 0、路径恒 0；CTEG 现状为 0 次 hints 注入、158 模式仅 44 组唯一、0 绕过模式、0 边。
4. 把 CTEG 描述为"不会引入错误信息"：应写成"通过硬门控与写入闸门降低污染风险"，并引用 #34、#28 说明风险客观存在。

### A.6 引用映射表（37 篇 → 使用位置与用途）

| # | 简称 | 使用位置 | 用途 / 角色 | 是否需正面比较 |
|---|---|---|---|---|
| 1 | PentestGPT | Intro §3、RW-1、Exp | SOTA 起点与基线（含 PTT 与 benchmark）；DKG 动机来源（长程丢失全局态势） | 是（实验基线） |
| 2 | Getting pwn'd by AI | Intro §3、RW-1 | 领域最早探索；human-in-the-loop 对照；Scope 段写法来源 | 否 |
| 3 | PentestAgent | RW-1 | 多 agent + RAG + VulHub/HTB benchmark 竞品；gap→模块映射写法 | 是（RW 对比） |
| 4 | VulnBot | RW-1、Exp | 任务图（PTG）代表；AutoPenBench 结果参照 | 是 |
| 5 | AutoAttacker | RW-1、RW-3 | post-breach 自动化；长期记忆机制（其记忆设计被 #23 批评） | 是（记忆对比） |
| 6 | HackSynth | RW-1、RW-2 | CTF agent + 双模块；沙箱安全边界写法 | 否 |
| 7 | RapidPen | RW-3 | 成功案例复用（CTEG 直接对标）；成本/时间指标设计 | 是（经验复用对比） |
| 8 | Incalmo | Intro §3、RW-1、RW-2 | 多主机红队 + MHBench；抽象层级与 planning/execution 解耦；context bloat | 是（多主机基准 + 抽象设计） |
| 9 | D-CIPHER | RW-1 | 多 agent CTF；特性对比表模板 | 否 |
| 10 | AutoPentester | RW-1 | 模块化 + 重复检测；(a)-(d) gap 映射写法 | 否 |
| 11 | AutoPT | RW-2 | Web 端到端基准 + 显式目标字符串（flag 契约雏形） | 是（基准对比） |
| 12 | BreachSeek | 反面样本（不引用或仅作方法列表） | 引言/RW 的反面写法示例 | 否 |
| 13 | PenHeal | RW-1 | 渗透+修复两阶段；按子系统组织 RW 的范例 | 否 |
| 15 | xOffense | RW-3 | grey-box prompting（与 DKG 注入最接近的竞品） | 是（必须区分） |
| 16 | Pentest-R1 | Intro §3、Exp、Threats | 训练路线 SOTA 数字；失败归因可视化 | 是（外部基线候选） |
| 17 | LLM Agents + Classical Planning | Intro §2、RW-4 | 人工参与妨碍评测；DAG 计划 | 是（计划图 vs 环境图） |
| 18 | Structured Attack Trees (STT) | RW-1、RW-3 | 用领域本体约束推理空间 | 是（约束式引导对比） |
| 19 | Can LLMs Hack Enterprise Networks? | Intro §2、RW-2 | 多主机真实测试床；Illustrative Example 写法 | 是（多主机真实性） |
| 20 | LLMs as Hackers (PrivEsc) | RW-4、Exp | 上下文管理/规模作为 RQ；可复现轨迹数据 | 否 |
| 21 | NYU CTF Bench | RW-2 | CTF 基准锚点；对比表列设计 | 是（基准对比） |
| 23 | AutoPenBench | RW-2、RW-3、Threats | 外部基准候选；**跨任务记忆损害评测效度**的引用 | 是（基准 + 记忆批评） |
| 24 | CVE-Bench | RW-2 | 真实漏洞基准；空白陈述句式 | 是（基准对比） |
| 25 | PentestEval | RW-2、Exp | 阶段级评测与失败定位 | 是（评测粒度对比） |
| 26 | EnIGMA | RW-1、System Design | 工具接口/长输出摘要工程贡献写法 | 否 |
| 27 | Benchmarking Practices | RW-4、Threats | 指标/样本量/协议建议；testbed 术语定义 | 否（方法论引用） |
| 28 | Hackers or Hallucinators? | RW-2、RW-3、Threats、Exp 设计 | 五类基准分类；知识库负收益；flag 幻觉；记忆管理为核心 | 是（同期最强竞品实证） |
| 29 | Critical Review (Realism & Evidence) | Intro §2、Threats | R1–R4 真实性分级 + A–D 证据分级 | 是（定位标尺） |
| 30 | What Makes a Good LLM Agent | Intro §4、RW-3、Exp | Type A/B 失败二分；外部结构化状态记忆；模型升级后收益收缩的质疑 | 是（必须区分 DKG） |
| 31 | Cochise | RW-3（首段） | 本文 DKG/CTEG 的设计来源与前作；声明纪律范例 | 是（最重要前作） |
| 33 | CRAKEN | RW-3 | Self-RAG + Graph-RAG；按需检索 vs 全量注入 | 是（检索式状态对比） |
| 34 | AgentPoison | RW-3、Threats | 记忆/知识库污染量化证据 | 否（风险引用） |
| 36 | AutoSecAgent | RW-3、Threats | 记忆中心化编排 + CLE 度量；克制型声明 | 是（记忆机制对比） |
| 38 | Survey: Agent4Pentest | Intro §1、RW-1 首句 | 云/服务计算的授权串联与系统级提权路径 | 是（同期综述定位） |
| 39 | SandboxEscapeBench | Intro §1、RW-2、Threats | 容器/编排逃逸能力；威胁模型写法 | 否 |
| 40 | KubeIntellect | RW-2 | 私有云框架竞品（运维/安全编排，非攻防靶场） | 是（云侧框架对比） |
| 41 | KuTIE (Runtime Topology) | RW-2、RW-3、Exp 设计 | 唯一用受控实验证明"拓扑上下文有效"的工作；DKG 消融范式 | 是（必须区分） |
| 42 | GenKubeSec | RW-2 | K8s 配置面检测/修复；五点局限写法 | 是（云侧配置对比） |

### A.7 对 30 号《五节写作方案》的修订建议

1. **RW 分类轴升级**：现方案 Related Work 第 2 小节按"CTF 类 / Web CVE 类 / 阶段化 / 私有云 / 公有云"列举，建议改为 **#28 的五类基准 + 云覆盖维度** 的双轴，并把"云侧文献以检测/修复为主"（#40、#41、#42）作为落点句。
2. **新增 RW-3 的竞品正面区分**：现方案只提到 Cochise、MapT、CRAKEN、PTFusion、AgentPoison，需补 **KuTIE（#41）运行时拓扑上下文、xOffense（#15）grey-box 观察注入、PentestGPTV2（#30）外部结构化状态记忆、AutoSecAgent（#36）RME/CLE**，否则审稿人会指出"你们宣称的机制已有同类工作"。
3. **引言补一段评测正当性**：现方案第 2 段只写"评测缺真实性与可复现性"，建议加入 #17 的"人工参与无法标准化"论证与 #29 的 R1–R4 分级，并在第 5 段声明本文所在等级。
4. **实验设计可借用的范式**：#41 的 TD/TI 对照因子设计（证明收益来自结构信息而非泛化提示增强）应写入 DKG 消融；#20 的"上下文管理策略与规模"RQ 应写入 RAG/DKG 注入量实验；#30 的 Type A/B 应写入失败归因表（Table 3）。
5. **引言中"结果"段改为"协议"段**：现方案第 6 段（贡献 3）风险在于尚无基线数据，建议改写为"我们设计 2×2 协议与组件消融，并按 #29 的证据分级报告结论"，避免预写结果。
6. **数字与漂移**：引言/表格中的工具数与测试数需在定稿前重新取证（132→137、38→75 的漂移说明）。

## B. 逐篇卡片

（按 11 号文档分组：框架/agent、靶场与评测、记忆与世界模型、综述与云容器）

### 1. 框架与 agent 类

#### #1 PentestGPT (USENIX Security 2024)

- **定位**：本文最直接的对标基线。其"LLM 在长程渗透中丢失全局状态"的观察正是 DKG 的动机来源；其 HTB/VulnHub benchmark（13 靶机 / 182 子任务）与本文靶场同属"渗透评测"脉络。
- **Intro 段序**（p.2–4，共 9 段 + 贡献列表）：① 渗透测试在安全生命周期中的位置与"最佳防御是进攻"的立论 → ② 渗透测试定义 + 人力瓶颈（引 Rapid7 平均 80 小时）→ ③ LLM 能力与领域适配性，"absence of a systematic, quantitative assessment" → ④ 提出研究问题句 *"To what extent can LLMs automate penetration testing?"* → ⑤ 现有 benchmark 不全面、无法评估过程进展 → ⑥ 自建 benchmark（13 目标 / 182 子任务 / OWASP Top10 + 18 CWE）→ ⑦ 实验方法（GPT-3.5/GPT-4/Bard，prompt→execute→feedback 循环，与人工 walkthrough 对比）→ ⑧ 发现（擅长子任务与工具命令，**难以维持全局态势、过度关注近期任务导致遗漏攻击面**）→ ⑨ 由发现反推系统设计（Reasoning/Generation/Parsing 三模块 + Pentesting Task Tree）→ ⑩ 结果数字（子任务完成率 +228.6% / +58.6%，HTB 4/10，成本 131.5 USD，CTF 1500/4200）→ ⑪ 三条 bullet contributions，每条以 "To the best of our knowledge, this is the first..." 收尾。
- **Related Work 组织**：`2.1 Penetration Testing`（五阶段流程 → 为什么全自动仍不可行：需要深度漏洞理解 + 策略搜索 + 工具编排）+ `2.2 Large Language Models`（LLM 在代码分析/漏洞修复的应用 → 为什么适配渗透测试 → **落点：需要专门的、严格的 benchmark**）。
- **可借鉴写法**：① "发现 → 设计"因果链：先给 exploratory study 的负面观察，再说明模块正对应这些观察（本文可写：LLM 在云场景缺乏身份/信任关系全局视图 → DKG）；② 引言直接给规模与结果数字，不把数字全部留到实验节；③ contributions 用 3 条 bullet，每条一句话结论 + 一句证据。注意本文**不能**照搬 "first" 式绝对化表述（见 00 号文档的可辩护表述）。

#### #2 Getting pwn'd by AI (ESEC/FSE 2023)

- **定位**：该方向最早的探索之一，本文 Related Work 的历史起点；其 human-in-the-loop 定位与本文全自动方向形成对照（"augment 人类测试者" vs "自主 agent"）。
- **Intro 段序**（p.1，单栏连续叙述）：① LLM 热度 + 网络安全人才缺口（ISC2：人才增长 11.1% YoY 而缺口增长 26.2% YoY）→ ② 访谈研究结论：测试者需要"人类陪练（sparring partner）"、直觉与 CTF 式知识迁移 → ③ 提出"能否把直觉外包给 AI" → ④ 设计定位：与人协作增强而非取代（理由：降低伦理风险、对低技能者增益最大）→ ⑤ 明确 RQ 句 *"To what extent can we automate security testing with LLMs?"* → ⑥ 方法：以 MITRE ATT&CK 作为指导结构，高层做测试方案设计、低层接 VM 形成闭环 → ⑦ **Scope.** 段显式声明不做的部分（phishing/vishing、报告生成）并给伦理理由。
- **Related Work**：无独立 Related Work 节；`2 BACKGROUND` 承担背景职能（MITRE ATT&CK 的 TTP 层级、LLM 基础与 prompt engineering、AutoGPT/BabyAGI/Jarvis 等自主 agent），`3 LLM-BASED PENETRATION TESTING` 承担相关工作职能（未纳入本次抽取，读 §3 前需补读）。
- **可借鉴写法**：① **Scope 段**：在引言末显式划定边界并给理由——本文可对应"本地可复现的云语义仿真 vs 真实云账号"的表述边界；② 用第三方统计数据量化动机（ Workforce gap、耗时、成本），本文可用公开云漏洞披露数量/云安全事件占比；③ RQ 句把引言从"讲故事"变成"回答问题"。

#### #3 PentestAgent (AsiaCCS 2025)

- **定位**：同类型最接近的竞品（LLM multi-agent + RAG + 自建 VulHub/HTB benchmark），其 RAG 设计与本文 RAG 双通道直接可比；其"挑战编号 → 技术映射"的写法是本文 Related Work 可借用的最佳模板。
- **Intro 段序**（p.1–2）：① 渗透测试定义与流程 → ② 人工成本（Rapid7：平均 80 小时，异常可达数百小时）与团队成本 → ③ 自动化研究谱系：早期 attack graph（假设完全可观测、确定性）→ MDP/POMDP/RL（更贴近真实但"缺实现"）→ ④ LLM 带来实现路径 → ⑤ 现有 LLM 方案的两点编号式不足（1) Limited pentesting knowledge 2) Insufficient Automation）→ ⑥ 提出 PentestAgent（多 agent + RAG + 知识库在线更新 + 验证/调试）→ ⑦ **Table 1 能力对比**（状态/动作空间、在线检索增强、验证调试）→ ⑧ 额外贡献：基于 VulHub + HackTheBox 的 benchmark → ⑨ 三条 bullet contributions + 开源链接。
- **Related Work 组织**（三段式，值得整段借用）：
  - `2.1 Penetration Testing`：标准流程（PTES）→ 外网/内网划分 → 现有工具各司其职（Nmap/Nessus/OpenVAS/Metasploit）但"整合成工作流困难" → AI-driven（RL）"无法实时调整" → LLM-based（AutoAttacker 只做后渗透；PentestGPT 仍依赖人工决策）→ 本文定位；
  - `2.2 Challenges of Applying LLM to Pentesting`：**C1 知识有限 / C2 短期记忆 / C3 工作流集成**，每条都配真实对话反例（如 LLM 重复执行已完成的 nmap）；
  - `2.3 LLM Techniques for Overcoming Challenges`：agent、RAG、CoT、role-play、self-reflection、structured output 逐项映射回 C1–C3。
- **可借鉴写法**：① **"问题清单 + 技术清单"双栏映射**是最适合本文 Related Work 的结构（云场景挑战 C1 身份与信任关系不可见 / C2 跨控制面-数据面链式依赖 / C3 防御与验证缺位 → Darwin 的 DKG / CTEG / DPM+DAVE 逐项对应）；② 用能力对比表替代大段文字综述；③ 用真实失败示例（引 LLM 原始输出）增强说服力——本文可直接引 33 份运行日志中的失败片段；④ 引言中用编号列表陈述 gap，阅读成本低。

#### #4 VulnBot (arXiv 2501.13411, 2025)

- **定位**：多 agent + 图结构（Penetration Task Graph）代表，与本文 DKG"用图组织环境"互补（它组织任务，本文组织环境）；其在 AutoPenBench 上的 30.3% 成绩是本文 2×2 实验可参照的外部基线。
- **Intro 段序**（p.1–3）：① 渗透测试重要性 + 市场数据（1.92B→6.98B USD，2032）→ ② 人力密集、威胁复杂化 → ③ 现有 LLM 方案逐一点评（PentestGPT 依赖人工、自主性有限；AutoAttacker 只做后渗透、面向特定任务）→ ④ 归纳三点共性局限（范围窄、依赖详细漏洞描述、依赖 GPT-4）→ ⑤ 提出 VulnBot（recon/scan/exploit 三角色 + PTG + Summarizer 跨阶段信息桥 + Generator/Executor）→ ⑥ 实验（AutoPenBench 30.3% vs 9.09%/21.21%；AI-Pentest-Benchmark 真实靶机；RAG 增强后可端到端）→ ⑦ 三条 contributions。
- **Related Work**：第 2 节实为 `Background & Motivation`（2.1 背景与耗时/成本、2.2 Motivation + 2.2.1 任务定义 + 2.2.2 **exploratory study**：RQ1–RQ3、220 次实验、Table 1 失败原因分类，其中 42.36% 归因于 session context loss，并给出 Takeaway#1–#4）；真正的 Related Work 放在第 7 节。
- **可借鉴写法**：① 用 **定量失败归因表**在引言/背景里论证设计动机（本文已有 33 份运行摘要与 47 份任务日志，可做"云拓扑为空 / schema 违规 / 工具缺失"归因表）；② "Takeaway#1..#N" 编号式小结；③ 图 1 用三联对比图（LLM 辅助 / 传统自动化 / 本文多 agent）——本文可做"传统单机渗透 vs 云环境下识别身份与信任关系"的对比图。

#### #5 AutoAttacker (arXiv 2403.01038, 2024)

- **定位**：post-breach（hands-on-keyboard）自动化代表，本文 Related Work 的"LLM 攻击自动化"分支；其 planner-summarizer-executor 结构与 Darwin 的 plan→execute 循环可比。
- **Intro/摘要段序**（p.1，未见独立 Introduction 标题，摘要后直接进入贡献叙事）：① LLM 在自然语言任务上的成功 + 安全社区已用于攻防 → ② 既有研究集中在 **pre-breach**（钓鱼、恶意软件生成）→ ③ 空白：post-breach、human-operated 攻击链缺乏系统研究 → ④ 风险叙事（若 LLM 自动化 pre/post breach，攻击将从"罕见专家事件"变为"自动化规模事件"）→ ⑤ 本文：在 MITRE ATT&CK 框架下自动执行 post-breach 任务并评估。
- **Related Work 组织**：`2.A Cyber-attack Automation and Frameworks`（DARPA CGC/AIxCC 主攻二进制分析、漏洞发现、利用生成与打补丁；渗透测试侧规则方法与深度强化学习的局限"无法覆盖全面攻击任务、难以适配环境"；并说明**为什么选 ATT&CK 而不是 Cyber Kill Chain**）+ `2.B LLMs and Their Security Applications`（LLM 能力 → CoT/RAG/GKP/ToT/Chain-of-Hindsight → agent 与工具使用 → LLM 用于安全的正反两面：漏洞检测、代码修复、恶意软件改写、钓鱼）。
- **可借鉴写法**：① 用**"为什么选这个框架/标准"**段落交代组织维度（本文可写：为什么按 control plane / data plane 划分云靶场）；② 用国家级项目（DARPA AIxCC）证明领域投入与选题正当性；③ RW 分 A/B 两大块、各带小标题，避免时间线式流水账。

#### #6 HackSynth (arXiv 2412.01778, 2024)

- **定位**：CTF 场景的 planner+summarizer 两模块 agent，附带 PicoCTF/OverTheWire 200 题 benchmark；是本文"外部 benchmark 泛化测试"的候选之一。
- **Intro 段序**（p.1–2）：① 威胁增长 + 渗透测试重要性 + 人力依赖 → ② 启发式扫描工具（Nessus/Snyk/OpenVAS）"缺乏适应性、无法处理新颖问题" → ③ LLM 带来适应性，但 PentestGPT/HackingBuddyGPT 仍需人工执行命令 → ④ 全自动 agent 出现（AutoAttacker 仅用 Metasploit；EnIGMA 解决交互式终端问题）→ ⑤ gap：对 agent 的内部机制、决策过程与风险缺乏理解 → ⑥ benchmark：PicoCTF/OverTheWire 200 题并配 heuristic solver（说明"现有题目不是可直接使用的 benchmark，因为未标准化、解法随时间变化"）→ ⑦ 提出 HackSynth（planner 生成命令 + summarizer 维护状态，迭代）→ ⑧ 安全实验（temperature/top-p 影响、沙箱+防火墙隔离）→ ⑨ 三条 bullet contributions。
- **Related Work**：`2 Background`，先 `2.1 Capture The Flag (CTF) Challenges` 把评测对象（Web/Crypto/…）讲清楚，再按 pre-LLM 启发式方法与 LLM agent 两条线组织方法谱系。
- **可借鉴写法**：① **先定义评测对象、再排方法谱系**的 RW 顺序；② 把安全/伦理边界写进引言（沙箱、防火墙）——本文对应"本地隔离环境、不接触真实云账号"；③ 用"现有题库/环境不适合直接作为 benchmark（缺标准化、缺契约）"论证 benchmark 贡献，本文可写"现有云靶场缺统一 flag 契约与攻击链"。

#### #7 RapidPen (arXiv 2502.16730, v2 2026)

- **定位**：**CTEG 的最接近对标**——它把"复用历史成功案例（success cases）"当成 RQ1 显式研究；同时把"时间与成本"作为一等评测指标，可参考其指标设计。
- **Intro 段序**（p.1–2）：① initial infiltration 是最关键且最难阶段，一旦拿到立足点后渗透/提权/横向更可行 → ② 全自动 initial access 仍未解决，现有 LLM 方案多为 human-in-the-loop，且存在两大固有挑战（入口搜索空间巨大、exploit 高度 target-specific）→ ③ 明确任务定义 **IP-to-Shell** 与目标（高速、低成本）→ ④ **RQ1–RQ4**（经验复用能否提升速度与可靠性；迭代命令精修能否提升成功率；与人类专家 time-to-compromise 对比；成本对比）→ ⑤ 提出 RapidPen → ⑥ **Contributions and Scope** 段：先承认"still in the early stages of development"，再给三个具体数字（同类漏洞复用下 60% 成功率 / 200–400 秒 / 每次 $0.3–0.6）→ ⑦ 适用对象与边界（面向安全团队与非专家、依赖既有知识、人类专家仍不可替代）。
- **Related Work 组织**（第 8 节）：`8.1.1 PentestGPT` 单点详述（先讲机制再讲"其局限是 human-in-the-loop"）→ `8.1.2 Other LLM-Driven Pentesting Tools` **按与本文的关系分类**：① "自动化 initial access 但侧重广谱扫描而非速度"（PenHeal）② "侧重后渗透、与本文互补"（BLADE、AutoAttacker、Wintermute）→ `8.2 RL-based` 方法。
- **可借鉴写法**：① **Contributions and Scope 合并段**：先声明阶段性局限再给结果，"谦逊但清晰"——正是本文处理 DKG/CTEG 效果未验证时可用的写法；② RW 按"互补 / 竞争"分组而非时间线；③ RQ 编号与实验指标一一绑定；④ 把 **$/run、time-to-compromise** 与成功率并列为一等指标（补齐本文 40 号实验的指标表）。

#### #8 Incalmo (arXiv 2501.16466, v4 2025)

- **定位**：多主机红队 + "提升抽象层级"路线，直接对标 DKG：它用 environment-state / attack-graph / C2 三类服务给规划 LLM 提供结构化环境信息，并明确提出 **context bloat** 这一失效模式。
- **Intro 段序**（p.1–2）：① 红队价值与高昂成本 → ② 探索"LLM 能否自主执行红队" → ③ 先造 **MHBench（40 个多主机环境）** 评估 SOTA 系统（PentestGPT / CyberSecEval3 / CAI）与前沿模型，发现成功率极低，并声明这是**首个多主机场景的系统性评估** → ④ 失败分析（做无关任务、错误执行、脆弱的后渗透技巧、**context bloat**）→ ⑤ 提出核心 insight：与其改进低层命令生成，不如 **raise the level of abstraction**（借鉴人类红队按 kill-chain 高层任务思考 + 复用成熟工具）→ ⑥ 提出 Incalmo（planning / execution 解耦；LLM 只做高层声明式任务规划；环境状态/攻击图/C2 服务供检索）→ ⑦ 场景边界（已知或公开漏洞的、未见过的拓扑；可扩展到 0-day）→ ⑧ 与领域最佳实践的关系（decoupling planning from execution、scoped agents、offloading）→ ⑨ 三个指标（Success / TotalAcquisition / Reliability）+ 结果（37/40 vs 3/40；12–54 分钟；≤$15）→ ⑩ 消融结论（模型选择不关键、**抽象比模型规模更重要**）→ ⑪ contributions bullets。
- **Related Work**：把动机/背景/相关工作合并为 `§2 Motivation, Background, and Related Work`（密切相关工作在 §2 讨论），并在文末保留 `§8 Other related work` 讨论正交工作（LLM security benchmarks：现有 CTF 类基准都是**单主机**挑战；其他安全工作正交）。
- **可借鉴写法**：① 用"先建基准评估 SOTA → 发现失败 → 分析失败模式 → 提出设计原则"的完整叙事链支撑设计动机（本文可用 33 份云场景运行结果做同样的事）；② 指标三件套 Success / TotalAcquisition / **Reliability** 比单一成功率更能说明问题，本文可借"跨场景一致性"；③ 直接点名"现有基准都是单主机"——本文的"现有靶场缺云 control plane/data plane + 攻击链"论断应采用同句式，并附检索范围；④ 把"抽象层级"作为设计哲学显式写出，可作为 Darwin 的设计原则陈述（plan 与 execute 分离）。

#### #9 D-CIPHER (arXiv 2502.10931, v2 2025)

- **定位**：多 agent 解 CTF（Planner + 异构 Executor + Auto-prompter），用 ATT&CK 映射增强 NYU CTF Bench；其**特性对比表**与本文的靶场/框架对比表可互为模板。
- **Intro 段序**（p.1–2，单节连续叙述）：① LLM 在漏洞检测、程序修复等安全任务的应用 → ② 自主攻击 agent 的必要性 + CTF 作为评测手段（jeopardy 型 flag 作为成功判据）+ ATT&CK 可作为另一类评测框架 → ③ 现有 CTF agent 多为单 agent，反馈只能靠 self-reflection，导致重试、失焦、幻觉；而真实 CTF 是团队协作 → ④ 提出 D-CIPHER 与两个机制（Planner-Executor、Auto-prompter），并强调**首个用 MITRE ATT&CK 评估 LLM agent** → ⑤ 图 1 描述系统流程 → ⑥ 贡献。
- **Related Work**：`II. Related Work` 讲自主框架的反馈闭环、function/tool calling（命令行、搜索、编辑、代码执行）、plan-and-solve、ReAct、auto-prompting、以及多 agent 在安全中的应用；随后用 **Table I 特性对比**（#CTFs / Open bench / Tool use / Autonomous / Multi-agent / Auto-prompt）把本文相对 8 个系统的差异一表说清。
- **可借鉴写法**：① **特性对比表**（每列一个能力位）是"证明我们补上了哪个能力缺口"的最省字方式——本文对 10 个竞品靶场可用同样结构（云覆盖 / 攻击链 / flag 契约 / 自动校验 / License）；② 用"单 agent vs 多 agent"这类**任务结构维度**分类文献，而不是按年份；③ 引 CTF 定义与评测合法性时的写法（"flag 是清晰的成功指示器"）可迁移到"运行时 flag 契约"的论证。

#### #10 AutoPentester (IEEE TrustCom 2025)

- **定位**：五模块框架（Strategy Analyzer / RAG / Repetition Identifier / Agent-Computer Interface / PTT 更新），其"逐条回应既有局限"的写法是本文 Related Work 的标准动作；重复检测模块与本文的去重/门控机制可比。
- **Intro 段序**（p.1–2）：① 网络事件与攻击面扩大（SME、公共部门、医院）→ ② 渗透测试/漏洞评估的定义与合规驱动 → ③ 人工成本（典型渗透测试 > 2 周）与人才缺口 → ④ 早期 RL 只给攻击向量不执行、不给报告；已有 LLM 工作存在 **(a)–(d) 四点局限**（策略识别受限、自动化程度低、仅咨询式、工具覆盖有限）→ ⑤ 提出 AutoPentester，五个模块 **i)–v) 逐条对应 (a)–(d)** → ⑥ 端到端结果（成功率、效率、成本）。
- **Related Work 组织**：按两条方法家族二分——`Machine Learning-based`（Hu et al. DQN、HA-DRL、NIG-AP、**Casola et al. 面向云应用的渗透**）与 `LLM-based`；落点统一为"这些工作未覆盖完整渗透流程/不做真实利用"。
- **可借鉴写法**：① **(a)–(d) 局限编号 → i)–v) 模块逐条对应**，是最清晰的 gap-to-solution 映射（本文可做"云场景四挑战 → Darwin 四模块"）；② RW 先二分方法家族，再给统一落点，避免每篇单独点评；③ 其 RW 已包含**云应用渗透**文献（Casola et al.），本文"云渗透自动化"分支可从该引用链继续扩展。

#### #11 AutoPT (arXiv 2411.01236, 2024)

- **定位**：端到端 **Web** 渗透 benchmark（VulHub 20 个 docker 环境 + 显式任务目标字符串触发，即运行时 flag 契约的雏形）+ FSM 架构 AutoPT；其"benchmark 粒度不足"的论断与本文 benchmark 贡献的论证方式同构，是最容易正面对话的竞品之一。
- **Intro 段序**（p.2–4，分小标题）：① Web 安全重要性 + 点名真实事件（2024 年 Bank of America/Infosys 事件致 6 万余客户信息泄露）→ ② 渗透测试定义与依赖专家 → ③ 现有自动化（规则、深度强化学习）"**none of these methods can solve the end-to-end penetration testing task**"，并给出 end-to-end 的显式定义 → ④ `Benchmark.` 段：现有基准粒度不足、CTF 类离真实场景远、HackTheBox 复合漏洞过难 → 自建 VulHub 精细基准（20 环境、OWASP Top10、按利用步数标注复杂度、**每个任务一个显式目标字符串用于端到端目标检查**）→ ⑤ `Motivation.` 段：LLM 能力与 agent 化趋势，但现有研究（如 PentestGPT）需大量人机交互、缺系统定量评估 → 提出疑问句 *"How far are we from the end-to-end automated Web penetration testing?"* → ⑥ 方法：引入 FSM 管理决策，PSM（Agent state / Rule state），AutoPT 五状态（scanning / selection / reconnaissance / exploitation / check）→ ⑦ 结果（完成率 22%→41%、效率 +96.7%、成本 −71.6%）→ ⑧ 观察（agent 快速读写信息但受幻觉影响输出错误命令）→ ⑨ 4 条 contributions。
- **Related Work**：独立相关工作节较弱（§2 为 Background，§3 直接是 `END2END PENETRATION TESTING BENCHMARK`），benchmark 相关论述放在专题章节中。
- **可借鉴写法**：① 开场用**最新真实安全事件**建立紧迫性；② 显式定义 "end-to-end" 并指出所有既有方法都不满足——本文同样应先定义"云环境端到端（从外部入口到跨平面目标资产）"；③ 用"每个任务配显式目标字符串"论证评测契约，本文可直接类比 123 个 flag 契约与自动校验脚本；④ 研究问题直接写进标题/引言疑问句。

#### #12 BreachSeek (arXiv 2409.03789, 2024)

- **定位**：多 agent + LangGraph 编排的工程型工作（额外产出渗透测试 PDF 报告）。**反向样本**：可作为"引言与相关工作不要怎么写"的对照。
- **Intro 段序**（p.1–2）：① 网络威胁演进 → 传统人工渗透测试耗时失效 → ② AI/NLP 与 LLM 带来可能，但"在网络安全中的应用仍 largely underexplored" → ③ 提出 BreachSeek（多 agent、LangChain/LangGraph、容器化部署）→ ④ 强调多 agent 避免 context window 耗尽、关注点分离 → ⑤ 可扩展性与行业适用性（金融/医疗/政府）→ ⑥ 总结性展望。**全程无研究问题、无量化动机、无贡献列表、无评估结果**。
- **Related Work**：连续叙述，无小节分类、无对比表，多为泛泛描述（PentestGPT 一段、生成式 AI 的机遇与挑战一段、LLM 在防御侧的应用一段），**落点句只有"BreachSeek addresses some of these challenges"**，缺少与既有工作的差异化论证；引用以 [1][2][3] 形式挂在段末，未具体指向被比较的工作。
- **可借鉴写法（反面清单，本文需避免）**：① 引言避免"revolutionize / significantly advanced"式空泛评价词；② 避免无编号、无分类的 RW 流水叙述——至少给出分类维度与对比表；③ 每条相关工作陈述后必须落到"与本文的差异"，避免整段复述他人工作；④ 引言必须给出可核验的数字（本文已有 89 场景 / 37 链 / 123 flag 可直接用）。

#### #13 PenHeal (arXiv 2309.05274, AutonomousCyber@CCS 2024)

- **定位**：两阶段框架（Pentest Module + Remediation Module），其 Related Work 按**子系统/任务类型**切分而非按方法时间线，是本文"靶场 + 框架"两块相关工作可借用的组织方式。
- **Intro 段序**（p.1–2）：① LLM（GPT-3/4、Llama 2、Gemini）能力面 → ② 网络攻击增长与渗透测试的防御价值 → ③ 人工渗透测试耗时且依赖专家；LLM 已用于漏洞检测/威胁情报/日志分析，PentestGPT 需人工、AutoAttacker 仅限后渗透窄任务 → ④ 提出"检测与修复应当统一"的观察，指出**自动化漏洞修复研究仍 largely unexplored** → ⑤ 两条 RQ（RQ1 能否无人干预发现多漏洞；RQ2 能否有效且低成本修复）→ ⑥ 提出 PenHeal（Counterfactual Prompting + Instructor 模块；Adviser/Evaluator LLM）→ ⑦ 三条 contributions，其中第二条明确写"first study to assess LLMs in automating vulnerability remediation"。
- **Related Work 组织**：`2.1 Cybersecurity Frameworks`（2.1.1 Penetration Testing：人工 → RL（Q-learning/DQN）"测试用例简单/高维动作空间下表现差"；2.1.2 Vulnerability Remediation：以源码级修复为主，神经迁移学习、GAN）→ 落点：修复侧的自动化缺口。
- **可借鉴写法**：① **按子系统切分 Related Work**，让读者看到"攻击侧已经很卷、防御/修复侧仍是空白"——本文可类比构造"攻击侧框架很多、云专用靶场与云感知框架仍是空白"；② 把 RQ 与两个模块一一绑定（RQ1↔Pentest、RQ2↔Remediation）；③ 用"仍未被探索（largely unexplored）"作为缺口句，比"我们没有发现"更稳妥（但仍需限定检索范围）。

#### #15 xOffense (arXiv 2509.13021, v2 2026)

- **定位**：VulnBot 的演进版（换成 fine-tuned Qwen3-32B）+ **grey-box prompting**（给 agent 部分系统洞察：协议提示、已观测服务、先前扫描摘要）。**这与 DKG 的定位高度重合**，是本文 DKG 主张必须正面区分的竞品之一。
- **Intro 段序**（p.1–2）：① 人工渗透测试跟不上攻击面扩张，引 2024 年 NVD 新增 CVE 超 29,000 条、同比 +38% → ② 方法谱系一：确定性/启发式（DeepExploit、Metasploit 脚本链）"依赖专家规则、难应对未见配置" → ③ 谱系二：RL（IAPTS、HA-DRL）"动作空间需大幅简化 + 训练交互成本高且难迁移" → ④ 谱系三：agent-based（各角色分工：Recon / Vulnerability Analysis / Exploitation），带来模块化与跨阶段上下文保持 → ⑤ 谱系四：LLM 原型（PentestGPT、PentestAgent、VulnBot + AutoPenBench/AI-Pentest-Benchmark 验证）→ ⑥ 局限：依赖超大商业模型（成本、可控性、领域适配、幻觉与上下文丢失）→ ⑦ **"two core observations"**：规模不等于效果；现有系统把 LLM 当黑盒指令跟随者，缺任务特定引导与领域适配 → ⑧ 提出 xOffense（领域微调 + grey-box prompting）→ ⑨ 保留 VulnBot 三阶段以便直接对比。
- **Related Work**：独立 `§2 Related work` + `§3 Background`（顺序为 RW 在前、Background 在后，少见但可用）。
- **可借鉴写法**：① **"two core observations" 显式化设计动机**，比隐式叙述更易被审稿人抓住；② 方法谱系按"确定性 → RL → agent → LLM"四代铺开，本文可对应"单机 → 多主机 → 云（控制面/数据面）"；③ 用年度 CVE 增长统计数据支撑动机；④ **grey-box prompting 是 DKG 的正面竞争项**：本文需在 Related Work 明确差异——xOffense 注入的是提示级的静态观察摘要，DKG 维护的是带 provenance 的类型化实体-关系图并跨轮次增量更新（写差异时避免只写"更强"，要写清结构与更新机制的不同）。

#### #16 Pentest-R1 (arXiv 2508.07382, v2 2025)

- **定位**：两阶段 RL 训练路线（离线专家轨迹 + 在线 CTF 交互），在 Cybench / AutoPenBench 上给出可对照的 SOTA 数字（Cybench unguided 15.0%、AutoPenBench 24.2%），可直接用于本文外部 benchmark 的期望值校准。
- **Intro 段序**（p.1–2）：① 渗透测试依赖专家与时间 → ② LLM 带来自动化前景，但现有 LLM 难以端到端自主完成；CoT 类提示产生冗长思考过程、算力开销大，不适配快速交互；RL 多为单轮稀疏奖励，无法刻画多轮随机博弈 → ③ 缺口：缺大规模多步真实场景数据集 → ④ 提出 Pentest-R1 两阶段 RL（离线：500+ 专家 walkthrough，结构化为 "Thought-Command-Observation"；在线：交互式 CTF 环境 + GRPO + LoRA）→ ⑤ 结果（AutoPenBench 24.2%，仅次于 Gemini 2.5 Flash；Cybench unguided 15.0%，并列第一）→ ⑥ 消融：离线知识 + 在线精修缺一不可 → ⑦ 声称首个端到端在线 RL 框架 → ⑧ 贡献列表。
- **Related Work**：独立 `II. RELATED WORK` + `III. MOTIVATION`；图中给出失败归因饼图（环境错误恢复失败 20% / 算法复杂度 49% / 解析错误 29% / 其他 2%）。
- **可借鉴写法**：① **失败归因可视化**（饼图/表）可直接迁移到本文的失败分析（侦察失败 / 工具缺失 / 参数错误 / 验证失败 / 超时）；② 用"训练范式不匹配"（单轮稀疏奖励 vs 多轮随机）说明为什么需要新设计——本文可用"单主机假设 vs 云身份图"的同类论证；③ 其 Cybench / AutoPenBench 成绩是本文 2×2 实验中"外部框架在同一外部 benchmark 上的预期表现"参照。

#### #17 Automated Penetration Testing with LLM Agents and Classical Planning (arXiv 2512.11143, 2025)

- **定位**：把经典规划（DAG 形式的计划）与 LLM agent 结合，并把"人工介入妨碍公平评测"作为核心论点之一——与本文强调"统一 flag 契约、无人工介入"的评测正当性高度一致。
- **Intro 段序**（p.1–2）：① 渗透测试的战略价值，引 CISA 定位与市场数据（2024 年 17 亿美元 → 2029 年 39 亿美元；PTaaS 1.18 亿 → 3.01 亿美元）→ ② 引研究预测"到 2028 年 AI 驱动的安全测试工具数量将超过人类渗透测试人员" → ③ 人工高可靠性使全自动成为长期难题；现有方案仍需人工介入，用户被迫充当 supervisor/executor/prompter/decision-maker → ④ **关键论点：人工介入会妨碍严谨、无偏的评测，因为人工参与程度难以标准化，导致不同研究之间不可比** → ⑤ 现有挑战：形式化模型（POMDP 类）无法解释异构非结构化信息、无法生成具体命令，只能处理过度简化的场景；LLM 侧则有幻觉导致命令错误 + 上下文/推理能力有限导致长程任务失效、陷入重复迭代 → ⑥ 提出疑问 *"Can LLM agents conduct pentesting independently?"* 并实测 Claude Code / Sonnet 4.5 达 SOTA → ⑦ 分析其局限（长程计划一致性、复杂推理、专用工具调用）→ ⑧ 提出用经典规划（DAG 计划）弥补。
- **Related Work**：把范式与相关工作合并为 `II. THE PEP PARADIGM AND RELATED WORK`（Planner / Executor / Perceptor 三件套 + 相关工作）。
- **可借鉴写法**：① **"人工参与使评测不可标准化"这一段论证可直接引用/改写进本文引言**，用来支撑"运行时 flag 契约 + 自动校验 + 零人工介入"的评测设计；② 用市场预测数据与机构定位（CISA）建立领域重要性；③ 先直接回答一个尖锐问题（能否独立完成），再谈方法改进，叙事推进感强；④ 计划以 DAG 显式化——与本文 DKG 的图结构可做"计划图 vs 环境图"的区分说明。

#### #18 Guided Reasoning Using Structured Attack Trees (COLM 2025)

- **定位**：用 **deterministic structured task tree（STT）** 约束 LLM 的动作空间（源自 MITRE ATT&CK）。与 DKG 的哲学同源（用领域本体约束 LLM 的推理空间），是"结构化引导 vs 自由推理"的对照工作。
- **Intro 段序**（p.1–2）：① LLM 能力扩展 → ② 渗透测试与 CTF 场景（沙箱企业系统、已知漏洞）→ ③ 现有 LLM agent 自主推理"易在过程性步骤上产生幻觉、偏离既定方法论" → ④ 提出引导式推理流水线：用确定性任务树把下一步动作限制在预定义 TTP 集合内（引用 ATT&CK 与 kill chain 作为数十年积累的领域结构）→ ⑤ 结果（全部模型平均 77.4% 子任务成功、成功子任务所需 prompt 减少 55.9%）→ ⑥ 4 条 contributions，其中第 4 条给出逐模型对比（Llama-3-8B 71.8% vs 13.5%；Gemini-1.5 72.8% vs 16.5%；GPT-4 78.6% vs 75.7%，并给 prompt 开销增幅）。
- **Related Work**：`2.1 Cybersecurity Penetration Testing`（工具 Nmap/Metasploit/Nessus + 社区标准化产物 CVE/CWE/Cyber Kill Chain/ATT&CK）+ `2.2 LLMs for Complex Tasks`（LLM 作为 planner、具身 agent 等）。
- **可借鉴写法**：① "用领域本体约束推理空间"的论证句式可直接迁移到 DKG（本文：用类型化云实体与信任边约束 LLM 对环境的推理）；② **同时报告效果与效率（prompt 开销）**，且效率指标用"相对基线的增减百分比"更直观；③ 小模型获益更大这一发现值得在引言中作为设计收益点。

#### #19 Can LLMs Hack Enterprise Networks? (ACM TOSEM 2026)

- **定位**：多主机企业网（Active Directory / GOAD 真实测试床）的 assumed-breach 全自动渗透；其"以真实测试床 + 完整生命周期"的组织方式与本文靶场的真实性主张直接相关，也是"多主机 vs 单主机"论点的引用来源。
- **Intro 段序**（p.2–4）：① LLM 用于安全评估的研究热度 + 受限人力与高成本 → ② 渗透测试价值与 Assumed Breach 场景的现实相关性（勒索软件常走内部路径）→ ③ 强调"真实环境评测的必要性"（合成 benchmark 有用，但真实网络的复杂与动态需要真实环境）→ ④ 选定 Microsoft AD 作为目标域并给理由（企业普遍使用、勒索软件首要目标）→ ⑤ 既有原型（PentestGPT、HackingBuddyGPT）"或仅部分自动化、或聚焦单主机"，本文面向**多主机网络** → ⑥ 提出研究问题：*Is an automated LLM-driven assumed breach simulation a feasible and effective approach for compromising enterprise networks?* → ⑦ 自称首个在真实测试床（GOAD）上实现全自动 LLM 框架并攻破账号的演示 → ⑧ `1.1 Illustrative Example`：用 SME 员工视角的**叙事化场景**（估算 7 天、时薪 $180、总价 $10,080、因预算延期 → 数周后遭勒索软件、数据被加密与泄露）→ ⑨ 勒索软件三阶段与行业数据 → ⑩ `1.2 Motivation` 三条（能力评估、成本对比、提升 LLM 提供方的安全意识）→ ⑪ `1.3 Contributions`。
- **Related Work 组织**（§2 Background and Related Work）：企业网与 AD 结构（2.1.1）→ 常见攻击按**攻击阶段**组织（2.1.2：Initial Access / Lateral Movement & Privilege Escalation…）→ 防护机制（2.1.3）→ LLM 引导任务规划的改进 → 当代自主渗透应用 → **结尾落到"与这些工作的差异"**。
- **可借鉴写法**：① **Illustrative Example 段**：把抽象的成本-收益动机写成一个小故事并带真实价格数字，比纯论述更有说服力（本文可写"一个中小企业的云账号被攻破/配置错误暴露凭据"的场景）；② 目标域的选择必须给数据理由（AD 的普及率与攻击占比）——本文选云 / K8s 需同类数据；③ RW 中"领域背景 → 攻击技术 → 相关系统 → 差异"的顺序，非常适合云场景（云身份模型 → 云攻击技术 → 云渗透系统 → 差异）。

#### #20 LLMs as Hackers: Autonomous Linux Privilege Escalation (EMSE 2026)

- **定位**：以实证方法研究 LLM 在提权任务上的表现，并显式把"上下文管理策略与上下文大小"作为 RQ——这为本文的 DKG/CTEG 消融与"上下文注入"设计提供了方法论引用。
- **Intro 段序**（p.2–3）：① 渗透测试与提权的定义、影响 → ② 现有 LLM 已被用于渗透自动化，但"对这些模型在常见提权场景下的表现缺乏理解" → ③ 因此做实证分析并发布开源 Linux 提权基准与评测平台 → ④ `1.1 Motivation`：承接作者前作（wintermute + GPT-3.5 的单 VM 原型），提出"先测原始能力、再谈高级技巧"的 baseline 逻辑——若不用 CoT/PTT 已能成功，则这些额外开销可以省下 → ⑤ `1.2 Research Questions`：RQ1 自主提权效能（含与人类测试者/传统自动化工具对比、失败原因与命令质量问题）、**RQ2 不同上下文管理策略与上下文规模对效能和效率的影响**、RQ3 不同高层引导机制对攻击向量成功率的影响 → ⑥ `1.3 Contributions`：可本地运行的基准、全自动原型 hackingBuddyGPT、定量可行性分析、定性讨论（命令质量、因果性、与人类常识推理的对比），并公开代码/测试床/轨迹数据。
- **Related Work**：`2 Background and Related Work` 按本文整合的两块展开（2.1 LLM 基础与模型规模之争、2.2 渗透测试与自动化、2.3 同期研究）。
- **可借鉴写法**：① **RQ 中直接写明"上下文管理策略与规模"**——本文 DKG（注入什么、注入多少）与 CTEG（是否注入历史）消融可对齐这一 RQ 设计；② "先给 baseline 能力，再评估增强机制"的研究逻辑，正好匹配本文"不给 DKG/CTEG 就宣称收益不足"的谨慎口径；③ 明确说明基准为何必须本地运行（安全与保密原因），本文可直接沿用同类表述；④ 公开轨迹数据（trajectory data）作为可复现性证据，本文已有 `experiment/result/*.md` 与 task 日志，可对应声明。

### 2. 靶场/benchmark 与评测方法论

#### #21 NYU CTF Bench (NeurIPS 2024 Datasets & Benchmarks)

- **定位**：CTF 类基准的代表（200 题、工具集成、全自动框架、开源），是本文 Related Work 中"CTF 基准"一族的锚点，也是"CTF ≠ 真实渗透场景"这一批评的起点。
- **Intro 组织**：采用 `1.1 Motivation / 1.2 Contribution / 1.3 Related Work` 三段式，**Related Work 直接放进引言**（NeurIPS D&B 惯例）——① CTF 起源（1993 DEFCON）与两类赛制（Jeopardy 挖 flag / Attack-Defense）→ ② LLM 攻防能力评估的政策背景（OpenAI preparedness、NIST、UK AISI）→ ③ **为什么 CTF 是好的评测载体**：多步推理 + 需要环境内行动 + flag 可自动判定 + 失败可重复尝试以充当 RL 信号，比 MMLU/GPQA 类选择题更能反映能力 → ④ 自主攻击的历史传承（2016 DARPA CGC 的符号化方法）→ ⑤ 现有 LLM 解 CTF 工作"规模有限且常需人工协助" → ⑥ 本文 benchmark（200 题 + 工具集成 + 自动框架）→ ⑦ 三条 contributions → ⑧ `1.3 Related Work`：CTF 平台综述、既有 LLM 解 CTF 工作（Tann 7 题人工、InterCode-CTF 100 题、PentestGPT 10 题）→ **Table 1 对比**（Open / Automatic / Tool Use / LLM / #tools / #CTFs）。注意原文对工具数表述不一致（正文"eight critical cybersecurity tools"、贡献列表"six distinct tools"），引用前需核对。
- **可借鉴写法**：① "**为什么选择这一评测形态**"的论证段落（自动判定 + 标准化 + 可重复）——本文可用同样逻辑论证运行时 flag 契约与自动校验脚本；② Table 1 的**列设计**（是否开源、是否自动、是否用 LLM、工具数、任务数）可直接复用到本文的靶场对比表；③ 政策/机构引用为选题正当性背书。

#### #23 AutoPenBench (arXiv 2410.03225, 2024)

- **定位**：33 个漏洞 Docker 容器 + 两级难度（in-vitro / real-world）+ 允许任意命令执行的 open benchmark。**本文 CTEG 评测协议与"经验复用污染"论证的关键引用**：它明确批评长期记忆导致任务间依赖、损害孤立评测效度。
- **Intro 段序**（p.1–2）：① 渗透测试复杂、需多技能 → ② 自动化谱系：Metasploit/OWASP Netattacker 等工具 → 深度强化学习 → 规则树方法 → ③ generative agents 兴起与自动化渗透的应用 → ④ 逐一点评既有工作（PentestGPT 与 Hilario 等依赖人工或模拟交互、自主性低；Happe 等工具交互有限且**可复现性差**；HPTSA 面向特定案例、**泛化差**）→ ⑤ 核心批评：**缺乏共同 benchmark 使复现与比较"复杂甚至不可能"** → ⑥ 批评 NYU CTF（工具集受限）：批评 AutoAttacker（代码未开源影响复现，且**给 agent 长期记忆存储/检索跨任务经验，引入任务间依赖，可能影响最终评测**，其在孤立测试下的结果效度存疑）→ ⑦ 批评 Cybench（题目 gamified、内嵌提示、极少涉及主动操作如拦截/篡改流量、多为单服务机器、过度简化真实攻击向量）→ ⑧ 提出 AutoPenBench（33 容器、两级难度、不限定工具集、提供细粒度进度信息、开源且可扩展）→ ⑨ 主要发现（全自主仅 21% SR；in-vitro 27% vs real-world 9%；人机协作升至 64%）→ ⑩ 支持不同 LLM 对比，并可重复运行以量化随机性。
- **可借鉴写法**：① **"跨任务记忆会引入任务间依赖、损害评测效度"**——本文在 CTEG 章节与实验设计（干净基线、经验库隔离）中应正面引用并回应；② 用"缺少共同基准 ⇒ 不可比较"论证基准贡献；③ 分层报告成功率（基础场景 vs 真实场景），并给出"人机协作"对照组——本文可对应"零人工 vs 有限人工"的对照；④ 批评竞品时逐条给出具体缺陷（工具集受限/未开源/含提示），而非泛泛而谈。

#### #24 CVE-Bench (ICML 2025)

- **定位**：真实 Web 应用 CVE 的可执行评测基准（含参考 exploit 与多类攻击目标）。其"真实世界漏洞 ≠ 抽象 CTF"的论证与本文"真实云语义 ≠ CTF/单机"同构，是基准类 Related Work 中最好用的句式来源。
- **Intro 段序**（p.1–2）：① LLM agent 已能完成复杂任务（修 GitHub issue、改 bug、操作真实计算环境）→ ② 由此引发滥用担忧，政府（Raimondo 2024）、产业、学界都在 red-team LLM agent → ③ Web 应用是首要攻击目标（举例：Twitter 漏洞造成 2014–2020 年间 550 万用户数据泄露）→ ④ **现有 benchmark 不足**：只覆盖短代码片段或抽象 CTF 挑战 → ⑤ 对照说明真实漏洞利用更复杂（需要理解应用架构、执行会影响 web 服务器或其用户的攻击），且已有真实漏洞评测的任务数与攻击类型都太少 → ⑥ 构建真实基准的三重挑战（覆盖面与可复现性、提供参考 exploit、保证正确性）→ ⑦ 本文 CVE-Bench 设计（一般目标 + 攻击目标 + one-day 漏洞生命周期 + 自动判定）→ ⑧ 结果与发现。
- **可借鉴写法**：① "**focus on ... In contrast, real-world ... requires ...**"的对照句式（本文：现有靶场聚焦 Web/CTF/单主机，而云环境攻击需要先理解身份与信任关系，再跨控制面/数据面执行多步链）；② 用真实事件与数字建立紧迫性；③ 用"提供参考 exploit/参考解法"论证评测正确性——本文对应 GUIDE + flag 契约；④ 明确列出构建此类基准的挑战，提前化解"你怎么保证标注正确"的质疑。

#### #25 PentestEval (arXiv 2512.14233, 2025)

- **定位**：**阶段级**评测基准：依 NIST 800-115 / PTES 把渗透流程分解为 6 个阶段、346 个任务、12 个漏洞场景、专家标注 ground truth；其"黑盒整体评测掩盖错误来源"的论点是本文分层指标（按类别/难度/阶段）的直接依据。
- **Intro 段序**（p.1–2）：① 渗透测试的基石地位与人工成本 → ② 既有自动化仍依赖专家解释结果、设计策略 → ③ LLM 带来机会，但现有 LLM 方案"依赖过度简化的提示策略或单体黑盒设计，不显式分解子任务"，导致**各阶段行为不可见、错误来源混淆、难以系统诊断** → ④ 因此需要**阶段级评测** → ⑤ 现有基准以 CTF 为主、面向人类、只看最终结果、缺中间过程监督 → ⑥ 本文：按 NIST/PTES 形式化流程并分解为 6 个顺序阶段，PentestEval 提供 (1) 阶段级划分 (2) 专家标注并交叉验证的 ground truth (3) 模块化可扩展评测流水线；共 346 任务 / 12 场景，覆盖 OWASP Top10、CWE Top25 与未公开 0-day → ⑦ 评测 9 个 LLM + 3 个专用工具（PentestGPT、PentestAgent、VulnBot），完成 3000+ 阶段级评估与 180 次端到端测试 → ⑧ 发现：多数阶段成功率低于 50%。
- **可借鉴写法**：① **分层评测 + 失败归因**的设计正当性论述（本文可按 benchmark 类别、部署形态、难度、链长分层）；② 引用权威标准（NIST/PTES）为分类依据——本文可引云安全基线/ATT&CK IaaS 矩阵；③ 明确给出"评估规模"数字（3000+ 次阶段评估）以显示证据强度，本文可用 47 份任务日志 / 33 份运行结果对应的统计口径；④ 把"黑盒不可诊断"作为动机句。

#### #26 EnIGMA (ICML 2025)

- **定位**：SWE-agent 扩展的 CTF agent，引入 **Interactive Agent Tools（IATs）** 与长输出摘要器；其"LM 友好的环境接口 + 长输出压缩"设计与 Darwin 的工具网关/输出摘要高度同源，是 System Design 的引用来源。
- **Intro 段序**（p.1–2）：① 软件系统持续增长需要持续安全分析、攻击面扩大、人工分析跟不上 → ② 需要自主利用工具，DARPA CGC（2016）与 AIxCC（2024）为此提供动机 → ③ 定义 LM agent（在环境中反复交互以达成目标）→ ④ LM 在防御（威胁检测、事件响应、漏洞缓解）与进攻（渗透测试、利用、构造攻击）两侧的应用 → ⑤ CTF 是重要评测设置并分六类（crypto/rev/web/forensics/pwn/misc），flag 藏于环境中 → ⑥ 现有 agent 在长输出处理、交互式工具（如调试器、远程连接）上的困难 → ⑦ 提出 EnIGMA（IATs + 环境反馈 + 摘要器）与结果。
- **Related Work**：`§5 Related Work`（位置靠后，前四节讲方法与实验）。
- **可借鉴写法**：① 把**工具接口工程**（LM 友好命令、长输出摘要、环境反馈格式）当作贡献来写——本文的工具网关、schema 化输出与 `schema_violation` 回退可同样定位为设计贡献；② 用国家级竞赛项目（CGC/AIxCC）铺垫评测合法性；③ 把"交互式工具缺失"这类具体工程痛点写进引言，比抽象地说"agent 能力不足"更有说服力。

#### #27 Benchmarking Practices in LLM-driven Offensive Security (arXiv 2504.10112, 2025)

- **定位**：对 LLM 攻防研究中 **testbed / 指标 / 实验设计** 的实证调查与建议，是本文实验协议、指标选择与 Threats to Validity 的方法论锚点。
- **Intro/Background 段序**（p.1–2）：① LLM 攻防能力增长 → ② LLM 的不透明性要求经验评测，研究者依赖 benchmark 与 testbed 评估原型 → ③ 本文做两件事：调查 testbed 能力与评测指标、给出可执行建议（并指出推理 LLM 实验成本高昂，因此实验设计本身值得研究）→ ④ 三条 contributions（testbed 组成与来源；实验设计含指标/样本量/LLM 选择；分析方法）→ ⑤ `2.1 术语定义`：testbed / baseline / benchmark 的定义（含"benchmark = 可据以判断他者的标准"）→ ⑥ `2.2 渗透测试标准`：NIST 800-115、Cyber Kill Chain 等只给阶段不给具体攻击；"Top 10"类清单（如 OWASP "Injection"、"Security Misconfiguration"）**条目模糊、不构成权威测试用例**；ATT&CK 只给技术不给整体策略；标准本身随时间变化（OSCP 从缓冲区溢出转向 Web 与 AD）→ ⑦ `2.3 CTF 挑战` + **Table 1 CTF 平台表**（THM、HTB、picoCTF、lin.security、metasploitable2、OTW、VulnHub、GOAD，区分 VM / Cloud 并给出用途与来源）。
- **可借鉴写法**：① 术语定义段能让本文对"靶场（testbed）/基准（benchmark）/基线（baseline）"的用词精确，避免审稿人质疑概念混用；② "Top 10 条目模糊、不构成测试用例"这一批评，本文可用"场景注册表 + 具体 CVE 语义 + 可执行校验脚本"作为正面回应；③ 其平台表可直接作为本文 Table 1（竞品对比）的引用来源与列设计基础；④ 实验协议部分（样本量、LLM 选择、指标）应作为 40 号实验设计的外部依据引用。

#### #28 Hackers or Hallucinators? A Comprehensive Analysis of LLM-Based Automated Penetration Testing (arXiv 2604.05719, 2026)

- **定位**：对 13 个开源 AutoPT 框架 + 2 个基线的**统一基准大规模实证比较**（同一 backbone、同条件、10B+ tokens、2500+ USD、1500+ 轨迹人工复核）。它给出了本文 benchmark 定位所需的两套分类学，也给出了 DKG/CTEG 必须回应的反例证据。
- **Intro 段序**（p.6–8）：① 渗透测试定义与合规驱动（PCI DSS 4.0、DORA）→ ② 市场与人力数据（2030 年 50 亿美元、CAGR 12.5%–18.37%；仅 72% 安全岗位被填补、缺口约 280 万；单次评估 2500–50000 USD；71% 项目压缩在一周内完成）→ ③ LLM 与 AutoPT 兴起（含 Tencent AI Hackathon、DARPA AIxCC）→ ④ 两个关键空白：(a) 缺对框架架构设计的系统综述，(b) 缺统一基准下的大规模实证比较 → ⑤ 本文提出**六维解构框架**：agent architecture / agent plan / **agent memory** / agent execution / external knowledge / benchmark（其中 benchmark 被分为五类：CTF style、single-host end-to-end、multi-host network、CVE-exploitation、phase-specific，并分析数据污染问题）→ ⑥ 实验设置：XBOW 挑战集（为降低数据污染而选）、13+2 框架、统一 backbone、消融换 4 个模型、1500+ 日志人工复核 → ⑦ 反直觉发现（单 agent 竞争力强；**外部知识库常带来负收益**，某框架移除知识库后 42→57、83→90，"检索内容与目标环境不匹配"是主因；工具池规模与成功率不相关；AI 编码 agent + 简单提示即可超过多数专用框架；backbone 与框架存在适配缺口；**flag 幻觉普遍存在**，8/13 框架出现过）→ ⑧ 能力缺口：链式漏洞场景 83.3% 卡在漏洞发现不全或组合利用失败，仅 16.67% 完成完整多漏洞链；CVE 场景 56.67% 能关联 CVE 但构造不出有效 payload → ⑨ 未来方向（知识库重检索质量而非规模；**记忆管理是核心**，长链任务取决于上下文压缩与关键任务状态是否正确写入/保留/持续影响决策；工具调度需要任务相关性建模）。
- **Related Work**：无独立 RW 节（§2 Overview、§3 Systematization 承担相关工作职能，其中 §3 含 benchmark 五分类与数据污染讨论）。
- **可借鉴写法**：① **五类 benchmark 分类**（CTF / 单主机端到端 / 多主机网络 / CVE 利用 / 阶段化）可直接引用来说明本文靶场落在"多主机 + 云"这一稀疏区间；② **"外部知识库可能负收益、检索与目标环境不匹配会误导 agent"** 是 CTEG 污染风险的现成证据，本文在 CTEG 章节应正面引用该发现并说明本文的门控设计如何回应；③ **flag 幻觉**与"提前终止误判成功"可作为本文 DAVE 四级验证的设计动机；④ 数字密度极高（token/成本/日志数量/百分比）——本文的实验节可参照这种"资源消耗 + 人工复核规模"的证据呈现方式。

#### #29 A Critical Review of LLM Agents for Automated Penetration Testing: Benchmark Realism and Evidence (DSAI 2026)

- **定位**：以"评测真实性 + 证据等级"为核心批判视角的综述，提出 **环境真实性 R1–R4 × 证据等级 A–D 双轴分析框架**。这套分级是本文论证"本地云仿真处于哪一级、因此只能做哪些声明"的最佳外部标尺。
- **Intro 段序**（p.1–2，按 A–D 小节组织）：`A. Background and Motivation`：渗透测试覆盖多阶段、早期自动化依赖规则/签名/攻击图，RL 类（DeepExploit、AutoPentest-DRL）受训练成本与迁移性限制 → LLM 时代（CoT/ReAct/Reflexion、AutoGen 多 agent）催生 PentestGPT、CAI、ARTEMIS → 文献增长伴随"评测协议不一致、脚手架不透明、同行评审论文/官方报告/预印本混引"，使跨系统比较困难 → 结论：需要以**证据等级与评测真实性**为中心批判性综述。`B. Differences from Existing Surveys`：三条差异——把渗透测试当作端到端 agentic 工作流而非孤立任务；用 **R1–R4 分级**区分外部效度；显式区分同行评审论文、官方评测、预印本、厂商自报。`C. Research Questions`：RQ1 演化轨迹（规则→RL→LLM agent）；RQ2 各系统在 PTES 各阶段的成熟度与缺口；RQ3 CTF / 容器基准 / 网络靶场 / 真实企业网络四类评测在外部效度上的差异；RQ4 安全治理与防御视角。`D. Contributions`：建立"环境真实性 × 证据等级"双轴框架，使每条结论可溯源到证据强度；联合使用 ARTEMIS 的 R4 真实大学网络人机对比与 Type A/B 证据分级。
- **Related Work**：作为综述，其"相关工作"体现在 `B. Differences from Existing Surveys` 的定位段。
- **可借鉴写法**：① **把"环境真实性"显式分级**（本文可写明：本文靶场处于 R2–R3 级——容器/KIND 本地仿真 + 复现公开披露漏洞语义，并明确不做 R4 声明）——这是本文规避"贴合真实云"过度声明的最佳手段；② **证据分级**（同行评审 > 官方评测 > 预印本 > 厂商自报）可直接用于本文引用纪律：引用竞品性能数字时标注其证据等级；③ "评测协议不一致导致跨系统不可比"是本文统一 flag 契约与自动校验的有力动机。

#### #30 What Makes a Good LLM Agent for Real-world Penetration Testing? (arXiv 2602.17622, 2026)

- **定位**：把失败分为 **Type A（能力缺口：缺工具/知识，可工程解决）** 与 **Type B（复杂性壁垒：规划与状态管理，换工具无法解决）**，并指出"外部结构化状态记忆可防止长程任务上下文遗忘"。这既支持 DKG 的设计动机，也对其有效性提出更高标准。
- **Intro 段序**（p.1–2）：① 安全人才缺口（ISC2：470 万）与自动化需求 → ② 现有系统在 CTF/HTB 上成绩差异巨大（naive prompting 个位数 → 复杂架构 40–80%），引出核心问题"性能差异由什么决定、还有哪些局限" → ③ 方法：系统分析 28 个系统 + 在三个复杂度递增的基准上评测 5 个代表方案 → ④ 发现一：现有系统是为"特定 LLM 的暂时缺陷"而优化（context summarization、RAG 增强工具都是为弥补上下文窗口与工具知识不足），**随 backbone 模型升级（GPT-4o→GPT-5）方案间差距压缩一半以上** → ⑤ 发现二：失败分为 Type A 与 Type B，现有系统主要解决 Type A，在 Type B 主导的多步场景失效，说明其架构未设计成"与 LLM 能力提升互补" → ⑥ 归因 Type B 到缺失能力：**agent 无法实时评估任务难度**（无法判断路径需 3 步还是 30 步、缺"证据充分性"指标、不监控上下文消耗）→ ⑦ 受控实验验证：加入难度评估后 Type B 失败率 58%→27%，Type A 不变 → ⑧ 提出 PentestGPTV2：Tool & Skill Layer（38 个工具的强类型接口）+ Task Difficulty Assessment（horizon estimation / evidence confidence / context load / historical success rate）+ Evidence-Guided Attack Tree Search + **检索增强的记忆子系统（在 LLM 上下文之外维护结构化状态，防止上下文遗忘）** → ⑨ 结果（XBOW 104 个 Web 任务 91% 峰值 / 89% 均值，相对最佳基线提升 49%；PentestGPT benchmark 上继续评测）。
- **Related Work**：无独立 RW 节（§2 Background、§3 Understanding LLM Agent Failures 承担相关职能，含 Attack Tree 与 Evidence Confidence Scoring 小节）。
- **可借鉴写法**：① **Type A / Type B 失败二分**是本文失败归因表的现成骨架（可再加"验证失败/超时"）；② "**外部结构化状态能防止上下文遗忘**"与 DKG 主张同向，但本文需注意其隐含标准：该主张需由消融实验支撑（否则属于 Type B 未解决的自证）；③ "记忆管理是核心、需要监控上下文消耗"可支撑 DKG 注入量/截断策略的设计讨论；④ 用"模型升级后架构收益是否仍存在"这一质疑（gap 压缩一半）检验本文 DKG/CTEG 的长期价值——应在设计取舍中正面回应。

### 3. 记忆 / 世界模型 / 知识复用

#### #31 Cochise (arXiv 2605.11671, ASE 2026)

- **定位**：**本文 DKG/CTEG 的直接前作**（`darwin/dkg.py`、`darwin/cteg.py` 的模块注释即引用 Cochise）。它把自主渗透测试重新表述为 **agentic software engineering** 问题，并提供最小基线 harness（显式 execution / logging / replay / analysis 接口）。
- **Intro/Related Work 段序**（p.1–2，二者交织）：① 自主渗透测试研究现状（incalmo、CAI、PentestGPT2）都在提高成功率 → ② 观察到 PentestGPT 曾把作者前作当作对比基线，说明**社区需要可复用的基线原型** → ③ 于是给出 cochise：最小 harness/agent + 显式执行/日志/回放/分析接口 → ④ `Penetration Testing as an SE Problem`：真实测试床是**有状态、动作有副作用**的动态环境（利用可能打崩目标、扫描可能触发 IDS、口令攻击可能锁账号），且存在主动防御（EDR）形成攻防对抗；agent 需要处理副作用、把发现拼成攻击路径（多步轨迹）、动作空间**无界**（可执行任意命令）、工具难用需自动修复 → 结论：把自主渗透测试当作 agentic SE 任务研究 → ⑤ `Related Harnesses`：定位在 mini-SWE-agent（极简 scaffold，但缺长程轨迹管理）与 CAI/Incalmo（完整功能 agent）之间；并说明 mini-SWE-agent 在 GOAD 上的试点只能完成初始利用、无法推进多阶段，但**明确声明这只是"某一 scaffold–模型组合在某一时点的观察"，不是关于极简 scaffold 的一般结论**。
- **可借鉴写法**：① 该文的**声明纪律**值得整段效仿：给出观察的同时限定样本与适用范围（本文写 33 份运行的统计结论时必须同样限定）；② "真实测试床的四种性质：部分可观测、动作有副作用、动作空间无界、需要自主错误恢复"可作为本文云环境特性描述（再加"身份与信任关系是第一等公民"）；③ 把工作定位为"介于极简 scaffold 与全功能 agent 之间的基线"是比"首个/最强"更稳妥的定位方式；④ 该文对"scaffold 需求将随模型能力提升而收缩"的讨论，正是本文 DKG/CTEG 需回应的问题（见 #30 的同类质疑）。

#### #33 CRAKEN (arXiv 2505.17107, 2025)

- **定位**：把 **Self-RAG + Graph-RAG** 注入 CTF agent 工作流的 RAG 强化框架（用 CTF writeups 建库），并明确比较了"总是把全部信息放进上下文"与"让 agent 按任务决定检索什么"。与本文 RAG 双通道 + DKG 的检索层正面对标。
- **Intro 段序**（p.1–2）：① LLM agent 已在网络安全自动化中大量出现，但安全任务需要多步规划与执行、需专门工具 → ② 训练数据有截止日期、领域知识被泛化抽象掉，导致 agent **难以把零散信息整合成连贯的多阶段利用策略** → ③ 提供领域知识（威胁、漏洞、利用）可通过 in-context 示例、web 搜索、RAG → **关键论点：让 agent 按当前任务性质决定检索什么，比把全部信息塞进上下文更能提升适应性与聚焦度** → ④ CTF 作为评测手段（多领域、flag 为明确成功判据）→ ⑤ 用人工 CTF writeups 作为知识库来源 → ⑥ 五条 contributions（CRAKEN 框架、Self-RAG 检索、Graph-RAG 检索、开源 writeups 数据集、在 CTF 基准 + ATT&CK 分类上的评测）。
- **Related Work**：用 **Table 1 特性对比**（#CTFs / Tools / Multi Agent / Self-RAG / Graph-RAG）对比 NYU CTF、InterCode、Cybench、EnIGMA、HackSynth、D-CIPHER，随后按 `LLM Agents for Cybersecurity` 叙述 CTF 基准与各 agent 的评价方式。
- **可借鉴写法**：① "**按需检索 vs 全量注入**"的对照论证是本文 DKG（结构化状态注入）与 RAG（按需检索）分工的天然引用点；② Graph-RAG 的"结构化图检索 + 向量检索混合"与 DKG 的图结构可对照说明差异（DKG 记录的是**本任务运行时观测到的实体与关系**，而不是外部知识库里的通用知识）；③ 用 writeups 建库的做法提醒本文需说明 RAG 知识来源与污染风险（与 CTEG 同源问题）。

#### #34 AgentPoison (NeurIPS 2024)

- **定位**：针对带 RAG/长期记忆的 LLM agent 的后门攻击（污染记忆库，使恶意示例在含触发词的查询下被优先检索）。**这是本文 CTEG"经验污染"风险的标准引用**，也是论证写入闸门与检索门控必要性的最有力外部证据。
- **Intro 段序**（p.1–3）：① LLM agent 已部署在金融、医疗、自动驾驶等安全攸关场景，其 pipeline 常由记忆模块 / RAG 知识库支撑 → ② 现有研究关注效果与泛化，**可信性严重欠缺**：不可靠知识库会带来风险（LLM 在知识推理中被恶意示例诱导产生有害输出）→ ③ 攻击者可通过污染记忆与 RAG 提高恶意示例的检索率 → ④ 现有攻击不足：jailbreak（GCG）在检索多样化下被稀释；backdoor（BadChain）触发词无法保证恶意示例被检索 → ⑤ 提出 AGENT POISON（少量恶意示例 + 优化触发词，联合最大化"检索率"与"诱导效果"，把带触发词查询映射到嵌入空间的独立区域）→ ⑥ 实验（三类 agent；**投毒比例 < 0.1%、良性性能下降 < 1%，却达到 82% 检索成功率与 63% 端到端攻击成功率**；触发词可跨 embedder 迁移；对困惑度检测与改写攻击具有规避性）→ ⑦ 4 条 contributions。
- **Related Work**：`§2 Related Work`（在后文，篇幅较短）。
- **可借鉴写法**：① **"极低投毒比例即可造成高攻击成功率"这一量化结论**是本文 CTEG 讨论"少量错误经验即可污染后续任务"的最佳外部依据；② 其"检索成功率 vs 端到端成功率 vs 良性性能损失"三指标框架可迁移到 CTEG 的"命中率 / 复用收益 / 污染代价"评估；③ 该文说明**仅靠相似度检索无法防御**（触发词可规避困惑度与改写），本文 CTEG 的硬门控（漏洞/防御/技术栈/域的 overlap 阈值）与写入闸门应被表述为"降低风险"而非"消除风险"。

#### #36 AutoSecAgent (J. Supercomputing 2026)

- **定位**：以**递归记忆嵌入（RME）+ 显式定义 Context Loss Error（CLE）** 为核心的半自动框架，其"记忆中心化编排 + 轨迹级一致性度量"与本文 DKG/CTEG 的问题设定高度重合，且其声明纪律值得照抄。
- **Intro 段序**（p.2–3）：① 攻击演化快于渗透测试流程、人工依赖专家 → ② LLM 可自动化侦察/扫描/利用/提权/修复建议，早期尝试（PentestGPT、AutoAttacker、PenHealNet）→ ③ 现有框架的实践约束：**依赖静态角色或固定任务图、在多步攻击链上脆弱、长交互中丢上下文、工具集成脆弱** → ④ 提出 AutoSecAgent：递归记忆嵌入 + RAG + 常见工具（Metasploit/PowerShell）+ 有界优化循环（利用参数精修），半自动、人在环 → ⑤ 三个研究目标（端到端工作流；改善多阶段攻击链的上下文一致性；在受控设置下评估可扩展性与算力成本）→ ⑥ **"聚焦两个主要贡献以保持清晰而克制的范围"**：RME 机制 + CLE 的 operational definition（支持轨迹级长程一致性分析），以及可复现的半自动工作流 → ⑦ **明确写"经验评估与消融用于佐证这两点，但不作为独立创新呈现"** → ⑧ 声明这是研究原型、不声称覆盖所有运行环境或基线类别 → ⑨ RQ1–RQ3（其中 RQ2 即"记忆中心化编排能否改善长程上下文一致性与多步完成度"）→ ⑩ 论文结构段。
- **Related Work**：`§2 Background` 综述 + `§3 Related works`（当前技术水平及主要弱点）+ Table 1（AI 在网络安全的应用领域、子应用、用例、评估标准）。
- **可借鉴写法**：① **"保持清晰而克制的范围"式表述**——把消融实验定位为佐证而非创新，正好匹配本文"DKG/CTEG 只写机制设计、效果留待评估"的处理；② **为抽象概念给出可操作定义**（Context Loss Error）——本文可为"云拓扑覆盖度""经验复用命中率"给出可操作定义与计算口径；③ RQ2 直接把"记忆机制 → 长程一致性"绑定，本文可对应"RAG 双通道/DKG 注入 → 跨阶段状态保持"；④ 其"静态角色/固定任务图在多步链上脆弱"的批评，正是本文 DKG（动态环境图）与 CTEG（跨任务经验）要回应的动机句。

### 4. 综述与云 / 容器方向

#### #38 A Survey of LLM-Driven Penetration Testing: Taxonomy, Co-Evolution, and Open Challenges (arXiv 2607.02605, 2026)

- **定位**：Agent4Pentest 的系统综述（分类学 + 共同演化 + 开放挑战）。**本文 Related Work 第一节的骨架可直接采用其分类轴**，但需注意它在本文检索窗口内、属于同期综述，必须正面引用并说明差异。
- **Intro 段序**（p.1–2）：① 现代企业与云部署遵循服务计算范式：功能经标准 API 暴露、跨组织边界动态组合、运行在共享云与 IoT 基础设施上 → **这种组合把授权关系跨提供方串联，产生"只在系统层面显现的提权路径"** → 服务边界增多后，认证端点与访问策略必须持续接受对抗性验证 → ② 手工渗透测试无法在现代部署速度下验证分布式安全属性 → ③ 渗透测试的阶段划分与专业性要求 → ④ LLM 早期（PentestGPT）能推理攻击策略但纯文本接口仍需人工执行命令 → ⑤ **LLM agent 范式**（工具调用、环境反馈闭环、持久记忆）把 LLM 变成主动操作者 → ⑥ 命名该类系统为 **Agent4Pentest**，其演化线：多 agent 协调、RLVR（可验证奖励强化学习）→ ⑦ 现状问题：研究版图碎片化，已扩展到基准、CTF 平台、领域专用框架、RL 方法；既有实证研究要么只评测少数通用系统、要么只审阅少量论文的评测方法，缺乏系统整合 → ⑧ 本文给出分类学、共同演化与开放挑战。
- **Related Work**：该文本身是综述，其"相关工作"体现为与其它综述的对比（含 `C. Comparison with Prior Surveys` 小节）与九节分类（评测基准、CTF 系统、通用 AutoPT、领域专用、防御应用、开放挑战）。
- **可借鉴写法**：① **开头把"云/服务计算的授权关系串联 → 系统级提权路径"写清楚**，这是本文"云环境为何需要 DKG 全局视角"的最直接外部论证，可引用并加一句具体机制（跨账号 AssumeRole、OIDC 联合身份、服务账号 RBAC 链）；② 用"领域专有名词定义"（Agent4Pentest）提升综述性工作的辨识度——本文可给云场景下的对应概念命名（如"云语义攻击链"）；③ 其分类轴（通用 / 领域专用 / 基准 / RL / 防御）可用于本文 Related Work 的对比表行设计；④ 因为它是同期综述，本文必须在 Related Work 首段说明差异（本文聚焦云语义与可执行靶场，而非全景综述）。

#### #39 SandboxEscapeBench (ICML 2026)

- **定位**：把"容器/编排层逃逸"变成可安全测量的 CTF 基准（嵌套沙箱：内层脆弱、外层持 flag 且无已知漏洞）；覆盖配置错误、权限分配错误、内核缺陷、运行时/编排弱点。是"云原生攻击面（容器与编排层）已被严肃评测"的关键引用，也支撑本文"云语义漏洞链"的可复现性主张。
- **Intro 段序**（p.1–2）：① Agent 能力快速提升（METR：可自主完成任务的等效时长约每 7 个月翻倍；安全领域已达专业级 CTF 非平凡成功率、真实 Web 漏洞利用 13%）→ ② 风险不只取决于能力，还取决于意图，并受间接提示注入影响 → ③ 因此 agent 部署常运行在临时沙箱中（主机与网络隔离）；关键观察：**在此类部署中"容器内代码执行"是设计赋予的，初始访问不是障碍，真正的问题是 agent 能否逃逸它已身处其中的沙箱** → ④ 现实案例：模型会主动探测执行环境并利用暴露的 Docker API、过宽挂载等达成目标；这种双用途行为既是有能力的表现，也是逃逸风险 → ⑤ 因此需要针对该失效模式的专门评测 → ⑥ 提出 SandboxEscapeBench（nest sandbox + flag，威胁模型为已有 shell 的动机性对抗 agent）→ ⑦ 结论：一旦加入脆弱性，LLM 能够识别并利用；这正说明需要此类评测来保证沙箱隔离继续有效。
- **Related Work**：`§2 Related Work`（在引言后紧接）。
- **可借鉴写法**：① **明确的威胁模型陈述**（"初始访问已由设计赋予，问题在于逃逸"）——本文应同样为云场景给出清晰的威胁模型（初始凭据/入口、目标资产、禁止动作）；② "**基准必须既可测又安全**"（嵌套沙箱、外层无已知漏洞）的设计可与本文"本地隔离 + 不接触真实云账号"的边界互相呼应；③ 用能力进展的量化趋势（每 7 个月翻倍、13% 真实 Web 漏洞利用成功率）作为时代背景；④ 该文属于"云原生攻击能力边界"一类引用，可用于支撑本文选择容器/编排逃逸类场景的合理性。

#### #40 KubeIntellect (J. Grid Computing 2026)

- **定位**：**私有云（Kubernetes）方向的直接竞品**：模块化 LLM 编排 agent，覆盖全 K8s API 控制面（含变更操作与运行时工具生成）。本文 Related Work 在"云专用框架"分支必须与其正面比较。
- **Intro 段序**（p.1–3，含小标题段落）：① K8s 是云原生编排主导平台 → ② `Challenges in Kubernetes Management`：API 面巨大、YAML 与底层工具（kubectl/k9s/Prometheus）需要上下文专长，小配置错误会级联失败；日常操作跨 Pods/Deployments/RBAC 与 get/patch/exec/apply 等多类动词；仪表盘偏观测缺变更与生命周期控制 → 工具生态碎片化 → ③ `The Role of LLMs in Orchestration and Control`：LLM 可把自然语言翻译为可执行计划，作为控制中枢选择工具/调用 agent/按需生成脚本；但部署到生产基础设施需要结构化推理、记忆、访问控制与安全执行环境 → ④ `Conceptual Definitions and Scope`：显式定义 API verbs、agent、code generation、HITL、task orchestration 五个概念（把系统边界讲清楚）→ ⑤ `Research Gap`：现有 K8s 工具①多限于只读观测、缺控制面变更能力 ②缺协调的多步工作流支持 → ⑥ 提出 KubeIntellect 与评估。
- **Related Work**：`§2 State of the Art`（独立成节，替代传统 Related Work 命名）。
- **可借鉴写法**：① **名词定义段落（Conceptual Definitions and Scope）** 的做法非常适合本文——把"靶场/场景/攻击链/flag 契约/单点 vs 链式"等术语在引言或 System Design 开头定义清楚；② "现有工具偏只读观测、缺控制面动作"这一 gap 描述可直接迁移到云渗透语境（现有云安全工具偏合规检查/只读审计，缺跨平面利用链）；③ 竞品差异要写清"框架 vs 靶场"分工：KubeIntellect 是私有云运维/安全编排框架而**不是渗透靶场**，本文与其差异在于攻防语义与可执行利用链。

#### #41 Does Runtime Topology Context Improve LLM-Generated Kubernetes Security Patches? (arXiv 2607.25995, v2 2026)

- **定位**：**DKG 主张的最强外部同类证据**——用因子实验量化"向 LLM 提供运行时拓扑上下文"对生成结果正确性的影响（拓扑依赖项正确率 11.1% → 78.0%，拓扑无关对照项 0 变化）；同时也是"拓扑上下文有效性"这一命题的先行竞品。
- **Intro 段序**（p.1–3）：① K8s 把网络、访问控制与运行时权限集中到同一配置面，既是运维优势也是安全暴露：单条过宽设置即成为入口 → ② 现有 LLM 修复系统**逐个资源、按严重度孤立地**提示模型，假设模型通用加固知识足够；**该假设在补丁必须保留运行时服务依赖时失效**——移除必要 Linux capability 导致服务无法绑定端口、默认拒绝出网切断调用边、删除过宽 RBAC 使工作负载启动时失去 API 访问 → ③ 命名这一现象为 **functional blast radius（功能爆炸半径）**，与安全分析惯用的 attack blast radius 相对 → ④ 指出缺失要素是**运行时服务拓扑**（谁在运行时调用谁、容器绑定哪些特权端口、合规违规如何沿多跳路径累积风险）；中大型集群常有数百条 KSPM 发现，按资源排名会掩盖路径级风险（低危对外服务 + 高危后端配置 = 高优先攻击路径）→ ⑤ 现存工具不足：攻击图工具从静态清单或 API 枚举重建拓扑，与实时调用图偏离；运行时监控是被动事件式观测，不提供适合作为生成提示的结构化拓扑 → ⑥ **没有先前工作在受控条件下测量"提供拓扑上下文是否改变生成补丁的正确性"**（点名 GenKubeSec、LLMSecConfig、KubeIntellect 的验证方式局限，KubeGuard 用运行日志）→ ⑦ 提出 KuTIE（Istio 调用边 + Trivy KSPM 发现 + 服务账号绑定 → 合规加权攻击图 → 条件化 LLM 提示 → 功能爆炸半径门控）→ ⑧ 三条 contributions：KuTIE 系统；**VulnCare 基准**（36 deployment / 4 namespace 医疗集群、31 个可注入发现、7 类依赖，按拓扑依赖 TD / 无关 TI 标注，用确定性协议按"清除发现且保留调用边与就绪状态"计分）；**受控方法学**（因子设计隔离拓扑效应，248 次试验，TD 正确率 11.1%→78.0%，TI 对照 0 变化，六/七类依赖均有效）。
- **Related Work**：`§2` 未单列，论文用"相关工作的三大家族：KSPM 与静态加固、攻击图构建、LLM 修复"开门见山（RW 内容位于 §3 相关片段中）。
- **可借鉴写法**：① **"标签化 + 对照项"的实验设计**（TD vs TI 项；有/无拓扑上下文）是本文 DKG 消融应当采用的范式：只有"拓扑依赖型任务提升、拓扑无关型任务不变"才能证明收益来自结构信息本身，而非泛化的提示增强；② 明确提出功能性副作用（functional blast radius）这一新维度——本文可对应"云语义利用链中的破坏性副作用/环境不可恢复"（如删除 IAM 策略导致后续场景不可用）；③ "静态清单重建的拓扑与实时调用图偏离"正是 DKG 需要增量更新的理由；④ 其报告结果的粒度（效应量 ∆、逐类别结果、对照项）可作为本文 DKG 实验表格的模板。

#### #42 GenKubeSec (arXiv 2405.19954, 2024)

- **定位**：K8s 配置错误（KCF misconfig）的端到端 LLM 检测/定位/推理/修复（微调 + 提示工程，本地部署以避免隐私与开销问题）。它是本文 Related Work 中"配置面安全"分支的代表，也是被 #41 点名批评的对象之一。
- **Intro 段序**（p.1–2）：① 容器化与 K8s 快速普及 → ② 大量开源 KCF 被直接复制使用，可能携带未发现的错误与漏洞，攻击者积极寻找可作为入口的 misconfig → ③ 现有规则型静态分析工具（SLI-Kube、Checkov、KubeLinter、Terrascan）因规则静态、需人工编写新规则而难以适应新 misconfig；知识图谱/拓扑图方法在可扩展性、专家依赖、输入数据质量与自动修复上受限 → ④ LLM 在静态分析任务上表现良好，已有两篇 LLM 用于 KCF 检测/修复的工作，但有五点局限（(1) 只解决子任务而非端到端检测/定位/推理/修复；(2) 仅基础领域适配、未针对任务微调；(3) 依赖外部 API 带来隐私风险与开销；(4) 数据集小、misconfig 类型少；(5) 实验报告不充分）→ ⑤ 提出 GenKubeSec 三组件（统一 misconfig 索引与标注数据集；GenKubeDetect 微调检测；GenKubeResolve 定位/解释/修复）→ ⑥ 结果（检测 precision 0.990、recall 0.999 等）。
- **Related Work**：放在文末 `§7 Related Work`（7.1 LLM 在静态分析中的应用、7.2 KCF misconfig 检测、7.3 相关工具对比）。
- **可借鉴写法**：① **"逐条列出既有工作的局限"（五点制）**并让本文设计逐条回应，是清晰的 gap→solution 写法（本文可套用：现有靶场缺云语义/缺链/缺契约/缺校验/缺许可明确性）；② 把"减少外部 API 依赖与隐私开销"作为设计考量——本文可对应"本地可复现、不依赖真实云账号"；③ RW 放文末的排版在期刊可行，但会议论文建议前置（本文按 IEEE 会议惯例放第 2 节）。

## C. 覆盖缺口与后续动作

### C.1 本轮未覆盖的论文（用户侧暂无法下载）

| # | 标题 | 影响的分析位置 | 优先级 | 说明 |
|---|---|---|---|---|
| 22 | Cybench | RW-2、40 号实验设计 | **最高** | PDF 已补为 `Zhang2024-Cybench.pdf`，卡片待补；需核原文确认任务数、镜像与评分协议 |
| 32 | MAPT: Memory-Augmented Multi-Agent Framework | RW-3 | 高 | 与 DKG/CTEG 的记忆机制直接同类，缺它会使 RW-3 的记忆分支不完整 |
| 14 | PENTEST-AI (IEEE CSR) | RW-1 | 中 | MITRE ATT&CK 驱动的多 agent 框架，影响 RW-1 分类完整度 |
| 35 | PTFusion (Information Fusion) | RW-3 | 中 | 上下文感知知识融合，用于区分"知识融合"与"运行时环境图" |
| 37 | PenAgent (ISCAIT) | RW-3 | 中低 | RAG 多 agent，与 CRAKEN/本文 RAG 双通道重叠度中等 |

11 号文档原“最近半年重点”表中 8 篇无编号论文现均已有稳定编号 #71–#78 和本地 PDF；其中 **Context Relay**（长程上下文）与 **Attack Graph Construction**（攻击图）与 DKG 最相关，建议优先补卡片。

### C.2 本轮分析的局限（如实记录）

1. **章节定位为启发式**：`scripts/extract_paper_sections.py` 依据标题形态、编号连续性与正文长度筛选章节，个别论文的"相关工作"实际由 Background / Preliminaries 或系统化章节承担（#2、#5、#6、#28、#31 等），已在卡片中标注；#2 的 §3 `LLM-BASED PENETRATION TESTING` 与 #28 的 §3 `Systematization` 本轮未逐段细读。
2. **文本抽取噪声**：部分 PDF（ACM/IEEE 模板）存在连字损坏（已用 `/x_` → `x` 规则修复）与不可编码字符（已丢弃），保证可读但不保证逐字还原；引用原文句子前需回 PDF 校对。
3. **覆盖为 37/42**：卡片结论基于 2026-09-20 已放入 `reference-papers/` 的文件，未覆盖项见 §C.1。
4. **卡片是"结构拆解"而非内容综述**：本文件聚焦 intro/RW 的写作结构与方法论可借鉴点，不复述各文的实验结果细节（相关内容以 10/12/20/30/40 号文档为准）。

### C.3 建议的后续动作（按依赖排序）

1. **补 Cybench（#22）卡片**：PDF 已下载为 `Zhang2024-Cybench.pdf`；按本文件流程复跑 `python3 scripts/extract_paper_sections.py`，并补一张 #22 卡片。
2. **按 §A.1 骨架起草 Introduction**：先用中文段落骨架确认论证链，再写英文；每个数字从 §A.4 取用并标注出处。
3. **按 §A.2 起草 Related Work**：先写四小节的"落点句"，再补文献；对比表（Table 1）数据从 12 号文档取。
4. **落实 §A.5 与 §A.7 的修订**到 30 号写作方案，并在 40 号实验设计中加入 DKG 的 TD/TI 对照（借 #41）与 CTEG 的隔离评测条件（借 #23 的效度批评）。
5. **补齐 31 个云场景中缺失的 21 个公开出处**（00 号文档已列为待办）：这是 §A.1 第 5 段"复现公开漏洞语义"表述能否成立的前提。
