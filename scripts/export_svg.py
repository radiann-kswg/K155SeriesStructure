#!/usr/bin/env python3
"""Re-export every .kicad_sch under families/ and patterns/ to <dir>/svg/<name>.svg.

Usage: python scripts/export_svg.py [path-filter ...]
The SVGs are committed so the Markdown renders on GitHub without KiCAD.
kicad-cli is taken from $KICAD_CLI, then PATH, then the default Windows install path.
"""
import os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_WIN = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"


def find_cli():
    for c in (os.environ.get("KICAD_CLI"), shutil.which("kicad-cli"), DEFAULT_WIN):
        if c and os.path.exists(c):
            return c
    sys.exit("kicad-cli not found; set KICAD_CLI")


def main(filters):
    cli = find_cli()
    done = 0
    for sub in ("families", "patterns"):
        for dirpath, _, files in os.walk(os.path.join(ROOT, sub)):
            for f in sorted(files):
                if not f.endswith(".kicad_sch"):
                    continue
                src = os.path.join(dirpath, f)
                if filters and not any(x in os.path.relpath(src, ROOT) for x in filters):
                    continue
                out = os.path.join(dirpath, "svg")
                os.makedirs(out, exist_ok=True)
                subprocess.run([cli, "sch", "export", "svg", "--exclude-drawing-sheet", "--no-background-color",
                                "--output", out, src], check=True)
                svg = os.path.join(out, f[: -len(".kicad_sch")] + ".svg")
                assert os.path.exists(svg), svg
                # drop the export timestamp kicad-cli puts in <title> so re-exports do not dirty git
                s = open(svg, encoding="utf-8").read()
                open(svg, "w", encoding="utf-8", newline="\n").write(re.sub(r" date \d{4}-\d\d-\d\dT[\d:]+ ", " ", s, count=1))
                print("ok", os.path.relpath(svg, ROOT))
                done += 1
    print("%d svg exported" % done)


if __name__ == "__main__":
    main(sys.argv[1:])
