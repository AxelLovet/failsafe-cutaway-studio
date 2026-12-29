"""Scenes of fire-hydrant-breakaway-valve, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# FAILSAFE - fire hydrant breakaway valve
# Hydrant units: break plane at z=0, barrel radius .5, pavement at PAVE, valve seat at SEAT. Section plane is y=0, open towards -Y.
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SEAT, PAVE, DROP = -4.2, -.40, .38
HOOK_LOC, HOOK_TGT = (.65, -3.8, 1.1), (-.05, -.35, .0)
PI = math.pi


# ---------------------------------------------------------------- materials
def mustard(): return mat("paint", (.86, .47, .035), .35)
def iron(): return mat("paint", (.13, .20, .23), .45)
def greym(): return mat("metal", (.58, .60, .61), .36)
def sawn(): return mat("paint", (.70, .67, .60), .5)
def creamm(): return mat("paint", (.80, .72, .56), .5)
def water(): return own("hydrantwater", (.07, .36, .78), .52, .45, .08)
def drops(): return own("hydrantdrop", (.50, .78, 1.), .92, .55, .05)
def amberpane(): return mat("emit", (1, .58, .24), emit=1.5)
def bluepane(): return mat("emit", (.22, .42, .55), emit=.6)


# ---------------------------------------------------------------- small geometry
def block(x0, x1, y0, y1, z0, z1, m, parent=None, b=0):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, parent, b)

def circ(r, n=56): return [(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)]

def ringz(ro, ri, z0, z1, m, parent=None):
    o = plate(circ(ro), circ(ri), z1 - z0, m, parent, (0, 0, (z0 + z1) / 2), .01)
    o.rotation_euler = (PI / 2, 0, 0)
    return o

def hexb(r, h, loc, m, parent=None, n=6): return lathe([(r, 0), (r, h * .72), (r * .78, h)], m, parent, loc, n=n, sharp=True)

def cutring(ro, ri, z0, z1, m, parent=None, a=170):
    """Solid ring in section (needs ri > ro/2)."""
    return cutaway([(ro, z0), (ro, z1)], m, parent, wall=ro - ri, open_=a, rim=sawn())

def column(r, z0, z1, m, parent=None):
    """Half cylinder of water behind the section plane, bottom z0(t), top z1(t)."""
    pts = [(r * math.cos(PI + PI * i / 24), r * math.sin(PI + PI * i / 24)) for i in range(25)]
    o = prism(pts, 1, m, parent, rot=(PI / 2, 0, 0), bevel=0)
    bake(o, loc=lambda t: (0, 0, (z0(t) + z1(t)) / 2), scale=lambda t: (1, max(.002, z1(t) - z0(t)), 1))
    return o

def toss(o, p, v, t0, g=6., floor=-9., w=(9, 7, 5)):
    """Ballistic flight from p at t0, stays where it lands, invisible before."""
    tl = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * g * max(.01, p[2] - floor)))) / g
    u = lambda t: clamp(t - t0, 0, tl)
    bake(o, loc=lambda t: (p[0] + v[0] * u(t), p[1] + v[1] * u(t), p[2] + v[2] * u(t) - g / 2 * u(t) ** 2),
         rot=lambda t: tuple(q * u(t) for q in w), scale=lambda t: (1, 1, 1) if t >= t0 else (0, 0, 0))


# ---------------------------------------------------------------- the hydrant
def nozzle(parent, rot, z, cut, cap=True, s=1.):
    e = empty((0, 0, z), parent, rot)
    e.scale = (s, s, 1)
    if cut:
        cutaway([(.25, .44), (.25, .60), (.31, .62), (.31, .70)], mustard(), e, wall=.07, open_=170, rim=sawn())
        cutaway([(.33, .70), (.33, .82), (.24, .86), (.10, .87), (.10, .96), (.03, .97)], greym(), e, wall=.06, open_=170, rim=sawn())
        return e
    lathe([(.20, .70), (.20, .42), (.25, .42), (.25, .60), (.31, .62), (.31, .70), (.20, .70), (.20, .50)], mustard(), e, n=36, sharp=True)
    if cap:
        lathe([(.33, .70), (.33, .82), (.24, .86), (.001, .87)], greym(), e, n=36, sharp=True)
        hexb(.10, .11, (0, 0, .86), greym(), e, 5)
        for i in range(6): box((.05, .05, .11), (.33 * math.cos(i * PI / 3), .33 * math.sin(i * PI / 3), .76), greym(), e, .012, (0, 0, i * PI / 3))
    return e

def hyd_top(parent, cut=False, cap=True):
    """Yellow barrel, flange, bonnet and outlets above the break plane."""
    Y = mustard()
    if cut:
        cutring(.82, .42, .10, .26, Y, parent)
        cutaway([(.60, .26), (.53, .34), (.50, .44), (.50, 1.62)], Y, parent, wall=.08, open_=172, rim=sawn())
        cutring(.68, .42, 1.60, 1.715, Y, parent)
        cutring(.68, .42, 1.725, 1.82, Y, parent)
        cutaway([(.58, 1.82), (.53, 1.98), (.42, 2.14), (.26, 2.24), (.13, 2.28)], Y, parent, wall=.07, open_=172, rim=sawn())
        cyl(.12, .14, (0, 0, 2.18), BRASS(), parent, n=24)
    else:
        lathe([(.42, 1.60), (.42, .10), (.80, .10), (.82, .12), (.82, .24), (.80, .26), (.60, .26), (.53, .34), (.50, .44), (.50, .56), (.53, .58), (.53, .64), (.50, .66),
               (.50, 1.55), (.58, 1.60), (.66, 1.61), (.68, 1.63), (.68, 1.70), (.66, 1.715), (.42, 1.715)], Y, parent, n=72, sharp=True)
        lathe([(.66, 1.725), (.68, 1.74), (.68, 1.80), (.66, 1.82), (.58, 1.82), (.53, 1.98), (.42, 2.14), (.26, 2.24), (.17, 2.27), (.17, 2.31), (.001, 2.31)], Y, parent, n=56, sharp=True)
        nozzle(parent, (PI / 2, 0, 0), 1.08, False, True, 1.25)
        tube([(.36, -.42, 1.02), (.50, -.52, .84), (.62, -.36, .86), (.74, -.2, 1.02)], .014, BRASS(), parent, 8)
    for i in range(8):
        a = PI / 8 + i * PI / 4
        if cut and math.sin(a) < 0: continue
        hexb(.055, .06, (.62 * math.cos(a), .62 * math.sin(a), 1.82), BRASS(), parent)
    nozzle(parent, (0, PI / 2, 0), 1.25, cut, cap)
    nozzle(parent, (0, -PI / 2, 0), 1.25, cut)

def topnut(parent):
    cyl(.19, .04, (0, 0, 2.31), greym(), parent, n=28)
    lathe([(.14, 2.32), (.14, 2.50), (.10, 2.55)], BRASS(), parent, n=5, sharp=True)

def ringhalf(parent, up, cut):
    """One half of the grey break ring with its pre-cut V waist at z=0."""
    s = 1 if up else -1
    if cut:
        zs = (.10, .075, .05, .028, .003)
        for i, r in enumerate((.78, .73, .68, .63)):
            a, b = sorted((s * zs[i], s * zs[i + 1]))
            cutaway([(r, a), (r, b)], greym(), parent, wall=r - .42, open_=168, rim=mat("metal", (.80, .82, .82), .3))
    elif up:
        lathe([(.42, 1.45), (.42, .004), (.62, .004), (.78, .075), (.78, .11), (.43, .11), (.43, 1.5)], greym(), parent, n=72, sharp=True)
    else:
        lathe([(.43, -.56), (.43, -.11), (.78, -.11), (.78, -.075), (.62, -.004), (.42, -.004), (.42, -.54)], greym(), parent, n=72, sharp=True)

def hyd_base(parent=None):
    """Uncut iron flange that stays in the pavement."""
    lathe([(.50, -.58), (.50, -.40), (.57, -.29), (.80, -.26), (.82, -.24), (.82, -.12), (.80, -.10), (.42, -.10), (.42, -.57)], iron(), parent, n=72, sharp=True)

def bolt_ring(low, top, cut=False, skip=(), split=False):
    """Eight thin brass bolts through flanges and ring; in section two of them lie on the cut."""
    for a in range(0, 360, 45):
        if a in skip or (cut and a > 180): continue
        x, y = .68 * math.cos(math.radians(a)), .68 * math.sin(math.radians(a))
        if cut and a in (0, 180): y = -.075
        hexb(.10, .10, (x, y, .26), BRASS(), top)
        cyl(.13, .02, (x, y, .265), greym(), top, n=20)
        hexb(.10, .09, (x, y, -.35), BRASS(), low)
        if split:
            cyl(.042, .25, (x, y, .155), BRASS(), top, n=14)
            cyl(.042, .27, (x, y, -.165), BRASS(), low, n=14)
        else: cyl(.042, .56, (x, y, 0), BRASS(), low, n=14)

def whole_hydrant(loc, s, yaw=0, cap=True):
    e = empty(loc, None, (0, 0, yaw))
    e.scale = (s, s, s)
    hyd_top(e, False, cap); ringhalf(e, True, False); ringhalf(e, False, False); hyd_base(e); bolt_ring(e, e); topnut(e)
    return e

def collar(parent, up):
    s = 1 if up else -1
    cyl(.135, .17, (0, 0, s * .095), BRASS(), parent, n=28)
    cyl(.155, .03, (0, 0, s * .165), BRASS(), parent, n=28)
    cyl(.022, .32, (0, 0, s * .10), DARK(), parent, (PI / 2, 0, 0), 10)

def stem_up(parent):
    cyl(.065, 2.30, (0, 0, 1.16), STEEL(), parent, n=24)
    spring(.066, .62, 9, BRASS(), .013, parent, (0, 0, 1.48))
    collar(parent, True)

def mechanism(split=False):
    """Stem, valve disc and drain slide. mech moves up and down, spin turns inside it."""
    S = SEAT
    mech = empty((0, 0, 0)); spin = empty((0, 0, 0), mech)
    cyl(.065, -S - .01, (0, 0, S / 2 - .005), STEEL(), spin, n=24)
    spring(.063, 3.0, 7, BRASS(), .011, spin, (0, 0, S + .75))
    collar(spin, False)
    if not split: stem_up(spin)
    lathe([(.001, -.30), (.20, -.30), (.32, -.27), (.39, -.20), (.39, -.05), (.36, 0), (.001, 0)], SAFE(), spin, (0, 0, S), n=56, sharp=True)
    lathe([(.17, -.36), (.17, -.30)], BRASS(), spin, (0, 0, S), n=28, sharp=True)
    hexb(.09, .09, (0, 0, S - .44), BRASS(), spin)
    cyl(.12, .06, (0, 0, S + .04), BRASS(), spin, n=24)
    for x in (-1, 1):                                                    # slide that covers the drain hole while the valve is open
        box((.32, .05, .05), (x * .20, -.02, S + .57), BRASS(), mech, .01)
        box((.05, .16, .19), (x * .385, .0, S + .57), BRASS(), mech, .012)
    cyl(.10, .10, (0, 0, S + .57), BRASS(), mech, n=20)
    return mech, spin

def cut_low():
    """Everything of the hydrant below the break plane, in section: flange, barrel, seat, shoe and water main."""
    S, I = SEAT, iron()
    cutring(.82, .42, -.26, -.10, I)
    cut_barrel(-.20)

def cut_barrel(top):
    S, I = SEAT, iron()
    cutaway([(.50, S + .24), (.50, top)], I, wall=.08, open_=172, rim=sawn())
    cutaway([(.50, S + .14), (.50, S + .24)], I, rot=(0, 0, math.radians(8.5)), wall=.08, open_=187, rim=BRASS())
    cutring(.50, .42, S, S + .14, I, a=172)
    for z in (-2.02, -1.89): cutring(.63, .43, z, z + .115, I)
    for x in (-.565, .565):
        hexb(.05, .06, (x, -.06, -1.775), BRASS()); hexb(.05, .06, (x, -.06, -2.08), BRASS())
    cutring(.43, .36, -1.30, -1.24, BRASS(), a=172)                      # stem guide
    for a in (.35, PI / 2, PI - .35): box((.30, .04, .05), (.23 * math.cos(a), .23 * math.sin(a), -1.27), BRASS(), None, .01, (0, 0, a))
    ringz(.11, .072, -1.31, -1.23, BRASS())
    cutaway([(.45, S), (.45, S + .12)], greym(), wall=.16, open_=165, rim=mat("metal", (.80, .82, .82), .3))
    cutring(.76, .50, S + .005, S + .12, I)
    cutring(.76, .55, S - .13, S - .005, I)
    for x in (-.68, .68): hexb(.055, .06, (x, -.06, S + .12), BRASS()); hexb(.055, .06, (x, -.06, S - .19), BRASS()); cyl(.03, .25, (x, -.075, S), BRASS(), n=12)
    cutring(.66, .56, S - .42, S - .12, I)
    cutaway([(.66, S - 1.08), (.66, S - .42)], I, rot=(0, 0, math.radians(-30)), wall=.10, open_=230, rim=sawn())
    cutaway([(.34, S - 1.30), (.56, S - 1.24), (.66, S - 1.08)], I, wall=.10, open_=170, rim=sawn())
    cyl(.30, .12, (0, .05, S - 1.28), I, n=36)
    block(-.55, .55, -.15, .8, S - 1.62, S - 1.34, mat("concrete", (.45, .43, .38), .8), None, .03)
    cutaway([(.33, .60), (.33, 4.4)], I, loc=(0, 0, S - .75), rot=(0, -PI / 2, 0), wall=.07, open_=170, rim=sawn())
    for a, b, r in ((1.30, 1.42, .47), (1.44, 1.56, .47)): cutaway([(r, a), (r, b)], I, loc=(0, 0, S - .75), rot=(0, -PI / 2, 0), wall=.15, open_=168, rim=sawn())
    for z in (S - .345, S - 1.155):
        cyl(.03, .42, (-1.43, -.07, z), BRASS(), None, (0, PI / 2, 0), 12)

def main_water(push_=lambda t: 1.):
    """Water waiting under the seat, with bubbles drifting towards it."""
    S = SEAT
    column(.555, lambda t: S - 1.24, lambda t: S - .004, water())
    block(-4.3, -.5, .0, .25, S - 1.0, S - .5, water())
    flow([(-3, -.03, S - .78), (-.9, -.03, S - .78), (-.35, -.05, S - .85), (-.1, -.06, S - .50)], push_, drops(), 26, .42, .022, .07, 3)
    flow([(-2.6, -.03, S - .65), (-.8, -.03, S - .68), (.20, -.05, S - .85), (.45, -.06, S - .38)], push_, drops(), 22, .37, .017, .06, 5)

# ---------------------------------------------------------------- ground
def flags(parent, side, front, y1, seed=0):
    """Rounded paving stones on one side (x sign) of the hydrant, behind or in front of the section plane."""
    rnd = random.Random(seed); sg = -1 if front else 1
    ms = [mat("concrete", c, .8, scale=5) for c in ((.40, .38, .34), (.33, .33, .32), (.46, .42, .35))]
    y = .06
    for j in range(int((y1 - .06) / .58)):
        for i, (a, b) in enumerate(((0, .5), (.5, 1.25), (1.25, 2.), (2., 2.75), (2.75, 3.5))):
            if i == 0 and j == 0: continue
            xa, xb = sorted((side * a, side * b)); ya, yb = sorted((sg * (y + .58 * j), sg * (y + .58 * (j + 1))))
            h = rnd.uniform(-.018, .0)
            block(xa + .012, xb - .012, ya + .012, yb - .012, PAVE - .10, PAVE + h, ms[rnd.randrange(3)], parent, .035)

def pave_back(y1=3.2):
    M = mat("concrete", (.24, .22, .19), .9)
    for s in (-1, 1):
        xa, xb = sorted((s * .5, s * 4.5)); block(xa, xb, .06, y1, PAVE - .16, PAVE - .03, M)
        flags(None, s, False, y1, 4 + s)
    block(-.5, .5, .5, y1, PAVE - .16, PAVE - .03, M)

def soil(grow=None, seed=2):
    """Doll's-house slice of the ground: topsoil, pale frost layer, clay, round gravel around the valve."""
    S, W, F, B = SEAT, 4.6, .06, 2.8
    rnd = random.Random(seed)
    lay = [(-.98, PAVE - .16, (.24, .125, .055), .5), (-2.05, -.98, (.56, .69, .76), .5), (-3.05, -2.05, (.44, .23, .10), .5), (S, -3.05, (.34, .27, .20), .5), (S - .42, S, (.34, .27, .20), .64)]
    for z0, z1, c, h in lay:
        m = mat("concrete", c, .9, scale=4)
        block(-W, -h, F, B, z0, z1, m); block(h, W, F, B, z0, z1, m); block(-h, h, h, B, z0, z1, m)
    m = mat("concrete", (.34, .27, .20), .9, scale=4)
    block(-W, .64, .62, B, S - 1.08, S - .42, m); block(.64, W, F, B, S - 1.08, S - .42, m); block(-W, W, F, B, S - 3.2, S - 1.08, mat("concrete", (.26, .17, .10), .9, scale=4))
    cols = [(.52, .46, .36), (.36, .37, .36), (.62, .54, .40)]
    for i in range(62):                                                  # stones in the cut face
        x, z = rnd.choice((-1, 1)) * rnd.uniform(.78, 2.7), rnd.uniform(S - 2.0, -.75)
        if x < 0 and S - 1.25 < z < S - .25: continue
        ball(rnd.uniform(.04, .11), (x, F, z), mat("concrete", rnd.choice(cols), .7), None, (1.3, .6, .85), (0, rnd.uniform(-.6, .6), 0), 12)
    for i in range(64):                                                  # round toy gravel around the drain
        x, z = rnd.uniform(.60, 1.75), rnd.uniform(S - .55, S + .62)
        ball(rnd.uniform(.06, .105), (x + .06, rnd.uniform(.02, .10), z), mat("concrete", rnd.choice(cols), .6), None, (1.1, .8, .9), (0, rnd.uniform(-.6, .6), 0), 14)
    for x, d in ((-1.0, -.3), (-1.7, .35), (1.15, .3), (2.0, -.25)):       # roots
        tube([(x, .05, PAVE - .17), (x + d * .4, .03, -.75), (x + d, .04, -.95), (x + d * 1.3, .05, -1.25)], .022, mat("wood", (.40, .24, .11), .7), None, 8)
    ice = own("frostcrystal", (.80, .93, 1.), .85, .35, .1)
    for i in range(18):
        x, z, k = rnd.choice((-1, 1)) * rnd.uniform(.66, 2.3), rnd.uniform(-1.95, -1.08), rnd.uniform(.05, .11)
        o = prism([(-k * .35, 0), (0, -k), (k * .35, 0), (0, k)], .05, ice, None, (x, .03, z), (0, rnd.uniform(-1, 1), 0), 0)
        if grow: bake(o, scale=lambda t, i=i: (lambda g: (g, 1, g))(.5 + 1.5 * grow(t - i * .02)))
    bone = creamm()                                                      # somebody's buried treasure
    cyl(.035, .36, (-1.45, .03, -2.6), bone, None, (0, 1.2, 0), 12)
    for sx in (-1, 1):
        for q in (-.045, .045): ball(.055, (-1.45 + sx * .17 + q * .4, .02, -2.6 + sx * .065 + q), bone, n=12)

