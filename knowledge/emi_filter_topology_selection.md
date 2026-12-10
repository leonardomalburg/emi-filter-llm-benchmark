# EMI filter topology selection and insertion loss

## Scope

For conducted EMI filtering in switched-mode power supplies, the filter can be analyzed using differential-mode (DM) and common-mode (CM) equivalent circuits. The relevant source and load impedances may depend on frequency and may be complex. Their magnitude and phase affect predicted filter performance.

Series inductors and shunt capacitors create different impedance networks depending on their order and connections. The appropriate topology depends on the impedances at the connected ports and the frequency range. Ideal filter order and asymptotic attenuation describe a model; real performance also depends on parasitic impedances and coupling.

## Insertion loss

For a defined source and load, voltage-based insertion loss is IL_dB = 20 log10(|V_before/V_after|), where V_before is the load voltage without the filter and V_after is the load voltage after the filter is inserted. Keep source, load and measurement conditions consistent. These voltages need not equal the open-circuit source voltage.

An insertion-loss result characterized with 50-ohm terminations cannot generally be applied unchanged to a different source and load. The design papers discuss calculating actual DM and CM insertion losses using the connected impedances and comparing them with the required attenuation.

## Sources

- V. Tarateeraseth, *EMI Filter Design Part III: Selection of Filter Topology for Optimal Performance*, IEEE Electromagnetic Compatibility Magazine, 2012, sections I–III. https://doi.org/10.1109/MEMC.2012.6244975
- V. Tarateeraseth, *Derivation of Insertion Loss Equations for EMI Filter Design*, IASTED 2012, section 2. Supplied file: IASTED2012_Tarateeraseth.pdf.
