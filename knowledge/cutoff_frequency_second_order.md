# Cutoff frequency of a second-order low-pass filter

## Definition

For a stable second-order low-pass filter with DC gain H0, natural frequency fn in Hz, and quality factor Q, define the downward half-power cutoff frequency fc by |H(j 2 pi fc)| = |H0|/sqrt(2). This reference level uses the low-frequency gain. If the response peaks, that level differs from the peak magnitude.

## Calculation

With x = f/fn, the normalized squared magnitude is |H|^2/|H0|^2 = 1/[(1-x^2)^2 + (x/Q)^2]. Define a = 1 - 1/(2 Q^2). Solving for the positive downward half-power crossing gives

fc = fn sqrt(a + sqrt(a^2 + 1)).

Use fn and fc in the same frequency units. If the natural angular frequency is in rad/s, first calculate fn = omega_n/(2 pi) in Hz. Natural frequency, peak frequency and cutoff frequency are generally different.

## Sources

- K. Webb, Oregon State University, *Second Order Filters*, second-order low-pass response and 3 dB bandwidth. https://web.engr.oregonstate.edu/~webbky/ENGR202_files/SECTION%203%20Second%20Order%20Filters.pdf
- The cutoff expression is derived from the normalized magnitude and half-power definition above.
