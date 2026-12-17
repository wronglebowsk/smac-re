"""sim.rngattr - rung B96 (slice P54): static RNG draw attribution (BUILD_SPINE.md B96).

Re-derives the B89 census (272 sites, 91 enclosing functions) and builds a
static caller graph from the ghidra_out shard dump call-site bytes, BFS from
the pinned turn-loop / AI roots, and attributes every site to a consumer function
with distance, witness path, caller count and CRT-vs-LCG ranking.

  python3 -u -m sim.rngattr  ->  PASS B96: <n>/<n> gates  digest <hex16>
  writes evidence/b96_rngattr.txt.  Pure text reads; no box, no /proc.
"""
import argparse
import hashlib
import json
import os
import sys

from . import rngattr_graph as G
from . import rngattr_pins as pins
from . import rngcensus as rc
from . import rngcensus_pins as rp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b96_rngattr.txt")
SCHEMA = "smac-rngattr/1"


def sha16(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def build_all():
    cen = rc.build_all()
    rows = cen["scan"]["rows"]
    entries = G.parse_corpus()
    graph = G.build_graph(entries)
    dist, parent = G.bfs(G.ROOTS, graph["edges"])
    attr = G.attribute(rows, entries, graph, dist, parent)
    first = {}
    for e in entries:
        first.setdefault(e["fn"], e)
    roots = []
    for fn in G.ROOTS:
        e = first.get(fn, {})
        roots.append({"fn": fn, "role": G.ROOT_ROLES[fn], "file": e.get("file"),
                      "line": e.get("line"), "addr": e.get("addr"),
                      "size": e.get("size")})
    root_fn_counts, root_cons = {}, {}
    cfs = {r["fn"] for r in attr}
    for fn in G.ROOTS:
        dd, _p = G.bfs([fn], graph["edges"])
        root_fn_counts[fn] = len(dd)
        root_cons[fn] = sum(1 for f in cfs if f in dd)
    reach = {
        "reach_functions": len(dist), "max_dist": max(dist.values()),
        "consumers": len(attr),
        "reach_consumers": sum(1 for r in attr if r["reachable"]),
        "unreach_consumers": sum(1 for r in attr if not r["reachable"]),
        "root_functions": root_fn_counts, "root_consumers": root_cons,
        "dist_hist": {},
    }
    for r in attr:
        if r["reachable"]:
            k = str(r["dist"])
            reach["dist_hist"][k] = reach["dist_hist"].get(k, 0) + 1
    art = {
        "schema": SCHEMA,
        "census": {"shards": cen["scan"]["shards"],
                   "functions": cen["scan"]["functions"],
                   "sites": len(rows),
                   "roles": rc.role_counts(rows),
                   "distinct_fns": len({r["fn"] for r in rows}),
                   "digest": cen["digest"]},
        "roots": roots,
        "graph": {"headers": graph["headers"], "names": graph["distinct"],
                  "duplicate_groups": graph["duplicate_groups"],
                  "edges": graph["edge_count"], "nodes_out": graph["nodes_out"],
                  "edge_digest": graph["edge_digest"]},
        "reach": reach,
        "roles": G.role_summary(attr),
        "attribution": attr,
    }
    blob = rc.blob_of(art)
    return {"art": art, "blob": blob, "digest": sha16(blob),
            "entries": entries, "graph": graph, "rows": rows,
            "dist": dist, "parent": parent, "attr": attr, "census": cen}


def gate_g0(st):
    c = rc.build_all()
    sc = c["scan"]
    rows = sc["rows"]
    keys = tuple(rc.key_of(r) for r in rows)
    ok = (sc["shards"] == pins.CENSUS_SHARDS
          and sc["functions"] == pins.CENSUS_FUNCTIONS
          and len(rows) == pins.CENSUS_SITES
          and len({r["fn"] for r in rows}) == pins.CENSUS_DISTINCT_FNS
          and rc.role_counts(rows) == pins.CENSUS_ROLE_COUNTS
          and keys == rp.SITE_KEYS
          and c["digest"] == pins.CENSUS_DIGEST_PIN)
    return ok, "census %d shards/%d headers/%d sites/91 fns digest %s == pins" % (
        sc["shards"], sc["functions"], len(rows), c["digest"])


def gate_g1(st):
    g = st["graph"]
    edges = g["edges"]
    ok = (g["headers"] == pins.GRAPH_HEADERS
          and g["distinct"] == pins.GRAPH_NAMES
          and g["duplicate_groups"] == pins.GRAPH_DUPLICATE_GROUPS
          and g["edge_count"] == pins.GRAPH_EDGES
          and g["nodes_out"] == pins.GRAPH_NODES_OUT
          and g["edge_digest"] == pins.EDGE_DIGEST_PIN)
    anchors = ("FUN_00521070" in edges.get("FUN_00522240", [])
               and "FUN_00521ee0" in edges.get("FUN_00522240", [])
               and "FUN_00522240" in edges.get("FUN_00522850", []))
    first = {}
    for e in st["entries"]:
        first.setdefault(e["fn"], e)
    roots_ok = True
    for fn, (f, ln, addr, size, _role) in pins.ROOTS_PIN.items():
        e = first.get(fn)
        if not e or (e["file"], e["line"], e["addr"], e["size"]) != (f, ln, addr, size):
            roots_ok = False
        if sum(1 for x in st["entries"] if x["fn"] == fn) != 1:
            roots_ok = False
    fake = """// ==== FAKE_A @ 0x1000 size=30
void FAKE_A(void)
{
  // FAKE_C();
  /* FAKE_C(); */
  FAKE_B();
}
// ==== FAKE_B @ 0x2000 size=10
void FAKE_B(void)
{
  return;
}
// ==== FAKE_C @ 0x3000 size=10
void FAKE_C(void)
{
  UNKNOWN_X();
}
"""
    ent = G.parse_text(fake, "<fake>")
    gr = G.build_graph(ent)
    pc_ok = (gr["edges"] == {"FAKE_A": ["FAKE_B"]} and len(ent) == 3)
    return (ok and anchors and roots_ok and pc_ok,
            "headers %d names %d edges %d nodes_out %d edge_digest %s anchors %s roots %s posctrl %s"
            % (g["headers"], g["distinct"], g["edge_count"], g["nodes_out"],
               g["edge_digest"], anchors, roots_ok, pc_ok))


def gate_g2(st):
    attr = st["attr"]
    dist = st["dist"]
    edges = st["graph"]["edges"]
    reach = st["art"]["reach"]
    rp_ = pins.REACH_PIN
    ok = (reach["reach_functions"] == rp_["reach_functions"]
          and reach["max_dist"] == rp_["max_dist"]
          and reach["consumers"] == rp_["consumers"] == len(attr)
          and reach["reach_consumers"] == rp_["reach_consumers"]
          and reach["unreach_consumers"] == rp_["unreach_consumers"]
          and reach["root_functions"] == rp_["root_functions"]
          and reach["root_consumers"] == rp_["root_consumers"])
    hist = {int(k): v for k, v in reach["dist_hist"].items()}
    ok = ok and hist == rp_["dist_hist"]
    unr = tuple(sorted(r["fn"] for r in attr if not r["reachable"]))
    ok = ok and unr == pins.UNREACHABLE_PIN
    wit_ok = True
    for r in attr:
        if r["reachable"]:
            p = r["witness"]
            if (not p or p[0] not in G.ROOTS or p[-1] != r["fn"]
                    or len(p) - 1 != r["dist"]):
                wit_ok = False
                continue
            for a, b in zip(p, p[1:]):
                if b not in edges.get(a, []):
                    wit_ok = False
        else:
            if r["witness"] or r["fn"] in dist:
                wit_ok = False
    roles = G.role_summary(attr)
    role_ok = roles == pins.ROLE_PIN
    crt = sorted(((x["fn"], x["crt_rand"]) for x in attr if x["crt_rand"]),
                 key=lambda x: (-x[1], x[0]))
    lcg = sorted(((x["fn"], x["lcg_total"]) for x in attr if x["lcg_total"]),
                 key=lambda x: (-x[1], x[0]))
    top_ok = (tuple(crt[:2]) == pins.TOP_PIN["crt"]
              and tuple(lcg[:2]) == pins.TOP_PIN["lcg"])
    cr = pins.CENSUS_ROLE_COUNTS
    tot_ok = (sum(r["sites"] for r in attr) == pins.CENSUS_SITES
              and sum(r["crt_rand"] for r in attr) == cr["crt_rand"]
              and sum(r["lcg_draw"] for r in attr) == cr["lcg_draw"]
              and sum(r["lcg_seed"] for r in attr) == cr["lcg_seed"]
              and sum(r["lcg_state"] for r in attr) == cr["lcg_state"])
    no_root_consumer = all(r["fn"] not in G.ROOTS for r in attr)
    ok = ok and no_root_consumer and "0" not in reach["dist_hist"]
    return (ok and wit_ok and role_ok and top_ok and tot_ok,
            "reach %d maxd %d consumers %d/%d/%d unr %d witness %s roles %s top %s totals %s"
            % (reach["reach_functions"], reach["max_dist"],
               reach["reach_consumers"], reach["consumers"],
               reach["unreach_consumers"], len(unr), wit_ok, role_ok, top_ok, tot_ok))


def gate_g3(st, st2):
    a = st["art"]
    ok = (st["digest"] == st2["digest"] == pins.DIGEST_PIN
          and st["blob"] == st2["blob"]
          and len(st["blob"]) == pins.BLOB_BYTES_PIN)
    try:
        back = json.loads(st["blob"])
        ok = ok and back.get("schema") == SCHEMA
        ok = ok and len(back.get("attribution", [])) == pins.REACH_PIN["consumers"]
        ok = ok and [r["fn"] for r in back["roots"]] == list(G.ROOTS)
        ok = ok and back["graph"]["edges"] == pins.GRAPH_EDGES
        ok = ok and back["reach"]["reach_functions"] == pins.REACH_PIN["reach_functions"]
        ok = ok and sha16(rc.blob_of(back)) == st["digest"]
        ok = ok and all(
            (r["dist"] is None and r["witness"] == [])
            or len(r["witness"]) - 1 == r["dist"]
            for r in back["attribution"])
    except Exception:
        ok = False
    return ok, "digest %s x2 == pin, blob %d B, 91 rows round-trip" % (
        st["digest"], len(st["blob"]))


class Report:
    def __init__(self):
        self.lines = []
        self.gates = []
        self.optional = []

    def say(self, s=""):
        self.lines.append(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def evaluate():
    R = Report()
    st, st2 = build_all(), build_all()
    art = st["art"]
    R.say("B96  sim.rngattr: static RNG draw attribution - B89 census %d sites / %d functions;"
          % (art["census"]["sites"], art["census"]["distinct_fns"]))
    R.say("     caller graph from 42 ghidra_out shards (%d headers, %d edges), roots = turn-loop / AI."
          % (art["graph"]["headers"], art["graph"]["edges"]))
    R.say("roots:")
    for rt in art["roots"]:
        R.say("  %-12s %-11s %s:%s addr %s size %s -> %d fns, %d consumers"
              % (rt["fn"], rt["role"], rt["file"], rt["line"], rt["addr"],
                 rt["size"], art["reach"]["root_functions"][rt["fn"]],
                 art["reach"]["root_consumers"][rt["fn"]]))
    g = art["graph"]
    R.say("graph: %d headers, %d distinct names (%d duplicate groups merged), %d edges, "
          "%d nodes with out-edges, edge digest %s"
          % (g["headers"], g["names"], g["duplicate_groups"], g["edges"],
             g["nodes_out"], g["edge_digest"]))
    r = art["reach"]
    hist = " ".join("%s=%d" % (k, r["dist_hist"][k])
                    for k in sorted(r["dist_hist"], key=int))
    R.say("reachability: %d functions reachable (max dist %d); consumers %d = %d reachable + %d unreachable"
          % (r["reach_functions"], r["max_dist"], r["consumers"],
             r["reach_consumers"], r["unreach_consumers"]))
    R.say("consumer distance histogram: %s" % hist)
    R.say("per-role reconciliation (sites/fns reach_sites/reach_fns unreach_sites/unreach_fns):")
    for role in G.ROLE_NAMES:
        z = art["roles"][role]
        R.say("  %-9s %3d/%2d  %3d/%2d  %2d/%d"
              % (role, z["sites"], z["fns"], z["reach_sites"], z["reach_fns"],
                 z["unreach_sites"], z["unreach_fns"]))
    crt = sorted(((x["crt_rand"], x) for x in st["attr"] if x["crt_rand"]),
                 key=lambda t: (-t[0], t[1]["fn"]))
    lcg = sorted(((x["lcg_total"], x) for x in st["attr"] if x["lcg_total"]),
                 key=lambda t: (-t[0], t[1]["fn"]))
    R.say("CRT _rand draw leaders (crt_rand sites):")
    for n, x in crt[:12]:
        R.say("  %-12s %2d crt  dist %s  sites %d  witness_root %s"
              % (x["fn"], n, x["dist"], x["sites"],
                 x["witness"][0] if x["witness"] else "-"))
    R.say("LCG draw leaders (lcg_draw+lcg_seed sites):")
    for n, x in lcg[:12]:
        R.say("  %-12s %2d lcg (%d draw, %d seed)  dist %s  sites %d  witness_root %s"
              % (x["fn"], n, x["lcg_draw"], x["lcg_seed"], x["dist"],
                 x["sites"], x["witness"][0] if x["witness"] else "-"))
    R.say("static attribution table (%d consumer functions, sorted by CRT then LCG sites):"
          % len(st["attr"]))
    R.say("  fn           addr     dist reach callers sites crt lcg_d lcg_s state witness_root")
    for x in st["attr"]:
        R.say("  %-12s %-8s %-4s %-5s %-7d %-5d %-3d %-5d %-5d %-5d %s"
              % (x["fn"], x["addr"], x["dist"], x["reachable"], x["callers"],
                 x["sites"], x["crt_rand"], x["lcg_draw"], x["lcg_seed"],
                 x["lcg_state"], x["witness"][0] if x["witness"] else "-"))
    unr = [x for x in st["attr"] if not x["reachable"]]
    R.say("unreachable consumers (%d) - no direct call path from any root in the dump:" % len(unr))
    for x in unr:
        R.say("  %-12s %s:%s addr %s sites %d (crt %d lcg %d seed %d state %d) direct callers %d"
              % (x["fn"], x["file"], x["line"], x["addr"], x["sites"],
                 x["crt_rand"], x["lcg_draw"], x["lcg_seed"], x["lcg_state"], x["callers"]))
    R.say("optional B95 comparison: separate evidence/b96_b95_optional.txt (never a gate, not in digest);")
    R.say("  static graph is function-level, no per-turn draw-step prediction.")
    dsch = os.path.join(ROOT, "sim", "drawsched.py")
    bevid = os.path.join(ROOT, "evidence", "b95_draws.txt")
    if os.path.exists(dsch) and os.path.exists(bevid):
        ls = open(bevid, encoding="utf-8", errors="replace").read().splitlines()
        R.optional.append("optional B95 comparison (never a gate, not in digest):")
        R.optional.append("  B95 merged: evidence/b95_draws.txt present (%d lines); recorded per-turn schedule"
                          " vs static attribution: %d reachable consumer fns (%d CRT sites, %d LCG sites) -"
                          " static graph is function-level, no per-turn step prediction."
                          % (len(ls), art["reach"]["reach_consumers"],
                             art["roles"]["crt_rand"]["reach_sites"],
                             art["roles"]["lcg_draw"]["reach_sites"] + art["roles"]["lcg_seed"]["reach_sites"]))
        for ln in ls[:20]:
            R.optional.append("  | " + ln)
    checks = [
        ("G0 B89 census pins re-verified", gate_g0(st)),
        ("G1 call graph from ghidra_out call-site bytes", gate_g1(st)),
        ("G2 reachability + static attribution", gate_g2(st)),
        ("G3 determinism + artifact", gate_g3(st, st2)),
    ]
    for name, (ok, detail) in checks:
        R.gate(name, ok, detail)
    return art, st["digest"], R


def accept(out_path=EVID):
    _art, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B96: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc_ = 1
    else:
        R.say("PASS B96: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc_ = 0
    print("\n".join(R.lines))
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
        opt_path = os.path.join(os.path.dirname(out_path), "b96_b95_optional.txt")
        opt = R.optional or [
            "optional B95 comparison (never a gate, not in digest):",
            "  B95 (sim.drawsched / evidence/b95_draws.txt) not present at run time - skipped.",
        ]
        with open(opt_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(opt) + "\n")
        if R.optional:
            for ln in R.optional:
                print(ln)
    return rc_


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.rngattr")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())
