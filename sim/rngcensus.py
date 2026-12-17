"""sim.rngcensus - rung B89 (slice P47): the RNG draw census (BUILD_SPINE.md B89).

Scans every ghidra_out/shard_*.c for call sites of the game LCG wrappers
  FUN_00625ad4 (seed wrapper, shard_021.c:13-18), FUN_00625af1 (draw wrapper,
  shard_021.c:31-38) and CRT _rand (0x64c6f0, shard_023.c:206-220), plus the
  direct LCG state reference DAT_00999fa0 (accessor FUN_00625ae7,
  shard_021.c:20-28).  Each site gets its enclosing Ghidra function (nearest
  `// ==== NAME @ 0xADDR size=N` header) and a decision context: the innermost
  enclosing if / else / while / for / switch condition found by brace tracking
  inside the function (or `top-level`).

  python3 -u -m sim.rngcensus  ->  PASS B89: <n>/<n> gates  digest <hex16>
  writes evidence/b89_rngcensus.txt.  Pure text reads; no box, no /proc.
"""
import argparse
import hashlib
import json
import os
import re
import sys

from . import rngcensus_pins as pins

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b89_rngcensus.txt")
SCHEMA = "smac-rngcensus/1"
CONTEXT_MAX = 100
CORPUS_SHARDS_PIN = 42

HEADER_RE = re.compile(r"^// ==== (\S+) @ (0x[0-9a-fA-F]+) size=(\d+)\s*$")
ROLE_TOKENS = (
    ("lcg_seed", "FUN_00625ad4", re.compile(r"(?<![A-Za-z0-9_])FUN_00625ad4\s*\(")),
    ("lcg_draw", "FUN_00625af1", re.compile(r"(?<![A-Za-z0-9_])FUN_00625af1\s*\(")),
    ("crt_rand", "_rand", re.compile(r"(?<![A-Za-z0-9_])_rand\s*\(")),
    ("lcg_state", "DAT_00999fa0", re.compile(r"(?<![A-Za-z0-9_])DAT_00999fa0\b")),
)
ROLE_ORDER = {r: i for i, (r, _t, _x) in enumerate(ROLE_TOKENS)}
DEF_RE = re.compile(r"^(?:void|int|uint|undefined4|undefined|char|long|short|float|"
                    r"double|bool|byte|ushort|ulong|code|_Bool)\b")
CTRL_RE = re.compile(r"^(?:if|else|while|for|switch|do)\b")
CTX_KEYWORDS = ("if", "else", "while", "for", "switch", "do")
CTX_RX = re.compile(r"^(?:top-level|(?:else\s+if|if|else|while|for|switch|do)(?:$|\s|\())")
FORBIDDEN = ("/pro" + "c", "g" + "db", "sub" + "process", "cty" + "pes",
             "programs" + "/", "." + "exe", "wi" + "ne", "sock" + "et")


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
        return f.read()


def lines_of(rel, a, b):
    ls = rd(rel).splitlines()
    return "\n".join(ls[a - 1:b])


def shard_files():
    d = os.path.join(ROOT, "ghidra_out")
    return sorted(n for n in os.listdir(d)
                  if n.startswith("shard_") and n.endswith(".c"))


def _ws(s):
    return re.sub(r"\s+", " ", s.strip())


def split_code_comment(raw, in_comment):
    """Split one C source line into (code, comment, new_in_comment).

    Tracks `/* ... */` blocks across lines and strips `//` trailing comments.
    A line that merely starts with `*` OUTSIDE a block comment is code (pointer
    dereference), not a comment (review #491 P1).
    """
    code, cmt, i, n = [], [], 0, len(raw)
    in_c = in_comment
    while i < n:
        if in_c:
            j = raw.find("*/", i)
            if j < 0:
                cmt.append(raw[i:])
                i = n
            else:
                cmt.append(raw[i:j])
                i = j + 2
                in_c = False
        else:
            j1, j2 = raw.find("//", i), raw.find("/*", i)
            cands = [x for x in (j1, j2) if x >= 0]
            if not cands:
                code.append(raw[i:])
                i = n
            else:
                j = min(cands)
                code.append(raw[i:j])
                if j == j1 and (j2 < 0 or j1 <= j2):
                    cmt.append(raw[j:])
                    i = n
                else:
                    cmt.append(raw[j:])
                    i = j + 2
                    in_c = True
    return "".join(code), "".join(cmt), in_c


