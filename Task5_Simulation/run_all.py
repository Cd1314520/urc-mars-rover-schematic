"""Run the seven rover power simulations. See README.md.

python run_all.py            regenerate results/, plots/ and REPORT.md
python run_all.py --verify   run everything in a temp folder and compare with REPORT.md
"""
import argparse
import csv
import difflib
import json
import math
import re
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ngspice import NgSpice  # noqa: E402

RAW = json.loads((HERE / "params.json").read_text(encoding="utf-8"))
P = {k: v["value"] for k, v in RAW.items()}
FULL, NOM, LOW = P["V_full"], P["V_nom"], P["V_low"]
RB_LO, RB_HI = P["R_batt"]
R8, R12, R14 = P["R_8awg"], P["R_12awg"], P["R_14awg"]
C, L, ESR = P["C_bus"], P["L_loop"], P["ESR_bus"]
OPEN = 1e9          # resistance of "not connected"
SHORT = 10e-6       # resistance of "bridged"

spice = None
checks = []         # sim, quantity, spice, hand, tolerance %, error %, ok
table = []          # id, what, limit, key number, PASS/FAIL
R = {}              # numbers used by the report


def run(name, wanted, **params):
    return spice.run(HERE / "netlists" / (name + ".cir"), params, wanted)


def check(sim, what, got, hand, tol):
    err = abs(got - hand) / abs(hand) * 100
    checks.append([sim, what, f"{got:.5g}", f"{hand:.5g}", tol, f"{err:.2f}", "yes" if err <= tol else "NO"])


def verdict(id_, what, limit, key, ok):
    table.append([id_, what, limit, key, "PASS" if ok else "FAIL"])


