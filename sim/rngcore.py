"""sim.rngcore - pure law for rung B83 (slice P41): the original's two clock-seeded LCGs.

Byte anchors (ghidra_out, image base 0x400000):
  CRT _rand @ 0x64c6f0, shard_023.c:213-220:
      state = state*0x343fd + 0x269ec3; return (state >> 16) & 0x7fff.
      srand FUN_0064c6e0 shard_023.c:195-202; default state 1 shard_023.c:4795-4800.
  Game LCG @ ds:0x999fa0, FUN_00625a0f shard_020.c:15694-15707:
      state = state*0x19660d + 0x3c6ef35f;
      draw(lo,hi) = ((state & 0xffff)*(hi-lo) >> 16) + lo (bounds swapped if hi < lo).
      seed setter FUN_00625ad4 -> FUN_006259da shard_020.c:15677-15690:
      XOR swap, net state = arg and returns the old state.
  Seed flow FUN_005804a0 shard_014.c:25938-25941: two timeGetTime() reads ->
      CRT srand, then LCG state.

Pure arithmetic, stdlib only; no file access in this module.
"""
MASK32 = 0xffffffff
CRT_MUL = 0x343fd
CRT_ADD = 0x269ec3
CRT_SHIFT = 0x10
CRT_OUT_MASK = 0x7fff
CRT_DEFAULT = 1
LCG_MUL = 0x19660d
LCG_ADD = 0x3c6ef35f


def inv_crt():
    """Modular inverse of the current CRT multiplier (tied to CRT_MUL)."""
    return pow(CRT_MUL, -1, 1 << 32)


def inv_lcg():
    """Modular inverse of the current LCG multiplier (tied to LCG_MUL)."""
    return pow(LCG_MUL, -1, 1 << 32)


def crt_step(state):
    """_rand: one LCG step -> (new_state, output)."""
    s = (state * CRT_MUL + CRT_ADD) & MASK32
    return s, (s >> CRT_SHIFT) & CRT_OUT_MASK


def crt_inverse(state):
    """Inverse of one _rand step: recover the state before it."""
    return ((state - CRT_ADD) * inv_crt()) & MASK32


def lcg_step(state):
    """FUN_00625a0f / FUN_00625a89: one state step, no draw."""
    return (state * LCG_MUL + LCG_ADD) & MASK32


def lcg_draw(state, lo, hi):
    """FUN_00625a0f: step, then bounded draw from the updated state's low 16 bits."""
    if hi < lo:
        lo, hi = hi, lo
    s = lcg_step(state)
    return s, (((s & 0xffff) * (hi - lo)) >> 16) + lo


def lcg_inverse(state):
    """Inverse of one LCG step."""
    return ((state - LCG_ADD) * inv_lcg()) & MASK32


def lcg_forward_n(state, n):
    for _ in range(n):
        state = lcg_step(state)
    return state


def lcg_inverse_n(state, n):
    for _ in range(n):
        state = lcg_inverse(state)
    return state


class CrtRand:
    """CRT _rand state in the per-thread block (default 1)."""

    def __init__(self, state=CRT_DEFAULT):
        self.state = state & MASK32

    def srand(self, seed):
        """FUN_0064c6e0: set the per-thread state to the argument."""
        self.state = seed & MASK32
        return self

    def rand(self):
        """_rand: step then return bits 16..30."""
        self.state, out = crt_step(self.state)
        return out


class GameLcg:
    """Game LCG at ds:0x999fa0."""

    def __init__(self, state=1):
        self.state = state & MASK32

    def step(self):
        self.state = lcg_step(self.state)
        return self.state

    def seed(self, value):
        """FUN_00625ad4 -> FUN_006259da: state = value, returns the old state."""
        old = self.state
        self.state = value & MASK32
        return old

    def draw(self, lo, hi):
        self.state, out = lcg_draw(self.state, lo, hi)
        return out

    def inverse(self):
        self.state = lcg_inverse(self.state)
        return self.state


class RngPair:
    """FUN_005804a0 seed flow + the reseed sites, with an injected clock."""

    def __init__(self, clock_fn=None, seed_now=True):
        self.crt = CrtRand()
        self.lcg = GameLcg()
        self.calls = []
        self.clock_fn = clock_fn
        if seed_now and clock_fn is not None:
            self.seed_scene()

    def _clock(self):
        fn = self.clock_fn
        assert fn is not None
        t = int(fn())
        self.calls.append(t)
        return t

    def seed_scene(self):
        """FUN_005804a0: clock -> CRT srand, second clock -> LCG state."""
        t1 = self._clock()
        self.crt.srand(t1)
        t2 = self._clock()
        self.lcg.seed(t2)
        return t1, t2

    def reseed_lcg(self):
        """shard_015.c:26568-26569: clock -> LCG state."""
        t = self._clock()
        self.lcg.seed(t)
        return t

    def draw_92a380(self):
        """shard_012.c:11710-11711, 11769-11770: DAT_0092a380 = draw(0,0x7fff) + 1."""
        return self.lcg.draw(0, 0x7fff) + 1

    def resrand_crt_from_92a380(self):
        """shard_013.c:12539: FUN_00530510(DAT_0092a380)."""
        v = self.draw_92a380()
        self.crt.srand(v)
        return v

    def decision_draw(self, lo, hi):
        """shard_015.c:6817-6824, 7490-7493 bracket: seed -> draw -> clock -> seed."""
        t1 = self._clock()
        self.lcg.seed(t1)
        out = self.lcg.draw(lo, hi)
        t2 = self._clock()
        self.lcg.seed(t2)
        return out, t1, t2


def scripted_clock(values):
    """Clock injector: returns the next scripted millisecond value."""
    it = iter(values)
    return lambda: next(it)


def sha16(data):
    import hashlib
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:16]
