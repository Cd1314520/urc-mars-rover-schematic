# Harness Pin Map (Task 2b): every board-to-board cable, pin by pin

Date: 2026-12-01. Companion to `TASK5_ROVER_PROTECTION.md` sections 6-7 and `CONNECTOR_BOM.md` (Task 2a). Connector IDs, families and pin counts are taken from those two files unchanged; Chris's Comms IDs J1-J10 and cables W1-W15 are kept as numbered in `TASK5_COMMS_NAVI_PROTECTION.md` [S2] and `CAN_AND_HARNESS.md` [S3].

**How to read a row.** `board : connector : pins` on each end. Pins are listed **in the same order** in the From, To, Signal and Color cells, so the n-th pin on the left goes to the n-th pin on the right. `X..` = in-line connector at the bay wall (pin numbers are the same on both halves, DTx06 plug on the source side, DTx04 receptacle on the far side, section 6). Net names are the KiCad names where the sheet has them.

**Marking.** Every value has a source tag. **EST** = own estimate. **TBD** = not known yet; the Notes cell says what to check. "Assemble when" says which board revision the cable fits.

**Change 2026-12-30** (sheets PDP, PDP_Protection, Compute, Robo Arm): W1 contact rating, W2 at 19 V, W18 to K202, W19 and W20 net names, W53a JST PH 4 at J603 and CAN_GND, new W56-W58. Reasons: `Integration/PDP_PROTECTION_NOTES.md`.

## 1. Wire colour scheme (proposed, EST; team to confirm)

Extends rule 6.1-5 (red +24 V, orange +12 V, yellow +5 V, black GND).

| Net type | Colour | Notes |
|---|---|---|
| +24 V (battery, drive, arm, science, E-stop loop) | red | E-stop loop wires all red, identified by W19-n markers |
| +19 V (Jetson, only if the 19 V option is chosen) | violet | |
| +12 V | orange | |
| +5 V | yellow | |
| +3.3 V supply | pink | only W38/W39 |
| GND / DC- / return | black | |
| Motor output M_A / M_B (H-bridge, polarity reverses) | brown / blue | not red/black, because neither lead is a fixed + or - |
| CAN_H / CAN_L (twisted pair) / CAN_GND | yellow / green / black | yellow here is a 22-26 AWG twisted pair, never in a power housing |
| UART: the line named `*_TX` / `*_RX` | blue / white | named from the module's side (GPS_TX = GPS output) |
| I2C SDA / SCL | gray / brown | |
| Interrupt, PPS, status (IMU_INT1, GPS_PPS, K_AUX) | white with black stripe | if striped wire is not stocked: white + label |
| PWM / DIR (driver control) | blue / white | |
| Encoder A / B | blue / white | channel-to-letter TBD (section 3.4) |
| LED low-side R / G / B | gray / green / blue | |
| Contactor aux (dry contact) | white | |
| Off-the-shelf cables (USB, Ethernet) | as bought | |

## 2. Pin map, one row per cable

