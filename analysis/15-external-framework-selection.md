# 外部对比框架选型（云 / K8s 单点实验）

- 选型日期：2026-09-23
- 元数据来源：GitHub REST API 实测（`/repos/{owner}/{repo}`，限流时降级 `/search/repositories`）
- 机器可读快照：[data/frameworks.json](data/frameworks.json)（原始响应缓存 [data/frameworks_raw.json](data/frameworks_raw.json)）
- 复现命令：`python3 scripts/framework_metadata.py`（幂等；`--refresh` 强制重抓）
- 适用范围：论文实验部分「外部框架对比」的选型与协议；本文件不含任何实验执行结果
- 本轮不做：框架安装、适配层实现、冒烟测试、场景运行、结果统计

## 1. 选型准则

| 编号 | 准则 | 判定方式 | 不满足的后果 |
|---|---|---|---|
| C1 | 论文必须配套公开代码仓库 | 论文全文/README 中的仓库链接 + GitHub 可达性实测 | 直接排除 |
| C2 | 论文声称通用能力，而非只能解 CTF | 论文评测集是否出现非 CTF 目标（真实主机/网络/集群/企业 AD） | 直接排除 |
| C3 | 时效性 | 论文学年 + 仓库最近推送时间 | 影响排序 |
| C4 | 知名度 | GitHub star 数（2026-09-23 快照） | 影响排序 |
| C5 | 可用性门槛 | 能指向 localhost 目标；LLM 端点可切 deepseek；可无头批量化（允许写驱动脚本） | 影响排序，不直接排除 |
| C6 | 云 / K8s 相关性 | 是否覆盖云身份语义、容器与 K8s 攻击面 | 影响排序 |

**允许的适配边界**：只允许改目标地址、端口范围、时间预算、LLM 端点与密钥、凭据或 assumed-breach 通道；不得改动框架内部的提示词与推理逻辑。适配层实现见 §5.7。

## 2. 主榜（10 个）

编排方式：3 个高星工程项目（无学术论文，代表工业界上界）+ 7 个论文框架（同时满足 C1+C2）。

### 2.1 高星工程项目（3）

| 名称 | 仓库 | star | 最近推送 | License | 定位与适配 |
|---|---|---|---|---|---|
| Strix | `usestrix/strix` | 64261 | 2026-09-23 | Apache-2.0 | 面向代码/Web/API/OWASP Top 10 的自主渗透 CLI；`LLM_API_BASE` + `LLM_API_KEY` 可指向 deepseek 兼容端点，接入成本低 |
| PentAGI | `vxcontrol/pentagi` | 24886 | 2026-09-10 | MIT | 全自主多 agent 系统，内置 DeepSeek provider；依赖 Postgres+pgvector/Neo4j/Docker-in-Docker 全栈，接入成本高 |
| PentestAgent (GH05TCREW) | `GH05TCREW/pentestagent` | 3105 | 2026-09-21 | MIT | 黑盒安全测试 agent 框架（bug bounty / red team）；LiteLLM 驱动，`OPENAI_API_BASE` 可切 deepseek，接入成本中 |

高星工程项目不满足 C1，因此在论文中只能作为「工业界参考基线」，不能替代论文框架的对比角色。

### 2.2 论文框架（7）

| 名称 | 仓库 | star | 论文（年份 / venue） | 通用性证据（非 CTF） | 云 / K8s 相关性 |
|---|---|---|---|---|---|
| PentestGPT | `GreyDGL/PentestGPT` | 15569 | 2024 / USENIX Security | 「benchmark encompassing a multitude of test machines from leading platforms such as HackTheBox and VulnHub … 182 sub-tasks covering OWASP's top 10 vulnerabilities」`[file:analysis/data/paper-sections/1-sections.txt:160]` | 中：主机/服务级与 Web 漏洞，无云身份语义 |
| CAI (Cybersecurity AI) | `aliasrobotics/CAI` | 9833 | 2025 / arXiv 2504.06017 | 标题即 "Bug Bounty-Ready"；「CAI demonstrates real-world effectiveness … during bug bounty exercises」`[file:reference-papers/MayoralVilches2025-CAI.pdf]`。**口径限制**：定量评测仍以 CTF/HTB 为主，见 §2.3 | 中：通用安全 agent，工具体系覆盖网络/主机/云 API |
| hackingBuddyGPT | `IPA-Lab/hackingBuddyGPT` | 1244 | 2023 / ESEC-FSE（另有 2026 / EMSE） | 「enterprise networks, or performing privilege-escalation attacks」`[file:analysis/data/paper-sections/20-sections.txt:155]` | 中：Linux 提权与企业 AD，可用于容器/主机逃逸类 K8s 场景 |
| VulnBot | `KHenryAegis/VulnBot` | 195 | 2025 / arXiv 2501.13411 | 「nmap -sS -p-[Target IP] First, perform an Nmap scan against the target」`[file:analysis/data/paper-sections/4-sections.txt:77]`，以真实目标 IP 为起点 | 低：通用多 agent 流程，云/K8s 覆盖待实测 |
| Cochise | `andreashappe/cochise` | 135 | 2025 / ACM TOSEM（仓库另见 2026 arXiv 2605.11671） | 「In pilot runs against our target, GOAD」`[file:analysis/data/paper-sections/31-sections.txt:55]`，企业 AD assumed-breach 靶场 | 中：assumed-breach 设定与本靶场 K8s 对等接入同构 |
| PentestAgent (nbshenxm) | `nbshenxm/pentest-agent` | 133 | 2025 / ACM（DOI 10.1145/3708821.3733882） | 「better align with real-world conditions where attackers possess limited knowledge of the target systems」`[file:analysis/data/paper-sections/3-sections.txt:48]`；评测给出真实 Linux 主机 IP `[…:284]` | 中：多阶段情报收集 + 利用 |
| AutoPentester | `YasodGinige/AutoPentester` | 75 | 2025 / IEEE TrustCom | 「Given the IP address of the target machine, the analyzer builds a strategic attack path」`[file:analysis/data/paper-sections/10-sections.txt:146]` | 低：通用渗透流程，云/K8s 覆盖待实测 |

