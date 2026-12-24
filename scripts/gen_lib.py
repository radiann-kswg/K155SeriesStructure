#!/usr/bin/env python3
"""Regenerate lib/structures.kicad_sym.

The hand-drawn symbols in KEEP are carried over verbatim from the existing file.
Everything else (bipolar transistors, gates) is generated here.
Ported from 7400SeriesStructures (scripts/gen_lib.py) on 2026-12-24.
The transistors are drawn from scratch (no circle, own geometry) so that nothing in this
library is derived from KiCad's own symbol libraries (CC-BY-SA 4.0). Generating them also keeps
the pins on the 2.54 mm grid that scripts/gen_sch.py relies on. Only symbols that
some figure uses are generated: add to the lists in main() when a new figure needs one.

Usage: python scripts/gen_lib.py      then  python scripts/gen_sch.py
"""
import math, os

from gen_sch import ROOT, extract

LIB = os.path.join(ROOT, "lib", "structures.kicad_sym")
KEEP = ["NAND2", "NOT"]
FONT = "(effects (font (size 1.27 1.27)))"
STROKE = "(stroke (width 0.254) (type default)) (fill (type none))"


def f(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def polyline(*p):
    return "(polyline (pts %s) %s)" % (" ".join("(xy %s %s)" % (f(x), f(y)) for x, y in p), STROKE)


def arc(a, m, b):
    return "(arc (start %s %s) (mid %s %s) (end %s %s) %s)" % (f(a[0]), f(a[1]), f(m[0]), f(m[1]), f(b[0]), f(b[1]), STROKE)


def circle(x, y, r=0.635):
    return "(circle (center %s %s) (radius %s) %s)" % (f(x), f(y), f(r), STROKE)


def pin(etype, shape, x, y, rot, length, name, number):
    return '(pin %s %s (at %s %s %d) (length %s) (name "%s" %s) (number "%s" %s))' % (
        etype, shape, f(x), f(y), rot, f(length), name, FONT, number, FONT)


def symbol(name, ref, desc, graphics, pins, show_names=False, ref_at=(0, 6.35)):
    names = "(pin_names (offset 1.27))" if show_names else "(pin_names (offset 0) (hide yes))"
    prop = lambda k, v, at, hide: '\t\t(property "%s" "%s" (at %s 0) (show_name no) (do_not_autoplace no)%s %s)' % (
        k, v, at, " (hide yes)" if hide else "", FONT)
    out = ['\t(symbol "%s"' % name, "\t\t(pin_numbers (hide yes))", "\t\t" + names,
           "\t\t(exclude_from_sim no)", "\t\t(in_bom no)", "\t\t(on_board no)", "\t\t(in_pos_files no)",
           "\t\t(duplicate_pin_numbers_are_jumpers no)",
           prop("Reference", ref, "%s %s" % (f(ref_at[0]), f(ref_at[1])), False),
           prop("Value", name, "0 %s" % f(-ref_at[1]), True),
           prop("Footprint", "", "0 0", True), prop("Datasheet", "", "0 0", True),
           prop("Description", desc, "0 0", True),
           '\t\t(symbol "%s_0_1"' % name] + ["\t\t\t" + g for g in graphics] + ["\t\t)",
           '\t\t(symbol "%s_1_1"' % name] + ["\t\t\t" + p for p in pins] + ["\t\t)",
           "\t\t(embedded_fonts no)", "\t)"]
    return "\n".join(out)


def gate(kind, n):
    """AND/NAND/OR/NOR/XOR with n inputs. Inputs at x=-7.62, output at x=7.62."""
    h = {2: 3.81, 3: 3.81, 4: 5.08, 5: 6.35}[n]
    ys = {2: [2.54, -2.54], 3: [2.54, 0, -2.54], 4: [3.81, 1.27, -1.27, -3.81], 5: [5.08, 2.54, 0, -2.54, -5.08]}[n]
    inv = kind in ("NAND", "NOR")
    base = {"NAND": "AND", "NOR": "OR"}.get(kind, kind)
    g = []
    if base == "AND":
        c = min(0, 5.08 - h)       # keeps the tip within the pin grid on tall gates
        g += [polyline((c, h), (-3.81, h), (-3.81, -h), (c, -h)), arc((c, -h), (c + h, 0), (c, h))]
        tip, xin = c + h, (lambda y: -3.81)
    else:
        sag = 1.016
        rb = (h * h + sag * sag) / (2 * sag)
        cx = -3.81 + sag - rb
        tip = -3.81 + math.sqrt(3) * h
        g += [arc((-3.81, h), (-3.81 + sag, 0), (-3.81, -h)),
              arc((-3.81, h), (-3.81 + h, (math.sqrt(3) - 1) * h), (tip, 0)),
              arc((-3.81, -h), (-3.81 + h, -(math.sqrt(3) - 1) * h), (tip, 0))]
        if base == "XOR":
            g.append(arc((-5.08, h), (-5.08 + sag, 0), (-5.08, -h)))
        xin = lambda y: cx + math.sqrt(rb * rb - y * y)
    if inv:
        g.append(circle(tip + 0.635, 0))
    pins = [pin("input", "line", -7.62, y, 0, xin(y) + 7.62, "ABCDE"[i], "ABCDE"[i]) for i, y in enumerate(ys)]
    pins.append(pin("output", "line", 7.62, 0, 180, 7.62 - tip - (1.27 if inv else 0), "Y", "Y"))
    name = "%s%d" % (kind, n)
    return symbol(name, "G", "Generic %d-input %s gate (structure diagrams only)" % (n, kind), g, pins,
                  ref_at=(0, h + 2.54))


def arrow(a, b, frac=0.78, length=1.1, width=0.9):
    """Filled emitter arrow on segment a->b, pointing towards b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
    tip = (a[0] + dx * frac, a[1] + dy * frac)
    base = (tip[0] - ux * length, tip[1] - uy * length)
    l = (base[0] - uy * width / 2, base[1] + ux * width / 2)
    r = (base[0] + uy * width / 2, base[1] - ux * width / 2)
    return "(polyline (pts %s) (stroke (width 0) (type default)) (fill (type outline)))" % " ".join(
        "(xy %s %s)" % (f(x), f(y)) for x, y in (tip, l, r, tip))


def thin(*p):
    return "(polyline (pts %s) (stroke (width 0) (type default)) (fill (type none)))" % " ".join(
        "(xy %s %s)" % (f(x), f(y)) for x, y in p)


def bar(*p):
    return "(polyline (pts %s) (stroke (width 0.381) (type default)) (fill (type none)))" % " ".join(
        "(xy %s %s)" % (f(x), f(y)) for x, y in p)


def npn():
    """Bipolar NPN transistor. Pins: B (-5.08, 0), C (2.54, 5.08), E (2.54, -5.08)."""
    xb = -1.27
    a, b = (xb, -0.762), (2.54, -2.54)
    g = [thin((-2.54, 0), (xb, 0)), bar((xb, 2.032), (xb, -2.032)), thin((xb, 0.762), (2.54, 2.54)), thin(a, b), arrow(a, b)]
    pins = [pin("passive", "line", -5.08, 0, 0, 2.54, "B", "B"), pin("passive", "line", 2.54, 5.08, 270, 2.54, "C", "C"),
            pin("passive", "line", 2.54, -5.08, 90, 2.54, "E", "E")]
    return symbol("Q_NPN", "Q", "NPN transistor (structure diagrams only)", g, pins, ref_at=(5.08, 1.27))


def npn_multi(n):
    """TTL input transistor with n emitters. Emitters E1..En leave to the left on a 2.54 mm pitch (E1 on
    top), the collector C is at (5.08, 0) and the base B on top of the bar."""
    ys = [2.54 * ((n - 1) / 2 - i) for i in range(n)] if n != 2 else [2.54, -2.54]
    top = ys[0] + 1.778
    g = [bar((0, top), (0, ys[-1] - 0.762)), thin((0, 1.016), (2.54, 0))]
    pins = [pin("passive", "line", 0, ys[0] + 5.08, 270, 5.08 - 1.778, "B", "B"),
            pin("passive", "line", 5.08, 0, 180, 2.54, "C", "C")]
    for i, y in enumerate(ys, 1):
        a, b = (0, y + 1.016), (-2.54, y)
        g += [thin(a, b), arrow(a, b, frac=0.95)]
        pins.append(pin("passive", "line", -5.08, y, 0, 2.54, "E%d" % i, "E%d" % i))
    return symbol("Q_NPN_%dE" % n, "Q", "Multi-emitter NPN transistor (TTL input stage), %d emitters (structure diagrams only)" % n,
                  g, pins, ref_at=(5.08, 2.54))


def main():
    old = open(LIB, encoding="utf-8").read()
    syms = [extract(old, n) for n in KEEP]
    syms += [npn()] + [npn_multi(n) for n in (2, 3, 8)]
    syms += [gate(*k) for k in (("AND", 2), ("NAND", 3), ("NAND", 5), ("NOR", 2))]
    head = '(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "K155SeriesStructure")\n\t(generator_version "0.1")\n'
    body = "\n".join(("\t" + s if not s.startswith("\t") else s) for s in syms)
    with open(LIB, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head + body + "\n)\n")
    print("wrote", os.path.relpath(LIB, ROOT), len(syms), "symbols")


if __name__ == "__main__":
    main()