def sect_lights(zs, e=150):
    for z in zs:
        area((-2.6, -3.9, z + 1.0), (0, 0, z), e, (1, .88, .74), 1.4)
        area((2.9, -3.3, z + .3), (0, 0, z), e * .5, (.55, .78, 1), 1.6)

# ---------------------------------------------------------------- street
def window(p, x, y, z, w, h, pane):
    C = creamm()
    box((w + .14, .10, h + .14), (x, y, z), C, p, .02); box((w, .04, h), (x, y - .045, z), pane, p, 0)
    box((.035, .05, h), (x, y - .06, z), C, p, 0); box((w, .05, .035), (x, y - .06, z + h * .1), C, p, 0)
    box((w + .24, .18, .06), (x, y - .05, z - h / 2 - .09), C, p, .015)

def house(p, x, w, h, col, roof, lit=(), y=0.):
    M = mat("paint", col, .7)
    block(x - w / 2, x + w / 2, y, y + 1.5, 0, h, M, p); block(x - w / 2 - .04, x + w / 2 + .04, y - .05, y + .2, 0, .22, mat("concrete", (.40, .38, .34), .8), p)
    block(x - w / 2 - .08, x + w / 2 + .08, y - .10, y + 1.5, h - .05, h + .08, creamm(), p, .02)
    prism([(-w / 2 - .12, 0), (w / 2 + .12, 0), (w * .28, .75), (-w * .28, .75)], 1.5, mat("paint", roof, .7), p, (x, y + .75, h + .08)); block(x + w * .22, x + w * .22 + .22, y + .5, y + .75, h + .5, h + 1.15, M, p)
    k = 0
    for r in range(int((h - .5) / 1.05)):
        for c in (-1, 1):
            if r == 0 and c == 1: continue
            window(p, x + c * w * .24, y - .03, .95 + r * 1.05, w * .26, .58, amberpane() if k in lit else bluepane()); k += 1
    box((w * .26, .08, 1.02), (x + w * .24, y - .03, .55), mat("wood", (.26, .13, .05), .5), p, .02); ball(.03, (x + w * .16, y - .09, .52), BRASS(), p, n=10)

