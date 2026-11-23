# 创新点论断审计（严格口径）

- 审计日期：2026-09-19
- 审计对象：`AGENTS.md` 中的创新点声明（Point1 首创性、Point2 多样性、Point3 贴合真实场景、DKG 达预期、CTEG 正确复用）
- 判定等级：**充分**（有可核验证据且结论成立）、**部分**（实现/证据存在但不足以支撑原表述）、**不足**（关键证据缺失）、**存疑**（证据与表述冲突）
- 每条给出一句可直接替换的论文表述（Defensible wording）

## 1. 结论速览

| 论断 | 判定 | 一句话理由 | 论文中建议 |
|---|---|---|---|
| Point1「当前少有面向云环境的框架与靶场，我们正好弥补」 | **部分** | 检索 3659 篇、核心圈 270 篇，未发现等价的云专用渗透靶场；但 DKG 设计明确借鉴 Cochise/AWE/VulnBot，且检索未覆盖 Google Scholar/中文库 | 保留"空白"论断，去掉绝对化的"首个" |
| Point2「场景多样性」 | **充分** | 89 单点（四类）+ 37 链（121 步、123 flag）+ 4 个自动校验脚本通过 | 直接使用，配覆盖矩阵图 |
| Point3「与实际场景贴合」 | **部分** | 场景名与公开披露的云漏洞一一对应，但仅在本地仿真中运行，且 31 个云场景只有 10 个 GUIDE 给出出处 | 改为"复现公开漏洞语义"，补齐 21 个出处 |
| DKG「让 LLM 掌握云环境全局信息」 | **部分** | 世界模型已闭环进提示词，但 30/33 次运行云拓扑为空、IAM 角色恒为 0、攻击路径恒为 0 条；22 次运行均为单主机 | 拆成"设计与实现"+"待验证效果"两段 |
| CTEG「跨任务经验复用且不引入错误信息」 | **不足/存疑** | 47 份任务日志 0 次注入 hints、0 次复用凭据；模式标签来自未验证漏洞假设；失败模式可被检索返回；两套 id 命名导致去重失效（158 节点仅 44 组唯一） | 只能写机制设计，不能写有效性 |
| 「自建靶场+框架的云专属性」 | **充分** | 与 10 个同类靶场的对比矩阵（论文 12 号文档）显示无同类覆盖组合 | 作为核心 contribution 1 |

## 2. Point1 首创性

**原表述风险**：`AGENTS.md` 写「当前的 LLM 自动渗透测试框架以及靶场很少有专门面向云环境的……我们的工作正好弥补了这一点」。若直接写成"首个云专用靶场/框架"，需要排除所有检索不到的工作，且 DARWIN 的血缘并非全新：

- `[file:Darwin/darwin/dkg.py:3-6]` 明确引用 `Cochise src/cochise/knowledge.py:73`（增量知识累积）、`AWE MemoryStorage`（节点/边 schema）、`VulnBot db/models/`（实体关系模型）作为设计来源。
- `[file:Darwin/darwin/cteg.py:3-7]` 同样引用 AWE 与 VulnBot。
- 2026-05 已出现 `Cochise: A Reference Harness for Autonomous Penetration Testing`（arXiv 2605.11671），是需要正面定位的直接前作。

**可辩护表述**：

> 在我们覆盖 3 个学术数据库、24 条检索式、2023-09 至 2026-09 的检索范围内，现有可复现靶场（Cybench、NYU CTF Bench、AutoPenBench、CVE-Bench、Metarget、CloudGoat 等）均未同时覆盖公有云控制面/数据面与私有云 K8s，也缺乏统一的多步攻击链与运行时 flag 契约；本文给出覆盖这两类云环境并带攻击链的统一靶场，以及配套的云感知渗透 agent 框架。

## 3. Point2 场景多样性：充分

证据：89 单点（cloud 31 / k8s 31 / db 9 / web 18；docker 57 + k8s 32；L1 11 / L2 56 / L3 22；15 个 CVE 编号场景）、37 链（121 步、123 flag）、89/89 有 GUIDE、4 个校验脚本全通过（见 [20-benchmark-analysis.md](20-benchmark-analysis.md)）。

注意：`AGENTS.md` 说"每一类别分为单点场景和攻击链场景"，但链的分布是 cloud 21 / k8s 系列 7 / web 3 / db 2，即 **web 与 db 的攻击链各只有 2–3 条**，论文中不要写成"四类均等地覆盖单点与链"。

## 4. Point3 真实场景贴合：部分

支持证据：31 个云场景名称/目录名对应公开披露的云漏洞（`synlapse-ir`、`extrareplica-repl`、`attachme-volume`、`cosmiss-notebook`、`omigod-agent`、`dataform-pt`、`wireserver-bootstrap` 等）。

不足证据：

1. 运行环境是本地 Docker/KIND + `infra/cloud` 七个模拟器（`oidc-idp`、`imds-server`、`iam-trust`、`audit-log`、`internal-ca`、`shared-nat`、`host-agent`），不是真实云账号。
2. 31 个云 GUIDE 中仅 10 个显式给出真实来源（`[cmd:grep -l -i "synlapse|extrareplica|wireserving|attachme|cosmiss|omigod|wiz|advisory|disclos" scenarios/cloud/*/GUIDE.md | wc -l]` → 10）。
3. `Darwin/CLOUD_BENCHMARK_DETAIL.md` 的 22 条场景标题与注册表编号严重漂移（仅 2 条同名），无法直接作为论文附录引用。