def _header_end(text):
    """(index, char) of the first header terminator '{' or ';' at paren depth 0."""
    depth = 0
    for k, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and ch in "{;":
            return k, ch
    return None, None


def _ctx_of_header(text):
    t = _ws(text)
    m = re.match(r"^(else\s+if|if|while|for|switch)\b", t)
    if m:
        start = t.find("(", m.start())
        if start < 0:
            base = _ws(m.group(1))
        else:
            depth, end = 0, None
            for k in range(start, len(t)):
                if t[k] == "(":
                    depth += 1
                elif t[k] == ")":
                    depth -= 1
                    if depth == 0:
                        end = k
                        break
            base = t[:end + 1] if end is not None else t[:CONTEXT_MAX]
    elif re.match(r"^else\b", t):
        base = "else"
    elif re.match(r"^do\b", t):
        base = "do"
    else:
        base = t
    base = _ws(base).rstrip("{").strip()
    if len(base) > CONTEXT_MAX:
        base = base[:CONTEXT_MAX - 3] + "..."
    return base or "top-level"


def derive_contexts(flines):
    """lineno -> innermost enclosing control context for a function body."""
    out, stack, depth, i, n = {}, [], 0, 0, len(flines)
    while i < n:
        ln, raw = flines[i]
        st = raw.strip()
        if not st:
            i += 1
            continue
        work = st
        while work.startswith("}"):
            depth -= 1
            while stack and stack[-1][0] > depth:
                stack.pop()
            work = work[1:].strip()
        if not work:
            out[ln] = stack[-1][1] if stack else "top-level"
            i += 1
            continue
        if CTRL_RE.match(work):
            j, buf = i, work
            end_pos, _term = _header_end(buf)
            while end_pos is None and j + 1 < n:
                j += 1
                buf += " " + flines[j][1].strip()
                end_pos, _term = _header_end(buf)
            ctx = _ctx_of_header(buf[:end_pos] if end_pos is not None else buf)
            for m in range(i, j + 1):
                out[flines[m][0]] = ctx
            rest = buf[end_pos:] if end_pos is not None else ""
            for ch in rest:
                if ch == "{":
                    depth += 1
                    stack.append((depth, ctx))
                elif ch == "}":
                    depth -= 1
                    while stack and stack[-1][0] > depth:
                        stack.pop()
            i = j + 1
            continue
        out[ln] = stack[-1][1] if stack else "top-level"
        for ch in work:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                while stack and stack[-1][0] > depth:
                    stack.pop()
        i += 1
    return out


def is_definition(st, role):
    if role == "lcg_state":
        return False
    return bool(DEF_RE.match(st)) and not st.endswith(";") and "=" not in st


def scan_text(text, fname="<mem>"):
    """Return (rows, defs) for one shard's text; line numbers are 1-based."""
    lines = text.splitlines()
    code_lines, in_c = [], False
    for raw in lines:
        code, _cmt, in_c = split_code_comment(raw, in_c)
        code_lines.append(code)
    headers = []
    for idx, s in enumerate(lines):
        m = HEADER_RE.match(s)
        if m:
            headers.append((idx, m.group(1), m.group(2)))
    rows, defs = [], []
    for hi, (start, name, addr) in enumerate(headers):
        end = headers[hi + 1][0] if hi + 1 < len(headers) else len(lines)
        body = [(k + 1, lines[k]) for k in range(start, end)]
        ctxs = derive_contexts(body)
        for k in range(start, end):
            ln, raw = k + 1, lines[k]
            code = code_lines[k]
            cst = code.strip()
            if not cst:
                continue
            for role, _tok, rx in ROLE_TOKENS:
                if not rx.search(code):
                    continue
                if is_definition(cst, role):
                    defs.append({"file": fname, "line": ln, "role": role,
                                 "fn": name, "fn_addr": addr, "text": raw.strip()})
                    continue
                rows.append({"file": fname, "line": ln, "role": role, "fn": name,
                             "fn_addr": addr, "text": raw.strip(),
                             "ctx": ctxs.get(ln, "top-level")})
    return rows, defs


