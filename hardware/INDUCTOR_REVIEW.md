# PiRaster2350 inductor review

## L1 - RP2354B core regulator

The RP2350 datasheet requires a fully shielded 3.3 uH +/-20% inductor with
minimum 1.5 A saturation current, maximum 250 mOhm DCR and a visible polarity
mark. The previous C5120855 part met the nominal inductance but had only 900 mA
saturation and 260 mOhm DCR.

Replacement: Abracon `AOTA-B201610S3R3-101-T`, LCSC C42411119.

- 3.3 uH +/-20%, fully shielded and polarity marked
- 2.4 A saturation current
- 2.1 A rated current
- 115 mOhm typical DCR, 140 mOhm maximum

This is the polarity-marked part recommended by the RP2350 datasheet. L1 pad 1
(`+1V1`) is on the marked side and pad 2 (`VREG_LX`) is on the unmarked side.

## L3 and L6 - AP3012 and AP3032 boost converters

Both converters can use the existing TDK `TFM322512ALVA100MTAA`, LCSC C1882517:
10 uH +/-20%, 1.4 A rated, 1.6 A saturation and 305 mOhm DCR.

### AP3012 AVDD converter

- Input: 5 V nominal
- Output: 1.25 V x (1 + 33 k / (3.3 k + 1 k)) = 10.84 V
- ER-TFT101-2 AVDD load: 26.5 mA typical
- Worst-case estimate at 75% efficiency and 1.1 MHz minimum switching frequency:
  - average input current: 77 mA
  - duty cycle: approximately 0.54
  - inductor ripple: 245 mA peak-to-peak
  - peak inductor current: approximately 199 mA

The peak current is well below the AP3012 500 mA minimum switch current limit
and has roughly 8x margin to the inductor saturation current. The AP3012
datasheet's efficiency curves use a 10 uH inductor, so replacing 22 uH with
10 uH remains within the intended current-mode control operating range. DCR
loss also falls from about 5 mW to about 1.6 mW at the typical load.

### AP3032 LED converter

- Input: 5 V nominal
- Built-in panel LED: 9.6 V typical at 150 mA; 10.2 V at 180 mA maximum
- Worst-case estimate at 10.2 V, 180 mA, 75% efficiency and 0.75 MHz minimum
  switching frequency:
  - average input current: 490 mA
  - inductor ripple: 340 mA peak-to-peak
  - peak inductor current: approximately 660 mA

The peak current is within the 1.4 A rated current and has about 2.4x margin to
the 1.6 A saturation current. The 10 uH part is unchanged for L6.

The 24 V external-LED case remains limited by the AP3032 switch-current limit
and must be validated at the required LED current. At the supported 10.1-inch
panel operating point, both converters have comfortable current margin.

## Result

- L1: replace C5120855 with C42411119.
- L3: consolidate from C113081 to C1882517, changing 22 uH to 10 uH.
- L6: retain C1882517, 10 uH.

Consolidation reduces the unique inductor count from three parts to two while
improving L1 current margin and L3 conduction loss.
