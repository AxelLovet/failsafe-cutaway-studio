"""Scenes of hair-dryer-overheat-cutout, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
PI = math.pi
HX = -.15                      # handle position along the barrel
LIFT, SAG = .38, .07           # leaf deformation
PROF = [(.50, -1.0), (.535, -.96), (.55, -.85), (.55, -.30), (.52, .30), (.48, .80), (.45, 1.0)]
HCAM, HTGT = (-.16, -2.5, .10), (0, 0, -.12)   # first frame of the film, also the last one
MIRROR_Z = -2.9                # floor height of the bathroom when built at macro scale

SHELL = lambda: mat("paint", (.84, .70, .48), .4)
TEAL = lambda: mat("paint", (.035, .19, .21), .4)
MINT = lambda: mat("paint", (.12, .44, .45), .4)
MICA = lambda: mat("paint", (.78, .64, .42), .6)
CERAM = lambda: mat("paint", (.86, .80, .68), .5)
WOOD = lambda: mat("wood", (.36, .18, .075), .5, scale=3)
WOODD = lambda: mat("wood", (.20, .095, .04), .55, scale=3)
COOLWIRE = lambda: mat("paint", (.60, .55, .46), .5)
SAFE2 = lambda: mat("paint", (.52, .026, .006), .36)
AMB = lambda: mat("emit", (1, .56, .16), emit=5.)
ZERO = lambda t: 0.
ONE = lambda t: 1.


# ---------------------------------------------------------------- small tools
def circ(r, n=72):
    return [(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)]

def annulus(r, w, depth, m, parent=None, loc=(0, 0, 0)):
    """Flat ring facing the camera, mean radius r, radial width w."""
    return plate(circ(r + w / 2), circ(r - w / 2), depth, m, parent, loc, min(w, depth) * .22)

def integ(fn, D):
    """Angle from a speed function."""
    tab = [0.]
    for i in range(int((D + .6) * 96)):
        tab.append(tab[-1] + fn(i / 96) / 96)
    def f(t):
        x = clamp(t * 96, 0, len(tab) - 2); i = int(x)
        return lerp(tab[i], tab[i + 1], x - i)
    return f

def route(keys):
    """Piecewise smooth path through [(time, point), ...]."""
    def f(t):
        if t <= keys[0][0]: return keys[0][1]
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]: return vlerp(a[1], b[1], smooth(a[0], b[0], t))
        return keys[-1][1]
    return f

def cam(loc, tgt, lens=45, fstop=2.8, focus=None, drift=.035, shake=.004, seed=1, kick=None):
    L, T = route(loc), route(tgt)
    def p(t):
        x, y, z = L(t)
        return (x + drift * math.sin(t * 1.3), y - drift * .8 * math.sin(t * .9), z + drift * .6 * math.sin(t * 1.1))
    return camera(p, T, lens, fstop, focus, shake, seed, kick)

def glow(loc, fn, e, parent=None, r=.08, col=(1, .58, .22)):
    l = point(loc, 0, col, r, parent)
    bake_energy(l, lambda t: e * max(0., fn(t)))
    return l

def levels(make, fn, n=5, ghost=False):
    """Brightness in steps: n copies in stronger and stronger amber, one visible at a time. fn(t) in 0..1."""
    for j in range(n):
        k = (j + 1) / n
        if ghost: m = own("ghost" + str(j) + "of" + str(n), (1, .56, .18), .16 + .34 * k, .5 + 2.6 * k, .5)
        else: m = mat("emit", (1, round(lerp(.42, .55, k), 3), round(lerp(.07, .18, k), 3)), emit=round(.25 + 5.2 * k ** 1.8, 3))
        o = make(m); o.visible_shadow = False
        def sc(t, j=j):
            v = clamp(fn(t)); q = -1 if v < .06 else min(n - 1, int(v * n))
            return (1, 1, 1) if q == j else (0, 0, 0)
        bake(o, scale=sc)

def bolt(loc, parent, r=.03, rot=(0, 0, 0), m=None):
    lathe([(r, 0), (r, r * .8), (r * .8, r)], m or BRASS(), parent, loc, rot, n=6, sharp=True)
    lathe([(r * 1.5, -r * .25), (r * 1.5, 0)], STEEL(), parent, loc, rot, n=20)


# ---------------------------------------------------------------- dryer parts
def coil(parent, loc, r, length, turns, wire, lv, rot=(0, 0, 0), ghost=False, n=5):
    """Heating coil along local X wound round crossed mica boards. lv(t, i) = glow of turn i."""
    g = empty(loc, parent, rot)
    box((length * 1.06, r * 1.78, .014), (0, 0, 0), MICA(), g, .004)
    box((length * 1.06, .014, r * 1.78), (0, 0, 0), MICA(), g, .004)
    for sg in (-1, 1):
        cyl(r * .30, .03, (sg * length * .54, 0, 0), BRASS(), g, (0, PI / 2, 0), 24)
        for a in (0, PI / 2, PI, 1.5 * PI):
            box((.02, r * .10, r * .22), (sg * length * .50, r * .86 * math.sin(a), r * .86 * math.cos(a)), BRASS(), g, .003, (-a, 0, 0))
    for i in range(turns):
        pts = [(length * ((i + j / 120) / turns - .5), r * math.cos(2 * PI * j / 120), r * math.sin(2 * PI * j / 120)) for j in range(122)]
        tube(pts, wire, COOLWIRE(), g, 10)
        levels(lambda m, pts=pts: tube(pts, wire * 1.1, m, g, 10), lambda t, i=i: lv(t, i), n, ghost)
    return g

def grille(parent):
    """Round rear grille, radius .54, facing local -Y."""
    annulus(.495, .09, .11, TEAL(), parent)
    annulus(.440, .020, .13, BRASS(), parent)
    for r in (.11, .185, .26, .335, .405): annulus(r, .020, .035, STEEL(), parent, (0, .0, 0))
    for i in range(12):
        a = 2 * PI * i / 12
        box((.016, .03, .36), (.26 * math.sin(a), .03, .26 * math.cos(a)), STEEL(), parent, .004, (0, a, 0))
    disc(.085, .06, TEAL(), parent); disc(.055, .09, BRASS(), parent, n=32)
    for i in range(6):
        a = 2 * PI * (i + .5) / 6
        bolt((.497 * math.sin(a), -.055, .497 * math.cos(a)), parent, .016, (PI / 2, 0, 0))

def fan(parent, loc, spin, s=1.):
    """Seven-blade fan turning round local Y."""
    g = empty(loc, parent); g.scale = (s, s, s); h = empty((0, 0, 0), g)
    lathe([(.001, -.07), (.10, -.07), (.115, .0), (.085, .06), (.04, .085), (.001, .09)], BRASS(), h, rot=(PI / 2, 0, 0), n=32)
    petal = [(-.035, .09), (.05, .09), (.14, .34), (.09, .415), (-.05, .41), (-.08, .30)]
    for i in range(7):
        e = empty((0, 0, 0), h, (0, 2 * PI * i / 7, 0))
        prism(petal, .016, CERAM() if i == 0 else MINT(), e, rot=(0, 0, .55), bevel=.004)
    bake(h, rot=lambda t: (0, spin(t), 0))
    annulus(.452, .022, .17, STEEL(), g)
    return g

def motor(parent):
    rx = (0, PI / 2, 0)
    lathe([(.001, -.15), (.15, -.15), (.17, -.12), (.17, .12), (.13, .16), (.001, .16)], STEEL(), parent, (-.40, 0, 0), rx, n=40, sharp=True)
    for x in (-.49, -.43, -.37, -.31): lathe([(.17, -.012), (.184, -.008), (.184, .008), (.17, .012)], DARK(), parent, (x, 0, 0), rx, n=40)
    cyl(.03, .30, (-.60, 0, 0), BRASS(), parent, rx, 16)
    for a in (PI / 2, PI * 7 / 6, PI * 11 / 6):
        box((.09, .03, .34), (-.36, .33 * math.cos(a), .33 * math.sin(a)), MICA(), parent, .008, (-(a - PI / 2) * -1, 0, 0))
    for sg in (-1, 1): tube([(-.24, sg * .07, .06), (-.14, sg * .09, .12), (-.06, sg * .06, .16)], .014, BRASS(), parent, 8)

def handle(parent):
    lathe([(.13, -1.56), (.155, -1.52), (.165, -1.30), (.145, -1.0), (.155, -.70), (.19, -.52), (.20, -.46)], TEAL(), parent, (HX, 0, 0), scale=(1, .86, 1), n=36)
    lathe([(.195, -.60), (.205, -.58), (.205, -.55), (.195, -.53)], BRASS(), parent, (HX, 0, 0), scale=(1, .88, 1), n=36)
    lathe([(.06, -1.70), (.075, -1.62), (.085, -1.55)], DARK(), parent, (HX, 0, 0), n=20)
    for sg in (-1, 1):
        box((.09, .02, .24), (HX, sg * .125, -.80), DARK(), parent, .008)
        box((.065, .035, .09), (HX, sg * .135, -.76), CERAM(), parent, .012)
        for z in (-1.14, -1.22, -1.30, -1.38): box((.17, .02, .022), (HX, sg * .135, z), DARK(), parent, .006)

def shell(parent, m, open_):
    return cutaway(PROF, m, parent, rot=(0, PI / 2, 0), wall=.04, open_=open_, n=64, rim=BRASS() if open_ > 5 else m)

def leafpt(u, c, b, off, st=0.):
    z = LIFT * c * u * u - SAG * b * 8.7 * u * u * (.92 - u)
    a = math.atan(2 * LIFT * c * u - SAG * b * 8.7 * (1.84 * u - 3 * u * u))
    return (u * (1 + st) * (1 - .05 * c) - math.sin(a) * off, 0, z + math.cos(a) * off)

def leaf_rig(parent, loc, s, curl, sag=None, grow=None, sep=None, dead=False, pins=False):
    """Bimetal leaf, 1 unit long, clamped at x=0; moving contact at u=.92 over a fixed contact. curl 0 closed .. 1 open."""
    sag, grow = sag or ZERO, grow or ZERO
    r = empty(loc, parent); r.scale = (s, s, s)
    A, B = (mat("paint", (.34, .33, .32), .6), mat("paint", (.22, .22, .22), .6)) if dead else (SAFE(), SAFE2())
    box((1.62, .46, .05), (.47, 0, -.315), CERAM(), r, .012)
    for x in (-.27, 1.20):
        for y in (-.17, .17): bolt((x, y, -.288), r, .024)
    for i in range(5): box((.03, .44, .02), (.12 + i * .13, 0, -.285), MICA(), r, .005)
    box((.26, .34, .215), (-.10, 0, -.18), CERAM(), r, .015)
    box((.20, .18, .03), (-.29, 0, -.10), BRASS(), r, .006); bolt((-.33, 0, -.085), r, .035)
    top = empty((0, 0, 0), r)
    box((.24, .34, .05), (-.10, 0, .096), BRASS(), top, .01)
    for y in (-.09, .09): bolt((-.10, y, .122), top, .038, m=STEEL())
    def path(off, c, b, st): return [(-.20, 0, off), (-.10, 0, off)] + [leafpt(i / 12, c, b, off, st) for i in range(13)]
    lo = strap([path(-.035, 0, 0, 0), path(-.035, 1, 0, 0), path(-.035, 0, 1, 0), path(-.035, 0, 0, .09)], .30, B, r, .07)
    up = strap([path(.035, 0, 0, 0), path(.035, 1, 0, 0), path(.035, 0, 1, 0), path(.035, 0, 0, .015)], .30, A, top, .07)
    for o in (lo, up): bake_keys(o, [curl, sag, grow])
    if sep: bake(top, loc=lambda t: (0, 0, sep(t)))
    def at(u, off, t, st=0.):
        p0, p1, p2, p3 = leafpt(u, 0, 0, off), leafpt(u, 1, 0, off), leafpt(u, 0, 1, off), leafpt(u, 0, 0, off, st)
        c, b, g = clamp(curl(t)), clamp(sag(t)), clamp(grow(t))
        return tuple(a + c * (q - a) + b * (w - a) + g * (v - a) for a, q, w, v in zip(p0, p1, p2, p3))
    k = empty((.92, 0, 0), r)
    lathe([(.001, -.13), (.065, -.13), (.095, -.112), (.095, -.065), (.001, -.065)], BRASS(), k, n=36)
    bake(k, loc=lambda t: at(.92, 0, t), rot=lambda t: (0, -.60 * clamp(curl(t)) - .12 * clamp(sag(t)), 0))
    lathe([(.07, -.29), (.07, -.20), (.10, -.185), (.10, -.15), (.07, -.131), (.001, -.131)], BRASS(), r, (.92, 0, 0), n=36)
    box((.36, .20, .03), (1.08, 0, -.276), BRASS(), r, .006); bolt((1.17, 0, -.262), r, .036)
    if pins:
        for i in range(7):
            for off, st in ((-.035, .09), (.035, .015)):
                o = ball(.017, (0, 0, 0), BRASS(), r if off < 0 else top, n=14)
                bake(o, loc=lambda t, u=.08 + i * .135, off=off, st=st: (lambda p: (p[0], -.153, p[2]))(at(u, off, t, st)))
    return dict(root=r, top=top)

def tangle(c, R, flat, rnd, m, parent, r=.008):
    f = [rnd.choice((2, 3, 4, 5)) for i in range(3)]; p = [rnd.uniform(0, 6.28) for i in range(3)]
    pts = [(c[0] + R * math.sin(f[0] * q + p[0]), c[1] + R * flat * math.sin(f[1] * q + p[1]), c[2] + R * math.sin(f[2] * q + p[2])) for q in [6.283 * i / 110 for i in range(111)]]
    return rope([pts], m, r, parent, strands=2, sides=4)

def lint(i=0): return mat("vinyl", ((.46, .44, .41), (.33, .32, .31), (.56, .51, .45))[i % 3], .95)

def fluff(parent, amt=None, air=None, n=17, seed=4):
    """Grey lint on the grille: clumps, a felt web and loose hairs. amt(t) 0..1 piles it up, air(t) 0..1 sucks and trembles."""
    amt, air, rnd = amt or ONE, air or ZERO, random.Random(seed)
    soft = [puff_mat((.40, .38, .355), .9, .78, seed + i) for i in range(3)]
    for i in range(n):
        a = i * 2.399 + rnd.uniform(-.2, .2); q = .42 * math.sqrt((i + 1.5) / (n + 1)); R = rnd.uniform(.075, .125)
        c = (q * math.cos(a), -.055, q * math.sin(a)); e = empty(c, parent)
        for j in range(2): tangle((0, 0, 0), R, .42, rnd, lint(i + j), e, .0085)
        o = ball(1, (0, .0, 0), soft[i % 3], e, (R * 1.35, R * .7, R * 1.25), n=18); o.visible_shadow = False
        def loc(t, c=c, i=i): return (c[0] + .010 * air(t) * wob(t, i, 7), c[1] + .034 * air(t) * (.5 + .5 * math.sin(t * 21 + i * 1.7)), c[2] + .012 * air(t) * wob(t, i + .4, 7))
        def sc(t, i=i):
            k = smooth(i / n * .8, i / n * .8 + .2, amt(t)) * (1 + .10 * air(t) * math.sin(t * 17 + i)); return (k, k, k)
        bake(e, loc=loc, scale=sc)
    web = empty((0, -.03, 0), parent)
    for i in range(6): tangle((rnd.uniform(-.06, .06), 0, rnd.uniform(-.06, .06)), rnd.uniform(.28, .36), .05, rnd, lint(i), web, .007)
    bake(web, scale=lambda t: (lambda k: (k, k, k))(smooth(.1, .7, amt(t))))
    for i in range(12):
        a = i * 2 * PI / 12 + rnd.uniform(-.2, .2); q = rnd.uniform(.25, .42); L = rnd.uniform(.12, .22); x, z = q * math.cos(a), q * math.sin(a); d = rnd.uniform(-.8, .8)
        A = [(x + L * u * math.cos(a + d * u), -.06 - .13 * math.sin(2.2 * u), z + L * u * math.sin(a + d * u)) for u in [j / 12 for j in range(13)]]
        B = [(x - L * u * math.cos(a - d * u), -.07 - .03 * math.sin(3 * u), z - L * u * math.sin(a - d * u)) for u in [j / 12 for j in range(13)]]
        o = rope([A, B], lint(i), .009, parent, strands=2, sides=4)
        bake_keys(o, [lambda t, i=i: air(t) * (.62 + .36 * math.sin(t * 24 + i * 2.1))])
        bake(o, scale=lambda t: (1, 1, 1) if amt(t) > .3 else (0, 0, 0))

def dryer(parent=None, loc=(0, 0, 0), yaw=0., s=1., spin=None, lv=None, curl=None, open_=170, vis=None, back=False, amt=None, air=None, ghost=False, dust_on=True, turns=8):
    """The hair dryer. Barrel along X, rear grille at x=-1, nozzle at x=+1, cut open towards -Y."""
    spin, curl, lv = spin or ZERO, curl or ZERO, lv or (lambda t, i: 0.)
    root = empty(loc, parent, (0, 0, yaw)); root.scale = (s, s, s)
    if vis:
        ms = [own("seeA", (.84, .70, .48), .16, 0, .25), own("seeB", (.84, .70, .48), .42, 0, .3), own("seeC", (.84, .70, .48), .72, 0, .35), SHELL()]
        for j, m in enumerate(ms):
            bake(shell(root, m, 1), scale=lambda t, j=j: (1, 1, 1) if min(3, int(clamp(vis(t)) * 4)) == j else (0, 0, 0))
    else: shell(root, SHELL(), open_)
    rear = empty((-1.0, 0, 0), root, (0, 0, -PI / 2)); grille(rear); fan(rear, (0, .32, 0), spin)
    front = empty((1.0, 0, 0), root, (0, 0, -PI / 2))
    annulus(.43, .07, .08, TEAL(), front); annulus(.385, .02, .05, BRASS(), front); annulus(.20, .018, .03, STEEL(), front)
    for a in (0, PI / 3, 2 * PI / 3): box((.016, .02, .76), (0, 0, 0), STEEL(), front, .004, (0, a, 0))
    motor(root); handle(root)
    coil(root, (.34, 0, .16), .21, .76, turns, .021, lv, ghost=ghost)
    leaf_rig(root, (.08, -.20, -.24), .55, curl)
    tube([(-.11, -.20, -.29), (-.17, -.18, -.20), (-.20, -.10, -.08), (-.24, -.04, .0)], .016, BRASS(), root, 8)
    tube([(.73, -.20, -.38), (.80, -.18, -.25), (.80, -.05, -.04), (.74, 0, .10)], .016, BRASS(), root, 8)
    if back:
        disc(.42, .02, DARK(), rear, (0, .58, 0))
        levels(lambda m: disc(.43, .02, m, rear, (0, .55, 0)), lambda t: lv(t, 0) * .72)
    glow((.34, -.10, .05), lambda t: lv(t, 2), 9 * s * s, root, .1)
    glow((-.52, -.28, .2), lambda t: lv(t, 0), 5 * s * s, root, .1)
    mate = empty((0, 0, 0), rear)
    if dust_on: fluff(mate, amt, air)
    return dict(root=root, rear=rear, mat=mate)

def stand(loc=(0, 0, -1.75)):
    """Heavy counter cup that holds the dryer by its handle."""
    lathe([(.46, 0), (.48, .03), (.46, .07), (.30, .12), (.25, .30), (.24, .46), (.26, .50)], CERAM(), None, loc, n=48)
    lathe([(.262, 0), (.285, .015), (.285, .045), (.262, .06)], BRASS(), None, (loc[0], loc[1], loc[2] + .46), n=48)
    for i in range(6): bolt((loc[0] + .39 * math.cos(i * PI / 3), loc[1] + .39 * math.sin(i * PI / 3), loc[2] + .095), None, .022)

def heat(spots, h, amt, seed=0, parent=None, w=.03, amp=.05):
    """Wavy translucent ribbons of hot air rising from each spot."""
    m = own("heat", (1, .72, .38), .34, .9, .5)
    for i, p in enumerate(spots):
        A, B = [[(amp * math.sin(j * 1.05 + i + f) * (.3 + j / 12), 0, h * j / 12) for j in range(13)] for f in (0, PI)]
        o = strap([A, B], w, m, parent, w * .45, (0, 1, 0)); o.visible_shadow = False
        bake_keys(o, [lambda t, i=i: .5 + .5 * math.sin(t * 7 + i * 1.3)])
        def u(t, i=i): return (t * .75 + i * .37) % 1
        bake(o, loc=lambda t, p=p, u=u: (p[0], p[1], p[2] + h * .8 * u(t)), scale=lambda t, u=u: (lambda e: (e, e, e))(clamp(amt(t)) * min(1, u(t) * 5, (1 - u(t)) * 5)))


# ---------------------------------------------------------------- mains cord
def sagline(a, b, drop):
    c1, c2 = (a[0], a[1], a[2] - drop), (b[0], b[1] - drop * .6, b[2] - drop * .5); out = []
    for i in range(50):
        u = i / 49; v = 1 - u
        out.append(tuple(v ** 3 * p + 3 * v * v * u * q + 3 * v * u * u * r + u ** 3 * s for p, q, r, s in zip(a, c1, c2, b)))
    return out

def cord(tail, p0, p1, w, drop=.6, s=.75):
    """Cloth cord from tail to a plug moving from p0 (in the socket) to p1. Returns the plug position."""
    bk = lambda p: (p[0], p[1] - .20 * s, p[2])
    o = rope([sagline(tail, bk(p0), drop), sagline(tail, bk(p1), drop)], mat("vinyl", (.70, .58, .38), .8), .045, None, strands=3, sides=6)
    bake_keys(o, [w]); e = empty(p0); e.scale = (s, s, s)
    box((.26, .18, .20), (0, 0, 0), TEAL(), e, .04)
    lathe([(.05, 0), (.07, .05), (.05, .10), (.06, .13)], DARK(), e, (0, -.08, 0), (PI / 2, 0, 0), n=20)
    for sg in (-1, 1): cyl(.022, .16, (sg * .065, .15, 0), BRASS(), e, (PI / 2, 0, 0), 14)
    pos = lambda t: vlerp(p0, p1, clamp(w(t)))
    bake(e, loc=pos)
    return pos

def socket(loc, s=1., parent=None):
    g = empty(loc, parent); g.scale = (s, s, s)
    prism(rrect(.52, .52, .08), .05, CERAM(), g, (0, 0, 0)); prism(rrect(.36, .36, .10), .03, mat("paint", (.62, .54, .40), .5), g, (0, -.026, 0))
    for sg in (-1, 1): disc(.032, .012, DARK(), g, (sg * .065, -.042, 0), 20); bolt((sg * .215, -.025, 0), g, .016, (PI / 2, 0, 0))


# ---------------------------------------------------------------- figures and rooms
def reach(f, k, pos, yaw, fn):
    """Point arm k of figure f (standing at pos, same units as fn) at fn(t) and stretch it to touch."""
    sx = -.225 if k == "L" else .225
    def v(t):
        x, y, z = fn(t); dx, dy, dz = x - pos[0], y - pos[1], z - pos[2] - .9
        lx, ly = dx * math.cos(yaw) + dy * math.sin(yaw) - sx, -dx * math.sin(yaw) + dy * math.cos(yaw)
        return lx, ly, dz, max(.05, math.sqrt(lx * lx + ly * ly + dz * dz))
    def rot(t):
        x, y, z, L = v(t); return (math.asin(clamp(y / L, -1, 1)), math.atan2(-x, -z), 0)
    bake(f.arm[k], rot=rot, scale=lambda t: (1, 1, clamp(v(t)[3] / .335, .7, 1.75)))

def shelf(loc, w, n, seed, s=1., parent=None):
    """Wooden shelf on brass brackets with bottles and jars."""
    g = empty(loc, parent); g.scale = (s, s, s); rnd = random.Random(seed)
    box((w, .30, .05), (0, 0, 0), WOOD(), g, .01)
    for sg in (-1, 1): box((.03, .22, .16), (sg * w * .4, .03, -.10), BRASS(), g, .008)
    cols = [(.80, .62, .30), (.10, .36, .38), (.84, .76, .60), (.30, .46, .50), (.55, .36, .16)]
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n; r, h = rnd.uniform(.055, .085), rnd.uniform(.18, .36)
        lathe([(r * .9, .025), (r, .04), (r, h * .72), (r * .45, h * .86), (r * .42, h)], mat("paint", cols[i % 5], .35), g, (x, -.02, 0), n=24)
        cyl(r * .5, .05, (x, -.02, h + .02), BRASS(), g, n=20)

def window(loc, w, h, s=1., parent=None):
    """Bright sky window with cream frame, bars, sill and clouds."""
    g = empty(loc, parent); g.scale = (s, s, s)
    box((w, .02, h), (0, .02, 0), mat("emit", (.36, .62, .86), emit=1.1), g, 0)
    for x, z, r in ((-.18, .12, .10), (-.08, .15, .13), (.05, .12, .09), (.22, -.16, .08), (.30, -.14, .10)): ball(r * w, (x * w, .0, z * h), mat("emit", (.85, .92, 1), emit=1.2), g, (1.5, .05, .7), n=16)
    for sg in (-1, 1):
        box((.07, .10, h + .14), (sg * (w / 2 + .03), -.02, 0), CERAM(), g, .012); box((w + .14, .10, .07), (0, -.02, sg * (h / 2 + .03)), CERAM(), g, .012)
    box((.035, .05, h), (0, -.01, 0), CERAM(), g, .006); box((w, .05, .035), (0, -.01, .08 * h), CERAM(), g, .006)
    box((w + .30, .22, .05), (0, -.08, -h / 2 - .09), WOOD(), g, .01)

def bathroom(s=1., z0=0., pillar=False):
    """Petrol-tiled bathroom in metres, scaled by s, floor at z0."""
    g = empty((0, 0, z0)); g.scale = (s, s, s); rnd = random.Random(2)
    world((.05, .10, .11), .75, (.20, .30, .32))
    box((5, 5, .1), (0, -.9, -.05), WOOD(), g, 0)
    box((5, .1, 3.6), (0, 1.56, 1.8), mat("concrete", (.34, .42, .40), .8), g, 0)
    T = [mat("paint", c, .32) for c in ((.045, .22, .24), (.065, .28, .29), (.035, .18, .20))]
    for j in range(8):
        for i in range(10):
            x = -1.80 + i * .39 + (.19 if j % 2 else 0); box((.375, .04, .225), (x, 1.49, 1.13 + j * .24), T[int(rnd.random() * 3)], g, .012)
    for i in range(11): box((.36, .05, .90), (-1.90 + i * .38, 1.48, .47), mat("paint", (.62, .52, .36), .5), g, .012)
    box((4.6, .08, .05), (0, 1.45, .965), BRASS(), g, .01); box((4.6, .07, .12), (0, 1.45, .06), WOODD(), g, .01)
    annulus(.36, .05, .06, BRASS(), g, (.48, 1.43, 1.62)); disc(.34, .03, own("mirror", (.46, .66, .72), 1, .22, .12), g, (.48, 1.44, 1.62))
    for a in (-.10, .06): prism([(a - .02, -.25), (a + .03, -.25), (a + .20, .25), (a + .15, .25)], .004, mat("emit", (.75, .90, .95), emit=.9), g, (.48, 1.42, 1.62), bevel=0)
    for x in (-.10, 1.06):
        disc(.055, .03, BRASS(), g, (x, 1.45, 1.66), 28); tube([(x, 1.44, 1.66), (x, 1.34, 1.66), (x, 1.33, 1.74)], .014, BRASS(), g, 10)
        lathe([(.03, 0), (.05, .02), (.05, .04)], BRASS(), g, (x, 1.33, 1.74), n=20); ball(.085, (x, 1.33, 1.86), mat("emit", (1, .74, .44), emit=3.2), g, n=24)
    shelf((-.72, 1.36, 1.42), .86, 5, 3, 1., g)
    box((1.0, .55, .07), (1.25, 1.15, .84), WOOD(), g, .015); box((.92, .5, .78), (1.25, 1.18, .41), TEAL(), g, .02)
    lathe([(.10, 0), (.20, .05), (.25, .15), (.255, .17), (.23, .17)], CERAM(), g, (1.15, 1.10, .875), n=36)
    tube([(1.15, 1.36, .88), (1.15, 1.36, 1.14), (1.15, 1.22, 1.17), (1.15, 1.18, 1.10)], .02, BRASS(), g, 12)
    if pillar:
        box((.34, .30, 1.9), (-1.05, .135, .95), mat("concrete", (.34, .42, .40), .8), g, .01)
        for j in range(7): box((.325, .02, .225), (-1.05, -.02, .17 + j * .24), T[j % 3], g, .01)
        socket((-.98, -.035, .92), .25, g)
    return g

def bathroom_lights(T, s):
    x, y, z = T; q = s * s
    area((x - 1.3 * s, y - 2.3 * s, z + .9 * s), T, 74 * q, (1, .89, .75), .8 * s)
    area((x + 1.6 * s, y - 1.7 * s, z + .2 * s), T, 32 * q, (.55, .80, 1), .9 * s)
    area((x + .5 * s, y + 1.1 * s, z + 1.2 * s), T, 26 * q, (1, .70, .40), .6 * s)
    area((x, y - .1 * s, z + 1.3 * s), (x, y + 1.5 * s, z + .2 * s), 42 * q, (1, .84, .62), 1.0 * s)

def counter(x0, x1, y0, y1, ztop, zfloor, col=(.10, .33, .34)):
    """Wooden worktop on a cabinet with doors and brass knobs."""
    cx, w, cy, d = (x0 + x1) / 2, x1 - x0, (y0 + y1) / 2, y1 - y0; P = mat("paint", col, .45)
    box((w, d, .14), (cx, cy, ztop - .07), WOOD(), None, .025)
    box((w - .12, d - .16, ztop - zfloor - .14), (cx, cy + .02, (ztop - .14 + zfloor) / 2), P, None, .01)
    n = max(2, int(w / 1.1))
    for i in range(n):
        x = x0 + .06 + (w - .12) * (i + .5) / n; h = ztop - zfloor - .34
        plate(rrect((w - .12) / n - .08, h, .05), rrect((w - .12) / n - .30, h - .22, .04), .05, P, None, (x, y0 + .08, zfloor + .10 + h / 2), .01)
        ball(.05, (x + (w / n) * .36, y0 + .03, zfloor + .1 + h * .78), BRASS(), None, n=16)

def planks(wall_y, z0, m, n=13, w=.62, h=8.):
    for i in range(n): box((w * .965, .08, h), ((i - n // 2) * w, wall_y, z0 + h / 2), m, None, .018)


# ================================================================ hook / close set
def mm(p): return (p[0] / 3, p[1] / 3, (p[2] - MIRROR_Z) / 3)

def hook_set(turn, spin, lv, air, curl, vis, w, look):
    """Bathroom with the hero holding the dryer; at turn = 90 degrees the rear grille faces the camera at the origin."""
    g = bathroom(3., MIRROR_Z, True); bathroom_lights((-.3, .2, .2), 3.)
    area((-1.1, -2.6, 1.3), (0, 0, 0), 34, (1, .92, .80), .9)
    piv = empty((0, .85, 0)); bake(piv, rot=lambda t: (0, 0, turn(t)))
    d = dryer(piv, (-HX, 0, 0), 0, 1., spin, lv, curl, vis=vis, back=True, air=air, turns=7)
    pos, yaw = (-1.75 / 3, .5 / 3, 0), .6
    f = person(pos, parent=g, yaw=yaw, **HERO)
    plug = cord((0, .85, -1.66), (-2.94, -.20, -.14), (-2.35, -1.15, -.55), w, .7)
    reach(f, "L", pos, yaw, lambda t: mm(plug(t)))
    reach(f, "R", pos, yaw, lambda t: mm((-.12, .74, -.98)))
    bake(f.head, rot=look); f.blink([1.25, 3.3])
    return d, f


def shot_hook(D, E):
    q = E["quit"]; stop = q + .62
    sp = lambda t: 24 * (1 - smooth(q - .10, stop, t))
    turned = integ(sp, D); ang = lambda t: turned(t) + ring(t - stop, .12, 1.1, 1.8)
    blow = lambda t: clamp(sp(t) / 24)
    lv = lambda t: (.30 + .70 * smooth(0, .5, t)) * (1 - smooth(q, q + .75, t))
    air = lambda t: max(.05, blow(t)) * (.25 + .75 * smooth(0, .12, t))
    # the first frame is the matted grille of the last shot; the suction tears the middle open at once
    part = lambda t: smooth(-.06, .34, t)
    # same bathroom, hero and dryer as hook_set()
    g = bathroom(3., MIRROR_Z, True); bathroom_lights((-.3, .2, .2), 3.)
    area((-1.1, -2.6, 1.3), (0, 0, 0), 34, (1, .92, .80), .9)
    piv = empty((0, .85, 0), None, (0, 0, PI / 2)); root = empty((-HX, 0, 0), piv)
    shell(root, SHELL(), 1); handle(root)
    rear = empty((-1.0, 0, 0), root, (0, 0, -PI / 2)); grille(rear)
    bright_fan(rear, (0, .32, 0), ang); cyl(.03, .24, (0, .46, 0), BRASS(), rear, (PI / 2, 0, 0), 16)
    hook_glow(rear, lv); window_fluff(rear, part, air)
    pos, yaw = (-1.75 / 3, .5 / 3, 0), .6
    f = person(pos, parent=g, yaw=yaw, **HERO)
    plug = cord((0, .85, -1.66), (-2.94, -.20, -.14), (-2.35, -1.15, -.55), ZERO, .7)
    reach(f, "L", pos, yaw, lambda t: mm(plug(t)))
    reach(f, "R", pos, yaw, lambda t: mm((-.12, .74, -.98)))
    bake(f.head, rot=lambda t: (.12, 0, .30)); f.blink([1.25, 3.3])
    # amber from behind the blades, and a clean light through the grille that keeps the standing blades readable
    glow((0, .44, .0), lv, 6, rear, .14, (1, .34, .05)); glow((0, -.30, .0), lv, 1.2, None, .2, (1, .36, .06))
    key = area((.35, -1.7, .55), (0, .3, 0), 0, (1, .95, .86), .4); bake_energy(key, lambda t: 13 * smooth(0, .35, t))
    # small lint flying onto the rim while the fan pulls
    rnd = random.Random(8)
    for i in range(7):
        a = rnd.uniform(0, 6.28); s0 = (.75 * math.cos(a), -.9, .75 * math.sin(a)); s1 = (.43 * math.cos(a + .3), -.07, .43 * math.sin(a + .3)); ph = rnd.random() * .5; e = empty(s0)
        tangle((0, 0, 0), .035, .8, rnd, lint(i), e, .006)
        bake(e, loc=lambda t, s0=s0, s1=s1, ph=ph: vlerp(s0, s1, clamp((t + ph) / .9) ** 1.6), rot=lambda t, i=i: (min(t, .9) * 5 + i, min(t, .9) * 3, 0))
    # two tufts lose their grip once the suction is gone, one after the other
    for x, z, t0, R in ((.36, .24, stop + .05, .075), (-.37, .20, stop + .85, .065)):
        loose = empty((x, -.12, z))
        for i in range(3): tangle((0, 0, 0), R, .6, rnd, lint(i), loose, .008)
        def fall(t, t0=t0): return max(0., t - t0)
        bake(loose, loc=lambda t, x=x, z=z, fall=fall: (x + .06 * math.sin(fall(t) * 4) + .008 * wob(t, 3, 8) * (.3 + air(t)), -.12 - .16 * smooth(0, .5, fall(t)), z - .55 * fall(t) ** 1.6), rot=lambda t, fall=fall: (.9 * fall(t), 1.6 * fall(t), 0))
    dust((0, -.7, 0), (.7, .4, .8), 22, 3, size=.004)
    cam([(0, HCAM), (D, (.20, -2.16, .03))], [(0, HTGT), (D, (.02, 0, -.08))], 45, 2.6, lambda t: (0, lerp(-.05, .12, part(t)), 0), drift=.0, shake=.003)


def cream_room(z0=-3.4):
    """Warm cream dressing room: panelling, sky window, shelf."""
    world((.30, .24, .17), .7, (.60, .54, .44)); stage((.34, .17, .07), (.66, .53, .36), 3.2, z0)
    for i in range(7): plate(rrect(1.25, 2.6, .06), rrect(1.05, 2.4, .05), .06, mat("paint", (.74, .60, .41), .5), None, (-4.2 + i * 1.4, 3.07, z0 + 1.9), .012)
    box((14, .12, .12), (0, 3.04, z0 + 3.35), WOOD(), None, .02)
    window((1.15, 3.05, 1.55), 1.5, 2.2); shelf((-1.25, 2.9, 1.0), 1.9, 6, 5, 1.25)
    area((.3, 1.0, 3.2), (0, 3.2, .4), 150, (1, .88, .70), 1.6)


def shot_leaf(D, E):
    r, f = E["reveal"], E["flash"]
    trip = lambda t: smooth(f, f + .12, t) * (1 - smooth(f + .46, f + .68, t))
    run = lambda t: 1 - smooth(f + .03, f + .26, t) * (1 - smooth(f + .48, f + .78, t))
    cream_room(); counter(-3.2, 3.2, -1.0, 1.5, -1.75, -3.4); stand((HX, 0, -1.75)); three_lights((0, 0, 0), 1.15)
    area((.9, -2.2, .9), (.3, -.1, -.1), 26, (1, .93, .82), .7)
    d = dryer(None, (0, 0, 0), 0, 1., integ(lambda t: 13 * run(t) - 5 * smooth(f + .45, f + .5, t) * (1 - smooth(f + .6, f + .7, t)), D), lambda t, i: .30 + .34 * smooth(.2, r, t) if run(t) > .98 else .64 * run(t), trip, open_=178)
    # front half of the shell on a brass piano hinge along the top
    hinge = empty((0, 0, .56)); turned = empty((0, 0, -.56), hinge, (PI, 0, 0)); shell(turned, SHELL(), 182)
    bake(hinge, rot=lambda t: (-2.35 * smooth(.04, r * .78, t) + ring(t - r * .78, .08, 3, 5), 0, 0))
    for i in range(6): cyl(.028, .18, (-.62 + i * .25, .0, .565 - .012 * i), BRASS(), None, (0, PI / 2, 0), 16)
    flow([(-.13, -.28, -.18), (.15, -.30, -.19), (.58, -.30, -.19), (.72, -.28, -.36), (.80, -.20, -.2), (.76, -.06, .08)], lambda t: run(t) * smooth(r * .7, r, t), AMB(), 16, .9, .013)
    tipw = (.08 + .92 * .55, -.24, -.30)
    sparks(tipw, f, f + .10, 12, (1, .62, .2), (0, -.5, .2), .7, .4, 2, None, .004)
    dust((0, -.8, .1), (1.1, .5, .9), 24, 2, size=.005)
    cam([(0, (-1.55, -4.5, .75)), (r - .1, (.72, -2.42, .12)), (D, (.48, -2.02, .02))], [(0, (0, 0, -.16)), (r - .1, (.10, 0, -.17)), (D, (.16, 0, -.18))], 45, 3.4, lambda t: vlerp((0, -.45, 0), (.3, -.2, -.1), smooth(0, r, t)))


def shot_fluff(D, E):
    c, th = E["choke"], E["thin"]
    air = lambda t: 1 - .40 * smooth(.25, c, t) - .50 * smooth(c, th + .15, t)
    F, z0 = 3., -2.47                                  # figure and room scale, floor height
    bathroom(F, z0); bathroom_lights((0, .2, .2), F)
    area((-2.4, -3.7, .9), (-.6, -.56, -.56), 38, (1, .94, .85), .9)
    # opened dryer in three-quarter rear view: grille towards the camera on the left, nozzle up and away to the hair
    yaw, tilt = .75, .60
    cy, sy, ct, st = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt)
    wp = lambda x, z: ((x * ct - z * st) * cy, (x * ct - z * st) * sy, x * st + z * ct)
    held = empty((0, 0, 0), None, (0, -tilt, yaw))
    d = dryer(held, (0, 0, 0), 0, 1., integ(lambda t: 3 + 10 * air(t), D), lambda t, i: .40 + .34 * smooth(c, D, t), None, 172,
              amt=lambda t: .12 + .88 * smooth(.2, 1.5, t), air=lambda t: .3 + .7 * air(t))
    rear = d["rear"]
    end = wp(HX, -1.62)
    tube([end, (end[0] + .06, end[1] + .06, -1.95), (.55, .85, -2.32), (.20, 1.15, -2.42), (-.6, 1.5, -2.42), (-2.8, 2.3, -2.42)], .045, mat("vinyl", (.70, .58, .38), .8), None, 12)
    # fat puffs of fluff fly in from the left, slap onto the grille and stay there: (x, z, radius, landing time)
    spots = [(-.24, -.22, .23, .14), (.20, -.28, .23, .40), (-.35, .10, .22, .62), (.02, .02, .26, .84), (.37, .02, .23, 1.00),
             (-.15, .35, .23, 1.14), (.25, .32, .23, 1.26), (.02, -.43, .20, 1.37), (-.03, .13, .25, 1.50)]
    for i, (x, z, R, land) in enumerate(spots):
        e = big_lint(rear, R, 30 + i); stop = (x, -.09 - R * .30 - .006 * i, z); start = (x - .5, -2.05, z * .5 + .70 + .12 * (i % 3))
        def loc(t, a=start, b=stop, land=land, i=i):
            u = clamp((t - land + .62) / .62); p = vlerp(a, b, u ** 1.7); w = .10 * (1 - u) * u * 4; h = smooth(land, land + .08, t) * air(t)
            return (p[0] + w * math.sin(u * 7 + i), p[1] + .020 * h * math.sin(t * 21 + i * 1.7), p[2] + w * math.cos(u * 6 + i) + .008 * h * math.sin(t * 17 + i))
        def rot(t, land=land, i=i):
            k = max(0., land - t); return (0, 2.6 * k + i * .7, .9 * k)
        def scl(t, land=land):
            k = smooth(land - .03, land + .07, t); j = ring(t - land - .05, .14, 4, 7); return (1 + .10 * k - j * .5, 1 - .28 * k + j, 1 + .10 * k - j * .5)
        bake(e, loc=loc, rot=rot, scale=scl)
    # small lint in the suction, dying away with the air
    rnd = random.Random(6)
    for i in range(8):
        x, z, ph = rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), rnd.random(); e = empty((0, 0, 0), rear)
        tangle((0, 0, 0), .045, .8, rnd, lint(i), e, .006)
        def v(t, ph=ph): return (t * 1.3 + ph) % 1
        bake(e, loc=lambda t, x=x, z=z, v=v: vlerp((x * 2 - .3, -1.7, z * 2 + .5), (x, -.10, z), v(t) ** 1.6), rot=lambda t, i=i: (t * 4 + i, t * 6, i),
             scale=lambda t, v=v: (clamp(air(t) * 1.3 - .1) * min(1, v(t) * 6, (1 - v(t)) * 9),) * 3)
    # the stream: fat arrows through the open barrel and out of the nozzle, thinning to a trickle
    am = own("airstream", (.30, .68, 1), .84, .55, .35); arrow = [(-.24, -.10), (.02, -.10), (.02, -.21), (.27, 0), (.02, .21), (.02, .10), (-.24, .10)]
    blown = integ(lambda t: .25 + .95 * air(t), D)
    for i in range(6):
        o = prism(arrow, .06, am, held, bevel=.014); o.visible_shadow = False
        def u(t, i=i): return (blown(t) + i / 6) % 1
        def aloc(t, u=u):
            x = -.60 + 1.95 * u(t); return (x, lerp(-.42, -.05, smooth(.55, 1.0, x)), lerp(.10, .0, smooth(.55, 1.0, x)))
        def ascl(t, u=u):
            e = min(1, u(t) * 7, (1 - u(t)) * 7); a = air(t); return (e * (.55 + .50 * a), e, e * (.08 + 1.20 * a))
        bake(o, loc=aloc, scale=ascl)
    # the hero, close behind the nozzle, holding the handle
    g = empty((0, 0, z0)); g.scale = (F, F, F); pos, fy = (1.50 / F, 1.15 / F, 0), -.15
    f = person(pos, parent=g, yaw=fy, **HERO); q = wp(HX, -.98); hand = (q[0] / F, q[1] / F, (q[2] - z0) / F)
    reach(f, "L", pos, fy, lambda t: hand)
    bake(f.arm["R"], rot=lambda t: (lerp(-.2, -1.0, smooth(c, th + .2, t)), -.3, 0))
    bake(f.head, rot=lambda t: (.02 + .10 * smooth(c, th, t), .05 * math.sin(t * 5) * air(t), -.42 - .20 * smooth(c - .1, th, t)))
    f.blink([.55, 1.62]); f.brow(lambda t: (.022 * smooth(c, th, t), .30 * smooth(c, th, t)))
    # fringe standing up in the stream, then dropping back on the forehead
    H = mat("vinyl", (.05, .025, .015), .38)
    def lock(p):
        out = []
        for j in range(13):
            k = j / 12; m = 1 - k; out.append(tuple(m ** 3 * a + 3 * m * m * k * b + 3 * m * k * k * e + k ** 3 * h for a, b, e, h in zip(p[0], p[1], p[2], p[3])))
        return out
    for i in range(10):
        b = math.radians(-62 + 13 * i); cb, sb = math.cos(b), math.sin(b); hi = .03 * (i % 3)
        def P(r, z, back=0., cb=cb, sb=sb): return (r * sb, -r * cb + back, z)
        A = lock([P(.225, .455), P(.325, .560), P(.300, .660 + hi), P(.250, .690 + hi, .13)])
        B = lock([P(.225, .455), P(.300, .490), P(.335, .435), P(.322, .375 + hi * .5)])
        bake_keys(rope([A, B], H, .036, f.head, strands=3, sides=6), [lambda t, i=i: clamp(1 - air(t) * 1.08 + .17 * math.sin(t * 16 + i * 1.3) * air(t))])
    dust((-.2, -1.2, .1), (1.1, .5, 1.2), 22, 4, size=.006)
    cam([(0, (-.73, -6.05, -.05)), (D, (-1.58, -5.48, -.40))], [(0, (.02, 0, -.10)), (D, (0, 0, -.14))], 45, 4, lambda t: (-.5, -.55, -.35), drift=.015, shake=.002)


def wood_room(z0=-3.4):
    """Repair workshop: wood planks, tool rail, shelf."""
    world((.16, .10, .06), .7, (.36, .27, .18)); stage((.20, .10, .05), (.28, .15, .07), 3.2, z0); planks(3.02, z0, mat("wood", (.46, .25, .10), .55, scale=3))
    shelf((1.2, 2.75, 1.25), 2.3, 7, 9, 1.3); box((3.6, .08, .16), (-1.2, 2.92, 1.75), WOODD(), None, .02)
    for i in range(6):
        x = -2.6 + i * .52; cyl(.03, .12, (x, 2.84, 1.75), BRASS(), None, (PI / 2, 0, 0), 12); h = .7 + .16 * (i % 3)
        box((.07, .04, h), (x, 2.80, 1.68 - h / 2), STEEL(), None, .015); capsule(.075, .06, .34, (x, 2.80, 1.68 - h), TEAL() if i % 2 else WOOD(), None, n=16)
    cyl(.02, 2.0, (-1.7, 2.3, 3.4), DARK(), None, n=10); lathe([(.42, 0), (.40, .03), (.16, .30), (.06, .36)], TEAL(), None, (-1.7, 2.3, 2.1), n=36); ball(.15, (-1.7, 2.3, 2.12), mat("emit", (1, .72, .38), emit=5), None, n=20)
    point((-1.7, 2.1, 1.85), 60, (1, .72, .42), .15); area((1.0, .9, 3.0), (.6, 3.0, .3), 170, (1, .80, .56), 1.5)


def shot_coil(D, E):
    g, w = E["glow"], E["warn"]
    hot = lambda t: lerp(.24, .62, smooth(.1, g, t)) + .38 * smooth(g, w, t)
    wood_room(); counter(-3.4, 3.4, -1.0, 1.5, -1.75, -3.4, (.44, .33, .18)); stand((HX, 0, -1.75)); three_lights((.1, 0, 0), 1.0)
    d = dryer(None, (0, 0, 0), 0, 1., integ(lambda t: lerp(4.2, 1.5, smooth(0, w, t)) + .8 * math.sin(t * 5), D), lambda t, i: clamp(hot(t) + .05 * math.sin(t * 9 + i * .8) * smooth(g, w, t)), None, 176, air=lambda t: .15)
    # shimmer on the cream shell
    lining = [(.476, -.12), (.47, .30), (.445, .62), (.43, .88)]
    def line_shell(m): return cutaway(lining, m, d["root"], rot=(0, PI / 2, 0), wall=.006, open_=184, n=40, rim=m)
    levels(line_shell, lambda t: smooth(g, w + .3, t) * (.50 + .16 * math.sin(t * 11)), 5, True)
    glow((.35, .25, .42), lambda t: smooth(g - .4, D, t) * (1 + .2 * wob(t, 2, 6)), 12, None, .15)
    heat([(-.02 + i * .13, .05 - .10 * (i % 3), .56 - .01 * i) for i in range(9)], .50, lambda t: smooth(g - .3, w, t), 1, None, .028, .045)
    heat([(.02 + i * .16, -.30, -.02) for i in range(6)], .34, lambda t: .8 * smooth(g - .6, w, t), 2, None, .018, .03)
    # air that hardly moves
    rnd, A = random.Random(3), own("airbead", (.55, .86, 1), .85, .7, .15)
    for i in range(44):
        x, a, q = rnd.uniform(-.30, .92), rnd.uniform(PI * .9, PI * 2.1), rnd.uniform(.25, .40); p = (x, q * math.sin(a) * .9 - .02, .08 + q * math.cos(a)); o = ball(rnd.uniform(.012, .022), p, A, n=10); o.visible_shadow = False
        bake(o, loc=lambda t, p=p, i=i: (p[0] + .05 * t + .05 * wob(t, i, .7) - .012 * t * t, p[1] + .03 * wob(t, i + .3, .7), p[2] + .05 * wob(t, i + .6, .7) + .035 * smooth(1, 4, t)))
    dust((0, -.9, .1), (1, .4, .8), 20, 5, size=.005)
    cam([(0, (-1.75, -3.1, .85)), (g, (-.25, -2.75, .45)), (D, (.95, -1.95, .22))], [(0, (-.18, 0, -.12)), (g, (.10, 0, -.06)), (D, (.34, 0, -.02))], 45, 3.6, lambda t: (.2, -.18, .1))


def shot_bend(D, E):
    sw, cu = E["swell"], E["curve"]
    world((.34, .46, .50), .8, (.62, .76, .82)); stage((.50, .30, .14), (.34, .52, .56), 3.0, -.38)
    window((-.95, 2.85, .95), 1.3, 1.7); window((.95, 2.85, .95), 1.3, 1.7); box((9, .2, .22), (0, 2.8, -.27), CERAM(), None, .03)
    # bench plate, side walls of the cream barrel in section, fixing screws
    box((2.6, 1.9, .05), (0, .45, -.363), MICA(), None, .012)
    for sg in (-1, 1):
        for y in (-.35, 1.2): bolt((sg * 1.12, y, -.338), None, .04)
    three_lights((0, 0, .05), .95); area((.2, -1.9, .45), (0, 0, 0), 15, (1, .95, .88), .6); area((0, 1.2, 2.5), (0, 3, .6), 110, (.85, .95, 1), 1.4)
    hot = lambda t, i: .34 + .5 * smooth(.9, sw, t) + .06 * math.sin(t * 8 + i)
    amber_coil(None, (0, .85, .78), .32, 2.5, 9, .034, hot); glow((0, .45, .62), lambda t: hot(t, 0), 10, None, .15)
    for sg in (-1, 1): box((.06, .30, 1.35), (sg * 1.28, .85, .30), MICA(), None, .015); cyl(.05, .10, (sg * 1.33, .85, .78), BRASS(), None, (0, PI / 2, 0), 16)
    # the two layers come together once and stay bonded from then on
    press = lambda t: .30 * (1 - smooth(.25, 1.05, t))
    grow = lambda t: smooth(sw - .40, cu - .58, t)
    curl = lambda t: smooth(cu - .55, D - .12, t) * (.96 + .04 * math.sin(t * 22) * smooth(cu, D, t))
    bonded_leaf((-.48, 0, 0), curl, grow, press)
    tube([(-.84, 0, -.06), (-1.05, .15, .05), (-1.15, .5, .45), (-1.22, .8, .75)], .03, BRASS(), None, 12); tube([(.72, 0, -.25), (1.0, .15, -.15), (1.12, .5, .35), (1.22, .8, .75)], .03, BRASS(), None, 12)
    heat([(-.42 + i * .17, .22 - .06 * (i % 2), -.05 + .03 * (i % 3)) for i in range(7)], .55, lambda t: smooth(1.15, 1.9, t), 3, None, .035, .05)
    heat([(-.30 + i * .20, -.19, -.28) for i in range(3)], .15, lambda t: smooth(1.5, 2.2, t) * (1 - smooth(cu - .5, cu, t)), 4, None, .016, .022)
    # the strained contact, still touching
    sparks((.44, -.08, -.13), cu + .35, D, 8, (1, .66, .25), (0, -.5, .5), .45, .25, 4, None, .003)
    dust((0, -.6, .1), (.8, .3, .6), 20, 6, size=.0035)
    cam([(0, (-.45, -2.65, .42)), (sw, (.08, -2.55, .16)), (cu, (.28, -2.45, .08)), (D, (.38, -2.25, .03))], [(0, (.0, 0, -.06)), (sw, (.04, 0, -.13)), (cu, (.09, 0, -.14)), (D, (.14, 0, -.13))], 45, 3.6, lambda t: (0, -.14, 0), drift=.02, shake=.002)


def shot_open(D, E):
    g, dk = E["gap"], E["dark"]; CZ = .47             # coil axis, well above the open leaf
    world((.03, .09, .10), .7, (.12, .24, .26)); stage((.10, .16, .16), (.07, .24, .26), 5.2, -2.2, "concrete")
    for i in range(9): cyl(.10 + .04 * (i % 2), 8, (-5.75 + i * 1.05, 4.85, 1.5), TEAL() if i % 2 else BRASS(), None, n=20)
    for i in range(3): box((14, .10, .16), (-1.5, 4.68, .9 + i * 1.3), DARK(), None, .02)
    for x in (-3.4, -1.2, 1.5): ball(.20, (x, 4.3, 2.0), mat("emit", (1, .74, .42), emit=4), None, n=20); cyl(.22, .08, (x, 4.3, 2.24), BRASS(), None, n=24)
    area((-1.2, 3.2, 3.8), (-1.2, 5.2, 1.0), 280, (1, .82, .58), 2)
    # barrel sliced open at the top, looked into from the nozzle at an angle
    cutaway([(1.16, -.55), (1.20, -.45), (1.20, 2.9), (1.12, 3.1)], SHELL(), None, rot=(-PI / 2, 0, 0), wall=.09, open_=150, n=72)
    for y in (.45, 1.45, 2.3): cutaway([(1.10, -.03), (1.10, .03)], MICA(), None, (0, y, 0), (-PI / 2, 0, 0), .05, 153)
    for sg in (-1, 1): box((.30, 2.6, .9), (sg * .72, 1.3, -1.62), TEAL(), None, .03)
    for sg in (-1, 1):
        for i in range(4): bolt((sg * 1.115, -.3 + i * .85, .305), None, .035, (0, -sg * .26, 0))
    # seven separate turns; they go grey one after another from the gap side
    step = (dk - g - .35) / 7
    lv = lambda t, i: 1 - smooth(g + .16 + i * step, g + .42 + i * step, t)
    amber_coil(None, (0, 1.10, CZ), .43, 1.5, 7, .034, lv, (0, 0, PI / 2)); three_lights((0, 0, -.1), 1.05)
    for a in (.35, PI - .35, PI + .5, 2 * PI - .5): box((.03, .05, .62), (.78 * math.cos(a), 1.85, CZ + .78 * math.sin(a) * .7), MICA(), None, .008, (0, PI / 2 - a, 0))
    spin = integ(lambda t: 12 * (1 - smooth(g + .05, D - .55, t)), D); fan(None, (0, 2.55, .04), spin, 2.25); back = empty((0, 3.0, 0)); back.scale = (2.15, 2, 2.15); grille(back)
    # the leaf opens far enough for a wide gap and stays clear of everything above it
    curl = lambda t: clamp(.64 * smooth(g - .02, g + .09, t) * (.94 + ring(t - g - .09, .10, 6, 5)))
    leaf_rig(None, (-.48, -.08, -.34), 1., curl)
    # feed wire on the left; return wire low along the right wall to the far end of the coil
    tube([(-.82, -.08, -.40), (-.92, .0, -.30), (-.96, .25, -.05), (-.80, .34, .28), (-.43, .37, CZ)], .032, BRASS(), None, 12)
    tube([(.66, -.08, -.59), (.80, -.02, -.53), (.88, .35, -.36), (.90, 1.0, -.20), (.82, 1.6, .05), (.42, 1.90, .36), (.06, 1.92, CZ)], .032, BRASS(), None, 12)
    bead = mat("emit", (1, .36, .05), emit=2.2)
    flow([(-.43, .31, .52), (-.78, .28, .33), (-.93, .18, .0), (-.89, -.06, -.25), (-.66, -.24, -.30)], lambda t: 1 - smooth(g + .12, g + .5, t), bead, 11, .8, .020)
    flow([(-.62, -.25, -.30), (.42, -.25, -.30)], lambda t: 1 - smooth(g - .03, g + .03, t), bead, 9, 1.0, .020)
    flow([(.48, -.16, -.53), (.68, -.14, -.545), (.79, -.07, -.48), (.86, .29, -.31), (.87, .9, -.15)], lambda t: 1 - smooth(g - .02, g + .06, t), bead, 11, .75, .020)
    # light piling up at the break, then dying
    tip = (.44, -.10, -.43); glow((.44, -.38, -.36), lambda t: math.exp(-((t - g - .04) / .10) ** 2), 9, None, .05, (1, .62, .26)); sparks(tip, g, g + .16, 26, (1, .66, .24), (0, -.5, .2), 1.0, .6, 5, None, .005)
    glow((0, .55, CZ - .03), lambda t: sum(lv(t, i) for i in range(7)) / 7, 8, None, .2, (1, .46, .12)); glow((0, 2.0, CZ), lambda t: lv(t, 6), 8, None, .2, (1, .46, .12))
    dust((0, -.6, 0), (.9, .5, .8), 22, 7, size=.005)
    cam([(0, (1.85, -2.40, .76)), (g + .1, (1.64, -2.34, .60)), (D, (1.95, -2.80, .88))], [(0, (.20, .1, -.15)), (g + .1, (.20, .1, -.16)), (D, (.24, .4, -.06))], 42, 3.6, lambda t: vlerp((.35, -.1, -.3), (.25, .35, -.05), smooth(g + .5, g + 1.3, t)), kick=lambda t: .02 * math.exp(-8 * (t - g)) if t > g else 0.)


def shot_cool(D, E):
    c, a = E["close"], E["again"]; touch = c + .20
    cream_room(-2.6); counter(-.92, 3.4, -1.15, 2.2, -1.75, -2.6, (.20, .42, .42)); stand((0, 0, -1.75)); three_lights((-.3, 0, .1), 1.5, 1.5)
    yaw = .75; ca, sa = math.cos(yaw), math.sin(yaw); base = (-HX * ca, -HX * sa, 0)
    pre = lambda t: smooth(c + .56, c + .92, t) * (1 - smooth(a - .20, a + .05, t))
    # the real dryer: unplugged, its coil stays grey and its fluff still; the leaf is still curved when the close-up arrives, then sinks onto its contact
    d = dryer(None, base, yaw, 1., None, None, lambda t: .68 * (1 - smooth(touch - .76, touch, t)), 172)
    gc = (-.85 * ca, -.85 * sa, 0); glow((.55, -.55, .1), lambda t: smooth(.1, .5, t) * (1 - smooth(c + .45, c + .95, t)), 9, None, .2, (1, .92, .82))
    # last warmth leaving the leaf, and a short gleam on the brass when the contacts meet
    heat([(.36 + i * .11, .0 + i * .10, -.13) for i in range(3)], .22, lambda t: .8 * (1 - smooth(touch - .55, touch - .1, t)), 5, None, .014, .022)
    glow((.88, .08, -.24), lambda t: math.exp(-((t - touch - .03) / .12) ** 2), 1.6, None, .05, (1, .86, .62))
    # the preview: a see-through double with amber outline that rises out of it
    gh = empty(base, None, (0, 0, yaw)); gh.scale = (.85, .85, .85); ghost_dryer(gh, pre)
    bake(gh, loc=lambda t: vlerp(base, (.28, .0, 1.08 + .02 * math.sin(t * 4)), smooth(c + .56, c + 1.02, t)))
    glow((.45, -.35, 1.15), pre, 2.5, None, .2, (1, .50, .14))
    heat([(.10 + i * .17, -.20 + i * .16, 1.48) for i in range(4)], .34, pre, 7, None, .026, .045)
    # tiled column with the socket
    box((1.05, .5, 4.4), (.35, 1.45, .45), mat("concrete", (.55, .55, .48), .8), None, .02)
    for j in range(9):
        for i in range(2): box((.50, .04, .46), (.09 + i * .52, 1.19, -1.5 + j * .48), mat("paint", ((.16, .42, .43), (.20, .48, .48))[(i + j) % 2], .35), None, .015)
    socket((.15, 1.15, .86), .8)
    pull = lambda t: smooth(.02, .40, t)
    plug = cord((0, 0, -1.66), (.15, 1.02, .86), (-.68, .42, .98), pull, .55)
    g = empty((0, 0, -2.6)); g.scale = (3, 3, 3); pos, fy = (-1.75 / 3, .6 / 3, 0), .5; f = person(pos, parent=g, yaw=fy, **HERO)
    loc = lambda p: (p[0] / 3, p[1] / 3, (p[2] + 2.6) / 3)
    reach(f, "R", pos, fy, lambda t: loc(plug(t)))
    peel = lambda t: smooth(a + .22, D - .12, t); th = yaw - PI / 2
    def grip(t):
        k = peel(t); x, y = -.38 - .25 * k, -.08 - .78 * k
        return (gc[0] + x * math.cos(th) - y * math.sin(th), gc[1] + x * math.sin(th) + y * math.cos(th), .12 + .26 * k)
    # the hand only arrives once the preview has gone
    reach(f, "L", pos, fy, lambda t: loc(vlerp((-2.25, -.15, -.85), grip(t), smooth(a - .28, a + .22, t))))
    bake(d["mat"], loc=lambda t: (-.25 * peel(t), -.78 * peel(t), .26 * peel(t)), rot=lambda t: (.18 * math.sin(PI * peel(t)), 0, -.85 * math.sin(PI * .62 * peel(t))))
    rnd = random.Random(12)
    for i in range(12):
        p = (gc[0] + rnd.uniform(-.25, .1), gc[1] + rnd.uniform(-.2, .1), rnd.uniform(-.3, .35)); t0 = a + .3 + rnd.uniform(0, .5); e = empty(p); tangle((0, 0, 0), .03, .8, rnd, lint(i), e, .006)
        bake(e, loc=lambda t, p=p, t0=t0, i=i: (lambda x: (p[0] - .35 * x + .06 * math.sin(x * 7 + i), p[1] - .25 * x, p[2] - .55 * x * x))(max(0, t - t0)), scale=lambda t, t0=t0: (1, 1, 1) if t > t0 else (0, 0, 0))
    bake(f.head, rot=lambda t: (.12 * smooth(.5, 1, t) - .10 * pre(t), 0, lerp(.45, .12, smooth(.4, 1.0, t)) + .22 * pre(t) - .1 * smooth(a, D, t))); f.blink([.75, 2.3, 3.6]); f.brow(lambda t: (.02 * pre(t), .28 * pre(t)))
    dust((-.3, -.9, .2), (1.2, .5, 1), 22, 8, size=.006)
    # quick dive to the leaf, square on to it, held until the contacts have touched
    cam([(0, (-.50, -5.75, .96)), (.12, (-.44, -5.60, .93)), (touch - .68, (1.66, -1.34, -.01)), (c + .46, (1.58, -1.20, -.05)), (c + 1.0, (-.05, -4.60, .95)), (a - .12, (-.22, -4.45, .92)), (a + .32, (-1.55, -4.40, .72)), (D, (-1.95, -5.0, .85))],
        [(0, (-.48, .1, -.05)), (.12, (-.44, .1, -.05)), (touch - .68, (.50, .17, -.31)), (c + .46, (.53, .20, -.32)), (c + 1.0, (.02, 0, .30)), (a - .12, (-.02, 0, .30)), (a + .32, (-.62, -.3, -.06)), (D, (-.85, -.3, -.06))], 45, 4, drift=.02)


def fuse(loc, s, melt, part):
    """One-time fuse: vermilion sleeve in section, brass caps, thin link that sags, parts and shrinks back."""
    r = empty(loc); r.scale = (s, s, s); rx = (0, PI / 2, 0)
    cutaway([(.21, -.30), (.21, .30)], SAFE(), r, rot=rx, wall=.032, open_=178, n=44); cutaway([(.176, -.29), (.176, .29)], CERAM(), r, rot=rx, wall=.012, open_=180, n=44, rim=CERAM())
    for sg in (-1, 1):
        lathe([(.001, -.07), (.21, -.07), (.232, -.05), (.232, .05), (.21, .07), (.001, .07)], BRASS(), r, (sg * .35, 0, 0), rx, n=40)
        lathe([(.001, -.05), (.07, -.05), (.05, .05), (.001, .05)], STEEL(), r, (sg * .27, 0, 0), rx, n=24); cyl(.035, .22, (sg * .51, 0, 0), BRASS(), r, rx, 16)
        box((.07, .34, .10), (sg * .35, 0, -.25), BRASS(), r, .012); box((.16, .40, .03), (sg * .35, 0, -.295), BRASS(), r, .006)
        for y in (-.16, .16): bolt((sg * .40, y, -.278), r, .018, m=STEEL())
        P = [[(sg * (.28 - .28 * u), -.02, 0) for u in [i / 6 for i in range(7)]], [(sg * (.28 - .28 * u), -.02, -.085 * math.sin(PI / 2 * u) ** 2) for u in [i / 6 for i in range(7)]], [(sg * (.28 - .16 * u), -.02, -.07 * u * u) for u in [i / 6 for i in range(7)]]]
        bake_keys(strap(P, .07, SAFE(), r, .036), [lambda t: melt(t) * (1 - part(t)), part])
        o = ball(.032, (0, 0, 0), SAFE(), r, n=18); bake(o, loc=lambda t, sg=sg: (sg * lerp(.0, .115, part(t)), -.02, lerp(-.085 * melt(t), -.072, part(t))), scale=lambda t: (lambda k: (k, k, k))(.3 + .9 * melt(t)))
    return r


def shot_backup(D, E):
    st, p = E["stuck"], E["part"]
    world((.22, .17, .11), .7, (.50, .42, .30)); three_lights((.1, 0, .1), 1.15)
    # inside of the barrel, near half removed
    cutaway([(1.46, -3.4), (1.46, 3.4)], SHELL(), None, (0, .1, .25), (0, PI / 2, 0), .10, 165, 64)
    for x in (-2.3, -1.2, -.1, 1.0, 2.1): cutaway([(1.37, -.035), (1.37, .035)], MICA(), None, (x, .1, .25), (0, PI / 2, 0), .08, 168)
    box((4.6, .95, .06), (.05, .12, -.475), MICA(), None, .012); [box((.07, .80, .62), (x, .15, -.80), CERAM(), None, .012) for x in (-1.75, -.65, .45, 1.55)]
    stage((.30, .18, .08), (.40, .34, .20), 3.2, -1.9)
    lv = lambda t, i: clamp((.72 + .28 * smooth(0, 1.0, t) + .04 * math.sin(t * 13 + i)) * (1 - smooth(p + .03 + (9 - i) * .045, p + .20 + (9 - i) * .045, t)))
    coil(None, (.05, .50, .72), .40, 3.5, 10, .040, lv); allv = lambda t: sum(lv(t, i) for i in range(10)) / 10
    for x in (-1.72, 1.82): box((.07, .12, 1.15), (x, .50, .15), MICA(), None, .012)
    for x in (-.9, .9): glow((x, .05, .45), allv, 15, None, .18)
    # the dead leaf: one useless twitch, contacts stay welded
    twitch = lambda t: .035 * smooth(st - .15, st, t) * (1 - smooth(st + .1, st + .5, t)) * abs(math.sin(t * 20))
    sg = lambda t: .55 * smooth(st - .2, st + .1, t) * (1 - .5 * smooth(st + .1, st + .5, t)) + .08 * math.sin(t * 15)
    leaf_rig(None, (-1.28, 0, -.115), 1., twitch, sg, dead=True)
    melt = lambda t: smooth(1.5, p, t); part = lambda t: smooth(p, p + .13, t)
    fuse((.78, -.05, -.145), 1., melt, part)
    tube([(-.11, 0, -.38), (.02, -.02, -.33), (.14, -.04, -.20), (.28, -.05, -.145)], .034, BRASS(), None, 12); tube([(1.28, -.05, -.145), (1.46, .0, -.12), (1.60, .2, .15), (1.70, .45, .60)], .034, BRASS(), None, 12)
    tube([(-1.62, 0, -.18), (-1.78, .1, -.05), (-1.80, .35, .35), (-1.72, .48, .65)], .034, BRASS(), None, 12)
    live = lambda t: 1 - smooth(p + .15, p + .5, t); dead = lambda t: 1 - smooth(p - .02, p + .05, t)
    flow([(-1.62, -.06, -.12), (-1.30, -.18, -.08), (-.38, -.18, -.08), (-.33, -.14, -.28), (-.11, -.06, -.34), (.14, -.10, -.18), (.34, -.30, -.12)], live, AMB(), 18, .42, .019); flow([(.50, -.08, -.10), (.74, -.08, -.15)], live, AMB(), 4, 1.3, .016)
    flow([(.80, -.08, -.15), (1.06, -.08, -.10)], dead, AMB(), 4, 1.3, .016); flow([(1.22, -.28, -.12), (1.46, -.07, -.10), (1.60, .12, .16), (1.68, .36, .58)], dead, AMB(), 8, .9, .019)
    drop = ball(.030, (.78, -.07, -.23), SAFE(), None, n=16); bake(drop, loc=lambda t: (.78, -.07, -.235 - .055 * smooth(p, p + .16, t)), scale=lambda t: (1, 1, 1.5 - .9 * smooth(p + .08, p + .18, t)) if t > p else (0, 0, 0))
    glow((.78, -.40, -.05), lambda t: .35 * melt(t) + 2.2 * math.exp(-((t - p - .03) / .09) ** 2), 9, None, .06, (1, .74, .40)); sparks((.78, -.10, -.18), p, p + .12, 18, (1, .66, .24), (0, -.4, .4), .7, .4, 9, None, .004)
    heat([(.50 + i * .14, -.02, .12) for i in range(5)], .40, lambda t: smooth(1.2, 2.0, t) * live(t), 9, None, .024, .035)
    area((1.2, -2.2, .9), (.78, 0, -.1), 24, (1, .94, .86), .6); dust((0, -.7, .1), (1.5, .3, .7), 22, 9, size=.004)
    cam([(0, (-1.20, -2.75, .50)), (1.0, (-.62, -2.55, .30)), (2.15, (.62, -2.10, .18)), (p, (.84, -1.80, .10)), (D, (1.02, -2.45, .30))], [(0, (-.68, .1, -.06)), (1.0, (-.58, .1, -.08)), (2.15, (.70, .05, -.20)), (p, (.78, .0, -.22)), (D, (.72, .1, -.04))], 45, 3.4, drift=.02, shake=.002)


def shot_close(D, E):
    u, p = E["unplug"], E["push"]
    w = lambda t: smooth(u - .05, u + .40, t)
    turn = lambda t: lerp(lerp(2.95, 2.25, smooth(.40, 1.25, t)), PI / 2, smooth(p - .35, p + .55, t)) + .03 * math.sin(t * 2.2) * (1 - smooth(p, p + .6, t))
    vis = lambda t: 1 - smooth(1.05, 1.40, t) * (1 - smooth(p - .05, p + .25, t))
    look = lambda t: (lerp(.05, .14, smooth(.5, 1.1, t)), .07 * math.sin(t * 2.4) * (1 - smooth(p, 3.2, t)), lerp(-.85, .30, smooth(.40, .95, t)))
    d, f = hook_set(turn, lambda t: 0., lambda t, i: 0., lambda t: .10 + .15 * smooth(D - .5, D, t), ONE, vis, w, look)
    f.brow(lambda t: (.022 * smooth(1.0, 1.4, t), .16 * smooth(.9, 1.3, t)))
    # soft light on the open leaf while the shell is transparent
    glow((.30, -.55, -.05), lambda t: 1 - vis(t), 9, d["root"], .12, (1, .90, .76)); glow((.30, .55, -.05), lambda t: 1 - vis(t), 9, d["root"], .12, (1, .90, .76))
    dust((0, -.7, 0), (.7, .4, .8), 22, 3, size=.004)
    cam([(0, (-.75, -9.3, .75)), (.50, (-.85, -8.9, .70)), (1.45, (.15, -5.0, .42)), (p - .1, (.35, -4.5, .30)), (D - .55, (-.22, -2.62, .12)), (D, HCAM)],
        [(0, (-1.20, .3, -.40)), (.50, (-1.15, .3, -.38)), (1.45, (-.22, .6, -.22)), (p - .1, (-.08, .6, -.20)), (D - .55, (0, 0, -.13)), (D, HTGT)], 45, 2.8,
        lambda t: vlerp(vlerp((-1.6, -.2, .2), (.1, .55, -.1), smooth(.5, 1.45, t)), (0, -.05, 0), smooth(p - .1, D - .55, t)), drift=.0, shake=.003)

def amber_coil(parent, loc, r, length, turns, wire, lv, rot=(0, 0, 0), n=6):
    """Same coil as coil(), but with a saturated amber glow that keeps every turn readable. lv(t, i) = glow of turn i, 0..1."""
    g = empty(loc, parent, rot)
    box((length * 1.06, r * 1.78, .014), (0, 0, 0), MICA(), g, .004)
    box((length * 1.06, .014, r * 1.78), (0, 0, 0), MICA(), g, .004)
    for sg in (-1, 1):
        cyl(r * .30, .03, (sg * length * .54, 0, 0), BRASS(), g, (0, PI / 2, 0), 24)
        for a in (0, PI / 2, PI, 1.5 * PI):
            box((.02, r * .10, r * .22), (sg * length * .50, r * .86 * math.sin(a), r * .86 * math.cos(a)), BRASS(), g, .003, (-a, 0, 0))
    for i in range(turns):
        pts = [(length * ((i + j / 120) / turns - .5), r * math.cos(2 * PI * j / 120), r * math.sin(2 * PI * j / 120)) for j in range(122)]
        tube(pts, wire, COOLWIRE(), g, 10)
        for j in range(n):
            k = (j + 1) / n
            m = own("ember" + str(j) + "of" + str(n), vlerp((.50, .40, .28), (.36, .10, .012), k), 1., round(.04 + .92 * k ** 1.6, 3), .5, (1, .26, .01))
            o = tube(pts, wire * 1.1, m, g, 10); o.visible_shadow = False
            def sc(t, i=i, j=j):
                v = clamp(lv(t, i)); q = -1 if v < .05 else min(n - 1, int(v * n))
                return (1, 1, 1) if q == j else (0, 0, 0)
            bake(o, scale=sc)
    return g

def bondpt(u, c, off):
    """Shared bend curve of the bonded leaf: clamped at u=0, resting on the contact at u=.92, free end turned up."""
    S = .08 * 8.7 * c
    if u <= .92: z, k = -S * u * u * (.92 - u), -S * (1.84 * u - 3 * u * u)
    else: k = S * .92 * .92; z = k * (u - .92)
    a = math.atan(k); x = u if u <= .92 else .92 + (u - .92) * math.cos(a)
    return (x - math.sin(a) * off, 0, z + math.cos(a) * off)

def bonded_leaf(loc, curl, grow, sep):
    """Bimetal leaf for the macro: both layers follow one curve and stay bonded; the lower one only reaches further along it.
    grow must be finished before curl starts."""
    EXT, OFF, N = .08, .0345, 24
    r = empty(loc)
    box((1.62, .46, .05), (.47, 0, -.315), CERAM(), r, .012)
    for x in (-.27, 1.20):
        for y in (-.17, .17): bolt((x, y, -.288), r, .024)
    for i in range(5): box((.03, .44, .02), (.12 + i * .13, 0, -.285), MICA(), r, .005)
    box((.26, .34, .215), (-.10, 0, -.18), CERAM(), r, .015)
    box((.20, .18, .03), (-.29, 0, -.10), BRASS(), r, .006); bolt((-.33, 0, -.085), r, .035)
    top = empty((0, 0, 0), r)
    box((.24, .34, .05), (-.10, 0, .096), BRASS(), top, .01)
    for y in (-.09, .09): bolt((-.10, y, .122), top, .038, m=STEEL())
    bake(top, loc=lambda t: (0, 0, sep(t)))
    def path(off, c, ext): return [(-.20, 0, off), (-.10, 0, off)] + [bondpt(i / N * (1 + ext), c, off) for i in range(N + 1)]
    lo = strap([path(-OFF, 0, 0), path(-OFF, 0, EXT), path(-OFF, 1, EXT)], .30, SAFE2(), r, .07)
    bake_keys(lo, [lambda t: clamp(grow(t)) * (1 - clamp(curl(t))), curl])
    up = strap([path(OFF, 0, 0), path(OFF, 1, 0)], .30, SAFE(), top, .07)
    bake_keys(up, [curl])
    # moving contact: a brass dome riveted under the tip, rolling on the fixed contact without leaving it
    k = empty((.92, 0, 0), r)
    lathe([(.001, -.084), (.088, -.084), (.094, -.078), (.094, -.064), (.001, -.064)], BRASS(), k, n=36)
    ball(.08, (0, 0, -.051), BRASS(), k)
    bake(k, rot=lambda t: (0, -math.atan(.08 * 8.7 * .8464 * clamp(curl(t))), 0))
    lathe([(.07, -.29), (.07, -.20), (.10, -.185), (.10, -.15), (.07, -.131), (.001, -.131)], BRASS(), r, (.92, 0, 0), n=36)
    box((.36, .20, .03), (1.08, 0, -.276), BRASS(), r, .006); bolt((1.17, 0, -.262), r, .036)
    # rivet heads: the lower row spreads further than the upper one
    for i in range(7):
        for low in (True, False):
            o = ball(.017, (0, 0, 0), BRASS(), r if low else top, n=14)
            def at(t, u=.08 + i * .135, low=low):
                off = -OFF if low else OFF; v = u * (1 + (EXT * clamp(grow(t)) if low else 0))
                p = vlerp(bondpt(v, 0, off), bondpt(v, 1, off), clamp(curl(t)))
                return (p[0], -.153, p[2])
            bake(o, loc=at)
    return r

def ghost_dryer(parent, vis):
    """See-through preview of the dryer: pale shell with amber outline, hot coil, clogged rear. vis(t) 0..1 fades it in three steps."""
    for j in range(3):
        k = (j + 1) / 3; g = empty((0, 0, 0), parent); rnd = random.Random(21); parts = []
        def sc(t, j=j):
            v = clamp(vis(t)); q = -1 if v < .06 else min(2, int(v * 3))
            return (1, 1, 1) if q == j else (0, 0, 0)
        bake(g, scale=sc)
        see = own("pvshell" + str(j), (.95, .80, .55), .32 * k, .15 * k, .4)
        edge = own("pvedge" + str(j), (.70, .25, .03), .90 * k, .85, .5, (1, .28, .012))
        hot = own("pvcoil" + str(j), (.40, .12, .015), .80 * k, 1.05, .5, (1, .26, .01))
        grey = own("pvlint" + str(j), (.62, .60, .56), .50 * k, .10, .6)
        parts.append(cutaway(PROF, see, g, rot=(0, PI / 2, 0), wall=.04, open_=172, n=48, rim=edge))
        rear, front = empty((-1.0, 0, 0), g, (0, 0, -PI / 2)), empty((1.0, 0, 0), g, (0, 0, -PI / 2))
        for r, w in ((.52, .045), (.335, .018), (.185, .018)): parts.append(annulus(r, w, .04, edge, rear))
        for r, w in ((.44, .040), (.20, .018)): parts.append(annulus(r, w, .04, edge, front))
        pts = [(.34 + .80 * (i / 320 - .5), .23 * math.cos(2 * PI * i / 40), .12 + .23 * math.sin(2 * PI * i / 40)) for i in range(321)]
        parts.append(tube(pts, .026, hot, g, 8))
        for i in range(5):
            a = i * 2 * PI / 5; parts.append(tangle((.20 * math.cos(a), -.06, .20 * math.sin(a)), .20, .2, rnd, grey, rear, .010))
        for o in parts: o.visible_shadow = False

def big_lint(parent, R, seed):
    """One fat light-grey puff of dryer fluff with a few long hairs caught in it. Outward side is local -Y."""
    rnd = random.Random(seed); e = empty((0, 0, 0), parent)
    cols = [(.66, .64, .60), (.52, .50, .47), (.74, .70, .63)]
    for i in range(4):
        a = i * PI / 2 + rnd.uniform(-.4, .4); q = R * .34
        ball(R * rnd.uniform(.50, .60), (q * math.cos(a), 0, q * math.sin(a)), mat("vinyl", cols[i % 2], .95), e, (1, .72, 1), n=18)
    for i in range(5):
        tangle((rnd.uniform(-.1, .1) * R, -.06 * R, rnd.uniform(-.1, .1) * R), R * rnd.uniform(.84, 1.02), .62, rnd, mat("vinyl", cols[i % 3], .95), e, .011)
    halo = ball(1, (0, -.02, 0), puff_mat((.58, .56, .53), .9, .55, seed), e, (R * 1.28, R * .85, R * 1.24), n=20); halo.visible_shadow = False
    for i in range(2):
        a, L, b = rnd.uniform(0, PI), R * rnd.uniform(1.1, 1.35), rnd.uniform(.25, .5) * R; pts = []
        for j in range(25):
            u = j / 12 - 1; x, z = L * u, b * math.sin(u * 3 + i)
            pts.append((x * math.cos(a) - z * math.sin(a), -R * (.74 - .42 * u * u), x * math.sin(a) + z * math.cos(a)))
        rope([pts], mat("vinyl", (.10, .045, .02), .45), .008, e, strands=2, sides=4)
    return e

def window_fluff(parent, part, air, n=17, seed=4):
    """Same lint as fluff(), but part(t) 0..1 opens a window round the hub: inner tufts are sucked through, the rest slides to the rim and the lower third."""
    rnd = random.Random(seed)
    soft = [puff_mat((.40, .38, .355), .9, .78, seed + i) for i in range(3)]
    for i in range(n):
        a = i * 2.399 + rnd.uniform(-.2, .2); q = .42 * math.sqrt((i + 1.5) / (n + 1)); R = rnd.uniform(.075, .125)
        c = (q * math.cos(a), -.055, q * math.sin(a)); e = empty(c, parent)
        for j in range(2): tangle((0, 0, 0), R, .42, rnd, lint(i + j), e, .0085)
        o = ball(1, (0, .0, 0), soft[i % 3], e, (R * 1.35, R * .7, R * 1.25), n=18); o.visible_shadow = False
        low = math.sin(a) < -.25
        if i < 7: goal, size = (c[0] * .9, .10, c[2] * .9), 0.
        else: goal, size = ((.41 if low else .44) * math.cos(a), -.06, (.41 if low else .44) * math.sin(a)), (1. if low else .70)
        def go(t, i=i): return clamp(part(t - (.012 * i if i < 7 else 0.)))
        def loc(t, c=c, goal=goal, go=go, i=i):
            p = vlerp(c, goal, go(t))
            return (p[0] + .010 * air(t) * wob(t, i, 7), p[1] + .030 * air(t) * (.5 + .5 * math.sin(t * 21 + i * 1.7)), p[2] + .012 * air(t) * wob(t, i + .4, 7) - .018 * (1 - air(t)) * go(t))
        def sc(t, size=size, go=go, i=i):
            k = lerp(1., size, go(t)) * (1 + .10 * air(t) * math.sin(t * 17 + i)); return (k, k, k)
        bake(e, loc=loc, scale=sc)
    # the felt web is dragged down into a wad on the lower rim
    web = empty((0, -.03, 0), parent)
    for i in range(6): tangle((rnd.uniform(-.06, .06), 0, rnd.uniform(-.06, .06)), rnd.uniform(.28, .36), .05, rnd, lint(i), web, .007)
    bake(web, loc=lambda t: (.03 * clamp(part(t)), -.03 - .03 * clamp(part(t)), -.37 * clamp(part(t))), scale=lambda t: (lerp(1, .42, clamp(part(t))), 1, lerp(1, .24, clamp(part(t)))))
    # loose hairs flutter round the rim, pointing outwards
    for i in range(12):
        a = i * 2 * PI / 12 + rnd.uniform(-.2, .2); q = rnd.uniform(.25, .42); L = rnd.uniform(.12, .22); x, z = q * math.cos(a), q * math.sin(a); d = rnd.uniform(-.8, .8)
        A = [(x + L * u * math.cos(a + d * u), -.06 - .13 * math.sin(2.2 * u), z + L * u * math.sin(a + d * u)) for u in [j / 12 for j in range(13)]]
        B = [(x - L * u * math.cos(a - d * u), -.07 - .03 * math.sin(3 * u), z - L * u * math.sin(a - d * u)) for u in [j / 12 for j in range(13)]]
        o = rope([A, B], lint(i), .009, parent, strands=2, sides=4)
        bake_keys(o, [lambda t, i=i: .14 + .16 * air(t) * (.5 + .5 * math.sin(t * 24 + i * 2.1))])
        bake(o, loc=lambda t, a=a, q=q: (lambda k: (k * math.cos(a), 0, k * math.sin(a)))(max(0., .36 - q) * clamp(part(t))))

def bright_fan(parent, loc, spin):
    """The seven-blade fan with larger, paler blades, for the view through the rear grille."""
    g = empty(loc, parent); h = empty((0, 0, 0), g); pale = mat("paint", (.46, .78, .74), .4)
    lathe([(.001, -.07), (.10, -.07), (.115, .0), (.085, .06), (.04, .085), (.001, .09)], BRASS(), h, rot=(PI / 2, 0, 0), n=32)
    petal = [(-.032, .09), (.045, .09), (.130, .34), (.088, .436), (-.05, .432), (-.078, .30)]
    for i in range(7):
        e = empty((0, 0, 0), h, (0, 2 * PI * i / 7, 0))
        prism(petal, .016, mat("paint", (.92, .84, .68), .4) if i == 0 else pale, e, rot=(0, 0, .55), bevel=.004)
    bake(h, rot=lambda t: (0, spin(t), 0))
    annulus(.462, .022, .17, STEEL(), g)
    return g

def hook_glow(parent, fn, n=8):
    """Hot coil seen end-on behind the fan: saturated amber rings on a dimmer amber disc, in n brightness steps."""
    disc(.46, .02, DARK(), parent, (0, .60, 0))
    for r in (.19, .28, .37): annulus(r, .034, .03, COOLWIRE(), parent, (0, .54, 0))
    for j in range(n):
        k = (j + 1) / n; g = empty((0, 0, 0), parent)
        back = own("hookdisc" + str(j), (.06, .015, .002), 1., round(.06 + 1.05 * k ** 1.5, 3), .9, (1, .23, .006))
        hot = own("hookring" + str(j), (.10, .03, .004), 1., round(.12 + 2.3 * k ** 1.5, 3), .9, (1, .33, .02))
        parts = [disc(.45, .02, back, g, (0, .575, 0))] + [annulus(r, .040, .04, hot, g, (0, .535, 0)) for r in (.19, .28, .37)]
        for o in parts: o.visible_shadow = False
        def sc(t, j=j):
            v = clamp(fn(t)); q = -1 if v < .05 else min(n - 1, int(v * n))
            return (1, 1, 1) if q == j else (0, 0, 0)
        bake(g, scale=sc)