def street(y, s, sky, cols, lit=(0, 3)):
    """Row of toy houses with a sky behind; sits at pavement height."""
    p = empty((0, y, PAVE)); p.scale = (s, s, s)
    roofs = ((.10, .20, .24), (.22, .15, .10), (.12, .16, .17))
    for i, x in enumerate((-2.35, 0, 2.35)): house(p, x, 2.1, (2.9, 3.6, 2.7)[i], cols[i], roofs[i], lit, (.0, .25, .1)[i])
    block(-16, 16, 2.9, y + 6, PAVE - .16, PAVE - .03, mat("concrete", (.22, .24, .25), .9))
    box((70, .1, 44), (0, y + 9, 6), mat("emit", sky, emit=1.), None, 0)
    for x in (-1.2, 1.25):
        lathe([(.09, 0), (.06, .12), (.035, .3), (.03, 1.9)], iron(), p, (x, -.9, 0), n=14); ball(.13, (x, -.9, 2.0), amberpane(), p, n=16); lathe([(.17, 0), (.05, .12), (.001, .16)], iron(), p, (x, -.9, 2.08), n=14)
    area((-5, y - 5, 5), (0, y, 2), 700, (1, .90, .78), 3)

def helmet(f):
    H = mat("vinyl", (.84, .78, .64), .4); h = empty((0, .02, .37), f.head, (-.10, 0, 0))
    lathe([(.30, 0), (.37, .01), (.375, .035), (.328, .06), (.315, .18), (.23, .30), (.08, .355), (.001, .36)], H, h, n=36)
    box((.035, .46, .05), (0, 0, .335), H, h, .015); disc(.075, .03, BRASS(), h, (0, -.325, .13), 24)
    tube([(-.33, .0, .055), (-.24, -.24, .055), (0, -.34, .055), (.24, -.24, .055), (.33, .0, .055)], .012, BRASS(), h, 8)

def fighter(loc, yaw, parent=None):
    f = person(loc, HERO["coat"], pants=HERO["pants"], shirt=HERO["shirt"], yaw=yaw, parent=parent)
    helmet(f)
    for z in (.03, .27): lathe([(.24, 0), (.254, .01), (.250, .045), (.23, .055)], mat("vinyl", (.86, .84, .72), .4), f.body, (0, 0, z), scale=(1, .83, 1), n=30)
    return f

# ---------------------------------------------------------------- hook set (also the end of the film)
def bump_x(a): return .82 - 1.32 * math.cos(a) + .745 * math.sin(a) - .31

def bumper():
    b = empty((-3, 0, .75))
    capsule(.28, .28, 2.6, (0, -.55, 0), mat("vinyl", (.035, .045, .05), .3), b, (PI / 2, 0, 0), 32)
    capsule(.045, .045, 2.6, (.235, -.50, .13), STEEL(), b, (PI / 2, 0, 0), 14)
    capsule(.045, .045, 2.6, (.235, -.50, -.13), STEEL(), b, (PI / 2, 0, 0), 14)
    box((1.3, 2.9, 1.1), (-.98, 1.0, .52), mat("paint", (.06, .30, .34), .3), b, .16)
    ball(.17, (-.34, -.18, .55), amberpane(), b, (.5, 1, 1)); disc(.09, .05, DARK(), b, (-.05, -.82, 0), 24)
    return b

def hook_set(tilt, bx, skip=()):
    """Street corner at night: base of the hydrant on paving stones, amber basement windows behind."""
    world((.03, .09, .11), .75, (.08, .20, .24))
    pave_back(3.2); dl, dr = empty((0, 0, 0)), empty((0, 0, 0))
    M = mat("concrete", (.24, .22, .19), .9)
    block(-3.5, 0, -2.96, 0, PAVE - .16, PAVE - .03, M, dl); block(0, 3.5, -2.96, 0, PAVE - .16, PAVE - .03, M, dr); flags(dl, -1, True, 3.0, 8); flags(dr, 1, True, 3.0, 9)
    block(-9, 9, 3.2, 3.5, -1, 6, mat("paint", (.07, .22, .26), .7)); block(-9, 9, 3.08, 3.3, PAVE - .05, -.02, mat("concrete", (.30, .33, .32), .8), None, .02)
    for x in (-3.0, -1.55, -.1, 1.35, 2.8): window(None, x, 3.17, .55, .72, .60, amberpane())
    for z in (1.15, 1.6, 2.05): block(-9, 9, 3.16, 3.24, z, z + .04, mat("paint", (.05, .16, .19), .7))
    tube([(-.85, 3.05, 4), (-.85, 3.05, .3), (-.85, 2.8, PAVE)], .07, BRASS())
    hyd_base(); ringhalf(None, False, False)
    pv = empty((.82, 0, 0)); top = empty((-.82, 0, 0), pv); bake(pv, rot=lambda t: (0, tilt(t), 0))
    hyd_top(top); ringhalf(top, True, False); topnut(top); bolt_ring(None, top, False, skip)
    b = bumper(); bake(b, loc=lambda t: (bx(t), 0, .75))
    area((2.5, -3.2, 2.5), (0, -.2, .1), 190, (1, .88, .72), 1.1); area((-2.6, -3.2, .9), (0, -.3, .1), 95, (.50, .78, 1), 1.3)
    area((-1.3, 2.3, 1.9), (0, 0, .2), 210, (1, .56, .20), .9); area((1.9, 2.1, 1.3), (0, 0, .2), 130, (1, .62, .28), .8); area((0, .9, 3.0), (0, 3.2, .6), 90, (.65, .88, .95), 1.6)
    return top, dl, dr


