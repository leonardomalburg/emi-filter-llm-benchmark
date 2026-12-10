# Termination impedance and insertion loss

## Source and load impedance

The frequency response of an installed filter depends on the source and load impedances. An insertion-loss measurement with 50-ohm terminations characterizes the filter in that test setup. The same numerical attenuation need not apply in equipment with different, potentially frequency-dependent impedances.

For a series impedance Zs feeding load impedance ZL, Vload/Vsource = ZL/(Zs + ZL), with Vsource defined before Zs. For the loaded LC circuit, Zs = Rs + sL and ZL is the parallel combination of RL and 1/(sC). The component arrangement and voltage reference must be stated before applying a transfer equation.

## Insertion loss and voltage transfer

Voltage transfer Vout/Vs describes the loaded circuit with the filter present. Insertion loss compares a specified quantity measured before and after inserting the filter, under defined source, load and measurement conditions. The two ratios have different reference conditions. Document the reference network, termination impedances, measurement quantity and dB convention when comparing them.

Ideal calculations do not include parasitic component impedances or coupling through layout and wiring. These effects can alter the installed response, particularly at higher frequencies.

For a voltage-based insertion-loss comparison with the same source and load before and after insertion, IL_dB = 20 log10(|V_before/V_after|). The source and load may have complex, frequency-dependent impedances. This definition follows the supplied insertion-loss derivation paper.

## Sources

- Todd Hubing, *Filtering and Transient Protection*, insertion-loss measurements and LC filters. https://learnemc.com/ext/pdf/EMC-Course-Notes/CH09-Filtering.pdf
- Murata, *EMI suppression filters 2*, source and load impedance in capacitor filtering. https://www.murata.com/en-eu/products/emc/emifil/library/knowhow/basic/chapter06-p2
- V. Tarateeraseth, *EMI filter design: Part III: Selection of filter topology for optimal performance*, 2012. https://doi.org/10.1109/MEMC.2012.6244975
- V. Tarateeraseth, *Derivation of Insertion Loss Equations for EMI Filter Design*, IASTED 2012, section 2. Supplied file: IASTED2012_Tarateeraseth.pdf.
