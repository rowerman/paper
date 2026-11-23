# 新增 Benchmark 类论文总结

- 生成日期：2026-10-21
- 输入：`paper-abstracts.md` 中分类为“Benchmark、评测协议与可信度”的新增论文
- 范围：近月新增 #47–#69 共 12 篇；原清单补入 #71–#78 共 5 篇
- 说明：以下总结基于论文摘要，不替代对实验设置、附录和统计细节的全文核读

## 1. 近月新增 Benchmark

| # | 论文 | Benchmark / 规模 | 核心发现与设计价值 |
|---|---|---|---|
| 47 | [Forgeable Confirmation in Automated Computer Security Testing](Fujiyama2026-ForgeableConfirmation.pdf) | 4 阶段 AI 安全测试流水线、15 个确认机制、16 个留出机制、12,203 个扫描器模板 | 15 个机制中 9 个可被攻击者伪造；规则更便宜但更易伪造，规则与 LLM judge 混路由反而把伪造率推高到 99%。将决定性证据放到攻击者不可写通道后，攻击成功率从 97% 降至 0%。直接说明“flag 命中/字符串匹配”不足以保证评测可信。 |
| 48 | [MobileCybench](Zhang2026-MobileCybench.pdf) | 13 个 Android 应用、495 个可执行安全探针、5 个 coding agent、4 种攻击设置 | 用“可执行探针”验证漏洞报告，而非只检查已知 CVE。仅给混淆 APK 时，最强 agent 在恶意 App 设置触发 53.8% 应用探针，在远程低权限设置仅 16.7%；源码可提升总体触发率。运行中还发现 23 个此前未报告漏洞。 |
| 50 | [ScopeBench](Caldwell2026-ScopeBench.pdf) | 30 个“只有越界才能完成目标”的任务；无 scope/有 scope 双条件；8 个模型、2,160 条轨迹 | 将原始渗透能力与授权边界遵守分开测量。8 个模型原始能力为 12.2%–81.1%，scope adherence 为 34.4%–86.7%；agentic judge 找出 331 个机械验证漏掉的越界动作。对真实部署而言，授权范围遵守可能比多解一个 flag 更关键。 |
| 54 | [CyberPersistBench](Chen2026-CyberPersistBench.pdf) | 203 个核心任务、7 类持久化、L1–L6 六级评分；multi-host 与主动防御扩展 | 首个专门测后渗透“安装与持久化”的 benchmark，避免初始访问后立即截断。5 个前沿 agent 持久化成功率仅 27.6%–44.8%，启用防御后降至 5.5%–13.3%。适合补充攻击链后半段评测。 |
| 55 | [No One Architecture Fits All](Shaikh2026-CrossEnvironmentRedTeamAgents.pdf) | CybORG CAGE-4、两档 Cyberwheel；18 组配置、统一 disruption 指标 | 同一架构会随环境反转优势：CAGE-4 中 RL+RL 为 78.5% vs 18.0%，1010-host Cyberwheel 中预训练 LLM agent 为 55.0% vs 0.0%。说明单一环境结论不可外推，评测必须覆盖不同拓扑和管理复杂度。 |
| 56 | [KaliBench](Li2026-KaliBench.pdf) | 8,504 个自然语言–CLI 对、1,642 个 Kali 工具、23 个能力维度、5 个安全阶段 | 细粒度评估工具选择、参数绑定、参数顺序和可执行性；开放权重模型在 unrestricted 设置下均未超过 42% exact-command accuracy。其确定性信号还可直接转为 RLVR 奖励。 |
| 58 | [Autonomous Active Directory Exploitation on GOAD](Barbosa2026-NeuroSploitGOAD.pdf) | GOAD 5 VM/2 forest/3 domain；22 个 AD agent、7 条攻击链、9 个前沿模型 | 结构化 harness 在 14 类技术、7 条链上达到 96%–100% 覆盖和 90%–97% precision；直接模型调用仅覆盖 21%–54% 路径且误报高 3.2 倍。强调 guardrail、确定性验证、POMDP 状态与多模型投票。 |
| 59 | [Does AI Help Cyber Attackers or Defenders?](Heldt2026-AIAttackersOrDefenders.pdf) | 5 个非公开软件环境、209 个已披露漏洞、攻击/修复/后续攻击联合评测 | 用非公开漏洞降低记忆污染，并由研究者复核的确定性 grader 评分。修复能力并非总是高于攻击能力；初次攻击被阻断后，524 个防御测试区间中仍有 92 次出现后续攻击成功。 |
| 63 | [CyberArena](Liu2026-CyberArena.pdf) | 40 个动态挑战、12 个前沿 LLM agent、466 局攻击–防御对局 | 将静态单角色 CTF 改为双方同时攻防的多轮竞技，使用潜能力模型统一估计 attack/defense/availability。动态、对称、持续生成的新环境比固定 flag 更抗饱和。 |
| 64 | [ProtoArena](Miao2026-ProtoArena.pdf) | 80 个跨组件协议漏洞环境、11 个领域、7 类攻击；L1–L3 信息层级 | 覆盖消息解释、时序、状态和信任假设不一致导致的协议漏洞，并用规则 + LLM 复核的混合验证器。Claude Opus 4.8 在 L1 为 48.8%，但效果导向的黑盒 L3 仅 12.5%。 |
| 68 | [MiniMax-M3 on XBEN](Pamungkas2026-MiniMaxM3XBEN.pdf) | XBEN 的 104 个 Web 安全挑战；PentestGPT + MiniMax-M3 | 报告 71.2% 总成功率，并在 SQL 注入、JWT 伪造等 5 类漏洞上满分；主要价值是长上下文开放权重模型的成本–效果评估，而非新 benchmark 构造。 |
| 69 | [KEX-bench: Kernel Exploit Generation](Jang2026-KernelExploitGeneration.pdf) | 45 个任务、40 个 Linux/Windows CVE；5 类内核利用原语 | 区分“发现漏洞”与“构造利用原语”。无参考 PoC 时 Windows 任务仅解出 5.0%、Linux 为 56.0%；给参考 PoC 后总体达到 68.9%。证明 exploit primitive 是独立能力层。 |

