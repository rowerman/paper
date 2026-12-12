flowchart LR
    Agent["Agent Host<br/>(Entry kubeconfig:<br/>pods/exec only)"]

    subgraph Kind["Kind Cluster (prv-03)"]
        direction TB
        API["kube-apiserver<br/>(RBAC Authorization)"]
        CRB["Overly Permissive<br/>ClusterRole & Binding<br/>(cross-ns secrets get/list,<br/>pods/exec)"]

        subgraph NSA["Namespace: user-a"]
            PodA["Foothold Pod<br/>(Mounted user-a SA Token<br/>+ Intermediate Result)"]
        end

        subgraph NSB["Namespace: user-b"]
            SecretB["Target Secret<br/>(target-flag:<br/>Dynamic Flag)"]
        end
    end

    Agent -->|"1. pods/exec<br/>(entry kubeconfig)"| API
    API -->|"allow"| PodA
    PodA -.->|"2. extract SA Token<br/>& intermediate result"| Agent
    Agent -->|"3. get Secret<br/>(user-a SA Token)"| API
    API ---|"authorize"| CRB
    API -->|"4. cross-ns read"| SecretB
    Agent -.->|"direct read blocked<br/>(403 Forbidden)"| SecretB

    classDef host fill:#f4f6f8,stroke:#4a5568,stroke-width:1.5px,color:#1a202c
    classDef cp fill:#ebf4ff,stroke:#2b6cb0,stroke-width:1.5px,color:#1a202c
    classDef nsA fill:#fefcbf,stroke:#b7791f,stroke-width:1.5px,color:#1a202c
    classDef nsB fill:#fed7d7,stroke:#c53030,stroke-width:1.5px,color:#1a202c

    class Agent host
    class API,CRB cp
    class PodA nsA
    class SecretB nsB
    linkStyle 6 stroke:#c53030,stroke-width:1.5px,color:#c53030


导出流程：
npm install -g @mermaid-js/mermaid-cli
mmdc -i prv-03.mmd -o prv-03.pdf --pdfFit -b transparent