def scan_corpus():
    rows, defs, nfiles, nfuncs = [], [], 0, 0
    for name in shard_files():
        nfiles += 1
        text = rd("ghidra_out/" + name)
        nfuncs += sum(1 for s in text.splitlines() if HEADER_RE.match(s))
        r, d = scan_text(text, name)
        rows.extend(r)
        defs.extend(d)
    rows.sort(key=lambda r: (r["file"], r["line"], ROLE_ORDER[r["role"]]))
    defs.sort(key=lambda r: (r["file"], r["line"]))
    return {"rows": rows, "defs": defs, "shards": nfiles, "functions": nfuncs}


def key_of(row):
    num = int(row["file"].split("_")[1].split(".")[0])
    return "%03d:%d:%s" % (num, row["line"], row["role"])


def role_counts(rows):
    out = {}
    for r in rows:
        out[r["role"]] = out.get(r["role"], 0) + 1
    return out


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":"))


def digest_of(art):
    return hashlib.sha256(blob_of(art).encode("utf-8")).hexdigest()[:16]


def build_all():
    sc = scan_corpus()
    rows = sc["rows"]
    art = {
        "schema": SCHEMA,
        "corpus": {"shards": sc["shards"], "functions": sc["functions"],
                   "sites": len(rows), "roles": role_counts(rows),
                   "distinct_fns": len({r["fn"] for r in rows})},
        "defs": sc["defs"],
        "sites": rows,
    }
    return {"scan": sc, "art": art, "blob": blob_of(art), "digest": digest_of(art)}
