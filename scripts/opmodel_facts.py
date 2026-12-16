#!/usr/bin/env python3
"""opmodel_facts.py — the measured numbers operating model v2 rests on (s345, Tier C).

Every quantitative claim in docs/OPERATING-MODEL.md / ROADMAP.md that justified the change is
recomputed here from the repo itself and written to evidence/opmodel_s345.txt as NUMBERED lines so
the prose can cite `evidence/opmodel_s345.txt:<n>`.

    python3 scripts/opmodel_facts.py            # write evidence/opmodel_s345.txt
    python3 scripts/opmodel_facts.py --print    # stdout only
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "evidence", "opmodel_s345.txt")


def git(*a):
    return subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout


def py_lines(pat):
    files = git("ls-files", pat).split()
    n = 0
    for f in files:
        with open(os.path.join(ROOT, f), "rb") as fh:
            n += fh.read().count(b"\n")
    return len(files), n


def status(mid):
    txt = open(os.path.join(ROOT, "MILESTONES.md"), encoding="utf-8").read()
    for ln in txt.splitlines():
        m = re.match(r"\|\s*%s\s*\|([^|]*)\|([^|]*)\|" % re.escape(mid), ln)
        if m:
            return m.group(2).strip().replace("*", "")[:40]
    return "row-not-found"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", dest="to_stdout", action="store_true")
    a = ap.parse_args(argv)
    rows = git("log", "--format=%s%x1f%ci").splitlines()
    subj = [r.split("\x1f")[0] for r in rows]
    dates = [r.split("\x1f")[1][:10] for r in rows]
    n_b = sum(1 for s in subj if re.match(r"^B\d+\b", s))
    n_m = sum(1 for s in subj if re.match(r"^M\d+\b", s))
    f_scripts, l_scripts = py_lines("scripts/*.py")
    f_sim, l_sim = py_lines("sim/*.py")
    named = open(os.path.join(ROOT, "NAMED.md"), encoding="utf-8").read()
    blocks_364_393 = sum(1 for m in re.finditer(r"^## M(\d+)", named, re.M)
                         if 364 <= int(m.group(1)) <= 393)
    headless_doc = open(os.path.join(ROOT, "sim", "headless.py"), encoding="utf-8").read()
    rows_out = [
        "S345 operating-model facts (scripts/opmodel_facts.py)",
        "commits_total=%d" % len(rows),
        "build_commits_subject_B=%d" % n_b,
        "analyse_commits_subject_M=%d" % n_m,
        "history_span=%s..%s (oldest=last line)" % (dates[-1], dates[0]),
        "scripts_py_lines=%d (%d files)" % (l_scripts, f_scripts),
        "sim_py_lines=%d (%d files)" % (l_sim, f_sim),
        "ratio_scripts_over_sim=%.2f" % (l_scripts / max(1, l_sim)),
        "milestones_status C4=%s" % status("C4"),
        "milestones_status C5=%s" % status("C5"),
        "milestones_status C6=%s" % status("C6"),
        "milestones_status U1=%s" % status("U1"),
        "milestones_status U2=%s" % status("U2"),
        "milestones_status R2=%s" % status("R2"),
        "sim_play_py_present=%s" % os.path.exists(os.path.join(ROOT, "sim", "play.py")),
        "sim_headless_no_ai_clause=%s" % ("never move" in headless_doc),
        "named_blocks_M364_M393=%d" % blocks_364_393,
    ]
    out = "\n".join(rows_out) + "\n"
    if a.to_stdout:
        sys.stdout.write(out)
    else:
        open(OUT, "w", encoding="utf-8").write(out)
        print("wrote %s (%d lines)" % (OUT, len(rows_out)))
        for i, r in enumerate(rows_out, 1):
            print("%2d %s" % (i, r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
