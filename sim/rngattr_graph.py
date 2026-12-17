"""sim.rngattr_graph - B96 static caller graph + reachability over ghidra_out.

Parses every shard into function nodes (`// ==== NAME @ 0xADDR size=N`) with
comment-stripped code bodies, builds caller -> callee edges from call tokens
whose identifier is a defined function name, and BFS-reaches consumers from
the pinned turn-loop / AI roots.  Pure text reads; no box, no /proc.
"""
import hashlib
import re

from . import rngcensus as rc

HEADER_RE = rc.HEADER_RE
CALL_RX = re.compile(r"(?<![A-Za-z0-9_])([A-Za-z_][A-Za-z0-9_]*)\s*\(")
ROOTS = ("FUN_00522240", "FUN_00522850", "FUN_0055f650", "FUN_00556690")
ROOT_ROLES = {
    "FUN_00522240": "turn_loop",
    "FUN_00522850": "main",
    "FUN_0055f650": "ai_hub",
    "FUN_00556690": "ai_strategy",
}
ROLE_NAMES = ("crt_rand", "lcg_draw", "lcg_seed", "lcg_state")


def parse_text(text, fname="<mem>"):
    """Return one entry per function header in `text` (code bodies stripped)."""
    lines = text.splitlines()
    code, inc = [], False
    for raw in lines:
        c, _cmt, inc = rc.split_code_comment(raw, inc)
        code.append(c)
    hs = []
    for i, s in enumerate(lines):
        m = HEADER_RE.match(s)
        if m:
            hs.append((i, m.group(1), m.group(2), int(m.group(3))))
    out = []
    for hi, (st, fn, addr, size) in enumerate(hs):
        en = hs[hi + 1][0] if hi + 1 < len(hs) else len(lines)
        out.append({"file": fname, "line": st + 1, "fn": fn, "addr": addr,
                    "size": size, "body": "\n".join(code[st:en])})
    return out


def parse_corpus():
    entries = []
    for name in rc.shard_files():
        entries.extend(parse_text(rc.rd("ghidra_out/" + name), name))
    return entries


def build_graph(entries):
    names = {e["fn"] for e in entries}
    raw = {}
    for e in entries:
        s = raw.setdefault(e["fn"], set())
        for m in CALL_RX.finditer(e["body"]):
            c = m.group(1)
            if c in names and c != e["fn"]:
                s.add(c)
    edges = {fn: sorted(cs) for fn, cs in raw.items() if cs}
    ed = "\n".join(a + ">" + b for a in sorted(edges) for b in edges[a])
    cnt = {}
    for e in entries:
        cnt[e["fn"]] = cnt.get(e["fn"], 0) + 1
    dups = sorted((fn, n) for fn, n in cnt.items() if n > 1)
    return {"entries": entries, "names": names, "edges": edges,
            "headers": len(entries), "distinct": len(names),
            "duplicate_groups": len(dups), "duplicates": dups,
            "edge_count": sum(len(v) for v in edges.values()),
            "nodes_out": len(edges),
            "edge_digest": hashlib.sha256(ed.encode("utf-8")).hexdigest()[:16],
            "edge_bytes": len(ed)}


def bfs(roots, edges):
    dist, parent, q = {}, {}, []
    for r in roots:
        dist[r] = 0
        parent[r] = None
        q.append(r)
    i = 0
    while i < len(q):
        f = q[i]
        i += 1
        for c in edges.get(f, []):
            if c not in dist:
                dist[c] = dist[f] + 1
                parent[c] = f
                q.append(c)
    return dist, parent


def witness(fn, parent):
    path = []
    cur = fn
    while cur is not None:
        path.append(cur)
        cur = parent.get(cur)
    path.reverse()
    return path


def attribute(rows, entries, graph, dist, parent):
    """Per-consumer-function attribution rows from census sites + graph."""
    info = {}
    for e in entries:
        info.setdefault(e["fn"], e)
    by_fn = {}
    for r in rows:
        d = by_fn.setdefault(r["fn"], {k: 0 for k in ROLE_NAMES})
        d[r["role"]] += 1
    callers = {}
    for a, cs in graph["edges"].items():
        for b in cs:
            callers[b] = callers.get(b, 0) + 1
    out = []
    for fn, counts in by_fn.items():
        e = info.get(fn, {})
        lcg = counts["lcg_draw"] + counts["lcg_seed"]
        out.append({
            "fn": fn, "addr": e.get("addr", "?"), "file": e.get("file", "?"),
            "line": e.get("line", 0), "sites": sum(counts.values()),
            "crt_rand": counts["crt_rand"], "lcg_draw": counts["lcg_draw"],
            "lcg_seed": counts["lcg_seed"], "lcg_state": counts["lcg_state"],
            "lcg_total": lcg, "reachable": fn in dist,
            "dist": dist.get(fn), "callers": callers.get(fn, 0),
            "witness": witness(fn, parent) if fn in dist else [],
        })
    out.sort(key=lambda r: (-r["crt_rand"], -r["lcg_total"],
                            -r["sites"], r["fn"]))
    return out


def role_summary(attr):
    out = {}
    for role in ROLE_NAMES:
        fns = [r for r in attr if r[role]]
        rch = [r for r in fns if r["reachable"]]
        out[role] = {
            "sites": sum(r[role] for r in attr), "fns": len(fns),
            "reach_sites": sum(r[role] for r in rch), "reach_fns": len(rch),
            "unreach_sites": sum(r[role] for r in fns if not r["reachable"]),
            "unreach_fns": len([r for r in fns if not r["reachable"]]),
        }
    return out
