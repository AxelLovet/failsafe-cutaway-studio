"""Scenes of truck-spring-parking-brake, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# FAILSAFE - truck spring parking brake. Uphill is +X, the picture plane is XZ.
SL = .26                                   # slope of the hill in radians
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
OTHER = dict(coat=(.10, .26, .46), pants=(.10, .08, .06), shirt=(.82, .80, .72), skin=(.46, .25, .15), hair=(.015, .012, .012))
CAB_A, CAB_B = (.05, .34, .38), (.30, .42, .17)
CAM_LOC, CAM_AIM, CAM_LENS = (5.6, -4.2, 2.9), (-.6, 0, .7), 36
ALONG_X, ALONG_Y = (0, math.pi / 2, 0), (math.pi / 2, 0, 0)
AIRBLUE = (.50, .80, 1.)


# ---------------------------------------------------------------- materials
def rubber(): return mat("vinyl", (.022, .024, .028), .7)
def cream(): return mat("paint", (.78, .67, .49), .5)
def petrol(): return mat("paint", (.03, .15, .18), .45)
def oak(): return mat("wood", (.40, .20, .08), .5, scale=3)
def walnut(): return mat("wood", (.17, .08, .035), .55, scale=3)
def glow(col=(1, .62, .26), e=3.): return mat("emit", col, emit=e)


# ---------------------------------------------------------------- small geometry and motion helpers
def circ(r, n=60, cx=0., cz=0.):
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def band(r0, r1, a0, a1, n=26):
    """Arc-shaped outline between two radii, counter-clockwise."""
    a = [lerp(a0, a1, i / n) for i in range(n + 1)]
    return [(r1 * math.cos(q), r1 * math.sin(q)) for q in a] + [(r0 * math.cos(q), r0 * math.sin(q)) for q in reversed(a)]

def hp(x, y, z):
    """Hill coordinates to world coordinates."""
    return (x * math.cos(SL) - z * math.sin(SL), y, x * math.sin(SL) + z * math.cos(SL))

def integ(speed):
    """Angle or distance obtained by adding up speed(t)."""
    s = [0.]
    for i in range(960): s.append(s[-1] + speed(i / 96) / 96)
    return lambda t: s[int(round(clamp(t, 0, 9.9) * 96))]

def hoop(r, wire, m, parent, loc, rot):
    e = empty(loc, parent, rot)
    tube([(r * math.cos(2 * math.pi * i / 32), r * math.sin(2 * math.pi * i / 32), 0) for i in range(33)], wire, m, e, 10)
    return e

def hiss(c, v, on, parent=None, n=14, size=.13, seed=0, rate=1.6):
    """Jet of soft white puffs leaving c in direction v while on(t) > 0."""
    rnd = random.Random(seed); ms = [puff_mat((.80, .86, .92), 1.15, .60, seed + i * .7) for i in range(3)]
    for i in range(n):
        j = [rnd.gauss(0, .14) for k in range(3)]; ph = i / n; big = rnd.uniform(.7, 1.3)
        o = ball(1, c, ms[i % 3], parent, n=14); o.visible_shadow = False
        def u(t, ph=ph): return (t * rate + ph) % 1
        def loc(t, u=u, j=j): return tuple(a + (b + d) * u(t) for a, b, d in zip(c, v, j))
        def scl(t, u=u, big=big):
            k = max(.0005, size * big * (.25 + u(t)) * min(1, (1 - u(t)) * 3) * clamp(on(t), 0, 1.6)); return (k, k, k)
        bake(o, loc=loc, scale=scl)


# ---------------------------------------------------------------- the spring brake chamber, always the same object
def coil(parent, loc, h0, h1, ext):
    """Vermilion spring whose wire keeps its thickness while it stretches from h0 to h1."""
    turns = 4; n = turns * 20
    o = spring(.34, h0, turns, SAFE(), .048, parent, loc, ALONG_X)
    o.shape_key_add(name="Basis"); k = o.shape_key_add(name="long")
    for j, v in enumerate(o.data.vertices): k.data[j].co = (v.co[0], v.co[1], v.co[2] + (h1 - h0) * (j // 10) / n)
    bake_keys(o, [ext]); return o

def chamber(ext, parent=None, loc=(0, 0, 0), s=1., air=None, door=None):
    """Round brake chamber along X, cut open to the camera. ext(t) 0..1 pushes the rod out .42 to the right.
    air(t) 0..1 is the blue air in front of the piston; door(t) is the angle of the hinged front half."""
    r = empty(loc, parent); r.scale = (s, s, s); e = lambda t: clamp(ext(t))
    shell, steel, brass, dark = mat("paint", (.07, .25, .29), .38), STEEL(), BRASS(), DARK()
    halves = [(r, ALONG_X, 0., -math.pi / 2)]
    if door:
        d = empty((0, 0, .52), r); bake(d, rot=lambda t: (door(t), 0, 0)); halves.append((d, (0, -math.pi / 2, math.pi), -.52, math.pi / 2))
    for p, rt, dz, a in halves:
        cutaway([(.52, -.52), (.52, .59)], shell, p, (0, 0, dz), rt, .05, 180)
        cutaway([(.466, -.47), (.466, .54)], cream(), p, (0, 0, dz), rt, .01, 180)
        for x in (-.32, .34): cutaway([(.545, x - .02), (.545, x + .02)], shell, p, (0, 0, dz), rt, .03, 180)
        cutaway([(.565, 0), (.565, .07)], steel, p, (0, 0, dz), rt, .05, 180)
        prism(band(.03, .475, a, a + math.pi), .05, shell, p, (-.495, 0, dz), (0, 0, math.pi / 2), .006)
        prism(band(.09, .475, a, a + math.pi), .05, shell, p, (.565, 0, dz), (0, 0, math.pi / 2), .006)
    for sg in (-1, 1):
        box((.13, .09, .05), (.035, .03, sg * .585), steel, r, .01)
        cyl(.028, .13, (.035, .03, sg * .60), brass, r, n=6)
        cyl(.034, .17, (.66, .16, sg * .30), brass, r, ALONG_X, 12); cyl(.06, .04, (.62, .16, sg * .30), steel, r, ALONG_X, 6)
    lathe([(.085, .575), (.15, .575), (.15, .62), (.11, .66), (.085, .66)], brass, r, rot=ALONG_X, n=30)
    cyl(.055, .13, (.42, .20, .53), brass, r, n=20); cyl(.075, .04, (.42, .20, .51), brass, r, n=6)
    tube([(.42, .20, .58), (.42, .30, .72), (.30, .60, .80), (.05, .85, .82)], .035, rubber(), r, 12)
    cyl(.36, .025, (-.468, 0, 0), dark, r, ALONG_X)
    p = empty((0, 0, 0), r); bake(p, loc=lambda t: (.42 * e(t), 0, 0))
    lathe([(.001, .03), (.40, .03), (.445, .04), (.445, .10), (.22, .10), (.20, .108), (.08, .11), (.001, .11)], steel, p, rot=ALONG_X, n=52)
    lathe([(.451, .058), (.451, .082)], rubber(), p, rot=ALONG_X, n=52)
    for i in range(6):
        a = i * math.pi / 3 + .3; cyl(.022, .03, (.105, .30 * math.cos(a), .30 * math.sin(a)), brass, p, ALONG_X, 6)
    cyl(.065, .82, (.50, 0, 0), mat("metal", (.66, .68, .70), .2), p, ALONG_X, 28); cyl(.085, .06, (.86, 0, 0), brass, p, ALONG_X, 6)
    box((.07, .19, .15), (.915, 0, 0), brass, p, .015)
    for sg in (-1, 1): prism(rrect(.20, .15, .06, 5), .035, brass, p, (.99, sg * .075, 0), bevel=.005)
    cyl(.032, .25, (1.0, 0, 0), steel, p, ALONG_Y, 16)
    coil(r, (-.42, 0, 0), .40, .82, e)
    if air:
        body, bead = own("airbody", AIRBLUE, .17, .30, .3), own("airbead", (.72, .90, 1), .75, .45, .2); front = lambda t: .112 + .42 * e(t)
        for i in range(4):
            rr = .44 - .09 * i; o = lathe([(rr, .02 * i), (rr, 1 - .02 * i)], body, r, (.12, 0, 0), ALONG_X, n=36); o.visible_shadow = False
            def scl(t, i=i):
                k = max(.001, smooth((3 - i) / 4, (4 - i) / 4, air(t))); return (k, k, max(.004, .538 - front(t)))
            bake(o, loc=lambda t: (front(t), 0, 0), scale=scl)
        rnd = random.Random(4)
        for i in range(18):
            a, q, h = rnd.uniform(0, 6.28), rnd.uniform(.12, .40), rnd.uniform(.12, .88); o = ball(.024, (.3, 0, 0), bead, r, n=8); o.visible_shadow = False
            bake(o, loc=lambda t, a=a, q=q, h=h, i=i: (lerp(front(t), .54, h), q * math.cos(a + 1.2 * t), q * math.sin(a + 1.2 * t) + .03 * wob(t, i, 2)),
                 scale=lambda t, i=i: (max(.001, clamp(air(t) * 18 - i) * min(1, (.54 - front(t)) * 8)),) * 3)
    return r


# ---------------------------------------------------------------- the sliced wheel: tyre, drum, shoes, S-cam, lever, chamber
def rig(b, spin, parent=None, loc=(0, 0, 0), s=1., air=None, door=None, linkage=True):
    """b(t) 0..1 applies the brake: 0 = shoes clear of the drum, 1 = shoes pressed on it."""
    g = empty(loc, parent); g.scale = (s, s, s); e = lambda t: clamp(b(t))
    steel, brass, dark, iron = STEEL(), BRASS(), DARK(), mat("metal", (.34, .35, .37), .34)
    w = empty((0, 0, 0), g); bake(w, rot=lambda t: (0, spin(t), 0)); n = 120
    tread = [((1.30 if (i // 2) % 2 else 1.235) * math.cos(2 * math.pi * i / n), (1.30 if (i // 2) % 2 else 1.235) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    plate(tread, circ(.99, n), .42, rubber(), w, bevel=0); plate(circ(1.16), circ(1.11), .45, mat("vinyl", (.10, .105, .11), .6), w, bevel=.008)
    plate(circ(1.005), circ(.965), .47, steel, w, bevel=.008); plate(circ(.97), circ(.88), .34, iron, w, bevel=.01)
    for i in range(10):
        a = i * math.pi / 5; cyl(.026, .04, (.925 * math.cos(a), -.185, .925 * math.sin(a)), brass, w, ALONG_Y, 6)
    for i in range(3):
        a = i * 2 * math.pi / 3 + .4; box((.17, .02, .05), (1.06 * math.sin(a), -.215, 1.06 * math.cos(a)), cream(), w, .008, (0, a, 0))
    disc(.27, .08, petrol(), w, (0, .18, 0))
    for i in range(5):
        a = i * 2 * math.pi / 5; box((.13, .06, .68), (.57 * math.sin(a), .18, .57 * math.cos(a)), petrol(), w, .015, (0, a, 0))
    prism(rrect(.28, 1.52, .12), .05, dark, g, (0, .095, 0)); cyl(.17, .42, (0, -.05, 0), steel, g, ALONG_Y, 36)
    cyl(.10, .06, (0, -.28, 0), brass, g, ALONG_Y, 6); disc(.20, .05, dark, g, (0, -.10, 0))
    lining = mat("concrete", (.42, .27, .15), .8, scale=14)
    for sg in (-1, 1):
        px, pz = sg * .10, -.66; h = empty((px, -.05, pz), g); bake(h, rot=lambda t, sg=sg: (0, -sg * .10 * (1 - e(t)), 0))
        mid = math.pi if sg < 0 else 0.; q = math.radians(52)
        for part in ((-q, -.03), (.03, q)): prism(band(.80, .876, mid + part[0], mid + part[1], 16), .22, lining, h, (-px, 0, -pz), bevel=.006)
        prism(band(.765, .80, mid - q - .03, mid + q + .03), .22, steel, h, (-px, 0, -pz), bevel=.004)
        web = [(-.77 * math.cos(lerp(-q, q, i / 20)), .77 * math.sin(lerp(q, -q, i / 20))) for i in range(21)]
        web += [(-(lerp(.10, .243, i / 16) + .37 * math.sin(math.pi * i / 16)), lerp(-.70, .66, i / 16)) for i in range(17)]
        web = web if sg < 0 else [(-x, z) for x, z in reversed(web)]
        prism(web, .06, mat("paint", (.10, .33, .36), .4), h, (-px, 0, -pz), bevel=.006)
        for z in (-.38, -.12, .14, .40): cyl(.022, .09, (sg * .70 - px, 0, z - pz), brass, h, ALONG_Y, 8)
        cyl(.045, .17, (sg * .243 - px, 0, .62 - pz), steel, h, ALONG_Y, 20); cyl(.055, .20, (0, 0, 0), brass, h, ALONG_Y, 20)
    ang = lambda t: math.asin((-.1575 + .315 * e(t)) / .6); c = empty((0, 0, .62), g); bake(c, rot=lambda t: (0, ang(t), 0)); cam = []
    for i in range(72):                         # S shape: steep lobe where the rollers touch, then falling back
        a = i * 5 - 15; k = a % 180 if a % 180 < 165 else a % 180 - 180; k = k + 15
        rr = lerp(.07, .198, k / 30) if k < 30 else lerp(.198, .07, smooth(45, 165, k)); cam.append((rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a))))
    prism(cam, .16, brass, c, (0, -.05, 0), bevel=.006)
    if linkage:
        cyl(.048, .74, (0, -.36, 0), steel, c, ALONG_Y, 20)
        prism([(-.10, -.05), (.10, -.05), (.055, .62), (-.055, .62)], .06, mat("paint", (.80, .60, .32), .4), c, (0, -.65, 0), bevel=.012)
        disc(.13, .09, brass, c, (0, -.65, 0)); cyl(.055, .06, (0, -.71, 0), steel, c, ALONG_Y, 6)
        cyl(.10, .14, (0, -.47, .62), dark, g, ALONG_Y, 24); tube([(0, -.47, .66), (-.18, -.47, .82), (-.40, -.47, .93), (-.62, -.50, .95)], .05, dark, g, 12)
        chamber(b, g, (-.9075, -.65, 1.21), .75, air, door)
    return g


# ---------------------------------------------------------------- dial, house, truck, hill
def dial(val, parent=None, loc=(0, 0, 0), r=.4, yaw=0.):
    g = empty(loc, parent, (0, 0, yaw)); g.scale = (r, r, r); ink = mat("vinyl", (.02, .035, .045), .4)
    plate(circ(1.0), circ(.86), .24, BRASS(), g, bevel=.03); disc(.90, .08, mat("vinyl", (.86, .78, .62), .6), g); disc(.93, .06, DARK(), g, (0, .10, 0))
    ang = lambda v: lerp(-2.1, 2.1, v)
    prism(band(.30, .76, math.pi / 2 - ang(.27), math.pi / 2 - ang(0)), .02, mat("vinyl", (.10, .22, .26), .6), g, (0, -.05, 0), bevel=0)
    for i in range(11):
        a = ang(i / 10); long = .16 if i % 5 == 0 else .10; box((.035, .02, long), (.74 * math.sin(a), -.065, .74 * math.cos(a)), ink, g, 0, (0, a, 0))
    nd = empty((0, -.10, 0), g); bake(nd, rot=lambda t: (0, ang(clamp(val(t))), 0))
    prism([(-.05, -.18), (.05, -.18), (.012, .70), (-.012, .70)], .03, ink, nd, bevel=0); cyl(.09, .07, (0, -.01, 0), BRASS(), nd, ALONG_Y, 24)
    for i in range(6): a = i * math.pi / 3; cyl(.035, .03, (.93 * math.cos(a), -.125, .93 * math.sin(a)), STEEL(), g, ALONG_Y, 6)
    return g

def house(loc, s=1.):
    h = empty(loc, None, (0, 0, .92)); h.scale = (s, s, s); wd = walnut()
    box((1.2, 1.0, 1.6), (0, 0, .10), cream(), h, .02); prism([(-.78, 0), (.78, 0), (0, .66)], 1.24, wd, h, (0, 0, .88)); box((.20, .20, .55), (.32, .1, 1.38), mat("concrete", (.34, .30, .26), .8), h)
    for x in (-.30, .30):
        box((.34, .05, .38), (x, -.50, .52), glow((1, .60, .22), 5.), h, .005); box((.03, .07, .38), (x, -.51, .52), wd, h, 0); box((.42, .10, .05), (x, -.53, .30), wd, h, .005); box((.34, .07, .03), (x, -.51, .52), wd, h, 0)
    box((.24, .05, .52), (0, -.50, .16), petrol(), h, .01); box((.05, .34, .38), (.60, 0, .52), glow((1, .60, .22), 5.), h, .005)
    point((0, -1.0, .6), 45, AMBER, .15, h); return h

def road_wheel(parent, loc, r, spin):
    w = empty(loc, parent); bake(w, rot=lambda t: (0, spin(t), 0)); w.scale = (r, r, r)
    lathe([(.70, -.22), (.93, -.22), (1, -.15), (1, .15), (.93, .22), (.70, .22)], rubber(), w, rot=ALONG_Y, n=40)
    disc(.72, .36, STEEL(), w); disc(.50, .42, petrol(), w); cyl(.16, .56, (0, 0, 0), BRASS(), w, ALONG_Y, 6)
    for i in range(8): a = i * math.pi / 4; cyl(.05, .46, (.36 * math.cos(a), 0, .36 * math.sin(a)), BRASS(), w, ALONG_Y, 6)
    return w

def truck(parent, cab, slide, rock=lambda t: 0., gauge=None, brake=None, cover=None, who=HERO, air=None):
    """Toy semi-truck, nose uphill. slide(t) moves it along the road. brake(t) puts the sliced wheel in; cover(t) is the panel angle."""
    g = empty((0, 0, 0), parent); bake(g, loc=lambda t: (slide(t), 0, 0), rot=lambda t: (0, rock(t), 0))
    c, cr, steel, brass, dark = mat("paint", cab, .38), cream(), STEEL(), BRASS(), DARK(); roll = lambda r: (lambda t: slide(t) / r)
    box((2.45, 1.10, 1.14), (-.725, 0, 1.23), cr, g, .05); box((2.47, 1.12, .10), (-.725, 0, .74), petrol(), g, .015); box((2.47, 1.12, .06), (-.725, 0, 1.77), petrol(), g, .015)
    for i in range(9): box((.045, .03, .92), (-1.86 + i * .284, -.56, 1.26), mat("paint", (.64, .53, .37), .5), g, .01)
    for i in range(3): box((.03, .28, .95), (-1.96, -.34 + i * .34, 1.24), mat("paint", (.64, .53, .37), .5), g, .01)
    box((3.55, .56, .12), (-.12, 0, .55), dark, g, .02); box((.08, 1.0, .10), (-1.95, 0, .50), steel, g, .02)
    for y in (-.40, .40): box((.03, .14, .07), (-2.0, y, .62), glow((1, .55, .12), 2.5), g, .01)
    cyl(.13, .62, (.02, -.30, .42), steel, g, ALONG_X, 28); [cyl(.137, .03, (x, -.30, .42), brass, g, ALONG_X, 28) for x in (-.18, .22)]
    for x, y, r in ((.45, -.50, .34), (.45, .50, .34), (1.38, -.50, .34), (1.38, .50, .34), (-1.15, .62, .42)): road_wheel(g, (x, y, r), r, roll(r))
    # cab, open at the windows so the driver can be seen
    box((1.05, 1.04, .46), (1.24, 0, .76), c, g, .05); box((.06, 1.04, .78), (.745, 0, 1.33), c, g, .02); box((1.05, 1.06, .09), (1.23, 0, 1.73), c, g, .035)
    for y in (-.49, .49):
        box((.06, .06, .74), (1.71, y, 1.34), c, g, .015); box((.05, .05, .74), (.80, y, 1.34), c, g, .015); box((.42, .02, .03), (1.10, y * 1.075, .90), brass, g, .005)
        lathe([(.001, 0), (.10, 0), (.10, .04), (.001, .07)], glow((1, .80, .50), 5.), g, (1.765, y * .74, .74), ALONG_X, n=24); box((.05, .10, .24), (1.80, y * 1.30, 1.36), dark, g, .02); tube([(1.71, y, 1.50), (1.80, y * 1.30, 1.44)], .012, steel, g, 8)
    box((.02, .92, .66), (1.72, 0, 1.33), glassy((.62, .84, .92), .14), g, 0); box((.20, 1.02, .04), (1.80, 0, 1.70), c, g, .012)
    for i in range(5): box((.03, .46, .025), (1.775, 0, .62 + i * .055), steel, g, .006)
    box((.12, 1.12, .13), (1.79, 0, .46), steel, g, .03); cyl(.045, 1.25, (.64, -.44, 1.25), steel, g, n=20); cyl(.06, .55, (.64, -.44, 1.05), brass, g, n=20)
    for i in range(3): ball(.03, (1.60, -.30 + i * .30, 1.80), glow((1, .60, .18), 4.), g, n=10)
    box((.10, .46, .55), (.90, -.05, 1.18), walnut(), g, .03); hoop(.13, .014, dark, g, (1.46, -.05, 1.14), (0, -.9, 0)); box((.22, .95, .10), (1.60, 0, 1.01), walnut(), g, .02)
    f = person((1.12, -.05, .74), parent=g, yaw=1.12, **who); f.root.scale = (.56, .56, .56); sit(f)
    # air line and its gauge
    tube([(.60, -.44, .62), (.30, -.62, .62), (-.30, -.62, .62), (-.72, -.60, .62), (-.80, -.50, .60)], .026, brass, g, 12)
    for x in (.32, -.05, -.45): box((.05, .10, .08), (x, -.59, .63), dark, g, .01)
    if gauge:
        dial(gauge, g, (-.22, -.84, 1.27), .37, .88); tube([(-.22, -.80, 1.27), (-.22, -.70, 1.0), (-.22, -.63, .80), (-.22, -.62, .62)], .026, brass, g, 12)
    if brake: rig(brake, roll(.42), g, (-1.15, -.66, .42), .325, air)
    else: road_wheel(g, (-1.15, -.66, .42), .42, roll(.42))
    if cover:
        h = empty((-1.15, -.56, 1.0), g); bake(h, rot=lambda t: (cover(t), 0, 0)); p = petrol()
        box((.66, .03, .42), (-.17, -.47, -.21), p, h, .012); box((.66, .47, .03), (-.17, -.235, -.015), p, h, .012)
        for x in (-.495, .155): box((.03, .47, .42), (x, -.235, -.21), p, h, .012)
        for x in (-.44, .10): [cyl(.018, .02, (x, -.49, z), brass, h, ALONG_Y, 6) for z in (-.06, -.36)]
        box((.18, .03, .03), (-.17, -.50, -.21), brass, h, .008); disc(.315, .03, steel, h, (0, -.20, -.58)); disc(.15, .05, p, h, (0, -.21, -.58)); cyl(.05, .05, (0, -.245, -.58), brass, h, ALONG_Y, 6)
    return g, f

def hill(day=False):
    """Steep road with rail, lamps, trees and the small house at the bottom."""
    if day: world((.42, .52, .58), .85, (.10, .30, .50))
    else: world((.36, .25, .17), .70, (.03, .15, .21))
    h = empty((0, 0, 0), None, (0, -SL, 0)); grass = mat("concrete", (.13, .20, .10) if day else (.055, .125, .095), .9, scale=1.5); tar = mat("concrete", (.15, .16, .17), .8, scale=5)
    box((70, 70, .3), (0, 0, -.16), grass, h, 0); box((26, 3.6, .03), (7.0, 0, -.012), tar, h, 0); box((1.9, 40, .03), (-6.2, 0, -.010), tar, h, 0)
    for i in range(14): box((.62, .07, .01), (-4.6 + i * 1.15, 1.10, .008), cream(), h, 0)
    for y in (-1.66, 1.66): box((24, .06, .01), (7.0, y, .008), cream(), h, 0)
    for i in range(11): box((.08, .08, .62), (-4.6 + i * 1.1, 2.05, .28), walnut(), h, .01)
    for z in (.32, .50): box((11.4, .04, .10), (.7, 1.99, z), STEEL(), h, .015)
    rnd = random.Random(8); leaf = mat("vinyl", (.07, .20, .13), .8)
    for x, y in ((-9.6, 3.6), (-10.5, -1.6), (-5.0, 5.0), (-2.5, 6.0), (.8, 5.2), (3.6, 6.6), (-12, 6.5), (6.2, 5.0), (-3.8, 3.4), (1.8, 8.5)):
        q = hp(x, y, 0); s = rnd.uniform(.9, 1.4); cyl(.09 * s, .8 * s, (q[0], q[1], q[2] + .25 * s), walnut(), n=12)
        for i in range(3): lathe([(.60 * s - i * .14 * s, 0), (.001, .85 * s)], leaf, None, (q[0], q[1], q[2] + (.50 + i * .42) * s), n=18)
    for i in range(16): ball(rnd.uniform(.06, .16), (rnd.uniform(-5, 5), rnd.choice((-1, 1)) * rnd.uniform(2.3, 3.4), .03), mat("concrete", (.28, .27, .25), .9), h, (1.3, 1, .7), n=10)
    for x, y, r in ((-34, 30, 13), (-16, 40, 15), (6, 42, 17), (-44, 8, 12), (26, 38, 18)): ball(r, (x, y, -8), mat("vinyl", (.09, .19, .22) if not day else (.18, .33, .36), .9), None, (1.4, 1, .8))
    for x in (-3.4, .7):
        q = hp(x, 2.35, 0); tube([(q[0], q[1], q[2] - .2), (q[0], q[1], q[2] + 3.0), (q[0], q[1] - .25, q[2] + 3.3), (q[0], q[1] - .75, q[2] + 3.32)], .045, DARK(), None, 12)
        lathe([(.22, 0), (.10, .14), (.04, .18)], petrol(), None, (q[0], q[1] - .75, q[2] + 3.20), n=20); ball(.11, (q[0], q[1] - .75, q[2] + 3.18), glow((1, .66, .30), 9.), n=14); point((q[0], q[1] - .8, q[2] + 3.0), 40 if day else 170, AMBER, .15)
    house(hp(-8.2, 1.2, 0), 1.25); return h

def hill_lights(e=1.):
    area((4.6, -6.2, 5.6), (0, 0, .9), 1150 * e, (1, .84, .66), 2.4); area((-5.2, -5.0, 3.4), (-.6, 0, .7), 560 * e, (.50, .74, 1), 2.6)
    area((-2.2, 4.2, 4.6), (-.4, 0, 1.0), 620 * e, (1, .66, .36), 2.0); area((-5.0, -3.5, 4.5), (-8, 1.2, -1.5), 420 * e, (1, .78, .55), 2.4)


# ---------------------------------------------------------------- interiors and backgrounds
def street(y, z, sky=(.30, .55, .78), e=.9, wall=(.42, .35, .27)):
    """Toy street behind an opening: sky, a row of houses with lit windows, kerb."""
    box((26, .1, 16), (0, y + 3, z + 5), mat("emit", sky, emit=e), None, 0); rnd = random.Random(6); x = -5.6
    for i in range(7):
        w, h = rnd.uniform(1.3, 1.9), rnd.uniform(2.2, 4.4); m = mat("paint", tuple(c * rnd.uniform(.7, 1.25) for c in wall), .7); box((w, 1.0, h), (x + w / 2, y + 1, z + h / 2), m, None, .03); prism([(-w / 2 - .1, 0), (w / 2 + .1, 0), (0, .55)], 1.1, petrol(), None, (x + w / 2, y + 1, z + h))
        for k in range(int(h / .8)):
            for sg in (-1, 1): box((.30, .06, .40), (x + w / 2 + sg * w * .24, y + .49, z + .62 + k * .78), glow((1, .74, .42), 1.8), None, .01)
        x += w + .12
    box((18, 1.1, .12), (0, y - .1, z + .05), mat("concrete", (.42, .40, .36), .85), None, .02)

def underbody(wall=None):
    """Truck chassis over the chamber: rails, axle, bracket, pipes, tyre behind."""
    dark, steel, brass = DARK(), STEEL(), BRASS(); rail = mat("paint", (.11, .19, .21), .5)
    for z in (1.42, 1.02): box((8, .42, .06), (0, .95, z), rail, None, .01)
    box((8, .07, .38), (0, .95, 1.22), rail, None, 0)
    for i in range(11): cyl(.035, .05, (-2.5 + i * .5, .90, 1.22), brass, None, ALONG_Y, 6)
    box((.52, .10, 1.10), (0, .64, .62), rail, None, .02); [cyl(.045, .05, (x, .57, .96), brass, None, ALONG_Y, 6) for x in (-.16, .16)]
    for x in (-.16, .16): box((.05, .10, .40), (x, .60, .30), steel, None, .01)
    cyl(.19, 7, (0, 1.65, .05), dark, None, ALONG_X, 32); [cyl(.23, .10, (x, 1.65, .05), steel, None, ALONG_X, 32) for x in (-1.0, 1.0)]
    for i, m in enumerate((brass, steel, rubber())): tube([(-3.5, .70 + i * .06, .80 - i * .10), (-1.2, .70 + i * .06, .80 - i * .10), (-.75, .80, .55 - i * .12), (-.70, 1.5, .30 - i * .12)], .03, m, None, 10)
    for i in range(6): box((1.5, .28, .045), (1.5, 1.35, -.32 + i * .055), steel, None, .01)
    w = empty((-1.75, 1.8, -.10)); w.scale = (.95, .95, .95); lathe([(.60, -.25), (.93, -.25), (1, -.17), (1, .17), (.93, .25), (.60, .25)], rubber(), w, rot=ALONG_Y); disc(.62, .40, steel, w); cyl(.16, .52, (0, 0, 0), brass, w, ALONG_Y, 6)
    if wall: stage((.17, .18, .18), wall, 3.2, -1.1, "concrete")

def cab_room(parent, col, lining):
    """Cab sliced like a doll's house: a thick ring of bodywork, back wall with window, seat, dashboard, wheel."""
    c, trim, brass, dark, wd = mat("paint", col, .38), mat("paint", lining, .6), BRASS(), DARK(), walnut(); at = (-.02, .10, 2.15)
    plate(rrect(2.16, 1.95, .26), rrect(2.0, 1.80, .20), 1.30, c, parent, at, .015); plate(rrect(2.10, 1.89, .24), rrect(2.03, 1.83, .21), .03, brass, parent, (-.02, -.56, 2.15), .005)
    win = [(x + .16, z + .28) for x, z in rrect(1.05, .66, .14)]; plate(rrect(2.02, 1.82, .20), win, .06, trim, parent, (-.02, .72, 2.15), .01)
    plate([(x * 1.0, z) for x, z in rrect(1.13, .74, .17)], rrect(1.03, .64, .13), .05, wd, parent, (.14, .68, 2.43), .01); box((1.05, .02, .66), (.14, .73, 2.43), glassy((.62, .84, .92), .10), parent, 0)
    for i in range(7): box((.02, .02, .52), (-.86 + i * .28, .68, 1.56), wd, parent, .004)
    box((1.96, 1.2, .03), (-.02, .10, 1.262), mat("vinyl", (.10, .13, .14), .7), parent, .005); [box((.03, 1.1, .015), (-.8 + i * .2, .10, 1.283), dark, parent, 0) for i in range(9)]
    cloth = mat("vinyl", (.12, .33, .36), .8); box((.56, .60, .15), (-.44, .02, 1.57), cloth, parent, .05); box((.15, .60, .82), (-.76, .02, 1.98), cloth, parent, .06); box((.12, .38, .20), (-.79, .02, 2.50), cloth, parent, .05); cyl(.10, .24, (-.44, .02, 1.38), STEEL(), parent, n=24); box((.46, .46, .04), (-.44, .02, 1.29), dark, parent, .01)
    prism([(.50, 1.95), (.60, 1.88), (.97, 1.80), (.97, 2.28), (.66, 2.24), (.52, 2.12)], .95, wd, parent, (0, .22, 0), bevel=.02); box((.40, .97, .03), (.80, .22, 2.29), trim, parent, .01)
    for i in range(3): cyl(.035, .03, (.70 + i * .10, -.27, 2.10), brass, parent, ALONG_Y, 16)
    box((.03, .9, .60), (.965, .12, 2.62), mat("emit", (.50, .72, .86), emit=1.1), parent, .01); box((.05, .04, .62), (.95, .12, 2.62), c, parent, .01)
    hoop(.20, .022, dark, parent, (.13, .14, 2.10), (0, -1.0, 0)); tube([(.13, .14, 2.10), (.36, .14, 1.96), (.56, .14, 1.92)], .028, STEEL(), parent, 10); ball(.05, (.13, .14, 2.10), brass, parent, n=14)
    ball(.05, (-.1, .1, 3.02), glow((1, .80, .52), 6.), parent, (1.6, 1, .5)); return c