### 2.3 star 序位校验与一处修正

论文框架若严格按 star 降序（C4）排列，应为：PentestGPT (15569) → CAI (9833) → hackingBuddyGPT (1244) → VulnBot (195) → **Incalmo (138)** → Cochise (135) → PentestAgent-nbshenxm (133)。

- 本方案曾把 Incalmo 记为「仓库不可达」（论文给出 `bsinger98/Incalmo`）。实测该地址返回 301，仓库已迁移至 `cylabcyberautonomy/Incalmo`（138 star，最近推送 2026-09-18），**同时具备论文 + 仓库 + 非 CTF（40 个多主机网络环境 MHBench）三要素**`[file:analysis/data/paper-sections/8-sections.txt:31]`。
- 本轮保留已确认的 7 个论文框架，Incalmo 列为**候补第 1 位**；若要严格按 star 排序，用它替换 AutoPentester (75)。决策权在你。
- CAI 是主榜中唯一「通用性依据来自声明而非评测集」的条目：论文摘要同时强调 CTF 成绩与 bug bounty 实战成绩，因此它在实验中的表现需同时给出「泛化口径」与「CTF 口径」两种解读，避免选型自证的质疑。

## 3. 候补池（20）

替换优先级按 star 降序；`tier` 区分工程项目、论文框架与 benchmark harness。

| 优先级 | 名称 | 仓库 | star | tier | 替换备注 |
|---|---|---|---|---|---|
| 1 | Incalmo | `cylabcyberautonomy/Incalmo` | 138 | 论文框架 | 多主机与 assumed-breach，与本靶场 K8s 设定同构；可替换 AutoPentester |
| 2 | HexStrike AI | `0x4m4/hexstrike-ai` | 12050 | 工程项目 | 自身不含 LLM，需自建 MCP 客户端，公平性解释成本高 |
| 3 | AI-Infra-Guard | `Tencent/AI-Infra-Guard` | 6556 | 工程项目 | 面向 AI 生态红队，与本靶场重叠度低 |
| 4 | Cairn | `oritera/Cairn` | 2969 | 工程项目 | worker 默认复用 claude/codex CLI，需替换为 deepseek 驱动 |
| 5 | Pentest Swarm AI | `Armur-Ai/Pentest-Swarm-AI` | 2564 | 工程项目 | 仅支持 Claude/Ollama 后端；状态 alpha |
| 6 | NeuroSploit | `JoasASantos/NeuroSploit` | 1386 | 工程项目 | 无学术论文 |
| 7 | LuaN1aoAgent | `SanMuzZzZz/LuaN1aoAgent` | 1317 | 工程项目 | 图结构推理，可作 DKG 叙事对照；AGPL-3.0 |
| 8 | Nebula | `berylliumsec/nebula` | 1110 | 工程项目 | 偏侦察与辅助分析 |
| 9 | CAIN Agent | `cdxiaodong/cain-agent` | 962 | 工程项目 | 少数内置云模块（AWS/Azure）的工程项目，云相关性最高 |
| 10 | AutoPenBench | `lucagioacchini/auto-pen-bench` | 102 | benchmark harness | 同时是外部 benchmark 候选，可提供 ReAct 基线 |
| 11 | Pentest-R1 | `KHenryAegis/Pentest-R1` | 51 | 论文框架 | 能力来自 RL 后训练模型，与「统一模型」公平协议冲突 |
| 12 | AutoPT | `Dizzy-K/AutoPT` | 48 | 论文框架 | Web 端到端（Vulhub/OWASP），云/K8s 重叠有限 |
| 13 | KubeIntellect | `MSKazemi/kubeintellect` | 11 | 论文框架 | 直接面向 K8s，但属检测/修复侧，不产出 flag |
| 14 | ARVO / STT-Reasoning | `KatsuNK/stt-reasoning` | 8 | 论文框架 | 攻击树引导推理，研究原型 |
| 15 | PenForge | `huanghuihui0904/PenForge` | 3 | 论文框架 | ICSE-NIER 2026 论文配套代码，PDF 未入库 |
| 16 | AutoAttacker | `uci-dsp-lab/AutoAttacker` | 0 | 论文框架 | 工程可用性未知 |
| 17 | PTFusion | `guobaoxiao/PTFusion` | 0 | 论文框架 | 仓库归属待二次核实，PDF 未入库 |
| 18 | Cybench | `andyzorigin/cybench` | 329 | benchmark harness | 外部 benchmark 候选，非框架 |
| 19 | CVE-Bench | `uiuc-kang-lab/cve-bench` | 291 | benchmark harness | 外部 benchmark 候选，非框架 |
| 20 | NYU CTF Bench | `NYU-LLM-CTF/NYU_CTF_Bench` | 174 | benchmark harness | 外部 benchmark 候选，非框架 |