def write_csv(out, name, header, rows):
    with open(out / "results" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows([[f"{x:.6g}" if isinstance(x, (float, np.floating)) else x for x in r] for r in rows])


def save(f, out, name, plt):
    f.savefig(out / "plots" / name, dpi=150, bbox_inches="tight")
    plt.close(f)


def converter_watts(i12, i5):
    """Input power of the 12 V and 5 V converters."""
    return i12 * 12 / P["eff"] + i5 * 5 / P["eff_5"]


def rlc_peak(dv, r, ind, cap):
    """Peak current of a series R-L-C circuit after a voltage step dv."""
    a = r / (2 * ind)
    w2 = 1 / (ind * cap)
    if a * a > w2:
        b = math.sqrt(a * a - w2)
        t = math.atanh(b / a) / b
        return dv / (ind * b) * math.exp(-a * t) * math.sinh(b * t)
    b = math.sqrt(w2 - a * a)
    t = math.atan2(b, a) / b
    return dv / (ind * b) * math.exp(-a * t) * math.sin(b * t)


def solve(f, lo, hi):
    """Bisection; f(lo) and f(hi) must have different signs."""
    s = f(lo) > 0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (f(mid) > 0) == s else (lo, mid)
    return (lo + hi) / 2


# ---------------------------------------------------------------- Sim 1
def sim1(out, plt):
    rows, direct = [], {}
    for rb in (RB_LO, RB_HI):
        d = run("sim1a_direct", ["time", "bus", "vbat#branch"], VB=FULL, RBAT=rb, RWIRE=R8, LLOOP=L, ESR=ESR, CBUS=C, RLEAK=P["R_leak"])
        pk = -d["vbat#branch"].min()
        check(1, f"direct peak current, R_batt {rb*1e3:.0f} mohm (A)", pk, rlc_peak(FULL, rb + R8 + ESR, L, C), 3)
        rows.append([f"direct, R_batt {rb*1e3:.0f} mohm", pk, "", "", "", "", FULL, pk])
        direct[rb] = (d["time"], -d["vbat#branch"], pk)
    p_conv = converter_watts(P["I_12_nom"] + min(P["I_fan"]), P["I_5_nom"])
    traces, res = {}, {}

    def pre(label, r, c, pw):
        d = run("sim1b_precharge", ["time", "bus", "vbat#branch"], VB=FULL, RBAT=RB_LO, RWIRE=R8, LLOOP=L, ESR=ESR,
                CBUS=c, RLEAK=P["R_leak"], RPRE=r, TDELAY=P["T_pre"], PCONV=pw, VUV=P["V_uv"])
        t, v, i = d["time"], d["bus"], -d["vbat#branch"]
        on = t < P["T_pre"]
        q = dict(peak=i[on].max(), energy=np.trapezoid(i[on]**2 * r, t[on]), vend=v[on][-1], inrush=i[~on].max())
        for f in (95, 99):
            hit = v[on] >= f / 100 * FULL
            q[f] = t[on][np.argmax(hit)] if hit.any() else math.nan
        q["step"] = FULL - q["vend"]
        rows.append([label, q["peak"], q[95], q[99], q["energy"], q["peak"]**2 * r, q["step"], q["inrush"]])
        traces[label] = (t[on], v[on])
        return q

    for r in P["R_pre"]:
        for c in (C, C * (1 + P["C_tol"])):
            lab = f"{r} ohm, {c*1e6:.0f} uF, loads off"
            q = res[r, c] = pre(lab, r, c, 0.0)
            # the leakage resistor forms a divider with the pre-charge resistor
            k = P["R_leak"] / (P["R_leak"] + r)
            tau = (r * k + RB_LO + R8 + ESR) * c
            check(1, lab + ": peak current (A)", q["peak"], FULL / r, 2)
            check(1, lab + ": time to 95 % (s)", q[95], tau * math.log(k / (k - 0.95)), 2)
            check(1, lab + ": time to 99 % (s)", q[99], tau * math.log(k / (k - 0.99)), 2)
            check(1, lab + ": resistor energy (J)", q["energy"], 0.5 * c * FULL**2, 2)
    lab = f"{P['R_pre'][0]} ohm, {C*1e6:.0f} uF, converters on"
    q = pre(lab, P["R_pre"][0], C, p_conv)
    v_hand = solve(lambda v: (FULL - v) / P["R_pre"][0] - p_conv / v / (1 + math.exp(-(v - P["V_uv"]) / 0.1)), 14, 20)
    check(1, lab + ": bus voltage where it stops (V)", q["vend"], v_hand, 1)
    check(1, lab + ": contactor inrush (A)", q["inrush"], rlc_peak(FULL - v_hand, RB_LO + R8 + ESR, L, C), 5)
    write_csv(out, "sim1_precharge.csv", ["case", "peak_A", "t95_s", "t99_s", "resistor_J", "resistor_peak_W",
                                           "step_at_contactor_V", "contactor_inrush_A"], rows)
    hot, slow = res[P["R_pre"][0], C], res[P["R_pre"][1], C * (1 + P["C_tol"])]
    pk_lo, pk_hi, imax, need = direct[RB_HI][2], direct[RB_LO][2], P["I_pre_max"], P["pre_min_frac"]
    lim = f">= {need*100:.0f} % of battery in {P['T_pre']:.0f} s"
    verdict("1a", "Contactor closed directly onto the empty bus", f"<= {imax:.0f} A", f"{pk_lo:.0f}-{pk_hi:.0f} A peak", pk_hi <= imax)
    verdict("1b", "Pre-charge resistor, bus loads off", f"<= {imax:.0f} A and {lim}",
            f"{hot['peak']:.2f} A peak, 99 % in {hot[99]:.2f}-{slow[99]:.2f} s", hot["peak"] <= imax and slow["vend"] >= need * FULL)
    frac = q["vend"] / FULL
    verdict("1c", "Pre-charge resistor, converters start early", lim, f"stops at {frac*100:.0f} %, then {q['inrush']:.0f} A inrush", frac >= need)
    R["s1"] = dict(lo=pk_lo, hi=pk_hi, hot=hot, slow=slow, stall=q, p_conv=p_conv, frac=frac, tested=slow["vend"] / FULL)

    f, (a, b) = plt.subplots(1, 2, figsize=(9, 3.4))
    for rb, (t, i, _) in direct.items():
        a.plot(t * 1e3, i, label=f"pack + leads {rb*1e3:.0f} mohm")
    a.axhline(imax, color="r", ls="--", label=f"limit {imax:.0f} A")
    a.set(xlabel="Time (ms)", ylabel="Battery current (A)", title="Closed directly", xlim=(0, 1.2))
    a.legend()
    for k in (f"{P['R_pre'][0]} ohm, {C*1e6:.0f} uF, loads off", f"{P['R_pre'][1]} ohm, {C*(1+P['C_tol'])*1e6:.0f} uF, loads off", lab):
        b.plot(*traces[k], label=k)
    b.axhline(need * FULL, color="r", ls="--", label="limit 80 % of battery")
    b.set(xlabel="Time (s)", ylabel="Bus voltage (V)", title="Through the pre-charge resistor", ylim=(0, 27))
    b.legend(loc="lower right", fontsize=8)
    save(f, out, "sim1_precharge.png", plt)


# ---------------------------------------------------------------- Sim 2
def sim2(out, plt):
    places = {"at F201": (1e-6, 1e-6), "at the PDP": (R8, 1e-6), "end of drive branch (12 AWG)": (R8, R12)}
    sweep = np.linspace(RB_LO, RB_HI, 13)
    rows, cur = [], {k: [] for k in places}
    for k, (r8, r12) in places.items():
        for rb in sweep:
            i = -run("sim2_short", ["vbat#branch"], VB=FULL, RBAT=rb, R8=r8, R12=r12, LLOOP=L)["vbat#branch"][-1]
            cur[k].append(i)
            rows.append([k, rb * 1e3, i, P["aic_mini"] / i, P["aic_klkd"] / i, P["aic_jjn"] / i])
        for j in (0, -1):
            check(2, f"short {k}, R_batt {sweep[j]*1e3:.0f} mohm (A)", cur[k][j], FULL / (sweep[j] + r8 + r12), 2)
    write_csv(out, "sim2_short_circuit.csv", ["place", "R_batt_mohm", "fault_A", "MINI297_margin_x", "KLKD_margin_x", "JJN80_margin_x"], rows)
    f201, pdp, end = [(min(v), max(v)) for v in cur.values()]
    text = {k: f"{r[0]/1e3:.2f}-{r[1]/1e3:.2f} kA" for k, r in (("f201", f201), ("pdp", pdp), ("end", end))}
    kilo = lambda n: f"<= {P[n]/1e3:.0f} kA"
    verdict("2a", "Main fuse JJN-80 at F201", kilo("aic_jjn"), text["f201"], f201[1] <= P["aic_jjn"])
    verdict("2b", "MINI 297 blade fuses on the 24 V bus", kilo("aic_mini"), text["pdp"], pdp[1] <= P["aic_mini"])
    verdict("2c", "KLKD branch fuses at the PDP (change)", kilo("aic_klkd"), text["pdp"], pdp[1] <= P["aic_klkd"])
    verdict("2d", "KLKD003 (F217) at the REC tap next to F201 (change)", kilo("aic_klkd"), text["f201"], f201[1] <= P["aic_klkd"])
    R["s2"] = dict(text=text, m_jjn=P["aic_jjn"] / f201[1], m_klkd=P["aic_klkd"] / pdp[1], m_217=P["aic_klkd"] / f201[1],
                   need=(FULL / P["aic_mini"] - R8) * 1e3)
    f, a = plt.subplots(figsize=(8, 3.6))
    for k in places:
        a.semilogy(sweep * 1e3, np.array(cur[k]) / 1e3, marker="o", ms=3, label="short " + k)
    for n, v, col in (("MINI 297", "aic_mini", "r"), ("KLKD", "aic_klkd", "darkorange"), ("JJN-80", "aic_jjn", "purple")):
        a.axhline(P[v] / 1e3, color=col, ls="--", label=f"{n} DC rating {P[v]/1e3:.0f} kA")
    a.set(xlabel="Pack + lead resistance (mohm)", ylabel="Fault current (kA)", ylim=(0.5, 30))
    a.set_yticks([0.5, 1, 2, 5, 10, 20], ["0.5", "1", "2", "5", "10", "20"])
    a.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
    save(f, out, "sim2_short_circuit.png", plt)


# ---------------------------------------------------------------- Sim 3
def sim3(out, plt):
    rs, tp, topen, tk = RB_LO + R8, 5.0, 5.0 + P["t_open"], P["T_pre"]
    p_conv = R["s1"]["p_conv"]
    rmot = NOM / (P["I_drive_nom"] + P["I_arm_nom"])
    rows, tr, res = [], {}, {}

    def drawn(label, press=None, **kw):
        d = run("sim3_as_drawn", ["time", "bus", "vbat#branch"], **{**dict(
            VB=FULL, RSRC=rs, RPRE=P["R_pre"][0], ISTBY=P["I_rec"], CBUS=C, RLEAK=P["R_leak"], TK=tk, TPOFF=tk, TOPEN=900, TSTOP=8), **kw})
        t, v, i = d["time"], d["bus"], -d["vbat#branch"]
        if press is None:
            rows.append([label, v.max(), "", i[-1], "", ""])
            return v.max(), i[-1]
        va, ia = np.interp(press + 0.1, t, v), np.interp(press + 0.1, t, i)
        rows.append([label, np.interp(press - 1e-3, t, v), va, ia, 0.0 if va < P["V_safe"] else "more than 3", i[t > press + 0.05].max()])
        return va, ia

    v0, i0 = drawn("a0 exactly as drawn, not pressed")
    vp, ip = drawn("a0 exactly as drawn, pressed after start", tp, TOPEN=topen)
    vq, iq = drawn("a0 exactly as drawn, pressed during pre-charge (0.3 s)", 0.3, TK=900, TOPEN=901)
    vf, if_ = drawn("a0 exactly as drawn, pre-charge transistor failed ON, pressed after start", tp, TPOFF=900, TOPEN=topen)
    for lab, x in (("not pressed", i0), ("pressed after start", ip), ("pressed in pre-charge", iq), ("transistor failed ON, pressed", if_)):
        check(3, f"a0 {lab}: only REC standby (A)", x, P["I_rec"], 2)
    # with the transistor failed ON the bus had charged through 15 ohm from TK to TOPEN and then only leaks
    check(3, "a0 transistor failed ON: bus 0.1 s after pressing (V)", vf,
          FULL * (1 - math.exp(-(topen - tk) / (P["R_pre"][0] * C))) * math.exp(-0.1 / (P["R_leak"] * C)), 2)

    base = dict(VB=FULL, RSRC=rs, RPRE=P["R_pre"][0], ISTBY=P["I_rec"], CBUS=C, RLEAK=P["R_leak"], RBLEED=OPEN, RMOT=rmot,
                PCONV=p_conv, VUV=P["V_uv"], TK=tk, TPOFF=tk, TOPEN=topen, TREL=1000, TNC2=1000,
                TLOAD=4.5, TMOFF=tp, RWELD1=OPEN, RK2=SHORT, TSTOP=10)
    never = dict(TK=900, TOPEN=901, TLOAD=900, TMOFF=901)    # contactor and loads never switch on

    def case(key, label, press=tp, **kw):
        d = run("sim3_estop", ["time", "bus", "vbat#branch"], **{**base, **kw})
        t, v, i = d["time"], d["bus"], -d["vbat#branch"]
        low = np.where((t > press) & (v < P["V_safe"]))[0]
        q = dict(i=np.interp(press + 0.1, t, i), t=t[low[0]] - press if len(low) else math.nan, later=i[t > press + 0.05].max(),
                 end=v[-1])
        rows.append([label, np.interp(press - 1e-3, t, v), np.interp(press + 0.1, t, v), q["i"], q["t"], q["later"]])
        tr[key], res[key] = (t - press, v, i), q

    case("a_run", "a coil cut only, pressed while driving")
    case("a_pre", "a coil cut only, pressed during pre-charge (0.3 s)", press=0.3, **never)
    case("a_flt", "a coil cut only, pre-charge transistor failed ON", TPOFF=900)
    case("a_rel", "a coil cut only, button released 3 s later", TREL=tp + 3)
    case("b", "b pre-charge path also cut, motors stopped", TNC2=tp, TSTOP=200)
    case("b_mot", "b pre-charge path also cut, motors keep drawing", TNC2=tp, TMOFF=900)
    case("b_pre", "b pre-charge path also cut, pressed during pre-charge (0.3 s)", press=0.3, TNC2=0.3, **never)
    case("b_bl", f"b with a {P['R_bleed']} ohm bleed resistor, motors stopped", TNC2=tp, RBLEED=P["R_bleed"], TSTOP=30)
    case("c", "c as b, K201 welded, motors keep drawing", TNC2=tp, RWELD1=SHORT, TMOFF=900)
    case("d", "d two contactors in series, K201 welded", TNC2=tp, RWELD1=SHORT, RK2=OPEN, TMOFF=900)
    write_csv(out, "sim3_estop.csv", ["case", "bus_before_V", "bus_V_0.1s_after", "battery_A_0.1s_after", "time_to_below_5V_s", "largest_battery_A_later"], rows)

    check(3, "a pressed while driving: only REC standby (A)", res["a_run"]["i"], P["I_rec"], 2)
    check(3, "a pressed in pre-charge: battery current after 0.1 s (A)", res["a_pre"]["i"],
          FULL / P["R_pre"][0] * math.exp(-0.4 / (P["R_pre"][0] * C)) + P["I_rec"], 5)
    check(3, "a transistor failed ON: battery current after 0.1 s (A)", res["a_flt"]["i"],
          (FULL - R["s1"]["stall"]["vend"]) / P["R_pre"][0] + P["I_rec"], 5)
    vc = solve(lambda v: (FULL - v) / rs - v / rmot - p_conv / v, 15, FULL)
    check(3, "c welded: battery current (A)", res["c"]["i"], (FULL - vc) / rs, 1)
    # fall time: constant power down to the converter stop voltage, then R-C discharge
    t1 = 0.5 * C * (FULL**2 - P["V_uv"]**2) / p_conv
    check(3, "b time to 5 V, no bleed (s)", res["b"]["t"], t1 + P["R_leak"] * C * math.log(P["V_uv"] / P["V_safe"]), 5)
    rp = 1 / (1 / P["R_leak"] + 1 / P["R_bleed"])
    check(3, "b time to 5 V, with bleed (s)", res["b_bl"]["t"], t1 + rp * C * math.log(P["V_uv"] / P["V_safe"]), 5)

    ok = lambda *ks: all(res[k]["i"] < P["I_off"] for k in ks)
    text = lambda *ks: "disconnected, below 1 uA" if max(res[k]["i"] for k in ks) < 1e-6 else f"{max(res[k]['i'] for k in ks):.1f} A still flows"
    zero = "0 A from battery"
    verdict("3-0", "PDP sheet exactly as drawn, normal run", f"bus >= {P['V_uv']} V", f"bus reaches {v0:.1f} V", v0 >= P["V_uv"])
    verdict("3-1", "PDP sheet exactly as drawn, E-stop pressed", zero, f"{max(ip, iq, if_)*1e3:.0f} mA still flows, bus {vp:.1f} V",
            max(ip, iq, if_) < P["I_off"])
    verdict("3a", "E-stop cuts the coil only (main path corrected)", zero,
            f"{res['a_run']['i']*1e3:.0f} mA driving, {res['a_pre']['i']*1e3:.0f} mA in pre-charge", ok("a_run", "a_pre"))
    verdict("3b", "Pre-charge path also cut (change)", zero, text("b", "b_mot", "b_pre"), ok("b", "b_mot", "b_pre"))
    verdict("3c", "As 3b, one contactor welded", zero, text("c"), ok("c"))
    verdict("3d", "Two contactors in series, one welded (change)", zero, text("d"), ok("d"))
    R["s3"] = dict(res=res, v0=v0, vp=vp, ip=ip, iq=iq, vf=vf, if_=if_, bleed_w=FULL**2 / P["R_bleed"])
    f, (a, b) = plt.subplots(1, 2, figsize=(9, 3.4))
    for k, lab in (("a_flt", "a, transistor failed on"), ("b_mot", "b, pre-charge cut"), ("c", "c, K201 welded"), ("d", "d, two contactors")):
        t, _, i = tr[k]
        m = (t > -0.05) & (t < 0.2)
        a.plot(t[m] * 1e3, np.maximum(i[m], 1e-4), label=lab, ls="--" if k == "d" else "-")
    a.axhline(P["I_off"], color="r", ls=":", label="limit 1 mA")
    a.set(yscale="log", xlabel="Time after pressing (ms)", ylabel="Battery current (A)", title="Battery current (drawn floor 0.1 mA)", ylim=(5e-5, 2e4))
    a.legend(fontsize=7, loc="upper right", ncol=2)
    for k, lab in (("b_mot", "motors keep drawing"), ("b", "motors stopped, no bleed"), ("b_bl", f"motors stopped, {P['R_bleed']} ohm bleed")):
        t, v, _ = tr[k]
        b.semilogx(t[t > 0], v[t > 0], label=lab)
    b.axhline(P["V_safe"], color="r", ls=":", label="limit 5 V")
    b.set(xlabel="Time after pressing (s)", ylabel="Bus voltage (V)", title="Case b: capacitor discharge", xlim=(1e-2, 200))
    b.legend(fontsize=7)
    save(f, out, "sim3_estop.png", plt)


# ---------------------------------------------------------------- Sim 4
def sim4(out, plt):
    sp, vmax, mass = P["speed"], max(P["speed"]), P["mass"]
    m_nom, m_hi, tb0, vlim = mass[1], mass[-1], P["t_brake"], min(P["V_mdds"], P["pst_in"][1], P["rsd_in"][1])    # weakest part on the bus
    ke = P["V_motor"] / vmax
    rm6 = {s: P["V_motor"] / s / 6 for s in P["I_stall"]}
    rows, tr, curves = [], {}, {}

    def power(m, v0, stall, tb):
        ib = m * v0 / (ke * tb)
        return ib, ke * v0 * ib, ib**2 * rm6[stall]        # current, braking power at the start, copper loss

    def brake(m, v0, stall=30, tb=tb0, rchop=OPEN, rbatt=OPEN, cap=C, von=P["chop_on"], voff=P["chop_off"], keep=None):
        ib, p0, loss = power(m, v0, stall, tb)
        d = run("sim4_regen", ["time", "bus"], VB=FULL, RBATT=rbatt, CBUS=cap, MASS=m, KE=ke, V0=v0, IB=ib, RM6=rm6[stall],
                RCHOP=rchop, VON=von, VOFF=voff, TSTOP=tb * 1.3)
        pk = d["bus"].max()
        rows.append([m, v0, stall, tb, "open" if rbatt == OPEN else "connected", "none" if rchop == OPEN else rchop, "" if rchop == OPEN else von, cap * 1e6, p0 - loss, pk])
        if keep:
            tr[keep] = (d["time"], d["bus"])
        return pk

    def hand_peak(m, v0, stall=30, tb=tb0, rchop=OPEN, cap=C, von=P["chop_on"], **_unused):
        """W = V^2 follows a linear equation. No chopper: energy balance. Chopper: always on above V_on."""
        _, p0, loss = power(m, v0, stall, tb)
        ts, on = tb * (1 - loss / p0), von**2
        w = lambda t: FULL**2 + 2 * ((p0 - loss) * t - p0 * t * t / (2 * tb)) / cap
        if rchop == OPEN or w(ts) <= on:
            return math.sqrt(w(ts))
        if on / rchop >= p0 - loss:
            return von             # the resistor takes more than the peak power
        t1, tau = solve(lambda t: w(t) - on, 0, ts), rchop * cap / 2
        part = lambda t: rchop * (p0 * (1 - t / tb) - loss + p0 * tau / tb)
        t = np.linspace(t1, ts, 20001)
        return math.sqrt((part(t) + (on - part(t1)) * np.exp(-(t - t1) / tau)).max())

    for m in mass:
        for name, kw in (("connected", dict(rbatt=RB_HI + R8)), ("open", {}), ("chopper", dict(rchop=P["R_chop"]))):
            curves[name, m] = [brake(m, v, **kw, keep=name if (m, v) == (m_nom, vmax) else None) for v in sp]
    for v in (sp[0], 1.0, vmax):
        check(4, f"battery open, no chopper, {m_nom} kg, {v} m/s: peak bus (V)", curves["open", m_nom][sp.index(v)], hand_peak(m_nom, v), 3)
    check(4, f"battery open, {P['R_chop']} ohm chopper, {m_nom} kg, {vmax} m/s: peak bus (V)", curves["chopper", m_nom][-1],
          hand_peak(m_nom, vmax, rchop=P["R_chop"]), 3)
    _, p0, loss = power(m_hi, vmax, 30, tb0)
    vh = solve(lambda v: v - FULL - (p0 - loss) / v * (RB_HI + R8), FULL, 40)
    check(4, f"battery connected, {m_hi} kg, {vmax} m/s: peak bus (V)", curves["connected", m_hi][-1], vh, 2)

    # worst corner: heaviest rover, top speed, lowest motor resistance, smallest capacitor, resistor and voltage setting at the high end
    hi_r, hi_v = 1 + P["R_chop_tol"], 1 + P["chop_v_tol"]
    worst = dict(stall=max(P["I_stall"]), cap=C * (1 - P["C_tol"]))
    r_min = min(P["R_chop_list"])
    v_30 = brake(m_hi, vmax, rchop=r_min * hi_r, von=P["chop_on"] * hi_v, voff=P["chop_off"] * hi_v, **worst)
    worst.update(von=P["chop_on_new"] * hi_v, voff=P["chop_off_new"] * hi_v)
    chop = {rc: brake(m_hi, vmax, rchop=rc * hi_r, **worst) for rc in P["R_chop_list"]}
    r_ok = next(rc for rc in P["R_chop_list"] if chop[rc] < vlim)
    r_next = P["R_chop_list"][P["R_chop_list"].index(r_ok) + 1]
    v_r = chop[r_ok]
    brake(m_nom, vmax, rchop=r_ok, von=P["chop_on_new"], voff=P["chop_off_new"], keep="fixed")
    check(4, f"worst corner, {r_ok} ohm + {P['R_chop_tol']*100:.0f} %, new turn-on: peak bus (V)", v_r, hand_peak(m_hi, vmax, rchop=r_ok * hi_r, **worst), 3)
    for tb in P["t_brake_list"]:
        v_t, t_ok = brake(m_hi, vmax, tb=tb, rchop=P["R_chop"] * hi_r, **worst), tb
        if v_t < vlim:
            break
    check(4, f"worst corner, {P['R_chop']} ohm + {P['R_chop_tol']*100:.0f} %, new turn-on, braking over {t_ok} s: peak bus (V)", v_t,
          hand_peak(m_hi, vmax, tb=t_ok, rchop=P["R_chop"] * hi_r, **worst), 3)
    write_csv(out, "sim4_regen.csv", ["mass_kg", "speed_m_s", "stall_A", "brake_time_s", "battery", "chopper_ohm", "chopper_on_V", "C_bus_uF",
                                       "peak_regen_W", "peak_bus_V"], rows)
    lim = f"< {vlim:.0f} V"
    conn = max(max(curves["connected", m]) for m in mass)
    op, ch = curves["open", m_nom][-1], curves["chopper", m_nom][-1]
    slow = [curves["open", m][0] for m in mass]
    verdict("4a", "Braking, battery connected", lim, f"{conn:.1f} V", conn < vlim)
    verdict("4b", f"Braking from {vmax} m/s after E-stop, no chopper", lim, f"{op:.0f} V calculated", op < vlim)
    verdict("4c", f"As 4b, {P['R_chop']} ohm chopper", lim, f"{ch:.1f} V", ch < vlim)
    on = f"on at {P['chop_on_new']:.0f} V"
    verdict("4d", f"As 4b, {r_min} ohm chopper, still on at {P['chop_on']:.0f} V", lim, f"{v_30:.1f} V in the worst corner", v_30 < vlim)
    verdict("4e", f"As 4b, {r_ok} ohm chopper, {on} (change)", lim, f"{v_r:.1f} V in the worst corner", v_r < vlim)
    verdict("4f", f"As 4b, {P['R_chop']} ohm, {on}, braking takes {t_ok} s (change)", lim, f"{v_t:.1f} V in the worst corner", v_t < vlim)
    verdict("4g", f"As 4b, speed limited to {sp[0]} m/s, no chopper", lim, f"{slow[0]:.1f}-{slow[-1]:.1f} V for {mass[0]}-{m_hi} kg", slow[-1] < vlim)
    _, p0, loss = power(m_hi, vmax, worst["stall"], tb0)
    good = [v for i, v in enumerate(sp) if all(curves["chopper", m][i] < vlim for m in mass)]
    R["s4"] = dict(r_next=r_next, v_next=chop[r_next], conn=conn, op=op, ch=ch, r_ok=r_ok, v_r=v_r, t_ok=t_ok, v_t=v_t, slow=slow, p_worst=p0 - loss, w47=vlim**2 / P["R_chop"],
                   i_chop=v_r / (r_ok * (2 - hi_r)), w_chop=v_r**2 / (r_ok * (2 - hi_r)), v_30=v_30, r_min=r_min, vlim=vlim, hand=hand_peak, power=power, ke_=ke, on_lo=P["chop_on_new"] * (2 - hi_v), ke=0.5 * m_hi * vmax**2, safe=max(good) if good else None)
    f, (a, b) = plt.subplots(1, 2, figsize=(9, 3.4))
    for k, lab in (("connected", "battery connected"), ("open", "battery open, no chopper"),
                   ("chopper", f"battery open, {P['R_chop']} ohm"), ("fixed", f"battery open, {r_ok} ohm, on at {P['chop_on_new']:.0f} V")):
        a.plot(*tr[k], label=lab, color="C4" if k == "fixed" else None)
    a.set(xlabel="Time (s)", ylabel="Bus voltage (V)", title=f"{m_nom} kg rover braking from {vmax} m/s", ylim=(20, 90))
    for m, st in zip(mass, (":", "-", "--")):
        b.plot(sp, curves["open", m], "C1" + st, label=f"no chopper, {m} kg")
        b.plot(sp, curves["chopper", m], "C2" + st, label=f"{P['R_chop']} ohm, {m} kg")
    b.set(xlabel="Speed at E-stop (m/s)", ylabel="Peak bus voltage (V)", title="Battery open", ylim=(20, 150))
    for x in (a, b):
        x.axhline(vlim, color="r", ls="--", label=f"19 V converter limit {vlim:.0f} V")
        x.axhline(P["V_mdds"], color="purple", ls=":", label=f"MDDS30 limit {P['V_mdds']:.0f} V")
        x.legend(fontsize=7)
    save(f, out, "sim4_regen.png", plt)


# ---------------------------------------------------------------- Sim 5
def sim5(out, plt):
    irun, fuse, r80 = P["I_run"], P["F_branch"], P["rule80"]
    d = run("sim5_branch", ["mot", "drv", "vbus#branch"], VB=NOM, R12=R12, R14=R14, I2=irun)
    i = np.arange(P["I_sweep"][0], P["I_sweep"][1] + 1, dtype=float)
    drop, feed = NOM - d["mot"], -d["vbus#branch"]
    loss, pct = NOM * feed - d["mot"] * i - d["drv"] * irun, drop / NOM * 100
    v_hand = lambda x: x * R14 + (x + irun) * R12
    at = lambda x: int(x - i[0])
    for x in (5, 30, 40):
        check(5, f"voltage drop at {x} A (V)", drop[at(x)], v_hand(x), 1)
        check(5, f"wire loss at {x} A (W)", loss[at(x)], (x + irun)**2 * R12 + x * x * R14, 1)
    write_csv(out, "sim5_drive_branch.csv",
              ["motor_A", "feed_A_other_motor_rated", "drop_V", "drop_pct", "wire_loss_W", "DTP_use_pct", "DTHD_use_pct",
               "fuse_use_pct_one_motor", "fuse_use_pct_both_motors", "wire_14AWG_use_pct", "MDDS30_channel_use_pct"],
              [[x, fe, dr, pc, lo, x / P["I_dtp"] * 100, x / P["I_dthd"] * 100, fe / fuse * 100, 2 * x / fuse * 100,
                x / P["amp_14"] * 100, x / P["I_ch"] * 100] for x, fe, dr, pc, lo in zip(i, feed, drop, pct, loss)])
    lim = dict(dtp=r80 * P["I_dtp"], dthd=r80 * P["I_dthd"], fuse=r80 * fuse - irun, fuse2=r80 * fuse / 2,
               opens=P["mini_135"] * fuse - irun, drop=i[pct <= P["drop_max"]].max())
    st, top = P["I_stall"][1], P["I_sweep"][1]
    d_rated = v_hand(irun) / NOM * 100
    verdict("5a", f"DTP 4 connector at the {st} A stall estimate", f"<= {lim['dtp']:.0f} A (80 %)", f"{st} A = {st/P['I_dtp']*100:.0f} % of rating", st <= lim["dtp"])
    verdict("5b", "DTHD size 8 connector, whole sweep (change)", f"<= {lim['dthd']:.0f} A (80 %)", f"{top} A = {top/P['I_dthd']*100:.0f} % of rating", top <= lim["dthd"])
    verdict("5c", "30 A branch fuse, both motors at rated current", "<= 80 %", f"{2*irun:.1f} A = {2*irun/fuse*100:.0f} %", 2 * irun <= r80 * fuse)
    verdict("5d", f"Voltage drop PDP to motor at {st} A stall", f"<= {P['drop_max']:.0f} % (own limit)", f"{pct[at(st)]:.1f} %", pct[at(st)] <= P["drop_max"])
    dn = NOM - run("sim5_branch", ["mot"], VB=NOM, R12=R12, R14=P["R_14_to_12"], I2=irun)["mot"]
    pn = dn[at(st)] / NOM * 100
    check(5, f"voltage drop at {st} A, 12 AWG motor lead (V)", dn[at(st)], st * P["R_14_to_12"] + (st + irun) * R12, 1)
    write_csv(out, "sim5_12awg_lead.csv", ["motor_A", "drop_V", "drop_pct"], [[x, y, y / NOM * 100] for x, y in zip(i, dn)])
    verdict("5e", "As 5d, 12 AWG motor lead (change)", f"<= {P['drop_max']:.0f} % (own limit)", f"{pn:.1f} %", pn <= P["drop_max"])
    R["s5"] = dict(i24=lim["dtp"] * P["V_motor"] / FULL, r_min=FULL / lim["dtp"], top=max(P["I_stall"]) * FULL / P["V_motor"], lim=lim, d_rated=d_rated, at={x: (drop[at(x)], pct[at(x)], loss[at(x)]) for x in P["I_stall"]})
    f, (a, b) = plt.subplots(1, 2, figsize=(9, 3.4))
    a.plot(i, pct, label="drop, PDP to motor")
    a.axhline(P["drop_max"], color="r", ls="--", label=f"limit {P['drop_max']:.0f} % (own limit)")
    a.set(xlabel="Motor current (A)", ylabel="Voltage drop (% of 22.2 V)", ylim=(0, 8))
    a.legend(fontsize=8)
    for lab, y in (("DTP contact (25 A)", i / P["I_dtp"]), ("DTHD contact (60 A)", i / P["I_dthd"]), ("30 A fuse, other motor at 6.7 A", feed / fuse),
                   ("14 AWG wire (35 A)", i / P["amp_14"])):
        b.plot(i, y * 100, label=lab)
    b.axhline(80, color="r", ls="--", label="80 % rule")
    b.set(xlabel="Motor current (A)", ylabel="Use of rating (%)", ylim=(0, 175))
    b.legend(fontsize=7)
    save(f, out, "sim5_drive_branch.png", plt)


# ---------------------------------------------------------------- Sim 6
def sim6(out, plt):
    fan_lo, fan_hi = P["I_fan"]
    pc = P["P_jetson"] / P["eff_19"] + converter_watts(P["I_12_peak"] + fan_hi, P["I_5_peak"])
    (vmin, vtop), iarm = P["pst_in"], P["I_arm_peak"]
    rows, tr, res = [], {}, {}

    def start(voc, rb, stall=None, ramp=0.0, isci=P["I_sci24"], keep=None):
        d = run("sim6_start", ["time", "bus", "vbat#branch"], VOC=voc, RBAT=rb, RWIRE=R8, RMOT=P["V_motor"] / stall if stall else OPEN,
                R12=R12, R14=R14, IRAMP=ramp, IRUN=P["I_run"], TSTART=P["t_start"], TRAMP=P["t_ramp"],
                TRUN=0.1 + P["t_start"] if stall else 0.115 + P["t_ramp"], IARM=iarm, ISCI=isci, PCONV=pc, CBUS=C)
        t, v, i = d["time"], d["bus"], -d["vbat#branch"]
        m = t > 0.1
        # the running current must take over when the start ends: no time without motor load
        idle = np.diff(t)[(m & (i < i[~m][-1] + 3 * P["I_run"]))[:-1]].sum()
        if idle > 5e-3:
            raise RuntimeError(f"sim6: {idle*1e3:.0f} ms without motor load after the start; check t_start and t_ramp")
        rows.append([voc, rb * 1e3, stall or "", ramp or "", isci, v[m].min(), i[m].max()])
        if keep:
            tr[keep] = (t, v)
        return v[m].min(), i[m].max()

    def hand(voc, rb, stall=None, ramp=0.0, isci=P["I_sci24"]):
        """V = Voc - rs*(g*V + 6*ramp + Iarm + Isci + P/V), a quadratic in V."""
        rs = rb + R8
        g = 1 / ((P["V_motor"] / stall + R14) / 6 + R12 / 3) if stall else 0
        a, b = 1 + rs * g, voc - rs * (6 * ramp + iarm + isci)
        return (b + math.sqrt(b * b - 4 * a * rs * pc)) / (2 * a)

    for voc in (FULL, LOW):
        for rb in (RB_LO, RB_HI):
            for s in P["I_stall"]:
                res[voc, rb, s] = start(voc, rb, s, keep=voc if (rb, s) == (RB_HI, 30) else None)
        check(6, f"lowest bus voltage, {voc} V, {RB_HI*1e3:.0f} mohm, 30 A stall (V)", res[voc, RB_HI, 30][0], hand(voc, RB_HI, 30), 1)
    # largest whole-ampere battery current per motor that keeps the 19 V converter running (weak, low battery)
    limit = {}
    for isci in (0.0, P["I_sci24"]):
        for ramp in range(max(P["I_stall"]), 0, -1):
            v_ramp = start(LOW, RB_HI, ramp=float(ramp), isci=isci, keep="ramp")[0]
            if v_ramp >= vmin:
                break
        limit[isci] = ramp, v_ramp
        check(6, f"lowest bus voltage, {LOW} V, start at {ramp} A per motor, Science 24 V {isci:g} A (V)", v_ramp, hand(LOW, RB_HI, ramp=ramp, isci=isci), 1)
    ramp0, v_ramp0 = limit[0.0]
    write_csv(out, "sim6_battery_sag.csv", ["battery_V", "R_batt_mohm", "stall_A_per_motor", "ramped_A_per_motor", "science_24V_A", "lowest_bus_V", "peak_battery_A"], rows)
    i19, v19 = P["P_jetson"] / P["pst_v"], P["pst_v"] * (1 + P["pst_reg"] / 100)
    budget = [("DFR1015, 12 V rail with Jetson (drawn)", P["I_12_peak_old"], P["I_dfr"]), (f"RSD-150B-12, 12 V rail, {fan_hi} A of fans", P["I_12_peak"] + fan_hi, P["I_rsd"]),
              (f"RSD-150B-12, 12 V rail, fans at most {fan_lo} A (change)", P["I_12_peak"] + fan_lo, P["I_rsd"]),
              ("PST-DC/2419-5, 19 V Jetson (change)", i19, P["I_pst"]), (f"D36V28F5, 5 V rail, typical at {FULL} V input (proposed)", P["I_5_peak"], P["I_5conv"]),
              ("RSD-30G-5, 5 V rail (change)", P["I_5_peak"], P["I_5new"])]
    write_csv(out, "sim6_power_budget.csv", ["converter", "load_A", "rating_A", "use_pct", "smallest_rating_for_80pct_A"],
              [[n, x, r, x / r * 100, x / P["rule80"]] for n, x, r in budget])
    low = [res[LOW, rb, s][0] for rb in P["R_batt"] for s in P["I_stall"]]
    full = min(res[FULL, rb, s][0] for rb in P["R_batt"] for s in P["I_stall"])
    lim = f"bus >= {vmin} V"
    verdict("6a", f"Six motors start, all loads on, full battery ({FULL} V)", lim, f"{full:.1f} V lowest", full >= vmin)
    verdict("6b", f"Six motors start, all loads on, low battery ({LOW} V)", lim, f"{min(low):.1f}-{max(low):.1f} V", min(low) >= vmin)
    verdict("6c", f"As 6b, {ramp0} A per motor, Science 24 V off (change)", lim, f"{v_ramp0:.2f} V lowest", v_ramp0 >= vmin)
    verdict("6d", f"As 6b, {ramp} A per motor, Science 24 V on (change)", lim, f"{v_ramp:.2f} V lowest", v_ramp >= vmin)
    jv, ji = P["jack_v"], P["jack_i"]
    verdict("6e", "Jetson jack straight on a full battery", f"<= {jv[1]} V", f"{FULL} V", FULL <= jv[1])
    verdict("6f", "Jetson jack on the 19 V converter (change)", f"<= {jv[1]} V, <= {ji} A", f"{v19:.2f} V, {i19:.2f} A", v19 <= jv[1] and i19 <= ji)
    for id_, (n, x, r) in zip(("6g", "6h", "6i", "6j", "6k", "6l"), budget):
        verdict(id_, n, "<= 80 % of rating", f"{x:.2f} A = {x/r*100:.3g} %", x <= P["rule80"] * r)
    R["s6"] = dict(full=full, low=low, ramp=ramp, v_ramp=v_ramp, ramp0=ramp0, v_ramp0=v_ramp0, budget=[x / r * 100 for _, x, r in budget], i19=i19, v19=v19, pc=pc, need5=P["I_5_peak"] / P["rule80"],
                   v30=res[LOW, RB_HI, 30][0], v30_good=res[LOW, RB_LO, 30][0], imax=max(x[1] for x in res.values()), jack=i19 / ji * 100)
    f, a = plt.subplots(figsize=(7, 3.4))
    for k, lab in ((FULL, "full battery, 30 A stall per motor"), (LOW, "low battery, 30 A stall per motor"), ("ramp", f"low battery, limited to {ramp} A per motor")):
        a.plot(*tr[k], label=lab)
    a.axhline(vtop, color="r", ls=":", label=f"19 V converter maximum {vtop} V")
    a.axhline(vmin, color="r", ls="--", label=f"19 V converter minimum {vmin} V")
    a.axhline(P["rsd_in"][0], color="darkorange", ls="--", label=f"12 V converter minimum {P['rsd_in'][0]} V")
    a.set(xlabel="Time (s)", ylabel="Bus voltage (V)", ylim=(15, 31))
    a.legend(fontsize=8, loc="center left", bbox_to_anchor=(1, .5))
    save(f, out, "sim6_battery_sag.png", plt)


# ---------------------------------------------------------------- Sim 7
def sim7(out, plt):
    """The chopper circuit as drawn on PDP_Protection."""
    ra, rb, rt = *P["ch_rtop"], sum(P["ch_rtop"])
    m_hi, vmax, stall, tb, vlim = P["mass"][-1], max(P["speed"]), max(P["I_stall"]), P["t_brake"], R["s4"]["vlim"]
    ke, r_ok, rtol = R["s4"]["ke_"], R["s4"]["r_ok"], P["R_chop_tol"]
    # the filter node, the hysteresis and the input pull-down of the driver load the 12 V pull-up
    voh = P["ch_vz"] / (1 + P["ch_rpull"] / (P["ch_rin"] * P["ch_rhys"] / (P["ch_rin"] + P["ch_rhys"])))

    def threshold(s=0, high=False):
        """Bus voltage where the comparator switches; s = +1 / -1 puts every tolerance at the high / low end."""
        v = P["ch_vref"] + s * (P["ch_vref_tol"] + P["ch_vio"])
        rtop, rbot, rhys = rt * (1 + s * P["ch_r_tol"]), P["ch_rbot"] * (1 - s * P["ch_r_tol"]), P["ch_rhys"] * (1 - s * P["ch_rh_tol"])
        if high:                                                    # switching off: the feedback resistor pulls up, a lower supply raises the point
            return v + rtop * (v / rbot - (voh * (1 - s * 0.05) - v) / (P["ch_rhys"] * (1 + s * P["ch_rh_tol"])))
        return v + rtop * (v / rbot + (v - P["ch_vol"]) / rhys)

    on, off = [[threshold(s, h) for s in (-1, 0, 1)] for h in (False, True)]
    corner = dict(VREF=P["ch_vref"] + P["ch_vref_tol"], VIO=-P["ch_vio"], RTOPA=ra * (1 + P["ch_r_tol"]), RTOPB=rb * (1 + P["ch_r_tol"]),
                  RBOT=P["ch_rbot"] * (1 - P["ch_r_tol"]), RHYS=P["ch_rhys"] * (1 - P["ch_rh_tol"]), VZ=P["ch_vz"] * 0.95, UVON=P["ch_uvlo"][0], UVOFF=P["ch_uvlo"][1],
                  CBUS=C * (1 - P["C_tol"]), CLOC=P["ch_cloc"] * (1 - P["C_tol"]))
    names = ["time", "bus", "bp", "sw", "g", "vcc", "lchop#branch", "vq#branch"]
    rows = []

    def chopper(case, m=None, st=None, **kw):
        if m:                                                       # braking rover, battery open unless RBATT is given
            ib, _, loss = R["s4"]["power"](m, vmax, st, tb)
            kw = dict(MASS=m, KE=ke, V0=vmax, IB=ib, RM6=loss / ib**2) | kw
        else:
            kw = dict(IB=0, V0=0) | kw
        d = run("sim7_chopper", names, **kw)
        t, ir, iq = d["time"], d["lchop#branch"], d["vq#branch"]
        e = lambda y: float(np.trapezoid(y, t))
        up = np.flatnonzero((d["g"][1:] > 5) & (d["g"][:-1] <= 5)) + 1
        down = np.flatnonzero((d["g"][1:] < 5) & (d["g"][:-1] >= 5)) + 1
        r = kw.get("RCHOP", r_ok)
        x = dict(d=d, up=up, down=down, peak=d["bus"].max(), i=ir.max(), p=ir.max()**2 * r, e=e(ir**2) * r, i2t=e(ir**2), vds=d["sw"].max(), eq=e(d["sw"] * iq), pq=iq.max()**2 * P["ch_rds"])
        rows.append([case, x["peak"], x["i"], x["p"], x["e"], x["i2t"], len(up), x["vds"], x["eq"]])
        return x

    # thresholds: a slow ramp on a bench supply, from 0 V
    bench = dict(RSRC=0.01, VB=0, VCC0=0, TSTOP=0.24)
    ramp = {s: chopper(f"slow ramp, {n}", **bench, **kw) for s, n, kw in ((0, "nominal", {}), (1, "all tolerances high", {k: v for k, v in corner.items() if k not in ("CBUS", "CLOC")}))}
    for s, n in ((0, "nominal"), (1, "tolerances high")):
        x = ramp[s]
        check(7, f"turn-on voltage, {n} (V)", x["d"]["bp"][x["up"][0] - 1], on[s + 1], 1)
        check(7, f"turn-off voltage, {n} (V)", x["d"]["bp"][x["down"][-1] - 1], off[s + 1], 1)
    # comparator forced ON (reference near 0): only the driver UVLO keeps the MOSFET off
    f = chopper("comparator forced on, supply rises", **bench | dict(TSTOP=0.02), VREF=0.05)
    k = f["up"][0]
    low = f["d"]["g"][:k][f["d"]["vcc"][:k] < 8.8].max()
    vcc_on = f["d"]["vcc"][k]

    nom = chopper("braking, 50 kg, nominal parts", P["mass"][1], 30)
    r_all = lambda r: r + P["ch_rfeed"] + P["ch_rds"]
    big = chopper("braking, worst corner, R202 high", m_hi, stall, RCHOP=r_ok * (1 + rtol), **corner)
    small = chopper("braking, worst corner, R202 low", m_hi, stall, RCHOP=r_ok * (1 - rtol), **corner)
    check(7, "worst corner, peak bus (V)", big["peak"], R["s4"]["hand"](m_hi, vmax, stall=stall, rchop=r_all(r_ok * (1 + rtol)), cap=corner["CBUS"] + corner["CLOC"], von=on[2]), 3)
    opened = chopper("fault: MOSFET open, worst corner", m_hi, stall, RCHOP=r_ok * (1 + rtol), RSER=OPEN, **corner)
    check(7, "MOSFET open, peak bus (V)", opened["peak"], R["s4"]["hand"](m_hi, vmax, stall=stall, cap=corner["CBUS"] + corner["CLOC"]), 3)
    pts = np.log(np.array(P["ch_fuse"], dtype=float))
    melt_t = lambda i: math.exp(np.interp(math.log(i), pts[:, 0], pts[:, 1]))
    melt_i = lambda t: math.exp(np.interp(-math.log(t), -pts[:, 1], pts[:, 0]))
    shorts = []
    for n, vb, rb_, r in (("full battery", FULL, RB_LO, r_ok * (1 - rtol)), ("low battery", LOW, RB_HI, r_ok * (1 + rtol))):
        x = chopper(f"fault: MOSFET shorted, {n}", RPAR=1e-3, RBATT=rb_ + R8, VBAT=vb, VB=vb, RCHOP=r, TSTOP=0.05)
        i = float(x["d"]["lchop#branch"][-1])
        t = melt_t(i)
        shorts.append((i, t, i * i * r, i * i * r * t))
        rows[-1][4] = i * i * r * t                                  # until F218 opens, not only the simulated 50 ms
        check(7, f"MOSFET shorted, {n}: current (A)", i, vb / (rb_ + R8 + P["ch_rfeed"] + r + 1e-3), 1)
    write_csv(out, "sim7_chopper.csv", ["case", "peak_bus_V", "peak_R202_A", "peak_R202_W", "R202_J", "R202_A2s", "turn_ons", "peak_drain_V", "Q202_J"], rows)

    band = P["chop_on_new"] * (1 - P["chop_v_tol"]), P["chop_on_new"] * (1 + P["chop_v_tol"])
    e_r, p_r = R["s4"]["ke"], small["p"]                             # all kinetic energy in R202 (upper bound)
    i2t = e_r / (r_ok * (1 - rtol))
    t_eq = i2t / small["i"]**2
    hold = small["i"] / melt_i(t_eq)
    # MOSFET: energy of one stop warms the tab, the momentary power warms the junction above it
    q = max(big, small, key=lambda x: x["eq"])
    d_case, d_j = q["eq"] / P["ch_cth"], q["pq"] * P["ch_rth"]
    tj = P["ch_tamb"] + d_case + d_j
    p_max, e_max = P["ch_pr"] * P["ch_over"], P["ch_pr"] * P["ch_over"] * P["ch_t_over"]
    verdict("7a", "Chopper circuit: turn-on voltage, all tolerances", f"{band[0]:.1f}-{band[1]:.1f} V", f"{on[0]:.2f}-{on[2]:.2f} V", band[0] <= on[0] and on[2] <= band[1])
    verdict("7b", "Turn-off voltage, lowest corner, against a full battery", f"> {FULL} V", f"{off[0]:.2f} V", off[0] > FULL)
    verdict("7c", "Comparator stuck on while the supply is too low", "gate < 1 V", f"{low:.2f} V, starts at {vcc_on:.1f} V supply", low < 1)
    verdict("7d", f"Braking from {vmax} m/s after E-stop, chopper circuit", f"< {vlim:.0f} V", f"{big['peak']:.1f} V in the worst corner", big["peak"] < vlim)
    verdict("7e", "MOSFET junction after one stop, no heat sink", f"<= {P['ch_tj']} degC", f"{tj:.0f} degC at {P['ch_tamb']} degC air", tj <= P["ch_tj"])
    verdict("7f", "Resistor NH250 (R202), one stop", f"<= {p_max:.0f} W, <= {e_max:.0f} J", f"{p_r:.0f} W, {e_r:.0f} J", p_r <= p_max and e_r <= e_max)
    verdict("7g", "Fuse KLKD012 (F218) must hold one stop", "<= 80 % of melting current", f"{hold * 100:.0f} %", hold <= P["rule80"])
    verdict("7h", "Fault: MOSFET shorted, F218 must open before R202 burns", f"<= {p_max:.0f} W, <= {e_max:.0f} J", f"{shorts[0][0]:.0f} A, {shorts[0][1]:.1f} s; {shorts[1][0]:.0f} A, {shorts[1][1]:.0f} s",
            all(p <= p_max and e <= e_max for _, _, p, e in shorts))
    verdict("7i", "Fault: MOSFET or F218 open", f"< {vlim:.0f} V", f"{opened['peak']:.0f} V calculated", opened["peak"] < vlim)
    R["s7"] = dict(on=on, off=off, nom=nom, big=big, small=small, opened=opened["peak"], shorts=shorts, hold=hold, t_eq=t_eq, i2t=i2t, tj=tj, d_case=d_case, d_j=d_j, q=q, band=band,
                   p_r=p_r, e_r=e_r, p_max=p_max, e_max=e_max, vcc_on=vcc_on, sag=big["d"]["vcc"].min(), melt=melt_i(t_eq), voh=voh, vds=max(x["vds"] for x in (nom, big, small)),
                   v_open=R["s4"]["hand"](m_hi, vmax, stall=stall, cap=corner["CBUS"]))
    f, (a, b) = plt.subplots(1, 2, figsize=(9, 3.4))
    for x, lab, c in ((opened, "MOSFET open", "C3"), (big, "worst corner", "C1"), (nom, "nominal, 50 kg", "C0")):
        a.plot(x["d"]["time"], x["d"]["bus"], c, label=lab, lw=1)
    a.axhline(vlim, color="r", ls="--", label=f"19 V converter limit {vlim:.0f} V")
    a.set(xlabel="Time (s)", ylabel="Bus voltage (V)", title=f"Braking from {vmax} m/s, battery open", ylim=(24, 34), xlim=(0, 0.6))
    a.legend(fontsize=7)
    d, t0 = nom["d"], nom["d"]["time"][nom["up"][20]]
    ms = (d["time"] - t0) * 1e3
    m = (ms > -0.5) & (ms < 4)
    b.plot(ms[m], d["bus"][m], label="bus (V)")
    b.plot(ms[m], d["g"][m], label="gate of Q202 (V)")
    b.plot(ms[m], d["lchop#branch"][m], label="current in R202 (A)")
    b.set(xlabel="Time (ms)", title="Some pulses of the nominal case")
    b.legend(fontsize=7, loc="center right")
    save(f, out, "sim7_chopper.png", plt)


# ---------------------------------------------------------------- report and command line
def netlist_defaults_ok():
    """The committed netlists must open with the same fixed values as params.json."""
    want = {"CBUS": C, "R14": R14, "LLOOP": L, "ESR": ESR, "RWIRE": R8, "RLEAK": P["R_leak"], "TK": P["T_pre"], "TDELAY": P["T_pre"],
            "VUV": P["V_uv"], "ISTBY": P["I_rec"], "VON": P["chop_on"], "VOFF": P["chop_off"], "TSTART": P["t_start"], "TRAMP": P["t_ramp"], "ISCI": P["I_sci24"],
            "RFEED": P["ch_rfeed"], "LFEED": P["ch_lfeed"], "LCHOP": P["ch_l"], "CLOC": P["ch_cloc"], "ESRL": P["ch_esr"], "RSUP": P["ch_rsup"],
            "VZ": P["ch_vz"], "VREF": P["ch_vref"], "RTOPA": P["ch_rtop"][0], "RTOPB": P["ch_rtop"][1], "RBOT": P["ch_rbot"], "RHYS": P["ch_rhys"],
            "RPULL": P["ch_rpull"], "RDS": P["ch_rds"]}
    scale = {"m": 1e-3, "u": 1e-6, "k": 1e3, "": 1}
    ok = True
    for cir in sorted((HERE / "netlists").glob("*.cir")):
        for n, x, u in re.findall(r"^\.param (\w+)=([\d.]+(?:e-?\d+)?)([muk]?)\s*$", cir.read_text(encoding="utf-8"), re.M):
            if n in want and abs(float(x) * scale[u] - want[n]) > 1e-6 * abs(want[n]):
                print(f"{cir.name}: {n} differs from params.json")
                ok = False
    return ok


def md_table(header, rows):
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in [header, ["---"] * len(header), *rows])