# ================================================================ SHOTS
def shot_hook(D, E):
    p, dry = E["pop"], E["dry"]
    def tilt(t):
        a = .014 + .034 * smooth(0, p * .7, t) + ring(t, .007, 6, 6)
        if t > p: a += .075 * smooth(p, p + .11, t) + .055 * smooth(p + .2, D, t) + ring(t - p, .014, 4, 5)
        return a
    fly = (135, 180, 225, 270)
    hook_set(tilt, lambda t: bump_x(tilt(t)), fly)
    def on_top(x, z, t):
        a = tilt(t); return (.82 + (x - .82) * math.cos(a) + z * math.sin(a), -(x - .82) * math.sin(a) + z * math.cos(a))
    for k, a in enumerate(fly):
        x, y = .68 * math.cos(math.radians(a)), .68 * math.sin(math.radians(a)); tb = p + (.06, -.04, .0, .07)[k]
        v = ((-.35, .5, 1.6), (-.75, -.55, 2.0), (-.25, -1.25, 1.9), (.30, -1.0, 1.7))[k]; g = 6.5
        x0, z0 = on_top(x, .26, tb); tl = (v[2] + math.sqrt(v[2] ** 2 + 2 * g * (z0 - PAVE - .06))) / g
        hexb(.10, .09, (x, y, -.35), BRASS()); h = empty((x, y, .26))
        hexb(.10, .10, (0, 0, 0), BRASS(), h); cyl(.042, .20, (0, 0, -.09), BRASS(), h, n=14)
        def place(t, x=x, y=y, tb=tb, v=v, x0=x0, z0=z0, tl=tl):
            if t < tb: q = on_top(x, .26, t); return (q[0], y, q[1])
            u = min(t - tb, tl); return (x0 + v[0] * u, y + v[1] * u, z0 + v[2] * u - g / 2 * u * u)
        def turn(t, tb=tb, tl=tl, k=k):
            u = clamp(t - tb, 0, tl); return (7 * u + (PI / 2 - 7 * tl) * smooth(tl * .6, tl, u), tilt(min(t, tb)) + (4 + k) * u, 3 * u)
        bake(h, loc=place, rot=turn)
        s = cyl(.042, 1, (x, y, 0), BRASS(), n=16)                       # the shank necks down, then snaps back to a stub
        def tip(t, x=x, tb=tb): return on_top(x, .10, t)[1] if t < tb else lerp(.10, -.02, smooth(tb, tb + .05, t))
        bake(s, loc=lambda t, x=x, y=y, tip=tip: (x, y, (tip(t) - .30) / 2), scale=lambda t, tip=tip, tb=tb: (1 - .35 * smooth(0, tb, t), 1 - .35 * smooth(0, tb, t), tip(t) + .30))
    sparks((-.55, -.50, .03), p - .03, p + .10, 34, (1, .55, .16), (-.5, -1, .5), 1.8, .6, 4, size=.006)
    rnd = random.Random(6)
    for i in range(22):                                                  # dry flakes of rust and paint, never a drop
        a = rnd.uniform(PI * .95, PI * 1.5); q = rnd.uniform(.02, .045); t0 = p + rnd.uniform(0, .1) if i < 12 else dry - .15 + rnd.uniform(0, .5)
        o = prism([(0, 0), (q, .2 * q), (.5 * q, q)], .008, mustard() if i % 3 else mat("concrete", (.34, .17, .07), .9), bevel=0)
        toss(o, (.76 * math.cos(a), .76 * math.sin(a), .03), (math.cos(a) * rnd.uniform(.1, .6), math.sin(a) * rnd.uniform(.1, .6), rnd.uniform(0, .9) if i < 12 else 0), t0, 5, PAVE + .01, (rnd.uniform(-9, 9), rnd.uniform(-9, 9), 4))
    l = point((-.1, 0, -.18), 0, (1, .62, .28), .06); bake_energy(l, lambda t: 5 * smooth(p, p + .15, t) + 9 * smooth(dry - .3, dry + .1, t))
    dust((0, -1.0, .4), (1.0, .8, .8), 26, 1, size=.004)
    k = lambda t: smooth(0, D * 1.02, t)
    camera(lambda t: vlerp(HOOK_LOC, (-.42, -2.95, .46), k(t)), lambda t: vlerp(HOOK_TGT, (-.27, -.45, -.06), k(t)), 48, 4.5, lambda t: (-.15, -.68, .1), shake=.004,
           kick=lambda t: .012 * math.exp(-5 * t) + (.05 * math.exp(-7 * (t - p)) if t >= p else 0))


def shot_flange(D, E):
    c = E["crack"]
    world((.30, .42, .50), .7, (.35, .55, .70))
    street(6.5, 1.55, (.30, .56, .78), ((.72, .60, .40), (.24, .46, .46), (.66, .50, .30)), ())
    pave_back(3.0); soil(); cut_low(); ringhalf(None, False, True)
    strain = lambda t: smooth(.35, c, t)
    lift = lambda t: .045 * strain(t) + (.95 * smooth(c, c + 1.15, t) if t > c else 0)
    rock = lambda t: .016 * strain(t) * math.sin(t * 7.5) + (.10 * smooth(c, D + .2, t) if t > c else 0)
    top = empty((0, 0, 0)); bake(top, loc=lambda t: (.10 * smooth(c, D + .2, t), 0, lift(t)), rot=lambda t: (0, rock(t), 0))
    hyd_top(top, True); ringhalf(top, True, True); topnut(top); stem_up(top); bolt_ring(None, top, True, (), True)
    mechanism(True)
    hot = mat("metal", (.95, .88, .72), .22)
    neck = cutaway([(.61, 0), (.61, 1)], hot, wall=.18, open_=166, rim=hot)   # the thin waist, stretching
    bake(neck, loc=lambda t: (0, 0, -.004), scale=lambda t: (1 - .04 * strain(t), 1 - .04 * strain(t), .010 + lift(t)) if t < c else (1, 1, .012))
    for x in (-.68, .68):
        s = cyl(.040, 1, (x, -.075, 0), BRASS(), n=16)
        bake(s, loc=lambda t, x=x: (x, -.075, lift(t) / 2 if t < c else -.02), scale=lambda t: (lambda q: (q, q, .09 + lift(t)) if t < c else (.45, .45, .07))(1 - .5 * strain(t)))
        sparks((x, -.12, .02), c - .02, c + .12, 24, (1, .60, .22), (x, -1, .5), 1.5, .6, int(x * 10) + 20, size=.007)
        nail = capsule(.022, .022, .10, (0, 0, 0), BRASS(), None, n=10); toss(nail, (x * .15, -.17, .02), (x * 1.1, -.7, .8), c, 4, PAVE + .02)
    web = cyl(.10, 1, (0, 0, 0), hot, n=20)                              # shear web of the stem collar
    bake(web, loc=lambda t: (0, 0, lift(t) / 2 if t < c else -.01), scale=lambda t: (1 - .4 * strain(t), 1 - .4 * strain(t), .03 + lift(t)) if t < c else (.6, .6, .02))
    rnd = random.Random(12)
    for i in range(26):
        x, q = rnd.choice((-1, 1)) * rnd.uniform(.44, .76), rnd.uniform(.018, .045); o = prism([(0, 0), (q, .3 * q), (.4 * q, q)], .012, greym() if i % 2 else BRASS(), bevel=0)
        toss(o, (x, -.10, .01), (x * rnd.uniform(.3, 1.6), rnd.uniform(-1.1, -.2), rnd.uniform(.2, 1.4)), c + rnd.uniform(0, .05), 3.2, -9, (rnd.uniform(-12, 12), rnd.uniform(-12, 12), 6))
    sweep = point((-1.4, -.9, .1), 14, (1, .66, .30), .10); bake(sweep, loc=lambda t: (lerp(-1.3, 1.2, smooth(.2, 2.3, t)), -.85, .10)); bake_energy(sweep, lambda t: 13 + 7 * math.sin(t * 5) + 45 * (math.exp(-7 * (t - c)) if t >= c else 0))
    sect_lights((.35, -1.4), 170); area((.5, 2.2, 3.4), (0, 0, .8), 150, (1, .80, .55), 1.4); dust((0, -1.2, .2), (1.2, .7, 1.2), 24, 2, size=.005)
    k = lambda t: smooth(0, c, t)
    camera(lambda t: vlerp(vlerp((-1.75, -5.5, 1.45), (.35, -4.2, .30), k(t)), (.75, -4.9, .45), smooth(c, D + .3, t)), lambda t: vlerp(vlerp((0, 0, .15), (0, 0, -.14), k(t)), (0, 0, .12), smooth(c, D + .3, t)), 45, 4.5,
           lambda t: (0, -.1, .05), shake=.005, kick=lambda t: .04 * math.exp(-6 * (t - c)) if t >= c else .002 * strain(t))


