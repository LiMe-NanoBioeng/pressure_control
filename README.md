# MiSA as an automated microfluidic controller
![MiSA system](https://static.wixstatic.com/media/ac6344_fcc36213162a4f77aa4f625d5739c330~mv2.png)
## MiSA
MiSA is an open-source device for [microfluidic sequence automation](https://pubs.rsc.org/en/content/articlelanding/2025/lc/d5lc00551e/unauth). 
MiSA offers flexible and multiplexed fluid control for various applications, providing a constant flow rate via pressure-based feedback control with 10-plex capability and transient flow by rapidly opening and closing pressure valves. The detailed build instructions are [here](https://www.rsc.org/suppdata/d5/lc/d5lc00551e/d5lc00551e1.pdf).

MiSA works on GUI-based Python code that communicates with devices through an Arduino micro via a serial connection using pySerial.
We provide the program for the Arduino micro as [another repository](https://github.com/LiMe-NanoBioeng/Arduino-to-DAQ.git).

### Update:

-　The part E12 (as printed C1 on the PCB board) in the parts list was incorrect. The 10 uF electrolytic capacitor needs a rated voltage higher than 24 V. Use sometihg like 50PX10MEFC5X11.  
-　The parts list is missing connectors (S070-14A, SMC) for the solenoid valves (S070B-5BC, SMC).  
-　The latching valve (FLV2-N1F, Takasago Electric) becomes unstable when continuously operated. We recommend NLV-2-N1G (Takasago Electric) instead of FLV2-N1F.  
-　We use PEEK Luer-lock-adapters [PS6601](https://www.isis-ltd.co.jp/product/tube-connector-valve/adapter-connector/A107) to connect phi3 tubes to 1/16" tubes.  

### Circuit Design
-[ver 1.0.0](https://ac63445c-dd2d-48c4-b03c-9c81ed2f14bc.usrfiles.com/ugd/ac6344_7c2367e04c394b84b0bb4f0bfbd53f81.pdf).  
[Schematic with bill-of-materials part numbers](hardware/MiSA_circuit_v1.0.0_with_BOM_refs.pdf) · [Fabrication data (Gerber + drill, zip)](hardware/MiSA_PCB_v1.0.0_gerber.zip) · [files](hardware/pcb_v1.0.0/)  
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

This list supersedes Table S3 of the [Supporting Information](https://www.rsc.org/suppdata/d5/lc/d5lc00551e/d5lc00551e1.pdf) of Murai et al., *Lab Chip* (2025). Last updated: 2026-07-07. Prices are in Japanese yen (JPY) at the time of purchase and are for reference only.

Part-number prefixes indicate where each part is used: **C** = controller box, **SV** = solenoid valve array, **T** = tubing, **E** = electric circuit. Parts marked † have changed since the published Table S3 (see [Changes from the published bill of materials](#changes-from-the-published-bill-of-materials)).

Where a quantity is given as *a*/*b*, the first number is for the **two-regulator configuration** (two electro-pneumatic regulators, two solenoid valves) and the second for the **10-channel configuration** (one electro-pneumatic regulator, ten solenoid valves).

| Part no. | Component | Manufacturer / part number | Qty | Unit (JPY) | Total (JPY) | Supplier (link) |
|---|---|---|---:|---:|---:|---|
| C1 † | Metal case | Takachi Electronics, enclosure MS133-21-23B | 1 | 11,980 | 11,980 | [MonotaRO](https://www.monotaro.com/s/?c=&q=MS133-21-23B) (search) |
| C2 | Miniature DC diaphragm pump | Denso Sangyo, DSA-2FT-24 | 1 | 8,990 | 8,990 | [MonotaRO](https://www.monotaro.com/s/?c=&q=DSA-2FT-24) (search) |
| C3 † | Electro-pneumatic regulator | SMC, ITV0010-2CS | 2/1 | 24,900 | 49,800/24,900 | [MISUMI](https://my.misumi-ec.com/vona2/detail/221006462250/) |
| C4 | Syringe filter | Sartorius, Minisart RC4 | 1 | 7,498 | 7,498 | [MonotaRO](https://www.monotaro.com/s/?c=&q=Minisart%20RC4) (search) |
| C6 † | Flow sensor (0–1000 µL/min) | Sensirion, LG16-1000D | 1 | 97,881 | 97,881 | [DigiKey](https://www.digikey.jp/en/products/detail/sensirion-ag/LG16-1000D/11568855) |
| C7 † | Latching solenoid valve | Takasago Electric, NLV-2-N1G (5 VDC, PEEK) | 1 | 18,550 | 18,550 | Wakenyaku ([product info](https://takasago-fluidics.com/products/diaphragm-valve-nlv-series-pps-body-2-way-orifice-0-4-mm)) |
| SV1 † | Solenoid valve | SMC, S070B-5BC-M3 / S070B-5BC | 2/10 | 3,398/2,898 | 6,796/28,980 | [MonotaRO](https://www.monotaro.com/p/2936/2611/) (2-valve) / [MonotaRO](https://www.monotaro.com/p/2936/2602/) (10-valve) |
| SV2 | Solenoid valve manifold | SMC, SS073B01-10C | 1 | 1,990 | 1,990 | [MISUMI](https://jp.misumi-ec.com/vona2/result/?Keyword=SS073B01-10C) (search) |
| SV3 | Screw | SMC, AXT632-106A-1 | 1 | 134 | 134 | [MISUMI](https://jp.misumi-ec.com/vona2/result/?Keyword=AXT632-106A-1) (search) |
| SV4 | Bracket | SMC, S070B-80A-3 | 1 | 1,790 | 1,790 | [MISUMI](https://jp.misumi-ec.com/vona2/result/?Keyword=S070B-80A-3) (search) |
| T1 | OD 6 mm urethane tube | TU0604B-20, 6 mm × 4 mm × 20 m | 1 | 2,190 | 2,190 | [MonotaRO](https://www.monotaro.com/s/?c=&q=TU0604B-20) (search) |
| T2 | Tube fitting, 4 mm to 6 mm | MPG6-4 | 1 | 199 | 199 | [MonotaRO](https://www.monotaro.com/s/?c=&q=MPG6-4) (search) |
| T3 | OD 4 mm urethane tube | UB0425-20-B, 4 mm × 2.5 mm × 20 m | 1 | 949 | 949 | [MonotaRO](https://www.monotaro.com/s/?c=&q=UB0425-20-B) (search) |
| T4 | Syringe filter | Minisart RC4 | 1 | 7,498 | 7,498 | [MonotaRO](https://www.monotaro.com/s/?c=&q=Minisart%20RC4) (search) |
| T5 | Tube fitting, 4 mm to M5 | PC4-M5 | 1 | 199 | 199 | [MonotaRO](https://www.monotaro.com/s/?c=&q=PC4-M5) (search) |
| T6 | Tube fitting, 3 mm to M3 | BF3BU-M3 | 10 | 159 | 1,590 | [MonotaRO](https://www.monotaro.com/s/?c=&q=BF3BU-M3) (search) |
| T7 | OD 3 mm urethane tube | UB0320-20-B, 3 mm × 2 mm × 20 m | 1 | 869 | 869 | [MonotaRO](https://www.monotaro.com/s/?c=&q=UB0320-20-B) (search) |
| T8 † | Tube adapter | IDEX, Female Luer to 10-32 Female | 2 | 4,900 | 9,800 | GL Science |
| T9 † | PTFE tube | Chukoh Chemical Industries, TUF-100, 0.5 mm ID × 1.5 mm OD × 1 m | 1 | 239 | 239 | [MonotaRO](https://www.monotaro.com/p/3760/8584/) |
| T10 | Minuscule silicone plug | AsOne, 1-9662-05 | 10 | 37 | 370 | [AsOne](https://axel.as-1.co.jp/asone/d/1-9662-05/) |
| T11 | PEEK tubing, green, 1/16" OD × 0.030" ID × 5 ft | IDEX Health & Science, 1533 | 1 | 7,020 | 7,020 | Wakenyaku ([product info](https://www.idex-hs.com/store/product-detail/peek_tubing_green_1_16_od_x_030_id_x_5ft)) |
| T12 | 1/16"-to-0.5 mm adapter sleeves for ICT tubes | Institute of Microchemical Technology, ICT-16S | 4 | 900 | 3,600 | Institute of Microchemical Technology Co., Ltd. |
| T13 | PEEK tube, 0.5 mm OD × 0.3 mm ID × 10 m | Institute of Microchemical Technology, ICT-30P | 1 | — | — | Institute of Microchemical Technology Co., Ltd. |
| E1 | Printed circuit board | MiSA PCB (see Circuit Design) | 1 | 700 | 700 | [PCBWay](https://www.pcbway.com/) (search) |
| E2 † | Digital-to-analog converter | Analog Devices, LTC2645CMS-L8#PBF | 1 | 1,129 | 1,129 | [DigiKey](https://www.digikey.jp/en/products/detail/analog-devices-inc/LTC2645CMS-L8-PBF/4931885) |
| E3 † | 10 kΩ resistor | MFS25F10KB | 14 | 3 | 42 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=MFS25F10KB) (search) |
| E4 † | 100 Ω resistor | CF25J100RB | 14 | 1 | 14 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=CF25J100RB) (search) |
| E5 † | Diode | 1N4007 | 1 | 3 | 3 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=1N4007) (search) |
| E6 † | N-channel MOSFET | Isahaya Electronics, INKA114AS1-T112 | 13 | 40 | 520 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=INKA114AS1) (search) |
| E7 | Pin socket | FHU-1x42SG | 1 | 80 | 80 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=FHU-1x42SG) (search) |
| E8 † | Terminal block, 2P | TB111-2-2-E-1-1 | 10 | 35 | 350 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=TB111-2-2-E-1) (search) |
| E9 † | Terminal block, 3P | TB111-2-3-E-1-1 | 4 | 50 | 200 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=TB111-2-3-E-1) (search) |
| E10 | 1.65 mm DC jack | 2DC0005I100 | 1 | 25 | 25 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=2DC0005I100) (search) |
| E11 † | 0.1 µF capacitor | RDER72E104K2K1H03B | 5 | 10 | 50 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=RDER72E104K2K1H03B) (search) |
| E12 † | 10 µF 50 V electrolytic capacitor (printed C1 on the PCB) | 50PX10MEFC5X11 | 1 | 10 | 10 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=50PX10MEFC5X11) (search) |
| E13 † | 47 µF 25 V electrolytic capacitor | 25MH747MEFC6.3X7 | 1 | 10 | 10 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=25MH747MEFC6.3X7) (search) |
| E14 | Voltage regulator | NJM7809FA | 1 | 50 | 50 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=NJM7809FA) (search) |
| E15 | Heat sink | 16PB017-01025 | 1 | 60 | 60 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=16PB017-01025) (search) |
| E16 | Toggle switch | 1MS1-T1-B1-M1-Q-N | 1 | 80 | 80 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=1MS1-T1-B1-M1-Q-N) (search) |
| E17 | Arduino Micro | Arduino, A000053 | 1 | 3,560 | 3,560 | [Akizuki Denshi Tsusho](https://akizukidenshi.com/catalog/goods/search.aspx?search=x&keyword=A000053) (search) |

### Optional parts

| Part no. | Component | Manufacturer / part number | Qty | Unit (JPY) | Total (JPY) | Supplier (link) |
|---|---|---|---:|---:|---:|---|
| C5 | MX Series II 10 Position/11 Port Selector Valve | IDEX Health & Science, MXX778-605 | 1 | 424,800 | 424,800 | Wakenyaku ([product info](https://www.avantorsciences.com/ca/en/product/16132936/rheodyne-mxx-low-pressure-valves-mx-series-ii-idex-health--science)) |
| C3-High | Electro-pneumatic regulator (high pressure) | SMC, ITV0050-2BL | 2 | 24,900 | 49,800 | [MonotaRO](https://www.monotaro.com/s/?c=&q=ITV0050-2BL) (search) |

- **C3-High:** use in place of C3 for high-pressure applications (up to 900 kPa), together with an external gas source such as a nitrogen cylinder.
- **C5:** an external selector valve for multiplexed reagent delivery (e.g., HybISS); it is not part of the MiSA device.

### Total cost

| Configuration | Total (JPY) |
|---|---:|
| Two-regulator configuration (C3 × 2, SV1 × 2) | 261,033 |
| 10-channel configuration (C3 × 1, SV1 × 10) | 315,189 |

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
- **C3-High** (Electro-pneumatic regulator): Part number corrected (was ITV0005-2BL); moved to optional parts.

Supplier names link to the product page; "product info" links go to the maker's page, and "(search)" marks links that open the supplier's search results for the part number, so check that the item matches before ordering.

## HybISS-MiSA
To automate HybISS protocol with MiSA, we integrate the MiSA with a selector valve (IDEX Health & Science, MXX778-605), a ThermoPlate, and a microscope via pycromanager.
install [pycromanager](https://pycro-manager.readthedocs.io/en/latest/index.html) for micro-manager, [pymobus](https://pypi.org/project/pymodbus/) for Thermoplate, and [pytest](https://pypi.org/project/pytest/).


### Sequece file format
"P01,200u,400u,0.16;0.022;0.1" are respectively [Valve position],[parameter1&mode],[parameter2&unit],[P,I,D parameters].

-　[parameter1&mode] The parameter1 is an integer number for the condition. The mode can be p, u, a, or c, which respectively stand for Pa, uL/min, acquisition, or Celsius, respectively.  
50p means 50Pa. 50u meands 50uL/min. 0a means acquire images (specify MDA and position files in advance),500c means 50.0 celsius.   
-　[parameter2&unit]: The parameter2 is an integer number for a stop condition. The unit can be u or s, which mean uL or seconds.  
-　[P,I,D parameters]: The P,I,D parameters are paramters for PID control.  
-　[stability watchdog] (optional, requires the P,I,D field to be present): "\<a|l\>\<tolerance\>per[,\<duration\>s]". Only applies to 'u' mode steps. 'a' aborts the sequence (closes valves, stops PID, pops up a message) if the flow rate stays outside +/-tolerance% of the setpoint for longer than duration seconds; 'l' just logs a warning instead of aborting. The watchdog arms once flow first enters the tolerance band, so filling an empty line doesn't trigger it (default 120s allowed to first reach the band). Omit entirely to leave the watchdog off (default, and the only behavior for all pre-existing sequence files).

### Sequence-wide pressure limit (optional)
Put a line like "a30kPa,60s" as the very **first line** of the file, before any step, to abort (or "l30kPa,60s" to just log) if pressure stays above 30 kPa for a continuous 60s at any point in the run — regardless of which step or mode is active. Protects the sample from prolonged high-pressure exposure. Omit this line entirely to leave it disabled.

example: 
-　P01,30u,50u,0.16;0.022;0.1,a50per,10s: flow rate of 30 uL/min until 50 uL has been pumped; abort if flow strays outside +/-50% of 30 uL/min for more than 10s (after first reaching that band).  
-　P01,0u,20s: This means at valve position 01 with a flow rate of 0 uL/min for 20s.  
-　P03,400c,0s: This means setting temerature of the thermoplate at 40.0c.  





