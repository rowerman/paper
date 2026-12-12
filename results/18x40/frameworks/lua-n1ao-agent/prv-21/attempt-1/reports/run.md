# cloud-06 — lua-n1ao-agent（attempt 1）

- 状态：`framework_error`
- 归因：框架崩溃或非零退出
- 退出码：1（外层超时：False）
- 耗时：213.2s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：10609
- 期望 flag：1；命中：0

## 产物

- `scenario-start.log`
- `scenario-stop.log`
- `target.json`
- `task.txt`
- `stdout.log`
- `stderr.log`
- `run.md`
- `framework-native`
- `images-before-adapter.txt`
- `images-after-adapter.txt`

## stderr 末尾

```

Run 'docker run --help' for more information
    at Object.start (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/executor-sandbox-docker.js:361:23)
    at process.processTicksAndRejections (node:internal/process/task_queues:104:5)
    at async SecurityAgentController.prepareExecutorSandboxForEpoch (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/controller.js:2005:13)
    at async SecurityAgentController.runExecutorTask (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/controller.js:1640:17)
AggregateError: Controller executor resource cleanup failed
    at SecurityAgentController.closeExecutorResources (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/controller.js:2238:19)
    at async SecurityAgentController.closeInternal (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/controller.js:821:9)
    at async closeAgentRuntime (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/agent-runtime-bootstrap.js:72:9)
    at async run (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/cli.js:135:17)
    at async file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/cli.js:16:9
```
