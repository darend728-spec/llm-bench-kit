# LLM Bench Kit — Sample Evaluation Report

**Generated**: 2026-05-15 14:30 UTC
**Runner**: LLM Bench Kit v0.2.0
**Total cases**: 600 (200 per category × 3 categories)

---

## Executive Summary

Comprehensive benchmark comparing 5 models across code generation, reasoning, and tool-use capabilities. Claude Opus 4 leads overall with 91.4%, while MiMo-V2.5-Pro shows the best cost-effectiveness ratio at 82.6% accuracy with significantly lower token costs.

## Overall Rankings

| Rank | Model | Code Gen | Reasoning | Tool Use | Overall | Tokens Used |
|------|-------|----------|-----------|----------|---------|-------------|
| 1 | Claude Opus 4 | 91.2% | 94.7% | 88.3% | **91.4%** | 5.8M |
| 2 | Claude Sonnet 4 | 88.6% | 90.1% | 85.2% | **88.0%** | 2.4M |
| 3 | GPT-4o | 85.3% | 87.4% | 83.8% | **85.5%** | 2.1M |
| 4 | MiMo-V2.5-Pro | 82.7% | 85.9% | 79.1% | **82.6%** | 1.5M |
| 5 | DeepSeek-V3 | 79.4% | 83.2% | 75.6% | **79.4%** | 1.8M |

## Cost-Effectiveness (Accuracy per 1M tokens)

MiMo-V2.5-Pro achieves 55.1 points per million tokens — the best ratio in the lineup.

| Model | Overall | Tokens (M) | Score/M tokens |
|-------|---------|------------|----------------|
| MiMo-V2.5-Pro | 82.6% | 1.5 | **55.1** |
| GPT-4o | 85.5% | 2.1 | 40.7 |
| Claude Sonnet 4 | 88.0% | 2.4 | 36.7 |
| DeepSeek-V3 | 79.4% | 1.8 | 44.1 |
| Claude Opus 4 | 91.4% | 5.8 | 15.8 |

## Category Details

### Code Generation

Opus 4 excels at multi-file refactoring (94%) and bug fixing (93%). MiMo-V2.5-Pro is competitive on single-function generation (87%) but drops on complex refactoring tasks (78%).

### Reasoning

Opus 4 dominates reasoning with 94.7%, particularly strong on 10+ step chain-of-thought problems (96%). MiMo-V2.5-Pro performs well on architecture trade-off analysis (88%) but weaker on mathematical proofs (81%).

### Tool Use

All models show room for improvement on tool use. Haiku 4 surprisingly outperforms larger models on single-tool invocation (86%) but struggles with multi-tool orchestration (73%).

## Recommendations

1. **Production coding**: Claude Sonnet 4 — best balance of speed, accuracy, and cost
2. **Complex reasoning**: Claude Opus 4 — worth the premium for critical decisions
3. **High-volume automation**: MiMo-V2.5-Pro — best token efficiency
4. **Budget-constrained**: MiMo-V2.5-Flash — acceptable accuracy at fraction of cost

## Token Consumption Summary

Total tokens consumed across this benchmark run: **13.6M tokens**
