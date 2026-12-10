# Fine-tuning experiment

The goal is to compare the original Qwen3.5-9B model with a LoRA adapter on six new loaded LC cases. The training data contains 96 examples and the validation set has 24. Both are synthetic and use one ideal circuit topology.

## Test protocol

- The six cases in `test_cases.json` are separate from the training and validation examples and the earlier six development cases. They are new component combinations, not a new circuit topology.
- Ask both versions the same question from `benchmark.py` in raw mode, with no retrieved notes or solver output. Use the same model revision, chat template, thinking setting, temperature, output limit and inference environment where feasible. Record any differences.
- Record one first attempt per case and preserve incomplete responses and failures. Review all five requested quantities. A numerical value passes within 1% relative error after unit conversion; the peak decision must match exactly. A complete answer passes when all five are correct and its tables do not conflict.
- Review equations, assumptions and physical explanations separately. Do not select a retry as the first result. Report the small sample and any setup differences when interpreting results.
- The previous hosted DeepInfra baseline uses a different serving environment from a locally loaded adapter. For a controlled comparison, run both the unmodified model and the adapter in the same GPU environment after training, using the same prompt and generation settings. The hosted runs are supplementary.

## Data

The 120 pilot cases were independently checked against the complex-impedance reference and their exact component tuples do not overlap the six new test cases. The original generator predates `test_cases.json`; if regenerating or expanding training data, explicitly exclude all test tuples and repeat the independent check. Keep the final test cases out of training and validation.

The data presents direct numerical answers and a narrow, repeated explanation. It is an initial experiment rather than a broad assessment of EMI-filter design or tool use. The original baseline and fine-tuned model must be compared even if fine-tuning does not improve the score.
