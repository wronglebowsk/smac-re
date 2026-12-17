"""sim.diplo2core - B109 diplomacy state machine core.

Canonical relation states named from word A by B36's classifier order (AT_WAR, then
ladder PACT/TREATY/TRUCE, then commlink, else NONE), the 6x5 transition-table
builder (executors injected so the accept can drive the byte program and the
model), the Diplomacy2 wrapper and the B57-shaped AI choice over a turn.
"""
from sim import relations as R

STATES = ("NONE", "CONTACT", "TRUCE", "TREATY", "PACT", "WAR")
ACTIONS = ("contact", "truce", "treaty", "pact", "vendetta")
PEACE = ("truce", "treaty", "pact")
REPS = {"NONE": 0x0, "CONTACT": 0x8, "TRUCE": 0x4, "TREATY": 0x2, "PACT": 0x3,
        "WAR": 0x80000118}
LADDER = (("PACT", 0x1), ("TREATY", 0x2), ("TRUCE", 0x4))
SCHEDULE = ["contact", "truce", "treaty", "pact", "vendetta", "expel",
            "contact", None]
LEASE_MASK = 0x40
LEASE_TICKS = 50


def state_of(word):
    """The canonical state of a word A: WAR wins, then ladder PACT>1 TREATY>2 TRUCE>4."""
    if word & R.AT_WAR:
        return "WAR"
    for name, bit in LADDER:
        if word & bit:
            return name
    if word & R.COMMLINK:
        return "CONTACT"
    return "NONE"


def build_table(byte_exec, model_exec, mask_of):
    """6 states x 5 actions through both executors; each executor returns (ab, ba)."""
    rows = []
    for st in STATES:
        pre = REPS[st]
        for act in ACTIONS:
            m = mask_of(act)
            wb, wba = byte_exec(pre, m)
            wm, wma = model_exec(pre, m)
            rows.append((st, act, pre, m, wb, wba, wm, wma, state_of(wb)))
    return rows


def table_lines(rows):
    return ["%s %s pre=0x%x mask=0x%x post=0x%x/%#x model=0x%x/%#x -> %s"
            % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]) for r in rows]


class Diplomacy2(object):
    """B51 Diplomacy wrapper exposing the state machine: state() and apply()."""

    def __init__(self, d):
        self.d = d

    def state(self, a, b):
        return state_of(self.d.A[a][b])

    def apply(self, a, b, action):
        pre = self.state(a, b)
        self.d.act(a, b, action)
        return pre, self.state(a, b)


def lease_transition(d, f, p):
    """Arm 0x40 (cell -> 0x32) and tick LEASE_TICKS times; return word/cell/state rows."""
    d.arm_lease(f, p, LEASE_MASK)
    words = [d.A[f][p]]
    cells = [d.C[f][p]]
    states = [state_of(d.A[f][p])]
    for _ in range(LEASE_TICKS):
        d.tick()
        words.append(d.A[f][p])
        cells.append(d.C[f][p])
        states.append(state_of(d.A[f][p]))
    return words, cells, states


def ai_rows(rnd, f, actors, partner_of, allowed):
    """The B57 policy fixture re-expressed as a per-(turn,faction) choice list.

    Turn 0 arms the stable lease first; then SCHEDULE[rnd % 8] picks the action, a
    partner from the actor's allowed list rotated by (rnd//8 + actor index)."""
    out = []
    if rnd == 0 and f in actors:
        out.append(("lease", partner_of[f]))
    kind = SCHEDULE[rnd % 8]
    if kind and f in actors:
        others = allowed.get(f) or []
        if others:
            partner = others[((rnd // 8) + actors.index(f)) % len(others)]
            out.append((kind, partner))
    return out
