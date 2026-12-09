#!/usr/bin/env python3
"""第三轮：尝试从 PMC / EuropePMC 抓取付费期刊的开放全文 PDF。"""
import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "papers", "14-graph-memory-theory")
HEAD = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120 Safari/537.36"}

TARGETS = [
    ("10.1016/j.cell.2020.10.024", "Whittington_TolmanEichenbaumMachine_Cell2020.pdf"),
    ("10.1016/j.neuron.2018.10.002", "Behrens_CognitiveMap_Neuron2018.pdf"),
    ("10.1016/j.tics.2016.05.004", "Kumaran_ComplementaryLearningSystems_TICS2016.pdf"),
    ("10.1038/nn.3331", "Schapiro_TemporalCommunityStructure_NatNeuro2013.pdf"),
]


def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=timeout).read()


def pmcid_of(doi):
    q = urllib.parse.quote(f'DOI:"{doi}"')
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="
           + q + "&format=json&resultType=lite")
    d = json.loads(get(url).decode())
    for r in (d.get("resultList") or {}).get("result") or []:
        if r.get("pmcid"):
            return r["pmcid"]
    return None


def grab(doi, name):
    try:
        pmcid = pmcid_of(doi)
    except Exception as ex:  # noqa: BLE001
        print(f"  {name}: 检索失败 {ex}")
        return False
    if not pmcid:
        print(f"  {name}: 无 PMC 全文")
        return False
    print(f"  {name}: {pmcid}")
    urls = [
        f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/pdf/",
        f"https://europepmc.org/api/fulltextRepo?pprId={pmcid}&type=FILE&fileName=main.xml",
        f"https://europepmc.org/articles/{pmcid}?pdf=render",
    ]
    for u in urls:
        try:
            d = get(u)
            if d[:4] == b"%PDF":
                with open(os.path.join(OUTDIR, name), "wb") as f:
                    f.write(d)
                print(f"    OK {len(d)//1024} KB  <- {u[:60]}")
                return True
            print(f"    非PDF {u[:60]}")
        except Exception as ex:  # noqa: BLE001
            print(f"    失败 {u[:60]} -> {ex}")
        time.sleep(1.5)
    return False


for doi, name in TARGETS:
    grab(doi, name)

print("\n--- 最终目录 ---")
for f in sorted(os.listdir(OUTDIR)):
    print(f"{os.path.getsize(os.path.join(OUTDIR, f))//1024:>6} KB  {f}")