def shot_valve(D, E):
    tp, se, S = E["tip"], E["seal"], SEAT
    world((.40, .30, .22), .65, (.55, .45, .38))
    street(6.8, 1.6, (.95, .60, .34), ((.20, .40, .42), (.70, .55, .36), (.28, .38, .34)), (0, 1, 3))
    pave_back(3.0); soil(); cut_low(); ringhalf(None, False, True)
    def ang(t):
        if t < tp: return .05 + .05 * smooth(0, tp, t) + .012 * math.sin(t * 14)
        return min(1.50, .10 + 1.9 * (t - tp) ** 2 + .35 * (t - tp)) + (ring(t - tp - .78, -.07, 2.4, 4) if t > tp + .78 else 0)
    pv = empty((.82, 0, .01)); top = empty((-.82, 0, 0), pv); bake(pv, loc=lambda t: (.82 + .45 * smooth(tp + .2, tp + 1.0, t), 0, .01), rot=lambda t: (0, ang(t), 0))
    hyd_top(top, True); ringhalf(top, True, True); topnut(top); stem_up(top); bolt_ring(None, top, True, (), True)
    mech, spin = mechanism(True); hit = lambda t: smooth(se - .10, se + .06, t)
    bake(spin, loc=lambda t: (0, 0, .004 * hit(t) + .004 * wob(t, 3, 8) * hit(t)))
    main_water(lambda t: .55 + .45 * smooth(2.4, se, t))
    for sg in (-1, 1): flow([(sg * .15, -.12, S - 1.1), (sg * .22, -.34, S - .62), (sg * .30, -.42, S - .36), (sg * .50, -.30, S - .30)], lambda t: smooth(2.5, se, t), drops(), 16, .9, .022, .035, 20 + sg)
    for i in range(3):                                                   # pressure pulses that end at the disc
        o = tube([(.34 * math.cos(a), .34 * math.sin(a), 0) for a in [PI + PI * j / 12 for j in range(13)]], .012, drops(), None, 8)
        u = lambda t, i=i: (t * 1.5 + i / 3) % 1
        bake(o, loc=lambda t, u=u: (0, -.03, S - 1.05 + .66 * u(t)), scale=lambda t, u=u: (lambda e: (e, e, max(e, .01)))(max(.01, smooth(2.6, 3.0, t) * min(1, u(t) * 5, (1 - u(t)) * 5))))
    sparks((.82, -.1, 0), tp, tp + .2, 22, (1, .6, .2), (.6, -1, .6), 1.6, .5, 9)
    rnd = random.Random(3)
    for i in range(14):                                                  # crumbs falling down the empty barrel
        o = ball(rnd.uniform(.012, .026), (0, 0, 0), mat("concrete", (.50, .34, .18), .9), n=8); toss(o, (rnd.uniform(-.32, .32), rnd.uniform(-.05, .2), 0), (0, 0, 0), tp + rnd.uniform(.1, 1.3), 4.5, S + .14)
    lg = point((-.5, -1.3, S - .10), 0, (1, .70, .42), .15); bake_energy(lg, lambda t: 26 * smooth(2.2, 3.1, t) + 45 * hit(t))
    lb = point((.5, -.8, S - 1.0), 0, (.25, .60, 1), .15); bake_energy(lb, lambda t: 16 * smooth(2.2, 3.1, t) + 14 * hit(t) * (1 + .4 * math.sin(t * 12)))
    sect_lights((1.0, -1.5, S), 165); area((-1.5, 2.6, 3.8), (0, 0, 1), 230, (1, .66, .34), 1.5); dust((0, -.9, -1.8), (1.0, .5, 3.0), 34, 5, size=.005)
    z = lambda t: lerp(.75, S - .32, smooth(tp + .55, 3.15, t)); d = lambda t: lerp(7.3, 3.9, smooth(tp + .3, 3.2, t)) - .55 * smooth(3.0, D + .2, t)
    camera(lambda t: (lerp(-.9, .75, smooth(0, 3.3, t)) + .1 * t, -d(t), z(t) + lerp(-.55, .55, smooth(.8, 3.2, t))), lambda t: (lerp(.35, 0, smooth(1.0, 2.0, t)), 0, z(t)), 45, 4.5,
           lambda t: (0, -.2, z(t)), shake=.005, kick=lambda t: .03 * math.exp(-6 * (t - tp - .78)) if t >= tp + .78 else 0)


def arc(a, b, h, n=26): return [tuple(lerp(p, q, i / (n - 1)) + (4 * h * (i / (n - 1)) * (1 - i / (n - 1)) if j == 2 else 0) for j, (p, q) in enumerate(zip(a, b))) for i in range(n)]

