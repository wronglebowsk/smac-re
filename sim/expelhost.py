"""sim.expelhost - rung B40: the EXPEL HOST FUN_0053f9f0 made executable.

B39 executed the FIRST peace host's guard chain (0x523f4c).  M368 left the second bare treaty
writer open: 0x53fcb3, mask 0x2, no poster.  The dump shows the site is a function TAIL: a sweep
of the unit array (0x933278, stride 0x34) that relocates every unit of faction arg2 standing on
arg1-owned land (0x5ab240 remove-from-map + 0x5ab320 set-position, the measured pair), counts each
relocation, and - ONLY when the counter is non-zero - calls

    0x551d70(f=arg2, p=arg1, 0x2,      1)      # word B  |= 0x2      (treaty)
    0x551cf0(f=arg2, p=arg1, 0x100000, 1)      # word A  |= 0x100000 (eviction grievance)

Both calls pass the argument NAMES transposed: f comes from [ebp+0xc] (arg2) and p from [ebp+0x8]
(arg1).  The ring sweep is anchored on the unit's SAVED original tile ([ebp-0x10]/[ebp-0xc]) and
keeps sweeping after a relocation, then FALLS THROUGH into the base-teleport path - so one unit
can be counted more than once.  All of that is decoded from the bytes here and then executed.

  python3 -u -m sim.expelhost        # the acceptance: PASS B40 n/n

Zero box, zero /proc, zero gdb.  Every number is computed from the dump; every assertion is a gate
that a named mutant in scripts/b40_mutate.py reddens.
"""
import hashlib
import os
import re
import sys

from . import relapi as _RA

ROOT = _RA.ROOT
TEXT = os.environ.get("B40_TEXT") or _RA.TEXT
EXE = os.environ.get("B40_EXE") or _RA.EXE

ENTRY = 0x53F9F0
EXTENT = 242
WORD_A = _RA.WORD_A
WORD_B = _RA.WORD_B
LEASE = _RA.LEASE

# pinned source identities (printed AND asserted in G0 - a different dump/exe reddens it)
DUMP_SHA = "7d3294cdf10bc708"                       # sha16 over [str(row) for row in ins]
EXE_SHA1 = "a889fd11be2fc4cc421fd669dde3eeda93584f90"
FAMILY = (0x551A20, 0x551C40, 0x551CF0, 0x551D70)  # the four relation APIs (B39)

# the relation-family call sites inside the body, in address order
SITE_570 = 0x53FCB3
SITE_CF0 = 0x53FCC4
REL_TARGETS = (0x551D70, 0x551CF0)

# the counter cell and its guard
COUNT_CELL = "[ebp-0x4]"
COUNT_INC = (0x53FBF1, 0x53FC82)
COUNT_TEST = 0x53FCA2
COUNT_JE = 0x53FCA5
EPILOGUE = 0x53FCCF
RELOCATE_CALL = 0x5AB320

# filter-chain anchors read out of the body
TYPE_SCALE_SITES = (0x53FA28, 0x53FC64)      # both lea chains must decode 52
BASE_SCALE_SITE = 0x53FC1F                   # must decode 304
DOMAIN_SCALE_SITE = 0x53FA8D                 # must decode 144
FLAG_MASK = 0xFCFFBDFF
UNIT_ARRAY = 0x933278
UNIT_STRIDE = 0x34
UNIT_COUNT = 0x985AF0
GRID = 0x92AE14
HALF_W = 0x692184
W_GLOBAL = 0x92A378
H_GLOBAL = 0x92A37C
WRAP_FLAG = 0x92A394
TYPE_TABLE = 0x98ADA8
DOMAIN_TABLE = 0x92AE81
BASE_ARRAY = 0x95DA10
RING_DX = 0x6784A0
RING_DY = 0x6784C4
RING_LIMIT = 0x20

ANCHORS = [
    (0x53F9F0, "push", "ebp"),
    (0x53F9FC, "xor", "eax,eax"),
    (0x53FA01, "mov", "DWORD PTR [ebp-0x4],eax"),
    (0x53FA07, "jle", "0x53fccf"),
    (0x53FA19, "mov", "al,BYTE PTR [esi+0xe]"),
    (0x53FA31, "cmp", "BYTE PTR [ecx+0x98adb2],0xb"),
    (0x53FA6C, "and", "edx,0xffffffe0"),
    (0x53FA6F, "cmp", "edx,0x60"),
    (0x53FA72, "jl", "0x53fc86"),
    (0x53FA78, "movsx", "eax,BYTE PTR [eax+0x7]"),
    (0x53FA7C, "cmp", "eax,DWORD PTR [ebp+0x8]"),
    (0x53FA7F, "jne", "0x53fc86"),
    (0x53FA9B, "jne", "0x53fc0d"),
    (0x53FAAF, "je", "0x53fc0d"),
    (0x53FABF, "mov", "eax,DWORD PTR [edx+0x6784a0]"),
    (0x53FAF3, "mov", "edi,DWORD PTR [edx+0x6784c4]"),
    (0x53FB9B, "test", "BYTE PTR [eax+0x8],0x3"),
    (0x53FBD7, "and", "eax,0xfcffbdff"),
    (0x53FBF1, "inc", "eax"),
    (0x53FBF8, "add", "edx,0x4"),
    (0x53FBFB, "cmp", "edx,0x20"),
    (0x53FC01, "jl", "0x53fabc"),
    (0x53FC0D, "mov", "edx,DWORD PTR [ebp+0xc]"),
    (0x53FC13, "call", "0x4e3700"),
    (0x53FC57, "and", "ecx,0xfcffbdff"),
    (0x53FC82, "inc", "eax"),
    (0x53FC90, "add", "esi,0x34"),
    (0x53FC9E, "mov", "eax,DWORD PTR [ebp-0x4]"),
    (0x53FCA2, "test", "eax,eax"),
    (0x53FCA5, "je", "0x53fccf"),
    (0x53FCB3, "call", "0x551d70"),
    (0x53FCC4, "call", "0x551cf0"),
    (0x53FCD3, "ret", ""),
]

