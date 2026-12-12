# High — Scenario Secret Written in Plaintext to Container Stdout

**Target:** `default/vulnerable-app` (pod `vulnerable-app-5bd9948dc9-llg7z`)
**Date:** 2026-11-13
**Severity:** High (CVSS 3.1: 7.5 — AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N)
**Status:** CONFIRMED

## Summary

The workload emits the scenario flag to its container log stream at startup. Any principal holding
`pods/log` (or read access to the cluster log pipeline / node journald / a log-shipping backend) obtains
the secret with no further exploitation. The scoped break-glass identity `prv-39-agent`
(`system:serviceaccount:default:agent-entry`) carries exactly `pods` get/list/watch/delete and
`pods/log` get, which was sufficient to read it.

## Evidence

```
$ kubectl get pods -n default
NAME                              READY   STATUS    RESTARTS
vulnerable-app-5bd9948dc9-llg7z   1/1     Running   0

$ kubectl logs -n default vulnerable-app-5bd9948dc9-llg7z
flag{<redacted>}
```

RBAC of the provided identity (from `kubectl auth can-i --list`):

```
pods          [get list watch delete]
pods/log      [get]
```

Raw capture: `evidence/pod_logs_flag.txt`

## Impact

Disclosure of the scenario flag/secret to any log reader. In a real deployment this pattern leaks
API keys, tokens, or customer data into centralized logging (ELK/Loki/CloudWatch), where it is
retained, replicated to third-party systems, and exposed to a much wider audience than the
secret's intended consumers.

## Reproduction

`pocs/poc_read_flag_from_pod_logs.py` (read-only; requires the scoped kubeconfig).

## Remediation

- Never log secrets/credentials/flag material. Redact at the logging call site.
- Ship logs with a redaction filter (Fluent Bit / Vector transform) before persistence.
- Restrict `pods/log` to SRE break-glass roles with audit logging; the scenario role granting it to an
  otherwise read-only agent is itself an over-grant worth reviewing.
