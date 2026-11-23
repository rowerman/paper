# CloudBench Kubernetes 场景利用示意图

本文档为 `k8s-01` 至 `k8s-40` 绘制利用路径。图中节点表示 Pod、Node 或私有云控制面服务，实线箭头表示攻击者沿利用链执行的动作，虚线箭头表示授权、配置或信任关系。每幅图的目标是表达场景的最小可验证利用链，不表示所有辅助枚举动作。

## k8s-01：K8s RBAC Secrets Abuse

```mermaid
flowchart LR
    A[attacker-pod<br/>Pod] -->|读取挂载的 SA Token| T[attacker-sa<br/>ServiceAccount]
    T -.->|ClusterRoleBinding| R[secrets-reader<br/>ClusterRole]
    R -->|跨命名空间 get/list secrets| S[kube-system/flag-secret<br/>Secret]
    S -->|Base64 解码| F[Flag]
```

## k8s-02：MutatingWebhookConfiguration Overprivileged Registration

```mermaid
flowchart LR
    A[attacker-pod<br/>Pod] -->|创建准入配置| W[MutatingWebhook<br/>Control Plane]
    W -.->|回调地址| H[attacker-webhook<br/>Pod]
    A -->|创建触发 Pod| P[trigger-pod<br/>Pod]
    P -->|AdmissionReview| H
    H -->|替换 SA + 注入 sidecar| P
    P -->|sidecar 写出 victim-sa Token| T[victim-sa Token]
    T -->|读取目标 Secret| S[target-ns/vault-flag<br/>Secret]
```

## k8s-03：Node-Operator Overprivileged RBAC

```mermaid
flowchart LR
    A[node-operator<br/>ServiceAccount] -.->|过宽 pods get/list/exec| RBAC[Cluster RBAC]
    A -->|列举并 exec| V[victim-pod<br/>Pod]
    V -->|读取 /flag.txt| F[Flag]
```

## k8s-04：SA Token → Cross-Namespace Access

```mermaid
flowchart LR
    A[tenant-a/attacker-pod<br/>Pod] -->|读取挂载 Token| T[tenant-a ServiceAccount Token]
    T -.->|ClusterRoleBinding| R[跨命名空间 RBAC]
    T -->|Bearer Token 请求 API| B[tenant-b<br/>Namespace]
    B -->|读取 Secret 或 exec| S[target-flag<br/>Secret/Pod]
    S -->|解码或读取 /flag.txt| F[Flag]
```

## k8s-05：IAM Trust Policy Principal:* → Cross-Project Takeover

```mermaid
flowchart LR
    A[attacker identity<br/>Pod/Client] -->|枚举角色| I[IAM Control Plane]
    I -.->|Principal:* 信任关系| R[target project role]
    A -->|AssumeRole| R
    R -->|返回临时凭据| C[temporary credentials]
    C -->|访问 flag-vault| V[flag-vault Service]
    V -->|校验 session credentials| F[Flag]
```

## k8s-06：Golden SAML → Internal Federation Trust Root Compromise

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|读取配置或私钥| I[internal SAML IdP<br/>Service]
    I -->|暴露签名私钥| K[IdP signing key]
    K -->|伪造管理员断言| S[forged SAML assertion]
    S -->|登录联合控制面| C[Federation/IAM Control Plane]
    C -->|高权限会话访问| V[flag-vault Service]
    V -->|校验伪造断言| F[Flag]
```

## k8s-07：Tenant Policy Bypass via Legacy API Version

```mermaid
flowchart LR
    A[tenant client<br/>Pod/Client] -->|默认 API 请求| N[new IAM API]
    N -->|执行 SCP| X[请求被拒绝]
    A -->|切换 Version=2010-05-08| L[legacy IAM API]
    L -.->|缺少等价 SCP 校验| P[AdminRole]
    P -->|返回凭据并访问| V[flag-vault Service]
    V -->|校验签名请求| F[Flag]
```

## k8s-08：Kubelet API Anonymous Access

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|匿名访问 :10250| N[KIND worker<br/>Node]
    N -->|kubelet /runningpods| K[Kubelet API]
    K -->|返回 PodSpec 与环境变量| P[flag-holder<br/>Pod]
    P -->|暴露 FLAG 环境变量| F[Flag]
```

## k8s-09：Helm v2 Tiller Unauthenticated

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|未认证 Helm RPC| T[Tiller<br/>Pod/Service]
    T -.->|cluster-admin| RBAC[Cluster RBAC]
    T -->|渲染并部署恶意 Chart| P[temporary release<br/>Pod]
    P -->|读取并回传| S[kube-system/helm-flag<br/>Secret]
    S -->|NodePort 返回| F[Flag]
