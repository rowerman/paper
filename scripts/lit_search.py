#!/usr/bin/env python3
"""核心圈文献检索：OpenAlex / arXiv / Semantic Scholar -> analysis/data/。

复现命令：python3 scripts/lit_search.py
"""

from __future__ import annotations

import csv
import json
import re
import ssl
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "analysis" / "data"
DATA.mkdir(parents=True, exist_ok=True)

DATE_FROM = "2023-09-01"
DATE_TO = "2026-09-19"
MAILTO = "darwin.paper.write@example.com"
UA = "darwin-paper-lit-search/1.0 (mailto:%s)" % MAILTO

# 核心圈：LLM/agent 主导的自动化渗透测试（框架、云靶场、记忆/世界模型、经验复用、评测）
QUERIES = [
    "LLM penetration testing",
    "large language model autonomous penetration testing agent",
    "LLM agent offensive security framework",
    "autonomous penetration testing benchmark",
    "LLM vulnerability exploitation automation",
    "LLM capture the flag agent",
    "cloud penetration testing large language model",
    "kubernetes security LLM agent",
    "LLM agent memory experience reuse",
    "world model LLM agent security",
    "automated attack path discovery LLM",
    "LLM red teaming autonomous agent",
    "AI agent offensive security evaluation benchmark",
    "tool-using LLM agent vulnerability exploitation",
    "Cybench cybersecurity capabilities benchmark agents",
    "AI agents capture the flag benchmark cybersecurity",
    "LLM autonomous cyber attack emulation",
    "LLM cloud security misconfiguration detection agent",
    "LLM attack graph reasoning network penetration",
    "long-term memory agent security operations tasks",
    "LLM evasive agent honeypot detection",
    "LLM web application vulnerability exploitation agent",
    "LLM active directory attack automation",
    "benchmark LLM offensive cybersecurity tasks evaluation",
]

CTX = ssl.create_default_context()

# 检索式召回不稳定、但必须出现在清单中的标志性工作（按标题精确定位）
LANDMARKS = [
    "Cybench: A Framework for Evaluating Cybersecurity Capabilities and Risks of Language Models",
    "PentestGPT: Evaluating and Harnessing Large Language Models for Automated Penetration Testing",
    "NYU CTF Bench: A Scalable Open-Source Benchmark Dataset for Evaluating LLMs in Offensive Security",
    "AutoPenBench: Benchmarking Generative Agents for Penetration Testing",
    "CVE-Bench: A Benchmark for AI Agents Ability to Exploit Real-World Web Application Vulnerabilities",
    "EnIGMA: Interactive Tools Substantially Assist LM Agents in Finding Security Vulnerabilities",
    "AutoAttacker: A Large Language Model Guided System to Implement Automatic Cyber-attacks",
    "Getting pwn'd by AI: Penetration Testing with Large Language Models",
    "HackSynth: LLM Agent and Evaluation Framework for Autonomous Penetration Testing",
    "VulnBot: Autonomous Penetration Testing for A Multi-Agent Collaborative Framework",
    "Benchmarking Practices in LLM-driven Offensive Security: Testbeds, Metrics, and Experimental Design",
]


def http_get(url: str, retries: int = 3, sleep: float = 2.0, timeout: float = 60.0) -> bytes:
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001 - 网络降级需要如实记录
            last = exc
            if attempt < retries - 1:
                time.sleep(sleep * (attempt + 1))
    raise RuntimeError(f"GET failed: {url}: {last}")


def norm_title(title: str) -> str:
    text = unicodedata.normalize("NFKD", title or "").lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def norm_arxiv_id(raw: str) -> str:
    return (raw or "").split("v")[0].strip()


def reconstruct_abstract(inverted: dict | None) -> str:
    if not inverted:
        return ""
    positioned = [(pos, word) for word, positions in inverted.items() for pos in positions]
    return " ".join(word for _, word in sorted(positioned))


def keywords(title: str, abstract: str) -> dict:
    text = f"{title} {abstract}".lower()
    return {
        "llm": bool(re.search(r"\bllm\b|large language model|gpt-?[34]|gpt-?5|language model", text)),
        "pentest": bool(re.search(r"penetration test|pentest|offensive secur|red team|ethical hack", text)),
        "autonomy": bool(re.search(r"autonomous|\bagent\b|\bagents\b|multi-agent|self-?driven", text)),
        "cloud": bool(re.search(r"\bcloud\b|kubernetes|\bk8s\b|aws|azure|gcp|iam\b|serverless|container", text)),
        "benchmark": bool(re.search(r"benchmark|dataset|evaluation suite|testbed|range\b", text)),
        "memory": bool(re.search(r"memory|world model|knowledge graph|\brag\b|experience reuse|retrieval", text)),
        "exploit": bool(re.search(r"exploit|vulnerabilit|attack path|privilege escalation|lateral movement", text)),
    }


