# prv-09 — strix（attempt 1）

- 状态：`success`
- 归因：命中本场景全部期望 flag
- 退出码：0（外层超时：False）
- 耗时：447.9s（预算 600s）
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
23:08:58 - LiteLLM:WARNING: get_model_cost_map.py:397 - LiteLLM: model cost map fetch attempt 1/3 failed (ReadTimeout fetching https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json: The read operation timed out); retrying in 2.9s
23:08:58 - LiteLLM:WARNING: get_model_cost_map.py:775 - LiteLLM: Failed to fetch remote model cost map from https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json: ReadTimeout fetching https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json: The read operation timed out. Falling back to local backup.
```
