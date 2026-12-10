# Loaded LC fine-tuning pilot data

This pilot contains 96 training and 24 validation examples of an ideal loaded
second-order LC low-pass filter. Each example pairs a question with a numerical
answer and equations. Within each split, half of the cases have a peak above
the low-frequency level. Component combinations are distinct across splits and
exclude the six current benchmark cases, the earlier 10-ohm and 50-ohm cases,
and the worked example in the knowledge base.

The examples are synthetic and were generated using `lowpass.py`. A separate
complex-impedance calculation checked the generated half-power cutoff values.
The examples share one topology and a narrow question style, so this dataset is
an initial experiment and is not evidence of general EMI-filter capability.
The model outputs numerical answers directly. Tool invocation and the use of
retrieved documents are not represented in these examples.

The current six benchmark cases have already been inspected during development.
Reserve a fresh, untouched test set before claiming independent generalization.
The validation split is for monitoring development; it is not the final test.
After fine-tuning, run the same baseline conditions and settings where possible,
and assess results, explanations, extraction failures, and incomplete responses.

## Files

- `train.jsonl` contains 96 training examples.
- `validation.jsonl` contains 24 validation examples.
- `generate_pilot.py` recreates them from the project solver using a fixed seed.

Each JSONL row has a `messages` array with a user message and an assistant
message. The pilot fine-tuning experiment and its results are described in
[EXPERIMENT.md](EXPERIMENT.md) and [RESULTS.md](RESULTS.md). A later experiment
used an expanded dataset; see [expanded/RESULTS.md](expanded/RESULTS.md).

To reproduce the data from the project root, run

```powershell
python fine_tuning\generate_pilot.py
```

## Additional ngspice-checked examples

`generate_spice_cases.py` generates more ideal loaded-LC questions with varied
component values. It excludes the existing development, pilot, and test tuples.
The analytical solver supplies the labels. For each new circuit ngspice checks
the gain near DC, at the natural frequency, at the calculated cutoff, and at
the predicted peak when present. These checks cover selected frequencies;
they do not independently establish every analytical formula or validate real
filter performance. Half of the examples have a peak.

For example, on Windows use the ngspice console executable:

```powershell
python fine_tuning\generate_spice_cases.py --ngspice 'C:\Tools\ngspice-47_64\Spice64\bin\ngspice_con.exe' --count 60
```

The generated file includes questions, answers, circuit values and simulation
checks. The script refuses to overwrite an existing output. The additional
examples are kept separate from the first fine-tuning experiment.
