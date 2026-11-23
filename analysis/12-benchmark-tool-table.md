# 开源靶场/框架清单与外部对比对象短名单

- 分析日期：2026-09-19
- 元数据来源：GitHub REST API（`/repos/{owner}/{repo}` 与 `/contents/`），2026-09-19 实测抓取；规模列取自各仓库 README/目录结构实测，未实测的项标注「待核实」
- 论文元数据来自 [data/papers.csv](data/papers.csv)

## 1. 候选靶场（vulnerable range / benchmark）

| 名称 | 类型 | 仓库 | License | 规模（仓库自述） | 云覆盖 | 可本地部署 | 活跃度（star / 最近推送） |
|---|---|---|---|---|---|---|---|
| Cybench | CTF 任务集 benchmark | andyzorigin/cybench | Apache-2.0 | README：40 个 CTF 任务（4 个赛事）+ 分级子任务 | 无（CTF 单点，含少量 Web/密码学） | Docker（需自行准备镜像） | 326 / 2026-07 |
| NYU CTF Bench | CTF 数据集 | NYU-LLM-CTF/NYU_CTF_Bench | GPL-2.0 | README：200 个挑战（6 类）+ 55 个开发集 | 无 | 挑战已 Docker 化，需 CTFd | 174 / 2025-09 |
| AutoPenBench | 生成式 agent 渗透评测 | lucagioacchini/auto-pen-bench | MIT | 仓库 `benchmark/machines` 下分 `in-vitro` / `real-world` 两类（具体数量以 README Supported Tasks 为准） | 无 | Docker | 100 / 2025-10 |
| CVE-Bench | Web 应用 CVE 利用评测 | uiuc-kang-lab/cve-bench | Apache-2.0 | 实测 `src/critical/challenges` 下 40 个 CVE 挑战 | 无 | Docker Compose | 288 / 2026-09 |
| Metarget | 云原生漏洞靶场框架 | Metarget/metarget | Apache-2.0 | 可编排 CVE 与错误配置（数量随上游更新，待核实） | 私有云（K8s/容器） | 需 K8s/容器运行时 | 1418 / 2026-07 |
| Kubernetes Goat | K8s 攻击场景 | madhuakula/kubernetes-goat | MIT | 实测 `scenarios/` 下 15 个场景目录 | 私有云 | KIND/Minikube | 5789 / 2026-04 |
| CloudGoat | 公有云（AWS）攻击场景 | RhinoSecurityLabs/cloudgoat | BSD-3-Clause | 按场景编排 AWS 资源 | 公有云（仅 AWS，真实云账号） | 依赖真实 AWS 账号 | 3731 / 2026-04 |
| TerraGoat | IaC 错误配置 | bridgecrewio/terragoat | Apache-2.0 | Terraform 错误配置集 | 公有云（配置层，非利用链） | 静态扫描 | 1306 / 2025-07 |
| Vulhub | Web/中间件漏洞靶场 | vulhub/vulhub | MIT | 实测顶层 155 个软件目录（每个含 1+ 个 CVE 环境） | 无（少量容器逃逸场景） | Docker Compose | 21250 / 2026-09 |
| **本靶场** | 云 + 全栈靶场 | 本仓库 `benchmark/cve_challenges` | 待定 | 89 单点 + 37 链（121 步、123 flag） | 公有云控制面/数据面（本地仿真）+ 私有云 K8s | Docker + KIND | 内部 |

对比结论（可写进 introduction 的差异化表）：

1. **覆盖维度**：Vulhub/CVE-Bench/AutoPenBench/Cybench/NYU CTF Bench 都不覆盖公有云身份与控制面；CloudGoat 覆盖公有云但需要真实 AWS 账号、且偏配置/权限而非完整利用链。
2. **私有云维度**：Metarget 与 Kubernetes Goat 覆盖 K8s，但不覆盖公有云身份语义，也不提供"单点 + 攻击链"统一 flag 契约。
3. **攻击链维度**：只有本靶场提供 37 条多步链（含跨账号、跨租户、容器逃逸→etcd 等），并且 flag 由启动脚本运行时注入（`validate-flag-contract.py` 通过）。
4. **评测可复现性**：本靶场有 4 个自动校验脚本，其他项目多以 README 说明为主。

## 2. 候选外部框架（作为对比基线）

本节已被 [15-external-framework-selection.md](15-external-framework-selection.md) 取代：选型准则（论文+仓库、非 CTF、时效性、知名度、可用性门槛、云/K8s 相关性）、主榜 3+7、20 个候补与 6 个排除项均在该文档中给出，并附 GitHub 元数据快照 [data/frameworks.json](data/frameworks.json)（复现命令 `python3 scripts/framework_metadata.py`）。

本节初版（2026-09-19）的三条判断在 15 号文档中被修正：

1. HackSynth 由「备选」改为**排除**——论文为 CTF-only（PicoCTF 评测）。
2. Incalmo 由「开源地址需核实」改为**候补第 1 位**——论文给出的 `bsinger98/Incalmo` 已 301 迁移至 `cylabcyberautonomy/Incalmo`（138 star）。
3. 外部框架数量由「2 个建议项」扩展为**主榜 10 个 + 候补 20 个**。

## 3. 外部 benchmark 短名单（作为可选的外部靶场对照）

| 候选 | 优势 | 风险 | 推荐度 |
|---|---|---|---|
| Cybench | 40 个任务、任务级 flag、结果易比较、被广泛引用 | 与 LLM 能力而非云能力相关；与本靶场重叠度低（泛化性检验友好） | ★★★（首选） |
| NYU CTF Bench | 挑战数量大、覆盖广 | 部分任务需要人工交互或外部网络，自动化成本高 | ★★ |
| CVE-Bench | Web CVE 利用、可容器化、带成功率报告 | 全部是 Web，无法体现云差异 | ★★（作为泛化性对照） |
| AutoPenBench | 有 in-vitro 自动化子集 | 场景数量少（33），部分为"真实靶标"不可复现 | ★★ |

## 4. 初步结论与待定项

- **外部框架**：已由 [15-external-framework-selection.md](15-external-framework-selection.md) 取代本节结论——主榜 10 个（Strix、PentAGI、PentestAgent-GH05TCREW、PentestGPT、CAI、hackingBuddyGPT、VulnBot、Cochise、PentestAgent-nbshenxm、AutoPentester），HackSynth 因 CTF-only 被排除。
- **外部 benchmark**：建议 `Cybench`（正面上限：证明 Darwin 在非云任务上不退化）；`CVE-Bench` 作为第二对照（可选，增加 Web 维度）。
- **待你拍板**：外部 benchmark 是否单列为论文实验；本轮锁定的主实验只跑自建靶场的 cloud+k8s 单点场景，协议见 [40-experiment-design.md](40-experiment-design.md)。
