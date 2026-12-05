# Rebuild notes: PDP, Sci_Package and Wheel_Encoders sheets

Date: 2026-11-30. These three sheets used to be placeholders. Each one now holds a teammate's circuit so the Integration project has everyone's work in one place. Robo_Arm and Drivetrain were left out on purpose. Comms_Navi, Compute_Logic, Drivetrain and Robo_Arm were not touched.

The rule was **copy the circuit, don't fix it**. Teammates' design errors are still in the circuits. Each one has a red `REVIEW:` text note on the sheet next to it, and they are all listed below.

Sources (read-only snapshots):

- `T` = `_drive_snapshot/team_repo_readonly/2027_URC_PowerDist_Schematics` (team GitHub `Paul-ECE/2027-UH-URC-Power`, shallow clone at commit `3512f8c`, 2026-11-13)
- `D` = `_drive_snapshot/2026-11-30/_2.2.3.2_Power_Architecture` (team Google Drive, downloaded 2026-11-30)

## Acceptance results

| Check | PDP | Sci_Package | Wheel_Encoders |
|---|---|---|---|
| Loads as a child of `URC2027_Integration.kicad_sch` (kicad-cli 10.0.6 ERC) | yes, no parse or missing-symbol errors | yes | yes |
| ERC on the whole project: errors / warnings on this sheet | 7 / 30 | 0 / 68 | 1 / 2 |
| Netlist: source vs copy | **MATCH**: 22 parts, 31 nets, 60 pin-nodes | **MATCH**: 14 parts, 14 nets, 33 pin-nodes (see note) | 12 parts, 20 nets; every connection checked against the PNG |
| PDF | `exports/PDP_2026-11-30.pdf` | `exports/Sci_Package_2026-11-30.pdf` | `exports/Wheel_Encoders_2026-11-30.pdf` |

Whole project: 132 ERC messages (8 errors, 124 warnings). The untouched sheets have the same 24 `isolated_pin_label` warnings as before this work (Compute_Logic labels that wait for other sheets).

"Same netlist" means the same parts and values, and every pin is on a net with exactly the same set of pins, once references are mapped old → new. Only automatic net names (`Net-(U4-...)` → `Net-(U204-...)`) differ.

All three PDFs were rendered and checked by eye for overlapping text. The only overlaps left are in Kaden's original layout (see Sci_Package).

---

## 1. PDP (page 2)

- **Source:** `T/PDP.kicad_sch`. Last commit on 2026-11-13 by Paul-ECE ("Removed PDP_Drivetrain.sch after merge with PDP.sch"). Inside the file, the symbol instances belong to project `PDP_Drivetrain`.
- **Author guess:** Bryan (PDP owner). The Drive PDF's author field is "Brad Lu", which is probably a Windows account name. The symbol library path is `C:/Users/Black/...`.
- **Compared with `D/.../_2.2.3.2.6.2_Power Distribution Schematic/PDP_V1.pdf`:** that file was printed 2026-11-10 16:31 with Microsoft Print to PDF from KiCad 10.0.5, file `PDP_Drivetrain.kicad_sch`. The team-repo `PDP.kicad_sch` from 2026-11-13 is **newer**. I compared the two drawings by eye and found **no circuit differences**: same parts (BT1, F1–F13, U1, U2, U4–U7, D1, C1), same values, same labels (including the `5A_MAIN` typo) and the same wiring. The only differences are presentation: the file name (`PDP_Drivetrain` → `PDP`), the KiCad version (10.0.5 → 10.0.6), and the PDF is black and white so the coloured group boxes do not show. Neither version has a title block.

