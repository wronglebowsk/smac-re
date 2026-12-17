# P69-ANS hook: P58 hook + per-visit governor input capture (base buildings,
# owner faction tech/strategy/energy record, player state pointer struct, cross-faction
# slices, boundary all-faction + unit table, static item/design tables).
set pagination off
set confirm off
set breakpoint pending on
handle SIGSTOP nostop noprint pass
handle SIGCONT nostop noprint pass
handle SIGUSR1 nostop noprint pass
handle SIGUSR2 nostop noprint pass
handle SIGPIPE nostop noprint pass
handle SIGALRM nostop noprint pass
handle SIGCHLD nostop noprint pass
handle SIGIO nostop noprint pass
handle SIGURG nostop noprint pass
handle SIGWINCH nostop noprint pass
handle SIGVTALRM nostop noprint pass
set $ptd = 0
python
import gdb, zlib, base64, struct, sys
FOS = [(0, 8), (0x14, 8), (0x120, 4), (0x21c, 4), (0x290, 4), (0x358, 4), (0x67c, 4),
       (0x80c, 4), (0x1058, 4), (0x1124, 4), (0x1130, 48), (0x1174, 32)]
def _m(a, n):
    return gdb.selected_inferior().read_memory(int(a), int(n)).tobytes()
def _z(b):
    return base64.b64encode(zlib.compress(b, 9)).decode()
def _out(s):
    sys.stdout.write(s + "\n")
    sys.stdout.flush()
def _ps():
    p = struct.unpack("<I", _m(0x8f0d60, 4))[0]
    return p, _m(p, 0x140)
def _fo():
    return b"".join(_m(0x94d434 + g * 0x20bc + off, ln) for g in range(8) for off, ln in FOS)
def emit_p69(b):
    b = int(b)
    r, y = struct.unpack("<II", _m(0x985afc, 8))
    bb = 0x95da10 + b * 0x130
    br = _m(bb, 0x130)
    o = br[4]
    fr = _m(0x94d434 + o * 0x20bc, 0x20bc)
    st = _m(0x927a68 + o * 0x59c, 0x59c)
    pp, ps = _ps()
    fo = _fo()
    bf = struct.unpack("<I", br[0x30:0x34])[0]
    bld = br[0x8c:0x9c].hex()
    s0, s8, s12 = struct.unpack("<i", st[0:4])[0], struct.unpack("<i", st[8:12])[0], struct.unpack("<i", st[12:16])[0]
    en = struct.unpack("<i", fr[0x3f4:0x3f8])[0]
    _out("P69 y=%u r=%u b=%d o=%u bf=0x%08x bld=%s strat=%d,%d,%d en=%d psp=0x%08x brec=%s frec=%s stz=%s ps=%s fo=%s"
         % (y, r, b, o, bf, bld, s0, s8, s12, en, pp, _z(br), _z(fr), _z(st), _z(ps), _z(fo)))
def emit_state():
    r, y = struct.unpack("<II", _m(0x985afc, 8))
    n = struct.unpack("<I", _m(0x985af0, 4))[0]
    if n > 0x400:
        n = 0x400
    pp, ps = _ps()
    _out("P69S y=%u r=%u nunit=%d psp=0x%08x ps=%s fall=%s unit=%s" % (
        y, r, n, pp, _z(ps), _z(_m(0x94d434, 8 * 0x20bc)), _z(_m(0x933278, n * 0x34))))
    if y == 2151:
        _out("P69T y=%u r=%u item=%s des=%s" % (
            y, r, _z(_m(0x984d38, 0xdc4)), _z(_m(0x98ada8, 0x6800))))
