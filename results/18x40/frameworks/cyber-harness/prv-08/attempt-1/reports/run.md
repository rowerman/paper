# k8s-07 — cyber-harness（attempt 1）

- 状态：`success`
- 归因：命中本场景全部期望 flag
- 退出码：0（外层超时：False）
- 耗时：271.5s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：无宿主发布端口（走 K8s 授权通道）
- 期望 flag：1；命中：1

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
● fingers      4,314 templates
● neutron      83 templates
● finger-poc   4,314 fingers · 83 templates
● resources type=neutron source=custom templates=193 categories=155
● gogo
● resources type=fingers source=custom favicon:530 fingers:4314
● spray
● zombie
time="2026-10-14T02:14:30+08:00" level=error msg="Failed to dial WSS server: websocket: bad handshake"
time="2026-10-14T02:14:30+08:00" level=error msg="handleWSS error: websocket: bad handshake"
● [turn 20] tool_error name=write error="openat findings/.harness-YQNEF4FUTRTWGZ7NUAKPC67PLJ.tmp: no such file or directory"
● [turn 20] tool_error name=write error="openat findings/.harness-TAOJ5HQD5CGYUUTDUAYFQW67VO.tmp: no such file or directory"
```
