"""sim.rngledgercore - pure law for rung B108 (slice P66): the forced-seed
per-turn RNG ledger joining B95 boundary states, B101 call-site histogram and
B102 draw values into one per-interval event list (107 events, 12 intervals).

Sources (all committed evidence, pure text):
  B95  evidence/b95_draws.txt      per-interval lcg_steps + 13 boundary states
  B101 evidence/b101_drawcalls.txt G3 per-turn per-site histogram (23 rows)
  B102 evidence/b102_rngreplay.txt per-interval reconstructed draw values

RECONSTRUCTION RULE R-ORD1 (stated, NOT a hook fact): B101 pins per-interval
site COUNTS only.  Each interval's sites are taken in ascending site-address
order, each site occupies `count` consecutive positions, and the interval's B102
draw values fill positions 0..n-1 in B102 draw order.  The ordering is a
deterministic reconstruction, NOT the literal hook-log order.

Stdlib only; no box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import json
import re

R_ORD1 = ("R-ORD1: within-interval events are blocks by ascending site address, "
          "positions 0..n-1 in B102 draw order (deterministic reconstruction, "
          "NOT the literal hook-log order)")
HIST_RE = re.compile(r"^\s*(\d+)\s+(0x[0-9a-fA-F]+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\d+)\s*$")
B102_ROW_RE = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([0-9a-f]{16})\s*$")


def sha16(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def parse_b101_hist(text):
    """The 23 G3 histogram rows of evidence/b101_drawcalls.txt:13-37."""
    out, ing = [], False
    for ln in text.splitlines():
        if ln.startswith("G3  per-turn LCG call-site histogram"):
            ing = True
            continue
        if ing and ln.startswith("per-turn advances"):
            break
        if ing:
            m = HIST_RE.match(ln)
            if m:
                out.append({"turn": int(m.group(1)), "site": int(m.group(2), 16),
                            "via": m.group(3), "kind": m.group(4),
                            "caller": m.group(5), "count": int(m.group(6))})
    return out


def parse_b102_table(text):
    """Per-interval values table of evidence/b102_rngreplay.txt:20-32."""
    out = {}
    for ln in text.splitlines():
        m = B102_ROW_RE.match(ln)
        if not m or m.group(8) == "0" * 16:
            continue
        out[int(m.group(1))] = {"year": int(m.group(2)), "n": int(m.group(4)),
                                "first": int(m.group(5)), "last": int(m.group(6)),
                                "distinct": int(m.group(7)), "sha16": m.group(8)}
    return out


def hist_sha16(rows):
    """B101's histogram digest form (sim.drawcallscore.hist_sha16)."""
    return sha16("\n".join("%d|0x%x|%s|%s|%s|%d"
                           % (r["turn"], r["site"], r["via"], r["kind"], r["caller"],
                              r["count"]) for r in rows))


def site_callers(rows):
    """Sorted unique site -> caller fn map from the histogram rows."""
    out = {}
    for r in rows:
        out[r["site"]] = r["caller"]
    return out


def per_interval_blocks(rows):
    """turn -> [(site, caller, count)] in ascending site order (the table order)."""
    by = {}
    for r in rows:
        by.setdefault(r["turn"], []).append((r["site"], r["caller"], r["count"]))
    return {k: sorted(v) for k, v in by.items()}


def r_ord1_blocks(hist_rows, turn):
    """R-ORD1 block order for one interval: ascending (site, caller, count)."""
    return sorted((r["site"], r["caller"], r["count"]) for r in hist_rows
                  if r["turn"] == turn)


def build_events(hist_rows, values, turn):
    """Event list for one interval from blocks in the GIVEN order.

    R-ORD1 ordering is owned by r_ord1_blocks(); callers pass its output.
    Returns [{"interval", "position", "site", "caller", "value"}].
    """
    blocks = [(r["site"], r["caller"], r["count"]) for r in hist_rows
              if r["turn"] == turn]
    seq = []
    for site, caller, cnt in blocks:
        seq.extend([(site, caller)] * cnt)
    ev = []
    for p, v in enumerate(values):
        site, caller = seq[p] if p < len(seq) else (None, None)
        ev.append({"interval": turn, "position": p,
                   "site": ("0x%x" % site) if site is not None else None,
                   "caller": caller, "value": v})
    return ev


def value_sha16(values):
    return sha16(",".join(str(v) for v in values))


def values_digest(intervals):
    """Digest over all interval value lists (same object as B102 artifact)."""
    return sha16(json.dumps([[iv["turn"], list(iv["values"])] for iv in intervals],
                            sort_keys=True, separators=(",", ":")))


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":"))


def digest_of(art):
    return sha16(blob_of(art))
