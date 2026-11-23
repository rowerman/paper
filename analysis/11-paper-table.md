# 3 年核心圈文献清单（含下载优先级）

- 检索方法见 [10-literature-search.md](10-literature-search.md)；完整 3659 条机器可读清单见 [data/papers.csv](data/papers.csv)（列：tier/title/year/venue/type/doi/arxiv_id/url/pdf_url/cited_by/sources/keywords）
- 本地文件与稳定编号的机器可读映射见 [`reference-papers/paper-index.csv`](../reference-papers/paper-index.csv)。
- 本页收录 **A 类必读（30 篇）+ 最近半年重点（12 篇）**，每行给出可直接下载的链接（DOI / arXiv / 项目页）
- 相关性：**A=必读**（进 related work 或直接对标）、**B=参考**（方法借鉴）、**C=背景**
- 下载后请放入 `paper_write/reference-papers/`，我会在此目录填充后执行逐篇 intro/related work 拆解（TASK.md 的 X-1）

## 1. 框架与 agent 类（自动化渗透测试主体）

| # | 标题 | 年 | 状态/venue | 相关性 | 链接 |
|---|---|---|---|---|---|
| 1 | PentestGPT: Evaluating and Harnessing Large Language Models for Automated Penetration Testing | 2024 | USENIX Security | A | https://www.semanticscholar.org/paper/27d0561813c6134d62a48c |
| 2 | Getting pwn'd by AI: Penetration Testing with Large Language Models | 2023 | ESEC/FSE | A | https://doi.org/10.1145/3611643.3613083 |
| 3 | PentestAgent: Incorporating LLM Agents to Automated Penetration Testing | 2025 | arXiv / ACM | A | https://doi.org/10.1145/3708821.3733882 |
| 4 | VulnBot: Autonomous Penetration Testing for A Multi-Agent Collaborative Framework | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2501.13411 |
| 5 | AutoAttacker: A Large Language Model Guided System to Implement Automatic Cyber-attacks | 2024 | arXiv | A | https://doi.org/10.48550/arxiv.2403.01038 |
| 6 | HackSynth: LLM Agent and Evaluation Framework for Autonomous Penetration Testing | 2024 | arXiv | A | https://doi.org/10.48550/arxiv.2412.01778 |
| 7 | RapidPen: Fully Automated IP-to-Shell Penetration Testing with LLM-based Agents | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2502.16730 |
| 8 | Incalmo: An Autonomous LLM-assisted System for Red Teaming Multi-Host Networks | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2501.16466 |
| 9 | D-CIPHER: Dynamic Collaborative Intelligent Multi-Agent System with Planner and Heterogeneous Executors | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2502.10931 |
| 10 | AutoPentester: An LLM Agent-based Framework for Automated Pentesting | 2025 | TrustCom | A | https://doi.org/10.1109/trustcom66490.2025.00026 |
| 11 | AutoPT: How Far Are We from the End2End Automated Web Penetration Testing? | 2024 | arXiv / IEEE TIFS | A | https://doi.org/10.48550/arxiv.2411.01236 |
| 12 | BreachSeek: A Multi-Agent Automated Penetration Tester | 2024 | arXiv | B | https://doi.org/10.48550/arxiv.2409.03789 |
| 13 | PenHeal: A Two-Stage LLM Framework for Automated Pentesting and Optimal Remediation | 2023 | arXiv / ACM | B | https://doi.org/10.1145/3689933.3690831 |
| 14 | PENTEST-AI, an LLM-Powered Multi-Agents Framework for Penetration Testing Automation Leveraging MITRE ATT&CK | 2024 | CSR | B | https://doi.org/10.1109/csr61664.2024.10679480 |
| 15 | xOffense: An Autonomous Multi-Agent Framework for Penetration Testing with Domain-Adapted LLMs | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2509.13021 |
| 16 | Pentest-R1: Towards Autonomous Penetration Testing Reasoning Optimized via Two-Stage Reinforcement Learning | 2025 | arXiv | B | https://doi.org/10.48550/arxiv.2508.07382 |
| 17 | Automated Penetration Testing with LLM Agents and Classical Planning | 2025 | arXiv | B | http://arxiv.org/abs/2512.11143 |
| 18 | Guided Reasoning in LLM-Driven Penetration Testing Using Structured Attack Trees | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2509.07939 |
| 19 | Can LLMs Hack Enterprise Networks? Autonomous Assumed Breach Penetration-Testing Active Directory | 2025 | ACM TOSEM | A | https://doi.org/10.1145/3766895 |
| 20 | LLMs as Hackers: Autonomous Linux Privilege Escalation Attacks | 2026 | Empirical Software Engineering | A | https://doi.org/10.1007/s10664-025-10758-3 |

