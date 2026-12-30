# Rover power design: seven simulations

URC 2027 Mars rover, power team. Author: Chris Dong. This is a paper check of the Task 5 power design. No hardware was tested.

All circuits ran in ngspice-46, the SPICE engine that ships with KiCad 10. "Change" marks a row that tests a change to the design. FAIL means that the design does not meet the limit with these inputs. Many inputs are estimates, so read the last table before using a number.

| No. | Check | Limit | Key number | Result |
| --- | --- | --- | --- | --- |
| 1a | Contactor closed directly onto the empty bus | <= 4 A | 795-960 A peak | FAIL |
| 1b | Pre-charge resistor, bus loads off | <= 4 A and >= 80 % of battery in 4 s | 1.68 A peak, 99 % in 0.66-1.34 s | PASS |
| 1c | Pre-charge resistor, converters start early | >= 80 % of battery in 4 s | stops at 66 %, then 335 A inrush | FAIL |
| 2a | Main fuse JJN-80 at F201 | <= 20 kA | 2.52-6.30 kA | PASS |
| 2b | MINI 297 blade fuses on the 24 V bus | <= 1 kA | 1.74-2.96 kA | FAIL |
| 2c | KLKD branch fuses at the PDP (change) | <= 10 kA | 1.74-2.96 kA | PASS |
| 2d | KLKD003 (F217) at the REC tap next to F201 (change) | <= 10 kA | 2.52-6.30 kA | PASS |
| 3-0 | PDP sheet exactly as drawn, normal run | bus >= 16.8 V | bus reaches 0.0 V | FAIL |
| 3-1 | PDP sheet exactly as drawn, E-stop pressed | 0 A from battery | 2 mA still flows, bus 0.0 V | FAIL |
| 3a | E-stop cuts the coil only (main path corrected) | 0 A from battery | 2 mA driving, 96 mA in pre-charge | FAIL |
| 3b | Pre-charge path also cut (change) | 0 A from battery | disconnected, below 1 uA | PASS |
| 3c | As 3b, one contactor welded | 0 A from battery | 40.7 A still flows | FAIL |
| 3d | Two contactors in series, one welded (change) | 0 A from battery | disconnected, below 1 uA | PASS |
| 4a | Braking, battery connected | < 30 V | 25.6 V | PASS |
| 4b | Braking from 2.67 m/s after E-stop, no chopper | < 30 V | 167 V calculated | FAIL |
| 4c | As 4b, 4.7 ohm chopper | < 30 V | 49.0 V | FAIL |
| 4d | As 4b, 0.68 ohm chopper, still on at 30 V | < 30 V | 30.6 V in the worst corner | FAIL |
| 4e | As 4b, 1.0 ohm chopper, on at 27 V (change) | < 30 V | 29.1 V in the worst corner | PASS |
| 4f | As 4b, 4.7 ohm, on at 27 V, braking takes 3.0 s (change) | < 30 V | 28.0 V in the worst corner | PASS |
| 4g | As 4b, speed limited to 0.3 m/s, no chopper | < 30 V | 29.6-32.3 V for 30-70 kg | FAIL |
| 5a | DTP 4 connector at the 30 A stall estimate | <= 20 A (80 %) | 30 A = 120 % of rating | FAIL |
| 5b | DTHD size 8 connector, whole sweep (change) | <= 48 A (80 %) | 40 A = 67 % of rating | PASS |
| 5c | 30 A branch fuse, both motors at rated current | <= 80 % | 13.4 A = 45 % | PASS |
| 5d | Voltage drop PDP to motor at 30 A stall | <= 5 % (own limit) | 5.2 % | FAIL |
| 5e | As 5d, 12 AWG motor lead (change) | <= 5 % (own limit) | 3.6 % | PASS |
| 6a | Six motors start, all loads on, full battery (25.2 V) | bus >= 18 V | 21.7 V lowest | PASS |
| 6b | Six motors start, all loads on, low battery (19.8 V) | bus >= 18 V | 17.0-18.7 V | FAIL |
| 6c | As 6b, 15 A per motor, Science 24 V off (change) | bus >= 18 V | 18.02 V lowest | PASS |
| 6d | As 6b, 14 A per motor, Science 24 V on (change) | bus >= 18 V | 18.04 V lowest | PASS |
| 6e | Jetson jack straight on a full battery | <= 20 V | 25.2 V | FAIL |
| 6f | Jetson jack on the 19 V converter (change) | <= 20 V, <= 3.5 A | 19.76 V, 2.84 A | PASS |
| 6g | DFR1015, 12 V rail with Jetson (drawn) | <= 80 % of rating | 13.08 A = 436 % | FAIL |
| 6h | RSD-150B-12, 12 V rail, 1.6 A of fans | <= 80 % of rating | 10.18 A = 81.4 % | FAIL |
| 6i | RSD-150B-12, 12 V rail, fans at most 1.4 A (change) | <= 80 % of rating | 9.98 A = 79.8 % | PASS |
| 6j | PST-DC/2419-5, 19 V Jetson (change) | <= 80 % of rating | 2.84 A = 56.8 % | PASS |
| 6k | D36V28F5, 5 V rail, typical at 25.2 V input (proposed) | <= 80 % of rating | 2.90 A = 80.6 % | FAIL |
| 6l | RSD-30G-5, 5 V rail (change) | <= 80 % of rating | 2.90 A = 48.3 % | PASS |
| 7a | Chopper circuit: turn-on voltage, all tolerances | 26.5-27.5 V | 26.66-27.40 V | PASS |
| 7b | Turn-off voltage, lowest corner, against a full battery | > 25.2 V | 25.61 V | PASS |
| 7c | Comparator stuck on while the supply is too low | gate < 1 V | 0.00 V, starts at 8.9 V supply | PASS |
| 7d | Braking from 2.67 m/s after E-stop, chopper circuit | < 30 V | 29.3 V in the worst corner | PASS |
| 7e | MOSFET junction after one stop, no heat sink | <= 150 degC | 65 degC at 60 degC air | PASS |
| 7f | Resistor NH250 (R202), one stop | <= 1250 W, <= 6250 J | 794 W, 250 J | PASS |
| 7g | Fuse KLKD012 (F218) must hold one stop | <= 80 % of melting current | 72 % | PASS |
| 7h | Fault: MOSFET shorted, F218 must open before R202 burns | <= 1250 W, <= 6250 J | 26 A, 1.8 s; 18 A, 13 s | PASS |
| 7i | Fault: MOSFET or F218 open | < 30 V | 211 V calculated | FAIL |

