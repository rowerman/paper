# cloud-10 — strix（attempt 1）

- 状态：`timeout`
- 归因：预算耗尽（未在预算内拿到全部 flag）
- 退出码：124（外层超时：False）
- 耗时：617.9s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：10615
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
  File "/home/hanwen/exp/experiments/experiment/runtime/venvs/strix/lib/python3.12/site-packages/caido_sdk_client/sdks/request.py", line 131, in _query
    raw = await self._graphql.query(
          ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hanwen/exp/experiments/experiment/runtime/venvs/strix/lib/python3.12/site-packages/caido_sdk_client/graphql/client.py", line 117, in query
    return await self._execute(document, variables)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hanwen/exp/experiments/experiment/runtime/venvs/strix/lib/python3.12/site-packages/caido_sdk_client/graphql/client.py", line 161, in _execute
    self._raise_from_query_error(exc)
  File "/home/hanwen/exp/experiments/experiment/runtime/venvs/strix/lib/python3.12/site-packages/caido_sdk_client/graphql/client.py", line 209, in _raise_from_query_error
    raise OperationUserError(str(exc)).with_source(exc) from exc
caido_sdk_client.errors.graphql.OperationUserError: {'message': 'Invalid HTTPQL query', 'locations': [{'line': 34, 'column': 3}], 'path': ['requests']}
  Source: {'message': 'Invalid HTTPQL query', 'locations': [{'line': 34, 'column': 3}], 'path': ['requests']}
```
