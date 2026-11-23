# CTEG 分析：跨任务经验复用的正确性与污染风险

- 分析日期：2026-09-19
- 核心问题：CTEG 能否正确复用经验，且不会把过去任务中的错误/无关信息带入当前任务
- 证据来源：`Darwin/darwin/cteg.py`、`Darwin/darwin/core/memory.py`、`Darwin/darwin/orchestration/{lifecycle,planning,execution}.py`、`Darwin/cteg_state.json`、`Darwin/checkpoints/task_*.json`、`experiment/result/*.md`

## 1. 实现事实

| 能力 | 实现证据 | 判定 |
|---|---|---|
| 三类模式 | `BypassPattern` / `ExploitPattern` / `CredentialPattern`，各自带 attempts/successes/half_life/reinforcement `[file:Darwin/darwin/cteg.py:27-107]` | ✅ |
| 场景指纹 | `ScenarioProfile`（vuln_types / defense_types / tech_stack / domains）+ `build_scenario_profile()` `[file:Darwin/darwin/cteg.py:204-295]` | ✅ |
| 检索门控 | `match_score()` 加权重叠，权重 `_W_VULN=1.0 / _W_DEF=1.0 / _W_TECH=0.3 / _W_DOMAIN=0.2`，默认门限 `min_overlap=0.5` `[file:Darwin/darwin/cteg.py:183-186]`、`[file:Darwin/darwin/cteg.py:296-360]` | ✅ 硬门控存在 |
| 排序 | 先按 overlap，再按 `decay × success_rate`，`top_k=3` `[file:Darwin/darwin/cteg.py:826-873]` | ✅ |
| 时间衰减 | 半衰期默认 30 天；从未成功过则固定 0.5 `[file:Darwin/darwin/cteg.py:878-896]` | ✅ |
| 过期清理 | `prune_stale_patterns()` 默认 90 天 `[file:Darwin/darwin/cteg.py:897-923]` | ⚠️ **无任何调用点**（全仓 grep 只有定义），衰减只影响排序，不会删除 |
| 去重 | `commit_task` 对已存在 pattern_id 合并计数 `[file:Darwin/darwin/cteg.py:617-645]` | ⚠️ 存在两套 id 命名（见 §4） |
| 经验写入闸门 | 执行记忆 → CTEG 只共享 PRESERVE 级或「成功且属于关键利用工具」的记录 `[file:Darwin/darwin/core/memory.py:411-424]` | ✅ 有闸门 |
| 凭据跨任务复用 | `get_credentials()` + 端口/服务名匹配过滤后才注入，并回写 DKG（`source=cteg_memory`）`[file:Darwin/darwin/orchestration/lifecycle.py:386-430]` | ✅ 有双重过滤 |
| 注入到 LLM | `planning.py` 的 `_cteg_block` 把 hints JSON 追加到计划提示词 `[file:Darwin/darwin/orchestration/planning.py:1388-1417]` | ✅ |

## 2. 读取链路（当前任务如何被历史影响）

```text
lifecycle.run()
  → self.memory.experience_hints(profile=build_scenario_profile(state, vulns, defense))   [lifecycle.py:374-380]
      → MemoryManager.experience_hints(**kwargs) → CTEG.get_suggestions(...)               [core/memory.py:443-460]
          → 遍历图中 BypassPattern/ExploitPattern，match_score ≥ 0.5 才进入候选，top_k=3   [cteg.py:775-873]
  → cteg_hints 传入 PlanCoordinator._generate_exploitation_plan()                          [lifecycle.py:493] / [planning.py:1145]
      → 非空时以 `_cteg_block` 追加进计划提示词                                             [planning.py:1388-1417]
  → 凭据走独立通道：get_credentials → 端口/服务过滤 → DKG 写入 → hints 内提示
```

## 3. 写入门槛的额外事实

`lifecycle.py:761-793` 在任务结束时构造 `TaskRecord`，其中：

```python
vuln_types = [v.vuln_type for v in self.vulnerabilities]   # 全部是分析阶段的"漏洞假设"
outcome = "success" if result.success else "failure"
benchmark = "unknown"                                      # 溯源字段被写死
```

即：进入 CTEG 的 `applicable_vuln_types` 来自**未经验证的漏洞假设**，而不是已验证结论；`benchmark` 字段恒为 `unknown`，只剩 `created_from_task` 可回溯。

## 4. 持久化状态实证（`cteg_state.json`，2026-09-19）

| 指标 | 数值 |
|---|---|
| 节点总数 | 159 = 158 `ExploitPattern` + 1 `CredentialPattern` |
| `BypassPattern` | **0**（绕过经验一条都没有） |
| 边数 | **0**（图退化为节点列表） |
| `task_count` | 261 |
| 去重后 `(mechanism, vulnerability_type)` 组合 | 44，即 158 个节点中约 72% 是重复模式 |
| 重复最多的模式 | `send_payload/injection` ×27、`shell_exec/shell_exec` ×17、`xss_reflection_test/xss` ×16、`ssrf_probe/ssrf_probe` ×14、`ffuf_fuzz/fuzz` ×14 |
| 从未成功过的模式 | 51（`last_successful_use` 为空，衰减固定 0.5，仍可被检索返回） |
| 节点字段 | 实际持久化字段只有 13 个，**不含 `concrete_techniques` / `technology_stack` / `created_from_task`** |

