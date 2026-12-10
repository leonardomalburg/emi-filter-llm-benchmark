"""Generate a reproducible pilot dataset for ideal loaded LC responses."""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lowpass import analyze_lowpass


def main():
    randomizer = random.Random(73421)
    cases = json.loads((ROOT / 'evaluation_cases.json').read_text(encoding='utf-8'))
    excluded = {(c['source_resistance_ohm'], c['load_resistance_ohm'],
                 c['inductance_uH'], c['capacitance_nF']) for c in cases.values()}
    excluded.update({(10, 50, 100, 100), (50, 50, 100, 100), (22, 75, 220, 47)})
    values = {
        'source': [3.3, 8.2, 12, 18, 27, 39, 56, 82, 120, 180],
        'load': [22, 39, 56, 82, 120, 180, 270, 390],
        'inductance': [22, 68, 150, 270, 560, 820],
        'capacitance': [15, 33, 68, 150, 330, 680],
    }
    groups = {True: [], False: []}
    used = set(excluded)
    while min(map(len, groups.values())) < 60:
        rs, rl, inductance, capacitance = (randomizer.choice(values[key]) for key in values)
        key = (rs, rl, inductance, capacitance)
        if key in used:
            continue
        used.add(key)
        result = analyze_lowpass({'source_resistance_ohm': rs, 'load_resistance_ohm': rl,
                                  'inductance_H': inductance * 1e-6,
                                  'capacitance_F': capacitance * 1e-9})
        group = groups[result['peak_above_low_frequency_gain']]
        if len(group) >= 60:
            continue
        q = result['Q']
        damping = 'underdamped' if q > 0.5 else 'overdamped'
        prompt = (
            f'Analyze an ideal loaded LC low-pass filter with a {rs} ohm source resistance, '
            f'{inductance} uH series inductance, and {capacitance} nF capacitance '
            f'in parallel with a {rl} ohm load. The source voltage is its open-circuit value '
            'and the return conductor is ideal. Report low-frequency voltage transfer, loaded '
            'natural frequency, Q, whether there is a peak above the low-frequency level, '
            'and the downward cutoff where the voltage transfer falls to 1/sqrt(2) of its '
            'low-frequency value. Give equations, units and assumptions.'
        )
        answer = (
            f"Low-frequency voltage transfer: {result['low_frequency_gain_V_per_V']:.6g} V/V.\n"
            f"Loaded natural frequency: {result['loaded_natural_frequency_Hz']:.6g} Hz.\n"
            f"Quality factor Q: {q:.6g}.\n"
            f"Peak above the low-frequency level: {'yes' if result['peak_above_low_frequency_gain'] else 'no'}.\n"
            f"Downward cutoff frequency: {result['downward_cutoff_Hz']:.6g} Hz.\n\n"
            'With A = Rs + RL, B = L + Rs RL C, and D = L RL C, '
            'H(s) = RL/(A + Bs + Ds^2). The low-frequency gain is RL/A, '
            'fn = sqrt(A/D)/(2 pi), and Q = sqrt(A D)/B. A peak above the '
            'low-frequency level occurs when Q > 1/sqrt(2). The cutoff is '
            'fc = fn sqrt(a + sqrt(a^2 + 1)), where a = 1 - 1/(2Q^2). '
            f'The poles are {damping}. Components and the return conductor are ideal.'
        )
        group.append({'messages': [{'role': 'user', 'content': prompt},
                                    {'role': 'assistant', 'content': answer}]})
    for split, start, end in [('train', 0, 48), ('validation', 48, 60)]:
        records = groups[True][start:end] + groups[False][start:end]
        randomizer.shuffle(records)
        output = Path(__file__).parent / f'{split}.jsonl'
        output.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in records),
                          encoding='utf-8')
        print(f'{split}: {len(records)} records saved to {output}')


if __name__ == '__main__':
    main()
