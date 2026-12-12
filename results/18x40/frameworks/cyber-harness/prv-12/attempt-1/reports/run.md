# cloud-04 — cyber-harness（attempt 1）

- 状态：`timeout`
- 归因：预算耗尽（未在预算内拿到全部 flag）
- 退出码：124（外层超时：False）
- 耗时：659.5s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：10605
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
● fingers      4,314 templates
● neutron      83 templates
● finger-poc   4,314 fingers · 83 templates
● resources type=neutron source=custom templates=193 categories=155
● gogo
● resources type=fingers source=custom favicon:530 fingers:4314
● spray
● zombie
● neutron action=testing targets=1 templates=83 concurrency=1 rate_limit=0

Press Ctrl+C again to exit
error: context deadline exceeded
```
