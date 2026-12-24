"""Transistor-level figures for families/ (Soviet TTL series K155 and K131; absolute mm coordinates).

Each function draws one figure on a gen_sch.Sch. NETS gives the intended connectivity as groups
of "ref.pin" that must share a net; scripts/verify_logic.py compares it with KiCAD's netlist.
ELEMENTS gives the number of integrated elements printed in the data sheet of a complete chip.
Sources for the circuits are listed in the README of each family directory. The figures are redrawn,
not traced: values are written only where the source prints them.
When adding a figure, append its function, its FIGS entry and its NETS entry at the end of each list.
"""
NPN = "structures:Q_NPN"


def _R(s, ref, val, x, y):
    return s.sym("Device:R", ref, val, x, y, ref_at=(x + 1.9, y - 1.3), val_at=(x + 1.9, y + 1.3))


def _Q(s, ref, x, y):
    return s.sym(NPN, ref, "", x, y, ref_at=(x + 5.08, y - 1.9))


def _pwr(s, n, x, y):
    return s.sym("power:VCC", "#PWR%02d" % n, "VCC", x, y)["1"]


def _gnd(s, n, x, y):
    return s.sym("power:GND", "#PWR%02d" % n, "GND", x, y)["1"]


def _input(s, q, n, names, x, y, r, vcc, val="", clamps=(), gnd=None):
    """Multi-emitter input transistor q centred on (x, y) with its base resistor r up to vcc.
    Labels are staggered so that each clamp diode can drop to the ground line between them."""
    w = s.wire
    p = s.sym("structures:Q_NPN_%dE" % n, q, "", x, y, ref_at=(x + 1.9, y + 4.4))
    rb = _R(s, r, val, x, vcc + 6.35)
    w(rb["1"], (x, vcc)); w(rb["2"], p["B"])
    x0 = x - 5.08 - 5.08 * len(names)
    for i, name in enumerate(names):
        e = p["E%d" % (i + 1)]
        xl = x0 + 5.08 * i
        s.label(name, xl, e[1])
        if not clamps:
            w((xl, e[1]), e); continue
        xd = xl + 2.54
        w((xl, e[1]), (xd, e[1])); w((xd, e[1]), e)
        d = s.sym("Device:D", clamps[i], "", xd, p["E%d" % n][1] + 8.89 + 3.81 * (i % 2), rot=270,
                  ref_at=(xd + 1.3, p["E%d" % n][1] + 12.4 + 3.81 * (i % 2)))
        w((xd, e[1]), d["K"]); w(d["A"], (xd, gnd))
    return p


def _stage(s, xc, vcc, q, r, vals, darlington, active, out="Y"):
    """Phase-splitter load, output pair and pull-down base network, right of the column xc.

    q = (upper [, driver], lower [, discharge]) in the order used below; r likewise.
    Returns the collector node, the emitter node and the ground height."""
    w = s.wire
    yc, ye = vcc + 17.78, vcc + 43.18
    gnd = ye + (27.94 if active else 17.78)
    q, r, vals = list(q), list(r), list(vals)
    rc = _R(s, r[0], vals[0], xc, vcc + 6.35)
    w(rc["1"], (xc, vcc)); w(rc["2"], (xc, yc))
    xa = xc + (15.24 if darlington or not active else 25.4)
    qa = _Q(s, q[0], xa, yc); w((xc, yc), qa["B"])
    xo = xc + 33.02 if darlington else xa + 2.54
    ru = _R(s, r[1], vals[1], xo, vcc + 6.35); w(ru["1"], (xo, vcc))
    if darlington:
        qb = _Q(s, q[1], xc + 30.48, yc + 5.08)
        xn = xc + 22.86
        w(qa["E"], (xn, yc + 5.08)); w((xn, yc + 5.08), qb["B"])
        w(ru["2"], (xo, yc - 5.08)); w((xo, yc - 5.08), qb["C"]); w(qa["C"], (xo, yc - 5.08))
        rb = _R(s, r[2], vals[2], xn, yc + 12.7); w((xn, yc + 5.08), rb["1"])
        w(rb["2"], _gnd(s, 9, xn, yc + 19.05))
        w(qb["E"], (xo, yc + 17.78))
        rest_q, rest_r, rest_v = q[2:], r[3:], vals[3:]
    else:
        w(ru["2"], qa["C"])
        d = s.sym("Device:D", "D1", "", xo, yc + 10.16, rot=90, ref_at=(xo + 1.9, yc + 9.0))
        w(qa["E"], d["A"]); w(d["K"], (xo, yc + 17.78))
        rest_q, rest_r, rest_v = q[1:], r[2:], vals[2:]
    ql = _Q(s, rest_q[0], xo - 2.54, ye)
    w((xo, yc + 17.78), ql["C"]); w(ql["E"], (xo, gnd))
    w((xo, yc + 17.78), (xo + 10.16, yc + 17.78)); s.label(out, xo + 10.16, yc + 17.78, side="right")
    r1 = _R(s, rest_r[0], rest_v[0], xc, ye + 8.89); w((xc, ye), r1["1"])
    if active:
        xd = xc + 12.7
        w((xc, ye), (xd, ye)); w((xd, ye), ql["B"])
        r2 = _R(s, rest_r[1], rest_v[1], xd, ye + 8.89); w((xd, ye), r2["1"])
        qd = _Q(s, rest_q[1], xc + 10.16, ye + 20.32)
        w(r2["2"], qd["C"]); w(r1["2"], (xc, ye + 20.32)); w((xc, ye + 20.32), qd["B"]); w(qd["E"], (xd, gnd))
    else:
        w((xc, ye), ql["B"]); w(r1["2"], (xc, gnd))
    return (xc, yc), (xc, ye), gnd, xo


