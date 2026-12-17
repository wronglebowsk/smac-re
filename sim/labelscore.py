"""sim.labelscore - trace label-consistency audit core (rung B120, slice P76).

Year-advance-at-start convention (documented in BUILD_SPINE.md §B120): a trace
row's state_after snapshot is stamped with the boundary year Y = 2151 + turn;
the year advance is booked at the START of the turn (state_before.year =
2150 + turn -> state_after.year = 2151 + turn), so live turn = Y - 2151.

A delta row carries an n_bases change when the count differs between
consecutive rows t-1 and t.  It is FLAGGED when the capture boundary series
L[Y] disagrees with the row's count at its timestamp label Y:
L[state_after.year(t)] != state_after.n_bases(t).  The corrected live-turn
label is the first boundary year Y >= label with L[Y] == the row's count
(live turn Y - 2151).  With no capture, L is the trace's own per-row series
(flag test vacuous) and only chronology/continuity/delta anomalies are listed.
"""
import json
import os

YEAR0 = 2150


def load_trace(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def turn_rows(rows):
    return [r for r in rows if "state_after" in r and "state_before" in r]


def series_from_counts(counts):
    """counts: {year: n_bases} -> sorted list of [year, n] pairs hashable."""
    return [[int(y), int(counts[y])] for y in sorted(counts)]


def series_from_trace(trows):
    return {int(r["state_after"]["year"]): int(r["state_after"]["n_bases"])
            for r in trows}


def _delta_field_ok(r):
    """The row's delta dict, when present, agrees with state_before/state_after."""
    d = r.get("delta")
    if d is None:
        return True
    sb, sa = r["state_before"], r["state_after"]
    for k, v in d.items():
        if k not in sb or k not in sa:
            return False
        if list(v) != [sb[k], sa[k]]:
            return False
    for k in sb:
        if sb[k] != sa[k] and k not in d:
            return False
    return True


def audit_trace(trows, capture_counts=None):
    """Audit one trace's turn rows; capture_counts None -> self-reference.

    Returns dict with deltas (every change row with flag + corrected label),
    flagged (row turns), anomalies (row turns), series (derived L if self).
    """
    if not trows:
        return {"rows": 0, "deltas": [], "flagged": [], "anomalies": [],
                "series": []}
    self_series = capture_counts is None
    L = series_from_trace(trows) if self_series else {
        int(y): int(v) for y, v in capture_counts.items()}
    anomalies = []
    deltas = []
    prev = int(trows[0]["state_before"]["n_bases"])
    for i, r in enumerate(trows):
        tb, ta = int(r["turn"]), i
        sb, sa = r["state_before"], r["state_after"]
        yb, ya = int(sb["year"]), int(sa["year"])
        a, b = int(sb["n_bases"]), int(sa["n_bases"])
        anom = False
        if tb != ta or yb != YEAR0 + ta or ya != 2151 + ta:
            anom = True
        if i > 0 and sb != trows[i - 1]["state_after"]:
            anom = True
        if not _delta_field_ok(r):
            anom = True
        if b != a and r.get("delta") is not None and not r.get("delta"):
            anom = True
        if anom:
            anomalies.append(tb)
        if b != prev:
            flagged = L.get(ya) != b
            corr = None
            if flagged:
                cands = [y for y in sorted(L) if y >= ya and L[y] == b]
                if cands:
                    corr = {"boundary_year": cands[0],
                            "live_turn": cands[0] - 2151}
            deltas.append({
                "turn": tb, "label_year": ya, "prev": prev, "new": b,
                "delta": b - prev, "flagged": bool(flagged),
                "corrected": corr,
            })
        prev = b
    corrected = []
    for d in deltas:
        c = d["corrected"]
        if d["flagged"] and c is not None:
            corrected.append({"turn": d["turn"], "boundary_year": c["boundary_year"],
                              "live_turn": c["live_turn"]})
    return {
        "rows": len(trows),
        "deltas": deltas,
        "flagged": [d["turn"] for d in deltas if d["flagged"]],
        "corrected": corrected,
        "anomalies": anomalies,
        "series": [list(x) for x in series_from_counts(L)],
        "self_reference": self_series,
    }