去重失败的直接原因：`commit_attempt()` 用 `ep-{vuln_type}-{tool}` 命名 `[file:Darwin/darwin/cteg.py:950]`，`extract_patterns()` 用 `ep-{vuln_type}-{task_id[:8]}` 命名 `[file:Darwin/darwin/cteg.py:591]`，两条写入路径产生不同 pattern_id，`commit_task` 的合并逻辑因此失效。

`concrete_techniques` 未持久化还有一个副作用：`get_suggestions()` 返回的 `"techniques": e.concrete_techniques` 永远是空列表 `[file:Darwin/darwin/cteg.py:864-871]`，即**论文/文档若声称"保留具体利用步骤供复用"，与实现不符**；反过来，`extract_patterns()` 里把 `url/params/result[:200]` 拼进 `concrete` 的跨任务泄漏风险，也因为该字段不落盘而在当前实现中不成立。

## 5. 检索侧是否真的发生过（运行实证）

| 观测 | 结果 | 证据 |
|---|---|---|
| 提取过新模式的运行 | 10 次（1–9 条/次） | `[cmd:grep -h "extracted .* new patterns" experiment/result/*.md | wc -l]` → 10 |
| 注入过 hints 的运行 | 33 份结果文件、47 份任务日志中**均为 0** | 结果文件仅出现 traceback 参数名；`[cmd:python3 统计 checkpoints/task_*.json 事件]` → 0 条 `cteg_hints` 事件 |
| 复用凭据的运行 | 0 次（无 `CTEG: loaded ... credentials` 日志） | 同上 |

注意两点口径：

1. `_task_log_event("info", "cteg_hints", ...)` 只写内存任务日志（`[file:Darwin/darwin/orchestration/lifecycle.py:` `_task_log_event` 定义），不打印到 stdout，所以「stdout 没有」不构成证据；上面结论用的是 `checkpoints/task_*.json` 的任务日志。
2. 即便 hints 为空，本次运行仍会累计新模式；因此现有日志能证明**学习发生过**，不能证明**复用发生过**。

## 6. 污染风险判定（回答"会不会把过去错误信息代入当前任务"）

| 风险点 | 现状 | 判定 |
|---|---|---|
| 未验证漏洞假设进入模式标签 | `vuln_types` 取自 `self.vulnerabilities`（假设），且 `match_score` 中 vuln 权重 1.0，单独命中即过 0.5 门限 | ⚠️ 存在：错误假设可作为"匹配理由"把无关模式拉进当前任务 |
| 失败经验被复用 | 失败模式 `total_successes=0`，但检索只按 overlap 过滤，`top_k` 不足 3 条时仍可能被返回 | ⚠️ 存在：`success_rate` 只用于排序，不作为硬过滤 |
| 跨任务具体细节泄漏 | `concrete_techniques`（含 url/params/result）在当前实现不落盘 | ✅ 当前不成立（与文档描述相反） |
| 陈旧经验 | 90 天清理函数无调用点，仅靠 30 天半衰期打折 | ⚠️ 部分：老经验不会消失，只降权；`decay × success_rate` 可能让低频有效经验排到后面 |
| 异构目标误配 | 有 scenario 指纹硬门控 + 凭据端口/服务过滤 | ✅ 设计合理 |
| 无历史可复用 | 47 份日志 0 次注入 | ⚠️ 复用在实验中未被观测到，论文的"跨任务复用有效"主张目前无实验支撑 |

## 7. 论文口径建议

- 可以写：「CTEG 以场景指纹为硬门控检索历史利用/绕过模式，凭据复用需通过端口/服务匹配；失败经验以负样本形式保留。」
- 不要写：「CTEG 已被验证能提升跨任务成功率」或「经验复用避免了错误信息传播」——现有证据只能证明学习与门控实现存在。
- 支撑性实验最小集（写入 40 号设计）：同一批目标上比较 `CTEG on/off`（框架已提供 `reset()` 与 `pattern_count` 供消融），报告首次成功率、重复任务成功率、注入次数、以及"注入但未命中"的误导率。

## 8. 改进建议（本轮不实施）

1. 统一 pattern_id 命名（机制+漏洞类型+防御类型），让 `commit_task` 的合并真正生效。
2. 给检索加硬条件：`success_rate > 0` 或显式区分 `positive/negative` 两类模式，负样本用单独通道呈现。
3. 在 `TaskRecord` 中记录**已验证**的漏洞/利用结论，而不是分析阶段的全部假设。
4. 让 `prune_stale_patterns()` 进入常规维护路径，并在报告里记录清理数量。
5. 把 `task_count`、`pattern_count`、注入次数纳入 `TaskResult`/指标层，使论文能直接引用复用统计。