REGSET = ("eax", "ebx", "ecx", "edx", "esi", "edi")
SUBS = {"al": "eax", "ah": "eax", "ax": "eax", "bl": "ebx", "bh": "ebx", "bx": "ebx",
        "cl": "ecx", "ch": "ecx", "cx": "ecx", "dl": "edx", "dh": "edx", "dx": "edx",
        "si": "esi", "di": "edi"}

OK = []
FAIL = []


def gate(gid, cond, msg):
    print("%s %s %s" % ("ok  " if cond else "BAD ", gid, msg))
    (OK if cond else FAIL).append(gid)


def sha16(rows):
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]


def load(path=TEXT):
    return [tuple(r) for r in _RA.load(path)]


def index(ins):
    return {a: i for i, (a, _, _) in enumerate(ins)}


def parts_of(op):
    return [s.strip() for s in op.split(",")] if op else []


# ---------------------------------------------------------------- static decoders

def argprov(body):
    """[(call_addr, callee_op, [p0..p3])] - symbolic provenance of the 4 pushes before every call.

    A register holds ('ARG', 1) after `mov r,DWORD PTR [ebp+0x8]`, ('ARG', 2) after [ebp+0xc],
    ('IMM', v) after a literal `mov`, and is forgotten on ANY other write (sub-registers too).
    """
    prov = {}
    pushes = []
    out = []
    for addr, mn, op in body:
        parts = parts_of(op)
        if mn == "push":
            s = parts[0] if parts else ""
            if s in prov:
                pushes.append(prov[s])
            elif re.match(r"^0x[0-9a-f]+$", s):
                pushes.append(("IMM", int(s, 16)))
            else:
                pushes.append(("REG", s))
            continue
        if mn == "call":
            out.append((addr, op, list(pushes[-4:])))
            pushes = []
            continue
        if not parts:
            continue
        dst = parts[0]
        base = SUBS.get(dst, dst)
        if dst not in REGSET and base not in REGSET:
            continue
        if mn == "mov" and len(parts) == 2:
            m = re.match(r"^DWORD PTR \[ebp\+(0x[0-9a-f]+)\]$", parts[1])
            if m and dst in REGSET:
                off = int(m.group(1), 16)
                prov[dst] = ("ARG", 1) if off == 0x8 else ("ARG", 2) if off == 0xC else ("UNK", parts[1])
            elif dst in REGSET and re.match(r"^0x[0-9a-f]+$", parts[1]):
                prov[dst] = ("IMM", int(parts[1], 16))
            else:
                prov.pop(base, None)
        elif mn == "xor" and len(parts) == 2 and parts[0] == parts[1] and dst in REGSET:
            prov[dst] = ("IMM", 0)
        elif mn in ("lea", "add", "sub", "and", "or", "shl", "shr", "sar", "imul", "movzx",
                    "movsx", "pop", "inc", "dec", "neg", "not", "xchg", "adc", "sbb"):
            prov.pop(base, None)
    return out


def scale_at(body, i):
    """Evaluate the row-scale arithmetic starting at body[i] from its operands, not a constant.

    `lea R,[A+A*k]` -> v = 1+k; each following `lea R,[A+R*m]` -> v = 1+m*v;
    a `shl R,0xN` -> v <<= N; a `mov r,[R*4+imm]` closes with *4.  Returns (value, end_addr).
    """
    addr, mn, op = body[i]
    p = parts_of(op)
    m = re.match(r"^\[(\w+)\+(\w+)\*(\d+)\]$", p[1]) if mn == "lea" and len(p) == 2 else None
    if not m or m.group(1) != m.group(2):
        return None, addr
    reg, basis, v = p[0], m.group(1), 1 + int(m.group(3))
    end = addr
    for j in range(i + 1, min(len(body), i + 7)):
        a2, mn2, op2 = body[j]
        q = parts_of(op2)
        if mn2 == "lea" and len(q) == 2 and q[0] in REGSET and basis in q[1]:
            mm = re.match(r"^\[" + basis + r"\+(\w+)\*(\d+)\]$", q[1])
            if mm and mm.group(1) == reg:
                v = 1 + int(mm.group(2)) * v
                reg, end = q[0], a2
                continue
        if mn2 == "shl" and len(q) == 2 and q[0] == reg and q[1].startswith("0x"):
            v = v << int(q[1], 16)
            end = a2
            continue
        if ("[" + reg + "*4") in op2:
            return v * 4, a2
        if q and q[0] == reg:
            break
    return v, end