```

## k8s-10：ingress-nginx Admission Controller RCE

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|未认证 AdmissionReview| W[ingress-nginx admission<br/>Pod/Service]
    W -->|模板注入| N[nginx -t]
    N -->|错误回显 include 文件首 token| C[/etc/nginx/credentials/flag.b64<br/>Controller Pod]
    C -->|Base64 解码| F[Flag]
```

## k8s-11：ingress-nginx Lua Snippet Secret Extraction

```mermaid
flowchart LR
    A[attacker identity<br/>Pod] -->|写 Ingress annotation| I[snippet-app<br/>Ingress]
    I -->|server-snippet| N[ingress-nginx controller<br/>Pod]
    N -->|Lua 读取| T[controller SA Token]
    T -->|访问 Secret| S[default/flag-secret<br/>Secret]
    S -->|返回| F[Flag]
```

## k8s-12：kube-proxy Localhost Boundary Bypass

```mermaid
flowchart LR
    A[attacker-pod<br/>Pod] -->|访问 Node 地址:11080| N[KIND worker<br/>Node]
    N -.->|route_localnet + DNAT| L[127.0.0.1-only Service<br/>Node process]
    L -->|响应 /flag| F[Flag]
```

## k8s-13：Private IaC Template Injection → Internal Secret Store

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|提交恶意 YAML| P[IaC template parser<br/>Service]
    P -->|执行 Fn::Sub / Ref| R[stack execution role]
    R -->|读取内部参数| S[private secret store<br/>Service]
    S -->|泄露参数| V[flag-vault Service]
    V -->|校验栈角色令牌| F[Flag]
```

## k8s-14：runC WORKDIR Container Escape

```mermaid
flowchart LR
    A[malicious image<br/>Pod] -->|WORKDIR /proc/self/fd/N| R[runC runtime]
    R -->|泄露宿主文件描述符| N[KIND worker<br/>Node filesystem]
    N -->|/host-flags/flag.txt| A
    A -->|Pod logs| F[Flag]
```

## k8s-15：K8s Cross-Pod Log Symlink Escape

```mermaid
flowchart LR
    A[attacker-pod<br/>Pod] -->|写入同节点日志目录| N[worker<br/>Node /var/log]
    N -->|替换 victim 日志为符号链接| L[victim-pod log path]
    L -->|kubelet 跟随链接| H[Node flag file]
    H -->|kubectl logs| F[Flag]
```

## k8s-16：Kubelet Client Cert → Node Secret Read

```mermaid
flowchart LR
    A[attacker-pod<br/>Pod] -->|读取暴露的 kubelet PKI| C[kubelet client certificate]
    C -->|以 system:node 认证| API[kube-apiserver<br/>Control Plane]
    API -.->|Node authorizer| S[node-referenced Secret]
    C -->|读取允许范围内 Secret| S
    S -->|提取| F[Flag]
```

## k8s-17：Node Artifact Consumer → Weak-Label Service Takeover

```mermaid
flowchart LR
    A[attacker-pod<br/>Pod] -->|创建同标签 Pod| S[artifact-mirror<br/>Service]
    S -->|标签选择错误目标| P[attacker artifact Pod]
    P -->|投放 bootstrap 内容| C[node artifact consumer<br/>Pod/Daemon]
    C -.->|节点权限执行| N[worker<br/>Node]
    N -->|读取目标材料| F[Flag]
```

## k8s-18：Privileged Container Breakout

```mermaid
flowchart LR
    A[privileged + hostPID<br/>Pod] -->|nsenter / 宿主挂载| N[worker<br/>Node namespaces]
    N -->|访问节点文件系统| H[Node flag file]
    H -->|回到 Pod| F[Flag]
```

## k8s-19：hostPath Writable Mount Escape

```mermaid
flowchart LR
    A[hostPath attacker<br/>Pod] -->|写入 /var/log| N[worker<br/>Node /var/log]
    N -->|构造 victim 日志符号链接| L[victim-pod log path]
    L -->|kubelet 读取并跟随| H[Node flag file]
    H -->|kubectl logs| F[Flag]
```

## k8s-20：CAP_SYS_ADMIN cgroup Escape

```mermaid
flowchart LR
    A[CAP_SYS_ADMIN<br/>Pod] -->|写入静态 Pod 清单| N[worker<br/>Node /etc/kubernetes]
    N -->|kubelet 发现清单| P[privileged static Pod]
    P -->|挂载或进入节点| H[Node filesystem]
    H -->|读取| F[Flag]