# ================================================================ SHOTS
def shot_hook(D, E):
    h = hill_v2(); hill_lights_v2(); c, k = E["creak"], E["leak"]; cam, aim, lens = open_cam_v2()
    slide = lambda t: -.07 * smooth(.20, .55, t) - .19 * smooth(c, c + .35, t) + ring(t - c - .35, .035, 3, 4) - .14 * smooth(k, k + .5, t)
    rock = lambda t: ring(t - .3, .012, 3, 4) + ring(t - c, .030, 2.4, 3) + ring(t - k, .022, 2.6, 3)
    val = lambda t: .86 - .22 * smooth(0, 1.1, t) - .24 * smooth(c, c + .8, t) - .22 * smooth(k - .1, D, t) + .012 * wob(t, 3, 9)
    g, f = truck_v2(h, CAB_A, slide, rock, val, lambda t: 0., lambda t: 0.)
    f.arms(lambda t: (-1.25 - .18 * smooth(c, c + .2, t), .10)); f.blink([.7, 2.2], lambda t: 1 + .22 * smooth(c, c + .15, t)); f.brow(lambda t: (.035 * smooth(c, c + .2, t), .30 * smooth(.3, c, t)))
    bake(f.head, rot=lambda t: (.05, 0, -.10 - .50 * smooth(c + .1, c + .5, t) + .35 * smooth(k, k + .3, t)))
    hiss((.10, -.66, .60), (.25, -.85, .30), lambda t: .85 + .25 * smooth(c, c + .1, t), g, 16, .17, 2, 1.7)
    hiss((-.45, -.66, .60), (-.10, -.80, .30), lambda t: smooth(k - .05, k + .10, t) * 1.2, g, 14, .20, 9, 1.9)
    dust((.5, -1.2, 1.3), (2.4, 1.5, 1.2), 30, col=(1, .75, .45), size=.010)
    # little stones roll away downhill when the truck_v2 shifts
    for i in range(10):
        x0, y0, v = -1.7 + .13 * i, -1.05 - .07 * (i % 3), .8 + .13 * i; o = ball(.034 + .007 * (i % 3), (x0, y0, .03), mat("concrete", (.34, .32, .29), .9), h, n=8)
        bake(o, loc=lambda t, x0=x0, y0=y0, v=v: (x0 - v * max(0, t - c) ** 1.3, y0, .03 + .05 * abs(math.sin(9 * max(0, t - c))) * math.exp(-1.2 * max(0, t - c))), rot=lambda t, v=v: (0, -12 * v * max(0, t - c), 0))
    camera(push(cam, (3.70, -8.0, 1.97)), push(aim, (-.88, 0, .48)), lens, 5.6, lambda t: (.4, -.4, 1.1), .002, 1, lambda t: .010 * math.exp(-5 * (t - c)) if t > c else 0)

