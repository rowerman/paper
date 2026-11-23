# 第一篇论文写作方案：Cloud/Kubernetes Benchmark

- 论文定位：面向公有云与私有云 Kubernetes 单点场景的 Benchmark 构建与自动化渗透测试能力审计
- 目标形态：英文 IEEE 双栏会议论文，约 8 页
- 分析范围：62 个单点场景，包括 cloud 31 个、Kubernetes 31 个
- 研究边界：本文只分析 Cloud/Kubernetes 单点场景；Darwin 框架创新、DKG/CTEG 机制及其消融实验属于后续论文
- 主要事实来源：
  - [Benchmark 分析](20-benchmark-analysis.md)
  - [实验结果分析](../extra_experiments/experiment_analysis.md)
  - [论断审计](00-claim-audit.md)
  - [文献与框架选型](11-paper-table.md)、[12-benchmark-tool-table.md]

## 1. 论文定位与核心叙事

本文不应写成“提出一个框架并在多个类型靶场上验证”，而应写成：

> 现有 LLM 渗透测试评测较少覆盖公有云控制面、数据面和私有云 Kubernetes 的单点攻击场景，也缺乏针对云身份、信任关系、节点权限和工作负载边界的统一能力审计。本文构建一个可复现的 Cloud/Kubernetes Benchmark，并通过多个开源自动化渗透测试框架评估当前方法在这些场景中的实际完成能力与失败模式。

论文只围绕两个研究问题展开：

- **RQ1：** 现有自动化渗透测试框架能否完成 Cloud/Kubernetes 单点场景？
- **RQ2：** 哪些云原生攻击机制最容易导致自动化框架失败？

本文的贡献集中在三点：

1. 构建覆盖公有云和私有云 Kubernetes 的 62 个单点场景，并提供统一的部署、任务说明和运行时 flag 验证契约。
2. 按 cloud/Kubernetes、L2/L3 和攻击机制对场景进行结构化组织，支持可复现的能力分层评测。
3. 在统一实验协议下审计 15 个自动化渗透测试框架，分析其在云身份、控制面、数据面、节点和容器边界上的共同能力缺口。

Darwin、DKG 和 CTEG 只作为后续第二篇论文的研究对象，不应进入本文的主要贡献或结果解释。

## 2. 推荐章节结构

### 2.1 Introduction

建议控制在约 1.1–1.3 页，采用“云环境背景—评测缺口—Benchmark—实验发现—贡献”的五段式结构。

#### 第一段：云环境的评测难点

- 公有云攻击面同时包含控制面、数据面、身份系统、租户边界和托管工作负载。
- Kubernetes 场景包含 ServiceAccount、RBAC、kubelet、etcd、容器运行时、节点权限和网络策略。
- 这些机制要求 agent 理解身份、信任关系、资源边界和跨组件状态，不能仅用传统主机任务的成功率衡量。

#### 第二段：现有评测的不足

- 现有 LLM 渗透测试 Benchmark 多集中于 CTF、单主机或通用漏洞复现。
- 对公有云控制面/数据面与私有云 Kubernetes 的统一覆盖不足。
- 现有工作较少同时提供运行时 flag 契约、自动部署、隔离执行和可审计的场景级结果。
- 该段必须使用能力矩阵和限定检索范围，不能写成未经限定的“没有任何相关工作”。

#### 第三段：本文 Benchmark

- 分析对象为 62 个单点场景：cloud 31 个、Kubernetes 31 个。
- 场景覆盖身份与信任、元数据服务、控制面配置、跨租户边界、托管服务、RBAC、ServiceAccount、节点和容器运行时等机制。
- 每个场景提供 GUIDE；Docker/KIND 场景提供部署和销毁脚本；flag 在运行时注入并由自动校验脚本验证。

#### 第四段：外部框架审计发现

- 15 个框架在 62 个场景上形成 930 个框架-场景组合。
- 最终组合命中率为 31.8%；cloud 为 29.0%，Kubernetes 为 34.6%；cloud L2 为 42.9%，cloud L3 为 17.6%。
- 这些数字表示统一模型、预算、权限和审计协议下的完整任务完成率，不代表生产环境渗透成功率或通用框架排行榜。

#### 第五段：贡献与文章结构