Sections 1 to 6 describe the PDP sheet of 2026-11-13. Now drawn in `Integration`: changes 1, 2, 3 and 5 (sheet PDP_Protection), 4 and 8 (sheet PDP). Firmware: change 6. Measurement or part choice: changes 7 and 9.

**Changes needed**

1. PDP sheet: give 24V_FUSED a direct path to K201, and connect REC System+15 to 24V_MAIN.
2. E-stop: use a second normally-closed contact to cut REC Pack+ and Supply+. Add a second contactor in series.
3. Keep the converters off until K201 has closed.
4. Do not use MINI 297 fuses on the 24 V bus. KLKD fuses have enough DC interrupt rating.
5. Brake chopper: turn it on at 27 V, not 30 V, because the 19 V converter allows only 30 V. Use 1.0 ohm with the circuit of section 7. Braking over 3.0 s with 4.7 ohm needs a controller that stays powered after the E-stop. With the drawn interlock it does not, so the 1.0 ohm chopper is the chosen one. Bench test it before use.
6. When the battery is low, limit the start to 14 A of battery current per motor (15 A if the Science 24 V branch is off).
7. Find the motor stall current at 25.2 V from the winding resistance before buying DTP connectors (section 5). Above 20 A use DTHD size 8.
8. 5 V rail: use a converter rated for at least 3.63 A inside the rover, for example RSD-30G-5 (6 A).
9. Keep the 12 V fans at 1.4 A or less.

## 1. Pre-charge

**Requirement.** The REC V3.1 manual allows at most 4 A of pre-charge current. The bus must reach 80 % of the battery voltage before the timer ends.

**My design.** The REC unit fills 9170 uF through 15 ohm plus a 10 ohm NTC (25 ohm cold, near 15 ohm hot). The timer is 4 s.

```
battery 25.2 V -- R pack -- R 8 AWG --+-- K201 contact ----------+-- 24V_MAIN -- C bus
                                      +-- REC switch -- 15 ohm --+-- converters
netlists/sim1a_direct.cir, netlists/sim1b_precharge.cir
```

![Pre-charge](plots/sim1_precharge.png)

**Result.** Direct closing FAILS with 795 to 960 A. Pre-charge PASSES when the loads are off: 1.68 A peak, 95 % after 0.42 to 0.84 s and 99 % after 0.66 to 1.34 s. The slow value uses 25 ohm and a capacitor 20 % too large. The resistor takes 2.91 J and 42 W at the first moment. The voltage step left when K201 closes is below 64 mV.

It FAILS if the converters start during pre-charge. They need 94 W, the resistor cannot supply that, and the bus stops at 16.6 V. K201 then closes with a 8.6 V step and 335 A. Smallest change: hold the converters off until K201 has closed (this is row 1b).

Hand check: 20 values, largest difference 1.94 % (tolerance at most 5 %).

**Not proven.** The pulse rating of the REC resistor is not published. The start voltage and load of the converters are assumed. Bench test: record bus voltage and battery current with a scope during one start, with the real converters connected.

## 2. Short circuit

**Requirement.** Each fuse must be able to break the largest DC fault current at its place.

**My design.** JJN-80 main fuse at the battery. Pack and lead resistance is 4 to 10 mohm (estimate). The fault current here is the current that flows before any fuse opens.

```
battery 25.2 V -- R pack --+-- R 8 AWG --+-- R 12 AWG --+
                           |             |              |
                      short at F201  short at PDP   short at MDDS30
netlists/sim2_short.cir
```

![Short circuit](plots/sim2_short_circuit.png)

**Result.** The fault current is 2.52-6.30 kA at F201, 1.74-2.96 kA at the PDP and 1.27-1.81 kA at the end of the drive branch.