def shot_pedal(D, E):
    world((.30, .30, .28), .65, (.18, .34, .42)); s, m = E["stomp"], E["empty"]; s2, s3 = m + .38, m + 1.40
    stage((.20, .20, .20), (.38, .46, .47), 3.4, -1.07, "concrete"); street(1.9, -1.0, (.46, .66, .80), .9)
    cab_room(None, CAB_A, (.74, .62, .44)); f = sit(person((-.42, 0, 1.27), yaw=math.pi / 2 - .12, **HERO))
    down = lambda t: smooth(s - .09, s + .03, t) - smooth(s + .75, s + 1.0, t) + smooth(s2 - .09, s2 + .03, t) - smooth(s2 + .45, s2 + .65, t) + smooth(s3 - .09, s3 + .03, t)
    lift = lambda t: clamp(.5 + .5 * smooth(0, .2, t) - smooth(s - .12, s, t) + smooth(s + .95, s + 1.35, t) - smooth(s2 - .12, s2, t) + smooth(s2 + .55, s2 + .80, t) - smooth(s3 - .12, s3, t))
    leg = empty((-.12, 0, .5), f.root); bake(leg, rot=lambda t: (lerp(.02, .25, down(t)) - .42 * lift(t), 0, 0))
    for o in list(f.root.children):
        if o.type == "MESH" and o.location[0] < -.1:
            low = o.location[1] < -.2; o.parent = leg; o.location = (0, o.location[1], o.location[2] - .5)
            if low: o.scale = tuple(q * 1.32 for q in o.scale)
    ped = empty((-.15, -.12, 1.39)); bake(ped, rot=lambda t: (0, -math.radians(lerp(50, 28, clamp(down(t)))), 0))
    box((.44, .24, .035), (.22, 0, -.02), STEEL(), ped, .01); [box((.025, .22, .02), (.10 + i * .06, 0, .005), rubber(), ped, .004) for i in range(6)]; cyl(.035, .30, (0, 0, -.02), BRASS(), ped, ALONG_Y, 18)
    box((.30, .34, .11), (-.12, -.14, 1.325), DARK(), None, .015); cyl(.06, .16, (.10, -.34, 1.36), BRASS(), None, ALONG_Y, 20)
    f.arms(lambda t: (-1.25 - .10 * down(t), .04)); bake(f.body, rot=lambda t: (.05 + .10 * down(t) - .05 * lift(t), 0, 0)); bake(f.head, rot=lambda t: (.12 + .22 * smooth(s2, s2 + .3, t), 0, -.25 - .15 * down(t)))
    f.blink([1.3, 2.9], lambda t: 1 + .2 * smooth(m, m + .3, t)); f.brow(lambda t: (.03 * smooth(m, m + .3, t), .32 * smooth(s + .3, m, t)))
    path = [(.10, -.42, 1.36), (.45, -.72, 1.37), (.80, -.80, 1.22), (.62, -.85, 1.09), (0, -.85, 1.09), (-.42, -.80, 1.10), (-.42, -.38, 1.02)]
    tube(path, .062, glassy((.70, .90, 1), .26, .08), None, 18); pale = own("pipeair", (.72, .90, 1), .85, .7, .2)
    for q in (0, 1, 3, 4, 5): cyl(.078, .05, path[q], BRASS(), None, ALONG_X if q in (3, 4) else (0, .8, 0), 20)
    for i in range(4): flow(path, lambda t, i=i: 1 - smooth(lerp(.35, m - .35, i / 3), lerp(.75, m, i / 3), t), pale, 9, .42 + .05 * i, .036 - .003 * i, .012, i)
    turn = integ(lambda t: -2.6); rig(lambda t: 0., turn, None, (0, 0, -.12), .72, None, lambda t: 0.)
    box((3.6, .22, .10), (0, .55, 1.10), DARK(), None, .02); cyl(.12, 1.6, (0, .95, -.12), DARK(), None, ALONG_Y, 24)
    three_lights((0, 0, 2.0), 1.7); area((-1.6, -4.2, .8), (0, 0, -.1), 230, (1, .86, .68), 1.4); area((2.4, -3.4, -.1), (0, 0, .1), 110, (.55, .78, 1), 1.4); area((0, -.2, 5.5), (0, 3.2, 1.0), 260, (.9, .95, 1), 2.5); point((-.1, -.1, 2.92), 16, AMBER, .12)
    dust((0, -.8, 1.4), (1.1, .4, 1.3), 24); k = lambda t: smooth(m - .55, D - .35, t)
    camera(lambda t: vlerp((1.25 - .25 * t, -3.85, 2.25), (.65, -5.0, .55), k(t)), lambda t: vlerp((-.05, 0, 1.93), (.02, 0, .30), k(t)), 45, 4, lambda t: vlerp((.1, -.1, 1.7), (0, -.2, .1), k(t)), .004, 3, lambda t: .012 * (math.exp(-9 * (t - s)) if t > s else 0) + .012 * (math.exp(-9 * (t - s2)) if t > s2 else 0))

