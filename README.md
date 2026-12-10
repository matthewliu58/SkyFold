# Entropy-Aware Context Migration 论文阅读清单

本仓库整理了 **Cross-Model Context Migration / Context Handoff**（熵感知跨模型上下文迁移）方向的核⼼阅读材料，共 **77 篇论文**（PDF 已全部下载到 `papers/`，分 14 组）。

其中 **24–77 号** 是顶会与高引论文补强，按 **发表会议 / 引用量** 双维度筛选，并在文末附有 **论坛与社区讨论** 汇总。引用量数据由 `scripts/fetch_openalex.py` 从 OpenAlex 抓取，可复核。

第 14 组（结构化长期记忆 / 认知地图）另有 **4 篇奠基理论仅有 DOI**（Cell 2020 / Neuron 2018 / Trends Cogn Sci 2016 / Nat Neurosci 2013 均在付费墙内），不计入 77 篇 PDF。

## 研究问题的精确定义

本方向**不是**一般的 Agent Memory，也**不是**单纯把长对话压缩成摘要，而是：

> **Agent 正在使用模型 A（例如 Claude）执行到一半，切换到模型 B（例如 DeepSeek），如何把 A 的对话历史压缩成 B 能够理解、并且能够继续完成原任务的上下文？**

这意味着压缩之外还要解决**跨模型的理解差异**：A 认为重要的信息 B 未必能正确理解；A 的隐含推理与任务状态也未必能通过普通摘要完整传递。

```text
Source Model A（Claude）
  历史对话、推理轨迹、工具调用、任务状态
        ↓
Context Migration Engine
  信息抽取 → 任务状态建模 → 信念更新 → 重要性与不确定性评估
  → Token Budget 下的压缩 → 目标模型适配
        ↓
Target Model B（DeepSeek）
  接收迁移后的上下文，继续原有任务
        ↓
Evaluation
  任务连续性、事实保留、约束保留、切换后成功率、Token 成本
```

### 两条待验证的核心假设

1. **在相同 Token Budget 下，基于 Belief 与不确定性的信息保留策略，是否比 ACON 这类基于失败反馈优化的压缩策略，更能维持跨模型迁移后的任务连续性？**
2. **Active Inference-based Context Migration 能否根据任务状态、信息不确定性和目标模型特性，动态决定需要迁移的信息及其表示方式，从而优于固定摘要和普通压缩？**

> **实验设计红线**：所有对比方法必须使用**相同 Token Budget**、相同源模型、相同目标模型、相同任务，否则无法证明 AIF 的优势。

### 阅读目标

不是泛读 Agent Memory，而是搞清楚五件事：

1. 现有算法**如何压缩**上下文；
2. 它们**如何判断信息的价值**；
3. Agent **如何维护任务状态**；
4. 状态**如何跨模型迁移**，切换究竟损失什么；
5. **压缩方式与切换方向之间**存在怎样的交互。

---

## 目录结构

```text
.
├── README.md
├── notes/
│   └── 2026-12-09-研究讨论纪要.md      # 讨论过程纪要（决策 / 假设 / 已否掉三分类）
├── papers/
│   ├── 01-context-compression/          # 一、上下文压缩算法（5 篇）
│   ├── 02-active-context-management/    # 二、主动压缩与信息获取（2 篇）
│   ├── 03-agent-memory-state/           # 三、Agent 记忆与状态管理（3 篇）
│   ├── 04-runtime-state-migration/      # 四、底层运行时状态迁移（1 篇）
│   ├── 05-cross-model-handoff/          # 五、跨模型交接·首选（1 篇）
│   ├── 06-cross-model-migration/        # 六、跨模型迁移专题（3 篇）
│   ├── 07-multi-turn-continuity/        # 七、多轮连续性·延伸（2 篇）
│   ├── 08-belief-and-active-inference/  # 八、信念状态与主动推断·方法论核心（6 篇）
│   ├── 09-cross-model-kv-transfer/      # 九、跨模型状态直传·系统层最前沿（12 篇）
│   ├── 10-compression-foundations/      # 十、压缩算法顶会奠基（10 篇）
│   ├── 11-model-routing/                # 十一、模型路由与选型（5 篇）
│   ├── 12-agent-memory-frontier/        # 十二、Agent 记忆与主动上下文管理（9 篇）
│   ├── 13-active-inference-foundations/ # 十三、Active Inference 理论奠基（6 篇）
│   └── 14-graph-memory-theory/          # 十四、结构化长期记忆·图与认知地图（12 篇）
├── resources/
│   └── finops/                          # FinOps 一手资料（框架海报 / FOCUS 规范 / Komiser 文档，393 文件）
└── scripts/
    ├── download_papers.sh               # 一键重新下载全部 PDF（带重试与校验）
    ├── extract_abstract.py              # 快速导出每篇论文的标题区与摘要
    ├── fetch_openalex.py                # 抓取引用量与发表会议 → scripts/openalex.json
    ├── fetch_graph_memory.py            # 第 14 组：arXiv 核验 + 下载
    ├── fetch_graph_memory_theory.py     # 第 14 组：OpenAlex 核验期刊论文
    ├── fetch_graph_memory_pmc.py        # 第 14 组：PMC/EuropePMC 开放全文尝试
    ├── fetch_finops.py                  # resources/finops/：框架海报 + FOCUS 规范 + Komiser 文档
    ├── graph_memory_ledger.json         # 第 14 组抓取台账（含 DOI-only 条目）
    └── openalex.json                    # 已抓取的 59 条引用量快照
```

---

## 论文总览

| # | 简称 | 标题 | 发表 | 页数 | 本地文件 |
| - | --- | --- | --- | --- | --- |
| 1 | **ACON** | ACON: Optimizing Context Compression for Long-horizon LLM Agents | ICML 2026 (PMLR v306) | 55 | `01-context-compression/ACON_ICML2026.pdf` |
| 2 | **LLMLingua** | LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models | EMNLP 2023 | 19 | `01-context-compression/LLMLingua_EMNLP2023.pdf` |
| 3 | **LLMLingua-2** | LLMLingua-2: Data Distillation for Efficient and Faithful Task-Agnostic Prompt Compression | ACL 2024 Findings | 19 | `01-context-compression/LLMLingua-2_ACL2024-Findings.pdf` |
| 4 | **LongLLMLingua** | LongLLMLingua: Accelerating and Enhancing LLMs in Long Context Scenarios via Prompt Compression | ACL 2024 | 20 | `01-context-compression/LongLLMLingua_ACL2024.pdf` |
| 5 | **ICAE** | In-Context Autoencoder for Context Compression in a Large Language Model | ICLR 2024 | 17 | `01-context-compression/ICAE_2023.pdf` |
| 6 | **Focus** | Active Context Compression: Autonomous Memory Management in LLM Agents | arXiv 2601.07190 (2026) | 4 | `02-active-context-management/Focus_ActiveContextCompression_2026.pdf` |
| 7 | **AIF-CA** | Active Inference as Context Acquisition for AI Agents | arXiv 2608.19202 (2026) | 34 | `02-active-context-management/ActiveInferenceContextAcquisition_2026.pdf` |
| 8 | **MemGPT** | MemGPT: Towards LLMs as Operating Systems | arXiv 2310.08560 (2023) | 13 | `03-agent-memory-state/MemGPT_2023.pdf` |
| 9 | **MemOS** | MemOS: An Operating System for Memory-Augmented Generation (MAG) in Large Language Models (Short Version) | arXiv 2505.22101 (2025) | 10 | `03-agent-memory-state/MemOS_2025.pdf` |
| 10 | **Mem0** | Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory | arXiv 2504.19413 (2025) | 23 | `03-agent-memory-state/Mem0_2025.pdf` |
| 11 | **CacheGen** | CacheGen: KV Cache Compression and Streaming for Fast Large Language Model Serving | SIGCOMM 2024 | 19 | `04-runtime-state-migration/CacheGen_SIGCOMM2024.pdf` |
| 12 | **Handoff Tax** | The Handoff Tax: Continuing Non-Native Trajectories in LLM Agents | arXiv 2608.24358 (2026) | 20 | `05-cross-model-handoff/TheHandoffTax_2026.pdf` |
| 13 | **Performance Drift** | Evaluating Performance Drift from Model Switching in Multi-Turn LLM Systems | ICLR 2026 CAO Workshop | 7 | `06-cross-model-migration/PerformanceDriftModelSwitching_2026.pdf` |
| 14 | **PromptBridge** | PromptBridge: Cross-Model Prompt Transfer for Large Language Models | arXiv 2512.01420 (2025.12) | 54 | `06-cross-model-migration/PromptBridge_2025.pdf` |
| 15 | **Compression Survey** | Context Compression for LLM Agents: A Survey of Methods, Failure Modes, and Evaluation | EMNLP 2026 | 29 | `06-cross-model-migration/ContextCompressionSurvey_EMNLP2026.pdf` |
| 16 | **Lost in Conversation** | LLMs Get Lost in Multi-Turn Conversation | ICLR 2026（杰出论文） | 36 | `07-multi-turn-continuity/LostInConversation_ICLR2026.pdf` |
| 17 | **SEQUOR** | SEQUOR: A Multi-Turn Benchmark for Realistic Constraint Following | arXiv 2605.06353 (2026) | 33 | `07-multi-turn-continuity/SEQUOR_2026.pdf` |
| 18 | **Beyond Memory (PoS)** | Beyond Memory: Harnessing Long-Horizon Agents with Explicit Belief States | arXiv 2610.01415 (2026) | 27 | `08-belief-and-active-inference/BeyondMemory_ExplicitBeliefStates_2026.pdf` |
| 19 | **T3** | Reducing Belief Deviation in Reinforcement Learning for Active Reasoning of LLM Agents | ICLR 2026（Oral） | 35 | `08-belief-and-active-inference/T3_BeliefDeviation_ICLR2026.pdf` |
| 20 | **Information Self-Locking** | On Information Self-Locking in Reinforcement Learning for Active Reasoning of LLM Agents | ICML 2026 | 34 | `08-belief-and-active-inference/InformationSelfLocking_ICML2026.pdf` |
| 21 | **BB-WMs** | Towards a Belief-Based World Model for LLM Agents | arXiv 2609.00455 (2026) | 10 | `08-belief-and-active-inference/BeliefBasedWorldModel_2026.pdf` |
| 22 | **Align While Search** | Align While Search: Belief-Guided Exploratory Inference for World-Grounded Embodied Agents | CVPR 2026 | 10 | `08-belief-and-active-inference/AlignWhileSearch_CVPR2026.pdf` |
| 23 | **Context Training** | Context Training with Active Information Seeking | arXiv 2605.13050 (2026) | 29 | `08-belief-and-active-inference/ContextTrainingActiveInfoSeeking_2026.pdf` |

**优先级建议**：若时间有限，先读 **#12 Handoff Tax → #13 Performance Drift → #15 Compression Survey → #18 Beyond Memory → #19 T3**，这五篇直接定义问题、给出基线与分类框架，并回答「迁移的到底是什么」。

---

## 补强清单（24–77）：顶会 + 高引

> 下面五张表是本轮新增。`引用` 来自 OpenAlex（2026-12 快照），`页数` 与本地文件一一对应。
> 加粗的会议表示正式发表；`arXiv` 表示目前仅有预印本（部分尚未同行评审，结论需谨慎引用）。

### A. 跨模型状态直传（系统层，第 9 组）

这一组是**本轮最重要的发现**：学术界已经在解决「A 模型算完的中间状态能不能直接交给 B 模型」这个工程问题，只是用的是 latent（KV/注意力图）而非文本。它既是你的**最强对手**，也是**必须划清边界的对象**。

| # | 简称 | 标题 | 发表 | 引用 | 页数 | 本地文件 |
| - | --- | --- | --- | --: | --: | --- |
| 24 | **C2C** | Cache-to-Cache: Direct Semantic Communication Between Large Language Models | **ICLR 2026** | 122 | 29 | `09-cross-model-kv-transfer/CacheToCache_C2C_ICLR2026.pdf` |
| 25 | **KVComm** | KVComm: Enabling Efficient LLM Communication through Selective KV Sharing | **ICLR 2026** | 34 | 28 | `09-cross-model-kv-transfer/KVComm_SelectiveKVSharing_ICLR2026.pdf` |
| 26 | **MapFlow** | Accelerating Cross-Model LLM Inference via Attention Map Reuse | **SIGMOD 2027** | 1 | 27 | `09-cross-model-kv-transfer/MapFlow_AttentionMapReuse_SIGMOD2027.pdf` |
| 27 | **MoT** | KV Cache Translation across Heterogeneous Large Language Models | arXiv 2607.28979 | 7 | 44 | `09-cross-model-kv-transfer/MixtureOfTranslators_2026.pdf` |
| 28 | **UCRL** | A Universal Context-Reuse Layer for Cross-Model KV Sharing | arXiv 2608.30963 | 6 | 12 | `09-cross-model-kv-transfer/UniversalContextReuseLayer_2026.pdf` |
| 29 | **Closed-Form** | Cross-Model KV Cache Transfer in LLM Families: A Closed-Form Linear Mapping for Prefill Reuse（NVIDIA） | arXiv 2608.03893 | 29 | 21 | `09-cross-model-kv-transfer/CrossModelKV_ClosedFormLinearMapping_2026.pdf` |
| 30 | **SHADOWPREFILL** | SHADOWPREFILL: Keeping Your Next Model Warm for Per-Step Model Routing in Agentic LLM Serving（MSR） | arXiv 2611.13176 | 0 | 19 | `09-cross-model-kv-transfer/ShadowPrefill_MSR_2026.pdf` |
| 31 | **DroidSpeak** | DroidSpeak: KV Cache Sharing for Cross-LLM Communication and Multi-LLM Serving（MSR） | arXiv 2411.02820 | 63 | 18 | `09-cross-model-kv-transfer/DroidSpeak_MSR_2024.pdf` |
| 32 | **J-Comm** | J-Comm: Jacobian-Guided Latent Communication between LLM Agents | arXiv 2610.32871 | 1 | 17 | `09-cross-model-kv-transfer/J-Comm_JacobianLatentComm_2026.pdf` |
| 33 | **LatentPort** | LatentPort: Cross-Model Transfer of Recurrent Memory in Hybrid Language Models | arXiv 2609.25053 | 3 | 14 | `09-cross-model-kv-transfer/LatentPort_RecurrentMemoryHandoff_2026.pdf` |
| 34 | **RaReCache** | RaReCache: Bridging the Gap in Cross-Model KV Cache Reuse via Rank-disagreement Selective Recomputation | arXiv 2610.11358 | 4 | 17 | `09-cross-model-kv-transfer/RaReCache_2026.pdf` |
| 35 | **Crossflow** | Crossflow: Prefill–Decode Elasticity for Agentic LLM Serving | arXiv 2609.27085 | 2 | 14 | `09-cross-model-kv-transfer/Crossflow_AgenticServing_2026.pdf` |

### B. 压缩算法顶会奠基（第 10 组）

| # | 简称 | 标题 | 发表 | 引用 | 页数 | 本地文件 |
| - | --- | --- | --- | --: | --: | --- |
| 36 | **StreamingLLM** | Efficient Streaming Language Models with Attention Sinks | **ICLR 2024** | 3139 | 21 | `10-compression-foundations/StreamingLLM_ICLR2024.pdf` |
| 37 | **H2O** | H2O: Heavy-Hitter Oracle for Efficient Generative Inference of LLMs | **NeurIPS 2023** | 2128 | 49 | `10-compression-foundations/H2O_NeurIPS2023.pdf` |
| 38 | **SnapKV** | SnapKV: LLM Knows What You are Looking for Before Generation | **NeurIPS 2024** | 1422 | 17 | `10-compression-foundations/SnapKV_NeurIPS2024.pdf` |
| 39 | **Quest** | Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference | **ICML 2024** | 725 | 11 | `10-compression-foundations/Quest_ICML2024.pdf` |
| 40 | **PyramidKV** | PyramidKV: Dynamic KV Cache Compression based on Pyramidal Information Funneling | arXiv 2406.02069 | 679 | 37 | `10-compression-foundations/PyramidKV_2024.pdf` |
| 41 | **Gist** | Learning to Compress Prompts with Gist Tokens | **NeurIPS 2023** | 621 | 26 | `10-compression-foundations/GistTokens_NeurIPS2023.pdf` |
| 42 | **Selective Context** | Compressing Context to Enhance Inference Efficiency of LLMs | **EMNLP 2023** | 584 | 12 | `10-compression-foundations/SelectiveContext_EMNLP2023.pdf` |
| 43 | **AutoCompressor** | Adapting Language Models to Compress Contexts | **EMNLP 2023** | 551 | 18 | `10-compression-foundations/AutoCompressor_EMNLP2023.pdf` |
| 44 | **RECOMP** | RECOMP: Improving Retrieval-Augmented LMs with Compression and Selective Augmentation | **EMNLP 2023** | 441 | 23 | `10-compression-foundations/RECOMP_EMNLP2023.pdf` |
| 45 | **KVzip** | KVzip: Query-Agnostic KV Cache Compression with Context Reconstruction | **NeurIPS 2025（Oral）** | 72 | 22 | `10-compression-foundations/KVzip_NeurIPS2025-Oral.pdf` |

