#!/usr/bin/env python3
"""补抓第二轮：修正 StructRAG 的编号误配，并从开放获取源补齐期刊论文。"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "papers", "14-graph-memory-theory")
HEAD = {"User-Agent": "Mozilla/5.0 (research; mailto:research@example.com)"}


def get(url, timeout=90):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=timeout).read()


def save_pdf(data, name):
    if data[:4] != b"%PDF":
        return False
    with open(os.path.join(OUTDIR, name), "wb") as f:
        f.write(data)
    print(f"  OK  {name}  {len(data)//1024} KB")
    return True


def try_urls(urls, name):
    for u in urls:
        try:
            d = get(u, timeout=90)
            if save_pdf(d, name):
                return True
            print(f"  非PDF {u[:70]}")
        except Exception as ex:  # noqa: BLE001
            print(f"  失败 {u[:70]} -> {ex}")
        time.sleep(1.2)
    return False


def find_structrag():
    """用 OpenAlex 检索 StructRAG，从 locations 里取出 arXiv 编号。"""
    q = urllib.parse.quote("StructRAG: Towards Efficient Knowledge Utilization")
    url = f"https://api.openalex.org/works?search={q}&per-page=3&mailto=research@example.com"
    d = json.loads(get(url).decode())
    for w in d.get("results", []):
        t = w.get("title") or ""
        if "structrag" not in t.lower():
            continue
        print(f"候选: {t}")
        print(f"  DOI: {w.get('doi')}")
        for loc in w.get("locations") or []:
            land = loc.get("landing_page_url") or ""
            pdf = loc.get("pdf_url") or ""
            m = re.search(r"arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})", land)
            if m:
                return m.group(1), t
            m2 = re.search(r"arxiv\.org/pdf/([0-9]{4}\.[0-9]{4,5})", pdf)
            if m2:
                return m2.group(1), t
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        m3 = re.search(r"arxiv\.([0-9]{4}\.[0-9]{4,5})", doi)
        if m3:
            return m3.group(1), t
    return None, None


def europepmc_pdf(doi):
    q = urllib.parse.quote(f'DOI:"{doi}"')
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="
           + q + "&format=json&resultType=lite")
    d = json.loads(get(url).decode())
    res = (d.get("resultList") or {}).get("result") or []
    for r in res:
        pmcid = r.get("pmcid")
        if pmcid:
            print(f"  EuropePMC {pmcid}")
            return [f"https://europepmc.org/articles/{pmcid}?pdf=render",
                    f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"]
    return []


def main():
    print("===== 1. StructRAG 编号修正 =====")
    aid, title = find_structrag()
    if aid:
        print(f"真实编号: {aid}  {title}")
        try_urls([f"https://arxiv.org/pdf/{aid}"], "StructRAG_HybridStructure_ICLR2025.pdf")
        with open(os.path.join(ROOT, "scripts", "graph_memory_ledger.json"),
                  "w", encoding="utf-8") as f:
            json.dump([["StructRAG_HybridStructure_ICLR2025.pdf", "PASS", aid, title, "ICLR 2025"]],
                      f, ensure_ascii=False, indent=1)
    else:
        print("未定位到 StructRAG 的 arXiv 编号")

    print("\n===== 2. Tolman-Eichenbaum Machine（Cell 2020） =====")
    urls = europepmc_pdf("10.1016/j.cell.2020.10.024")
    urls = [u for u in urls if u.endswith("?pdf=render")]
    try_urls(urls + ["https://www.cell.com/action/showPdf?pii=S0092-8674%2820%2931388-X"],
             "Whittington_TolmanEichenbaumMachine_Cell2020.pdf")

    print("\n===== 3. Garvert 2017（eLife，本就是完全开放获取） =====")
    try_urls([
        "https://cdn.elifesciences.org/articles/17086/elife-17086-v2.pdf",
        "https://cdn.elifesciences.org/articles/17086/elife-17086-v1.pdf",
        "https://elifesciences.org/articles/17086.pdf",
    ], "Garvert_AbstractRelationalMap_eLife2017.pdf")

    print("\n===== 完成 =====")


if __name__ == "__main__":
    main()
