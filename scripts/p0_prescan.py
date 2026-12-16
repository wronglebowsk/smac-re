#!/usr/bin/env python3
"""p0_prescan.py — the glsmac pre-scan behind docs/ADOPT-VS-BUILD.md (s345, Tier C).

Measures the LOCAL clone ~/reverse/smac/glsmac (gitignored) and writes numbered lines to
evidence/p0_prescan_s345.txt so the ADOPT-VS-BUILD table can cite `evidence/p0_prescan_s345.txt:<n>`.
It is an INVENTORY, not the P0 spike: running/building/probing glsmac is the P0 session's job.

    python3 scripts/p0_prescan.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLS = os.path.join(ROOT, "glsmac")
OUT = os.path.join(ROOT, "evidence", "p0_prescan_s345.txt")


def walk(ext=None):
    out = []
    for dp, _dn, fn in os.walk(os.path.join(GLS, "src")):
        for f in fn:
            if ext is None or f.endswith(ext):
                out.append(os.path.join(dp, f))
    return out


def loc(paths):
    n = 0
    for p in paths:
        try:
            n += open(p, "rb").read().count(b"\n")
        except OSError:
            pass
    return n


def git(*a):
    return subprocess.run(["git"] + list(a), cwd=GLS, capture_output=True, text=True).stdout.strip()


def main():
    rows = ["S345 P0 pre-scan of ~/reverse/smac/glsmac (scripts/p0_prescan.py) — inventory only"]
    if not os.path.isdir(GLS):
        rows.append("glsmac_clone_present=False")
        open(OUT, "w").write("\n".join(rows) + "\n")
        print("\n".join(rows))
        return 0
    rows.append("glsmac_clone_present=True")
    rows.append("last_commit=%s %s" % (git("log", "-1", "--format=%h"), git("log", "-1", "--format=%ci")[:19]))
    files = [os.path.join(dp, f) for dp, _dn, fn in os.walk(GLS) if "/.git" not in dp for f in fn]
    rows.append("files_all=%d" % len(files))
    cpp = walk(".cpp")
    rows.append("src_files=%d src_cpp=%d src_cpp_loc=%d" % (len(walk()), len(cpp), loc(cpp)))
    be = [p for p in cpp if "/game/backend/" in p]
    rows.append("backend_cpp=%d backend_cpp_loc=%d" % (len(be), loc(be)))
    rows.append("backend_dirs=%s" % ",".join(sorted(d for d in os.listdir(os.path.join(GLS, "src", "game", "backend"))
                                                     if os.path.isdir(os.path.join(GLS, "src", "game", "backend", d)))))
    gls = []
    for dp, _dn, fn in os.walk(os.path.join(GLS, "GLSMAC_data")):
        for f in fn:
            if ".gls" in f:
                gls.append(os.path.join(dp, f))
    du = sum(os.path.getsize(p) for p in gls) if gls else 0
    rows.append("gls_js_files=%d gls_bytes=%d" % (len(gls), du))
    rows.append("gls_game_scripts=%s" % ",".join(sorted(os.path.basename(p) for p in gls if "/game/" in p)))
    binp = os.path.join(GLS, "build", "bin", "GLSMAC")
    rows.append("prebuilt_bin_present=%s bytes=%s" % (os.path.exists(binp),
                                                      os.path.getsize(binp) if os.path.exists(binp) else 0))
    cache = os.path.join(GLS, "build", "CMakeCache.txt")
    home = ""
    for ln in open(cache, errors="replace") if os.path.exists(cache) else []:
        if ln.startswith("CMAKE_HOME_DIRECTORY:"):
            home = ln.strip().split("=", 1)[1]
    rows.append("cmake_cache_home=%s (== current path: %s)" % (home, home == GLS))
    miss = []
    if os.path.exists(binp):
        r = subprocess.run(["ldd", binp], capture_output=True, text=True)
        miss = [ln.strip() for ln in r.stdout.splitlines() if "not found" in ln]
    rows.append("ldd_not_found=%d first=%s" % (len(miss), miss[0][:60] if miss else "-"))
    txt = []
    for dp, _dn, fn in os.walk(GLS):
        if "/.git" in dp:
            continue
        for f in fn:
            if f.endswith((".cpp", ".h", ".gls.js")):
                try:
                    txt.append(open(os.path.join(dp, f), errors="replace").read().lower())
                except OSError:
                    pass
    blob = "\n".join(txt)
    rows.append("grep_research=%d grep_combat=%d grep_ai_word=%d (word-scan over cpp+h+gls.js)" % (
        len(re.findall(r"research", blob)), len(re.findall(r"combat", blob)),
        len(re.findall(r"\bai\b", blob))))
    open(OUT, "w", encoding="utf-8").write("\n".join(rows) + "\n")
    for i, r in enumerate(rows, 1):
        print("%2d %s" % (i, r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