### C. 模型路由与选型（第 11 组）

| # | 简称 | 标题 | 发表 | 引用 | 页数 | 本地文件 |
| - | --- | --- | --- | --: | --: | --- |
| 46 | **FrugalGPT** | FrugalGPT: How to Use LLMs While Reducing Cost and Improving Performance | **TMLR** | 1680 | 13 | `11-model-routing/FrugalGPT_TMLR2024.pdf` |
| 47 | **RouteLLM** | RouteLLM: Learning to Route LLMs with Preference Data | **ICLR 2025** | 956 | 16 | `11-model-routing/RouteLLM_ICLR2025.pdf` |
| 48 | **MoA** | Mixture-of-Agents Enhances Large Language Model Capabilities | **ICLR 2025** | 755 | 15 | `11-model-routing/MixtureOfAgents_ICLR2025.pdf` |
| 49 | **HybridLLM** | Hybrid LLM: Cost-Efficient and Quality-Aware Query Routing | **ICLR 2024** | 719 | 23 | `11-model-routing/HybridLLM_ICLR2024.pdf` |
| 50 | **RouterBench** | RouterBench: A Benchmark for Multi-LLM Routing System | arXiv 2403.12031 | 448 | 16 | `11-model-routing/RouterBench_2024.pdf` |

### D. Agent 记忆与主动上下文管理（第 12 组）

| # | 简称 | 标题 | 发表 | 引用 | 页数 | 本地文件 |
| - | --- | --- | --- | --: | --: | --- |
| 51 | **Reflexion** | Reflexion: Language Agents with Verbal Reinforcement Learning | **NeurIPS 2023** | 10653 | 19 | `12-agent-memory-frontier/Reflexion_NeurIPS2023.pdf` |
| 52 | **Generative Agents** | Generative Agents: Interactive Simulacra of Human Behavior | **UIST 2023** | 8985 | 22 | `12-agent-memory-frontier/GenerativeAgents_UIST2023.pdf` |
| 53 | **Voyager** | Voyager: An Open-Ended Embodied Agent with Large Language Models | **TMLR** | 4536 | 42 | `12-agent-memory-frontier/Voyager_TMLR2024.pdf` |
| 54 | **ExpeL** | ExpeL: LLM Agents Are Experiential Learners | **AAAI 2024** | 1676 | 38 | `12-agent-memory-frontier/ExpeL_AAAI2024.pdf` |
| 55 | **HippoRAG** | HippoRAG: Neurobiologically Inspired Long-Term Memory for LLMs | **NeurIPS 2024** | 1280 | 31 | `12-agent-memory-frontier/HippoRAG_NeurIPS2024.pdf` |
| 56 | **LongMemEval** | LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory | **ICLR 2025** | 1145 | 28 | `12-agent-memory-frontier/LongMemEval_ICLR2025.pdf` |
| 57 | **ACE** | Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models | **ICLR 2026** | 737 | 32 | `12-agent-memory-frontier/ACE_AgenticContextEngineering_ICLR2026.pdf` |
| 58 | **Sculptor** | Sculptor: Empowering LLMs with Cognitive Agency via Active Context Management | **ICLR 2026** | 36 | 25 | `12-agent-memory-frontier/Sculptor_ActiveContextManagement_ICLR2026.pdf` |
| 59 | **Cognitive Workspace** | Cognitive Workspace: Active Memory Management for LLMs | arXiv 2508.13171 | 5 | 13 | `12-agent-memory-frontier/CognitiveWorkspace_2025.pdf` |

### E. Active Inference 理论奠基（第 13 组）

| # | 简称 | 标题 | 发表 | 引用 | 页数 | 本地文件 |
| - | --- | --- | --- | --: | --: | --- |
| 60 | **Da Costa 2020** | Active inference on discrete state-spaces: A synthesis | **J. Math. Psych. 2020** | 391 | 36 | `13-active-inference-foundations/DaCosta_DiscreteStateSpaces_JMP2020.pdf` |
| 61 | **Fountas 2020** | Deep active inference agents using Monte-Carlo methods | **NeurIPS 2020** | 151 | 20 | `13-active-inference-foundations/Fountas_DeepAIF_MonteCarlo_NeurIPS2020.pdf` |
| 62 | **Tschantz 2020** | Reinforcement Learning through Active Inference | **ICLR 2020 Workshop** | 147 | 16 | `13-active-inference-foundations/RLthroughActiveInference_ICLR2020.pdf` |
| 63 | **Millidge 2021** | Whence the Expected Free Energy? | **Neural Computation 2021** | 143 | 25 | `13-active-inference-foundations/Millidge_WhenceTheEFE_2021.pdf` |
| 64 | **pymdp** | pymdp: A Python library for active inference in discrete state spaces | **JOSS 2022** | 125 | 39 | `13-active-inference-foundations/pymdp_JOSS2022.pdf` |
| 65 | **Friston 2024** | From pixels to planning: scale-free active inference | **Frontiers in Network Physiology** | 53 | 64 | `13-active-inference-foundations/Friston_FromPixelsToPlanning_2024.pdf` |

### F. 结构化长期记忆与认知地图（第 14 组）

> 这一组回答 **「为什么长期记忆该是图，而不是向量库」**。
> 上面一半是**工程侧证据**（图记忆系统在 LLM 上真的赢了），下面一半是**神经科学原始证据**（大脑确实用图编码知识）。
> 两半合起来才能支撑「记忆 = 动态图」这个命题，**只用一半会被审稿人打成类比**。

**F1 · 图记忆的工程验证**

| # | 简称 | 标题 | 发表 | 引用 | 页数 | 本地文件 |
| - | --- | --- | --- | --: | --: | --- |
| 66 | **GraphRAG** | From Local to Global: A Graph RAG Approach to Query-Focused Summarization | arXiv 2024 | 3938 | 26 | `14-graph-memory-theory/GraphRAG_LocalToGlobal_2024.pdf` |
| 67 | **A-MEM** | A-Mem: Agentic Memory for LLM Agents | **NeurIPS 2025** | 1840 | 28 | `14-graph-memory-theory/AMEM_Zettelkasten_NeurIPS2025.pdf` |
| 68 | **LightRAG** | LightRAG: Simple and Fast Retrieval-Augmented Generation | **EMNLP 2025 Findings** | 1242 | 16 | `14-graph-memory-theory/LightRAG_DualLevelRetrieval_2024.pdf` |
| 69 | **RAPTOR** | RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval | **ICLR 2024** | 1045 | 23 | `14-graph-memory-theory/RAPTOR_TreeOrganized_ICLR2024.pdf` |
| 70 | **Zep** | Zep: A Temporal Knowledge Graph Architecture for Agent Memory | arXiv 2025 | 715 | 12 | `14-graph-memory-theory/Zep_TemporalKGMemory_2025.pdf` |
| 71 | **HippoRAG 2** | From RAG to Memory: Non-Parametric Continual Learning for Large Language Models | **ICML 2025** | 600 | 19 | `14-graph-memory-theory/HippoRAG2_ICML2025.pdf` |
| 72 | **GraphRAG Survey** | Retrieval-Augmented Generation with Graphs (GraphRAG) | arXiv 2025 | 552 | 88 | `14-graph-memory-theory/GraphRAG_Survey_2025.pdf` |
| 73 | **StructRAG** | StructRAG: Boosting Knowledge Intensive Reasoning of LLMs via Inference-time Hybrid Information Structurization | **ICLR 2025** | 129 | 18 | `14-graph-memory-theory/StructRAG_HybridStructure_ICLR2025.pdf` |

**F2 · 认知地图的神经科学原始证据**

| # | 论文 | 发表 | 引用 | 页数 | 本地文件 |
| - | --- | --- | --: | --: | --- |
| 74 | **Constantinescu 2016** · Organizing conceptual knowledge in humans with a gridlike code | **Science** 2016 | 1086 | 45 | `14-graph-memory-theory/Constantinescu_GridlikeCode_Science2016.pdf` |
| 75 | **Friston / Parr 2017** · The graphical brain: Belief propagation and active inference | **Network Neuroscience** 2017 | 493 | 34 | `14-graph-memory-theory/Friston_GraphicalBrain_NetNeuro2017.pdf` |
| 76 | **Garvert 2017** · A map of abstract relational knowledge in the human hippocampal–entorhinal cortex | **eLife** 2017 | 438 | 20 | `14-graph-memory-theory/Garvert_AbstractRelationalMap_eLife2017.pdf` |
| 77 | **George 2021** · Clone-structured graph representations enable flexible learning and vicarious evaluation of cognitive maps | **Nature Communications** 2021 | 270 | 17 | `14-graph-memory-theory/George_CloneStructuredGraph_NatCommun2021.pdf` |

**F3 · 奠基理论（付费墙内，仅记录 DOI，不计入 77 篇 PDF）**

| 论文 | 发表 | 引用 | DOI | 它证明了什么 |
| --- | --- | --: | --- | --- |
| **Whittington 2020** · The Tolman-Eichenbaum Machine | Cell 2020 | 851 | `10.1016/j.cell.2020.10.024` | 空间与关系记忆由**同一个图结构**生成，是「概念 = 图」最强的理论统一 |
| **Behrens 2018** · What Is a Cognitive Map? | Neuron 2018 | 1242 | `10.1016/j.neuron.2018.10.002` | 把 cognitive map 明确推广到**非空间知识**，并给出「用图做泛化」的框架 |
| **Kumaran 2016** · Complementary Learning Systems | Trends Cogn Sci 2016 | 1008 | `10.1016/j.tics.2016.05.004` | **海马快速记单例 + 皮层慢速抽结构**的双系统分工，是「记忆分层」的理论依据 |
| **Schapiro 2013** · Temporal community structure | Nature Neuroscience 2013 | 589 | `10.1038/nn.3331` | 事件记忆的组织方式由**转移概率的社区结构**决定——记忆的几何形状由转移矩阵决定 |

**读法建议**：66 + 71 先读（图记忆到底怎么降低检索成本），再读 72（看清整个领域的坐标系），然后 74 + 77（大脑确实用图，且有可计算模型），最后 75 + 76（图=贝叶斯网络的证据，直接接上第 13 组）。

---

## 一、上下文压缩算法

> 这一组最重要：它决定了「已有算法已经解决了什么」，也是本方向最直接的基线来源。
> 三条技术路线区别明显：**失败反馈驱动（ACON）** / **Token 级熵估计（LLMLingua 系列）** / **学习式表示压缩（ICAE）**。

### 1. ACON（ICML 2026）· 最直接的对比基线

