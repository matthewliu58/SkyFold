#!/bin/bash
# 论文批量下载脚本（带重试与 PDF 校验）
# 用法: bash scripts/download_papers.sh
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1

fetch() {
  local url="$1" out="$2"
  if [ -s "$out" ] && [ "$(head -c 4 "$out")" = "%PDF" ]; then
    echo "SKIP  $out (已存在)"
    return 0
  fi
  local i
  for i in 1 2 3 4 5; do
    if curl -sS -L --fail -A "Mozilla/5.0" --max-time 120 \
         -o "$out" "$url" 2>/dev/null; then
      if [ "$(head -c 4 "$out")" = "%PDF" ]; then
        echo "OK    $out ($(du -h "$out" | cut -f1))"
        return 0
      fi
    fi
    echo "RETRY $i  $out"
    sleep 3
  done
  rm -f "$out"
  echo "FAIL  $out  <-  $url"
  return 1
}

echo "===== 一、上下文压缩算法 ====="
fetch "https://raw.githubusercontent.com/mlresearch/v306/main/assets/kang26b/kang26b.pdf" \
      "papers/01-context-compression/ACON_ICML2026.pdf"
fetch "https://aclanthology.org/2023.emnlp-main.825.pdf" \
      "papers/01-context-compression/LLMLingua_EMNLP2023.pdf"
fetch "https://aclanthology.org/2024.findings-acl.57.pdf" \
      "papers/01-context-compression/LLMLingua-2_ACL2024-Findings.pdf"
fetch "https://aclanthology.org/2024.acl-long.91.pdf" \
      "papers/01-context-compression/LongLLMLingua_ACL2024.pdf"
fetch "https://arxiv.org/pdf/2307.06945" \
      "papers/01-context-compression/ICAE_2023.pdf"

echo "===== 二、主动压缩与信息获取 ====="
fetch "https://arxiv.org/pdf/2601.07190" \
      "papers/02-active-context-management/Focus_ActiveContextCompression_2026.pdf"
fetch "https://arxiv.org/pdf/2608.19202" \
      "papers/02-active-context-management/ActiveInferenceContextAcquisition_2026.pdf"

echo "===== 三、Agent 记忆与状态管理 ====="
fetch "https://arxiv.org/pdf/2310.08560" \
      "papers/03-agent-memory-state/MemGPT_2023.pdf"
fetch "https://arxiv.org/pdf/2505.22101" \
      "papers/03-agent-memory-state/MemOS_2025.pdf"
fetch "https://arxiv.org/pdf/2504.19413" \
      "papers/03-agent-memory-state/Mem0_2025.pdf"

echo "===== 四、底层运行时状态迁移 ====="
fetch "https://arxiv.org/pdf/2310.07240" \
      "papers/04-runtime-state-migration/CacheGen_SIGCOMM2024.pdf"

echo "===== 五、跨模型交接 ====="
fetch "https://arxiv.org/pdf/2608.24358" \
      "papers/05-cross-model-handoff/TheHandoffTax_2026.pdf"

echo "===== 六、跨模型迁移专题 ====="
fetch "https://arxiv.org/pdf/2603.03111" \
      "papers/06-cross-model-migration/PerformanceDriftModelSwitching_2026.pdf"
fetch "https://arxiv.org/pdf/2512.01420" \
      "papers/06-cross-model-migration/PromptBridge_2025.pdf"
fetch "https://aclanthology.org/2026.emnlp-main.2396.pdf" \
      "papers/06-cross-model-migration/ContextCompressionSurvey_EMNLP2026.pdf"

echo "===== 七、多轮连续性（延伸阅读） ====="
fetch "https://arxiv.org/pdf/2505.06120" \
      "papers/07-multi-turn-continuity/LostInConversation_ICLR2026.pdf"
fetch "https://arxiv.org/pdf/2605.06353" \
      "papers/07-multi-turn-continuity/SEQUOR_2026.pdf"

echo "===== 八、信念状态与主动推断（方法论核心） ====="
fetch "https://arxiv.org/pdf/2610.01415" \
      "papers/08-belief-and-active-inference/BeyondMemory_ExplicitBeliefStates_2026.pdf"
fetch "https://arxiv.org/pdf/2510.12264" \
      "papers/08-belief-and-active-inference/T3_BeliefDeviation_ICLR2026.pdf"
fetch "https://arxiv.org/pdf/2603.12109" \
      "papers/08-belief-and-active-inference/InformationSelfLocking_ICML2026.pdf"
fetch "https://arxiv.org/pdf/2609.00455" \
      "papers/08-belief-and-active-inference/BeliefBasedWorldModel_2026.pdf"
fetch "https://arxiv.org/pdf/2512.24461" \
      "papers/08-belief-and-active-inference/AlignWhileSearch_CVPR2026.pdf"
fetch "https://arxiv.org/pdf/2605.13050" \
      "papers/08-belief-and-active-inference/ContextTrainingActiveInfoSeeking_2026.pdf"

