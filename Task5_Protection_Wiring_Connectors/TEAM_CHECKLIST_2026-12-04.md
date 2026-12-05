# Power team checklist: open decisions and bench tests (2026-12-04)

For the next team meeting. Details and sources are in [TASK5_ROVER_PROTECTION.md](TASK5_ROVER_PROTECTION.md) (section numbers below), [HARNESS_PIN_MAP.md](HARNESS_PIN_MAP.md), [CONNECTOR_BOM.md](CONNECTOR_BOM.md) and [COOLING_PLAN.md](../Task4_2027_Architecture/COOLING_PLAN.md). EST = estimate, TBD = unknown.

## A. Decisions (team sign-off needed)

| # | Decide | Options on the table | Proposal | Who | Blocks |
|---|---|---|---|---|---|
| D1 (§4.1) | Branch fuse family on the 24 V bus | MINI 297 (1 kA DC) vs DC-rated midget (KLKD class) vs Class T JJN on F203-F206 | KLKD if its datasheet shows >= 6 kA DC; else JJN on F203-F206. Fault at PDP = 1.74-2.96 kA EST | Chris, Bryan | PDP fuse holders |
| D2 (§2.1) | E-stop and REC pre-charge path; welded K201 | 2-NC E-stop cutting SUPPLY+ and PACK+; second series contactor | Option 1 + F217 REC tap fuse + "K_AUX must read open" start check | Bryan, Toka | E-stop panel, PDP |
| D3 (§9.2) | Regen / over-voltage (28 V TVS clamps 45.4 V > MDDS30 35 V max) | Speed limit only; bus brake chopper ~30 V + per-ODrive brake resistors | Limit <= 0.3 m/s EST until tested; chopper + resistors before full speed | Bryan, Ricky | Full-speed driving |
| D4 (§2.2) | Jetson power (DFR1015 too small, jack 3.5 A max) | Own 24 -> 19 V converter vs one big 12 V converter | Own 19 V converter (2.84 A); converter P/N TBD | Paul, Bryan | Jetson harness W2 |
| D5 (§10.1) | Ground loops (MDDS30 Grove GND, ODrive CAN on DC-) | Isolators vs accept the loop | ISO7740**F** per MDDS30, ADM3053 isolated CAN for the arm | Krishna, Ricky | Drivetrain + arm sheets |
| D7 (§7.3) | MDDS30 SW3-SW6 settings | per manual | Confirm against the manual for our board revision | Krishna | First power-up |
| D8 (§6.2) | Motor wall connector: DTP 25 A/contact vs ~30 A EST stall | Keep DTP 4 / DTHD or PP45 at the wall / proven current limit | Measure stall first (test T1); DTP stays if stall <= 20 A | Chris, Krishna | Bulkhead order |
| D9 (§7.8) | EV200 aux contact needs 8 V / 100 mA min; we read 3.3 V / 0.33 mA | Wetting-current circuit / read coil current / other contactor | Pick one | Bryan, Paul | Contactor status input |
| D10 (§6.2) | Connector re-keying C7-C12 | Approve or change | Approve, then run T3 before ordering | Whole team | Connector order |
| J215/F212 | Science feed: doc has two specs (10 A fuse / 8 A load vs 7.5 A / 6 A) | Smaller fuse (6 A load cap) vs other connector to keep 8 A | Pick one; Mini-Fit Jr. contact is 9 A max | Chris, Bryan, Kaden | Science harness |

## B. Bench tests

| # | Test | Pass / result | Who | Decides |
|---|---|---|---|---|
| T1 | Locked-rotor stall current at 24 V, one drive motor | Number in amps; <= 20 A keeps DTP | Krishna, Steven | D8, F203-F205, 14 AWG |
| T2 | MDDS30 at drive current 20-30 min, log heatsink temp (cooling test 1) | MDDS30 heat number | Krishna | Cooling, D3 |
| T3 | Offset insertion B1-B7 with sample parts (J216, J203, J305, Comms J4, J10/J303, GH 8, Micro-Fit 2x4) | Wrong plug cannot latch; if it can, record which pins touch | Chris | D10, order |
| T4 | W53a CAN shift cable: plug it reversed and swap it with a straight jumper, check continuity. Power off: CAN_H-CAN_L ~60 ohm | No CAN_H on CAN_GND in any case; 60 ohm | Chris, Ricky | Arm CAN harness |
| T5 | W1 one-contact-open check, including the USB hub (8.98 A total) | Each contact <= 80 % of 8.5 A | Chris | W1 connector |
| T6 | MDDS30 pre-power check, wheels off the ground (AN/DIG legs) | Right speed and direction at power-up | Krishna | First drive |
| T7 | Bus voltage log during E-stop at speed (after D3 hardware) | Bus stays < 35 V | Bryan, Krishna | Speed limit removal |
| T8 | EV200 coil current and pick-up at low battery (19.8 V) | Coil current; pulls in at 19.8 V | Bryan, Lance | F202, D9 |
| T9 | Heat pipes: single-pipe rig, tilt test (-30/0/+30 deg), Jetson rig 30 min, seal + dust check (cooling tests 4-7) | C/W per pipe; no Jetson throttling, bay air <= 50 C at 37.8 C ambient | Mech + Chris | Number of pipes |

## C. Info we still need from people

- Tattu pack internal resistance (sets the fault current): ask Tattu or measure.
- Arm motor current and servo use (F206, F601-F606): Ricky.
- Jetson power mode 7 / 15 / 25 W: software team.
- Box size and material: mechanical team.
- Where the live Power Rail Table rows 1-4 came from (they list parts we don't use): Toka.

## D. Doc fixes left (Chris only, no meeting needed)

W5/W20 housings in the diagram and §7.2; DTM contacts are 20 AWG but the wire is 22 AWG (AMT self-made option = IDC); encoder board text (§7.2, §7.9, GH 4 vs GH 5); 4 "P/N EST" outside the BOM; W55 Tycon end; P11 summary. Review: `_drive_snapshot/2026-11-30/_inputs/critic5_task2_round2_review.md`.
