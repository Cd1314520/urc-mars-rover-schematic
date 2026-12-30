# Task 5: Rover Protection, Wiring and Connectors (whole rover, board-to-board)

Power Task 5 ("Protection, wiring, and connector selection", Tyler) applied to the **whole 2027 rover**. Status: **draft, 2026-11-30**, for review by Tyler, Bryan and the subsystem owners. Section 13 lists the KiCad changes; the PDP items were drawn on 2026-12-30.

**Change 2026-12-30.** The PDP protection is now drawn (sheets `PDP` and `PDP_Protection`), with the values that pass in the simulation report. Values in this document that differed were updated in sections 2, 4, 7.1, 7.2, 7.5 and 7.9. Where sections 2.1, 2.2, 3, 4.1, 6.2, 7.8, 9 and 13 still describe options or old values, these decisions replace them:
- E-stop: 2 NC button, second contactor K202 in series, REC feed through F217 and NC2 (2.1 option 2).
- Jetson: own 19 V converter PST-DC/2419-5 (2.2 option 1). 12 V: RSD-150B-12. 5 V: RSD-30G-5. All three start only after both contactors have closed (relay K203, fed through its own fuse F220 15 A).
- 24 V fuses: Littelfuse KLKD (4.1 option 2), at least 10 kA DC. The rating of the fuse in its block is not confirmed. JJN-2, JJN-3 and JJN-10 have no DC rating, so 4.1 option 1 is not valid for them.
- Brake chopper: on at **27 V**, **1.0 ohm**, 31 A for a moment, 250 J per stop (replaces 30 V and 4.7 ohm in 9.2). Bleed resistor 470 ohm.
- Contact ratings: W1 Micro-Fit 2x3 **6.5 A** (not 8.5 A), so one open +12 V contact puts 101 % on the other. J215 Mini-Fit Jr. 2x2 with 16 AWG brass **8 A** (not 9 A), F212 6 A.
- J603 is JST PH 4, and the CAN ground is its own net `CAN_GND`.

Every change with its reason: `Integration/PDP_PROTECTION_NOTES.md`.