def _gate(s, names, clamps, q, r, vals, darlington, active, out):
    """One complete NAND: q = (input, splitter, *output), r = (base, *stage)."""
    s.autoj = True
    n = len(names)
    vcc = 17.78
    x = 25.4 + 5.08 * n + 5.08
    y = vcc + 27.94
    gnd = vcc + 43.18 + (27.94 if active else 17.78)
    p = _input(s, q[0], n, names, x, y, r[0], vcc, vals[0], clamps, gnd)
    q2 = _Q(s, q[1], x + 15.24, y); s.wire(p["C"], q2["B"])
    c, e, gnd, xo = _stage(s, x + 17.78, vcc, q[2:], r[1:], vals[1:], darlington, active, out)
    s.wire(c, q2["C"]); s.wire(q2["E"], e)
    s.wire(_pwr(s, 1, 25.4, vcc), (xo, vcc)); s.wire(_gnd(s, 2, 25.4, gnd), (xo, gnd))
    return gnd


# ------------------------------------------------------------------ ttl_k155 (Claude, 2026-12-24)
def k155_nand(s):
    g = _gate(s, "AB", (), ("Q1", "Q2", "Q4", "Q3"), ("R1", "R2", "R4", "R3"), ("4k", "1.6k", "130", "1k"),
              False, False, "Y")
    s.text("K155 2-input NAND, one gate. Q1-Q4 are VT1-VT4 of the source.\\n"
           "Values are the ones printed there. It draws no input clamp diodes.", 25.4, g + 12.7)


def k155_la2(s):
    g = _gate(s, ("1", "2", "3", "4", "5", "6", "11", "12"), ["D%d" % i for i in range(2, 10)],
              ("Q1", "Q2", "Q3", "Q4", "Q5"), ("R1", "R2", "R3", "R4", "R5"), ("",) * 5, False, True, "8")
    s.text("K155 basic element, 8-input NAND.\\n"
           "Labels are pin numbers (14 = VCC, 7 = GND).\\n"
           "R4, R5 and Q5 discharge the base of Q4 (not one resistor).\\n"
           "The source prints no resistor values.", 25.4, g + 15.24)


# ------------------------------------------------------------------ ttl_k131 (Claude, 2026-12-24)
def k131_la4(s):
    g = _gate(s, ("13", "1", "2"), ("D1", "D2", "D3"), ("Q1", "Q2", "Q3", "Q4", "Q5"),
              ("R1", "R2", "R3", "R4", "R5"), ("",) * 5, True, False, "12")
    s.text("K131 basic element, 3-input NAND.\\n"
           "Labels are pin numbers (14 = VCC, 7 = GND).\\n"
           "Darlington pull-up Q3/Q4, one resistor R5 on the base of Q5.\\n"
           "The source prints no resistor values.", 25.4, g + 15.24)