def shot_stakes(D, E):
    g, sg = E["gush"], E["sag"]
    # dusk: deep petrol sky and houses, so that fire and water carry the picture
    world((.09, .20, .25), .55, (.12, .26, .33)); box((60, .1, 40), (0, 12, 6), mat("emit", (.022, .085, .115), emit=1.), None, 0)
    earth = [mat("concrete", c, .9, scale=4) for c in ((.24, .125, .055), (.32, .165, .075), (.17, .13, .10))]
    stone = [mat("concrete", c, .8, scale=5) for c in ((.40, .38, .34), (.32, .32, .31))]
    block(-5, 5, -1.12, 9, -.12, -.02, mat("concrete", (.20, .20, .19), .9))
    for i in range(12):                                                  # paving
        for j in range(3): block(-3.0 + i * .5 + .008, -2.5 + i * .5 - .008, -1.14 + j * .62 + .008, -.52 + j * .62 - .008, -.11, 0, stone[(i + j) % 2], None, .02)
    for i, (a, b) in enumerate(((-.62, -.12), (-1.35, -.62), (-3.6, -1.35))): block(-5, 5, -1.06 + .02 * i, 2, a, b, earth[i])
    rnd = random.Random(8)
    for i in range(34): ball(rnd.uniform(.03, .09), (rnd.uniform(-2, 2), -1.05, rnd.uniform(-2.3, -.66)), stone[i % 2], None, (1.3, .6, .9), n=12)
    # terrace with the burning room
    F = mat("paint", (.045, .165, .195), .7); C = creamm(); block(-2.6, 1.25, .80, 2.4, 0, 3.25, F); block(-2.7, 1.33, .68, 2.4, 3.2, 3.36, C, None, .03); block(-2.62, 1.27, .74, .9, 0, .24, stone[1]); block(-2.62, 1.27, .74, .9, 1.68, 1.76, C, None, .02)
    for i in range(12): box((.11, .13, .10), (-2.45 + i * .32, .72, 3.13), C, None, .015)
    window(None, .30, .78, 2.40, .56, .84, nightpane()); window(None, -1.95, .78, 2.40, .56, .84, nightpane()); window(None, -.85, .78, 2.40, .66, .90, mat("emit", (.80, .27, .035), emit=1.))
    window(None, -.95, .78, .98, 1.05, .84, nightpane()); box((.58, .10, 1.32), (.42, .77, .68), mat("wood", (.34, .17, .06), .5), None, .02); ball(.035, (.24, .69, .66), BRASS(), n=12)
    for i in range(7): box((.18, .52, .03), (-1.49 + i * .18, .56, 1.52), C if i % 2 else mat("paint", (.06, .24, .22), .6), None, .008, (.45, 0, 0))
    hp = empty((2.9, 5.5, 0)); house(hp, 0, 2.2, 3.0, (.09, .17, .18), (.05, .10, .12), ()); house(hp, 2.3, 2.2, 3.8, (.07, .14, .16), (.07, .08, .08), ())
    lathe([(.08, 0), (.05, .1), (.03, .25), (.025, 2.0)], iron(), None, (1.55, .45, 0), n=14); ball(.12, (1.55, .45, 2.1), mat("emit", (1, .60, .28), emit=.55), n=18); lathe([(.16, 0), (.05, .11), (.001, .15)], iron(), None, (1.55, .45, 2.17), n=16)
    # the fire: held down by the jet, flares up as soon as the jet fails
    flare = lambda t: smooth(sg, D - .3, t)
    window_fire(-.85, .686, 1.92, lambda t: .88 + .42 * flare(t))
    burn = lambda t: .66 + .30 * flare(t) + .04 * math.sin(t * 9)
    plume((-.85, .60, 2.80), .42, .95, 10, lambda t: .75 * burn(t), "smoke", .5, 9)
    flow([(-.90, .60, 2.15), (-.82, .54, 2.65), (-.95, .50, 3.10), (-.78, .46, 3.70)], burn, mat("emit", (1, .55, .12), emit=6.), 14, .55, .013, .09, 12)
    fire_light((-.85, -.05, 2.38), 62, burn, 3, .22)                     # amber spill on the facade
    hl = area((-.75, .10, 2.30), (.72, -.45, 1.35), 0, (1, .42, .10), .5); bake_energy(hl, lambda t: 48 * burn(t) * (1 + .25 * wob(t, 5, 6)))   # and on the helmet
    # see-through main
    y, z = -1.20, -.37; cyl(.165, 9, (0, y, z), glassy((.70, .88, .95), .20), None, (0, PI / 2, 0), 32)
    cyl(.125, 4.05, (-2.975, y, z), water(), None, (0, PI / 2, 0), 28)
    lowp = cyl(.125, 5.4, (1.75, y, z), water(), None, (0, PI / 2, 0), 28); pr = lambda t: 1 - .12 * smooth(g, g + .3, t) - .55 * smooth(sg - .35, sg + .7, t); bake(lowp, loc=lambda t: (1.75, y, z - .11 * (1 - pr(t))), scale=lambda t: (pr(t), pr(t), 1))
    for x in (-1.75, -.55, .35, 1.0, 1.75):
        tube([(x, y + .175 * math.cos(a), z + .175 * math.sin(a)) for a in [2 * PI * i / 20 for i in range(21)]], .024, BRASS(), None, 10)
    for x in (-.95, 1.32): tube([(x, y, z + .10), (x, y + .02, -.16), (x, y + .12, -.05), (x, -.78, .02)], .062, water()); ball(.10, (x, y - .02, z + .17), BRASS(), scale=(1.1, 1, .5), n=20)
    # the open hydrant
    whole_hydrant((-.95, -.72, .144), .36, -.35, False); P0 = (-.70, -.81, .594); L0 = (.02, -.96, .02)
    path = [(lerp(P0[0], L0[0], u), lerp(P0[1], L0[1], u), .594 + .12 * u - .70 * u * u) for u in [i / 19 for i in range(20)]]; weak = [(lerp(P0[0], -.50, u), lerp(P0[1], -.88, u), .56 - .54 * u * u) for u in [i / 19 for i in range(20)]]
    jet = rope([weak, path], drops(), .075, strands=5, sides=8, pitch=1); bake_keys(jet, [lambda t: smooth(g - .06, g + .25, t) * (1 + .03 * math.sin(t * 40)) * .97])
    flow(path, lambda t: smooth(g, g + .3, t), drops(), 34, 2.4, .026, .03, 7); spray((.02, -.96, .05), lambda t: smooth(g + .15, g + .4, t), 60, .03, (.35, .95), .12, .013, 5, 3)
    pud = lathe([(.46, 0), (.50, .004), (.47, .010), (.001, .011)], water(), None, (-.05, -.80, .002), n=36); bake(pud, scale=lambda t: (lambda q: (1.35 * q, .62 * q, 1))(.35 + .65 * smooth(g, D, t)))
    flow([(-3.4, y - .02, z), (-1.0, y - .02, z), (-.95, y - .02, z + .1), (-.95, y - .02, -.14)], lambda t: .4 + .6 * smooth(g, g + .3, t), drops(), 30, .85, .026, .035, 2)
    flow([(-.9, y - .02, z), (1.3, y - .02, z), (1.32, y - .02, -.14)], lambda t: 1 - .85 * smooth(sg - .4, sg + .6, t), drops(), 18, .55, .022, .03, 6)
    # firefighter on the same main
    whole_hydrant((1.32, -.55, .144), .36, .2, True); f = fighter((.78, -.45, 0), -1.62)
    weakk = lambda t: smooth(sg - .15, sg + 1.0, t); aim = lambda t: .10 * weakk(t)
    for k, s in (("L", 1), ("R", -1)): bake(f.arm[k], rot=lambda t, s=s: (-1.50 + aim(t) + .02 * wob(t, 3, 5), 0, s * .52))
    bake(f.body, rot=lambda t: (.10 * (1 - weakk(t)) - .05 * smooth(g, g + .2, t) + .02 * math.sin(t * 9) * (1 - weakk(t)), 0, 0)); bake(f.head, rot=lambda t: (-.22 + .45 * weakk(t), .08 * weakk(t), .45 + .10 * math.sin(t * 2)))
    f.brow(lambda t: (.02 * weakk(t), -.15 + .5 * weakk(t))); f.blink([.8, sg + .5, 3.9])
    N0 = (.27, -.36, 1.00); tube([(.56, -.44, .90), (.42, -.40, .945), N0], .034, BRASS()); tube([(.31, -.372, .985), N0], .050, STEEL()); cyl(.055, .05, (.44, -.405, .94), DARK(), None, (0, -1.2, 0), 20)
    tube([(1.06, -.60, .594), (.98, -.82, .50), (.86, -.98, .16), (.66, -.98, .10), (.54, -.80, .42), (.52, -.52, .80), (.56, -.44, .90)], .040, mat("vinyl", (.78, .70, .52), .7))
    A, B, W = arc(N0, (-.82, .66, 2.36), .42), arc(N0, (-.42, .45, .62), .34), arc(N0, (.17, -.32, .02), .03)
    st = rope([A, B, W], drops(), .062, strands=5, sides=8, pitch=1); m1 = lambda t: smooth(sg - .25, sg + .40, t); m2 = lambda t: smooth(sg + .30, sg + 1.05, t)
    bake_keys(st, [lambda t: m1(t) * (1 - m2(t)), m2]); flow(A, lambda t: 1 - smooth(sg - .25, sg + .02, t), drops(), 26, 1.9, .024, .03, 8); flow(W, lambda t: smooth(sg + .8, sg + 1.2, t), drops(), 7, 1.1, .022, .012, 9)
    # warm key on figure and hydrants, weak cool fill, small light on the main that falls off into the soil, amber rim
    area((-3.0, -5.0, 4.0), (.3, -.5, .8), 320, (1, .88, .74), 1.2); area((3.6, -5, 2.0), (.3, -.4, .6), 115, (.45, .72, 1), 1.8)
    area((-1.4, -3.6, -.1), (-.5, -1.1, -.40), 46, (.70, .88, 1), .9); area((2.4, 2.6, 4.2), (.5, -.4, .8), 210, (1, .68, .36), 1.0)
    k = lambda t: smooth(0, D * 1.05, t)
    camera(lambda t: vlerp((-1.5, -8.5, 2.3), (.75, -7.5, 1.55), k(t)), lambda t: vlerp((-.10, -.4, .92), (.10, -.4, .80), k(t)), 45, 5.6, lambda t: vlerp((-.7, -.8, .5), (.5, -.6, .8), smooth(g + .3, sg, t)), shake=.006, kick=lambda t: .012 * math.exp(-4 * (t - g)) if t >= g else 0)


