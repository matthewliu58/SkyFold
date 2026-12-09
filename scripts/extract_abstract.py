#!/usr/bin/env python3
"""精简提取：每篇论文的页数、标题区、Abstract 段。用于撰写 README。"""
import glob
import os
import re

from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
papers = sorted(glob.glob(os.path.join(ROOT, "papers", "**", "*.pdf"), recursive=True))

for p in papers:
    rel = os.path.relpath(p, ROOT)
    r = PdfReader(p)
    txt = "\n".join((r.pages[i].extract_text() or "") for i in range(min(2, len(r.pages))))
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n{2,}", "\n", txt)
    m = re.search(r"Abstract", txt, re.I)
    title = txt[:900]
    abstract = txt[m.start(): m.start() + 2000] if m else ""
    print("=" * 90)
    print(f"[{rel}]  pages={len(r.pages)}")
    print("-- 标题区 --")
    print(title[:500])
    print("-- 摘要 --")
    print(abstract)
    print()