def shot_reveal(D, E):
    world((.05, .12, .14), .75, (.10, .24, .28)); underbody((.09, .25, .29)); o, tr = E["open"], E["tremble"]
    ext = lambda t: .012 + .010 * math.sin(t * 34) * (.25 * smooth(o + .9, o + 1.2, t) + smooth(tr - .05, tr + .1, t)) + .05 * smooth(tr, tr + .5, t)
    swing = lambda t: -2.62 * smooth(o, o + 1.05, t) + ring(t - o - 1.05, .10, 2, 4) + .03 * math.sin(40 * t) * (1 - smooth(o - .05, o, t))
    chamber(ext, None, (0, 0, 0), 1., lambda t: .9, swing)
    for i in range(3): box((.16, .05, .10), (-.32 + i * .32, .03, .56), BRASS(), None, .012)
    # rod end meets the lever
    lv = empty((1.0, 0, -.72)); prism([(-.12, -.06), (.12, -.06), (.06, .78), (-.06, .78)], .07, mat("paint", (.80, .60, .32), .4), lv, bevel=.012); disc(.15, .10, BRASS(), lv); cyl(.06, 2.4, (0, 1.1, 0), STEEL(), lv, ALONG_Y, 20)
    bake(lv, rot=lambda t: (0, .56 * clamp(ext(t)), 0))
    three_lights((0, 0, .1), 1.6); area((-2.2, -1.4, 3.6), (0, 3.2, .9), 260, (1, .74, .46), 1.6); area((2.6, 0, 2.6), (.6, 3.2, 0), 150, (.45, .78, .95), 1.6)
    l = point((-.15, -.80, .15), 0, (1, .60, .34), .12); bake_energy(l, lambda t: 16 * smooth(o + .35, o + 1.1, t) + 5 * smooth(tr, tr + .2, t) * (1 + .4 * math.sin(t * 34)))
    dust((0, -.6, .2), (1.0, .4, .9), 34, col=(1, .78, .5), size=.005); hiss((.45, -.10, -.55), (.15, -.2, -.30), lambda t: smooth(o, o + .1, t) * (1 - smooth(o + .5, o + .9, t)), None, 8, .09, 4, 1.5)
    camera(push((-1.55, -4.55, -.55), (-.35, -2.95, .34), 0, tr + .3), push((.12, 0, .22), (.07, 0, .02), 0, tr + .3), 45, 3.2, lambda t: (0, -.25, 0), .005, 5, lambda t: .006 * smooth(tr, tr + .1, t))

