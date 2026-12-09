#!/usr/bin/env python3
"""用 OpenAlex 抓取论文的引用量 / 发表 venue，写入 scripts/openalex.json。

OpenAlex 比 Semantic Scholar 限流宽松，适合批量。
用法: python3 scripts/fetch_openalex.py
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scripts", "openalex.json")

ARXIV_IDS = [
    # 已有 23 篇
    "2307.06945", "2310.05736", "2403.12968", "2310.08560", "2504.19413",
    "2310.07240", "2608.24358", "2603.03111", "2512.01420", "2505.06120",
    "2605.06353", "2610.01415", "2510.12264", "2603.12109", "2609.00455",
    "2512.24461", "2605.13050",
    # 跨模型状态直传
    "2510.03215", "2607.28979", "2608.30963", "2608.03893", "2611.13176",
    "2610.32871", "2610.11358",
    # 压缩算法顶会
    "2306.14048", "2404.14469", "2309.17453", "2406.02069", "2406.10774",
    "2505.23416", "2310.04408", "2304.08467", "2305.14788", "2310.06201",
    # 路由与模型选择
    "2406.18665", "2305.05176", "2404.14618", "2403.12031", "2406.04692",
    # Agent 记忆与状态
    "2304.03442", "2303.11366", "2405.14831", "2410.10813", "2308.10144",
    "2305.16291", "2510.04618", "2508.04664", "2508.13171",
    # Active Inference 理论
    "2002.12636", "2001.07203", "2006.04176", "2004.08128", "2201.03904",
    "2407.20292",
]


def fetch_one(aid):
    doi = f"10.48550/arxiv.{aid}"
    url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(doi, safe="")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "research-mailto@example.com"})
        d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
        host = (d.get("primary_location") or {}).get("source") or {}
        return {
            "title": d.get("title"),
            "year": d.get("publication_year"),
            "cited_by_count": d.get("cited_by_count"),
            "venue": host.get("display_name"),
            "doi": d.get("doi"),
        }
    except Exception as ex:  # noqa: BLE001
        return {"_error": str(ex)}


def main():
    data = {}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            data = json.load(f)
    for aid in ARXIV_IDS:
        if aid in data and "cited_by_count" in data[aid]:
            continue
        d = fetch_one(aid)
        data[aid] = d
        print(f"{aid:<12} {str(d.get('cited_by_count')):<7} {str(d.get('year')):<5} "
              f"{str(d.get('venue'))[:32]:<32} {str(d.get('title'))[:56]}")
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        time.sleep(0.35)
    print(f"\n写入 {OUT}（{len(data)} 条）")


if __name__ == "__main__":
    main()
