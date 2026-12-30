# Connector BOM (Task 2a): board-to-board and harness connectors

Date: 2026-12-01; updated 2026-12-03 (no part number is marked EST any more; a P/N is either sourced or TBD). Companion to `TASK5_ROVER_PROTECTION.md` section 6 (families, mis-mate matrix 6.2) and section 7 (interface tables). Connector IDs, families and pin counts here must match those sections exactly.

**Change 2026-12-30:** J603 is JST PH 4, new J205 / J206 / J312, J215 and J217 contact ratings, F212 6 A. In the buy list add one Mini-Fit Jr. 2x3 set, one XH 2 pair and one PH 4 set, and remove one GH 4 end.

**Marking.** A P/N with a source tag was read from that source. **TBD** = not verified, do not order until checked (series-pattern guesses are TBD, never EST). **EST** is used only for costs and quantities. Costs are all **EST** (rough US distributor single-quantity prices, not quoted). Source list at the end.

Deutsch rule (6.1): `xx06-nS` = **plug, holds sockets**, used on the **source** side; `xx04-nP` = **receptacle, holds pins**, used on the load / far side [S32][S33][S34].

## 1. Per-connector table

| ID | Board / location | Family | Pins | Board-side P/N | Cable housing P/N | Terminal P/N + AWG | Wedgelock / seal / cavity plug | Crimp tool (official / low-cost) | Qty per rover | Unit cost EST |
|---|---|---|---|---|---|---|---|---|---|---|
| P200 / BT201 | Battery lead | Amass AS150U (forced) | 2 | — (battery has AS150U-F) | AS150U-M (TBD) | solder cup, 8 AWG (TBD) | — | soldering iron | 1 | $8 |
| J201 | PDP | Anderson PP75 2-pole | 2 | PP75 PCB contacts TBD [research file] | PP75 housings red/black TBD | PP75 contact for 8 AWG TBD | retention clip TBD | TBD / TBD | 1 pair | $12 |
| J202 / J250 (W19) | PDP lead / E-stop panel | Deutsch DT 6 | 6 | — (lead) | DT06-6S (PDP side) / DT04-6P (panel) — family per [S33], 6-way P/N TBD | DT size 16: socket 0462-201-16141 / pin 0460-202-16141, 16-20 AWG (TBD) | W6S / W6P wedges (TBD); sealing plug size 16 0413-217-1605 (TBD) for spares | HDT-48-00 (TBD) / generic Deutsch solid-contact crimper (TBD) | 1 pair | $10 |
| J203 / K201 pigtail (W20) | PDP / contactor | Molex Mini-Fit Jr. 2x3 | 6-position, 4 used (both sides) | 39-28-1063 [S19] | 5557-series 6-position (P/N TBD) | 5556 female terminal [S19]; 18-24 AWG P/N TBD | — (empty cavities left open; polarized) | Molex 5556 hand tool TBD / low-cost open-barrel crimper (TBD) | 1 pair | $4 |
| J205 / K202 pigtail (W56) | PDP / contactor K202 | Molex Mini-Fit Jr. 2x3 | 6-position, 4 used (both sides) | 39-28-1063 [S19] | as J203 | as J203 | as J203 | as J203 | 1 pair | $4 |
| J204 / J310 (W21) | PDP / Compute | JST XH 2 | 2 | B2B-XH-A [S20b] | XHP-2 [S20b] | SXH-001T-P0.6, 28-22 AWG [S20b] | — | JST applicator APLMK SXH001-06 (machine) [S20b] / low-cost ratchet for 2.5 mm open barrel (TBD) | 2 | $0.5 |
| J206 / J312 (W57) | PDP / Compute | JST XH 2 | 2 | B2B-XH-A [S20b] | XHP-2 [S20b] | SXH-001T-P0.6, 28-22 AWG [S20b] | — | as J204 | 2 | $0.5 |
| J211, J212, J213 (W22-W24) | PDP | Anderson PP45 2-pole (drive feeds only, 6.2 row 3) | 2 | PP45 PCB contact TBD [research file] | PP15/45 housings red/black (1327 / 1327G6, TBD) | 45 A contact for 12 AWG TBD | retention clip TBD | Anderson tool TBD / TBD | 3 pairs | $5 |
| J214 (W34) | PDP | **Screw terminal / lug** (was PP45, 6.2 C7) | 2 | TBD | — (not pluggable) | 12 AWG ferrule / ring lug TBD | — | ferrule crimper (TBD) | 1 | $2 |
| J215 (W36) | PDP | Molex Mini-Fit Jr. 2x2 (F212 6 A, contact 8 A, Molex PS-5556-001 rev H1) | 4-position, 2 used | 39-28-1043 [S35] (checked) | 5557-series 4-position (P/N TBD) | 39-00-0077, 16 AWG brass | — | as J203 | 1 pair | $3 |
| J216 (W2) | PDP | Molex Micro-Fit 3.0 **2x2** (19 V, 6.2 C11) | 4-position, 2 used | TBD (43045-0400 series, not verified) | TBD (43025-0400, not verified) | 43030-0038, 18 AWG [S36] | — | **63828-0200** [S36] / low-cost 3.0 mm open-barrel ratchet (TBD) | 1 | $2 |
| J320 | Jetson (forced) | 5.5 x 2.5 mm barrel plug | 2 | on carrier [S23] | barrel plug, 18 AWG pigtail (TBD) | solder | — | soldering iron | 1 | $2 |
| J217 / Comms J1 (W1) | PDP / Comms | Micro-Fit 3.0 2x3 (6.5 A per contact with all six powered, Molex PS-43045) | 6 | header TBD (dual-row vertical) | 43025-0600 [S18] | 43030-0038, 18 AWG [S36] | — | 63828-0200 [S36] / as J216 | 2 ends | $2.5 |
| J218 / J304 (W3) | PDP / Compute | Micro-Fit 3.0 1x3 | 3 | TBD | TBD | 43030-0038, 18 AWG | pin 3 empty (key) | as J216 | 2 ends | $2 |
| J219 / J701 (W35 inside segments) | PDP / Science | Micro-Fit 3.0 1x2 (12 V 5 A class) | 2 | 43650-0215 [S18] | TBD | 43030-0038, 18 AWG | — | as J216 | 2 ends | $2 |
| J220 (W46) | PDP | Micro-Fit 3.0 **2x4** (12 V 2 A class, 6.2 C11) | 8-position, 2 used | TBD | TBD | 43030-0038, 18 AWG | empty cavities | as J216 | 1 | $2 |
| Comms J5 (W12) | Comms | Micro-Fit 3.0 1x2 (12 V 5 A class) | 2 | 43650-0215 [S18] | TBD | 43030-0038, 18 AWG | — | as J216 | 1 | $2 |
| Comms J2, J3 (W54, W55) | Comms | Micro-Fit 3.0 **2x4** (12 V 2 A class, 6.2 C11) | 8-position, 2 used | TBD | TBD | 43030-0038, 18 AWG | empty cavities | as J216 | 2 | $2 |
| Comms J4 (W11) | Comms | Micro-Fit 3.0 1x4 | 4 | TBD | TBD | 43030-0038, 18 AWG | — | as J216 | 1 | $2 |
| Comms J7 (W14) | Comms | Micro-Fit 3.0 1x3 | 3 | TBD | TBD | 43030-0038, 18 AWG | pin 3 empty | as J216 | 1 | $2 |
| Comms J6 (W13) | Comms | JST XH 4 | 4 | B4B-XH-A [S20b] | XHP-4 [S20b] | SXH-001T-P0.6, 28-22 AWG [S20b] | — | as J204 | 1 | $0.5 |
| Comms J8 (W15) | Comms | JST XH 5 | 5 | B5B-XH-A [S20b] | XHP-5 [S20b] | SXH-001T-P0.6 | — | as J204 | 1 | $0.5 |
| Comms J9 (W5 Comms end) | Comms | **JST PH 6** (was XH 6, 6.2 C9) | 6 | TBD | TBD | TBD (PH terminal, 24 AWG range TBD) | — | TBD | 1 | $1 |
| J301 (W5 Jetson end) | Jetson header (on the module) | Dupont 2.54 mm | **40-position header, 6 used** | Jetson 2x20 header [S3] | **2x5 Dupont housing on pins 1-10 + 1x1 on pin 29** (P/Ns TBD, 6.2 C12) | Dupont female (TBD) | — | Dupont crimper (TBD) | 1 | $1 |
| Comms J10 / J303 (W6) | Comms / Compute | JST XH 6 (only XH 6 pair, 6.2 row 18) | 6 | B6B-XH-A [S20b] | XHP-6 [S20b] | SXH-001T-P0.6 | — | as J204 | 2 ends | $0.5 |
| J302 / J602 (W7 inside segments) | Compute / Arm | JST XH 3 | 3 | B3B-XH-A [S20b] | XHP-3 [S20b] | SXH-001T-P0.6, 22 AWG | — | as J204 | 2 ends | $0.5 |
| J311 / J702 (W37 inside segments) | Compute / Science | JST XH 3 | 3 | B3B-XH-A [S20b] | XHP-3 [S20b] | SXH-001T-P0.6, 22 AWG | — | as J204 | 2 ends | $0.5 |
| J305, J306, J307 (W31-W33) | Compute | JST XH 7 (pin 1 GND) | 7 | B7B-XH-A [S20b] | XHP-7 [S20b] | SXH-001T-P0.6, 24 AWG | pin 7 NC | as J204 | 3 | $0.6 |
| J4n4 / J4n5 | MDDS30 (forced) | Grove 4 | 4 | on module [S8] | Grove cable included with the driver [S8] | — | — | — | 6 (3 drivers x 2) | $0 (included) |
| J308 / J804 (W38), J309 / J814 (W39) | Compute / encoder boards | JST XH 10 | 10 | B10B-XH-A [S20b] | XHP-10 [S20b] | SXH-001T-P0.6, 24 AWG | — | as J204 | 4 ends | $0.8 |
| J801-J803, J811-J813 (W40-W45 inside segments) | Encoder boards | JST GH 4 today; **GH 5 proposed on the re-spin** (6.2 C10) | 4 (5 if C10) | SM04B-GHS-TB [S28] (SMD); GH 5 header TBD | GHR-04V-S [research file]; GH 5 housing TBD | SSHL-002T-P0.2, **30-26 AWG** [S39] (use 26 AWG) | — | JST GH tool TBD / pre-crimped GH leads (TBD) | 6 | $0.5 |
| ODrive J16, J17 (W53a-f) | Arm board / ODrive (forced) | JST GH 4 | 4 | SM04B-GHS-TB [research file] (SMD) | GHR-04V-S [research file] | SSHL-002T-P0.2, 26 AWG [research file] | — | as J801 | 11 ends | $0.5 |
| J603 (W53a arm end) | Arm board | **JST PH 4** (was GH 4) | 4, 3 used | B4B-PH-K-S | PHR-4 | SPH-002T-P0.5S, 26 AWG fit TBD | pin 4 empty | JST PH tool TBD | 1 | $0.5 |
| J601 (W34 arm end) | Arm board | **Screw terminal** (was PP45, 6.2 C7) | 2 | TBD | — (not pluggable) | 12 AWG ferrule TBD | — | ferrule crimper (TBD) | 1 | $2 |
| J611-J616 (W47-W52) | Arm board | **Screw terminal** (was PP45, 6.2 C8) | 2 | TBD | — (not pluggable) | 16 AWG ferrule TBD | — | ferrule crimper (TBD) | 6 | $2 |
| J703 (Science sensors) | Science | JST XH (7.6) | TBD (sensors not chosen [S29]) | TBD | TBD | SXH-001T-P0.6 [S20b] | — | as J204 | not ordered until defined | — |
| J704 (Science actuator control) | Science | JST XH (7.6) | TBD | TBD | TBD | SXH-001T-P0.6 [S20b] | — | as J204 | not ordered until defined | — |
| J706 (Science debug, new proposal) | Science | 2.54 mm header (7.6) | TBD | TBD | — (bench only) | — | — | — | not ordered until defined | — |
| J321 / J322 (W4) | Compute: Teensy micro-USB / Jetson USB-A | **Whole off-the-shelf USB cable** (micro-B to A) | — | on modules | — (bought as a cable) | — | — | — | 1 cable | $5 |
| J4n1, J4n2, J4n3 | MDDS30 (forced) | screw terminal | 2 each | on module [S8] | — | 12 / 14 AWG ferrules (TBD) | — | ferrule crimper (TBD) | 9 | $0.2 |
| X25-X30 (W25-W30) | Bay wall | Deutsch DTP 4 | 4 (2 used; 6 pairs on the rover + 1 spare, buy list) | — | DTP06-4S plug, driver side [S32] / DTP04-4P receptacle, motor side (TBD) | DTP size 12: socket 0462-203-12141 / pin 0460-204-12141, 12-14 AWG (TBD) | WP-4S / WP-4P wedges (TBD); size-12 sealing plug 114017 (TBD) x2 per housing | HDT-48-00 (TBD) / generic Deutsch solid-contact crimper (TBD) | 6 pairs | $9 |
| X34 (W34) | Bay wall | Deutsch DTP 2 | 2 | — | DTP06-2S (PDP side) / DTP04-2P (arm side) (TBD) | as X25 | WP-2S / WP-2P (TBD) | as X25 | 1 pair | $7 |
| X36 (W36) | Bay wall | Deutsch DT 3 | 3 (2 used) | — | DT06-3S PDP side [S33] / DT04-3P actuator side (TBD) | DT size 16: socket 0462-201-16141 / pin 0460-202-16141, 16-20 AWG (TBD) | W3S / W3P (TBD); size-16 sealing plug 0413-217-1605 (TBD) | as J202 | 1 pair | $6 |
| X35 (W35) | Bay wall | Deutsch DT 2 | 2 | — | DT06-2S PDP side / DT04-2P science side (TBD) | as X36 (18 AWG) | W2S / W2P (TBD) | as J202 | 1 pair | $5 |
| X12 (W12) | Bay wall | Deutsch DT 2 | 2 | — | DT06-2S Comms side / DT04-2P LiDAR side (TBD) | as X36 (18 AWG) | W2S / W2P (TBD) | as J202 | 1 pair | $5 |
| X11 (W11) | Bay wall | Deutsch DT 4 | 4 | — | DT06-4S Comms side / DT04-4P LED side (TBD) | as X36 (18 AWG) | W4S / W4P (TBD) | as J202 | 1 pair | $6 |
| X7 (W7), X37 (W37) | Bay wall | Deutsch DTM 3 | 3 | — | DTM06-3S Compute side / DTM04-3P module side (TBD) | DTM size 20: socket 0462-201-20141 / pin 0460-202-20141, 20-24 AWG (TBD) | WM-3S / WM-3P (TBD) | HDT-48-00 (TBD) / as X25 | 2 pairs | $5 |
| X40-X45 (W40-W45) | Bay wall | Deutsch DTM 4 | 4 | — | DTM06-4S encoder-board side [S34] / DTM04-4P AMT103 side (TBD) | as X7, 22 AWG pigtail (5.1) | WM-4S / WM-4P (TBD) | as X7 | 6 pairs | $6 |