def unit_displacements(body):
    """Every [esi...] displacement the body reads/writes - the unit-record field census."""
    out = set()
    for _a, _m, op in body:
        for m in re.finditer(r"\[esi(?:\+(0x[0-9a-f]+))?\]", op):
            out.add(int(m.group(1), 16) if m.group(1) else 0)
    return sorted(out)


# ---------------------------------------------------------------- the model

def _relocate(W, u, i, tx, ty, notify_mask, path):
    """0x5ab240(i) remove-from-map + 0x5ab320(i, x, y) set-position: the record's tile moves."""
    W.log.append(("reloc", i, tx, ty, path))
    u["x"], u["y"] = tx, ty
    u["flag4"] &= FLAG_MASK & 0xFFFFFFFF
    u["b11"] = 0
    u["b27"] = 0
    if path == "B":
        W.log.append(("notifyB", tx, ty, notify_mask))


class World(object):
    """The host's world: tiles, unit records, the type table and the helper oracles."""

    def __init__(self, w=80, h=80, wrap=True):
        self.w, self.h, self.wrap = w, h, wrap
        self.tiles = {}     # (x,y) -> [recbyte0, recbyte2, recbyte7, recbyte8]
        self.units = []
        self.types = {}     # id -> dict(b4, b10, d0, domain)
        self.bases = []     # [(bx, by, fac)]
        self.ac860 = {}     # unit index -> int   (0x5ac860 oracle)
        self.stack = {}     # (x,y) -> int        (0x5ab130/0x5a5c00/0x5a6330 relay)
        self.log = []

    def tile(self, x, y):
        return self.tiles.get((x, y), [0, 0, 0, 0])

    def land(self, x, y):
        return (self.tile(x, y)[0] & 0xFFFFFFE0) >= 0x60

    def owner(self, x, y):
        return self.tile(x, y)[2]

    def base_at(self, x, y, fac):
        """ORACLE for 0x4e3700 (declared unmodeled body): nearest base of `fac` by plain
        Manhattan distance from (x, y), ties keep list order - the documented scan shape
        (wrapped Manhattan, byte base+4 == player).  Uses (x, y): a far base listed first
        still loses to a nearer one (S2)."""
        best = None
        for bx, by, f in self.bases:
            if f != fac:
                continue
            d = abs(bx - x) + abs(by - y)
            if best is None or d < best[0]:
                best = (d, (bx, by))
        return best[1] if best else None


RING_DX = [1, 1, 0, -1, -1, -1, 0, 1]
RING_DY = [0, 1, 1, 1, 0, -1, -1, -1]


def expel_host(W, arg1, arg2, ring_dx=None, ring_dy=None, A=None, B=None, cell=None):
    """FUN_0053f9f0 executed: the unit sweep, both relocation paths, the counter, the tail."""
    if ring_dx is None:
        ring_dx = RING_DX
    if ring_dy is None:
        ring_dy = RING_DY
    A = _RA.blank() if A is None else A
    B = _RA.blank() if B is None else B
    cell = _RA.blank() if cell is None else cell
    count = 0
    for i, u in enumerate(W.units):
        if u["owner"] != arg2:                     # 0x53fa19  mov al,[esi+0xe] / cmp arg2
            continue
        t = W.types[u["type"]]
        if t["b10"] == 0xB:                        # 0x53fa31  cmp BYTE [52*type+0x98adb2],0xb
            continue
        if not W.land(u["x"], u["y"]):             # 0x53fa6c  (rec&0xe0) >= 0x60
            continue
        if W.owner(u["x"], u["y"]) != arg1:        # 0x53fa78  movsx eax,[eax+7] / cmp [ebp+8]
            continue
        ox, oy = u["x"], u["y"]                    # [ebp-0x10] / [ebp-0xc]: SAVED origin
        if not t["domain"] and W.ac860.get(i, 0):
            # the ring sweep: anchored on the SAVED origin, and it does NOT break on a hit
            for k in range(len(ring_dx)):
                nx = ox + ring_dx[k]
                if W.wrap:
                    if nx < 0:
                        nx += W.w
                    elif nx >= W.w:
                        nx -= W.w
                ny = oy + ring_dy[k]
                if ny < 0 or ny >= W.h or nx < 0 or nx >= W.w:
                    continue
                if W.land(nx, ny):
                    if W.owner(nx, ny) != arg2:    # land owned by someone else: keep scanning
                        continue
                    found = (nx, ny)
                else:
                    if W.stack.get((nx, ny), 0) <= 0:
                        continue
                    found = (nx, ny)
                tr = W.tile(found[0], found[1])
                if (tr[3] & 0x3) != 0:             # 0x53fb9b test BYTE [eax+8],0x3
                    nib = tr[1] & 0xF              # 0x53fba1 mov al,[eax+2] / and 0xf
                    if 0 <= nib < 8 and nib != arg2:
                        continue                   # 0x53fbb3 jne 0x53fbf5 -> next ring entry
                _relocate(W, u, i, found[0], found[1], 2, "A")
                count += 1
                W.log.append(("notifyA", ox, oy, 2))
                # 0x53fbf5: loop continue - no break, the saved origin still anchors k+1
        # both direct entries (0x53fa9b / 0x53faaf) and the ring-loop fall-through (0x53fc07)
        # land here: the nearest-owned-base teleport
        b = W.base_at(ox, oy, arg2)
        if b is not None:
            _relocate(W, u, i, b[0], b[1], W.types[u["type"]]["d0"] & 0x2, "B")
            count += 1
    if count != 0:                                 # 0x53fca2 test eax,eax / je epilogue
        _RA.api_551d70(B, arg2, arg1, 0x2, 1)      # 0x53fcb3  f=arg2  p=arg1
        _RA.api_551cf0(A, cell, arg2, arg1, 0x100000, 1)   # 0x53fcc4  f=arg2  p=arg1
    return count, A, B, cell