**What changed from Task 4:** the old harness was drawn component-to-component. Here every wire is a **cable between two board connectors** (PCB connector -> harness -> PCB connector). Each board connector has an ID, each cable a W number (continuing Chris's W1-W15), and every bay-wall pass-through is an in-line sealed connector named `X<cable number>`.

**Notation.** `[Sx]` = source in section 16. **EST** = our own estimate or arithmetic. **TBD** = needs a part choice, a measurement, or a datasheet we could not open (the reason is given). Connector IDs follow the page numbers in `Integration/README.md`: PDP J2xx, Compute/Logic J3xx, Drivetrain J4xx, Comms/Navi keeps J1-J10 (Chris's doc [S2]), Robo Arm J6xx, Science J7xx, Wheel Encoders J8xx. Fuses and test points use the same hundreds.

**Comms/Navi is not redone here.** Its rules, numbers and connectors come from Chris's [TASK5_COMMS_NAVI_PROTECTION.md](TASK5_COMMS_NAVI_PROTECTION.md) [S2]; only its summary rows are copied.

---

## 0. Inputs and design basis

| Item | Value | Source |
|---|---|---|
| Battery | Tattu G-Tech 6S 30Ah LiPo, 22.2 V nominal, **25.2 V max**, 19.8 V planning cutoff, 25C continuous (750 A) / 50C burst, AS150U-F anti-spark plug, **no BMS** | [S6] |
| Bus voltage used for ratings | 25.2 V max (fuse / TVS / cap voltage), 22.2 V for % drop, 19.8 V for worst-case current | [S6] |
| Drive | 3 x Cytron MDDS30 (2 channels each), 6 brushed planetary motors, PWM + DIR from the Teensy | [S5] Drivetrain tab, [S3] |
| MDDS30 limits | 7-35 V; 30 A continuous and 80 A peak (<= 1 s) **per channel**; current-limit and over-current LED; stops above 35 V; **no reverse-polarity protection**; logic HIGH 1.3-5 V, LOW 0-0.7 V | [S8] p.5, p.10-11 |
| Drive motor | E-S Motor 60D 24 V 255 RPM, **120 W**, 14 PPR encoder. Rated / stall current **not published** on the product page | [S27], [S5] |
| Motor current used here | Rated input **6.7 A EST** (120 W / 24 V = 5.0 A output-side, / 0.75 efficiency EST); nominal cruise 5.0 A EST; **stall 30 A EST placeholder** (about 4.5 x rated) until Steven/Krishna measure it | EST |
| Arm | 6 x ODrive S1 + BLDC motors on `24V_MAIN` (Ricky's sheet as read in [S3]); ODrive S1 DC 12-50.5 V, 20 A free air / 40 A with heat spreader, 40-80 A peak; DC input **cannot tolerate reversed polarity**; each S1 needs its **own** brake resistor if one is used | [S3], [S22] |
| Arm current | Arm motor current **TBD** (BL17E19-01 datasheet not found). Used: nominal 3 A, sustained 10 A, peak 20 A, all **EST** | EST |
| Contactor | TE KILOVAC EV200 family, contacts 500 A carry, 12-900 V DC. Bryan's part **`EV200HRANA` = 28 V DC coil with a mechanical economizer** (TE product page); "H" = normally open with NO auxiliary contact (Mouser EV200 guide). The 9-36 V coil and "back-EMF 0 V" figures belong to other EV200 coil options and are **not** used for this part. Pick-up at low battery (19.8 V cutoff minus REC and harness drops) is **TBD (to verify against the TE coil table)** | [S14], [S4] |
| E-stop | `YW1B-V4E01R` (Bryan), in series with the contactor coil; REC pre-charge unit drives the coil | [S4] |
| 12 V loads | Jetson 2.1-3.3 A nominal, **4.5 A peak** [S7]; Comms 0.65 A / **6.58 A** peak with a 12 V LiDAR [S2]; Science 1.0 A / 2.0 A **EST** (all sensors TBD [S29]). Total 4.95 A nominal / **13.08 A** peak | [S2], [S7], EST |
| 5 V loads | Comms 1.37 A / **1.48 A + USB hub (TBD)** [S2]; Logic (Teensy ~0.1 A [S24] + 6 x AMT103 at 6 mA typical, no load [S31] + level shifters) 0.2 A / 0.5 A **EST**. For the budget the Comms 5 V peak is bounded at the F209 80 % limit, 2.4 A (leaves <= 0.92 A for the hub), so the 5 V total is 1.57 A nominal / **2.9 A** bound | [S2], EST |
| Converter efficiency | 90 % **EST** (DFR1015 data not found, see 12.x) | EST |

### 0.1 Current budget (EST, used for the main fuse)

| Group | Nominal (A, at 22.2 V) | Sustained worst case (A, at 19.8 V) | Startup / surge | Basis |
|---|---|---|---|---|
| Drive, 6 motors | 30.0 (6 x 5.0) | 40.2 (6 x 6.7) | 6 x 30 = **180 A** for < 0.2 s if all start at full duty (EST) | EST from 120 W [S27] |
| Arm | 3 | 10 | 20 | EST (TBD) |
| 12 V converter input | 2.97 | **8.81** | converter inrush TBD | 4.95 A x 12 V = 59.4 W nom; 13.08 A x 12 V = 157.0 W peak (Comms 6.58 A [S2]); / 0.9 / V |
| 5 V converter input | 0.39 | 0.81 | TBD | 1.57 A x 5 V = 7.85 W nom; 2.9 A x 5 V = 14.5 W bound; / 0.9 / V |
| **Total** | **36.4 A** | **59.8 A** | **209.6 A** for < 0.2 s (180 + 20 + 8.81 + 0.81), before converter inrush | |

All later sections use this one set (12 V = Comms-doc 6.58 A [S2]; 5 V = Comms 1.48 A + hub, bounded by F209). An earlier check value **180 + 20 + 7.06 + 0.89 = 207.95 A** used the older Task 4 converter rows (Comms 12 V 3.99 A, Comms 5 V 2.675 A); with the Comms-doc numbers it becomes 209.6 A. Both are EST and both exclude converter inrush, fans and the optional arm servos (TBD).

Cross-check: Toka's Power Rail Table gives 7.6-12.0 A nominal and 32.5 A peak for the 24 V bus [S5], and the battery report uses 350 W average (15.8 A) and 642.8 W listed peak [S6]. The 350 W figure is a placeholder that already allows for unlisted loads; the 642.8 W peak list is the one that omits the arm and science. Our 36.4 A is an "everything running" value, not an average; it does not change the battery sizing.

---

## 1. Board list (every board and module the harness lands on)

| Board / module | Page | Owner | Custom PCB? | What it does | Main connectors |
|---|---|---|---|---|---|
| Battery pack BT201 | 2 | Power | Module | 6S 30Ah, AS150U-F | AS150U |
| PDP assembly: chassis parts (F201 Class T, K201 EV200, U204 REC pre-charge) + **PDP board** (fuses, converters U201 12 V / U202 5 V, bulk C, TVS) | 2 | Bryan | Yes (PDP board) | Battery -> main fuse -> contactor -> branch fuses -> 24 V / 12 V / 5 V outputs | J201-J220 |
| E-stop panel (S201, exterior) | 2 | Toka / Bryan | No | Red push-button, cuts the contactor coil and the REC supply | J250 |
| Compute/Logic board (Teensy 4.1 carrier + SN65HVD230) | 3 | Paul / Chris | Yes | Drive PWM/DIR, encoders, CAN, status | J302-J311 |
| Jetson Orin Nano dev kit | 3 | Paul | Module | Compute | J301 (40-pin), J320 (DC jack), USB |
| MDDS30 #1-#3 | 4 | Krishna | Module | 2-channel brushed driver | J4n1-J4n5 (n = 1-3) |
| Drive motors M1-M6 | 4 | Krishna / Steven | Module | LF, RF, LM, RM, LR, RR | flying leads -> X25-X30 |
| Comms/Navi board | (5) | Chris | Yes | Comms + navi loads | J1-J10 [S2] |
| Arm module entry board + 6 x ODrive S1 | 6 | Ricky | Yes (entry board) | Arm 24 V distribution, per-ODrive fuses, CAN | J601-J603, J611-J616 |
| Science board | 7 | Kaden | Yes | 12 V -> 5 V / 3.3 V, sensors, optional actuator | J701-J705 (Kaden's J1-J5 [S29]; J705 deleted) + J706 (new proposal) |
| Wheel encoder boards L and R | 8 | TBD | Yes (EasyEDA, [S28]) | 3 x AMT103 each, 5 V -> 3.3 V shift | J801-J804, J811-J814 |
| AMT103 encoders x6 | 8 | — | Module | Wheel position | X40-X45 |

Steering: there is **no steering actuator** in the drivetrain component list [S5] (six fixed wheels, skid steer per Tyler's flowchart). The steering row in section 2 is kept with "N/A" and one spare PDP fuse position is reserved.

### 1.1 Board-to-board block diagram

```mermaid
flowchart LR
  BAT["BT201 Battery 6S 30Ah<br/>AS150U-F"] -- "W16 8AWG" --> F201["F201 Class T 80A<br/>(battery bay)"]
  F201 -- "W17 8AWG" --> K201["K201 EV200 contactor<br/>+ U204 REC pre-charge"]
  K201 -- "W58 8AWG" --> K202["K202 EV200 contactor"]
  K202 -- "W18 8AWG" --> PDP["PDP board<br/>J201-J220"]
  BAT -- "W16 neg 8AWG" --> PDP
  ESTOP["E-stop panel J250"] -- "W19 DT-6" --- PDP
  PDP -- "W20 Mini-Fit Jr 2x2 coil+aux" --- K201
  PDP -- "W22-W24 12AWG PP45" --> MD["MDDS30 #1-#3<br/>J4n1"]
  MD -- "W25-W30 14AWG via X25-X30 DTP-4" --> MOT["Motors M1-M6"]
  PDP -- "W2 18AWG Micro-Fit" --> JET["Jetson J320"]
  PDP -- "W3 18AWG Micro-Fit 1x3" --> CMP["Compute/Logic<br/>J304"]
  PDP -- "W1 18AWG Micro-Fit 2x3" --> COM["Comms/Navi J1"]
  PDP -- "W34 12AWG terminal / X34 DTP 2" --> ARM["Arm entry board J601<br/>-> 6x ODrive S1"]
  PDP -- "W35 18AWG / X35 DT" --> SCI["Science J701"]
  PDP -- "W36 16AWG / X36 DT 3 (reserved)" --> SCIDRV["Science actuator driver U710 (off-board, TBD)"]
  PDP -- "W21 XH-2 K_AUX" --> CMP
  CMP -- "W31-W33 XH-7 to Grove" --> MD
  CMP -- "W7 CAN / X7 DTM-3" --> ARM
  CMP -- "W37 CAN / X37 DTM-3" --> SCI
  CMP -- "W6 XH-6" --- COM
  COM -- "W5 XH-6 to 40-pin" --- JET
  CMP -- "W4 USB" --- JET
  ENCL["Encoder board L J804"] -- "W38 XH-10" --> CMP
  ENCR["Encoder board R J814"] -- "W39 XH-10" --> CMP
  AMT["AMT103 x6"] -- "W40-W45 via X40-X45 DTM-4" --> ENCL
  AMT --> ENCR
```

---

## 2. Branch protection table (Tyler's format)

"E-stop affected" = downstream of K201, so pressing the E-stop removes it. Row 1 (F201 sits upstream of K201) and **rows 21-22** (coil / E-stop loop, REC pre-charge and `24V_AUX`) involve upstream control and are discussed in 2.1.

| # | Branch | Voltage | Nominal Current | Peak Current | Fuse/Protection | Wire Gauge | Connector | E-stop Affected? |
|---|---|---|---|---|---|---|---|---|
| 1 | **Main battery output** (BT201 -> F201 -> K201 -> K202 -> PDP J201) | 22.2 V nom, 25.2 V max | 36.4 A EST | 59.8 A sustained; 209.6 A < 0.2 s startup EST (0.1) | **F201 Class T 80 A, 160 V DC, 20 kA AIC** (Bussmann JJN-80 [S12]), holder Mersen 31001T; anti-spark AS150U; REC pre-charge; bus TVS | 8 AWG pair | AS150U (pack) -> **box lugs** on the F201 holder (Mersen 31001T [S13]) -> ring lugs on the K201 studs -> Powerpole PP75 2-pole at PDP J201 | Yes (contactor opens). F201 itself is upstream and always live while the pack is plugged in |
| 2 | **Drive branch 1** (PDP J211 -> MDDS30 #1, M1 LF + M2 RF) | 24 V | 10.0 A EST | 13.4 A sustained; 60 A startup/stall EST (driver allows 2 x 80 A <= 1 s [S8]) | **F203 30 A KLKD030.T** + MDDS30 current limit; SMBJ28A + 100 uF at driver input | 12 AWG | PP45 2-pole at PDP -> MDDS30 screw terminal J411 | Yes |
| 3 | **Drive branch 2** (J212 -> MDDS30 #2, M3 LM + M4 RM) | 24 V | 10.0 A EST | as row 2 | **F204 30 A KLKD030.T**, same as row 2 | 12 AWG | PP45 -> J421 | Yes |
| 4 | **Drive branch 3** (J213 -> MDDS30 #3, M5 LR + M6 RR) | 24 V | 10.0 A EST | as row 2 | **F205 30 A KLKD030.T**, same as row 2 | 12 AWG | PP45 -> J431 | Yes |
| 5 | Driver -> motor, each of 6 (J4n2 / J4n3 -> M1-M6) | 24 V PWM, 18 kHz [S8] | 5.0 A EST | 6.7 A rated EST; stall 30 A EST (TBD); driver limit 80 A <= 1 s, 30 A cont [S8] | No fuse (a fuse in an H-bridge output is not practical); MDDS30 current limit / OC; upstream F203-F205; SMBJ28CA across each motor (Krishna [S5]) | 14 AWG pair, routed as a pair (not in a >= 3-conductor bundle) | Screw terminal at MDDS30 -> Deutsch **DTP 4-pin** at bay wall X25-X30: DTP06-4S plug (sockets) on the driver lead, DTP04-4P receptacle (pins) on the motor lead, pins 1-2 used, 3-4 sealed (6.2) | Yes |
| 6 | **Steering** | N/A | N/A: no steering actuator in [S5] (skid steer) | N/A | Spare PDP fuse position F216 reserved (unpopulated) | N/A | N/A | N/A (would be Yes) |
| 7 | **Jetson** (PDP J216 -> Jetson J320) | 19 V (U203) | 2.08 A | 2.84 A (54 W) | **F207 4 A MINI 297** on the 19 V output; input fuse F219 6 A KLKD006.T | 18 AWG | **Micro-Fit 3.0 2x2** at PDP (6.2 C3, C11) -> 5.5 x 2.5 mm barrel, centre positive [S23] | Yes |
| 8 | **MCU/logic** (PDP J218 -> Compute J304: Teensy, CAN transceiver, encoder 5 V) | 5 V (U202) | 0.2 A EST | 0.5 A EST | **F210 3 A MINI 297** (Bryan's F13); keyed Micro-Fit; P-FET reverse-polarity stage on Compute (TBD part) | 18 AWG | Micro-Fit 3.0 1x3 | Yes |
| 9 | **Comms 12 V** (PDP J217 -> Comms J1) — from [S2] | 12 V | 0.65 A | 6.58 A with 12 V LiDAR | F208 10 A MINI (5 A if LiDAR fed from PDP) [S2] | 18 AWG | Micro-Fit 3.0 2x3 (pins 1-2) | Yes |
| 10 | **Comms 5 V** (same cable W1) — from [S2] | 5 V | 1.37 A | 1.48 A + USB hub (TBD) | F209 3 A MINI [S2] | 18 AWG | Micro-Fit 2x3 (pin 3) | Yes |
| 11 | **Sensors: LiDAR, GPS, IMU** (on Comms board) — from [S2] | 12 V / 5 V / 3.3 V | LiDAR TBD (model not chosen; 3.0 A is a worst-case plan value [S2]); GPS 0.021 A; IMU 0.65 mA | LiDAR 3.0 A; GPS 0.026 A | Comms F4 5 A (LiDAR), F7 2 A (GPS + IMU LDO) [S2] | 18 AWG (LiDAR), 22 AWG (GPS) | Micro-Fit 1x2 + Deutsch DT 2-pin at wall X12 (LiDAR); JST XH 1x5 (GPS) | Yes |
| 12 | **Sensors: wheel encoders** (Compute J308/J309 -> encoder boards -> 6 x AMT103) | 5 V (encoders), 3.3 V (shifters) | 0.036 A (6 x 6 mA typ., output unloaded [S31]) | 0.05 A EST | Upstream F210 3 A **plus a PTC per connector on Compute** (hold ~0.1 A, part TBD) because 24-26 AWG encoder wire is far below 3 A | 24 AWG (harness), 26 AWG at GH (SSHL-002T-P0.2 accepts 30-26 AWG only [S39]) | JST XH 1x10 (Compute <-> encoder board); JST GH 4 at the encoder board inputs; DTM 4-pin at wall X40-X45 | Yes |
| 13 | **Robotic arm** (PDP J214 -> Arm J601 -> 6 ODrive S1) | 24 V | 3 A EST | 10 A sustained, 20 A peak EST (motor TBD) | **F206 25 A KLKD025.T** at PDP; F601-F606 15 A MINI per ODrive on the arm board (moved from Bryan's F6-F11); low-side N-FET reverse-polarity; SMCJ28A; brake resistor per ODrive [S22] | 12 AWG (feed), 16 AWG (per ODrive) | Screw terminal at PDP J214 -> Deutsch DTP 2-pin at wall X34 (DTP06-2S PDP side / DTP04-2P arm side) -> screw terminal at J601 (6.2 C7) | Yes |
| 14 | Arm 12 V servo supply (Feetech STS3215 in RoboArm tab [S5]) | 12 V | TBD | TBD | TBD: servo use not confirmed (Ricky's sheet uses ODrive only, [S3]) — reserve a 1x2 Micro-Fit position on PDP | TBD | TBD | Yes |
| 15 | **Science 12 V** (PDP J219 -> Science J701) | 12 V | 1.0 A EST | 2.0 A EST (sensors TBD [S29]) | **F211 5 A MINI 297**; SMAJ15A + reverse-polarity on Science (Kaden's F1 "TBD" -> fill) | 18 AWG | Micro-Fit 1x2 -> Deutsch DT 2-pin at wall (X35) | Yes |
| 16 | **Science 24 V actuator** (PDP J215 -> off-board science actuator driver U710, not the Science PCB; conditional [S29]) | 24 V | TBD (actuator not chosen) | must stay <= 4.8 A (80 % of fuse) | **F212 6 A KLKD006.T** (reserved) | 16 AWG | **Mini-Fit Jr. 2x2** at PDP J215 -> Deutsch **DT 3-pin** at wall X36 (pin 3 sealed); changed from PP45 / DTP 2 so it cannot mate with the arm feed (6.2 C2) | Yes |
| 17 | **Aux 12 V rail** (U201 output on PDP; feeds rows 9, 14, 15, 18) | 12 V | 1.65 A EST (0.65 + 1.0) | 9.98 A EST (6.58 + 2.0 + fans 1.4) | U201 = **RSD-150B-12** (12.5 A, 79.8 % loaded); input fuse **F213 10 A KLKD010.T**; branch fuses; SMAJ15A on rail | PCB trace | On PDP | Yes |
| 18 | Aux 12 V: cooling fans (PDP J220) | 12 V | TBD (fans not chosen, COOLING_PLAN) | TBD (fan start current needs the chosen fan's datasheet); must stay <= 1.4 A (12 V converter at 80 %) | **F215 2 A MINI 297** | 18 AWG | Micro-Fit 1x2 | Yes |
| 19 | **Aux 5 V rail** (U202 output on PDP; feeds rows 8, 10) | 5 V | 1.57 A EST (1.37 + 0.2) | 2.9 A EST bound (Comms 2.4 A F209 limit + logic 0.5 A) | U202 = **RSD-30G-5** (6 A); input fuse **F214 3 A KLKD003.T**; branch fuses F209, F210; SMAJ5.0A on rail | PCB trace | On PDP | Yes |
| 20 | **Aux 3.3 V rails** (local only: Teensy on-board 3.3 V, Comms AP2112K, Science 5V->3V3, encoder shifters) | 3.3 V | TBD per board: IMU 0.65 mA [S2]; shifters and pull-ups not yet summed (measure at bring-up) | Teensy 3.3 V output 250 mA max [S3]; other regulator limits per their own datasheets (Comms [S2], Science TBD) | Regulator current limit + upstream fuse of the board | PCB trace (encoder: 24 AWG pin of W38/W39) | — | Yes |
| 21 | **Contactor coil + E-stop loop** (REC -> J202 -> E-stop -> K201 coil) | 24 V (24V_FUSED) | coil hold current TBD (EV200HRANA 28 V coil, mechanical economizer: read the TE coil table) [S14] | coil pick-up current TBD [S14] | **F217 3 A KLKD003.T** (feeds the REC, which drives both coils; may be too small, coil current TBD); E-stop NC; coil suppression TBD per the TE data for the mechanical-economizer coil | 18 AWG | Deutsch DT 6-pin (E-stop panel J202/J250); **Mini-Fit Jr. 2x3** (contactor J203, 6.2 C4) | It **is** the E-stop circuit. Must drop to 0 A when pressed (see 2.1) |
| 22 | REC pre-charge unit + start switch U7 (24V_FUSED / 24V_AUX) | 24 V | REC standby TBD | 1.68 A (15 ohm + NTC, 25.2 V) | F217 3 A KLKD003.T, cut by E-stop NC2 | 18 AWG | inside PDP assembly | Yes |

### 2.1 E-stop relationship (URC 2.a.v: "ceases all power draw from any and all batteries" [S30])

**Status: not solved. DECISION (Chris/team).**

**The problem in plain words.** The REC V3.1 pre-charge unit has three different battery-side terminals [REC manual, linked in the review]: `PACK+` (battery side of K201, feeds the pre-charge resistor), `SUPPLY+` (powers the REC electronics) and `SYSTEM+` (load side of K201, where the pre-charge current comes out and where the REC measures the bus). The pre-charge path `PACK+ -> resistor -> SYSTEM+` goes **around** K201. Bryan's sheet only breaks `SUPPLY+` and the coil. Nothing yet proves that the pre-charge path is off when the E-stop is pressed, and nothing handles a welded K201. Numbers that matter:
- Pre-charge load: **8,970 uF** (9,170 uF EST with converter inputs) charged from 25.2 V; energy in the caps at 25.2 V = 0.5 x 0.00897 x 25.2^2 = **2.85 J**. REC resistor value and current: **TBD (REC manual)**.
- REC taps are 18 AWG (14 A bundled, section 4) but sit behind F201 = 80 A: **F201 cannot protect them**. The fault current at the tap is the battery-side value, **2.5-6.3 kA EST** (3.2).
- K201 = EV200: 500 A **carry**. The DC **break** rating at our current is **TBD** (TE table [S14]); "500 A" does not prove a safe break.
- Coil-loop fuse F202 = 2 A; IDEC E-stop contact DC rating at 24 V: **TBD** (IDEC catalog not opened).

**Current path in each state (proposed wiring, items marked TBD need the REC manual check).**

| State | E-stop NC1 (coil loop) | E-stop NC2 (REC taps) | REC | K201 main contact | Current from battery flows through | Bus 24V_MAIN |
|---|---|---|---|---|---|---|
| Normal run | closed | closed | powered, coil output on | closed | F201 -> K201 -> PDP (load current); F_REC -> NC2 -> `SUPPLY+` (REC standby, TBD mA); coil loop REC `Contactor+` -> J202-1 -> NC1 -> J202-2 -> K201 coil -> REC `Contactor-` | live |
| Pre-charge (after start) | closed | closed | powered, pre-charging | open | F201 -> F_REC -> NC2 -> `PACK+` -> REC resistor -> `SYSTEM+` -> bus caps (current TBD, decays to ~0) | rising to ~25 V, then REC closes K201 |
| E-stop pressed | **open** | **open** | unpowered (`SUPPLY+` cut) | opens (coil de-energized) | **None designed.** Only F201 + 8 AWG up to K201 A1 stay live (no load). Pre-charge path is cut **before** `PACK+`, so it does not depend on the REC MOSFET being off | falls to 0 V (caps discharge into loads; bleed resistor TBD) |
| Reset (E-stop pulled out) | closes | closes | powers up | stays **open** until the start button is pressed (**TBD: confirm REC V3.1 does not auto-start on power-up; if it does, add a start-button latch in the `SUPPLY+` line**) | REC standby only | 0 V until start |
| K201 welded + E-stop pressed | open | open | unpowered | **still closed** | F201 -> welded K201 -> all loads: **URC 2.a.v NOT met** | live |

**What removes power from all batteries (URC 2.a.v [S30]).** Only K201 for the load current, plus NC2 for the REC taps. There is one battery, so "all batteries" = BT201; if the team adds a second pack (swap report), it needs its own fuse and must sit upstream of the same K201.

**Options**
1. **2-NC E-stop + REC tap fuse + detection only (minimum).** IDEC `YW1B-V4E01R` (Bryan) plus a second NC block (IDEC P/N TBD) or a 2-NC model (P/N TBD); NC2 breaks **both** `SUPPLY+` and `PACK+`. New fuse **F217 at the F201 load-side tap**, high-AIC: Bussmann **JJN-3** (Class T, 160 V DC, 20 kA, same family as F201 [S12]) or a DC-rated midget fuse (AIC TBD). K_AUX (W21) + a **third E-stop contact (status, NO)** to the Teensy: firmware sees "E-stop pressed and K_AUX closed" = welded, sets all PWM to 0 and ODrives to idle. This **detects** a weld but does **not** cut power.
2. **Option 1 + second series contactor (redundant).** Second contactor K202 in series with K201, coil in the same NC1 loop (e.g. another TE EV200 family part; a smaller TE/Gigavac 100-150 A DC contactor is enough for 80 A, P/N TBD). A single weld then still leaves one open contact. Cost ~1 more contactor and ~3-8 W more coil power (EST).
3. **Option 1 + manual disconnect.** Rely on pulling the AS150U plug (or a lever switch, e.g. Blue Sea 6006 class, rating TBD) after a detected weld. Cheap, but slow and needs a person at the rover.

**Recommendation:** Option 1 now (it fixes the pre-charge bypass and the unprotected 18 AWG taps), with the startup self-test "K_AUX must read open before the start button is accepted". Raise Option 2 with Bryan/Toka: it is the only option that keeps URC 2.a.v true after a weld. **DECISION (Chris/team):** Option 1 only, or 1 + 2. Bench test for any option: press E-stop, measure battery current with a clamp meter: must read 0 A (meter resolution TBD).

### 2.2 Jetson power

**Status: not solved. DECISION (Chris/team).**

**The problem in plain words.** The DFRobot DFR1015 12 V output is **3 A (3.5 A with heatsink)**; its 5 V output is **3 A (5 A with heatsink)** [DFRobot page, linked in the review]. Our 12 V rail needs **4.95 A nominal / 13.08 A peak** (0 table), so it is undersized even without the Jetson. Second problem: the NVIDIA P3768 DC jack is **5.5 x 2.5 mm, centre positive, 9-20 V, 3.5 A max** [NVIDIA P3768 spec 3.8]. At 12 V the Jetson peak **4.5 A x 12 V = 54 W** is above the jack's 3.5 A, so a bigger 7.5 A fuse (F207) does not help: the jack itself is overloaded. The same 54 W at 19 V is 54 / 19 = **2.84 A** (81 % of 3.5 A).

**Options**
1. **Dedicated 24 V -> 19 V converter for the Jetson (recommended).** On the PDP, fed from a 24 V branch fuse (same family as decision 4.1). Converter P/N **TBD** (needs >= 3.6 A at 19 V so 2.84 A is <= 80 %, input range covering 19.5-25.2 V; this was also Tyler's first flowchart: "24 -> 19 V step-down"). The 12 V rail then only carries Comms + Science: **1.65 A nominal / 8.58 A peak** (0.65 + 1.0 / 6.58 + 2.0), so the 12 V converter still has to be re-selected (>= 10.7 A so 8.58 A <= 80 %), e.g. a Mean Well **RSD-150** series 12 V model (exact suffix, input range and derating TBD from the datasheet).
2. **One larger 12 V converter, Jetson stays at 12 V.** E.g. Mean Well **SD-350B-12** (19-36 V in, 12 V 27.5 A, values from memory: verify). Fixes the converter, **does not fix the jack** (4.5 A > 3.5 A). Only valid if the measured Jetson peak at 12 V stays <= 2.8 A (80 % of 3.5 A). Also the 19 V minimum input is close to the 19.8 V cutoff minus drops.
3. **Other carrier / input.** A third-party Orin Nano carrier with a screw-terminal wide-range input (P/N TBD, Paul's call). Removes the jack limit but changes the compute design.

**W2 recomputed for Option 1 (19 V).**

| Item | Value |
|---|---|
| Peak current | 54 W / 19 V = **2.84 A** (nominal 3.3 A x 12 V = 39.6 W -> 2.08 A) |
| Converter input from 24 V bus | 54 / 0.9 / 19.8 = **3.03 A** (EST 90 % efficiency) |
| Fuse F207 (on the 19 V output) | **4 A**: 2.84 / 4 = 71 % (<= 80 %); 3.5 A would be 81 %. (Option 2, Jetson on 12 V: F207 = 7.5 A, 4.5 / 7.5 = 60 %, same 2x2 housing) |
| Wire | 18 AWG pair (14 A bundled): 4 <= 14 yes |
| Drop (round trip 18.373 mohm, review table row 227) | 2.84 x 0.018373 = **0.0522 V = 0.27 % of 19 V**, loss 2.84^2 x 0.018373 = **0.148 W** |
| PDP connector J216 | **Micro-Fit 2x2** (1 +19V_JETSON, 3 GND, 2/4 empty; Molex numbering to be checked on the drawing), the same housing and pinout as 7.1 and HARNESS_PIN_MAP W2. One contact per net: 2.84 / 8.5 A = 33 % [S18]. The only Micro-Fit 2x2 on the rover (6.2 rows 8, C3, C11); offset check B1 |
| Jetson end | 5.5 x 2.5 mm plug, **centre positive** [NVIDIA P3768] |

**Recommendation:** Option 1. **DECISION (Chris/team, with Paul and Bryan):** 19 V dedicated converter (Option 1) vs one big 12 V converter (Option 2). With Option 1, F213 becomes 8.58 x 12 / 0.9 / 19.8 = **5.78 A** input, so a 10 A F213 is at 57.8 % (passes 80 %) once the new 12 V converter is chosen.

---

## 3. Main fuse selection (F201)

**Job of F201:** protect the 8 AWG battery cable and the PDP bus from a short circuit (a pinched cable, a tool across the bus, a failed driver). It is not there to protect any load.

### 3.1 Reasoning

| Check | Number | Result |
|---|---|---|
| Expected maximum operating current | 59.8 A sustained (0.1 table) | Rating must be >= 59.8 / 0.8 = **74.8 A** (80 % rule, Blue Sea via [S2]); 59.8 / 80 = 74.8 % |
| Motor startup current | 209.6 A for < 0.2 s if all 6 motors start at full duty while every other load is at peak (EST, 0.1) | 209.6 / 80 = **2.6 x** the rating. Must not open in 0.2 s. Class T is fast-acting, so the firmware must **ramp the PWM** (>= 0.5 s from 0 to 100 %, EST) and start left/right sides 100 ms apart. Opening time of JJN-80 at 2-3 x: **TBD** (read the Bussmann time-current curve before ordering) |
| Conductor ampacity | 8 AWG, 105 C, pair not bundled: 80 A [S15] | Fuse <= 80 A. **80 A meets this exactly.** If the cable is bundled or the bay runs > 50 C, use 6 AWG (120 A [S15]) |
| Allowable short-duration surge | 8 AWG at 209.6 A for 0.2 s: I^2 t = 209.6^2 x 0.2 = 8,786 A^2 s (EST) | **TBD**: no conductor or insulation withstand curve has been opened, so the earlier "far below copper damage levels" claim is withdrawn. Compare with the 8 AWG insulation short-time rating once the wire P/N is chosen |
| Battery capability | 750 A continuous, 50C burst [S6] | Battery can feed far more than 80 A, so the fuse (not the pack) must clear faults. There is no BMS to rely on [S6] |
| Contactor | EV200 500 A carry [S14] | Fuse at 80 A protects the contactor too |
| Battery connector | AS150U rating **TBD** (Amass datasheet not opened) | **TBD**: no rating verified, so no claim is made that it exceeds 80 A; confirm from the Amass datasheet before ordering |
| **Interrupt rating (AIC)** | See 3.2: prospective fault current **2.5-6.3 kA EST** at the fuse | Must exceed this with margin |
| Voltage rating | Bus max 25.2 V [S6] | Any family rated >= 32 V DC is OK on voltage; AIC decides |

### 3.2 Interrupt rating: why blade, MEGA and MRBF are not enough

Prospective short-circuit current at the fuse: I_sc = V_max / (R_pack + R_leads).
- Pack internal resistance is **not published** by Tattu. A 30 Ah, 25C pouch pack is assumed at 0.5-1.5 mohm per cell, i.e. **3-9 mohm per 6S pack (EST)**.
- Pack leads + AS150U, about **1 mohm (EST)**.
- I_sc = 25.2 / (0.003 + 0.001) = **6.3 kA** (low-IR case) to 25.2 / (0.009 + 0.001) = **2.5 kA** (high-IR case). At the PDP bus (+4.512 mohm of 8 AWG round trip): 25.2 / (0.004 + 0.004512) = **2.96 kA** to 25.2 / (0.010 + 0.004512) = **1.74 kA**, i.e. **1.74-2.96 kA** (EST). This is **above the 1 kA DC AIC of the MINI 297 branch fuses** [S9]; the branch-fuse interrupt problem is open (see section 4 note).
- The 50C burst rating (1,500 A [S6]) is a load rating, not a short-circuit limit; a dead short draws more.

| Family | DC voltage | Interrupt rating | vs 2.5-6.3 kA | Verdict |
|---|---|---|---|---|
| MINI 297 / ATO / MAXI 299 / MIDI 498 | 32 V DC | MINI 297: 1,000 A @ 32 V [S9]; ATO / MAXI / MIDI: TBD ([S10] link dead) | Too low | Branch fuses only |
| MEGA | 32 V DC | TBD ([S10] link dead; earlier value 2,000 A not re-verified) | Unknown, likely too low | No |
| Nov. demo "60 A MIDI" [S7] | 32 V DC | 1,000 A | Too low | No |
| ANL | TBD | TBD (no datasheet opened) | Unknown | Not chosen until a datasheet shows AIC |
| MRBF (Bussmann / Blue Sea) | 58 V DC | 10 kA @ 14 V, **5 kA @ 32 V**, 2 kA @ 58 V [S11] | 5 kA covers the high-IR case but not 6.3 kA; < 2 x margin | Compact fallback only if the pack IR is measured and I_sc < 3.3 kA |
| **Class T (Bussmann JJN, Littelfuse JLLN)** | **160 V DC** | **20 kA @ 160 V DC** [S12] | >= 3 x margin over 6.3 kA | **Selected** |

### 3.3 Selection

| Item | Choice |
|---|---|
| Type / family | UL Class T, fast-acting, current-limiting (e.g. Bussmann **JJN-80**; Littelfuse JLLN080 equivalent — check its own AIC, JLLN ratings vary by model [S12]) |
| Current rating | **80 A** |
| Voltage rating | 300 V AC / **160 V DC** [S12] |
| Interrupt rating | **20 kA @ 160 V DC** [S12] |
| Holder | **Mersen 31001T**, Class T, 1-pole, 100 A, 300 V AC/DC, box lug [S13] (8 AWG lug fit: TBD). Covered (insulated) holder or boot required |
| Location | Battery bay, on the positive lead, as close to the AS150U as the mounting allows (target < 0.2 m, EST), **upstream** of K201 |
| Open items | JJN-80 time-current curve at 2-3 x (startup); pack IR (ask Tattu, or measure with a DC load step); AS150U rating |

---

## 4. Branch fuse table

Fuse family for branches: **Littelfuse MINI 297**, 2-30 A, 32 V DC, 1,000 A AIC [S9]. 32 V DC > 25.2 V. **Open problem (decision in 4.1):** the EST prospective fault current at the PDP bus is 1.74-2.96 kA (3.2), above the MINI 1 kA AIC. The earlier argument that F201's let-through makes 1 kA acceptable is not supported by any DC data (Eaton's let-through chart is RMS symmetrical AC), so the branch-fuse family is **not yet justified** on the 24 V bus. Options and recommendation: **4.1 (DECISION)**.

MINI 297 opening times (latest Littelfuse table [S9]): 135 % -> 0.75-600 s; 200 % -> 0.15-5 s; **350 % -> 0.08-0.50 s**; 600 % -> 0.03-0.10 s. Below 135 % the table gives no opening time, so no "will not open" claim is made for those levels.

Ratio column = continuous current / fuse rating; target <= 80 %. Where the continuous current is not known, the column states the limit the load must meet instead.

Ampacity: ABYC E-11, 105 C insulation, outside engine spaces [S15]: 18 AWG 20 A, 16 AWG 25 A, 14 AWG 35 A, 12 AWG 45 A, 10 AWG 60 A, 8 AWG 80 A. In-bay harness is treated as bundled (x 0.70 [S15]): 18 AWG 14 A, 16 AWG 17.5 A, 12 AWG 31.5 A.

| Fuse | Branch | I_nom | I_cont max | Rating | I_cont / rating (<= 80 %) | Startup / inrush vs curve | Wire, ampacity used | Fuse <= ampacity? |
|---|---|---|---|---|---|---|---|---|
| F201 | Main | 36.4 A | 59.8 A | 80 A Class T | **74.8 %** (59.8 / 80) | 209.6 A = 2.6 x for < 0.2 s: needs PWM ramp; JJN-80 curve TBD | 8 AWG pair, 80 A | 80 <= 80 **yes (equal, no margin)** |
| F202 | Aux contact feedback and interlock | TBD (EV200HRANA hold current TBD) | must be <= 1.6 A | 2 A KLKD002.T | **TBD**: hold current not yet read; limit = 1.6 A (80 %) | EV200 pick-up pulse TBD | 18 AWG, 14 A | 2 <= 14 yes |
| F203-F205 | Drive 1-3 | 10.0 A | 13.4 A | 30 A KLKD030.T | **44.7 %** (13.4 / 30) | One motor stalled + one running: 36.7 A = 122 % of 30 A, below the 135 % test point, so the table gives no opening time (behaviour TBD from the curve). Both start at full duty: 60 A = 200 % -> 0.15-5 s, so a 0.1-0.2 s start can trip at the fast end: **firmware ramp required**. Both stalled for seconds: opens in 0.15-5 s (wanted: stuck rover) | 12 AWG, 31.5 A | 30 <= 31.5 **yes** |
| F206 | Arm feed | 3 A | 10 A | 25 A KLKD025.T | **40 %** (10 / 25) | 20 A peak = 80 % (short) | 12 AWG, 31.5 A | 25 <= 31.5 yes |
| F601-F606 | Per ODrive (arm board) | TBD (arm motor TBD) | must be <= 12 A each | 15 A (Bryan's value) | **TBD**: limit = 12 A (80 %) | Selectivity vs F206: a 52 A fault is 350 % of 15 A (0.08-0.50 s) but only 210 % of 25 A (0.15-5 s): the windows overlap, so selectivity is **not shown**; check curves | 16 AWG, 17.5 A | 15 <= 17.5 yes |
| F207 | Jetson | 3.3 A (12 V) / 2.08 A (19 V) | 4.5 A (12 V) / 2.84 A (19 V) | **4 A (19 V, Option 1, recommended)** / 7.5 A (12 V, Option 2) (2.2) | **71 %** (2.84 / 4) / 60 % (4.5 / 7.5) | Jetson inrush TBD | 18 AWG, 14 A | 4 or 7.5 <= 14 yes |
| F208 | Comms 12 V [S2] | 0.65 A | 6.58 A | 10 A | **65.8 %** (6.58 / 10) | PoE / LiDAR inrush TBD [S2] | 18 AWG, 14 A | 10 <= 14 yes |
| F209 | Comms 5 V [S2] | 1.37 A | 1.48 A + hub | 3 A | **49.3 % + hub**; hub must stay <= 0.92 A to keep <= 80 % | hub inrush TBD | 18 AWG, 14 A | 3 <= 14 yes |
| F210 | Logic 5 V | 0.2 A | 0.5 A | 3 A | **16.7 %** (0.5 / 3) | N/A: logic loads have no motor or capacitor-bank inrush (EST) | 18 AWG, 14 A (encoder leg: PTC, row 12) | 3 <= 14 yes |
| F211 | Science 12 V | 1.0 A | 2.0 A | 5 A | **40 %** (2 / 5) | TBD (science sensors not chosen [S29]) | 18 AWG, 14 A | 5 <= 14 yes |
| F212 | Science 24 V (reserved) | TBD (actuator not chosen) | must be <= 4.8 A | **6 A KLKD006.T** (J215 contact 8 A) | **TBD**: limit = 4.8 A (80 %) | actuator stall TBD | 16 AWG, 17.5 A | 6 <= 17.5 yes |
| F213 | U201 12 V conv. input (PCB) | TBD | **6.72 A** (119.76 W / 0.9 / 19.8 V) | 10 A KLKD010.T | **67.2 %** (6.72 / 10) | 45 A typical inrush at 24 V: check the curve | PCB trace (width per IPC-2152, TBD) | trace TBD (PCB not laid out) |
| F214 | U202 5 V conv. input (PCB) | TBD | 0.92 A (14.5 W / 0.8 / 19.8 V) | 3 A KLKD003.T | **31 %** (0.92 / 3) | 20 A typical inrush at 24 V: check the curve | PCB trace | trace TBD (PCB not laid out) |
| F215 | Cooling fans 12 V | TBD (fans not chosen) | must be <= 1.4 A | 2 A | **TBD**: limit = 1.4 A (70 %) | fan start TBD | 18 AWG, 14 A | 2 <= 14 yes |
| F216 | Spare (steering, none) | N/A (no load) | N/A | unpopulated | N/A (no load) | N/A | N/A | N/A |
| F217 | REC pre-charge feed (PACK+, SUPPLY+, both coils) | TBD | coil hold current TBD | 3 A KLKD003.T | **TBD** | coil pick-up current TBD, may be above 3 A | 18 AWG, 14 A (block takes 10-14 AWG) | 3 <= 14 yes |
| F218 | Brake chopper | 0 A | 31 A pulse, 250 J per stop | KLKD012.T, 12 A | **TBD** | must hold 250 A2s and open at 25 A (shorted MOSFET) | TBD | TBD |
| F219 | U203 19 V conv. input | TBD | 3.64 A (54 W / 0.75 / 19.8 V) | 6 A KLKD006.T | **61 %** (3.64 / 6) | inrush not published | PCB trace | trace TBD (PCB not laid out) |
| F220 | Feed of relay K203 (inputs of U201, U202, U203) | TBD | 11.28 A (6.72 + 0.92 + 3.64, at 19.8 V) | 15 A KLKD015.T | **75 %** (11.28 / 15) | 45 A + 20 A typical inrush, U203 not published: check the curve. Selectivity vs F213 (10 A) not shown | 14 AWG, 24.5 A (35 x 0.70) | 15 <= 24.5 yes; K203 contact must be >= 15 A |

Holders: PCB MINI holder. Keystone 3557-2 is listed at **30 A @ 500 V AC** by element14 but **20 A** by Future Electronics [S26]; Chris's doc cites the 3568 as 30 A [S2]. Until the Keystone datasheet confirms 30 A, the three 30 A drive fuses and the 25 A arm fuse should sit in a holder verified >= 30 A (or a chassis-mount blade fuse block), not a 20 A clip. **TBD.**

---

### 4.1 Branch fuse interrupt rating

**Status: not solved. DECISION (Chris/team).**

**The problem in plain words.** A MINI 297 can safely interrupt **1,000 A DC** at 32 V [S9]. A short right at a PDP 24 V output (J211-J215) can draw **1.74-2.96 kA EST** (25.2 V / (4-10 mohm pack + 4.512 mohm 8 AWG), 3.2). A short at the far end of W22 adds the 12 AWG loop and gives about **1.27-1.81 kA** (review figure). Both are above 1 kA, so a MINI could fail to clear the arc. The JJN-80 main fuse (160 V DC, 20 kA) stays: it covers the whole range.

**Which fuses are affected.** Only fuses on the **24 V bus**: F202 (2 A), F203-F205 (30 A), F206 (25 A), F212 (10 A), F213 (10 A), F214 (3 A), plus the new F217 REC tap (2.1). Fuses on the **12 V / 5 V converter outputs** (F207-F211, F215) see only the converter's current limit (a few A to ~30 A EST, converter TBD), far below 1 kA, so MINI 297 stays valid there.

**Options**
1. **Class T on the 24 V branches.** Bussmann **JJN-30** (F203-F205), **JJN-25** (F206), **JJN-10** (F212, F213), **JJN-3** (F214), **JJN-2** (F202): same family as F201, **160 V DC, 20 kA** [S12]; 20 kA / 2.96 kA = 6.8 x margin. Downside: one Class T holder per fuse (Mersen 3xxxxT series, P/N per size TBD), large and costly on a PCB.
2. **DC-rated midget (10 x 38 mm) fuses on the PDP.** E.g. Littelfuse **KLKD** series (DC-rated, 1-30 A) in PCB clips; DC interrupt rating **TBD (must be >= 6 kA = 2 x 2.96 kA)**. Small, one family for all 24 V branches. Needs the datasheet check before it can be chosen.
3. **Keep MINI 297 and prove the series combination.** Get Littelfuse or Eaton test data (DC series rating) for **JJN-80 upstream + MINI 297 downstream** at >= 3 kA, 32 V DC. Eaton's published let-through chart is RMS symmetrical AC and does not prove the DC case (review). Cheapest on hardware; depends on a manufacturer answer.

Same for the 30 A drive branches only: Blue Sea / Bussmann **MRBF 30 A** (58 V DC, **5 kA @ 32 V** [S11]) is a compact fallback (1.7 x margin over 2.96 kA), but MRBF does not go below 30 A, so it cannot cover F202/F212-F214.

**Recommendation:** Option 2 if a KLKD (or equal) datasheet shows >= 6 kA DC; otherwise Option 1 for F203-F206 and Option 2/1 for the small ones. Do not keep MINI 297 on the 24 V bus without Option 3 data. **DECISION (Chris/team, with Bryan):** branch fuse family for the 24 V bus. Selectivity (F203 opens, F201 holds) is **still not shown** for any option until both time-current curves are overlaid.

---

## 5. Wire gauge and voltage drop

Resistance (round trip = 2 x one-way length) [S16]: NEC Chapter 9 Table 8, coated (tinned) stranded copper at 75 C: 8 AWG 0.809, 12 AWG **2.05**, 14 AWG 3.26, 16 AWG **5.29** ohm/1000 ft = **2.654, 6.726, 10.696, 17.356 mohm/m** (12 and 16 AWG corrected 2026-11-30 against the Cooper B-Line reprint of Table 8 [S16]). 18 AWG from Alpha Wire 3055 at 20 C: **22.966 mohm/m** (same as Chris's doc [S2]). Lengths are one-way **EST** from the 400 x 300 mm bay layout [S32]; replace with measured lengths once the chassis exists.

| Branch | Cable | One-way | Wire | Round-trip R | Current | Drop V = I R | % of rail | Loss P = I^2 R |
|---|---|---|---|---|---|---|---|---|
| Battery -> PDP, nominal | W16+W17+W18 | 0.85 m | 8 AWG | 4.512 mohm | 36.4 A | 0.1642 V | 0.74 % | 5.98 W |
| Battery -> PDP, sustained max | W16-W18 | 0.85 m | 8 AWG | 4.512 mohm | 59.8 A (0.1) | 0.2698 V | 1.22 % | 16.13 W |
| Battery -> PDP, startup surge, drive only | W16-W18 | 0.85 m | 8 AWG | 4.512 mohm | 180 A, < 0.2 s | 0.8122 V | 3.66 % | 146.2 W for 0.2 s |
| Battery -> PDP, startup surge, whole bus | W16-W18 | 0.85 m | 8 AWG | 4.512 mohm | 209.6 A, < 0.2 s (0.1) | 0.9457 V | 4.26 % | 198.2 W for 0.2 s |
| PDP -> MDDS30, sustained | W22-W24 | 0.4 m | 12 AWG | 5.381 mohm | 13.4 A | 0.07210 V | 0.325 % | 0.966 W |
| PDP -> MDDS30, both motors starting | W22-W24 | 0.4 m | 12 AWG | 5.381 mohm | 60 A | 0.3228 V | 1.454 % | 19.37 W (short) |
| MDDS30 -> motor, rated | W25-W30 | 1.5 m | 14 AWG | 32.087 mohm | 6.7 A | 0.2150 V | 0.968 % | 1.440 W |
| MDDS30 -> motor, stall | W25-W30 | 1.5 m | 14 AWG | 32.087 mohm | 30 A EST | 0.9626 V | 4.336 % | 28.88 W (short) |
| Jetson | W2 | 0.4 m | 18 AWG | 18.373 mohm | 4.5 A | 0.08268 V | 0.689 % of 12 V | 0.372 W |
| Arm feed, sustained | W34 | 1.0 m | 12 AWG | 13.451 mohm | 10 A | 0.1345 V | 0.606 % | 1.345 W |
| Arm feed, peak | W34 | 1.0 m | 12 AWG | 13.451 mohm | 20 A | 0.2690 V | 1.212 % | 5.381 W |
| Science 12 V | W35 | 1.0 m | 18 AWG | 45.932 mohm | 2.0 A | 0.09186 V | 0.766 % of 12 V | 0.184 W |
| Science 24 V (at 80 % of F212) | W36 | 1.0 m | 16 AWG | 34.711 mohm | 8.0 A | 0.2777 V | 1.251 % | 2.222 W |
| Logic 5 V | W3 | 0.3 m | 18 AWG | 13.780 mohm | 0.5 A | 0.006890 V | 0.138 % of 5 V | 0.00345 W |
| Coil / E-stop loop (one pair of W19 only; full loop adds W20 and contacts) | W19 | 1.5 m | 18 AWG | 68.898 mohm | 2.0 A (fuse value, bounding) | 0.1378 V | 0.621 % | 0.276 W |
| Comms rows | W1, W11-W15 | see [S2] | see [S2] | see [S2] | see [S2] | see [S2] section 2 (all <= 1.15 %; re-checked 2026-11-30) | see [S2] | see [S2] |

Notes: % drop uses 22.2 V for 24 V rows, 12 V and 5 V for the LV rows. The two-wire model ignores contact resistance; on W1 the GND pins share one return, so the real W1 drop is a little higher (EST).

**Worked example (PDP -> MDDS30, W22, sustained):**
R = 2 x L x r = 2 x 0.4 m x 6.726 mohm/m = **5.381 mohm**. V = I x R = 13.4 A x 0.005381 ohm = **0.07210 V**; 0.07210 / 22.2 = **0.325 %**. P = I^2 x R = 13.4^2 x 0.005381 = 179.56 x 0.005381 = **0.966 W**. (Checked with a script; every row above uses R = 2 x L x r, V = I R, P = I^2 R.)

### 5.1 Why each gauge (smallest reasonable wire)

| Cable | Gauge | Set by | Why not one size smaller |
|---|---|---|---|
| Battery -> PDP (W16-W18) | 8 AWG | Fuse 80 A <= ampacity 80 A [S15] | 10 AWG is 60 A [S15] < 80 A fuse. Drop is only 1.2 %, so drop does not push larger; 6 AWG only if bundled or hot |
| PDP -> MDDS30 (W22-W24) | 12 AWG | Fuse 30 A <= 31.5 A bundled [S15] | 14 AWG bundled = 24.5 A < 30 A. Matches the Nov. demo build (12 AWG) [S7] |
| MDDS30 -> motor (W25-W30) | 14 AWG | Upstream 30 A <= 35 A (pair, not bundled) [S15]; flexible enough for the suspension | 16 AWG = 25 A < 30 A. **If the six motor pairs are tied into one loom, the 0.60 bundle factor gives 21 A: then use 12 AWG.** Drop at stall 4.3 % is short-term |
| Arm feed (W34) | 12 AWG | Fuse 25 A <= 31.5 A | 14 AWG bundled 24.5 A < 25 A. 16 AWG per ODrive behind the 15 A fuses |
| Jetson, Comms, Logic, Science 12 V, fans | 18 AWG | Micro-Fit 18 AWG terminal (8.5 A [S18]); fuses <= 14 A | 20 AWG would pass electrically; 18 AWG kept for crimp/terminal match and strength (Chris's rule [S2]) |
| Science 24 V (W36) | 16 AWG | Fuse F212 7.5 A, 17.5 A bundled | 18 AWG would pass (14 A) but 16 AWG gives margin for an actuator not chosen yet; revisit when chosen. At the wall X36 = **Deutsch DT 3** (DT06-3S / DT04-3P, pin 3 sealed) with **16 AWG crimped directly** into DT size-16 contacts (16-20 AWG range, contact P/N TBD in CONNECTOR_BOM) [S33]: no pigtail, no splice, same as 7.9 and 6.2 C2. Seal fit for the actual 16 AWG insulation OD: TBD (check the TE contact / seal range when the wire P/N is chosen) |
| Encoder cables (W40-W45) | 24-26 AWG (AMT103 cable) | Encoder current 6 mA typ. | **24-26 AWG is outside the standard DTM contact range** [S21]: at X40-X45 use a short **22 AWG pigtail** crimped into the DTM contacts and spliced to the encoder cable (exact DTM contact P/N TBD) |
| Signals (W5-W7, W21, W31-W33, W37-W39) | 22-24 AWG (CAN 22 AWG twisted pair + GND) | Mechanical, connector range (XH 30-22 AWG [S20]) | — |

---

## 6. Connector families (one per category)

Final families (Task 2a, 2026-12-01). Part numbers, wedges, sealing plugs and crimp tools per connector ID are in **[CONNECTOR_BOM.md](CONNECTOR_BOM.md)**.

| Criterion | **High current, inside the bay: Anderson Powerpole** (PP45 2-pole; PP75 for 8 AWG) | **12 V / 5 V / 19 V power, inside: Molex Micro-Fit 3.0** | **24 V low current, inside: Molex Mini-Fit Jr.** (only J203, J215) | **Signal + small 5 V: JST XH** (2.5 mm); JST GH only where a module forces it | **Bay wall only: TE Deutsch DTP / DT / DTM** |
|---|---|---|---|---|---|
| Current rating | PP15/45: 20-10 AWG, 55 A max per pole; PP75: 16-6 AWG, 120 A [S17] | 8.5 A per contact max (43650-0215, 18 AWG terminal) [S18] | 9 A per contact, 600 V (39-28-1063) [S19] | XH 3 A at 22 AWG, 250 V [S20]; GH 1 A at 26 AWG, 50 V [research file] | **DTP 25 A** (size 12) [S32]; **DT 13 A** (size 16) [S33]; **DTM 7.5 A** (size 20) [S34] (TE "Contact Current Rating (Max)") |
| Voltage rating | **TBD** [research file] | 600 V [S18] | 600 V [S19] | 250 V / 50 V | TBD (not on the TE pages) |
| Locking / retention | Friction dovetail; add retention clip (P/N TBD) + strain relief | Positive latch [S2] | Positive latch [S19] | Friction lock (XH) / latch (GH); strain relief | Positive lock + wedgelock [S21] |
| Keyed / polarized | Genderless; polarity by fixed red/black assembly | Polarized housing | Polarized housing | Polarized | Keyed; plug vs receptacle |
| Crimp tool | TBD (see BOM) | 63828-0200 for the 18 AWG 43030-0038 terminal [S36] | TBD (see BOM) | JST lists only machine applicators for SXH [S20b]; hand tool TBD | TBD (see BOM) |
| Used for | J201 (PP75), J211-J213 (J214 / J601 / J611-J616 now screw terminals, 6.2 C7 / C8) | J216 (2x2), J217 (2x3), J218 / J304 / Comms J7 (1x3), J219 / J701 / Comms J5 (1x2), J220 / Comms J2 / J3 (2x4), Comms J4 (1x4) | J203 (2x3), J215 (2x2) | XH: J204/J310, J302/J303/J305-J311, J602/J702, J804/J814 (re-spin), Comms J6/J8/J10. PH 6: Comms J9 (C9). GH: J603, ODrive J16/J17 (GH 4); encoder J801-J803 / J811-J813 (GH 5 proposed, C10) | DTP 4: X25-X30; DTP 2: X34; DT 2: X12, X35; DT 3: X36; DT 4: X11; DT 6: J202/J250; DTM 3: X7, X37; DTM 4: X40-X45 |

Forced by modules (not our choice): AS150U on the battery; screw terminals and Grove 4-pin on the MDDS30 [S8]; power pads or optional TB005-762-07BE screw terminal on the ODrive S1 [S22]; 5.5 x 2.5 mm barrel on the Jetson [S23]; JST GH on the encoder board and the ODrive CAN [S28][S22].

Why Mini-Fit Jr. appears at all: it is used only for two 24 V ports that must **not** mate with anything else (J203 contactor coil, J215 science 24 V, see 6.2 C2/C4). Its 4.2 mm pitch cannot mate with Micro-Fit (3.0 mm). Why not XT60/XT90: XT90PW30 is listed at only 30 A on PCB and its working voltage is not stated (only a 500 V withstand) [research file].

**Deutsch naming (fixed, D6).** `DTP06-xS`, `DT06-xS`, `DTM06-xS` = **plug**, holds **sockets** (female) [S32][S33][S34]. `DTP04-xP`, `DT04-xP`, `DTM04-xP` = **receptacle**, holds **pins** (male). Rule used everywhere: the **source side** (PDP, driver, Comms, Compute, encoder board) gets the **plug with sockets**, so a loose live end has no exposed pins; the load / far side gets the receptacle with pins.

### 6.1 Anti-misconnection rules

1. **24 V only on Powerpole, Mini-Fit Jr. (J203, J215), DTP, DT 3-pin (X36) and DT 6-pin (E-stop loop).** 24 V never appears on Micro-Fit, XH, GH, DTM, DT 2-pin or DT 4-pin.
2. **12 V 5 A class = Micro-Fit 1x2; 12 V 2 A class = Micro-Fit 2x4 (C11). 5 V = Micro-Fit 1x3** (pin 3 empty as a key). 12 V + 5 V = Micro-Fit 2x3 (Comms J1 only). **Jetson J216 = Micro-Fit 2x2** in both power options (2.2). RGB LED = Micro-Fit 1x4 (only one). This extends Chris's rule [S2]: one shape per voltage **and** fuse class.
3. **At the wall:** motor outputs = **DTP 4** (pins 1-2 used, 3-4 sealed); 24 V arm feed = **DTP 2**; 24 V science actuator = **DT 3** (pin 3 sealed); 12 V = **DT 2**; RGB LED = **DT 4**; E-stop = **DT 6**; CAN = **DTM 3**; encoders = **DTM 4**. DTP, DT and DTM bodies differ in size and cannot mate [S32][S33][S34]; within one family a different cavity count is a different shell.
4. **Same shape only where voltage, polarity and role are identical** (matrix 6.2, verdict "same role"). A swap there cannot damage anything but can scramble mapping, so **label both ends with the W number**.
5. Wire colours: red = +24 V, orange = +12 V, yellow = +5 V, black = GND (EST convention; team to confirm).
6. **Mis-mating rule:** two harness connectors that can physically reach each other must **not** mate unless they carry the same signals, at the same voltage, from a source with the same or lower current limit, and the weakest wire on either port is protected by the larger source's fuse.
7. **Offset insertion (new).** A smaller plug may seat offset in a larger header of the same family (most likely on JST XH box headers; EST, check with sample parts, TBD). So the **higher-voltage / higher-current port always gets the smaller pin count** (12 V 1x2 < 5 V 1x3; 19 V 2x2 < 12/5 V 2x3; J215 2x2 < J203 2x3; Comms J6/J8 XH-4/-5 < driver control XH-7), and driver-control J305-J307 put **GND on pin 1**. Then any offset plug brings the lower-risk source into the higher-rated cable, never the reverse.

### 6.2 Connector mis-mating fix and mis-mate matrix

**Status (2026-12-03): matrix redone port by port.** Ports are grouped by **voltage, protection level (source fuse) and role**, not by voltage alone. Every pair that can still mate with a different protection level or role is listed by name in the residual table (R1-R6) with a mitigation and owner. **No "0 mis-mates" claim is made**: the offset-insertion cases B1-B7 are unproven until the bench test, and no spatial-separation claim is used (no fixing points or reach have been measured). The connector changes C7-C12 are proposals: **DECISION D10 (Chris/team)** before ordering.

**Mis-mate matrix.** One row per connector style (family + positions). Protection = the upstream fuse or limit. Weakest wire = smallest gauge on any cable that mates with that style. "Same role" = same voltage, same role, same fuse class and same wire on every port of that style, so a swap can only scramble mapping (label both ends with the W number, 6.1 rule 4).

| # | Style | Ports | Voltage | Role | Protection | Weakest wire | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Amass AS150U (forced) | BT201 / P200 (W16) | 24 V | battery main | F201 80 A downstream | 8 AWG | unique |
| 2 | Powerpole PP75 2-pole | J201 (W18 / W16) | 24 V | main bus in | F201 80 A | 8 AWG | unique (PP75 is a different housing size from PP15/45 [S17]; non-mating to be confirmed on the Anderson drawing, TBD) |
| 3 | Powerpole PP45 2-pole | **J211, J212, J213 only** (W22-W24 -> MDDS30 J4n1) | 24 V | drive feed | F203-F205, all 30 A | 12 AWG on all three | **same role** (same V, fuse, wire, load). J214, J601 and J611-J616 are no longer PP45 (C7, C8) |
| 4 | Screw terminal / lug (not pluggable) | **J214** (PDP) and **J601** (arm board), W34 inside-bay and inside-arm segments; P/Ns TBD | 24 V | arm feed | F206 25 A | 12 AWG | no plug inside the bay or the arm module; the only plug on W34 is X34 DTP 2 (row 28) (C7) |
| 5 | Screw terminal (not pluggable) | **J611-J616** (arm board) -> ODrive DC+/DC- pads or TB005-762-07BE [S22] (W47-W52; endpoint detail in HARNESS_PIN_MAP) | 24 V | per-ODrive feed | F601-F606 15 A | 16 AWG | not pluggable, so a 25 A source cannot reach a 16 AWG ODrive cable (C8) |
| 6 | Mini-Fit Jr. 2x2 | J215 (W36) | 24 V | science actuator power | **F212 6 A** (was 10 A, see J215 check below) | 16 AWG | unique; offset into J203 = bench B2 |
| 7 | Mini-Fit Jr. 2x3 | J203 / K201 pigtail (W20) | 24 V coil + dry aux | contactor coil (E-stop loop) | F202 2 A | 22 AWG (aux) | unique (a 2x3 plug cannot enter the 2x2 J215 header) |
| 8 | Micro-Fit 2x2 | **J216** (Jetson, both power options) | 19 V (Option 1) or 12 V (Option 2), 2.2 | Jetson only | F207 4 A (19 V) / 7.5 A (12 V) | 18 AWG | **unique** (only Micro-Fit 2x2 on the rover; C3, C11) |
| 9 | Micro-Fit 1x2 | J219 <-> Science J701 (W35), Comms J5 (W12 LiDAR) | 12 V | 12 V load, 5 A class | F211 5 A; Comms F4 5 A [S2] | 18 AWG | **same role** (same V, 5 A fuse, 18 AWG) |
| 10 | Micro-Fit 2x4 (new, header and housing P/N TBD) | J220 (W46 fans), Comms J2 (W54 switch), Comms J3 (W55 PoE injector) | 12 V | 12 V load, 2 A class | F215 2 A; Comms F2 2 A, F3 2 A [S2] | 18 AWG harness; module leads TBD | **same role** (C11). +12 V and GND on one pair of positions, the rest empty; positions TBD from the Molex drawing |
| 11 | Micro-Fit 1x3 | J218 <-> Compute J304 (W3), Comms J7 (W14 hub) | 5 V | 5 V load, 3 A class | F210 3 A; F209 3 A | 18 AWG | same role |
| 12 | Micro-Fit 2x3 | J217 <-> Comms J1 (W1) | 12 V + 5 V | Comms feed | F208 10 A / F209 3 A | 18 AWG | unique |
| 13 | Micro-Fit 1x4 | Comms J4 (W11 RGB LED) | 12 V + low-side R/G/B | LED | Comms F1 2 A [S2] | 18 AWG | unique; 1x2 / 1x3 plug offset into it = bench B4 |
| 14 | JST XH 2 | J204 <-> J310 (W21) | 3.3 V | contactor status | 10 k pull-up, 0.33 mA EST | 22 AWG | unique |
| 15 | JST XH 3 | J302, J311, Arm J602, Science J702 (W7, W37) | CAN | CAN | signal | 22 AWG | same role (CAN H/L/GND) |
| 16 | JST XH 4 | Comms J6 (W13 RFD900x) | 5 V + UART | radio | 1.2 A TX (regulator) [S2] | 22 AWG | unique; offset into XH 6/7 = bench B3 |
| 17 | JST XH 5 | Comms J8 (W15 GPS) | 5 V + UART + PPS | GPS | Comms F7 2 A [S2] | 22 AWG | unique; offset into XH 6/7 = bench B3 |
| 18 | JST XH 6 | Comms J10 <-> Compute J303 (W6) only | 3.3 V logic | Teensy RFD/LED signals | < 0.1 A EST | 24 AWG | **unique** after C9 (W5 moved off XH 6) |
| 19 | JST PH 6 (new; header, housing, terminal P/N TBD) | Comms J9 (W5 Comms end) | 3.3 V logic | Jetson GPS/IMU signals | < 0.1 A EST | 24 AWG | unique (2.0 mm pitch vs 2.5 mm XH; non-latching to be confirmed, bench B5) (C9) |
| 20 | Dupont 2.54 mm | Jetson J301 (**40-position header, 6 used**; W5 Jetson end) | 3.3 V logic (header pins 2/4 are 5 V [S3]) | Jetson GPIO | — | 24 AWG | **2x5 Dupont housing on pins 1-10** (pins 1, 2, 4, 7, 9 empty) + 1-position housing on pin 29, P/Ns TBD (C12). Pin 29 single housing = residual R6 |
| 21 | JST XH 7 | J305, J306, J307 (W31-W33) | 3.3 V logic, pin 1 GND | MDDS30 control | < 10 mA EST | 24 AWG | same role (driver 1/2/3 swap = mapping, label) |
| 22 | JST XH 10 | J308 <-> J804 (W38), J309 <-> J814 (W39) (re-spin) | 5 V + 3.3 V + encoder signals | encoder bus | PTC ~0.1 A | 24 AWG | same role (L/R swap = mapping) |
| 23 | JST GH 8 | Encoder board J804 / J814 **as built today** (SM08B-GHS-TB [S28]) | shared VCC today (7.7, P20) | encoder output | — | 26 AWG | unique today; replaced by XH 10 on the re-spin. GH 4 plug offset into GH 8 = bench B6 |
| 24 | JST GH 4 (forced by ODrive) | Arm J603, ODrive S1 J16 / J17 (W53a-f) | CAN (+ ODrive 12 V IN on pin 1 per the ODrive pinout; pin 1 never wired, 7.5) | CAN chain | — | 26 AWG | same role inside the arm chain (W53 pin detail in 7.5 and HARNESS_PIN_MAP 3.3) |
| 25 | JST GH 5 (proposed for the encoder re-spin; header P/N TBD) | Encoder inputs J801-J803, J811-J813 (W40-W45) | 5 V encoder | encoder input | PTC ~0.1 A | 26 AWG | unique after C10. If the re-spin keeps GH 4, these ports share row 24 = residual R3 |
| 26 | Grove 4 (forced) | MDDS30 J4n4 (AN) and J4n5 (DIG), n = 1-3 | 3.3 V logic | **AN = PWM speed, DIG = direction: different roles** | — | 24 AWG | **residual R1** (both sockets are on the module [S8]; cannot be re-keyed) |
| 27 | Deutsch DTP 4 | X25-X30 (W25-W30) | 24 V PWM | motor output | MDDS30 30 A/ch [S8]; contact 25 A (D8) | 14 AWG | same role (motor swap = mapping, label) |
| 28 | Deutsch DTP 2 | X34 (W34) | 24 V | arm feed | F206 25 A | 12 AWG | unique |
| 29 | Deutsch DT 2 | X35 (W35), X12 (W12) | 12 V | 12 V load, 5 A class | F211 5 A; Comms F4 5 A | 18 AWG | same role |
| 30 | Deutsch DT 3 | X36 (W36) | 24 V | science actuator power | F212 7.5 A | 16 AWG | unique |
| 31 | Deutsch DT 4 | X11 (W11) | 12 V + LED | LED | 2 A | 18 AWG | unique |
| 32 | Deutsch DT 6 | J202 / J250 (W19) | 24 V | E-stop loop | F217 3 A | 18 AWG | unique |
| 33 | Deutsch DTM 3 | X7 (W7), X37 (W37) | CAN | CAN | signal | 22 AWG | same role |
| 34 | Deutsch DTM 4 | X40-X45 (W40-W45) | 5 V encoder | encoder | PTC ~0.1 A | 22 AWG | same role |
| 35 | Barrel 5.5 x 2.5 mm plug (forced) | Jetson J320 (W2) | 19 V or 12 V | Jetson | F207 | 18 AWG | **residual R4** vs module DC jacks of the hub (W14) and switch (W54), types TBD [S2] |
| 36 | RJ45 carrying passive PoE | PoE injector output -> Groove 52ac (W9) | 24 V passive PoE [S2] | PoE power + data | injector output limit TBD | Cat cable | **residual R5** vs plain RJ45 ports (Jetson, switch) |
| 37 | RJ45 data, USB | W4 (J321/J322), W8, W10 | data / USB 5 V | data | host-limited | cable | same role within each standard |

**Residual mateable pairs (different role or protection level; documented, not solved)**

| # | Pair | What goes wrong | Mitigation now | Owner |
|---|---|---|---|---|
| R1 | MDDS30 Grove J4n4 (AN) <-> J4n5 (DIG) legs of the W31-W33 Y-split | PWM on IN (direction) and DIR level on AN (speed): wrong speed or direction at power-up | Label the legs "AN" / "DIG", different heat-shrink colours; the 7.3 pre-power check with wheels off the ground | Krishna |
| R2 | Offset insertion cases B1-B7 | see bench list | bench test before ordering in quantity | Chris |
| R3 | Encoder GH 4 <-> ODrive / J603 GH 4, only if the encoder re-spin keeps GH 4 (C10 not adopted) | ODrive J16 pin 1 (12 V IN) onto encoder signal pins, or 5 V encoder supply onto CAN | Adopt C10; otherwise **reach separation is unproven** (no fixing points or reach recorded) and must be measured on the built harness | encoder board owner (TBD) / Ricky |
| R4 | W2 Jetson barrel plug <-> hub (W14) or switch (W54) DC jack | 19 V into a 5 V hub or 12 V switch | When the hub / switch is chosen: if either has a 5.5 mm barrel jack, end its harness in a Micro-Fit at a short module pigtail (no loose barrel plug in the bay) or use a different barrel size; TBD | Chris |
| R5 | PoE output RJ45 <-> Jetson / switch RJ45 | 24 V passive PoE into a non-PoE port (port tolerance TBD) | Only one PoE cable; coloured boot and "PoE 24 V" label at both ends; route injector output straight to the mast bulkhead | Chris |
| R6 | W5 Jetson pin 29 single Dupont housing | IMU_INT1 lands on any header pin (incl. 5 V or GND) | Label; check the pin before first power-up | Chris |

**Offset-insertion bench tests (exact parts and pins; a pin count or cavity size alone is not a proof)**

| # | Header (board) | Plug tried | Positions to try | Pass |
|---|---|---|---|---|
| B1 | J216 Micro-Fit 2x2 header (P/N TBD) | 1x2 plug (W54 / W55 / W46 type, P/N TBD) and 1x3 plug (W3 / W14) | each row and each column of the 2x2 | the plug cannot latch |
| B2 | J203 Mini-Fit Jr. 2x3 header 39-28-1063 [S19] | J215 cable housing 2x2 (P/N TBD) | columns 1-2 and 2-3 | cannot latch; if it can, record which J203 pins (COIL+, COIL-, K_AUX) meet J215 pins 1 (+24V_SCI) and 3 (GND) |
| B3 | J305 XH 7 header B7B-XH-A [S20b] | XHP-4 (W13), XHP-5 (W15), XHP-6 (W6) | every offset (plug pin 1 on J305 pins 1 to 4) | cannot latch; the risky case is plug pin 1 (+5 V on W13 / W15) on J305 pins 2-5 (PWM / DIR) |
| B4 | Comms J4 Micro-Fit 1x4 header (P/N TBD) | 1x2 (W12) and 1x3 (W14) plugs | every offset | cannot latch; else move J4 to an unused dual-row size |
| B5 | Comms J10 / Compute J303 XH 6 header B6B-XH-A [S20b] | W5 JST PH 6 plug (P/N TBD) | aligned and offset | cannot latch |
| B6 | J804 GH 8 SM08B-GHS-TB [S28]; GH 5 header (if C10) | GHR-04V-S 4-position plug | every offset | cannot latch |
| B7 | Micro-Fit 2x4 header (2 A class, P/N TBD) | W2 2x2 plug, W1 2x3 plug | every offset | cannot latch (W1 in a 2x4 would put 12 V on the Comms J1 5 V pin) |

**Conflicts resolved (D6 and new ones found by the matrix)**

| # | Conflict (before) | Risk | Fix (applied in 2, 6, 7, 13 and the BOM) |
|---|---|---|---|
| C1 | Motor outputs W25-W30 and 24 V DC feeds X34/X36 all DTP 2; §13 still said DTP 2 for motors | 24 V battery into an MDDS30 output stage, or a motor on the 25 A arm branch | Motors = **DTP 4** (DTP06-4S on the driver lead, DTP04-4P on the motor lead, pins 3-4 sealed); §13 Drivetrain item 2 corrected |
| C2 | W34 (arm, F206 25 A, 12 AWG) and W36 (science, F212 10 A, 16 AWG, 17.5 A basis) both DTP 2 at the wall and both PP45 at the PDP | 16 AWG W36 on a 25-30 A source | X36 -> **DT 3** (16 AWG fits the DT size-16 contact, so the 14 AWG pigtail is dropped); PDP J215 -> **Mini-Fit Jr. 2x2** |
| C3 | Proposed 19 V Jetson J216 Micro-Fit 1x4 = Comms J4 RGB LED 1x4 | 19 V on LED pins, or LED drivers on the Jetson | J216 = **Micro-Fit 2x2** in both Jetson options (C11; the 12 V 1x2 variant is withdrawn) |
| C4 | §2 row 21 listed the contactor as DT 4 = LED DT 4; 6.2 moved it to Mini-Fit Jr. 2x2, which would then equal J215 | 24 V coil into the 12 V LED; or J215 24 V holding the contactor closed (E-stop bypass) | J203 = **Mini-Fit Jr. 2x3**; J215 = 2x2 (smaller), so the only offset case is the safe one (row 5) |
| C5 | Comms J8 GPS XH 5 (pin 1 +5 V) = Compute J305-J307 XH 5 (driver PWM/DIR) | 5 V on MDDS30 AN1 = full-speed command; GPS pins driven by Teensy outputs | J305-J307 -> **XH 7, pin 1 GND** (Comms J8 kept: Chris's IDs) |
| C6 | Encoder inputs proposed XH 4 (7.7) = Comms J6 RFD900x XH 4 (5 V + UART) | RFD powered from an encoder signal / 5 V on RFD RX | Encoder inputs **stay JST GH 4** (as built [S28]); proposal withdrawn |
| C7 | J214 (arm feed, F206 25 A) and J601 were PP45 = drive feeds J211-J213 (30 A); W34's arm-side supply end could also mate an ODrive cable W47-W52 (16 AWG, 15 A branch) inside the arm module | arm on a 30 A branch; 16 AWG ODrive cable on a 25 A source, bypassing F601-F606 | **J214 and J601 = screw terminal / lug (P/N TBD)**; W34 keeps one plug only, X34 DTP 2 at the wall |
| C8 | J611-J616 PP45 inside the arm module = J601 / W34 | as C7 | **J611-J616 = screw terminal on the arm board (P/N TBD)**, not pluggable; ODrive end per W47-W52, see HARNESS_PIN_MAP |
| C9 | W5 (Comms J9, Jetson GPS/IMU) and W6 (Comms J10 / Compute J303, Teensy RFD/LED) both XH 6 | two 3.3 V outputs driving each other; Jetson pins on Teensy nets | **Comms J9 -> JST PH 6** (P/Ns TBD); W6 stays XH 6 |
| C10 | Encoder inputs J801-J813 GH 4 = ODrive / J603 GH 4; the "wall between them" claim had no fixing points or reach | 12 V ODrive pin onto encoder signals; 5 V onto CAN | **Encoder inputs -> JST GH 5** on the encoder re-spin (header P/N TBD); the AMT103 cable is 5-position at the encoder [S31]. Else residual R3 |
| C11 | Micro-Fit 1x2 on 2 A (J220, Comms J2, J3), 5 A (J219, Comms J5) and 7.5 A (J216 12 V case) branches | a 2 A-class module lead on a 5 A or 7.5 A fuse | **J216 = Micro-Fit 2x2 in both Jetson options**; **2 A class -> Micro-Fit 2x4** (P/N TBD); 1x2 stays only for the 5 A class |
| C12 | W5 Jetson end = six 1-position Dupont housings on the 40-position J301 | a single housing can land on 5 V pins 2 / 4 | **2x5 Dupont housing on pins 1-10** + 1-position on pin 29 (P/Ns TBD); pin 29 = R6 |

**DTP current check: DECISION D8 (Chris/team).** The TE DTP size-12 contact is rated **25 A max** [S32]. Motor nominal 5.0 A and rated 6.7 A EST are far below, but the motor stall current is **30 A EST** (no motor datasheet yet, Steven) and the MDDS30 can deliver 30 A per channel [S8]; the upstream F203-F205 30 A fuse feeds two channels and does not protect one PWM output. The earlier argument (a 2 s firmware stall cut-off plus the contact's thermal time constant) is **withdrawn**: the firmware stop is not written or tested and no TE thermal data was opened. Options:
1. **Measure first.** Get the stall current from the motor datasheet or a locked-rotor bench test at 24 V. If stall <= 20 A (80 % of 25 A), DTP 4 stays.
2. **Parallel two DTP contacts per motor lead** (pins 1+3 = M_A, 2+4 = M_B): only if TE documents current sharing for DTP; no TE statement found, so **not allowed until TE confirms (TBD)**.
3. **Larger family at the wall:** Deutsch DTHD (size 8/4/0 contacts, P/N and rating TBD from TE) or an Anderson PP45 pair at the bulkhead (55 A max per pole [S17], but not sealed and must then be added to the mis-mate matrix as a new role).
4. **Verified current limit:** a driver or firmware current limit <= 20 A, proven by a stall test on the bench (MDDS30 has no adjustable current limit in [S8]: TBD).
Recommendation: option 1 first (cheapest), option 3 if the measured stall exceeds 20 A.

**Mini-Fit Jr. check (J215, F212).** 39-28-1063 (6-position) and 39-28-1043 (4-position) are vertical through-hole headers, 4.20 mm pitch, 9 A/contact max, 600 V [S19][S35] (both checked on the Molex pages). The drawing says the housing is **not** for parallel current sharing [S19], so each net uses one contact. The 10 A F212 was above the 9 A contact rating, so **F212 -> 7.5 A** (fuse <= contact rating). With the 80 % rule the J215 load cap becomes **6 A** (7.5 x 0.8), replacing the earlier 8 A. The per-circuit derating for a 4-position housing with 16 AWG in the Molex product spec PS-5556-001-001 is 8 A per contact with a 16 AWG brass terminal (rev H1). **Drawn value: F212 = 6 A, load at most 4.8 A.** Cable housing (5557 series, 2x2 / 2x3) and the 5556 terminal for 16 AWG: **P/N TBD** (the 39-01-2040 / 39-01-2060 numbers were series guesses and are withdrawn until read from Molex).

**W1 single-contact-open check (Micro-Fit 2x3, 6.5 A per contact with all six powered, Molex PS-43045; the 8.5 A of the 43030-0038 terminal [S18] is for fewer contacts).** W1 carries +12 V on pins 1-2 (F208 10 A, 6.58 A max load) and +5 V on pin 3, with three GND contacts 4-6 for the whole return (6.58 + 1.48 = 8.06 A). One +12 V contact open: 6.58 A on one contact = 101 % of 6.5 A: **FAIL, and a current between 6.5 A and 10 A is not cleared by F208**, so the contact is not protected by the fuse. One GND contact open: 8.06 / 2 = 4.03 A per contact (62 %). Two GND contacts open: 8.06 A on one = 124 % (FAIL). Bundle heating: **TBD**. Change the connector or limit the current: **open decision**. Required bench test: W1 with one +12 V contact and then one GND contact removed, 6.58 A + 1.48 A load for 30 min, contact temperature rise logged (owner Chris). W1 is **not passed**.

**Recommendation:** apply C1-C12 as written. **DECISION D10 (Chris/team):** confirm C7-C12 (screw terminals for J214 / J601 / J611-J616, Micro-Fit 2x2 J216 and 2x4 for the 2 A class, JST PH 6 for Comms J9, GH 5 encoder inputs, 2x5 Dupont at J301), run B1-B7 with sample parts, then order from CONNECTOR_BOM.md.

**Sources added for section 6 (2026-12-01; kept here so section 16 is unchanged):**
- [S32] TE DTP06-4S product page (plug, "Housing for Female Terminals", socket, 4 positions, size 12, Contact Current Rating (Max) 25 A): https://www.te.com/en/product-DTP06-4S.html
- [S33] TE DT06-3S product page (plug, socket, 3 positions, size 16, 13 A): https://www.te.com/en/product-DT06-3S.html
- [S34] TE DTM06-4S product page (plug, socket, 4 positions, size 20, 7.5 A): https://www.te.com/en/product-DTM06-4S.html
- [S35] Molex 39-28-1043: https://www.molex.com/en-us/products/part-detail/0039281043
- [S36] Molex 43030-0038 Micro-Fit terminal, 18 AWG; hand tool 63828-0200: https://www.molex.com/en-us/products/part-detail/0430300038
- [S37] Molex Mini-Fit Jr. product spec PS-5556-001-001 (derating): https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/555/5556/PS-5556-001-001.pdf
- [S38] TE EV200 datasheet (aux contact min load 8 V / 100 mA; coil lead red +, black -, aux white; leads 390 mm; page not re-opened): https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=5-1773450-5_sec7_EV200A&DocType=Catalog+Section&PartCntxt=4-1618387-1
- [S39] JST GH datasheet (SSHL-002T-P0.2 = 30-26 AWG): https://www.jst-mfg.com/product/pdf/eng/eGH.pdf#page=2
- [S40] Internal design check of 2026-12-03 (not in this repo)
- [S41] ODrive CAN guide: https://docs.odriverobotics.com/v/latest/guides/can-guide.html (read 2026-12-03 via summary: `CAN 120R` on-board 120 ohm switch; "CAN signals are referenced to DC-"; CAN GND to DC- at a single system star point; nominal bus resistance 60 ohm between CANH and CANL)
- [S20b] JST XH datasheet (SXH-001T-P0.6 = 28-22 AWG, SXH-002T-P0.6 = 30-26 AWG; XHP-2..XHP-20, B2B-XH-A..B20B-XH-A; crimping by applicator APLMK SXH001-06 on AP-K2N / MKS-L): https://www.jst-mfg.com/product/pdf/eng/eXH.pdf

---

## 7. PCB-to-harness interface tables

Each table row is one connector on that board. The last column names the far-end connector and the cable. Section 7.9 checks that every pair matches.

### 7.1 PDP (page 2, Bryan)

| ID | Function | Voltage | Current | Pins | Pin assignment | Mating connector | Harness destination (cable) |
|---|---|---|---|---|---|---|---|
| J201 | Main power in | 24 V | 59.8 A EST (80 A fuse) | 2 | 1 +24V_MAIN (from K202 A2), 2 GND (battery -) | Powerpole PP75 2-pole, 8 AWG contacts | K202 A2 stud (W18) and battery AS150U - (W16) |
| J202 | E-stop loops | 24 V | coil current TBD (F217 3 A) | 6 | 1 COIL_FEED (REC Contactor+), 2 COIL+ (-> K201 and K202 via J203, J205), 3 REC_FEED (F217 out), 4 REC_FEED_SW (-> REC Supply+ and Pack+), 5-6 spare (E-stop status contact, TBD) | Deutsch DT 6-pin: DT06-6S plug (sockets) on the PDP lead, DT04-6P receptacle (pins) at the panel (6.1; P/Ns in CONNECTOR_BOM) | E-stop panel J250 (W19) |
| J203 | Contactor coil + aux | 24 V coil; aux dry contact | coil TBD | 6 (4 used) | 1 COIL+, 2 COIL- (-> REC Contactor-), 3 24V_AUX, 4 K1_AUX, 5-6 empty | Molex **Mini-Fit Jr. 2x3**: header 39-28-1063 [S19], 6-position 5557-series cable housing (P/N TBD) (was DT 4, then 2x2; changed per 6.2 C4) | K201 coil and aux leads (W20) |
| J204 | Contactor status out | 3.3 V (Compute pull-up) | 0.33 mA EST (3.3 V / 10 k pull-up, a design choice) | 2 | 1 K_AUX (optocoupler OK201, low = closed), 2 GND | JST XHP-2 | Compute J310 (W21) |
| J205 | Contactor K202 coil + aux | 24 V | coil TBD | 6 (4 used) | 1 COIL+, 2 COIL-, 3 24V_AUX, 4 K2_AUX, 5-6 empty | as J203 | K202 leads (W56) |
| J206 | Contactor K202 status out | 3.3 V | 0.33 mA EST | 2 | 1 K_AUX2 (OK202, low = closed), 2 GND | JST XHP-2 | Compute J312 (W57) |
| J211 | Drive feed 1 | 24 V | 13.4 A (30 A fuse F203) | 2 | 1 +24V_DRV1, 2 GND | Powerpole PP45 2-pole | MDDS30 #1 J411 (W22) |
| J212 | Drive feed 2 | 24 V | 13.4 A (F204) | 2 | 1 +24V_DRV2, 2 GND | PP45 | MDDS30 #2 J421 (W23) |
| J213 | Drive feed 3 | 24 V | 13.4 A (F205) | 2 | 1 +24V_DRV3, 2 GND | PP45 | MDDS30 #3 J431 (W24) |
| J214 | Arm feed | 24 V | 10 A EST (F206 25 A) | 2 | 1 +24V_ARM, 2 GND | **Screw terminal / lug, not pluggable** (P/N TBD; was PP45, 6.2 C7) | Arm J601 via X34 DTP 2-pin (W34) |
| J215 | Science 24 V (reserved) | 24 V | <= 4.8 A (F212 **6 A**, contact 8 A) | 4 (2 used) | 1 +24V_SCI, 3 GND, 2/4 empty | **Mini-Fit Jr. 2x2**: header 39-28-1043 [S35], 4-position 5557-series cable housing (P/N TBD) (was PP45, 6.2 C2) | Science off-board actuator driver U710 via X36 **DT 3-pin** (W36), not the Science PCB |
| J216 | Jetson | 19 V | 2.84 A (F207 4 A) | 4 (2 used) | 1 +19V_JETSON, 3 GND, 2/4 empty | **Micro-Fit 2x2** (header and housing P/N TBD; 6.2 C3, C11) | Jetson J320 barrel (W2) |
| J217 | Comms 12 V + 5 V | 12 V / 5 V | 6.58 A / 1.48 A | 6 | 1-2 +12V, 3 +5V, 4-6 GND [S2] | Micro-Fit 2x3, 43025-0600 [S18] | Comms J1 (W1) |
| J218 | Logic 5 V | 5 V | 0.5 A (F210 3 A) | 3 | 1 +5V_LOGIC, 2 GND, 3 key (empty) | Micro-Fit 1x3 | Compute J304 (W3) |
| J219 | Science 12 V | 12 V | 2.0 A (F211 5 A) | 2 | 1 +12V_SCI, 2 GND | Micro-Fit 1x2 | Science J701 via X35 DT 2-pin (W35) |
| J220 | Cooling fans | 12 V | <= 1.4 A (F215 2 A) | 8 (2 used) | +12V_FAN, GND (positions TBD from the Molex drawing) | **Micro-Fit 2x4** (2 A class, P/N TBD; 6.2 C11) | Fan harness (W46, fans TBD) |

Chassis parts of the PDP assembly (not PCB connectors): F201 (box lugs, 8 AWG), K201 EV200 (main studs, size TBD [S14]), U204 REC pre-charge (screw terminals, TBD), battery BT201 AS150U-F <-> harness plug P200 AS150U-M (W16).

### 7.2 Compute/Logic (page 3)

Interface currents marked "< 0.1 A EST" or "< 10 mA EST" in 7.2-7.6 are our estimates for logic-level and CAN lines (signal pins, no power pins). They are not from a datasheet; they only feed the wire-gauge choice, which is set mechanically (22-24 AWG) anyway.

| ID | Function | Voltage | Current | Pins | Pin assignment | Mating connector | Harness destination (cable) |
|---|---|---|---|---|---|---|---|
| J301 | Jetson 40-pin header (on the Jetson) | 3.3 V logic | < 0.1 A EST | 40 (6 used) | 3 IMU_SDA, 5 IMU_SCL, 6 GND, 8 GPS_RX, 10 GPS_TX, 29 IMU_INT1 [S3] | 2.54 mm Dupont 2x20 housing | Comms J9 (W5) |
| J302 | CAN to arm | CAN | < 0.1 A EST | 3 | 1 CAN_H, 2 CAN_L, 3 GND [S3] | JST XHP-3 | Arm J602 via X7 DTM 3-pin (W7) |
| J303 | Comms signals (new) | 3.3 V | < 0.1 A EST | 6 | 1 RFD_TX, 2 RFD_RX, 3 LED_R, 4 LED_G, 5 LED_B, 6 GND [S3] | XHP-6 | Comms J10 (W6) |
| J304 | Logic power in (new) | 5 V | 0.5 A | 3 | 1 +5V, 2 GND, 3 key | Micro-Fit 1x3 | PDP J218 (W3) |
| J305 | MDDS30 #1 control (new) | 3.3 V logic | < 10 mA EST | **7** | **1 GND**, 2 DRV1_PWM1, 3 DRV1_PWM2, 4 DRV1_DIR1, 5 DRV1_DIR2, 6 GND, 7 NC | **XH 7** (B7B-XH-A / XHP-7 [S20b]; was XH 5 = Comms J8 GPS shape, 6.2 C5) -> Y-split to 2 Grove 4-pin | MDDS30 #1 J414 (AN) + J415 (DIG) (W31) |
| J306 | MDDS30 #2 control (new) | 3.3 V | < 10 mA EST | 7 | as J305 with DRV2_* | XH 7 | MDDS30 #2 J424 + J425 (W32) |
| J307 | MDDS30 #3 control (new) | 3.3 V | < 10 mA EST | 7 | as J305 with DRV3_* | XH 7 | MDDS30 #3 J434 + J435 (W33) |
| J308 | Encoder board L (new) | 5 V / 3.3 V | 0.02 A | 10 | 1 ENC1_A, 2 ENC1_B, 3 ENC3_A, 4 ENC3_B, 5 ENC5_A, 6 ENC5_B, 7 +5V_ENC (via PTC), 8 +3V3 (Teensy 3.3 V), 9 GND, 10 GND | XHP-10 | Encoder L J804 (W38) |
| J309 | Encoder board R (new) | 5 V / 3.3 V | 0.02 A | 10 | as J308 with ENC2/ENC4/ENC6 | XHP-10 | Encoder R J814 (W39) |
| J310 | Contactor status in (new) | 3.3 V | 0.33 mA EST (3.3 V / 10 k); the aux contact itself carries 110-140 mA on the PDP | 2 | 1 K_AUX (10 k pull-up to 3.3 V, EST design value: low pull-up current, no datasheet requirement; + RC filter), 2 GND | XHP-2 | PDP J204 (W21) |
| J312 | Contactor K202 status in | 3.3 V | 0.33 mA EST | 2 | 1 K_AUX2 (10 k pull-up), 2 GND | XHP-2 | PDP J206 (W57) |
| J311 | CAN to science (new) | CAN (vs UART TBD) | < 0.1 A EST | 4 | 1 GND, 2 CAN_H, 3 CAN_L, 4 NC. Re-pinned to match Kaden J702 | XHP-4 | Science J702 via X37 DTM 3-pin (W37) |
| J320 | Jetson DC jack (on the Jetson) | 19 V | 2.84 A | 2 (barrel) | centre positive | 5.5 x 2.5 mm plug [S23] | PDP J216 (W2) |
| J321 / J322 | Teensy micro-USB / Jetson USB-A | USB | — | — | USB data; cut VIN-VUSB on the Teensy [S3] | off-the-shelf cable | W4 |

Encoder numbering follows the motor numbering (odd = left, even = right): ENC1 LF, ENC2 RF, ENC3 LM, ENC4 RM, ENC5 LR, ENC6 RR. The current Compute sheet has `ENC1..ENC6_A/B_3V3` on fixed Teensy pins [S4 Integration netlist]; only the connector grouping is new.

CAN bus order once science joins: **Science (120 ohm on the science board) — Compute (no termination) — Arm (120 ohm on the last ODrive)**. R301 on Compute then becomes **DNP**. If science stays off CAN, keep R301.

### 7.3 Drivetrain (page 4, Krishna): MDDS30 #n, n = 1, 2, 3

| ID | Function | Voltage | Current | Pins | Pin assignment | Mating connector | Harness destination (cable) |
|---|---|---|---|---|---|---|---|
| J4n1 | Power in (B+ / B-) | 24 V | 13.4 A, 60 A short | 2 | 1 B+, 2 B- | Screw terminal on the module [S8]; 12 AWG ferrules; max wire size TBD | PDP J211 / J212 / J213 (W22 / W23 / W24) |
| J4n2 | Motor LEFT (CH1) | 24 V PWM | 6.7 A, stall 30 A EST | 2 | 1 MLA, 2 MLB | Screw terminal | n=1: M1 LF (W25), n=2: M3 LM (W27), n=3: M5 LR (W29), each via **DTP 4-pin** (pins 1-2 used) at the wall, 6.2 |
| J4n3 | Motor RIGHT (CH2) | 24 V PWM | as J4n2 | 2 | 1 MRA, 2 MRB | Screw terminal | n=1: M2 RF (W26), n=2: M4 RM (W28), n=3: M6 RR (W30) |
| J4n4 | Grove ANALOG/PWM | 3.3 V logic (HIGH >= 1.3 V [S8]) | < 10 mA EST | 4 | 1 AN1 (PWM left), 2 AN2 (PWM right), 3 NC, 4 GND (pin order TBD: check silk) | Grove 4-pin buckled cable (included with the driver [S8]) | Compute J305 / J306 / J307 pins 2, 3, 1 (W31 / W32 / W33) |
| J4n5 | Grove DIGITAL | 3.3 V logic | < 10 mA EST | 4 | 1 IN1 (DIR left), 2 IN2 (DIR right), 3 NC, 4 GND | Grove 4-pin | Compute J30x pins 4, 5, 6 (same cable) |

DIP switch for PWM mode (SW1 = 1, SW2 = 0) and battery type LiPo (SW7-8 = 00, warning at 3.0 V/cell) per [S8] p.12. **SW3-SW6: TBD (not set in this doc).** Before the first power-up Krishna must confirm from the manual for the **actual board revision** [S8]: (a) the setting for **independent dual channel** with **sign-magnitude** input (PWM = speed, DIR = direction), which is what J305-J307 drive; (b) the channel-direction note for `Independent Both` in [S8] 8.2 (check each channel's direction with the motor off the ground); (c) the Grove pin order on the silk (J4n4 / J4n5 pin 1); (d) that PWM low / pins floating at Teensy reset = **stop**. Record the final SW1-SW8 pattern on the drivetrain sheet. **7 -> 4+4 split (W31-W33, XH 7 per 6.2 C5):** J30x-2 -> J4n4-1 (AN1), J30x-3 -> J4n4-2 (AN2), J30x-4 -> J4n5-1 (IN1), J30x-5 -> J4n5-2 (IN2), J30x-1 -> J4n4-4 (GND), J30x-6 -> J4n5-4 (GND), J30x-7 = NC, J4n4-3 / J4n5-3 = NC (cut back and insulated); pin numbers follow the table above and must be re-checked against the silk (c). Motors M1-M6: flying leads -> **DTP04-4P receptacle (pins)** on the motor lead, mating a **DTP06-4S plug (sockets)** on the driver lead, pins 1-2 used, 3-4 sealed, at the wall X25-X30 (6.1, 6.2).

### 7.4 Comms/Navi (Chris, J1-J10) — summary of [S2]

| ID | Voltage | Pins | To (cable) |
|---|---|---|---|
| J1 | 12 V + 5 V | 6 (Micro-Fit 2x3) | PDP J217 (W1) |
| J2 | 12 V (2 A class) | 8, 2 used (**Micro-Fit 2x4**, 6.2 C11) | Ethernet switch (W54) |
| J3 | 12 V (2 A class) | 8, 2 used (**Micro-Fit 2x4**, 6.2 C11) | PoE injector (W55) |
| J4 | 12 V LED | 4 (Micro-Fit 1x4 -> DT 4 at wall X11) | RGB LED (W11) |
| J5 | 12 V LiDAR | 2 (Micro-Fit 1x2 -> DT 2 at wall X12) | LiDAR (W12) |
| J6 | 5 V + UART | 4 (XH) | RFD900x (W13) |
| J7 | 5 V | 3 (Micro-Fit 1x3) | USB hub (W14) |
| J8 | 5 V + UART + PPS | 5 (XH) | GPS (W15) |
| J9 | 3.3 V signals | 6 (**JST PH**, 6.2 C9) | Jetson J301 (W5) |
| J10 | 3.3 V signals | 6 (XH) | Compute J303 (W6) |

Note: `Integration/README.md` would renumber Comms to 5xx at annotation; this doc keeps J1-J10 as instructed so it matches Chris's doc. Decide one scheme before annotation (open item).

### 7.5 Robo Arm (page 6, Ricky)

| ID | Function | Voltage | Current | Pins | Pin assignment | Mating connector | Harness destination (cable) |
|---|---|---|---|---|---|---|---|
| J601 | Arm power in | 24 V | 10 A EST (F206 25 A upstream) | 2 | 1 +24V_ARM, 2 GND | **Screw terminal, not pluggable** (P/N TBD; was PP45, 6.2 C7) | PDP J214 via X34 DTP 2-pin (W34) |
| J602 | CAN in | CAN | < 0.1 A EST | 3 | 1 CAN_H, 2 CAN_L, 3 CAN_GND | XHP-3 (inside the module) | Compute J302 via X7 DTM 3-pin (W7) |
| J603 | CAN out to ODrive chain | CAN | < 0.1 A EST | **4** (was 3) | 1 CAN_H, 2 CAN_L, 3 CAN_GND, 4 NC (cavity empty) | **JST PH 4-pin**: header B4B-PH-K-S, housing PHR-4, terminal SPH-002T-P0.5S (J16 end of W53a stays GH: GHR-04V-S, SSHL-002T-P0.2), 30-26 AWG [S22][S39]. **ODrive J16 = J17 pinout: 1 = 12V IN (optional logic supply, not used), 2 = CAN_H, 3 = CAN_L, 4 = GND (NC inside the S1)** [ODrive pinout image https://docs.odriverobotics.com/v/latest/_images/s1_pinout.png (quoted, page not re-opened) [S40]]. So the cable is **not** 1:1 | **W53a: J603 1 -> J16 2, 2 -> 3, 3 -> 4** (J603 pin 4 and J16 pin 1 empty). **W53b-W53f: ODrive #k J17 -> #k+1 J16 (k = 1-5), 2 -> 2, 3 -> 3, 4 -> 4 only**, pin 1 empty. **Termination:** `CAN 120R` switch **ON on ODrive #6 only** [S41], OFF on #1-#5; other bus end = Compute R301, or Science if it joins (then R301 DNP, 7.2). **CAN_GND vs DC-:** the S1 CAN is referenced to DC- [S41]; CAN_GND (= Compute GND via W7) meets DC- only at the single PDP join J0 (10, 10.1), never on the arm board. **Check:** power off, all nodes plugged, CAN_H-CAN_L about **60 ohm** [S41]. Detail: HARNESS_PIN_MAP 3.3 |
| J611-J616 | ODrive #1-#6 DC feed (after F601-F606) | 24 V | TBD (15 A fuse each) | 2 | 1 +24V_ODn, 2 GND | **Screw terminal on the arm board** (P/N TBD; was PP45, 6.2 C8) -> ODrive DC+/DC- pads or TB005-762-07BE [S22] (ODrive end: HARNESS_PIN_MAP) | ODrive S1 #1-#6 (W47-W52) |

### 7.6 Science (page 7, Kaden: his Rev5 source has J1-J5 [S29], renumbered J701-J705; J706 is a new proposal)

| ID | Function | Voltage | Current | Pins | Pin assignment | Mating connector | Harness destination (cable) |
|---|---|---|---|---|---|---|---|
| J701 | 12 V in (was J1) | 12 V | 2.0 A EST | 2 | 1 +12V, 2 GND | Micro-Fit 1x2 | PDP J219 via X35 DT 2-pin (W35) |
| J702 | Control (was J2) | CAN | < 0.1 A EST | 3 | 1 CAN_H, 2 CAN_L, 3 GND (if CAN is chosen; TBD [S29]) | XHP-3 | Compute J311 via X37 DTM 3-pin (W37) |
| J703 | Sensors (was J3) | 5 V / 3.3 V | TBD | TBD | TBD (sensors not chosen [S29]) | XH (pin count TBD) | Science sensors |
| J704 | Actuator control (was J4) | 3.3/5 V | TBD | TBD | PWM / EN / feedback / GND (TBD) | XH | Actuator driver (TBD) |
| J705 | **Deleted from the Science PCB** (was J5). The 24 V actuator power goes PDP J215 -> W36 -> the off-board actuator driver U710 directly, so motor current never crosses the low-power Science board (original Science table). The Science board only sends control on J704 | — | — | — | — | — | — |
| J706 | Debug (**new proposal, not in Kaden's Rev5 source** [S29]) | — | — | TBD | GND + debug | 2.54 mm header (P/N TBD) | Bench only |

### 7.7 Wheel encoder boards (page 8)

| ID | Function | Voltage | Current | Pins | Pin assignment | Mating connector | Harness destination (cable) |
|---|---|---|---|---|---|---|---|
| J801 / J802 / J803 (board L) | Encoder CH1-3 in | 5 V | 6 mA each typ., output unloaded [S31]; loaded value TBD | 4 | 1-2 = encoder A / B (**which is A and which is B: TBD**, unreadable in the PNG, HARNESS_PIN_MAP W40), 3 GND, 4 +5V_ENC [S28] | JST GH 4 (SM04B-GHS-TB) [S28] today; **GH 5 proposed on the re-spin** (6.2 C10; XH 4 withdrawn, C6) | AMT103 LF / LM / LR via X40 / X41 / X42 DTM 4-pin (W40 / W41 / W42) |
| J804 (board L) | Output to Compute | 3.3 V signals, 5 V + 3.3 V supply | 0.02 A | **10 (proposed; 8 today)** | as Compute J308 | XHP-10 (proposed; GH 8 SM08B-GHS-TB today [S28]) | Compute J308 (W38) |
| J811 / J812 / J813 (board R) | Encoder CH1-3 in | 5 V | 6 mA each | 4 | as J801 | as J801 | AMT103 RF / RM / RR via X43 / X44 / X45 (W43 / W44 / W45) |
| J814 (board R) | Output to Compute | as J804 | 0.02 A | 10 | as Compute J309 | XHP-10 | Compute J309 (W39) |

### 7.8 E-stop panel and contactor

| ID | Function | Voltage | Current | Pins | Pin assignment | Mating connector | Harness destination (cable) |
|---|---|---|---|---|---|---|---|
| J250 | E-stop panel (S201, 2-NC) | 24 V | coil current TBD (F217 3 A) | 6 | 1 COIL_FEED -> NC1 in, 2 COIL+ (NC1 out), 3 REC_FEED -> NC2 in, 4 REC_FEED_SW (NC2 out), 5-6 spare (E-stop status contact, TBD) | Deutsch DT 6-pin | PDP J202 (W19) |
| K201 coil/aux pigtail | Contactor coil + aux | 24 V / dry | coil TBD | **6-position housing, 4 used** | 1 COIL+ (TE lead **red**), 2 COIL- (**black**), 3 AUX_A, 4 AUX_B (**white** aux leads), 5-6 empty; TE coil leads 390 mm [S38] | Mini-Fit Jr. **2x3** 5557-series cable housing (P/N TBD) (6.2 C4; not DT, so it cannot mate with the LED's DT 4-pin, and larger than J215 2x2) | PDP J203 (W20) |

**EV200 auxiliary contact: DECISION D9 (Chris/team, with Bryan and Paul).** TE lists a **minimum load of 8 V / 100 mA** for the EV200 auxiliary contact [S38]. Our read in 7.1 / 7.2 (J204 -> J310, 10 k pull-up to 3.3 V) draws **0.33 mA at 3.3 V**, far below that minimum, so the contact-position feedback may be unreliable (contact film not broken through). Options:
1. **Wetting-current circuit (recommended):** drive the aux contact from 24V_AUX (F202) through a resistor sized for >= 100 mA (e.g. 24 V / 100 mA = 240 ohm, about 2.4 W: EST, size the resistor and duty when chosen) and read it through an optocoupler into J310 (3.3 V side isolated). Meets 8 V / 100 mA; costs ~2.4 W while closed.
2. **A contactor with a low-level (dry-circuit) aux rating:** P/N TBD; change K201 only if a rated part is found.
3. **Read the coil current instead** (current sense on COIL- at J203-2): shows the coil is driven, **not** that the main contacts closed (a welded or stuck contact is not detected, see D2).
Until D9 is decided, the J204 / J310 3.3 V read is marked **not verified**. Whether the 390 mm TE leads reach J203 without a splice depends on the K201 mounting position: TBD at layout.

### 7.9 Cable list W16-W55 and both-ends check

**Pin-by-pin map (both ends, net, AWG, colour, length) for every cable W1-W55 incl. W53a-f: [HARNESS_PIN_MAP.md](HARNESS_PIN_MAP.md)** (Task 2b, 2026-12-01). Where this section and the pin map differ, the pin map wins. The table below only checks pin counts; it does not set pin order (W5, W38/W39, W40-W45, W53 details are in the pin map, section 3).

W1-W15 are Chris's [S2][S3]: W1 PDP J217 <-> Comms J1 (6 / 6 pins, 12 V + 5 V), W2 PDP J216 <-> Jetson J320 (Micro-Fit 2x2, 2 used / barrel, 19 V or 12 V), W3 PDP J218 <-> Compute J304 (3 / 3, 5 V), W4 USB, W5 Comms J9 <-> Jetson J301 (6 used / 6), W6 Comms J10 <-> Compute J303 (6 / 6), W7 Compute J302 <-> X7 <-> Arm J602 (3 / 3 / 3, CAN), W8-W10 Ethernet / USB, W11-W15 Comms J4-J8 <-> devices (**W11 = RGB LED only**, as in the Comms doc; wall connectors X11 DT 4 for W11 and X12 DT 2 for W12). New in this doc: W54 Comms J2 <-> Ethernet switch (2, 12 V) and W55 Comms J3 <-> PoE injector (2, 12 V); the device-side connectors are TBD in [S2]. Each W number is used once.

| Cable | End A (pins, V) | In-line wall connector | End B (pins, V) | Wire | Match? |
|---|---|---|---|---|---|
| W16 | BT201 AS150U-F / P200 AS150U-M (2, 24 V) | — | F201 line-side box lug (+) and PDP J201-2 (-) | 8 AWG pair | yes (+/- split) |
| W17 | F201 load-side box lug | — | K201 A1 stud (ring lug) | 8 AWG | yes |
| W18 | K202 A2 stud | — | PDP J201-1 | 8 AWG | yes |
| W19 | PDP J202 (6, 24 V) | (panel is outside the bay: DT is the wall connector) | J250 (6, 24 V) | 18 AWG x4 (+2 spare) | 6 = 6, yes |
| W20 | PDP J203 (Mini-Fit Jr. 2x3, 4 used, 24 V coil + dry aux) | — | K201 pigtail (4) | 18 AWG coil, 22 AWG aux | 4 = 4, yes |
| W21 | PDP J204 (2, 3.3 V) | — | Compute J310 (2, 3.3 V) | 22 AWG pair | 2 = 2, yes |
| W22 / W23 / W24 | PDP J211 / J212 / J213 (2, 24 V) | — | MDDS30 J411 / J421 / J431 (2, 24 V) | 12 AWG pair | yes |
| W25 / W26 | MDDS30 J412 / J413 (2, 24 V PWM) | X25 / X26 DTP 4 (DTP06-4S driver side / DTP04-4P motor side, 2 used) | M1 LF / M2 RF leads | 14 AWG pair | yes |
| W27 / W28 | MDDS30 J422 / J423 | X27 / X28 DTP 4 (2 used) | M3 LM / M4 RM | 14 AWG pair | yes |
| W29 / W30 | MDDS30 J432 / J433 | X29 / X30 DTP 4 (2 used) | M5 LR / M6 RR | 14 AWG pair | yes |
| W31 / W32 / W33 | Compute J305 / J306 / J307 (XH 7, 3.3 V) | — | MDDS30 #n J4n4 (4) + J4n5 (4) | 24 AWG | 4 signals + 2 GND + 1 NC = 7, yes |
| W34 | PDP J214 (2, 24 V) | X34 DTP 2 | Arm J601 (2, 24 V) | 12 AWG pair | yes |
| W35 | PDP J219 (2, 12 V) | X35 DT 2 | Science J701 (2, 12 V) | 18 AWG pair | yes |
| W36 | PDP J215 (Mini-Fit Jr. 2x2, 2 used, 24 V) | X36 **DT 3** (pin 3 sealed; 16 AWG fits the DT size-16 contact, no pigtail) | **Science off-board actuator driver U710 power input** (driver not chosen; connector TBD), **not** the Science PCB | 16 AWG pair | TBD (driver connector) |
| W37 | Compute J311 (3, CAN) | X37 DTM 3 | Science J702 (3, CAN) | 22 AWG TP + GND | yes |
| W38 | Encoder L J804 (10) | — | Compute J308 (10) | 24 AWG | yes (after J804 change) |
| W39 | Encoder R J814 (10) | — | Compute J309 (10) | 24 AWG | yes (after J814 change) |
| W40-W42 | AMT103 LF / LM / LR (encoder cable, 4 used, 5 V) | X40-X42 DTM 4 (22 AWG pigtail, 5.1) | Encoder L J801 / J802 / J803 (4, 5 V) | 24-26 AWG + 22 AWG pigtail at X | 4 = 4, yes |
| W43-W45 | AMT103 RF / RM / RR (4 used, 5 V) | X43-X45 DTM 4 (22 AWG pigtail, 5.1) | Encoder R J811 / J812 / J813 (4, 5 V) | 24-26 AWG + 22 AWG pigtail at X | 4 = 4, yes |
| W46 | PDP J220 (Micro-Fit 2x4, 2 used, 12 V) | — | Fans (TBD) | 18 AWG | TBD (fan connector) |
| W47-W52 | Arm J611-J616 (2, 24 V) | — | ODrive #1-#6 DC pads (2) | 16 AWG pair | yes |
| W53a | Arm J603 (4, JST PH, CAN; pin 4 empty) | — | ODrive #1 J16 (4, JST GH [S22]; pin 1 12V IN empty) | 26 AWG twisted pair + 26 AWG GND (GH max 26 AWG) | 3 wires: J603 1/2/3 -> J16 2/3/4, yes (7.5) |
| W53b-W53f | ODrive #k J17 (4, GH) | — | ODrive #k+1 J16 (4, GH), k = 1-5; `CAN 120R` ON at #6 only | 26 AWG TP + GND, <= 0.3 m each (EST) | 3 wires 2/3/4 -> 2/3/4, pin 1 empty, yes |
| W54 | Comms J2 (Micro-Fit 2x4, 2 used, 12 V) | — | Ethernet switch input (connector TBD [S2]) | 18 AWG pair | TBD (device connector) |
| W55 | Comms J3 (Micro-Fit 2x4, 2 used, 12 V) | — | PoE injector input (connector TBD [S2]) | 18 AWG pair | TBD (device connector) |
| W56 | PDP J205 (Mini-Fit Jr. 2x3, 4 used) | — | K202 pigtail (4) | 18 AWG coil, 22 AWG aux | 4 = 4, yes |
| W57 | PDP J206 (2, 3.3 V) | — | Compute J312 (2, 3.3 V) | 22 AWG pair | 2 = 2, yes |
| W58 | K201 A2 stud | — | K202 A1 stud | 8 AWG | yes |

---

## 8. Reverse-polarity plan

Rule used: add active protection only where a reversed connection is **plausible** (field reconnection or hand-made harness) **and** the damage is expensive.

| Location | Plausible? | Consequence | Protection | Why |
|---|---|---|---|---|
| Battery -> PDP (BT201, W16, J201) | Low: AS150U is keyed [S6]; J201 PP75 assembled red/black | Every driver and converter (MDDS30 and ODrive have no RP protection [S8][S22]) | **Keyed connectors only** + first-power-up polarity check at TP201/TP203 | An ideal diode at 58-80 A needs large FETs and heat sinking, and it would block MDDS30 regen to the battery. Not worth it at the main input |
| PDP -> MDDS30 (J211-J213) | Medium (hand-crimped PP45) | One MDDS30 destroyed [S8] | **Keyed PP45 orientation + build check**; no active device | A series device on each 30 A branch costs heat and blocks regen |
| PDP converter inputs (U201, U202) | None: PCB traces | N/A (no field connection) | None needed. **But U1 is drawn reversed on Bryan's sheet (P3)** | Traces cannot be reconnected in the field |
| Arm entry (J601) | **High**: the arm is swapped in the field (URC 2.a.iii) | Six ODrive S1 (DC cannot tolerate reversal [S22]) | **Low-side N-FET in the return** (shifts the ODrive CAN reference: see **10.1 DECISION**; FET part TBD; Rds(on) <= 2 mohm EST -> 25^2 x 0.002 = 1.25 W at the fuse current) | Allows current both ways when on, so ODrive regen still reaches the battery. An ideal-diode controller (LM74700-Q1, 3.2-65 V [S25]) would **block regen**, so it is not used on motor feeds |
| Science 12 V (J701) | Medium (module swap) | Sensor board and sensors | **LM74700-Q1 + N-FET** (or P-FET) on J701 | No regen on 12 V, so an ideal diode is fine; 3.2-65 V input [S25] |
| Comms 12 V (J1) | Medium | Comms board | LM74700-Q1 (Chris [S2]) | Already decided |
| Compute 5 V (J304) | Low-medium | Teensy, CAN transceiver | Keyed Micro-Fit + **P-FET RP stage** (part TBD). No series diode: 0.3-0.5 V drop is too much on 5 V (Chris's reasoning [S2]) | Teensy is cheap, but losing it stops the whole rover |
| Jetson (J216 -> barrel) | Low (one cable we build) | Jetson | Keyed Micro-Fit + build check; NVIDIA carrier input protection **TBD** | One factory-style cable; checked at build |
| Signal connectors (XH, Grove, DTM) | Low | One input pin | Polarized housings | Polarized housings already prevent reversal; damage is limited to one pin |

---

## 9. Transient plan (TVS, flyback, snubber, decoupling)

| Location | Device | Purpose | Preliminary rating | Source / status |
|---|---|---|---|---|
| PDP 24 V bus (replaces Bryan's D1 SMAJ33A) | **5.0SMDJ28A** class TVS, 5 kW | Clamp contactor-opening and regen spikes on the shared bus | Standoff 28 V >= 25.2 V x 1.1; **max clamp 45.4 V at rated Ipp** (review, 5.0SMDJ datasheet) = **above the MDDS30 35 V limit**: does not protect the drivers, see **9.2 DECISION** | Part TBD. SMAJ33A is only 400 W and its clamp is far above the MDDS30 35 V limit [S4][S8] |
| Each MDDS30 input (J4n1) | SMBJ28A, 600 W (Krishna) | Local clamp at the driver | Standoff 28 V [S5]; **max clamp 45.4 V at rated Ipp** (review) > 35 V | Keep only as a fast spike clamp; it is **not** the over-voltage protection for the MDDS30 (9.2) |
| Each motor (across MLA/MLB, MRA/MRB) | SMBJ28CA, bidirectional (Krishna) | Clamp brush / back-EMF spikes on 1.5 m leads | Standoff 28 V [S5] | Keep; place at the motor end of the lead (EST) |
| Motor leads | **No capacitor across the H-bridge output** unless EMI testing needs it | An 18 kHz PWM [S8] would charge and discharge it every cycle | — | EST |
| Arm entry (J601) | SMCJ28A, 1.5 kW | Clamp at module input after the RP FET | Standoff 28 V; **45.4 V @ 33.1 A** (review, SMCJ datasheet) < ODrive S1 50.5 V max [S22], but MOSFET and wiring overshoot and pulse energy are not yet checked | Part kept as candidate (9.2) |
| ODrive S1 | **Own brake resistor per S1** if regen can exceed what the battery absorbs | Regen when the contactor is open | Per ODrive [S22] ("Each S1 must utilize its own separate brake resistor") | Missing on Ricky's sheet |
| Comms J1 | SMAJ15A (12 V), SMAJ5.0A (5 V) | Feed spikes | [S2] | Chris |
| PDP 12 V and 5 V rail outputs | SMAJ15A, SMAJ5.0A | Protect every 12 V / 5 V branch at the source | VWM 15 V / 5.0 V (Vishay SMAJ [S2]) | New |
| Science J701 | SMAJ15A | Long run through the wall | as above | New |
| Contactor coil K201 | `EV200HRANA` = 28 V DC coil with a **mechanical economizer** (TE product page [S14]). The "back-EMF 0 V" figure is not used for this part. Suppression need: **TBD (read the TE coil table for this option)**; if needed, diode + zener (not a plain diode, which slows contact opening, EST) | Coil switch-off spike | TBD | DNP footprint on PDP |
| E-stop / K_AUX / Grove inputs at the Teensy | 1 k + 100 nF RC on K_AUX (EST); 100 ohm series on PWM/DIR lines (EST) | Debounce, ringing, ESD on long logic runs | EST | New |
| CAN at the wall (X7, X37) | CAN ESD/TVS array (part TBD) | ESD on removable modules | TBD | New |

### 9.1 Bulk capacitance (only where there is a reason)

| Location | Value | Reason | Basis |
|---|---|---|---|
| PDP bus (C1) | 8200 uF (Bryan) -> keep value, **raise voltage to 50 V** | Main reservoir for 3 MDDS30 + arm; 35 V is only 1.39 x 25.2 V and regen spikes can exceed 35 V | [S4]; rating change EST |
| Each MDDS30 input | 100 uF / 50 V low-ESR, at the terminal (Krishna) | Local ripple at the 18 kHz switching | **The MDDS30 manual gives no capacitor recommendation** (searched [S8]); value EST, ripple-current rating TBD |
| Arm entry board | 470 uF / 50 V (EST) | 1 m feed inductance to six ODrives; ODrive on-board capacitance not published [S22] | EST |
| Each DC/DC input (U201, U202, U203) | placeholder, drawn as 100 uF / 50 V + 1 uF ceramic | Input stability with harness inductance | EST |
| Comms U_RFD5V, AP2112K | per Chris [S2] | See [S2] (not redone here) | [S2] |
| All ICs | 100 nF at each supply pin (Comms C4/C5, Compute C301, encoder C1 already drawn) | Decoupling | EST: common practice, not a per-IC datasheet value; replace with each IC's datasheet recommendation where one exists |

Pre-charge: the REC unit must charge **8,970 uF** (8,200 + 3 x 100 + arm 470 EST) or **9,170 uF EST** with the two 100 uF converter-input placeholders, before K201 closes (capacitor tolerance not included). Its resistor value and time: **TBD (REC manual)**.

### 9.2 Over-voltage and regen energy

**Status: not solved. DECISION (Chris/team).**

**The problem in plain words.** A TVS must not conduct at the full-charge bus (25.2 V), so its stand-off is 28 V; but at its rated pulse current the same part clamps at **45.4 V** (SMBJ28A, 5.0SMDJ28A, SMCJ28A @ 33.1 A; review). The weakest part on the 24 V bus is the **MDDS30 at 35 V max** [S8]. A 28 V TVS therefore cannot keep the bus under 35 V during a real regen dump; there is no standard TVS whose stand-off is >= 25.2 V **and** whose rated clamp is <= 35 V. The ODrive S1 (50.5 V max [S22]) is fine with SMCJ28A on paper.

Energy check (all EST):
- What the bus caps can take: 0.5 x 0.0082 F x (35^2 - 25.2^2) V^2 = 0.5 x 0.0082 x 589.96 = **2.42 J** (8,200 uF from 25.2 to 35 V).
- What a moving rover holds: rover mass **50 kg EST**, wheel diameter **0.2 m EST**, 255 RPM [S27] -> top speed 255 / 60 x pi x 0.2 = **2.67 m/s** -> 0.5 x 50 x 2.67^2 = **178 J**, about **74 x** the cap budget. At 1 m/s it is 25 J (10 x).
- Speed at which the kinetic energy equals 2.42 J: sqrt(2 x 2.42 / 50) = **0.31 m/s** (EST mass).
- When it happens: the drivers actively brake (decelerate) with the battery disconnected (after E-stop, or a blown F201), or a regen spike faster than the battery and wiring can take. With K201 closed the LiPo absorbs regen.

**Options**
1. **Bus brake chopper / active clamp on the PDP (recommended).** Comparator + N-MOSFET switching a power resistor across 24V_MAIN when the bus exceeds about **30 V EST** (above 25.2 V, below 35 V), e.g. 4.7 ohm aluminium-housed resistor (Arcol **HS100 4R7** class, 100 W; P/N EST) -> 30 / 4.7 = 6.4 A, 191 W while on; absorbs the 178 J in ~1 s. Plus **one brake resistor per ODrive S1** (the S1 supports it, and each S1 needs its own [S22]; value TBD from [S22]). The MDDS30 has no brake output, so the bus chopper is the only clamp for the drive side.
2. **Lower-clamp TVS stack / TVS + series element.** E.g. a 24 V stand-off part (SMCJ24A class) would start to conduct below 25.2 V (leakage, heating at full charge), and its rated clamp is still above 35 V (value TBD from the datasheet). Not a real fix; only useful for short spikes.
3. **Operational limit until measured.** Keep K201 closed during all braking (firmware), ramp-down instead of hard stop, and limit speed to **<= 0.3 m/s EST** in testing until the E-stop-at-speed bench test (scope on the bus) shows the peak bus voltage. Free, but limits the demo, and an E-stop still opens the battery path.

**Recommendation:** Option 3 now (no hardware), Option 1 before full-speed driving. **DECISION (Chris/team, with Bryan for the PDP and Ricky for the S1 resistors).**

**12 V / 5 V rail TVS check.** SMAJ15A clamps at **24.4 V**, SMAJ5.0A at **9.2 V** (rated Ipp, review). 24.4 V is above the Jetson P3768 input max (20 V) if the Jetson stays on 12 V (2.2), but below Tycon PoE 9-36 V and LM74700-Q1 65 V [S2][S25]; other 12 V loads (switch, science, fans): TBD. 9.2 V is above the AMT103 5.5 V max (3.6-5.5 V, review) and the Teensy 5 V input (limit TBD). So the rail TVS only protects against ESD-size spikes, not against a converter failure. Options: (a) converters with built-in output over-voltage protection (part of the 2.2 re-selection); (b) an eFuse with OVP on the 5 V logic branch (TI TPS2595 class, P/N EST); (c) accept TVS only and rely on the converter. **Recommendation:** (a) + (b) on the 5 V logic branch. Part of the same **DECISION**.

---

## 10. Grounding / return

- **G0, main star point:** one negative bus bar on the PDP (where J201-2 lands). Battery negative (8 AWG) comes here and nowhere else.
- **High-current returns:** each MDDS30 B- returns on its own 12 AWG wire in W22-W24 to G0. Arm return (W34) and science 24 V return (W36) also go straight to G0. Motor current never flows through a logic cable.
- **LV return:** U201 / U202 are non-isolated bucks, so their input and output grounds are common. Their output ground (G1, the PDP 12 V / 5 V ground plane) joins G0 **once, at the converters**. This also fixes the open `12V_GND` / `5V_GND` nets (P5).
- **Jetson, Comms, Compute, Science 12 V returns:** through the GND pins of their own Micro-Fit cables to G1.
- **Sensor returns:** GPS/IMU via Comms J1; encoders via J308/J309 to Compute GND; LiDAR via Comms J5.
- **Signal grounds:** every signal cable has a GND wire (W5, W6, W7, W21, W31-W33, W37-W39). It carries signal return only (mA).
- **Single G0/G1 join point = "J0"**: one copper link on the PDP at the U201/U202 input ground. No other wire may tie G1 to G0 **except** the loops listed below, which the decision removes or limits.

### 10.1 Ground loops

**Status: not solved. DECISION (Chris/team).**

**The problem in plain words.**
- **MDDS30:** its Grove GND is most likely the driver's B- (non-isolated; to confirm with a meter on the board). Then Compute GND reaches G0 two ways: J0 (correct) and W31-W33 (24 AWG) -> MDDS30 B- -> W22-W24 (12 AWG) -> G0. If a B- screw on J4n1 works loose, the motor return (up to 13.4 A sustained, 60 A start EST) has only one way back: **through the 24 AWG Grove GND, the Compute board, W3 and J0**. 24 AWG is rated a few amps at most, so the wire burns and the Compute ground jumps. The earlier "it only carries mA" is withdrawn.
- **Arm:** the ODrive S1 CAN transceiver is referenced to **DC-** (the CAN GND pins of J16/J17 are tied to each other; ODrive CAN guide, review). The planned **low-side N-FET** reverse-polarity switch (section 8) sits in the arm return, so the arm DC- sits **I x Rds(on)** above G0 (e.g. 20 A x 2 mohm = **40 mV**; more if the FET is off or its body diode conducts: ~0.7 V). Then W7's CAN GND wire carries arm return current, and the CAN common-mode is shifted.
- Other loops (small, both ends on G1): USB W4 (Jetson <-> Teensy) and W5/W6 (Comms <-> Jetson / Compute): accepted, all return to G1.

**Options for the MDDS30 interface**
1. **Digital isolator per driver (recommended).** On Compute, one **TI ISO7740** (4 forward channels: PWM1, PWM2, DIR1, DIR2) per MDDS30 + an isolated 5 V -> 5 V DC/DC (**Murata NXE1S0505MC**, 1 W, P/N EST) to power the driver side. Then the Grove GND is no longer tied to Compute GND, so a loose B- cannot push current through W31-W33. 3 x (isolator + DC/DC).
2. **Optocouplers.** One fast opto per line (e.g. **6N137**, 10 MBd, fine for 18 kHz PWM [S8]) x 4 per driver, driver side powered as above. More parts, more board area than Option 1.
3. **No isolation, limit the damage.** PTC in each Grove GND wire on Compute (e.g. Bourns **MF-MSMF010**, 0.1 A hold, P/N EST) + secure B- (ferrule + torque check). The PTC trips if B- opens; logic may glitch but nothing burns. Cheapest, but leaves the noise loop.

**Options for the arm**
1. **Isolated CAN on Compute J302 (recommended).** **ADI ADM3053** (isolated CAN transceiver with built-in isolated power) or **TI ISO1042** + isolated DC/DC. The arm CAN side then follows the ODrive DC- and the low-side FET no longer matters for CAN.
2. **High-side reverse protection instead of low-side.** A high-side switch that conducts both ways when on (so regen still reaches the battery), e.g. a P-channel MOSFET with gate clamp, or a back-to-back N-FET pair with a high-side driver (part TBD). The arm DC- then stays at G0. Not LM74700-Q1: as an ideal diode it blocks regen (section 8).
3. **No reverse protection, keyed connector only.** Arm feed keyed (DTP 2-pin, decision 6.2) + build check. Simplest, but the arm is swapped in the field (URC 2.a.iii) and six S1s cannot take reversal [S22].

**Recommendation:** MDDS30 Option 1, arm Option 1 (keep the low-side FET). **DECISION (Chris/team, with Krishna for the MDDS30 side and Ricky for the arm).** The diagram below marks J0 and the two loops this decision removes.

```mermaid
flowchart TB
  BATN["Battery negative"] -- "8 AWG (W16)" --> G0["G0: PDP negative bus bar (star point)"]
  MD1["MDDS30 #1 B-"] -- "12 AWG (W22)" --> G0
  MD2["MDDS30 #2 B-"] -- "12 AWG (W23)" --> G0
  MD3["MDDS30 #3 B-"] -- "12 AWG (W24)" --> G0
  ARMN["Arm return (via RP N-FET)"] -- "12 AWG (W34)" --> G0
  SCI24["Science actuator driver U710 return"] -- "16 AWG (W36)" --> G0
  G0 == "J0: the ONLY G0-G1 join (PDP, U201/U202 input GND)" ==> G1["G1: PDP 12 V / 5 V ground plane"]
  G1 -- "Micro-Fit GND (W2)" --> JET["Jetson"]
  G1 -- "Micro-Fit GND x3 (W1)" --> COM["Comms/Navi"]
  G1 -- "Micro-Fit GND (W3)" --> CMP["Compute/Logic"]
  G1 -- "Micro-Fit GND (W35)" --> SCI["Science board"]
  CMP -. "W31-W33 Grove GND: LOOP to G0 via B-; removed by isolator (10.1)" .-> MD1
  CMP -. "signal GND (W38/W39)" .-> ENC["Encoder boards"]
  CMP -. "W7 CAN GND: LOOP via ODrive DC- (CAN referenced to DC-); removed by isolated CAN (10.1)" .-> ARMC["Arm CAN GND = ODrive DC-"]
  COM -. "signal GND (W5/W6)" .-> JET
```

---

## 11. Test points

| ID | Board | Net | Type | Why |
|---|---|---|---|---|
| TP201 | Battery bay | BAT+ (F201 line side) | Terminal access (lug) | Battery voltage; **always live** |
| TP202 | Battery bay | 24V_FUSED (F201 load / K201 A1) | Terminal access | Fuse intact? |
| TP203 | PDP | 24V_MAIN (after K201) | Test loop | Main bus; pre-charge ramp; E-stop drop to 0 V |
| TP204 | PDP | G0 GND | Test loop (2x) | Reference |
| TP205 / TP206 | PDP | 12 V rail / 5 V rail | Test loop | Converter outputs |
| TP207-TP209 | PDP | +24V_DRV1-3 (after F203-F205) | PCB pad | Blown-fuse check per driver |
| TP210-TP215 | PDP | +24V_ARM, +24V_SCI, +12V_JETSON, +12V_SCI, +5V_LOGIC, +12V_FAN (after each fuse) | PCB pad | Per-branch check |
| TP216 / TP217 | PDP | COIL_FEED (REC Contactor+) / COIL_RTN (K201 Coil+) | PCB pad | E-stop loop: voltage on TP216 but not TP217 = E-stop open |
| TP218 | PDP | IS_MAIN (main-bus current sensor output, **new**, sensor part TBD) | PCB pad + Teensy ADC | Brief item "current-sense output"; Bryan's sheet has no current sensing |
| TP219 | PDP | K_AUX | PCB pad | Contactor really closed? |
| TP301-TP303 | Compute | +5V_IN, +3V3 (Teensy), GND | PCB pad | Logic supply |
| TP304 / TP305 | Compute | CAN_H / CAN_L | PCB pad | 60 ohm check (power off), scope |
| TP306-TP308 | Compute | DRV1-3_PWM1 | PCB pad | PWM present at the driver cable |
| TP309 | Compute | K_AUX (after RC) | PCB pad | Status input |
| J4n1 terminals | MDDS30 | B+ / B- | Terminal access | Driver supply under load |
| Comms TPs | Comms | per [S2] section 8 | per [S2] | per [S2] (not redone here) |
| TP601 / TP602 / TP603 | Arm entry | +24V after RP FET / GND / CAN_H, CAN_L | PCB pad | Module bring-up |
| TP701-TP706 | Science | Kaden's TP1-TP6 renumbered [S29] | PCB pad | As placed by Kaden [S29]; purpose per his sheet |
| TP801 / TP802 / TP803 | Encoder L (same on R as TP811-TP813) | +5V_ENC / +3V3 / ENC1_A_3V3 | PCB pad | Level shifter in and out |

---

## 12. Answers to Tyler's five questions (drive branch 1 as the example)

- **What protects this branch?** F203, 30 A MINI 297 on the PDP, behind F201 (80 A Class T). The MDDS30's own current limit protects the motors.
- **What wire carries this current?** 12 AWG pair, ~0.4 m, 0.07 V drop at 13.4 A; motors on 14 AWG pairs, ~1.5 m.
- **What connector connects these two devices?** Powerpole PP45 at PDP J211 -> MDDS30 #1 screw terminal J411 (W22). Motors via DTP 4-pin (2 used) at the wall (6.2).
- **What happens if this branch shorts?** A bolted short at J211 draws about **1.74-2.96 kA EST** (1.27-1.81 kA at the far end of W22). That is above the **1 kA DC** interrupt rating of the MINI 297 F203, so with today's part F203 is **not proven** to clear it; F201 (JJN-80, 20 kA) would then be the device that clears the fault and the whole rover stops. "F203 opens, F201 holds, the rover limps" is **not claimed** until the branch fuse family is chosen (**4.1 DECISION**) and the two time-current curves show selectivity.
- **Does E-stop remove this branch?** Yes, it is downstream of K201.

---

## 13. KiCad changes to make (not applied; owners draw them)

**PDP (Bryan)**
1. F1 -> **F201 Class T 80 A** (Value `JJN-80 80A 160VDC 20kA`, holder Mersen 31001T); move it upstream of K201 on the battery lead.
2. **Rewire K201 / U4 (REC)**: K201 A1 to `24V_FUSED`, A2 to `24V_MAIN`; REC Pack+/System+ across the contactor per the REC manual (P1).
3. E-stop U6 -> 2-NC version; NC2 in series with the REC / `24V_AUX` supply (P2).
4. Fix U1 polarity (input and output) (P3); rename `5A_MAIN` -> `5V_MAIN` (P4); tie `12V_GND` and `5V_GND` to `GND` at the converters (P5).
5. Add F213 10 A and F214 3 A in front of U1/U2 (P6).
6. F12 5 A -> **F207 4 A** (Jetson on 19 V, Option 1) or **7.5 A** (Jetson on 12 V, Option 2), 2.2; add F208 10 A + F209 3 A for Comms (Chris's open item [S2]); keep F13 as F210 3 A.
7. Remove F6-F11 (BLDC 15 A x6); add **F206 25 A** arm feed (the six 15 A fuses move to the arm board).
8. Add F211 5 A (Science 12 V), F212 **7.5 A** (Science 24 V, reserved; was 10 A > 9 A Mini-Fit Jr. contact, 6.2), F215 2 A (fans), F216 spare.
9. D1 SMAJ33A -> 5.0SMDJ28A class (TBD); C1 8200 uF -> 50 V rating; add SMAJ15A / SMAJ5.0A on the 12 V / 5 V rails; DNP coil suppressor footprint at K201.
10. Add connectors with the Values and pin names of 7.1. Board-side P/N / cable housing P/N (TBD = not sourced, do not order): J201 PP75 2-pole (TBD / TBD); J202 DT 6 lead (— / DT06-6S, 6-way P/N TBD); J203 **Mini-Fit Jr. 2x3** (39-28-1063 [S19] / 5557 6-position TBD); J204 XH 2 (B2B-XH-A / XHP-2 [S20b]); J211-J213 PP45 2-pole (TBD / TBD); **J214 screw terminal** (TBD / none, 6.2 C7); J215 **Mini-Fit Jr. 2x2** (39-28-1043 [S35] / 5557 4-position TBD); J216 **Micro-Fit 2x2** in both Jetson options (TBD / 43025-0400 TBD); J217 Micro-Fit 2x3 (dual-row header TBD / 43025-0600 [S18]); J218 Micro-Fit 1x3 (TBD / TBD); J219 Micro-Fit 1x2 (43650-0215 [S18] / TBD); **J220 Micro-Fit 2x4** (TBD / TBD, 6.2 C11) (CONNECTOR_BOM.md); add main-bus current sensor + TP218; add TP201-TP219.
11. Give every fuse a footprint (all fuses have an empty Footprint field today [S4]).
12. Identify `DF52J12P215HQA` (U7) in a text note (P13).

**Compute/Logic (Paul / Chris)**
1. Add J302 (XH-3 CAN, B3B-XH-A / XHP-3), J303 (XH-6, B6B-XH-A / XHP-6), J304 (Micro-Fit 1x3 + P-FET RP, TBD), **J305-J307 (XH-7, B7B-XH-A, pin 1 GND, 6.2 C5)**, J308/J309 (XH-10, B10B-XH-A, PTC on +5V_ENC), J310 (XH-2 + 10 k pull-up + RC), J311 (XH-3 CAN).
2. Note: R301 DNP when science joins the CAN bus.
3. 100 ohm series resistors on DRVn_PWM/DIR (EST); TP301-TP309.
4. Add the Jetson DC jack J320 as a connector symbol with a "from PDP J216 (W2)" note. J301 (40-position Jetson header, 6 used) gets a 2x5 + 1x1 Dupont housing on the cable (P/Ns TBD, 6.2 C12); J321 / J322 = one off-the-shelf USB cable (W4), no housing to order.

**Drivetrain (Krishna)**
1. Draw each MDDS30 as connectors J4n1-J4n5 (Tyler's style); remove the duplicate Teensy U1 and use global labels `DRVn_*` [S3].
2. SMBJ28A + 100 uF/50 V at each J4n1 (note "value EST, manual gives none"); SMBJ28CA per motor; **DTP 4-pin** wall connectors X25-X30 with motor names (DTP06-4S driver side / DTP04-4P motor side, pins 1-2 used, 3-4 sealing plugs; 6.2 C1). MDDS30 control is XH 7 at Compute (J305-J307) -> 2 x Grove at the driver.
3. Move `ENC6_B` off Teensy pin 13 (on-board LED) — already noted on the Compute sheet [S3].

**Comms/Navi (Chris):** items 1-6 of [S2] section 9; add W numbers on the connector Values. J4 (Micro-Fit 1x4, P/N TBD) leaves the bay through X11 DT 4; J5 (Micro-Fit 1x2, 43650-0215 [S18]) through X12 DT 2. **J2 / J3 -> Micro-Fit 2x4 (P/N TBD, 6.2 C11); J9 -> JST PH 6 (P/N TBD, 6.2 C9).** J1 2x3 (housing 43025-0600 [S18]), J6 XH 4, J7 1x3, J8 XH 5, J10 XH 6 unchanged.

**Robo Arm (Ricky)**
1. Fix the CAN/motor-phase short, R1 short, Teensy pin and Hall merges first ([S3] section 2b).
2. Add **J601 (screw terminal, P/N TBD; 6.2 C7)**, J602 (XH-3 CAN, B3B-XH-A / XHP-3), J603 (JST GH 4, SM04B-GHS-TB / GHR-04V-S), F601-F606 15 A (moved from PDP), low-side RP N-FET, SMCJ28A, 470 uF bulk, one brake resistor per ODrive, **J611-J616 (screw terminals, P/N TBD; 6.2 C8)**.
3. Remove the local Jetson, Teensy, E-stop and 24 V source.

**Science (Kaden)**
1. Renumber J1-J4 -> J701-J704; **remove J5 (= J705, deleted: 24 V actuator power moves off-board, 7.6)**; optionally add J706 debug header (new proposal, not in the Rev5 source); TP1-TP6 -> TP701-TP706; F1 value -> 5 A MINI only if a local fuse is wanted (upstream F211 already protects the cable).
2. Add LM74700-Q1 RP + SMAJ15A at J701 (Micro-Fit 1x2); decide CAN vs UART for J702 (XH-3). No 24 V connector on the Science PCB: W36 goes PDP J215 (Mini-Fit Jr. 2x2) -> X36 DT 3 -> U710.

**Wheel encoders (owner TBD)**
1. Split VCC: +5V_ENC for the AMT103s and pull-ups, **+3V3 for the SN74LVC245 VCC** (P20).
2. Output connector 8 -> 10 pins (J804 / J814, **XH-10**, B10B-XH-A / XHP-10); refs J801-J804 / J811-J814; encoder inputs J801-J803 / J811-J813 -> **JST GH 5 proposed** (header / housing P/N TBD; 6.2 C10), else GH 4 SM04B-GHS-TB / GHR-04V-S with residual R3.

**Root sheet (Chris):** add a text block "Harness: see TASK5_ROVER_PROTECTION.md, cables W1-W55; connector P/Ns: CONNECTOR_BOM.md".

**Harness-only wall connectors (no sheet owns them; listed for completeness, must match 6.2 and CONNECTOR_BOM.md):** X7 DTM 3, X11 DT 4, X12 DT 2, X25-X30 DTP 4 (DTP06-4S [S32] / DTP04-4P TBD), X34 DTP 2, X35 DT 2, X36 DT 3 (DT06-3S [S33] / DT04-3P TBD), X37 DTM 3, X40-X45 DTM 4 (DTM06-4S [S34] / DTM04-4P TBD); E-stop J202/J250 DT 6. Housing P/Ns not tagged with a source are TBD (CONNECTOR_BOM.md).

---

## 14. Problems found in teammates' sheets (flagged, not fixed)

| # | Sheet / file | Problem | Evidence | Suggested fix |
|---|---|---|---|---|
| P1 | PDP (Bryan) | Battery reaches contactor A1 **only through the REC unit's System+ pin**; nothing else connects to K201 A1. As drawn, all rover current would pass through the pre-charge unit | Netlist: `Net-(U4-System+15)` = U4.5 + U5.1 (A1) only [S4] | A1 to `24V_FUSED`; REC across the contactor per its manual (verify) |
| P2 | PDP | REC unit and `24V_AUX` (F2 -> U7) stay powered from the battery when the E-stop is pressed -> URC 2.a.v "cease all power draw" | `24V_FUSED`, `24V_AUX` upstream of U5 [S4] | 2-NC E-stop (2.1) |
| P3 | PDP | U1 (12 V converter) input **and** output polarity reversed | U1 INPUT- on `24V_MAIN`, INPUT+ on `GND`; OUTPUT+ on `12V_GND`, OUTPUT- on `12V_MAIN` [S4] (input reversal also found by Chris [S2]) | Swap pins |
| P4 | PDP | `5A_MAIN` typo: F13 (Teensy + CAN branch) is not connected to `5V_MAIN`, so the logic branch is unpowered | Net `5A_MAIN` = F13.1 only [S4] | Rename |
| P5 | PDP | `12V_GND` and `5V_GND` are separate nets, not joined to `GND` (the text note says they should be) | Netlist [S4] | Tie at the converters (G1 -> G0) |
| P6 | PDP | 12 V and 5 V converters have **no input fuse** | U1.2, U2.1 directly on `24V_MAIN` [S4] | F213 / F214 |
| P7 | PDP | F1 60 A has no type; a blade fuse is 1,000 A AIC [S9] (MIDI AIC TBD, [S10] link dead), below the 2.5-6.3 kA EST fault current | [S4][S7][S9] | Class T 80 A (section 3) |
| P8 | PDP | D1 SMAJ33A is 400 W and clamps above the MDDS30's 35 V limit; one small TVS for the whole bus | [S4] symbol description; [S8] | 5.0SMDJ28A class + local SMBJ28A |
| P9 | PDP | C1 8200 uF rated 35 V on a 25.2 V bus with regen | [S4] | 50 V |
| P10 | PDP | Six 15 A BLDC fuses at the PDP would mean 12 power wires through the wall to a removable arm | [S4] | One 25 A arm feed; fuses on the arm board |
| P11 | PDP | F12 5 A `JETSON+`: Jetson peak 4.5 A = 90 % of the fuse; Comms has no branch fuse | [S4][S7][S2] | F207 7.5 A; F208/F209 for Comms |
| P12 | PDP | `EV200HRANA` = 28 V DC coil with mechanical economizer, "H" = NO + NO aux (TE product page). Coil suppression and pick-up at low battery not yet verified | [S14] | Read the TE coil table for this option; DNP suppressor |
| P13 | PDP | U7 `DF52J12P215HQA`: function and rating unknown (sits in the 24V_AUX start path) | [S4] | Name it on the sheet |
| P14 | PDP | No fuse footprints, no current sensing, no test points | [S4] | 13 PDP items 10-11 |
| P15 | Drivetrain (Krishna, Task 4 tab) | "100 uF ... manufacturer recommends": the MDDS30 manual contains no capacitor recommendation | [S5] vs [S8] | Mark as EST |
| P16 | Drivetrain | Motor stall current never sourced; RobotShop page says "54D motor ... 60D gearbox" while the title says 60D | [S5][S27] | Measure stall (locked-rotor test at 12 V, scale) or get the E-S Motor datasheet |
| P17 | Drivetrain / Compute | `ENC6_B` on Teensy pin 13 (on-board LED) | [S3] Compute note | Move pin |
| P18 | Robo Arm (Ricky) | CAN_H/CAN_L shorted together and to motor phases; R1 shorted; Teensy wrong pins; Halls merged; duplicate Jetson/Teensy/E-stop | [S3] section 2b | Per [S3] |
| P19 | Robo Arm | No brake resistors; ODrive S1 needs its own per unit; RoboArm tab lists Feetech STS3215 12 V servos and a VESC 75100, the sheet uses 6 ODrive S1 | [S22][S5] | Ricky to choose one architecture; add brake resistors |
| P20 | Wheel encoders | One VCC for the AMT103s (need 3.6-5.5 V [S31]) **and** the SN74LVC245. At 3.3 V the encoders are out of range; at 5 V the 245 outputs 5 V into the Teensy (not 5 V tolerant [S3]) | [S28] | Separate 5 V / 3.3 V |
| P21 | Wheel encoders | 1.25 mm GH SMD connectors (1 A, 26 AWG [S20]) for wheel cables that leave the bay | [S28] | XH inside, DTM at the wall |
| P22 | Science (Kaden) | Fuse F1 = "FUSE_RATING_TBD", all connectors TBD; control interface (CAN/UART) undecided | [S29] | Use F211 5 A upstream; decide J702 |
| P23 | Power Rail Table (Toka) | Lists Ouster OS0, Moxa switch, STM32 Nucleo, OAK-D and "eight 24 V motors": not the parts in the Comms/Drivetrain tabs; 12 V buck "8 A / 96 W" < 13.08 A EST peak | [S5] | Update loads; size U201 >= 12 A (EST) or give the Jetson its own converter |
| P24 | Nov. Demo sheet | Built for 12 V; "60A MIDI Fuse 40A" ambiguous; MIDI AIC TBD ([S10] link dead) and likely too low for 6S 30Ah | [S7] | Demo only; not for the 2027 rover |
| P25 | Comms (Chris, own) | J1 puts two pins in parallel for +12 V; Molex's drawing (Mini-Fit) says that housing is not for parallel current sharing. One 8.5 A contact already covers 6.58 A | [S2][S19] | Treat pin 2 as redundancy, not as extra rating |

---

## 15. Open items / TBD

| Item | Why it matters | Owner |
|---|---|---|
| Drive motor rated and **stall current** | Sets F203-F205, 14 AWG check, F201 surge | Krishna / Steven (measure) |
| Arm motor current, servo use | Sets F206, F601-F606 | Ricky |
| Tattu pack internal resistance | Sets the fault current (2.5-6.3 kA EST at the fuse, 1.74-2.96 kA at the PDP) | Power (ask Tattu or measure) |
| JJN-80 time-current curve and let-through (vs MINI 1 kA AIC) | Startup nuisance trip; branch fuse AIC | Power |
| EV200HRANA (28 V coil, mechanical economizer) coil currents and pick-up at low battery | F202, coil suppression | Bryan / Lance |
| REC pre-charge unit wiring, resistor and time | P1, pre-charge of 9,170 uF EST | Bryan |
| U201 / U202 (DFR1015) ratings, efficiency, input caps | 12 V rail needs 13.08 A peak EST (F213 input 8.81 A > 80 % of 10 A) | Bryan |
| Keystone 3557-2 vs 3568 current rating (20 A vs 30 A) | Holder for 25-30 A fuses | Bryan |
| Powerpole voltage rating, PCB contact P/Ns, retention clip, crimp tool | Connector family | Power |
| Deutsch DTP rating and P/Ns; DT/DTM P/Ns | Wall connectors (arm 25 A, motors) | Power |
| AS150U rating | Battery connector | Power |
| Jetson dev kit DC input range and jack polarity (NVIDIA carrier spec) | W2 | Paul / Chris |
| ABYC table: re-check from the document (Blue Sea blocked our fetch on 2026-11-30). NEC Table 8 values corrected 2026-11-30 [S16] | All gauges | Chris |
| MDDS30 screw-terminal max wire size; Grove pin order | W22-W33 | Krishna |
| Per-ODrive brake resistor value (CAN connector and pinout now fixed in 7.5); confirm `CAN 120R` switch position on each S1 at build | W53, regen | Ricky |
| Regen energy after E-stop at full speed (TVS sizing) | Bus over-voltage | Test |
| Real cable lengths | All drops | After chassis exists |
| Comms numbering J1-J10 vs 5xx at annotation | KiCad annotation | Chris |
| Firmware: PWM ramp >= 0.5 s, left/right stagger, stall detection, K_AUX monitor | No nuisance trips of F201/F203-F205 | Firmware (Lance) |

**Open DECISIONS (none of them is solved; each needs Chris/team sign-off):**

| # | Section | Decision | Recommendation |
|---|---|---|---|
| D1 | 4.1 | Branch fuse family on the 24 V bus (MINI 297 1 kA < 1.74-2.96 kA) | DC-rated midget (KLKD class) if >= 6 kA DC is confirmed, else Class T JJN on F203-F206 |
| D2 | 2.1 | E-stop / REC pre-charge path, welded K201 | 2-NC E-stop cutting SUPPLY+ and PACK+, F217 REC tap fuse, weld detection; discuss a second series contactor |
| D3 | 9.2 | Over-voltage / regen (28 V TVS clamps 45.4 V > 35 V; caps absorb 2.42 J) | Speed limit <= 0.3 m/s EST until tested; bus brake chopper at ~30 V + per-S1 brake resistors before full speed |
| D4 | 2.2 | Jetson power (DFR1015 3 / 3.5 A; jack 3.5 A max) | Dedicated 24 -> 19 V converter for the Jetson (2.84 A), re-select the 12 V converter |
| D5 | 10.1 | Ground loops (MDDS30 Grove GND, ODrive CAN on DC-) | ISO7740 isolator per MDDS30; ADM3053 isolated CAN for the arm |
| D6 | 6.2 | Connector mis-mating | DTP 4 for motor outputs; Mini-Fit Jr. **2x3** for the contactor pigtail (J203) and **2x2** for J215; C1-C12 applied as proposals, residuals R1-R6 and bench B1-B7 open (see D10) |
| D8 | 6.2 | DTP 25 A contact vs 30 A EST motor stall | Measure stall first; DTHD or PP45 at the bulkhead if > 20 A; no parallel contacts unless TE allows |
| D9 | 7.8 | EV200 aux contact min load 8 V / 100 mA [S38] vs 3.3 V / 0.33 mA read | Wetting-current circuit (>= 100 mA at >= 8 V) or read coil current; or a contactor with a low-level aux rating |
| D10 | 6.2 | Connector re-keying C7-C12 and residual pairs R1-R6 | Approve C7-C12, run B1-B7, then order |
| D7 | 7.3 | MDDS30 SW3-SW6 settings | Krishna confirms against the manual for the board revision |

---

## 16. Sources

- [S1] Power Task 5 brief (Tyler), team Drive `Power_Task_5.docx`, read 2026-11-30.
- [S2] Chris, [TASK5_COMMS_NAVI_PROTECTION.md](TASK5_COMMS_NAVI_PROTECTION.md), 2026-11-16 (includes its own sources: Alpha Wire 3055/3051, Blue Sea 80 % rule, ABYC 18 AWG 14 A bundled, Molex Micro-Fit, JST XH, Deutsch DT/DTM, Vishay SMAJ, TI LM74700-Q1).
- [S3] Chris, `CAN_AND_HARNESS.md` (worktree determined-blackwell-b31a21), draft 2026-11-30: W1-W15, Ricky's arm sheet netlist findings, Teensy pins, Compute sheet notes.
- [S4] Bryan, `PDP.kicad_sch`, team repo copy (team repo, commit 3512f8c), netlist exported with kicad-cli 10.0.6 on 2026-11-30; Integration project netlist (Compute_Logic, Comms_Navi) exported the same day.
- [S5] Task 4 spreadsheet (Drive snapshot 2026-11-30): Drivetrain tab (MDDS30 30 A / 80 A, E-S Motor ~5 A EST, AMT103, SMBJ28A, SMBJ28CA, 100 uF), Comms Navi tab, RoboArm tab, Power Rail Table (Toka).
- [S6] `URC_2027_Battery_Swap_Report.xlsx` (Drive snapshot): Battery Comparison and Swap Calculator.
- [S7] `Nov. Demo - Power Spreadsheet.xlsx` (Drive snapshot): Jetson 2.1-3.3 A / 4.5 A at 12 V, Teensy 0.1-0.13 A, demo wire gauges.
- [S8] Cytron SmartDriveDuo-30 (MDDS30) User's Manual: https://makermotor.com/content/cytron/pn00218-cyt14/MDDS30_User_Manual.pdf (absolute maximum table p.5; safety features p.10-11; DIP table p.12; inputs p.7).
- [S9] Littelfuse MINI 297 datasheet (latest manufacturer copy; opening-time table p.3, 350 % = 0.08-0.50 s): https://www.littelfuse.com/assetdocs/littelfuse-datasheet-297-mini32v?assetguid=42c9dd21-a88e-4328-8e67-2f832444faf1#page=3 . The older dtsheet.com mirror (350 % = 0.08-0.25 s) is superseded.
- [S10] Littelfuse automotive Fuseology link (https://www.littelfuse.com/assetdocs/Automotive-Passenger-Car-Catalog?assetguid=455de39d-b1d0-41f5-bcdc-c08d0451fa9c) **redirects to a dead page (2026-11-30)**. Claims that relied only on [S10] (MEGA, ATO, MAXI, MIDI AIC) are now TBD.
- [S11] Eaton Bussmann marine-rated battery fuse (MRBF) catalog page: https://www.eaton.com/ee/et-ee/catalog/emobility/marine-rated-battery-fuse.html (10 kA @ 14 V, 5 kA @ 32 V, 2 kA @ 58 V; 30-300 A).
- [S12] Eaton Bussmann JJN (Class T) official datasheet: https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/fuses/data-sheets/bus-ele-ds-1025-jjn.pdf (300 V AC / 160 V DC, 20 kA AIC @ 160 V DC; checked 2026-11-30). The earlier distributor listings (Steiner, CESCO) are dropped. Littelfuse JLLN: https://www.littelfuse.com/products/fuses-overcurrent-protection/fuses/ul-class-fuses/class-t-fuses/jlln/jlln050 (AIC per model, TBD).
- [S13] Mersen 31001T Class T fuse block: https://us.mersen.com/en/products/class-t-300v-fuseholders-class-t/31001t
- [S14] TE EV200HRANA product page (28 V DC coil, mechanical economizer): https://www.te.com/en/product-4-1618387-1.html ; TE EV200 catalog / model table: https://www.te.com/content/dam/te-com/documents/aerospace-defense-and-marine/aerospace/global/hpg/5-1773450-5editable_section7.pdf#page=21 ; Mouser EV200 guide (H = NO with NO aux): https://www.mouser.com/datasheet/2/418/6/ENG_CS_5_1773450_5_sec7_EV200A_1120-1091743.pdf . (The RS 6900814 "9-36 V coil" listing and the Master Electronics EV200HAANA page describe other coil options and are no longer used for this part.)
- [S15] ABYC E-11 allowable amperage, 105 C, outside engine spaces, and bundling factors, as published by Blue Sea Systems (https://www.bluesea.com/support/articles/Circuit_Protection/1437/Allowable_Amperage_in_Conductors_for_Over_50_Volt_Systems family of pages). **The Blue Sea site refused automated fetches on 2026-11-30, so these values are transcribed and must be re-verified** (only 18 AWG / 14 A bundled was checked earlier, in [S2]).
- [S16] NEC (NFPA 70) Chapter 9 Table 8, DC resistance of coated stranded copper at 75 C, as reprinted by Cooper B-Line: https://www.usesi.com/media/product-media/catalogs/505249_catalog.pdf#page=195 (12 AWG 2.05, 16 AWG 5.29 ohm/kft); Alpha Wire 3055 for 18 AWG (via [S2]).
- [S17] Anderson Powerpole overview: https://www.andersonpower.com/us/en/about-us/news-and-events/what-are-powerpole--connectors-.html
- [S18] Molex Micro-Fit 3.0: https://www.molex.com/en-us/products/part-detail/0436500215 ; housing https://www.molex.com/en-us/products/part-detail/43025-0600 ; terminal https://www.molex.com/en-us/products/part-detail/430300007
- [S19] Molex Mini-Fit Jr.: https://www.molex.com/en-us/products/part-detail/0039281063 ; drawing https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/555/5557/039014050_sd.pdf
- [S20] JST XH: https://www.jst.com/products/crimp-style-connectors-wire-to-board-type/xh-connector-high-box-type/ ; JST GH: https://www.jst.com/wp-content/uploads/2021/08/eGH-new.pdf
- [S21] TE Deutsch DT / DTM ratings via [S2] (DigiKey); DTP / DTM contact wire ranges: TE catalog https://www.te.com/content/dam/te-com/documents/channel/global/ts-ict-tccat-01-catalog.pdf#page=118 (standard DTP 10-14 AWG). DTP current rating not checked.
- [S22] ODrive S1 datasheet: https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html ; ODrive CAN guide: https://docs.odriverobotics.com/v/latest/guides/can-guide.html
- [S23] NVIDIA Jetson Orin Nano dev kit user guide, hardware layout (DC jack 5.5 x 2.5 mm): https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/latest/hardware_layout.html
- [S24] PJRC Teensy 4.1: https://www.pjrc.com/store/teensy41.html
- [S25] Littelfuse SMCJ: https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_smcj_datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1 ; Littelfuse 5.0SMDJ: https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_5_0smdj_datasheet.pdf?assetguid=2b2f4a8c-2e81-4894-8d41-3d748bb79e68 ; TI LM74700-Q1: https://www.ti.com/product/LM74700-Q1 ; ADI LTC4359: https://www.analog.com/en/products/ltc4359.html
- [S26] Keystone 3557-2 listings: https://au.element14.com/keystone/3557-2/fuse-holder-0-8x2-8mm-pcb-mount/dp/2292904 (30 A, 500 V AC) vs https://www.futureelectronics.com/p/6424071 (20 A).
- [S27] RobotShop, E-S Motor 60D 24 V 255 RPM with encoder: https://www.robotshop.com/products/e-s-motor-60d-brushed-planetary-gear-motor-with-encoder-24v-255rpm (120 W, 14 PPR; no current data).
- [S28] Wheel encoder schematic and BOM (EasyEDA PNG), Drive `_2.2.3.2.6.4_Wheel_Encoders`, Nov 12.
- [S29] Kaden, `Science_Package_Engineering.xlsx` and `URC_2027_Science_Rev5.kicad_sch` (Drive snapshot).
- [S30] URC 2027 Requirements and Guidelines 2.a.iii, 2.a.v (via `URC_2027_Rules_Review.md` and the battery report "URC 2027 Rules" tab).
- [S31] CUI AMT103 (3.6-5.5 V, 6 mA), as listed in [S5]: https://www.mouser.lt/pdfDocs/amt10.pdf
- [S32] Chris, `Task4_2027_Architecture/PHYSICAL_LAYOUT.md` (zones, 400 x 300 mm bay), 2026-10-27.
- Research file: own notes, not in this repo (connector, fuse, TVS and driver findings with URLs).