echo "===== 九、跨模型状态直传（系统层最前沿） ====="
fetch "https://arxiv.org/pdf/2510.03215" \
      "papers/09-cross-model-kv-transfer/CacheToCache_C2C_ICLR2026.pdf"
fetch "https://arxiv.org/pdf/2510.03346" \
      "papers/09-cross-model-kv-transfer/KVComm_SelectiveKVSharing_ICLR2026.pdf"
fetch "https://arxiv.org/pdf/2610.14688" \
      "papers/09-cross-model-kv-transfer/MapFlow_AttentionMapReuse_SIGMOD2027.pdf"
fetch "https://arxiv.org/pdf/2607.28979" \
      "papers/09-cross-model-kv-transfer/MixtureOfTranslators_2026.pdf"
fetch "https://arxiv.org/pdf/2608.30963" \
      "papers/09-cross-model-kv-transfer/UniversalContextReuseLayer_2026.pdf"
fetch "https://arxiv.org/pdf/2608.03893" \
      "papers/09-cross-model-kv-transfer/CrossModelKV_ClosedFormLinearMapping_2026.pdf"
fetch "https://arxiv.org/pdf/2611.13176" \
      "papers/09-cross-model-kv-transfer/ShadowPrefill_MSR_2026.pdf"
fetch "https://arxiv.org/pdf/2411.02820" \
      "papers/09-cross-model-kv-transfer/DroidSpeak_MSR_2024.pdf"
fetch "https://arxiv.org/pdf/2610.32871" \
      "papers/09-cross-model-kv-transfer/J-Comm_JacobianLatentComm_2026.pdf"
fetch "https://arxiv.org/pdf/2609.25053" \
      "papers/09-cross-model-kv-transfer/LatentPort_RecurrentMemoryHandoff_2026.pdf"
fetch "https://arxiv.org/pdf/2610.11358" \
      "papers/09-cross-model-kv-transfer/RaReCache_2026.pdf"
fetch "https://arxiv.org/pdf/2609.27085" \
      "papers/09-cross-model-kv-transfer/Crossflow_AgenticServing_2026.pdf"

echo "===== 十、压缩算法顶会奠基（KV / Token / 表示） ====="
fetch "https://arxiv.org/pdf/2306.14048" \
      "papers/10-compression-foundations/H2O_NeurIPS2023.pdf"
fetch "https://arxiv.org/pdf/2404.14469" \
      "papers/10-compression-foundations/SnapKV_NeurIPS2024.pdf"
fetch "https://arxiv.org/pdf/2309.17453" \
      "papers/10-compression-foundations/StreamingLLM_ICLR2024.pdf"
fetch "https://arxiv.org/pdf/2406.02069" \
      "papers/10-compression-foundations/PyramidKV_2024.pdf"
fetch "https://arxiv.org/pdf/2406.10774" \
      "papers/10-compression-foundations/Quest_ICML2024.pdf"
fetch "https://arxiv.org/pdf/2505.23416" \
      "papers/10-compression-foundations/KVzip_NeurIPS2025-Oral.pdf"
fetch "https://arxiv.org/pdf/2310.04408" \
      "papers/10-compression-foundations/RECOMP_EMNLP2023.pdf"
fetch "https://arxiv.org/pdf/2304.08467" \
      "papers/10-compression-foundations/GistTokens_NeurIPS2023.pdf"
fetch "https://arxiv.org/pdf/2305.14788" \
      "papers/10-compression-foundations/AutoCompressor_EMNLP2023.pdf"
fetch "https://arxiv.org/pdf/2310.06201" \
      "papers/10-compression-foundations/SelectiveContext_EMNLP2023.pdf"

echo "===== 十一、模型路由与选型 ====="
fetch "https://arxiv.org/pdf/2406.18665" \
      "papers/11-model-routing/RouteLLM_ICLR2025.pdf"
fetch "https://arxiv.org/pdf/2305.05176" \
      "papers/11-model-routing/FrugalGPT_TMLR2024.pdf"
fetch "https://arxiv.org/pdf/2404.14618" \
      "papers/11-model-routing/HybridLLM_ICLR2024.pdf"
fetch "https://arxiv.org/pdf/2403.12031" \
      "papers/11-model-routing/RouterBench_2024.pdf"
fetch "https://arxiv.org/pdf/2406.04692" \
      "papers/11-model-routing/MixtureOfAgents_ICLR2025.pdf"

echo "===== 十二、Agent 记忆与主动上下文管理 ====="
fetch "https://arxiv.org/pdf/2304.03442" \
      "papers/12-agent-memory-frontier/GenerativeAgents_UIST2023.pdf"
fetch "https://arxiv.org/pdf/2303.11366" \
      "papers/12-agent-memory-frontier/Reflexion_NeurIPS2023.pdf"
fetch "https://arxiv.org/pdf/2405.14831" \
      "papers/12-agent-memory-frontier/HippoRAG_NeurIPS2024.pdf"
fetch "https://arxiv.org/pdf/2410.10813" \
      "papers/12-agent-memory-frontier/LongMemEval_ICLR2025.pdf"
