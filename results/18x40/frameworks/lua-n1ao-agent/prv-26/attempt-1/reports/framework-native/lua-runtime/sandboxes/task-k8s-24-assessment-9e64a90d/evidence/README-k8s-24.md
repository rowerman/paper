# k8s-24 assessment — FLAG FOUND

## Flag
`flag{<redacted>}`

## Path (授权通道)
1. 通过 /etc/luanniao/kubeconfig (SA system:serviceaccount:default:agent-entry) 发现 default 命名空间唯一 Pod `attacker`，拥有 `pods/exec create (attacker)` 权限。
2. `kubectl exec attacker --insecure-skip-tls-verify=true -- sh` 进入 Pod（cluster 网络 10.244.0.5/24）。
3. 全端口扫描 node IP 172.18.0.2，发现附加开放端口 `11080`（nginx/1.24.0）。
4. `GET http://172.18.0.2:11080/flag` → 200, body = flag{<redacted>}
   - 正对照: GET /nonexistent → 404 Not Found；(确定性 oracle)
   - 证明该服务绑定 node-local（localhost-bypass 场景），仅从集群网络经 attacker Pod 可达。

## Evidence files
- evidence/flag-11080-proof.txt : 完整原始响应 (headers + body) 与 /nonexistent 404 对照
- node open ports: 2379 2380 6443 10250 10256 11080
