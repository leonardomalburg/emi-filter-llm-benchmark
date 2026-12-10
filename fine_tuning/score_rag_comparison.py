"""Summarize saved RAG comparison tables; inspect unparsed rows manually."""
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lowpass import analyze_lowpass


def reference(case):
    return analyze_lowpass({
        "source_resistance_ohm": case["source_resistance_ohm"],
        "load_resistance_ohm": case["load_resistance_ohm"],
        "inductance_H": case["inductance_uH"] * 1e-6,
        "capacitance_F": case["capacitance_nF"] * 1e-9,
    })


def table_score(answer, ref):
    rows = {}
    for line in answer.splitlines():
        if not line.strip().startswith("|") or line.count("|") < 3:
            continue
        parts = line.split("|")
        label = parts[1].lower()
        field = ("gain" if "voltage transfer" in label or "low-frequency transfer" in label or "low-frequency gain" in label or
                 "low-frequency voltage gain" in label else
                 "natural" if "natural frequency" in label else
                 "q" if "quality factor" in label else
                 "peak" if "peak" in label else
                 "cutoff" if "cutoff" in label else None)
        if field and field not in rows:
            rows[field] = parts[2].strip()
    values = {"gain": ref["low_frequency_gain_V_per_V"],
              "natural": ref["loaded_natural_frequency_Hz"], "q": ref["Q"],
              "cutoff": ref["downward_cutoff_Hz"]}
    correct = {}
    for field, expected in values.items():
        raw = rows.get(field, "").lower().replace(",", "")
        match = re.search(r"[-+]?(?:\d*\.\d+|\d+)(?:e[-+]?\d+)?", raw)
        if not match:
            correct[field] = None
            continue
        value = float(match.group())
        if field in ("natural", "cutoff"):
            value *= 1e6 if "mhz" in raw else 1e3 if "khz" in raw else 1
        correct[field] = math.isclose(value, expected, rel_tol=0.01)
    peak = rows.get("peak", "").lower().strip(" $*")
    correct["peak"] = ((peak.startswith("yes") == ref["peak_above_low_frequency_gain"])
                       if peak.startswith(("yes", "no")) else None)
    return {"correct": correct, "rows": rows}


def main(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    grouped = defaultdict(list)
    for record in data["responses"]:
        item = {"case_id": record["case_id"], "status": record["status"]}
        if record["status"] == "ok":
            item.update(table_score(record["answer"], reference(record["case_inputs"])))
        else:
            item["error"] = record.get("error")
        grouped[(record["model"], record["condition"])].append(item)
    for (model, condition), entries in sorted(grouped.items()):
        print(f"\n{model} / {condition}:")
        for item in entries:
            print(json.dumps(item, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python fine_tuning/score_rag_comparison.py RESULTS.json")
    main(sys.argv[1])
