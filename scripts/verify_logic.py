#!/usr/bin/env python3
"""Check the generated schematics against what they are meant to show.

For every figure with a spec this exports a netlist with kicad-cli (into .temp/net/) and
  - gate-level figures (figures_gates.SPECS): simulates the netlist and compares the result
    with the truth table / clocked sequence in the spec;
  - transistor-level figures (figures_ttl.NETS): compares the net partition with the expected one;
  - figures of a complete chip (figures_ttl.ELEMENTS): counts transistors, diodes and resistors and
    compares the total with the number of integrated elements stated in the Soviet data sheet.
It also runs ERC on every .kicad_sch and reports anything other than the violations that are
expected in these explanatory drawings (see ERC_EXPECTED).

Usage: python scripts/verify_logic.py [path-filter ...]     (exit status 1 on any failure)
"""
import json, os, re, subprocess, sys
import xml.etree.ElementTree as ET

import figures_gates, figures_ttl
from export_svg import ROOT, find_cli

TMP = os.path.join(ROOT, ".temp", "net")
# expected in explanatory drawings: external inputs are not driven, there is no PWR_FLAG, the project
# has no symbol library table, and an I/O label often sits on a single pin
ERC_EXPECTED = {"pin_not_driven", "power_pin_not_driven", "lib_symbol_issues", "isolated_pin_label"}
SEQ = ("DFF", "DFF_R", "TFF", "DLATCH")


def load(netfile):
    """-> comps {ref: (lib, part)}, nets {name: [(ref, pin), ...]}"""
    root = ET.parse(netfile).getroot()
    comps = {c.get("ref"): (c.find("libsource").get("lib"), c.find("libsource").get("part")) for c in root.iter("comp")}
    nets = {}
    for n in root.iter("net"):
        nodes = []
        for nd in n.iter("node"):
            pin, fn = nd.get("pin"), nd.get("pinfunction", "")
            if fn.endswith("_" + pin): fn = fn[:-len(pin) - 1]     # KiCAD 10 writes e.g. "K_1"
            dev = comps[nd.get("ref")][0] == "Device" and fn not in ("", "~")
            nodes.append((nd.get("ref"), fn if dev else pin))
        nets[n.get("name").removeprefix("/")] = nodes
    return comps, nets


def AND(v): return 0 if 0 in v else (None if None in v else 1)
def OR(v): return 1 if 1 in v else (None if None in v else 0)
def XOR(v): return None if None in v else sum(v) % 2
def NOT(x): return None if x is None else 1 - x
GATES = {"AND": AND, "OR": OR, "XOR": XOR, "NAND": lambda v: NOT(AND(v)), "NOR": lambda v: NOT(OR(v))}


class Sim:
    """Zero-delay logic simulation of a netlist made of structures:* gates and flip-flop boxes."""
    def __init__(self, comps, nets):
        self.comps = comps
        self.pin_net = {(r, p): n for n, nodes in nets.items() for r, p in nodes}
        self.val = {n: None for n in nets}
        self.forced = {}
        self.state = {r: 0 for r, (_, part) in comps.items() if part in SEQ}
        self.lastc = {}

    def get(self, net):
        return self.val[net]

    def apply(self, env):
        for k in env: assert k in self.val, "no net named %r (have %s)" % (k, sorted(self.val))
        self.forced.update(env)
        for _ in range(400):
            if not self._step(): return
        raise AssertionError("simulation does not settle")

    def _step(self):
        v = lambda ref, pin: self.val[self.pin_net[(ref, pin)]]
        drive, state = {}, dict(self.state)
        def out(ref, pin, value): drive.setdefault(self.pin_net[(ref, pin)], []).append(value)
        for ref, (lib, part) in self.comps.items():
            m = re.fullmatch(r"(AND|NAND|OR|NOR|XOR)(\d)", part)
            if m: out(ref, "Y", GATES[m.group(1)]([v(ref, p) for p in "ABCDE"[:int(m.group(2))]]))
            elif part == "NOT": out(ref, "O", NOT(v(ref, "I")))
            elif part in ("TRI", "TRI_N"): out(ref, "O", v(ref, "I") if v(ref, "EN") == (1 if part == "TRI" else 0) else None)
            elif part == "Q_NPN":
                # switch model: base high and emitter low pulls the collector low, otherwise it is open
                out(ref, "C", 0 if v(ref, "B") == 1 and v(ref, "E") == 0 else None)
            elif lib == "Device": pass                                    # clamps do not change logic levels
            elif part == "DLATCH":
                if v(ref, "EN") == 1 and v(ref, "D") is not None: state[ref] = v(ref, "D")
                out(ref, "Q", self.state[ref])
            elif part in ("DFF", "DFF_R", "TFF"):
                c, last = v(ref, "C"), self.lastc.get(ref)
                if part == "TFF":
                    if last == 1 and c == 0: state[ref] = 1 - self.state[ref]
                elif last == 0 and c == 1 and v(ref, "D") is not None: state[ref] = v(ref, "D")
                if part != "DFF" and v(ref, "R") == 0: state[ref] = 0
                self.lastc[ref] = c
                out(ref, "Q", self.state[ref])
                if part != "TFF": out(ref, "QN", 1 - self.state[ref])
            elif part == "DEC24":
                g_, a, b = v(ref, "G"), v(ref, "A"), v(ref, "B")
                for i in range(4):
                    if g_ == 1: out(ref, "Y%d" % i, 1)                    # disabled: all outputs high
                    elif None in (g_, a, b): out(ref, "Y%d" % i, None)
                    else: out(ref, "Y%d" % i, 0 if a + 2 * b == i else 1)
            else: raise AssertionError("no model for %s (%s)" % (part, ref))
        new = {}
        for n, bit in self.forced.items():
            drive.setdefault(n, []).append(bit)
        for n in self.val:
            d = {x for x in drive.get(n, []) if x is not None}
            assert len(d) <= 1, "bus conflict on %s" % n
            new[n] = d.pop() if d else None
        changed = new != self.val or state != self.state
        self.val, self.state = new, state
        return changed


