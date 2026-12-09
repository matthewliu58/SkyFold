#!/usr/bin/env python3
"""用 OpenAlex 核验并补抓「记忆=结构化图」证据链的剩余条目。

- arXiv 侧：按 DOI 10.48550/arxiv.<id> 核验后下载
- 神经科学侧：按标题检索，拿到真实标题/期刊/年份/DOI，有开放获取 PDF 才下载，
  否则只记录 DOI（期刊论文多为付费墙，不静默编造来源）

用法: python3 -u scripts/fetch_graph_memory_theory.py
"""
import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "papers", "14-graph-memory-theory")
HEAD = {"User-Agent": "Mozilla/5.0 (research; mailto:research@example.com)"}

ARXIV = [
    ("2410.08847", "structrag", "StructRAG_HybridStructure_2024.pdf"),
    ("2501.00309", "retrieval-augmented generation with graphs", "GraphRAG_Survey_2025.pdf"),
]

TITLES = [
    ("What Is a Cognitive Map? Organizing Knowledge for Flexible Behavior",
     "Behrens_CognitiveMap_Neuron2018.pdf"),
    ("Organizing conceptual knowledge in humans with a gridlike code",
     "Constantinescu_GridlikeCode_Science2016.pdf"),
    ("The Tolman-Eichenbaum Machine: Unifying Space and Relational Memory through Generalization in the Hippocampal Formation",
     "Whittington_TolmanEichenbaumMachine_Cell2020.pdf"),
    ("Clone-structured graph representations enable flexible learning and vicarious evaluation of cognitive maps",
     "George_CloneStructuredGraph_NatCommun2021.pdf"),
    ("A map of abstract relational knowledge in the human hippocampal-entorhinal cortex",
     "Garvert_AbstractRelationalMap_eLife2017.pdf"),
    ("What learning systems do intelligent agents need? Complementary Learning Systems Theory Updated",
     "Kumaran_ComplementaryLearningSystems_TICS2016.pdf"),
    ("The graphical brain: belief propagation and active inference",
     "Parr_GraphicalBrain_NetNeuro2017.pdf"),
    ("Neural representations of events arise from temporal community structure",
     "Schapiro_TemporalCommunityStructure_NatNeuro2013.pdf"),
    ("What Learning Systems do Intelligent Agents Need? Complementary Learning Systems Theory Updated",
     "Kumaran_CLS_dedup.pdf"),
]


def get(url, timeout=45):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=timeout).read()


def oa_search(title):
    q = urllib.parse.quote(title)
    url = f"https://api.openalex.org/works?search={q}&per-page=3&mailto=research@example.com"
    d = json.loads(get(url).decode())
    return d.get("results", [])


def oa_by_arxiv(aid):
    doi = urllib.parse.quote(f"10.48550/arxiv.{aid}", safe="")
    url = f"https://api.openalex.org/works/doi:{doi}?mailto=research@example.com"
    try:
        return json.loads(get(url).decode())
    except Exception as ex:  # noqa: BLE001
        print(f"  arXiv-DOI 查询失败 {aid}: {ex}")
        return None


def try_download(url, dest):
    if not url:
        return False
    try:
        data = get(url, timeout=120)
    except Exception as ex:  # noqa: BLE001
        print(f"  DL 失败 {ex}")
        return False
    if data[:4] != b"%PDF":
        print(f"  非 PDF（{data[:40]!r}）")
        return False
    with open(dest, "wb") as f:
        f.write(data)
    print(f"  OK  {os.path.basename(dest)}  {len(data)//1024} KB")
    return True


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    report = []

    print("===== A. arXiv 侧补抓 =====")
    for aid, kw, name in ARXIV:
        d = oa_by_arxiv(aid)
        if not d:
            report.append((name, "ARXIV_QUERY_FAIL", "", "", ""))
            time.sleep(1.2)
            continue
        title = d.get("title") or ""
        ok = kw in title.lower()
        print(f"{'PASS' if ok else 'MISMATCH'} {aid} -> {title[:76]}")
        if ok:
            try_download(f"https://arxiv.org/pdf/{aid}",
                         os.path.join(OUTDIR, name))
        report.append((name, "PASS" if ok else "MISMATCH", aid, title, ""))
        time.sleep(1.2)

    print("\n===== B. 神经科学侧（OpenAlex 检索） =====")
    for title, name in TITLES:
        if name.endswith("_dedup.pdf"):
            continue
        try:
            res = oa_search(title)
        except Exception as ex:  # noqa: BLE001
            print(f"ERR {title[:50]} {ex}")
            report.append((name, "OPENALEX_ERR", "", title, ""))
            time.sleep(1.5)
            continue
        if not res:
            print(f"NONE {title[:60]}")
            report.append((name, "NOT_FOUND", "", title, ""))
            time.sleep(1.5)
            continue
        w = res[0]
        host = (w.get("primary_location") or {}).get("source") or {}
        venue = host.get("display_name") or ""
        year = w.get("publication_year")
        doi = w.get("doi") or ""
        cited = w.get("cited_by_count")
        oa = w.get("best_oa_location") or {}
        pdf = oa.get("pdf_url")
        print(f"\n[{name}]")
        print(f"  标题 : {w.get('title')}")
        print(f"  发表 : {venue} · {year} · 引用 {cited}")
        print(f"  DOI  : {doi}")
        print(f"  OA   : {pdf or '（无开放获取 PDF）'}")
        got = try_download(pdf, os.path.join(OUTDIR, name)) if pdf else False
        report.append((name, "DOWNLOADED" if got else "DOI_ONLY", doi, w.get("title") or "", venue))
        time.sleep(1.5)

    print("\n===== 台账 =====")
    for name, status, doi, title, venue in report:
        print(f"{status:<14} {name:<48} {doi or '-':<34} {(venue or '')[:28]}")
    with open(os.path.join(ROOT, "scripts", "graph_memory_ledger.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(f"\n台账写入 scripts/graph_memory_ledger.json（{len(report)} 条）")


if __name__ == "__main__":
    main()
