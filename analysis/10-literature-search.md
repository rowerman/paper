# 文献检索方法与结果统计

- 检索日期：2026-09-19（UTC）
- 时间窗：2023-09-01 ~ 2026-09-19（3 年），最近半年 = 2026-03-19 起
- 复现命令：`python3 scripts/lit_search.py`（增量补标志性工作：`python3 scripts/lit_search.py --only-landmarks`）
- 原始数据：[data/queries.json](data/queries.json)、`data/openalex_raw.json`、`data/arxiv_raw.json`、`data/s2_raw.json`、`data/landmark_raw.json`
- 归一化结果：[data/papers.json](data/papers.json)、[data/papers.csv](data/papers.csv)

## 1. 收录口径（核心圈）

只收录 **LLM/agent 主导的自动化渗透测试** 相关工作，包含五个子类：

1. 自动化渗透测试框架/agent（单 agent、多 agent、规划与循环）
2. 攻防评测与靶场（benchmark、CTF、可执行范围）
3. 记忆、世界模型、知识图谱与检索增强在攻击任务中的应用
4. 跨任务经验复用 / 终身学习
5. 云与容器（公有云控制面/数据面、K8s）方向的 LLM 攻击能力

排除：纯 LLM 越狱/prompt injection 防御（red teaming LLM 自身）、纯漏洞检测与修复（不涉及进攻性利用）、非英语检索无法覆盖的其他语种工作。
收录范围：arXiv 预印本 + 会议/期刊正式发表，均标注状态与 venue；开源靶场与框架单独成表（见 12 号文档）。

## 2. 数据库与检索式

| 数据库 | 端点 | 结果 |
|---|---|---|
| OpenAlex | `https://api.openalex.org/works?search=...&filter=from_publication_date,to_publication_date` | 24/24 查询成功，逐查询抓取 200 条，共 4658 条，API 报告命中 188,329 条 |
| arXiv | `https://export.arxiv.org/api/query`（题录词 AND 组合，3.5s 间隔） | 24/24 成功，共 629 条 |
| Semantic Scholar | `/graph/v1/paper/search/bulk` | 24/24 成功，共 1193 条 |
| 标志性工作补漏 | 先在已抓取数据集中按标题相似度 ≥0.7 复用，未命中再走 OpenAlex `title.search` | 11 个地标全部命中（6 个首次通过 API 补漏，其余已在数据集中） |

24 条检索式（完整列表见 `data/queries.json`）：LLM penetration testing、LLM autonomous penetration testing agent、LLM agent offensive security framework、autonomous penetration testing benchmark、LLM vulnerability exploitation automation、LLM capture the flag agent、cloud penetration testing LLM、kubernetes security LLM agent、LLM agent memory experience reuse、world model LLM agent security、automated attack path discovery LLM、LLM red teaming autonomous agent、AI agent offensive security evaluation benchmark、tool-using LLM agent vulnerability exploitation、Cybench 相关、CTF benchmark、autonomous cyber attack emulation、cloud misconfiguration agent、attack graph reasoning、long-term memory agent security、honeypot evasion、web exploitation agent、Active Directory 自动化、offensive cybersecurity benchmark。

标志性工作补漏清单（11 条，全部命中）：`Cybench`、`PentestGPT`（USENIX 版）、`NYU CTF Bench`、`AutoPenBench`、`CVE-Bench`、`EnIGMA`、`AutoAttacker`、`HackSynth`、`VulnBot`、`Benchmarking Practices in LLM-driven Offensive Security`、`Getting pwn'd by AI`。其中 `Cybench`、`NYU CTF Bench`、`AutoPenBench`、`CVE-Bench`、`EnIGMA`、`AutoAttacker` 由该补漏通道首次带入数据集（并标记 `curated=true` 提升为 A 类），其余已在主检索结果中。

## 3. 去重与分级

- 去重键（按序）：DOI → arXiv ID → 归一化标题（小写、去标点、压缩空格）。
- 分级规则（基于标题+摘要关键词）：
  - **A**：命中 `LLM/large language model` + `pentest/offensive security/red team` + `autonomous/agent`
  - **B**：命中 `LLM` + `pentest`
  - **C**：命中 `LLM` + (`exploit/vulnerability/attack path`) 或 `LLM` + (`cloud/k8s/aws/azure`)
  - **D**：其余（保留在数据集中，用于后续扩展检索）
- 6 条地标记录（Cybench、NYU CTF Bench、AutoPenBench、CVE-Bench、EnIGMA、AutoAttacker）标记 `curated=true`，强制归入 A 类，避免因标题措辞缺词被降级。