**可辩护表述**：把"贴合真实场景"改为三层可核验的说法 ——（a）攻击语义等价（引用具体公开披露）；（b）身份/信任关系结构等价（OIDC、IAM 信任策略、IMDS、跨账号 AssumeRole）；（c）明确声明边界：不模拟真实云厂商的内部实现、配额与审计延迟。

## 5. DKG：部分

实现侧充分：类型化节点（含 IAMRole/K8sPod/TrustRelationship 等云实体）、provenance、语义约束、端点归并、脱敏、持久化、每轮提示词注入（`[file:Darwin/darwin/orchestration/lifecycle.py:995-1031]`）全部存在。

效果侧不足：

- 33 次运行中 30 次 `CTAGE: cloud topology mapped — 0 pods, 0 RBAC bindings, 0 IAM roles`；非零的 3 次全部是 KIND 场景，且 **IAM 角色始终为 0**。
- 19 次有输出的运行中，5 类攻击路径推理结果全部为 0。
- 22 份可解析运行摘要全部是单主机（`Hosts discovered = 1`，均值 4.59 端点），"云环境节点多、需要全局视角"的动机在实验中未被触发。
- 日志把"未启用云发现"与"发现为空"打印成同一条信息（`recon.py:1016`），使证据链无法进一步区分。

**可辩护表述**：

> 本文设计并实现了带 provenance 的类型化世界图 DKG，覆盖主机/服务/端点/漏洞/凭据/会话与云原生实体，并以固定模板在每轮 LLM 调用中注入结构化状态；其在不同云场景下对成功率的影响，我们在 §Evaluation 中通过 DKG 开关消融进行评估（见 40 号实验设计的 DKG 消融项）。

即：把"效果"从引言承诺中移除，放到评估章节用实验回答。

## 6. CTEG：不足/存疑（风险最高的一条）

| 观察 | 证据 | 说明 |
|---|---|---|
| 复用从未在日志中出现 | 47 份 `checkpoints/task_*.json` 任务日志 0 条 `cteg_hints` 事件；33 份运行结果 0 次 `CTEG: loaded ... credentials` | 学习发生过（10 次提取日志），复用未发生 |
| 未验证假设进入模式标签 | `[file:Darwin/darwin/orchestration/lifecycle.py:762]` `vuln_types = [v.vuln_type for v in self.vulnerabilities]`（分析阶段假设），且 vuln 权重 1.0 单独即可越过 0.5 门限 `[file:Darwin/darwin/cteg.py:183-360]` | 错误假设可作为"匹配理由"引入无关模式 |
| 失败模式可被返回 | 检索仅按 overlap 过滤，`success_rate` 只参与排序 `[file:Darwin/darwin/cteg.py:826-873]`；`cteg_state.json` 中 51/158 个模式从未成功 | 负样本缺少独立通道 |
| 去重失效 | `commit_attempt` 用 `ep-{vuln}-{tool}`，`extract_patterns` 用 `ep-{vuln}-{task_id}`；实测 158 个 ExploitPattern 仅 44 组唯一 (mechanism, vuln) | 约 72% 冗余 |
| 陈旧经验不清理 | `prune_stale_patterns()` 无调用点 | 仅靠 30 天半衰期降权 |
| 文档与实现不符（正向） | `extract_patterns` 会把 url/params/result 写入 `concrete_techniques`，但 `add_exploit_pattern` 不落盘该字段 `[file:Darwin/darwin/cteg.py:407-421]`，`get_suggestions` 返回的 `techniques` 恒为空 | "保留具体步骤"的说法不成立；反向也说明跨任务细节泄漏当前不成立 |
| 绕过节完全为空 | `cteg_state.json`：0 个 BypassPattern、0 条边 | "经验图"当前实际是节点列表 |

**可辩护表述**：

> CTEG 以场景指纹（漏洞类型/防御类型/技术栈/域）为硬门控检索历史模式，凭据复用需通过端口与服务名匹配；模式带 30 天半衰期衰减。本文将其作为设计贡献呈现，并在评估中报告开启/关闭 CTEG 的差异。

禁止写法："CTEG 能有效复用跨任务经验，避免错误信息污染"——现有证据不支持。

## 7. 附带发现（与论文可信度相关，建议一并处理）

| 发现 | 证据 | 建议 |
|---|---|---|
| 运行崩溃 | `experiment/result/cloud-15.md`：`AttributeError: 'Task' object has no attribute 'get'`（`planning.py` 旧版 2607 行），当次运行直接失败 | 当前代码已改为 `task.action` 访问（`[file:Darwin/darwin/orchestration/planning.py:2745-2760]`）；论文中需说明失败运行的重跑/剔除规则 |
| 运行期间环境不干净 | `kind get clusters` → `cve-k8s-02-runc-null`；`docker ps -q` 有 1 个容器 | 任何后续实验前先清理并记录 |
| 文档漂移（Darwin） | `AGENTS.md`：132 工具/38 测试文件；实测 137 工具（manifest）、75 个测试文件 | 投稿前同步文档 |
| 文档漂移（benchmark） | 云长文档 22/31 覆盖、编号漂移；K8s 总览 29/31 | 以 `scenarios.yaml` 为唯一事实来源重建附录 |
| 评测基线不完整 | `experiment/progress.md`：cloud 31/31、k8s 1/32、web 0/18、db 0/9、链 0/37 | 见 40 号实验设计的前置条件 |
| 云场景成功率偏低 | 可解析摘要的 22 次运行中 9 次拿到 flag（`progress.md` 中 cloud 为 7/31） | 主结论应使用分层指标 + 失败归因，而非只报总成功率 |