def export_netlist(cli, rel):
    os.makedirs(TMP, exist_ok=True)
    out = os.path.join(TMP, rel.replace("/", "__").replace(".kicad_sch", ".xml"))
    subprocess.run([cli, "sch", "export", "netlist", "--format", "kicadxml", "-o", out, os.path.join(ROOT, rel)],
                   check=True, capture_output=True)
    return out


def erc(cli, rel):
    out = os.path.join(TMP, rel.replace("/", "__").replace(".kicad_sch", ".erc.json"))
    subprocess.run([cli, "sch", "erc", "--format", "json", "--severity-all", "-o", out, os.path.join(ROOT, rel)],
                   capture_output=True)
    rep = json.load(open(out, encoding="utf-8"))
    return sorted({v["type"] for sh in rep.get("sheets", []) for v in sh.get("violations", [])} - ERC_EXPECTED)


def main(filters):
    cli = find_cli()
    want = lambda rel: not filters or any(f in rel for f in filters)
    fails = 0
    for rel, spec in figures_gates.SPECS.items():
        if not want(rel): continue
        try:
            n = spec(Sim(*load(export_netlist(cli, rel))))
            print("ok   logic  %-62s %d cases" % (rel, n))
        except AssertionError as e:
            fails += 1; print("FAIL logic  %s: %s" % (rel, e))
    for rel, groups in figures_ttl.NETS.items():
        if not want(rel): continue
        comps, nets = load(export_netlist(cli, rel))
        got = {frozenset("%s.%s" % rp for rp in nodes) for nodes in nets.values()}
        exp = {frozenset(g.split()) for g in groups}
        if got == exp: print("ok   nets   %-62s %d nets" % (rel, len(exp)))
        else:
            fails += 1
            print("FAIL nets   %s\n     missing: %s\n     unexpected: %s" % (
                rel, [sorted(x) for x in exp - got], [sorted(x) for x in got - exp]))
    for rel, n in figures_ttl.ELEMENTS.items():
        if not want(rel): continue
        comps, _ = load(export_netlist(cli, rel))
        got = sum(lib == "Device" or part.startswith("Q_") for lib, part in comps.values())
        if got == n: print("ok   parts  %-62s %d elements" % (rel, n))
        else: fails += 1; print("FAIL parts  %s: %d drawn, %d in the data sheet" % (rel, got, n))
    for sub in ("families", "patterns"):
        for dirpath, _, files in os.walk(os.path.join(ROOT, sub)):
            for f in sorted(files):
                rel = os.path.relpath(os.path.join(dirpath, f), ROOT).replace(os.sep, "/")
                if not f.endswith(".kicad_sch") or not want(rel): continue
                bad = erc(cli, rel)
                if bad: fails += 1; print("FAIL erc    %s: %s" % (rel, bad))
                else: print("ok   erc    %s" % rel)
    print("%d failure(s)" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