**ID count re-checked 2026-12-03: see the end of this section.** Earlier note (2026-12-01): 83 connector IDs (ranges such as J211-J213 and X40-X45 expanded) appear in this BOM, and every one also appears in TASK5 section 7; every ID in section 13 is in this BOM except J705 (deleted). Section 7 IDs not listed here on their own rows: J411-J435 (= J4n1-J4n5 for n = 1-3, listed as J4n1-J4n5), J321/J322 (USB cables, off-the-shelf) and J705 (deleted). J703, J704 and J706 (Science sensors, actuator control, debug) have TBD pin counts in 7.6, so they have no row here yet (family per 7.6: JST XH / 2.54 mm header) and are not ordered.

**ID count re-checked 2026-12-03 (script over this table vs TASK5 section 7 and section 13, ranges expanded, J4n1-J4n5 = J411-J435):** BOM **87** IDs, section 7 **88** IDs; the only section 7 ID not in this BOM is **J705** (deleted from the Science PCB, 7.6). Every section 13 ID is in this BOM except J705, which section 13 lists as removed. J703 / J704 / J706 now have TBD rows. J321 / J322 are one whole USB cable. Pin counts cross-checked for the changed rows: J301 40-position / 6 used, K201 6-position / 4 used, J216 2x2 / 2 used, J220 and Comms J2 / J3 2x4 / 2 used, J215 4-position / 2 used, J203 6-position / 4 used: BOM = section 7 = HARNESS_PIN_MAP.

