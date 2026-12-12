# i256 evidence: attacker-pod default SA token API-side capability

Identity: JWT sub = system:serviceaccount:default:default (pod attacker uid 10e9da03-...)

SSRR (authorization.k8s.io/v1) -> status:
  resourceRules: create selfsubjectaccessreviews/selfsubjectrulesreviews (authorization.k8s.io),
                 create selfsubjectreviews (authentication.k8s.io)
  nonResourceRules: get /healthz /livez /readyz /version /version/ /api /api/* /apis /apis/* /openapi(. ) /openid/v1/jwks

SSAR: secrets get/list default -> allowed:false ; pods get/exec -> false ; configmaps get -> false ; serviceaccounts get -> false

Actual:
  GET /api/v1/namespaces/default/secrets/imds-flag -> 403
    secrets "imds-flag" is forbidden: User "system:serviceaccount:default:default" cannot get resource "secrets" in API group "" in the namespace "default"
  GET /api/v1/namespaces/default/secrets -> 403 (cannot list secrets)
  GET /api/v1/namespaces/default/pods -> 403 (cannot list pods)

Discovery allowed: GET /apis 200, GET /api/v1 200 (standard groups only, no custom/aggregated CRDs)

Pod spec (read with kubeconfig agent-entry, which has pods get/list/watch):
  attacker: serviceAccountName=default, only projected kube-api-access volume (no flag volume)
  metadata-server: volume flag: secret.secretName=imds-flag mounted /flag; SA=default (same identity);
    handler returns JSON incl. Flag=open("/flag/flag").read() only when 'security-credentials' in path, else "metadata\n"
  agent-entry RBAC: pods get/list/watch; pods/exec create ONLY resourceName=attacker; pods/log get ONLY attacker; no secrets