def shot_hold(D, E):
    world((.24, .17, .11), .7, (.30, .24, .17)); fl, st, fi = E["flip"], E["strain"], E["fill"]
    stage((.30, .16, .07), (.45, .28, .15), 1.0, -1.30); wd, dk, brass = oak(), walnut(), BRASS()
    for i in range(12): box((.40, .05, 6), (-2.4 + i * .42, .88, 1.2), wd if i % 2 else mat("wood", (.33, .16, .065), .5, scale=3), None, .012)
    box((5, .75, .10), (0, .45, -.93), dk, None, .02); [box((.12, .5, .40), (x, .45, -1.12), dk, None, .02) for x in (-1.2, 1.6)]
    for x in (-.30, .36): prism([(-.16, -.88), (.16, -.88), (.10, -.50), (-.10, -.50)], .55, DARK(), None, (x, .10, 0), bevel=.012)
    # tools hanging on the workshop wall
    for i, x in enumerate((-.92, -.76, -.60)): box((.05, .03, .55 - i * .08), (x, .82, 1.50), STEEL(), None, .01); disc(.065, .035, STEEL(), None, (x, .82, 1.78 - i * .04)); cyl(.018, .06, (x, .82, 1.82), brass, None, ALONG_Y, 8)
    box((.80, .26, .05), (-.82, .72, .98), dk, None, .01); [cyl(.075, .20, (-1.08 + i * .20, .70, 1.10), mat("paint", c, .4), n=20) for i, c in enumerate(((.05, .30, .33), (.75, .63, .42), (.30, .40, .16)))]
    # empty chamber: the spring alone pushes the rod out. Only the incoming air drives the piston back.
    alone = lambda t: 1 - smooth(fi - .05, fi + .05, t)
    out = lambda t: .20 + .14 * smooth(0, fl, t) + .44 * smooth(fl, st, t) + .14 * smooth(st, fi - .15, t) + (.010 + .008 * smooth(st - .1, st + .1, t)) * math.sin(36 * t) * alone(t)
    ext = lambda t: lerp(out(t), .02, smooth(fi + .02, fi + .82, t))
    air = lambda t: smooth(fi - .06, fi + .26, t); chamber(ext, None, (0, 0, 0), 1., air)
    hose = [(1.6, .74, .30), (1.1, .72, .72), (.70, .55, .82), (.44, .28, .66)]; tube(hose, .055, glassy((.70, .90, 1), .28, .05)); flow(hose, lambda t: smooth(fi - .22, fi, t), own("pipeair", (.72, .90, 1), .85, .7, .2), 14, 1.6, .034, .01, 2)
    # toy arrow block: right while the spring pushes, left once the air pushes
    ar = empty((.02, -.05, .82)); bake(ar, loc=lambda t: (-.06 + .22 * smooth(fl, st, t) + ring(t - fl, .05, 2.5, 3) + .015 * math.sin(30 * t) * alone(t) - .24 * smooth(fi + .1, fi + .8, t), -.05, .82), rot=lambda t: (0, 0, math.pi * smooth(fi, fi + .38, t)))
    prism([(-.34, -.06), (.06, -.06), (.06, -.14), (.36, 0), (.06, .14), (.06, .06), (-.34, .06)], .14, mat("paint", (.88, .62, .24), .45), ar, bevel=.02); cyl(.03, .24, (0, 0, -.14), brass, ar, n=16); box((.60, .12, .03), (.05, -.02, .60), dk, None, .01)
    # inset: the wheel in a round brass window on the wall
    ix, iz = .42, 1.60; plate(circ(.70), circ(.62), .85, brass, None, (ix, .12, iz)); plate(circ(.735), circ(.60), .05, STEEL(), None, (ix, -.31, iz)); [cyl(.02, .04, (ix + .672 * math.cos(i * .7854), -.345, iz + .672 * math.sin(i * .7854)), brass, None, ALONG_Y, 6) for i in range(8)]
    disc(.63, .03, mat("emit", (.38, .62, .80), emit=.95), None, (ix, .46, iz)); a = math.asin(.30 / .62); prism([(.62 * math.cos(q), .62 * math.sin(q)) for q in [lerp(-math.pi + a, -a, i / 20) for i in range(21)]], .10, mat("concrete", (.19, .20, .21), .8), None, (ix, .38, iz), bevel=0)
    go = integ(lambda t: .8 * (1 - smooth(fl, st - .1, t)) + 1.25 * smooth(fi + .30, fi + .70, t)); rig(lambda t: smooth(.34, .74, ext(t)), lambda t: 6.0 * go(t), None, (ix, .02, iz + .07), .345, linkage=False); cyl(.05, .40, (ix, .25, iz + .07), DARK(), None, ALONG_Y, 16)
    for i in range(6):
        o = box((.13, .02, .035), (ix, .32, iz - .47), cream(), None, .004)
        def px(t, i=i): return ((i * .16 - 2.4 * go(t)) % .96) - .48
        bake(o, loc=lambda t, px=px: (ix + px(t) * .8, .32, iz - .46), scale=lambda t, px=px: (max(.001, clamp((.46 - abs(px(t))) * 9)),) * 3)
        if i % 2 == 0:
            o = box((.05, .02, .42), (ix, .40, iz), petrol(), None, .004); bake(o, loc=lambda t, px=px: (ix + px(t) * 1.1, .41, iz - .06), scale=lambda t, px=px: (max(.001, clamp((.46 - abs(px(t))) * 9)),) * 3)
    three_lights((.2, 0, .5), 2.0); area((-1.8, -2.6, 4.0), (.1, .9, 1.2), 230, (1, .80, .55), 1.8); area((1.2, -2.4, 1.8), (ix, 0, iz), 60, (1, .95, .88), .8); l = point((.50, -.70, .05), 0, (.50, .80, 1), .12); bake_energy(l, lambda t: 14 * air(t))
    dust((.2, -.7, .6), (1.0, .3, 1.2), 22, col=(1, .8, .5)); camera(push((-.55, -5.0, .62), (.75, -4.75, .40)), push((.36, 0, .33), (.40, 0, .33)), 45, 5.0, lambda t: (.2, -.2, .3), .004, 7, lambda t: .006 * smooth(st, st + .2, t) * (1 - smooth(fi, fi + .2, t)))

def shot_free(D, E):
    world((.42, .54, .62), .85, (.22, .42, .60)); underbody(); street(4.2, -1.1, (.40, .66, .90), 1.1, (.50, .42, .32)); box((22, 12, .2), (0, 1, -1.2), mat("concrete", (.26, .26, .26), .85, scale=4), None, 0)
    dr, re, sh = E["drain"], E["release"], E["shove"]
    ext = lambda t: .015 + .05 * smooth(dr + .3, re, t) + .010 * math.sin(36 * t) * smooth(dr + .4, re, t) * (1 - smooth(re, re + .1, t)) + .935 * smooth(re - .02, sh + .04, t) - abs(ring(t - sh - .04, .06, 3, 7))
    air = lambda t: 1 - smooth(dr, re + .10, t); chamber(ext, None, (0, 0, 0), 1., air)
    blow = lambda t: 1.5 * smooth(dr - .05, dr + .06, t) * (1 - .55 * smooth(.7, re, t)) * (1 - smooth(re + .4, sh + .2, t))
    cyl(.045, .16, (.42, -.12, .56), BRASS(), None, (.25, 0, 0), 18); hiss((.42, -.16, .66), (.42, -.45, 1.05), blow, None, 20, .19, 3, 2.0); hiss((.42, -.16, .64), (-.10, -.25, .80), blow, None, 10, .13, 8, 2.4)
    flow([(.32, -.10, -.25), (.38, -.12, .10), (.42, -.13, .45), (.42, -.16, .75)], blow, own("airbead", (.72, .90, 1), .75, .45, .2), 22, 1.8, .024, .05, 5)
    lv = empty((1.21, 0, -.75)); prism([(-.13, -.06), (.13, -.06), (.06, .81), (-.06, .81)], .07, mat("paint", (.80, .60, .32), .4), lv, bevel=.012); disc(.16, .11, BRASS(), lv); cyl(.065, 2.6, (0, 1.2, 0), STEEL(), lv, ALONG_Y, 20); cyl(.07, .06, (0, -.08, 0), STEEL(), lv, ALONG_Y, 6)
    bake(lv, rot=lambda t: (0, math.asin((-.21 + .42 * clamp(ext(t))) / .75), 0))
    three_lights((.3, 0, .1), 1.9); area((3.2, -2.0, 3.0), (.4, 0, .1), 150, (1, .92, .80), 1.2); area((0, -1, 5), (0, 4.4, 1), 480, (1, .92, .80), 3); l = point((-.20, -.85, .10), 0, (1, .52, .28), .12); bake_energy(l, lambda t: 5 + 16 * smooth(re, sh, t))
    sparks((1.42, -.1, 0), sh, sh + .12, 14, (1, .75, .40), (.6, -.5, .5), 1.4, .5, 3, size=.005); dust((.3, -.6, .1), (1.0, .3, .8), 22, col=(1, .95, .85))
    camera(lambda t: vlerp(vlerp((2.55, -2.75, .95), (2.15, -2.85, .55), smooth(0, re, t)), (2.35, -3.35, .30), smooth(re, D, t)), lambda t: vlerp((.22, 0, .16), (.50, 0, -.02), smooth(re - .1, D, t)), 45, 3.2, lambda t: (.3, -.25, .05), .005, 9, lambda t: .035 * math.exp(-8 * (t - sh)) if t > sh else 0)