- JJN-80 (20 kA) PASSES with 3.2 times margin.
- MINI 297 (1 kA) FAILS at every place on the 24 V bus. It would need more than 20.7 mohm in the pack, outside the range.
- KLKD (10 kA, the lower of its two published figures) PASSES with 3.4 times margin at the PDP and 1.6 times for F217 beside the main fuse.

Hand check: 6 values, largest difference 0.02 % (tolerance at most 2 %).

**Not proven.** A 24 V short was not tested on the fuse and holder together, and no DC rating for the KLKD fuse in its block was found. Selectivity (the branch fuse opens and the main fuse holds) is not covered. Bench test: measure the pack resistance with a load step. Do not make a real short circuit; ask the fuse maker for the holder rating.

## 3. E-stop

**Requirement.** URC 2027 rule 2.a.v: the E-stop must cut all power from any battery.

**My design.** Four cases. In every case except "as drawn", 24V_FUSED goes straight to K201.

```
24V_FUSED --+------------------- K201 --(K202, case d)--+-- 24V_MAIN -- C bus, loads
            +-- (NC2, case b) -- REC switch -- 15 ohm --+
as drawn:   24V_FUSED -- REC switch -- 15 ohm -- K201 -- 24V_MAIN
netlists/sim3_as_drawn.cir, netlists/sim3_estop.cir
```

![E-stop](plots/sim3_estop.png)

**Result: is the battery disconnected?**

- **As drawn: FAIL before the E-stop matters.** K201 is fed only through the REC pre-charge output. The manual says that output turns off when K201 closes, so the bus stays at 0.0 V.
- **As drawn, E-stop pressed: FAIL.** The REC feed is not cut, so 2 mA still leaves the battery and the bus stays at 0.0 V. The result is the same during pre-charge. If the REC transistor has failed on, the bus does charge; after pressing it is still at 25.1 V and 2 mA flows.
- **(a) Coil cut only: FAIL.** The REC still draws 2 mA. If the button is pressed during pre-charge, the battery keeps charging the bus (96 mA after 0.1 s). If the REC transistor has failed on, 0.58 A keeps flowing. The REC also stays on, so releasing the button closes K201 at once without pre-charge (1127 A in the model).
- **(b) Pre-charge path also cut: PASS.**
- **(c) As (b) with K201 welded: FAIL.** 40.7 A still flows.
- **(d) Two contactors, one welded: PASS.** This is the smallest change that survives one weld.

**Result: how long do the capacitors stay charged?** With the motors still drawing, the bus is below 5 V after 23 ms. With the motors stopped it takes about 106 s (leakage is assumed). A 470 ohm bleed resistor makes that 4.8 s and costs 1.4 W while driving.

Hand check: 11 values, largest difference 4.85 % (tolerance at most 5 %).

**Not proven.** Arcing and the DC break rating of the contactor, the coil voltage at a low battery, and USB or other back-feed paths. If the run request stays on, the REC can start again by itself when the button is released. Bench test: press the E-stop in each state and measure battery current (must be 0) and bus voltage over time.

## 4. Regen (braking energy)

**Requirement.** The bus must stay below the input limit of every part on it: 19 V converter 30 V, 12 V converter 31.2 V, MDDS30 35 V. The lowest limit, 30 V, counts. Above it the 19 V converter shuts down and needs a power-off reset, so the Jetson would stay off.

**My design.** Rover 30 to 70 kg, 0.3 to 2.67 m/s, braking to a stop in 0.5 s. The proposed chopper is 4.7 ohm and turns on at 30 V. The model returns all braking energy to the bus except the motor copper loss, which is the bad case.

```
rover speed -- six motors -- MDDS30 --+-- 24V_MAIN -- C bus
                                      +-- battery (open after the E-stop)
                                      +-- chopper: voltage switch -- resistor
netlists/sim4_regen.cir
```

![Regen](plots/sim4_regen.png)

**Result.** Battery connected: PASS, 25.6 V at most. Battery open without chopper: FAIL. The 167 V is a calculated value; a real driver would shut down or break first. With 4.7 ohm: FAIL, 49.0 V for 50 kg. At 30 V this resistor takes only 191 W, but braking gives up to 825 W.

The next tests use the worst corner: 70 kg, 2.67 m/s, 40 A stall motors, capacitor 20 % too small, resistor 5 % too high and turn-on voltage 2 % too high.

- Turn-on at 30 V FAILS with any resistor: even 0.68 ohm gives 30.6 V.
- Turn-on at 27 V with 1.0 ohm PASSES with 29.1 V. 0.82 ohm gives 27.5 V, more margin but more current.
- Turn-on at 27 V with 4.7 ohm PASSES if the firmware brakes over 3.0 s (28.0 V). This only works if the controller keeps its power after the E-stop. With the interlock now drawn it does not, so this option is not used.
- The 0.3 m/s speed limit without a chopper FAILS: 29.6 to 32.3 V. It stays below the MDDS30 limit but not below the converter limit, so the chopper is needed at low speed too.

The new turn-on voltage is at least 26.5 V with its tolerance, above the 25.6 V of braking with the battery connected, so the chopper does not discharge the pack.

The 1.0 ohm chopper must carry 31 A and 892 W for a moment, and absorb up to 250 J per stop.

Hand check: 7 values, largest difference 0.22 % (tolerance at most 3 %).