def k131_lr3(s):
    s.autoj = True
    w = s.wire
    groups = (("1", "13"), ("2", "3"), ("9", "10"), ("4", "5", "6"))
    xq, pitch, top = 45.72, 33.02, 10.16
    xs, xe, xc = xq + 17.78, xq + 25.4, xq + 33.02          # splitter collectors/emitters, emitter bus, collector bus
    rows = [top + 27.94 + pitch * i for i in range(4)]
    k = 1
    for i, (names, y) in enumerate(zip(groups, rows), 1):
        n = len(names)
        gnd = y + 20.32
        v = y - 20.32
        p = _input(s, "Q%d" % i, n, names, xq, y, "R%d" % i, v, "", ["D%d" % (k + j) for j in range(n)], gnd)
        _pwr(s, 10 + i, xq, v)
        x0 = xq - 5.08 - 5.08 * n + 2.54
        w((x0, gnd), (x0 + 5.08 * (n - 1), gnd)); _gnd(s, 20 + i, x0, gnd)
        k += n
        q = _Q(s, "Q%d" % (i + 4), xs - 2.54, y)
        w(p["C"], q["B"]); w(q["C"], (xc, q["C"][1])); w(q["E"], (xe, q["E"][1]))
    yc, ye = [y - 5.08 for y in rows], [y + 5.08 for y in rows]
    vcc = yc[1] - 17.78
    c, e, gnd, xo = _stage(s, xc + 12.7, vcc, ("Q9", "Q10", "Q11", "Q12"), ("R5", "R6", "R7", "R8", "R9"), ("",) * 5,
                           True, True, "8")
    w(_pwr(s, 1, c[0], vcc), (xo, vcc)); w((c[0], gnd), (xo, gnd)); _gnd(s, 2, c[0], gnd)
    pts = sorted({y for y in yc} | {yc[0] - 12.7})
    for a, b in zip(pts, pts[1:]): w((xc, a), (xc, b))
    s.label("12", xc, pts[0], side="right")
    pts = sorted(set(ye) | {e[1], ye[-1] + 10.16})
    for a, b in zip(pts, pts[1:]): w((xe, a), (xe, b))
    s.label("11", xe, pts[-1], side="right")
    w((xc, c[1]), c); w((xe, e[1]), e)
    s.text("K131LR3: 2-2-2-3 input AOI with expander nodes.\\n"
           "Labels are pin numbers (14 = VCC, 7 = GND).\\n"
           "12 = common collectors, 11 = common emitters of Q5-Q8.\\n"
           "30 elements, as stated in the data sheet.", xc + 12.7, gnd + 15.24)


S155, S131 = "families/ttl_k155/", "families/ttl_k131/"
FIGS = [
    (S155 + "nand_gate.kicad_sch", 109.22, 99.06, "K155 NAND gate", k155_nand),
    (S155 + "base_element_la2.kicad_sch", 147.32, 116.84, "K155 basic element (K155LA2)", k155_la2),
    (S131 + "nand_gate.kicad_sch", 124.46, 101.6, "K131 basic element (K131LA4)", k131_la4),
    (S131 + "aoi_gate_lr3.kicad_sch", 160.02, 162.56, "K131LR3 AND-OR-INVERT gate", k131_lr3),
]

# written from the source drawings, not from the code above
NETS = {
    S155 + "nand_gate.kicad_sch": [
        "Q1.E1", "Q1.E2", "R1.1 R2.1 R4.1", "R1.2 Q1.B", "Q1.C Q2.B", "R2.2 Q2.C Q4.B", "R4.2 Q4.C",
        "Q4.E D1.A", "D1.K Q3.C", "Q2.E R3.1 Q3.B", "R3.2 Q3.E"],
    S155 + "base_element_la2.kicad_sch":
        ["Q1.E%d D%d.K" % (i, i + 1) for i in range(1, 9)] + [
        "R1.1 R2.1 R3.1", "R1.2 Q1.B", "Q1.C Q2.B", "R2.2 Q2.C Q3.B", "R3.2 Q3.C", "Q3.E D1.A", "D1.K Q4.C",
        "Q2.E Q4.B R4.1 R5.1", "R4.2 Q5.B", "R5.2 Q5.C",
        "Q4.E Q5.E " + " ".join("D%d.A" % i for i in range(2, 10))],
    S131 + "nand_gate.kicad_sch": [
        "Q1.E1 D1.K", "Q1.E2 D2.K", "Q1.E3 D3.K", "R1.1 R2.1 R3.1", "R1.2 Q1.B", "Q1.C Q2.B", "R2.2 Q2.C Q3.B",
        "R3.2 Q3.C Q4.C", "Q3.E Q4.B R4.1", "Q4.E Q5.C", "Q2.E Q5.B R5.1", "R4.2 R5.2 Q5.E D1.A D2.A D3.A"],
    S131 + "aoi_gate_lr3.kicad_sch": [
        "Q1.E1 D1.K", "Q1.E2 D2.K", "Q2.E1 D3.K", "Q2.E2 D4.K", "Q3.E1 D5.K", "Q3.E2 D6.K",
        "Q4.E1 D7.K", "Q4.E2 D8.K", "Q4.E3 D9.K",
        "R1.2 Q1.B", "R2.2 Q2.B", "R3.2 Q3.B", "R4.2 Q4.B", "Q1.C Q5.B", "Q2.C Q6.B", "Q3.C Q7.B", "Q4.C Q8.B",
        "Q5.C Q6.C Q7.C Q8.C R5.2 Q9.B", "Q5.E Q6.E Q7.E Q8.E Q11.B R8.1 R9.1", "R6.2 Q9.C Q10.C",
        "Q9.E Q10.B R7.1", "Q10.E Q11.C", "R8.2 Q12.B", "R9.2 Q12.C", "R1.1 R2.1 R3.1 R4.1 R5.1 R6.1",
        "R7.2 Q11.E Q12.E " + " ".join("D%d.A" % i for i in range(1, 10))],
}
ELEMENTS = {S131 + "aoi_gate_lr3.kicad_sch": 30}
