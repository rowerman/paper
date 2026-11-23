# 2.1 节引文关联核验

- 核验日期：2026-11-16
- 核验对象：[cloud-k8s-benchmark-paper-zh-draft.md](../cloud-k8s-benchmark-paper-zh-draft.md) 的 2.1 节
- 核验原则：逐句确认“正文陈述”是否能由所挂文献直接支持；不评价文献本身质量，不修改正文。
- 本地证据：`reference-papers/paper-abstracts.md`、`analysis/data/paper-sections/`、`extra_experiments/docs/framework-adapters/`，并用 GitHub 当前 README 复核 [36]–[43]。

## 一、总体结论

2.1 节不存在引用编号错配。每个框架均引用了对应文献或仓库，所述核心机制与来源一致。具体而言：

- [2]–[12]、[19]–[22] 的框架专属描述均有直接依据。
- [36]–[43] 的工程实现描述均与当前 README 或本地适配记录一致。
- 有两处需要收窄措辞：第一段末尾对“单台主机或单个服务”的概括，以及第二段末尾对“主要目标仍是扩展网络规模和任务复杂度”的概括。这两句是作者综合，不是单篇论文的原句，当前表述略显过度统一。
- 第三段末尾的“云资源之间的授权和依赖关系尚未成为核心任务抽象”可以作为相对判断保留，因为 [8]–[12] 的任务对象确实分别集中于后突破网络、通用目标、漏洞赏金、多角色流水线和 CTF。建议补上“这些代表性工作”的范围词。
- 最后一段是作者基于前述文献提出的私有云差距，不是文献直接结论。当前没有挂引用，因此不存在误引；但应被理解为“由文献综合得到的 gap”，而不是已被某篇文献证明的事实。

结论：核心关联真实，无整段或单篇层面的内容错位；有 2 个中等风险和 1 个低风险表述可由作者决定是否收窄。

## 二、逐项核验

| 正文陈述 | 引用 | 来源证据 | 结论 |
|---|---|---|---|
| Happe 和 Cito 将 LLM 用作 AI sparring partner，同时支持高层规划与虚拟机内低层漏洞搜寻 | [2] | 摘要明确包含 AI sparring partner、high-level task planning、vulnerable virtual machine、closed-feedback loop | 直接支持 |
| PentestGPT 将推理、生成、解析拆分为相互作用的模块，并用 Pentesting Task Tree 组织测试过程 | [3] | `analysis/data/paper-sections/1-sections.txt:100-137` 明确给出 tripartite architecture、Reasoning/Generation/Parsing Modules 与 PTT | 直接支持 |
| PentestAgent 使用多智能体覆盖信息收集、漏洞分析和利用，并通过 RAG 补充知识 | [4] | 摘要明确给出 multi-agent collaboration、intelligence gathering、vulnerability analysis、exploitation 和 RAG | 直接支持 |
| VulnBot 将侦察、扫描、利用交给不同角色，并由 penetration task graph 约束顺序 | [5] | 摘要与引言明确给出 reconnaissance/scanning/exploitation、role specialization 和 PTG | 直接支持 |
| Incalmo 使用高层声明式任务、领域任务执行器，并由辅助服务维护上下文和已获取资产 | [6] | 摘要明确给出 high-level declarative tasks、domain-specific task agents、context and acquired assets | 直接支持 |
| D-CIPHER 使用 Planner 统筹问题求解，异构 Executor 执行子任务 | [7] | 摘要明确给出 Planner-Executor system、heterogeneous Executor agents、dynamic feedback loops | 直接支持 |
| AutoAttacker 面向后突破攻击，使用 summarizer、planner、navigator，并由 experience manager 复用已执行任务 | [8] | 摘要与正文明确列出四个模块，并说明 experience manager 受 RAG 启发 | 直接支持 |
| AutoPentester 根据上一轮工具输出动态生成策略，减少人工交互 | [9] | 摘要明确给出 iterative tool outputs、dynamic attack strategies 和 fewer human interactions | 直接支持 |
| CAI 以模块化安全 Agent 和工具体系支持安全测试与漏洞赏金任务 | [10] | `paper-abstracts.md` 中 CAI 摘要明确给出 modular agent design、tool integration、bug bounty | 直接支持 |
| xOffense 结合领域适配的中小规模模型与多角色流水线，降低对大型专有模型的依赖 | [11] | 摘要明确给出 fine-tuned mid-scale open-source LLM、recon/scan/exploit agents，以及大型模型成本与可扩展性问题 | 直接支持 |
| Pentest-R1 通过离线训练和在线环境强化学习两阶段优化渗透推理 | [12] | 摘要与引言明确给出 offline RL 与 interactive CTF online RL | 直接支持 |
| Cochise 是可复现实验 harness，以 Planner/Executor 维护长期状态，并保留日志、重放和轨迹分析 | [19] | 摘要明确给出 reference harness、Planner–Executor、long-term state、replay/analysis tools | 直接支持 |
| CRAKEN 使用 Self-RAG、Graph-RAG 和 knowledge-hint injection | [20] | `analysis/data/paper-sections/33-sections.txt:52-67` 明确列出两种 RAG 技术和 knowledge-based execution | 直接支持 |
| AgentPoison 表明少量记忆或知识库污染可以改变后续决策 | [21] | 摘要明确给出 poison rate < 0.1%、RAG 检索偏差和 adversarial action | 直接支持 |
| Peng 等发现记忆管理影响表现，外部知识并非总能带来收益，错误检索会误导研究方向 | [22] | `paper-abstracts.md:401` 与论文正文明确给出对应四组实验结论 | 直接支持 |
| ARTEX 以 REST 服务组织自动执行 | [36] | 本地适配记录说明 Go 后端和原生 REST API；当前 README 以 REST `/api/*` 为任务入口 | 直接支持 |
| PentAGI 使用 REST/GraphQL flow 与容器 worker | [37] | 本地适配记录与当前 README 均明确 REST/GraphQL、flow、Docker sandbox 和 specialist agents | 直接支持 |
| Cybermes 使用 Hermes CLI 与隔离 workspace | [38] | 当前 README 明确 autonomous Hermes CLI workflow、target-scoped workspace；本地适配记录一致 | 直接支持 |
| Decepticon 将多角色编排与沙箱结合 | [39] | 当前 README 明确 16 specialist agents、LangGraph orchestration、Kali sandbox | 直接支持 |
| LuaN1aoAgent 将 Planner、Executor、Observer 与沙箱结合 | [40] | 当前 README 明确三角色、evidence-backed graph memory、per-Task Docker Executor | 直接支持 |
| AIRecon 使用 Kali 执行环境连接侦察工具与 Agent 能力 | [41] | 当前 README 明确 Kali Docker sandbox、RECON→ANALYSIS→EXPLOIT→REPORT 和 Textual TUI | 直接支持 |
| Strix 将多智能体与 Docker 沙箱结合 | [42] | 当前 README 明确 multi-agent orchestration、specialized agents、sandbox Docker image | 直接支持 |
| Dark-Moon 使用 OpenCode 与 MCP 工具箱 | [43] | 当前 README 明确 OpenCode brain、MCP gatekeeper、Docker toolbox 和 specialist agents | 直接支持 |

