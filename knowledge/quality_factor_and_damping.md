# Quality factor, damping and peaking of a loaded LC low-pass filter

## Circuit and quality factor

An ideal source with resistance Rs feeds series inductance L and a parallel load consisting of RL and capacitance C. For this loaded LC low-pass circuit, define A = Rs + RL, B = L + Rs RL C and D = L RL C. The quality factor is Q = sqrt(A D)/B and the damping ratio is zeta = 1/(2Q).

## Damping and response peak

Two thresholds describe different properties. The poles are underdamped if Q > 0.5, critically damped at Q = 0.5, and overdamped if Q < 0.5. The low-pass magnitude has a peak above its low-frequency gain only if Q > 1/sqrt(2), approximately 0.7071. When 0.5 < Q <= 1/sqrt(2), the poles are underdamped but the magnitude has no peak above its low-frequency level. For example, Q = 0.60 lies in this interval.

## Sources

- K. Webb, Oregon State University, *Second Order Filters*, peaking and damping. https://web.engr.oregonstate.edu/~webbky/ENGR202_files/SECTION%203%20Second%20Order%20Filters.pdf
- Analog Devices, *A Filter Primer*, second-order response and pole behavior. https://www.analog.com/en/resources/technical-articles/a-filter-primer.html