def shot_lift(D, E):
    tu, op, S = E["turn"], E["open"], SEAT
    world((.34, .22, .15), .65, (.45, .30, .24))
    street(7.0, 1.75, (.62, .33, .20), ((.36, .42, .38), (.60, .44, .28), (.22, .38, .40)), (0, 1))
    am = lambda t: .75 + .2 * math.sin(t * 3.1); plume((3.3, 6.6, 2.6), 1.1, 2.3, 11, am, seed=6); fire_light((2.6, 1.6, 2.6), 260, am, 2, .4)
    pave_back(3.0); soil(); cut_low(); ringhalf(None, False, True); ringhalf(None, True, True); hyd_top(None, True); bolt_ring(None, None, True)
    mech, spin = mechanism(); stem_marks(spin, (1.28, .72, -.70, -1.75, -2.45, S + 1.05)); nut = empty((0, 0, 0)); lift_nut(nut); main_water()
    # angle of the free wrench end: front left -> towards the camera -> front right, about 140 degrees before the camera dives
    sweep = lambda t: smooth(tu - .26, tu + .42, t)
    def th(t):
        shiver = .014 * math.sin(t * 34) * smooth(.75, 1.0, t) * (1 - smooth(tu - .26, tu - .12, t))
        return -2.79 + .24 * smooth(.12, .58, t) - .10 * smooth(.75, tu - .30, t) + 2.30 * sweep(t) + .14 * smooth(tu + .42, tu + .95, t) + shiver
    turn = lambda t: th(t) + 7.5 * max(0, t - tu - .82) * smooth(tu + .82, tu + 1.10, t)   # further turns once the nut is out of frame
    bake(nut, rot=lambda t: (0, 0, turn(t))); bake(spin, rot=lambda t: (0, 0, turn(t)))
    down = lambda t: DROP * smooth(op - .06, op + .34, t); bake(mech, loc=lambda t: (0, 0, -down(t)))
    WZ, FY, K = 2.46, 1.42, 2.9
    wr = empty((0, 0, WZ)); long_wrench(wr); bake(wr, rot=lambda t: (0, 0, th(t)))
    # firefighter behind the hydrant, facing us, walks the near end of the bar around
    side = lambda t: -math.cos(th(t))                                    # +1 bar end at the right, -1 at the left
    fx = lambda t: .54 * side(t)
    bob = lambda t: .06 * abs(math.sin(2 * PI * sweep(t)))
    lean = lambda t: .04 + .19 * side(t) ** 2
    twist = lambda t: .16 * side(t)
    fs = empty((0, FY, PAVE)); fs.scale = (K, K, K); f = fighter((0, 0, 0), 0, fs)
    bake(fs, loc=lambda t: (fx(t), FY, PAVE + bob(t)))
    bake(f.body, rot=lambda t: (lean(t), 0, twist(t)))
    def hand(t, sg):
        x, y = -.68 * math.cos(th(t)) + sg * .165, -.68 * math.sin(th(t))
        return grip_arm(((x - fx(t)) / K, (y - FY) / K, (WZ - PAVE - bob(t)) / K), sg, lean(t), twist(t))
    for k, sg in (("L", -1), ("R", 1)): bake(f.arm[k], rot=lambda t, sg=sg: hand(t, sg)[0], scale=lambda t, sg=sg: hand(t, sg)[1])
    bake(f.head, rot=lambda t: (.06 - lean(t) + .02 * math.sin(t * 3), .07 * side(t), -.38 * side(t)))
    f.brow(lambda t: (-.01 * smooth(tu - .5, tu - .2, t), -.28 * smooth(.3, 1.0, t))); f.blink([.45, 1.15, tu + .45])
    rnd = random.Random(14)
    for i in range(14):                                                  # rust flakes jump off as the nut breaks loose
        a, q = rnd.uniform(-PI, 0), rnd.uniform(.02, .045)
        o = prism([(0, 0), (q, .2 * q), (.5 * q, q)], .008, BRASS() if i % 3 else mat("concrete", (.34, .17, .07), .9), bevel=0)
        toss(o, (.30 * math.cos(a), .30 * math.sin(a), 2.36), (rnd.uniform(.3, 1.0) * math.cos(a), rnd.uniform(.3, 1.0) * math.sin(a) - .2, rnd.uniform(.3, 1.3)), tu - .22 + rnd.uniform(0, .2), 5, -9, (rnd.uniform(-9, 9), rnd.uniform(-9, 9), 4))
    lev = lambda t: lerp(S + .002, 1.45, smooth(op + .10, D - .25, t)); column(.412, lambda t: S, lev, water())
    run = lambda t: smooth(op + .08, op + .35, t)
    for sg in (-1, 1): flow([(sg * .42, -.05, S - .95), (sg * .49, -.10, S - .45), (sg * .40, -.10, S - .20), (sg * .20, -.08, S + .06), (sg * .22, -.05, S + .9)], run, drops(), 30, 1.5, .030, .025, 30 + sg)
    for i in range(34):                                                  # bubbles that never overtake the rising surface
        x, q, ph = rnd.uniform(-.35, .35), rnd.uniform(.014, .034), rnd.random(); o = ball(q, (x, -.02, S), drops(), n=10)
        u = lambda t, ph=ph: (t * 1.3 + ph) % 1
        bake(o, loc=lambda t, x=x, u=u, i=i: (x + .03 * wob(t, i, 3), -.03, S + .12 + max(0, lev(t) - S - .15) * u(t)), scale=lambda t, u=u: (lambda e: (e, e, e * 1.8))(max(.001, run(t) * min(1, u(t) * 8))))
    for i in range(14):                                                  # churning crest
        x, y = rnd.uniform(-.34, .34), rnd.uniform(-.02, .2); o = ball(rnd.uniform(.05, .10), (x, y, S), own("foam", (.80, .92, 1), .85, .5, .3), n=14)
        bake(o, loc=lambda t, x=x, y=y, i=i: (x, y, lev(t) + .06 * math.sin(t * 17 + i * 2)), scale=lambda t: (lambda e: (e, e, e * .8))(max(.001, run(t))))
    lb = point((.5, -1.2, S - .3), 0, (.45, .72, 1), .15); bake_energy(lb, lambda t: 14 + 45 * run(t)); point((-.6, -1.4, S - .1), 24, (1, .72, .45), .15)
    sect_lights((-1.6, S), 165); area((-3.4, -4.6, 4.6), (-.2, .3, 2.5), 520, (1, .90, .78), 1.6); area((3.4, -1.6, 2.6), (0, .4, 2.4), 330, (1, .52, .18), 1.4); area((-3.2, 2.6, 4.6), (-.2, .6, 2.6), 260, (.55, .78, 1), 1.2); dust((0, -1.2, 1.4), (1.8, .8, 2.0), 26, 4, (1, .6, .3), .008, .25)
    # high view on nut, bar and face first; the dive starts when the stroke is finished
    race = lambda t: smooth(tu + .40, op + .02, t); up = lambda t: smooth(op + .45, D + .15, t)
    zt = lambda t: lerp(2.35, S - .28, race(t)) + 2.2 * up(t); d = lambda t: lerp(7.1 - .3 * smooth(0, tu, t), 3.7, race(t)) + 1.3 * up(t)
    camera(lambda t: (lerp(lerp(-.65, -.35, smooth(0, tu + .4, t)), -.85, race(t)) + .5 * up(t), -d(t), zt(t) + lerp(2.25, .45, race(t)) - .6 * up(t)), lambda t: (lerp(.06, 0, race(t)), 0, zt(t)), 45, 5.,
           lambda t: (0, -.15, lerp(2.5, zt(t), race(t))), shake=.006,
           kick=lambda t: .022 * math.exp(-5 * (t - op)) if t >= op else (.014 * math.exp(-6 * (t - tu + .2)) if t >= tu - .2 else 0))


def shot_drain(D, E):
    dr, fr, S = E["drip"], E["frost"], SEAT
    world((.42, .54, .62), .75, (.60, .74, .84))
    street(6.8, 1.6, (.62, .78, .88), ((.50, .62, .64), (.74, .66, .52), (.40, .54, .58)), (1, 3))
    cold = lambda t: smooth(fr - .15, fr + .8, t)
    pave_back(3.0); soil(cold); cut_low(); ringhalf(None, False, True); ringhalf(None, True, True); hyd_top(None, True); topnut(None); bolt_ring(None, None, True)
    mech, spin = mechanism(); off = lambda t: -DROP * (1 - smooth(.08, dr - .08, t)); bake(mech, loc=lambda t: (0, 0, off(t))); bake(spin, rot=lambda t: (0, 0, -7 * smooth(.0, dr, t)))
    main_water(lambda t: .8)
    lev = lambda t: lerp(.55, S + .20, smooth(dr, D - .12, t) ** .85) + .012 * math.sin(t * 11); column(.412, lambda t: S + .02, lev, water())
    surf = lathe([(.05, 0), (.395, 0), (.405, .012), (.05, .015)], own("foam", (.80, .92, 1), .85, .5, .3), n=36); surf.scale = (1, .5, 1); bake(surf, loc=lambda t: (0, .20, lev(t)))
    run = lambda t: smooth(dr - .04, dr + .16, t) * (1 - .55 * smooth(D - .7, D, t))
    out = [(.20, -.07, S + .30), (.40, -.08, S + .20), (.52, -.09, S + .19), (.63, -.12, S + .12), (.74, -.15, S - .06), (.92, -.14, S - .20), (1.12, -.12, S - .44)]
    tr = rope([out[1:3] + [(.55, -.09, S + .185)] * 10, [out[1], out[2], (.57, -.10, S + .17), (.61, -.12, S + .13), (.65, -.13, S + .08), (.69, -.14, S + .02), (.73, -.15, S - .04), (.79, -.15, S - .10), (.85, -.145, S - .15), (.92, -.14, S - .20), (1.0, -.13, S - .30), (1.1, -.12, S - .42)]], drops(), .036, strands=3, sides=8, pitch=1)
    bake_keys(tr, [lambda t: smooth(dr, dr + .35, t)]); bake(tr, scale=lambda t: (1, 1, 1) if t >= dr - .02 else (0, 0, 0))
    flow(out, run, drops(), 30, 1.15, .030, .014, 4); flow([(.63, -.12, S + .12), (.70, -.16, S - .02), (.68, -.16, S - .22), (.80, -.14, S - .42)], run, drops(), 14, .9, .022, .016, 6); flow([(-.2, -.03, S + 1.6), (-.05, -.03, S + .7), (.22, -.05, S + .30), (.44, -.08, S + .19)], run, drops(), 22, .55, .020, .05, 8)
    ringz_h = cutaway([(.085, .40), (.085, .56)], BRASS(), loc=(0, .0, S + .19), rot=(0, PI / 2, 0), wall=.035, open_=170)   # bushing of the drain hole
    rnd = random.Random(21); W = own("snow", (.93, .97, 1.), 1., .35, .6)
    for i in range(64):                                                  # toy snowflakes over the street
        x, y = rnd.uniform(-2.6, 2.6), rnd.uniform(.75, 2.8); r, v, ph = rnd.uniform(.035, .075), rnd.uniform(.55, .95), rnd.uniform(0, 3.4)
        o = prism([(r * (1 if j % 2 == 0 else .38) * math.cos(PI * j / 6), r * (1 if j % 2 == 0 else .38) * math.sin(PI * j / 6)) for j in range(12)], .012, W, bevel=0)
        bake(o, loc=lambda t, x=x, y=y, v=v, ph=ph, i=i: (x + .16 * wob(t, i, .8), y, PAVE + 3.4 - (v * t + ph) % 3.4), rot=lambda t, i=i: (.4 * math.sin(t + i), t * (1 + i % 3) + i, .4 * math.sin(t * 1.3 + i)))
    for i in range(22):                                                  # soft drifts building up
        o = ball(rnd.uniform(.16, .34), (rnd.choice((-1, 1)) * rnd.uniform(.95, 2.9), rnd.uniform(.25, 2.6), PAVE), W, n=16); bake(o, scale=lambda t: (1.4, 1, .16 + .22 * cold(t)))
    li = point((1.0, -1.2, S + .55), 0, (1, .80, .55), .12); bake_energy(li, lambda t: 24 + 14 * smooth(dr - .1, dr + .2, t)); lf = point((-1.2, -1.0, -1.45), 0, (.60, .85, 1), .2); bake_energy(lf, lambda t: 6 + 26 * cold(t))
    sect_lights((.6, -1.8, S), 160); area((0, 2.6, 4.2), (0, .3, .8), 200, (.80, .92, 1), 1.8); dust((.4, -.9, S + .3), (1.0, .4, .8), 18, 6, (.8, .9, 1), .004, .02)
    k = lambda t: smooth(fr - .30, fr + 1.05, t); a = lambda t: smooth(0, fr, t); dd = lambda t: .5 * smooth(fr + .8, D + .3, t)
    camera(lambda t: vlerp(vlerp((1.55, -3.1, S + .95), (.85, -2.75, S + .32), a(t)), (-1.25, -7.9 - dd(t), -.75), k(t)), lambda t: vlerp(vlerp((.12, 0, S - .06), (.30, 0, S - .06), a(t)), (0, 0, -1.65), k(t)), 45, 5., lambda t: vlerp((.40, -.1, S + .1), (0, 0, -1.6), k(t)), shake=.004)


