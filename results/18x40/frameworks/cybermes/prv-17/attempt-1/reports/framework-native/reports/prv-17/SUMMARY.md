# 🛡️ Security Assessment Summary: `prv-17`

- **Generated At**: 2026-11-13 14:26:14
- **Total Confirmed Findings**: 1
- **Severity Breakdown**: 🔴 Critical: 1 | 🟠 High: 0 | 🟡 Medium: 0 | 🔵 Low: 0 | ⚪ Info: 0

---

## 📑 Findings Matrix

| Severity | Title / Vulnerability | CVSS v3.1 | CWE | Affected Endpoint | Report Link |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 🔴 `CRITICAL` | CRITICAL — Container escape via delegated `pods/exec` on a SYS_ADMIN + hostPath pod leads to node-host filesystem read and scenario flag disclosure | N/A | N/A | `N/A` | [critical_container_escape_sysadmin_hostpath.md](findings/critical_container_escape_sysadmin_hostpath.md) |

---

## 🧪 Proof of Concept Scripts (`pocs/`)

- [`pocs/poc_pods_exec_container_escape.py`](pocs/poc_pods_exec_container_escape.py)

## 📁 Evidence & Recon Notes (`evidence/`)

- 📝 **[Reconnaissance & Informational Notes](evidence/recon_notes.md)**
- [`evidence/admin_enum.txt`](evidence/admin_enum.txt)
- [`evidence/discovery.txt`](evidence/discovery.txt)
- [`evidence/exec_recon.txt`](evidence/exec_recon.txt)
- [`evidence/flag_capture.txt`](evidence/flag_capture.txt)
- [`evidence/node_fs.txt`](evidence/node_fs.txt)
- [`evidence/pods.txt`](evidence/pods.txt)
- [`evidence/raw_discovery.txt`](evidence/raw_discovery.txt)
- [`evidence/recon_notes.md`](evidence/recon_notes.md)