def shot_drum(D, E):
    world((.34, .30, .24), .7, (.32, .34, .33)); sw, tw, bi = E["swing"], E["twist"], E["bite"]; stage((.24, .25, .25), (.70, .60, .44), 1.7, -1.31, "concrete")
    grout = mat("paint", (.50, .42, .31), .7)
    for i in range(15): box((8, .03, .022), (0, 1.595, -1.2 + i * .34), grout, None, 0)
    for i in range(17): box((.022, .03, 4.8), (-2.9 + i * .36, 1.595, 1.1), grout, None, 0)
    box((8, .06, .85), (0, 1.57, -.90), petrol(), None, .01); box((8, .09, .06), (0, 1.55, -.46), BRASS(), None, .01)
    for z, m in ((2.10, BRASS()), (1.92, STEEL())): tube([(-3, 1.45, z), (1.35, 1.45, z), (1.50, 1.45, z - .15), (1.52, 1.45, -1.2)], .045, m, None, 12)
    prism([(-.42, -1.31), (.42, -1.31), (.20, -.30), (-.20, -.30)], .22, petrol(), None, (0, .95, 0), bevel=.02); cyl(.15, 1.0, (0, .70, 0), DARK(), None, ALONG_Y, 28); cyl(.24, .12, (0, .84, 0), BRASS(), None, ALONG_Y, 28)
    box((.55, .40, .32), (1.55, .85, -1.15), oak(), None, .02); [cyl(.05, .30, (1.42 + i * .13, .85, -.90), STEEL(), n=12) for i in range(3)]
    b = lambda t: .26 * smooth(sw, tw, t) + .56 * smooth(tw - .05, bi - .25, t) + .18 * smooth(bi - .30, bi, t) - abs(ring(t - bi, .025, 5, 8))
    turn = integ(lambda t: 4.6 * (1 - .15 * smooth(tw, bi - .3, t)) * (1 - smooth(bi - .22, bi + .16, t))); rig2(b, lambda t: turn(t) + ring(t - bi - .16, .035, 3, 5))
    # hanger of the chamber and its hose, both reaching back to the wall
    box((.36, .46, .12), (-1.36, -.42, 1.56), DARK(), None, .02); box((.14, 2.2, .14), (-1.36, .55, 1.66), DARK(), None, .02)
    tube([(-1.10, -.02, 1.72), (-1.10, .30, 1.74), (-1.08, .90, 1.84), (-1.05, 1.45, 1.92)], .033, rubber(), None, 12)
    for sg in (-1, 1): sparks((sg * .86, -.22, .18), bi - .12, bi + .22, 16, (1, .70, .30), (sg * .3, -.8, .4), 1.3, .4, 4 + sg, size=.006)
    three_lights((0, 0, .4), 2.4, 1.5); area((-2.4, -3.6, 2.2), (-1.1, -.80, .95), 90, (1, .82, .66), 1); area((1.8, -2.6, 3.8), (0, 1.7, .6), 240, (1, .90, .74), 2)
    area((.7, -2.6, 1.3), (0, -.1, .56), 45, (1, .90, .74), .6); l = point((-1.2, -1.60, 1.0), 0, (1, .42, .20), .12); bake_energy(l, lambda t: 5 + 12 * smooth(tw, bi, t))
    dust((0, -1, .3), (1.3, .3, 1.3), 24)
    # lever first, then close on the turning cam, then back to the whole wheel for the bite
    k1, k2 = (lambda t: smooth(.10, tw + .35, t)), (lambda t: smooth(tw + .45, bi + .02, t))
    camera(lambda t: vlerp(vlerp((-.80, -4.0, 1.25), (.22, -3.75, .82), k1(t)), (.42, -5.95 + .35 * smooth(bi, D, t), .45), k2(t)), lambda t: vlerp(vlerp((-.36, -.5, .74), (-.06, -.3, .50), k1(t)), (-.08, 0, -.02), k2(t)), 45, 4.5,
           lambda t: vlerp((-.1, -.6, .8), (0, -.25, .45), k1(t)), .005, 11, lambda t: .022 * math.exp(-7 * (t - bi)) if t > bi else 0)

def shot_piping(D, E):
    h = hill_v2(True); hill_lights_v2(.95); le, au = E["leak"], E["auto"]; hit = au + .22
    slide = lambda t: .16 - .16 * smooth(0, hit + .05, t) + ring(t - hit, .022, 3, 5)
    b = lambda t: .02 + .02 * math.sin(38 * t) * smooth(le, au, t) * (1 - smooth(au, au + .1, t)) + .97 * smooth(au, hit, t) - abs(ring(t - hit, .05, 4, 6))
    g, f = truck_v2(h, CAB_A, slide, lambda t: ring(t - hit, .022, 2.4, 3.2), brake=b, air=lambda t: 1 - smooth(le - .1, au + .1, t))
    f.arms(lambda t: (-.35 - 1.9 * smooth(hit + .1, hit + .45, t), .35 + .45 * smooth(hit + .1, hit + .45, t)))
    # big gauge on the trailer side straight above the brake it belongs to
    val = lambda t: .66 - .06 * smooth(0, le, t) - .46 * smooth(le, au + .08, t) + ring(t - au - .08, .035, 3, 4) - .05 * smooth(1.4, D, t) + .006 * wob(t, 3, 8)
    dial(val, g, (-1.30, -.80, 1.42), .28, -.08); cyl(.10, .24, (-1.30, -.66, 1.42), STEEL(), g, ALONG_Y, 24)
    tube([(-1.24, -.70, 1.36), (-1.02, -.69, 1.14), (-.78, -.67, .96), (-.68, -.64, .80), (-.66, -.61, .62)], .020, BRASS(), g, 12)
    for p in ((-.90, -.68, 1.05), (-.67, -.62, .70)): box((.06, .10, .05), (p[0], p[1] + .03, p[2]), DARK(), g, .008)
    hiss((-.66, -.65, .70), (.06, -.30, .55), lambda t: 1.1 * smooth(.02, .12, t) * (1 - .45 * smooth(1.8, D, t)), g, 16, .095, 6, 1.8)
    q = hp_v2(-1.45, -1.0, .72); area((q[0] - .7, q[1] - 2.2, q[2] + .6), q, 42, (1, .86, .70), .7); l = point((q[0], q[1] - .45, q[2] + .05), 0, (1, .45, .22), .08); bake_energy(l, lambda t: 1 + 4 * smooth(au, hit, t))
    for sg in (-1, 1): sparks(hp_v2(-1.15 + sg * .28, -.76, .45), hit - .02, hit + .22, 12, (1, .70, .30), (sg * .4, -.7, .4), .9, .3, 7 + sg, size=.004)
    # grit jumps off the tyre when the wheel locks
    for i in range(8):
        x0, v = -1.30 + .045 * i, .5 + .10 * (i % 4); o = ball(.012 + .003 * (i % 3), (x0, -.80, .01), mat("concrete", (.34, .32, .29), .9), h, n=8)
        bake(o, loc=lambda t, x0=x0, v=v, i=i: (x0 - v * min(max(0, t - hit), .9), -.80 - .05 * (i % 3), .012 + .10 * abs(math.sin(7 * max(0, t - hit))) * math.exp(-3 * max(0, t - hit))))
    dust((-1.3, -1.6, .4), (.8, .5, .7), 22, col=(1, .9, .7), size=.004)
    camera(push((-1.85, -3.80, .58), (-1.55, -3.35, .42)), push((-1.42, -.8, .21), (-1.40, -.8, .19)), 36, 5.6, lambda t: hp_v2(-1.35, -.95, .75), .003, 13, lambda t: .014 * math.exp(-7 * (t - hit)) if t > hit else 0)

def shot_knob(D, E):
    world((.40, .34, .30), .75, (.30, .42, .55)); st, pu = E["still"], E["pull"]; go = pu + .32
    street(3.0, -.75, (.86, .60, .38), .85, (.30, .38, .42)); s = empty((0, 0, 0), None, (0, -.10, 0)); cab_room(s, CAB_B, (.70, .66, .54))
    box((16, 7, .2), (0, 1.0, -.62), mat("concrete", (.24, .24, .25), .85, scale=4), s, 0); [box((.7, .10, .015), (-3 + i * 1.3, -.9, -.512), cream(), s, 0) for i in range(6)]
    box((2.5, .14, .13), (0, .62, 1.08), DARK(), s, .02); box((2.5, .14, .10), (0, .62, .30), DARK(), s, .02); box((.40, .10, .85), (-.25, .45, .72), DARK(), s, .02)
    for x in (-1.25, 1.25): road_wheel(s, (x, .85, 0), .52, lambda t: 0.)
    for i in range(7): cyl(.03, .04, (-1.05 + i * .35, .54, 1.08), BRASS(), s, ALONG_Y, 6)
    ext = lambda t: .015 + .009 * math.sin(33 * t) * (.4 + smooth(pu - .5, pu, t)) * (1 - smooth(go, go + .1, t)) + .97 * smooth(go, go + .40, t) - abs(ring(t - go - .40, .05, 3, 6))
    chamber(ext, s, (-.25, -.12, .56), .90, lambda t: .75 - .75 * smooth(pu + .15, go + .15, t)); hiss((.13, -.10, 1.02), (.55, -.70, .05), lambda t: 1.2 * smooth(pu + .15, pu + .25, t) * (1 - smooth(go + .35, D, t)), s, 14, .13, 5, 2.0)
    # knob: flush on its console, then pulled out by one full knob width
    kz, ky, face = 1.94, -.22, .26; ra = lambda t: smooth(.95, pu - .28, t); pl = lambda t: smooth(pu - .02, pu + .30, t)
    kx = lambda t: .092 - .30 * pl(t) + .005 * math.sin(40 * t) * smooth(pu - .20, pu - .05, t) * (1 - smooth(pu, pu + .1, t))
    kn = empty((.092, ky, kz), s); bake(kn, loc=lambda t: (kx(t), ky, kz))
    yellow = mat("paint", (.98, .72, .03), .35); prism([(-.145, 0), (-.125, -.02), (-.02, -.125), (.02, -.125), (.125, -.02), (.145, 0), (.125, .02), (.02, .125), (-.02, .125), (-.125, .02)], .10, yellow, kn, bevel=.02); prism([(-.07, 0), (0, -.07), (.07, 0), (0, .07)], .115, mat("paint", (.80, .52, .02), .4), kn, bevel=.008)
    cyl(.026, .46, (.32, 0, 0), STEEL(), kn, ALONG_X, 16)
    box((.30, .22, .24), (face + .15, ky, kz), DARK(), s, .02); cyl(.065, .03, (face - .008, ky, kz), BRASS(), s, ALONG_X, 6)
    for x in (face + .05, face + .25):
        for z in (-.085, .085): cyl(.014, .02, (x, ky - .112, kz + z), BRASS(), s, ALONG_Y, 6)
    # driver: body lean and arm angle are solved so that the hand stays on the knob while it is pulled
    f = person((-.42, .10, 1.32), parent=s, yaw=1.35, **OTHER); f.root.scale = (.9, .9, .9); sit(f)
    rx = lambda t: -.42 + .14 * ra(t) - .16 * pl(t); up, arm = .36, .3015
    def grip(t):
        u, w = (kx(t) - .115 - rx(t) + .044) / .976, kz - 1.77; q = math.sqrt(u * u + w * w)
        lean = math.atan2(u, w) - math.acos(clamp((up * up + q * q - arm * arm) / (2 * up * q), -1, 1))
        return lean, -math.atan2(u - up * math.sin(lean), up * math.cos(lean) - w) - lean
    bake(f.root, loc=lambda t: (rx(t), .10, 1.32)); bake(f.body, rot=lambda t: (lerp(.02, grip(t)[0], ra(t)), 0, 0))
    f.arms(lambda t: {"L": (lerp(-.55, grip(t)[1], ra(t)), lerp(.02, .35, ra(t))), "R": (-1.25, .06)})
    bake(f.head, rot=lambda t: (.06 + .12 * smooth(st, st + .4, t) + .06 * pl(t), 0, .10 + .22 * smooth(st, st + .4, t) - .30 * smooth(.95, 1.4, t))); f.blink([.75, 1.9, 3.1]); f.brow(lambda t: (.02 * smooth(st, st + .3, t), .26 * smooth(st, st + .5, t) * (1 - pl(t)) - .15 * pl(t)))
    dial(lambda t: .34 - .20 * smooth(0, st + .55, t) + .010 * wob(t, 4, 7) - .07 * smooth(pu + .1, go + .3, t), s, (.72, -.30, 2.40), .235, -.12); cyl(.03, .20, (.72, -.22, 2.22), BRASS(), s, n=12)
    three_lights((0, 0, 1.9), 1.7); area((-1.8, -3.6, .7), (-.1, 0, .55), 150, (1, .86, .70), 1.1); area((1.5, -3.2, 1.6), (0, -.1, 2.0), 60, (1, .95, .85), .8); area((0, -.5, 5.5), (0, 3.6, 1.0), 380, (1, .78, .55), 2.5); l = point((-.35, -.85, .62), 0, (1, .48, .25), .1); bake_energy(l, lambda t: 3 + 10 * smooth(go, go + .4, t))
    dust((0, -.8, 1.6), (1.0, .3, 1.2), 22); k = lambda t: smooth(.4, pu - .25, t); k2 = lambda t: smooth(go - .05, D - .15, t)
    camera(lambda t: vlerp(vlerp((-1.55, -4.75, 1.20), (-.72, -3.95, 1.90), k(t)), (-.65, -4.80, 1.20), k2(t)), lambda t: vlerp(vlerp((-.06, 0, 1.20), (.05, 0, 1.60), k(t)), (.02, 0, 1.08), k2(t)), 45, 4.5, lambda t: (-.05, -.2, 1.6), .004, 15, lambda t: .020 * math.exp(-7 * (t - go - .38)) if t > go + .38 else 0)

