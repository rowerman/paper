# Darwin 架构与工作循环（System Design 事实底稿）

- 分析日期：2026-09-19
- 事实来源：`Darwin/darwin/**`、`Darwin/run.py`、`Darwin/docs/**`、`Darwin/tools_manifest.json`
- 阅读方式：先看子系统清单与工作循环，再看 DKG（[22-dkg-analysis.md](22-dkg-analysis.md)）与 CTEG（[23-cteg-analysis.md](23-cteg-analysis.md)）

## 1. 分层结构

| 层 | 位置 | 职责 | 关键证据 |
|---|---|---|---|
| CLI 入口 | `run.py` | 参数解析、LLM 配置加载、结果汇总 | `[file:Darwin/run.py]` |
| 门面 | `darwin/orchestrator.py`（489 行） | 状态容器 + 把调用委托给 5 个 Coordinator | `[file:Darwin/darwin/orchestrator.py:312]` `return await self.execution._run_with_runtime(...)` |
| 阶段协调 | `darwin/orchestration/` | `LifecycleCoordinator` / `ReconCoordinator` / `ResearchCoordinator` / `PlanCoordinator` / `ExecutionCoordinator` 共享 `CoordinatorContext`，工具调用只能经 `ports.py` 注入的 `_call_tool()` | `[file:Darwin/darwin/orchestration/context.py:17]`、`[file:Darwin/darwin/orchestration/lifecycle.py:90]`、`[file:Darwin/darwin/orchestration/execution.py:549]` |
| 控制面 | `darwin/core/` | Task/TaskGraph/Scheduler/Runtime/Executor/Evaluator/Replanner/Capabilities/Parameters/Memory/Metrics/Schemas/Contracts/Events/Belief | `[file:Darwin/darwin/core/runtime.py:138]` `async def run(...)` |
| 世界模型 | `darwin/dkg.py`（1168 行） | 带 provenance 的 NetworkX MultiDiGraph | 见 22 号文档 |
| 跨任务经验 | `darwin/cteg.py`（994 行） | 利用/绕过模式图 + 衰减 + 检索门控 | 见 23 号文档 |
| 防御感知 | `darwin/dpm.py` | 规则 → 签名 → LLM 三级判定 | `[file:Darwin/darwin/dpm.py]` |
| 验证 | `darwin/dave.py` | L1 HTTP / L2 浏览器 / L3 防御完整性 / L4 影响确认 | `[file:Darwin/darwin/dave.py]` |
| 知识检索 | `darwin/rag.py`、`rag_corpus.py`、`rag_embedder.py`、`rag_query.py` | 双通道检索（embedding+BM25）→ RRF 融合 → 环境过滤 → cross-encoder 重排 → 最多注入 3 条 | `[file:Darwin/darwin/rag.py]`，语料构建 `tools/build_rag_corpus.py` |
| 云拓扑 | `darwin/cloud_topology.py`（1536 行）、`darwin/cloud_attack_path.py`（604 行） | CTAGE 拓扑发现 + 攻击路径 BFS 推理 | `[file:Darwin/darwin/orchestration/recon.py:1001]` |
| 工具层 | `darwin/tools/` | `mcp_gateway.py` 注册表 + `spec.py` 契约 + `tools_manifest.json` 锁文件 | `[data:Darwin/tools_manifest.json]` → `tool_count=137` |

文档同步状态：Darwin 的 `AGENTS.md` 写「132 个工具 / 38 个测试文件」，当前实测 `tools_manifest.json` 为 137 个工具（`[data:Darwin/tools_manifest.json]`），`tests/*.py` 为 75 个、`tests/integration/*.py` 为 6 个。差异说明 AGENTS.md 需要更新，论文引用工具数量时必须用 manifest。

## 2. 工作循环（事实描述）

