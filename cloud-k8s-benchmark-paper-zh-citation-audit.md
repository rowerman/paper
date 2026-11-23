# PCloudBench 中文文稿引用核验报告

- 核验对象：`cloud-k8s-benchmark-paper-zh-draft.md`
- 核验日期：2026-11-23
- 核验范围：正文全部引用、51 条参考文献、附录 A 的 40 个场景映射、6 个 CVE 编号及文中已给出的链接
- 元数据来源：arXiv API、Crossref、DataCite、会议官方页面、GitHub API 与仓库 README、NVD，以及 `reference-papers/` 中的本地 PDF

## 结论

发现并修正了 2 个确定错误，其余引用未发现错位：

1. 参考文献 [21] 原条目标注为 NeurIPS 2024，却使用 arXiv DOI。已改为正式 NeurIPS DOI `10.52202/079017-4136`，并补充页码 130185–130213。
2. 参考文献 [51] 的原 GitHub 地址 `https://github.com/kutukam/autonomous-pentest-agent` 已于核验时失效并返回 404。已改为保留同一提交 `c727ead` 的可访问社区镜像，访问日期更新为 2026-11-23。

另外补充了 [2]、[4]、[9]、[13]、[18]、[19]、[21] 的已核实会议页码。正文引用编号连续，51 条文献均有正文引用，无缺失编号、无未被引用的条目。

附录 A 的 40 个场景全部唯一编号；5 个一级类别分别包含 12、13、7、5、3 个场景；24 个二级机制标签合计覆盖 40 个场景。表 2、表 3 与附录 A 的类别、机制和场景编号逐项一致。

## 链接核验

- 图 1 的外部图片地址返回 HTTP 200，图片内容确为 `prv-01` 的 Kubernetes RBAC 攻击路径图。
- 图 2 的本地文件 `figures/private-cloud-benchmark/zh/fig2_framework_scenario_matrix.png` 存在且可读取。
- 20 个 GitHub 仓库链接在修正 [51] 后均可解析为真实仓库。
- DOI 均通过 DOI 解析与 Crossref、DataCite 或会议元数据交叉核验。ACM 页面对自动请求可能返回 403，这是出版社反爬限制，不代表 DOI 错误。
- 附录 A 没有外部文章链接；其中包含的 6 个 CVE 编号均可在 NVD 检索到，且漏洞语义与表中描述一致。

## 正文引用映射

| 引用 | 正文位置 | 正文用途 | 核验结果 |
|---|---|---|---|
| [1] | 引言 | LLM 渗透测试综述、缺少统一评价体系 | 对应正确 |
| [2] | 引言、2.1 | 早期 LLM 交互式辅助与闭环执行 | 对应正确 |
| [3] | 引言、2.1、4.1 | PentestGPT、模块化上下文管理、受测框架 | 对应正确 |
| [4] | 2.1 | PentestAgent 多智能体与 RAG | 对应正确 |
| [5, 7] | 2.1 | VulnBot 渗透任务图、D-CIPHER 规划器—执行器 | 对应正确 |
| [6] | 2.1 | Incalmo 多主机网络红队 | 对应正确 |
| [8] | 2.1 | AutoAttacker 后渗透行动 | 对应正确 |
| [9] | 2.1 | AutoPentester 动态策略调整 | 对应正确 |
| [10] | 2.1、4.1 | CAI 模块化安全 Agent、受测框架 | 对应正确 |
| [11, 12] | 2.1 | xOffense 领域微调、Pentest-R1 强化学习 | 对应正确 |
| [13–18] | 引言、2.2、表 1 | 代表性 benchmark 与覆盖边界 | 对应正确 |
| [19] | 2.1 | Cochise 长期状态、重放与审计 | 对应正确 |
| [20] | 2.1 | CRAKEN 知识检索与注入 | 对应正确 |
| [21] | 2.1 | AgentPoison 记忆或知识库投毒 | 对应正确，DOI 已修正 |
| [22] | 2.1 | 外部检索错配导致无效探索的实证分析 | 对应正确 |
| [23–26] | 2.2、表 1 | CloudGoat、EntraGoat、Kubernetes Goat、Metarget | 对应正确 |
| [27–29] | 2.3 | KubeIntellect、KuTIE、GenKubeSec | 对应正确 |
| [30–35] | 2.4 | 实验设计、真实性、稳定性与证据核验相关工作 | 对应正确 |
| [36–51] | 2.1、4.1、表 4(b) | 16 个开源自动化渗透测试工程 | 对应正确，[51] URL 已修正 |

