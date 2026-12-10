# Frequency and unit conversion for filter calculations

## SI prefixes

For numerical calculations, convert inductance to henries (H), capacitance to farads (F), and resistance to ohms. The prefixes are m = 10^-3, micro (u or µ) = 10^-6, and n = 10^-9. For example, 220 uH = 2.20 x 10^-4 H and 47 nF = 4.70 x 10^-8 F. The case of a unit prefix matters.

## Angular frequency and frequency

Angular frequency omega in rad/s and frequency f in Hz describe the same oscillation using different units. One cycle is 2 pi radians, so omega = 2 pi f and f = omega/(2 pi). Convert Hz to kHz by dividing by 1,000. For example, 100,000 rad/s corresponds to 15,915.5 Hz, or 15.9155 kHz.

Check that applying f = omega/(2 pi) reproduces the reported frequency. A calculated natural angular frequency and an angular cutoff frequency must each be converted separately.

## Source

- Oregon State University, K. Webb, *Second Order Filters*, natural angular frequency and frequency. https://web.engr.oregonstate.edu/~webbky/ENGR202_files/SECTION%203%20Second%20Order%20Filters.pdf