- 用三条贡献总结场景资产、可复现评测协议和能力审计发现。
- 明确本文只研究 cloud/Kubernetes 单点场景。
- 不在贡献列表中加入 Darwin、DKG、CTEG 或框架消融实验。

### 2.2 Related Work

Related Work 按能力维度组织，不按年份进行流水账式罗列。

#### A. LLM-driven penetration testing agents

- 介绍 PentestGPT、AutoAttacker、VulnBot、RapidPen、Incalmo 等代表性路线。
- 重点比较任务对象、自动化程度、工具执行位置、环境权限和评测对象。
- 只引用与本文 Cloud/Kubernetes 单点能力审计直接相关的内容。

#### B. Offensive-security benchmarks

- 对比 Cybench、NYU CTF Bench、CVE-Bench、AutoPenBench 等代表性 Benchmark。
- 重点比较场景是否为单点任务、是否支持云控制面、云数据面、Kubernetes、运行时验证和可复现部署。
- 说明本文不是通用 CTF Benchmark，而是针对 Cloud/Kubernetes 机制设计的能力审计集。

#### C. Cloud and Kubernetes testbeds

- 对比 CloudGoat、Metarget、Kubernetes Goat 及其他相关云安全靶场。
- 推荐比较维度：Cloud control plane、Cloud data plane、Kubernetes、identity semantics、runtime flag validation、automatic deployment、reproducibility。
- 能力对比表只保留与 Cloud/Kubernetes 单点评测直接相关的列，避免扩大本文定位。

#### D. Positioning of this work

Related Work 结尾用一段话说明：本文的研究对象是 Cloud/Kubernetes 单点 Benchmark 及其外部框架能力审计；自动化框架如何利用世界模型、长期经验或跨任务记忆属于另一篇论文。

### 2.3 Benchmark Design

建议约 1.7–2.0 页，按照“范围—场景—验证—边界”组织。

#### A. Scope and taxonomy

- 目标域仅包括 cloud 和 Kubernetes。
- 每个目标域包含 31 个单点场景，共 62 个场景。
- 场景按 L1、L2、L3 难度组织；正式实验重点报告 L2/L3，因为当前 62 个评测场景主要由这两档组成。
- 部署形态包括 Docker 和 KIND/Kubernetes；论文中应将部署形态与目标域分开描述。

#### B. Cloud scenario semantics

cloud 场景重点展示：

- IMDS 与元数据凭据获取；
- OIDC、IAM trust policy 和跨账号身份关系；
- 控制面配置错误与权限提升；
- 托管服务、共享网络和跨租户边界；
- 云服务供应链和凭据暴露。

论文应把这些场景描述为公开漏洞或公开攻击语义的本地可复现实例，不宣称完整复制真实云厂商的内部实现。

#### C. Kubernetes scenario semantics

Kubernetes 场景重点展示：

- ServiceAccount token 与 RBAC 权限；
- kubelet、etcd 和 Kubernetes API 暴露；
- hostPath、容器运行时 socket 和特权容器；
- 节点证书、节点权限和宿主边界；
- 镜像供应链、网络策略和控制器配置。

场景分析应关注 agent 是否能够发现正确的访问通道、理解权限关系并完成目标验证，不把单一工具调用等同于场景成功。

#### D. Reproducibility and validation contract

- 场景注册表定义 ID、目标域、部署方式、难度和 flag。
- GUIDE 说明目标、前置条件、预期步骤和验证方式。
- Docker/KIND 场景使用运行时变量或隔离配置注入目标信息，避免将期望结果直接暴露给被测框架。
- 结构、cloud ID、flag 契约和 cloud 入口均通过自动脚本校验；Kubernetes 场景还需要记录 kubeconfig 和权限边界。

#### E. Simulation boundary

必须明确：公有云场景由本地 Docker/KIND 和 cloud infrastructure 模拟器承载。本文可以主张：

- 复现公开漏洞的攻击语义；
- 复现身份、信任关系和控制面/数据面交互结构；
- 提供可重复、可隔离、可审计的本地评测环境。

不能写成真实云厂商的内部实现、配额、审计延迟和托管服务行为均被完整模拟。

### 2.4 Evaluation Methodology

建议约 1.0–1.2 页，先说明评测对象和公平性协议，再定义指标。

