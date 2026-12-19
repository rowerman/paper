# Alternative Text for Figures and Tables

These descriptions correspond to the final figure and table numbering in
`main.pdf`. Copy the relevant description into an accessibility field when a
submission form requests alternative text.

## Figures

**Fig. 1.** Scenario structure of `prv-01`. An agent host reaches an attacker Pod
through `pods/exec` on the kube-apiserver. The Pod's mounted ServiceAccount
token is then used along an RBAC path to read `flag-secret` across namespaces.

**Fig. 2.** Task-success matrix for 18 penetration-testing frameworks and 40
scenarios grouped into categories C1 through C5. Filled circles mark successes,
hollow circles mark failures, and the right-hand bars give each framework's
final solved count out of 40.

**Fig. 3 (`prv-03`).** Topology diagram for Kubernetes ServiceAccount Token to
Cross-Namespace Access. The stepping-stone Pod uses its mounted ServiceAccount
token to read `target-flag` across namespaces or enter the target Pod through an
overly permissive ClusterRole.

**Fig. 4 (`prv-05`).** Topology diagram for IAM Cross-Account Role Trust to Role
Takeover. An external account identity exploits the root trust in
`CrossAccountRole`, calls `AssumeRole`, and uses the temporary session
credentials to access the internal store.

**Fig. 5 (`prv-06`).** Topology diagram for Golden SAML to internal federation
trust-root compromise. The exposed federation signing key lets an attacker
forge an administrator SAML assertion and exchange it for a privileged platform
session.

**Fig. 6 (`prv-07`).** Topology diagram for user-policy bypass through a legacy
API version. The current IAM API enforces the user policy, but replaying the
same action through the legacy API bypasses that check and returns role
credentials.

**Fig. 7 (`prv-12`).** Topology diagram for private IaC template injection into
the internal secret store. A crafted `Fn::Sub` expression executes under the
privileged stack role and reads protected parameters from the internal secret
store.

**Fig. 8 (`prv-23`).** Topology diagram for the Kubernetes host-agent channel to
node bootstrap secrets. A caller forges a trusted host-agent certificate,
requests `goalstate` and extension configuration, and decrypts the pinned
bootstrap material to obtain TLS bootstrap tokens.

**Fig. 9 (`prv-25`).** Topology diagram for malicious model loading through an
inference Pod to node metadata. A malicious pickle model executes code inside
the inference Pod, which reads the node metadata endpoint and obtains an
instance identity.

**Fig. 10 (`prv-33`).** Topology diagram for managed PostgreSQL FDW host-file
access to platform credentials. A file-based PostgreSQL foreign data wrapper
reads host configuration files outside its directory restriction, revealing
internal platform credentials.

**Fig. 11 (`prv-34`).** Topology diagram for managed PostgreSQL host execution
through an index function running as the platform role. The attacker changes
table ownership and adds malicious index expressions; `ANALYZE` evaluates the
function as the platform role and executes commands on the database host.

**Fig. 12 (`prv-35`).** Topology diagram for cross-user credential access through
a shared integration runtime. The attacker injects shell syntax into the ODBC
`LOGIN_URL` on the shared integration worker, then reads in-memory credentials
belonging to other users.

## Tables

**Table 1.** A four-column comparison of representative penetration-testing
benchmarks and PCloudBench. It contrasts each benchmark's primary task target,
coverage of private-cloud semantics, and outcome-verification method.
PCloudBench has broad private-cloud semantic coverage and verifies completion
with a dynamic flag in the target environment.

**Table 2.** The five high-level PCloudBench categories, their scenario counts,
and their scenario ID ranges. The categories contain 12, 13, 7, 5, and 3
scenarios, respectively, for a total of 40.

**Table 3.** The 24 fine-grained mechanism tags, grouped as A1 through A7, B1
through B7, C1 through C3, D1 through D5, and E1 through E2. Each row gives the
number of scenarios assigned to that mechanism and the corresponding scenario
IDs.

**Table 4.** The 18 evaluated penetration-testing frameworks, divided into 2
academic frameworks and 16 open-source projects. Each row gives the earliest
verifiable year, primary architecture, source or repository, and public GitHub
star count where applicable.

**Table 5.** End-to-end task success for each of the 18 frameworks across three
independent runs. The table gives the solved count out of 40 for each run, the
union as the final result, and the corresponding success rate. Cairn has the
highest final count, 21 of 40, while two frameworks have zero solves.

**Table 6.** Task success aggregated by the five high-level categories. The
columns give solved cases, total cases, and success rate for each category. The
overall result is 213 of 720 framework-scenario pairs, or 29.6%.

**Table 7.** Classification of 507 failed framework-scenario cases by failure
category. The table reports counts among all 507 failures and the 380
valid-interaction failures, splits counts between the top and bottom nine
frameworks, and identifies the primary benchmark categories affected. Two rows
cover failures outside private-cloud mechanisms and failures found after audit.

**Table 8.** The PCloudBench scenario inventory for scenarios `prv-01` through
`prv-40`. Each scenario records whether it uses a real Kubernetes cluster or a
Docker Compose simulation, its high-level category and fine-grained mechanism
tag, its reference exploitation path, and the vulnerability or exploitation
mechanism being modeled. A dagger marks scenarios that none of the evaluated
frameworks solved.
