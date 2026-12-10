"""Check the closed-form solver against circuit equations and a frequency sweep."""

import argparse
import json
import math
from pathlib import Path

from lowpass import analyze_lowpass


def circuit_reference(rs, rl, inductance, capacitance):
    def gain_at(frequency):
        s = 2j * math.pi * frequency
        output_impedance = 1 / (1 / rl + s * capacitance)
        return abs(output_impedance / (rs + s * inductance + output_impedance))

    # From L * di/dt = Vs - Rs*i - v and C * dv/dt = i - v/RL.
    # The state matrix gives the natural frequency and Q via its determinant and trace.
    a11, a12 = -rs / inductance, -1 / inductance
    a21, a22 = 1 / capacitance, -1 / (rl * capacitance)
    trace = a11 + a22
    determinant = a11 * a22 - a12 * a21
    natural_frequency = math.sqrt(determinant) / (2 * math.pi)

    gain = gain_at(0)
    target = gain / math.sqrt(2)
    # Sweep from 0.0001 to 100 times the natural frequency.
    frequencies = [natural_frequency * 10 ** (step / 200) for step in range(-800, 401)]
    peak = any(gain_at(frequency) > gain + 1e-10 for frequency in frequencies)

    low, high = 0, frequencies[-1]
    if gain_at(high) >= target:
        raise ValueError("The frequency range does not bracket the cutoff.")
    # Refine the positive half-power crossing using the impedance divider.
    for _ in range(60):
        middle = (low + high) / 2
        if gain_at(middle) > target:
            low = middle
        else:
            high = middle

    return {
        "low_frequency_gain_V_per_V": gain,
        "loaded_natural_frequency_Hz": natural_frequency,
        "Q": math.sqrt(determinant) / -trace,
        "peak_above_low_frequency_gain": peak,
        "downward_cutoff_Hz": (low + high) / 2,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-file", type=Path,
                        default=Path(__file__).with_name("evaluation_cases.json"),
                        help="JSON file containing the circuit cases to verify.")
    path = parser.parse_args().case_file
    cases = json.loads(path.read_text(encoding="utf-8-sig"))
    for name, case in cases.items():
        inputs = {
            "source_resistance_ohm": case["source_resistance_ohm"],
            "load_resistance_ohm": case["load_resistance_ohm"],
            "inductance_H": case["inductance_uH"] * 1e-6,
            "capacitance_F": case["capacitance_nF"] * 1e-9,
        }
        expected = circuit_reference(**{
            "rs": inputs["source_resistance_ohm"],
            "rl": inputs["load_resistance_ohm"],
            "inductance": inputs["inductance_H"],
            "capacitance": inputs["capacitance_F"],
        })
        actual = analyze_lowpass(inputs)
        for field, value in expected.items():
            matches = actual[field] == value if isinstance(value, bool) else math.isclose(
                actual[field], value, rel_tol=1e-9
            )
            if not matches:
                raise ValueError(f"{name}, {field}: expected {value}, got {actual[field]}")
        print(
            f"{name}: gain={expected['low_frequency_gain_V_per_V']:.6f}, "
            f"fn={expected['loaded_natural_frequency_Hz']:.2f} Hz, Q={expected['Q']:.6f}, "
            f"peak={expected['peak_above_low_frequency_gain']}, "
            f"fc={expected['downward_cutoff_Hz']:.2f} Hz"
        )


if __name__ == "__main__":
    main()
