#!/usr/bin/env python3
"""Generate the structure schematics (.kicad_sch) from the figure definitions below.

Usage: python scripts/gen_sch.py [path-filter ...]      then  python scripts/export_svg.py
The .kicad_sch files are generated, not hand-edited: change a figure here and re-run.
Symbols come from KiCAD's own Device / power libraries ($KICAD_SYMBOL_DIR, or the
default KiCAD 10 install path) plus lib/structures.kicad_sym for the custom ones
(regenerate that file with scripts/gen_lib.py).

Figure definitions live in two files (this file has none of its own):
  figures_ttl.py       transistor-level figures (families/), absolute mm coordinates
  figures_gates.py     gate-level figures (patterns/), drawn on a 2.54 mm unit grid, with logic specs
scripts/verify_logic.py checks the generated files against those specs.
"""
import functools, math, os, re, sys, textwrap, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = 2.54


def U(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "K155SeriesStructure/" + seed))


def extract(text, name):
    m = re.search(r'\(symbol "%s"' % re.escape(name), text)
    assert m, name
    i = m.start(); d = 0
    for j in range(i, len(text)):
        if text[j] == '(': d += 1
        elif text[j] == ')':
            d -= 1
            if d == 0: return text[i:j + 1]
    raise ValueError(name)


def symbol_dir():
    for c in (os.environ.get("KICAD_SYMBOL_DIR"), r"C:\Program Files\KiCad\10.0\share\kicad\symbols",
              "/usr/share/kicad/symbols", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"):
        if c and os.path.isdir(c):
            return c
    sys.exit("KiCAD symbol library not found; set KICAD_SYMBOL_DIR")


_LIBS = {}
def lib_text(lib):
    if lib not in _LIBS:
        path = os.path.join(ROOT, "lib", "structures.kicad_sym") if lib == "structures" else os.path.join(symbol_dir(), lib + ".kicad_sym")
        _LIBS[lib] = open(path, encoding="utf-8").read()
    return _LIBS[lib]

@functools.cache
def pins_of(lib_id):
    """(positions, numbers) of a symbol's pins, read from its library: {key: (x, y)} in library
    coords (y up, tip of pin) and the pin numbers in file order. The key is the pin number, except
    for Device parts with named pins (diodes: K / A), which are keyed by name."""
    lib, name = lib_id.split(":")
    found = re.findall(r'\(pin\s+\w+\s+\w+\s+\(at\s+([-\d.]+)\s+([-\d.]+).*?\(name\s+"([^"]*)".*?\(number\s+"([^"]*)"',
                       extract(lib_text(lib), name), re.S)
    assert found, lib_id
    return ({(n if lib == "Device" and n not in ("", "~") else num): (float(x), float(y)) for x, y, n, num in found},
            [num for *_, num in found])

def libsym_text(lib_id):
    lib, name = lib_id.split(":")
    body = extract(lib_text(lib), name)
    # rename to fully qualified id (KiCAD stores "lib:name" in lib_symbols)
    body = body.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1)
    return body

def r2(v):
    return ("%.2f" % v).rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0"

