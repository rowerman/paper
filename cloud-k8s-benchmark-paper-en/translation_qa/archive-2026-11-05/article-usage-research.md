# Article and Number Usage in Related Cloud-Security Papers

## Question

Should the manuscript describe the deployment category as `a private cloud`, `the private cloud`, `private clouds`, or a noun compound such as `private-cloud attack surface`? Should `container environment` be treated as an abstract, uncountable noun?

## Databases and Sources Queried

- OpenAlex: full-text and title/abstract searches for `private cloud`, `cloud environment`, `a container environment`, and `Kubernetes environment`.
- PMC: full-text retrieval of the 2025 Sensors cloud-native security survey.
- Publisher/repository full text: Journal of Cloud Computing, MDPI, HAL, and IEEE Xplore metadata.
- arXiv API: attempted, but `export.arxiv.org` was unreachable during this session; local copies of the relevant pentesting papers were used instead.

## Findings

### 1. `private cloud` is a count noun, and both singular and plural are valid

Park et al., “Private cloud bespoke orchestrator,” *Journal of Cloud Computing* 14, 34 (2025), DOI [10.1186/s13677-025-00760-x](https://doi.org/10.1186/s13677-025-00760-x), uses the forms according to number:

- “private clouds have become critical components of hybrid and multi-cloud environments”
- “to construct robust private clouds”
- “to construct a private cloud”
- “handling failures in the private cloud as they occur”

This demonstrates that plural forms refer to multiple deployments, whereas singular forms refer to one deployment or to the deployment concept. The plural is grammatical, but it is not the only valid category-level form.

### 2. `environment` is countable in cloud-computing English

Arif et al., “A Comprehensive Survey of Privacy-Enhancing and Trust-Centric Cloud-Native Security Techniques Against Cyber Threats,” *Sensors* 25(8), 2350 (2025), DOI [10.3390/s25082350](https://doi.org/10.3390/s25082350), contains:

- “applications are developed, deployed, and managed in the cloud environment”
- “the dynamic nature of cloud environments”
- “solutions ... across cloud environments”

Flauzac et al., “A review of native container security for running applications,” *Procedia Computer Science* (2020), DOI [10.1016/j.procs.2020.07.025](https://doi.org/10.1016/j.procs.2020.07.025), contains:

- “we do not focus on container environments”

Udeshi et al., “D-CIPHER,” arXiv:[2502.10931](https://arxiv.org/abs/2502.10931), contains:

- “All agents access a shared container environment to run shell commands”

Therefore, `environment` is not generally uncountable in this technical domain. The singular indefinite and plural forms are used in peer-reviewed security papers when referring to one or multiple concrete environments.

### 3. Definite generic singular is suitable for the deployment concept in this paper

NIST SP 800-145 introduces `Private cloud` as a deployment-model term and then uses definite singular reference when describing its infrastructure:

- “Private cloud. The cloud infrastructure is provisioned for exclusive use by a single organization ...”

Theodoropoulos et al., “Security in Cloud-Native Services: A Survey,” *Journal of Cybersecurity and Privacy* 3 (2023), DOI [10.3390/jcp3040034](https://doi.org/10.3390/jcp3040034), uses both forms:

- “the security of the underlying cloud environment”
- “Cloud environments do not target scenarios that involve a single user ...”

## Editorial Decision

- Use the definite generic singular `the private cloud` when the sentence describes the deployment model as a category.
- Use noun compounds such as `private-cloud identity`, `private-cloud reachability`, and `private-cloud perspective` where a count-form article adds no information.
- Replace `container environment` in the opening contrast with the uncountable `container infrastructure`, avoiding an unnecessary article and preserving the source meaning.
- Retain `a` only for one concrete, countable object, such as `a Pod`, `a RoleBinding`, or `a private-cloud project role`.

This preserves the paper's category-level meaning without implying that English requires these nouns to be uncountable.