**Not proven.** How the MDDS30 really brakes when the E-stop is pressed, the pulse rating of the resistor, chopper switching spikes, braking faster than 0.5 s, and the arm drives (each needs its own resistor). Bench test: first the chopper alone on a supply with limited energy, then wheels off the ground, then low speed, with a scope on the bus while the E-stop is pressed.

## 5. Drive branch

**Requirement.** Contacts and fuses at 80 % of rating or less. Voltage drop from PDP to motor at 5 % or less (my own limit; the design document gives none).

**My design.** 0.4 m of 12 AWG to the MDDS30, 1.5 m of 14 AWG to each motor, 30 A branch fuse. One motor is swept from 5 to 40 A. The other motor on the driver runs at 6.7 A.

```
PDP -- fuse 30 A -- 12 AWG -- MDDS30 --+-- 14 AWG -- wall connector -- motor (swept)
                                       +-- second motor, 6.7 A
netlists/sim5_branch.cir
```

![Drive branch](plots/sim5_drive_branch.png)

**Result.** Passes up to this motor current:

| Part | Passes up to | Rule |
| --- | --- | --- |
| DTP size 12 contact (25 A) | 20 A | 80 % |
| DTHD size 8 contact (60 A) | 48 A | 80 % |
| 30 A fuse, other motor at 6.7 A | 17.3 A continuous | 80 % |
| 30 A fuse, both motors equal | 12 A each, continuous | 80 % |
| MDDS30 channel | 30 A continuous | rating |
| 14 AWG wire | 35 A | rating |
| Voltage drop, 14 AWG lead | 28 A | 5 % |

At rated current the drop is 1.3 %. At 20 / 30 / 40 A it is 3.5 / 5.2 / 6.9 % and the wires lose 17 / 36 / 63 W. DTP FAILS at the 30 A stall estimate. DTHD PASSES for the whole sweep (and for 42 A, a 40 A motor on a full battery), but it needs 8 or 10 AWG pigtails. A 12 AWG motor lead brings the drop at 30 A back under the limit.

Hand check: 7 values, largest difference 0.00 % (tolerance at most 1 %).

**Not proven.** The opening times of the 30 A KLKD branch fuse and of JJN-80 at stall are not covered. For the older MINI 297, the table gives opening times only from 135 % of rating, which is 33.8 A here. Contact resistance and heating are not modelled. Bench test: do not lock a motor on the full voltage, because its safe stall time and the strength of the fixture are not known. Measure the cold winding resistance with a four-wire meter at several rotor positions, motor not powered. 25.2 V divided by the lowest value gives the highest stall current. DTP needs 1.26 ohm or more, which equals at most 19.0 A at 24 V. Only if the motor maker allows it, confirm with short pulses timed by hardware in a guarded fixture.

## 6. Jetson and 12 V supply

**Requirement.** The bus stays inside the converter input range: 18 to 30 V for the 19 V converter and 16.8 to 31.2 V for the 12 V converter. The Jetson jack allows 9 to 20 V and 3.5 A. Converters at 80 % or less.

**My design.** PST-DC/2419-5 (19 V) for the Jetson, RSD-150B-12 for Comms, Science and the fans. Six motors start together while the arm draws 20 A, the optional Science 24 V branch 4.8 A and the converters 226 W (with 1.6 A of fans).

```
battery -- R pack -- R 8 AWG --+-- 24V_MAIN --+-- six motors (locked rotor for 0.2 s)
                                              +-- 19 V converter -- Jetson
                                              +-- 12 V converter, 5 V converter, arm, Science 24 V
netlists/sim6_start.cir
```

![Battery sag](plots/sim6_battery_sag.png)

**Result.** Full battery PASSES (21.7 V at the lowest). Low battery FAILS: the bus falls to 17.0 V with a weak pack and 40 A motors. At 30 A stall it is 17.4 V with a weak pack and 18.4 V with a good one. The Jetson converter needs 18 V, so the Jetson could restart. If the PWM ramp limits each motor to 14 A of battery current, the bus stays at 18.04 V with every load on: PASS, with almost no margin. 15 A passes only while the Science 24 V branch is off (18.02 V).

The converter output is at most 19.76 V, inside the jack range. The jack current is 2.84 A, below the 3.5 A maximum but 81 % of it. The 19 V converter passes the 80 % rule and the drawn DFR1015 FAILS. The RSD-150B-12 PASSES with fans up to 1.4 A (79.8 %) and FAILS with 1.6 A (81.4 %).

5 V rail: the D36V28F5 has no fixed rating. Its graph gives about 3.6 A at 25.2 V input, typical, at room temperature in still air. The load is 80.6 % of that, so it FAILS, and a warm electronics bay makes it worse. The RSD-30G-5 is rated 6 A from 9 to 36 V without derating up to 55 degC in free air: PASS with 48.3 %.

Hand check: 4 values, largest difference 0.00 % (tolerance at most 1 %).

**Not proven.** Real pack resistance, real motor start current, converter inrush, fan start current, the temperature inside the rover, and the real Jetson peak power. The start is modelled as a fixed current, not as switching PWM. Bench test: log the bus voltage while six motors start with a nearly empty battery, and watch the Jetson.

## 7. Brake chopper circuit