| Cable | From board : connector : pin | To board / module : connector : pin | Signal / net (KiCad name) | AWG | Colour | Length EST | Notes | Ends |
|---|---|---|---|---|---|---|---|---|
| W1 | PDP : J217 (Micro-Fit 2x3) : 1, 2, 3, 4, 5, 6 | Comms : J1 (Micro-Fit 2x3) : 1, 2, 3, 4, 5, 6 | +12V, +12V, +5V, GND, GND, GND [S2] | 18 | orange, orange, yellow, black, black, black | 0.4 m [S2] | 1:1. Single-contact-open check (TASK5 6.2): one +12 V contact open -> 6.58 A on one contact. Contact rating is **6.5 A** (6-circuit, all contacts powered, Molex PS-43045), so this is **101 %: FAIL**, and F208 10 A does not clear it. One GND open -> 4.03 A/contact (62 %); two GND open -> 8.06 A (124 %). Change the connector or limit the current: TBD. **Bench test TBD** (one contact removed, full load 30 min, temperature rise) | complete |
| W2 | PDP : J216 (Micro-Fit 2x2, both Jetson options) : 1, 3 (2, 4 empty) | Compute (Jetson dev kit) : J320 barrel 5.5 x 2.5 : centre, sleeve | +19V_JETSON, GND | 18 | violet, black | 0.4 m (section 5) | 19 V is drawn (U203, F207 4 A). Jack: centre positive, 9-20 V, 3.5 A max (NVIDIA SP-11324-001 3.8). Confirm the polarity with a meter before the first plug-in | complete |
| W3 | PDP : J218 (Micro-Fit 1x3) : 1, 2, 3 | Compute : J304 (Micro-Fit 1x3) : 1, 2, 3 | +5V_LOGIC, GND, key (empty) | 18 | yellow, black, — | 0.3 m (section 5) | pin 3 empty on both ends (key, 6.1) | complete |
| W4 | Compute (Teensy 4.1) : J321 micro-USB B : VBUS, D-, D+, ID, GND | Compute (Jetson) : J322 USB-A : VBUS, D-, D+, —, GND | USB 2.0 data | cable | as bought | 0.3 m EST | Off-the-shelf cable [S3]. Cut the Teensy VIN-VUSB pads so the Jetson does not back-feed the Teensy [S3][S24] | complete |
| W5 | Comms : J9 (**JST PH 6**, TASK5 6.2 C9; P/N TBD) : 1, 2, 3, 4, 5, 6 | Compute (Jetson) : J301 40-position header, 6 used (**2x5 Dupont housing on pins 1-10 + 1x1 on pin 29**, 6.2 C12) : 10, 8, 3, 5, 29, 6 | GPS_TX, GPS_RX, IMU_SDA, IMU_SCL, IMU_INT1, GND | 24 | blue, white, gray, brown, white/black, black | <= 0.3 m (I2C, [S3]) | Full map in 3.1. Pins verified in `Compute_Logic.kicad_sch` (2026-12-01) and re-checked pin by pin (10, 8, 3, 5, 29, 6). J9 PH 6 header P/N TBD (BOM), pin numbers fixed | complete |
| W6 | Comms : J10 (JST XH 6) : 1, 2, 3, 4, 5, 6 | Compute : J303 (JST XH 6) : 1, 2, 3, 4, 5, 6 | RFD_TX, RFD_RX, LED_R, LED_G, LED_B, GND [S2] | 24 | blue, white, gray, green, blue, black | 0.3 m EST | 1:1. On the Compute PCB: RFD_TX -> Teensy 15 (RX3), RFD_RX -> 14 (TX3), LED_R/G/B -> 2/3/4 [S3]. Direction checked against W13: RFD_TX = RFD900x pin 9 output, RFD_RX = pin 7 input [S35], so radio TX reaches Teensy RX. Two blue wires: tag LED_B with a marker | complete |
| W7 | Compute : J302 (JST XH 3) : 1, 2, 3 | Arm : J602 (JST XH 3) : 1, 2, 3, via X7 (DTM 3) : 1, 2, 3 | CAN_H, CAN_L, GND | 22 TP + 22 | yellow, green, black | 1.0 m EST | CAN termination: see 3.3 | complete |
| W8 | Compute (Jetson) : RJ45 Ethernet | Comms : Ethernet switch : any RJ45 port | Ethernet (8 wires, T568B) | Cat5e/6 | as bought | 0.5 m EST | Off-the-shelf [S3]. Module-side connector is a standard RJ45, so no pin choice | complete |
| W9 | Comms : Ethernet switch : RJ45 port | Comms : PoE injector (Tycon TP-DCDC-1224G) : data-in RJ45 (then PoE-out RJ45 -> sealed RJ45 bulkhead -> mast radio) | Ethernet (+ PoE after the injector) | Cat5e/6 outdoor | as bought | 1.5 m EST | [S3]. Three segments, each with both ends: (a) switch RJ45 -> Tycon **"RJ-45 Input (Data Only)"**; (b) Tycon **"RJ-45 Output (Data & Power)"** -> sealed RJ45 bulkhead (inside half); (c) bulkhead (outside half) -> mast radio. Tycon PoE-out pinout: 4, 5 = +Vdc, 7, 8 = -Vdc, 1, 2, 3, 6 data [S42]. **TBD (owner: Chris, Comms):** bulkhead P/N (must pass all 8 wires straight 1:1) and radio input jack / PoE polarity (radio model TBD). Live RJ45: never plug segment (b)/(c) into a non-PoE port (6.2 R5) | **TBD** (see Notes) |
| W10 | Compute (Jetson) : USB-A | Comms : powered USB hub : upstream port | USB data | cable | as bought | 0.3 m EST | Off-the-shelf [S3]. **TBD (owner: Chris, Comms):** hub model -> upstream port type (USB-B / micro-B / C) -> buy matching cable | **TBD** (see Notes) |
| W11 | Comms : J4 (Micro-Fit 1x4) : 1, 2, 3, 4 | RGB status LED (exterior) : leads : +12V, R, G, B, via X11 (DT 4) : 1, 2, 3, 4 | +12V, LED_R (low side), LED_G, LED_B [S2] | 18 | orange, gray, green, blue | 0.5 m [S2] | **TBD (owner: Chris, Comms):** LED model not chosen [S2]; check its lead count and common-anode (+12 V common, low-side R/G/B) wiring in its datasheet; module end = flying leads crimped into DT04-4P | **TBD** (see Notes) |
| W12 | Comms : J5 (Micro-Fit 1x2) : 1, 2 | LiDAR : power input : +, -, via X12 (DT 2) : 1, 2 | +12V_LIDAR, GND | 18 | orange, black | 1.0 m [S2] | **TBD (owner: Julia, LiDAR; Chris for J5):** LiDAR model not chosen, so its power connector and polarity are unknown; data cable separate (USB/Ethernet TBD) | **TBD** (see Notes) |
| W13 | Comms : J6 (JST XH 4) : 1, 2, 3, 4 | RFD900x : 2.54 mm header : 4, 2, 9, 7 | +5V_RFD, GND, RFD_TX, RFD_RX [S2] | 22 | yellow, black, blue, white | 0.15 m [S2] | Pin numbers 4 = +5V, 2 = GND, 9 = TX out, 7 = RX in: checked against the RFD900x datasheet V1.2 p.7 [S41]. Recheck the silk on the actual module before crimping | complete |
| W14 | Comms : J7 (Micro-Fit 1x3) : 1, 2, 3 | Powered USB hub : DC input : +, -, — | +5V, GND, key (empty) [S2] | 18 | yellow, black, — | 0.3 m [S2] | **TBD (owner: Chris, Comms):** hub model -> DC input jack type and polarity (likely a barrel; then a barrel pigtail with centre + checked by meter) | **TBD** (see Notes) |
| W15 | Comms : J8 (JST XH 5) : 1, 2, 3, 4, 5 | GPS Adafruit PA1616S breakout : pads VIN, GND, TX, RX, PPS | +5V, GND, GPS_TX, GPS_RX, GPS_PPS [S2] | 22 | yellow, black, blue, white, white/black | 1.5 m [S2] | Module end soldered to the breakout pads by name (pad numbers not used). **TBD (owner: Chris, Comms):** wall pass-through: [S3] says a Deutsch DT at the wall but no X15 is in CONNECTOR_BOM; decide if the GPS sits outside the bay (then add a 5-pin wall connector, not DT 4 / DT 6 already used) | **TBD** (see Notes) |
| W16 | Battery : BT201 / P200 (AS150U) : +, - | PDP : F201 line-side box lug (+); PDP : J201 (PP75) : 2 (-) | BAT+, GND (battery -) | 8 | red, black | 0.85 m total W16-W18 (section 5) | One pair that splits: + goes to F201, - to J201-2 | complete |
| W17 | PDP : F201 load-side box lug | PDP : K201 A1 stud (ring lug) | +24V_FUSED | 8 | red | (in W16 total) | Single conductor | complete |
| W18 | PDP : K202 A2 stud (ring lug) | PDP : J201 (PP75) : 1 | +24V_MAIN | 8 | red | (in W16 total) | Single conductor; shares the J201 PP75 housing with W16- | complete |
| W19 | PDP : J202 (DT 6, DT06-6S) : 1, 2, 3, 4, 5, 6 | E-stop panel : J250 (DT 6, DT04-6P) : 1, 2, 3, 4, 5, 6 | COIL_FEED, COIL+, REC_FEED (F217), REC_FEED_SW, spare, spare | 18 | red (markers W19-1 to -6) | 1.5 m (section 5) | 1:1. On the panel: 1 -> NC1 in, 2 <- NC1 out, 3 -> NC2 in, 4 <- NC2 out (7.8). Pins 5-6: 3rd E-stop contact TBD, else seal | complete |
| W20 | PDP : J203 (Mini-Fit Jr. 2x3, 6-position, 4 used) : 1, 2, 3, 4 (5, 6 empty) | Contactor K201 (EV200) : coil lead + (TE **red**), coil lead - (TE **black**), aux leads (TE **white**) | COIL+, COIL-, 24V_AUX, K1_AUX | 18 coil, 22 aux | red, black, white, white (TE lead colours [S38 in TASK5 6.2]) | TE coil leads 390 mm [S38]; splice need TBD at layout | **Leads (TE [S38]):** coil + = red, coil - = black, aux = white, coil leads 390 mm. **TBD (owner: Toka E-stop + Bryan PDP):** (1) measure K201-to-J203 path at layout: if <= 390 mm minus ~50 mm service loop (EST), crimp the TE leads directly into the 5557 6-position housing; otherwise butt-splice (heat-shrink) to 18 / 22 AWG extension; (2) TE lead AWG -> pick the Mini-Fit crimp for that AWG; (3) aux load is now 110-140 mA from 24V_AUX (R203 180 ohm), above the 100 mA / 8 V minimum. Cable housing P/N TBD | **TBD** (see Notes) |
| W21 | PDP : J204 (JST XH 2) : 1, 2 | Compute : J310 (JST XH 2) : 1, 2 | K_AUX, GND | 22 | white/black, black | 0.3 m EST | 1:1 | complete |
| W22 | PDP : J211 (PP45) : 1, 2 | MDDS30 #1 : J411 screw terminal : B+, B- | +24V_DRV1, GND | 12 | red, black | 0.4 m (section 5) | Ferrules on the MDDS30 end; max wire size of the terminal TBD [S8] | complete |
| W23 | PDP : J212 (PP45) : 1, 2 | MDDS30 #2 : J421 : B+, B- | +24V_DRV2, GND | 12 | red, black | 0.4 m | as W22 | complete |
| W24 | PDP : J213 (PP45) : 1, 2 | MDDS30 #3 : J431 : B+, B- | +24V_DRV3, GND | 12 | red, black | 0.4 m | as W22 | complete |
| W25 | MDDS30 #1 : J412 (MLA, MLB) : 1, 2 | Motor M1 LF : lead +, lead -, via X25 (DTP 4) : 1, 2 (3, 4 sealed) | M1_A, M1_B | 14 | brown, blue | 1.5 m (section 5) | **TBD (owner: Krishna drivetrain, motor part by Steven):** read the E-S Motor 60D [S27] lead colours and lead AWG; if leads are < 14 AWG or not long enough to reach X25, add a splice. Which lead is + does not matter (H-bridge): if the wheel turns the wrong way, fix in firmware, not by re-pinning | **TBD** (see Notes) |
| W26 | MDDS30 #1 : J413 (MRA, MRB) : 1, 2 | Motor M2 RF : lead +, lead -, via X26 (DTP 4) : 1, 2 | M2_A, M2_B | 14 | brown, blue | 1.5 m | as W25 | **TBD** (see Notes) |
| W27 | MDDS30 #2 : J422 : 1, 2 | Motor M3 LM : lead +, lead -, via X27 (DTP 4) : 1, 2 | M3_A, M3_B | 14 | brown, blue | 1.5 m | as W25 | **TBD** (see Notes) |
| W28 | MDDS30 #2 : J423 : 1, 2 | Motor M4 RM : lead +, lead -, via X28 (DTP 4) : 1, 2 | M4_A, M4_B | 14 | brown, blue | 1.5 m | as W25 | **TBD** (see Notes) |
| W29 | MDDS30 #3 : J432 : 1, 2 | Motor M5 LR : lead +, lead -, via X29 (DTP 4) : 1, 2 | M5_A, M5_B | 14 | brown, blue | 1.5 m | as W25 | **TBD** (see Notes) |
| W30 | MDDS30 #3 : J433 : 1, 2 | Motor M6 RR : lead +, lead -, via X30 (DTP 4) : 1, 2 | M6_A, M6_B | 14 | brown, blue | 1.5 m | as W25 | **TBD** (see Notes) |
| W31 | Compute : J305 (JST XH 7) : 2, 3, 4, 5, 1, 6, 7 | MDDS30 #1 : J414 Grove : 1, 2 ; J415 Grove : 1, 2 ; J414 : 4 ; J415 : 4 ; — | DRV1_PWM1, DRV1_PWM2, DRV1_DIR1, DRV1_DIR2, GND, GND, NC | 24 | blue, blue, white, white, black, black, — | 0.4 m EST | Y-split 7 -> 4 + 4 (7.3). Grove pin 3 on both = NC. **TBD (owner: Krishna + firmware):** before power-up check Grove pin order on the MDDS30 silk, SW3-SW6 setting, stop level while the Teensy is in reset, per-channel direction (7.3) | **TBD** (see Notes) |
| W32 | Compute : J306 (XH 7) : 2, 3, 4, 5, 1, 6, 7 | MDDS30 #2 : J424 : 1, 2 ; J425 : 1, 2 ; J424 : 4 ; J425 : 4 ; — | DRV2_PWM1, DRV2_PWM2, DRV2_DIR1, DRV2_DIR2, GND, GND, NC | 24 | as W31 | 0.4 m EST | as W31 | **TBD** (see Notes) |
| W33 | Compute : J307 (XH 7) : 2, 3, 4, 5, 1, 6, 7 | MDDS30 #3 : J434 : 1, 2 ; J435 : 1, 2 ; J434 : 4 ; J435 : 4 ; — | DRV3_PWM1, DRV3_PWM2, DRV3_DIR1, DRV3_DIR2, GND, GND, NC | 24 | as W31 | 0.4 m EST | as W31 | **TBD** (see Notes) |
| W34 | PDP : J214 (**screw terminal**, 6.2 C7) : 1, 2 | Arm : J601 (**screw terminal**, 6.2 C7) : 1, 2, via X34 (DTP 2) : 1, 2 | +24V_ARM, GND | 12 | red, black | 1.0 m (section 5) | 1:1 | complete |
| W35 | PDP : J219 (Micro-Fit 1x2) : 1, 2 | Science : J701 (Micro-Fit 1x2) : 1, 2, via X35 (DT 2) : 1, 2 | +12V_SCI, GND | 18 | orange, black | 1.0 m (section 5) | 1:1 | complete |
| W36 | PDP : J215 (Mini-Fit Jr. 2x2) : 1, 3 (2, 4 empty) | Science off-board actuator driver U710 : power input : +, -, via X36 (DT 3) : 1, 2 (3 sealed) | +24V_SCI, GND | 16 | red, black | 1.0 m (section 5) | **TBD (owner: Kaden, Science):** U710 not chosen, so its input connector is unknown. Check its input terminal type and wire range against 16 AWG. Not the Science PCB | **TBD** (see Notes) |
| W37 | Compute : J311 (JST XH 4) : 1, 2, 3, 4 | Science : J702 (Kaden J702, 4 pos) : 1, 2, 3, 4, via X37 (DTM 3) : 1, 2, 3 (pin 4 not carried) | GND, CAN_H, CAN_L, NC (J702-4 = CTRL_C_TBD) | 22 + 22 TP | black, yellow, green, — | 1.0 m EST | Re-pinned to match Kaden J702. Only if Science uses CAN (CAN vs UART TBD). **TBD (owner: Kaden, Science):** CAN option yes/no [S29]; if yes, Science fits the 120 ohm and Compute R301 becomes DNP (3.3) | **TBD** (see Notes) |
| W38 | Compute : J308 (JST XH 10) : pin list **TBD** | Encoder board L : J804 (revised board) : pin list **TBD** | **No harness yet** | 24 | — | 0.5 m EST | **No harness until the encoder board is revised to split the AMT103 5 V supply from the U801 (SN74LVC245A) 3.3 V supply; publish the pin table from the new schematic** (3.2). Today's board (GH 8, one shared VCC) must not be cabled to Compute. Owner: encoder board owner (TBD) with Krishna | **TBD** (see Notes) |
| W39 | Compute : J309 (JST XH 10) : pin list **TBD** | Encoder board R : J814 (revised board) : pin list **TBD** | **No harness yet** | 24 | — | 0.5 m EST | as W38 | **TBD** (see Notes) |
| W40 | Encoder board L : J801 (JST GH 4) : 1, 2, 3, 4 | AMT103 LF : AMT 5-pin connector : (A or B), (B or A), G, +5V; X unused, via X40 (DTM 4) : 1, 2, 3, 4 | WENC_CH1_PIN1, WENC_CH1_PIN2, GND, VCC | 26 at GH (SSHL-002T-P0.2 accepts 30-26 AWG only [JST eGH]; was 24-26), 22 pigtail at X40 | blue, white, black, yellow | 1.5 m EST | **TBD (owner: encoder board owner (TBD) + Krishna):** (1) which of CH pin 1 / 2 is A or B (unreadable in the PNG, REBUILD_NOTES; fix in firmware after a spin test); (2) AMT103 side: buy the Same Sky **CUI-435-1FT** prebuilt cable [S43] (recommended) or crimp the 5-position housing (AMP 3-640440-5 per REBUILD_NOTES); read the AMT103 pin numbers and the CUI-435 wire colours from [S31] / [S43] before crimping the DTM04-4P end. Full map 3.4 | **TBD** (see Notes) |
| W41 | Encoder board L : J802 (GH 4) : 1, 2, 3, 4 | AMT103 LM : as W40, via X41 (DTM 4) : 1, 2, 3, 4 | WENC_CH2_PIN1, WENC_CH2_PIN2, GND, VCC | as W40 | as W40 | 1.5 m EST | as W40 | **TBD** (see Notes) |
| W42 | Encoder board L : J803 (GH 4) : 1, 2, 3, 4 | AMT103 LR : as W40, via X42 (DTM 4) : 1, 2, 3, 4 | WENC_CH3_PIN1, WENC_CH3_PIN2, GND, VCC | as W40 | as W40 | 1.5 m EST | as W40 | **TBD** (see Notes) |
| W43 | Encoder board R : J811 (GH 4) : 1, 2, 3, 4 | AMT103 RF : as W40, via X43 (DTM 4) : 1, 2, 3, 4 | CH1 pin 1, CH1 pin 2, GND, VCC (board R) | as W40 | as W40 | 1.5 m EST | as W40 (board R is a second copy of the same sheet) | **TBD** (see Notes) |
| W44 | Encoder board R : J812 (GH 4) : 1, 2, 3, 4 | AMT103 RM : as W40, via X44 (DTM 4) : 1, 2, 3, 4 | CH2 pin 1, CH2 pin 2, GND, VCC (board R) | as W40 | as W40 | 1.5 m EST | as W40 | **TBD** (see Notes) |
| W45 | Encoder board R : J813 (GH 4) : 1, 2, 3, 4 | AMT103 RR : as W40, via X45 (DTM 4) : 1, 2, 3, 4 | CH3 pin 1, CH3 pin 2, GND, VCC (board R) | as W40 | as W40 | 1.5 m EST | as W40 | **TBD** (see Notes) |
| W46 | PDP : J220 (**Micro-Fit 2x4**, 2 used, 6.2 C11; positions TBD) : +12V, GND | Cooling fans : fan lead : +, - | +12V_FAN, GND | 18 | orange, black | 0.5 m EST | **TBD (owner: Hogan, cooling; Bryan for J220 positions):** fan model and count -> fan lead connector; J220 2x4 positions (6.2 C11, DECISION D10). If several fans: splice / small splitter near the fans; fan PWM/TACH go to Teensy 10/11 (sheet note), cable not numbered yet | **TBD** (see Notes) |
| W47 | Arm : J611 (screw terminal, 6.2 C8) : 1, 2 | ODrive S1 #1 : DC+ pad, DC- pad (or TB005-762-07BE screw terminal) | +24V_OD1, GND | 16 | red, black | 0.3 m EST | [S22]: "DC+- cannot tolerate reversed polarity" -> check polarity with a meter before first power-up. **TBD (owner: Ricky, Arm):** solder 16 AWG to the DC+ / DC- pads, **or** fit the optional TB005-762-07BE 7-position terminal [S22] (then record which positions are DC+ / DC- from the S1 power-pad table [S22]) | **TBD** (see Notes) |
| W48 | Arm : J612 (screw terminal, 6.2 C8) : 1, 2 | ODrive S1 #2 : DC+, DC- | +24V_OD2, GND | 16 | red, black | 0.3 m EST | as W47 | **TBD** (see Notes) |
| W49 | Arm : J613 (screw terminal, 6.2 C8) : 1, 2 | ODrive S1 #3 : DC+, DC- | +24V_OD3, GND | 16 | red, black | 0.3 m EST | as W47 | **TBD** (see Notes) |
| W50 | Arm : J614 (screw terminal, 6.2 C8) : 1, 2 | ODrive S1 #4 : DC+, DC- | +24V_OD4, GND | 16 | red, black | 0.3 m EST | as W47 | **TBD** (see Notes) |
| W51 | Arm : J615 (screw terminal, 6.2 C8) : 1, 2 | ODrive S1 #5 : DC+, DC- | +24V_OD5, GND | 16 | red, black | 0.3 m EST | as W47 | **TBD** (see Notes) |
| W52 | Arm : J616 (screw terminal, 6.2 C8) : 1, 2 | ODrive S1 #6 : DC+, DC- | +24V_OD6, GND | 16 | red, black | 0.3 m EST | as W47 | **TBD** (see Notes) |
| W53a | Arm : J603 (**JST PH 4**, B4B-PH-K-S / PHR-4) : 1, 2, 3 (4 = NC, cavity empty) | ODrive S1 #1 : J16 (JST GH 4) : 2, 3, 4 (pin 1 = 12V IN, cavity empty) | CAN_H, CAN_L, CAN_GND | 26 TP + 26 | yellow, green, black | 0.3 m EST | **J603 1 -> J16 2 (CAN_H), J603 2 -> J16 3 (CAN_L), J603 3 -> J16 4 (CAN_GND).** PH at J603 and GH at J16, so the cable fits one way only. ODrive J16/J17 pinout: 1 = 12V IN, 2 = CAN_H, 3 = CAN_L, 4 = GND (NC inside the S1) [S22a (quoted, page not re-opened)]. Not 1:1 by pin number. Pin 1 cavity stays empty: the optional logic 12 V input (10-14 V, referenced to DC- [S22]) is **not used**; using it needs its own design review. Termination and CAN_GND reference: 3.3 | complete |
| W53b | ODrive #1 : J17 (GH 4) : 2, 3, 4 (1 empty) | ODrive #2 : J16 (GH 4) : 2, 3, 4 (1 empty) | CAN_H, CAN_L, CAN_GND | 26 TP + 26 | yellow, green, black | <= 0.3 m EST | **2 -> 2, 3 -> 3, 4 -> 4 only; pin 1 (12V IN) cavity empty at both ends.** J16 and J17 have the same pinout [S22a]. Pre-crimped AGHGH28K305 leads [S22] may be used only after pulling the pin 1 wire (or cut it back and insulate) | complete |
| W53c | ODrive #2 : J17 (GH 4) : 2, 3, 4 (1 empty) | ODrive #3 : J16 (GH 4) : 2, 3, 4 (1 empty) | CAN_H, CAN_L, CAN_GND | 26 TP + 26 | yellow, green, black | <= 0.3 m EST | as W53b | complete |
| W53d | ODrive #3 : J17 (GH 4) : 2, 3, 4 (1 empty) | ODrive #4 : J16 (GH 4) : 2, 3, 4 (1 empty) | CAN_H, CAN_L, CAN_GND | 26 TP + 26 | yellow, green, black | <= 0.3 m EST | as W53b | complete |
| W53e | ODrive #4 : J17 (GH 4) : 2, 3, 4 (1 empty) | ODrive #5 : J16 (GH 4) : 2, 3, 4 (1 empty) | CAN_H, CAN_L, CAN_GND | 26 TP + 26 | yellow, green, black | <= 0.3 m EST | as W53b | complete |
| W53f | ODrive #5 : J17 (GH 4) : 2, 3, 4 (1 empty) | ODrive #6 : J16 (GH 4) : 2, 3, 4 (1 empty) | CAN_H, CAN_L, CAN_GND; bus end: `CAN 120R` switch ON on S1 #6 only (3.3) | 26 TP + 26 | yellow, green, black | <= 0.3 m EST | as W53b. Last segment of the bus; set the `CAN 120R` switch ON on ODrive #6, OFF on #1-#5 (3.3) | complete |
| W54 | Comms : J2 (**Micro-Fit 2x4**, 2 used, 6.2 C11; positions TBD) : +12V, GND | Ethernet switch : DC input : +, - | +12V_SW, GND | 18 | orange, black | 0.3 m EST | **TBD (owner: Chris, Comms):** switch DC input jack type and polarity (SWTC-GS105NA; [S2] says "input connector TBD"); pigtail to its plug. Comms J2 2x4 positions TBD (6.2 C11, DECISION D10) | **TBD** (see Notes) |
| W55 | Comms : J3 (**Micro-Fit 2x4**, 2 used, 6.2 C11; positions TBD) : +12V, GND | PoE injector Tycon TP-DCDC-1224G : DC input, **removable screw-type compression terminal (12 AWG max)** [S42] : +, - (as marked on the unit) | +12V_POE, GND | 18 | orange, black | 0.3 m EST | Tycon: 9-36 V DC in, dual inputs, 24 V passive PoE out [S42]; use one input, ferrules on 18 AWG. **TBD (owner: Chris, Comms):** J3 2x4 positions (DECISION D10); check the +/- marking on the unit before wiring | **TBD** (see Notes) |
| W56 | PDP : J205 (Mini-Fit Jr. 2x3, 6-position, 4 used) : 1, 2, 3, 4 (5, 6 empty) | Contactor K202 (EV200) : coil +, coil -, aux, aux | COIL+, COIL-, 24V_AUX, K2_AUX | 18 coil, 22 aux | red, black, white, white | as W20 | Same as W20. A swap of W20 and W56 only swaps the two contactors | **TBD** (see W20) |
| W57 | PDP : J206 (JST XH 2) : 1, 2 | Compute : J312 (JST XH 2) : 1, 2 | K_AUX2, GND | 22 | white/black, black | 0.3 m EST | 1:1. Same connector as W21: label both. A swap only swaps the two feedback signals | complete |
| W58 | PDP : K201 A2 stud (ring lug) | PDP : K202 A1 stud (ring lug) | 24V_K1_K2 | 8 | red | TBD (layout) | Single conductor between the two contactors | complete |

