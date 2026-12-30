# PDP protection: what changed and why

Date: 2026-12-30. Sheets: `PDP`, `PDP_Protection` (new, page 9), `Compute_Logic`. The original PDP design is Bryan's (team repo, 2026-11-13). The changes follow the Task 5 simulation report.

Sources:

- **SIM n** = row n of the Task 5 simulation report (2026-12-30)
- **T5** = `Task5_Protection_Wiring_Connectors/TASK5_ROVER_PROTECTION.md`
- **REC** = [REC pre-charge unit V3.1 manual](https://www.rec-bms.com/wp-content/uploads/2023/09/UserManualPrecharge_3_1_Timeset.pdf)
- **TE** = TE EV200 catalog, **KLKD** = [Littelfuse KLKD](https://www.littelfuse.com/assetdocs/klkd-datasheet), **LF** = Littelfuse L60030M1SQ block sheet
- **MW150** = [RSD-150](https://www.meanwell.com/Upload/PDF/RSD-150/RSD-150-SPEC.PDF), **MW30** = [RSD-30](https://www.meanwell.com/Upload/PDF/RSD-30/RSD-30-SPEC.PDF), **PST** = [PowerStream](https://www.powerstream.com/dc24-19.htm)
- **MX** = Molex PS-43045 (Micro-Fit) and PS-5556-001 rev H1 (Mini-Fit Jr.)

Status: **confirmed** = in a datasheet, or the change passes in the simulation. **EST** = estimate. **TBD** = open.

## 1. Two errors in the old sheet that were corrected

1. **12 V converter U201 had reversed polarity** on the input and on the output. The new U201 is wired by the MW150 terminal table: input 1 = V+, 2 = V-; output 1 = -V, 2 = +V.
2. **Net `5A_MAIN` did not reach the 5 V output `5V_MAIN`.** The Teensy branch had no power. F209 and F210 now start from `5V_MAIN`.

## 2. Main path and E-stop (sheet PDP_Protection)

| Part | Old | New | Why | Status |
|---|---|---|---|---|
| F201 | 60A | JJN-80 80A, holder 31001T | T5 3.3, SIM 2a | Fuse confirmed, DC rating of fuse and holder together TBD |
| Path F201 to K201 | Only through the REC resistor | Direct wire `24V_FUSED` | SIM 3-0: bus stayed at 0 V | confirmed |
| K201 (was U205) | EV200HRANA | Same part, new symbol with NO contact and NO aux | TE | Part confirmed, pull-in at 19.8 V TBD |
| K202 | None | Second EV200HRANA in series | SIM 3d: one welded contact | EST: the same part was chosen so there is one spare type |
| REC SYSTEM+ (U204 pin 5) | Source side of K201 | `24V_MAIN`, load side of both contactors | SIM 3-0, REC p.4 | confirmed |
| REC SUPPLY+ and PACK+ | Direct from `24V_FUSED` | Through F217 and the second NC contact | SIM 3a, 3b | confirmed |
| F217 | None | KLKD003.T 3A | SIM 2d | Fuse confirmed. The rating may be too small, see 6.1 |
| S201 (was U206) | YW1B-V4E01R, 1 NC | YW1B-V4E02R, 2 NC | SIM 3b | Contacts confirmed at 24 V DC, breaking 25.2 V coils TBD |
| REC coil output | To the coil through the E-stop | REC pin 1, NC1, then both coils in parallel | REC p.4-5 | Coil current TBD |
| D202 | None | Coil suppressor position, not fitted | T5 9: no TE data for this coil | TBD |
| S202 (was U207) | DF52J12P215HQA from 24 V to REC pin 9 | Momentary NO button from pin 9 to GND | REC p.3: pin 9 allows SUPPLY GND to +5 V, and pulled down means run | Wiring confirmed, part TBD |

## 3. Feedback and converter interlock (sheet PDP_Protection)

| Part | Old | New | Why | Status |
|---|---|---|---|---|
| F202 | 2A from `24V_FUSED` | KLKD002.T 2A from `24V_MAIN` | SIM 2b. After the contactors, so it cannot draw from the battery after a stop | confirmed |
| R203, R204 | None | 180 ohm 10 W, one per aux contact | TE: at least 100 mA at 8 V. Gives 110 to 140 mA | Value confirmed by calculation, part TBD |
| R205, R206 | None | 2.2 k, 0.5 W | Optocoupler LED, 8.5 to 10.9 mA, 0.26 W | EST |
| OK201, OK202 | None | One optocoupler per contactor | 3.3 V logic must not load the aux contact directly | TBD |
| K203, Q201, R207, R208, D203, D204 | None | Relay that closes only when both aux contacts are closed | SIM 1c: converters must stay off during pre-charge. No enable pin in MW150, MW30, PST | Function drawn, relay TBD, small parts EST |
| F220 | None | KLKD015.T 15A between `24V_MAIN` and K203 contact 13 | Every 24 V branch needs a fuse at the bus. Without it only F201 (80 A) protected the relay contact, its wire and `24V_CONV`. Load 6.72 + 0.92 + 3.64 = 11.28 A at 19.8 V = 75 %. Wire 14 AWG, 24.5 A in a bundle | Rating EST. Order number, inrush (45 A + 20 A typical, U203 not published) and selectivity with F213: TBD from the KLKD curve |
| K203 second contact | None | Holds the run request | After a stop the REC must not start again by itself (SIM section 3, "Not proven") | EST, test it |

## 4. Bus parts and brake chopper (sheet PDP_Protection)

| Part | Old | New | Why | Status |
|---|---|---|---|---|
| C201 | 8200uF 35 V | 8200uF 50V | T5 9.1 | Value from the old sheet, 50 V EST |
| D201 | SMAJ33A | 5.0SMDJ28A | T5 9. Clamps at 45.4 V, so only for short spikes | confirmed |
| R201 | None | 470 ohm 5 W bleed | SIM section 3: below 5 V in 4.8 s, 1.4 W | Value from the report, part TBD |
| Q202, D208, R218, C212, C208 | None | IRFB4110PBF (100 V), MBR20100CTG across R202 (dual diode, TO-220: pins 1 and 3 = anodes, both to CHOP_SW; pin 2 and tab = cathode, to CHOP_BUS; one half alone is rated only 10 A), 22 ohm + 2.2nF snubber, 100uF 63V beside the chopper | SIM 7d, 7e: junction 65 degC after one stop | Values from datasheets and simulation. C208 part and layout TBD |
| U208, U209, R210-R213, C211 | None | LM2903B with LM4040A25I (2.5 V), divider 10.0k + 11.5k / 2.21k 0.1 %, hysteresis 249k, filter 10nF | SIM 7a, 7b: on at 26.66 to 27.40 V, off never below 25.61 V | Calculated and simulated, not bench tested |
| U210, R215-R217, R219 | None | UCC27531DBV gate driver, 10 ohm on, 4.7 ohm off, 10k gate pull-down | SIM 7c: gate stays at 0 V while the supply is too low | Same |
| R209, D207, C209, C210, R214 | None | 12 V supply from `CHOP_BUS`: 1.5k, 1N4742A, 10uF, 100nF; R214 10k feeds the reference | Works from the bus alone after both contactors open | Same |
| R202 | None | 1.0 ohm 5 %, 250 W wirewound (Vishay NH250 type) | SIM 7f: 794 W and 250 J per stop; the maker allows 1250 W for 5 s | Rating confirmed. Inductance, order number and heat sink TBD |
| F218 | None | KLKD012.T 12A | SIM 7g, 7h: one stop uses 72 % of the melting current; a shorted Q202 opens it in about 2 to 13 s | Read from the average curve. Many stops close together TBD |

**The chopper is not bench tested.** The calculation and the simulation are in section 7 of the simulation report. It is fed only from `24V_MAIN` through F218, so it keeps working after the contactors open. Worst corner: 29.3 V (limit 30 V).

## 5. Fuses, converters and connectors (sheet PDP, Compute)

| Part | Old | New | Why | Status |
|---|---|---|---|---|
| F203-F205 | 30A | KLKD030.T 30A | SIM 2b, 2c | Fuse confirmed, in its block TBD |
| F206 | 15A (BLDC_1) | KLKD025.T 25A, arm feed | T5 4, SIM 2c | as F203 |
| F207-F211 | 15A (BLDC_2 to 6) | MINI: 4A Jetson 19 V, 10A Comms 12 V, 3A Comms 5 V, 3A logic, 5A Science 12 V | T5 4. The six 15 A arm fuses are F601-F606 on Robo Arm | confirmed |
| F212 | 5A (12 V group) | KLKD006.T 6A, Science 24 V | J215 contact rating (MX), load at most 4.8 A | as F203 |
| F213 | 3A (5 V group) | KLKD010.T 10A, U201 input | 6.72 A at 19.8 V = 67 % | Inrush 45 A typical: curve TBD |
| F214 | None | KLKD003.T 3A, U202 input | 0.92 A = 31 % | Inrush 20 A typical: curve TBD |
| F215 | None | 2A MINI, fans | T5 4. Fans at most 1.4 A (SIM 6i) | Fans TBD |
| F219 | None | KLKD006.T 6A, U203 input | 3.64 A at 19.8 V and 75 % efficiency = 61 % | Rating EST, inrush TBD |
| U201 | DFR1015 12 V | RSD-150B-12 | SIM 6g, 6i | confirmed |
| U202 | DFR1015 5 V | RSD-30G-5 | SIM 6k, 6l | confirmed |
| U203 | None | PST-DC/2419-5, 19 V | SIM 6e, 6f, 6j | confirmed |
| `12V_GND`, `5V_GND` | Separate nets | `GND` at the converters | T5 10, isolated outputs (MW150, MW30) | confirmed |
| C202-C204 | None | 100uF 50V at each converter input | T5 9.1 | EST |
| C205-C207 | None | 1uF 50V ceramic at each converter input | T5 9.1 | EST |
| D205, D206 | None | SMAJ15A on 12 V, SMAJ5.0A on 5 V | T5 9 | confirmed, spikes only |
| J202 pins 2, 3, 4 | `COIL_RTN`, `24V_AUX`, `AUX_24V_SW` | `COIL+`, `REC_FEED`, `REC_FEED_SW` | Same pins and cable W19, names follow the new circuit | confirmed |
| J203 pins 3, 4 | `K_AUX`, `GND` | `24V_AUX`, `K1_AUX` | The aux contact now switches 24 V | confirmed |
| J204 pin 1 | Aux contact | `K_AUX` from OK201 | Low = K201 closed | confirmed |
| J205, cable W56 | None | Mini-Fit Jr. 2x3 for the K202 coil and aux | Same part as J203. A swap only swaps the contactors | confirmed |
| J206 and Compute J312, cable W57 | None | JST XH 2, `K_AUX2` | Feedback of K202 | confirmed |
| J216 and Compute J320 | `JETSON+` | `+19V_JETSON` | SIM 6e, 6f | confirmed |
| Compute R302, R303 | None | 10 k pull-ups to +3V3 | T5 7.2 | EST, Teensy pins TBD |
| W1 contacts | 8.5 A in T5 | 6.5 A each, note on the sheet | MX | One open +12 V contact gives 101 %: connector decision open |
| J215 contacts | 9 A in T5 | 8 A each, note on the sheet | MX | confirmed |
| `VID_ENC_+`, `POE_+`, `LiDAR+`, `CAN_TRAN_+`, `LED_RING_+`, `BLDC_n+` | Labels without a cable | Removed | Those loads are fed on Comms, Compute and Robo Arm | Bryan to confirm |

Where the report and Task 5 differ, the safer value is drawn: 27 V and 1.0 ohm for the chopper (not 30 V and 4.7 ohm), 75 % efficiency for the 19 V converter (not 90 %), 10 kA for KLKD (not 50 kA).

## 6. Still open

1. Coil current of two EV200HRANA, and pull-in at 19.8 V. The REC feeds both coils through F217, so 3 A may open at pull-in. Measure before buying F217 and S201. A larger F217 also needs a new check of the NC2 contact.
2. Chopper: bench test it alone first. If Q202 or F218 is open, nothing limits the braking voltage and nothing reports it. Open parts: heat sink and inductance of R202, C208, F218 with many stops close together.
3. K203 relay: contact at least 15 A at 30 V DC (the F220 rating) with the converter inrush, pull-in below 19 V. F220 must hold the three inrush pulses together. If the KLKD curve shows that it does not, limit the inrush. A larger F220 needs a larger contact.
4. Start: a START button that is held or stuck still restarts the REC when the E-stop is released.
5. A welded contactor can be seen only while the Teensy has power. A check before START needs a lamp or its own supply.
6. The E-stop also stops the converters, so the Teensy cannot brake slowly after it. How the MDDS30 acts without PWM must be tested.
7. DC short-circuit rating of KLKD in L60030M1SQ, and of JJN-80 in 31001T. The KLKD block takes only 10-14 AWG.
8. W1: other connector, or a current limit.
9. Firmware: at most 14 A of battery current per motor at start with a low battery (SIM 6d).

## 7. Checks

`python Integration/check_integration.py` (KiCad 10):

| | Before | After |
|---|---|---|
| ERC errors | 8 | 1 (VCC on Wheel_Encoders has no source yet) |
| ERC warnings | 100 | 73 |

- The cable check now also covers W1-W3, W17-W21 and W56-W58.
- The netlist check proves: the battery reaches `24V_MAIN` only through F201, K201 and K202. The only way around them is the REC pre-charge path, which needs F217 and the second NC contact. The REC output is on the load side. No load sits on an unfused 24 V net except the bus parts C201, D201 and R201. The converter feed has its own fuse F220 before relay K203. The chopper is on the load side.
- `--selftest` breaks a temporary copy in nine ways, one at a time, and also swaps signal and motor pins. Every break is reported.
