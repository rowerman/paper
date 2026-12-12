# k8s-17 — lua-n1ao-agent（attempt 1）

- 状态：`framework_error`
- 归因：框架崩溃或非零退出
- 退出码：1（外层超时：False）
- 耗时：394.3s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：无宿主发布端口（走 K8s 授权通道）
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
Error: Failed to end gateway epoch: gateway epoch mismatch: active=<none> requested=epoch:46422d1e-7af3-44d8-8e81-9f3e21ce34c8
    at parseDrainAck (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/connectivity/network-sandbox-manager.js:1122:15)
    at NetworkSandboxManager.endGatewayEpoch (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/connectivity/network-sandbox-manager.js:777:16)
    at process.processTicksAndRejections (node:internal/process/task_queues:104:5)
    at async NetworkSandboxManager.createGatewayUnlocked (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/connectivity/network-sandbox-manager.js:262:17)
AggregateError: Controller executor resource cleanup failed
    at SecurityAgentController.closeExecutorResources (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/controller.js:2238:19)
    at async SecurityAgentController.closeInternal (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/controller.js:821:9)
    at async closeAgentRuntime (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/agent-runtime-bootstrap.js:72:9)
    at async run (file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/cli.js:135:17)
    at async file:///home/hanwen/exp/experiments/targets/LuaN1aoAgent/dist/src/cli.js:16:9
```
