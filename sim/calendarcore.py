"""sim.calendarcore - rung B113 (slice P70): parser + derived calendar model.

Reads the pinned P58-ANS production calendar text (evidence/p58_prod.txt, sha16
9e0f1a60694070c7) into structured per-boundary base records, queue chains,
founders and the r65 destroy, derives the live turn<->year mapping and the
live-label n_bases series, and parses the pinned forced-seed 30-turn traces.
Pure text; no box, /proc, gdb or game-binary load.
"""
import hashlib
import json
import re

SCHEMA = "smac-calendar/1"
FOUNDER_RE = re.compile(
    r"^  y=(\d+) r=(\d+) unit=(\d+) owner=(\d+) tile=\((\d+),(\d+)\) "
    r"result=(\d+) aipod=(\d+) podcall=(\d+) caller=(0x[0-9a-f]+) "
    r"nameptr=(0x[0-9a-f]+)$")
BLOCK_RE = re.compile(
    r"^  y=(\d+) bases=(\d+) queue_events=(\d+)"
    r"(?: FOUND result=(\d+) unit=(\d+) owner=(\d+) tile=\((\d+),(\d+)\))?$")
ROW_RE = re.compile(r"^    b(\d+) tile=\((\d+),(\d+)\) owner=(\d+) (.+)$")
TOK_RE = re.compile(r"^(-?\d+)\((.+)\)$")
ITEM0_RE = re.compile(
    r"\((\d+) b(\d+) o(\d+) \((\d+),(\d+)\) hb(-?\d+)\)")
PASS_RE = re.compile(r"^PASS P58-ANS: (\d+)/(\d+) gates  digest ([0-9a-f]{16})$")


def sha16(data):
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()[:16]


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def digest16(obj):
    return sha16(canon(obj))


def _tuples(body):
    return [tuple(int(x) for x in m.split(",") if x.strip())
            for m in re.findall(r"\((-?\d+(?:,\s*-?\d+)*)\)", body)]


def parse_prod(text):
    """Parse the pinned calendar text into structured records."""
    blocks, founders, footer, errs = [], [], {}, []
    section, cur = 0, None
    lines = text.splitlines()
    if not lines or not lines[0].startswith("P58-ANS:"):
        errs.append("header")
    for ln in lines:
        if ln.startswith("FOUNDERS "):
            section = 1
            continue
        if ln.startswith("PER-TURN PRODUCTION CALENDAR"):
            section = 2
            continue
        if ln.startswith("QUEUE SUMMARY item counts: "):
            footer["item_counts"] = {
                int(k): int(v) for k, v in
                re.findall(r"(-?\d+):(\d+)", ln.split(": ", 1)[1])}
            continue
        if ln.startswith("ITEM0 Colony Pod choices "):
            z = [(int(a), int(b), int(c), int(d), int(e), int(f))
                 for a, b, c, d, e, f in ITEM0_RE.findall(ln)]
            footer["item0"] = z
            continue
        if ln.startswith("SNAPSHOT TRANSITIONS: "):
            mc = re.search(r"counts (\{[^}]*\})", ln)
            mt = re.search(r"owner transfers \[(.*?)\];", ln)
            md = re.search(r"destroy drops \[(.*?)\]", ln)
            footer["transitions"] = {int(k): int(v) for k, v in
                                     re.findall(r"(-?\d+): (-?\d+)", mc.group(1))
                                     } if mc else {}
            footer["owner_transfers"] = _tuples(mt.group(1)) if mt else []
            footer["drops"] = _tuples(md.group(1)) if md else []
            continue
        if ln.startswith("HEADS: "):
            footer["heads_raw"] = ln
            continue
        if ln.startswith("PASS P58-ANS:"):
            m = PASS_RE.match(ln)
            footer["pass"] = (int(m.group(1)), int(m.group(2)), m.group(3)) if m else None
            continue
        if section == 1:
            m = FOUNDER_RE.match(ln)
            if m:
                g = m.groups()
                founders.append({
                    "year": int(g[0]), "round": int(g[1]), "unit": int(g[2]),
                    "owner": int(g[3]), "tile": [int(g[4]), int(g[5])],
                    "result": int(g[6]), "aipod": int(g[7]),
                    "podcall": int(g[8]), "caller": g[9], "nameptr": g[10]})
            elif ln.strip() and not ln.startswith(" "):
                errs.append("founders:" + ln[:30])
            continue
        if section == 2:
            m = BLOCK_RE.match(ln)
            if m:
                found = None
                if m.group(4) is not None:
                    found = {"result": int(m.group(4)), "unit": int(m.group(5)),
                             "owner": int(m.group(6)),
                             "tile": [int(m.group(7)), int(m.group(8))]}
                cur = {"year": int(m.group(1)), "bases": int(m.group(2)),
                       "queue_events_decl": int(m.group(3)), "found": found,
                       "rows": []}
                blocks.append(cur)
                continue
            m = ROW_RE.match(ln)
            if m and cur is not None:
                toks = m.group(5).split("->")
                items = []
                for tk in toks[1:]:
                    mm = TOK_RE.match(tk)
                    if not mm:
                        errs.append("chain:" + ln[:40])
                        break
                    items.append({"item": int(mm.group(1)), "name": mm.group(2)})
                cur["rows"].append({
                    "base": int(m.group(1)),
                    "tile": [int(m.group(2)), int(m.group(3))],
                    "owner": int(m.group(4)),
                    "head_before": int(toks[0]), "chain": items})
            elif ln.strip():
                errs.append("calendar:" + ln[:30])
            continue
    return {"blocks": blocks, "founders": founders, "footer": footer,
            "errors": errs}


