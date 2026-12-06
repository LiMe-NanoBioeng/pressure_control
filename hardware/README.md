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
