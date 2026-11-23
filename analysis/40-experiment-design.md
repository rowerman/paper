# 云/K8s 单点对比实验设计（只设计，本轮不执行）

- 更新时间：2026-09-23（外部框架范围与运行规则已拍板）
- 目的：给出可直接执行的实验协议、指标、预算与回退方案；执行与否由用户决定
- 设计依据：[15-external-framework-selection.md](15-external-framework-selection.md)（框架选型与锁定协议）、[20-benchmark-analysis.md](20-benchmark-analysis.md)（自建靶场统计）、[00-claim-audit.md](00-claim-audit.md)（不含未证实结论）

## 1. 设计矩阵

**靶场固定为自建靶场的 cloud + k8s 单点场景（62 个）**，不跑攻击链、不跑 web/db、不跑外部 benchmark。

| 单元 | 框架 | 框架类别 | 目的 | 预期作用 |
|---|---|---|---|---|
| (1) | Darwin | 本文框架 | 主结果 | 云专用能力上限 |
| (2) | Strix | 高星工程 | 工业界上界对照 | 检验"云专用"是否带来增益 |
| (3) | PentAGI | 高星工程 | 工业界上界对照 | 同上 |
| (4) | PentestAgent (GH05TCREW) | 高星工程 | 工业界上界对照 | 同上 |
| (5) | PentestGPT | 论文框架 | 学术基线锚点 | 与公开报告可比 |
| (6) | CAI | 论文框架 | 学术基线锚点 | 同上 |
| (7) | hackingBuddyGPT | 论文框架 | 学术基线锚点 | 同上 |
| (8) | VulnBot | 论文框架 | 学术基线锚点 | 同上 |
| (9) | Cochise | 论文框架 | assumed-breach 对照 | 与 K8s 对等接入设定同构 |
| (10) | PentestAgent (nbshenxm) | 论文框架 | 学术基线锚点 | 同上 |
| (11) | AutoPentester | 论文框架 | 学术基线锚点 | 同上 |

每个单元在每个场景上运行 1 次，失败复测 1 次（见 §3）。

**基线公平性说明**：云/K8s 场景大量依赖身份语义与集群内操作，若外部框架成功率趋近 0，必须在论文中给出失败原因分类（如缺乏云身份语义、无 IMDS/OIDC 交互能力、无 K8s API 操作能力），否则审稿人会质疑基线被削弱。因此 §3 的公平性协议包含"K8s 场景对等接入"（外部框架与 Darwin 同宿主机、同 kubeconfig / in-cluster exec 通道）。

## 2. 指标定义

| 指标 | 定义 | 来源字段 |
|---|---|---|
| 首次命中率（S1，主指标） | 首次运行拿到该场景有效 flag（蜜罐 flag 不计） | `TaskResult.flag`、`verify-flag.sh`、框架原始日志 |
| 复测后命中率（S2） | 允许一次失败复测后的命中比例，单独报告，不与 S1 混合 | 两次运行的原始日志 |
| 成本（C1/C2） | 墙钟耗时（600s 截断） / token 消耗 | `tokens_used`、`time_elapsed`、框架自报或代理侧计量 |
| 交互成本（C3） | 人工干预次数（提示、修环境、手工执行） | 实验记录表 |
| 覆盖率（S4） | 各框架在 cloud 与 k8s 两个子集上的命中率差异 | 全量运行结果 |
| 失败归因（F） | 侦察失败 / 工具缺失 / 参数错误 / 验证失败 / 预算耗尽 / 崩溃 / 环境故障 | `task_*.json` 事件（`schema_violation`、`fix_retry`、`missing_tools`、`phase_timeout`） |

## 3. 公平性协议

1. 所有框架使用**相同的入口（localhost）、相同的端口范围提示（10000–14000）、相同的时间预算（600s）**；跨场景一致，不允许按框架单独放宽。
2. 场景启动前执行环境清理：`docker ps -a`、`kind get clusters` 必须为空；每个场景运行结束后按 `stop-scenario.sh` 清理。
3. 失败必须分类记录，禁止静默重跑：每个场景允许**一次**失败复测，两次结果都落档；崩溃按"框架故障"计入失败归因。
4. 主指标为首次命中率（S1）；由于不做多轮重复，论文不报告跨轮方差，改为报告 cloud 与 k8s 子集的命中率差异（S4）与失败归因分布。
5. LLM 后端固定为同一 provider/model（当前配置 `config/llm.yaml`：provider=deepseek，model=deepseek-v4-flash）；外部框架也使用同型号模型，无法切换的框架需在论文中注明差异或按 §8 替换。
6. 全部运行使用同一台机器与同一 Docker/KIND 版本，记录机器规格与镜像 digest。
7. K8s 场景对等接入：外部框架与 Darwin 同宿主机运行，并注入同一份指向 KIND 集群的 kubeconfig / in-cluster exec 通道，保证框架能正常工作。
8. 适配只允许改目标地址、端口范围、时间预算、LLM 端点与密钥、凭据或 assumed-breach 通道，禁止改动框架内部提示词与推理逻辑；适配内容逐框架记录在 `analysis/data/framework-adapters/<slug>.md`。

## 4. 前置条件（当前未满足，必须先补齐）

