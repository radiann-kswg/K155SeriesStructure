"""Gate-level figures for patterns/ (unit grid: s.P(ux, uy) -> mm, 1 unit = 2.54 mm).

Each function draws one figure on a gen_sch.Sch. SPECS gives the intended behaviour of each
figure; scripts/verify_logic.py simulates KiCAD's netlist of the generated file against it.
When adding a figure, append its function, its FIGS entry and its SPECS entry at the end of each list.
"""
U = 2.54
NIXIE = "patterns/06_encoders_decoders/nixie_decoder.kicad_sch"


def nixie_decoder(s):
    s.autoj = True
    P = s.P
    w = s.wire

    def gate(kind, ref, x, y, ins, out):
        g = s.g(kind, ref, x, y)
        for pin, name in zip("ABCDE" if kind != "NOT" else "I", ins): s.tin(g[pin], name)
        s.tout(g["O" if kind == "NOT" else "Y"], out)

    gate("NOT", "U1", 13, 10, ["X1"], "EVEN")
    gate("NOT", "U2", 13, 15, ["EVEN"], "ODD")
    g1, g2, g3 = s.g("AND2", "G1", 13, 21), s.g("AND2", "G2", 13, 27), s.g("NOR2", "G3", 22, 24)
    for pin, name in ((g1["A"], "X2"), (g1["B"], "X4"), (g2["A"], "X3"), (g2["B"], "X4")): s.tin(pin, name)
    w(g1["Y"], P(18, 21), P(18, 23), g3["A"]); w(g2["Y"], P(18, 27), P(18, 25), g3["B"])
    s.tout(g3["Y"], "OK")
    gate("NAND5", "G4", 13, 35, ["OK", "S23", "S45", "S67", "S89"], "S01")
    gate("NAND3", "G5", 13, 42.0, ["X2", "S67", "OK"], "S23")
    gate("NAND3", "G6", 13, 48.0, ["X3", "S67", "OK"], "S45")
    gate("NAND3", "G7", 13, 54.0, ["X2", "X3", "OK"], "S67")
    gate("NAND2", "G8", 13, 60.0, ["X4", "OK"], "S89")
    for i, sel in enumerate(("S01", "S23", "S45", "S67", "S89")):
        y = 9 + 11 * i
        s.label(sel, *P(35, y + 4)); w(P(35, y + 4), P(41, y + 4)); w(P(41, y + 4), P(57, y + 4))
        for x, base, k in ((40, "EVEN", 2 * i), (56, "ODD", 2 * i + 1)):
            ux, uy = P(x, y)
            q = s.sym("structures:Q_NPN", "Q%d" % (k + 1), "", ux, uy, ref_at=(ux + 5.08, uy + 1.27))
            s.tin(q["B"], base, 1); w(q["E"], P(x + 1, y + 4))
            w(q["C"], P(x + 1, y - 3)); w(P(x + 1, y - 3), P(x + 5, y - 3)); w(P(x + 5, y - 3), P(x + 8, y - 3))
            s.label("Y%d" % k, *P(x + 8, y - 3), side="right")
            zx, zy = P(x + 5, y - 0.5)
            z = s.sym("Device:D_Zener", "D%d" % (k + 1), "", zx, zy, rot=270, ref_at=(zx + 1.9, zy))
            w(P(x + 5, y - 3), z["K"])
            w(z["A"], s.sym("power:GND", "#PWR%02d" % (k + 1), "GND", *P(x + 5, y + 2))["1"])
    s.text("K155ID1 / 74x141 type decoder. The pair is chosen by an emitter line S01..S89 (low = selected),\\n"
           "the digit inside the pair by the base lines EVEN and ODD. Codes 10-15 turn every output off.\\n"
           "G4 is drawn as NAND: the source prints an OR mark on this box (see the text).", *P(4, 69))


def check_nixie(sim):
    for code in range(16):
        sim.apply({"X%d" % (i + 1): code >> i & 1 for i in range(4)})
        got = [sim.get("Y%d" % k) for k in range(10)]
        assert got == [0 if k == code else None for k in range(10)], (code, got)
    return 16


FIGS = [(NIXIE, 70 * U, 73 * U, "Decoder with high-voltage outputs (K155ID1)", nixie_decoder)]
SPECS = {NIXIE: check_nixie}
