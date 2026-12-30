# Start here: rover power package (2026-12-30)

UH URC Mars Rover 2027, power team. This package holds the schematics of all subsystems in one KiCad project, the protection and wiring tables, and seven simulations of the power design.

**It is a paper design.** Nothing here was built or bench tested. EST = estimate, TBD = not known yet.

## Open in this order

1. [Simulation report (PDF)](Task5_Simulation/Task5_Simulation_Report.pdf): page 1 shows every check with PASS or FAIL.
2. [All schematics (PDF)](Integration/exports/URC2027_Integration_2026-12-30.pdf): nine pages. Page 9 is the protection sheet with the E-stop and the brake chopper.
3. [What changed on the PDP and why](Integration/PDP_PROTECTION_NOTES.md).
4. [Harness pin map](Task5_Protection_Wiring_Connectors/HARNESS_PIN_MAP.md) and [connector list](Task5_Protection_Wiring_Connectors/CONNECTOR_BOM.md).

With KiCad 10: open `Integration/URC2027_Integration.kicad_pro`.

## Status per subsystem

The original designs belong to the people named here. Chris Dong put them into one project and drew the connections between them.

| Subsystem | Original design | Drawn | Still TBD |
|---|---|---|---|
| PDP: fuses, converters | Bryan | Yes, changed after the simulations | Fuse and block DC rating together, inrush, W1 connector |
| PDP protection: E-stop, pre-charge, chopper | Bryan (first E-stop and pre-charge circuit) | Yes, chopper circuit included | Contactor coil current, relay K203, optocouplers, START button, bench test of the chopper |
| Compute / Logic | Paul | Yes | Teensy pins for contactor feedback, input protection of the 5 V feed |
| Drivetrain | Krishna | Yes, redrawn from the original files | Motor stall current, motor connector, driver switches SW3-SW6 |
| Robo Arm | Ricky | Yes, redrawn from the original files | Motor model and current, servos, Q601, brake resistors |
| Science | Kaden | Yes, draft | CAN or UART, sensors, actuator driver |
| Comms / Navi | Chris | Yes | LiDAR model |
| Wheel encoders | Owner not known, drawn from the team Drive images | Yes | New board that splits 5 V and 3.3 V |

## Open questions

- **E-stop:** what current do two EV200 coils need, and do they pull in at 19.8 V? How does the MDDS30 brake when its PWM signal is gone?
- **Braking:** the chopper keeps the bus at 29.3 V or less in the simulation (limit 30 V). Who builds and tests it alone, before it goes on the rover? If the MOSFET or fuse F218 fails open, nothing limits the voltage.
- **Drive:** what is the real motor stall current? It decides the wall connector and the fuses.
- **Low battery:** can the firmware limit each motor to 14 A of battery current at start?
- **Connector W1:** one open +12 V contact puts 101 % on the other. Change the connector or limit the current?
- **Science:** CAN or UART? Which sensors?
- **Arm:** which motors, and do the six servos stay?
- **Ground loops:** use isolators for the drive and arm signals, or accept the loop?

More detail and names: [team checklist](Task5_Protection_Wiring_Connectors/TEAM_CHECKLIST_2026-12-04.md) (2026-12-04; the PDP notes above are newer).

## Check it yourself

```
python Integration/check_integration.py            # cables, power paths, KiCad ERC
python Task5_Simulation/run_all.py --verify        # runs all simulations again and compares with the report
```
