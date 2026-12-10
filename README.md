# MiSA as an automated microfluidic controller
![MiSA system](https://static.wixstatic.com/media/ac6344_fcc36213162a4f77aa4f625d5739c330~mv2.png)
## MiSA
MiSA is an open-source device for [microfluidic sequence automation](https://pubs.rsc.org/en/content/articlelanding/2025/lc/d5lc00551e/unauth). 
MiSA offers flexible and multiplexed fluid control for various applications, providing a constant flow rate via pressure-based feedback control with 10-plex capability and transient flow by rapidly opening and closing pressure valves. The detailed build instructions are [here](https://www.rsc.org/suppdata/d5/lc/d5lc00551e/d5lc00551e1.pdf).

MiSA works on GUI-based Python code that communicates with devices through an Arduino micro via a serial connection using pySerial.
We provide the program for the Arduino micro as [another repository](https://github.com/LiMe-NanoBioeng/Arduino-to-DAQ.git).

### Circuit Design
-ver 1.0.0: [Schematic](hardware/MiSA_circuit_v1.0.0_with_BOM_refs.pdf) (with bill-of-materials part numbers) · [Fabrication data (Gerber + drill, zip)](hardware/MiSA_PCB_v1.0.0_gerber.zip) · [files](hardware/pcb_v1.0.0/)  
<img src="hardware/pcb_v1.0.0/MiSA_PCB_v1.0.0_top.png" width="420" alt="MiSA PCB ver 1.0.0, top view">  
-　Added GND terminal for 5V switching.  
-　Updated the silk screen.  

-[ver 0.2.2](https://ac63445c-dd2d-48c4-b03c-9c81ed2f14bc.usrfiles.com/ugd/ac6344_b9b48091d1b346df86037f14fb917185.pdf).  
-　Added TTL and 5V switching for latching solenoid valve.  
-　Added ports for D0, reset, D11, and 3V.  

-[ver 0.2.1](https://ac63445c-dd2d-48c4-b03c-9c81ed2f14bc.usrfiles.com/ugd/ac6344_4acba23fb57944239136985bc084c761.pdf).  
-　Added I2C communication.  

-[ver 0.1.0](https://ac63445c-dd2d-48c4-b03c-9c81ed2f14bc.usrfiles.com/ugd/ac6344_303ffac2c8ba416eb04ca054ac08d01f.pdf).

## Bill of materials (latest version)

This list supersedes Table S3 of the [Supporting Information](https://www.rsc.org/suppdata/d5/lc/d5lc00551e/d5lc00551e1.pdf) of Murai et al., *Lab Chip* (2025). Last updated: 2026-12-10.

Prices are in Japanese yen (JPY), **excluding consumption tax**, at the supplier's listed price when the list was last checked (2026-12-10). They are for reference only and change without notice. Three rows are not verified against a supplier page: C4 and T4 (the Minisart RC4 search returns several products at different pack sizes, so confirm which one you need) and E13 (Akizuki no longer lists part number 25MH747MEFC6.3X7). SV2, SV3 and SV4 are MISUMI parts whose prices require a signed-in account, so those figures are from the original purchase.

Part-number prefixes indicate where each part is used: **C** = controller box, **SV** = solenoid valve array, **T** = tubing, **E** = electric circuit. Parts marked † have changed since the published Table S3 (see [Changes from the published bill of materials](#changes-from-the-published-bill-of-materials)).

Where a quantity is given as *a*/*b*, the first number is for the **two-regulator configuration** (two electro-pneumatic regulators, two solenoid valves) and the second for the **10-channel configuration** (one electro-pneumatic regulator, ten solenoid valves).

| Part no. | Component | Manufacturer / part number | Qty | Unit (JPY) | Total (JPY) | Supplier (link) |
|---|---|---|---:|---:|---:|---|
| C1 † | Metal case | Takachi Electronics, enclosure MS133-21-23B | 1 | 12,980 | 12,980 | [MonotaRO](https://www.monotaro.com/s/?c=&q=MS133-21-23B) (search) |
| C2 | Miniature DC diaphragm pump | Denso Sangyo, DSA-2FT-24 | 1 | 8,998 | 8,998 | [MonotaRO](https://www.monotaro.com/p/1210/9100/) |
| C3 † | Electro-pneumatic regulator | SMC, ITV0010-2CS | 2/1 | 27,980 | 55,960/27,980 | [MonotaRO](https://www.monotaro.com/p/2183/3612/) |
| C4 | Syringe filter | Sartorius, Minisart RC4 | 1 | 7,498 | 7,498 | [MonotaRO](https://www.monotaro.com/s/?c=&q=Minisart%20RC4) (search) |
| C6 † | Flow sensor (0–1000 µL/min) | Sensirion, LG16-1000D | 1 | 110,770 | 110,770 | [DigiKey](https://www.digikey.jp/en/products/detail/sensirion-ag/LG16-1000D/11568855) |
| C7 † | Latching solenoid valve | Takasago Electric, NLV-2-N1G (5 VDC, PEEK) | 1 | 18,550 | 18,550 | Wakenyaku ([product info](https://takasago-fluidics.com/products/diaphragm-valve-nlv-series-pps-body-2-way-orifice-0-4-mm)) |
| SV1 † | Solenoid valve | SMC, S070B-5BC-M3 / S070B-5BC | 2/10 | 3,398/2,898 | 6,796/28,980 | [MonotaRO](https://www.monotaro.com/p/2936/2611/) (2-valve) / [MonotaRO](https://www.monotaro.com/p/2936/2602/) (10-valve) |
| SV2 | Solenoid valve manifold | SMC, SS073B01-10C | 1 | 1,990 | 1,990 | [MISUMI](https://jp.misumi-ec.com/vona2/result/?Keyword=SS073B01-10C) (search) |
| SV3 | Screw | SMC, AXT632-106A-1 | 1 | 134 | 134 | [MISUMI](https://jp.misumi-ec.com/vona2/result/?Keyword=AXT632-106A-1) (search) |
| SV4 | Bracket | SMC, S070B-80A-3 | 1 | 1,790 | 1,790 | [MISUMI](https://jp.misumi-ec.com/vona2/result/?Keyword=S070B-80A-3) (search) |
| T1 | OD 6 mm urethane tube | TU0604B-20, 6 mm × 4 mm × 20 m | 1 | 2,498 | 2,498 | [MonotaRO](https://www.monotaro.com/p/2334/3523/) |
| T2 | Tube fitting, 4 mm to 6 mm | MPG6-4 | 1 | 199 | 199 | [MonotaRO](https://www.monotaro.com/s/?c=&q=MPG6-4) (search) |
| T3 | OD 4 mm urethane tube | UB0425-20-B, 4 mm × 2.5 mm × 20 m | 1 | 980 | 980 | [MonotaRO](https://www.monotaro.com/p/0914/8946/) |
| T4 | Syringe filter | Minisart RC4 | 1 | 7,498 | 7,498 | [MonotaRO](https://www.monotaro.com/s/?c=&q=Minisart%20RC4) (search) |
| T5 | Tube fitting, 4 mm to M5 | PC4-M5 | 1 | 199 | 199 | [MonotaRO](https://www.monotaro.com/s/?c=&q=PC4-M5) (search) |
| T6 † | Tube fitting, 3 mm to M3 | BF3BU-M3 | 10 | 190 | 1,900 | [MonotaRO](https://www.monotaro.com/p/5300/2048/) |
| T7 | OD 3 mm urethane tube | UB0320-20-B, 3 mm × 2 mm × 20 m | 1 | 870 | 870 | [MonotaRO](https://www.monotaro.com/p/3531/4377/) |
| T8 † | Tube adapter | IDEX, Female Luer to 10-32 Female | 2 | 4,900 | 9,800 | GL Science |
| T9 † | PTFE tube | Chukoh Chemical Industries, TUF-100, 0.5 mm ID × 1.5 mm OD × 1 m | 1 | 239 | 239 | [MonotaRO](https://www.monotaro.com/p/3760/8584/) |
| T10 | Minuscule silicone plug | AsOne, 1-9662-05 | 10 | 63 | 630 | [AsOne](https://axel.as-1.co.jp/asone/d/1-9662-05/) |
| T11 | PEEK tubing, green, 1/16" OD × 0.030" ID × 5 ft | IDEX Health & Science, 1533 | 1 | 7,020 | 7,020 | Wakenyaku ([product info](https://www.idex-hs.com/store/product-detail/peek_tubing_green_1_16_od_x_030_id_x_5ft)) |
| T12 | 1/16"-to-0.5 mm adapter sleeves for ICT tubes | Institute of Microchemical Technology, ICT-16S | 4 | 900 | 3,600 | Institute of Microchemical Technology Co., Ltd. |
| T13 | PEEK tube, 0.5 mm OD × 0.3 mm ID × 10 m | Institute of Microchemical Technology, ICT-30P | 1 | — | — | Institute of Microchemical Technology Co., Ltd. |
| E1 | Printed circuit board | MiSA PCB (see Circuit Design) | 1 | 700 | 700 | [PCBWay](https://www.pcbway.com/) (search) |
| E2 † | Digital-to-analog converter | Analog Devices, LTC2645CMS-L8#PBF | 1 | 1,404 | 1,404 | [DigiKey](https://www.digikey.jp/en/products/detail/analog-devices-inc/LTC2645CMS-L8-PBF/4931885) |
| E3 † | 10 kΩ resistor | MFS25F10KB | 14 | 3 | 42 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=MFS25F10KB) (search) |
| E4 † | 100 Ω resistor | CF25J100RB | 14 | 2 | 28 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g125101/) |
| E5 † | Diode | 1N4007-B | 1 | 10 | 10 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g108332/) |
| E6 † | N-channel MOSFET | Isahaya Electronics, INKA114AS1-T112 | 13 | 55 | 715 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g114775/) |
| E7 | Pin socket | FHU-1x42SG | 1 | 73 | 73 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g105779/) |
| E8 † | Terminal block, 2P | TB111-2-2-E-1-1 | 10 | 37 | 370 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=TB111-2-2-E-1) (search) |
| E9 † | Terminal block, 3P | TB111-2-3-E-1-1 | 4 | 46 | 184 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=TB111-2-3-E-1) (search) |
| E10 | 1.65 mm DC jack | 2DC0005I100 | 1 | 23 | 23 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g101605/) |
| E11 † | 0.1 µF capacitor | RDER72E104K2K1H03B | 5 | 23 | 115 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=RDER72E104K2K1H03B) (search) |
| E12 † | 10 µF 50 V electrolytic capacitor (printed C1 on the PCB) | 50PX10MEFC5X11 | 1 | 10 | 10 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=50PX10MEFC5X11) (search) |
| E13 † | 47 µF 25 V electrolytic capacitor | 25MH747MEFC6.3X7 | 1 | 10 | 10 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=25MH747MEFC6.3X7) (search) |
| E14 | Voltage regulator | NJM7809FA | 1 | 128 | 128 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g100162/) |
| E15 | Heat sink | 16PB017-01025 | 1 | 55 | 55 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g105053/) |
| E16 | Toggle switch | 1MS1-T1-B1-M1-Q-N | 1 | 146 | 146 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g103774/) |
| E17 | Arduino Micro | Arduino, A000053 | 1 | 3,500 | 3,500 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g108286/) |
| E18 † | H-bridge motor driver module, for switching the latching valve C7 | Akizuki AE-DRV8832 (TI DRV8832) | 1 | 210 | 210 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/g/g106375/) |

### Optional parts

| Part no. | Component | Manufacturer / part number | Qty | Unit (JPY) | Total (JPY) | Supplier (link) |
|---|---|---|---:|---:|---:|---|
| C5 | MX Series II 10 Position/11 Port Selector Valve | IDEX Health & Science, MXX778-605 | 1 | 424,800 | 424,800 | Wakenyaku ([product info](https://www.avantorsciences.com/ca/en/product/16132936/rheodyne-mxx-low-pressure-valves-mx-series-ii-idex-health--science)) |
| C3-High | Electro-pneumatic regulator (high pressure) | SMC, ITV0050-2BL | 2 | 27,980 | 55,960 | [MonotaRO](https://www.monotaro.com/s/?c=&q=ITV0050-2BL) (search) |

- **C3-High:** use in place of C3 for high-pressure applications (up to 900 kPa), together with an external gas source such as a nitrogen cylinder.
- **C5:** an external selector valve for multiplexed reagent delivery (e.g., HybISS); it is not part of the MiSA device.

### Total cost

| Configuration | Total (JPY) |
|---|---:|
| Two-regulator configuration (C3 × 2, SV1 × 2) | 282,840 |
| 10-channel configuration (C3 × 1, SV1 × 10) | 333,916 |

Totals are for the MiSA device itself. They include the additional parts (SV5, T14) and exclude the optional parts (C3-High, C5) and the part without a listed price (T13).

### Additional parts not listed in Table S3

| Part no. | Component | Manufacturer / part number | Qty | Unit (JPY) | Total (JPY) | Supplier (link) |
|---|---|---|---:|---:|---:|---|
| SV5 | Connector for solenoid valve SV1 (150 mm lead) | SMC, S070-14A | 2/10 | 109 | 218/1,090 | [MonotaRO](https://www.monotaro.com/p/2936/2225/) |
| T14 | PEEK Luer adapter, female Luer to 1/4-28 UNF female (connects φ3 mm tubes to 1/16" tubes) | PS6601 (AS ONE 64-9347-02) | 2/10 | 7,000 | 14,000/70,000 | [AsOne](https://axel.as-1.co.jp/asone/d/64-9347-02/) |

### Changes from the published bill of materials

- **C1** (Metal case): Part number, price and supplier updated (was MS133-21-28GS, 11,352 JPY, RS Components).
- **C3** (Electro-pneumatic regulator): Quantity is 2 or 1 depending on the configuration (was 1).
- **C6** (Flow sensor): Supplier added (DigiKey).
- **C7** (Latching solenoid valve): Replaced FLV-2-N1F (unstable in continuous operation) with NLV-2-N1G, 5 VDC coil, PEEK.
- **SV1** (Solenoid valve): Part number, price and supplier updated (was S070B-5BC, 2,590 JPY, MISUMI); S070B-5BC-M3 × 2 for the two-regulator configuration, S070B-5BC × 10 for the 10-channel configuration.
- **T6** (Tube fitting, 3 mm to M3): Unit price updated; sold in bags of 10 at 1,898 JPY.
- **T8** (Tube adapter): Quantity updated (was 1).
- **T9** (PTFE tube): Replaced with a 1 m roll from MonotaRO (was 0.5 mm × 1.59 mm × 10 m, 8,170 JPY, AsOne; maker name corrected from Chukyo).
- **E2** (Digital-to-analog converter): Total corrected (was 965 JPY).
- **E3** (10 kΩ resistor): Quantity updated to match circuit ver 1.0.0 (was 11).
- **E4** (100 Ω resistor): Quantity updated to match circuit ver 1.0.0 (was 11).
- **E5** (Diode): Unit price corrected.
- **E6** (N-channel MOSFET): Quantity updated (was 10).
- **E8** (Terminal block, 2P): Supplier changed (was Alphaplus Connectors & Cables Corp.).
- **E9** (Terminal block, 3P): Supplier changed (was Alphaplus Connectors & Cables Corp.).
- **E11** (0.1 µF capacitor): Quantity updated (was 25).
- **E12** (10 µF 50 V electrolytic capacitor): Replaced 16 V part (16MH710MEFC4X7); rating must exceed 24 V.
- **E13** (47 µF 25 V electrolytic capacitor): Quantity updated to match circuit ver 1.0.0 (was 10).
- **E18** (H-bridge motor driver module, for switching the latching valve C7): Added; the latching valve switches on a reversal of supply polarity, so the two H-bridge inputs are driven from the two digital outputs the software already uses for it (channels DO11 and DO12 in `open_single_valve`).
- **C3-High** (Electro-pneumatic regulator): Part number corrected (was ITV0005-2BL); moved to optional parts.

Supplier names link to the product page; "product info" links go to the maker's page, and "(search)" marks links that open the supplier's search results for the part number, so check that the item matches before ordering.

## HybISS-MiSA
To automate HybISS protocol with MiSA, we integrate the MiSA with a selector valve (IDEX Health & Science, MXX778-605), a ThermoPlate, and a microscope via pycromanager.
install [pycromanager](https://pycro-manager.readthedocs.io/en/latest/index.html) for micro-manager, [pymobus](https://pypi.org/project/pymodbus/) for Thermoplate, and [pytest](https://pypi.org/project/pytest/).


### Sequence file format

A sequence file is a plain text file with one step per line, optionally preceded by header lines. Blank lines are ignored.

#### Step line

```
<valve>,<value><mode>,<stop><unit>[,<Kp>;<Ki>;<Kd>[,<a|l><tolerance>per[,<duration>s]]][,img]
```

Example: `P01,200u,400u,0.16;0.022;0.1`

-　**[valve]**: `P` followed by the two-digit decimal valve position, `P01`-`P10`. It is converted to hex when the selector valve is addressed.
-　**[value][mode]**: the mode letter decides what the number means. `p` = Pa (open loop), `u` = uL/min (closed-loop PID), `a` = acquire images (specify the MDA and position files in advance), `c` = Celsius x 10 for the ThermoPlate.
  `50p` = 50 Pa, `50u` = 50 uL/min, `0a` = acquire, `400c` = 40.0 C.
-　**[stop][unit]**: the stop condition. `s` = seconds, `u` = uL.
-　**[Kp;Ki;Kd]** (optional): PID parameters, separated by semicolons. They carry over to later steps until another line changes them.
-　**[stability watchdog]** (optional, requires the PID field, `u` mode only): `<a|l><tolerance>per[,<duration>s]`. `a` aborts the sequence (closes the valves, stops PID, pops up a message); `l` only logs a warning. It flags a step when the flow rate is outside +/-tolerance% of the setpoint for 70% of a trailing window (10s by default, or the duration given). The watchdog arms once the flow first enters the band, so filling a dry line does not trigger it; if the band is not reached within 120s of opening the valve, that is flagged instead as a blocked or empty line. Omit it to leave the watchdog off.
-　**img** (optional, always the last field): posts a screenshot to Slack when the step completes. Off by default.

#### Header lines (all optional)

Put these before the first step, in any order. Each is consumed and is not shown as a step.

| Line | Effect |
|---|---|
| `a30kPa,60s` | Sequence-wide pressure ceiling: abort if the pressure stays above 30 kPa for a continuous 60s at any point in the run, whatever step or mode is active. Protects the sample from prolonged high-pressure exposure. Use `l` in place of `a` to log only. |
| `a2.5AI8,30s` | The same for the water sensor on analog input 8: abort if the reading stays above 2.5 for 30s. Needs `WATER_SENSOR` enabled in `config.py`. `l` logs only. |
| `U06SFM9T6R3` | A Slack user ID. The person is mentioned in the first message of the run's Slack thread. |

#### Examples

-　`P01,30u,50u,0.16;0.022;0.1,a50per,10s`: flow rate of 30 uL/min until 50 uL has been pumped; abort if the flow strays outside +/-50% of 30 uL/min for more than 10s (after first reaching that band).
-　`P01,0u,20s`: valve position 01 with a flow rate of 0 uL/min for 20s.
-　`P03,400c,0s`: set the ThermoPlate temperature to 40.0 C.
-　`P02,200u,4000u,0.16;0.022;0.1,img`: 200 uL/min until 4000 uL, and post a screenshot to Slack when the step finishes.
