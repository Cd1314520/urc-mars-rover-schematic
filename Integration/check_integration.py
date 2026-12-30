"""Check the Integration project: netlist export, cable pins, PDP power paths, ERC errors.

  python Integration/check_integration.py             exit 0 = all checks pass
  python Integration/check_integration.py --selftest  break a temp copy in several ways; exit 0 = every break was caught

Set KICAD_CLI if kicad-cli is not on PATH or in a usual folder.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = "URC2027_Integration.kicad_sch"

# ERC errors accepted. There were 8 on 2026-12-30 before the PDP protection change. The 7 on the
# PDP sheet are fixed. Left: VCC on Wheel_Encoders has no source yet. (type, uuids of the items)
BASELINE = Counter([
    ("power_pin_not_driven", ("35c29ed3-0c7b-4d4c-b6d0-1c90198b83b7",)),  # #PWR802
])

# Pin table from HARNESS_PIN_MAP.md section 2: row, end A, end B, net on the sheets.
# The map says +24V_DRVn; the sheets keep the existing PDP name MDDS30_n+.
# The map says GND for the CAN ground; the sheets use CAN_GND, joined to GND only at NT301 on Compute.
PINS = [
    *(("W1", f"J217.{p}", f"J1.{p}", net) for p, net in
      ((1, "+12V"), (2, "+12V"), (3, "+5V"), (4, "GND"), (5, "GND"), (6, "GND"))),
    ("W2", "J216.1", "J320.1", "+19V_JETSON"),
    ("W2", "J216.3", "J320.2", "GND"),
    ("W3", "J218.1", "J304.1", "+5V_LOGIC"),
    ("W3", "J218.2", "J304.2", "GND"),
    ("W17", "F201.2", "K201.1", "24V_FUSED"),
    ("W18", "K202.2", "J201.1", "24V_MAIN"),
    ("W58", "K201.2", "K202.1", "24V_K1_K2"),
    *(("W19", f"J202.{p}", f"S201.{p}", net) for p, net in
      ((1, "COIL_FEED"), (2, "COIL+"), (3, "REC_FEED"), (4, "REC_FEED_SW"))),
    *((cable, f"{plug}.{p}", f"{k}.{q}", net) for cable, plug, k, aux in
      (("W20", "J203", "K201", "K1_AUX"), ("W56", "J205", "K202", "K2_AUX"))
      for p, q, net in ((1, 3, "COIL+"), (2, 4, "COIL-"), (3, 5, "24V_AUX"), (4, 6, aux))),
    ("W21", "J204.1", "J310.1", "K_AUX"),
    ("W21", "J204.2", "J310.2", "GND"),
    ("W57", "J206.1", "J312.1", "K_AUX2"),
    ("W57", "J206.2", "J312.2", "GND"),
    ("W7", "J302.1", "J602.1", "CAN_H"),
    ("W7", "J302.2", "J602.2", "CAN_L"),
    ("W7", "J302.3", "J602.3", "CAN_GND"),
    ("W34", "J214.1", "J601.1", "+24V_ARM"),
    ("W34", "J214.2", "J601.2", "GND"),
    ("W53a", "J603.1", "U601.J16-2", "CAN_H"),
    ("W53a", "J603.2", "U601.J16-3", "CAN_L"),
    ("W53a", "J603.3", "U601.J16-4", "CAN_GND"),
    ("CAN ground tie", "NT301.1", "J302.3", "CAN_GND"),
    ("CAN ground tie", "NT301.2", "J601.2", "GND"),
]
NOT_CONNECTED = ["J202.5", "J202.6", "J203.5", "J203.6", "J205.5", "J205.6", "J216.2", "J216.4", "J218.3", "J304.3",
                 "J603.4", "U606.J17-2", "U606.J17-3", "U606.J17-4"]
for n in (1, 2, 3):
    comp, grove_pwm, grove_dir = f"J30{n + 4}", f"J4{n}4", f"J4{n}5"
    PINS += [
        (f"W{21 + n}", f"J21{n}.1", f"J4{n}1.1", f"MDDS30_{n}+"),
        (f"W{21 + n}", f"J21{n}.2", f"J4{n}1.2", "GND"),
        (f"W{30 + n}", f"{comp}.2", f"{grove_pwm}.1", f"DRV{n}_PWM1"),
        (f"W{30 + n}", f"{comp}.3", f"{grove_pwm}.2", f"DRV{n}_PWM2"),
        (f"W{30 + n}", f"{comp}.4", f"{grove_dir}.1", f"DRV{n}_DIR1"),
        (f"W{30 + n}", f"{comp}.5", f"{grove_dir}.2", f"DRV{n}_DIR2"),
        (f"W{30 + n}", f"{comp}.1", f"{grove_pwm}.4", "GND"),
        (f"W{30 + n}", f"{comp}.6", f"{grove_dir}.4", "GND"),
    ]
    NOT_CONNECTED += [f"{comp}.7", f"{grove_pwm}.3", f"{grove_dir}.3"]
    for side in (0, 1):  # motor cables: driver screw terminal -> wall connector -> motor
        m = 2 * n - 1 + side
        for pin, lead in (("1", "A"), ("2", "B")):
            PINS.append((f"W{24 + m}", f"J4{n}{2 + side}.{pin}", f"X{24 + m}.{pin}", f"/Drivetrain/M{m}_{lead}"))
            PINS.append((f"W{24 + m}", f"X{24 + m}.{pin}", f"M40{m}.{pin}", f"/Drivetrain/M{m}_{lead}"))
        NOT_CONNECTED += [f"X{24 + m}.3", f"X{24 + m}.4"]
for k in range(1, 7):
    # The map says GND for DC-; it is GND_ARM, behind the reverse-polarity FET.
    PINS.append((f"W{46 + k}", f"J61{k}.1", f"U60{k}.DC+", f"/Robo_Arm/+24V_OD{k}"))
    PINS.append((f"W{46 + k}", f"J61{k}.2", f"U60{k}.DC-", "/Robo_Arm/GND_ARM"))
    NOT_CONNECTED += [f"U60{k}.J16-1", f"U60{k}.J17-1"]
    if k < 6:
        for pin, net in ((2, "CAN_H"), (3, "CAN_L"), (4, "CAN_GND")):
            PINS.append((f"W53{'abcdef'[k]}", f"U60{k}.J17-{pin}", f"U60{k + 1}.J16-{pin}", net))

# Every pin allowed on the 24 V nets before the branch fuses (24V_CONV is behind F220). A load without its fuse shows up as an extra pin.
BUS = {
    "24V_FUSED": {"F201.2", "K201.1", "F217.1"},
    "24V_K1_K2": {"K201.2", "K202.1"},
    "24V_MAIN": {"K202.2", "U204.5", "J201.1", "C201.1", "D201.1", "R201.1",
                 "F202.1", "F203.1", "F204.1", "F205.1", "F206.1", "F212.1", "F218.1", "F220.1"},
    "24V_CONV": {"K203.14", "F213.1", "F214.1", "F219.1"},
}
# Brake chopper: power part, then supply, reference, divider, comparator, driver, gate. All of it hangs on F218.2.
CHOPPER = [("R202.2", "Q202.D"), ("D208.1", "R202.2"), ("D208.3", "R202.2"), ("D208.2", "R202.1"), ("C208.1", "R202.1"), ("R218.1", "R202.2"),
           ("R209.1", "F218.2"), ("R209.2", "D207.1"), ("R209.2", "U208.8"), ("R209.2", "U210.3"), ("R209.2", "R214.1"), ("R209.2", "R215.1"),
           ("R214.2", "U209.1"), ("U209.1", "U208.2"), ("R210.1", "F218.2"), ("R210.2", "R211.1"), ("R210.2", "C211.1"),
           ("R211.2", "R212.1"), ("R211.2", "U208.3"), ("R213.1", "U208.3"), ("R213.2", "U208.1"), ("R215.2", "U208.1"),
           ("U208.1", "U210.2"), ("U210.6", "R216.1"), ("U210.5", "R217.1"), ("R216.2", "Q202.G"), ("R217.2", "Q202.G"), ("R219.1", "Q202.G")]
# Fuse output -> load pin
FUSED = [("F202.2", "K201.5"), ("F203.2", "J211.1"), ("F204.2", "J212.1"), ("F205.2", "J213.1"),
         ("F206.2", "J214.1"), ("F212.2", "J215.1"), ("F213.2", "U201.I1"), ("F214.2", "U202.I1"),
         ("F219.2", "U203.IN+"), ("F220.2", "K203.13"), ("F217.2", "S201.3"), ("F218.2", "R202.1"),
         *CHOPPER, ("F207.2", "J216.1"), ("F208.2", "J217.1"), ("F209.2", "J217.3"),
         ("F210.2", "J218.1"), ("F211.2", "J219.1"), ("F215.2", "J220.1"),
         ("S201.4", "U204.3"), ("S201.4", "U204.4"),
         ("U201.O2", "F208.1"), ("U202.O2", "F209.1"), ("U203.OUT+", "F207.1")]
ON_GND = ["BT201.2", "U204.8", "Q202.S", "R212.2", "D207.2", "U209.2", "U208.4", "U210.4", "R219.2", "C208.2", "C209.2", "C211.2", "U201.I2", "U201.O1", "U202.I2", "U202.O1", "U203.IN-", "U203.OUT-"]
# Separate conducting paths inside a part. Any other part is taken as one conductor (worst case).
POLES = {"K201": ("1 2", "3 4", "5 6"), "K202": ("1 2", "3 4", "5 6"), "S201": ("1 2", "3 4"),
         "K203": ("A1 A2", "13 14", "23 24")}


def find_cli():
    for c in (os.environ.get("KICAD_CLI"), shutil.which("kicad-cli"),
              *(rf"{d}:\{p}\bin\kicad-cli.exe" for d in "CDEF" for p in (r"Program Files\KiCad\10.0", "KiCad"))):
        if c and Path(c).is_file():
            return c
    sys.exit("FAIL: kicad-cli not found (set KICAD_CLI)")


def run(args, out, timeout):
    try:
        r = subprocess.run([find_cli(), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        sys.exit(f"FAIL: {' '.join(args[:3])} took more than {timeout} s")
    if r.returncode or not out.is_file():
        sys.exit(f"FAIL: {' '.join(args[:3])} returned {r.returncode}\n{r.stdout}{r.stderr}")


def netlist(folder, tmp):
    out = Path(tmp) / "netlist.net"
    out.unlink(missing_ok=True)
    run(["sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(out), str(folder / ROOT)], out, 300)
    nets = {}
    text = out.read_text(encoding="utf-8")
    for part in re.split(r'\(net\s+\(code', text[text.index("(nets"):])[1:]:
        name = re.search(r'\(name\s+"([^"]*)"', part).group(1)
        for ref, pin in re.findall(r'\(node\s+\(ref\s+"([^"]+)"\)\s+\(pin\s+"([^"]+)"\)', part):
            nets[f"{ref}.{pin}"] = name
    return nets


def pin_problems(nets):
    bad = []
    for row, a, b, want in PINS:
        got = nets.get(a), nets.get(b)
        if got != (want, want):
            bad.append(f"{row}: {a} is on {got[0]}, {b} is on {got[1]}, expected {want}")
    for pin in NOT_CONNECTED:
        if not (nets.get(pin) or "missing").startswith("unconnected-"):
            bad.append(f"{pin} must be unconnected, is on {nets.get(pin)}")
    return bad


def path_problems(nets):
    """Prove the battery path, the E-stop, the branch fuses and the chopper position."""
    parts, bad = {}, []
    for pin, net in nets.items():
        ref, num = pin.split(".", 1)
        parts.setdefault(ref, {})[num] = net
    links = []  # (name, nets joined by this part or contact)
    for ref, p in parts.items():
        if ref[0] not in "JX":  # connector pins are not joined inside the connector
            for pole in POLES.get(ref, (" ".join(p),)):
                links.append((f"{ref}:{pole.split()[0]}" if ref in POLES else ref,
                              {p.get(n) for n in pole.split()} - {"GND", None}))

    def reach(start, *opened):
        seen, grown = {start}, True
        while grown:
            grown = False
            for name, joined in links:
                if name not in opened and joined & seen and not joined <= seen:
                    seen |= joined
                    grown = True
        return seen

    def want(ok, text):
        if not ok:
            bad.append("path: " + text)

    batt, bus, k1, k2, nc1, nc2 = nets.get("BT201.1"), "24V_MAIN", "K201:1", "K202:1", "S201:1", "S201:3"
    want(bus in reach(batt, "U204"), "battery + does not reach 24V_MAIN through F201, K201 and K202")
    for part in ("F201", k1, k2):
        want(bus not in reach(batt, "U204", part), f"24V_MAIN is still fed with {part} open")
    want(bus in reach(batt, k1, k2), "the REC pre-charge path does not reach 24V_MAIN")
    for part in ("F201", "F217", nc2):
        want(bus not in reach(batt, k1, k2, part), f"pre-charge still feeds 24V_MAIN with {part} open")
    for part in (k1, k2):
        want(bus not in reach(batt, nc2, part), f"E-stop pressed, only {part} opens: 24V_MAIN is still fed")
    want(nets.get("U204.5") == bus, "REC SYSTEM+ (U204.5) is not on the load side")
    for k in ("K201.3", "K202.3"):
        want(nets.get(k) in reach(nets.get("U204.1"), "U204"), f"REC coil output does not reach {k}")
        want(nets.get(k) not in reach(nets.get("U204.1"), "U204", nc1), f"coil {k} is still fed with NC1 open")
    chop = nets.get("R202.1")
    want(chop in reach(bus, k1, k2, "U204"), "the chopper loses 24V_MAIN when the contactors open")
    want(chop not in reach(batt, k1, k2, "U204"), "the chopper is on the battery side of the contactors")
    supply = {pin for pin, n in nets.items() if n == nets.get("U210.3")}
    want({p.split(".")[0] for p in supply} <= {"R209", "D207", "C209", "C210", "R214", "R215", "U208", "U210"},
         f"the chopper supply has extra pins {sorted(supply)}")
    for net, allowed in BUS.items():
        got = {pin for pin, n in nets.items() if n == net}
        want(got == allowed, f"{net}: unfused or extra pins {sorted(got - allowed)}, missing {sorted(allowed - got)}")
    for a, b in FUSED:
        want(nets.get(a) and nets.get(a) == nets.get(b), f"{a} ({nets.get(a)}) is not joined to {b} ({nets.get(b)})")
    for pin in ON_GND:
        want(nets.get(pin) == "GND", f"{pin} is on {nets.get(pin)}, expected GND")
    return bad


# Self-test: one break of PDP_Protection or PDP at a time -> words that the check must report
LABEL = r'(\(global_label ")%s("\s+\(shape \w+\)\s+\(at %s )'
BREAKS = [
    ("K202 bypassed", "PDP_Protection", LABEL % ("24V_K1_K2", r"125\.73"), r"\g<1>24V_MAIN\2", "24V_MAIN is still fed with K202:1 open"),
    ("F201 bypassed", "PDP_Protection", LABEL % ("24V_FUSED", r"57\.15 34\.29"),
     r'\g<1>24V_FUSED" (shape passive) (at 25.4 40.64 180) (effects (font (size 1.27 1.27))) '
     r'(uuid "00000000-0000-4000-8000-000000000001"))\n\t\g<1>24V_FUSED\2', "with F201 open"),
    ("REC feed not cut by NC2", "PDP_Protection", LABEL % ("REC_FEED_SW", r"127"), r"\g<1>REC_FEED\2", "with S201:3 open"),
    ("REC output on the wrong side", "PDP_Protection", LABEL % ("24V_MAIN", r"208\.28 109\.22"), r"\g<1>24V_K1_K2\2", "REC SYSTEM+"),
    ("coil not cut by NC1", "PDP_Protection", LABEL % ("COIL_FEED", r"208\.28"), r"\g<1>COIL+\2", "with NC1 open"),
    ("arm branch without fuse", "PDP", LABEL % (r"\+24V_ARM", r"52\.07"), r"\g<1>24V_MAIN\2", "unfused or extra pins"),
    ("converter feed without fuse", "PDP_Protection", r"\(wire \(pts \(xy 151\.13 182\.88\) \(xy 167\.64 182\.88\)\)[^\n]*",
     '(global_label "24V_MAIN" (shape passive) (at 167.64 182.88 180) (effects (font (size 1.27 1.27))) '
     '(uuid "00000000-0000-4000-8000-000000000003"))', "unfused or extra pins ['K203.13']"),
    ("chopper filter back at the comparator pin", "PDP_Protection", r"\(wire \(pts \(xy 287\.02 184\.15\) \(xy 274\.32 184\.15\)\)",
     "(wire (pts (xy 287.02 191.77) (xy 274.32 184.15))", "R210.2"),
    ("chopper on the battery side", "PDP_Protection", r"\(wire \(pts \(xy 246\.38 40\.64\) \(xy 266\.7 40\.64\)\)[^\n]*",
     '(global_label "24V_FUSED" (shape passive) (at 266.7 40.64 180) (effects (font (size 1.27 1.27))) '
     '(uuid "00000000-0000-4000-8000-000000000002"))', "the chopper is on the battery side"),
]


def erc_errors(folder, tmp):
    out = Path(tmp) / "erc.json"
    run(["sch", "erc", "--severity-error", "--severity-warning", "--format", "json", "-o", str(out),
         str(folder / ROOT)], out, 600)
    errors, text, warnings = Counter(), {}, 0
    for sheet in json.loads(out.read_text(encoding="utf-8"))["sheets"]:
        for v in sheet["violations"]:
            if v["severity"] != "error":
                warnings += 1
                continue
            key = (v["type"], tuple(sorted(i["uuid"] for i in v["items"])))
            errors[key] += 1
            text[key] = f"{sheet['path']} {v['type']}: " + "; ".join(i["description"] for i in v["items"])
    return errors, text, warnings


def main():
    with tempfile.TemporaryDirectory() as tmp:
        if "--selftest" in sys.argv:
            copy = Path(tmp) / "Integration"
            shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("exports"))
            nets = netlist(copy, tmp)
            if pin_problems(nets) + path_problems(nets):
                sys.exit("FAIL: the unchanged copy already has problems")
            for what, name, find, new, expect in BREAKS:
                sheet = copy / f"{name}.kicad_sch"
                good = sheet.read_text(encoding="utf-8")
                broken, n = re.subn(find, new, good)
                if n != 1:
                    sys.exit(f"FAIL: self-test found {n} places for: {what}")
                sheet.write_text(broken, encoding="utf-8", newline="\n")
                hit = [b for b in path_problems(netlist(copy, tmp)) if expect in b]
                sheet.write_text(good, encoding="utf-8", newline="\n")
                if not hit:
                    sys.exit(f"FAIL: not detected: {what}")
                print(f"{what} -> {hit[0]}")
            sheet = copy / "Compute_Logic.kicad_sch"
            s = sheet.read_text(encoding="utf-8")
            # swap the two labels at J305 pins 2 and 3 only (x 320.04; the Teensy side keeps its labels)
            hits = {n: [m for m in re.finditer(rf'\(global_label "{n}"\s+\(shape \w+\)\s+\(at ([\d.]+)', s)
                        if abs(float(m.group(1)) - 320.04) < 15] for n in ("DRV1_PWM1", "DRV1_PWM2")}
            if any(len(h) != 1 for h in hits.values()):
                sys.exit("FAIL: self-test did not find the labels at J305")
            for m, new in sorted(((hits["DRV1_PWM1"][0], "DRV1_PWM2"), (hits["DRV1_PWM2"][0], "DRV1_PWM1")),
                                 key=lambda t: -t[0].start()):
                s = s[:m.start()] + re.sub(r"DRV1_PWM\d", new, m.group(0)) + s[m.end():]
            sheet.write_text(s, encoding="utf-8", newline="\n")
            # swap pins 1 and 2 of the DC motor symbol: W25-W30 are then reversed at the motor end only
            sheet = copy / "Drivetrain.kicad_sch"
            s = sheet.read_text(encoding="utf-8")
            start = s.index('(symbol "Motor:Motor_DC"')
            head, block = s[:start], s[start:]
            for old, new in (("1", "swap"), ("2", "1"), ("swap", "2")):
                block = block.replace(f'(number "{old}"', f'(number "{new}"', 1)
            sheet.write_text(head + block, encoding="utf-8", newline="\n")
            bad = pin_problems(netlist(copy, tmp))
            print("J305 pins 2 and 3 and both pins of M401-M406 swapped on a temp copy:", *bad, sep="\n  ")
            missed = {"W31", *(f"W{w}" for w in range(25, 31))} - {b.split(":")[0] for b in bad}
            if missed:
                sys.exit(f"FAIL: swap not detected on {sorted(missed)}")
            print("SELFTEST PASS: every break was detected")
            return
        nets = netlist(HERE, tmp)
        bad = pin_problems(nets)
        paths = path_problems(nets)
        print(f"netlist: {len(nets)} pins on {len(set(nets.values()))} nets; "
              f"{len(PINS)} cable pins and {len(NOT_CONNECTED)} open pins checked, {len(bad)} wrong")
        print(f"power paths: battery, E-stop, pre-charge, {len(BUS)} 24 V nets, {len(FUSED)} fuse and feed "
              f"joints, chopper: {len(paths)} wrong")
        bad += paths
        errors, text, warnings = erc_errors(HERE, tmp)
        new = errors - BASELINE
        print(f"ERC: {sum(errors.values())} errors, {warnings} warnings "
              f"(baseline {sum(BASELINE.values())}; 8 errors, 101 warnings before Drivetrain and Robo_Arm), {sum(new.values())} new errors")
        bad += [f"new ERC error {text[k]}" for k in new]
        if bad:
            sys.exit("FAIL\n  " + "\n  ".join(bad))
        print("PASS")


if __name__ == "__main__":
    main()