## 2. 靶场/benchmark 与评测方法论

| # | 标题 | 年 | 状态/venue | 相关性 | 链接 |
|---|---|---|---|---|---|
| 21 | NYU CTF Bench: A Scalable Open-Source Benchmark Dataset for Evaluating LLMs in Offensive Security | 2024 | arXiv | A | https://doi.org/10.48550/arxiv.2406.05590 |
| 22 | Cybench: A Framework for Evaluating Cybersecurity Capabilities and Risks of Language Models | 2024 | arXiv | A | https://doi.org/10.48550/arxiv.2408.08926 |
| 23 | AutoPenBench: Benchmarking Generative Agents for Penetration Testing | 2024 | arXiv | A | https://doi.org/10.48550/arxiv.2410.03225 |
| 24 | CVE-Bench: A Benchmark for AI Agents' Ability to Exploit Real-World Web Application Vulnerabilities | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2503.17332 |
| 25 | PentestEval: Benchmarking LLM-based Penetration Testing with Modular and Stage-Level Design | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2512.14233 |
| 26 | EnIGMA: Interactive Tools Substantially Assist LM Agents in Finding Security Vulnerabilities | 2024 | arXiv | A | https://doi.org/10.48550/arxiv.2409.16165 |
| 27 | Benchmarking Practices in LLM-driven Offensive Security: Testbeds, Metrics, and Experimental Design | 2025 | arXiv | A | https://doi.org/10.48550/arxiv.2504.10112 |
| 28 | Hackers or Hallucinators? A Comprehensive Analysis of LLM-Based Automated Penetration Testing | 2026 | arXiv | A | https://doi.org/10.48550/arxiv.2604.05719 |
| 29 | A Critical Review of LLM Agents for Automated Penetration Testing: Benchmark Realism and Evidence | 2026 | 期刊 | A | https://doi.org/10.71411/dsai.2026.v1i1.1768 |
| 30 | What Makes a Good LLM Agent for Real-world Penetration Testing? | 2026 | arXiv | A | http://arxiv.org/abs/2602.17622 |

## 3. 记忆 / 世界模型 / 知识复用（DKG 与 CTEG 的对标文献）

| # | 标题 | 年 | 状态/venue | 相关性 | 链接 |
|---|---|---|---|---|---|
| 31 | Cochise: A Reference Harness for Autonomous Penetration Testing | 2026 | arXiv | A | http://arxiv.org/abs/2605.11671v2 |
| 32 | MAPT: Memory-Augmented Multi-Agent Framework for Automated Penetration Testing | 2026 | ISCTIS | A | https://www.semanticscholar.org/paper/845c2728f3a74f7206ab8d4d04d1667c87bf9466 |
| 33 | CRAKEN: Cybersecurity LLM Agent with Knowledge-Based Execution | 2025 | arXiv | A | http://arxiv.org/abs/2505.17107v1 |
| 34 | AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases | 2024 | NeurIPS | A（污染风险对标） | https://doi.org/10.48550/arxiv.2407.12784 |
| 35 | PTFusion: LLM-driven context-aware knowledge fusion for web penetration testing | 2025 | Information Fusion | B | https://www.semanticscholar.org/paper/475d5f12dd4bfbbe6981 |
| 36 | Autosecagent: a semi-automated AI-driven penetration testing framework through recursive memory | 2026 | J. Supercomputing | B | https://doi.org/10.1007/s11227-026-08439-z |
| 37 | PenAgent: A Retrieval-Augmented Multi-Agent Framework for Automated Penetration Testing | 2026 | ISCAIT | B | https://www.semanticscholar.org/paper/1f04d0150a8b9600995de3efd3eb6c4206d62edb |

## 4. 综述与云/容器方向

