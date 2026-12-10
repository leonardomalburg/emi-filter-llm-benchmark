"""Generate loaded LC questions and check their responses with ngspice."""
import argparse
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lowpass import analyze_lowpass

VALUES = {
    "source": [3.3, 4.7, 6.8, 8.2, 12, 18, 27, 39, 56, 82, 120, 180],
    "load": [22, 33, 39, 47, 56, 82, 120, 150, 180, 270, 390],
    "inductance": [22, 47, 68, 100, 150, 270, 560, 820, 1000],
    "capacitance": [15, 22, 33, 47, 68, 100, 150, 220, 330, 470, 680],
}


def known_cases():
    excluded = set()
    for name in ("evaluation_cases.json", "test_cases.json"):
        cases = json.loads((ROOT / name).read_text(encoding="utf-8-sig"))
        for case in cases.values():
            excluded.add(tuple(case[key] for key in (
                "source_resistance_ohm", "load_resistance_ohm", "inductance_uH", "capacitance_nF"
            )))
    # Also keep the existing pilot's training and validation examples separate.
    pattern = re.compile(r"with a ([\d.]+) ohm source resistance, ([\d.]+) uH series inductance, "
                         r"and ([\d.]+) nF capacitance in parallel with a ([\d.]+) ohm load")
    for name in ("train.jsonl", "validation.jsonl"):
        for line in (Path(__file__).parent / name).read_text(encoding="utf-8-sig").splitlines():
            text = json.loads(line)["messages"][0]["content"]
            match = pattern.search(text)
            if not match:
                raise ValueError(f"Cannot identify circuit inputs in {name}.")
            rs, inductance, capacitance, rl = map(float, match.groups())
            excluded.add((rs, rl, inductance, capacitance))
    return excluded | {(10, 50, 100, 100), (50, 50, 100, 100), (22, 75, 220, 47)}


def spice_gain(executable, case, frequency):
    rs, rl, inductance, capacitance = case
    netlist = f"""Loaded LC frequency check
V1 in 0 DC 0 AC 1
R1 in n {rs}
L1 n out {inductance}u
C1 out 0 {capacitance}n
R2 out 0 {rl}
.control
set noaskquit
ac lin 1 {frequency:.12g} {frequency:.12g}
print mag(v(out))
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "circuit.cir"
        path.write_text(netlist, encoding="ascii")
        result = subprocess.run([executable, "-b", str(path)], capture_output=True, text=True, timeout=30)
    match = re.search(r"mag\(v\(out\)\)\s*=\s*([\d.eE+-]+)", result.stdout, re.IGNORECASE)
    if result.returncode or not match:
        raise RuntimeError(f"ngspice failed: {result.stderr or result.stdout}")
    return float(match.group(1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ngspice", default="ngspice", help="Path to the ngspice console executable.")
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--seed", type=int, default=20261210)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "spice_generated.jsonl")
    args = parser.parse_args()
    if args.count < 2 or args.count % 2:
        parser.error("--count must be a positive even number.")
    if args.output.exists():
        parser.error("Output already exists; choose a different --output path.")

    rng = random.Random(args.seed)
    used = known_cases()
    groups = {True: [], False: []}
    attempts = 0
    while min(map(len, groups.values())) < args.count // 2:
        attempts += 1
        if attempts > args.count * 1000:
            raise RuntimeError("Not enough distinct cases found.")
        case = tuple(rng.choice(VALUES[key]) for key in ("source", "load", "inductance", "capacitance"))
        if case in used:
            continue
        used.add(case)
        rs, rl, inductance, capacitance = case
        solution = analyze_lowpass({"source_resistance_ohm": rs, "load_resistance_ohm": rl,
                                    "inductance_H": inductance * 1e-6, "capacitance_F": capacitance * 1e-9})
        peak = solution["peak_above_low_frequency_gain"]
        if len(groups[peak]) >= args.count // 2:
            continue
        gain = solution["low_frequency_gain_V_per_V"]
        cutoff = solution["downward_cutoff_Hz"]
        q = solution["Q"]
        f_n = solution["loaded_natural_frequency_Hz"]
        frequencies = [f_n * 1e-5, f_n, cutoff]
        if peak:
            frequencies.append(f_n * math.sqrt(1 - 1 / (2 * q * q)))
        measured = [spice_gain(args.ngspice, case, frequency) for frequency in frequencies]
        expected = [gain, gain * q, gain / math.sqrt(2)]
        if peak:
            expected.append(gain * q / math.sqrt(1 - 1 / (4 * q * q)))
        if any(not math.isclose(actual, target, rel_tol=1e-4) for actual, target in zip(measured, expected)):
            raise ValueError(f"ngspice and analytical solution disagree for {case}.")
        question = (f"Analyze an ideal LC low-pass filter with a {rs} ohm source resistance, "
                    f"{inductance} uH series inductance, and {capacitance} nF capacitance "
                    f"in parallel with a {rl} ohm load. Report low-frequency voltage transfer "
                    "relative to the open-circuit source, loaded natural frequency, Q, whether "
                    "the response peaks above the low-frequency gain, and the downward cutoff "
                    "at 1/sqrt(2) of that gain. Give equations and assumptions.")
        answer = (f"Low-frequency transfer: {gain:.6g} V/V.\n"
                  f"Loaded natural frequency: {f_n:.6g} Hz.\nQ: {q:.6g}.\n"
                  f"Peak above low-frequency gain: {'yes' if peak else 'no'}.\n"
                  f"Downward cutoff frequency: {cutoff:.6g} Hz.\n\n"
                  "For A = Rs + RL, B = L + Rs RL C and D = L RL C, "
                  "H(s) = RL/(A + Bs + Ds²), gain = RL/A, fn = sqrt(A/D)/(2π), "
                  "and Q = sqrt(A D)/B. A peak occurs if Q > 1/sqrt(2). "
                  "With a = 1 - 1/(2Q²), cutoff = fn sqrt(a + sqrt(a² + 1)). "
                  "All components and the return conductor are ideal.")
        groups[peak].append({"messages": [{"role": "user", "content": question},
                                           {"role": "assistant", "content": answer}],
                             "circuit": {"source_resistance_ohm": rs, "load_resistance_ohm": rl,
                                         "inductance_uH": inductance, "capacitance_nF": capacitance},
                             "verification": {"frequencies_Hz": frequencies, "ngspice_gain": measured}})
    records = groups[True] + groups[False]
    rng.shuffle(records)
    args.output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8")
    print(f"Saved {len(records)} independently checked examples to {args.output}.")


if __name__ == "__main__":
    main()
