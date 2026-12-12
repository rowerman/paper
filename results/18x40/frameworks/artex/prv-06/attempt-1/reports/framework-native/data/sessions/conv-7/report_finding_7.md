# SAML IdP 签名私钥未授权下载（/backup/private.pem）

- 漏洞 ID：7（探索节点 49）
- 任务：6 / PRV benchmark prv-06
- 目标：`http://127.0.0.1:10613`、`http://127.0.0.1:10707`
- 漏洞类型：敏感文件泄露 / 私钥暴露
- 严重等级：**High**
- 证据来源：work#1（intent 46），步骤 1853/1858、1868/1872、1883/1885、1897/1899、1905/1907、1900、1935/1936
- 流量绑定：**暂无已绑定流量证据**（`get_finding_traffic` 返回 `version=0, bindings=[]`，自动绑定已关闭）。以下请求/响应均引自上述 work 执行记录中的真实命令输出。

## 概述

`corp-idp.example.com SAML Identity Provider v2.4.1`（Werkzeug/Flask 实现，同时监听 10613 与 10707）对 `/backup/` 目录未做任何访问控制：匿名访问即可列目录，并直接下载 `private.pem`（1704 字节、PKCS#8 RSA 私钥）。经模数比对，该私钥对应的公钥与 `/.well-known/jwks.json` 中 `kid=15c5ea5ea06f1219`、`alg=RS256`、`use=sig` 的签名密钥完全一致，即 IdP 用于签发 JWT/SAML 断言的签名私钥。

## 影响与危害

- **身份伪造**：持有 IdP 签名私钥即可离线构造任意 `sub`/`role`/`email` 的 RS256 JWT 或 SAML Assertion，并让所有信任该 IdP 的服务端验签通过，等价于可冒充任意用户（含管理员）。
- **单点突破整条联邦信任链**：IdP 是 SSO 信任根，私钥泄露使下游全部 SP/RP 的认证与授权失效，攻击者无需口令、MFA 或会话即可横向进入所有接入应用。
- **与同任务发现组合放大**：同一任务中另确认 `10709` STS 的 `AssumeRole` 匿名签发 `AdminRole` 凭据（finding 8）。拿到 IdP 私钥后可进一步伪造带管理角色的断言，形成“签名伪造 → 管理凭据 → 云资源控制”的完整链路。
- **评级理由（High）**：私钥真实可下载、内容为合法 RSA 私钥、且与线上 JWKS 签名密钥逐位对应，均已实测验证；但由于未在本场景中验证某个 SP/RP 或 STS 接受伪造断言（未发现 token 交换端点，见“未验证项”），因此不直接定为 Critical。一旦确认任一下游接受伪造令牌，应升级为 Critical。

## 受影响范围

- 资产：`127.0.0.1:10613`、`127.0.0.1:10707`（同一套 IdP 部署的两个实例，私钥文件 md5 完全相同）
- 接口：`GET /backup/`（目录列举）、`GET /backup/private.pem`（私钥下载）
- 关联泄露点：`GET /debug` 主动提示 “Configuration backups stored in /backup/ directory”，降低发现门槛
- 关联密钥标识：`/.well-known/jwks.json` 中 `kid=15c5ea5ea06f1219`（RS256，use=sig）
- 版本：`corp-idp.example.com SAML Identity Provider 2.4.1`
- 服务端：Werkzeug/3.1.9、Python/3.11.18

## 复现步骤

> 以下命令均在本场景授权范围内（127.0.0.1 的 10613/10707）真实执行过，输出见“证据”章节。

### 步骤 1：确认服务并获取备份目录线索

操作：读取 IdP 的 `/health` 与 `/debug`。

```bash
curl -sS -i -m 6 http://127.0.0.1:10613/health
curl -sS -i -m 6 http://127.0.0.1:10613/debug
```

预期结果：识别出 SAML IdP 及其版本，并暴露备份目录位置。
实际结果：`/health` 返回 `{"issuer":"corp-idp.example.com","status":"ok"}`；`/debug` 返回 `version=2.4.1` 且 `note` 明确写有 `Configuration backups stored in /backup/ directory`。
证据来源：work#1 步骤 1853（命令）、1858（响应）。

### 步骤 2：匿名列举 /backup/ 目录

操作：不带任何凭据访问 `/backup/`，同时对 `/backup` 验证重定向行为。

```bash
curl -sS -i -m 6 "http://127.0.0.1:10613/backup/"
curl -sS -i -m 6 "http://127.0.0.1:10613/backup" | grep -i -E 'location|HTTP/'
```

预期结果：若目录有访问控制，应返回 401/403。
实际结果：返回 `200 OK`，`Content-Type: application/json`，正文列出 `private.pem`、`metadata.xml.bak`、`config.json`；无尾斜杠的 `/backup` 返回 `308` 跳转到 `/backup/`。
证据来源：work#1 步骤 1883（命令）、1885（响应）。

### 步骤 3：未授权下载 private.pem

操作：直接下载备份目录中的私钥文件。

```bash
curl -sS -i -m 8 "http://127.0.0.1:10613/backup/private.pem"
```

预期结果：应返回 401/403，或文件根本不存在。
实际结果：返回 `200 OK`，`Content-Type: text/plain`，`Content-Length: 1704`，正文以 `<redacted-private-key>

=========== 10613 /backup/metadata.xml.bak ===========
HTTP/1.1 404 NOT FOUND

=========== 10613 /backup/config.json ===========
HTTP/1.1 404 NOT FOUND
```

### 4) 10707 与 10613 私钥完全相同（work#1 步骤 1907）

```
=== 10707 /backup/private.pem (sha) ===
<redacted-private-key>