**Changes made (everything else is byte-for-byte Bryan's file):**

1. Added an instance entry `(project "URC2027_Integration" (path "/d6b31cca-…/2b5d9a12-…"))` to every symbol. The old `PDP_Drivetrain` entry is still there.
2. Re-annotated to the 2xx scheme (Reference property and new instance entry):

   | Old | New | Old | New | Old | New |
   |---|---|---|---|---|---|
   | BT1 | BT201 | F6 | F206 | U1 | U201 |
   | C1 | C201 | F7 | F207 | U2 | U202 |
   | D1 | D201 | F8 | F208 | U4 | U204 |
   | F1 | F201 | F9 | F209 | U5 | U205 |
   | F2 | F202 | F10 | F210 | U6 | U206 |
   | F3 | F203 | F11 | F211 | U7 | U207 |
   | F4 | F204 | F12 | F212 | #PWR01–04 | #PWR201–204 |
   | F5 | F205 | F13 | F213 | | |

3. Moved the U205 reference text 1.27 mm to the left. The longer name "U205" ran into the "EV200HRANA" value text. This is cosmetic only.
4. Added 5 red `REVIEW:` notes. The file was saved with LF line endings.

**REVIEW problems (each has a note on the sheet):**

1. **U201 (12 V DC-DC) polarity is reversed**, on both the input and the output. INPUT− is on `24V_MAIN` and INPUT+ is on GND. OUTPUT− feeds `12V_MAIN` and OUTPUT+ goes to `12V_GND`. (U202, the 5 V converter, is wired the right way round.)
2. **Net `5A_MAIN` should be `5V_MAIN`.** As drawn, F213 (3 A) is not connected to U202's 5 V output, so the Teensy, CAN and LED-ring branch gets no power.
3. **One 5 A fuse (F212) feeds Jetson + video encoder + PoE + LiDAR.** `JETSON+`, `VID_ENC_+`, `POE_+` and `LiDAR+` are all one net (ERC `multiple_net_names`). F213 (3 A) also feeds `Teensy4.1_+`, `CAN_TRAN_+` and `LED_RING_+` as one net.
4. **`12V_GND` and `5V_GND` are separate nets.** Nothing ties them to GND. Only Bryan's text note says they should be.
5. **No main power path that bypasses the precharge resistor.** On the TE EV200 terminal drawing, A1/A2 are the main contacts. In the REC V3.1 manual, U204 pin 5 (System+15) is the 15 Ω precharge output. As drawn, `24V_FUSED` reaches `24V_MAIN` only through U204 pin 5 → U205 A1 → A2. So when A1/A2 close, the load still sees the 15 Ω precharge resistor in series; there is no drawn path from `24V_FUSED` to `24V_MAIN` around it. (Coil+ comes from U206 (E-stop) OUT, Coil− goes to U204 Contactor_−.) This comes from Bryan's source sheet and was kept as is; the circuit was not changed. Sources: TE EV200 terminal drawing (https://www.te.com/content/dam/te-com/documents/aerospace-defense-and-marine/aerospace/global/hpg/5-1773450-5editable_section7.pdf#page=22), REC V3.1 manual (https://www.rec-bms.com/wp-content/uploads/2023/09/UserManualPrecharge_3_1_Timeset.pdf#page=5).

**To check (not marked on the sheet, because I'm not sure they are errors):**

- D201 SMAJ33A has a 33 V stand-off, below a full 8S LiPo (33.6 V). It is fine for 24 V lead-acid or LiFePO4. Confirm the battery chemistry.
- The main fuse F201 is 60 A. The branch fuses add up to 3 × 30 A + 6 × 15 A. Check the fuse coordination.
- `BLDC_1+` … `BLDC_6+` (6 × 15 A) sit beside `MDDS30_1..3+`, but the drivetrain uses brushed motors on the MDDS30s. What are the BLDC branches for?
- U207 is `DF52J12P215HQA` drawn as an IN/OUT block on the `24V_AUX` → U204 `_BMS_Input_GND` path. Confirm what this part is.
- ERC items carried over from the source: U205 AUX pins 5/6 unconnected (4 errors), Coil− (output) tied to U204 Contactor_− (power output) (1 error), U207 IN and U204 Supply+ power inputs not driven (2 errors), 6 warnings because the `PDPLib` library is not in our lib table (the symbols are embedded, so it still loads), and 2 warnings for the missing footprint library. The source had one more error (GND power input not driven). It is gone here because Comms_Navi has a PWR_FLAG on GND.

## 2. Sci_Package (page 7)

- **Source:** `D/.../_2.2.3.2.6.3 sci package schematic/URC_2027_Science_Rev5.kicad_sch` (Drive date Nov 13). The title block says 2026-10-28, rev "5 - DRAFT".
- **Author guess:** Kaden (Science owner). The file looks script-generated: KiCad 8 format `20231120`, one-line s-expressions, all symbols in a custom `SCI_DRAFT` library, and `.kicad_pro` is just `{}`.
- **Preview PDF check:** `URC_2027_Science_Rev5_Preview.pdf` is a block diagram, not a KiCad plot. Its content matches the `.kicad_sch`:
  - Same blocks: J1 12 V input, F1, U1 12→5 V, U2 5→3.3 V, J2 controller, J3 sensors, J4 actuator, J5 optional 24 V, TP1–TP6.
  - Same rails: 12 V → F1 → U1 → 5 V → U2 → 3.3 V. J3 gets 5 V, 3.3 V and GND. TP4 = GND, TP5 = control, TP6 = actuator.
  - The Preview has extra explanatory text that is not in the `.kicad_sch` (for example "From existing rover 12 V" and "Separate protected PDB feed").

**Changes made:**

1. Upgraded the file format to KiCad 10 with `kicad-cli sch upgrade`. Before and after netlists are identical.
2. Added a `URC2027_Integration` instance entry (path `/d6b31cca-…/27dd87ec-…`) to every symbol.
3. Re-annotated to the 7xx scheme: J1–J5 → J701–J705, F1 → F701, U1 → U701, U2 → U702, TP1–TP6 → TP701–TP706.
4. Added 3 red `REVIEW:` notes.

**Netlist note:** every Science symbol is `on_board no`, so a raw netlist has 0 components on both sides. To compare them, I set `on_board yes` on temporary copies of the source and of our copy (scratch only, not in the repo). Result: 14 parts, 14 nets, 33 pin-nodes, MATCH.

**REVIEW problems (each has a note on the sheet):**

1. **`12V_IN` is a local label**, so J701 is not connected to the PDP `12V_MAIN` rail. The PDP sheet also has no fused 12 V branch for Science.
2. **The sheet has no global labels.** **GND is a local label too**: its net is `/Sci_Package/GND`, not the rover GND. J702–J704 signals (`*_TBD`) and J705 `24V_FROM_PDB` are local only. The PDP has no 24 V branch for J705.
3. **Every symbol is `in_bom no` / `on_board no`**, so none of them reach the BOM or the PCB netlist.

ERC (0 errors / 68 warnings, the same as the source on its own): 47 off-grid endpoints, 14 `SCI_DRAFT` library not in our lib table (the symbols are embedded), and 7 isolated labels. Kaden's layout also has some labels drawn over pin numbers (`12V_PROTECTED`, `ACT_PWM_TBD`, `24V_FROM_PDB`). I left them as they are.

## 3. Wheel_Encoders (page 8): new sheet rebuilt from PNGs

- **Sources:** these are the only sources; there is no KiCad or EasyEDA file.
  - `D/.../_2.2.3.2.6.4_Wheel_Encoders/Wheel_Encoder_Schematic.png`, `Labels_BOM.png` and `Wheel_Encoder_PCB.png` (Drive date Nov 12)
  - `D/.../_2.2.3.2.5.7_Wheel_Encoder_Datasheets/amt10-v (2).pdf` (Same Sky / CUI AMT10, dated 09/12/2024)
- **Author:** unknown (owner TBD). Drawn in EasyEDA: "Wheel Encoder", Schematic1 / Board1, V1.0, A4. The EasyEDA title block says created 2025-12-28 and updated 2025-12-27; those dates are copied as written.
- **Style:** off-board parts are connectors. Encoder signals are local labels. The buffered signals going to the MCU connector are global labels `WENC_CH<n>_PIN<m>`. The EasyEDA reference is kept in the field `EasyEDA_Ref`.

**Parts (every BOM line is on the sheet, 12 parts):**

| EasyEDA (PNG/BOM) | KiCad ref | KiCad symbol | Value / MPN | Footprint (from BOM) | LCSC (BOM) |
|---|---|---|---|---|---|
| U1 | U801 | `Logic_LevelTranslator:SN74LVC245APW` | SN74LVC245APWRG3-J (TI) | `Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm` (BOM: TSSOP-20_L6.5-W4.4-P0.65) | C3755208 |
| R1–R6 | R801–R806 | `Device:R` | 10K | `Resistor_SMD:R_0603_1608Metric` (BOM: R0603) | – |
| C1 | C801 | `Device:C` | 100nF, CT4-0805-2F4-63V-0.1uF-S (TORCH) | none; BOM footprint CAP-TH_L4.5-W3.0-P5.00-D1.2 kept in field `EasyEDA_Footprint` (no exact KiCad match) | C110254 |
| CH1, CH2, CH3 | CH801, CH802, CH803 | `Connector_Generic_MountingPin:Conn_01x04_MountingPin` | SM04B-GHS-TB(LF)(SN) (JST) | `Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal` | C189895 |
| U2 | U802 | `Connector_Generic_MountingPin:Conn_01x08_MountingPin` | SM08B-GHS-TB(LF)(SN) (JST) | `Connector_JST:JST_GH_SM08B-GHS-TB_1x08-1MP_P1.25mm_Horizontal` | C265111 |

**Connections (source in brackets; "SCH" = Wheel_Encoder_Schematic.png, "PCB" = Wheel_Encoder_PCB.png):**

| Net on our sheet | Pins | Source |
|---|---|---|
| CH1_PIN1 | CH801.1, R801.1, U801.2 (A1) | SCH; resistor pad 1 from PCB |
| CH1_PIN2 | CH801.2, R802.1, U801.3 (A2) | SCH; resistor pad 1 from PCB |
| CH2_PIN1 | CH802.1, R803.1, U801.4 (A3) | SCH; resistor pad 1 from PCB |
| CH2_PIN2 | CH802.2, R804.1, U801.5 (A4) | SCH; resistor pad 1 from PCB |
| CH3_PIN1 | CH803.1, R805.1, U801.6 (A5) | SCH; resistor pad 1 from PCB |
| CH3_PIN2 | CH803.2, R806.1, U801.7 (A6) | SCH; resistor pad 1 from PCB |
| WENC_CH1_PIN1 … WENC_CH3_PIN2 | U801.18…13 (B1…B6) ↔ U802.8…3 | SCH |
| VCC | R801–R806 pin 2, CH80x.4, U801.1 (DIR), U801.20, C801.2, U802.2 | SCH; R/C pad 2 and U802.2 from PCB (VCC via next to pin 2) |
| GND | CH80x.3, U801.8, .9 (A7, A8), .10, .19 (OE#), C801.1, U802.1 | SCH; C801 pad 1 and U802.1 from PCB |
| no connect | U801.11, .12 (B8, B7); CH mounting pads (EasyEDA pins 5, 6); U802 mounting pads (EasyEDA pins 9, 10) | SCH (open pin ends) |

The resulting netlist was checked against this table pin by pin.

Pin numbers of R801–R806 and C801 (fix round 1, 2026-11-30): the first version had pin 1 and pin 2 of these seven parts the wrong way round compared with Wheel_Encoder_PCB.png. On the PCB, each 10K resistor has pad 1 on the encoder signal and pad 2 on VCC, and C801 has pad 1 on GND and pad 2 on VCC. The seven symbols were rotated 180° in place (same position, same wires), so pin 1 and pin 2 now match the PCB pads. The parts are not polarized, so the circuit does the same thing; only the pin numbers changed.

U801 pin numbers (DIR = 1, A1–A8 = 2–9, GND = 10, B8–B1 = 11–18, OE# = 19, VCC = 20) come from the SCH image. The KiCad `SN74LVC245APW` symbol uses the same numbers.

AMT10 facts used in the notes: datasheet p.1 (VDD 3.6–5.5 V, 5 V typical, 6 mA, CMOS outputs, 2 mA per channel) and p.4 (connector pins B / +5V / A / X / G; mating Molex 50-57-9405 for AMT102, AMP 3-640440-5 for AMT103). The p.4 table also lists a `T` pin, but it is model-specific: "UNUSED" on the AMT102 and "N/A" on the AMT103. It is not a pin we can use on either model, so the sheet note says this instead of listing `T (unused)` as a generic pin.

**REVIEW problems (notes on the sheet):**

1. **U801 has one supply (VCC), and DIR = VCC.** That makes it an A→B buffer, not a level shifter. The AMT10 needs VDD ≥ 3.6 V (p.1), so VCC is at least 3.6 V and the outputs on U802 are at VCC, not 3.3 V. Compute_Logic expects `ENCx_A/B_3V3`, and the Teensy 4.1 is a 3.3 V part.
2. **The board has 3 channels × 2 signals, but the rover has 6 wheel motors** (Compute_Logic has ENC1–ENC6). The AMT10 index output X is not wired.
3. **The supply ranges of the AMT10 and U801 barely meet** (added in fix round 1). The AMT10 needs VDD 3.6–5.5 V (CUI AMT10 datasheet p.1). The SN74LVC245A recommended VCC is 1.65–3.6 V (TI datasheet sec 7.3, https://www.ti.com/lit/ds/symlink/sn74lvc245a.pdf#page=5). Both run from the same VCC net, so the only voltage that suits both is exactly 3.6 V, with no room for supply tolerance. At 5 V (the AMT10 typical value) U801 would be above its recommended range. The VCC value, or a split supply / real level shifter, is TBD for the board owner. This problem is in the source PNG.

**ERC on this sheet:** 1 error and 2 warnings.

- The error is that VCC is not driven: nothing on this sheet or the PDP is named VCC, and the VCC source is TBD.
- The 2 warnings are U801 A7/A8 tied to GND. These pins are bidirectional, and GND is driven by the PWR_FLAG on Comms_Navi. This matches the PNG.

**TBDs (marked "TBD" on the sheet):**

- VCC voltage (not stated in the PNG). It must be 3.6–5.5 V for the AMT10, and at most 3.6 V for U801 (see REVIEW 3).
- Which of CH pin 1 / pin 2 is encoder A and which is B. TBD (unreadable in PNG).
- Which wheel each channel serves, and how `WENC_*` maps to Compute_Logic `ENCx_A/B_3V3` and to Teensy pins (not in the PNG).
- The encoder-to-board cable: the AMT10 uses a Molex/AMP 5-pin housing, the board uses JST GH 4-pin.
- Sheet owner.

## How the files were made (for repeatability)

- PDP and Sci: a script copied the source text and changed only the Reference values and instance blocks, then appended the notes.
- Wheel_Encoders: a script generated the sheet from the PNG reading, with the symbols embedded from the KiCad 10.0.6 libraries.
- Checks: `kicad-cli sch erc`, `kicad-cli sch export netlist --format kicadsexpr` and `kicad-cli sch export pdf --pages <n>` on `URC2027_Integration.kicad_sch`.
- All scratch work stayed outside the repo.