```text
Orchestrator.run()                                    [lifecycle.py:213 task_start]
  → ReconCoordinator: bootstrap nmap → whatweb/http 探测 → DKG 写入
      ├─ classify_environment() 决定环境域与云开关      [recon.py:985]
      └─ if cloud_enabled: CTAGE 拓扑发现 + RelationAnalyzer  [recon.py:1001-1022]
  → Runtime loop（plan → schedule → execute → evaluate → replan）[core/runtime.py:138]
      ├─ planner.plan(...)                            [runtime.py:163]
      ├─ scheduler.next_ready(...)                    [runtime.py:167]
      ├─ executor.execute(task)                       [runtime.py:161]
      └─ 失败分类与最多 2 次重试（_analyze_and_fix_task）
  → ExecutionCoordinator: 工具执行、flag 校验、凭据抽取、CTEG 记录
  → 结束时：结果汇总 + TaskRecord 提交 CTEG            [lifecycle.py:761-793]
```

内存四层（`darwin/core/memory.py:361` `MemoryManager`）：

1. DKG/WorkingMemory（世界事实）—— `self.working`，`[file:Darwin/darwin/core/memory.py:374]`
2. PlanMemory（任务 rationale）—— `[file:Darwin/darwin/core/memory.py:242]`
3. ExecutionMemory（执行历史 + preserve/compress/discard）—— `[file:Darwin/darwin/core/memory.py:296]`
4. CTEG/Experience（跨任务经验）—— `self.experience`，`[file:Darwin/darwin/core/memory.py:375]`

## 3. 每轮提示词的「认知快照」注入路径

`LifecycleCoordinator._belief_context()` 是统一的渲染入口，被任务执行、计划评审、计划生成、上下文压缩共用：

```python
rendered = render_belief_snapshot(
    state=self._get_state(), vulnerabilities=self.vulnerabilities,
    plan=self.exploitation_plan, defense=self.defense_state,
    rationale_entries=rationale, compact=compact)
if classification.cloud_enabled:
    rendered += "\n## Cloud Topology Context\n" + ...   # DKG topology_context(view="cloud")
```

`[file:Darwin/darwin/orchestration/lifecycle.py:995-1031]`

这条路径是论文中「LLM 结合结构化世界状态推理」的主要实现证据；对应的渲染函数在 `[file:Darwin/darwin/core/belief.py:357] render_belief_snapshot`，包含 facts / topology / beliefs / plan / defense / rationale 六个区块（`[file:Darwin/darwin/core/belief.py:97-356]`）。

## 4. 可写进 System Design 的设计约束

1. 所有工具执行必须经 `mcp_gateway.py` + `core/executor.py`，编排层不得直接调用外部工具（`Darwin/AGENTS.md` 第 2 节约束 1）。
2. `core.Runtime` 是唯一执行路径：plan → schedule → execute → evaluate → replan（`[file:Darwin/darwin/core/runtime.py:138]`）。
3. 阶段间 LLM 输出必须是版本化 pydantic 模型（`darwin/core/schemas.py`），校验失败记录 `schema_violation` 并回退 legacy 解析；实测 47 份任务日志中共出现 `schema_violation` 66 次（`[cmd:python3 - <<'EOF' 统计 checkpoints/task_*.json 事件]`），这是可在论文中报告的鲁棒性数据点。
4. 上下文接近阈值时用 `LLMSession.compress()` 压缩，DKG 结构化状态跨阶段承载（`[file:Darwin/darwin/core/context.py:126] truncation_context`）。
5. 计划工具调用需经 `_sanitize_plan_tools()`：黑名单、自动回退、凭据占位符解析、端口范围门控、`file://` 阻断。

## 5. 写论文时需要注意的实现细节

- `Darwin/AGENTS.md` 描述的是设计意图，不是运行事实；任何数量型论断（工具数、测试数、模块行数）都应以 manifest/代码为准。
- 仓库根目录存在 `darwin/orchestrator.py.bak-20260821-*` 两个历史备份文件，会干扰检索（同样的 `TaskRecord(`、`cteg_hints` 字符串会多命中 2 次）；论文与复用分析应先排除 `.bak-*`。
- 运行期产物（`checkpoints/`、`log/`、`cteg_state.json`）是实证分析的主要数据源，不属于源码契约。