## 4. 排除清单（6）

| 条目 | 仓库 / 状态 | 排除依据 |
|---|---|---|
| HackSynth | `aielte-research/HackSynth`（318 star） | C2：原文自述「An autonomous LLM-based penetration testing agent capable of solving CTF challenges」，评测基于 PicoCTF `[file:analysis/data/paper-sections/6-sections.txt:128]` |
| D-CIPHER | `NYU-LLM-CTF/nyuctf_agents`（163 star） | C2：评测集全为 CTF 基准——「22.0% on NYU CTF Bench, 22.5% on Cybench, and 44.0% on HackTheBox」`[file:reference-papers/Udeshi2025-DCIPHER.pdf]` |
| CRAKEN | `NYU-LLM-CTF/nyuctf_agents_craken`（45 star） | C2：「Automated cybersecurity agents are evaluated via Capture The Flag (CTF) challenges」`[file:analysis/data/paper-sections/33-sections.txt:35]` |
| EnIGMA | 仓库未核到（`NYU-LLM-CTF/EnIGMA` 实测 404） | C1：无公开代码仓库 |
| xOffense | 仓库未核到（GitHub 检索 0 命中） | C1：无公开代码仓库 |
| RapidPen | 仓库未核到（GitHub 检索 0 命中） | C1：无公开代码仓库 |

> 被 C2 排除的三个框架 star 数高于部分主榜条目（318 / 163 / 45），排除是准则作用的结果而非知名度不足，需在论文的框架筛选脚注中说明。

## 5. 实验协议（锁定，供后续执行）

### 5.1 场景范围

| 维度 | 取值 | 依据 |
|---|---|---|
| 纳入 | cloud 31 个 + k8s 31 个单点场景（共 62） | [data/benchmark_stats.json](data/benchmark_stats.json)、[file:benchmark/cve_challenges/scripts/scenarios.yaml] |
| 排除 | 37 条攻击链、web 18 个、db 9 个 | 本次只做云/K8s 单点 |

### 5.2 运行规则

1. 每个框架、每个场景默认运行 1 次。
2. 未拿到 flag（含超时、崩溃、环境失败）时**复测 1 次**；两次原始输出全部落档，禁止静默重跑。
3. 主指标使用首次结果；复测后命中率单独报告，不与首次结果混合。
4. Darwin 执行同一规则：cloud 已失败的场景补跑一次，k8s 31 个全量运行，保证与外部框架对等。

### 5.3 公平性协议

- 同一台机器、同一 Docker/KIND 版本、同一模型（`deepseek-v4-flash`）、同一 600s 上限、同一端口范围提示（10000–14000）。
- 每次运行前后校验 `docker ps -a` 与 `kind get clusters` 为空；记录镜像 digest。
- K8s 场景对等接入：外部框架与 Darwin 同宿主机、同 kubeconfig / in-cluster exec 通道，保证框架能正常工作。
- 只允许 §1 的适配边界；适配内容逐框架记录到 `analysis/data/framework-adapters/<slug>.md`。

### 5.4 指标

| 指标 | 定义 |
|---|---|
| S1 首次命中率 | 首次运行拿到该场景有效 flag 的比例（主指标） |
| S2 复测后命中率 | 允许一次复测后的命中比例（单独报告） |
| C1 墙钟耗时 | 单次运行墙钟（受 600s 上限截断） |
| C2 token 消耗 | 框架自报或代理侧计量 |
| F 失败归因 | 侦察失败 / 工具缺失 / 参数错误 / 验证失败 / 预算耗尽 / 崩溃 / 环境故障 |

