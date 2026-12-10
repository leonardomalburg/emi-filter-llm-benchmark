# Loaded LC low-pass: a compact analysis reference

For an ideal voltage source with series resistance Rs and inductance L feeding a
parallel capacitor C and load RL, the output is across C and RL. The source
voltage is the open-circuit source voltage. All component values are positive;
L and C are in henries and farads, and Rs and RL are in ohms.

From the voltage divider, H(s) = RL/(A + B s + D s^2), where
A = Rs + RL, B = L + Rs RL C, and D = L RL C.
The low-frequency gain is RL/A. The loaded natural frequency is
f_n = sqrt(A/D)/(2 pi). The quality factor is Q = sqrt(A D)/B.
The magnitude has a peak above the low-frequency gain if Q > 1/sqrt(2).
For the downward crossing at the low-frequency gain divided by sqrt(2),
set a = 1 - 1/(2 Q^2), and f_c = f_n sqrt(a + sqrt(a^2 + 1)).
Do not treat the natural frequency, peak frequency and cutoff as the same.
Convert uH to H by 1e-6 and nF to F by 1e-9 before calculation.

The peak threshold Q = 1/sqrt(2) is not the critical-damping threshold
Q = 1/2. This analysis does not include component parasitics, layout,
frequency-dependent impedances or measured EMI attenuation.

This circuit-specific expression is derived from the voltage divider; it
extends the ideal-source LC output examples described by Texas Instruments,
LC Filter Design, section 1.3: https://www.ti.com/lit/an/slaa701b/slaa701b.pdf
For practical LC filter design and component behavior, see Coilcraft,
Reducing EMI Noise with Common Mode and Passive LC Filters, pages 27-30:
https://www.coilcraft.com/getmedia/3d25d6dc-7577-4eed-b91a-8a9707fb9ea3/Coilcraft-eBook_EMI.pdf
