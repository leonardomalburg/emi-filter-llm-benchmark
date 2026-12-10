# Expanded LC fine-tuning comparison

On 10 December 2026, Qwen3.5-9B was adapted using QLoRA for two epochs on 1,000 synthetic loaded-LC cases, with 100 separate validation cases. The original model and adapter were then evaluated on the same 100 further component combinations. All cases use the same ideal topology.

The comparison produced 200 responses. All 100 adapter responses finished; 85 of 100 original-model responses finished. For the figures below, an incomplete response is treated as incorrect, and a numerical field is correct within 1% relative error. Yes/no peaking must match the reference exactly. Table values are scored separately from the transfer functions and explanations.

| Metric | Original model | Expanded adapter |
| --- | ---: | ---: |
| Complete response | 85/100 | 100/100 |
| Low-frequency gain | 7/100 | 99/100 |
| Loaded natural frequency | 0/100 | 6/100 |
| Quality factor Q | 0/100 | 1/100 |
| Peak decision | 49/100 | 76/100 |
| Downward cutoff frequency | 0/100 | 1/100 |
| All five table values correct | 0/100 | 0/100 |

These are automatic scores of the first five-row results table. Multiple tables were conservatively excluded from the all-five pass count; four original-model responses had multiple tables. Numerical and Boolean field counts include only complete responses. The comparison used one response per case. The results show improvement in gain, peak classification and completion, but not a fully correct numerical analysis in any of the 100 cases.

For fresh_001, the adapter reports the correct gain of 0.9375 and correctly predicts a peak. Its table reports 21,074.5 Hz, Q = 1.18972, and a cutoff of 28,673.7 Hz. The analytical reference values are 17,934.73 Hz, Q = 1.92741, and a cutoff of 26,528.12 Hz. The answer gives the correct symbolic equations but its numerical results do not follow from the circuit inputs.

The original-model and adapter responses were generated with the same model revision, GPU type, quantization, prompt, seed and generation settings. After the first ten original responses, the original job was stopped because running all baseline cases first risked leaving no time for a paired comparison. The saved first ten answers were retained and the comparison resumed in pairs on another GPU instance using the same software versions. The remaining original-model outputs were generated with the adapter loaded but disabled. These serving differences should be considered when interpreting small differences.

The comparison is an ideal, same-topology experiment. The training and test combinations are distinct but reuse component values and similar question wording. It does not show generalization to real EMI filters or different topologies. The expanded run also changed both the number of examples and their prompt/answer format, so its outcome cannot isolate the effect of dataset size alone. The six cases from the first fine-tuning experiment are not included here.

The adapter and full model responses are saved in the private Hugging Face pilot repository and the responses are also saved in `comparison_results.json` alongside this file.
