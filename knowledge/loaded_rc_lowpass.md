# Loaded RC low-pass filter

## Circuit and scope

An ideal open-circuit voltage source Vs drives a series resistance Rs. A capacitor C and a load resistance RL are connected in parallel between the output node and an ideal return conductor. The output is measured across RL and C. Rs, RL and C are positive and ideal.

## Transfer function

With s as complex frequency, the parallel output impedance is Zp = RL/(1 + s RL C). Voltage division gives

H(s) = Vout/Vs = RL/[Rs + RL + s Rs RL C].

The low-frequency gain is H0 = RL/(Rs + RL). The time constant is tau = (Rs parallel RL) C, with Rs parallel RL = Rs RL/(Rs + RL). Thus H(s) = H0/(1 + s tau), and the frequency at which |H| is H0/sqrt(2) is fc = 1/(2 pi tau).

There is one energy-storage element and the response is first order. This expression applies to the RC circuit described above.

## Sources

- Murata, *EMI suppression filters 2*, shunt-capacitor filter and surrounding impedances. https://www.murata.com/en-eu/products/emc/emifil/library/knowhow/basic/chapter06-p2
- Todd Hubing, *Filtering and Transient Protection*, shunt capacitor filters. https://learnemc.com/ext/pdf/EMC-Course-Notes/CH09-Filtering.pdf
