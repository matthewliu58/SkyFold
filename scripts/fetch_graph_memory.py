#!/usr/bin/env python3
"""抓取「长期记忆 = 结构化/图结构」这条证据链的原始论文。

策略：先按 arXiv id 核验标题，再按标题检索定位没有把握的条目，
只有标题核验通过的才下载 PDF；非 arXiv 的（期刊论文）只记录 DOI。

用法: python3 -u scripts/fetch_graph_memory.py [--dry]
"""
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "papers", "14-graph-memory-theory")
API = "https://export.arxiv.org/api/query"
HEAD = {"User-Agent": "Mozilla/5.0 (research; mailto:research@example.com)"}
DRY = "--dry" in sys.argv

# (arxiv_id, 期望标题关键词, 目标文件名)
BY_ID = [
    ("2404.16130", "graph rag", "GraphRAG_LocalToGlobal_2024.pdf"),
    ("2502.14802", "non-parametric continual learning", "HippoRAG2_ICML2025.pdf"),
    ("2502.12110", "agentic memory", "AMEM_Zettelkasten_NeurIPS2025.pdf"),
    ("2501.13956", "temporal knowledge graph", "Zep_TemporalKGMemory_2025.pdf"),
    ("2410.08847", "structrag", "StructRAG_HybridStructure_2024.pdf"),
    ("2501.00309", "retrieval-augmented generation with graphs", "GraphRAG_Survey_2025.pdf"),
    ("2401.18059", "raptor", "RAPTOR_TreeOrganized_ICLR2024.pdf"),
    ("2410.05779", "lightrag", "LightRAG_DualLevelRetrieval_2024.pdf"),
]

# 神经科学 / 认知地图一侧：只给标题，靠检索定位
BY_TITLE = [
    ("What Is a Cognitive Map Organizing Knowledge for Flexible Behavior",
     "Behrens_CognitiveMap_Neuron2018.pdf"),
    ("Organizing conceptual knowledge in humans with a gridlike code",
     "Constantinescu_GridlikeCode_Science2016.pdf"),
    ("The Tolman-Eichenbaum Machine Unifying Space and Relational Memory",
     "Whittington_TolmanEichenbaumMachine_Cell2020.pdf"),
    ("Clone-structured graph representations enable flexible learning and vicarious evaluation",
     "George_CloneStructuredGraph_2021.pdf"),
    ("A map of abstract relational knowledge in the human hippocampal entorhinal cortex",
     "Garvert_AbstractRelationalMap_eLife2017.pdf"),
    ("What learning systems do intelligent agents need Complementary Learning Systems",
     "Kumaran_ComplementaryLearningSystems_TICS2016.pdf"),
    ("The graphical brain belief propagation and active inference",
     "Parr_GraphicalBrain_NetNeuro2017.pdf"),
    ("Neural representations of events arise from temporal community structure",
     "Schapiro_TemporalCommunityStructure_2013.pdf"),
]


def http_get(url, timeout=40):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=timeout).read()


def parse_entries(xml):
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        aid = re.search(r"<id>https?://arxiv\.org/abs/([^<]+)</id>", e)
        ttl = re.search(r"<title>(.*?)</title>", e, re.S)
        pub = re.search(r"<published>([^<]+)</published>", e)
        if aid and ttl:
            out.append({
                "id": aid.group(1).strip(),
                "title": re.sub(r"\s+", " ", ttl.group(1)).strip(),
                "published": pub.group(1)[:10] if pub else "",
            })
    return out


def query_by_id(aid):
    url = f"{API}?id_list={aid}"
    return parse_entries(http_get(url).decode())


def query_by_title(title):
    # arXiv 检索对引号与特殊字符敏感，先做一次短语匹配，失败则退化为全字段
    for field in ("ti", "all"):
        q = urllib.parse.quote(f'{field}:"{title}"')
        url = f"{API}?search_query={q}&max_results=3"
        try:
            got = parse_entries(http_get(url).decode())
        except Exception:  # noqa: BLE001
            got = []
        if got:
            return got
        time.sleep(3)
    return []


def fetch_pdf(aid, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 10240:
        with open(dest, "rb") as f:
            if f.read(4) == b"%PDF":
                print(f"SKIP  {os.path.basename(dest)}")
                return True
    for attempt in range(4):
        try:
            data = http_get(f"https://arxiv.org/pdf/{aid}", timeout=120)
            if data[:4] == b"%PDF":
                with open(dest, "wb") as f:
                    f.write(data)
                print(f"OK    {os.path.basename(dest)}  {len(data)//1024} KB")
                return True
            print(f"BAD   {aid} 不是 PDF（{data[:60]!r}）")
        except Exception as ex:  # noqa: BLE001
            print(f"RETRY {attempt+1} {aid} {ex}")
        time.sleep(4)
    print(f"FAIL  {aid}")
    return False


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    ledger = []

    print("===== A. 按 arXiv ID 核验 =====")
    for aid, kw, name in BY_ID:
        try:
            ents = query_by_id(aid)
        except Exception as ex:  # noqa: BLE001
            print(f"ERR   {aid} {ex}")
            ledger.append((aid, name, "QUERY_ERR", ""))
            continue
        if not ents:
            print(f"MISS  {aid} 查询无结果")
            ledger.append((aid, name, "NOT_FOUND", ""))
            continue
        real = ents[0]["id"]
        title = ents[0]["title"]
        ok = kw.lower() in title.lower()
        print(f"{'PASS' if ok else 'MISMATCH'} {aid} <- {title[:78]}")
        ledger.append((real, name, "PASS" if ok else "MISMATCH", title))
        if ok and not DRY:
            fetch_pdf(real, os.path.join(OUTDIR, name))
        time.sleep(3)

    print("\n===== B. 按标题检索（神经科学一侧） =====")
    for title, name in BY_TITLE:
        ents = query_by_title(title)
        if not ents:
            print(f"NONE  {title[:64]}")
            ledger.append(("-", name, "NOT_ON_ARXIV", title))
            continue
        e = ents[0]
        print(f"FOUND {e['id']:<14} {e['published']}  {e['title'][:66]}")
        ledger.append((e["id"], name, "FOUND", e["title"]))
        if not DRY:
            fetch_pdf(e["id"], os.path.join(OUTDIR, name))
        time.sleep(3)

    print("\n===== 台账 =====")
    for aid, name, status, title in ledger:
        print(f"{status:<14} {aid:<14} {name:<52} {title[:58]}")


if __name__ == "__main__":
    main()