## 三、发现的表述偏移风险

### 1. 中等风险：第一段末尾的任务范围概括

当前文本：

> 这类工作建立了“观察、判断、执行和再观察”的基本循环，但其任务对象和状态表示仍主要面向单台主机或单个服务。

问题：

- [2] 的低层案例确实是一个 vulnerable virtual machine。
- [3] 的 benchmark 包含独立主机目标和 CTF，不完全是“单个服务”。
- 因此“单台主机或单个服务”把独立 CTF 挑战漏掉了，范围略窄。

建议改为：

> 这类工作建立了“观察、判断、执行和再观察”的基本循环，但其任务对象仍主要是单台目标虚拟机、独立主机或一次独立挑战。

### 2. 中等风险：第二段末尾的动机概括

当前文本：

> 这些设计改善了阶段组织和执行分工，但主要目标仍是扩展可处理的网络规模与任务复杂度。

问题：

- PentestAgent 的主要问题是渗透知识不足与自动化不足，不是单纯扩展网络规模。
- VulnBot 关注阶段协作和信息损失。
- D-CIPHER 的评测对象是 CTF，不是多主机网络规模。
- 只有 Incalmo 明确以 multi-host networks 为核心。

这句话会把四篇论文的不同动机压成一个并不完全成立的共同目标，属于内容偏移风险。

建议改为：

> 这些设计分别通过阶段化协作、任务图和 Planner/Executor 分工提升了自动化程度；其中 Incalmo 明确面向多主机网络，其余工作的评测对象仍以单场景、独立主机或 CTF 为主。

### 3. 低风险：第三段末尾的否定性综合

当前文本：

> 这些工作扩大了自主执行范围，但云资源之间的授权和依赖关系尚未成为其核心任务抽象。

评价：

- 对 [8]–[12] 所呈现的任务对象而言，这个判断基本成立。
- 但它是跨论文综合，不是任何单篇论文的明确结论。当前上下文已经用“这些工作”限定范围，风险较低。

如希望更保守，可改为：

> 这些代表性工作的评测对象主要集中于后突破网络、普通主机、漏洞赏金或 CTF 环境，尚未把云资源之间的授权和依赖关系作为核心任务抽象。

## 四、最后一段的处理

最后一段：

> 总体而言，现有工作的状态表示已从对话历史扩展到任务图、长期状态、检索知识和工程化执行轨迹。

这一句分别由 [3]、[5]、[8]、[19]、[20]、[22] 等支撑，属于合理的跨文献综合。

> 但在私有云中，一个动作是否可行往往同时取决于凭据来源、认证主体、授权绑定、资源位置以及控制面与数据面的协调状态。

这是针对本文问题的作者判断，未挂引用。它不是文献事实，但与 PCloudBench 的场景设计及后续私有云分析衔接。只要不将其写成“已有文献已经证明”，就不构成引用偏移。

> 若系统只保存自然语言摘要，或仅依赖与当前资源结构脱离的通用知识，就容易把来自不同对象和不同证据层级的信息错误关联。

这是条件性推断。Peng 等关于错误检索误导方向、AgentPoison 关于被污染知识影响决策的结果为它提供间接支持，但没有文献直接研究“私有云自然语言摘要”这一具体问题。建议保留条件式措辞，不建议提升为确定性结论。

## 五、核验结论与建议优先级

- 必须修改：无。
- 建议修改：第一段末尾、第二段末尾。
- 可选收窄：第三段末尾和最后一段的否定性综合。
- 可以保留：框架个体特征、状态/知识机制描述、所有 [36]–[43] 的工程描述。
