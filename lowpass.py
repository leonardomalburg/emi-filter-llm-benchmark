"""Ideal series Rs–L feeding a parallel C and RL."""
import math

ARGUMENTS = (
    "source_resistance_ohm", "load_resistance_ohm", "inductance_H", "capacitance_F"
)


def analyze_lowpass(arguments):
    if not isinstance(arguments, dict) or set(arguments) != set(ARGUMENTS):
        raise ValueError("Expected the four circuit parameters in SI units.")
    values = [arguments[key] for key in ARGUMENTS]
    if any(type(value) not in (float, int) or not math.isfinite(value)
           or value <= 0 for value in values):
        raise ValueError("Circuit parameters must be finite positive numbers.")
    rs, rl, inductance, capacitance = values
    a0 = rs + rl
    a1 = inductance + rs * rl * capacitance
    a2 = inductance * rl * capacitance
    gain = rl / a0
    f0 = math.sqrt(a0 / a2) / (2 * math.pi)
    q = math.sqrt(a0 * a2) / a1
    a = 1 - 1 / (2 * q**2)
    root = math.hypot(a, 1)
    cutoff = f0 * math.sqrt(a + root if a >= 0 else 1 / (root - a))
    return {
        "low_frequency_gain_V_per_V": gain,
        "low_frequency_gain_dB": 20 * math.log10(gain),
        "loaded_natural_frequency_Hz": f0,
        "Q": q,
        "peak_above_low_frequency_gain": q > 1 / math.sqrt(2),
        "downward_cutoff_Hz": cutoff,
    }