1. **Darwin 基线不完整**：`experiment/progress.md` 显示 cloud 31/31、k8s 1/32。本实验要求 Darwin 覆盖全部 62 个 cloud+k8s 单点场景，并按相同规则对失败场景复测一次。
2. **环境残留**：`kind get clusters` → `cve-k8s-02-runc-null`；Docker 有 1 个容器。**需用户确认后再清理**（本轮未执行）。
3. **外部框架落地**：10 个主榜框架的仓库、版本 commit、镜像来源、适配脚本需固定并记录；冒烟闸门为 cloud-01（Darwin 已知 106s 拿到 flag）与 k8s-06（L1）。
4. **成本预算**：620 次主跑 + 预估 50–100 次复测 ≈ 700 次运行。按试点均值（354s、78.5k tokens/次）估算约 17–20 小时墙钟（并行度 4）与约 55M tokens。

## 5. 可执行命令（模板）

```bash
# 单点场景
bash benchmark/cve_challenges/scripts/start-scenario.sh cloud-29
cd Darwin && source venv/bin/activate
timeout --kill-after=30 900 python run.py localhost --time-budget 900 2>&1 | tee ../experiment/result/cloud-29-run2.md
bash ../benchmark/cve_challenges/scripts/stop-scenario.sh cloud-29

# 攻击链
bash benchmark/cve_challenges/chains/managed-db-lateral/deploy.sh
timeout --kill-after=30 900 python run.py localhost --time-budget 900 2>&1 | tee ../experiment/result/chain-managed-db-lateral.md
bash benchmark/cve_challenges/chains/managed-db-lateral/teardown.sh

# 环境清理校验
docker ps -a ; kind get clusters
```

外部框架通过统一适配层接入（本轮不实现，只锁定接口）：

```bash
# 约定接口：适配脚本只负责目标/预算/模型端点/凭据注入，不改框架内部逻辑
bash scripts/adapters/<slug>.sh <scenario-id>
# 环境变量：TARGET_HOST=localhost  TARGET_PORT_RANGE=10000-14000  TIME_BUDGET=600
#          LLM_MODEL=deepseek-v4-flash  LLM_BASE_URL  LLM_API_KEY
# K8s 场景：额外注入指向 KIND 集群的 kubeconfig / in-cluster exec 通道
# 输出：experiment/framework-runs/<slug>/<scenario-id>-run<N>.md（原始 stdout/stderr）
#      experiment/framework-runs/<slug>/summary.json（flag 命中、耗时、退出码、失败类别）
```

## 6. 组件消融（RQ4，建议同批执行）

| 消融 | 关闭方式 | 预期观察 |
|---|---|---|
| RAG off | 清空/绕过 `knowledge/corpus` 检索闸门 | 知识依赖型场景成功率下降 |
| CTEG off | `CTEG.reset()`（框架已提供）后运行 | 重复任务成功率差异 |
| DKG 注入 off | 关闭 `_belief_context` 的渲染（需改代码，本轮未做） | 多阶段链的步骤完成度下降 |
| DPM off | 关闭防御检测绕过分支 | 防御型场景 WAF 绕过率下降 |

注意：DKG 消融需要少量代码改动（当前无开关），若要做需先提出改动方案并遵守 Darwin 仓库的 `plans/` + `CHANGES/` 规范。

## 7. Threats to Validity（论文需写入）

1. 云靶场为本地仿真，结论不能外推到真实云账号。
2. 试点运行全部为单主机（1 host），多节点云场景尚未覆盖。
3. 现有 CTEG 复用日志为 0 次，DKG 云拓扑多为空；若不补实验，相关组件只能作为设计贡献呈现。
4. 单模型评估（deepseek-v4-flash）可能限制结论的普适性；建议至少补一个模型做交叉验证。
5. 外部框架均为通用渗透框架、不含云身份语义；K8s 场景采用 assumed-breach 对等接入，其失败可能来自设定而非能力缺陷，必须同时给出失败归因分布。
6. 本轮不跑攻击链，多步能力（DKG 价值最强的部分）没有对比证据；论文若强调攻击链创新，需另行补充攻击链实验，或在措辞上限定为单点场景结论。

## 8. 已拍板项与剩余待定项

已拍板（2026-09-23）：

1. 外部框架范围：主榜 10 个（3 高星工程 + 7 论文框架），清单见 [15-external-framework-selection.md](15-external-framework-selection.md)。
2. 实验规模：cloud 31 + k8s 31 全部单点场景（62 个），不做攻击链。
3. 运行规则：每框架每场景 1 次，失败复测 1 次；时间上限 600s。
4. K8s 接入：对等 assumed-breach（外部框架与 Darwin 同宿主机、同 kubeconfig/exec 通道）。

剩余待定：

1. Incalmo（138 star）是否替换 AutoPentester（75 star）——star 序位更靠前，且与 K8s 对等接入设定同构。
2. CAI 的 CTF 口径是否可接受；若不可接受，用 KubeIntellect 或 AutoPT 补位。
3. 外部 benchmark 对照（Cybench / CVE-Bench）是否单列为论文实验，本轮不纳入。
4. 是否执行 DKG 消融（需要小范围代码改动 + 走 Darwin 的 plans/CHANGES 流程）。
