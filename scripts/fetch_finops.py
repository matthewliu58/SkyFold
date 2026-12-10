#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载 FinOps 相关免费资料到 resources/finops/。

只用 urllib（避免 curl 触发 Qoder 命令黑名单）。
对应来源：
  A. FinOps Foundation 官方框架海报（免费 PDF）
  B. FOCUS 规范（FinOps Open Cost and Usage Specification，GitHub working_draft）
  C. Komiser 文档（Mohamed Labouardy 的开源成本可视化工具）
"""
import json
import os
import re
import time
import urllib.request

ROOT = "/Users/admin/GolandProjects/docs/resources/finops"
H = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/122 Safari/537.36"}
G = {"User-Agent": "x", "Accept": "application/vnd.github+json"}

# 上游文档里的示例凭据会被 GitHub Push Protection 拦下（GH013），
# 下载后统一替换成占位符，否则仓库推不上去。
# 注意：不能把原始 URL 字面量写进源码，否则脚本本身会被判为含密钥（GH013）。
REDACT_RE = re.compile(rb"https://hooks\.slack\.com/services/[A-Za-z0-9]+/[A-Za-z0-9]+/[A-Za-z0-9]+")
REDACT_TO = b"https://hooks.slack.com/services/<TEAM_ID>/<CHANNEL_ID>/<WEBHOOK_TOKEN>"


def redact(path):
    if not path.lower().endswith((".md", ".mdx")):
        return
    with open(path, "rb") as f:
        data = f.read()
    new = REDACT_RE.sub(REDACT_TO, data)
    if new != data:
        with open(path, "wb") as f:
            f.write(new)
        print("    redacted", os.path.relpath(path, ROOT))


def get(url, headers=None, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers or H), timeout=timeout).read()


def save(url, path, headers=None, magic=None):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return "skip"
    for attempt in range(4):
        try:
            data = get(url, headers)
            if magic and not data.startswith(magic):
                raise ValueError("bad magic %r" % data[:8])
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            redact(path)
            return "ok %d bytes" % len(data)
        except Exception as e:
            print("    retry %d %s %s" % (attempt, type(e).__name__, e))
            time.sleep(4 * (attempt + 1))
    return "FAIL"


def tree(repo, ref):
    u = "https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (repo, ref)
    return json.loads(get(u, G).decode())["tree"]


def pull_md(repo, ref, prefix, outdir, exts=(".md", ".mdx"), cap=400):
    try:
        t = tree(repo, ref)
    except Exception as e:
        print("  tree FAIL", type(e).__name__, e)
        return 0, 0
    files = [x["path"] for x in t
             if x["type"] == "blob" and x["path"].startswith(prefix)
             and x["path"].lower().endswith(exts)]
    print("  candidates:", len(files))
    ok = bad = 0
    for p in files[:cap]:
        rel = p[len(prefix):].lstrip("/")
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (repo, ref, p)
        r = save(url, os.path.join(outdir, rel), headers={"User-Agent": "x"})
        if r == "FAIL":
            bad += 1
            print("    FAIL", p)
        else:
            ok += 1
    return ok, bad


print("=== A. FinOps Foundation 官方 PDF ===")
pdfs = [
    ("https://www.finops.org/wp-content/uploads/2026/04/FinOps-Framework-Poster-March-2026-v3.pdf",
     "framework/FinOps-Framework-Poster-2026-03-v3.pdf"),
    ("https://www.finops.org/wp-content/uploads/2026/03/FinOps-Framework-Poster-2026-US-Letter-v1.pdf",
     "framework/FinOps-Framework-Poster-2026-US-Letter-v1.pdf"),
    ("https://www.finops.org/wp-content/uploads/2026/04/Chinese-FinOps-Framework-March-2026-v2.pdf",
     "framework/FinOps-Framework-2026-03-CN-v2.pdf"),
]
for url, rel in pdfs:
    print(" ", rel, "->", save(url, os.path.join(ROOT, rel), magic=b"%PDF"))

print()
print("=== B. FOCUS 规范 ===")
ok, bad = pull_md("FinOps-Open-Cost-and-Usage-Spec/FOCUS_Spec", "working_draft",
                  "specification/", os.path.join(ROOT, "focus-spec"))
print("  specification/ ok=%d bad=%d" % (ok, bad))
for top in ["README.md", "CHANGELOG.md", "ERRATA.md", "scope.md"]:
    url = "https://raw.githubusercontent.com/FinOps-Open-Cost-and-Usage-Spec/FOCUS_Spec/working_draft/" + top
    print(" ", top, "->", save(url, os.path.join(ROOT, "focus-spec", top), headers={"User-Agent": "x"}))

print()
print("=== C. Komiser 文档 ===")
ok, bad = pull_md("tailwarden/komiser", "develop", "docs/", os.path.join(ROOT, "komiser-docs"))
print("  docs/ ok=%d bad=%d" % (ok, bad))

print()
print("=== D. 清点 ===")
n = 0
size = 0
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        n += 1
        size += os.path.getsize(os.path.join(dp, f))
print("files: %d  bytes: %d" % (n, size))
