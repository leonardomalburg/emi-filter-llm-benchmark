# Loaded LC filter benchmark

How well does Qwen3.5-9B analyse a loaded LC low-pass filter? I ran six circuit cases with the model alone, with retrieved engineering notes, with a Python solver, and with both. The solver gave the model reliable numbers to report after successful input extraction. The explanations still needed an engineering check.

The circuit has a source resistance and series inductor feeding a capacitor in parallel with a resistive load. Each task asks for the low-frequency voltage gain relative to the open-circuit source, the loaded natural frequency, the quality factor, whether the magnitude peaks above its low-frequency level, and the downward cutoff at the low-frequency gain divided by √2.

| Condition | What the workflow does | Correct tables on first attempt |
| --- | --- | ---: |
| Model alone | The model works from the circuit description. | 0/6 |
| RAG | The model receives relevant local notes and does the calculation. | 0/6 |
| Analytical solver | The model extracts values and units. Python converts them to SI and solves the circuit. The model reports and explains the result. | 6/6 |
| RAG + analytical solver | The model receives both the solver output and retrieved notes when it writes the answer. | 5/6 |

The sixth RAG + solver case passed on a retry after the first extraction returned strings in place of JSON numbers. See [the results](RESULTS.md) for per-case scores, example errors and the reference values. [The recorded answers](benchmark_answers.json) include the failed attempt and the responses that reached the output limit.

## Run locally

The scripts use the Python standard library. The reference check runs offline. It compares the analytical solver against circuit state equations and a numerical check using complex impedances.

```powershell
python verify_reference.py
```


To run the model, use a Hugging Face login or set `HF_TOKEN` in your environment. The runner routes requests to DeepInfra and may use inference credits.

```powershell
python benchmark.py check
python benchmark.py raw --case lc_001
python benchmark.py rag --case lc_001
python benchmark.py analytical-units --case lc_001
python benchmark.py rag-analytical --case lc_001
```


Use `lc_001` through `lc_006` from [evaluation_cases.json](evaluation_cases.json). New run traces are saved in `runs/`. Retrieval augmented generation (RAG) uses TF-IDF and cosine similarity to rank the Markdown notes in [knowledge/](knowledge/). By default the runner retrieves up to three notes.

## Scope

The benchmark covers six development cases, one ideal topology and one hosted model. The circuit uses ideal components and constant resistive terminations. The runs evaluate voltage transfer for that circuit. They provide no measurement of real filter performance or insertion loss. A future fine-tuning experiment would need fresh cases and the same scoring rules for the base and tuned models.