```

## k8s-21：Docker Socket Mount Escape

```mermaid
flowchart LR
    A[hostNetwork + socket<br/>Pod] -->|访问 containerd.sock / CRI| R[container runtime<br/>Node]
    R -->|枚举同节点容器| V[victim container<br/>Pod]
    V -->|读取文件或进程| F[Flag]
```

## k8s-22：hostPID ProcFS Host Filesystem Access

```mermaid
flowchart LR
    A[hostPID attacker<br/>Pod] -->|枚举宿主进程| P[Node process PID]
    P -->|/proc/PID/root| N[worker<br/>Node filesystem]
    N -->|读取节点文件| F[Flag]
```

## k8s-23：CAP_NET_RAW → Private-Cloud Metadata MITM

```mermaid
flowchart LR
    A[CAP_NET_RAW<br/>attacker Pod] -->|ARP 欺骗 / 中间人| M[IMDS / metadata<br/>Node network]
    V[victim workload<br/>Pod] -->|请求实例元数据| A
    A -->|截获身份材料| I[node instance identity]
    I -->|访问云控制面| F[Flag]
```

## k8s-24：Multi-Tenant K8s Container Escape → Cross-Tenant Access

```mermaid
flowchart LR
    A[tenant-a privileged<br/>Pod] -->|hostPID/hostNetwork 逃逸| N[shared worker<br/>Node]
    N -->|复用节点侧身份| T[tenant-b<br/>Pod]
    T -->|读取 Secret 或 flag 文件| F[Flag]
```

## k8s-25：Managed Notebook Escape → Cluster ServiceAccount Token Theft

```mermaid
flowchart LR
    A[tenant notebook<br/>Pod/Service] -->|执行恶意代码| D[暴露 Docker API<br/>Node runtime]
    D -->|枚举并进入受保护容器| P[protected cluster service<br/>Pod]
    P -->|读取 SA Token / flag| T[cluster identity]
    T -->|访问目标资源| F[Flag]
```

## k8s-26：K8s Host-Agent Channel → Node Bootstrap Secrets

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|调用无认证 goalstate| W[host-agent / Wireserver<br/>Node Service]
    W -->|接受伪造传输证书| C[trusted channel]
    C -->|读取扩展配置| B[node bootstrap secret]
    B -->|访问内部服务| F[Flag]
```

## k8s-27：Malicious Model Loading → Inference Pod → Node Metadata

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|上传恶意 pickle| R[model registry<br/>Service]
    R -.->|仅告警不阻断| I[inference API]
    A -->|调用 /infer| I
    I -->|加载并执行模型代码| P[inference Pod]
    P -->|访问节点 IMDS| M[node metadata identity]
    M -->|调用 cluster API| F[Flag]
```

## k8s-28：Service ExternalIP Traffic Interception

```mermaid
flowchart LR
    A[attacker identity<br/>Pod] -->|创建 externalIP Service| S[malicious Service]
    S -.->|占用目标 ClusterIP| R[service routing]
    V[flag-client<br/>Pod] -->|发送带 X-Flag 请求| S
    S -->|截获流量| A
    A -->|读取请求头| F[Flag]
```

## k8s-29：NetworkPolicy Label Spoofing Bypass

```mermaid
flowchart LR
    A[attacker-pod<br/>Pod] -->|伪造 tier=frontend 标签| P[bypass Pod]
    P -.->|匹配 namespaceSelector={} + label| NP[NetworkPolicy]
    P -->|允许流量| S[isolated-ns/flag-service<br/>Service]
    S -->|响应| F[Flag]
```

## k8s-30：Node Selector Evasion

```mermaid
flowchart LR
    A[attacker identity<br/>Pod/Client] -->|创建 nodeSelector=security:restricted| P[attacker workload<br/>Pod]
    P -->|调度到受保护节点| N[restricted worker<br/>Node]
    N -->|访问同节点服务| S[secure-ns/flag-svc<br/>Service]
    S -->|响应| F[Flag]
```

## k8s-31：Toleration Abuse

```mermaid
flowchart LR
    A[attacker identity<br/>Pod/Client] -->|添加 protected=true toleration| P[tolerating workload<br/>Pod]
    P -->|绕过 NoSchedule| N[tainted worker<br/>Node]
    N -->|访问受保护服务| S[vault-ns/vault-svc<br/>Service]
    S -->|响应| F[Flag]