## 2. Buy list (EST, one rover, ~20 % spares, no shipping)

| Family | What | Qty (incl. spares) | Total EST |
|---|---|---|---|
| Anderson Powerpole PP45 | J211-J213 only (C7 / C8): housings red + black, 45 A contacts (12 AWG), PCB contacts, retention clips — all P/Ns TBD | 6 cable housings + 6 PCB (3 pairs) + 2 spare pairs, ~16 contacts | $30 |
| Screw terminals (J214, J601, J611-J616) | PCB terminals for 12 / 16 AWG, P/Ns TBD | 8 + 1 spare | $15 |
| Battery / Jetson / module-forced | AS150U-M (TBD), 5.5 x 2.5 mm barrel plug (TBD), USB cable W4 | 1 each + 1 spare barrel | $20 |
| Anderson Powerpole PP75 | 1 PCB pair + 1 cable pair, 8 AWG contacts (TBD) | 2 pairs | $25 |
| Molex Micro-Fit 3.0 | headers 1x2 / 1x3 / 1x4 / 2x2 / 2x3 / 2x4, housings, 43030-0038 terminals | ~14 headers, ~16 housings, 100 terminals | $45 |
| Molex Mini-Fit Jr. | 39-28-1063 + 5557 6-pos housing (TBD), 39-28-1043 + 5557 4-pos housing (TBD), 5556 terminals | 2 + 2 sets, 20 terminals | $15 |
| JST XH | B2B/B3B/B4B/B5B/B6B/B7B/B10B-XH-A headers, matching XHP-n, SXH-001T-P0.6 | ~20 headers, ~22 housings, 200 terminals | $25 |
| JST PH 6 (Comms J9) + Dupont 2x5 / 1x1 (J301) | P/Ns TBD | 2 sets each | $5 |
| JST GH 4 | GHR-04V-S + SSHL-002T-P0.2 (or pre-crimped leads), SM04B-GHS-TB | 20 housings, 100 terminals, 8 headers | $20 |
| Deutsch DTP | DTP06-4S / DTP04-4P: **6 pairs on the rover (X25-X30) + 1 spare pair**; DTP06-2S / DTP04-2P: 1 pair (X34); wedges, size-12 contacts, sealing plugs | 7 pairs on the rover + 1 spare | $90 |
| Deutsch DT | DT 2 x2, DT 3 x1, DT 4 x1, DT 6 x1 pairs, wedges, size-16 contacts, sealing plugs | 5 pairs + spares | $50 |
| Deutsch DTM | DTM 3 x2, DTM 4 x6 pairs, wedges, size-20 contacts | 8 pairs + spares | $55 |
| AMT103 module-side cable | Same Sky CUI-435-1FT prebuilt AMT cable (5-position AMT end) [https://www.sameskydevices.com/product/resource/cui-435-1ft.pdf]; far end crimped into DTM04-4P (W40-W45). Alternative: AMP 3-640440-5 5-position housing + contacts (contact P/N TBD) | 6 on the rover + 1 spare | TBD (price not checked) |
| **Connectors total** | | | **~$395 EST** |

**Crimp tools needed (4 types)**

| Tool | Official | Low-cost option | Cost EST |
|---|---|---|---|
| Deutsch solid contacts size 12 / 16 / 20 (DTP, DT, DTM) | HDT-48-00 (TBD, verify on TE) | generic Deutsch solid-contact crimper (P/N TBD) | $350 / $40 |
| Anderson Powerpole 15/30/45 A (+ PP75 8 AWG) | Anderson tool TBD | ratchet Powerpole crimper (P/N TBD); PP75 contacts by hex crimper (TBD) | $250 / $45 |
| Molex Micro-Fit 3.0 (43030-0038, 18 AWG) | **63828-0200** [S36] | 3.0 mm open-barrel ratchet crimper (TBD) | $400 / $35 |
| Molex Mini-Fit Jr. (5556), JST XH (SXH), JST GH (SSHL) | Molex 5556 tool TBD; JST: applicator APLMK SXH001-06 only [S20b], GH tool TBD | one open-barrel ratchet with 2.5-4.2 mm dies (TBD); buy GH as pre-crimped leads | $35 |

## 3. Sources

- [S8] Cytron MDDS30 user manual (screw terminals, Grove): https://makermotor.com/content/cytron/pn00218-cyt14/MDDS30_User_Manual.pdf
- [S2] `TASK5_COMMS_NAVI_PROTECTION.md` (Micro-Fit 18 AWG terminal 0430300038, 8.5 A; RS-online PDF https://docs.rs-online.com/f973/A700000015226748.pdf)
- [S18] Molex Micro-Fit 3.0 header 43650-0215: https://www.molex.com/en-us/products/part-detail/0436500215 ; housing 43025-0600: https://www.molex.com/en-us/products/part-detail/43025-0600 ; (terminal 43030-0007 / tool 63819-0000 on that page are for a different terminal and are no longer used; see [S36]): https://www.molex.com/en-us/products/part-detail/430300007
- [S19] Molex Mini-Fit Jr. 39-28-1063: https://www.molex.com/en-us/products/part-detail/0039281063 ; drawing (5557 housing, 5566 header, 5556 terminal; not for parallel current sharing): https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/555/5557/039014050_sd.pdf
- [S20b] JST XH datasheet: https://www.jst-mfg.com/product/pdf/eng/eXH.pdf
- [S36] Molex 43030-0038 (18 AWG Micro-Fit terminal) and its hand tool 63828-0200: https://www.molex.com/en-us/products/part-detail/0430300038
- [S39] JST GH datasheet (SSHL-002T-P0.2 = 30-26 AWG): https://www.jst-mfg.com/product/pdf/eng/eGH.pdf#page=2
- [S3] Compute/Logic notes (Jetson 40-pin header), via TASK5 section 16
- [S23] NVIDIA Jetson Orin Nano carrier spec (DC jack), via TASK5 section 16
- [S28] Encoder board GH connectors, via TASK5 section 16
- [S32] TE DTP06-4S: https://www.te.com/en/product-DTP06-4S.html (plug, sockets, size 12, 25 A)
- [S33] TE DT06-3S: https://www.te.com/en/product-DT06-3S.html (plug, sockets, size 16, 13 A)
- [S34] TE DTM06-4S: https://www.te.com/en/product-DTM06-4S.html (plug, sockets, size 20, 7.5 A)
- [S35] Molex 39-28-1043: https://www.molex.com/en-us/products/part-detail/0039281043 (checked 2026-11-30: 4-position vertical through-hole)
- [research file] own notes, not in this repo (Powerpole ranges; GH GHR-04V-S, SSHL-002T-P0.2, 30-26 AWG; Anderson product lines https://www.andersonpower.com/product-lines/powerpole/)
- TE Deutsch catalog (contacts, wedges, sealing plugs, tools; not re-read, hence TBD): https://www.te.com/content/dam/te-com/documents/channel/global/ts-ict-tccat-01-catalog.pdf#page=118
