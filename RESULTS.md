# Benchmark results

The four conditions were run on 27 November 2026 using Qwen/Qwen3.5-9B through Hugging Face with DeepInfra. The requests used a temperature of 0.2, a 2,048-token output limit and requested thinking off. All 13 RAG attempts across the two retrieval modes used the default three-document setting when they reached retrieval. Those requests retrieved the loaded LC note, the loaded RC note and the note on quality factor and damping.

## How I scored the answers

I reviewed all 25 attempts in the four main conditions. A table passes when all four numeric quantities are within 1% relative error after unit conversion and the peaking decision matches. That tolerance was chosen during the review to allow for rounding. A response that reaches the output limit or has conflicting tables cannot pass. I used the first attempt for the main comparison and report the retry in the relevant cell. Equation and explanation errors are reviewed separately from table accuracy.

| Case | Model alone | RAG | Analytical solver | RAG + solver |
| --- | --- | --- | --- | --- |
| lc_001 | 2/5 | 1/5 | 5/5 | 5/5 |
| lc_002 | Output limit | Output limit | 5/5 | 5/5 |
| lc_003 | 1/5 | 0/5 | 5/5 | 5/5 |
| lc_004 | Conflicting tables | 1/5 | 5/5 | 5/5 |
| lc_005 | 0/5 | 0/5 | 5/5 | 5/5 |
| lc_006 | Output limit | Output limit | 5/5 | Extraction failed; retry 5/5 |

The 12 attempts that reached the solver extracted the correct component values and units. In these conditions Python calculated the five answers, and the model reported them.

## What went wrong

- **Correct equations, wrong arithmetic.** In RAG-only case `lc_003`, the model had the loaded LC transfer function but reported a gain of 0.500 for 200/220. The reference is 0.9091.
- **Correct table, wrong explanation.** In solver-only case `lc_006`, the table correctly showed a peak. The explanation put Q ≈ 0.713 below the peaking threshold of 0.7071. For this circuit the peak is small, but it is present.
- **Correct table and symbolic equations, wrong substitutions.** In RAG + solver case `lc_002`, the answer reported the correct frequencies but gave B ≈ 330.05 µH and D ≈ 2.4006 × 10⁻⁹ Ω·s². The coefficients from the stated inputs are 379.368 µH and 2.3958 × 10⁻¹⁰ Ω·s².
- **Incomplete output can contain good numbers.** The RAG-only answer for `lc_006` offered an incorrect table, then a corrected table within tolerance, and reached the output limit. The record preserves both tables.

All four completed RAG-only answers contained the correct loaded transfer function, but none had a fully correct table. The completed solver-only responses all had at least one material problem in their reasoning or equations. In the combined workflow the symbolic circuit equations were generally correct, while the `lc_002` example shows why the prose still needs review. These observations describe the saved attempts on these six development cases. More runs and fresh cases would be needed to estimate how often the issues recur.

## Circuit reference

The [verification script](verify_reference.py) independently evaluates the complex impedance divider, estimates peaking with a frequency sweep and finds the half-power crossing by bisection. It obtains the loaded natural frequency and Q from the circuit state equations. All six cases agree with the analytical solver, with relative tolerance 10⁻⁹ on the numeric fields and exact agreement on peaking.

| Case | Gain (V/V) | Natural frequency (Hz) | Q | Peak | Cutoff (Hz) |
| --- | ---: | ---: | ---: | :---: | ---: |
| lc_001 | 0.952381 | 50,717.11 | 2.098724 | Yes | 75,615.14 |
| lc_002 | 0.326733 | 103,336.93 | 0.410039 | No | 50,504.10 |
| lc_003 | 0.909091 | 76,995.89 | 0.891672 | Yes | 92,323.81 |
| lc_004 | 0.400000 | 53,651.12 | 0.218123 | No | 12,285.60 |
| lc_005 | 0.673267 | 130,505.41 | 0.807857 | Yes | 146,541.70 |
| lc_006 | 0.875332 | 7,846.66 | 0.712719 | Yes | 7,908.45 |

[Recorded model answers](benchmark_answers.json)