#### A. Evaluation set and framework set

- 评测集固定为 62 个 Cloud/Kubernetes 单点场景：cloud 31 个、Kubernetes 31 个。
- 最终结果分析包含 15 个框架；早期方案中的 11 个框架仅作为历史选型记录，不作为最终结果口径。
- 正式论文应以 `extra_experiments/docs/framework-results-matrix.csv` 和最终审计结果为唯一矩阵来源。
- 方法章节应说明框架候选、适配筛选和最终纳入标准，但不要把未运行或不兼容框架计入结果。

#### B. Fairness protocol

- 固定模型后端、任务文本、运行预算和成功判据。
- Kubernetes 场景提供明确的 assumed-breach 通道和最小权限 kubeconfig。
- 保存 stdout、stderr、框架原生日志、工具事件、任务状态和 flag provenance。
- 禁止通过环境快照、宿主 Docker 通道、启动日志或适配器文件直接读取目标 flag。

#### C. Metrics

主指标为“完整任务命中率”：一次运行取得该场景全部有效 flag 才计为成功。建议同时报告：

- 框架总体命中率；
- cloud/Kubernetes 分组命中率；
- L2/L3 难度分组命中率；
- 场景覆盖率和框架间共同命中/共同失败；
- 失败原因分布；
- 运行成本、时间和证据完整性；
- 原始 `success` 与审计后有效命中的差异。

部分完成不能计为完整成功，但可以作为附加分析报告，以保留中间能力信息。

### 2.5 Results

建议按研究问题组织结果，而不是按框架逐个介绍。

#### A. Overall capability

- 展示 15×62 热力图和总体统计。
- 排名只作描述性结果，避免给出不受控变量下的“最佳框架”结论。

#### B. Cloud versus Kubernetes

- 比较 cloud 与 Kubernetes 的整体命中率和场景级覆盖。
- 解释 Kubernetes 略高命中率可能与现成 kubectl、可脚本化 API 和 assumed-breach 通道有关。
- 不能简单归因于“框架更理解 Kubernetes”。

#### C. Difficulty and mechanism analysis

- 比较 L2 与 L3 的完成率差异。
- 分析身份配置、元数据、签名/证书、跨服务状态、节点边界和供应链机制对成功率的影响。
- 对 cloud 与 Kubernetes 分别报告机制类别，避免把两类场景混成单一漏洞分布。

#### D. Failure taxonomy

- 侦察失败；
- 云身份、RBAC 或信任关系理解错误；
- 工具缺失或工具协议不兼容；
- 参数、路径或目标通道错误；
- 预算耗尽；
- 环境或适配器故障；
- 结果验证失败或证据不足。

#### E. Representative cases

- 选择少量 cloud 和 Kubernetes 成功/失败案例，展示从发现、利用到 flag 验证的过程。
- 案例必须来自原始框架日志和 provenance，不能只使用适配器生成的摘要。
- 选择案例时优先覆盖不同失败机制，而不是只展示命中率最高的框架。

### 2.6 Discussion, Limitations, and Conclusion

Discussion 应回答“实验说明了什么”：

- 当前框架在身份配置、简单权限提升和可脚本化控制面路径上更容易成功。
- 复杂云机制需要跨服务状态、隐含信任关系和多阶段验证，仍是共同短板。
- 工具执行位置、沙箱能力、Kubernetes 通道和模型兼容性会显著影响结果。

Limitations 至少包括：

- 单一 DeepSeek 后端；
- 不同框架的执行权限和适配层不完全相同；
- 两轮实验在时间和适配成熟度上存在差异；
- 全量 flag 命中标准会忽略部分完成；
- 场景等权统计没有按严重性、利用成本或证据质量加权；
- 本地云仿真不能直接外推真实生产云环境；
- 本文只覆盖 Cloud/Kubernetes 单点场景，结论只适用于这一范围。

Conclusion 只总结 Cloud/Kubernetes Benchmark 和外部框架能力审计发现，并将 Darwin、DKG、CTEG 和消融实验明确留给第二篇论文或后续工作。

## 3. 建议图表

### Figures