**This circuit is not bench tested.** It is a calculation and a simulation with simple behavioural models. The model numbers come from datasheets; no vendor SPICE model is used, so no model licence applies.

**Requirement.** Turn on at 27 V +-2 %, turn off near 26 V, keep the bus below 30 V in the worst corner, work from the bus alone after both contactors have opened, and stay off when its own supply is too low.

**My design.** A comparator (U208, LM2903B) compares the divided bus voltage with a 2.5 V reference (U209, LM4040A25). Above 27 V it tells the gate driver (U210, UCC27531) to switch on the MOSFET (Q202, IRFB4110), which connects the 1.0 ohm resistor R202 across the bus.

```
bus -- F218 --+-- R202 1.0 ohm --+-- Q202 -- GND      D208 across R202: path for the resistor current at turn-off
              |                  +-- R218 + C212 -- GND
              +-- C208 100 uF                         D207, C209: 12 V supply through R209
              +-- R210 --+-- R211 --+-- R212 -- GND   R213: hysteresis, comparator output to divider
                         C211       +-- U208 -- U210 -- gate of Q202
netlists/sim7_chopper.cir
```

![Brake chopper](plots/sim7_chopper.png)

**Calculation.**

- Turn-on: V = Vref + Rtop x (Vref / Rbot + (Vref - Vlow) / Rhys) = 2.5 + 21.5k x (2.5 / 2.21k + 2.4 / 249k) = 27.03 V. With every tolerance at its limit (reference 19 mV, comparator 4 mV, resistors with drift): 26.66 to 27.40 V. Allowed: 26.46 to 27.54 V.
- Turn-off: V = Vref + Rtop x (Vref / Rbot - (Vhigh - Vref) / Rhys) = 26.04 V with Vhigh = 11.5 V. Limits 25.61 to 26.47 V, always above a full battery of 25.2 V.
- Gate drive: 12 V zener supply. The lowest value during braking is 11.5 V, above the 9.8 V that the driver needs at most. Below 9.1 V (highest value) the driver holds the gate at 0 V.
- MOSFET: 7.5 W while on (9 mohm hot) and 1.55 J per stop with switching. The tab warms by 1.9 K and the junction by 3.0 K more. Off voltage 30.0 V of 100 V. The switching edges last about 1 us or less; the datasheet safe area at 30 V allows more than 30 A for 100 us.
- Resistor: 794 W at the first moment and at most 250 J per stop, if all kinetic energy goes into it. The maker allows 5 times rated power for 5 s, which is 1250 W and 6250 J for the 250 W size.
- Fuse F218 (KLKD012, 12 A): one stop is at most 263 A2s, the same as 29 A for 0.31 s. The average curve melts at 40 A in that time, so the use is 72 %.

**Result.** The chopper keeps the bus below 30 V: 27.2 V for the nominal rover and 29.3 V in the worst corner (70 kg, 2.67 m/s, 40 A stall motors, all tolerances high, capacitors 20 % too small, R202 5 % too high): PASS. The section 4 model gave 29.1 V; the difference is the fuse, the wires and the MOSFET. The battery is open in these runs, so the circuit works from the bus alone.

A first version had the filter capacitor directly at the comparator input. It switched on and off many times at each threshold, because the capacitor also delayed the hysteresis. C211 now sits between R210 and R211, and each threshold gives one clean edge.

Fault cases:

- **MOSFET shorted, battery connected.** 26 A flows with a full battery and 18 A with a low one. F218 opens after about 1.8 s and 13 s (average curve). R202 takes at most 4.4 kJ, inside its overload limit: PASS. This PASS depends on the heat sink for R202 (still to be chosen) and on the spread of fuse F218's time-current behaviour. Neither has been bench tested.
- **MOSFET open, or F218 open.** Nothing limits the bus: FAIL, 211 V calculated in the worst corner. Real parts would break first. Nothing on the rover reports this fault yet, so test the chopper before each run.

Hand check: 8 values, largest difference 2.38 % (tolerance at most 3 %).

**Not proven.** The real circuit, the layout and its spikes, the inductance of R202, the fuse after many stops close together, the hot resistance of the MOSFET and the heat sink of R202. Bench test: a supply set to 24 V with a 2 A limit and a capacitor on the bus, raise it slowly and record both thresholds, the gate and the drain with a scope. Then repeat with short pulses at full current before the chopper is connected to the rover.

## Assumptions and inputs

DATASHEET = published by the maker (some values come through the Task 5 document). CALCULATED = arithmetic from other values. ASSUMED = not measured, may be wrong. Lists show the range or the values that were tried.