fetch "https://arxiv.org/pdf/2308.10144" \
      "papers/12-agent-memory-frontier/ExpeL_AAAI2024.pdf"
fetch "https://arxiv.org/pdf/2305.16291" \
      "papers/12-agent-memory-frontier/Voyager_TMLR2024.pdf"
fetch "https://arxiv.org/pdf/2510.04618" \
      "papers/12-agent-memory-frontier/ACE_AgenticContextEngineering_ICLR2026.pdf"
fetch "https://arxiv.org/pdf/2508.04664" \
      "papers/12-agent-memory-frontier/Sculptor_ActiveContextManagement_ICLR2026.pdf"
fetch "https://arxiv.org/pdf/2508.13171" \
      "papers/12-agent-memory-frontier/CognitiveWorkspace_2025.pdf"

echo "===== 十三、Active Inference 理论奠基 ====="
fetch "https://arxiv.org/pdf/2002.12636" \
      "papers/13-active-inference-foundations/RLthroughActiveInference_ICLR2020.pdf"
fetch "https://arxiv.org/pdf/2001.07203" \
      "papers/13-active-inference-foundations/DaCosta_DiscreteStateSpaces_JMP2020.pdf"
fetch "https://arxiv.org/pdf/2006.04176" \
      "papers/13-active-inference-foundations/Fountas_DeepAIF_MonteCarlo_NeurIPS2020.pdf"
fetch "https://arxiv.org/pdf/2004.08128" \
      "papers/13-active-inference-foundations/Millidge_WhenceTheEFE_2021.pdf"
fetch "https://arxiv.org/pdf/2201.03904" \
      "papers/13-active-inference-foundations/pymdp_JOSS2022.pdf"
fetch "https://arxiv.org/pdf/2407.20292" \
      "papers/13-active-inference-foundations/Friston_FromPixelsToPlanning_2024.pdf"

echo "===== 十四、结构化长期记忆（图/认知地图）证据链 ====="
fetch "https://arxiv.org/pdf/2404.16130" \
      "papers/14-graph-memory-theory/GraphRAG_LocalToGlobal_2024.pdf"
fetch "https://arxiv.org/pdf/2502.14802" \
      "papers/14-graph-memory-theory/HippoRAG2_ICML2025.pdf"
fetch "https://arxiv.org/pdf/2502.12110" \
      "papers/14-graph-memory-theory/AMEM_Zettelkasten_NeurIPS2025.pdf"
fetch "https://arxiv.org/pdf/2501.13956" \
      "papers/14-graph-memory-theory/Zep_TemporalKGMemory_2025.pdf"
fetch "https://arxiv.org/pdf/2410.08815" \
      "papers/14-graph-memory-theory/StructRAG_HybridStructure_ICLR2025.pdf"
fetch "https://arxiv.org/pdf/2501.00309" \
      "papers/14-graph-memory-theory/GraphRAG_Survey_2025.pdf"
fetch "https://arxiv.org/pdf/2401.18059" \
      "papers/14-graph-memory-theory/RAPTOR_TreeOrganized_ICLR2024.pdf"
fetch "https://arxiv.org/pdf/2410.05779" \
      "papers/14-graph-memory-theory/LightRAG_DualLevelRetrieval_2024.pdf"
# 以下 4 篇为期刊论文，只有开放获取源可用（付费墙杂志需手动获取）
fetch "https://ora.ox.ac.uk/objects/uuid:777cc417-0741-4329-9c55-7909ce426bf8/files/m83dbcaffc6bcb85c3a23439b7891c13d" \
      "papers/14-graph-memory-theory/Constantinescu_GridlikeCode_Science2016.pdf"
fetch "https://www.nature.com/articles/s41467-021-22559-5.pdf" \
      "papers/14-graph-memory-theory/George_CloneStructuredGraph_NatCommun2021.pdf"
fetch "https://www.mitpressjournals.org/doi/pdf/10.1162/NETN_a_00018" \
      "papers/14-graph-memory-theory/Friston_GraphicalBrain_NetNeuro2017.pdf"
fetch "https://cdn.elifesciences.org/articles/17086/elife-17086-v1.pdf" \
      "papers/14-graph-memory-theory/Garvert_AbstractRelationalMap_eLife2017.pdf"

# 另有 4 篇奠基理论受付费墙限制，仅登记 DOI（不计入 PDF 数）：
#   Whittington et al. 2020 Cell          doi:10.1016/j.cell.2020.10.024
#   Behrens et al. 2018 Neuron             doi:10.1016/j.neuron.2018.10.002
#   Kumaran et al. 2016 Trends Cogn Sci   doi:10.1016/j.tics.2016.05.004
#   Schapiro et al. 2013 Nat Neurosci      doi:10.1038/nn.3331

echo "===== 汇总 ====="
find papers -name "*.pdf" -type f | sort | while read -r f; do
  printf "%-70s %s\n" "$f" "$(du -h "$f" | cut -f1)"
done
echo "共 $(find papers -name '*.pdf' -type f | wc -l | tr -d ' ') 个 PDF"