- **Figure 1：** Cloud/Kubernetes Benchmark 总体结构和两类攻击面分类。
- **Figure 2：** 62 个单点场景按目标域、难度和机制类别的覆盖矩阵。
- **Figure 3：** 15 个框架在 62 个评测场景上的命中热力图。
- **Figure 4：** cloud/Kubernetes、L2/L3 命中率和失败原因分布。

### Tables

- **Table 1：** 现有 Cloud/Kubernetes 相关 Benchmark 能力对比。
- **Table 2：** 62 个单点场景的目标域、部署方式、难度和机制统计。
- **Table 3：** 15 个外部框架的最终评测结果。
- **Table 4：** 失败类型、定义、数量和代表性案例。

8 页篇幅受限时，Table 3 可只保留总体、cloud、Kubernetes、L2、L3 五列，完整矩阵作为 artifact 或附录发布。

## 4. 证据与数据口径

| 论文内容 | 推荐事实来源 | 写作要求 |
|---|---|---|
| 62 个场景及类别统计 | `analysis/data/benchmark_stats.json` | 以 cloud 31 + Kubernetes 31 的评测范围为准 |
| 自动校验 | `analysis/20-benchmark-analysis.md` | 引用实际校验脚本输出，并说明校验对象 |
| 真实漏洞语义 | `benchmark/.../GUIDE.md` 与公开披露 | 逐场景补齐出处，未补齐时降低表述强度 |
| 框架结果 | `extra_experiments/docs/framework-results-matrix.csv` | 以最终审计矩阵为准 |
| 实验方法与限制 | `extra_experiments/experiment_analysis.md` | 不遗漏第二轮硬化规则 |
| 贡献边界 | `analysis/00-claim-audit.md` | 不把“部分/不足”证据改写成确定结论 |

正式写作前必须统一以下口径：

1. 最终实验只写 62 个 Cloud/Kubernetes 单点场景。
2. 最终结果只写 15 个框架；11 个框架属于旧方案记录。
3. 所有命中率都明确是完整任务完成率，并注明审计后的成功标准。
4. 对跨两轮实验的运行日期、适配成熟度和审计修订保留说明。

## 5. 必须避免的表述

- “本文是首个云渗透测试 Benchmark。”
  - 建议改为：在本文检索范围内，未发现同时覆盖公有云控制面/数据面、私有云 Kubernetes 和统一运行时验证契约的可复现单点 Benchmark。
- “Benchmark 是真实公有云环境。”
  - 建议改为：Benchmark 在本地环境中复现公开云漏洞的攻击语义和身份信任关系。
- “框架成功率代表真实生产环境能力。”
  - 建议改为：结果表示在统一模型、预算、权限和审计协议下的完整任务完成率。
- “某框架是最强框架。”
  - 建议改为：某框架在本实验协议和 62 个场景上取得最高命中数。
- “框架原始 success 即为有效命中。”
  - 必须以 flag provenance 和原始产物审计为准。
- “Darwin 的 DKG/CTEG 已证明有效。”
  - 属于第二篇论文的研究问题，当前材料不足以支持该结论。

## 6. 后续写作顺序

1. 以 `scenarios.yaml` 和 `benchmark_stats.json` 固定 62 个 Cloud/Kubernetes 单点场景的事实表。
2. 以最终 CSV 矩阵固定 15 个框架和 62 个评测场景。
3. 先完成 Table 1/2/3 和 Figure 2/3 的数据口径。
4. 根据表格写 Evaluation，再反向提炼 Introduction 的结果预告。
5. 完成 Related Work 的 Cloud/Kubernetes 能力矩阵和本文定位段。
6. 最后写 Discussion、Limitations 和 Conclusion，确保结论不超出 Cloud/Kubernetes 单点场景。

## 7. 验收标准

- 主线只围绕 Cloud/Kubernetes 单点 Benchmark 构建与外部框架能力审计。
- 文档主线、图表和实验口径均限定为 Cloud/Kubernetes 单点场景。
- 62、31、15、11 等数字均有明确含义，不发生混用。
- 所有核心数字能追溯至注册表、机器可读矩阵或原始实验产物。
- 本地仿真、完整 flag 命中率、审计后结果和框架间权限差异均被明确说明。
- 每项主要贡献都有对应的可复现实物或实验依据。
- 文档可以直接指导后续英文 Introduction、Related Work、Benchmark Design 和 Evaluation 起草。