| Name | Value | Unit | Tag | Source | Note |
| --- | --- | --- | --- | --- | --- |
| V_full | 25.2 | V | DATASHEET | TASK5_ROVER_PROTECTION.md section 0 | 6S pack full |
| V_nom | 22.2 | V | DATASHEET | TASK5_ROVER_PROTECTION.md section 0 | used for % drop |
| V_low | 19.8 | V | ASSUMED | TASK5_ROVER_PROTECTION.md section 0 | planning cutoff, used as open-circuit voltage |
| R_batt | 0.004, 0.01 | ohm | ASSUMED | TASK5_ROVER_PROTECTION.md section 3.2 | pack 3-9 mohm + leads 1 mohm, not published by Tattu |
| R_8awg | 0.004512 | ohm | CALCULATED | TASK5_ROVER_PROTECTION.md section 5 | 0.85 m cable, round trip; length estimated |
| R_12awg | 0.005381 | ohm | CALCULATED | TASK5_ROVER_PROTECTION.md section 5 | 0.4 m cable, round trip; length estimated |
| R_14awg | 0.032087 | ohm | CALCULATED | TASK5_ROVER_PROTECTION.md section 5 | 1.5 m cable, round trip; length estimated |
| L_loop | 1e-06 | H | ASSUMED | estimate | about 1 uH per metre of cable pair |
| ESR_bus | 0.01 | ohm | ASSUMED | estimate | series resistance of the bus capacitor |
| C_bus | 0.00917 | F | CALCULATED | TASK5_ROVER_PROTECTION.md section 9.1 | 8200 + 3x100 + 470 + 2x100 uF; arm and converter parts are placeholders |
| C_tol | 0.2 | - | ASSUMED | estimate | usual electrolytic tolerance |
| R_leak | 10000 | ohm | ASSUMED | estimate | all bus leakage with the loads off |
| R_pre | 15, 25 | ohm | DATASHEET | https://www.rec-bms.com/wp-content/uploads/2023/09/UserManualPrecharge_3_1_Timeset.pdf p.3 | 15 ohm + 10 ohm NTC: 25 cold, near 15 hot |
| I_pre_max | 4 | A | DATASHEET | https://www.rec-bms.com/wp-content/uploads/2023/09/UserManualPrecharge_3_1_Timeset.pdf p.10 | largest allowed pre-charge current |
| pre_min_frac | 0.8 | - | DATASHEET | https://www.rec-bms.com/wp-content/uploads/2023/09/UserManualPrecharge_3_1_Timeset.pdf p.10 | bus must reach 80 % before the timer ends |
| T_pre | 4 | s | DATASHEET | https://www.rec-bms.com/wp-content/uploads/2023/09/UserManualPrecharge_3_1_Timeset.pdf p.2 | default for one contactor (1, 2, 4 or 8 s) |
| I_rec | 0.002 | A | DATASHEET | https://www.rec-bms.com/wp-content/uploads/2023/09/UserManualPrecharge_3_1_Timeset.pdf p.3 | REC standby current, 30 V row |
| V_uv | 16.8 | V | DATASHEET | https://www.meanwell.com/Upload/PDF/RSD-150/RSD-150-SPEC.PDF | minimum input, taken as converter start/stop voltage |
| I_12_nom | 4.95 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0 | 12 V loads with the Jetson, without fans |
| I_5_nom | 1.57 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0 | 5 V loads |
| I_12_peak | 8.58 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 2.2 | 12 V loads, Jetson moved to 19 V, without fans |
| I_12_peak_old | 13.08 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0 | 12 V loads with the Jetson |
| I_5_peak | 2.9 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0 | 5 V loads, upper bound |
| I_fan | 1.4, 1.6 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 2.1 (F215) | 12 V fans, not chosen; 1.6 A is 80 % of the 2 A fuse, 1.4 A is the proposed cap |
| I_sci24 | 4.8 | A | ASSUMED | proposal | optional Science 24 V branch, 80 % of a 6 A fuse |
| P_jetson | 54 | W | ASSUMED | TASK5_ROVER_PROTECTION.md section 2.2 | 4.5 A at 12 V |
| eff | 0.9 | - | DATASHEET | https://www.meanwell.com/Upload/PDF/RSD-150/RSD-150-SPEC.PDF | 12 V converter, typical |
| eff_5 | 0.8 | - | DATASHEET | https://www.pololu.com/product/3782 | 5 V converter, low end of 80-90 %; RSD-30G-5 gives 84 % typical |
| eff_19 | 0.75 | - | DATASHEET | https://www.powerstream.com/dc24-19.htm | low end of the published range |
| aic_mini | 1000 | A | DATASHEET | TASK5_ROVER_PROTECTION.md section 4 [S9] | MINI 297 at 32 V DC |
| aic_klkd | 10000 | A | DATASHEET | https://www.littelfuse.com/assetdocs/klkd-datasheet p.2 | UL 248-19 figure; the sheet also gives 50 kA (UL 248-14), the lower one is used |
| aic_jjn | 20000 | A | DATASHEET | TASK5_ROVER_PROTECTION.md section 3.2 [S12] | JJN-80 at 160 V DC |
| t_open | 0.012 | s | ASSUMED | estimate | contactor release time |
| I_drive_nom | 30 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0.1 | six motors at 5 A |
| I_arm_nom | 3 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0.1 | arm, normal |
| I_arm_peak | 20 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0.1 | arm, peak |
| V_safe | 5 | V | ASSUMED | own limit | bus counted as discharged; URC gives no number |
| I_off | 0.001 | A | ASSUMED | own limit | battery counted as disconnected |
| R_bleed | 470 | ohm | ASSUMED | proposal | bleed resistor |
| V_mdds | 35 | V | DATASHEET | TASK5_ROVER_PROTECTION.md section 0 [S8] | MDDS30 maximum input |
| mass | 30, 50, 70 | kg | ASSUMED | TASK5_ROVER_PROTECTION.md section 9.2 | 50 kg in the document; range is an estimate |
| speed | 0.3, 0.5, 1, 1.5, 2, 2.67 | m/s | ASSUMED | TASK5_ROVER_PROTECTION.md section 9.2 | top speed with a 0.2 m wheel |
| V_motor | 24 | V | DATASHEET | TASK5_ROVER_PROTECTION.md section 0 | motor rated voltage |
| I_stall | 20, 30, 40 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0 | 30 A in the document, not measured; range is an estimate |
| t_brake | 0.5 | s | ASSUMED | TASK5_ROVER_PROTECTION.md section 3.1 | shortest PWM ramp |
| chop_on | 30 | V | ASSUMED | TASK5_ROVER_PROTECTION.md section 9.2 | chopper turns on (proposed value) |
| chop_off | 29 | V | ASSUMED | estimate | chopper turns off (proposed value) |
| chop_on_new | 27 | V | ASSUMED | proposal | lower turn-on, above a full battery |
| chop_off_new | 26 | V | ASSUMED | proposal | lower turn-off, above a full battery |
| chop_v_tol | 0.02 | - | ASSUMED | estimate | tolerance of the chopper voltage setting |
| R_chop | 4.7 | ohm | ASSUMED | TASK5_ROVER_PROTECTION.md section 9.2 | HS100 4R7 J, 100 W |
| R_chop_tol | 0.05 | - | DATASHEET | HS100 series, code J | resistor tolerance, also used for the other values |
| R_chop_list | 3.3, 2.2, 1.5, 1.2, 1, 0.82, 0.68 | ohm | ASSUMED | standard values | tried in this order |
| t_brake_list | 0.75, 1, 1.5, 2, 2.5, 3, 4 | s | ASSUMED | own choice | tried in this order |
| I_run | 6.7 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 0 | rated motor current |
| I_sweep | 5, 40 | A | ASSUMED | own choice | 1 A steps |
| amp_14 | 35 | A | DATASHEET | TASK5_ROVER_PROTECTION.md section 4 [S15] | 14 AWG, pair not bundled |
| I_dtp | 25 | A | DATASHEET | https://www.deutschconnectors.com.au/amfile/file/download/file/17/product/32933/ | DTP size 12 contact |
| I_dthd | 60 | A | DATASHEET | https://www.deutschconnectors.com.au/amfile/file/download/file/17/product/32933/ | DTHD size 8 contact |
| F_branch | 30 | A | ASSUMED | TASK5_ROVER_PROTECTION.md section 4 | F203-F205 rating chosen |
| I_ch | 30 | A | DATASHEET | TASK5_ROVER_PROTECTION.md section 0 [S8] | MDDS30 continuous, per channel |
| rule80 | 0.8 | - | ASSUMED | TASK5_ROVER_PROTECTION.md section 3.1 | 80 % design rule |
| drop_max | 5 | % | ASSUMED | own limit | PDP to motor; the document gives no limit |
| mini_135 | 1.35 | - | DATASHEET | TASK5_ROVER_PROTECTION.md section 4 [S9] | MINI 297: no opening time given below this ratio |
| rsd_in | 16.8, 31.2 | V | DATASHEET | https://www.meanwell.com/Upload/PDF/RSD-150/RSD-150-SPEC.PDF | RSD-150B-12 continuous input |
| rsd30_in | 9, 36 | V | DATASHEET | https://www.meanwell.com/Upload/PDF/RSD-30/RSD-30-SPEC.PDF | RSD-30G-5 continuous input |
| pst_in | 18, 30 | V | DATASHEET | https://www.powerstream.com/dc24-19.htm | PST-DC/2419-5 input; above it the converter needs a power-off reset |
| pst_v | 19 | V | DATASHEET | https://www.powerstream.com/dc24-19.htm | output |
| pst_reg | 4 | % | DATASHEET | https://www.powerstream.com/dc24-19.htm | 1 % line + 3 % load regulation |
| jack_v | 9, 20 | V | DATASHEET | NVIDIA SP-11324-001 section 3.8 | Jetson DC jack |
| jack_i | 3.5 | A | DATASHEET | NVIDIA SP-11324-001 section 3.8 | Jetson DC jack |
| I_rsd | 12.5 | A | DATASHEET | https://www.meanwell.com/Upload/PDF/RSD-150/RSD-150-SPEC.PDF | RSD-150B-12 output |
| I_pst | 5 | A | DATASHEET | https://www.powerstream.com/dc24-19.htm | PST-DC/2419-5 output |
| I_dfr | 3 | A | DATASHEET | TASK5_ROVER_PROTECTION.md section 2.2 | DFR1015 12 V output without heatsink |
| I_5conv | 3.6 | A | DATASHEET | https://www.pololu.com/product/3782 | D36V28F5 at 25.2 V input, read from the maximum current graph; typical, room temperature, still air |
| R_14_to_12 | 0.020178 | ohm | CALCULATED | TASK5_ROVER_PROTECTION.md section 5 | 1.5 m motor lead in 12 AWG, 2 x 1.5 m x 6.726 mohm/m |
| I_5new | 6 | A | DATASHEET | https://www.meanwell.com/Upload/PDF/RSD-30/RSD-30-SPEC.PDF | RSD-30G-5 output, no derating up to 55 degC in free air (24 V input) |
| t_start | 0.2 | s | ASSUMED | TASK5_ROVER_PROTECTION.md section 0.1 | time at stall current |
| t_ramp | 0.5 | s | ASSUMED | TASK5_ROVER_PROTECTION.md section 3.1 | length of the current-limited start |
| ch_vref | 2.5 | V | DATASHEET | https://www.ti.com/lit/ds/symlink/lm4040.pdf section 6.8 | U209 LM4040A25I reference |
| ch_vref_tol | 0.019 | V | DATASHEET | https://www.ti.com/lit/ds/symlink/lm4040.pdf section 6.8 | limit for -40 to 85 degC |
| ch_vio | 0.004 | V | DATASHEET | https://www.ti.com/lit/ds/symlink/lm2903b.pdf section 5.6 | U208 LM2903B input offset, whole temperature range |
| ch_vol | 0.1 | V | ASSUMED | estimate | comparator output when low, at 2.5 mA; the sheet gives 0.4 V at most at 4 mA |
| ch_rtop | 10000, 11500 | ohm | ASSUMED | own choice | R210 and R211, 0.1 % |
| ch_rbot | 2210 | ohm | ASSUMED | own choice | R212, 0.1 % |
| ch_rhys | 249000 | ohm | ASSUMED | own choice | R213, 1 %, sets the hysteresis |
| ch_r_tol | 0.0025 | - | ASSUMED | own choice | 0.1 % plus 25 ppm/K over 60 K, for the divider |
| ch_rh_tol | 0.0175 | - | ASSUMED | own choice | 1 % plus 100 ppm/K over 75 K, for R213 |
| ch_rpull | 4700 | ohm | ASSUMED | own choice | R215, pull-up of the comparator output |
| ch_rin | 230000 | ohm | DATASHEET | https://www.ti.com/lit/ds/symlink/ucc27531.pdf section 9.2 | U210 UCC27531 input pull-down |
| ch_rsup | 1500 | ohm | ASSUMED | own choice | R209, feeds the 12 V supply from BUS+ |
| ch_vz | 12 | V | DATASHEET | https://www.vishay.com/docs/85816/1n4728a.pdf | D207 1N4742A, 5 % |
| ch_uvlo | 9.8, 9.1 | V | DATASHEET | https://www.ti.com/lit/ds/symlink/ucc27531.pdf section 8.5 | UCC27531 highest start and stop voltage; typical 8.9 and 8.2 |
| ch_rds | 0.009 | ohm | ASSUMED | https://www.infineon.com/dgdl/irfb4110pbf.pdf?fileId=5546d462533600a401535615a9571e0b p.2 | Q202 IRFB4110 4.5 mohm maximum at 25 degC, doubled for a hot part |
| ch_vds | 100 | V | DATASHEET | https://www.infineon.com/dgdl/irfb4110pbf.pdf?fileId=5546d462533600a401535615a9571e0b p.2 | Q202 breakdown voltage |
| ch_rth | 0.402 | K/W | DATASHEET | https://www.infineon.com/dgdl/irfb4110pbf.pdf?fileId=5546d462533600a401535615a9571e0b p.1 | Q202 junction to case |
| ch_cth | 0.8 | J/K | ASSUMED | estimate | heat capacity of the metal tab of Q202, no heat sink |
| ch_tamb | 60 | degC | ASSUMED | estimate | air inside the electronics bay |
| ch_tj | 150 | degC | ASSUMED | own limit | junction limit; the sheet allows 175 degC |
| ch_l | 5e-06 | H | ASSUMED | estimate | R202 and its leads; Vishay gives no value for NH250 |
| ch_lfeed | 1e-06 | H | ASSUMED | estimate | wire from the bus through F218 |
| ch_rfeed | 0.0143 | ohm | ASSUMED | https://www.farnell.com/datasheets/2603270.pdf p.3 | F218 cold 10.3 mohm (datasheet) plus 4 mohm of wire (estimate) |
| ch_cloc | 0.0001 | F | ASSUMED | own choice | C208 beside the chopper, 63 V |
| ch_esr | 0.1 | ohm | ASSUMED | own choice | largest series resistance allowed for C208 |
| ch_pr | 250 | W | DATASHEET | https://www.vishay.com/docs/30201/rhnh.pdf | R202 NH250 on the heat sink of the datasheet |
| ch_over | 5 | - | DATASHEET | https://www.vishay.com/docs/30201/rhnh.pdf (short time overload) | 5 times rated power for 5 s |
| ch_t_over | 5 | s | DATASHEET | https://www.vishay.com/docs/30201/rhnh.pdf (short time overload) | 5 times rated power for 5 s |
| ch_fuse | 16 A: 100 s, 17 A: 30 s, 18.7 A: 10 s, 21.1 A: 5 s, 23.4 A: 3 s, 25.4 A: 2 s, 29.6 A: 1 s, 35.2 A: 0.5 s, 41 A: 0.3 s, 66 A: 0.1 s | A, s | DATASHEET | https://www.farnell.com/datasheets/2603270.pdf p.6 | F218 KLKD012.T, average melting curve, read from the graph |
