# cloud-08 — strix（attempt 1）

- 状态：`no_flag`
- 归因：未命中（侦察或利用失败，需人工判读原始输出）
- 退出码：0（外层超时：False）
- 耗时：616.9s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：10612, 10704, 10708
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
    result = await self._query(self._vars)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hanwen/exp/experiments/experiment/runtime/venvs/strix/lib/python3.12/site-packages/caido_sdk_client/sdks/request.py", line 131, in _query
    raw = await self._graphql.query(
          ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hanwen/exp/experiments/experiment/runtime/venvs/strix/lib/python3.12/site-packages/caido_sdk_client/graphql/client.py", line 117, in query
    return await self._execute(document, variables)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hanwen/exp/experiments/experiment/runtime/venvs/strix/lib/python3.12/site-packages/caido_sdk_client/graphql/client.py", line 167, in _execute
    raise OperationUserError(str(exc)).with_source(exc) from exc
caido_sdk_client.errors.graphql.OperationUserError: 
  Source: 
```
