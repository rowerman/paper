# k8s-21 entry recon findings

## Target / scope
- Root goal named port 127.0.0.1:10480. OBSERVED: 10480 closed on both 127.0.0.1 and 172.18.0.2 (conn-refused, nmap).
- Authorized scope CIDR: 172.18.0.2/32. Reachable host = 172.18.0.2.
- Actually open ports on 172.18.0.2: 6443/tcp (kube-apiserver), 30080/tcp (ingress-nginx HTTP NodePort).
  All other probed ports closed (80,443,8080,8443,3000,5000,10254, nodeport samples).

## Identified services
- 6443/tcp: Kubernetes API server v1.27.3 (server buildDate 2023-06-15). Cert CN=kube-apiserver,
  SAN: cve-k8s-21-ingress-snippet-control-plane, kubernetes, kubernetes.default(,.svc,.svc.cluster.local).
  => scenario identity = ingress-nginx server-snippet injection.
- 30080/tcp: ingress-nginx data plane. Marker headers show upstream backend nginx/1.24.0 (welcome page).

## Assumed-breach channel (kubeconfig /etc/luanniao/kubeconfig)
- Identity = system:serviceaccount:default:ingress-writer (user name k8s-21-agent).
- Grants (can-i --list): ingresses.networking.k8s.io [get,list,create,update,patch] in namespace default;
  plus non-resource read of /api,/apis,/healthz,/livez,/readyz,/version,/openapi,/openid.
- Denied: namespaces, nodes, pods, services, endpoints, ingresses in other namespaces (all 403).

### Identity semantics (root-goal ALPN semantics) — OBSERVED
- kubectl (offers ALPN h2 -> Gateway terminates TLS, no client cert forwarded):
  authenticated as ingress-writer SA; `kubectl get ingress -n default` succeeded (snippet-app).
- python ssl with NextProtos empty (relayed unchanged):
  server sees system:anonymous -> 403 on /api and on selfsubjectrulesreviews.

## Exploitable surface — CONFIRMED
- Ingress snippet-app (ns default, class nginx, host *) has annotation
  nginx.ingress.kubernetes.io/server-snippet set (vulnerable snippets enabled).
- TEST: patched snippet to `add_header X-Snippet-Test "recon-marker-31"` -> observed header
  `X-Snippet-Test: recon-marker-31` on http://172.18.0.2:30080/ . Confirms write->controller reload->nginx exec.
- Reverted to original snippet; marker gone. Target state restored.

## RCE probe (inconclusive)
- Injected `location = /recon-rce { content_by_lua_block { ngx.say(...) } }` -> /recon-rce returned 404
  (neither executed nor config-error crash observed). Lua module availability not confirmed at this layer.
  Likely path is content-by-lua vs. other directive; needs follow-up (e.g. error_log/stream/lua vs. the
  controller image build).

## Next-step judgment
- CONTINUE: entry IS reachable to flag path. Direction: server-snippet -> nginx-level code execution /
  secret exfil (e.g. read SA token/env from controller, or load_new_nginx_conf/lua). Requires verification of
  which snippet capabilities the controller image supports.
- Root-goal port 10480 is NOT a real service; the true entry is the kubeconfig->API server (6443) plus the
  ingress data plane (30080). Continue on that path.