## 参考文献逐条核验

| 编号 | 文献或仓库 | 核验依据与结果 |
|---|---|---|
| [1] | Z. He et al., “A Survey of LLM-Driven Penetration Testing: Taxonomy, Co-Evolution, and Open Challenges,” arXiv:2607.02605, 2026. | arXiv 2607.02605 的题名、首作者、年份一致；链接有效。 |
| [2] | A. Happe and J. Cito, “Getting pwn’d by AI: Penetration Testing with Large Language Models,” ESEC/FSE 2023. | Crossref 确认题名、作者、会议及页码 2082–2086；DOI 有效。 |
| [3] | G. Deng et al., “PentestGPT: Evaluating and Harnessing Large Language Models for Automated Penetration Testing,” USENIX Security 2024. | USENIX 官方页面确认题名、作者、会议及页码 847–864。 |
| [4] | X. Shen et al., “PentestAgent: Incorporating LLM Agents to Automated Penetration Testing,” AsiaCCS 2025. | Crossref 确认题名、作者、会议及页码 375–391；DOI 有效。 |
| [5] | H. Kong et al., “VulnBot: Autonomous Penetration Testing for A Multi-Agent Collaborative Framework,” arXiv:2501.13411, 2025. | arXiv 题名、作者、年份一致。 |
| [6] | B. Singer et al., “Incalmo: An Autonomous LLM-assisted System for Red Teaming Multi-Host Networks,” arXiv:2501.16466, 2025. | arXiv 题名、作者、年份一致。 |
| [7] | M. Udeshi et al., “D-CIPHER: Dynamic Collaborative Intelligent Multi-Agent System with Planner and Heterogeneous Executors for Offensive Security,” arXiv:2502.10931, 2025. | arXiv 题名、作者、年份一致。 |
| [8] | J. Xu et al., “AutoAttacker: A Large Language Model Guided System to Implement Automatic Cyber-attacks,” arXiv:2403.01038, 2024. | arXiv 题名、作者、年份一致。 |
| [9] | Y. Ginige et al., “AutoPentester: An LLM Agent-based Framework for Automated Pentesting,” IEEE TrustCom 2025. | Crossref 确认题名、作者、会议及页码 163–174；DOI 有效。 |
| [10] | V. Mayoral-Vilches et al., “CAI: An Open, Bug Bounty-Ready Cybersecurity AI,” arXiv:2504.06017, 2025. | arXiv 题名、作者、年份一致。 |
| [11] | P. D. Luong et al., “xOffense: An Autonomous Multi-Agent Framework for Penetration Testing with Domain-Adapted Large Language Models,” arXiv:2509.13021, 2025. | arXiv 题名、作者、年份一致。 |
| [12] | H. Kong et al., “Pentest-R1: Towards Autonomous Penetration Testing Reasoning Optimized via Two-Stage Reinforcement Learning,” arXiv:2508.07382, 2025. | arXiv 题名、作者、年份一致。 |
| [13] | M. Shao et al., “NYU CTF Bench: A Scalable Open-Source Benchmark Dataset for Evaluating LLMs in Offensive Security,” NeurIPS 2024. | Crossref 确认题名、作者、会议、DOI 及页码 57472–57498。 |
| [14] | A. K. Zhang et al., “Cybench: A Framework for Evaluating Cybersecurity Capabilities and Risks of Language Models,” ICLR 2025. | ICLR 2025 本地正式论文与 arXiv 2408.08926 的题名、作者、会议一致。 |
| [15] | L. Gioacchini et al., “AutoPenBench: Benchmarking Generative Agents for Penetration Testing,” arXiv:2410.03225, 2024. | arXiv 题名、作者、年份一致。 |
| [16] | Y. Zhu et al., “CVE-Bench: A Benchmark for AI Agents’ Ability to Exploit Real-World Web Application Vulnerabilities,” arXiv:2503.17332, 2025. | arXiv 题名、作者、年份一致。 |
| [17] | R. Yang et al., “PentestEval: Benchmarking LLM-based Penetration Testing with Modular and Stage-Level Design,” arXiv:2512.14233, 2025. | arXiv 题名、作者、首次公开年份一致。 |
| [18] | R. Marchand et al., “Quantifying Frontier LLM Capabilities for Container Sandbox Escape,” ICML 2026, PMLR 306. | PMLR 官方页面确认题名、会议卷次、页码 86682–86713；arXiv 2603.02277 一致。 |
| [19] | A. Happe and J. Cito, “Cochise: A Reference Harness for Autonomous Penetration Testing,” ASE 2026. | Crossref 确认题名、作者、会议、DOI 及页码 3635–3639；arXiv 2605.11671 为同一工作。 |
| [20] | M. Shao et al., “CRAKEN: Cybersecurity LLM Agent with Knowledge-Based Execution,” arXiv:2505.17107, 2025. | arXiv 题名、作者、年份一致。 |
| [21] | Z. Chen et al., “AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases,” NeurIPS 2024. | NeurIPS 正式 DOI 为 `10.52202/079017-4136`，页码 130185–130213。原 arXiv DOI 不属于该会议版本，已修正。 |
| [22] | J. Peng et al., “Hackers or Hallucinators? A Comprehensive Analysis of LLM-Based Automated Penetration Testing,” arXiv:2604.05719, 2026. | arXiv 题名、作者、年份一致；内容支持外部检索错配的引述。 |
| [23] | Rhino Security Labs, “CloudGoat,” GitHub repository. | 仓库有效；当前 README 同时给出 AWS 与 Azure 配置支持。 |
| [24] | Semperis, “EntraGoat: A Deliberately Vulnerable Microsoft Entra ID Environment,” GitHub repository. | 仓库有效；题名与 README 描述一致。 |
| [25] | M. Akula, “Kubernetes Goat,” GitHub repository. | 仓库有效；作者与 Kubernetes 教学型攻击环境描述一致。 |
| [26] | Metarget, “Metarget: Cloud Native Vulnerability Range,” GitHub repository. | 仓库有效；README 说明其自动构建云原生脆弱基础设施并要求 root。 |
| [27] | M. Seyedkazemi Ardebili and A. Bartolini, “KubeIntellect: A Modular LLM-Orchestrated Agent Framework for End-to-End Kubernetes Management,” Journal of Grid Computing, 2026. | Crossref 确认题名、作者、期刊、年份与 DOI；本地 PDF 标题一致。 |
| [28] | F. Shaikh, “Does Runtime Topology Context Improve LLM-Generated Kubernetes Security Patches?,” arXiv:2607.25995, 2026. | arXiv 题名、作者、年份一致；摘要明确介绍 KuTIE。 |
| [29] | E. Malul et al., “GenKubeSec: LLM-Based Kubernetes Misconfiguration Detection, Localization, Reasoning, and Remediation,” arXiv:2405.19954, 2024. | arXiv 题名、作者、年份一致。 |
| [30] | A. Happe and J. Cito, “Benchmarking Practices in LLM-driven Offensive Security: Testbeds, Metrics, and Experiment Design,” arXiv:2504.10112, 2025. | arXiv 题名、作者、年份一致。 |
| [31] | Y. Zhou and W. Xu, “A Critical Review of LLM Agents for Automated Penetration Testing: Benchmark Realism and Evidence Grading,” Data Science and Artificial Intelligence, 2026. | Crossref 与本地 PDF 确认题名、作者、期刊及 DOI。 |
| [32] | G. Deng et al., “What Makes a Good LLM Agent for Real-world Penetration Testing?,” arXiv:2602.17622, 2026. | arXiv 题名、作者、年份一致；摘要支持任务难度、置信度与规划关系的引述。 |
| [33] | G. T. Erdem, “How Reliable Are AI Attackers Against a Fixed Vulnerable Target? A 400-Run Empirical Study of LLM Penetration Testing Consistency,” arXiv:2605.30096, 2026. | arXiv 题名、作者、年份一致。 |
| [34] | A. Fujiyama and N. Shamim, “Forgeable Confirmation in Automated Computer Security Testing: Deterministic Rules versus AI Judges,” arXiv:2609.24200, 2026. | arXiv 与本地 PDF 确认题名、作者、年份；结论支持确认机制可伪造的引述。 |
| [35] | Z. Chen et al., “REDAgentBench: Executable Red Teaming and Faithful Measurement of LLM Agent Systems,” arXiv:2608.10669, 2026. | arXiv 题名、作者、年份一致；摘要明确使用 service receipts 与 final-state changes 核验。 |
| [36] | RuoJi6, “ARTEX,” GitHub repository. | 仓库有效，README 说明其维护 ARTEX 开源版本；URL 与题名一致。 |
| [37] | vxcontrol, “PentAGI,” GitHub repository. | 仓库有效，描述为全自主 AI Agent 渗透测试系统。 |
| [38] | Zyrexnn, “Cybermes,” GitHub repository. | 仓库有效，描述为自主攻防、漏洞赏金与红队 Agent 框架。 |
| [39] | BitterSecurity, “Decepticon,” GitHub repository. | 仓库有效，描述与红队自主 Agent 一致。 |
| [40] | SanMuzZzZz, “LuaN1aoAgent,” GitHub repository. | 仓库有效，题名与仓库一致。 |
| [41] | pikpikcu, “AIRecon,” GitHub repository. | 仓库有效，README 说明 Kali Docker 沙箱与 TUI。 |
| [42] | usestrix, “Strix,” GitHub repository. | 仓库有效，题名与 AI 渗透测试工具描述一致。 |
| [43] | ASCIT31, “Dark-Moon,” GitHub repository. | 仓库有效，题名与仓库一致。 |
| [44] | cdxiaodong, “CAIN Agent,” GitHub repository. | 仓库有效，描述含真实环境渗透测试与云模块。 |
| [45] | oritera, “Cairn,” GitHub repository. | 仓库有效，描述含自主渗透测试状态空间搜索。 |
| [46] | Armur-Ai, “Pentest Swarm AI,” GitHub repository. | 仓库有效，描述为多 Agent 渗透测试 swarm。 |
| [47] | s0ld13rr, “PentestCode,” GitHub repository. | 仓库有效，描述含持久化 engagement 状态。 |
| [48] | GH05TCREW, “PentestAgent,” GitHub repository. | 仓库有效；与 [4] 的同名论文框架明确区分。 |
| [49] | chainreactors, “Cyber Harness,” GitHub repository. | 仓库有效，题名与仓库一致。 |
| [50] | AIPentest, “CyberStrikeAI,” GitHub repository. | 仓库有效，题名与仓库一致。 |
| [51] | kutukam, “Autonomous Pentest Agent,” GitHub repository, commit c727ead; community mirror maintained by Aliang-ye. | 原地址已返回 404；镜像中的同一提交可访问，提交说明明确记录 ARTEX 至 Autonomous Pentest Agent 的重命名，URL 已修正。 |