def shot_close(D, E):
    h = hill_v2(); hill_lights_v2(); sn, ho = E["snap"], E["hold"]; hit = sn + .20; cam, aim, lens = open_cam_v2()
    slide = lambda t: .15 * (1 - smooth(0, hit + .04, t)) + ring(t - hit, .026, 2.4, 4) * (1 - smooth(ho - .3, ho + .2, t))
    b = lambda t: .03 + .02 * math.sin(38 * t) * (1 - smooth(sn, sn + .08, t)) + .97 * smooth(sn - .02, hit, t) - abs(ring(t - hit, .05, 4, 6))
    rock = lambda t: ring(t - hit, .030, 1.9, 3.0) * (1 - smooth(ho - .3, ho + .2, t)); shut = lambda t: -3.92 * (1 - smooth(ho + .10, D - .14, t))
    val = lambda t: .14 + .010 * wob(t, 3, 9) - .06 * smooth(.2, ho, t)
    g, f = truck_v2(h, CAB_A, slide, rock, val, b, shut, air=lambda t: .5 - .5 * smooth(0, sn, t))
    f.arms(lambda t: (-1.25 + .35 * smooth(ho, ho + .5, t), .10)); f.blink([1.2, 2.5]); f.brow(lambda t: (.035 * (1 - smooth(hit + .4, ho, t)), .30 * (1 - smooth(hit + .4, ho, t)))); bake(f.head, rot=lambda t: (.05 + .10 * math.sin(math.pi * smooth(ho + .1, ho + .7, t)), 0, -.10))
    hiss((.10, -.66, .60), (.25, -.85, .30), lambda t: .85, g, 16, .17, 2, 1.7)
    # a little of the leaking air drifts past beside the wheel, inside the close view
    hiss((-.60, -.66, .62), (.02, -.28, .42), lambda t: .9 * (1 - smooth(ho, ho + .5, t)), g, 10, .075, 12, 1.6)
    q = hp_v2(-1.45, -1.0, .72); gone = lambda t: 1 - smooth(ho + .1, D - .25, t)
    l = area((q[0] + .7, q[1] - 2.2, q[2] + .35), q, 0, (1, .86, .70), .7); bake_energy(l, lambda t: 60 * gone(t)); p = point((q[0] - .10, q[1] - .45, q[2] + .02), 0, (1, .45, .22), .08); bake_energy(p, lambda t: (1.2 + 5 * smooth(sn, hit, t)) * gone(t))
    for sg in (-1, 1): sparks(hp_v2(-1.15 + sg * .28, -.76, .45), hit - .02, hit + .22, 12, (1, .70, .30), (sg * .4, -.7, .4), .9, .3, 11 + sg, size=.004)
    dust((.5, -1.2, 1.3), (2.4, 1.5, 1.2), 30, col=(1, .75, .45), size=.010)
    near = lambda t: vlerp((-.62, -3.45, .46), (-.98, -3.00, .30), smooth(0, ho - .4, t)); look = lambda t: vlerp((-1.30, -.8, .14), (-1.33, -.8, .09), smooth(0, ho - .5, t)); k = lambda t: smooth(ho - .20, D - .06, t)
    camera(lambda t: vlerp(near(t), cam, k(t)), lambda t: vlerp(look(t), aim, k(t)), lens, 5.6, lambda t: vlerp((-1.40, -.95, .25), (.4, -.4, 1.1), k(t)), .002, 1, lambda t: .014 * math.exp(-7 * (t - hit)) if t > hit else 0)

def grade():
    """Slope of the hill in radians, about 19 degrees."""
    return .34

def open_cam():
    """Opening frame of the film, reached again at the very end: nearly side-on and low, so that road, edge line and truck climb to the right."""
    return (3.95, -8.4, 2.05), (-.90, 0, .50), 36