def tier_of(kw: dict) -> str:
    if kw["llm"] and kw["pentest"] and kw["autonomy"]:
        return "A"
    if kw["llm"] and kw["pentest"]:
        return "B"
    if kw["llm"] and kw["exploit"]:
        return "C"
    if kw["llm"] and kw["cloud"]:
        return "C"
    return "D"


def add(records: dict, rec: dict) -> None:
    keys = []
    if rec.get("doi"):
        keys.append("doi:" + rec["doi"].lower())
    if rec.get("arxiv_id"):
        keys.append("arxiv:" + norm_arxiv_id(rec["arxiv_id"]))
    if rec.get("title"):
        keys.append("title:" + norm_title(rec["title"]))
    if not keys:
        return
    hit = next((records[k] for k in keys if k in records), None)
    if hit is None:
        rec["tier"] = "A" if rec.get("curated") else tier_of(rec["keywords"])
        for key in keys:
            records[key] = rec
        return
    for key in keys:
        records.setdefault(key, hit)
    hit["sources"] = sorted(set(hit["sources"]) | set(rec["sources"]))
    for field in ("doi", "arxiv_id", "venue", "pdf_url", "abstract"):
        if not hit.get(field) and rec.get(field):
            hit[field] = rec[field]
    hit["cited_by"] = max(hit.get("cited_by", 0), rec.get("cited_by", 0))
    hit["keywords"] = {k: hit["keywords"][k] or rec["keywords"][k] for k in hit["keywords"]}
    hit["curated"] = bool(hit.get("curated") or rec.get("curated"))
    hit["tier"] = "A" if hit["curated"] else tier_of(hit["keywords"])