## 3. Details for the cables that need care

### 3.1 W5: Comms J9 (6-pin XH) -> Jetson 40-pin header J301

| Wire | Comms J9 pin | Net | Direction | Jetson J301 pin | Jetson function | Colour |
|---|---|---|---|---|---|---|
| 1 | 1 | GPS_TX | GPS -> Jetson | **10** | UART1_RX | blue |
| 2 | 2 | GPS_RX | Jetson -> GPS | **8** | UART1_TX | white |
| 3 | 3 | IMU_SDA | both | **3** | I2C bus 7 SDA | gray |
| 4 | 4 | IMU_SCL | Jetson -> IMU | **5** | I2C bus 7 SCL | brown |
| 5 | 5 | IMU_INT1 | IMU -> Jetson | **29** | GPIO01 | white/black |
| 6 | 6 | GND | — | **6** | GND | black |

Verified 2026-12-01 in `Integration/Compute_Logic.kicad_sch`: J301 is `Conn_02x20_Odd_Even` at (264.16, 104.14); labels `IMU_SDA` at pin 3, `IMU_SCL` at pin 5, `GPS_RX` at pin 8, `GPS_TX` at pin 10, `IMU_INT1` at pin 29 (positions match the symbol pin grid), GND symbols on pins 6, 9, 14, 20, 25, 30, 34, 39. Sheet note: "8 UART1_TX, 10 UART1_RX, 3/5 I2C bus 7, 29 GPIO01. Check vs NVIDIA P3768 spec" (source JetsonHacks). Any other GND pin (9, 14, ...) can replace pin 6 if pin 6 is taken. Jetson end = six single 2.54 mm Dupont housings (or one 2x20 housing), labelled with the pin number.

