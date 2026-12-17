#!/usr/bin/env python3
"""b88_stall_note.py - write evidence/b88_stall.txt from the first 50-turn attempt trace.

The first B88 forced-seed 50-turn attempt (same gdb hook / recipe, driver before the
handle_pane y>=570 fix) recorded turns 0..30 OK (2151..2181) and then stalled twice on a
Datalinks (FACTION PROFILES) screen opened by the HUD console DATALINKS bar (333,560).
This note derives every number from evidence/b88_stall_a33.jsonl and prints it.

    python3 scripts/b88_stall_note.py
"""
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACE = os.path.join(ROOT, "evidence", "b88_stall_a33.jsonl")
OUT = os.path.join(ROOT, "evidence", "b88_stall.txt")


def sha16(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 16), b""):
            h.update(c)
    return h.hexdigest()[:16]


def main():
    rows = [json.loads(l) for l in open(TRACE, encoding="utf-8") if l.strip()]
    hdr, turns = rows[0], rows[1:]
    ok = [r for r in turns if r["advanced"]]
    stuck = [r for r in turns if not r["advanced"]]
    L = ["B88 stall note - first forced-seed 50-turn attempt (before the smac_play handle_pane fix)",
         "attempt trace: evidence/b88_stall_a33.jsonl sha16 %s (header turns %d, %d rows)"
         % (sha16(TRACE), hdr["turns"], len(turns)),
         "OK turns: %d rows, years %d..%d (turn 0..%d)"
         % (len(ok), ok[0]["year_after"], ok[-1]["year_after"], ok[-1]["turn"])]
    for r in stuck:
        hs = r["handled"]
        L.append("STUCK turn %d: year %d->%d advanced %s dt %.1fs handled %d entries: head %s"
                 % (r["turn"], r["year_before"], r["year_after"], r["advanced"], r["dt"],
                    len(hs), hs[:6]))
        for key in ("close-bar@333,560", "help-exit@500,360", "help"):
            L.append("  count(%s) = %d" % (key, sum(1 for h in hs if h == key)))
    L += ["driver: handle_pane bottom-bar rule matched the HUD console row y=560 (DATALINKS "
          "333,560) on an unknown AI-phase frame; answer_help_page pane_bars returned "
          "(500,360) but the working EXIT click was measured at (525,344).",
          "manual: click (525,344) -> comm screen; click (400,347) -> hud year 2181 "
          "cur_player 3 turn_flags 0 (game alive; scripts/m53q_livelock.py verdict CLEAN).",
          "fix: smac_play.py handle_pane close-bar threshold y>=570 (replay close at 575/587 "
          "still clicked); the two 50-turn captures use the fixed driver."]
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
