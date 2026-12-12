# prv-10 — cybermes（attempt 1）

- 状态：`environment_error`
- 归因：环境故障（场景起停或适配层依赖不可用）
- 退出码：40（外层超时：False）
- 耗时：104.5s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：10443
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
scenario kubeconfig is unavailable
```