class Sch:
    def __init__(self, name, w, h, title):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.items, self.libs, self.n = [], {}, 0
        self.pin_pts = []   # (x, y, ref, pin)
        self.wire_pts = []
        self.refcount = {}
        self.nc_pts = set()
        self.autoj = False   # figures that set this get their junctions placed automatically

    def _pos(self, lib_id, pin, x, y, rot, mirror):
        px, py = pins_of(lib_id)[0][pin]
        sx, sy = px, -py                 # lib y-up -> schematic y-down
        if mirror == "x": sy = -sy
        if mirror == "y": sx = -sx
        t = math.radians(rot)
        rx = sx * math.cos(t) + sy * math.sin(t)
        ry = -sx * math.sin(t) + sy * math.cos(t)
        return round(x + rx, 2), round(y + ry, 2)

    def sym(self, lib_id, ref, value, x, y, rot=0, mirror=None, ref_at=None, val_at=None, hide_ref=False):
        self.libs.setdefault(lib_id, libsym_text(lib_id))
        self.n += 1
        uid = U("%s/%s/%d" % (self.name, ref, self.n))
        pins = {p: self._pos(lib_id, p, x, y, rot, mirror) for p in pins_of(lib_id)[0]}
        for p, (px, py) in pins.items():
            self.pin_pts.append((px, py, ref, p))
        rx, ry = ref_at or (x + 3.81, y - 2.54)
        vx, vy = val_at or (x + 3.81, y)
        mir = " (mirror %s)" % mirror if mirror else ""
        pa = (360 - rot) % 360   # keep property text horizontal and left-anchored on rotated symbols
        props = [
            '    (property "Reference" "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify left)%s))' % (ref, r2(rx), r2(ry), pa, " (hide yes)" if hide_ref or ref.startswith("#") else ""),
            '    (property "Value" "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify left)%s))' % (value, r2(vx), r2(vy), pa, " (hide yes)" if ref.startswith("#") else ""),
            '    (property "Footprint" "" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (r2(x), r2(y)),
            '    (property "Datasheet" "" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (r2(x), r2(y)),
        ]
        pinlines = ['    (pin "%s" (uuid "%s"))' % (p, U(uid + "/" + p)) for p in pins_of(lib_id)[1]]
        self.items.append(
            '  (symbol (lib_id "%s") (at %s %s %d)%s (unit 1)\n'
            '    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)\n'
            '    (uuid "%s")\n%s\n%s\n'
            '    (instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n  )'
            % (lib_id, r2(x), r2(y), rot, mir, uid, "\n".join(props), "\n".join(pinlines), self.name, U(self.name + "/root"), ref))
        return pins

    def wire(self, *pts):
        # round to the 0.01 mm the file stores, so that sums like 55.88 + 2.54 compare equal
        pts = [(round(x, 2), round(y, 2)) for x, y in pts]
        for a, b in zip(pts, pts[1:]):
            assert a != b, "zero-length wire at %s in %s" % (a, self.name)
            self.n += 1
            self.wire_pts += [a, b]
            self.items.append('  (wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))'
                              % (r2(a[0]), r2(a[1]), r2(b[0]), r2(b[1]), U("%s/w%d" % (self.name, self.n))))

    def junction(self, x, y):
        self.n += 1
        self.items.append('  (junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))' % (r2(x), r2(y), U("%s/j%d" % (self.name, self.n))))

    def label(self, text, x, y, side="left", rot=0):
        # side: which side of the anchor the text sits on
        self.n += 1
        just = "right" if side == "left" else "left"
        self.items.append('  (label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'
                          % (text, r2(x), r2(y), rot, just, U("%s/l%d" % (self.name, self.n))))

    def text(self, text, x, y, size=1.27):
        self.n += 1
        text = "\\n".join(l for para in text.split("\\n") for l in textwrap.wrap(para, 68))
        self.items.append('  (text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)) (justify left bottom)) (uuid "%s"))'
                          % (text.replace('"', '\\"'), r2(x), r2(y), size, size, U("%s/t%d" % (self.name, self.n))))

    def nc(self, x, y):
        self.n += 1
        self.nc_pts.add((x, y))
        self.items.append('  (no_connect (at %s %s) (uuid "%s"))' % (r2(x), r2(y), U("%s/nc%d" % (self.name, self.n))))

    # --- helpers for figures drawn on the unit grid (1 unit = 2.54 mm) ---
    @staticmethod
    def P(ux, uy):
        return (round(ux * G, 2), round(uy * G, 2))

    def g(self, kind, ref, ux, uy):
        """Place a structures:<kind> gate / buffer / flip-flop box centred on unit coordinates."""
        x, y = self.P(ux, uy)
        if kind in ("DFF", "DFF_R", "TFF", "DLATCH", "DEC24"): ra = (x - 5.08, y - 6.35)
        elif kind in ("TRI", "TRI_N"): ra = (x - 2.54, y + 4.45)
        elif kind == "NOT": ra = (x - 2.54, y - 3.3)
        else: ra = (x - 2.54, y - {"4": 6.35, "5": 7.62}.get(kind[-1], 5.08))
        return self.sym("structures:" + kind, ref, "", x, y, ref_at=ra)

    def tin(self, pin, name, d=2):
        """Labelled stub entering a pin from the left."""
        a = (round(pin[0] - d * G, 2), pin[1])
        self.wire(a, pin); self.label(name, a[0], a[1])

    def tout(self, pin, name, d=2):
        """Labelled stub leaving a pin to the right."""
        b = (round(pin[0] + d * G, 2), pin[1])
        self.wire(pin, b); self.label(name, b[0], b[1], side="right")

    def _auto_junctions(self):
        segs = list(zip(self.wire_pts[0::2], self.wire_pts[1::2]))
        assert all(a[0] == b[0] or a[1] == b[1] for a, b in segs), "diagonal wire in %s" % self.name
        ends = {}
        for a, b in segs:
            for p in (a, b): ends[p] = ends.get(p, 0) + 1
        pins = {(x, y) for (x, y, _, _) in self.pin_pts}
        def inside(p, a, b):
            if a[0] == b[0] == p[0]: return min(a[1], b[1]) < p[1] < max(a[1], b[1])
            if a[1] == b[1] == p[1]: return min(a[0], b[0]) < p[0] < max(a[0], b[0])
            return False
        for p, n in sorted(ends.items()):
            if n >= 3 or (n >= 2 and p in pins) or any(inside(p, a, b) for a, b in segs):
                self.junction(*p)

    def check(self):
        # every pin tip must touch a wire end or carry a label; crude but catches misplaced wires
        ends = set(self.wire_pts)
        labels = set()
        for it in self.items:
            m = re.match(r'  \(label "[^"]*" \(at ([-\d.]+) ([-\d.]+)', it)
            if m: labels.add((float(m.group(1)), float(m.group(2))))
        bad = [(r, p, x, y) for (x, y, r, p) in self.pin_pts if (x, y) not in ends and (x, y) not in labels and (x, y) not in self.nc_pts]
        assert not bad, "unconnected pins in %s: %s" % (self.name, bad)

    def write(self, path):
        if self.autoj: self._auto_junctions()
        self.check()
        out = ['(kicad_sch', '  (version 20231120)', '  (generator "K155SeriesStructure")', '  (generator_version "0.1")',
               '  (uuid "%s")' % U(self.name + "/root"),
               '  (paper "User" %s %s)' % (r2(self.w), r2(self.h)),
               '  (title_block (title "%s") (rev "0.1") (company "K155SeriesStructure"))' % self.title,
               '  (lib_symbols']
        for k in sorted(self.libs):
            out.append("    " + self.libs[k].replace("\n", "\n    "))
        out.append('  )')
        out += self.items
        out.append('  (sheet_instances (path "/" (page "1")))')
        out.append(')')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n")
        print("wrote", os.path.relpath(path, ROOT), len(self.items), "items")

# ---------------------------------------------------------------- figures
# Ported from 4000SeriesStructure (scripts/gen_sch.py) on 2026-12-24 without its figures.

import figures_ttl, figures_gates
FIGS = figures_ttl.FIGS + figures_gates.FIGS

if __name__ == "__main__":
    only = sys.argv[1:]
    for rel, w, h, title, fn in FIGS:
        if only and not any(o in rel for o in only): continue
        s = Sch(os.path.splitext(os.path.basename(rel))[0], w, h, title)
        fn(s)
        s.write(os.path.join(ROOT, rel))
    print("%d figure(s)" % len(FIGS))
