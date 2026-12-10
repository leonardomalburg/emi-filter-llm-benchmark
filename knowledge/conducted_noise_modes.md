# Conducted noise and current paths

## Differential-mode and common-mode noise

Differential-mode (DM) current flows in opposite directions in the two power conductors. Common-mode (CM) current flows in the same direction in the conductors relative to a common reference and returns to its source through other paths, which can include chassis and parasitic capacitances. Actual systems can carry both modes simultaneously.

Switching voltage and current waveforms in power converters can generate broadband interference. Parasitic capacitance, inductance and layout influence how that interference couples and propagates. Identify the relevant source, outgoing path and return path before choosing an equivalent circuit or a filter.

An X capacitor is connected between conductors and can contribute to DM filtering. Y capacitors connect conductors to a reference such as chassis and can contribute to CM filtering. A common-mode choke presents impedance to CM currents. Its differential-mode behavior depends on nonideal properties, including leakage inductance. The complete circuit and component characteristics determine actual performance.

## Sources

- V. Tarateeraseth, *EMI Filter Design Part I: Conducted EMI Generation Mechanism*, IEEE Electromagnetic Compatibility Magazine, 2011, sections 1–2. Supplied file: EMI_Filter_Design1_Conducted_EMI Generation_Mechanism.pdf.
- V. Tarateeraseth, *EMI Filter Design Part III: Selection of Filter Topology for Optimal Performance*, IEEE Electromagnetic Compatibility Magazine, 2012, section II. https://doi.org/10.1109/MEMC.2012.6244975
