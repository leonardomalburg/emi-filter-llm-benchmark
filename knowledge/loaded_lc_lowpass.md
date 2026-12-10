# Loaded LC low-pass filter

## Circuit and scope

An ideal open-circuit voltage source Vs drives a series source resistance Rs and inductance L. At the output, capacitance C and load resistance RL are connected in parallel to an ideal return conductor. The output voltage is across RL and C. Rs and RL are positive, frequency-independent resistances; L and C are positive ideal components.

## Transfer function

With complex frequency s, the parallel output impedance is Zp = RL/(1 + s RL C). Voltage division gives H(s) = Vout/Vs = Zp/(Rs + sL + Zp). Expanding this circuit gives

H(s) = RL / [(Rs + RL) + s(L + Rs RL C) + s^2 L RL C].

Define A = Rs + RL, B = L + Rs RL C, and D = L RL C. Then H(s) = RL/(A + Bs + Ds^2). At low frequency, H(0) = RL/A. This gain is relative to the open-circuit source voltage.

Comparing the denominator with the standard second-order form gives the loaded undamped natural angular frequency omega_n = sqrt(A/D), the natural frequency f_n = omega_n/(2 pi), and quality factor Q = sqrt(A D)/B. The natural frequency is not generally the peak frequency or the downward half-power cutoff frequency.

This transfer function is derived here from the stated voltage divider. Hubing's Figure 9.11 shows this circuit topology. The TU Eindhoven source provides a loaded LC example with an ideal source; setting Rs = 0 in the expression above recovers its transfer function.

## Worked example with different component values

For this example only, let Rs = 22 ohm, RL = 75 ohm, L = 220 uH, and C = 47 nF. Convert the reactive components to SI units: L = 220 x 10^-6 H = 2.20 x 10^-4 H and C = 47 x 10^-9 F = 4.70 x 10^-8 F. These are example inputs; use the values in the actual question for any new problem.

A = Rs + RL = 97 ohm.
B = L + Rs RL C = 2.20 x 10^-4 + 22 x 75 x 4.70 x 10^-8 = 2.9755 x 10^-4 H.
D = L RL C = 2.20 x 10^-4 x 75 x 4.70 x 10^-8 = 7.755 x 10^-10 ohm s^2.
H0 = RL/A = 75/97 = 0.7732 V/V.
omega_n = sqrt(A/D) = 353,667 rad/s approximately; f_n = omega_n/(2 pi) = 56.29 kHz approximately.
Q = sqrt(A D)/B = 0.9218 approximately. Q exceeds 1/sqrt(2), so the magnitude peaks above the low-frequency level.
For the downward half-power cutoff relative to the low-frequency gain, a = 1 - 1/(2 Q^2) = 0.4115 approximately. Substitution into f_c = f_n sqrt(a + sqrt(a^2 + 1)) gives f_c = 68.77 kHz approximately. These results are derived from the equations above and checked by direct complex-impedance voltage division.

## Sources

- Todd Hubing, *Filtering and Transient Protection*, Figure 9.11. https://learnemc.com/ext/pdf/EMC-Course-Notes/CH09-Filtering.pdf
- TU Eindhoven, low-pass output filter, Section 4.1.1 and Figure 4.2. https://pure.tue.nl/ws/files/46824541/573760-1.pdf