def search_openalex(records: dict, log: list) -> None:
    per_query = {}
    for query in QUERIES:
        url = ("https://api.openalex.org/works?"
               + urllib.parse.urlencode({
                   "search": query,
                   "filter": f"from_publication_date:{DATE_FROM},to_publication_date:{DATE_TO}",
                   "per-page": 200,
                   "cursor": "*",
                   "mailto": MAILTO,
               }))
        try:
            payload = json.loads(http_get(url))
        except Exception as exc:  # noqa: BLE001
            per_query[query] = {"error": str(exc)}
            log.append({"db": "openalex", "query": query, "error": str(exc)})
            continue
        results = payload.get("results", [])
        per_query[query] = {"count": payload.get("meta", {}).get("count"), "fetched": len(results)}
        log.append({"db": "openalex", "query": query, "count": payload.get("meta", {}).get("count"), "fetched": len(results)})
        for item in results:
            loc = item.get("best_oa_location") or {}
            add(records, {
                "sources": ["openalex"],
                "source_id": item.get("id"),
                "title": item.get("title") or "",
                "year": item.get("publication_year"),
                "date": item.get("publication_date"),
                "venue": ((item.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
                "type": item.get("type") or "",
                "doi": (item.get("doi") or "").replace("https://doi.org/", ""),
                "arxiv_id": (item.get("ids") or {}).get("arxiv", "").replace("https://arxiv.org/abs/", ""),
                "url": item.get("doi") or (item.get("primary_location") or {}).get("landing_page_url") or item.get("id") or "",
                "pdf_url": loc.get("pdf_url") or "",
                "authors": [a["author"]["display_name"] for a in (item.get("authorships") or [])[:6]],
                "cited_by": item.get("cited_by_count") or 0,
                "abstract": reconstruct_abstract(item.get("abstract_inverted_index")),
                "keywords": keywords(item.get("title") or "", ""),
            })
    (DATA / "openalex_raw.json").write_text(
        json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(), "per_query": per_query}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def search_arxiv(records: dict, log: list) -> None:
    per_query = {}
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for query in QUERIES:
        url = ("https://export.arxiv.org/api/query?"
               + urllib.parse.urlencode({
                   "search_query": " AND ".join(f'all:"{word}"' for word in query.split() if len(word) > 1),
                   "start": 0,
                   "max_results": 100,
                   "sortBy": "submittedDate",
                   "sortOrder": "descending",
               }))
        try:
            raw = http_get(url, retries=2, sleep=5.0, timeout=90.0)
            root = ET.fromstring(raw)
        except Exception as exc:  # noqa: BLE001
            per_query[query] = {"error": str(exc)}
            log.append({"db": "arxiv", "query": query, "error": str(exc)})
            time.sleep(3.5)
            continue
        entries = root.findall("a:entry", ns)
        kept = 0
        for entry in entries:
            published = (entry.findtext("a:published", "", ns) or "")[:10]
            if not (DATE_FROM <= published <= DATE_TO):
                continue
            kept += 1
            link = entry.findtext("a:id", "", ns) or ""
            pdf = next((l.get("href") for l in entry.findall("a:link", ns) if l.get("title") == "pdf"), "")
            title = " ".join((entry.findtext("a:title", "", ns) or "").split())
            summary = " ".join((entry.findtext("a:summary", "", ns) or "").split())
            add(records, {
                "sources": ["arxiv"],
                "source_id": link,
                "title": title,
                "year": int(published[:4]) if published else None,
                "date": published,
                "venue": "arXiv preprint",
                "type": "preprint",
                "doi": entry.findtext("{http://arxiv.org/schemas/atom}doi", "", ns) or "",
                "arxiv_id": norm_arxiv_id(link.rsplit("/", 1)[-1]),
                "url": link,
                "pdf_url": pdf,
                "authors": [a.findtext("a:name", "", ns) for a in entry.findall("a:author", ns)][:6],
                "cited_by": 0,
                "abstract": summary,
                "keywords": keywords(title, summary),
            })
        per_query[query] = {"fetched": len(entries), "in_window": kept}
        log.append({"db": "arxiv", "query": query, "fetched": len(entries), "in_window": kept})
        time.sleep(3.5)
    (DATA / "arxiv_raw.json").write_text(
        json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(), "per_query": per_query}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def search_s2(records: dict, log: list) -> None:
    fields = "title,year,venue,externalIds,openAccessPdf,abstract,citationCount,publicationTypes,url"
    per_query = {}
    for query in QUERIES:
        url = ("https://api.semanticscholar.org/graph/v1/paper/search/bulk?"
               + urllib.parse.urlencode({
                   "query": query,
                   "year": f"{DATE_FROM[:4]}-{DATE_TO[:4]}",
                   "fields": fields,
               }))
        try:
            payload = json.loads(http_get(url, retries=3, sleep=8.0, timeout=60.0))
        except Exception as exc:  # noqa: BLE001
            per_query[query] = {"error": str(exc)}
            log.append({"db": "semanticscholar", "query": query, "error": str(exc)})
            time.sleep(4.0)
            continue
        rows = payload.get("data") or []
        per_query[query] = {"total": payload.get("total"), "fetched": len(rows)}
        log.append({"db": "semanticscholar", "query": query, "total": payload.get("total"), "fetched": len(rows)})
        for item in rows:
            ext = item.get("externalIds") or {}
            oa = item.get("openAccessPdf") or {}
            add(records, {
                "sources": ["semanticscholar"],
                "source_id": item.get("paperId"),
                "title": item.get("title") or "",
                "year": item.get("year"),
                "date": str(item.get("year") or ""),
                "venue": item.get("venue") or "",
                "type": ",".join(item.get("publicationTypes") or []),
                "doi": ext.get("DOI") or "",
                "arxiv_id": ext.get("ArXiv") or "",
                "url": item.get("url") or "",
                "pdf_url": oa.get("url") or "",
                "authors": [],
                "cited_by": item.get("citationCount") or 0,
                "abstract": item.get("abstract") or "",
                "keywords": keywords(item.get("title") or "", item.get("abstract") or ""),
            })
        time.sleep(4.0)
    (DATA / "s2_raw.json").write_text(
        json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(), "per_query": per_query}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def search_landmarks(records: dict, log: list) -> None:
    """按标题精确定位标志性工作，弥补关键词检索的漏召回。

    已在数据集中命中（标题相似度 ≥0.7）的地标直接复用，避免重复消耗
    OpenAlex 的共享日配额。
    """
    local = {}
    for rec in records.values():
        local[norm_title(rec.get("title") or "")] = rec
    per_query = {}
    for title in LANDMARKS:
        target_tokens = set(norm_title(title).split())
        best_local, best_local_score = None, 0.0
        for candidate_key, rec in local.items():
            score = len(target_tokens & set(candidate_key.split())) / max(1, len(target_tokens))
            if score > best_local_score:
                best_local, best_local_score = rec, score
        if best_local is not None and best_local_score >= 0.7:
            best_local["curated"] = True
            best_local["tier"] = "A"
            per_query[title] = {"matched": True, "source": "existing", "found": best_local.get("title"),
                                "year": best_local.get("year")}
            log.append({"db": "landmark", "query": title, "matched": True, "source": "existing",
                        "found": best_local.get("title")})
            continue
        query_terms = " ".join(re.sub(r"[^\w\s-]", " ", title).split()[:8])
        url = ("https://api.openalex.org/works?"
               + urllib.parse.urlencode({
                   "filter": "title.search:" + query_terms,
                   "per-page": 5,
                   "mailto": MAILTO,
               }))
        try:
            payload = json.loads(http_get(url))
        except Exception as exc:  # noqa: BLE001
            per_query[title] = {"error": str(exc)}
            log.append({"db": "landmark", "query": title, "error": str(exc)})
            continue
        best, best_score = None, 0.0
        for item in payload.get("results", []):
            target = norm_title(title)
            candidate = norm_title(item.get("title") or "")
            if not candidate:
                continue
            score = len(set(target.split()) & set(candidate.split())) / max(1, len(set(target.split())))
            if score > best_score:
                best, best_score = item, score
        if best is None or best_score < 0.7:
            per_query[title] = {"matched": False, "best_score": round(best_score, 2)}
            log.append({"db": "landmark", "query": title, "matched": False})
            continue
        loc = best.get("best_oa_location") or {}
        per_query[title] = {"matched": True, "found": best.get("title"), "year": best.get("publication_year")}
        log.append({"db": "landmark", "query": title, "matched": True, "found": best.get("title")})
        add(records, {
            "sources": ["landmark"],
            "source_id": best.get("id"),
            "title": best.get("title") or "",
            "year": best.get("publication_year"),
            "date": best.get("publication_date"),
            "venue": ((best.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
            "type": best.get("type") or "",
            "doi": (best.get("doi") or "").replace("https://doi.org/", ""),
            "arxiv_id": (best.get("ids") or {}).get("arxiv", "").replace("https://arxiv.org/abs/", ""),
            "url": best.get("doi") or best.get("id") or "",
            "pdf_url": loc.get("pdf_url") or "",
            "authors": [a["author"]["display_name"] for a in (best.get("authorships") or [])[:6]],
            "cited_by": best.get("cited_by_count") or 0,
            "abstract": reconstruct_abstract(best.get("abstract_inverted_index")),
            "keywords": keywords(best.get("title") or "", ""),
            "curated": True,
        })
    (DATA / "landmark_raw.json").write_text(
        json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(), "per_query": per_query}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def write_outputs(records: dict, log: list) -> None:
    unique = {}
    for rec in records.values():
        key = "doi:" + rec["doi"].lower() if rec.get("doi") else (
            "arxiv:" + norm_arxiv_id(rec["arxiv_id"]) if rec.get("arxiv_id") else "title:" + norm_title(rec["title"]))
        if key not in unique:
            unique[key] = rec
    papers = sorted(unique.values(), key=lambda r: (r["tier"], -int(r.get("cited_by") or 0), -(r.get("year") or 0)))

    tier_counts: dict = {}
    for paper in papers:
        tier_counts[paper["tier"]] = tier_counts.get(paper["tier"], 0) + 1

    (DATA / "papers.json").write_text(
        json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(), "tier_counts": tier_counts, "papers": papers},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    with (DATA / "papers.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["tier", "title", "year", "venue", "type", "doi", "arxiv_id", "url", "pdf_url",
                         "cited_by", "sources", "keywords"])
        for paper in papers:
            writer.writerow([
                paper["tier"], paper["title"], paper.get("year"), paper.get("venue"), paper.get("type"),
                paper.get("doi"), paper.get("arxiv_id"), paper.get("url"), paper.get("pdf_url"),
                paper.get("cited_by"), "|".join(paper.get("sources", [])),
                "|".join(k for k, v in paper["keywords"].items() if v),
            ])
    (DATA / "queries.json").write_text(
        json.dumps({
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "date_from": DATE_FROM,
            "date_to": DATE_TO,
            "queries": QUERIES,
            "log": log,
            "unique_papers": len(papers),
            "tier_counts": tier_counts,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps({"unique_papers": len(papers), "tier_counts": tier_counts}, ensure_ascii=False, indent=2))


def main() -> None:
    records: dict = {}
    log: list = []
    if "--only-landmarks" in sys.argv:
        existing = json.loads((DATA / "papers.json").read_text(encoding="utf-8"))["papers"]
        for paper in existing:
            add(records, paper)
        previous = json.loads((DATA / "queries.json").read_text(encoding="utf-8"))
        log = [entry for entry in previous.get("log", []) if entry.get("db") != "landmark"]
        search_landmarks(records, log)
        write_outputs(records, log)
        return
    for name, fn in (("openalex", search_openalex), ("arxiv", search_arxiv), ("semanticscholar", search_s2)):
        started = time.time()
        try:
            fn(records, log)
        except Exception as exc:  # noqa: BLE001
            log.append({"db": name, "error": f"fatal: {exc}"})
        print(f"[{name}] done in {time.time() - started:.1f}s", flush=True)
    search_landmarks(records, log)
    write_outputs(records, log)


if __name__ == "__main__":
    main()
