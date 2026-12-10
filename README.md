# Loaded LC filter: evaluating language-model answers

This work in progress explores how a language model handles a simple engineering problem: the frequency response of an ideal, loaded LC low-pass filter. The circuit has a source resistance and series inductor feeding a capacitor in parallel with a resistive load. The answers are checked against an analytical reference and an independent numerical check.

The aim is to compare the model on its own with retrieved reference notes, a Python analytical solver and a small fine-tuned adapter. This is a narrow test of one circuit topology, not a practical EMI filter design tool.

## Results so far

- In an earlier six-case experiment, the original model produced no fully correct tables on its own or with RAG. The analytical workflow produced six correct tables; RAG plus the solver produced five on the first attempt. These scores measure the five requested table entries, not the correctness of the explanations. See [the six-case review](RESULTS.md).
- In a separate 100-case experiment, the fine-tuned model produced the correct low-frequency gain in 99 cases, compared with seven for the original model. Neither produced all five correct values in any case. Frequency and Q were particularly weak. See [the fine-tuning results](fine_tuning/expanded/RESULTS.md).
- A later paired comparison used four previously inspected cases across both models, with and without RAG and the solver. No answer passed all five table checks. The solver-assisted attempts failed during input extraction, before reaching the solver. See [the paired comparison](fine_tuning/RAG_COMPARISON.md).

For context, the larger base-versus-adapter comparison produced the following
field scores. An incomplete response counts as incorrect. The table evaluates
the numerical results and peak decision; it does not score explanations.

| Result | Base model | Fine-tuned model |
| --- | ---: | ---: |
| Completed responses | 85/100 | 100/100 |
| Low-frequency gain | 7/100 | 99/100 |
| Loaded natural frequency | 0/100 | 6/100 |
| Quality factor Q | 0/100 | 1/100 |
| Peak decision | 49/100 | 76/100 |
| Downward cutoff frequency | 0/100 | 1/100 |
| All five values correct | 0/100 | 0/100 |

**These are separate experiments.** The six-case runs used hosted inference; the 100-case comparison used a GPU with a quantized model and an adapter. Their scores cannot be used to rank RAG, the solver and fine-tuning against each other. The later paired comparison used a shared setup, but only four development cases and one attempt per condition.

The 100-case examples use new component combinations but the same ideal topology and similar wording. In the first ten base-model answers the adapter was not loaded, whereas subsequent base answers were generated with the adapter loaded but disabled. These details limit the conclusions.

## Check the reference and scores

The scripts below use the Python standard library and run without a model or network connection:

```powershell
python verify_reference.py
python verify_reference.py --case-file test_cases.json
python fine_tuning/expanded/score_results.py
```

The first two commands compare the analytical equations against independent circuit state equations and numerical complex-impedance calculations for both sets of six development cases. The final command reproduces the saved 100-case table scores. Table scoring uses a 1% relative tolerance for numeric values, requires the correct peak decision, and treats incomplete answers as failures. Explanations and equations require a separate review.

## Run the original hosted workflow

Set `HF_TOKEN` or use a Hugging Face login. These commands use the DeepInfra inference provider and may incur charges:

```powershell
python benchmark.py check
python benchmark.py raw --case lc_001
python benchmark.py rag --case lc_001
python benchmark.py analytical-units --case lc_001
python benchmark.py rag-analytical --case lc_001
```

The original cases are in [evaluation_cases.json](evaluation_cases.json), and the saved responses are in [benchmark_answers.json](benchmark_answers.json). Retrieval uses TF-IDF and cosine similarity on the Markdown notes in [knowledge](knowledge/). The solver workflow first asks the model to extract the component values and units, then uses Python to calculate the results.

## Project files

- [lowpass.py](lowpass.py) implements the analytical circuit reference.
- [benchmark.py](benchmark.py) runs the original hosted model workflows.
- [knowledge](knowledge/) contains the original retrieval notes; [knowledge_improved](knowledge_improved/) contains the later focused note.
- [fine_tuning](fine_tuning/) contains the synthetic datasets, training scripts, recorded model answers and experiment reports.

The trained adapters are currently stored in a private Hugging Face repository,
not in this project. The scripts and training data are included, but running
the saved-adapter comparison requires access to the adapters or a new training
run. The cloud comparison scripts also refer to the author's private repository
and would need configuration changes for another account.

## Scope and next steps

The model assumes ideal components and constant resistive terminations. The results do not measure real EMI attenuation, insertion loss or the effects of parasitics and layout. The focused reference in [knowledge_improved](knowledge_improved/) was tested on four development cases; it did not make the numerical answers reliable. Further work could improve input extraction and evaluate a fresh, broader set of cases.