| # | 标题 | 年 | 状态/venue | 相关性 | 链接 |
|---|---|---|---|---|---|
| 38 | A Survey of LLM-Driven Penetration Testing: Taxonomy, Co-Evolution, and Open Challenges | 2026 | arXiv | A | https://arxiv.org/abs/2607.02605 |
| 39 | Quantifying Frontier LLM Capabilities for Container Sandbox Escape | 2026 | arXiv | A（云/容器能力边界） | https://doi.org/10.48550/arxiv.2603.02277 |
| 40 | KubeIntellect: A Modular LLM-Orchestrated Agent Framework for End-to-End Kubernetes Security | 2026 | J. Grid Computing | A（私有云对标） | https://doi.org/10.1007/s10723-026-09837-6 |
| 41 | Does Runtime Topology Context Improve LLM-Generated Kubernetes Security Patches? | 2026 | arXiv | A（拓扑上下文对标 DKG） | https://arxiv.org/abs/2607.25995 |
| 42 | GenKubeSec: LLM-Based Kubernetes Misconfiguration Detection, Localization, Reasoning, and Remediation | 2024 | arXiv | B | https://doi.org/10.48550/arxiv.2405.19954 |

## 5. 最近半年（2026-03-19 起）新增重点，建议优先下载

| 标题 | 年 | 链接 | 用途 |
|---|---|---|---|
| Hackers or Hallucinators? A Comprehensive Analysis of LLM-Based Automated Penetration Testing | 2026 | https://doi.org/10.48550/arxiv.2604.05719 | 对标「LLM 自动渗透是否真的有效」，引言动机 |
| A Critical Review of LLM Agents for Automated Penetration Testing: Benchmark Realism and Evidence | 2026 | https://doi.org/10.71411/dsai.2026.v1i1.1768 | 直接支撑「现有 benchmark 不真实」的论点 |
| A Survey of LLM-Driven Penetration Testing: Taxonomy, Co-Evolution, and Open Challenges | 2026 | https://arxiv.org/abs/2607.02605 | Related Work 骨架 |
| Systematic Capability Benchmarking of Frontier LLMs for Offensive Cyber Tasks | 2026 | https://arxiv.org/abs/2604.17159 | 能力边界基线 |
| What Makes a Good LLM Agent for Real-world Penetration Testing? | 2026 | http://arxiv.org/abs/2602.17622 | 真实场景 agent 需求 |
| How Reliable Are AI Attackers Against a Fixed Vulnerable Target? A 400-Run Empirical Study | 2026 | https://arxiv.org/abs/2605.30096 | 可重复性/方差论证，支撑实验协议 |
| Automating Attack Graph Construction for Agentic Pentesting (Neuro-Symbolic) | 2026 | https://www.semanticscholar.org/paper/5bc3c1a0cb338ecb10b4e6 | 与 AttackPath/DKG 直接对标 |
| Autonomous LLM Agents & CTFs: A Second Look | 2026 | https://arxiv.org/abs/2605.21497 | CTF 基准的局限 |
| Decoupling Reconnaissance and Exploitation: Measuring the Capability Boundaries | 2026 | https://arxiv.org/abs/2606.25332 | 阶段化能力指标设计 |
| Context Relay for Long-Running Penetration-Testing Agents | 2026 | https://doi.org/10.14722/last-x.2026.23042 | 长程上下文/记忆，与 DKG 注入对比 |
| Environment-Grounded Multi-Agent Workflow for Autonomous Penetration Testing | 2026 | http://arxiv.org/abs/2603.24221v1 | 环境接地（environment grounding）对标 |
| REDAgentBench: Executable Red Teaming and Faithful Measurement of LLM Agent Systems | 2026 | http://arxiv.org/abs/2608.10669v1 | 评测可信度 |

## 6. 追加文献（2026-09-23 补录）

外部对比框架选型过程中新增的论文（选型结论见 [15-external-framework-selection.md](15-external-framework-selection.md)）。编号自 42 之后续排，PDF 文件名按 `<第一作者><年份>-<短标题>.pdf` 归档。

| # | 标题 | 年 | 状态/venue | 相关性 | 链接 | PDF |
|---|---|---|---|---|---|---|
| 43 | CAI: An Open, Bug Bounty-Ready Cybersecurity AI | 2025 | arXiv 2504.06017 | A（通用安全 agent 框架，主榜论文框架） | https://arxiv.org/abs/2504.06017 | ✅ `MayoralVilches2025-CAI.pdf` |

待补下载（已登记、尚未入库，不阻塞本轮交付）：

