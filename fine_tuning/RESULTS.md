# First fine-tuning comparison

On 10 December 2026, Qwen3.5-9B was adapted using QLoRA for two epochs on 96 synthetic loaded-LC examples. The 24 validation examples were separate. We then asked the same six new circuit questions to the base model and the adapter in the same 4-bit GPU environment, using the same prompt and generation settings.

All 12 responses completed. A table passes if all four numerical results are within 1% relative error and the peaking decision is correct. The base model passed 0 of 6 tables, and the adapted model passed 0 of 6. On individual fields the base model had 3 of 30 correct, while the adapted model had 2 of 30. These numbers reflect a single response per case and are not estimates of general model reliability.

| Case | Base correct fields | Adapter correct fields |
| --- | ---: | ---: |
| test_001 | 0/5 | 0/5 |
| test_002 | 1/5 | 1/5 |
| test_003 | 1/5 | 0/5 |
| test_004 | 1/5 | 1/5 |
| test_005 | 0/5 | 0/5 |
| test_006 | 0/5 | 0/5 |

For example, test_001 has a calculated gain of 0.9412, natural frequency of 51.37 kHz, Q of 1.946, a peak, and cutoff of 76.05 kHz. The adapter reported 0.882, 1.92 MHz, Q = 0.484, no peak, and a 1.55 MHz cutoff. Its transfer function was also incorrect. A complete answer is not necessarily a correct answer.

The training examples all use a single ideal topology and a repeated question and answer format. The six cases have different component combinations but the same topology. This initial pilot did not improve performance on this set. Possible contributors include the small, repetitive dataset and limited training; these are hypotheses, not established causes. Adding verified examples, including those checked with ngspice, is a possible next experiment, but needs a separate evaluation plan.

The saved adapter and model outputs are available in the private Hugging Face pilot repository. The detailed responses are in `comparison_results.json`. The separate earlier DeepInfra runs used different serving infrastructure and are not included in this controlled comparison.