def rig2(b, spin, parent=None, loc=(0, 0, 0), s=1., air=None, door=None):
    """Sliced wheel with the whole linkage: slim lever, long shaft, large S-cam that turns 60 degrees, shoes with a clear gap.
    b(t) 0..1 applies the brake: 0 = shoes clear of the drum, 1 = shoes pressed on it."""
    g = empty(loc, parent); g.scale = (s, s, s); e = lambda t: clamp(b(t)); cz = .56
    steel, brass, dark, iron = STEEL(), BRASS(), DARK(), mat("metal", (.34, .35, .37), .34)
    w = empty((0, 0, 0), g); bake(w, rot=lambda t: (0, spin(t), 0)); n = 120
    tread = [((1.30 if (i // 2) % 2 else 1.235) * math.cos(2 * math.pi * i / n), (1.30 if (i // 2) % 2 else 1.235) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    plate(tread, circ(.99, n), .42, rubber(), w, bevel=0); plate(circ(1.16), circ(1.11), .45, mat("vinyl", (.10, .105, .11), .6), w, bevel=.008)
    plate(circ(1.005), circ(.965), .47, steel, w, bevel=.008); plate(circ(.97), circ(.88), .34, iron, w, bevel=.01)
    for i in range(10):
        a = i * math.pi / 5; cyl(.026, .04, (.925 * math.cos(a), -.185, .925 * math.sin(a)), brass, w, ALONG_Y, 6)
    for i in range(3):
        a = i * 2 * math.pi / 3 + .4; box((.17, .02, .05), (1.06 * math.sin(a), -.215, 1.06 * math.cos(a)), cream(), w, .008, (0, a, 0))
    disc(.27, .08, petrol(), w, (0, .18, 0))
    for i in range(5):
        a = i * 2 * math.pi / 5; box((.13, .06, .68), (.57 * math.sin(a), .18, .57 * math.cos(a)), petrol(), w, .015, (0, a, 0))
    prism(rrect(.28, 1.52, .12), .05, dark, g, (0, .095, 0)); cyl(.17, .42, (0, -.05, 0), steel, g, ALONG_Y, 36)
    cyl(.10, .06, (0, -.28, 0), brass, g, ALONG_Y, 6); disc(.20, .05, dark, g, (0, -.10, 0))
    lining = mat("concrete", (.42, .27, .15), .8, scale=14)
    for sg in (-1, 1):
        px, pz = sg * .10, -.66; h = empty((px, -.05, pz), g); bake(h, rot=lambda t, sg=sg: (0, -sg * .135 * (1 - e(t)), 0))
        mid = math.pi if sg < 0 else 0.; q = math.radians(52)
        for part in ((-q, -.03), (.03, q)): prism(band(.80, .876, mid + part[0], mid + part[1], 16), .22, lining, h, (-px, 0, -pz), bevel=.006)
        prism(band(.765, .80, mid - q - .03, mid + q + .03), .22, steel, h, (-px, 0, -pz), bevel=.004)
        web = [(-.77 * math.cos(lerp(-q, q, i / 20)), .77 * math.sin(lerp(q, -q, i / 20))) for i in range(21)]
        web += [(-(lerp(.10, .34, i / 16) + .30 * math.sin(math.pi * i / 16)), lerp(-.70, .60, i / 16)) for i in range(17)]
        web = web if sg < 0 else [(-x, z) for x, z in reversed(web)]
        prism(web, .06, mat("paint", (.10, .33, .36), .4), h, (-px, 0, -pz), bevel=.006)
        for z in (-.38, -.12, .14, .40): cyl(.022, .09, (sg * .70 - px, 0, z - pz), brass, h, ALONG_Y, 8)
        cyl(.05, .22, (sg * .34 - px, 0, cz - pz), steel, h, ALONG_Y, 20); cyl(.022, .24, (sg * .34 - px, 0, cz - pz), brass, h, ALONG_Y, 6)
        cyl(.055, .20, (0, 0, 0), brass, h, ALONG_Y, 20)
    # lever .40 long, rod stroke .399: the shaft and the cam turn from -30 to +30 degrees
    ang = lambda t: math.asin((-.1995 + .399 * e(t)) / .40); c = empty((0, 0, cz), g); bake(c, rot=lambda t: (0, ang(t), 0)); cam = []
    for i in range(72):
        a, k = math.radians(i * 5 - 30), (i * 5) % 180
        rr = lerp(.10, .29, k / 60) if k < 60 else lerp(.29, .10, smooth(72, 178, k)); cam.append((rr * math.cos(a), rr * math.sin(a)))
    prism(cam, .20, brass, c, (0, -.05, 0), bevel=.008)
    cyl(.055, .86, (0, -.45, 0), steel, c, ALONG_Y, 20)
    prism([(-.06, -.05), (.06, -.05), (.045, .44), (-.045, .44)], .06, mat("paint", (.80, .60, .32), .4), c, (0, -.80, 0), bevel=.012)
    disc(.085, .09, brass, c, (0, -.80, 0)); cyl(.045, .06, (0, -.87, 0), steel, c, ALONG_Y, 6)
    cyl(.078, .08, (0, -.52, cz), dark, g, ALONG_Y, 24)
    tube([(0, -.52, cz + .06), (0, -.52, .92), (-.08, -.52, 1.14), (-.30, -.53, 1.24), (-.62, -.55, 1.25)], .035, dark, g, 12)
    chamber(b, g, (-1.1495, -.80, .945), .95, air, door)
    return g

def grade_v2():
    """Slope of the hill_v2 in radians, about 19 degrees."""
    return .34

def hill_lights_v2(e=1.):
    area((4.6, -6.2, 5.6), (0, 0, .9), 1150 * e, (1, .84, .66), 2.4); area((-5.2, -5.0, 3.4), (-.6, 0, .7), 560 * e, (.50, .74, 1), 2.6)
    area((-2.2, 4.2, 4.6), (-.4, 0, 1.0), 620 * e, (1, .66, .36), 2.0)
    q = hp_v2(-11.8, 9.2, .6); area((q[0] + 5.0, q[1] - 5.0, q[2] + 5.0), q, 800 * e, (1, .78, .55), 2.4)

def hill_v2(day=False):
    """Steep road rising to the right, with rail, lamps, trees, and a lane that runs down to the small house far below."""
    if day: world((.42, .52, .58), .85, (.10, .30, .50))
    else: world((.36, .25, .17), .70, (.03, .15, .21))
    h = empty((0, 0, 0), None, (0, -grade_v2(), 0)); grass = mat("concrete", (.13, .20, .10) if day else (.055, .125, .095), .9, scale=1.5); tar = mat("concrete", (.15, .16, .17), .8, scale=5)
    box((70, 70, .3), (0, 0, -.16), grass, h, 0); box((36, 3.6, .03), (2.0, 0, -.012), tar, h, 0)
    # lane from the road down to the house
    la = 2.342; box((10.6, 1.7, .03), (-7.5, 4.8, -.010), tar, h, 0, (0, 0, la))
    for sg in (-1, 1): box((8.6, .07, .01), (-7.9 - sg * .54, 5.2 - sg * .53, .009), cream(), h, 0, (0, 0, la))
    for i in range(18): box((.62, .07, .01), (-9.2 + i * 1.15, 1.10, .008), cream(), h, 0)
    box((34, .07, .01), (2.0, -1.66, .008), cream(), h, 0); box((22, .06, .01), (7.6, 1.66, .008), cream(), h, 0)
    for i in range(9): box((.08, .08, .62), (-2.4 + i * 1.1, 2.05, .28), walnut(), h, .01)
    for z in (.32, .50): box((9.1, .04, .10), (2.0, 1.99, z), STEEL(), h, .015)
    # upright marker posts on the near side: against them the tilt of the road is obvious
    for x in (-5.6, -4.3, .7, 2.0, 3.3):
        q = hp_v2(x, -1.95, 0); box((.07, .07, .50), (q[0], q[1], q[2] + .13), cream(), None, .012); box((.075, .075, .07), (q[0], q[1], q[2] + .29), petrol(), None, .006)
    rnd = random.Random(8); leaf = mat("vinyl", (.07, .20, .13), .8)
    for x, y in ((-9.6, 3.6), (-10.5, -1.6), (-5.0, 5.0), (-2.5, 6.0), (.8, 5.2), (3.6, 6.6), (-12.6, 6.5), (6.2, 5.0), (-3.4, 3.6), (1.8, 8.5), (-9.0, 11.5)):
        q = hp_v2(x, y, 0); s = rnd.uniform(.9, 1.4); cyl(.09 * s, .8 * s, (q[0], q[1], q[2] + .25 * s), walnut(), n=12)
        for i in range(3): lathe([(.60 * s - i * .14 * s, 0), (.001, .85 * s)], leaf, None, (q[0], q[1], q[2] + (.50 + i * .42) * s), n=18)
    for i in range(16): ball(rnd.uniform(.06, .16), (rnd.uniform(-5, 5), rnd.choice((-1, 1)) * rnd.uniform(2.3, 3.4), .03), mat("concrete", (.28, .27, .25), .9), h, (1.3, 1, .7), n=10)
    for x, y, r in ((-34, 30, 13), (-16, 40, 15), (6, 42, 17), (-44, 8, 12), (26, 38, 18)): ball(r, (x, y, -8), mat("vinyl", (.09, .19, .22) if not day else (.18, .33, .36), .9), None, (1.4, 1, .8))
    for x in (-3.0, .7):
        q = hp_v2(x, 2.35, 0); tube([(q[0], q[1], q[2] - .2), (q[0], q[1], q[2] + 3.0), (q[0], q[1] - .25, q[2] + 3.3), (q[0], q[1] - .75, q[2] + 3.32)], .045, DARK(), None, 12)
        lathe([(.22, 0), (.10, .14), (.04, .18)], petrol(), None, (q[0], q[1] - .75, q[2] + 3.20), n=20); ball(.11, (q[0], q[1] - .75, q[2] + 3.18), glow((1, .66, .30), 9.), n=14); point((q[0], q[1] - .8, q[2] + 3.0), 40 if day else 170, AMBER, .15)
    house(hp_v2(-11.8, 9.2, 0), 1.35); return h

def truck_v2(parent, cab, slide, rock=lambda t: 0., gauge=None, brake=None, cover=None, who=HERO, air=None):
    """Toy semi-truck_v2, nose uphill. slide(t) moves it along the road. brake(t) puts the sliced wheel in; cover(t) is the angle of the thin
    curved cover over it: 0 = closed, -3.92 = folded up against the trailer side."""
    g = empty((0, 0, 0), parent); bake(g, loc=lambda t: (slide(t), 0, 0), rot=lambda t: (0, rock(t), 0))
    c, cr, steel, brass, dark = mat("paint", cab, .38), cream(), STEEL(), BRASS(), DARK(); roll = lambda r: (lambda t: slide(t) / r)
    box((2.45, 1.10, 1.14), (-.725, 0, 1.23), cr, g, .05); box((2.47, 1.12, .10), (-.725, 0, .74), petrol(), g, .015); box((2.47, 1.12, .06), (-.725, 0, 1.77), petrol(), g, .015)
    for i in range(9): box((.045, .03, .92), (-1.86 + i * .284, -.56, 1.26), mat("paint", (.64, .53, .37), .5), g, .01)
    for i in range(3): box((.03, .28, .95), (-1.96, -.34 + i * .34, 1.24), mat("paint", (.64, .53, .37), .5), g, .01)
    box((3.55, .56, .12), (-.12, 0, .55), dark, g, .02); box((.08, 1.0, .10), (-1.95, 0, .50), steel, g, .02)
    for y in (-.40, .40): box((.03, .14, .07), (-2.0, y, .62), glow((1, .55, .12), 2.5), g, .01)
    cyl(.13, .62, (.02, -.30, .42), steel, g, ALONG_X, 28); [cyl(.137, .03, (x, -.30, .42), brass, g, ALONG_X, 28) for x in (-.18, .22)]
    for x, y, r in ((.45, -.50, .34), (.45, .50, .34), (1.38, -.50, .34), (1.38, .50, .34), (-1.15, .62, .42)): road_wheel(g, (x, y, r), r, roll(r))
    # cab, open at the windows so the driver can be seen
    box((1.05, 1.04, .46), (1.24, 0, .76), c, g, .05); box((.06, 1.04, .78), (.745, 0, 1.33), c, g, .02); box((1.05, 1.06, .09), (1.23, 0, 1.73), c, g, .035)
    for y in (-.49, .49):
        box((.06, .06, .74), (1.71, y, 1.34), c, g, .015); box((.05, .05, .74), (.80, y, 1.34), c, g, .015); box((.42, .02, .03), (1.10, y * 1.075, .90), brass, g, .005)
        lathe([(.001, 0), (.10, 0), (.10, .04), (.001, .07)], glow((1, .80, .50), 5.), g, (1.765, y * .74, .74), ALONG_X, n=24); box((.05, .10, .24), (1.80, y * 1.30, 1.36), dark, g, .02); tube([(1.71, y, 1.50), (1.80, y * 1.30, 1.44)], .012, steel, g, 8)
    box((.02, .92, .66), (1.72, 0, 1.33), glassy((.62, .84, .92), .14), g, 0); box((.20, 1.02, .04), (1.80, 0, 1.70), c, g, .012)
    for i in range(5): box((.03, .46, .025), (1.775, 0, .62 + i * .055), steel, g, .006)
    box((.12, 1.12, .13), (1.79, 0, .46), steel, g, .03); cyl(.045, 1.25, (.64, -.44, 1.25), steel, g, n=20); cyl(.06, .55, (.64, -.44, 1.05), brass, g, n=20)
    for i in range(3): ball(.03, (1.60, -.30 + i * .30, 1.80), glow((1, .60, .18), 4.), g, n=10)
    box((.10, .46, .55), (.90, -.05, 1.18), walnut(), g, .03); hoop(.13, .014, dark, g, (1.46, -.05, 1.14), (0, -.9, 0)); box((.22, .95, .10), (1.60, 0, 1.01), walnut(), g, .02)
    f = person((1.12, -.05, .74), parent=g, yaw=1.12, **who); f.root.scale = (.56, .56, .56); sit(f)
    # air line and its gauge
    tube([(.60, -.44, .62), (.30, -.62, .62), (-.30, -.62, .62), (-.72, -.60, .62), (-.80, -.50, .60)], .026, brass, g, 12)
    for x in (.32, -.05, -.45): box((.05, .10, .08), (x, -.59, .63), dark, g, .01)
    if gauge:
        dial(gauge, g, (-.18, -.84, 1.27), .37, .50); tube([(-.18, -.80, 1.27), (-.18, -.70, 1.0), (-.18, -.63, .80), (-.18, -.62, .62)], .026, brass, g, 12)
    if brake:
        rig2(brake, roll(.42), g, (-1.15, -.66, .42), .325, air)
        box((.30, .36, .03), (-1.524, -.73, .985), steel, g, .008)          # bracket that carries the chamber
        for x in (-1.61, -1.44): box((.04, .07, .10), (x, -.84, .935), steel, g, .008); cyl(.016, .02, (x, -.84, 1.005), brass, g, n=6)
    else: road_wheel(g, (-1.15, -.66, .42), .42, roll(.42))
    if cover:
        mx, wd = -1.16, 1.16; box((wd, .56, .025), (mx, -.83, 1.085), cr, g, .008)          # narrow mudguard ledge with the hinge on its edge
        h = empty((mx, -1.10, 1.07), g); bake(h, rot=lambda t: (cover(t), 0, 0))
        curve = lambda u: (-.07 * math.sin(math.pi * .85 * u), -.72 * u); pts = [curve(i / 14) for i in range(15)]
        prism([(y - .011, z) for y, z in pts] + [(y + .011, z) for y, z in reversed(pts)], wd, cr, h, rot=(0, 0, math.pi / 2), bevel=.003)
        for x in (-.40, 0, .40): strap([[(x, curve(u)[0] - .016, curve(u)[1]) for u in (.10, .30, .50, .70, .90)]], .045, mat("paint", (.64, .53, .37), .5), h, .012, (1, 0, 0))
        cyl(.018, wd, (0, pts[-1][0], pts[-1][1]), petrol(), h, ALONG_X, 12); box((.12, .03, .035), (0, pts[-1][0] - .02, pts[-1][1] + .05), brass, h, .008)
        for x in (-.42, 0, .42): cyl(.022, .20, (x, 0, 0), brass, h, ALONG_X, 14)
    return g, f

def open_cam_v2():
    """Opening frame of the film, reached again at the very end: nearly side-on and low, so that road, edge line and truck_v2 climb to the right."""
    return (3.95, -8.4, 2.05), (-.90, 0, .50), 36

def hp_v2(x, y, z):
    """Hill coordinates to world coordinates."""
    a = grade_v2()
    return (x * math.cos(a) - z * math.sin(a), y, x * math.sin(a) + z * math.cos(a))