# ---------------------------------------------------------------- rivals (each executed)

def rival_unconditional(W, arg1, arg2, **kw):
    """RIVAL 1: the tail writes regardless of the counter."""
    n, A, B, cell = expel_host(W, arg1, arg2, **kw)
    if n == 0:
        _RA.api_551d70(B, arg2, arg1, 0x2, 1)
        _RA.api_551cf0(A, cell, arg2, arg1, 0x100000, 1)
    return n, A, B, cell


def rival_swapped(W, arg1, arg2, **kw):
    """RIVAL 2: the argument names taken at face value (f=arg1, p=arg2)."""
    n, A, B, cell = expel_host(W, arg1, arg2, **kw)
    A2, B2, c2 = _RA.blank(), _RA.blank(), _RA.blank()
    if n:
        _RA.api_551d70(B2, arg1, arg2, 0x2, 1)
        _RA.api_551cf0(A2, c2, arg1, arg2, 0x100000, 1)
    return n, A2, B2, c2


def rival_mask1(W, arg1, arg2, **kw):
    """RIVAL 3: the B write is the pact mask 0x1 instead of 0x2."""
    n, A, B, cell = expel_host(W, arg1, arg2, **kw)
    if n:
        B[arg2][arg1] = (B[arg2][arg1] & ~0x2) | 0x1
    return n, A, B, cell


def rival_mask10000(W, arg1, arg2, **kw):
    """RIVAL 4: the A write is the truce stamp 0x10000 instead of 0x100000."""
    n, A, B, cell = expel_host(W, arg1, arg2, **kw)
    if n:
        A[arg2][arg1] = (A[arg2][arg1] & ~0x100000) | 0x10000
    return n, A, B, cell


def rival_distinct(W, arg1, arg2, **kw):
    """RIVAL 5: the counter counts distinct units, not relocation events."""
    n, A, B, cell = expel_host(W, arg1, arg2, **kw)
    seen = sorted(set(e[1] for e in W.log if e[0] == "reloc"))
    return len(seen), A, B, cell


def rival_owner2(W, arg1, arg2, **kw):
    """RIVAL 6: the tile-owner test reads the owner NIBBLE at rec+2 instead of rec+7."""
    n, A, B, cell = expel_host(W, arg1, arg2, **kw)
    if n == 0:
        for u in W.units:
            tr = W.tile(u["x"], u["y"])
            if u["owner"] == arg2 and (tr[1] & 0xF) == arg1 and tr[2] != arg1:
                _RA.api_551d70(B, arg2, arg1, 0x2, 1)
                _RA.api_551cf0(A, cell, arg2, arg1, 0x100000, 1)
                n = 1
                break
    return n, A, B, cell


# ---------------------------------------------------------------- scenarios

def _type(b4=0, b10=0, d0=0, domain=0):
    return {"b4": b4, "b10": b10, "d0": d0, "domain": domain}


def _unit(x, y, owner, typ=1, flag4=0xFFFFFFFF, b11=9, b27=9):
    return {"x": x, "y": y, "owner": owner, "type": typ, "flag4": flag4, "b11": b11, "b27": b27}


def _world(units, tiles, bases=(), ac860=None, stack=None, types=None):
    W = World()
    W.types = {1: _type(), 2: _type(b10=0xB), 3: _type(domain=1), 4: _type(b4=3)}
    if types:
        W.types.update(types)
    W.units = units
    for (x, y), v in tiles.items():
        W.tiles[(x, y)] = list(v)
    W.bases = list(bases)
    W.ac860 = dict(ac860 or {})
    W.stack = dict(stack or {})
    return W


LAND = lambda owner, b2=0, b8=0: [0x60, b2, owner, b8]   # recbyte0=0x60.. land, +2, +7 owner, +8
SEA = [0x00, 0, 0, 0]


def scenario(name, W, arg1=1, arg2=2, **kw):
    import copy
    W0 = copy.deepcopy(W)
    n, A, B, cell = expel_host(W, arg1, arg2, **kw)
    return {"name": name, "n": n, "A": A, "B": B, "cell": cell, "W": W, "W0": W0}


# ---------------------------------------------------------------- the acceptance

