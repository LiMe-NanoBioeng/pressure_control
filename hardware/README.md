# Hardware

## PCB ver 1.0.0

`pcb_v1.0.0/` holds the fabrication data for the MiSA control board, exported from KiCad 9.0.5.
`MiSA_PCB_v1.0.0_gerber.zip` is the same file set packed for upload to a PCB vendor.

| Item | Value |
|---|---|
| Board size | 95.55 x 96.05 mm |
| Layers | 2 (through-hole) |
| Board thickness | 1.6 mm |
| Min. track / clearance | 0.25 mm / 0.2 mm |
| Smallest drill | 0.4 mm (via), 0.75 mm smallest component hole |
| Units | metric, absolute |

### Files

| File | Layer |
|---|---|
| switching_circ-F_Cu.gbr | Top copper |
| switching_circ-B_Cu.gbr | Bottom copper |
| switching_circ-F_Mask.gbr | Top solder mask |
| switching_circ-B_Mask.gbr | Bottom solder mask |
| switching_circ-F_Silkscreen.gbr | Top silkscreen |
| switching_circ-B_Silkscreen.gbr | Bottom silkscreen |
| switching_circ-F_Paste.gbr | Top solder paste |
| switching_circ-B_Paste.gbr | Bottom solder paste |
| switching_circ-Edge_Cuts.gbr | Board outline |
| switching_circ-PTH.drl | Plated drill |
| switching_circ-NPTH.drl | Non-plated drill |
| switching_circ-job.gbrjob | Job file (stack-up and design rules) |

All components are through-hole, so the solder paste layers are not needed for ordering.

The matching schematic is listed under **Circuit Design** in the top-level
[README](../README.md), and the components are listed in the
[bill of materials](../README.md#bill-of-materials-latest-version).

### Board layout

![MiSA PCB ver 1.0.0, top view](pcb_v1.0.0/MiSA_PCB_v1.0.0_top.png)

## Schematic with bill-of-materials part numbers

`MiSA_circuit_v1.0.0_with_BOM_refs.pdf` is the ver 1.0.0 schematic with the
bill-of-materials part number (E2, E3, …) printed in red next to each component
reference, so a component on the schematic can be looked up directly in the
[bill of materials](../README.md#bill-of-materials-latest-version).

| Part no. | Component | Schematic refs. |
|---|---|---|
| E2 | Digital-to-analog converter (LTC2645) | U3 |
| E3 | 10 kΩ resistor | R2, R4, R6, R8, R10, R12, R14, R16, R18, R20, R22, R24, R26, R28 |
| E4 | 100 Ω resistor | R1, R3, R5, R7, R9, R11, R13, R15, R17, R19, R21, R23, R25, R27 |
| E5 | Diode (1N4007) | D1 |
| E6 | N-channel MOSFET (INKA114A) | Q1–Q13 |
| E10 | DC jack | J5 |
| E11 | 0.1 µF capacitor | C2, C3, C5, C6, C7 |
| E12 | 10 µF 50 V electrolytic capacitor | C1 |
| E13 | 47 µF 25 V electrolytic capacitor | C4 |
| E14 | Voltage regulator (L7809 / NJM7809FA) | U2 |
| E16 | Toggle switch | SW1 |
| E17 | Arduino Micro | U1 |

The remaining parts (E1 board, E7 pin socket, E8 and E9 terminal blocks,
E15 heat sink) have no single schematic reference.