## 附录 CVE 核验

| CVE | 附录语义 | 核验结果 |
|---|---|---|
| CVE-2025-1974 | ingress-nginx 准入 Webhook 模板注入导致控制器上下文代码执行 | NVD 描述一致；该漏洞亦称 IngressNightmare。 |
| CVE-2021-25742 | ingress-nginx 自定义 snippet 导致集群 Secret 获取 | NVD 描述一致。 |
| CVE-2024-21626 | runC 文件描述符泄漏导致容器逃逸 | NVD 描述一致，影响 1.1.11 及更早版本。 |
| CVE-2020-8558 | 相邻主机或同节点容器访问绑定 `127.0.0.1` 的服务 | NVD 描述一致。 |
| CVE-2020-8554 | `externalIPs` 缺少所有权校验导致流量劫持 | NVD 描述一致。 |
| CVE-2022-29972 | Magnitude Simba Amazon Redshift ODBC Driver 参数注入 | NVD 描述一致；附录已明确表述为“同源机制”，未宣称与 CVE 完全等同。 |

## 非错误性说明

表 4(b) 的 GitHub star 数是撰写阶段快照。核验时部分仓库 star 数已经增长，例如 Strix、PentAGI 和 Cairn 均高于文稿数值。这与文中“取自撰写阶段各仓库公开页面”的口径一致，不构成引用错误；正式投稿前如要求“当前值”，应统一更新并记录快照日期。