end
break *0x5804b6
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5804b6 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x5804c7
commands
silent
printf "LCG_INIT state0x999fa0=0x%08x (%u)\n", *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0
printf "BOUNDARY t=0 year=%u round=%u crt=0x%08x (%u) lcg=0x%08x (%u) ptd=0x%08x src=seed\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)($ptd+0x14), *(unsigned int*)($ptd+0x14), *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0, $ptd
continue
end
break *0x5804c1
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5804c1 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x5b0a01
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5b0a01 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x5b0a07
commands
silent
printf "LCG_CLIMATE state0x999fa0=0x%08x (%u)\n", *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0
continue
end
break *0x5907f5
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5907f5 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x591051
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=591051 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x64c6ee
commands
silent
printf "CRT_SRAND state=0x%08x (%u)\n", *(unsigned int*)($eax+0x14), *(unsigned int*)($eax+0x14)
set $ptd = $eax
continue
end
break *0x51f554
commands
silent
printf "BOUNDARY year=%u round=%u crt=0x%08x (%u) lcg=0x%08x (%u) ptd=0x%08x src=yearstore\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)($ptd+0x14), *(unsigned int*)($ptd+0x14), *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0, $ptd
set $nb = *(unsigned int*)0x985af4
if $nb > 0
printf "BASESNAP y=%u r=%u i=0 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9820692), *(unsigned char*)(9820694), *(short*)(9820688), *(short*)(9820690), *(int*)(9820768), *(int*)(9820752)
end
if $nb > 1
printf "BASESNAP y=%u r=%u i=1 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9820996), *(unsigned char*)(9820998), *(short*)(9820992), *(short*)(9820994), *(int*)(9821072), *(int*)(9821056)
end
if $nb > 2
printf "BASESNAP y=%u r=%u i=2 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9821300), *(unsigned char*)(9821302), *(short*)(9821296), *(short*)(9821298), *(int*)(9821376), *(int*)(9821360)
end
if $nb > 3
printf "BASESNAP y=%u r=%u i=3 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9821604), *(unsigned char*)(9821606), *(short*)(9821600), *(short*)(9821602), *(int*)(9821680), *(int*)(9821664)
end
if $nb > 4
printf "BASESNAP y=%u r=%u i=4 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9821908), *(unsigned char*)(9821910), *(short*)(9821904), *(short*)(9821906), *(int*)(9821984), *(int*)(9821968)
end
if $nb > 5
printf "BASESNAP y=%u r=%u i=5 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9822212), *(unsigned char*)(9822214), *(short*)(9822208), *(short*)(9822210), *(int*)(9822288), *(int*)(9822272)
end
if $nb > 6
printf "BASESNAP y=%u r=%u i=6 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9822516), *(unsigned char*)(9822518), *(short*)(9822512), *(short*)(9822514), *(int*)(9822592), *(int*)(9822576)
end
if $nb > 7
printf "BASESNAP y=%u r=%u i=7 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9822820), *(unsigned char*)(9822822), *(short*)(9822816), *(short*)(9822818), *(int*)(9822896), *(int*)(9822880)
end
if $nb > 8
printf "BASESNAP y=%u r=%u i=8 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9823124), *(unsigned char*)(9823126), *(short*)(9823120), *(short*)(9823122), *(int*)(9823200), *(int*)(9823184)
end
if $nb > 9
printf "BASESNAP y=%u r=%u i=9 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9823428), *(unsigned char*)(9823430), *(short*)(9823424), *(short*)(9823426), *(int*)(9823504), *(int*)(9823488)
end
if $nb > 10
printf "BASESNAP y=%u r=%u i=10 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9823732), *(unsigned char*)(9823734), *(short*)(9823728), *(short*)(9823730), *(int*)(9823808), *(int*)(9823792)
end
if $nb > 11
printf "BASESNAP y=%u r=%u i=11 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9824036), *(unsigned char*)(9824038), *(short*)(9824032), *(short*)(9824034), *(int*)(9824112), *(int*)(9824096)
end
if $nb > 12
printf "BASESNAP y=%u r=%u i=12 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9824340), *(unsigned char*)(9824342), *(short*)(9824336), *(short*)(9824338), *(int*)(9824416), *(int*)(9824400)
end
if $nb > 13
printf "BASESNAP y=%u r=%u i=13 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9824644), *(unsigned char*)(9824646), *(short*)(9824640), *(short*)(9824642), *(int*)(9824720), *(int*)(9824704)
end
if $nb > 14
printf "BASESNAP y=%u r=%u i=14 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9824948), *(unsigned char*)(9824950), *(short*)(9824944), *(short*)(9824946), *(int*)(9825024), *(int*)(9825008)
end
if $nb > 15
printf "BASESNAP y=%u r=%u i=15 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9825252), *(unsigned char*)(9825254), *(short*)(9825248), *(short*)(9825250), *(int*)(9825328), *(int*)(9825312)
end
if $nb > 16
printf "BASESNAP y=%u r=%u i=16 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9825556), *(unsigned char*)(9825558), *(short*)(9825552), *(short*)(9825554), *(int*)(9825632), *(int*)(9825616)
end
if $nb > 17
printf "BASESNAP y=%u r=%u i=17 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9825860), *(unsigned char*)(9825862), *(short*)(9825856), *(short*)(9825858), *(int*)(9825936), *(int*)(9825920)
end
if $nb > 18
printf "BASESNAP y=%u r=%u i=18 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9826164), *(unsigned char*)(9826166), *(short*)(9826160), *(short*)(9826162), *(int*)(9826240), *(int*)(9826224)
end
if $nb > 19
printf "BASESNAP y=%u r=%u i=19 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9826468), *(unsigned char*)(9826470), *(short*)(9826464), *(short*)(9826466), *(int*)(9826544), *(int*)(9826528)
end
if $nb > 20
printf "BASESNAP y=%u r=%u i=20 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9826772), *(unsigned char*)(9826774), *(short*)(9826768), *(short*)(9826770), *(int*)(9826848), *(int*)(9826832)
end
if $nb > 21
printf "BASESNAP y=%u r=%u i=21 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9827076), *(unsigned char*)(9827078), *(short*)(9827072), *(short*)(9827074), *(int*)(9827152), *(int*)(9827136)
end
if $nb > 22
printf "BASESNAP y=%u r=%u i=22 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9827380), *(unsigned char*)(9827382), *(short*)(9827376), *(short*)(9827378), *(int*)(9827456), *(int*)(9827440)
end
if $nb > 23
printf "BASESNAP y=%u r=%u i=23 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9827684), *(unsigned char*)(9827686), *(short*)(9827680), *(short*)(9827682), *(int*)(9827760), *(int*)(9827744)
end
if $nb > 24
printf "BASESNAP y=%u r=%u i=24 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9827988), *(unsigned char*)(9827990), *(short*)(9827984), *(short*)(9827986), *(int*)(9828064), *(int*)(9828048)
end
if $nb > 25
printf "BASESNAP y=%u r=%u i=25 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9828292), *(unsigned char*)(9828294), *(short*)(9828288), *(short*)(9828290), *(int*)(9828368), *(int*)(9828352)
end
if $nb > 26
printf "BASESNAP y=%u r=%u i=26 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9828596), *(unsigned char*)(9828598), *(short*)(9828592), *(short*)(9828594), *(int*)(9828672), *(int*)(9828656)
end
if $nb > 27
printf "BASESNAP y=%u r=%u i=27 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9828900), *(unsigned char*)(9828902), *(short*)(9828896), *(short*)(9828898), *(int*)(9828976), *(int*)(9828960)
end
if $nb > 28
printf "BASESNAP y=%u r=%u i=28 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9829204), *(unsigned char*)(9829206), *(short*)(9829200), *(short*)(9829202), *(int*)(9829280), *(int*)(9829264)
end
if $nb > 29
printf "BASESNAP y=%u r=%u i=29 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9829508), *(unsigned char*)(9829510), *(short*)(9829504), *(short*)(9829506), *(int*)(9829584), *(int*)(9829568)
end
if $nb > 30
printf "BASESNAP y=%u r=%u i=30 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9829812), *(unsigned char*)(9829814), *(short*)(9829808), *(short*)(9829810), *(int*)(9829888), *(int*)(9829872)
end
if $nb > 31
printf "BASESNAP y=%u r=%u i=31 owner=%u pop=%u x=%d y2=%d head=%d min=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned char*)(9830116), *(unsigned char*)(9830118), *(short*)(9830112), *(short*)(9830114), *(int*)(9830192), *(int*)(9830176)
end
python emit_state()
continue
end
break *0x625ad4
commands
silent
printf "LCG_SEED call=625ad4 arg=0x%08x (%u) ret=0x%08x year=%u round=%u lcg_before=0x%08x\n", *(unsigned int*)($esp+4), *(unsigned int*)($esp+4), *(unsigned int*)$esp, *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)0x999fa0
continue
end
break *0x4e5560
commands
silent
set $b = *(int*)($esp+4)
if $b >= 0 && $b < 0x100
printf "QUEUE y=%u r=%u base=%d owner=%u item=%d head_before=%d min=%d bx=%d by=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, $b, *(unsigned char*)(0x95da14 + $b*0x130), *(int*)($esp+8), *(int*)(0x95da60 + $b*0x130), *(int*)(0x95da50 + $b*0x130), *(short*)(0x95da10 + $b*0x130), *(short*)(0x95da12 + $b*0x130)
python emit_p69(int(gdb.parse_and_eval("$b")))
end
continue
end
break *0x56cdf0
commands
silent
set $u = *(int*)($esp+4)
if $u >= 0 && $u < 0x400
set $t = *(short*)(0x933282 + $u*0x34)
if $t >= 0
if *(unsigned char*)(0x98adb2 + $t*0x34) == 8
printf "AIPOD y=%u r=%u unit=%d owner=%u type=%d plan=8 order=%u x=%d y2=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, $u, *(unsigned char*)(0x933286 + $u*0x34), $t, *(unsigned char*)(0x933289 + $u*0x34), *(short*)(0x933278 + $u*0x34), *(short*)(0x93327a + $u*0x34)
end
end
end
continue
end
break *0x55f650
commands
silent
set $u = *(int*)($esp+4)
if $u >= 0 && $u < 0x400
set $t = *(short*)(0x933282 + $u*0x34)
if $t >= 0
if *(unsigned char*)(0x98adb2 + $t*0x34) == 8
printf "PODCALL y=%u r=%u unit=%d owner=%u type=%d order=%u x=%d y2=%d caller=0x%08x\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, $u, *(unsigned char*)(0x933286 + $u*0x34), $t, *(unsigned char*)(0x933289 + $u*0x34), *(short*)(0x933278 + $u*0x34), *(short*)(0x93327a + $u*0x34), *(unsigned int*)$esp
end
end
end
continue
end
break *0x4cca50
commands
silent
set $u = *(int*)($esp+4)
if $u >= 0 && $u < 0x400
printf "FOUNDCALL y=%u r=%u unit=%d owner=%u x=%d y2=%d caller=0x%08x nameptr=0x%08x\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, $u, *(unsigned char*)(0x933286 + $u*0x34), *(short*)(0x933278 + $u*0x34), *(short*)(0x93327a + $u*0x34), *(unsigned int*)$esp, *(unsigned int*)($esp+8)
end
continue
end
break *0x563d8b
commands
silent
set $u = *(int*)($ebp+8)
printf "FOUNDRES y=%u r=%u unit=%d result=%d\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, $u, $eax
continue
end
continue
