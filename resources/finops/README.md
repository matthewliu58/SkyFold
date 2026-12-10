# FinOps 资料（非论文）

> **抓取日期**：2026-12-10 ｜ **抓取脚本**：[`scripts/fetch_finops.py`](../../scripts/fetch_finops.py)（已存在的文件会跳过，可重跑）
> **本目录与 `papers/` 的区别**：`papers/` 存的是论文 PDF；这里存的是**规范原文、框架海报、工具文档**这类一手但非论文的材料。

## 一、已下载内容

共 **393 个文件 / 约 3.0 MB**。

| 目录 | 内容 | 来源 | 文件数 / 体积 |
|---|---|---|---|
| [`framework/`](framework/) | FinOps Framework 2026-03 官方海报（英文 v3、US Letter v1、中文 v2） | finops.org 公开 PDF | 3 / 1.4 MB |
| [`focus-spec/`](focus-spec/) | **FOCUS 规范**（FinOps Open Cost and Usage Specification）`specification/` 全量 md + 顶层 README / CHANGELOG / ERRATA / scope | GitHub `FinOps-Open-Cost-and-Usage-Spec/FOCUS_Spec` @ `working_draft` | 354 / 2.2 MB |
| [`komiser-docs/`](komiser-docs/) | **Komiser** 官方文档全量 md（getting-started / configuration / guides / api-reference / essentials） | GitHub `tailwarden/komiser` @ `develop` | 36 / 192 KB |

### 读法提示

- **`framework/` 三份都是单页海报**，不是长文档。英文两份的**文字层不可提取**（字体子集化且无 ToUnicode 映射，pypdf 只能读出字形编号），只能当图看；**中文版文字可正常提取**。要读全文请看在线版 <https://www.finops.org/framework/>。
- **`focus-spec/` 是 working_draft 分支**，不是已发布的正式版。正式版以 <https://focus.finops.org/> 为准，`CHANGELOG.md` 与 `ERRATA.md` 记录了与已发布版的差异。
- **`komiser-docs/` 是 Mintlify 源文件**（含 `mint.json`、`_snippets/`），不是渲染后的网页；图片与 logo 未下载。
- **`komiser-docs/guides/alerts.mdx` 已做一处脱敏**：上游示例里的 Slack Incoming Webhook URL（`T00000000/B00000000/XXXX…`）被 GitHub Push Protection 判定为密钥形态（GH013），已替换为 `<TEAM_ID>/<CHANNEL_ID>/<WEBHOOK_TOKEN>` 占位符。该值本就是文档里的假示例，但不带占位符就推不上去；`scripts/fetch_finops.py` 已内置同样的脱敏规则，重跑不会把它带回来。

## 二、原本想要的两本书：**都没有下载，且都不存在可正当获取的全文**

| 书 | 核验结论 |
|---|---|
| **Practical FinOps** — Mohamed Labouardy | **是 Manning MEAP，不是已出版书。** 未定稿、**无 ISBN**，因此 Open Library / Crossref / OpenAlex / Google Books 全部查不到。载体是 Manning 付费订阅；`manning.com/books/practical-finops` 及 5 个候选 slug 均 404，站内搜索为 JS 渲染的 SPA（返回 200 但 body 0 字节），无法脚本化取得。Manning 官方账号原话：「Mohamed Labouardy's new **MEAP**, Practical FinOps…」（2025-06 上线）。**通常可免费取第 1 章，但需要先登录 Manning 账号**——这一步无法代做。 |
| **The Cloud FinOps Playbook for Google Cloud** — Eric Lam / Pathik Sharma / Bruce Warner | **Packt Publishing, 2026**，书目已核实。付费墙；Packt 官网对脚本请求返回 **403**；Internet Archive 无可借副本（`title:"cloud finops playbook"` → 0）。 |

### 一条需要纠正的外部信息

此前流传的简介称《Practical FinOps》「2026 年 2 月出版」，并给出了「多云统一报告对比、用 LLM 做异常检测、Kubernetes 成本归因」等具体章节内容——**这两点都不可靠**：该书仍在 MEAP 阶段，不存在出版日期；章节结构随时变动，这种颗粒度的描述不可能准确。「作者是 Tailwarden CTO」这一条是对的。

## 三、免费在线资源（未下载，仅索引）

这些是上面两份材料的**替代**，不是那两本书的等价物：

- FinOps Framework 全文（HTML）：<https://www.finops.org/framework/>
- FOCUS 规范正式版：<https://focus.finops.org/>
- FinOps for AI / AI for FinOps 专题：<https://www.finops.org/topic/ai-finops/> 、<https://www.finops.org/topic/ai-for-finops/>
- Microsoft FinOps Framework（Azure 侧落地）：<https://learn.microsoft.com/cloud-computing/finops/>
- Komiser 源码：<https://github.com/tailwarden/komiser> ｜ 渲染后的官方文档：<https://docs.komiser.io/>