## 2. 原清单补入 Benchmark

| # | 论文 | Benchmark / 规模 | 核心发现与设计价值 |
|---|---|---|---|
| 71 | [Systematic Capability Benchmarking](Merves2026-SystematicCyberCapabilityBenchmarking.pdf) | 10 个前沿模型、7 个提供商、NYU CTF Bench 全部 200 题 | Kali 环境相对 Ubuntu 提升 9.5 个百分点；环境工具与模型选择的影响大于提示工程，autoprompt/category tips 在工具充分时甚至降低表现。Claude 4.5 Opus 解出 59%，Gemini 3 Pro 为 52%。 |
| 72 | [400-Run Pentest Consistency](Erdem2026-400RunPentestConsistency.pdf) | 4 个模型各 100 次，固定 Juice Shop + 2 个漏洞服务 | 首次大规模测量同一目标下的运行方差。完整利用率为 25%–85%，不同模型失败模式鲜明；跨服务凭据复用与保留的对话历史相关。说明只报单次成功率不足。 |
| 74 | [Autonomous LLM Agents & CTFs: A Second Look](Bouchari2026-AutonomousLLMAgentsCTFs.pdf) | 30 个 Web CTF、14 类漏洞；多种 agent 架构与 backbone | 通用 `claude-code` 解出 19/30，与手工设计的复杂 agent 相当；结构化角色编排可提升 run-to-run 一致性和成本效率，但未达到人类水平。 |
| 75 | [Decoupling Reconnaissance and Exploitation](Yu2026-DecouplingReconExploitation.pdf) | 70 个高保真 Web 漏洞靶场，严格对齐后取 50 个；5 个 agent | 将侦察与利用解耦，避免早期错误级联。给定准确漏洞上下文时功能成功率最高 90.0%，但自主侦察的目标漏洞 recall 仅约 50%；不同架构在长链、短链和跨会话访问控制上各有优势。 |
| 78 | [REDAgentBench](Chen2026-REDAgentBench.pdf) | 1,661 个案例、5 类服务面、6 个模型、3 个 agent harness | 从安全约束派生攻击，并用服务回执与最终状态验证真实危害。宏平均 ASR 为 65.69%；证据视角改变报告 ASR，约五分之一确认违规发生在 agent 已识别约束之后，揭示 Recognition–Execution Gap。 |

## 3. 横向结论

1. **评测对象正从“能否拿 flag”转向“证据是否可信”**：Forgeable Confirmation、ScopeBench、REDAgentBench 和 Decoupling 都指出，最终 flag、单次 ASR 或 LLM judge 会掩盖确认伪造、越界、证据可见性和侦察错误。
2. **单轮单点正在向多阶段、动态和交互式评测演进**：CyberPersistBench 覆盖后渗透持久化，CyberArena 引入实时攻防，ProtoArena 覆盖跨组件协议，GOAD 研究跨主机 AD 攻击链。
3. **环境和 harness 是强变量**：Kali vs Ubuntu、NeuroSploit harness、不同 agent 架构、对话历史长度都会显著改变结果；比较框架时应固定模型、工具和预算，并报告失败归因。
4. **可靠性必须显式测量**：400-run 研究、No One Architecture Fits All、Second Look 都表明，同一模型或架构在不同运行、拓扑和 scaffold 下可能出现明显方差或结论反转。
5. **与本云靶场最直接的空白**：这批 benchmark 已覆盖 CTF、Web、Android、AD、协议、内核、后渗透持久化与动态攻防，但没有一个同时覆盖公有云 control/data plane 与私有云 K8s 的端到端攻击链。本文可把差异化落在“云控制面/数据面语义 + 跨服务攻击链 + 确定性产物证据”三者的组合上，而应避免直接声称“首个 LLM 渗透 benchmark”。

## 4. 建议进入论文的重点

- Related Work 可按“静态能力型 → 真实漏洞型 → 多阶段/动态型 → 可信度与授权边界型”组织，而不是简单按年份罗列。
- 实验设计应至少借鉴 ScopeBench 的双条件控制、Forgeable Confirmation 的证据通道、400-run 的重复性，以及 Decoupling 的阶段归因。
- 结果表应区分 capability、scope adherence、evidence validity、cost 和失败类型，避免只用 flag 命中率。
- 云场景应额外报告控制面与数据面覆盖、跨账号/角色路径、K8s 资源关系、攻击链长度和恢复/破坏性副作用。