### 3.2 W38 / W39: Compute J308 / J309 -> encoder board

**Status: no harness until the encoder board is revised.** The board as drawn from the EasyEDA PNG has its MCU cable on **U802, JST GH 8**: pin 1 GND, pin 2 VCC, pins 8..3 = U801 B1..B6 (sheet note in `Wheel_Encoders.kicad_sch`). It has **one** supply, VCC, which feeds both the AMT103 encoders (3.6-5.5 V [S31]) and U801 SN74LVC245A (recommended VCC max 3.6 V [TI SN74LVC245A, https://www.ti.com/product/SN74LVC245A]); U801 outputs go straight to 3.3 V Teensy pins (REBUILD_NOTES REVIEW 1 and 3).

- The earlier bench adapter (Compute 5 V supply pin onto today's shared VCC) is **withdrawn** (2026-12-03). Do not build any cable between Compute J308 / J309 and today's GH 8 header.
- **Rule:** no harness until the encoder board is revised to split the AMT103 5 V supply from the U801 3.3 V supply (TASK5 7.7 / 13 item 1, P20). The W38 / W39 pin-by-pin table is then copied from the **new** encoder schematic, not from this document.
- Owner: encoder board owner (TBD) with Krishna (drivetrain); Compute side J308 / J309 pin order to be confirmed against the same new schematic.

### 3.3 W53 CAN chain, termination and CAN ground

- Header on every ODrive S1: J16 and J17, both SM04B-GHS-TB; mating GHR-04V-S, crimp SSHL-002T-P0.2, pre-crimped lead AGHGH28K305 [S22].
- **Pinout (J16 = J17):** 1 = 12V IN (optional logic supply, 10-14 V, referenced to DC- [S22]), 2 = CAN_H, 3 = CAN_L, 4 = GND (NC: "offers a common connection for the CAN bus ground; it is not connected internally" [S22]) [S22a pinout image (quoted, page not re-opened)].
- **W53a** (J603 -> ODrive #1 J16): 1 -> 2, 2 -> 3, 3 -> 4. J603 pin 4 (NC) and J16 pin 1 (12V IN) cavities stay empty. **W53b-f** (J17 -> next J16): 2 -> 2, 3 -> 3, 4 -> 4 only; pin 1 empty at both ends. Never wire pin 1 through: it would feed one ODrive's logic input from another plug.
- **Termination:** the S1 has an on-board 120 ohm resistor selected by the `CAN 120R` switch [S22b]. Set it **ON on ODrive #6 only**, OFF on #1-#5. The other bus end is **Compute R301** while Science is off the bus; if Science joins (W37), Science fits its 120 ohm and R301 becomes DNP (TASK5 7.2). No added resistor in a GH plug.
- **CAN_GND vs DC- (reference point):** the S1 CAN transceiver is referenced to **DC-** ("CAN is not isolated, CAN signals are referenced to DC-"; "connect CAN GND to DC- at the system ground star point" [S22b]). In our build CAN_GND = Compute signal GND (G1), carried by W7 -> J602 -> J603 pin 3 -> ODrive pin 4 chain; pin 4 is not connected inside the S1, so this wire only gives a common ground path between nodes. Each ODrive's reference is its own DC- pad (W47-W52 -> arm board GND -> PDP G0). G1 and G0 meet at **one** point only, the PDP join "J0" (TASK5 10, 10.1). Do **not** tie CAN_GND to DC- anywhere on the arm board or at ODrive #6: that would add a second join. The arm low-side FET offset (TASK5 10.1) is still an open DECISION item there.
- **Check before power-up (power off, all nodes plugged):** measure CAN_H to CAN_L at any free CAN plug: **about 60 ohm** = two 120 ohm ends ("The nominal bus resistance should be 60 ohms between CANH and CANL" [S22b]). About 120 ohm = one end missing; about 40 ohm = a third terminator left ON. Also check pin 1 to pin 4 on every W53 plug reads open (no 12 V path built in).
- Stub rule: W53b-W53f go J17 -> J16 directly (daisy chain), no T-splices.

### 3.4 W40-W45: AMT103 -> wall X40-X45 -> encoder board J801-J803 / J811-J813

| Encoder board CHn (GH 4) | X4n DTM 4 pin | AMT103 connector signal | Colour |
|---|---|---|---|
| 1 (encoder signal, A or B: **TBD**) | 1 | A or B (**TBD**) | blue |
| 2 (encoder signal, the other one) | 2 | B or A (**TBD**) | white |
| 3 GND | 3 | G | black |
| 4 VCC | 4 | +5V | yellow |
| — | — | X (index), not used | cut back |

- Board side: CH pin 1/2 = encoder signals with 10 k pull-ups, pin 3 GND, pin 4 VCC (sheet text). Which is A and which is B is **unreadable in the PNG**, so section 2 does not state it. Swapping A and B only reverses the count direction; fix it in firmware after the first spin test.
- AMT103 side: signals B, +5V, A, X, G on a 5-position AMP 3-640440-5 housing (REBUILD_NOTES, from AMT10 datasheet p.4). **Pin numbers TBD** (read [S31] p.4). Recommended build: buy the Same Sky **CUI-435-1FT** prebuilt cable [S43] (1 ft, AMT end already crimped), 6 on the rover + 1 spare (CONNECTOR_BOM buy list), and crimp its far end into the DTM04-4P. **TBD (owner: encoder board owner + Krishna):** CUI-435 wire colours and AWG from [S43] (DTM size-20 contacts take 20-24 AWG per BOM, TBD), and whether 1 ft reaches X40-X45 (else splice).
- TASK5 6.2 and 7.7 now also say CH pin 1 / pin 2 = encoder A / B with the order **TBD** (corrected 2026-12-03), matching this table.

## 4. Science connectors note

Kaden's Science source has **J1-J5 only** [S29]. **J706 (debug) is a new proposal** in this doc, not from the source. J703 (sensors), J704 (actuator control) and J706 have TBD pin counts and **no harness cable number yet**; they get W numbers when the sensors and the actuator driver are chosen.

- **J703 (sensors): TBD (owner: Kaden).** Check: sensor list and interface (I2C / analog / UART), supply voltage per sensor, then pin count and housing.
- **J704 (actuator control to U710): TBD (owner: Kaden).** Check: U710 model (same as W36) and its control inputs (PWM / DIR / enable, logic level), then pin count and housing.
- **J706 (debug, new proposal): TBD (owner: Kaden).** Check: whether Kaden wants it at all; if yes, UART / SWD pin list.

## 5. Checks (script, 2026-12-03)

- 2026-12-30: W56-W58 added (63 rows), W2 now complete. The counts below are from 2026-12-03.
- Cable rows: **60** (W1-W55 with W53 split into W53a-f), each W number **once**, 0 missing, 0 duplicate.
- **Ends column:** **24 complete** (both ends pin-defined from a cited source), **36 with a TBD end** (W2, W9, W10, W11, W12, W14, W15, W20, W25, W26, W27, W28, W29, W30, W31, W32, W33, W36, W37, W38, W39, W40, W41, W42, W43, W44, W45, W46, W47, W48, W49, W50, W51, W52, W54, W55). Each TBD row's Notes cell says what to check and who owns it.
- The encoder 5 V net name no longer appears in this file: the powered W38 / W39 bench adapter is withdrawn (3.2).
- W53a-f follow the ODrive J16/J17 pinout 1 = 12V IN, 2 = CAN_H, 3 = CAN_L, 4 = GND; `CAN 120R` ON only on #6; 60 ohm check in 3.3; TASK5 7.5 says the same.

## 6. Sources

- [S2] Chris, `TASK5_COMMS_NAVI_PROTECTION.md` (J1-J10 pins, lengths, RFD900x pins 4/2/9/7).
- [S3] Chris, `CAN_AND_HARNESS.md` (worktree determined-blackwell-b31a21), W1-W15, Teensy pins for W6.
- [S8] Cytron MDDS30 user manual: https://makermotor.com/content/cytron/pn00218-cyt14/MDDS30_User_Manual.pdf
- [S14] TE EV200 (contactor coil and aux leads), see TASK5 section 16.
- [S22] ODrive S1 datasheet, read 2026-12-01: https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html (J16/J17 SM04B-GHS-TB, GHR-04V-S, SSHL-002T-P0.2, AGHGH28K305; power pads DC+/DC- or TB005-762-07BE; reverse-polarity warning; pinout only as image; no termination text on that page; pinout and `CAN 120R` now from [S22a] / [S22b]).
- [S22a] ODrive S1 pinout image: https://docs.odriverobotics.com/v/latest/_images/s1_pinout.png (J16/J17 1 = 12V IN, 2 = CAN_H, 3 = CAN_L, 4 = GND NC; image not re-read here).
- [S22b] ODrive CAN guide: https://docs.odriverobotics.com/v/latest/guides/can-guide.html (read 2026-12-03 via summary: `CAN 120R` switch, CAN referenced to DC-, CAN GND to DC- at the system star point, 60 ohm nominal bus resistance).
- [S23] NVIDIA Jetson Orin Nano dev kit hardware layout: https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/latest/hardware_layout.html
- [S41] RFDesign RFD900x datasheet V1.2 p.7: https://rfdesign.com.au/wp-content/uploads/2024/04/RFD900x-DataSheet-V1.2.pdf#page=7 (pin table; W13 pins checked).
- [S42] Tycon TP-DCDC Gigabit spec sheet Rev 13, p.2: https://tsi.tyconsystems.com/doc/SpecSheets/TP-DCDC_Gigabit_POE_Inserter-Converter_Spec_Sheet.pdf (read 2026-12-03: "Removeable Screw Type Compression Wire Terminal (12 AWG Max)"; TP-DCDC-1224G 9-36 VDC in, 24 VDC passive PoE out, 20 W; "RJ-45 Input (Data Only)", "RJ-45 Output (Data & Power)", pins 4/5 +Vdc, 7/8 -Vdc; dual inputs).
- [S43] Same Sky CUI-435 AMT cable: https://www.sameskydevices.com/product/resource/cui-435-1ft.pdf (not opened here).
- [S38] TE EV200 catalog section (coil leads red / black, aux white, 390 mm; aux minimum load 8 V / 100 mA) (quoted, page not re-opened): https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=5-1773450-5_sec7_EV200A&DocType=Catalog+Section&PartCntxt=4-1618387-1
- [S24] PJRC Teensy 4.1: https://www.pjrc.com/store/teensy41.html
- [S27] E-S Motor 60D (RobotShop listing), see TASK5 section 16.
- [S29] Kaden Science sheet / spreadsheet (Drive snapshot).
- `Integration/Compute_Logic.kicad_sch`, `Integration/Wheel_Encoders.kicad_sch`, `Integration/REBUILD_NOTES.md` (read-only, grep 2026-12-01).
- [S31] AMT10 datasheet: https://www.mouser.lt/pdfDocs/amt10.pdf (fetch timed out 2026-12-01; p.4 facts via REBUILD_NOTES).
- Section 5 lengths: `TASK5_ROVER_PROTECTION.md` section 5.