def events(parsed):
    """Map parsed founders + destroy drop to round/live-turn labels.

    The live turn is anchored on the parsed boundary year of the event:
    founders carry their FOUND row year (2100+round); the destroy's event year
    is one before its drop boundary (a base gone at boundary 2166 was destroyed
    at round 65 = event year 2165). live_turn = event_year - 2150 = round - 50.
    """
    founders = []
    for f in parsed["founders"]:
        founders.append({
            "kind": "founder", "round": f["round"],
            "event_year": f["year"],
            "live_turn": f["year"] - 2150,
            "boundary_year": f["year"], "unit": f["unit"],
            "owner": f["owner"], "tile": f["tile"], "result": f["result"]})
    destroy = None
    drops = parsed["footer"].get("drops", [])
    if drops:
        y, x, yy, owner = drops[0]
        drop_round = y - 2100          # boundary year of the snapshot after the drop
        destroy = {"kind": "destroy", "round": drop_round - 1,
                   "event_year": y - 1, "drop_boundary": y,
                   "live_turn": (y - 1) - 2150, "tile": [x, yy],
                   "owner": owner}
    return {"founders": founders, "destroy": destroy}


def build_mapping(parsed):
    """Live turn k <-> boundary year 2150+k (k=1..30), plus event turns."""
    ev = events(parsed)
    years = [b["year"] for b in parsed["blocks"]]
    mapping = {
        "rule": ("live_turn k (1..30) <-> boundary year 2150+k; round = 2100+year;"
                 " founder/destroy live_turn = round-50; trace turn t (0..29) has"
                 " year_before 2150+t and year_after 2151+t"),
        "turns": [[k, 2150 + k] for k in range(1, len(years) + 1)],
        "boundary_years": years,
        "founder_live_turns": [f["live_turn"] for f in ev["founders"]],
        "destroy_live_turn": ev["destroy"]["live_turn"] if ev["destroy"] else None,
        "events": [[f["kind"], f["round"], f["live_turn"], f["event_year"]]
                   for f in ev["founders"]]
                  + ([[ev["destroy"]["kind"], ev["destroy"]["round"],
                       ev["destroy"]["live_turn"], ev["destroy"]["event_year"]]]
                     if ev["destroy"] else []),
    }
    return mapping


def build_series(parsed):
    """Law-derived live-label n_bases series: boundary year 2150+k, k=1..30.

    n_bases(year 2150+k) = initial boundary count + founders with live_turn < k
    - destroys with live_turn < k.
    """
    ev = events(parsed)
    initial = parsed["blocks"][0]["bases"]
    out = []
    for i, b in enumerate(parsed["blocks"]):
        k = i + 1
        n = initial
        n += sum(1 for f in ev["founders"] if f["live_turn"] < k)
        if ev["destroy"] and ev["destroy"]["live_turn"] < k:
            n -= 1
        out.append({"live_turn": k, "year": 2150 + k, "n_bases": n,
                    "header_bases": b["bases"], "header_year": b["year"]})
    return out


def parse_trace(text):
    rows = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        rec = json.loads(ln)
        if "turn" in rec and "state_after" in rec:
            rows.append({
                "turn": rec["turn"],
                "year_before": rec["year_before"],
                "year_after": rec["year_after"],
                "n_before": rec["state_before"]["n_bases"],
                "n_after": rec["state_after"]["n_bases"]})
    return rows