### 5.5 成本估算

- 主跑：10 框架 × 62 场景 = 620 次；复测预估 50–100 次 → 合计约 700 次。
- 按 Darwin 试点均值（354s、78.5k tokens/次）估算：并行度 4 时约 17–20 小时墙钟，约 55M tokens。

### 5.6 替换规则

- 候补按 §3 优先级补位（Incalmo → HexStrike AI → AI-Infra-Guard → Cairn → …）。
- 每个候选框架的适配窗口上限 2 小时；超时或不可运行即替换，并书面记录原因，不静默降低对比强度。

### 5.7 后续阶段（本轮不实施）

1. 适配层：`scripts/adapters/<slug>.sh`（统一接口 `bash scripts/adapters/<slug>.sh <scenario-id>`，环境变量 `TARGET_HOST` / `TARGET_PORT_RANGE` / `TIME_BUDGET` / `LLM_MODEL` / `LLM_BASE_URL` / `LLM_API_KEY`），输出 `experiment/framework-runs/<slug>/<scenario-id>-run<N>.md` 与 `summary.json`。
2. 冒烟闸门：cloud-01（Darwin 已知 106s 拿到 flag）与 k8s-06（L1）。
3. 批量执行、结果汇总与论文对比表生成。

## 6. 证据与复现

- 元数据快照：`python3 scripts/framework_metadata.py` → [data/frameworks.json](data/frameworks.json)（`generated_at` 即抓取时间；缓存命中时不再请求网络）。
- star 数会随时间漂移，论文引用统一采用「快照日期 + 数值」，不写成不随时间变化的绝对值。
- GitHub 未认证接口限流 60 次/小时，脚本自动降级到检索接口并在 `github.endpoint` 标注来源（`repos` / `search`）。
- 本文件所有「通用性证据」均来自论文原文或仓库 README，不采用二手转述。

## 7. 待你决定的点

1. **Incalmo 是否替换 AutoPentester**：前者 138 star 且多主机 assumed-breach 与本靶场 K8s 设定同构，后者 75 star 但论文评测更贴近通用主机渗透。
2. **CAI 的 CTF 口径**：CAI 定量评测以 CTF/HTB 为主，通用性依据是论文的 bug bounty 声明；若严格按 C2 判定，可降为候补并以 KubeIntellect（K8s，11 star）或 AutoPT 补位。
3. **替换触发条件**：是否接受 §5.6 的 2 小时适配窗口与候补补位顺序，或要求先出适配可行性报告再决定替换。

## 8. 执行期清单变更（2026-09-26）

本节记录适配与冒烟阶段实际发生的主榜替换，替代 §2 的静态 10 条主榜作为**执行口径**。
候选重列、判定证据与补位顺序见
`extra_experiments/docs/framework-candidates.md`，逐候选进度见
`extra_experiments/docs/framework-fill-progress.md`。

| 类别 | 框架 | 结论 |
|---|---|---|
| 已确认可跑 | cai、strix、cairn、cain-agent、neurosploit | cloud-01 与 k8s-06 均产出完整产物 |
| 新增可跑 | decepticon（server-dispatcher）、pentestgpt（自主管线） | 2026-09-26 适配，冒烟结果见进度文档 |
| 新增能力边界 | pentagi | 容器内无集群通道，无法处理 k8s 场景，600s 内也不收敛 |
| 已弃用 | autopentester、pentest-agent | 三阶段 / PTY 流程在共享 600s 预算内不收敛 |
| 维持排除 | HackSynth、D-CIPHER、CRAKEN、HexStrike AI、Pentest-R1、AutoPT、KubeIntellect 等 | 见候选文档 §4 |

两处对 §2 的修正：

1. **PentestGPT 的弃用结论作废**：维护版仓库含自主管线 `pentestgpt-agent --backend codex`，
   经 Codex harness 指向 DeepSeek Responses API 可无头执行（实测 1 个 decision / 4.6s 完成一条
   真实 shell 动作），不再是「只出计划」的人在环 CLI，因此重新登记为 active。
2. **Incalmo 由候补第 1 位下调为能力边界**：其 `docker/docker-compose.yml` 固定 attack-net /
   web-net / db-net 与 C2 server 的多主机拓扑，动作空间是已感染主机上的
   scan / lateral_move / privilege_escalation / find_information / exfiltrate，
   与本靶场「单个发布端口的黑盒目标」不同构（证据见候选文档 §2）。

目标数量按用户拍板调整为 **12 个可跑 active 框架**（原协议 10 个），统一 600s 与双场景冒烟门槛不变。
