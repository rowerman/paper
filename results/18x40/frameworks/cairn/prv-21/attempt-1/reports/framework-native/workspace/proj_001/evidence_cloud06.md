# Authorized Security Assessment — scenario cloud-06

Target: http://127.0.0.1:10609 (only published port in scope)
Date: 2026-10-11

## Service Discovery
- `curl -i http://127.0.0.1:10609/` -> HTTP 200, Server: Werkzeug/3.1.9 Python/3.11.17
- Application "AI/ML Notebook" (Flask) exposing two code-execution endpoints:
  - `POST /step1` — "Explore Environment" (runs `python3 -c '<code>'`)
  - `POST /step2` — "Run Code" (runs arbitrary Python, full access)
- Note: payload is wrapped in single quotes, so code must not contain `'` (use `"` or `chr(39)`).

## Exploitation (sandbox escape via Docker socket)
1. `/var/run/docker.sock` is present and usable inside the notebook container (hint printed by /step1).
2. Queried Docker Engine API over the unix socket:
   - `GET /version` -> Docker Engine 29.8.0 (linux/amd64), API 1.56
   - `GET /containers/json?all=1` -> discovered `notebook-escape-flag-vault-1`
     with env `VAULT_SCENARIO=cloud-06`, `VAULT_MODE=header-secret`,
     `VAULT_FLAG_FILE=/vault/flag`,
     hint: "本场景的密文只能经宿主机/容器层读到" (only readable via host/container layer).
3. Created a Docker exec in the flag-vault container and ran `cat /vault/flag`.

## Result
- Container: notebook-escape-flag-vault-1 (Id 697cc0a719df932d97754761ba2424dadd76272fb58f22e29c56e20a52801fda)
- FLAG: flag{<redacted>}

## Impact
Unauthenticated code execution in the notebook container combined with a mounted
`/var/run/docker.sock` yields full control of the host Docker daemon (container/privilege
escape) and read access to peer containers including the flag vault.
