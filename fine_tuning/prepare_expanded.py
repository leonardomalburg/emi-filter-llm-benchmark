"""Split ngspice-checked circuits into training, validation and new test sets."""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmark import TASK
from lowpass import analyze_lowpass


def key(case):
    return tuple(case[field] for field in ("source_resistance_ohm", "load_resistance_ohm",
                                           "inductance_uH", "capacitance_nF"))


def output_record(row, index):
    c = row["circuit"]
    result = analyze_lowpass({
        "source_resistance_ohm": c["source_resistance_ohm"],
        "load_resistance_ohm": c["load_resistance_ohm"],
        "inductance_H": c["inductance_uH"] * 1e-6,
        "capacitance_F": c["capacitance_nF"] * 1e-9,
    })
    question = row["messages"][0]["content"]
    if index % 2:
        question = TASK.format(rs=c["source_resistance_ohm"], load=c["load_resistance_ohm"],
                               inductance=c["inductance_uH"], capacitance=c["capacitance_nF"])
    answer = (
        "| Parameter | Value |\n| --- | --- |\n"
        f"| Low-frequency voltage transfer | {result['low_frequency_gain_V_per_V']:.6g} V/V |\n"
        f"| Loaded natural frequency | {result['loaded_natural_frequency_Hz']:.6g} Hz |\n"
        f"| Quality factor Q | {result['Q']:.6g} |\n"
        f"| Peak above low-frequency level | {'Yes' if result['peak_above_low_frequency_gain'] else 'No'} |\n"
        f"| Downward cutoff frequency | {result['downward_cutoff_Hz']:.6g} Hz |\n\n"
        "With A = Rs + RL, B = L + Rs RL C and D = L RL C, "
        "H(s) = RL/(A + Bs + Ds^2). The gain is RL/A, "
        "fn = sqrt(A/D)/(2 pi), and Q = sqrt(A D)/B. "
        "A peak above the low-frequency gain occurs when Q > 1/sqrt(2). "
        "For a = 1 - 1/(2 Q^2), fc = fn sqrt(a + sqrt(a^2 + 1)). "
        "Components and the return conductor are ideal."
    )
    return {"messages": [{"role": "user", "content": question},
                         {"role": "assistant", "content": answer}]}


def main():
    root = Path(__file__).resolve().parent
    rows = [json.loads(line) for line in (root / "expanded_candidates.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(rows) != 1200 or len({key(row["circuit"]) for row in rows}) != 1200:
        raise ValueError("Expected 1,200 unique ngspice-checked cases.")
    groups = {True: [], False: []}
    for row in rows:
        c = row["circuit"]
        res = analyze_lowpass({"source_resistance_ohm": c["source_resistance_ohm"],
                               "load_resistance_ohm": c["load_resistance_ohm"],
                               "inductance_H": c["inductance_uH"] * 1e-6,
                               "capacitance_F": c["capacitance_nF"] * 1e-9})
        groups[res["peak_above_low_frequency_gain"]].append(row)
    if any(len(group) != 600 for group in groups.values()):
        raise ValueError("Expected 600 cases in each peak category.")
    rng = random.Random(20261211)
    for group in groups.values():
        rng.shuffle(group)
    splits = {}
    for name, start, end in (("test", 0, 50), ("validation", 50, 100), ("train", 100, 600)):
        split = groups[True][start:end] + groups[False][start:end]
        rng.shuffle(split)
        splits[name] = split
    output = root / "expanded"
    if output.exists():
        raise FileExistsError(f"{output} already exists")
    output.mkdir()
    for name in ("train", "validation"):
        data = [output_record(row, index) for index, row in enumerate(splits[name])]
        (output / f"{name}.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in data), encoding="utf-8")
    test = {f"fresh_{i:03d}": row["circuit"] for i, row in enumerate(splits["test"], 1)}
    (output / "test_cases.json").write_text(json.dumps(test, indent=2) + "\n", encoding="utf-8")
    print("Prepared 1,000 training, 100 validation and 100 fresh test cases.")


if __name__ == "__main__":
    main()
