"""Text of REPORT.md. Every number is read from params.json (P) or from the simulation results (R)."""
import math



def build(P, RAW, R, checks, summary, md_table, engine):
    s1, s2, s3, s4, s5, s6, s7 = (R[f"s{i}"] for i in range(1, 8))
    res, at, lim = s3["res"], s5["at"], s5["lim"]
    worst = {i: max(float(c[5]) for c in checks if c[0] == i) for i in range(1, 8)}
    tol = {i: max(c[4] for c in checks if c[0] == i) for i in range(1, 8)}
    n = {i: sum(c[0] == i for c in checks) for i in range(1, 8)}

    def hand(i):
        return f"Hand check: {n[i]} values, largest difference {worst[i]:.2f} % (tolerance at most {tol[i]} %)."

    def show(v):
        if isinstance(v, list):
            return ", ".join(f"{x[0]:g} A: {x[1]:g} s" if isinstance(x, list) else f"{x:g}" for x in v)
        return f"{v:g}"

    assumptions = md_table(["Name", "Value", "Unit", "Tag", "Source", "Note"],
                           [[k, show(v["value"]), v["unit"], v["tag"], v["source"], v["note"]] for k, v in RAW.items()])
    mohm = [x * 1e3 for x in P["R_batt"]]
    return f"""# Rover power design: seven simulations

URC 2027 Mars rover, power team. Author: Chris Dong. This is a paper check of the Task 5 power design. No hardware was tested.

All circuits ran in {engine}, the SPICE engine that ships with KiCad 10. "Change" marks a row that tests a change to the design. FAIL means that the design does not meet the limit with these inputs. Many inputs are estimates, so read the last table before using a number.

{summary}

Sections 1 to 6 describe the PDP sheet of 2026-11-13. Now drawn in `Integration`: changes 1, 2, 3 and 5 (sheet PDP_Protection), 4 and 8 (sheet PDP). Firmware: change 6. Measurement or part choice: changes 7 and 9.

**Changes needed**

1. PDP sheet: give 24V_FUSED a direct path to K201, and connect REC System+15 to 24V_MAIN.
2. E-stop: use a second normally-closed contact to cut REC Pack+ and Supply+. Add a second contactor in series.
3. Keep the converters off until K201 has closed.
4. Do not use MINI 297 fuses on the 24 V bus. KLKD fuses have enough DC interrupt rating.
5. Brake chopper: turn it on at {P['chop_on_new']:.0f} V, not {P['chop_on']:.0f} V, because the 19 V converter allows only {P['pst_in'][1]} V. Use {s4['r_ok']} ohm with the circuit of section 7. Braking over {s4['t_ok']} s with {P['R_chop']} ohm needs a controller that stays powered after the E-stop. With the drawn interlock it does not, so the {s4['r_ok']} ohm chopper is the chosen one. Bench test it before use.
6. When the battery is low, limit the start to {s6['ramp']} A of battery current per motor ({s6['ramp0']} A if the Science 24 V branch is off).
7. Find the motor stall current at {P['V_full']} V from the winding resistance before buying DTP connectors (section 5). Above {lim['dtp']:.0f} A use DTHD size 8.
8. 5 V rail: use a converter rated for at least {math.ceil(s6['need5'] * 100) / 100:.2f} A inside the rover, for example RSD-30G-5 ({P['I_5new']:.0f} A).
9. Keep the 12 V fans at {P['I_fan'][0]} A or less.

## 1. Pre-charge

**Requirement.** The REC V3.1 manual allows at most {P['I_pre_max']:.0f} A of pre-charge current. The bus must reach {P['pre_min_frac']*100:.0f} % of the battery voltage before the timer ends.

**My design.** The REC unit fills {P['C_bus']*1e6:.0f} uF through 15 ohm plus a 10 ohm NTC (25 ohm cold, near 15 ohm hot). The timer is {P['T_pre']:.0f} s.

```
battery 25.2 V -- R pack -- R 8 AWG --+-- K201 contact ----------+-- 24V_MAIN -- C bus
                                      +-- REC switch -- 15 ohm --+-- converters
netlists/sim1a_direct.cir, netlists/sim1b_precharge.cir
```

![Pre-charge](plots/sim1_precharge.png)

**Result.** Direct closing FAILS with {s1['lo']:.0f} to {s1['hi']:.0f} A. Pre-charge PASSES when the loads are off: {s1['hot']['peak']:.2f} A peak, 95 % after {s1['hot'][95]:.2f} to {s1['slow'][95]:.2f} s and 99 % after {s1['hot'][99]:.2f} to {s1['slow'][99]:.2f} s. The slow value uses 25 ohm and a capacitor 20 % too large. The resistor takes {s1['hot']['energy']:.2f} J and {s1['hot']['peak']**2*P['R_pre'][0]:.0f} W at the first moment. The voltage step left when K201 closes is below {max(s1['slow']['step'], s1['hot']['step'])*1e3 + 1:.0f} mV.

It FAILS if the converters start during pre-charge. They need {s1['p_conv']:.0f} W, the resistor cannot supply that, and the bus stops at {s1['stall']['vend']:.1f} V. K201 then closes with a {s1['stall']['step']:.1f} V step and {s1['stall']['inrush']:.0f} A. Smallest change: hold the converters off until K201 has closed (this is row 1b).

{hand(1)}

**Not proven.** The pulse rating of the REC resistor is not published. The start voltage and load of the converters are assumed. Bench test: record bus voltage and battery current with a scope during one start, with the real converters connected.

## 2. Short circuit

**Requirement.** Each fuse must be able to break the largest DC fault current at its place.

**My design.** JJN-80 main fuse at the battery. Pack and lead resistance is {mohm[0]:.0f} to {mohm[1]:.0f} mohm (estimate). The fault current here is the current that flows before any fuse opens.

```
battery 25.2 V -- R pack --+-- R 8 AWG --+-- R 12 AWG --+
                           |             |              |
                      short at F201  short at PDP   short at MDDS30
netlists/sim2_short.cir
```

![Short circuit](plots/sim2_short_circuit.png)

**Result.** The fault current is {s2['text']['f201']} at F201, {s2['text']['pdp']} at the PDP and {s2['text']['end']} at the end of the drive branch.

- JJN-80 (20 kA) PASSES with {s2['m_jjn']:.1f} times margin.
- MINI 297 (1 kA) FAILS at every place on the 24 V bus. It would need more than {s2['need']:.1f} mohm in the pack, outside the range.
- KLKD (10 kA, the lower of its two published figures) PASSES with {s2['m_klkd']:.1f} times margin at the PDP and {s2['m_217']:.1f} times for F217 beside the main fuse.

{hand(2)}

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

- **As drawn: FAIL before the E-stop matters.** K201 is fed only through the REC pre-charge output. The manual says that output turns off when K201 closes, so the bus stays at {s3['v0']:.1f} V.
- **As drawn, E-stop pressed: FAIL.** The REC feed is not cut, so {s3['ip']*1e3:.0f} mA still leaves the battery and the bus stays at {s3['vp']:.1f} V. The result is the same during pre-charge. If the REC transistor has failed on, the bus does charge; after pressing it is still at {s3['vf']:.1f} V and {s3['if_']*1e3:.0f} mA flows.
- **(a) Coil cut only: FAIL.** The REC still draws {res['a_run']['i']*1e3:.0f} mA. If the button is pressed during pre-charge, the battery keeps charging the bus ({res['a_pre']['i']*1e3:.0f} mA after 0.1 s). If the REC transistor has failed on, {res['a_flt']['i']:.2f} A keeps flowing. The REC also stays on, so releasing the button closes K201 at once without pre-charge ({res['a_rel']['later']:.0f} A in the model).
- **(b) Pre-charge path also cut: PASS.**
- **(c) As (b) with K201 welded: FAIL.** {res['c']['i']:.1f} A still flows.
- **(d) Two contactors, one welded: PASS.** This is the smallest change that survives one weld.

**Result: how long do the capacitors stay charged?** With the motors still drawing, the bus is below {P['V_safe']:.0f} V after {res['b_mot']['t']*1e3:.0f} ms. With the motors stopped it takes about {res['b']['t']:.0f} s (leakage is assumed). A {P['R_bleed']} ohm bleed resistor makes that {res['b_bl']['t']:.1f} s and costs {s3['bleed_w']:.1f} W while driving.

{hand(3)}

**Not proven.** Arcing and the DC break rating of the contactor, the coil voltage at a low battery, and USB or other back-feed paths. If the run request stays on, the REC can start again by itself when the button is released. Bench test: press the E-stop in each state and measure battery current (must be 0) and bus voltage over time.

## 4. Regen (braking energy)

**Requirement.** The bus must stay below the input limit of every part on it: 19 V converter {P['pst_in'][1]} V, 12 V converter {P['rsd_in'][1]} V, MDDS30 {P['V_mdds']:.0f} V. The lowest limit, {s4['vlim']:.0f} V, counts. Above it the 19 V converter shuts down and needs a power-off reset, so the Jetson would stay off.

**My design.** Rover {P['mass'][0]} to {P['mass'][-1]} kg, {P['speed'][0]} to {P['speed'][-1]} m/s, braking to a stop in {P['t_brake']} s. The proposed chopper is {P['R_chop']} ohm and turns on at {P['chop_on']:.0f} V. The model returns all braking energy to the bus except the motor copper loss, which is the bad case.

```
rover speed -- six motors -- MDDS30 --+-- 24V_MAIN -- C bus
                                      +-- battery (open after the E-stop)
                                      +-- chopper: voltage switch -- resistor
netlists/sim4_regen.cir
```

![Regen](plots/sim4_regen.png)

**Result.** Battery connected: PASS, {s4['conn']:.1f} V at most. Battery open without chopper: FAIL. The {s4['op']:.0f} V is a calculated value; a real driver would shut down or break first. With {P['R_chop']} ohm: FAIL, {s4['ch']:.1f} V for 50 kg. At {s4['vlim']:.0f} V this resistor takes only {s4['w47']:.0f} W, but braking gives up to {s4['p_worst']:.0f} W.

The next tests use the worst corner: 70 kg, {P['speed'][-1]} m/s, 40 A stall motors, capacitor 20 % too small, resistor {P['R_chop_tol']*100:.0f} % too high and turn-on voltage {P['chop_v_tol']*100:.0f} % too high.

- Turn-on at {P['chop_on']:.0f} V FAILS with any resistor: even {s4['r_min']} ohm gives {s4['v_30']:.1f} V.
- Turn-on at {P['chop_on_new']:.0f} V with {s4['r_ok']} ohm PASSES with {s4['v_r']:.1f} V. {s4['r_next']} ohm gives {s4['v_next']:.1f} V, more margin but more current.
- Turn-on at {P['chop_on_new']:.0f} V with {P['R_chop']} ohm PASSES if the firmware brakes over {s4['t_ok']} s ({s4['v_t']:.1f} V). This only works if the controller keeps its power after the E-stop. With the interlock now drawn it does not, so this option is not used.
- The {P['speed'][0]} m/s speed limit without a chopper FAILS: {s4['slow'][0]:.1f} to {s4['slow'][-1]:.1f} V. It stays below the MDDS30 limit but not below the converter limit, so the chopper is needed at low speed too.

The new turn-on voltage is at least {s4['on_lo']:.1f} V with its tolerance, above the {s4['conn']:.1f} V of braking with the battery connected, so the chopper does not discharge the pack.

The {s4['r_ok']} ohm chopper must carry {s4['i_chop']:.0f} A and {s4['w_chop']:.0f} W for a moment, and absorb up to {s4['ke']:.0f} J per stop.

{hand(4)}

**Not proven.** How the MDDS30 really brakes when the E-stop is pressed, the pulse rating of the resistor, chopper switching spikes, braking faster than {P['t_brake']} s, and the arm drives (each needs its own resistor). Bench test: first the chopper alone on a supply with limited energy, then wheels off the ground, then low speed, with a scope on the bus while the E-stop is pressed.

## 5. Drive branch

**Requirement.** Contacts and fuses at 80 % of rating or less. Voltage drop from PDP to motor at {P['drop_max']:.0f} % or less (my own limit; the design document gives none).

**My design.** 0.4 m of 12 AWG to the MDDS30, 1.5 m of 14 AWG to each motor, 30 A branch fuse. One motor is swept from {P['I_sweep'][0]} to {P['I_sweep'][1]} A. The other motor on the driver runs at {P['I_run']} A.

```
PDP -- fuse 30 A -- 12 AWG -- MDDS30 --+-- 14 AWG -- wall connector -- motor (swept)
                                       +-- second motor, 6.7 A
netlists/sim5_branch.cir
```

![Drive branch](plots/sim5_drive_branch.png)

**Result.** Passes up to this motor current:

| Part | Passes up to | Rule |
| --- | --- | --- |
| DTP size 12 contact (25 A) | {lim['dtp']:.0f} A | 80 % |
| DTHD size 8 contact (60 A) | {lim['dthd']:.0f} A | 80 % |
| 30 A fuse, other motor at {P['I_run']} A | {lim['fuse']:.1f} A continuous | 80 % |
| 30 A fuse, both motors equal | {lim['fuse2']:.0f} A each, continuous | 80 % |
| MDDS30 channel | {P['I_ch']:.0f} A continuous | rating |
| 14 AWG wire | {P['amp_14']:.0f} A | rating |
| Voltage drop, 14 AWG lead | {lim['drop']:.0f} A | {P['drop_max']:.0f} % |

At rated current the drop is {s5['d_rated']:.1f} %. At 20 / 30 / 40 A it is {at[20][1]:.1f} / {at[30][1]:.1f} / {at[40][1]:.1f} % and the wires lose {at[20][2]:.0f} / {at[30][2]:.0f} / {at[40][2]:.0f} W. DTP FAILS at the 30 A stall estimate. DTHD PASSES for the whole sweep (and for {s5['top']:.0f} A, a 40 A motor on a full battery), but it needs 8 or 10 AWG pigtails. A 12 AWG motor lead brings the drop at 30 A back under the limit.

{hand(5)}

**Not proven.** The opening times of the 30 A KLKD branch fuse and of JJN-80 at stall are not covered. For the older MINI 297, the table gives opening times only from 135 % of rating, which is {lim['opens']:.1f} A here. Contact resistance and heating are not modelled. Bench test: do not lock a motor on the full voltage, because its safe stall time and the strength of the fixture are not known. Measure the cold winding resistance with a four-wire meter at several rotor positions, motor not powered. {P['V_full']} V divided by the lowest value gives the highest stall current. DTP needs {s5['r_min']:.2f} ohm or more, which equals at most {s5['i24']:.1f} A at {P['V_motor']:.0f} V. Only if the motor maker allows it, confirm with short pulses timed by hardware in a guarded fixture.

## 6. Jetson and 12 V supply

**Requirement.** The bus stays inside the converter input range: {P['pst_in'][0]} to {P['pst_in'][1]} V for the 19 V converter and {P['rsd_in'][0]} to {P['rsd_in'][1]} V for the 12 V converter. The Jetson jack allows {P['jack_v'][0]} to {P['jack_v'][1]} V and {P['jack_i']} A. Converters at 80 % or less.

**My design.** PST-DC/2419-5 (19 V) for the Jetson, RSD-150B-12 for Comms, Science and the fans. Six motors start together while the arm draws {P['I_arm_peak']:.0f} A, the optional Science 24 V branch {P['I_sci24']} A and the converters {s6['pc']:.0f} W (with {P['I_fan'][1]} A of fans).

```
battery -- R pack -- R 8 AWG --+-- 24V_MAIN --+-- six motors (locked rotor for {P['t_start']} s)
                                              +-- 19 V converter -- Jetson
                                              +-- 12 V converter, 5 V converter, arm, Science 24 V
netlists/sim6_start.cir
```

![Battery sag](plots/sim6_battery_sag.png)

**Result.** Full battery PASSES ({s6['full']:.1f} V at the lowest). Low battery FAILS: the bus falls to {min(s6['low']):.1f} V with a weak pack and 40 A motors. At 30 A stall it is {s6['v30']:.1f} V with a weak pack and {s6['v30_good']:.1f} V with a good one. The Jetson converter needs {P['pst_in'][0]} V, so the Jetson could restart. If the PWM ramp limits each motor to {s6['ramp']} A of battery current, the bus stays at {s6['v_ramp']:.2f} V with every load on: PASS, with almost no margin. {s6['ramp0']} A passes only while the Science 24 V branch is off ({s6['v_ramp0']:.2f} V).

The converter output is at most {s6['v19']:.2f} V, inside the jack range. The jack current is {s6['i19']:.2f} A, below the {P['jack_i']} A maximum but {s6['jack']:.0f} % of it. The 19 V converter passes the 80 % rule and the drawn DFR1015 FAILS. The RSD-150B-12 PASSES with fans up to {P['I_fan'][0]} A ({s6['budget'][2]:.1f} %) and FAILS with {P['I_fan'][1]} A ({s6['budget'][1]:.1f} %).

5 V rail: the D36V28F5 has no fixed rating. Its graph gives about {P['I_5conv']} A at {P['V_full']} V input, typical, at room temperature in still air. The load is {s6['budget'][4]:.1f} % of that, so it FAILS, and a warm electronics bay makes it worse. The RSD-30G-5 is rated {P['I_5new']:.0f} A from {P['rsd30_in'][0]} to {P['rsd30_in'][1]} V without derating up to 55 degC in free air: PASS with {s6['budget'][5]:.1f} %.

{hand(6)}

**Not proven.** Real pack resistance, real motor start current, converter inrush, fan start current, the temperature inside the rover, and the real Jetson peak power. The start is modelled as a fixed current, not as switching PWM. Bench test: log the bus voltage while six motors start with a nearly empty battery, and watch the Jetson.

## 7. Brake chopper circuit

**This circuit is not bench tested.** It is a calculation and a simulation with simple behavioural models. The model numbers come from datasheets; no vendor SPICE model is used, so no model licence applies.

**Requirement.** Turn on at {P['chop_on_new']:.0f} V +-{P['chop_v_tol']*100:.0f} %, turn off near {P['chop_off_new']:.0f} V, keep the bus below {s4['vlim']:.0f} V in the worst corner, work from the bus alone after both contactors have opened, and stay off when its own supply is too low.

**My design.** A comparator (U208, LM2903B) compares the divided bus voltage with a 2.5 V reference (U209, LM4040A25). Above {P['chop_on_new']:.0f} V it tells the gate driver (U210, UCC27531) to switch on the MOSFET (Q202, IRFB4110), which connects the 1.0 ohm resistor R202 across the bus.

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

- Turn-on: V = Vref + Rtop x (Vref / Rbot + (Vref - Vlow) / Rhys) = 2.5 + 21.5k x (2.5 / 2.21k + 2.4 / 249k) = {s7['on'][1]:.2f} V. With every tolerance at its limit (reference 19 mV, comparator 4 mV, resistors with drift): {s7['on'][0]:.2f} to {s7['on'][2]:.2f} V. Allowed: {s7['band'][0]:.2f} to {s7['band'][1]:.2f} V.
- Turn-off: V = Vref + Rtop x (Vref / Rbot - (Vhigh - Vref) / Rhys) = {s7['off'][1]:.2f} V with Vhigh = {s7['voh']:.1f} V. Limits {s7['off'][0]:.2f} to {s7['off'][2]:.2f} V, always above a full battery of {P['V_full']} V.
- Gate drive: 12 V zener supply. The lowest value during braking is {s7['sag']:.1f} V, above the {P['ch_uvlo'][0]} V that the driver needs at most. Below {P['ch_uvlo'][1]} V (highest value) the driver holds the gate at 0 V.
- MOSFET: {s7['q']['pq']:.1f} W while on (9 mohm hot) and {s7['q']['eq']:.2f} J per stop with switching. The tab warms by {s7['d_case']:.1f} K and the junction by {s7['d_j']:.1f} K more. Off voltage {s7['vds']:.1f} V of {P['ch_vds']} V. The switching edges last about 1 us or less; the datasheet safe area at 30 V allows more than 30 A for 100 us.
- Resistor: {s7['p_r']:.0f} W at the first moment and at most {s7['e_r']:.0f} J per stop, if all kinetic energy goes into it. The maker allows 5 times rated power for 5 s, which is {s7['p_max']:.0f} W and {s7['e_max']:.0f} J for the 250 W size.
- Fuse F218 (KLKD012, 12 A): one stop is at most {s7['i2t']:.0f} A2s, the same as {s7['small']['i']:.0f} A for {s7['t_eq']:.2f} s. The average curve melts at {s7['melt']:.0f} A in that time, so the use is {s7['hold']*100:.0f} %.

**Result.** The chopper keeps the bus below {s4['vlim']:.0f} V: {s7['nom']['peak']:.1f} V for the nominal rover and {s7['big']['peak']:.1f} V in the worst corner (70 kg, {P['speed'][-1]} m/s, 40 A stall motors, all tolerances high, capacitors 20 % too small, R202 5 % too high): PASS. The section 4 model gave {s4['v_r']:.1f} V; the difference is the fuse, the wires and the MOSFET. The battery is open in these runs, so the circuit works from the bus alone.

A first version had the filter capacitor directly at the comparator input. It switched on and off many times at each threshold, because the capacitor also delayed the hysteresis. C211 now sits between R210 and R211, and each threshold gives one clean edge.

Fault cases:

- **MOSFET shorted, battery connected.** {s7['shorts'][0][0]:.0f} A flows with a full battery and {s7['shorts'][1][0]:.0f} A with a low one. F218 opens after about {s7['shorts'][0][1]:.1f} s and {s7['shorts'][1][1]:.0f} s (average curve). R202 takes at most {max(x[3] for x in s7['shorts'])/1e3:.1f} kJ, inside its overload limit: PASS. This PASS depends on the heat sink for R202 (still to be chosen) and on the spread of fuse F218's time-current behaviour. Neither has been bench tested.
- **MOSFET open, or F218 open.** Nothing limits the bus: FAIL, {s7['opened']:.0f} V calculated in the worst corner. Real parts would break first. Nothing on the rover reports this fault yet, so test the chopper before each run.

{hand(7)}

**Not proven.** The real circuit, the layout and its spikes, the inductance of R202, the fuse after many stops close together, the hot resistance of the MOSFET and the heat sink of R202. Bench test: a supply set to 24 V with a 2 A limit and a capacitor on the bus, raise it slowly and record both thresholds, the gate and the drain with a scope. Then repeat with short pulses at full current before the chopper is connected to the rover.

## Assumptions and inputs

DATASHEET = published by the maker (some values come through the Task 5 document). CALCULATED = arithmetic from other values. ASSUMED = not measured, may be wrong. Lists show the range or the values that were tried.

{assumptions}
"""