## 4. 结果统计

| 指标 | 数值 |
|---|---|
| 去重后论文总数 | 3659 |
| A / B / C / D | 185 / 85 / 501 / 2888 |
| 核心圈（A+B） | 270 |
| 年份分布 | 2023: 235、2024: 1006、2025: 1357、2026: 1061 |
| 带完整日期且落在最近半年（≥2026-03-19） | 566（以 arXiv 为主） |
| A+B 中可获取开放获取 PDF 链接 | 185 |
| A+B 的来源组合 | 仅 S2 80、三库同时命中 59、OpenAlex+S2 52、S2+arXiv 45、仅 OpenAlex 16 等 |
| 其中 `curated=true`（地标补漏） | 11 |

说明：OpenAlex/S2 多数记录只有年份没有月日，因此「最近半年」的精确统计只在带完整日期的记录上成立；论文表中另有按 2026 年人工筛选的重点清单。

## 5. 覆盖性与新颖性检查（用于 Point1 论证）

按标题检索，核心圈内**没有**发现与「公有云控制面/数据面 + 私有云 K8s 的 LLM 渗透测试靶场」等价的产出：

- 靶场/benchmark：NYU CTF Bench（CTF 单点）、Cybench（CTF 任务集）、CVE-Bench（Web 应用 CVE 利用）、AutoPenBench（Web/服务单点）、PentestEval（分阶段评测）、HackSynth（Web 靶场评测框架）。
- 云/容器方向：`Detecting Cloud Misconfigurations with RAG and Intelligent Agents`、`KubeIntellect`、`Does Runtime Topology Context Improve LLM-Generated Kubernetes Security Patches?`、`Unified AI Security Posture Management Framework for Multi-Cloud LLM`、`Multi-Agent LLM Systems Autonomously Detect and Mitigate Threats in Kubernetes` —— 全部是**检测/修复/态势管理**，不是进攻性利用链，也不是靶场。
- 参考实现：`Cochise: A Reference Harness for Autonomous Penetration Testing`（2026-05，arXiv 2605.11671）值得重点阅读——Darwin 的 `dkg.py` 文件头即引用 Cochise 的增量知识累积设计 `[file:Darwin/darwin/dkg.py:3-6]`，说明其属于本文的直接前作。

该结论的边界：仅覆盖 3 个英文数据库、24 条检索式、无 Google Scholar/DBLP 全文检索，因此论文中应写成「在我们检索范围内未发现等价的云专用靶场」，而不是断言「首个」。

## 6. 已知限制

1. Semantic Scholar 未使用 API key（共享池），偶发 429 已通过退避重试，但召回仍可能少于官方全量。
2. OpenAlex 无 API key 时使用**按 IP 共享的每日免费配额**，主检索完成后该配额耗尽（429 `Insufficient budget`，UTC 午夜重置）；因此地标补漏改为优先复用已抓取记录，避免重跑依赖配额。
3. Crossref 实测超时（curl 返回 000），本轮未作为数据源；如需补 DOI 元数据可在网络稳定时重跑。
4. 分级为关键词启发式，A 类中仍含少量不相关条目（例如把「red teaming LLM 自身」误判为攻击性工作），人工筛选后的必读清单见 11 号文档。
5. 中文文献（CNKI 等）未覆盖。

## 7. 2026-10-21 增量检索

- 时间窗：2026-09-19 至 2026-10-21
- 数据源：arXiv 检索页、OpenAlex Works API、Crossref DOI 查询；arXiv Atom API 与 Semantic Scholar 在本次补充检索中出现 429，因此未作为唯一依据。
- 主要查询式：`LLM penetration testing autonomous agent`、`offensive security benchmark LLM agents`、`cybersecurity CTF benchmark language model offensive security`、`automated penetration testing benchmark`、`LLM cyber attacker exploit benchmark`。
- 去重键：DOI → arXiv ID → 规范化标题。重复的 arXiv 预印本与正式版只保留一份全文，并在索引中记录正式 DOI。
- 结果：新增 #45–#70 共 26 条候选，其中 24 份成功下载；#67 为开放记录但站点返回 403，#70 `PentestMCP` 为付费墙。原“最近半年重点”表的 8 篇补充编号为 #71–#78 并全部下载。
- 当前归档：72 份可用 PDF、5 个付费墙缺口（#14、#32、#35、#37、#70）、1 个站点阻断（#67，Preprints.org 返回 403）。逐篇路径、DOI、arXiv ID 和 SHA-256 见 `reference-papers/paper-index.csv`。
