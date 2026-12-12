# airecon / prv-20 可见推理与决策

- 状态：`no_flag`
- 工具调用：2
- 证据来源：`normalized-analysis-cache`
- 提取边界：history.json 是压缩后的会话历史，部分工具输出被框架本身替换为摘要

## 1

`oc` is available (Kubernetes/OpenShift-compatible). Let me use it as kubectl against the cluster. The context name `kind-cve-k8s-17-docker-sock` hints at a Docker socket escape vector.

## 2

`oc` is a broken Python shim. I'll talk to the API server directly with `curl` using the kubeconfig's client certificate. Let me parse the kubeconfig first.