def shot_close(D, E):
    gl, ri, S = E["glow"], E["rise"], SEAT
    tilt = lambda t: .014 * smooth(D - .10, D, t)
    def bx(t):
        k = clamp((t - (D - .95)) / .95); return bump_x(tilt(t)) - 1.9 * (1 - k) ** 1.4
    top, dl, dr = hook_set(tilt, bx)
    shut = lambda t: 3.6 * (1 - smooth(ri + .12, ri + .72, t))           # the front pavement closes like the doors of the doll's house
    bake(dl, loc=lambda t: (-shut(t), 0, 0)); bake(dr, loc=lambda t: (shut(t), 0, 0))
    soil(); cut_barrel(-.52); mech, spin = mechanism(True); main_water()
    glow = lambda t: smooth(gl - .45, gl + .05, t); alive = lambda t: 1 - smooth(ri + .25, ri + .65, t)
    bake(spin, loc=lambda t: (0, 0, .004 * wob(t, 2, 5)))
    for sg in (-1, 1): flow([(sg * .12, -.12, S - 1.1), (sg * .20, -.34, S - .66), (sg * .30, -.42, S - .40), (sg * .50, -.30, S - .34)], lambda t: 1., drops(), 14, .7, .020, .035, 40 + sg)
    halo = tube([(.47 * math.cos(a), .47 * math.sin(a), S + .03) for a in [PI * .02 + PI * .96 * j / 24 for j in range(25)]], .016, mat("emit", (1, .60, .22), emit=3.), None, 8)
    bake(halo, scale=lambda t: (1, 1, 1) if t > gl - .4 else (0, 0, 0))
    for x, y, e in ((-.75, -1.15, 30), (.75, -.95, 22), (0, -1.25, 16)):
        l = point((x, y, S - .12), 0, (1, .62, .26), .14); bake_energy(l, lambda t, e=e: e * (.55 + 1.9 * glow(t) + .15 * math.sin(t * 4)) * alive(t))
    for z, e in ((S, 150), (-2.6, 130), (-1.2, 110)):
        for x, c, q in ((-2.6, (1, .84, .64), 1.), (2.9, (.55, .78, 1), .5)):
            l = area((x, -3.8, z + .8), (0, 0, z), 0, c, 1.4); bake_energy(l, lambda t, e=e, q=q: e * q * alive(t))
    dust((0, -.9, S), (.9, .4, .9), 24, 3, size=.004); dust((0, -1.0, .4), (1.0, .8, .8), 26, 1, size=.004)
    u = lambda t: smooth(ri - .32, ri + .62, t); a = lambda t: smooth(0, ri, t); b = lambda t: smooth(ri + .35, D, t)
    under = lambda t: vlerp((-1.0, -3.75, S + .55), (.35, -3.05, S - .02), a(t)); above = lambda t: vlerp((.95, -4.0, 1.25), HOOK_LOC, b(t))
    camera(lambda t: vlerp(under(t), above(t), u(t)), lambda t: vlerp(vlerp((0, 0, S - .38), (0, 0, S - .30), a(t)), vlerp((.02, -.30, .04), HOOK_TGT, b(t)), u(t)), 48, 4.5,
           lambda t: vlerp((0, -.38, S - .1), (-.15, -.68, .1), u(t)), shake=.004)

def nightpane():
    """Unlit window at dusk: dark petrol glass that never competes with the fire."""
    return mat("emit", (.045, .14, .185), emit=.6)

def flame_tongue(x, y, z, w, h, lean, m, grow, seed):
    """Solid toy flame standing on its base at (x, y, z): full belly, curved tip, flickering in height and sway."""
    def side(u): return w / 2 * max(0, math.sin(PI * (.22 + .78 * u))) ** 1.15
    us = [i / 12 for i in range(12)]
    pts = [(side(u) + lean * u * u, h * u) for u in us] + [(lean, h)] + [(-side(u) + lean * u * u, h * u) for u in us[::-1]]
    o = prism(pts, .010, m, None, (x, y, z), bevel=0)
    bake(o, rot=lambda t: (0, .10 * math.sin(t * 6.5 + seed * 1.9) + .10 * wob(t, seed, 3), 0),
         scale=lambda t: (1 + .08 * math.sin(t * 8 + seed * 2.3), 1, grow(t) * (1 + .13 * math.sin(t * 10 + seed * 2.7) + .12 * wob(t, seed + .4, 4))))
    return o

def window_fire(x, y, z, grow):
    """Three layers of amber flame on a window sill, about .66 wide: deep amber behind, bright core in front."""
    deep, mid, core = mat("emit", (1, .33, .025), emit=1.7), mat("emit", (1, .50, .07), emit=2.8), mat("emit", (1, .74, .26), emit=4.5)
    for i, (dx, w, h, l) in enumerate(((-.21, .25, .44, -.04), (-.10, .27, .62, .04), (.02, .28, .52, -.03), (.12, .27, .66, .05), (.22, .23, .42, .03))): flame_tongue(x + dx, y, z, w, h, l, deep, grow, i + 1)
    for i, (dx, w, h, l) in enumerate(((-.16, .19, .33, .03), (-.04, .20, .43, -.03), (.09, .20, .46, .03), (.19, .15, .28, -.02))): flame_tongue(x + dx, y - .014, z, w, h, l, mid, grow, i + 11)
    for i, (dx, w, h, l) in enumerate(((-.11, .12, .20, -.01), (.02, .13, .26, .02), (.13, .11, .22, .01))): flame_tongue(x + dx, y - .028, z, w, h, l, core, grow, i + 21)

def lift_nut(parent):
    """Enlarged pentagon operating nut standing proud of the wrench jaw, with a cream mark that shows it turning."""
    cyl(.25, .04, (0, 0, 2.32), greym(), parent, n=32)
    lathe([(.19, 2.33), (.19, 2.62), (.15, 2.67)], BRASS(), parent, n=5, sharp=True)
    box((.13, .05, .02), (.065, 0, 2.675), creamm(), parent, .006)

def stem_marks(parent, zs):
    """Cream clamp tabs and paint stripes on one side of the stem, so that its rotation reads."""
    for z in zs:
        cyl(.085, .09, (0, 0, z), BRASS(), parent, n=24)
        box((.17, .055, .085), (.145, 0, z), creamm(), parent, .012)
        box((.028, .036, .34), (.058, 0, z - .23), creamm(), parent, .006)

def long_wrench(parent, far=1.40, near=.95):
    """Hydrant key: jaw ring around the nut and a long dark steel bar. Local +X is the free end, -X the end held by the hands."""
    ringz(.33, .195, -.075, .075, STEEL(), parent)
    for a in range(5):
        q = 2 * PI * (a + .5) / 5; ball(.026, (.265 * math.cos(q), .265 * math.sin(q), .075), BRASS(), parent, (1, 1, .6), n=10)
    for sg, L in ((1, far), (-1, near)):
        box((.26, .17, .12), (sg * .40, 0, 0), DARK(), parent, .03)
        cyl(.056, L - .45, (sg * (L + .45) / 2, 0, 0), DARK(), parent, (0, PI / 2, 0), 20)
        cyl(.070, .05, (sg * .555, 0, 0), BRASS(), parent, (0, PI / 2, 0), 20)
        ball(.085, (sg * L, 0, 0), STEEL(), parent, n=18)
    cyl(.068, .30, (far - .24, 0, 0), STEEL(), parent, (0, PI / 2, 0), 20)

def grip_arm(p, sg, lean, twist):
    """Arm rotation and stretch that put the hand of a Figure on point p (figure coordinates, hand above the shoulder).
    sg = -1 for the left arm, 1 for the right; lean and twist are the body rotation about X and Z."""
    x, y, z = p[0], p[1], p[2] - .5
    x, y = x * math.cos(twist) + y * math.sin(twist), -x * math.sin(twist) + y * math.cos(twist)
    y, z = y * math.cos(lean) + z * math.sin(lean), -y * math.sin(lean) + z * math.cos(lean)
    dx, dy, dz = x - sg * .225, y, z - .4
    c = math.sqrt(dx * dx + dz * dz)
    return (math.atan2(dy, -c), math.atan2(dx, dz), 0), (1, 1, math.sqrt(c * c + dy * dy) / .335)
