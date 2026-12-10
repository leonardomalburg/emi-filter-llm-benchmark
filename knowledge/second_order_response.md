# Second-order low-pass response

## Scope

For a stable second-order low-pass transfer function with constant numerator and DC gain H0, write H(s) = H0 omega_n^2/(s^2 + (omega_n/Q)s + omega_n^2), where omega_n > 0 and Q > 0. Define x = omega/omega_n. Its normalized squared magnitude is

|H(j omega)|^2 / |H0|^2 = 1 / [(1 - x^2)^2 + (x/Q)^2].

## Peaking and damping

A peak above the low-frequency gain occurs when Q > 1/sqrt(2). At equality the response is maximally flat near DC. If Q <= 1/sqrt(2), the magnitude does not rise above its DC value. The damping ratio is zeta = 1/(2Q). For positive Q, poles are underdamped for Q > 1/2, critically damped at Q = 1/2, and overdamped for Q < 1/2. A response can have complex poles without a magnitude peak. In particular, when 0.5 < Q <= 1/sqrt(2), the poles are underdamped and the low-pass magnitude has no peak above its DC level. For example, Q = 0.60 is underdamped, with no magnitude peak. When Q < 0.5, the poles are overdamped and there is no magnitude peak. These classifications refer to different thresholds.

## Cutoff relative to low-frequency gain

Define the cutoff as the downward crossing |H(j omega_c)| = |H0|/sqrt(2). Setting y = (omega_c/omega_n)^2 yields y^2 + (1/Q^2 - 2)y - 1 = 0. Define a = 1 - 1/(2Q^2). Its positive root is y = a + sqrt(a^2 + 1), so

f_c = f_n sqrt(a + sqrt(a^2 + 1)).

This equation is derived from the stated half-power definition. For a peaking response, the reference is the low-frequency gain, which differs from the peak magnitude.

## Sources

- K. Webb, Oregon State University, *Second Order Filters*, second-order low-pass response and peaking. https://web.engr.oregonstate.edu/~webbky/ENGR202_files/SECTION%203%20Second%20Order%20Filters.pdf
- Analog Devices, *A Filter Primer*, second-order response, Q and pole behavior. https://www.analog.com/en/resources/technical-articles/a-filter-primer.html