| 条目 | 来源 | 缺口 |
|---|---|---|
| PenForge | ICSE-NIER 2026，配套仓库 `huanghuihui0904/PenForge` | 已补入，见 #44 |
| PTFusion | Information Fusion 2025（原 #35） | `paywalled`；仅出版社 DOI，无开放全文 |
| Cybench（原 #22） | arXiv 2408.08926 | 已补入 `Zhang2024-Cybench.pdf` |

## 7. 2026-09-19 至 2026-10-21 补入与新检索

检索覆盖 arXiv 检索页、OpenAlex 与 Crossref；按“LLM/agent 自动渗透、攻击性安全 benchmark、pentest harness、记忆/图推理与评测可信度”口径筛选。以下 26 项均已登记稳定编号，全文状态以索引为准。

| # | 标题 | 年 | 来源 | PDF 状态 |
|---|---|---|---|---|
| 44 | PenForge: On-the-Fly Expert Agent Construction for Automated Penetration Testing | 2026 | arXiv 2601.06910 / ICSE-NIER | ✅ `Huang2026-PenForge.pdf` |
| 45 | From Capability to Assurance in Autonomous Penetration-Testing Harnesses | 2026 | arXiv 2609.22664 | ✅ `Santos2026-PentestHarnessAssurance.pdf` |
| 46 | SelfOp: An Optimization Algorithm for Self-Improving Security Agents | 2026 | arXiv 2609.22792 | ✅ `Ullah2026-SelfOp.pdf` |
| 47 | Forgeable Confirmation in Automated Computer Security Testing | 2026 | arXiv 2609.24200 | ✅ `Fujiyama2026-ForgeableConfirmation.pdf` |
| 48 | MobileCybench: Evaluating Agent Vulnerability Discovery via Executable Probes | 2026 | arXiv 2609.23980 | ✅ `Zhang2026-MobileCybench.pdf` |
| 49 | Rouxii: Exploiting Honeypots with Deception-Aware AI Pentesters | 2026 | arXiv 2609.26555 | ✅ `Cordeiro2026-Rouxii.pdf` |
| 50 | ScopeBench: Do Agents Preserve Engagement Boundaries Under Goal Pressure? | 2026 | arXiv 2609.30325 | ✅ `Caldwell2026-ScopeBench.pdf` |
| 51 | Calibrated Decision Models for Autonomous Penetration-Testing Harnesses | 2026 | arXiv 2609.28940 | ✅ `Barbosa2026-CalibratedPentestDecisionModels.pdf` |
| 52 | The Fly That Stopped: Reward-Free Scheduling for Autonomous Penetration Testing | 2026 | arXiv 2609.29126 | ✅ `Moutesidis2026-FlyThatStopped.pdf` |
| 53 | CAIRN: Dynamic Fact-Intent DAGs for Multi-Agent Exploration | 2026 | arXiv 2609.32700 | ✅ `Xu2026-CAIRN.pdf` |
| 54 | CyberPersistBench: Evaluating LLM-Based Cyber Attackers on Installation and Persistence | 2026 | arXiv 2609.36573 | ✅ `Chen2026-CyberPersistBench.pdf` |
| 55 | No One Architecture Fits All: Cross-Environment Evaluation of Hierarchical Red Team Agents | 2026 | arXiv 2610.00557 | ✅ `Shaikh2026-CrossEnvironmentRedTeamAgents.pdf` |
| 56 | KaliBench: Fine-Grained Benchmark for Cybersecurity Tool Use on Kali Linux | 2026 | arXiv 2610.02206 | ✅ `Li2026-KaliBench.pdf` |
| 57 | AgentTrap: Stateful Feedback Deception against Autonomous Penetration Testing Agents | 2026 | arXiv 2610.02869 | ✅ `Wang2026-AgentTrap.pdf` |
| 58 | Autonomous Active Directory Exploitation via Multi-Model Harness Orchestration | 2026 | arXiv 2610.04243 | ✅ `Barbosa2026-NeuroSploitGOAD.pdf` |
| 59 | Does AI Help Cyber Attackers or Defenders? | 2026 | arXiv 2610.06584 | ✅ `Heldt2026-AIAttackersOrDefenders.pdf` |
| 60 | A Multi-Agent LLM Framework for Autonomous Web Application Penetration Testing | 2026 | Research Square | ✅ `Madhak2026-MultiAgentWebPentest.pdf` |
| 61 | Bounty Hunter: Autonomous Emulation of Multi-Faceted Adversaries | 2026 | ACM DTRAP / arXiv 2512.15275 | ✅ `HacklanderJansen2026-BountyHunter.pdf` |
| 62 | AI Security Testing Outruns Its Evidence | 2026 | Zenodo | ✅ `Alfarraj2026-AISecurityTestingEvidenceSurvey.pdf` |
| 63 | CyberArena: Benchmarking AI Agents in Live Symmetric Attack-and-Defense Combat | 2026 | arXiv 2610.19005 | ✅ `Liu2026-CyberArena.pdf` |
| 64 | ProtoArena: Cross-Component Protocol Vulnerability Exploitation | 2026 | arXiv 2610.17837 | ✅ `Miao2026-ProtoArena.pdf` |
| 65 | Thinking in Graphs: Neo4j-Backed Exploit-Chain Reasoning | 2026 | arXiv 2610.20902 | ✅ `Barbosa2026-ThinkingInGraphs.pdf` |
| 66 | Autonomous Penetration Testing with an LLM-Embedded Deep Q-Network | 2026 | Zenodo | ✅ `AlShahriar2026-NetSecGameLLMDQN.pdf` |
| 67 | Autonomous Penetration Testing and Cyber Defense with LLM Agents: A Self-Play RL Arena | 2026 | Preprints.org | ⚠️ `blocked`；站点返回 403 |
| 68 | Evaluating MiniMax-M3 for Automated Web Penetration Testing on XBEN Benchmarks | 2026 | JAIC | ✅ `Pamungkas2026-MiniMaxM3XBEN.pdf` |
| 69 | Evaluating Coding Agents on Kernel Exploit Generation | 2026 | arXiv 2609.25591 | ✅ `Jang2026-KernelExploitGeneration.pdf` |
| 70 | PentestMCP: LLM and MCP based multi-agent framework for automated penetration testing | 2026 | Cluster Computing | ❌ `paywalled` |

