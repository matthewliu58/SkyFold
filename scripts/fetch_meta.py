#!/usr/bin/env python3
"""抓取候选论文的发表会议与引用量（Semantic Scholar），结果写入 scripts/meta.json。

用法: python3 scripts/fetch_meta.py
"""
import json
import os
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scripts", "meta.json")

IDS = [
    # 已有 23 篇
    "2307.06945",                                  # ICAE
    "2310.05736",                                  # LLMLingua
    "2403.12968",                                  # LLMLingua-2
    "2404.07190",                                  # LongLLMLingua(占位, 以 ACL 版为准)
    "2310.08560",                                  # MemGPT
    "2504.19413",                                  # Mem0
    "2310.07240",                                  # CacheGen
    "2608.24358",                                  # Handoff Tax
    "2603.03111",                                  # Performance Drift
    "2512.01420",                                  # PromptBridge
    "2505.06120",                                  # Lost in Conversation
    "2605.06353",                                  # SEQUOR
    "2610.01415",                                  # Beyond Memory
    "2510.12264",                                  # T3
    "2603.12109",                                  # Information Self-Locking
    "2609.00455",                                  # Belief-based World Models
    "2512.24461",                                  # Align While Search
    "2605.13050",                                  # Context Training Active Info Seeking
    # 新增候选
    "2306.14048",                                  # H2O
    "2404.14469",                                  # SnapKV
    "2309.17453",                                  # StreamingLLM
    "2406.02069",                                  # PyramidKV
    "2406.10774",                                  # Quest
    "2505.23416",                                  # KVzip
    "2510.03215",                                  # Cache-to-Cache
    "2607.28979",                                  # Mixture-of-Translators
    "2610.32871",                                  # J-Comm
    "2310.04408",                                  # RECOMP
    "2310.06201",                                  # Selective Context (LLMLingua 前身对比)
    "2304.08467",                                  # Gist Tokens
    "2305.14788",                                  # AutoCompressor
    "2406.18665",                                  # RouteLLM
    "2305.05176",                                  # FrugalGPT
    "2403.12031",                                  # RouterBench
    "2404.14618",                                  # HybridLLM
    "2406.04692",                                  # Mixture-of-Agents
    "2304.03442",                                  # Generative Agents
    "2303.11366",                                  # Reflexion
    "2405.14831",                                  # HippoRAG
    "2410.10813",                                  # LongMemEval
    "2308.10144",                                  # ExpeL
    "2305.16291",                                  # Voyager
    "2001.07203",                                  # Da Costa: AIF on discrete state spaces
    "2002.12636",                                  # Tschantz: RL through active inference
    "2006.04176",                                  # Fountas: Deep AIF w/ Monte-Carlo
    "2004.08128",                                  # Millidge: Whence the EFE
    "2201.03904",                                  # pymdp
    "2407.20292",                                  # Friston: From pixels to planning
]

FIELDS = "title,venue,publicationVenue,year,citationCount,influentialCitationCount,externalIds,authors"


def fetch(aid):
    url = (
        f"https://api.semanticscholar.org/graph/v1/paper/arXiv:{aid}"
        f"?fields={FIELDS}"
    )
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
        except Exception as ex:  # noqa: BLE001
            if attempt == 3:
                return {"_error": str(ex)}
            time.sleep(5 * (attempt + 1))


def main():
    data = {}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            data = json.load(f)
    for aid in IDS:
        if aid in data and "citationCount" in data[aid]:
            print(f"SKIP {aid}")
            continue
        d = fetch(aid)
        data[aid] = d
        v = d.get("venue") or "-"
        print(f"{aid:<12} {d.get('citationCount')} | {d.get('year')} | {v[:34]} | {d.get('title','')[:52]}")
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        time.sleep(1.5)
    print(f"\n写入 {OUT}（{len(data)} 条）")


if __name__ == "__main__":
    main()