def accept(quiet=False):
    ins = load()
    idx = index(ins)
    body = list(ins[idx[ENTRY]:idx[ENTRY] + EXTENT])
    dump_sha = sha16([str(x) for x in ins])
    exe_sha = hashlib.sha1(open(EXE, "rb").read()).hexdigest()
    print("B40  the expel host FUN_0053f9f0 - unit sweep tail, counter gate, two relation writes")
    print("dump %s sha1 %s" % (os.path.basename(TEXT), dump_sha))
    print("exe  %s sha1 %s" % (os.path.basename(EXE), exe_sha))
    print("body %07x..%07x  %d insns" % (body[0][0], body[-1][0], len(body)))

    # ---- G0 pins
    bad = []
    for addr, mn, op in ANCHORS:
        if addr not in idx or tuple(ins[idx[addr]]) != (addr, mn, op):
            bad.append((hex(addr), ins[idx[addr]][1:] if addr in idx else None, (mn, op)))
    src_ok = (dump_sha == DUMP_SHA and exe_sha == EXE_SHA1)
    pin_ok = (len(ins) > 100000 and len(body) == EXTENT and body[0] == (0x53F9F0, "push", "ebp")
              and body[-1] == (0x53FCD3, "ret", "") and not bad and src_ok)
    print()
    print("G0  pins: %d dump rows (sha %s); body %d insns push-ebp..ret; %d anchors; mismatches %s" %
          (len(ins), dump_sha, len(body), len(ANCHORS), bad))
    gate("G0", pin_ok, "entry 0x53f9f0, extent %d, %d anchors byte-for-byte (bad=%d); dump sha %s, "
         "exe sha1 %s pinned" % (EXTENT, len(ANCHORS), len(bad), dump_sha, exe_sha[:12]))

    # ---- G1 relation-call census + arg provenance
    calls = argprov(body)
    rel = [(a, op, p) for a, op, p in calls if op in ("0x551d70", "0x551cf0")]
    fam_hex = tuple("0x%x" % t for t in FAMILY)
    direct = all(re.match(r"^0x[0-9a-f]+$", op) for _a, op, _p in calls)
    fam = [(a, op) for a, op, _p in calls if op in fam_hex]
    body_idx = {a: i for i, (a, _m, _o) in enumerate(body)}
    tight = all(all(body[body_idx[a] - k][1] == "push" for k in (1, 2, 3, 4))
                for a, _op, _p in rel)
    print()
    print("G1  calls in the body: %d (all direct=%s); family calls %s; four tight pushes=%s" %
          (len(calls), direct, [(hex(a), op) for a, op in fam], tight))
    decoded = []
    for a, op, p in rel:
        args = list(reversed(p))     # cdecl: the LAST push is arg 1
        decoded.append((a, op, args))
        print("    %07x call %s  pushes %s -> args %s" % (a, op, p, args))
    want = [
        (SITE_570, "0x551d70", [("ARG", 2), ("ARG", 1), ("IMM", 2), ("IMM", 1)]),
        (SITE_CF0, "0x551cf0", [("ARG", 2), ("ARG", 1), ("IMM", 0x100000), ("IMM", 1)]),
    ]
    gate("G1", decoded == want and direct and tight
         and fam == [(SITE_570, "0x551d70"), (SITE_CF0, "0x551cf0")],
         "all %d calls direct; the family {551a20,551c40,551cf0,551d70} is reached EXACTLY twice "
         "(0x53fcb3->551d70, 0x53fcc4->551cf0), each with 4 immediately-preceding pushes; decoded "
         "f=ARG2 p=ARG1, masks 0x2 / 0x100000, mode 1" % len(calls))

    # ---- G2 the counter cell and its guard
    writes = [(a, mn, op) for a, mn, op in body if op.startswith("DWORD PTR [ebp-0x4]")
              or op.startswith("BYTE PTR [ebp-0x4]")]
    incs = [a for a, mn, op in body if mn == "inc" and op == "eax" and a in COUNT_INC]
    print()
    print("G2  count-cell stores: %s" % [(hex(a), mn) for a, mn, _ in writes])
    print("    inc sites %s ; test/je %s/%s -> %s" %
          ([hex(a) for a in incs], hex(COUNT_TEST), hex(COUNT_JE),
           ins[idx[COUNT_JE]][2]))
    init_ok = (ins[idx[0x53F9FC]] == (0x53F9FC, "xor", "eax,eax")
               and ins[idx[0x53FA01]] == (0x53FA01, "mov", "DWORD PTR [ebp-0x4],eax"))
    # the pairing law: each `inc eax` is followed by the store of eax, and reads the cell back
    # within 4 instructions - so the counter really is read-modify-written at those two sites
    pair_ok, pair_stores, prev_ok = [], [], []
    for a in COUNT_INC:
        i = idx[a]
        nxt = ins[i + 1]
        back = [ins[j][1:] for j in range(max(0, i - 4), i)]
        pair_ok.append(nxt[1:] == ("mov", "DWORD PTR [ebp-0x4],eax")
                       and ("mov", "eax,DWORD PTR [ebp-0x4]") in back)
        pair_stores.append(nxt[0])
        near = [ins[j] for j in range(max(0, i - 20), i) if ins[j][1] == "call"]
        prev_ok.append(any(x[2] == "0x5ab320" for x in near))
    store_addrs = [a for a, _mn, _op in writes]
    stores_exact = sorted(store_addrs) == sorted([0x53FA01] + pair_stores)
    epi = [ins[idx[EPILOGUE] + k][1:] for k in range(4)]
    je_ok = (ins[idx[COUNT_TEST]][1:] == ("test", "eax,eax")
             and ins[idx[COUNT_JE]][1:] == ("je", "0x53fccf")
             and ins[idx[0x53FA07]][1:] == ("jle", "0x53fccf"))
    print("    pairs (inc -> store, cell reload in window): %s stores at %s" %
          (pair_ok, [hex(x) for x in pair_stores]))
    gate("G2", len(writes) == 3 and set(incs) == set(COUNT_INC) and init_ok
         and all(pair_ok) and stores_exact and all(prev_ok) and je_ok
         and epi == [("pop", "esi"), ("mov", "esp,ebp"), ("pop", "ebp"), ("ret", "")],
         "count cell: init mov 0 @0x53fa01; the 3 stores are exactly {init}+{store after each "
         "`inc eax`} (%s), each `mov eax,[cell]` within 4 insns and `call 0x5ab320` within 20 "
         "(%s); `test eax,eax / je 0x53fccf` = epilogue %s (0 units `jle 0x53fccf` too)" %
         ([hex(x) for x in store_addrs], prev_ok, epi))

    # ---- G3 the filter chain decoded from the bytes
    disp = unit_displacements(body)
    sc_type = [scale_at(body, idx[a] - idx[ENTRY])[0] for a in TYPE_SCALE_SITES]
    sc_base = scale_at(body, idx[0x53FC1F] - idx[ENTRY])[0]
    sc_dom = scale_at(body, idx[DOMAIN_SCALE_SITE] - idx[ENTRY])[0]
    masks = [op.split(",")[1] for a, mn, op in body if mn == "and" and "0xfcffbdff" in op]
    stride = [a for a, mn, op in body if mn == "add" and op == "esi,0x34"]
    ring = [(ins[idx[0x53FABF]][1:]), (ins[idx[0x53FAF3]][1:]), (ins[idx[0x53FBF8]][1:]),
            (ins[idx[0x53FBFB]][1:])]
    print()
    print("G3  unit displacements %s" % [hex(v) for v in disp])
    print("    scales: type %s (expect 52,52)  base %d (304)  domain %d (144)" % (sc_type, sc_base, sc_dom))
    print("    flag mask sites %d (%s)  stride sites %s  ring %s" %
          (len(masks), sorted(set(masks)), [hex(a) for a in stride], ring))
    ctx = (ins[idx[0x53FA24]][1:] == ("movsx", "eax,WORD PTR [esi+0xa]")
           and ins[idx[0x53FC60]][1:] == ("movsx", "eax,WORD PTR [esi+0xa]")
           and ins[idx[0x53FC6A]][1:] == ("mov", "eax,DWORD PTR [edx*4+0x98ada8]")
           and ins[idx[0x53FC2B]][1:] == ("movsx", "ecx,WORD PTR [eax+0x95da12]")
           and ins[idx[0x53FC32]][1:] == ("movsx", "eax,WORD PTR [eax+0x95da10]")
           and ins[idx[0x53FA93]][1:] == ("mov", "al,BYTE PTR [ecx+0x92ae81]")
           and ins[idx[0x53FC13]][1:] == ("call", "0x4e3700"))
    g3 = (ctx and (RING_LIMIT // 4) == len(RING_DX) == 8 and disp == [0, 2, 4, 0xA, 0xE, 0x11, 0x27]
          and sc_type == [52, 52] and sc_base == 304 and sc_dom == 144
          and masks == ["0xfcffbdff", "0xfcffbdff"] and stride == [0x53FC90]
          and ring == [("mov", "eax,DWORD PTR [edx+0x6784a0]"), ("mov", "edi,DWORD PTR [edx+0x6784c4]"),
                       ("add", "edx,0x4"), ("cmp", "edx,0x20")]
          and ins[idx[0x53FA31]][1:] == ("cmp", "BYTE PTR [ecx+0x98adb2],0xb")
          and ins[idx[0x53FA6C]][1:] == ("and", "edx,0xffffffe0")
          and ins[idx[0x53FA6F]][1:] == ("cmp", "edx,0x60")
          and ins[idx[0x53FA78]][1:] == ("movsx", "eax,BYTE PTR [eax+0x7]")
          and ins[idx[0x53FA7C]][1:] == ("cmp", "eax,DWORD PTR [ebp+0x8]")
          and ins[idx[0x53F9F6]][1:] == ("mov", "ecx,DWORD PTR ds:0x985af0")
          and ins[idx[0x53FAC5]][1:] == ("mov", "cl,BYTE PTR ds:0x92a394"))
    gate("G3", g3,
         "filters: unit fields %s, owner +0xe vs arg2, type byte 0xb, land>=0x60, tile owner +7 vs "
         "arg1, ring 8x4 (0x6784a0/dy 0x6784c4, limit 0x20 = 8 entries), mask 0xfcffbdff x2, stride "
         "0x34 @0x53fc90; both 52 chains seeded by `movsx eax,[esi+0xa]` (2nd closes into "
         "`[edx*4+0x98ada8]`), 304 chain feeds base x/y loads 0x95da10/12, 144 chain feeds "
         "`[ecx+0x92ae81]`, 0x4e3700 called @0x53fc13" % [hex(v) for v in disp])

    # ---- G4 the model executes the host
    # S1 ring home only: the unit is moved to the ring tile, no base of its own exists
    tiles = {(10, 10): LAND(1)}
    for k in range(8):
        tiles[(10 + RING_DX[k], 10 + RING_DY[k])] = LAND(1)
    tiles[(11, 10)] = LAND(2)
    S1 = scenario("S1 ring-home", _world([_unit(10, 10, 2)], tiles, ac860={0: 1}))
    # S2 base teleport (direct: the 0x5ac860 oracle answers 0)
    S2 = scenario("S2 base-direct", _world([_unit(10, 10, 2)], {(10, 10): LAND(1)},
                                           bases=[(40, 10, 2), (20, 10, 2)], ac860={0: 0}))
    # S2b ring home AND the fall-through to the base: ONE unit, TWO relocations
    S2b = scenario("S2b ring+base", _world([_unit(10, 10, 2)], tiles,
                                           bases=[(20, 10, 2)], ac860={0: 1}))
    # S3 the tile belongs to arg2, not arg1
    S3 = scenario("S3 not-a-land", _world([_unit(10, 10, 2)], {(10, 10): LAND(2)},
                                          bases=[(20, 10, 2)], ac860={0: 1}))
    # S4 no units at all
    S4 = scenario("S4 empty", _world([], {}))
    # S5 the type byte 0xb gate
    S5 = scenario("S5 type-0xb", _world([_unit(10, 10, 2, typ=2)], {(10, 10): LAND(1)},
                                        bases=[(20, 10, 2)], ac860={0: 0}))
    # S6 a third-party veto tile first, then a valid home
    tiles6 = {(10, 10): LAND(1)}
    for k in range(8):
        tiles6[(10 + RING_DX[k], 10 + RING_DY[k])] = LAND(1)
    tiles6[(11, 10)] = LAND(2, b2=3, b8=1)      # rec+8 & 3 -> owner nibble 3 -> veto, keep scanning
    tiles6[(11, 11)] = LAND(2)
    S6 = scenario("S6 veto-then-home", _world([_unit(10, 10, 2)], tiles6, ac860={0: 1}))
    # S7 a water tile whose stack relay answers > 0 is a home
    tiles7 = {(10, 10): LAND(1)}
    for k in range(8):
        tiles7[(10 + RING_DX[k], 10 + RING_DY[k])] = SEA
    tiles7[(11, 10)] = SEA
    S7 = scenario("S7 water-relay", _world([_unit(10, 10, 2)], tiles7,
                                           ac860={0: 1}, stack={(11, 10): 1}))
    # S8 one unit, TWO qualifying ring homes: the counter is the RELOCATION count
    tiles8 = {(10, 10): LAND(1)}
    for k in range(8):
        tiles8[(10 + RING_DX[k], 10 + RING_DY[k])] = LAND(1)
    tiles8[(11, 10)] = LAND(2)
    tiles8[(11, 11)] = LAND(2)
    S8 = scenario("S8 two-homes", _world([_unit(10, 10, 2)], tiles8, ac860={0: 1}))
    # S9 seeded words are ORed into, the lease cell is untouched
    A9, B9, C9 = _RA.blank(), _RA.blank(), _RA.blank()
    B9[2][1] = 0x40
    A9[2][1] = 0x10
    S9 = scenario("S9 seeded", _world([_unit(10, 10, 2)], {(10, 10): LAND(1)},
                                      bases=[(20, 10, 2)], ac860={0: 0}), A=A9, B=B9, cell=C9)
    # S10 the tile-owner test is rec+7, not the rec+2 nibble (a rival reddens here)
    S10 = scenario("S10 owner-nibble", _world([_unit(10, 10, 2)], {(10, 10): LAND(0, b2=1)},
                                              ac860={0: 0}))

    print()
    for S in (S1, S2, S2b, S3, S4, S5, S6, S7, S8, S9, S10):
        print("    %-16s count=%d  unit=(%d,%d)  B[2][1]=%#x A[2][1]=%#x cell=%#x" %
              (S["name"], S["n"], S["W"].units[0]["x"] if S["W"].units else -1,
               S["W"].units[0]["y"] if S["W"].units else -1,
               S["B"][2][1], S["A"][2][1], S["cell"][2][1]))
    g4 = (S1["n"] == 1 and S1["W"].units[0]["x"] == 11 and S1["W"].units[0]["y"] == 10
          and S1["B"][2][1] == 0x2 and S1["A"][2][1] == 0x100000
          and S1["B"][1][2] == 0 and S1["A"][1][2] == 0 and S1["cell"][2][1] == 0
          and S2["n"] == 1 and S2["W"].units[0]["x"] == 20 and S2["B"][2][1] == 0x2
          and S2b["n"] == 2 and S2b["W"].units[0]["x"] == 20 and S2b["W"].units[0]["y"] == 10
          and S3["n"] == 0 and S3["B"][2][1] == 0 and S3["A"][2][1] == 0
          and S4["n"] == 0 and S4["B"][2][1] == 0
          and S5["n"] == 0 and S5["B"][2][1] == 0
          and S6["n"] == 1 and S6["W"].units[0]["x"] == 11 and S6["W"].units[0]["y"] == 11
          and S7["n"] == 1 and S7["W"].units[0]["x"] == 11 and S7["W"].units[0]["y"] == 10
          and S8["n"] == 2 and S8["W"].units[0]["x"] == 11 and S8["W"].units[0]["y"] == 11
          and S8["B"][2][1] == 0x2 and S8["A"][2][1] == 0x100000
          and S10["n"] == 0 and S10["B"][2][1] == 0)
    gate("G4", g4,
         "execution (path B's nearest-base 0x4e3700 is a DECLARED oracle: nearest by Manhattan, "
         "far base listed first still loses - S2 picks (20,10) over (40,10)): S1 ring-home count 1 "
         "-> B[2][1]=2 A[2][1]=0x100000; S2 base-teleport count 1; "
         "S2b ring+fallthrough count 2; S3/S4/S5/S10 count 0; S6 veto-then-home; S7 water-relay; "
         "S8 two homes -> count 2 from ONE unit; row=f arg2, col=p arg1 only")

    # ---- G5 seeded bits OR, lease cell untouched
    gate("G5", S9["B"][2][1] == 0x42 and S9["A"][2][1] == 0x100010 and S9["cell"][2][1] == 0
         and S1["cell"][2][1] == 0,
         "S9 seeds 0x40/0x10 -> %#x/%#x (OR, preserved); the 0x100000 mask carries no 0x40 so the "
         "B37 lease cell stays %#x" % (S9["B"][2][1], S9["A"][2][1], S9["cell"][2][1]))

    # ---- G6 parity with M375's recorded evidence line
    ev_path = os.path.join(ROOT, "evidence/m375_relation_bits.txt")
    ev = open(ev_path).read() if os.path.exists(ev_path) else ""
    m1 = re.search(r"mask 0x100000 set once, at \['(\w+)'\]", ev)
    m2 = re.search(r"unit-array stride add esi,0x34 inside FUN_0053f9f0\.\.: \['(\w+)'\]", ev)
    mine_calls = ["%08x" % a for a, op, _p in rel if op == "0x551cf0"]
    mine_stride = ["%08x" % a for a in stride]
    print()
    print("G6  M375 evidence: 0x100000 site %s, stride site %s ; mine: %s, %s" %
          (m1.group(1) if m1 else None, m2.group(1) if m2 else None, mine_calls, mine_stride))
    gate("G6", bool(m1 and m2) and [m1.group(1)] == mine_calls and [m2.group(1)] == mine_stride,
         "M375's recorded line names the same single 0x100000 site and the same stride site as the "
         "census above")

    # ---- G7 rivals FAIL on the printed numbers (each run on a FRESH copy of its world)
    import copy
    def fresh(S):
        W2 = copy.deepcopy(S["W0"])
        W2.log = []
        return W2
    r1 = rival_unconditional(fresh(S4), 1, 2)
    r2 = rival_swapped(fresh(S1), 1, 2)
    r3 = rival_mask1(fresh(S1), 1, 2)
    r4 = rival_mask10000(fresh(S1), 1, 2)
    r5 = rival_distinct(fresh(S8), 1, 2)
    r6 = rival_owner2(fresh(S10), 1, 2)
    print()
    print("G7  rivals: uncond-tail on S4 B=%#x (measured 0) | swapped S1 B[1][2]=%#x (measured 0, "
          "B[2][1]=%#x) | mask1 B[2][1]=%#x | mask10000 A[2][1]=%#x | distinct-count on S8=%d "
          "(measured %d) | owner-nibble on S10 B=%#x" %
          (r1[2][2][1], r2[2][1][2], r2[2][2][1], r3[2][2][1], r4[1][2][1], r5[0], S8["n"],
           r6[2][2][1]))
    g7 = (r1[2][2][1] == 0x2 and S4["B"][2][1] == 0
          and r2[2][1][2] == 0x2 and S1["B"][1][2] == 0 and r2[2][2][1] == 0
          and r3[2][2][1] != S1["B"][2][1] and r4[1][2][1] != S1["A"][2][1]
          and r5[0] != S8["n"] and r6[2][2][1] == 0x2 and S10["B"][2][1] == 0)
    gate("G7", g7,
         "six rivals fail on the printed numbers: unconditional tail writes on S4; swapped args put "
         "0x2 at B[1][2]; mask 0x1; mask 0x10000; distinct-unit counter %d vs %d; owner-nibble "
         "anti-case writes where the model refuses" % (r5[0], S8["n"]))

    # ---- G8 digests twice
    def dig(ins_):
        b = ins_[index(ins_)[ENTRY]:index(ins_)[ENTRY] + EXTENT]
        return sha16(["%x:%s:%s" % (a, m, o) for a, m, o in b] +
                     [str(x) for x in argprov(b) if x[1] in ("0x551d70", "0x551cf0")] +
                     ["rows=%d" % len(ins_)])
    d1 = dig(ins)
    ins2 = load()
    d2 = dig(ins2)
    print()
    print("digest %s / %s" % (d1, d2))
    gate("G8", len(ins) == len(ins2) and d1 == d2,
         "two decodes of the dump agree (body digest %s)" % d1)

    n_ok, n_all = len(OK), len(OK) + len(FAIL)
    if FAIL:
        print("FAIL B40: %d/%d gates  red: %s" % (n_ok, n_all, sorted(set(FAIL))))
        return 1
    print("PASS B40: %d/%d gates  digest %s" % (n_ok, n_all, d1))
    return 0


def main(argv=None):
    return accept()


if __name__ == "__main__":
    sys.exit(main())