- **机构**：KAIST / Microsoft / University of Cambridge
- **链接**：[PMLR 页面](https://proceedings.mlr.press/v306/kang26b.html) · [PDF](https://raw.githubusercontent.com/mlresearch/v306/main/assets/kang26b/kang26b.pdf) · [源码](https://github.com/microsoft/acon)
- **核心思想**：把压缩策略本身放到**自然语言空间**里做优化——用一个 LLM 作为压缩器 `f(·; φ, P)`，其中 `P` 是自然语言写的「压缩指南（compression guideline）」；通过**分析 Agent 的失败案例**迭代改写 `P`，从而保留关键状态信息，**不需要任何权重更新**，因此对闭源 API 模型同样适用。
- **方法要点**
  - 压缩对象有两个：**history compression**（历史）与 **observation compression**（单步观测）。
  - 两阶段优化：**UT**（Utility Maximization，先保任务成功率）→ **UTCO**（在 UT 之后再做 Compression Maximization，追求更短）。论文建议：观测冗余多时用 UTCO，需要精确事实保留时用 UT。
  - **压缩器蒸馏**：把优化后的 guideline 用 LoRA 蒸馏到 Qwen3-14B / Qwen3-8B / Phi-4，蒸馏后的压缩器保留教师模型 **95% 以上**性能；gpt-4.1-mini 不蒸馏也能当轻量压缩器。
- **实验设置**
  - 数据集：**AppWorld**、**OfficeBench**、**Multi-objective QA（8-objective QA）**。
  - 基线：No compression、FIFO、Retrieval、LLMLingua、Prompting（固定 prompt 摘要）。
- **关键数字**：峰值 token 降低 **26–54%** 且任务成功率优于现有压缩基线；gpt-4.1 上「-26% peak tokens / +30% 准确率」，蒸馏版 Qwen3-14B「-31% / +26%」；压缩后的轨迹还能让**小模型作为 Agent** 最多提升 **46%**（缓解 context distraction）。
- **阅读关注点**
  - 失败分析的具体流程：失败样本如何筛选、guideline 如何改写、迭代几轮、是否需要标注。
  - 压缩「状态信息」而非「对话连贯性」的表述——这是它区别于 MemGPT 类系统的关键。
  - 压缩触发阈值（history 2048/4096/8192、observation 512/1024/2048）对频率与性能的影响。
  - **局限**：guideline 是针对特定 Agent/任务/环境优化出来的，换一个模型是否还成立？这一点直接决定它能否作为跨模型迁移的基线。

### 2. LLMLingua（EMNLP 2023）· Token 级压缩的起点

- **机构**：Microsoft
- **链接**：[ACL Anthology](https://aclanthology.org/2023.emnlp-main.825/) · [源码](https://github.com/microsoft/LLMLingua)
- **核心思想**：用一个小因果 LM 的**信息熵 / 困惑度**衡量 token 重要性，由粗到细压缩 prompt。
- **方法要点（三个组件）**
  - **Budget controller**：粗粒度预算分配，高压缩比下维持语义完整。
  - **Iterative token-level prompt compression (ITPC)**：迭代删除，建模被压缩内容之间的相互依赖。
  - **Distribution alignment**：指令微调让小压缩模型与目标 LLM 的分布对齐。
- **实验**：GSM8K、BBH、ShareGPT、Arxiv-March23；最高 **20× 压缩**而性能几乎无损。
- **阅读关注点**：重要性度量的具体公式（条件概率、迭代如何更新上下文）；为什么「困惑度」与「任务价值」并不等价；预算如何在 instruction / demonstrations / question 之间分配。

### 3. LLMLingua-2（ACL 2024 Findings）· 把压缩变成分类问题

- **机构**：清华大学 / Microsoft
- **链接**：[ACL Anthology](https://aclanthology.org/2024.findings-acl.57/)
- **核心思想**：明确指出**信息熵不是好的压缩度量**：① 只利用单向上下文；② 与压缩目标本身不对齐。改为**数据蒸馏 + token 分类**：让 LLM 生成抽取式压缩数据，训练一个双向 Transformer encoder（XLM-RoBERTa-large / mBERT）判断每个 token 是否保留。
- **关键数字**：域内（MeetingBank）与域外（LongBench、ZeroSCROLLS、GSM8K、BBH）均优于强基线；比已有压缩方法快 **3–6×**，端到端延迟加速 **1.6–2.9×**（压缩比 2×–5×）。
- **阅读关注点**
  - 蒸馏数据的构造方式与「忠实性（faithfulness）」保证；
  - **低成本信息筛选**是否可复用：分类器是任务无关的，能否直接作为本方向的「信息价值打分器」；
  - 与 LLMLingua 的取舍：双向 vs 单向、训练成本 vs 免训练。

### 4. LongLLMLingua（ACL 2024）· 价值依赖当前任务

- **机构**：Microsoft
- **链接**：[ACL Anthology](https://aclanthology.org/2024.acl-long.91/)
- **核心思想**：长上下文场景的三个挑战是成本、性能下降与**位置偏置**；LLM 表现取决于关键信息的**密度与位置**。因此压缩必须是 **query-aware** 的。
- **方法要点（四个组件）**
  - **Question-aware coarse-to-fine compression**：先文档/段落级粗筛，再 token 级精压；
  - **Document reordering**：把关键信息前置，缓解「中间信息丢失」；
  - **Subsequence recovery**：恢复被误删的关键子序列，提升完整性；
  - **Adaptive compression ratio**：按各文档的信息密度分配不同压缩比。
- **关键数字**：NaturalQuestions 上用约 1/4 token 使 GPT-3.5-Turbo 性能最高提升 **21.4%**；LooGLE 上成本降低 **94.0%**；10k token 在 2×–6× 压缩下端到端延迟加速 **1.4×–2.6×**。
- **实验数据集**：NaturalQuestions、LongBench、ZeroSCROLLS、MuSiQue、LooGLE。
- **阅读关注点**：这是「**信息价值依赖当前任务**」最直接的证据——对跨模型迁移意味着压缩策略必须携带 query/任务状态；对比式困惑度（contrastive perplexity）如何定义；位置偏置在换模型后是否依然成立。

### 5. ICAE（ICLR 2024）· 学习式紧凑表示

- **机构**：Microsoft
- **链接**：[arXiv 2307.06945](https://arxiv.org/abs/2307.06945) · [源码](https://github.com/getao/icae)
- **核心思想**：用 LLM 自身做 **in-context autoencoder**，把长上下文编码成少量 **memory slots**，目标 LLM 直接以这些 slots 为条件回答各种 prompt。
- **方法要点**：先用 **autoencoding + language modeling** 目标在大规模文本上预训练，再用指令数据微调。
- **关键数字**：仅引入约 **1% 额外参数**，在 Llama 上实现 **4× 上下文压缩**，同时改善推理延迟与显存占用。
- **阅读关注点**
  - memory slots 是**模型特定**的隐表示，跨模型不可直接复用——这是与本方向最相关的约束；
  - 相比「删 token」，「学表示」在保留任务状态上的上限与代价；
  - 认知科学「工作记忆」与表示学习的类比，可作为论文动机的引用来源。

---

## 二、主动压缩与信息获取（最接近 Active Inference）

> 区别值得注意：
> - **Focus** 研究 Agent **何时主动整理和删除**上下文；
> - **AIF-CA** 研究 Agent **如何主动获取有价值的上下文**；
> - **本方向**研究 Agent **如何判断哪些信息值得保留，并迁移到另一个模型**。

### 6. Focus（arXiv 2601.07190, 2026）

- **作者**：Nikhil Verma（独立研究者）
- **链接**：[arXiv](https://arxiv.org/abs/2601.07190)
- **核心思想**：现有方案多为 Agent 无法控制的被动外部摘要；Focus 是 **agent-centric** 架构，灵感来自多头绒泡菌（*Physarum polycephalum*）的探索策略。Agent **自主决定**何时把关键经验固化进持久化的 `Knowledge` 块，并主动剪掉原始交互历史。
- **实验**：SWE-bench Lite 上 **N=5** 个上下文密集实例，Claude Haiku 4.5，scaffold 为 persistent bash + 字符串替换编辑器。
- **关键数字**：激进压缩提示下 token 减少 **22.7%**（14.9M → 11.5M），准确率不变（两者均为 3/5 = 60%）；平均每任务自主压缩 **6.0 次**，单实例最高节省 **57%**。
- **阅读关注点**：机制可参考（自主触发 + Knowledge 块 + 剪枝），但**实验规模太小（N=5、4 页），不宜作为强基线**；重点看「由模型自己判断何时压缩」的触发信号是怎么设计的。

### 7. Active Inference as Context Acquisition（arXiv 2608.19202, 2026）

- **机构**：UC Davis / TU Munich
- **链接**：[arXiv](https://arxiv.org/abs/2608.19202)
- **核心思想**：把「获取上下文的代价—收益权衡」形式化为 **active inference**。设隐任务状态 `x`（意图、目标、偏好、缺失约束、最优 prompt），动作 `a` 可以是**上下文动作**（澄清提问、检索调用、工具调用、prompt 试验、视觉检查）或**任务动作**或**停止**。
- **方法要点**
  - **内层推断**：在可能观测下更新对 `x` 的 belief；
  - **外层决策**：选择下一个动作以最小化**带成本的期望自由能（expected free energy under cost）**；
  - 在确定性设定下，epistemic 项退化为**期望信息增益**，并可按 token 成本归一化；
  - 实例化为 **Optimal Question Asking (OQA)**：精确后验 + 动态规划 oracle；在二元与多类分类任务上评测前沿 LLM，候选规模 **25–300**；
  - 另研究「生成前澄清」与「token 预算下的自动 prompt 优化」。
  - 该形式化是 **model-agnostic** 的，把主动推断定位为 Agent 的「上下文获取层」设计原则。
- **阅读关注点**：这是本方向的**理论骨架**——重点读 expected free energy 的分解（信息增益 vs 成本项）、OQA 的 DP oracle 如何实现、以及「信息增益 / token 成本」这个比值能否直接迁移到「信息保留 vs Token Budget」的选择问题上。

---

## 三、Agent 记忆与状态管理

> 这三篇**不要当上下文压缩算法来读**。重点是它们如何把原始对话转化为可管理、可检索的状态与记忆。

### 8. MemGPT（arXiv 2310.08560, 2023）

- **机构**：UC Berkeley
- **链接**：[arXiv](https://arxiv.org/abs/2310.08560) · [项目页](https://research.memgpt.ai)
- **核心思想**：借鉴操作系统的**分层内存与分页**，提出 **virtual context management**：在有限的物理上下文窗口内提供「无限」上下文的错觉，LLM 通过函数调用自主在主上下文与外部存储之间换入换出。
- **实验场景**：文档分析（远超上下文窗口的大文档）、多会话对话（能记忆、反思并随长期交互演化）。
- **阅读关注点**：主上下文 / recall storage / archival storage 的分层与调度策略；「由 LLM 自己发起内存操作」的接口设计；它关注的是**对话连贯性**而非**任务状态追踪**（ACON 明确指出了这一点）。

### 9. MemOS（arXiv 2505.22101, 2025）

- **机构**：MemTensor（上海）
- **链接**：[arXiv](https://arxiv.org/abs/2505.22101)
- **核心思想**：把**记忆提升为一等资源**，为 LLM 提供统一的记忆操作系统，覆盖三类记忆：
  - **parametric memory**（模型权重中的知识）；
  - **activation memory**（受上下文限制的运行时状态，如 KV cache）；
  - **plaintext memory**（RAG 引入的明文记忆）。
  - 核心抽象 **MemCube**：标准化记忆单元，支持异构记忆的**追踪、融合与迁移**，并提供跨任务、跨上下文的结构化可追溯访问。
- **阅读关注点**：这是本方向**「迁移」概念最直接的系统级参照**——重点读 MemCube 如何统一三类记忆、以及 activation memory（模型特定）与 plaintext memory（模型无关）在迁移时的差异；注意本文件为 10 页的 **short version**，正式发表信息请另行核对。

### 10. Mem0（arXiv 2504.19413, 2025）

- **机构**：Mem0.ai
- **链接**：[arXiv](https://arxiv.org/abs/2504.19413) · [代码](https://mem0.ai/research)
- **核心思想**：从进行中的对话里**动态提取、合并、检索**显著信息（salient information），构建可扩展的长期记忆架构；并提出基于**图**的记忆变体以捕捉对话元素间的复杂关系结构。
- **实验**：**LOCOMO** benchmark，对比六类基线（成熟记忆增强系统、不同 chunk/k 的 RAG、full-context、开源记忆方案、闭源模型系统、专用记忆管理平台），覆盖 single-hop / temporal / multi-hop / open-domain 四类问题。
- **关键数字**：LLM-as-a-Judge 指标相对 OpenAI **提升 26%**；图记忆版比基础版整体高约 **2%**；相比 full-context，p95 延迟降低 **91%**，token 成本节省 **90% 以上**。
- **阅读关注点**：**记忆更新（新增/合并/冲突消解）**的具体规则——这正是「哪些信息值得保留」的可操作版本；提取阶段用的 prompt 与判定标准；图结构带来的收益与成本。

---

## 四、底层运行时状态迁移（系统与网络视角）

### 11. CacheGen（SIGCOMM 2024）

- **机构**：University of Chicago / Microsoft / Stanford
- **链接**：[DOI](https://doi.org/10.1145/3651890.3672274) · [arXiv 2310.07240](https://arxiv.org/abs/2310.07240) · [源码](https://github.com/UChi-JCL/CacheGen)
- **核心思想**：长上下文的瓶颈在于「必须处理完整个上下文才能开始生成」；复用 KV cache 可以省掉重算，但通过网络拉取大张量又带来额外延迟。CacheGen 是一个**快速上下文加载模块**：
  - **自定义张量编码器**：利用 KV cache 的分布特性，编码成更紧凑的比特流，解码开销可忽略；
  - **按带宽自适应压缩级别**：逐块流式传输，每个块可选择不同编码级别，或直接以**文本形式**发送让 LLM 重新计算 K/V。
- **关键数字**：KV cache 体积压缩 **3.5–4.3×**；获取+处理上下文的总延迟降低 **3.2–3.7×**，生成质量影响可忽略。实验覆盖 7B–70B 三种规模模型、4 个长上下文数据集（共 662 个上下文，1.4K–16K tokens）。
- **定位提醒**：它压缩的是 **KV Cache，不是模型无关的语义上下文**。不同模型的 KV Cache 通常不能直接互换，因此它适合作为**系统层参考**（编码/传输/自适应预算的工程范式），**不适合作为本方向的跨模型迁移算法基线**。

---

## 五、跨模型交接（本方向最接近的工作，优先阅读）

### 12. The Handoff Tax（arXiv 2608.24358, 2026）· 必看

- **机构**：AWS Agentic AI
- **链接**：[arXiv](https://arxiv.org/abs/2608.24358) · [HF 论文页](https://huggingface.co/papers/2608.24358)
- **核心问题**：编码 Agent 的一次运行包含数十次模型调用、工具使用与代码修改。用户面临成本—质量权衡：便宜模型卡住时**升级（escalation）**到强模型，或难题解决后**降级（downshift）**到便宜模型。每次切换都要求接收方**续跑一段非原生（non-native）轨迹**。
- **实验设计**：**SWE-bench Verified**；Claude 与 GPT 两个家族的 LC（低成本低能力）/ HC（高成本高能力）配对；沿三个轴系统扫描：
  - **方向**：LC → HC（升级）、HC → LC（降级）；
  - **时机**：按难度校准的百分位扫描，共 **7 个切换点**；
  - **接口**：**Raw**（逐字传完整轨迹）、**Compact_pre**（由出方模型写摘要）、**Compact_suf**（由接收方模型写摘要）、**Traj-drop**（丢弃轨迹但保留已写入磁盘的代码改动）。
- **关键发现**
  1. **Raw 升级是一笔糟糕的交易**：恢复的 LC→HC 质量差距**不到一半**，却付出显著成本溢价；对 Claude 而言，甚至比「LC 跑完再让 HC 从零开始」更贵。
  2. **降级则是有利的成本—质量点**：Claude Raw HC→LC 把通过率从 **54.6% 提升到 65.6%**，成本仅从 **$0.41 升到 $0.51**，保留了 LC **80%** 的成本优势；GPT 则是保留 HC **79%** 的质量优势但只保留 LC **14%** 的成本优势。
  3. **最优接口随方向反转**：减少 LC 的轨迹信息能**改善升级**质量；而移除 HC 的轨迹会**损害降级**质量（Traj-drop 在降级中变成质量最低、最贵的策略，仅恢复 LC–HC 差距的 **28%**）。
  4. **成本机制不同**：Raw 升级让每个 HC 步骤贵 **2.2×**（Claude）/ **1.6×**（GPT），因为完整的 LC 上下文抬高了每次调用成本；Traj-drop 降级则让 LC 多走 **1.6×**（Claude）/ **2.0×**（GPT）的步骤，因为要重建缺失的 HC 上下文。
  5. **难度依赖**：Claude 在 easy/medium 任务上所有升级接口都不划算；但在 hard 任务上，减少上下文的接口比 HC-only 更便宜，同时恢复 **65–74%** 的 HC 质量优势——Raw 从未实现这种转变。
- **对本方向的意义**：**迁移方向会影响最优交接策略**——Claude → DeepSeek 与 DeepSeek → Claude **不应使用相同的压缩策略**。这是设计跨模型迁移算法时必须显式建模的变量。

---

## 六、跨模型迁移专题

> 这一组直接回答「**切换**」与「**压缩**」的关系：切换会损失什么、方向性从何而来、压缩策略该怎么分类。

### 13. Evaluating Performance Drift from Model Switching（ICLR 2026 CAO Workshop）

- **机构**：NatWest AI Research / University College London（Raad Khraishi, Iman Zafar, Katie Myles, Greig A. Cowan）
- **链接**：[arXiv 2603.03111](https://arxiv.org/abs/2603.03111) · [OpenReview PDF](https://openreview.net/pdf/a415a67abf4d35d5adcb3698b202461e60d019f7.pdf)
- **核心问题**：生产环境的多轮系统会因升级、跨供应商路由、故障回退而**中途切换模型**。此时后几轮的模型必须 condition 在**另一个模型写成的对话前缀**上，形成一种「结构化分布偏移」，可能造成**静默的性能漂移**。
- **方法**：**Switch Matrix** benchmark——前几轮用 prefix 模型、最后一轮用 suffix 模型，与 no-switch 基线做**配对的 episode 级 bootstrap 置信区间**对比，使效应可归因于切换本身而非 episode 方差。
- **实验**：**CoQA**（对话式 QA）与 **Multi-IF**（累积约束遵循）；模型来自 Anthropic、OpenAI、Google。
- **关键数字**
  - 即使只切换**一次**：Multi-IF 严格成功率波动 **-8 到 +13 个百分点**；CoQA 的 F1 波动 **±4 个绝对点**；
  - 量级相当于常见模型档位之间的 no-switch 差距（如 GPT-5-nano vs GPT-5-mini）；
  - 存在**系统性兼容模式**：某些 suffix 模型在几乎任何非自身历史上都会退化，而另一些则在几乎任何外部前缀下反而提升。
  - 把漂移分解为 **per-model prefix influence × suffix susceptibility** 两项，可解释约 **70%** 的跨 benchmark 方差，用于低成本监控交接风险。
- **对本方向的意义**
  - 它把问题形式化为**跨模型的状态迁移**，而不是「上下文传递」；
  - **方向性**（A→B ≠ B→A）在这里首次被量化；
  - 「prefix influence × suffix susceptibility」这个分解可以启发**迁移引擎的建模方式**：迁移时需要估计「源模型写入风格的影响」与「目标模型对异源历史的敏感度」。

### 14. PromptBridge: Cross-Model Prompt Transfer（arXiv 2512.01420, 2025.12）

- **机构**：UC Santa Cruz / Accenture Center for Advanced AI
- **链接**：[arXiv](https://arxiv.org/abs/2512.01420)
- **核心问题**：prompt 是**高度模型敏感**的——把为模型 A 调优的 prompt 直接用到模型 B 上，通常明显差于为 B 重新优化。论文把这种现象命名为 **Model Drifting**，并通过大量实证说明它**普遍且严重**。
- **方法**：**免训练**框架，只需少量**校准任务**：
  1. 用 **MAP-RPE**（Model-Adaptive Reflective Prompt Evolution）通过迭代反思式精化 + 定量评估，得到源模型与目标模型各自的最优 prompt，形成**校准 prompt 对**；
  2. 在这些 prompt 对上学习一个**跨模型 prompt 映射**；
  3. 测试时遇到未见任务，直接把源模型 prompt 映射成目标模型 prompt，无需逐任务/逐模型重新优化。
- **关键数字**：单 Agent 与多 Agent 设定下均稳定提升下游准确率；例如迁移到 o3 时，相比直接迁移在 **SWE-Bench 上提升 27.39%**、在 **Terminal-Bench 上提升 39.44%**。
- **定位提醒（重要）**：它迁移的是**静态 prompt**（一次性任务指令），**不是正在执行的长期对话/轨迹**；它也不处理 Token Budget 下的信息选择。
- **对本方向的意义**：提供「**目标模型适配**」这一层的思路——迁移时是否应根据目标模型特性调整压缩后的**表达方式**（而不仅是内容）？其「少量校准任务学习映射」的思路可迁移为「少量交接样本学习压缩策略映射」。

### 15. Context Compression for LLM Agents: A Survey（EMNLP 2026）

- **机构**：中科院自动化所多模态人工智能系统全国重点实验室 / 上海交大 / UC San Diego 等（Yifei Wang, Ziteng Wang 等）
- **链接**：[ACL Anthology](https://aclanthology.org/2026.emnlp-main.2396/) · [PDF](https://aclanthology.org/2026.emnlp-main.2396.pdf)
- **核心定位**：Agent 轨迹与普通长文档不同——它**异质且交错**（观测、推理痕迹、工具执行），因此压缩必须保留**时序依赖、可执行状态与结构保真度**。现有的 prompt compression 综述只关注单轮静态输入的缩减，本综述针对**多轮轨迹**（相关性结构随时间演化）。
- **统一分类法（三个维度）**
  - **Compression Target（压缩什么）**：五类目标，各有不同的粒度 / 信息密度 / 因果耦合度 / 可恢复性与典型失败症状——
    | 目标 | 粒度 | 典型失败症状 |
    | --- | --- | --- |
    | Observation（工具输出、HTML DOM、日志、截图） | Token / Segment | Structural Distortion |
    | Trajectory（多步历史、失败尝试、重复工具调用） | Episode | Planning Drift |
    | Plan & Reasoning（子目标、反思、任务分解） | State | Metacognitive Error |
    | Memory State | State | Retrieval Blindness |
    | Representation（token / latent） | Token / Latent | Semantic Collapse |
  - **Compression Mechanism（如何压缩）**：按压缩结果与原上下文的关系区分——删除、改写、保留精确子集、**存储以供后续恢复**；统一为 **Select / Compress / Recover** 三个算子。
  - **Control Policy（谁决定何时压缩）**：**reactive**（预算阈值触发）、**periodic**（外部控制器周期触发）、**proactive**（Agent 自身主动触发）。论文强调：**控制策略而非压缩机制**决定了干预何时发生。
- **三类失败模式**
  - **F1: Pre-compression Decision Error**：压缩前就判断错了（该留的没留）；
  - **F2: In-compression Information Loss**：压缩过程中信息丢失；
  - **F3: Post-compression Access Failure**：压缩后无法正确访问已保留的信息。
  - 尤其值得注意：**Trajectory 压缩的主要难点是「延迟效用」**——在第 t 步看似无关的信息，后面可能变得不可或缺，因此特别容易触发 F2 与下游不一致。
- **领域差异**：考察了软件工程、Web 导航、深度研究三个领域的不同权衡。
- **对本方向的意义**：这是**基线与评估的直接依据**——任何新方法都应声明自己的 target / mechanism / control policy 组合，并对照 F1/F2/F3 报告失败类型；「可恢复性（recoverability）」应作为压缩策略的一等指标。

---

## 七、多轮连续性（延伸阅读，非模型切换）

> 这两篇**不研究模型切换**，但它们量化了「多轮状态本身就很难维持」，是评估**任务连续性 / 约束保留**时绕不开的参照。

### 16. LLMs Get Lost in Multi-Turn Conversation（ICLR 2026 · 杰出论文）

- **机构**：Microsoft Research / Salesforce Research（Philippe Laban, Hiroaki Hayashi, Yingbo Zhou, Jennifer Neville）
- **链接**：[arXiv 2505.06120](https://arxiv.org/abs/2505.06120) · [数据集](https://huggingface.co/datasets/Microsoft/lost_in_conversation)
- **核心发现**：在 **单轮（信息一次说全）vs 多轮（分轮说、信息不全）** 的大规模模拟对比中，所有主流开闭源模型在多轮下性能都显著更低，六个生成任务**平均下降 39%**。
- **实验设置**：**15 个模型**（8 个家族，含 GPT-4.1 / o3 / Claude 3.7 Sonnet / Gemini 2.5 / DeepSeek-R1 等）；6 类生成任务（代码、数据库、操作、数学、data-to-text、摘要）；三种模拟设定 **FULL / CONCAT / SHARDED**；共 **200,000+** 次模拟对话。
- **机制分解**：把退化拆为两部分——**aptitude 小幅下降（约 -15%）**与 **unreliability 显著上升（约 +112%）**（能力用 90 分位、不可靠性用 90–10 分位差）。
- **关键机制**：模型常在早期轮次**做出假设并过早给出最终方案**，并过度依赖这些假设；**一旦在对话中走错方向，就再也回不来**。CONCAT ≈ FULL 的 95.1% 证明退化不是来自改写造成的信息丢失，而是来自**多轮欠指定**本身。
- **对本方向的意义**：「上下文迁移」要传递的正是那个**已经形成的假设与方向**；迁移时若把「走错的弯」一起传过去，接手的模型很可能延续错误——这与 Handoff Tax 的「减少 LC 轨迹反而改善升级质量」互相印证。

### 17. SEQUOR: A Multi-Turn Benchmark for Realistic Constraint Following（arXiv 2605.06353, 2026）

- **机构**：Instituto de Telecomunicações / IST Lisbon / ELLIS Unit Lisbon 等
- **链接**：[arXiv](https://arxiv.org/abs/2605.06353)
- **核心内容**：面向长多轮对话**约束遵循**的自动 benchmark；由 persona 驱动的模拟交互，约束取自真实对话。
- **关键数字**
  - 即使只遵循**单个约束**，准确率也随对话变长**持续下降超过 11%**；
  - 需同时满足**多个约束**时，下降**超过 40%**；
  - 约束在对话任意位置**新增或替换**时，下降**超过 9%**。
- **对本方向的意义**：直接对应评估指标中的「**约束保留**」——迁移后的上下文是否让目标模型仍然满足那些在中途被修改/替换过的约束；它也提示评估必须区分「单约束 vs 多约束」「约束是否被中途修改」。

---

## 重点：切换 × 压缩，现有证据链

把第 5、6、9 组的工作放在一起，可以得到目前已知的事实边界：

| 证据 | 来源 | 对设计的约束 |
| --- | --- | --- |
| 上下文**越完整不一定越好**：升级时减少源（弱）模型轨迹反而改善接管质量 | Handoff Tax | 压缩策略不能只按「重要性」统一排序 |
| **方向不对称**：删除 HC 轨迹会损害降级质量，而删除 LC 轨迹能改善升级质量 | Handoff Tax | 迁移引擎必须把**切换方向**作为输入变量 |
| **只切换一次**就能造成 -8 ~ +13 pp 的成功率摆动，且存在系统性兼容模式 | Performance Drift | 需要按「源模型影响 × 目标模型敏感度」建模，而非平均化处理 |
| 失败可能发生在**压缩前 / 压缩中 / 压缩后**三个不同环节 | Compression Survey | 评估必须分别报告 F1 / F2 / F3，不能只看最终成功率 |
| Trajectory 压缩的难点是**延迟效用**（现在无用、后面关键） | Compression Survey | 保留策略必须能处理「暂未显现价值」的信息——正是信念/不确定性可以发挥作用的地方 |
| prompt 本身是**模型敏感**的，直接搬运会显著掉点 | PromptBridge | 迁移不应只迁移内容，还应适配**表达方式** |
| 多轮对话本身就会退化，且模型**走错方向后无法自我恢复** | Lost in Conversation | 迁移时需要显式标注「哪些结论是未验证假设」，而非一律当作事实 |
| 长对话中**约束遵循**会持续衰减，约束被修改时尤其严重 | SEQUOR | 「约束保留」必须作为独立评估维度 |
| **KV 缓存是按模型存的**：切换后前缀缓存命中率从 80–89% 掉到 44–65%，单次调用慢 1.5–3.2× | SHADOWPREFILL | 切换成本不只是「质量」，还有**系统延迟**；与 Handoff Tax 构成两条独立证据链 |
| 跨模型 KV 存在**强线性关系**（单层即解释 Key 方差 56%），但仍有 **21%~35% 无法被线性映射捕获** | NVIDIA Closed-Form | 「模型特有的理解差异」有量化上界，这正是语义层迁移要补的部分 |
| 跨家族 latent 迁移**会掉点、需逐对校准**；翻译表示不必精确复现原生 KV | UCRL | latent 直传不是免费午餐 → 语义层迁移有独立存在价值 |

**由此得到的核心设计命题**：

> 压缩不应只是按信息重要性统一排序；还需要考虑**目标模型如何理解这些信息**，以及**切换方向**。

> 更进一步：latent 直传受「白盒 + 同 tokenizer + 逐对校准」三重约束，**在 API-only 场景下语义层迁移是唯一可行路线**；而语义层此刻缺的恰是「用什么信号决定保留什么」。

---

## 八、信念状态与主动推断（方法论核心）

> 这一组回答一个关键问题：**迁移的到底是什么？** 答案不是「压缩后的历史」，而是**显式的信念状态**——世界状态估计 + 未解决的任务需求 + 不确定性。
> 同时它提供了 AIF 的**形式化基础**（POMDP、belief deviation、信息增益）与**工程样板**（冻结 LLM 实现摊销信念更新）。

### 18. Beyond Memory: Explicit Belief States（arXiv 2610.01415, 2026）· 最贴近你的想法

- **机构**：南开大学 / 阿里巴巴 / 清华大学（Yu Luo, Jiamin Jiang 等）
- **链接**：[arXiv](https://arxiv.org/abs/2610.01415)
- **核心问题**：LLM agent 把交互历史组织成「记忆」的方式，**并不能保证对当前世界形成连贯的理解**。
- **方法**：**PoS** —— 推理时框架，构建并**持续维护显式信念状态**作为 agent 的决策上下文。
  - 每个 belief = **当前世界状态估计** + **未解决的任务需求**，即明确「agent 还需要学什么、还需要完成什么」；
  - 为保证 belief 可靠且可执行：做**一致性验证** + **任务进展监控**，以检测 **Belief Trapping**（agent 仍在行动但对目标已无实质进展）；
  - **恢复策略**同时针对 trapping 模式与未解决需求的类型做定制。
- **实验**：四个 benchmark（涵盖执行与诊断两类），三个 LLM backbone，**每个 benchmark 均取得最高整体性能**；消融证明一致性验证与恢复的必要性；**context-scaling 实验显示对上下文增长具备韧性**。
- **论文结论原文要点**：belief 的构建与持续维护，是长程上下文管理的基础，**超越了历史保留与压缩（beyond history retention and compression）**。
- **对本方向的意义**
  - **直接回答「迁移什么」**：迁移的对象应是**显式信念状态**，而不是压缩后的对话历史；
  - 「未解决的任务需求」这一项，正好对应你在评估指标里关心的「未解决问题 / 约束保留」；
  - Belief Trapping 检测可直接复用为**迁移前的质量门**：若源模型已在 trapping 状态，迁移时应优先传「需要重新探索」而非「已完成结论」。

### 19. T3: Reducing Belief Deviation（ICLR 2026 · Oral）

- **机构**：香港中文大学 / 字节跳动 / 佐治亚理工（Deyu Zou, Yongqiang Chen 等）
- **链接**：[arXiv 2510.12264](https://arxiv.org/abs/2510.12264) · [OpenReview](https://openreview.net/forum?id=r8hzDA3pUY) · [源码](https://github.com/unimpor/T3)
- **核心问题**：active reasoning 的核心是 **belief tracking**——维护对潜在状态与不确定性的准确表示。但受推理能力限制，LLM agent 常发生 **belief deviation**（内部信念偏离真实问题状态），导致状态意识丧失、动作无信息量或重复。
- **关键机制**：一旦偏离发生，**误差会在用于 RL 的轨迹中不断累积**，造成 credit 错配与探索受限。
- **方法**：跟踪 belief deviation，当偏离过大时**截断训练轨迹**，抑制无信息尾部的影响，从而**保留信息性前缀的 credit**。
- **关键数字**：5 个挑战性任务上训练稳定性提升，性能提升**最多 30 点**，同时**token 成本降低最多 34%**。论文把 **belief control** 提到「构建鲁棒 active reasoning agent 的关键原则」的高度。
- **对本方向的意义**
  - **解决了你纠结的「POMDP 层数」问题**：这篇已经把 active reasoning 形式化为 POMDP + 潜在状态 belief，并给出可操作量（deviation、truth-anchored potential、Belief Trap Region）；
  - **「截断无信息尾部」与「迁移时丢弃哪些」高度同构**——T3 的截断信号可以作为压缩保留策略的现成打分器；
  - **token 成本 -34%** 说明 belief 控制本身就能带来预算收益，这为「同 Token Budget 下的对比」提供了天然接口。

### 20. On Information Self-Locking（ICML 2026）

- **机构**：香港中文大学 / UC San Diego 等（Deyu Zou, Yongqiang Chen 等，与 T3 同团队）
- **链接**：[arXiv 2603.12109](https://arxiv.org/abs/2603.12109) · [源码](https://github.com/unimpor/T3)
- **核心发现**：在必须通过交互引出新观测的 **inactive reasoning** 场景下，outcome-based RL 会诱发一种系统性失效——**information self-locking (SeL)**：agent 既**引不出有信息量的反馈**，也**内化不了已获得的证据**。
- **关键分解**：把 agent 行为拆成两个**强耦合**能力——
  - **Action Selection (AS)**：决定观测流（该问什么、查什么、调什么工具）；
  - **Belief Tracking (BT)**：更新内部任务理解。
  - **双向瓶颈**：弱 BT 会掩盖信息性动作的 credit；弱 AS 会使 BT 缺乏有用证据。两者相互拖累。
- **方法**：**AREW**——用容易获得的方向性 critique 在轨迹内重分配 credit 的优势重加权方法。
- **关键数字**：9 个不同复杂度的 agentic 任务，最终性能**最多提升 60 点**。
- **对本方向的意义**：AS + BT 这个二分可直接用于**迁移引擎的设计**——迁移时既要传「当前理解」（BT），也要传「下一步该去获取什么」（AS）；只压 BT 而丢掉 AS 线索会正好踩中这个双向瓶颈。

### 21. Towards a Belief-Based World Model（arXiv 2609.00455, 2026）

- **链接**：[arXiv](https://arxiv.org/abs/2609.00455) · [源码](https://github.com/skumar-ml/belief-world-models)
- **核心论点**：现有 world model 在推理时只做 **simulation**（模拟候选动作后果），但这在部分可观测环境下是**不完整的接口**——simulation 无法充分刻画**当前状态的不确定性**。
- **方法**：**Belief-Based World Models (BB-WMs)** —— 维护一个 **LLM 可以查询的 belief**，用以获取「关于当前状态**已知什么、不确定什么**」。
- **核心问题**：把 world model 的 belief **直接暴露给 LLM policy** 是否改善决策？结论：**是**，且与现有 simulation 型 world model **互补**。
- **对本方向的意义**：直接支撑「把不确定性**显式写进**迁移上下文」的做法——目标模型可以据此区分「已确认事实」与「仍是假设」，避免把源模型的未验证假设当作事实继承。

### 22. Align While Search（CVPR 2026）· AIF 的工程实现样板

- **机构**：LG AI Research / KAIST（Seohui Bae, Jeonghye Kim, Youngchul Sung, Woohyung Lim）
- **链接**：[arXiv 2512.24461](https://arxiv.org/abs/2512.24461)
- **核心方法**：测试时自适应 agent，**无需梯度更新或额外训练**：
  - 维护**外部结构化信念**（对象中心假设上的后验），通过**动作条件观测**迭代更新；
  - 动作选择 = **最大化 belief 空间上的预测信息增益**（IG 即信念熵的减少），用**轻量 LLM surrogate** 估计；
  - 提出衡量 posterior belief 与真实环境配置一致性的新 reward（**世界对齐度**）。
- **实验**：优于 prompt-augmented / retrieval-enhanced 的推理时扩展基线，且**集成开销显著更低**；消融显示信念更新、IG 估计与结构化探索**必须协同**才能生效。
- **对本方向的意义**：这是目前最接近「**AIF 怎么落地**」的样板——**信息增益驱动 + 摊销信念更新（冻结 LLM 提示实现）**可以直接搬到「哪些信息值得保留」的打分上，而不需要训练任何模型。

### 23. Context Training with Active Information Seeking（arXiv 2605.13050, 2026）

- **机构**：University of Edinburgh / Google DeepMind（Zeyu Huang, Adhiguna Kuncoro 等）
- **链接**：[arXiv](https://arxiv.org/abs/2605.13050)
- **核心问题**：现有 context optimizer（如 ProTeGi / TextGrad / DSPy）是**闭环**的——只能重排、精炼模型内部已有知识，**无法引入参数记忆之外的信息**；当反馈指出执行器错了、但反馈本身不包含缺失知识时，闭环优化器只能外推，甚至**放大幻觉**。
- **方法**：给 context optimizer 装上 **Wikipedia 搜索 + 浏览器工具**做主动信息获取。
- **关键警示**：**天真地把工具接进标准序列式 context 优化流程，反而会降低性能**；只有配合**维护并剪枝多个候选上下文**的搜索式训练流程，主动信息获取才带来稳定且显著的收益。
- **对本方向的意义**：直接提醒——「主动压缩 / 主动获取」不是简单加工具；需要**候选上下文的维护与剪枝**机制，这与你在 Token Budget 下做信息选择的需求一致。

---

## 九、跨模型状态直传（系统层最前沿，必读）

> 这一组是本次补强最重要的发现。它回答一个你可能没意识到已经有人在做的事：
> **「A 模型算完的中间状态，能不能直接交给 B 模型继续算？」**
>
> 答案正在从「不能」变成「部分能」。但这个「能」有严格前提：你需要**两个模型的权重和白盒访问权**。
> 这正是你研究工作定位的关键分水岭——它决定了你的切入点在哪里。

### 24. Cache-to-Cache（C2C）· ICLR 2026 · 引用 122

- **机构**：清华大学 NICS-EFC 实验室 / 上海 AI Lab / 无问芯穹（Tianyu Fu, Hanling Zhang 等，通讯作者 汪玉）
- **链接**：[arXiv 2510.03215](https://arxiv.org/abs/2510.03215) · [代码](https://github.com/thu-nics/C2C)
- **核心问题**：多 LLM 系统现在只能**通过文本通信**，逼着内部表示退化成输出 token 序列，既损失语义又引入逐 token 延迟。
- **Oracle 实验（关键证据）**：在**不增加 cache 大小**的前提下**增强 KV-Cache 的语义**，响应质量就能提升。这一步直接证明了「KV-Cache 是可行的模型间通信介质」。
- **方法**：用神经网络把源模型的 KV 投影并**融合**进目标模型的 KV；用**可学习门控**选择哪些目标层受益于缓存通信。冻结两个基座模型，只训融合模块。
- **关键数字**：平均准确率比单模型高 **6.4–14.2%**；比文本通信范式高 **3.1–5.4%**；延迟平均 **2.5×** 加速。
- **为什么对你极其重要**：它是**「跨模型迁移」在 latent 层的直接证据**。你的论文必须在 Related Work 里正面处理它，并明确回答一个问题：**当两个模型只能通过 API 访问（拿不到 KV）时，latent 直传路线失效，语义层迁移是否仍然必要且可行？** 这就是你论文的存在理由。
- **它的软肋**：需要白盒、需要同 tokenizer（MapFlow 明确要求）、需要为**每个模型对**单独训练融合器——上线一个新模型就要重训。这是你可以在 Intro 里直接攻击的点。

### 25. KVComm: Selective KV Sharing · ICLR 2026 · 引用 34

- **机构**：KTH Royal Institute of Technology（Xiangyu Shi, Marco Chiesa, Gerald Q. Maguire Jr., Dejan Kostić）
- **链接**：[arXiv 2510.03346](https://arxiv.org/abs/2510.03346) · [代码](https://github.com/Zephyroam/KVComm)
- **核心结论**：**不需要全传**。只共享约 **30% 的注意力层**，就能在效果上超过文本通信。
- **为什么重要**：它给出了一个「最小充分状态」的经验上界——**迁移的瓶颈不是带宽，而是「选哪些层」**。这与你的「哪些信息值得保留」是同一个问题的不同层级表述（层 vs token）。这个类比可以直接写进你的 motivation：层选错了会掉点，token 选错了同样会。
- **对照价值**：它是 group 8（belief/uncertainty 选信息）在 latent 层的镜像。两边都在回答「保留什么」，但都**没有用不确定性作为选择信号**。

### 26. MapFlow: Attention Map Reuse · SIGMOD 2027 · 引用 1

- **机构**：北京大学 PKU-DAIR（苗旭鹏助理教授团队）
- **链接**：[arXiv 2610.14688](https://arxiv.org/abs/2610.14688) · [代码](https://github.com/PKU-DAIR/MapFlow)
- **核心洞察**：不复用 KV（与 hidden dim / 层数 / 参数强耦合），而是复用**注意力图**——它刻画的是 **token 之间的依赖结构**，在共享 tokenizer 时跨模型相似性更强。
- **三层机制**：
  1. 接收模型先**完整重算前 r 层**（建立自身隐藏状态）；
  2. **层映射** `m(j) = j + L_S − L_R`（后缀对齐，因为接收模型的浅层拟合误差高）；
  3. **头映射**用单纯形约束的线性组合，把发送端多个头加权混合成接收端每个头。
- **压缩**：注意力矩阵按 **64×64 块** 做 top-p 筛选，用 LogSumExp 算块级重要性，存 BSR 稀疏格式，**不物化稠密矩阵**。
- **关键数字**：prefill 延迟 **−15%~20%**；同 P90 TTFT 约束下吞吐 **+25%**；三模型串联（14B 规划 → 8B/3B 细化总结）每轮省 **0.48–0.73 s**，端到端 **+5.4%**。新增权重 **< 接收模型 0.001%**。
- **一定要记住的一句**：作者把「上下文」重新定义为**「token 之间的依赖关系」**，而不是「token 本身」。这个视角迁移到你的课题上就是：**跨模型迁移的不是文本，而是任务依赖结构**。这是你论文里非常有价值的一句 motivation。
- **边界**：要求**共享 tokenizer**。Claude → DeepSeek 恰好不共享。

### 27. Mixture-of-Translators（MoT）· 引用 7

- **链接**：[arXiv 2607.28979](https://arxiv.org/abs/2607.28979)
- **核心**：把跨模型 KV 复用形式化为**学到的表示翻译问题**，用**多个 translator 模块**处理**异构架构**之间的映射。
- **价值**：这是「跨家族迁移」的代表——UCRL 的 Related Work 明确把它列为「证明 KV 表示即使架构不同也能被翻译」的关键证据。

### 28. A Universal Context-Reuse Layer · 引用 6

- **机构**：University of Texas at Dallas（Yi Li, Dongming Jiang, Yi Zhao, Bingzhe Li）
- **链接**：[arXiv 2608.30963](https://arxiv.org/abs/2608.30963)
- **核心贡献**：把「跨模型 KV 共享」提升为一个**通用运行时抽象**，并同时测**同家族**和**跨家族**：
  - 同规模跨家族：Qwen2.5-1.5B ↔ Gemma-2-2B
  - 大→小：Llama3.1-70B → Qwen2.5-7B
- **关键判断**（原文）：翻译后的表示**不必精确复现**目标模型的原生 KV——只要能保留对后续推理有用的上下文信息即可。
- **为什么必读**：它是你论文里**最需要被引用的“负结果”**。它证明跨家族迁移**会掉点**、需要校准、且不是免费午餐。你可以直接引用它来说明：「latent 直传在跨家族时不稳健，因此语义层迁移（可读、可审、可跨家族）仍有独立价值。」
- **诚实提示**：12 页 preprint，实验规模有限，属于「初步证据」而非成熟中间件。

### 29. Cross-Model KV Transfer: Closed-Form Linear Mapping（NVIDIA）· 引用 29

- **链接**：[arXiv 2608.03893](https://arxiv.org/abs/2608.03893)
- **核心问题**：跨模型 KV 关系是否简单到**闭式线性映射**就够，不需要神经网络？
- **测量结果（全文基石）**：Qwen3 14B→32B，**单个源层**用普通最小二乘就能解释目标 **Key 的 56% 方差、Value 的 32%**；组合多个源层后升到 **79% / 65%**；去掉 RoPE 后最佳层对达 **0.81**。
- **性能**：32K 上下文重算约 **6975 ms**，转换缓存只要 **278 ms**（约 **25×**）。校准只需 500 段 × 1024 token。
- **三个组件**：cross-layer selection / RoPE factoring / per-head ridge。
- **为什么对你重要**：这个结果在**理论层面支撑了你的选题**。如果不同模型对同一段文本的中间表示存在如此强的线性关系，那么说明它们**对「什么重要」存在共识**——这正是「语义层压缩可以跨模型迁移」的前提条件。反过来说，**不能被线性映射捕获的那部分（21%~35%）恰恰就是「模型特有的理解差异」**，也就是 Handoff Tax 里损失的东西。

### 30. SHADOWPREFILL（MSR）· 引用 0（极新）

- **机构**：Microsoft Research（Haoran Qiu, Rodrigo Fonseca, Mark Russinovich 等）
- **链接**：[arXiv 2611.13176](https://arxiv.org/abs/2611.13176)
- **一句话**：**KV 缓存是按模型存的。** 因此 per-step 路由把会话切到另一个模型时，之前攒的前缀缓存**全部作废**。
- **实测数字（你可以直接引用的「切换成本」）**：生产级编程 Agent trace（平均上下文 **63K token**）：
  - 同模型调用前缀命中率 **80–89%** → 切换后掉到 **44–65%**；
  - 一次切换调用耗时是原来的 **1.5–3.2 倍**；
  - 覆盖 **24 个模型对、5 个 Agent 基准**。
- **为什么必读**：Handoff Tax 从**任务成功率**角度量化切换损失，SHADOWPREFILL 从**系统延迟**角度量化同一现象。两个视角合起来，你就有了完整的「切换有代价」证据链——而且是**两个独立团队、两种方法、同一个结论**。这是你 Intro 里最硬的铺垫。
- **它的解法与你的解法的关系**：它选择「把下一个模型预热」（shadow prefill，保留双份缓存），代价是显存翻倍。你的路线是「把状态压小」，代价是信息损失。**这是同一权衡的两个端点**，可以在你的论文里画成一张二维图（缓存开销 vs 保真度）。

### 31. DroidSpeak（MSR）· 引用 63

- **链接**：[arXiv 2411.02820](https://arxiv.org/abs/2411.02820)
- **核心**：面向**架构对齐的模型变体**（同一基座的不同微调版、不同量化版）做 KV 共享，用于跨 LLM 通信与多 LLM 服务。
- **定位**：跨模型 KV 复用的**最早一批系统工作**，但它要求两个模型「长得几乎一样」。引用它的目的是说明：**这条路线从「同架构」起步，一直在往异构推，但还没到跨家族。**

### 32. J-Comm: Jacobian-Guided Latent Communication · 引用 1

- **链接**：[arXiv 2610.32871](https://arxiv.org/abs/2610.32871)
- **核心**：**不共享 KV**，改用**几何一致重加权（GEAR）+ H/J 双通道接口**（H 通道传反馈分布，J 通道传词汇索引化的雅可比透镜坐标）。
- **关键数字**：Qwen3-8B → Qwen3-4B，七个基准平均分比 TextMAS 高 **1.29–8.59 个百分点**，生成 token 数减少 **19.2%–74.8%**。
- **为什么值得看**：它绕开了「必须共享 cache」这个假设，走的是**轻量旁路**——这跟你「只传压缩后的文本」在工程约束上更接近（都不需要搬大块状态）。

### 33. LatentPort: Recurrent Memory Handoff · 引用 3

- **链接**：[arXiv 2609.25053](https://arxiv.org/abs/2609.25053)（单作者 preprint，Simon P. Villani）
- **核心**：不止 KV——**混合模型（attention + Gated DeltaNet 循环状态）**的持久循环记忆也能跨模型搬。Qwen3.5 4B → 9B。
- **关键数字**：只搬 KV 差距很大；加上 GDN 持久状态包后，teacher-forced NLL 降低 **0.747 nats/token**（95% CI [0.6921, 0.8047]），64 篇 PG19 全部改善。加 434,176 参数校正后：excess NLL **0.076**、JS 散度 **0.022**、原生上下文恢复率 NCR **0.918**。
- **必须注意的限制**（作者自己写的）：只有一个方向、一对几何匹配的模型、只在 4K teacher-forced 续写上验证；**near-native gate 未通过**，16K 分支未跑，自由生成等价性**未证明**。
- **读法建议**：把它当**信号**而不是**结论**——「循环状态也能搬」是真信号，但「已经能用」是假的。引用时必须带上限制。

### 34. RaReCache · 引用 4

- **链接**：[arXiv 2610.11358](https://arxiv.org/abs/2610.11358)
- **核心**：用 **rank disagreement（秩不一致）** 判断哪些位置必须**选择性重算**，其余直接复用——即「翻译得好的地方直接用，翻译得差的地方重算」。
- **价值**：这是 group 9 里**最接近你思路的一篇**：它也在做「**逐位置判断可信度**」。区别是它的可信度信号是**秩不一致**（数值层的），而你想用的是**belief / 不确定性**（语义层的）。**这是一个可以直接平移的方法论接口**——很可能是你论文里最自然的“相关工作→我们的差异”过渡句。

### 35. Crossflow: Prefill–Decode Elasticity · 引用 2

- **链接**：[arXiv 2609.27085](https://arxiv.org/abs/2609.27085)
- **核心**：面向 agentic serving 的 prefill/decode 弹性调度，把 KV footprint、序列长度、通信延迟纳入统一决策。
- **价值**：**系统侧背景**，用来支撑你「多模型 Agent 的缓存成本结构」这一节，不必精读。

### 这一组带来的最重要结论

```text
“跨模型迁移”其实有两层，已经分道扬镳：

  A. latent / 状态层（第 9 组）
     搬 KV、注意力图、循环状态
     优点：信息保真度最高、prefill 直接省掉
     硬约束：白盒、同 tokenizer、逐模型对校准、跨家族掉点
     代表：C2C / MapFlow / NVIDIA / UCRL / SHADOWPREFILL

  B. 语义 / 文本层（第 1、6、8 组 + 你的工作）
     压成 token / 文本 / 结构化状态
     优点：黑盒可用、可审、可跨家族、可跨 API
     代价：信息有损、需要判断“什么值得留”
     缺口：没有人用 belief / 不确定性做这个判断
```

**你的位置就在 B 层，而且 B 层此刻正好有一个空位。** 这个空位是第 9 组自己「让」出来的：他们明确说了跨家族会掉点、需要逐对校准、且无法用于 API-only 场景。

---

## 十、压缩算法顶会奠基（第 10 组）

> 这一组是「引用量 + 顶会」双高的**正统基线**。你的实验必须至少跑通其中 3–4 个，否则审稿人会问「为什么不和 H2O / SnapKV / StreamingLLM 比」。

| 论文 | 压缩对象 | 重要性判据 | 关键结论 | 对你的用法 |
| --- | --- | --- | --- | --- |
| **StreamingLLM**（ICLR 2024, 3139） | KV | 位置 | 发现 **attention sink**：保留开头几个 + 最近窗口，可流式处理 **4M token** 且困惑度稳定 | 「固定策略」的极端基线；说明**纯位置**就能撑住一部分 |
| **H2O**（NeurIPS 2023, 2128） | KV | 累积注意力分数（heavy hitter） | **20% 预算**即与全缓存差 <1pp；比 DeepSpeed 吞吐 **29×**；把驱逐形式化为**动态子模最大化** | KV 驱逐的**理论起点**；「注意力分数 ≠ 任务价值」这个缺陷你可以直接引用 |
| **SnapKV**（NeurIPS 2024, 1422） | KV | prefill 阶段 observation window 投票 | 16K 输入：生成速度 **3.6×**、内存效率 **8.2×** | **query-agnostic** 代表，与你的 belief 驱动形成对照 |
| **Quest**（ICML 2024, 725） | KV | **query-aware** 页级 min-max 估计 | 只算真正需要的页，质量几乎不掉 | 「价值依赖当前 query」这一支的顶会代表；对应 LongLLMLingua 在 token 层的做法 |
| **PyramidKV**（679） | KV | **逐层**预算再分配 | 仅 **2.5%** 缓存即保 **90%** 性能（Llama-3-8B / Mistral-7B）；依据是「金字塔式信息汇聚」 | 「预算如何在结构维度上分配」→ 直接类比你的 **token budget 分配** |
| **Gist**（NeurIPS 2023, 621） | Prompt → gist token | 学到的压缩 token | 用 gist token 替代长 prompt，靠 instruction distillation | 学习式表示压缩的早期代表作（与 ICAE 同源） |
| **Selective Context**（EMNLP 2023, 584） | Token | **self-information**（短语级） | 用自信息筛掉低信息短语 | LLMLingua 的**直接前身**；它的两个缺陷（忽略条件依赖、忽略小/大模型分布差异）正是 LLMLingua 要补的 |
| **AutoCompressor**（EMNLP 2023, 551） | 长文 → summary vector | 递归压缩 | 把长文递归压成若干 summary vector，可被下游 LM 直接消费 | 「表示压缩」路线的关键对照 |
| **RECOMP**（EMNLP 2023, 441） | 检索文档 | 抽取式 / 生成式压缩器 + 选择性增强 | 先摘要再拼接，语义完整性优于 token 剪枝 | 工程实践中最稳的 RAG 压缩基线 |
| **KVzip**（NeurIPS 2025 **Oral**, 72） | KV | **query-agnostic** + 上下文重建 | 用「能否由缓存重建原文」作为压缩质量信号；KV Press Leaderboard 曾排名 #1 | **最新最值得追的一篇**：它把「保真度」变成了可优化的目标函数 |

**读这一组的唯一目的**：建立「压缩比 × 保真度 × 信息价值判据」的三维坐标系，然后指出**所有方法的判据都不是 belief / 不确定性**（KVzip 用可重建性，最接近但仍不是）。

---

## 十一、模型路由与选型（第 11 组）

> 这一组回答「**什么时候该切模型**」，你的课题回答「**切了之后怎么交接**」。很多人会混淆这两件事——**在 Related Work 里必须明确区分**，否则会被认为重复劳动。

| 论文 | 会议 / 引用 | 核心机制 | 关键数字 | 与你的边界 |
| --- | --- | --- | --- | --- |
| **FrugalGPT**（TMLR, 1680） | 级联 + 打分 + 生成适配 | 在 GPT-4 质量下最高省 **98%** 成本 | 只决定「何时升级」，**不传状态** |
| **RouteLLM**（ICLR 2025, 956） | 成对偏好数据训判别器 | MT-Bench 上省 **85%** 成本且保 **95%** GPT-4 质量 | 路由是**单轮决策**；不做轨迹交接 |
| **MoA**（ICLR 2025, 755） | 多层多个 proposer + aggregator | AlpacaEval 2.0 **65.1%** | 并行聚合，不是串行交接 |
| **HybridLLM**（ICLR 2024, 719） | 质量感知路由器 | 大模型调用减少 **40%** | 同上，属「选谁」不属「怎么接」 |
| **RouterBench**（448） | 405k 条推理结果 | 提供统一评测口径 | 可作为你**评测切换策略**的参考框架 |

**关键区分句（可直接用）**：
> 路由研究回答「**which model**」，交接研究回答「**what state, in what form, under what budget**」。前者是 one-shot 决策，后者是**有损状态迁移**。两者正交，可组合。

---

## 十二、Agent 记忆与主动上下文管理（第 12 组）

> 这一组是**高引经典** + **2025–2026 最新的主动上下文管理**。它的作用是：给你的「状态」下一个可操作的定义，并提供**工程样板**。

### 12.1 经典记忆机制（引用量说明一切）

| 论文 | 会议 / 引用 | 机制 | 对你的价值 |
| --- | --- | --- | --- |
| **Reflexion**（NeurIPS 2023, **10653**） | 语言化强化学习：失败后写反思，存进**episodic memory buffer** | 「把失败经验文本化」= 你的 **belief 更新的最简形式**；也是「压缩后仍能保留可执行信息」的证明 |
| **Generative Agents**（UIST 2023, **8985**） | **memory stream** + recency / importance / relevance 三因子检索 + reflection | 三因子打分是**信息价值函数的原型**；你只需把 importance 换成 **不确定性 / 决策价值** |
| **Voyager**（TMLR, **4536**） | **skill library**（可复用代码）+ 自动课程 | 「能力」也可以作为迁移对象；提示你**迁移的不只是事实，还有技能** |
| **ExpeL**（AAAI 2024, **1676**） | 从多条轨迹中**提取 insight** 并跨任务复用 | 与 ACON 同源思路（跨任务复用经验）；机制更简单、更好复现 |
| **HippoRAG**（NeurIPS 2024, **1280**） | 知识图谱 + **personalized PageRank** 做长期记忆检索 | 「结构化记忆 + 图检索」路线；可作为你**非参数化记忆**的 baseline |
| **LongMemEval**（ICLR 2025, **1145**） | 500 题，覆盖 5 项长期记忆能力 | **评测标准**：你设计「迁移后事实/约束保留」指标时应参照它的能力分解 |

### 12.2 主动上下文管理（最贴近你的「Agent 自己决定删什么」）

- **57. ACE: Agentic Context Engineering（ICLR 2026, 引用 737）**
  - 机构：Stanford / SambaNova / UC Berkeley · [arXiv 2510.04618](https://arxiv.org/abs/2510.04618)
  - 核心：把上下文当**不断演化的 playbook**，用 **Generator → Reflector → Curator** 三段循环做**增量更新**。
  - 它精确命名了你要避开的两个坑：**brevity bias**（越总结越丢领域细节）与 **context collapse**（迭代重写把细节磨平）。
  - 数字：Agent 基准 **+10.6%**、金融 **+8.6%**；AppWorld 上用更小的开源模型追平顶级商用 Agent。
  - **对你的直接启示**：你的压缩算子必须**抗 context collapse**——每次迁移都重写一遍，几轮之后细节会消失。这可以作为你的一条实验假设（多轮连续切换后的退化曲线）。

- **58. Sculptor（ICLR 2026, 引用 36）**
  - 机构：清华大学（李默、谭启泰、曹婷、刘云新等）· [arXiv 2508.04664](https://arxiv.org/abs/2508.04664)
  - 核心：给 LLM 配 **Active Context Management（ACM）工具箱**，三件套：① 上下文分片；② 摘要 / 隐藏 / 恢复；③ 智能检索。
  - 结论：**单纯扩大窗口不如主动管理**；在 PI-LLM（主动干扰）与 NeedleBench 多针推理上**无需训练**即显著提升。
  - 它命中的问题叫 **proactive interference（前摄干扰）**：早期无关信息干扰后续推理。
  - **为什么重要**：这正是「跨模型交接」面临的核心病症——**新模型读到大量前一个模型的中间过程，会被带偏**。Handoff Tax 已经发现「低→高能力时删轨迹反而更好」，Sculptor 给出了机制解释。

- **59. Cognitive Workspace（引用 5）** · [arXiv 2508.13171](https://arxiv.org/abs/2508.13171)
  - 提出从 **passive retrieval 到 active cognitive extension** 的转变；13 页实证研究，可作为「功能性无限上下文」的对照观点。

---

## 十三、Active Inference 理论奠基（第 13 组）

> 你已经决定了用 AIF 做方法。这一组是**必须能引用的理论源头**，也是**实现工具箱**。
> 没有这一组，你的「belief」「expected free energy」会被审稿人当成随口借用的比喻。

| # | 论文 | 发表 / 引用 | 你要拿走什么 |
| - | --- | --- | --- |
| 60 | **Da Costa 2020 · 离散状态空间综合** | J. Math. Psych. 2020, **391** | **A/B/C/D 矩阵**的标准记号（似然/转移/偏好/先验），以及 **EFE = 风险 + 模糊 + 认知价值** 的严格分解。你要写 POMDP 形式化，**引用这篇而不是自己发明符号** |
| 61 | **Fountas 2020 · Deep AIF + Monte-Carlo** | NeurIPS 2020, **151** | 用 **MCTS 选策略 + 习惯网络（habitual network）+ MC dropout 估计未来参数** 的完整架构。这正是「**用冻结 LLM 近似摊销推断**」的原始样板 |
| 62 | **Tschantz 2020 · RL through AIF** | ICLR 2020 Workshop, **147** | 证明 **EFE 是既有 RL 目标的可处理上界**；给出「探索-利用由内在信息寻求统一」的论证。**注意：这是 workshop 论文，引用时要写 Workshop，不要说 ICLR 正会** |
| 63 | **Millidge 2021 · Whence the EFE?** | Neural Computation 2021, **143** | **EFE 各版本的等价性与缺陷**。这篇是**防翻车关键**：它指出认知价值在深层 AIF 中可能**退化甚至反信息**。你若用 EFE 选「保留哪些信息」，必须先引用它并说明你用的变体 |
| 64 | **pymdp** | JOSS 2022, **125** | **实现底座**：离散 POMDP 的主动推断 Python 库。可以直接用来跑小规模合成实验，验证「你的 belief 更新规则是否真的在最小化 EFE」 |
| 65 | **Friston 2024 · From pixels to planning** | Frontiers in Network Physiology, **53** | **尺度不变的生成模型**（renormalising generative model）：把分类/预测/规划统一为推断。用于论证 AIF 可扩展到长程任务 |

**读法建议**：60 + 63 先读（形式化 + 陷阱），再读 61 + 64（实现），最后 62 + 65（定位与展望）。

---

## 十四、结构化长期记忆（图 / 认知地图）（第 14 组）

> **这一组的位置**：前面十三组都在问「怎么把上下文从 A 搬到 B」，这一组问的是「被搬的东西本身长什么样」。
> 如果答案是「一张图」，那么压缩就变成**图上带预算的子图选择（PCST）**，而不是「删 token」——这是两套目标函数。

### 为什么要单独列一组

前面所有压缩方法（LLMLingua / Selective Context / RECOMP）都在做同一件事：**在序列上打分、删掉低分项**。
但序列没有「结构」，所以：

- 删掉一个**前提**，它的**结论**还在，但没有依据（一致性崩）
- 删掉一个**约束**，后面所有步骤都合法，但整体错了（约束漂移）
- 两个相隔很远的段落其实**互相定义**，序列上毫无标记，模型无从得知

图结构直接解决这三件事：**前提→结论是边，约束是节点属性，互定义是强连通分量**。删掉节点时，边会把代价暴露出来。

### 十二条证据各自负责什么

| 证据 | 它单独能证明的事 | 它不能证明的事 |
| --- | --- | --- |
| **Constantinescu 2016**（Science） | 人在学**抽象概念**时，海马/内嗅出现**六边形网格样**信号——和空间导航用的是同一套编码 | 语言层面的图长什么样（这是感知/概念实验，不是文本实验） |
| **Garvert 2017**（eLife） | 抽象关系知识在**海马–内嗅**形成可测量的**地图**，且能按距离泛化 | 这个地图能否从文本自动构建 |
| **George 2021**（Nat Commun） | **clone-structured graph**（每个观测克隆到多个隐含状态）可以同时解释灵活学习与**替代性评估**（vicarious evaluation） | 规模能扩到 LLM 的上下文长度 |
| **Schapiro 2013**（Nat Neuro） | 事件记忆的组织由**转移概率的社区结构**决定——记忆的「形状」来自转移矩阵 | 文本的事件边界如何自动切分 |
| **Whittington 2020**（Cell） | 空间记忆与关系记忆由**同一个生成结构**产生（TEM） | 该结构可以直接用于 token 级压缩 |
| **Behrens 2018**（Neuron） | cognitive map 可以推广到**非空间知识**，图是泛化的载体 | 具体算法 |
| **Kumaran 2016**（TICS） | **海马快记单例 + 皮层慢抽结构**的双系统，是记忆分层的理论根据 | 哪一层该对应哪个模型 |
| **Friston / Parr 2017**（Net Neuro） | **图 = 贝叶斯网络**：信念传播就是消息在图上传递 | 你的图该怎么学出来 |
| **GraphRAG 2024** | 图 + 社区摘要，在**全局性问答**上显著优于向量检索 | 节点数增长时构建成本（这是它最大的软肋） |
| **RAPTOR 2024** | **树**（树的特例图）做递归摘要，长文档多跳检索明显更好 | 图比树强多少（它只测了树） |
| **A-MEM 2025 / Zep 2025** | 记忆条目之间**自动建边 + 时间边**，在多轮 agent 场景有效 | 边数爆炸时的剪枝策略 |
| **HippoRAG 2 2025** | **模拟海马索引**的图记忆，在持续学习式任务上不退化 | 跨模型迁移场景（它不换模型） |

### 这一组带来的最重要结论

> **「记忆 = 图」这个命题，神经科学侧证据很强（74–77 + F3 四条），工程侧证据也很强（66–71）。
> 但中间缺一环：没有任何一篇证明「从长上下文自动抽出的图，能支撑跨模型迁移」。**

这一环正是你可以占的位置。而且它比「再做一个压缩算法」好写，因为：

1. **指标现成**：图上的可重建性（给定子图，被丢弃的事实能否在 k 步内重建）
2. **基线现成**：LLMLingua / RECOMP 的产物可以直接转成「图退化版」对比
3. **失效模式可诊断**：删错了边 → 一致性崩；删错了节点 → 约束漂移。**两类错误可以分开测**

---

## 横向对比

### 跨模型迁移的五条路线（2026 年现状）

| 路线 | 代表工作 | 迁移介质 | 需白盒权重 | 需同 tokenizer | 跨家族可行 | 需逐对校准 | 可审计 | 可跑在 API 后面 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ① KV 直传 | C2C、KVComm、DroidSpeak | KV cache 张量 | 是 | 是 | 差 | 是 | 否 | 否 |
| ② 注意力图复用 | MapFlow | 注意力图（依赖结构） | 是 | 是 | 尚可 | 是 | 部分 | 否 |
| ③ 闭式线性映射 | NVIDIA Closed-Form、MoT | 层 / 头级线性变换 | 是 | 是 | 研究阶段 | 是 | 部分 | 否 |
| ④ 循环状态搬运 | LatentPort | KV + Gated DeltaNet 状态 | 是 | 是 | 未验证 | 是 | 否 | 否 |
| ⑤ 语义层压缩 | LLMLingua / ACON / PoS / **你的工作** | 文本、结构化信念状态 | **否** | **否** | **是** | **否** | **是** | **是** |

读法：①②③④ 全部是**系统层**工作，共同硬约束是「白盒 + 同 tokenizer + 逐模型对校准」；⑤ 是**唯一能跑在 API 后面**的路线。

因此你的选题不是「在别人擅长的维度上做得更好」，而是：**在唯一可行的工程约束下（黑盒、跨家族、API-only），把语义层的信息选择做得比现有方法更准**。

另一个可画进论文的二维图：**缓存 / 传输开销（x 轴） vs 迁移后保真度（y 轴）**。SHADOWPREFILL 在右上（双份缓存、高保真），C2C / MapFlow 在中间（单份张量、高保真但要求白盒），语义层压缩在左下（几乎零开销、有损）——你的目标是**把左下的点往右上推**。

### 压缩范式与「信息价值」的判断方式

| 论文 | 压缩对象 | 产物形态 | 信息价值如何判断 | 是否需要训练 | 模型无关 |
| --- | --- | --- | --- | --- | --- |
| ACON | Agent 历史 + 观测 | 自然语言摘要 | **任务失败反馈**（隐式、由任务结果驱动） | 否（蒸馏可选） | 是 |
| LLMLingua | Prompt | 删减后的 token | **信息熵 / 困惑度**（单向因果 LM） | 否（对齐需指令微调） | 是 |
| LLMLingua-2 | Prompt | 抽取式压缩文本 | **蒸馏的 token 分类器**（双向 encoder） | 是（需蒸馏数据） | 是 |
| LongLLMLingua | 长上下文 / 多文档 | 删减 + 重排后的 prompt | **query-aware 对比困惑度 + 位置** | 否 | 是 |
| ICAE | 长上下文 | **memory slots（隐表示）** | 自动编码 + 语言建模目标 | 是 | **否**（目标模型特定） |
| Focus | 交互历史 | Knowledge 块 + 剪枝后的历史 | **Agent 自主判断**（prompt 驱动，无显式度量） | 否 | 是 |
| AIF-CA | 上下文获取决策 | 提问 / 检索 / 停止 | **期望自由能（信息增益 − 成本）** | 否 | 是 |
| MemGPT | 对话与文档 | 分层存储（主上下文 / recall / archival） | **LLM 自主函数调用** | 否 | 是 |
| MemOS | 三类记忆 | MemCube 统一抽象 | 生命周期治理与组织策略 | 否 | 部分（activation 记忆模型特定） |
| Mem0 | 对话 | 事实条目 + 图记忆 | **LLM 提取显著信息 + 合并规则** | 否 | 是 |
| CacheGen | **KV Cache** | 紧凑比特流 | 张量分布特性 + 带宽（**非语义**） | 否 | **否**（KV cache 模型特定） |
| Handoff Tax | Agent 轨迹 | 全轨迹 / 摘要 / 丢弃 | 经验性研究，未提出压缩算法 | — | — |
| Performance Drift | 对话前缀 | 无压缩（只测漂移） | 不压缩；量化 prefix influence × suffix susceptibility | — | 是（前提是文本） |
| PromptBridge | **静态 prompt** | 适配后的目标模型 prompt | **校准 prompt 对学到的跨模型映射** | 否（免训练） | 是（但仅限 prompt 层） |
| Compression Survey | 五类目标（见上文） | 统一为 Select / Compress / Recover | 三维分类法 + F1/F2/F3 失败分类 | — | — |
| Lost in Conversation | — | — | 不压缩；量化多轮退化（aptitude / unreliability） | — | — |
| SEQUOR | — | — | 不压缩；量化长对话约束遵循衰减 | — | — |
| Beyond Memory (PoS) | 交互历史 → **显式信念状态** | 世界状态估计 + 未解决任务需求 | **belief 一致性验证 + Belief Trapping 检测** | 否（推理时） | 是（文本化 belief） |
| T3 | 训练轨迹 | 截断后的轨迹前缀 | **belief deviation / Belief Trap Region** | 否（训练时控制） | — |
| Information Self-Locking | — | — | **AS（动作选择）× BT（信念追踪）**耦合诊断 | — | — |
| BB-WMs | 世界模型状态 | 可查询的 belief | **不确定性显式暴露**给 LLM policy | — | — |
| Align While Search | 环境状态 | 外部结构化后验信念 | **信息增益 = 信念熵减少**（LLM surrogate 估计） | 否（冻结 LLM） | — |
| Context Training | 候选上下文 | 优化后的上下文 | 主动信息获取 + **候选上下文维护与剪枝** | 是（搜索式训练） | — |

### 跨模型迁移可行性速查

- **可直接跨模型**：ACON、LLMLingua 系列、Focus、MemGPT、Mem0 的明文产物（文本 / 结构化事实）。
- **模型特定、不可直接互换**：ICAE 的 memory slots、CacheGen 的 KV Cache、MemOS 中的 activation memory。
- **仅限 prompt 层**：PromptBridge 证明了「表达方式」需要适配，但未处理长期轨迹。
- **结论**：本方向若要跨模型迁移，**压缩产物必须是模型无关的语义表示**；ICAE 与 CacheGen 的价值在于提供「紧凑表示」与「传输预算控制」的参考，而非直接复用。

### 迁移场景分层（现有工作覆盖到哪一层）

| 层次 | 代表工作 | 覆盖情况 |
| --- | --- | --- |
| 压缩什么 / 怎么压 / 何时压 | Compression Survey、ACON、LLMLingua 系列 | 已较充分 |
| 长期状态怎么存 | MemGPT、MemOS、Mem0 | 已较充分 |
| **切换到底损失什么** | Handoff Tax、Performance Drift | 刚被量化 |
| **切换方向如何改变最优压缩** | Handoff Tax（接口偏好随方向反转） | 仅经验观察，**无算法** |
| **迁移内容如何适配目标模型** | PromptBridge（仅 prompt） | **空白**（轨迹级迁移未解决） |
| **预算约束下的不确定性驱动保留** | PoS（belief 维护）、AWS（信息增益打分）、T3（截断信号） | **刚被打开**，但均未用于**跨模型迁移** |
| **迁移时 belief 状态的保真度** | — | **空白**（本方向的切入点） |

---

## 推荐阅读顺序

### 第零阶段（最高优先）：先把问题定义清楚

1. **The Handoff Tax** —— 模型切换究竟损失什么？方向、时机、接口三者的影响。**它可能改变整个研究设计**：不再泛泛研究 Agent Memory，而是研究「模型切换时如何迁移一个正在执行的 Agent 的任务状态」。
2. **Performance Drift** —— 切换造成的漂移有多大、如何分解（prefix influence × suffix susceptibility）。
3. **Compression Survey** —— 拿到分类框架与失败分类（F1/F2/F3），据此声明自己方法的定位。
4. **SHADOWPREFILL** —— 同一现象的系统侧证据：前缀缓存作废、命中率腰斩、单次调用变慢。读到「KV 缓存是按模型存的」这一句就够用。

### 第一阶段：理解压缩算法

5. **ACON** —— 已有压缩算法能做到什么程度？失败反馈如何驱动压缩策略学习？
6. **LLMLingua** —— Token 级重要性估计与预算控制的基本范式。
7. **LLMLingua-2** —— 能否用低成本分类器做信息筛选？熵度量的缺陷是什么？
8. **ICAE** —— 学习式紧凑表示的上限与「模型特定」的约束。
9. **KVzip** —— 唯一把「压缩后还能否重建原文」写成目标函数的一篇，是保真度度量的最佳参考。
10. **StreamingLLM / H2O / SnapKV**（三篇速读）—— 只需记住三者的判据分别是「位置 / 累积注意力 / prefill 投票」，且**都不是任务价值**。

### 第二阶段：理解主动决策与信念形式化

11. **Beyond Memory (PoS)** —— 迁移的到底是什么？显式信念状态 = 世界状态估计 + 未解决任务需求。
12. **T3** —— POMDP 形式化、belief deviation、Belief Trap Region；截断无信息尾部。
13. **Align While Search** —— 信息增益驱动的工程样板（冻结 LLM 实现摊销信念更新）。
14. **On Information Self-Locking** —— AS × BT 双向瓶颈，迁移时不能只传理解不传「下一步该获取什么」。
15. **Active Inference as Context Acquisition** —— AIF 的理论基础：belief、期望自由能、信息增益与成本的权衡。
16. **Focus** —— Agent 自主决定何时压缩的机制（只看机制，不看实验强度）。
17. **BB-WMs** / **Context Training** —— 不确定性暴露给 policy；主动获取需要候选维护与剪枝。
18. **Da Costa 2020** —— EFE = 风险 + 模糊 + 认知价值的严格分解。**你要写 POMDP 就引用它，不要自创符号**。
19. **Millidge 2021** —— EFE 各版本的等价性与缺陷（认知价值可能退化），**防翻车必读**。

### 第三阶段：读懂系统层对手（决定你的定位，不必复现）

20. **C2C** —— latent 直传的天花板：不增 cache 大小也能提升质量。
21. **MapFlow** —— 「上下文 = token 间的依赖结构」这一重新定义，是你 motivation 里最有价值的一句。
22. **NVIDIA Closed-Form** —— 线性可映射 79% / 不可映射 21–35%：你的选题的量化依据。
23. **UCRL** —— 跨家族会掉点的负结果，你最强的 Related Work 引用。
24. **KVComm + RaReCache** —— 「只共享 30% 层」与「逐位置判断可信度」：与你的 token 级选择是同构问题。

> 这一阶段的目标不是学方法，而是能准确说出「latent 路线在 API-only 场景下做不到什么」。

### 第四阶段：状态管理、适配与评估

25. **PromptBridge** —— 目标模型适配层：prompt 跨模型映射能否推广到轨迹级？
26. **MemGPT / MemOS / Mem0**（速读）—— 分层架构、记忆抽象、事实提取与合并规则。
27. **ACE + Sculptor** —— 主动上下文管理：**context collapse**（越迭代越磨平）与**前摄干扰**（旧信息带偏新推理），正是跨模型交接的两个主症。
28. **LongMemEval / Lost in Conversation / SEQUOR** —— 评估三件套：事实保留、多轮退化、约束遵循。

> 最后再提醒：不要急着设计 POMDP 层数或参数。先把第零、第二阶段的六篇（Handoff Tax、Performance Drift、PoS、T3、ACON、LLMLingua）读透，它们分别回答：切换损失什么 / 漂移如何分解 / **迁移的到底是什么** / belief 如何形式化 / 已有压缩能做到什么程度 / 现有算法如何学习保留信息。

### 第五阶段：把「被迁的东西」定义清楚（第 14 组）

29. **GraphRAG + HippoRAG 2** —— 图记忆到底赢在哪：不是「存得多」，而是**多跳路径可以一次走到**。看完这两篇你才能回答「为什么不直接用向量库」。
30. **RAPTOR** —— 最便宜的中间态：**树**就够了，不一定要图。如果你时间有限，先做树的实验。
31. **GraphRAG Survey** —— 88 页，不要通读。只看它如何分类「图构建 / 图检索 / 图生成」，用它的坐标系定位自己。
32. **A-MEM / Zep / LightRAG / StructRAG** —— 四篇工程细节：边怎么建、时间怎么记、结构怎么混。**只看它们的失效讨论部分**，那是你的机会。
33. **Constantinescu 2016 + George 2021** —— 「大脑用图」最硬的两个证据，一个实验（Science 网格码）一个模型（clone-structured graph）。写 motivation 时引这两篇就够。
34. **Friston / Parr 2017** —— **图 = 贝叶斯网络**的正式表述。直接把第 13 组的 AIF 和第 14 组的图接上，是你论文里最自然的一段过渡。

> 这一阶段只有一个目标：能一句话说清「我迁的是图上的什么」。说不清，就说明还没读完。

---

## 交叉点：Entropy-Aware Cross-Model Context Migration

```text
Source Model A
  完整对话、推理轨迹、工具执行历史
        ↓
Belief / Entropy Estimation
  任务状态、不确定性、事实可信度、未解决问题
        ↓
Adaptive Context Compression
  信息选择、保留、抽象、合并与 Token Budget 分配
        ↓
Target Model Adaptation      ← 现有工作几乎空白
  按目标模型特性重组织表达方式与信息密度
        ↓
Target Model B
  恢复任务状态并继续执行
```

### 五个尚未填满的空白

1. **价值度量空白**：ACON 用任务失败反馈（需要完整任务执行，代价高）、LLMLingua 用困惑度（与任务价值不等价）、LongLLMLingua 用 query-aware 困惑度（需要明确 query）、H2O / SnapKV / StreamingLLM 用注意力与位置（与任务价值脱钩）。**没有一个方法显式建模「不确定性 / belief」作为保留依据**——而 Survey 指出的「延迟效用」恰恰需要它。第八组（PoS / T3 / AWS）给出了可用信号，但均未用于迁移。
2. **两层之间没有桥（最空的一格）**：第 9 组证明 latent 直传可行但有硬约束；第 1、8 组证明语义压缩可行但有损。**没有任何工作回答：在只能拿到 API 的前提下，语义层的信息保真度上限是多少？** 第 9 组的 NCR（0.918）、excess NLL、JS 散度恰好可以当作「你不可能超过的天花板」来用——这是一个几乎没人做过的定量对照实验。
3. **迁移空白**：Handoff Tax 证明了方向、时机、接口都会改变结果，但它的「压缩」只到摘要 / 丢弃这一层；Performance Drift 只测漂移、不提算法。**没有算法层面的、预算约束下的信息选择**。
4. **目标模型适配空白**：PromptBridge 证明了表达方式需要适配，但只做到**静态 prompt**；**轨迹级迁移的适配尚未解决**。
5. **多轮连续切换的累积退化空白**：ACE 命名了 context collapse，Sculptor 命名了前摄干扰，Handoff Tax 发现方向不对称，但**没有人在同一任务上连续切换 N 次（A→B→C→A）并测量退化曲线**。这是最容易被审稿人追问、也最容易做出正结果的实验。

### 已被第八、九组各填上一半的两个关键问题

> **迁移的到底是什么？** PoS 给出了目前最好的答案框架：**显式信念状态 = 当前世界状态估计 + 未解决的任务需求**，并强调这已经「beyond history retention and compression」。
> 但**没有工作研究：这种信念状态在跨模型传递时如何保真**——这是本方向最干净的切入点。
>
> **迁移的物理上限在哪里？** 第 9 组给出了 latent 层的答案（闭式映射可解释 79% / 65% 方差，NCR 0.918）。但**没有人测过语义层的上限**，也没有人测过「人类可读的迁移」与「张量级迁移」之间的差距有多大。这个差距就是你论文的「价值主张」——用一次受控实验把它量化出来，比任何论证都有力。

### AIF 在本方向的具体职责

AIF **不一定负责生成摘要**，而可能负责判断：

- 当前任务的真实状态是什么？
- 哪些信息仍然具有决策价值？
- 哪些旧信息已经被新信息取代？
- 哪些信息存在不确定性，不能贸然丢弃？
- 在目标模型变化后，哪些信息需要重新组织？

### 实验设计要求（不可妥协）

- **相同 Token Budget**：所有方法（含 ACON / LLMLingua / 固定摘要 / AIF）必须使用同一预算；
- **相同源模型、目标模型、任务**；
- 必须同时报告**两个方向**（A→B 与 B→A），因为方向不对称；
- 按 Survey 的 F1 / F2 / F3 分别报告失败类型，而不仅看最终成功率；
- 评估维度：任务连续性、事实保留、约束保留（参照 SEQUOR）、切换后成功率、Token 成本。

### 待验证的研究问题（可作为实验设计起点）

- 在相同 Token Budget 下，belief/不确定性驱动的保留策略是否优于 ACON 的失败反馈策略？（可用 AppWorld / OfficeBench 做同预算对比）
- 迁移方向是否改变最优策略？（对称性检验：LC→HC 与 HC→LC 使用同一策略时的性能差）
- 是否需要显式区分「事实 / 状态 / 未解决问题」三类信息？（与 Mem0 的事实提取、MemGPT 的分层存储对照）
- 目标模型适配（PromptBridge 式映射）是否能叠加在压缩策略之上，带来额外收益？

---

## 论坛与社区讨论

> 先说一句诚实的：本次补强里最关键的几篇（**SHADOWPREFILL**、**NVIDIA Closed-Form**、**MapFlow**）不是从 arXiv 列表里找到的，而是从**中文技术社区的长文综述**里先看到，再回 arXiv 核实 ID。这说明「只刷 arXiv 首页」会漏掉一整个子方向。

### 按平台

| 平台 | 怎么用 | 对你的具体价值 |
| --- | --- | --- |
| **OpenReview** | 搜论文名，看 Reviews、作者回复与版本变更历史 | 提前预判审稿意见的最佳材料：C2C、KVComm 的 ICLR 2026 页面上，审稿人最常问的就是「换一个模型还能不能成立」 |
| **Hugging Face Papers** | `huggingface.co/papers`，按日 / 周榜看 | 每篇 arXiv 论文都有对应页，但只有**上了日榜 / 周榜的才值得优先读**；LatentPort、KVzip 都曾上榜 |
| **alphaXiv** | 在 `alphaxiv.org` 搜 arXiv ID，看逐段评论 | 评论区常见「与 XX 有何区别」的追问，直接可作为 Related Work 的写法参考；ACE、KV 驱逐类论文下最活跃 |
| **Reddit r/MachineLearning** | 搜 `[R]` 开头的帖 + 论文标题 | 「模型路由 / 模型切换到底值不值」的民用成本账最集中；前缀缓存失效最早就是在这里被当成工程痛点反复讨论 |
| **X / Twitter** | 追作者与实验室账号的发布推文 | 系统类论文（C2C / MapFlow / SHADOWPREFILL）作者发帖时经常附**正文没有的实测细节** |
| **知乎** | 搜「KV Cache 复用」「上下文压缩」「Agent 记忆」 | 中文长文会把 3–5 篇英文论文串成一条技术路线，是**快速建图**的最佳入口 |
| **机器之心 / 新智元 / HyperAI 超神经** | 按论文名搜 | MapFlow、C2C、NVIDIA Closed-Form 的中文编译版先出现在这里，且常附作者访谈 |
| **GitHub Issues** | 看官方 repo 的 Issues / Discussions | [thu-nics/C2C](https://github.com/thu-nics/C2C/issues) 、[Zephyroam/KVComm](https://github.com/Zephyroam/KVComm/issues) 里记录了「换模型跑不通」的真实报错，是你论证「latent 路线不可移植」的一手证据 |

### 可直接点开的检索入口

```text
OpenReview      https://openreview.net/search?term=Cache-to-Cache
                https://openreview.net/search?term=KV+sharing+ICLR+2026
HF Papers       https://huggingface.co/papers/2510.03215
                https://huggingface.co/papers/2505.23416
alphaXiv        https://www.alphaxiv.org/abs/2510.04618
                https://www.alphaxiv.org/abs/2608.03893
Reddit          https://www.reddit.com/r/MachineLearning/search/?q=%22KV+cache%22+handoff&restrict_sr=1
知乎            https://www.zhihu.com/search?type=content&q=KV%20Cache%20%E8%B7%A8%E6%A8%A1%E5%9E%8B
GitHub          https://github.com/thu-nics/C2C/issues
```

### 比链接更可靠的：检索关键词

社区页面会失效、链接会改，关键词不会。

- **中文**：`跨模型 KV 复用`、`KV Cache 跨模型`、`模型切换 前缀缓存`、`上下文压缩 综述`、`Agent 记忆 信念状态`、`期望自由能 大模型`
- **英文**：`cross-model KV cache transfer`、`KV cache handoff`、`model switch prefill cost`、`context compression agent survey`、`belief state agent migration`

### 一个方法论提醒

> **顶会接收 ≠ 结论可靠，引用量 ≠ 方法正确。**
>
> 本仓库里引用量最低的几篇（SHADOWPREFILL **0** 次、MapFlow **1** 次、J-Comm **1** 次、LatentPort **3** 次、Crossflow **2** 次）恰恰是**信息量最大**的——因为它们是新方向的第一次系统测量。反过来，引用量最高的 Reflexion（10653）、Generative Agents（8985）在你要解决的「跨模型」问题上几乎无用。
>
> 所以筛选标准应该是：**它是否真的测过模型切换 > 发表在哪里 > 被引多少次**。这也是本仓库把第 9 组（平均 20 引用）放在必读位置、而把第 12 组（平均 3000+ 引用）当背景的原因。

---

## 与原始清单的核对说明

下载过程中对元信息做了核对，有几处需要更正或补充：

| 项 | 说明 |
| --- | --- |
| **ICAE** | 原清单标 2023；arXiv 为 2023 年 7 月，但正式发表于 **ICLR 2024**（PDF 首页标注 "Published as a conference paper at ICLR 2024"）。 |
| **MemOS** | 原清单未给链接；已从 arXiv **2505.22101** 下载，作者单位为 MemTensor（上海）。本次下载的是 10 页 **short version**，正式发表信息需另行核对。 |
| **CacheGen** | 原清单提供的 DOI 指向 SIGCOMM 2024 正式版；本次下载的是 arXiv **2310.07240**，两者标题一致（*KV Cache Compression and Streaming for Fast Large Language Model Serving*）。 |
| **ACON** | 原清单的 PMLR 页面 PDF 直链为 404，实际 PDF 托管在 `raw.githubusercontent.com/mlresearch/v306/...`，脚本已使用正确地址。 |
| **Focus** | 4 页短文，独立研究者，SWE-bench Lite **N=5**；**只适合参考机制，不宜作为强基线**。 |
| **Handoff Tax** | 原清单未标注机构与实验规模：作者来自 **AWS Agentic AI**，实验基于 **SWE-bench Verified**、两个模型家族、7 个切换点。 |
| **Performance Drift** | 原清单给的是 OpenReview 直链，但该链接对脚本请求返回 **403**；已改从 arXiv **2603.03111** 下载（同一工作，PDF 首页标注 "Accepted at the ICLR 2026 CAO Workshop"）。作者来自 **NatWest AI Research / UCL**，共 7 页。 |
| **PromptBridge** | 原清单未标注机构：**UC Santa Cruz / Accenture**；共 54 页（含大量附录）；注意它迁移的是**静态 prompt**，不是执行中的轨迹。 |
| **Compression Survey** | ACL Anthology 链接可用，已下载 **EMNLP 2026** 正式版（pages 54460–54488，29 页）；第一作者单位为中科院自动化所多模态人工智能系统全国重点实验室。 |
| **#16 / #17** | 这两篇不在原清单中，是本次额外检索补充的**多轮连续性**参照（均已核实 arXiv 真实存在），单独放在 `07-multi-turn-continuity/`，避免与主清单混淆。 |
| **T3（#19）** | OpenReview 链接有 challenge 验证（脚本返回 403），已改用 arXiv **2510.12264**（同一工作，PDF 首页标注 "Published as a conference paper at ICLR 2026"）。 |
| **AWS（#22）** | CVPR 2026 版本 arXiv ID 为 **2512.24461**（标题为 *World-Grounded Embodied Agents*）；早期版本标题为 *for Test-Time World Alignment*。 |
| **#18–#23** | 均不在原清单中，是针对「Active Inference + 信念状态」方法论缺口专门检索补充的；已逐篇核实 arXiv 真实存在并校验 PDF 可解析。 |
| **#24 / #25 / #57** | C2C、KVComm、ACE 均标注 **ICLR 2026** 接收，代码已公开（`thu-nics/C2C`、`Zephyroam/KVComm`）。引用量 122 / 34 / 737 为 OpenAlex 2026-12 快照。 |
| **#26 MapFlow** | 正文标注 **SIGMOD 2027**；arXiv 2610.14688 目前仍为 preprint，录用状态以官方为准。 |
| **#29 NVIDIA Closed-Form** | **preprint、无会议**，29 次引用全部来自预印本传播；引用时务必写 arXiv，不要写会议。 |
| **#30 SHADOWPREFILL** | **0 引用、2026-11 上传**，属「极新未沉淀」；价值在于实测数字（24 个模型对 / 5 个 Agent 基准），引用时标注 preprint。 |
| **压缩组（#36–#45）ID 更正** | 逐篇用 arXiv API `id_list` 核对，修正两处：**PyramidKV 2406.02528 → 2406.02069**（2406.02528 实为 *Scalable MatMul-free Language Modeling*）、**RECOMP 2310.05708 → 2310.04408**。 |
| **AIF 组（#60–#65）ID 更正** | 修正三处：**Da Costa 2009.00563 → 2001.07203**（2009.00563 实为 *Flightmare*）、**Tschantz 2002.12626 → 2002.12636**、**Fountas 2006.04182 → 2006.04176**。 |
| **#62 Tschantz** | 正式发表为 **ICLR 2020 Workshop**，不是正会；正文已标注，引用时不要省略 Workshop。 |
| **#36–#44 均为正式会议版** | StreamingLLM（ICLR 2024）、H2O（NeurIPS 2023）、SnapKV（NeurIPS 2024）、Quest（ICML 2024）、Gist（NeurIPS 2023）、Selective Context / AutoCompressor / RECOMP（均 EMNLP 2023），可直接引用会议版。 |
| **第 14 组补强（2026-12 补录）** | 新增 **12 篇 PDF + 4 篇 DOI-only**（编号 66–77），构成「记忆 = 图」的双侧证据链（工程侧 66–73 / 神经科学侧 74–77）。 |
| **StructRAG ID 更正** | 曾误记为 `2410.08847`（实为无关论文），正确为 **`2410.08815`**；这也是本仓库第 6 次「凭记忆写 ID 出错」，**所有新条目都应先过 arXiv 标题核验**。 |
| **F3 四篇为何不下载** | Whittington 2020（Cell）、Behrens 2018（Neuron）、Kumaran 2016（TICS）、Schapiro 2013（Nat Neuro）均在付费墙内，且作者未留 arXiv 预印本。**只记 DOI，不编造来源**。若需全文，走机构订阅。 |
| **Parr 2017 署名更正** | `Network Neuroscience` 2017 的 *The graphical brain* 第一作者是 **Friston**（Friston, Parr, de Vries），不是 Parr。文件已改名为 `Friston_GraphicalBrain_NetNeuro2017.pdf`。 |
| **引用量口径** | 第 1–13 组全部来自 **OpenAlex**（`scripts/openalex.json`，59 条，2026-12 抓取）；第 14 组为同源实时查询。OpenAlex 通常低于 Google Scholar；若改用 GS 数字，请在同一张表内保持口径一致。 |

---

## 工具脚本

```bash
# 重新下载全部 77 篇 PDF（已存在的文件会跳过；带 5 次重试与 %PDF 文件头校验）
bash scripts/download_papers.sh

# 快速导出每篇论文的页数、标题区与摘要
python3 scripts/extract_abstract.py

# 抓取 / 更新引用量与发表会议（写入 scripts/openalex.json，可断点续跑）
python3 scripts/fetch_openalex.py
```

> `extract_abstract.py` 依赖 `pypdf`（`pip install pypdf`）。
>
> `fetch_openalex.py` 只用标准库，无第三方依赖；用 DOI `10.48550/arxiv.<id>` 精确匹配，避免同名论文串号。**README 里所有引用量都可用它复现**。

---

## 链接汇总

| # | 论文 | 链接 |
| - | --- | --- |
| 1 | ACON | [PMLR](https://proceedings.mlr.press/v306/kang26b.html) · [PDF](https://raw.githubusercontent.com/mlresearch/v306/main/assets/kang26b/kang26b.pdf) · [源码](https://github.com/microsoft/acon) |
| 2 | LLMLingua | [ACL Anthology](https://aclanthology.org/2023.emnlp-main.825/) · [PDF](https://aclanthology.org/2023.emnlp-main.825.pdf) · [源码](https://github.com/microsoft/LLMLingua) |
| 3 | LLMLingua-2 | [ACL Anthology](https://aclanthology.org/2024.findings-acl.57/) · [PDF](https://aclanthology.org/2024.findings-acl.57.pdf) |
| 4 | LongLLMLingua | [ACL Anthology](https://aclanthology.org/2024.acl-long.91/) · [PDF](https://aclanthology.org/2024.acl-long.91.pdf) |
| 5 | ICAE | [arXiv](https://arxiv.org/abs/2307.06945) · [源码](https://github.com/getao/icae) |
| 6 | Focus | [arXiv](https://arxiv.org/abs/2601.07190) |
| 7 | AIF-CA | [arXiv](https://arxiv.org/abs/2608.19202) |
| 8 | MemGPT | [arXiv](https://arxiv.org/abs/2310.08560) · [项目页](https://research.memgpt.ai) |
| 9 | MemOS | [arXiv](https://arxiv.org/abs/2505.22101) |
| 10 | Mem0 | [arXiv](https://arxiv.org/abs/2504.19413) · [代码](https://mem0.ai/research) |
| 11 | CacheGen | [DOI](https://doi.org/10.1145/3651890.3672274) · [arXiv](https://arxiv.org/abs/2310.07240) · [源码](https://github.com/UChi-JCL/CacheGen) |
| 12 | Handoff Tax | [arXiv](https://arxiv.org/abs/2608.24358) · [HF 论文页](https://huggingface.co/papers/2608.24358) |
| 13 | Performance Drift | [arXiv](https://arxiv.org/abs/2603.03111) · [OpenReview PDF](https://openreview.net/pdf/a415a67abf4d35d5adcb3698b202461e60d019f7.pdf) |
| 14 | PromptBridge | [arXiv](https://arxiv.org/abs/2512.01420) |
| 15 | Compression Survey | [ACL Anthology](https://aclanthology.org/2026.emnlp-main.2396/) · [PDF](https://aclanthology.org/2026.emnlp-main.2396.pdf) |
| 16 | Lost in Conversation | [arXiv](https://arxiv.org/abs/2505.06120) · [数据集](https://huggingface.co/datasets/Microsoft/lost_in_conversation) |
| 17 | SEQUOR | [arXiv](https://arxiv.org/abs/2605.06353) |
| 18 | Beyond Memory (PoS) | [arXiv](https://arxiv.org/abs/2610.01415) |
| 19 | T3 | [arXiv](https://arxiv.org/abs/2510.12264) · [OpenReview](https://openreview.net/forum?id=r8hzDA3pUY) · [源码](https://github.com/unimpor/T3) |
| 20 | Information Self-Locking | [arXiv](https://arxiv.org/abs/2603.12109) · [源码](https://github.com/unimpor/T3) |
| 21 | BB-WMs | [arXiv](https://arxiv.org/abs/2609.00455) · [源码](https://github.com/skumar-ml/belief-world-models) |
| 22 | Align While Search | [arXiv](https://arxiv.org/abs/2512.24461) |
| 23 | Context Training | [arXiv](https://arxiv.org/abs/2605.13050) |

### 24–77（补强批次）

| # | 论文 | 链接 |
| - | --- | --- |
| 24 | C2C | [arXiv](https://arxiv.org/abs/2510.03215) · [代码](https://github.com/thu-nics/C2C) |
| 25 | KVComm | [arXiv](https://arxiv.org/abs/2510.03346) · [代码](https://github.com/Zephyroam/KVComm) |
| 26 | MapFlow | [arXiv](https://arxiv.org/abs/2610.14688) · [代码](https://github.com/PKU-DAIR/MapFlow) |
| 27 | MoT | [arXiv](https://arxiv.org/abs/2607.28979) |
| 28 | UCRL | [arXiv](https://arxiv.org/abs/2608.30963) |
| 29 | NVIDIA Closed-Form | [arXiv](https://arxiv.org/abs/2608.03893) |
| 30 | SHADOWPREFILL | [arXiv](https://arxiv.org/abs/2611.13176) |
| 31 | DroidSpeak | [arXiv](https://arxiv.org/abs/2411.02820) |
| 32 | J-Comm | [arXiv](https://arxiv.org/abs/2610.32871) |
| 33 | LatentPort | [arXiv](https://arxiv.org/abs/2609.25053) |
| 34 | RaReCache | [arXiv](https://arxiv.org/abs/2610.11358) |
| 35 | Crossflow | [arXiv](https://arxiv.org/abs/2609.27085) |
| 36 | StreamingLLM | [arXiv](https://arxiv.org/abs/2309.17453) · [ICLR 2024](https://openreview.net/forum?id=7J_w8LYIeF) |
| 37 | H2O | [arXiv](https://arxiv.org/abs/2306.14048) · [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/6a30e41a5e5c66dd09fe1f29124161e0-Abstract-Conference.html) · [代码](https://github.com/FMInference/H2O) |
| 38 | SnapKV | [arXiv](https://arxiv.org/abs/2404.14469) · [代码](https://github.com/FasterDecoding/SnapKV) |
| 39 | Quest | [arXiv](https://arxiv.org/abs/2406.10774) |
| 40 | PyramidKV | [arXiv](https://arxiv.org/abs/2406.02069) |
| 41 | Gist | [arXiv](https://arxiv.org/abs/2304.08467) |
| 42 | Selective Context | [arXiv](https://arxiv.org/abs/2310.06201) · [代码](https://github.com/liyucheng09/Selective_Context) |
| 43 | AutoCompressor | [arXiv](https://arxiv.org/abs/2305.14788) |
| 44 | RECOMP | [arXiv](https://arxiv.org/abs/2310.04408) · [代码](https://github.com/carriex/recomp) |
| 45 | KVzip | [arXiv](https://arxiv.org/abs/2505.23416) · [NeurIPS 2025](https://openreview.net/forum?id=0J9E7daM1m) · [代码](https://github.com/snu-maestro/KVzip) |
| 46 | FrugalGPT | [arXiv](https://arxiv.org/abs/2305.05176) · [代码](https://github.com/stanford-futuredata/FrugalGPT) |
| 47 | RouteLLM | [arXiv](https://arxiv.org/abs/2406.18665) · [代码](https://github.com/lm-sys/RouteLLM) |
| 48 | MoA | [arXiv](https://arxiv.org/abs/2406.04692) · [代码](https://github.com/togethercomputer/MoA) |
| 49 | HybridLLM | [arXiv](https://arxiv.org/abs/2404.14618) |
| 50 | RouterBench | [arXiv](https://arxiv.org/abs/2403.12031) · [代码](https://github.com/withmartian/routerbench) |
| 51 | Reflexion | [arXiv](https://arxiv.org/abs/2303.11366) · [代码](https://github.com/noahshinn/reflexion) |
| 52 | Generative Agents | [arXiv](https://arxiv.org/abs/2304.03442) · [代码](https://github.com/joonspk-research/generative_agents) |
| 53 | Voyager | [arXiv](https://arxiv.org/abs/2305.16291) · [代码](https://github.com/MineDojo/Voyager) |
| 54 | ExpeL | [arXiv](https://arxiv.org/abs/2308.10144) |
| 55 | HippoRAG | [arXiv](https://arxiv.org/abs/2405.14831) · [代码](https://github.com/OSU-NLP-Group/HippoRAG) |
| 56 | LongMemEval | [arXiv](https://arxiv.org/abs/2410.10813) · [代码](https://github.com/xiaowu0162/LongMemEval) |
| 57 | ACE | [arXiv](https://arxiv.org/abs/2510.04618) |
| 58 | Sculptor | [arXiv](https://arxiv.org/abs/2508.04664) |
| 59 | Cognitive Workspace | [arXiv](https://arxiv.org/abs/2508.13171) |
| 60 | Da Costa 2020 | [arXiv](https://arxiv.org/abs/2001.07203) · [J. Math. Psych.](https://doi.org/10.1016/j.jmp.2020.102447) |
| 61 | Fountas 2020 | [arXiv](https://arxiv.org/abs/2006.04176) · [代码](https://github.com/fountas/DeepAIF_code) |
| 62 | Tschantz 2020 | [arXiv](https://arxiv.org/abs/2002.12636) |
| 63 | Millidge 2021 | [arXiv](https://arxiv.org/abs/2004.08128) · [Neural Computation](https://doi.org/10.1162/neco_a_01367) |
| 64 | pymdp | [arXiv](https://arxiv.org/abs/2201.03904) · [JOSS](https://doi.org/10.21105/joss.04098) · [代码](https://github.com/infer-actively/pymdp) |
| 65 | Friston 2024 | [arXiv](https://arxiv.org/abs/2407.20292) |
| 66 | GraphRAG | [arXiv](https://arxiv.org/abs/2404.16130) · [代码](https://github.com/microsoft/graphrag) |
| 67 | A-MEM | [arXiv](https://arxiv.org/abs/2502.12110) · [代码](https://github.com/agiresearch/A-mem) |
| 68 | LightRAG | [arXiv](https://arxiv.org/abs/2410.05779) · [代码](https://github.com/HKUDS/LightRAG) |
| 69 | RAPTOR | [arXiv](https://arxiv.org/abs/2401.18059) · [代码](https://github.com/parthsarthi03/raptor) |
| 70 | Zep | [arXiv](https://arxiv.org/abs/2501.13956) · [代码](https://github.com/getzep/graphiti) |
| 71 | HippoRAG 2 | [arXiv](https://arxiv.org/abs/2502.14802) · [代码](https://github.com/OSU-NLP-Group/HippoRAG) |
| 72 | GraphRAG Survey | [arXiv](https://arxiv.org/abs/2501.00309) |
| 73 | StructRAG | [arXiv](https://arxiv.org/abs/2410.08815) |
| 74 | Constantinescu 2016 | [Science](https://doi.org/10.1126/science.aaf0941) |
| 75 | Friston / Parr 2017 | [Network Neuroscience](https://doi.org/10.1162/NETN_a_00018) · [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5829584/) |
| 76 | Garvert 2017 | [eLife](https://doi.org/10.7554/eLife.17086) |
| 77 | George 2021 | [Nat Commun](https://doi.org/10.1038/s41467-021-22559-5) |
| — | Whittington 2020（DOI-only） | [Cell](https://doi.org/10.1016/j.cell.2020.10.024) |
| — | Behrens 2018（DOI-only） | [Neuron](https://doi.org/10.1016/j.neuron.2018.10.002) |
| — | Kumaran 2016（DOI-only） | [Trends Cogn Sci](https://doi.org/10.1016/j.tics.2016.05.004) |
| — | Schapiro 2013（DOI-only） | [Nat Neurosci](https://doi.org/10.1038/nn.3331) |

> 链接以 arXiv abs 页为准（不会失效）；会议链接用于确认录用状态。若某个 GitHub 地址失效，直接在 GitHub 搜仓库名即可。
