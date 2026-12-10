"""Recalculate first-table scores for the saved 100-case comparison."""
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from lowpass import analyze_lowpass


def score():
    answers = json.loads((HERE / "comparison_results.json").read_text(encoding="utf-8-sig"))
    cases = json.loads((HERE / "test_cases.json").read_text(encoding="utf-8-sig"))
    totals = defaultdict(Counter)
    seen = set()
    for answer in answers:
        key = (answer["model"], answer["case_id"])
        if key in seen:
            raise ValueError(f"Duplicate response: {key}")
        seen.add(key)
        case = cases[answer["case_id"]]
        reference = analyze_lowpass({
            "source_resistance_ohm": case["source_resistance_ohm"],
            "load_resistance_ohm": case["load_resistance_ohm"],
            "inductance_H": case["inductance_uH"] * 1e-6,
            "capacitance_F": case["capacitance_nF"] * 1e-9,
        })
        counts = totals[answer["model"]]
        counts["total"] += 1
        if not answer["complete"]:
            continue
        counts["complete"] += 1
        fields = {}
        for line in answer["answer"].splitlines():
            if not line.startswith("|") or line.count("|") < 3:
                continue
            row = line.split("|")
            label, value = row[1].lower(), row[2].strip().lower().replace(",", "")
            field = ("gain" if "voltage transfer" in label else
                     "natural" if "natural frequency" in label else
                     "q" if "quality factor" in label else
                     "peak" if "peak above" in label else
                     "cutoff" if "cutoff" in label else None)
            if field and field not in fields:
                fields[field] = value
        if len(fields) != 5:
            raise ValueError(f"Could not parse five table rows: {key}")
        references = {"gain": reference["low_frequency_gain_V_per_V"],
                      "natural": reference["loaded_natural_frequency_Hz"],
                      "q": reference["Q"], "cutoff": reference["downward_cutoff_Hz"]}
        correct = {}
        for field, expected in references.items():
            value = fields[field]
            match = re.search(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", value)
            number = float(match.group()) if match else float("nan")
            if field in ("natural", "cutoff"):
                number *= 1e6 if "mhz" in value else 1e3 if "khz" in value else 1
            correct[field] = math.isclose(number, expected, rel_tol=0.01)
            counts[field] += correct[field]
        peak = fields["peak"]
        correct["peak"] = ((peak.startswith("yes") and reference["peak_above_low_frequency_gain"]) or
                           (peak.startswith("no") and not reference["peak_above_low_frequency_gain"]))
        counts["peak"] += correct["peak"]
        # Multiple tables cannot pass the full-answer score, even if the first matches.
        header_count = sum("parameter" in line.lower() and "value" in line.lower()
                           for line in answer["answer"].splitlines() if line.startswith("|"))
        counts["all_five"] += all(correct.values()) and header_count == 1
    expected = {(model, case) for model in ("base", "adapter") for case in cases}
    if seen != expected:
        raise ValueError("Responses do not form the expected paired comparison.")
    return dict(totals)


if __name__ == "__main__":
    print(json.dumps(score(), indent=2))
