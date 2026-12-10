# Paired RAG and solver comparison

On 10 December 2026, the original Qwen3.5-9B model and the expanded adapter
were tested on the same four development cases (`test_001` to `test_004`).
Each model was tested without assistance, with the original retrieval corpus,
with a concise revised reference, with the analytical solver, and with each
retrieval corpus combined with the solver: 48 attempts in total. The cases
were previously used during development and are not an untouched test set.

The model revision, GPU, 4-bit quantization, prompt, temperature (0.2), seed
(42), and 768-token output limit were the same across this comparison. The
base model used the same loaded model with the adapter disabled. Each
condition has one attempt per case; these results are exploratory and do not
measure variability between runs. The shorter output limit and different GPU
setup mean results should not be pooled with the earlier experiments.

## First-attempt results

| Condition | Base: complete responses | Adapter: complete responses | All five values correct |
| --- | ---: | ---: | ---: |
| Model alone | 4/4 | 4/4 | 0/8 |
| Original RAG | 1/4 | 3/4 | 0/8 |
| Revised RAG | 4/4 | 4/4 | 0/8 |
| Solver | 0/4 | 0/4 | 0/8 |
| Original RAG + solver | 0/4 | 0/4 | 0/8 |
| Revised RAG + solver | 0/4 | 0/4 | 0/8 |

An answer counts as correct only if it finishes, its four numerical values
are within 1% of the reference, and its peak decision is correct. The table
does not score explanations. The four incomplete original-RAG answers reached
the output limit. All 24 solver-assisted attempts failed at the model's JSON
input-extraction step, before the solver was called. The extraction request
was identical within each model and case across the three solver conditions,
and the same seed was reset for every request. These are repeated workflow
failures, not 24 independent trials. They do not demonstrate that the solver
itself is wrong. The extraction prompt includes the original request for a
results table as well as a request for JSON; that competing instruction is a
plausible contributor and should be tested separately.

Among the completed model-only and RAG responses, no table had all five values
correct. The revised reference improved completion compared with the original
RAG in this small sample, but did not make the numerical analysis reliable.

## Examples from the saved responses

- For `test_001`, the adapter with revised RAG gave the correct symbolic
  equations and gain (0.941176), but its natural frequency was 102,596 Hz and
  Q was 1.31029. The independently checked values are 51,367.04 Hz and 1.94603.
- For `test_004`, the adapter with original RAG reported 56.29 kHz, Q = 0.9218,
  and a cutoff of 68.77 kHz. These are the values in the retrieved reference's
  worked example, not the values for `test_004`. The explanation also reused
  that example's coefficients. This suggests contamination from the example.
- For `test_001`, the base model with revised RAG reproduced the correct
  symbolic transfer function, but its numerical substitutions and conclusion
  were incorrect. Correct equations alone did not guarantee a correct answer.

The revised note is a task-focused candidate, not an independently proven
improvement. The original corpus supplied up to three whole documents; the
revised corpus supplied one concise note. This comparison therefore changes
both the content and quantity of retrieved material.

## Reproduce the review

The full prompts, retrieved documents, output text, extraction failures and
generation metadata are saved in [rag_comparison_results.json](rag_comparison_results.json).
Review the first result tables with:

```powershell
python fine_tuning/score_rag_comparison.py fine_tuning/rag_comparison_results.json
```

The script flags missing rows; table parsing and explanations need manual
inspection. The four references were also checked using the state equations
and numerical impedance calculation. The following command checks all six
cases in the file, including the four used in this comparison:

```powershell
python verify_reference.py --case-file test_cases.json
```

The Hugging Face L4 job completed in approximately 26 minutes from creation
to completion, corresponding to about $0.35 at the listed $0.013333/minute
rate; the actual bill may differ. No additional fine-tuning was performed.