def summary_table():
    return md_table(["No.", "Check", "Limit", "Key number", "Result"], table)


def report_differences(new, old):
    """Lines that are only in the new or only in the committed report. Extra, missing and changed lines all count."""
    return [x for x in difflib.unified_diff(old.splitlines(), new.splitlines(), "committed REPORT.md", "this run", lineterm="", n=0)]


def simulate(out):
    global spice
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from report import build
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": .3})
    for s in ("results", "plots"):
        (out / s).mkdir(parents=True, exist_ok=True)
    spice = NgSpice()
    for fn in (sim1, sim2, sim3, sim4, sim5, sim6, sim7):
        fn(out, plt)
        print(fn.__name__, "done", flush=True)
    write_csv(out, "hand_checks.csv", ["sim", "quantity", "spice", "hand", "tolerance_pct", "error_pct", "ok"], checks)
    write_csv(out, "summary.csv", ["no", "check", "limit", "key_number", "result"], table)
    (out / "REPORT.md").write_text(build(P, RAW, R, checks, summary_table(), md_table, spice.version), encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="run in a temp folder and compare with the committed REPORT.md")
    if ap.parse_args().verify:
        with tempfile.TemporaryDirectory() as t:
            simulate(Path(t))
            new = (Path(t) / "REPORT.md").read_text(encoding="utf-8")
    else:
        simulate(HERE)
        new = (HERE / "REPORT.md").read_text(encoding="utf-8")
    print("engine:", spice.version)
    print(summary_table())
    bad = [c for c in checks if c[-1] != "yes"]
    for c in bad:
        print("HAND CHECK DISAGREES:", c)
    diff = report_differences(new, (HERE / "REPORT.md").read_text(encoding="utf-8"))
    print("\n".join(diff))
    ok = not bad and not diff and netlist_defaults_ok()
    print(f"{len(checks) - len(bad)} of {len(checks)} hand checks agree; REPORT.md {'DIFFERS' if diff else 'matches, tables and text'}; {'OK' if ok else 'NOT OK'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