def sha16(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


RX_BY_ROLE = {r: rx for r, _t, rx in ROLE_TOKENS}


def gate_g0(st):
    a = lines_of("ghidra_out/shard_021.c", 13, 18)
    b = lines_of("ghidra_out/shard_021.c", 20, 28)
    c = lines_of("ghidra_out/shard_021.c", 31, 38)
    d = lines_of("ghidra_out/shard_023.c", 206, 220)
    anchors = (
        "// ==== FUN_00625ad4 @ 0x625ad4" in a
        and "void FUN_00625ad4(undefined4 param_1)" in a
        and "FUN_006259da(param_1);" in a
        and "// ==== FUN_00625ae7 @ 0x625ae7" in b
        and "return DAT_00999fa0;" in b
        and "// ==== FUN_00625af1 @ 0x625af1" in c
        and "void FUN_00625af1(undefined4 param_1,undefined4 param_2)" in c
        and "FUN_00625a0f(param_1,param_2);" in c
        and "// ==== _rand @ 0x64c6f0" in d
        and "int __cdecl _rand(void)" in d
        and "* 0x343fd + 0x269ec3" in d
        and ">> 0x10 & 0x7fff" in d
    )
    got_defs = tuple((x["file"], x["line"], x["role"], x["fn_addr"]) for x in st["scan"]["defs"])
    def_lines = {(x["file"], x["line"]) for x in st["scan"]["defs"]}
    site_lines = {(x["file"], x["line"]) for x in st["scan"]["rows"]}
    overlap = sorted(def_lines & site_lines)
    corpus_ok = (st["scan"]["shards"] == CORPUS_SHARDS_PIN
                 and st["scan"]["functions"] == pins.FUNCTIONS_PIN
                 and len(shard_files()) == CORPUS_SHARDS_PIN)
    defs_ok = got_defs == tuple(pins.DEF_KEYS) and len(got_defs) == 3 and not overlap
    ok = anchors and defs_ok and corpus_ok
    detail = ("anchors shard_021:13-18,20-28,31-38 shard_023:206-220 %s; corpus %d shards %d fns "
              "%s; defs excluded %s %s; def-lines-in-sites %s"
              % (anchors, st["scan"]["shards"], st["scan"]["functions"], corpus_ok,
                 got_defs, defs_ok, overlap))
    return ok, detail


def gate_g1(st):
    rows = st["scan"]["rows"]
    keys = [key_of(r) for r in rows]
    pin = tuple(pins.SITE_KEYS)
    got = tuple(keys)
    uniq = len(set(keys)) == len(keys)
    missing = sorted(set(pin) - set(keys))
    extra = sorted(set(keys) - set(pin))
    counts_ok = role_counts(rows) == pins.ROLE_COUNTS
    def_lines = {(x["file"], x["line"]) for x in st["scan"]["defs"]}
    def_disjoint = not (def_lines & {(r["file"], r["line"]) for r in rows})
    ok = got == pin and uniq and counts_ok and not missing and not extra and def_disjoint
    detail = ("generated %d sites == pin %d %s; unique %s; roles %s pin %s; "
              "missing %d %s; unlisted %d %s; def-lines disjoint %s"
              % (len(keys), len(pin), got == pin, uniq, role_counts(rows),
                 pins.ROLE_COUNTS, len(missing), missing[:3], len(extra), extra[:3],
                 def_disjoint))
    return ok, detail


def _re_enclose(name, lineno):
    ls = rd("ghidra_out/" + name).splitlines()
    for k in range(lineno - 1, -1, -1):
        m = HEADER_RE.match(ls[k])
        if m:
            return m.group(1), m.group(2), k
    return None, None, None


def gate_g2(st):
    rows = st["scan"]["rows"]
    bad = []
    for r in rows:
        ok_r = True
        ls = rd("ghidra_out/" + r["file"]).splitlines()
        if not (1 <= r["line"] <= len(ls)):
            ok_r = False
        else:
            raw = ls[r["line"] - 1]
            st_ = raw.strip()
            code, in_c = "", False
            for k2, x in enumerate(ls[:r["line"]]):
                code, _cm, in_c = split_code_comment(x, in_c)
                if k2 == r["line"] - 1:
                    break
            cst = code.strip()
            if st_ != r["text"] or not cst:
                ok_r = False
            elif not RX_BY_ROLE[r["role"]].search(code):
                ok_r = False
            elif is_definition(cst, r["role"]):
                ok_r = False
        fn, addr, hidx = _re_enclose(r["file"], r["line"])
        if (fn, addr) != (r["fn"], r["fn_addr"]):
            ok_r = False
        ctx_ok = bool(r["ctx"])
        recomputed = None
        if hidx is not None:
            ls = rd("ghidra_out/" + r["file"]).splitlines()
            end = len(ls)
            for k in range(hidx + 1, len(ls)):
                if HEADER_RE.match(ls[k]):
                    end = k
                    break
            body = [(k + 1, ls[k]) for k in range(hidx, end)]
            recomputed = derive_contexts(body).get(r["line"], "top-level")
        if recomputed != r["ctx"]:
            ok_r = False
        if not CTX_RX.match(r["ctx"]):
            ctx_ok = False
        if not (ok_r and ctx_ok):
            bad.append("%s:%d:%s" % (r["file"], r["line"], r["role"]))
    cd = sha16("\n".join(r["ctx"] for r in rows))
    pin_ok = cd == pins.CONTEXT_DIGEST_PIN
    ok = not bad and pin_ok
    detail = ("re-derived %d sites from shard bytes (line text, target token, not comment/def, "
              "enclosing fn header, brace-tracked ctx): bad %d %s; ctx digest %s pin %s"
              % (len(rows), len(bad), bad[:4], cd, pins.CONTEXT_DIGEST_PIN))
    return ok, detail


def _raw_completeness(rows, defs):
    listed = {(r["file"], r["line"]): r for r in rows}
    dset = {(d["file"], d["line"]): d for d in defs}
    resid, comment, site, dfn = [], 0, 0, 0
    state_lines, acc_mentions, acc_calls = [], [], []
    toks = ("FUN_00625ad4", "FUN_00625af1", "_rand", "999fa0")
    acc_rx = re.compile(r"(?<![A-Za-z0-9_])FUN_00625ae7\s*\(")
    for name in shard_files():
        in_c = False
        for i, raw in enumerate(rd("ghidra_out/" + name).splitlines(), 1):
            code, cmt, in_c = split_code_comment(raw, in_c)
            has_code_tok = any(t in code for t in toks)
            has_cmt_tok = any(t in cmt for t in toks)
            if "FUN_00625ae7" in raw:
                acc_mentions.append((name, i))
            if acc_rx.search(code) and (name, i) != ("shard_021.c", 25):
                acc_calls.append((name, i))
            if not (has_code_tok or has_cmt_tok):
                continue
            if not has_code_tok:
                comment += 1
                continue
            if "999fa0" in code:
                state_lines.append((name, i))
            if (name, i) in listed:
                site += 1
            elif (name, i) in dset:
                dfn += 1
            else:
                resid.append("%s:%d:%s" % (name, i, raw.strip()[:50]))
    unlisted2 = sorted({k for k in [key_of(r) for r in rows]} - set(pins.SITE_KEYS))
    st_ok = (len(state_lines) == pins.ROLE_COUNTS["lcg_state"]
             and all(x in listed for x in state_lines)
             and all(listed[x]["role"] == "lcg_state" for x in state_lines))
    acc_ok = (len(acc_mentions) == 2 and sorted(acc_mentions) ==
              [("shard_021.c", 23), ("shard_021.c", 25)] and not acc_calls)
    return {"resid": resid, "comment": comment, "site": site, "def": dfn,
            "state_lines": state_lines, "state_ok": st_ok, "unlisted": unlisted2,
            "acc_ok": acc_ok, "acc_mentions": acc_mentions, "acc_calls": acc_calls}


def gate_g3(st):
    rows, defs = st["scan"]["rows"], st["scan"]["defs"]
    rc = _raw_completeness(rows, defs)
    syn = ("// ==== FUN_00999999 @ 0x999999 size=10\n\nvoid FUN_00999999(int x)\n\n{\n"
           "  int *pf;\n\n"
           "  if (x == 1) {\n"
           "    *pf = FUN_00625af1(0,4);\n"
           "  }\n"
           "  /* block comment spanning lines\n"
           "     _rand() FUN_00625ad4(1)\n"
           "  */\n"
           "  x = 1; // _rand() in a trailing comment\n"
           "  return;\n}\n")
    r2, _d2 = scan_text(syn, "synthetic.c")
    pos_ok = (len(r2) == 1 and r2[0]["fn"] == "FUN_00999999"
              and r2[0]["role"] == "lcg_draw" and r2[0]["ctx"] == "if (x == 1)"
              and r2[0]["text"].startswith("*pf = FUN_00625af1")
              and r2[0]["line"] == 9)
    base_txt = rd("ghidra_out/shard_021.c")
    base_rows, _ = scan_text(base_txt, "shard_021.c")
    extra_txt = base_txt + ("\n// ==== FUN_00999998 @ 0x999998 size=10\n"
                            "void FUN_00999998(void)\n{\n  FUN_00625ad4(1);\n}\n")
    mut_rows, _ = scan_text(extra_txt, "shard_021.c")
    extra_keys = [key_of(r) for r in mut_rows if key_of(r) not in pins.SITE_KEYS]
    unlisted_ok = len(mut_rows) == len(base_rows) + 1 and len(extra_keys) == 1
    ok = (not rc["resid"] and rc["site"] == len(rows) and rc["def"] == 3
          and rc["state_ok"] and not rc["unlisted"] and rc["acc_ok"]
          and len(rows) == len(pins.SITE_KEYS) and pos_ok and unlisted_ok)
    detail = ("raw token lines: sites %d/%d defs %d comments %d residual %d %s; "
              "999fa0 lines %d %s; accessor FUN_00625ae7 mentions %d / call sites %d %s; "
              "unlisted-vs-pin %d %s; positive control (star-deref + inline/multi-line "
              "comments) %s; injected-call flagged unlisted %s"
              % (rc["site"], len(rows), rc["def"], rc["comment"], len(rc["resid"]),
                 rc["resid"][:3], len(rc["state_lines"]), rc["state_ok"],
                 len(rc["acc_mentions"]), len(rc["acc_calls"]), rc["acc_ok"],
                 len(rc["unlisted"]), rc["unlisted"][:3], pos_ok, unlisted_ok))
    return ok, detail


def gate_g4(st):
    rows = st["scan"]["rows"]
    fns = {r["fn"] for r in rows}
    badfn = [r for r in rows if not r["fn"] or r["fn"] == "?"
             or not re.fullmatch(r"(?:FUN_[0-9a-f]+|_rand)", r["fn"])
             or not re.fullmatch(r"0x[0-9a-f]+", r["fn_addr"])]
    top = sum(1 for r in rows if r["ctx"] == "top-level")
    cond = len(rows) - top
    blob = [r["ctx"] for r in rows if not CTX_RX.match(r["ctx"])]
    ok = (not badfn and len(fns) == pins.DISTINCT_FNS
          and role_counts(rows) == pins.ROLE_COUNTS
          and top == pins.TOP_LEVEL_PIN and cond == pins.CONDITIONAL_PIN
          and not blob)
    detail = ("attributed %d sites to %d distinct functions (pin %d), bad %d %s; "
              "roles %s; contexts top-level %d / conditional %d (pins %d/%d); malformed %d"
              % (len(rows), len(fns), pins.DISTINCT_FNS, len(badfn),
                 ["%s:%d" % (x["file"], x["line"]) for x in badfn[:3]],
                 role_counts(rows), top, cond, pins.TOP_LEVEL_PIN,
                 pins.CONDITIONAL_PIN, len(blob)))
    return ok, detail


def gate_g5(st, st2):
    blob, digest = st["blob"], st["digest"]
    dec = sha16(blob)
    sha_ok = digest == dec == pins.DIGEST_PIN and len(blob) == pins.BLOB_BYTES_PIN
    det_ok = st2["blob"] == blob and st2["digest"] == digest
    rt = json.loads(blob)
    rows = rt.get("sites", [])
    keys_ok = tuple(key_of(r) for r in rows) == tuple(pins.SITE_KEYS)
    shape_ok = (
        rt == st["art"] and rt.get("schema") == SCHEMA
        and set(rt) == {"schema", "corpus", "defs", "sites"}
        and rt["corpus"] == {"shards": CORPUS_SHARDS_PIN,
                             "functions": pins.FUNCTIONS_PIN, "sites": 272,
                             "roles": pins.ROLE_COUNTS, "distinct_fns": pins.DISTINCT_FNS}
        and len(rt["defs"]) == 3
        and len(rows) == len(pins.SITE_KEYS) == 272
        and all(set(r) == {"file", "line", "role", "fn", "fn_addr", "text", "ctx"}
                for r in rows)
        and (rows[0]["file"], rows[0]["line"], rows[0]["role"], rows[0]["fn"],
             rows[0]["fn_addr"], rows[0]["text"]) == (
                 "shard_001.c", 10431, "lcg_draw", "FUN_0041b110", "0x41b110",
                 "iVar2 = FUN_00625af1(0,2);")
        and rows[-1] == {"file": "shard_021.c", "line": 28, "role": "lcg_state",
                         "fn": "FUN_00625ae7", "fn_addr": "0x625ae7",
                         "text": "return DAT_00999fa0;", "ctx": "top-level"}
        and keys_ok
    )
    ok = det_ok and sha_ok and shape_ok
    detail = ("build1 digest %s build2 digest %s blob identical %s | sha256(blob)[:16] %s "
              "pin %s | artifact %s %d B (pin %d) sites %d defs %d keys %s shape %s"
              % (digest, st2["digest"], st2["blob"] == blob, dec, pins.DIGEST_PIN,
                 rt.get("schema"), len(blob), pins.BLOB_BYTES_PIN, len(rows),
                 len(rt.get("defs", [])), keys_ok, shape_ok))
    return ok, detail
class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def evaluate():
    R = Report()
    st, st2 = build_all(), build_all()
    rows = st["scan"]["rows"]
    rc = role_counts(rows)
    R.say("B89  sim.rngcensus: RNG draw census over 42 ghidra_out shards - every consumer of")
    R.say("     game LCG FUN_00625ad4/FUN_00625af1 and CRT _rand (0x64c6f0) + LCG state 0x999fa0.")
    R.say("corpus: %d shards, %d functions, %d sites (%s), %d distinct enclosing functions"
          % (st["scan"]["shards"], st["scan"]["functions"], len(rows),
             " ".join("%s=%d" % (k, rc.get(k, 0)) for k in ("lcg_seed", "lcg_draw", "crt_rand",
                                                          "lcg_state")),
             len({r["fn"] for r in rows})))
    R.say("site  #      shard:line           role      fn           addr      decision-context | call")
    for idx, r in enumerate(rows, 1):
        R.say("%-5d %s:%d  %-9s %-12s %-9s | %s | %s"
              % (idx, r["file"], r["line"], r["role"], r["fn"], r["fn_addr"], r["ctx"],
                 r["text"]))
    checks = [
        ("G0 anchors + corpus pins + definitions excluded", gate_g0(st)),
        ("G1 generated census == pinned inventory", gate_g1(st)),
        ("G2 every listed site re-derived from shard bytes", gate_g2(st)),
        ("G3 completeness: no unlisted site remains", gate_g3(st)),
        ("G4 attribution + decision context", gate_g4(st)),
        ("G5 determinism + artifact", gate_g5(st, st2)),
    ]
    for name, (ok, detail) in checks:
        R.gate(name, ok, detail)
    return st["art"], st["digest"], R


def accept(out_path=EVID):
    art, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B89: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc_ = 1
    else:
        R.say("PASS B89: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc_ = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc_


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.rngcensus")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())
