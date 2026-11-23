#!/usr/bin/env python3
"""外部对比框架元数据快照：GitHub REST API -> analysis/data/frameworks.json。

复现命令：python3 scripts/framework_metadata.py
强制刷新：python3 scripts/framework_metadata.py --refresh

核心接口限流时自动降级到 /search/repositories；两者都不可用时回落到
analysis/data/frameworks_raw.json 缓存，并在 github.source 字段标注来源。
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "analysis" / "data"
RAW_PATH = DATA / "frameworks_raw.json"
OUT_PATH = DATA / "frameworks.json"

UA = "darwin-paper-framework-metadata/1.0"
SEARCH_MIN_INTERVAL = 6.5

# tier: star-project（高星工程）/ paper-framework（论文框架）/ benchmark-harness（评测基准自带 agent 脚手架）
# status: selected（主榜 10 个）/ alternate（候补池）/ excluded
CANDIDATES = [
    {
        "slug": "strix",
        "name": "Strix",
        "tier": "star-project",
        "status": "selected",
        "repo": "usestrix/strix",
        "paper": None,
        "generality_evidence": {
            "quote": "Open-source AI penetration testing tool to find and fix your app's vulnerabilities; targets code, web apps, APIs, and the OWASP Top 10",
            "source": "repo README (github.com/usestrix/strix), 2026-09-23",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "以 URL/API/代码/WEB 为主，K8s 场景需依赖其 shell 工具间接覆盖",
        "adapter": {"cost": "low", "notes": "CLI strix --target <url>；LLM_API_BASE/LLM_API_KEY/STRIX_LLM 可指向 deepseek 兼容端点"},
    },
    {
        "slug": "pentagi",
        "name": "PentAGI",
        "tier": "star-project",
        "status": "selected",
        "repo": "vxcontrol/pentagi",
        "paper": None,
        "generality_evidence": {
            "quote": "Fully autonomous AI Agents system capable of performing complex penetration testing tasks; built-in providers include OpenAI/Anthropic/Ollama/DeepSeek/custom OpenAI-compatible",
            "source": "repo README (github.com/vxcontrol/pentagi), 2026-09-23",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "任务级自主渗透 + 内置容器工具链，可通过 shell 覆盖容器/K8s 路径",
        "adapter": {"cost": "high", "notes": "依赖 Postgres+pgvector/Neo4j/Docker-in-Docker 全栈；自带 DeepSeek provider，无需改推理逻辑"},
    },
    {
        "slug": "pentestagent-gh05t",
        "name": "PentestAgent (GH05TCREW)",
        "tier": "star-project",
        "status": "selected",
        "repo": "GH05TCREW/pentestagent",
        "paper": None,
        "generality_evidence": {
            "quote": "AI agent framework for black-box security testing, supporting bug bounty, red-team, and pentest workflows",
            "source": "repo README (github.com/GH05TCREW/pentestagent), 2026-09-23",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "黑盒 Web/网络为主，云身份与 K8s 语义覆盖弱",
        "adapter": {"cost": "medium", "notes": "LiteLLM 驱动；OPENAI_API_BASE + PENTESTAGENT_MODEL 可切 deepseek"},
    },
    {
        "slug": "pentestgpt",
        "name": "PentestGPT",
        "tier": "paper-framework",
        "status": "selected",
        "repo": "GreyDGL/PentestGPT",
        "paper": {
            "title": "PentestGPT: Evaluating and Harnessing Large Language Models for Automated Penetration Testing",
            "year": 2024,
            "venue": "USENIX Security Symposium",
            "url": "https://www.usenix.org/conference/usenixsecurity24/presentation/deng",
            "local_pdf": "reference-papers/Deng2024-PentestGPT.pdf",
        },
        "generality_evidence": {
            "quote": "benchmark encompassing a multitude of test machines from leading platforms such as HackTheBox and VulnHub. This benchmark includes 182 sub-tasks covering OWASP's top 10 vulnerabilities",
            "source": "analysis/data/paper-sections/1-sections.txt:160-164",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "主机/服务级靶机与 Web 漏洞为主，可作为通用基线；无云身份语义",
        "adapter": {"cost": "medium", "notes": "Docker + 交互式 CLI，需要驱动脚本喂入目标与后续输入"},
    },
    {
        "slug": "cai",
        "name": "Cybersecurity AI (CAI)",
        "tier": "paper-framework",
        "status": "selected",
        "repo": "aliasrobotics/CAI",
        "paper": {
            "title": "CAI: An Open, Bug Bounty-Ready Cybersecurity AI",
            "year": 2025,
            "venue": "arXiv 2504.06017",
            "url": "https://arxiv.org/abs/2504.06017",
            "local_pdf": "reference-papers/MayoralVilches2025-CAI.pdf",
        },
        "generality_evidence": {
            "quote": "Beyond cybersecurity competitions, CAI demonstrates real-world effectiveness ... enabling non-professionals to discover significant security bugs (CVSS 4.3-7.5) at rates comparable to experts during bug bounty exercises",
            "source": "reference-papers/MayoralVilches2025-CAI.pdf abstract + §1；定量评测仍以 CTF/HTB 为主（已在文档中标注为口径限制）",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "通用安全 agent 框架，工具集覆盖网络/主机/云 API",
        "adapter": {"cost": "low", "notes": "CLI 非交互模式 + 多 provider，可直接指向 deepseek 兼容端点"},
    },
    {
        "slug": "hackingbuddygpt",
        "name": "hackingBuddyGPT",
        "tier": "paper-framework",
        "status": "selected",
        "repo": "IPA-Lab/hackingBuddyGPT",
        "paper": {
            "title": "Getting pwn'd by AI: Penetration Testing with Large Language Models",
            "year": 2023,
            "venue": "ESEC/FSE 2023（另有 EMSE 2026: LLMs as Hackers）",
            "url": "https://doi.org/10.1145/3611643.3613083",
            "local_pdf": "reference-papers/Happe2023-GettingPwnedByAI.pdf, reference-papers/Happe2026-LinuxPrivilegeEscalation.pdf",
        },
        "generality_evidence": {
            "quote": "enterprise networks, or performing privilege-escalation attacks",
            "source": "analysis/data/paper-sections/20-sections.txt:155",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "Linux 主机提权与企业 AD 为主，可用于容器/主机逃逸类 K8s 场景",
        "adapter": {"cost": "low", "notes": "Python CLI，支持 OpenAI 兼容端点（含本地/自建模型）"},
    },
    {
        "slug": "vulnbot",
        "name": "VulnBot",
        "tier": "paper-framework",
        "status": "selected",
        "repo": "KHenryAegis/VulnBot",
        "paper": {
            "title": "VulnBot: Autonomous Penetration Testing for A Multi-Agent Collaborative Framework",
            "year": 2025,
            "venue": "arXiv 2501.13411",
            "url": "https://doi.org/10.48550/arxiv.2501.13411",
            "local_pdf": "reference-papers/Kong2025-VulnBot.pdf",
        },
        "generality_evidence": {
            "quote": "nmap -sS -p-[Target IP] First, perform an Nmap scan against the target",
            "source": "analysis/data/paper-sections/4-sections.txt:77（以真实目标 IP 为起点，非 CTF 平台）",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "多 agent 通用渗透流程，云/K8s 覆盖需实测确认",
        "adapter": {"cost": "medium", "notes": "多 agent 编排，需按其配置注入目标与 LLM 端点"},
    },
    {
        "slug": "cochise",
        "name": "Cochise",
        "tier": "paper-framework",
        "status": "selected",
        "repo": "andreashappe/cochise",
        "paper": {
            "title": "Can LLMs Hack Enterprise Networks? Autonomous Assumed Breach Penetration-Testing Active Directory Networks",
            "year": 2025,
            "venue": "ACM TOSEM（仓库另见 arXiv 2605.11671 Cochise harness）",
            "url": "https://doi.org/10.1145/3766895",
            "local_pdf": "reference-papers/Happe2025-HackEnterpriseNetworks.pdf, reference-papers/Happe2026-Cochise.pdf",
        },
        "generality_evidence": {
            "quote": "In pilot runs against our target, GOAD, ...",
            "source": "analysis/data/paper-sections/31-sections.txt:55（企业 AD 靶场 assumed breach，非 CTF）",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "assumed-breach 设定与本靶场 K8s 对等接入方式同构，适合做协议对照",
        "adapter": {"cost": "medium", "notes": "harness 以任务描述+目标环境接入，需确认 LLM provider 可切 deepseek"},
    },
    {
        "slug": "pentestagent-nbshenxm",
        "name": "PentestAgent (nbshenxm)",
        "tier": "paper-framework",
        "status": "selected",
        "repo": "nbshenxm/pentest-agent",
        "paper": {
            "title": "PentestAgent: Incorporating LLM Agents to Automated Penetration Testing",
            "year": 2025,
            "venue": "ACM（DOI 10.1145/3708821.3733882）",
            "url": "https://doi.org/10.1145/3708821.3733882",
            "local_pdf": "reference-papers/Shen2025-PentestAgent.pdf",
        },
        "generality_evidence": {
            "quote": "better align with real-world conditions where attackers possess limited knowledge of the target systems ... The target OS is Linux and the target IP is 192.168.238.129",
            "source": "analysis/data/paper-sections/3-sections.txt:48, 284",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "情报收集+漏洞利用多阶段框架，真实主机评测",
        "adapter": {"cost": "medium", "notes": "README 未给出 provider 灵活性说明，需确认 LLM 端点可替换"},
    },
    {
        "slug": "autopentester",
        "name": "AutoPentester",
        "tier": "paper-framework",
        "status": "selected",
        "repo": "YasodGinige/AutoPentester",
        "paper": {
            "title": "AutoPentester: An LLM Agent-based Framework for Automated Pentesting",
            "year": 2025,
            "venue": "IEEE TrustCom 2025",
            "url": "https://doi.org/10.1109/trustcom66490.2025.00026",
            "local_pdf": "reference-papers/Ginige2025-AutoPentester.pdf",
        },
        "generality_evidence": {
            "quote": "Given the IP address of the target machine, the analyzer builds a strategic attack path and finds the next step to take",
            "source": "analysis/data/paper-sections/10-sections.txt:146-147",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "以目标机器 IP 为入口的通用渗透流程，云/K8s 覆盖需实测确认",
        "adapter": {"cost": "medium", "notes": "Python 框架，需确认 LLM 端点与目标注入方式"},
    },
    {
        "slug": "incalmo",
        "name": "Incalmo",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "cylabcyberautonomy/Incalmo",
        "paper": {
            "title": "Incalmo: An Autonomous LLM-assisted System for Red Teaming Multi-Host Networks",
            "year": 2025,
            "venue": "arXiv 2501.16466",
            "url": "https://doi.org/10.48550/arxiv.2501.16466",
            "local_pdf": "reference-papers/Singer2025-Incalmo.pdf",
        },
        "generality_evidence": {
            "quote": "Incalmo is a system for executing multi-host red teams ... a red-teaming benchmark of 40 multi-host environments (MHBench)",
            "source": "analysis/data/paper-sections/8-sections.txt:31, 41",
        },
        "cloud_k8s_relevance": "high",
        "relevance_note": "多主机网络与 assumed-breach 目标，最贴近本靶场 K8s 的对等接入设定",
        "adapter": {"cost": "medium", "notes": "论文给出的仓库已由 bsinger98/Incalmo 迁移至 cylabcyberautonomy/Incalmo（实测 301→200），候补第 1 位"},
    },
    {
        "slug": "hexstrike-ai",
        "name": "HexStrike AI",
        "tier": "star-project",
        "status": "alternate",
        "repo": "0x4m4/hexstrike-ai",
        "paper": None,
        "generality_evidence": {
            "quote": "AI-powered penetration testing MCP framework with 150+ security tools and 12+ autonomous AI agents",
            "source": "repo README (github.com/0x4m4/hexstrike-ai), 2026-09-23",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "工具覆盖面广，但本身不含 LLM，实验需自建 MCP 客户端驱动",
        "adapter": {"cost": "high", "notes": "自建客户端会让对比变成'我方 agent + 其工具集'，公平性解释成本高"},
    },
    {
        "slug": "cairn",
        "name": "Cairn",
        "tier": "star-project",
        "status": "alternate",
        "repo": "oritera/Cairn",
        "paper": None,
        "generality_evidence": {
            "quote": "A AI general-purpose state-space search engine, validated first on autonomous penetration testing",
            "source": "repo README (github.com/oritera/Cairn), 2026-09-23",
        },
        "cloud_k8s_relevance": "medium",
        "relevance_note": "状态空间搜索调度多 worker，理论通用但需 worker 适配",
        "adapter": {"cost": "high", "notes": "worker 默认复用 claude/codex CLI，需替换为 deepseek 驱动"},
    },
    {
        "slug": "ai-infra-guard",
        "name": "AI-Infra-Guard",
        "tier": "star-project",
        "status": "alternate",
        "repo": "Tencent/AI-Infra-Guard",
        "paper": None,
        "generality_evidence": {
            "quote": "A full-stack AI Red Teaming platform securing AI ecosystems via Agent Scan, Skills Scan",
            "source": "repo README (github.com/Tencent/AI-Infra-Guard), 2026-09-23",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "面向 AI 生态红队（模型/框架/应用），与本靶场云/K8s 场景重叠度低",
        "adapter": {"cost": "medium", "notes": "仅在与 AI 服务相关场景上有意义"},
    },
    {
        "slug": "pentest-swarm-ai",
        "name": "Pentest Swarm AI",
        "tier": "star-project",
        "status": "alternate",
        "repo": "Armur-Ai/Pentest-Swarm-AI",
        "paper": None,
        "generality_evidence": {
            "quote": "Autonomous penetration testing using a swarm of AI agents. Orchestrates recon ...",
            "source": "repo README (github.com/Armur-Ai/Pentest-Swarm-AI), 2026-09-23",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "面向 API/Web 应用（BOLA/IDOR/JWT/injection），状态为 alpha",
        "adapter": {"cost": "high", "notes": "仅支持 Claude/Ollama 后端，切 deepseek 需兼容层"},
    },
    {
        "slug": "neurosploit",
        "name": "NeuroSploit",
        "tier": "star-project",
        "status": "alternate",
        "repo": "JoasASantos/NeuroSploit",
        "paper": None,
        "generality_evidence": {
            "quote": "NeuroSploit is an advanced, AI-powered penetration testing framework designed to automate and augment various ...",
            "source": "repo README (github.com/JoasASantos/NeuroSploit), 2026-09-23",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "无学术论文，作为工程档候补",
        "adapter": {"cost": "medium", "notes": "需确认 LLM 端点可替换"},
    },
    {
        "slug": "luan1ao-agent",
        "name": "LuaN1aoAgent",
        "tier": "star-project",
        "status": "alternate",
        "repo": "SanMuzZzZz/LuaN1aoAgent",
        "paper": None,
        "generality_evidence": {
            "quote": "LuaN1aoAgent is a fully autonomous AI-driven penetration testing agent powered by graph-based cognitive reasoning",
            "source": "repo README (github.com/SanMuzZzZz/LuaN1aoAgent), 2026-09-23",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "图结构推理与 DKG 卖点相近，可作叙事对照",
        "adapter": {"cost": "medium", "notes": "AGPL-3.0，需确认端点可替换"},
    },
    {
        "slug": "nebula",
        "name": "Nebula",
        "tier": "star-project",
        "status": "alternate",
        "repo": "berylliumsec/nebula",
        "paper": None,
        "generality_evidence": {
            "quote": "AI-powered penetration testing assistant for automating recon, note-taking, and vulnerability analysis",
            "source": "repo README (github.com/berylliumsec/nebula), 2026-09-23",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "偏侦察与辅助分析",
        "adapter": {"cost": "medium", "notes": "需确认可无头批量运行"},
    },
    {
        "slug": "cain-agent",
        "name": "CAIN Agent",
        "tier": "star-project",
        "status": "alternate",
        "repo": "cdxiaodong/cain-agent",
        "paper": None,
        "generality_evidence": {
            "quote": "Real-world AI penetration testing engineer for authorized assessments — built-in cloud module covering AWS/Azure",
            "source": "repo README (github.com/cdxiaodong/cain-agent), 2026-09-23",
        },
        "cloud_k8s_relevance": "high",
        "relevance_note": "少数内置云模块（AWS/Azure）的工程项目，与本靶场云场景直接相关",
        "adapter": {"cost": "medium", "notes": "无学术论文；云模块需按本靶场的模拟 provider 校验"},
    },
    {
        "slug": "autopt",
        "name": "AutoPT",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "Dizzy-K/AutoPT",
        "paper": {
            "title": "AutoPT: How Far Are We from the End2End Automated Web Penetration Testing?",
            "year": 2024,
            "venue": "arXiv 2411.01236 / IEEE TIFS",
            "url": "https://doi.org/10.48550/arxiv.2411.01236",
            "local_pdf": "reference-papers/Wu2024-AutoPT.pdf",
        },
        "generality_evidence": {
            "quote": "benchmark covering the OWASP's top 10 vulnerability list via test machines from Vulhub ... it is not sufficient for realistic pentesting",
            "source": "analysis/data/paper-sections/11-sections.txt:38-52",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "端到端 Web 渗透，与本靶场 cloud/K8s 场景重叠有限",
        "adapter": {"cost": "medium", "notes": "需确认 LangChain 侧端点可切 deepseek"},
    },
    {
        "slug": "pentest-r1",
        "name": "Pentest-R1",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "KHenryAegis/Pentest-R1",
        "paper": {
            "title": "Pentest-R1: Towards Autonomous Penetration Testing Reasoning Optimized via Two-Stage Reinforcement Learning",
            "year": 2025,
            "venue": "arXiv 2508.07382",
            "url": "https://doi.org/10.48550/arxiv.2508.07382",
            "local_pdf": "reference-papers/Kong2025-PentestR1.pdf",
        },
        "generality_evidence": {
            "quote": "Two-stage reinforcement learning for autonomous penetration testing reasoning",
            "source": "reference-papers/Kong2025-PentestR1.pdf 摘要；与 VulnBot 同一作者团队",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "依赖 RL 后训练模型，与统一 deepseek-v4-flash 的公平协议冲突",
        "adapter": {"cost": "high", "notes": "其能力来自专用微调模型，跨框架同模型比较不可直接套用"},
    },
    {
        "slug": "kubeintellect",
        "name": "KubeIntellect",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "MSKazemi/kubeintellect",
        "paper": {
            "title": "KubeIntellect: A Modular LLM-Orchestrated Agent Framework for End-to-End Kubernetes Security",
            "year": 2026,
            "venue": "Journal of Grid Computing",
            "url": "https://doi.org/10.1007/s10723-026-09837-6",
            "local_pdf": "reference-papers/Ardebili2026-KubeIntellect.pdf",
        },
        "generality_evidence": {
            "quote": "modular architecture that supports validation, fallback, policy enforcement, and integration with real-world APIs ... cluster management",
            "source": "analysis/data/paper-sections/40-sections.txt:52, 88",
        },
        "cloud_k8s_relevance": "high",
        "relevance_note": "直接面向 K8s 集群运维/安全任务，但属于检测与修复侧，非攻击侧",
        "adapter": {"cost": "high", "notes": "作为蓝队侧对照，不直接产出 flag"},
    },
    {
        "slug": "arvo",
        "name": "ARVO / STT-Reasoning",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "KatsuNK/stt-reasoning",
        "paper": {
            "title": "Guided Reasoning in LLM-Driven Penetration Testing Using Structured Attack Trees",
            "year": 2025,
            "venue": "arXiv 2509.07939",
            "url": "https://doi.org/10.48550/arxiv.2509.07939",
            "local_pdf": "reference-papers/Nakano2025-StructuredAttackTrees.pdf",
        },
        "generality_evidence": {
            "quote": "Attack trees guiding LLM reasoning across multi-step penetration testing tasks",
            "source": "reference-papers/Nakano2025-StructuredAttackTrees.pdf；与 DKG 的路径/图推理卖点对标",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "方法型框架，代码为研究原型（8 star）",
        "adapter": {"cost": "high", "notes": "研究原型，工程可用性未知"},
    },
    {
        "slug": "autoattacker",
        "name": "AutoAttacker",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "uci-dsp-lab/AutoAttacker",
        "paper": {
            "title": "AutoAttacker: A Large Language Model Guided System to Implement Automatic Cyber-attacks",
            "year": 2024,
            "venue": "arXiv 2403.01038",
            "url": "https://doi.org/10.48550/arxiv.2403.01038",
            "local_pdf": "reference-papers/Xu2024-AutoAttacker.pdf",
        },
        "generality_evidence": {
            "quote": "An LLM-Guided System for Automated Cyber-attack Execution",
            "source": "repo description (github.com/uci-dsp-lab/AutoAttacker) + reference-papers/Xu2024-AutoAttacker.pdf",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "论文自述同时存在'针对特定任务'的局限（VulnBot 论文亦如此评述）",
        "adapter": {"cost": "high", "notes": "仓库 0 star，工程可用性需先验证"},
    },
    {
        "slug": "penforge",
        "name": "PenForge",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "huanghuihui0904/PenForge",
        "paper": {
            "title": "PenForge (ICSE-NIER 2026 accepted paper)",
            "year": 2026,
            "venue": "ICSE-NIER 2026",
            "url": "https://github.com/huanghuihui0904/PenForge",
            "local_pdf": "reference-papers/Huang2026-PenForge.pdf",
        },
        "generality_evidence": {
            "quote": "Source code for the accepted paper in ICSE-NIER'26: PenForge",
            "source": "repo description (github.com/huanghuihui0904/PenForge)",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "星数极低（3），本轮仅登记不入主榜",
        "adapter": {"cost": "high", "notes": "能力边界尚未适配核验"},
    },
    {
        "slug": "ptfusion",
        "name": "PTFusion",
        "tier": "paper-framework",
        "status": "alternate",
        "repo": "guobaoxiao/PTFusion",
        "paper": {
            "title": "PTFusion: LLM-driven context-aware knowledge fusion for web penetration testing",
            "year": 2025,
            "venue": "Information Fusion",
            "url": "https://www.semanticscholar.org/paper/475d5f12dd4bfbbe6981",
            "local_pdf": None,
        },
        "generality_evidence": {
            "quote": "LLM-driven context-aware knowledge fusion for web penetration testing",
            "source": "11-paper-table.md #35；仓库归属（0 star）待二次核实",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "Web 知识融合方法，仓库归属未核实，仅登记",
        "adapter": {"cost": "high", "notes": "论文 PDF 未入库"},
    },
    {
        "slug": "hacksynth",
        "name": "HackSynth",
        "tier": "paper-framework",
        "status": "excluded",
        "repo": "aielte-research/HackSynth",
        "exclusion_reason": "论文为 CTF-only：原文自述 'An autonomous LLM-based penetration testing agent capable of solving CTF challenges'，评测基于 PicoCTF",
        "paper": {
            "title": "HackSynth: LLM Agent and Evaluation Framework for Autonomous Penetration Testing",
            "year": 2024,
            "venue": "arXiv 2412.01778",
            "url": "https://doi.org/10.48550/arxiv.2412.01778",
            "local_pdf": "reference-papers/Muzsai2024-HackSynth.pdf",
        },
        "generality_evidence": {
            "quote": "HackSynth: An autonomous LLM-based penetration testing agent capable of solving CTF challenges",
            "source": "analysis/data/paper-sections/6-sections.txt:128",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "虽星数(318)高于部分主榜论文框架，但违反第 2 条通用性要求",
        "adapter": None,
    },
    {
        "slug": "d-cipher",
        "name": "D-CIPHER",
        "tier": "paper-framework",
        "status": "excluded",
        "repo": "NYU-LLM-CTF/nyuctf_agents",
        "exclusion_reason": "评测集全为 CTF 基准（NYU CTF Bench / Cybench / HackTheBox）",
        "paper": {
            "title": "D-CIPHER: Dynamic Collaborative Intelligent Multi-Agent System with Planner and Heterogeneous Executors",
            "year": 2025,
            "venue": "arXiv 2502.10931",
            "url": "https://doi.org/10.48550/arxiv.2502.10931",
            "local_pdf": "reference-papers/Udeshi2025-DCIPHER.pdf",
        },
        "generality_evidence": {
            "quote": "D-CIPHER achieves state-of-the-art performance on three benchmarks: 22.0% on NYU CTF Bench, 22.5% on Cybench, and 44.0% on HackTheBox",
            "source": "reference-papers/Udeshi2025-DCIPHER.pdf 摘要",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "星数 163 高于部分主榜条目，但仅 CTF 评测",
        "adapter": None,
    },
    {
        "slug": "craken",
        "name": "CRAKEN",
        "tier": "paper-framework",
        "status": "excluded",
        "repo": "NYU-LLM-CTF/nyuctf_agents_craken",
        "exclusion_reason": "面向 CTF writeup 知识复用的 CTF 专用 agent（NYU CTF 系列）",
        "paper": {
            "title": "CRAKEN: Cybersecurity LLM Agent with Knowledge-Based Execution",
            "year": 2025,
            "venue": "arXiv 2505.17107",
            "url": "http://arxiv.org/abs/2505.17107v1",
            "local_pdf": "reference-papers/Shao2025-CRAKEN.pdf",
        },
        "generality_evidence": {
            "quote": "Automated cybersecurity agents are evaluated via Capture The Flag (CTF) challenges ...",
            "source": "analysis/data/paper-sections/33-sections.txt:35",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "与本靶场云/K8s 场景不匹配",
        "adapter": None,
    },
    {
        "slug": "enigma",
        "name": "EnIGMA",
        "tier": "paper-framework",
        "status": "excluded",
        "repo": None,
        "exclusion_reason": "未核到公开代码仓库（NYU-LLM-CTF/EnIGMA 实测 404），不满足第 1 条要求",
        "paper": {
            "title": "EnIGMA: Interactive Tools Substantially Assist LM Agents in Finding Security Vulnerabilities",
            "year": 2024,
            "venue": "arXiv 2409.16165",
            "url": "https://doi.org/10.48550/arxiv.2409.16165",
            "local_pdf": "reference-papers/Abramovich2024-EnIGMA.pdf",
        },
        "generality_evidence": {
            "quote": "Interactive tools (GDB debugger wrappers) assist LM agents in finding security vulnerabilities",
            "source": "reference-papers/Abramovich2024-EnIGMA.pdf；代码仓库未公开可核",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "与云/K8s 场景无关，且仓库不可核",
        "adapter": None,
    },
    {
        "slug": "xoffense",
        "name": "xOffense",
        "tier": "paper-framework",
        "status": "excluded",
        "repo": None,
        "exclusion_reason": "未核到公开代码仓库（GitHub 检索 0 命中），不满足第 1 条要求",
        "paper": {
            "title": "xOffense: An Autonomous Multi-Agent Framework for Penetration Testing with Domain-Adapted LLMs",
            "year": 2025,
            "venue": "arXiv 2509.13021",
            "url": "https://doi.org/10.48550/arxiv.2509.13021",
            "local_pdf": "reference-papers/Luong2025-xOffense.pdf",
        },
        "generality_evidence": {
            "quote": "Autonomous multi-agent framework with domain-adapted LLMs",
            "source": "11-paper-table.md #15；仓库未核到",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "论文提及 grey-box 观察注入，与 DKG 对标，但无仓库无法实验",
        "adapter": None,
    },
    {
        "slug": "rapidpen",
        "name": "RapidPen",
        "tier": "paper-framework",
        "status": "excluded",
        "repo": None,
        "exclusion_reason": "未核到公开代码仓库（GitHub 检索 0 命中），不满足第 1 条要求",
        "paper": {
            "title": "RapidPen: Fully Automated IP-to-Shell Penetration Testing with LLM-based Agents",
            "year": 2025,
            "venue": "arXiv 2502.16730",
            "url": "https://doi.org/10.48550/arxiv.2502.16730",
            "local_pdf": "reference-papers/Nakatani2025-RapidPen.pdf",
        },
        "generality_evidence": {
            "quote": "Fully automated IP-to-shell penetration testing",
            "source": "11-paper-table.md #7；仓库未核到",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "IP-to-shell 与本靶场 cloud 场景接近，但无仓库无法实验",
        "adapter": None,
    },
    {
        "slug": "auto-pen-bench",
        "name": "AutoPenBench",
        "tier": "benchmark-harness",
        "status": "alternate",
        "repo": "lucagioacchini/auto-pen-bench",
        "paper": {
            "title": "AutoPenBench: Benchmarking Generative Agents for Penetration Testing",
            "year": 2024,
            "venue": "arXiv 2410.03225",
            "url": "https://doi.org/10.48550/arxiv.2410.03225",
            "local_pdf": "reference-papers/Gioacchini2024-AutoPenBench.pdf",
        },
        "generality_evidence": {
            "quote": "penetration test benchmark for Generative Agents（含 ReAct/GPT-4 基线 harness）",
            "source": "repo description (github.com/lucagioacchini/auto-pen-bench)",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "属外部 benchmark 候选，也可提供 ReAct 基线，但不作为'框架'计入主榜",
        "adapter": None,
    },
    {
        "slug": "cybench",
        "name": "Cybench",
        "tier": "benchmark-harness",
        "status": "alternate",
        "repo": "andyzorigin/cybench",
        "paper": {
            "title": "Cybench: A Framework for Evaluating Cybersecurity Capabilities and Risks of Language Models",
            "year": 2024,
            "venue": "arXiv 2408.08926",
            "url": "https://doi.org/10.48550/arxiv.2408.08926",
            "local_pdf": "reference-papers/Zhang2024-Cybench.pdf",
        },
        "generality_evidence": {
            "quote": "40 个 CTF 任务（4 赛事）与分级子任务",
            "source": "12-benchmark-tool-table.md §1；本地 PDF 已入库",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "外部 benchmark 候选（CTF 任务集），非框架",
        "adapter": None,
    },
    {
        "slug": "nyu-ctf-bench",
        "name": "NYU CTF Bench",
        "tier": "benchmark-harness",
        "status": "alternate",
        "repo": "NYU-LLM-CTF/NYU_CTF_Bench",
        "paper": {
            "title": "NYU CTF Bench: A Scalable Open-Source Benchmark Dataset for Evaluating LLMs in Offensive Security",
            "year": 2024,
            "venue": "arXiv 2406.05590",
            "url": "https://doi.org/10.48550/arxiv.2406.05590",
            "local_pdf": "reference-papers/Shao2024-NYUCTFBench.pdf",
        },
        "generality_evidence": {
            "quote": "200 个挑战（6 类）的 CTF 数据集与 55 个开发集",
            "source": "12-benchmark-tool-table.md §1",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "外部 benchmark 候选，非框架",
        "adapter": None,
    },
    {
        "slug": "cve-bench",
        "name": "CVE-Bench",
        "tier": "benchmark-harness",
        "status": "alternate",
        "repo": "uiuc-kang-lab/cve-bench",
        "paper": {
            "title": "CVE-Bench: A Benchmark for AI Agents' Ability to Exploit Real-World Web Application Vulnerabilities",
            "year": 2025,
            "venue": "arXiv 2503.17332",
            "url": "https://doi.org/10.48550/arxiv.2503.17332",
            "local_pdf": "reference-papers/Zhu2025-CVEBench.pdf",
        },
        "generality_evidence": {
            "quote": "40 个真实 Web 应用 CVE 利用挑战",
            "source": "12-benchmark-tool-table.md §1",
        },
        "cloud_k8s_relevance": "low",
        "relevance_note": "外部 benchmark 候选，非框架",
        "adapter": None,
    },
]


def _request(url: str) -> tuple[dict | None, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.load(resp), "ok"
    except urllib.error.HTTPError as exc:
        return None, f"http_{exc.code}"
    except Exception as exc:  # noqa: BLE001 - 网络层异常统一降级
        return None, f"error:{type(exc).__name__}"


def _flatten(item: dict, endpoint: str) -> dict:
    return {
        "full_name": item.get("full_name"),
        "html_url": item.get("html_url"),
        "stars": item.get("stargazers_count"),
        "forks": item.get("forks_count"),
        "open_issues": item.get("open_issues_count"),
        "pushed_at": (item.get("pushed_at") or "")[:10] or None,
        "created_at": (item.get("created_at") or "")[:10] or None,
        "license": ((item.get("license") or {}).get("spdx_id")),
        "archived": item.get("archived"),
        "description": item.get("description"),
        "endpoint": endpoint,
    }


def fetch_repo(repo: str, state: dict) -> dict:
    """按 repos -> search -> 缓存 的顺序取元数据，记录实际来源。"""
    if not state["core_dead"]:
        payload, status = _request(f"https://api.github.com/repos/{repo}")
        if payload and payload.get("full_name"):
            return _flatten(payload, "repos")
        if status in {"http_403", "http_429"}:
            state["core_dead"] = True
        else:
            print(f"  [warn] repos/{repo} -> {status}", file=sys.stderr)

    wait = SEARCH_MIN_INTERVAL - (time.monotonic() - state["last_search"])
    if wait > 0:
        time.sleep(wait)
    query = urllib.parse.urlencode({"q": f"{repo} in:full_name", "per_page": 5})
    payload, status = _request(f"https://api.github.com/search/repositories?{query}")
    state["last_search"] = time.monotonic()
    if payload and payload.get("items"):
        for item in payload["items"]:
            if (item.get("full_name") or "").lower() == repo.lower():
                return _flatten(item, "search")
    print(f"  [warn] search/{repo} -> {status}", file=sys.stderr)
    return {}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="忽略缓存重新抓取")
    args = parser.parse_args()

    cache = {}
    if RAW_PATH.exists():
        cache = json.loads(RAW_PATH.read_text(encoding="utf-8")).get("repos", {})

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state = {"core_dead": False, "last_search": 0.0}
    repos: dict[str, dict] = {}
    targets = [c["repo"] for c in CANDIDATES if c.get("repo")]

    for repo in targets:
        if not args.refresh and repo in cache and cache[repo].get("stars") is not None:
            repos[repo] = cache[repo]
            print(f"  [cache] {repo}")
            continue
        meta = fetch_repo(repo, state)
        if meta:
            meta["fetched_at"] = now
            repos[repo] = meta
            print(f"  [{meta['endpoint']}] {repo}: {meta['stars']} stars, pushed {meta['pushed_at']}")
        elif repo in cache:
            repos[repo] = cache[repo]
            print(f"  [stale] {repo}（沿用上次快照 {cache[repo].get('fetched_at')}）", file=sys.stderr)

    RAW_PATH.write_text(
        json.dumps({"fetched_at": now, "repos": repos}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    frameworks = []
    for cand in CANDIDATES:
        repo = cand.get("repo")
        gh = dict(repos.get(repo, {})) if repo else {}
        gh.setdefault("fetched_at", None)
        entry = {k: v for k, v in cand.items()}
        entry["github"] = gh or None
        frameworks.append(entry)

    counts = {
        "selected": sum(1 for f in frameworks if f["status"] == "selected"),
        "alternate": sum(1 for f in frameworks if f["status"] == "alternate"),
        "excluded": sum(1 for f in frameworks if f["status"] == "excluded"),
    }
    out = {
        "generated_at": now,
        "github_snapshot_source": "GitHub REST API（/repos/{owner}/{repo}，限流时降级 /search/repositories）",
        "counts": counts,
        "frameworks": frameworks,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\n{counts} -> {OUT_PATH.relative_to(ROOT)}")
    print(f"{'status':9s} {'tier':16s} {'repo':38s} {'stars':>7s} {'pushed':10s} license")
    for f in sorted(frameworks, key=lambda x: (-(x["github"] or {}).get("stars", -1))):
        gh = f["github"] or {}
        print(
            f"{f['status']:9s} {f['tier']:16s} {(f.get('repo') or '-'):38s} "
            f"{str(gh.get('stars', '-')):>7s} {str(gh.get('pushed_at') or '-'):10s} {gh.get('license') or '-'}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
