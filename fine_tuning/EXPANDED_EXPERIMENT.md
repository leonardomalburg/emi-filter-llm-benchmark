# Expanded LC experiment

This experiment investigates whether a larger set of checked examples changes Qwen3.5-9B's performance on the ideal loaded LC task. It keeps the original pilot and its results intact.

## Cases and checks

The generator proposes 1,200 distinct component combinations, excludes the earlier pilot, development and six-case test tuples, and checks the analytical response with ngspice at selected frequencies. It checks the gain near DC, at the calculated natural frequency, at the calculated half-power cutoff, and at the predicted peak when present. The numerical labels and peak condition are calculated analytically, not fitted by ngspice. These checks cover one ideal circuit topology and do not validate real-world EMI performance.

`prepare_expanded.py` uses a fixed random seed to split the new circuits into 1,000 training, 100 validation and 100 fresh test cases. Each split has equal numbers with and without a predicted peak. Component combinations are distinct across the splits, although individual values and topology are shared. Half of the training and validation prompts use the original benchmark wording, so the test measures new numerical combinations, not generalization to unseen wording or circuit topology.

## Comparison

Train a new adapter from the same original Qwen3.5-9B revision. Ask the base model and new adapter the same questions in the same 4-bit environment using matching generation settings. Record complete and incomplete responses. Check the four numerical fields against the reference at a 1% relative tolerance and check the yes/no peak decision. Report each field and the fraction of cases with all five answers correct. Review transfer functions, assumptions, contradictions and explanations separately.

The earlier six test cases have already been inspected and can be used as a development or retention check. The new 100 test cases stay out of training and validation. Report that this is a small, synthetic, same-topology experiment, with one response per case unless the run explicitly records additional repeats.

Training uses the same QLoRA settings as the first pilot, while the number, wording and answer format of examples change. The comparison can show the effect of this combined change but cannot attribute an improvement or decline to one of these changes individually.