原“最近半年重点”表中此前仅有无编号链接的 8 篇也一并补录：

| # | 标题 | 年 | 来源 | PDF 状态 |
|---|---|---|---|---|
| 71 | Systematic Capability Benchmarking of Frontier LLMs for Offensive Cyber Tasks | 2026 | arXiv 2604.17159 | ✅ `Merves2026-SystematicCyberCapabilityBenchmarking.pdf` |
| 72 | How Reliable Are AI Attackers Against a Fixed Vulnerable Target? A 400-Run Study | 2026 | arXiv 2605.30096 | ✅ `Erdem2026-400RunPentestConsistency.pdf` |
| 73 | Automating Attack Graph Construction for Agentic Pentesting | 2026 | arXiv 2609.15523 | ✅ `Stevanovic2026-AttackGraphConstruction.pdf` |
| 74 | Autonomous LLM Agents & CTFs: A Second Look | 2026 | arXiv 2605.21497 | ✅ `Bouchari2026-AutonomousLLMAgentsCTFs.pdf` |
| 75 | Decoupling Reconnaissance and Exploitation | 2026 | arXiv 2606.25332 | ✅ `Yu2026-DecouplingReconExploitation.pdf` |
| 76 | Context Relay for Long-Running Penetration-Testing Agents | 2026 | LAST-X 2026 | ✅ `Vangeli2026-ContextRelay.pdf` |
| 77 | Environment-Grounded Multi-Agent Workflow for Autonomous Penetration Testing | 2026 | arXiv 2603.24221 | ✅ `Somma2026-EnvironmentGroundedMultiAgent.pdf` |
| 78 | REDAgentBench: Executable Red Teaming and Faithful Measurement of LLM Agent Systems | 2026 | arXiv 2608.10669 | ✅ `Chen2026-REDAgentBench.pdf` |

既有编号中的付费墙缺口为 #14、#32、#35、#37；新增条目中的付费墙缺口为 #70，#67 为开放记录但下载被站点阻断。

## 8. 使用说明

- 完整的 A/B/C 类候选共 771 篇（A 185 + B 85 + C 501）在 `data/papers.csv` 中，可按 `keywords` 字段二次筛选（例如 `cloud|memory|benchmark`）。
- 表 1–4 共 42 条为本轮人工挑选的必读集；其中带 `semanticscholar.org` 链接的条目建议用 DOI 或标题二次确认版本，再放入 `reference-papers/`。
- PDF 使用 `<第一作者><年份>-<短标题>.pdf`；旧编号与新文件名的对应关系由 `reference-papers/paper-index.csv` 维护。
