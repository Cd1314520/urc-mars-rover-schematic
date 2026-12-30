# Drivetrain and Robo Arm sheets: sources, changes, open questions

Date: 2026-12-30. Both sheets were empty placeholders. They are now drawn as real sheets of the Integration project.

Sources used below:

- **K1** = Krishna's drivetrain schematic `rover_drivetrain_V1.kicad_sch`, rev B, 2026-11-02 (team Drive)
- **K2** = `Drivetrain Passives - Parts List`, 2026-12-10 (team Drive)
- **R1** = Ricky's `arm final 2026.kicad_sch`, 2026-11-18 (team Drive)
- **T5** = `Task5_Protection_Wiring_Connectors/TASK5_ROVER_PROTECTION.md`; **MAP** = `HARNESS_PIN_MAP.md` in the same folder
- **CY** = [Cytron MDDS30 manual](https://makermotor.com/content/cytron/pn00218-cyt14/MDDS30_User_Manual.pdf) (opened and read, printed page numbers)
- **OD** = [ODrive S1 datasheet](https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html) (opened and read)

EST = estimate. TBD = not known yet.

## 1. Drivetrain (page 4, refs 4xx)

### Parts and values

| Ref | Value | Source |
|---|---|---|
| U401-U403 | Cytron MDDS30 (PN00218-CYT14) | K1 (U5-U7). Pins 1-11 keep K1's numbers. Pins 12-14 were added: second Grove GND and the two Grove NC pins (T5 7.3) |
| C401-C403 | 100 uF 50 V, Panasonic EEU-FR1H101, radial 8 mm / 3.5 mm pitch | K1 and K2 (C4-C6). Value is EST: CY gives no value |
| D401-D403 | SMBJ28A, Littelfuse, SMB | K2 (D9-D11), one per driver input. K1 had one on the bus (D1) |
| D404-D409 | SMBJ28CA, Littelfuse, SMB | K1 and K2 (D3-D8), at the motor end |
| R401-R406 | 10 k 1 % 0603, Yageo RC0603FR-0710KL | K1 and K2 (R1-R6), PWM pull-downs |
| M401-M406 | 60D brushed motors M1 LF, M2 RF, M3 LM, M4 RM, M5 LR, M6 RR | Motors: K1. Positions and names: MAP W25-W30 |
| J411-J415, J421-J425, J431-J435 | Screw terminals and Grove connectors on each MDDS30 | T5 7.3, MAP W22-W33 |
| X25-X30 | Deutsch DTP 4 at the bay wall, DTP06-4S / DTP04-4P, pins 1-2 used | T5 7.3 and 13, MAP W25-W30 |
| 12 AWG, 14 AWG | Cable gauges | MAP W22-W30 |

### Left out from Krishna's sheet

- Teensy, battery, encoders J1-J6, level shifters U3-U4 and their capacitors: they are on other sheets.
- Fuses F1-F3 (20 A ATC): the branch fuses are F203-F205 on the PDP.
- Test points TP1-TP7: not part of this job. The owner can add them to the driver-side board.
- From K2: U8 (ADM3055E) and its parts (R7, FB1, FB2 and its capacitors). See open question 1.

### DIP switches

SW1-SW8 = `1 0 1 1 0 1 0 0`, checked in CY p. 12 and p. 15-16:

| Switch | Setting | Meaning |
|---|---|---|
| SW1-SW2 | 10 | PWM input |
| SW3-SW4 | 11 | Independent Both |
| SW5 | 0 | Linear |
| SW6 | 1 | Signed Magnitude: AN = speed, IN = direction |
| SW7-SW8 | 00 | LiPo monitor |

CY p. 15 reports a bug in Independent Both: the two outputs can turn opposite ways for the same input. Test every channel with the wheels off the ground.

## 2. Robo Arm (page 6, refs 6xx)

### Parts and values

| Ref | Value | Source |
|---|---|---|
| J601 | Screw terminal, 2 positions, P/N TBD | T5 7.5, MAP W34 |
| J602 | JST XH 3, B3B-XH-A | T5 7.5 and 13, MAP W7 |
| J603 | JST PH 4: header B4B-PH-K-S, housing PHR-4, contact SPH-002T-P0.5S | Pins: T5 7.5, MAP W53a. Connector type changed from GH 4, see section 3 |
| J611-J616 | Screw terminals, 2 positions, P/N TBD | T5 7.5, MAP W47-W52 |
| Q601 | N-FET in the return, part TBD, 2 mohm or less EST | T5 8. The 40 V or more rating is EST |
| R601, R602, D602 | 10 k, 100 k, 12 V zener: gate drive | EST. T5 gives no gate circuit. The zener keeps the 25.2 V bus off the gate |
| D601 | SMCJ28A, 1.5 kW, after the FET | T5 9 |
| C601 | 470 uF 50 V | EST, T5 9.1 |
| F601-F606 | 15 A, type TBD | T5 4 (the old PDP value) |
| U601-U606 | ODrive S1 | R1 (labelled "DDrive S1"), T5 0. Pad names: OD |
| R611-R616 | One brake resistor per S1. 2 ohm 50 W is a candidate, TBD | One per unit: OD ("Each S1 must utilize its own separate brake resistor"). Candidate: [ODrive ACC-0006](https://wwshop.odriverobotics.com/collections/odrive-s1/products/set-of-8-brake-resistors) |
| M601-M606 | Six BLDC motors, model TBD | R1 |
| CAN chain | J603 to #1, then J17 to the next J16. `CAN 120R` ON only on #6 | MAP W53a-W53f and 3.3 |
| U607 | Six RC servos + M5Stack Servo2 module, one TBD block, no pins, not on the netlist | R1 only |

### Left out from Ricky's sheet

His file is a block diagram of a whole rover, so it was used only as a list of what the arm contains. Not copied: 24 V source, E-stop, Jetson, Teensy, CAN transceiver and its 120 ohm, main fuse F1 (30 A), servo fuse F2 (5-10 A), 24 V to 5 V converter, fault and LED blocks, R2 (1 M).

## 3. Where the sheets differ from Task 5

| Task 5 says | On the sheet | Why |
|---|---|---|
| SW3-SW6 of the MDDS30 are TBD (7.3) | 1 1 0 1 | Read in CY p. 12 and p. 15-16 |
| Channel note is in CY 8.2, no result given | Known opposite-direction bug is written on the sheet | CY p. 15 |
| X25-X30 are DTP 4 (7.3) | DTP 4 only up to 20 A measured stall, DTHD size 8 above | DTP contact is 25 A, 80 % is 20 A. DTHD size 8 is 60 A, 1 pole ([Deutsch catalog](https://www.deutschconnectors.com.au/amfile/file/download/file/17/product/32933/), p. 33-37) |
| F601-F606 "15 A MINI" (2) | 15 A, type TBD | MINI 297 is rated 1000 A at 32 V DC; T5 3.2 and 4.1 estimate a higher battery fault current |
| MAP W47-W52: DC- is `GND` | `GND_ARM` | DC- must return through Q601. A direct GND wire would bypass the reverse-polarity protection |
| J603 is JST GH 4, the same as ODrive J16 (7.5, MAP W53a) | JST PH 4 at J603, GH 4 at J16. Pin map unchanged: 1-2, 2-3, 3-4 | W53a is a shifted cable. With GH 4 at both ends it could be plugged in reversed, or replaced by a W53b-f jumper, and CAN_H would land on the CAN ground. PH (2.0 mm) does not mate with GH (1.25 mm), so the cable fits one way only. To buy: 1 header, 1 housing and 3 contacts of PH in place of the GH parts at J603 |
| MAP W7, W53a-f: the CAN ground is `GND` | `CAN_GND`, its own net | MAP 3.3 forbids joining it to the 24 V return on the arm board. With its own net, the PCB tool keeps the two apart |
| MAP W22-W24: `+24V_DRVn` | `MDDS30_n+` | Name already used on the PDP sheet |

## 4. Changes outside the two sheets

- `libraries/URC2027.kicad_sym`: four symbols added (MDDS30, ODrive_S1, BLDC_3PH, SERVO_BLOCK_TBD). The old ones are unchanged.
- `README.md`: the sentence that called these sheets placeholders, and the check command.
- `Compute_Logic.kicad_sch`: J302-3 moved from `GND` to `CAN_GND`, net tie NT301 (`NetTie-2_SMD_Pad0.5mm`) added between `CAN_GND` and `GND`, and one text line. NT301 is the only joint of the two nets.
- No other sheet was edited. Apart from J302-3, every pin that was in the netlist before is still on the same net.

## 5. Checks

Run `python Integration/check_integration.py` (KiCad 10). It exports the netlist, compares the cable pins with HARNESS_PIN_MAP and runs ERC on the whole project.

| | Before | After |
|---|---|---|
| ERC errors | 8 | 8 (the same ones: 7 on PDP, 1 on Wheel_Encoders) |
| ERC warnings | 101 | 100 (`+24V_ARM` now has its other end) |

- Pin for pin: W7, W22-W34, W47-W52 and W53a-W53f: 85 pin pairs and 37 open pins, 0 wrong. W25-W30 are checked from the driver terminal to the wall connector and on to the motor. NT301 is checked too.
- `--selftest` swaps J305 pins 2 and 3 and the two pins of every motor on a temporary copy. The check then reports W31 and W25-W30, as it should.
- Both sheets were looked at as images; overlapping text was fixed.

## 6. Open questions

1. **Krishna:** does the drivetrain move to its own controller on CAN? K2 names an RP2350-CAN module and an isolated CAN chip ADM3055E. The schematic for that is not shared. If yes: W31-W33 become one CAN cable, Compute J305-J307 and the `DRVn_*` nets go away, and this sheet gets the controller, U8 with its parts and a 5 V feed.
2. **Krishna / Steven:** motor stall current (T5 has 30 A EST). It decides DTP or DTHD for X25-X30.
3. **Krishna / Bryan:** 20 A (K1) or 30 A (PDP) per driver fuse?
4. **Krishna:** Grove pin order on the board print, and whether Grove GND is tied to B-. Isolators: T5 10.1.
5. **Bryan:** SMBJ28A clamps at 45.4 V, above the 35 V limit of the MDDS30. Regen needs the PDP brake circuit (T5 9.2).
6. **Ricky:** do the six servos and the Servo2 module stay? Voltage, current and who controls them?
7. **Ricky:** arm motor model and current. They set F601-F606 and the brake resistors.
8. **Ricky:** Q601 part. Its voltage drop shifts the ODrive CAN reference; isolated CAN is the option in T5 10.1.
9. **Ricky:** confirm JST PH 4 for J603. Test T4a (plug W53a in reversed, and a straight jumper in its place) must still be done on real parts.