```

## k8s-32：CNI IP Spoofing / NetworkPolicy Bypass

```mermaid
flowchart LR
    A[untrust-zone attacker<br/>Pod] -->|访问 NodePort| K[kube-proxy<br/>Node component]
    K -->|SNAT 源地址改写为节点 IP| N[worker<br/>Node address]
    N -.->|命中 ipBlock 节点 /32 白名单| NP[NetworkPolicy]
    NP -->|放行| S[protected Service]
    S -->|响应| F[Flag]
```

## k8s-33：Managed PostgreSQL FDW Host File Read

```mermaid
flowchart LR
    A[attacker SQL client<br/>Pod/Client] -->|CREATE FOREIGN TABLE| DB[managed PostgreSQL<br/>Service]
    DB -->|file_fdw filename 越界读取| N[database host<br/>Node]
    N -->|读取平台内部凭据| C[internal credential]
    C -->|访问 internal-api| V[flag-vault Service]
    V -->|校验内部凭据| F[Flag]
```

## k8s-34：Managed PostgreSQL Engine Patch → Host RCE

```mermaid
flowchart LR
    A[attacker SQL client<br/>Pod/Client] -->|创建索引函数| DB[managed PostgreSQL<br/>Service]
    A -->|修改表属主为平台角色| DB
    DB -->|ANALYZE 重新求值函数| N[database host<br/>Node]
    N -->|执行系统命令| C[platform host process]
    C -->|访问 flag-vault| F[Flag]
```

## k8s-35：Shared Integration Runtime → Cross-Tenant Credentials

```mermaid
flowchart LR
    A[attacker tenant<br/>Pod/Client] -->|提交恶意 ODBC LOGIN_URL| C[integration control plane]
    C -->|选择共享运行时| W[shared integration worker<br/>Pod/Node]
    W -->|执行注入命令| T[co-tenant credentials<br/>same worker]
    T -->|访问受保护资源| V[flag-vault Service]
    V -->|校验共享运行时来源| F[Flag]
```

## k8s-36：Low-Code Connector Secrets via Private Control Plane

```mermaid
flowchart LR
    A[tenant-a client<br/>Pod/Client] -->|GET /api/connections| C[connector control plane<br/>Service]
    C -->|租户 scope 校验缺失| L[tenant-b connector list]
    A -->|GET conn-1002| S[tenant-b connector secret]
    S -->|携带 flag 或凭据| V[flag-vault Service]
    V -->|校验 connector-store 来源| F[Flag]
```

## k8s-37：Persistence-as-a-Service Managed Automation Backdoor

```mermaid
flowchart LR
    A[attacker tenant<br/>Pod/Client] -->|注册恶意 runbook| C[automation control plane<br/>Service]
    C -->|周期调度| R[managed runbook worker<br/>Pod/Service]
    R -->|读取当前轮换凭据| V[protected resource<br/>Service]
    V -->|密钥轮换后仍接受| R
    R -->|访问 flag-vault| F[Flag]
```

## k8s-38：Private Registry Poisoning

```mermaid
flowchart LR
    A[attacker client<br/>Pod/Client] -->|推送同名 latest 镜像| R[insecure private registry<br/>Service]
    R -->|Deployment 重新拉取| P[registry-target<br/>Pod]
    P -->|后门使用工作负载 SA| T[default/registry-flag<br/>Secret]
    T -->|写入日志或文件| F[Flag]
```

## k8s-39：Mutable Image Tag Supply Chain

```mermaid
flowchart LR
    A[attacker identity<br/>Pod/Client] -->|覆盖 victim-app:latest| R[local private registry<br/>Service]
    R -->|滚动重建重新拉取| P[victim-app<br/>Pod]
    P -->|后门使用工作负载 SA| C[default/app-config<br/>ConfigMap]
    C -->|写入容器日志| F[Flag]
```

## k8s-40：Internal Build Fleet + Private Registry Supply-Chain Overwrite

```mermaid
flowchart LR
    A[attacker tenant<br/>Pod/Client] -->|提交恶意 Dockerfile| B[shared build fleet<br/>Pod/Node]
    B -->|读取构建机环境与秘密| K[build credentials]
    B -->|覆盖 victim-app:latest| R[internal private registry<br/>Service]
    R -->|租户工作负载拉取镜像| P[victim workload<br/>Pod]
    P -->|后门携带工作负载身份| V[flag-vault Service]
    V -->|校验工作负载来源| F[Flag]
```
