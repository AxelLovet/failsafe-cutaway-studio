"""Scenes of filing-cabinet-drawer-interlock, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# FAILSAFE - filing cabinet drawer interlock.
# One single cabinet model is used everywhere. Local axes: the drawers open towards -X, the cut-open side faces -Y.
# Level i starts at z = i * PITCH. In the front view the whole model is turned by +90 degrees about Z.
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
PITCH, LEVELS = 1.2, 4
RISE, RUN, GAP = .36, .50, .05            # wedge height, wedge slope length, play between the red bars
STOP = .02 + 2 * GAP * RUN / RISE         # how far a locked drawer can move before the column jams
WIDE = 1.5                                # travel of an open drawer
START = STOP * .316                       # drawer position on the first frame of the film
ROOM = .38                                # cabinet scale next to a figure
CAM0, TGT0 = (.62, -2.50, -.02), (.04, 0, -.34)

def TEAL(): return mat("paint", (.035, .19, .21), .4)
def TEAL2(): return mat("paint", (.055, .26, .28), .4)
def CREAMY(): return mat("paint", (.74, .62, .44), .45)
def OAK(): return mat("wood", (.34, .17, .07), .5, scale=3)
def BLACK(): return mat("vinyl", (.008, .008, .010), .4)
def GLOW(): return mat("emit", (1, .78, .38), emit=7)

def still(v): return lambda t: v
def track(*keys):
    """Smooth path through (time, point) keys."""
    def fn(t):
        p = keys[0][1]
        for (a, p0), (b, p1) in zip(keys, keys[1:]):
            if t >= a: p = vlerp(p0, p1, smooth(a, b, t))
        return p
    return fn

# --- mechanism --------------------------------------------------------------
def lift(o): return RISE * clamp((o - .02) / RUN)
def offsets(vals):
    """Height of every red bar for the given drawer openings: each bar pushes the next one once the play is used up."""
    out, prev = [], 0.
    for o in vals:
        a = max(lift(o), prev - GAP, 0.); b = max(0., a - GAP); out += [a, b]; prev = b
    return out

def catch_bar(e):
    """Red catch with its sloped foot."""
    prism([(-.17, 0), (.17, .245), (.17, .62), (-.17, .62)], .20, SAFE(), e, bevel=.014)
    disc(.050, .03, BRASS(), e, (0, -.105, .44), 24); disc(.022, .03, DARK(), e, (0, -.118, .44), 6)
    box((.20, .012, .018), (0, -.102, .55), DARK(), e, .003)

def link_bar(e):
    """Red rigid bar between two catches."""
    prism([(-.17, 0), (.17, 0), (.17, .10), (.115, .15), (.115, .33), (.17, .38), (.17, .48), (-.17, .48), (-.17, .38), (-.115, .33), (-.115, .15), (-.17, .10)], .20, SAFE(), e, bevel=.012)
    for z in (.06, .42): disc(.026, .03, BRASS(), e, (0, -.105, z), 20)

def column(r, opens, lag=0.):
    """The stack of red bars. lag lets the upper bars fall a little later than the lower ones."""
    for i in range(LEVELS):
        for j in range(2 if i < LEVELS - 1 else 1):
            k, z = 2 * i + j, i * PITCH + (.67 if j else 0)
            e = empty((0, 0, z), r)
            if j: link_bar(e)
            else: catch_bar(e)
            bake(e, loc=lambda t, k=k, z=z: (0, 0, z + offsets([f(t - lag * k) for f in opens])[k]))

def guide(r, z):
    """Channel segment that keeps the bars vertical; open at the height of the wedges."""
    c = z + .76
    box((.66, .03, .70), (0, .15, c), DARK(), r, .008)
    for sg in (-1, 1):
        box((.06, .24, .70), (sg * .218, .02, c), STEEL(), r, .008)
        box((.09, .05, .05), (sg * .232, -.10, c + .32), BRASS(), r, .008); box((.09, .05, .05), (sg * .232, -.10, c - .32), BRASS(), r, .008)
        for dz in (-.22, .22): disc(.028, .03, BRASS(), r, (sg * .29, .13, c + dz), 20)
    box((2.62, .03, .06), (.80, .19, z + 1.09), STEEL(), r, .006)

def face(d):
    """Drawer front. Inside this empty x is right and -y points out of the cabinet."""
    f = empty((-.70, .70, .5), d, (0, 0, -math.pi / 2)); B = BRASS()
    box((1.72, .07, 1.12), (0, .035, 0), TEAL(), f, .025)
    plate(rrect(1.58, .98, .07), rrect(1.48, .88, .05), .03, TEAL2(), f, (0, -.008, 0), .008)
    for sg in (-1, 1):
        disc(.075, .024, B, f, (sg * .27, -.012, 0), 32); cyl(.034, .18, (sg * .27, -.09, 0), B, f, (math.pi / 2, 0, 0), 20); ball(.054, (sg * .33, -.18, 0), B, f, n=20)
        for z in (-.49, .49): disc(.022, .02, STEEL(), f, (sg * .80, -.006, z), 16)
    cyl(.045, .66, (0, -.18, 0), B, f, (0, math.pi / 2, 0), 28)
    plate(rrect(.46, .20, .02), rrect(.38, .125, .015), .03, B, f, (-.28, -.016, .31), .006)
    box((.40, .010, .14), (-.28, -.005, .31), mat("vinyl", (.88, .80, .62), .7), f, .002)
    for sg in (-1, 1): ball(.013, (-.28 + sg * .21, -.034, .31), STEEL(), f, n=10)
    disc(.090, .04, B, f, (.36, -.02, .33), 40); disc(.060, .02, STEEL(), f, (.36, -.046, .33), 36)
    disc(.018, .008, BLACK(), f, (.36, -.058, .342), 20); box((.014, .008, .05), (.36, -.058, .315), BLACK(), f, 0)
    return f

def drawer(r, i, o, folders=13, front=True):
    """Complete drawer with the long sloped steel block bolted to its side."""
    z = i * PITCH; d = empty((0, 0, z), r); bake(d, loc=lambda t: (-o(t), 0, z)); C = CREAMY()
    for y in (.25, 1.45): box((2.62, .04, .62), (.69, y, .29), C, d, .01)
    box((2.62, 1.2, .035), (.69, .85, -.01), C, d, 0); box((.04, 1.2, .62), (1.98, .85, .29), C, d, .01)
    box((2.60, .05, .035), (.69, .25, .615), STEEL(), d, .01)
    box((2.45, .012, .025), (.69, .226, .36), TEAL2(), d, .003)
    for j in range(8): ball(.030, (-.45 + j * .32, .178, .50), BRASS(), d, n=12)
    s = -.15                                                                     # tip of the wedge when the drawer is shut
    prism([(s, 0), (s + 2.2, 0), (s + 2.2, RISE), (s + RUN, RISE)], .20, STEEL(), d, bevel=.008)
    box((1.45, .15, .24), (s + 1.35, .17, .17), DARK(), d, .01)
    for x in (.72, 1.22, 1.72, 2.05): disc(.050, .03, BRASS(), d, (s + x, -.105, .18), 6); disc(.070, .012, DARK(), d, (s + x, -.101, .18), 24)
    rnd = random.Random(i * 7 + 2); cols = [(.86, .64, .30), (.84, .72, .48), (.20, .46, .48), (.88, .78, .58), (.34, .46, .26)]
    for j in range(folders):
        x, h, m = -.45 + j * 2.3 / folders, rnd.uniform(.76, .86), mat("vinyl", cols[int(rnd.random() * 5)], .75)
        box((.045, 1.0, h), (x, .84, .02 + h / 2), m, d, .006, (0, rnd.uniform(-.05, .05), 0)); box((.05, .22, .07), (x, rnd.uniform(.45, 1.2), .04 + h), m, d, .006)
    return face(d) if front else None

def shell(r):
    """Housing with the near side cut away."""
    T, C = TEAL(), CREAMY()
    box((2.95, 1.84, .08), (.83, .70, 4.79), T, r, .02); box((2.95, 1.84, .08), (.83, .70, -.14), T, r, .01); box((2.75, 1.70, .16), (.85, .70, -.24), DARK(), r, .02)
    box((.06, 1.84, 4.9), (2.27, .70, 2.32), T, r, .01); box((2.95, .05, 4.9), (.83, 1.60, 2.32), T, r, .01)
    box((2.95, .06, .06), (.83, -.20, 4.73), C, r, .008); box((2.95, .06, .06), (.83, -.20, -.07), C, r, .008); box((.07, .06, 4.8), (2.25, -.20, 2.32), C, r, .008)
    for i in range(LEVELS):
        z = i * PITCH; guide(r, z)
        box((.09, 1.70, .045), (-.56, .70, z - .09), T, r, .006); box((.08, .28, .66), (-.55, -.02, z + .74), T, r, .01)
        box((2.62, .03, .11), (.83, .195, z + .50), STEEL(), r, .006); box((.05, .05, .9), (2.2, .1, z + .5), DARK(), r, .006)
        for dz in (.52, .96): disc(.026, .02, BRASS(), r, (-.55, -.165, z + dz), 16)

def cabinet(r, opens, folders=13, fronts=(0, 1, 2, 3), lag=0.):
    shell(r); column(r, opens, lag)
    return [drawer(r, i, opens[i], folders, i in fronts) for i in range(LEVELS)]

def front_root(): return empty((.70, .70, -1.70), None, (0, 0, math.pi / 2))    # centre of drawer 1 at the origin, facing the camera

# --- hands --------------------------------------------------------------------
def hand(parent, loc, rot=(0, 0, 0), s=1.5, arm=(-.42, -1.0, -.95), flat=False):
    """Big vinyl hand of the hero with cuff and sleeve. Grip: closed around a bar along x, pulling to -y. Flat: palm pushing to +y, fingers up."""
    r = empty(loc, parent, rot); r.scale = (s, s, s)
    K, C, S = mat("vinyl", SKIN, .42), mat("vinyl", HERO["coat"], .5), mat("vinyl", HERO["shirt"], .5)
    if flat:
        w = (0, -.11, -.11); ball(.15, (0, -.068, 0), K, r, (1.08, .44, 1.0))
        for x in (-.115, -.040, .038, .112): capsule(.044, .038, .17 - abs(x) * .35, (x, -.050, .09), K, r, (math.pi, x * 1.3, 0), 18)
        capsule(.048, .040, .13, (-.11, -.055, -.03), K, r, (math.pi, -.95, 0), 18)
    else:
        w = (0, -.175, -.09); ball(.15, (0, -.125, -.035), K, r, (1.12, .56, .92))
        for x in (-.118, -.040, .038, .114):
            pts = []
            for j in range(40): a = math.radians(188 - 218 * j / 39); pts.append((x, .074 * math.cos(a), .074 * math.sin(a)))
            tube(pts, .037, K, r, 14); ball(.0375, pts[-1], K, r, n=14); ball(.047, (x, -.088, .018), K, r, n=16)
        capsule(.046, .038, .15, (-.13, -.105, -.065), K, r, (.15, -1.35, 0), 18)
    ball(.095, w, K, r, n=20); tube([vlerp(w, arm, .05), vlerp(w, arm, .15)], .112, S, r, 24); tube([vlerp(w, arm, .11), arm], .125, C, r, 24)
    ball(.018, tuple(a + b for a, b in zip(vlerp(w, arm, .17), (.0, -.05, .115))), BRASS(), r, n=10)
    return r

# --- setting --------------------------------------------------------------------
def office(loc, s, wall, wx=-1.7, sx=.9, wz=1.75, side=None, px=None):
    """Office in figure units: plank floor, panelled wall, window with skyline, shelf of binders, plant."""
    o = empty(loc); o.scale = (s, s, s); W, DW, C = OAK(), mat("wood", (.16, .075, .03), .6, scale=3), CREAMY()
    box((12, 9, .1), (0, -1.5, -.05), W, o, 0)
    for j in range(20): box((.014, 9, .006), (-4.75 + j * .5, -1.5, .001), DW, o, 0)
    box((12, .1, 5.4), (0, 2.25, 2.6), mat("concrete", wall, .85, scale=2), o, 0)
    box((12, .05, .85), (0, 2.18, .42), W, o, 0); box((12, .10, .05), (0, 2.16, .87), DW, o, .01)
    for j in range(16): box((.03, .03, .78), (-4.5 + j * .6, 2.145, .42), DW, o, .005)
    box((1.36, .02, 1.36), (wx, 2.185, wz), mat("emit", (.30, .58, .95), emit=1.5), o, 0)
    rnd = random.Random(4)
    for j in range(8): h = rnd.uniform(.25, .75); box((.17, .01, h), (wx - .60 + j * .17, 2.170, wz - .68 + h / 2), mat("emit", (.13 + .03 * (j % 3), .27, .44), emit=1.), o, 0)
    for a in (-.70, 0, .70): box((.07 if a else .035, .09, 1.47), (wx + a, 2.14, wz), C, o, .01)
    for a in (-.70, 0, .70): box((1.47, .09, .07 if a else .035), (wx, 2.14, wz + a), C, o, .01)
    box((1.62, .20, .05), (wx, 2.10, wz - .76), W, o, .01)
    for j in range(5): box((1.34, .07, .008), (wx, 2.09, wz + .64 - j * .055), C, o, 0, (.4, 0, 0))
    cols = [(.08, .30, .32), (.80, .60, .25), (.72, .62, .45), (.10, .18, .30), (.30, .40, .22)]
    for z in (1.30, 1.88):
        box((1.55, .30, .04), (sx, 2.05, z), W, o, .008)
        for sg in (-1, 1): box((.03, .24, .14), (sx + sg * .6, 2.07, z - .09), BRASS(), o, .005)
        for j in range(10):
            h = rnd.uniform(.32, .42); box((.115, .22, h), (sx - .62 + j * .135, 2.04, z + .02 + h / 2), mat("vinyl", cols[int(rnd.random() * 5)], .6), o, .012)
            disc(.018, .01, BRASS(), o, (sx - .62 + j * .135, 1.925, z + .10), 12)
    px = sx - 1.25 if px is None else px
    lathe([(.11, 0), (.16, .03), (.20, .34), (.22, .36), (.19, .36), (.001, .32)], CREAMY(), o, (px, 1.75, 0), n=28)
    for j in range(11): a = j * 2.4; ball(.22, (px + .16 * math.cos(a), 1.75 + .12 * math.sin(a), .58 + .045 * j), mat("vinyl", (.06, .24 + .01 * j, .09), .5), o, (.32, .12, 1.15), (.5 * math.sin(a), .6 * math.cos(a), a), 14)
    if side is not None:
        box((.1, 6.5, 5.4), (side + .05, -1.0, 2.6), mat("concrete", wall, .85, scale=2), o, 0); box((.04, 6.5, .85), (side - .01, -1.0, .42), W, o, 0); box((.07, 6.5, .05), (side - .02, -1.0, .87), DW, o, .01)
    return o

PETROL_WALL, WARM_WALL = (.05, .19, .22), (.72, .58, .40)

def front_lights():
    """Same light in hook, reveal and close, so that the loop is seamless."""
    area((-1.9, -3.2, .25), (0, 0, -.05), 125, (1, .74, .44), 1.0)
    area((2.5, -2.5, -.35), (0, 0, -.1), 52, (.55, .78, 1), 1.2)
    area((.3, -2.4, -1.7), (0, 0, -.2), 42, (1, .80, .55), 1.1)

def front_office(): office((0, 0, -2.02), 1 / ROOM, PETROL_WALL, wx=-1.75, sx=.95)
def grip(f, s=1.5): return hand(f, (0, -.18, 0), s=s)
def tremble(h, amount): bake(h, rot=lambda t: (amount(t) * .9 * wob(t, 3, 7), amount(t) * .5 * wob(t, 5, 8), amount(t) * .5 * wob(t, 8, 6)))

# --- shots -----------------------------------------------------------------------
def shot_hook(D, E):
    world((.05, .10, .11), .7, (.20, .24, .24)); front_office(); y, s = E["yank"], E["stop"]
    def o1(t):
        a = smooth(-.06, .10, t) * (1 - smooth(.50, .85, t))
        b = (.50 * smooth(y, y + .22, t) + .50 * smooth(s - .09, s, t)) * (1 - smooth(s + .70, s + 1.05, t))
        c = smooth(D - .85, D - .74, t) * (1 - .5 * smooth(D - .35, D, t))
        bounce = abs(ring(t - .10, .18, 5, 9)) + abs(ring(t - s, .24, 5, 8)) + abs(ring(t - D + .74, .14, 5, 9))
        return STOP * clamp(a + b + c - bounce * (1 if t < .5 or t > s else 0))
    f = cabinet(front_root(), [still(0), o1, still(WIDE), still(0)], 8)
    h = grip(f[1]); strain = lambda t: .03 + .11 * smooth(y, s - .1, t) * (1 - smooth(s, s + .5, t)) + .05 * smooth(D - .9, D - .7, t); tremble(h, strain)
    front_lights(); g = y + 1.75                                                   # a glint wanders over the untouched keyhole
    l = point((.1, -.5, .5), 0, (1, .80, .5), .05); bake(l, loc=lambda t: (lerp(-.35, .75, smooth(g - .6, g + .7, t)), -.42, .46)); bake_energy(l, lambda t: 1.5 + 9 * math.exp(-((t - g) / .45) ** 2))
    dust((0, -.7, -.1), (.8, .5, .8), 24, 3, (1, .8, .55), .005, -.05)
    kick = lambda t: .018 * math.exp(-9 * abs(t - .10)) + (.03 * math.exp(-8 * (t - s)) if t >= s else 0)
    camera(track((0, CAM0), (s, (.70, -2.34, -.02)), (D, (.80, -1.72, .06))), track((0, TGT0), (s, (.06, 0, -.28)), (D, (.20, 0, -.08))), 45, 4.0,
           track((0, (0, -.2, 0)), (s, (0, -.2, 0)), (D - .6, (.34, -.05, .30))), shake=.004, kick=kick)

def shot_reveal(D, E):
    world((.05, .10, .12), .8, (.20, .26, .27)); front_office(); sp, gl = E["split"], E["glow"]; r = front_root()
    o1 = lambda t: STOP * (.45 + .55 * smooth(.05, .22, t) - .45 * smooth(.55, .8, t) * (1 - smooth(gl - .25, gl - .05, t))) - .012 * abs(ring(t - gl + .05, 1, 5, 6))
    f = cabinet(r, [still(0), o1, still(WIDE), still(0)], 12); h = grip(f[1]); tremble(h, lambda t: .05 + .06 * smooth(gl - .3, gl, t))
    op = lambda t: smooth(sp, sp + .85, t)                                         # the side opens in two flaps like a doll's house
    for z, sg, a in ((4.74, -1, -2.75), (-.12, 1, 1.60)):
        e = empty((.83, -.23, z), r); box((2.95, .05, 2.42), (0, 0, sg * 1.215), TEAL(), e, .012); box((2.80, .02, 2.28), (0, .03, sg * 1.215), CREAMY(), e, .01)
        plate(rrect(2.5, 1.9, .08), rrect(2.4, 1.8, .07), .02, TEAL2(), e, (0, -.03, sg * 1.215), .006)
        for x in (-1.1, 0, 1.1): cyl(.035, .26, (x, -.01, 0), BRASS(), e, (0, math.pi / 2, 0), 16)
        bake(e, rot=lambda t, a=a: (a * op(t), 0, 0))
    shapes = [((-.55, 2.58), [(-1.10, -.18), (1.10, -.18), (1.10, .18), (-.60, .18), (-1.10, -.18)], 0),
              ((0, 2.16), [(-.19, -.24), (.19, -.24), (.19, .24), (-.19, .24), (-.19, -.24)], .30),
              ((0, 1.61), [(-.19, -.31), (.19, -.065), (.19, .31), (-.19, .31), (-.19, -.31)], .55)]
    for (x, z), p, dt in shapes:                                                   # outline: wedge of the open drawer, bar, catch of the tugged drawer
        e = empty((x, -.13, z), r); [tube([(a[0], 0, a[1]), (b[0], 0, b[1])], .020, GLOW(), e, 10) for a, b in zip(p, p[1:])]; [ball(.021, (a[0], 0, a[1]), GLOW(), e, n=10) for a in p[1:]]
        bake(e, scale=lambda t, dt=dt: (lambda k: (k, k, k))(max(.001, smooth(gl + dt - .06, gl + dt + .14, t) * (1 + .12 * math.exp(-7 * max(0, t - gl - dt - .1))))))
    flow([(-1.3, -.17, 2.58), (0, -.17, 2.58), (0, -.17, 1.4)], lambda t: smooth(gl, gl + .3, t), GLOW(), 12, .8, .022, 0, 1, r)
    front_lights(); area((4.6, -3.2, .9), (.7, .7, .5), 430, (1, .84, .62), 1.6); area((1.0, -5.5, 2.6), (0, -.8, 1.2), 260, (1, .78, .5), 1.5); area((-3.5, 3.5, 3.5), (0, .5, .8), 260, (.45, .75, 1), 1.5)
    l = point((1.15, .25, .45), 0, (1, .65, .3), .1); bake_energy(l, lambda t: 6 + 22 * smooth(gl, gl + .5, t)); dust((1.2, -1.2, .6), (1.4, 1, 1.5), 22, 5)
    camera(track((0, (1.25, -2.9, 0)), (gl, (4.0, -4.5, 1.35)), (D, (3.95, -3.55, 1.0))), track((0, (.10, 0, -.20)), (gl, (.58, .15, .38)), (D, (.66, .40, .30))), 45, 5.6, track((0, (0, -.1, 0)), (gl, (.75, .3, .4))), shake=.005)

def shot_tip(D, E):
    world((.34, .34, .32), .75, (.55, .66, .74)); g0, ln = E["ghost"], E["lean"]
    office((0, 0, 0), 1, WARM_WALL, wx=.35, sx=-1.35, side=1.55, px=1.25)
    r = empty((.35, 0, .122)); r.scale = (ROOM,) * 3; cabinet(r, [still(0), still(0), still(WIDE), still(0)], 11)
    G, L = own("ghost", (.72, .88, 1), .13, .45, .35), own("ghostline", (.85, .95, 1), .75, 1.5, .35)
    g = empty((.078, -.02, .004)); S = ROOM * 1.02                                  # pale copy, hinged on its lower front edge
    box((2.95, 1.84, 5.1), (1.475, .70, 2.56), G, g, .02)
    for x in (0, 2.95):
        for y in (-.22, 1.62): box((.05, .05, 5.1), (x, y, 2.56), L, g, .01)
        for z in (.01, 5.11): box((.05, 1.84, .05), (x, .70, z), L, g, .01)
    for y in (-.22, 1.62):
        for z in (.01, 5.11): box((2.95, .05, .05), (1.475, y, z), L, g, .01)
    for i in range(4):
        out = i in (1, 2); d = empty((0, .70, i * PITCH + .82), g); box((.07, 1.72, 1.10), (-.05, 0, 0), G, d, .02)
        for sg in (-1, 1): box((.05, 1.72, .035), (-.08, 0, sg * .54), L, d, .008); box((.05, .035, 1.10), (-.08, sg * .85, 0), L, d, .008)
        cyl(.05, .66, (-.24, 0, 0), L, d, (math.pi / 2, 0, 0), 14)
        if out:
            box((2.3, 1.2, .62), (1.15, 0, -.2), G, d, .01)
            for sg in (-1, 1): box((2.3, .04, .04), (1.15, sg * .6, .12), L, d, .008)
            for j in range(8): box((.06, 1.0, .82), (.16 + j * .19, 0, -.03), own("ghostpaper", (.95, .93, .82), .34, .5, .5), d, .008)
            bake(d, loc=lambda t, i=i: (-WIDE * smooth(g0 + .12 * (i - 1), g0 + .85 + .12 * (i - 1), t), .70, i * PITCH + .82))
    lean = lambda t: .025 * smooth(g0 + .6, ln, t) + .155 * smooth(ln - .1, ln + .95, t) + .004 * math.sin(3 * t) * smooth(ln + .9, D, t)
    bake(g, rot=lambda t: (0, -lean(t), 0), scale=lambda t: (S, S, S) if t >= g0 else (.001, .001, .001))
    h = person((-1.5, -.45, 0), yaw=.50, **HERO); al = lambda t: smooth(ln + .1, ln + .6, t)
    bake(h.root, loc=lambda t: (-1.5 - .07 * al(t), -.45 - .05 * al(t), .03 * math.sin(math.pi * al(t))))
    bake(h.head, rot=lambda t: (-.10 * smooth(g0, g0 + .5, t), .03 * wob(t, 2), .55 * smooth(g0 - .1, g0 + .4, t))); bake(h.body, rot=lambda t: (.10 * al(t), .02 * wob(t, 4), 0))
    h.arms(lambda t: {"L": (lerp(-.2, -1.25, al(t)), lerp(.2, .35, al(t))), "R": (lerp(-.7 * (1 - smooth(g0, g0 + .6, t)) - .15, -1.45, al(t)), .3)})
    h.brow(lambda t: (.035 * smooth(g0, g0 + .4, t), .25 * al(t))); h.blink([.2, 1.5], lambda t: 1 + .15 * al(t))
    lathe([(.11, 0), (.12, .02), (.155, .33), (.165, .34), (.145, .34), (.11, .04), (.001, .04)], DARK(), None, (.02, -.86, 0), n=28)
    for j in range(6): ball(.055, (.02 + .06 * math.cos(j * 1.9), -.86 + .06 * math.sin(j * 1.9), .29 + .02 * (j % 3)), mat("vinyl", (.88, .84, .74), .9), None, (1, .85, .9), (j, j, 0), 8)
    lathe([(.001, 0), (.95, 0), (.97, .012), (.95, .02), (.001, .02)], mat("vinyl", (.07, .25, .27), .9), None, (-1.45, -.45, 0), n=48)
    area((-3.1, -3.8, 3.1), (-.4, 0, .9), 360, (1, .86, .68), 1.6); area((.9, -3.8, 2.2), (0, 0, .9), 170, (.66, .84, 1), 1.6); area((.3, 1.8, 2.7), (-.9, -.3, .7), 130, (.6, .82, 1), 1.2); point((.1, -.45, 1.5), 9, AMBER, .15)
    dust((-.8, -1.2, 1.1), (1.2, .8, .9), 20, 8, (1, .9, .7), .004)
    camera(track((0, (-3.95, -3.45, 1.35)), (D, (-3.55, -3.35, 1.55))), track((0, (-.28, 0, .78)), (D, (-.34, 0, .74))), 45, 5.6, lambda t: (-.9, -.25, 1.0), shake=.005)

def macro_room(wall=PETROL_WALL, wx=-.8): office((0, 0, -.32), 1 / ROOM, wall, wx=wx, sx=1.6)

def shot_push(D, E):
    world((.06, .11, .13), .75, (.22, .28, .30)); macro_room(); sl, up = E["slide"], E["lift"]; hit = lerp(sl, up, .36)
    def o2(t):
        return -.72 + .14 * smooth(.1, sl - .25, t) - .04 * smooth(sl - .22, sl, t) + .64 * smooth(sl, hit, t) * 1. + .52 * clamp((t - hit) / (up - hit)) + .16 * smooth(up, D + .2, t)
    cabinet(empty((0, 0, 0)), [still(0), still(0), o2, still(0)], 15, fronts=(0, 1, 3)); z = 2 * PITCH
    three_lights((0, 0, z + .3), 1.15); area((2.3, -2.2, z + 1.3), (0, 0, z + .3), 70, (1, .80, .52), .7)
    k = lambda t: smooth(hit - .1, up, t); l = point((.35, -.55, z - .1), 0, (1, .70, .35), .06); bake_energy(l, lambda t: 2 + 9 * k(t))
    n = point((-.45, .9, z + 1.0), 12, AMBER, .15); bake(n, loc=lambda t: (lerp(-.6, .5, smooth(0, D, t)), .9, z + 1.02))
    sparks((.05, -.12, z + .08), hit, hit + .25, 10, (1, .75, .4), (.2, -.6, .5), .7, .2, 2, size=.004); dust((0, -.6, z + .3), (.7, .3, .9), 22, 9, size=.004)
    camera(track((0, (.95, -2.55, z + .75)), (hit, (.35, -2.45, z + .42)), (D, (-.55, -2.15, z + .30))), track((0, (.16, 0, z + .14)), (hit, (.08, 0, z + .14)), (D, (.02, 0, z + .24))), 45, 5.6,
           lambda t: (0, -.1, z + .2), shake=.004, kick=lambda t: .010 * math.exp(-8 * (t - hit)) if t >= hit else 0)

def shot_stack(D, E):
    """Almost still view on the upper channel: the open drawer's wedge, the catch it pushes, the bar and the catch above it, and the top spring.
    Clear gaps at rest; each red part closes the gap above it, bumps its neighbour and carries it up until the spring is squeezed."""
    world((.24, .17, .10), .75, (.46, .36, .24)); macro_room(WARM_WALL, 1.0); rp, tp = E["ripple"], E["top"]
    gap, lv = .09, 2; base = lv * PITCH                                             # gap = 15% of a catch height
    t1, t2 = rp + (tp - rp) * gap / RISE, rp + (tp - rp) * 2 * gap / RISE            # moments of the two bumps
    def pull(t):                                                                     # the wedge touches the catch foot after .41 of travel, top of the slope after .91
        if t < rp: return lerp(.08, .41, clamp(t / rp))
        return .41 + RUN * clamp((t - rp) / (tp - rp)) + .22 * (1 - (1 - clamp((t - tp) / (D + .1 - tp))) ** 2)
    hop = lambda t, a, h: h * abs(ring(t - a, 1, 4, 8))
    first = lambda t: RISE * clamp((t - rp) / (tp - rp))
    second = lambda t: max(0., first(t) - gap) + hop(t, t1, .022) + hop(t, tp, .018)
    third = lambda t: max(0., second(t) - gap) + hop(t, t2, .022) + hop(t, tp, .030)
    r = empty((0, 0, 0)); shell(r)
    for i in range(LEVELS): drawer_clear(r, i, pull if i == lv else still(0), 13)
    for i in range(lv):                                                              # the bars below the open drawer stay down
        catch_bar(empty((0, 0, i * PITCH), r)); link_bar(empty((0, 0, i * PITCH + .67), r))
    z2, z3 = base + .62 + gap, base + .62 + gap + .48 + gap
    for make, z, fn in ((catch_bar, base, first), (link_bar, z2, second), (catch_bar, z3, third)):
        e = empty((0, 0, z), r); make(e); bake(e, loc=lambda t, z=z, fn=fn: (0, 0, z + fn(t)))
        if z == z3: cyl(.145, .02, (0, 0, .63), STEEL(), e, n=32)                     # washer under the spring
    seat, rest = 4.70, 4.70 - (z3 + .64)
    cyl(.155, .05, (0, 0, seat + .025), BRASS(), r, n=36)
    sp = spring(.115, rest, 5, BRASS(), .018, r, (0, 0, seat), (math.pi, 0, 0)); bake(sp, scale=lambda t: (1, 1, (rest - third(t)) / rest))
    for z, w in ((2.6, 48), (3.9, 62)): area((-2.4, -3.0, z), (0, 0, z), w, (1, .84, .62), .9)
    area((2.6, -2.8, 3.5), (0, 0, 3.3), 70, (.66, .84, 1), 1.4); area((.6, -2.4, 1.0), (0, 0, 3.0), 45, (1, .76, .48), .9)
    for z in (2.02, 3.22, 4.42): point((.9, 1.0, z), 6, AMBER, .12)
    l = point((.34, -.55, base + .3), 0, (1, .76, .42), .07)                         # warm glint climbs with the bumps
    bake(l, loc=lambda t: (.34, -.55, lerp(base + .3, 4.35, smooth(rp, tp, t))))
    bake_energy(l, lambda t: 3 + sum(5 * math.exp(-((t - a) / .10) ** 2) for a in (rp, t1, t2, tp)))
    sparks((-.10, -.12, base + .05), rp, rp + .12, 8, (1, .75, .4), (-.2, -.6, .5), .7, .2, 6, size=.004)
    dust((0, -.8, 3.3), (.8, .3, 1.3), 24, 12, size=.005, rise=.10)
    camera(track((0, (.78, -4.20, 3.02)), (D, (.48, -4.02, 3.10))), track((0, (.07, 0, 3.15)), (D, (.05, 0, 3.19))), 45, 5.6, lambda t: (0, -.1, 3.3), shake=.003,
           kick=lambda t: sum(a * math.exp(-10 * (t - b)) for a, b in ((.003, rp), (.004, t1), (.005, t2), (.008, tp)) if t >= b))

def shot_block(D, E):
    world((.10, .16, .18), .8, (.30, .40, .46)); macro_room(PETROL_WALL, -.72); tg, jm = E["tug"], E["jam"]
    def o1(t):
        a = smooth(tg - .05, tg + .24, t) * (1 - smooth(1.05, 1.5, t)); b = smooth(2.05, 2.95, t) * (1 - smooth(3.5, 3.95, t)); c = .35 * smooth(4.1, 4.4, t) + .65 * smooth(jm - .13, jm, t)
        return STOP * clamp(a + b + c - abs(ring(t - tg - .24, .22, 5, 8)) * (1 if t < 1.05 else 0) - abs(ring(t - jm, .34, 5, 7)))
    f = cabinet(empty((0, 0, 0)), [still(0), o1, lambda t: WIDE + .012 * abs(ring(t - jm, 1, 5, 6)), still(0)], 13); h = grip(f[1], 1.4); tremble(h, lambda t: .03 + .10 * o1(t) / STOP)
    three_lights((-.1, 0, 2.1), 1.5); area((-3.0, -2.4, 1.2), (-.7, .6, 1.8), 130, (1, .80, .52), 1.0); area((1.6, -3.6, 3.6), (0, 0, 2.3), 130, (1, .88, .70), 1.0)
    p = point((.25, -.55, 2.85), 0, (1, .80, .5), .07); bake_energy(p, lambda t: 2 + 9 * smooth(3.0, 3.8, t)); q = point((.40, -.55, 1.15), 0, (1, .62, .3), .07); bake_energy(q, lambda t: 3 + 5 * smooth(1.6, 2.4, t) * (1 - smooth(3.2, 4, t)) + 9 * math.exp(-4 * abs(t - jm)))
    for z in (2.15, 3.35): point((.7, 1.0, z), 6, AMBER, .12)
    sparks((0, -.12, 2.39), jm, jm + .12, 12, (1, .75, .4), (-.2, -.7, .2), .8, .3, 4, size=.004); dust((-.2, -.8, 2.1), (1, .4, 1.3), 24, 15, size=.005)
    camera(track((0, (-1.25, -4.55, 2.75)), (2.1, (-.55, -4.10, 2.35)), (3.6, (.15, -3.85, 2.30)), (D, (-.35, -3.45, 2.05))), track((0, (-.26, .1, 1.98)), (2.1, (-.24, .1, 1.88)), (3.6, (-.14, .1, 2.08)), (D, (-.14, .1, 1.94))), 45, 7.0,
           lambda t: (-.1, -.05, 2.0), shake=.005, kick=lambda t: (.022 * math.exp(-8 * (t - jm)) if t >= jm else 0) + (.010 * math.exp(-8 * (t - tg - .24)) if t >= tg + .24 else 0))

def shot_anchor(D, E):
    world((.38, .36, .32), .75, (.60, .70, .78)); st, sn = E["strap"], E["snug"]; wall = 2.80
    office((0, 0, -.32), 1 / ROOM, WARM_WALL, wx=.52, sx=-1.4, wz=2.25, side=wall * ROOM)
    o2 = lambda t: 1.3 * smooth(1.75, D + .1, t); r = empty((0, 0, 0)); cabinet_clear(r, [still(0), still(0), o2, still(0)], 13); y = -.02
    M, top = DARK(), 4.83                                                          # dark steel strap, buckle on the cabinet, plate on the wall
    X = wall - .075                                                                # the strap end lies flat on the wall plate here
    path = lambda q: [(a, y, b) for a, b in q]
    free = [(1.38, 5.10), (1.70, 4.92), (1.96, 5.30), (2.20, 5.58), (2.37, 5.72), (2.37, 5.96)]
    slack = [(1.38, 5.10), (1.70, 4.92), (1.98, 5.25), (2.40, 5.44), (X, 5.36), (X, 5.60)]
    taut = [(1.02, 5.16), (1.70, 4.92), (2.04, 5.06), (2.40, 5.21), (X, 5.36), (X, 5.60)]
    buzz = [(a, b + (.10 if j in (2, 3) else 0)) for j, (a, b) in enumerate(free)]
    at, tight = lambda t: smooth(st - .25, st + .18, t), lambda t: smooth(sn - .32, sn, t); tug = lambda t: abs(ring(t - sn, 1, 4, 5)) + .7 * abs(ring(t - sn - .75, 1, 4, 5))
    s = strap([path(free), path(slack), path(taut), path(buzz)], .24, M, None, .028); bake_keys(s, [lambda t: at(t) * (1 - tight(t)), tight, lambda t: .7 * tug(t)])
    box((.50, .40, .035), (1.72, y + .06, top + .018), STEEL(), r, .01)
    for sg in (-1, 1):
        box((.20, .035, .17), (1.70, y + sg * .15, top + .10), STEEL(), r, .01)
        for x in (1.53, 1.91): cyl(.035, .035, (x, y + .06 + sg * .15, top + .05), BRASS(), r, n=6)
    for dz in (-.055, .075): cyl(.026, .34, (1.70, y, top + .09 + dz), BRASS(), r, (math.pi / 2, 0, 0), 18)
    box((.05, .52, .64), (wall - .03, y, 5.42), STEEL(), None, .012)                # wall plate with four corner screws
    for sg in (-1, 1):
        for dz in (-.25, .25): cyl(.034, .03, (wall - .065, y + sg * .20, 5.42 + dz), BRASS(), None, (0, math.pi / 2, 0), 16)
    drive = lambda t: smooth(st + .26, sn - .04, t)                                # one large brass bolt goes through the strap into the plate
    bolt = lambda t: (lerp(2.37, X, at(t)) - .060 - .10 * (1 - drive(t)), y, lerp(5.84, 5.48, at(t)))
    b0 = empty(bolt(0)); cyl(.105, .07, (0, 0, 0), BRASS(), b0, (0, math.pi / 2, 0), 6); cyl(.140, .016, (.036, 0, 0), BRASS(), b0, (0, math.pi / 2, 0), 32); cyl(.035, .20, (.13, 0, 0), STEEL(), b0, (0, math.pi / 2, 0), 16)
    disc_ = cyl(.045, .012, (-.038, 0, 0), DARK(), b0, (0, math.pi / 2, 0), 6)
    bake(b0, loc=bolt, rot=lambda t: (13 * drive(t), 0, 0))
    up = (0, math.pi, -math.pi / 2)
    a = hand(None, (2.3, y, 5.9), up, 1.25, (-.75, -.80, -1.6), True)               # fingertips set the bolt and the strap end on the plate, then leave upwards
    def press(t):
        x, q, z = bolt(min(t, st + .22)); k = smooth(st + .22, sn + .02, t)
        return (x - .045 - .95 * k, q - 1.0 * k, z + .28 + 2.7 * k)
    bake(a, loc=press)
    b = hand(None, (1.38, y, 5.10), up, 1.25, (-.60, -1.02, -1.85))                  # pulls the tail through the buckle
    bake(b, loc=lambda t: (lerp(1.38, 1.02, tight(t)) - .05 * tug(t), y, lerp(5.10, 5.16, tight(t)) + .02 * tug(t)), rot=lambda t: (up[0], up[1] + .18 * tight(t) + .05 * wob(t, 2, 5), up[2]))
    lathe([(.16, 0), (.20, .03), (.25, .40), (.27, .42), (.23, .42), (.001, .38)], CREAMY(), r, (.35, 1.05, top), n=28)
    for j in range(9): q = j * 2.4; ball(.26, (.35 + .16 * math.cos(q), 1.05 + .14 * math.sin(q), top + .62 + .04 * j), mat("vinyl", (.06, .26 + .01 * j, .10), .5), r, (.30, .12, 1.1), (.5 * math.sin(q), .6 * math.cos(q), q), 14)
    area((-3.0, -5.0, 7.4), (1.2, 0, 4.3), 720, (1, .87, .68), 1.8); area((1.5, -5.4, 3.4), (.9, 0, 3.4), 330, (.72, .88, 1), 2); area((1.4, 4.6, 7.2), (1.8, .2, 4.9), 260, (.62, .84, 1), 1.6)
    l = point((.4, -.7, 3.2), 0, (1, .72, .4), .1); bake_energy(l, lambda t: 9 + 14 * smooth(1.9, 2.6, t)); point((2.53, -.35, 4.2), 9, (1, .8, .55), .1); point((2.15, -.75, 5.75), 7, (1, .82, .58), .1)
    dust((1.2, -1.5, 4.4), (1.3, .8, 1.2), 22, 19, (1, .9, .7), .006)
    # starts on strap and wall plate, then draws back until red column, gap, strap and plate share the frame
    camera(track((0, (-1.0, -5.20, 5.90)), (sn + .25, (-1.0, -5.45, 5.80)), (D, (-1.0, -7.70, 5.50))), track((0, (1.85, .2, 4.35)), (sn + .25, (1.81, .2, 4.35)), (D, (1.40, .2, 3.90))), 45, 7.0, lambda t: (1.7, -.05, 4.9), shake=.005,
           kick=lambda t: .012 * math.exp(-7 * (t - sn)) if t >= sn else 0)

def shot_close(D, E):
    """Side section of the whole cabinet: one hard shove sends the open drawer home in the first half second, its steel block leaves the channel,
    the red bars drop one after another, the closed cabinet is held, then the last second returns to the first frame of the hook."""
    world((.05, .10, .11), .7, (.20, .24, .24)); front_office(); rl, fa = E["release"], E["fall"]
    home, back = E["push"] + .26, D - 1.13                                          # drawer flush, camera leaves for the hook framing
    dim = lambda t: 1 - smooth(back, D - .2, t)                                     # extra lamps fade so that the last frame has the light of the first
    close_corner(dim)
    box((.04, 24, 12), (-9.49, -4, 6.28), mat("concrete", (.58, .43, .27), .85, scale=2), None, 0)     # warm plaster behind the teal cabinet, never seen from the hook framing
    o1 = lambda t: STOP * .6 * (1 - smooth(rl, rl + .12, t)) + START * smooth(D - .40, D - .10, t)
    shut = lambda t: WIDE * (1 - smooth(-.05, home, t))                             # already moving on the first frame, half in at .25 s
    o2 = lambda t: shut(t) + .022 * abs(ring(t - home, 1, 4, 9))
    opens = [still(0), o1, o2, still(0)]; r = front_root(); shell(r); close_column(r, o1, shut, home, fa)
    f = [drawer(r, i, opens[i], 11) for i in range(LEVELS)]
    # lower hand: lets go of the stubborn handle at once, comes back to it for the restart
    g = grip(f[1]); on, over, away = (0, -.18, 0), (0, -.26, .24), (-3.2, -2.4, -.6)
    bake(g, loc=track((0, on), (rl, on), (rl + .13, over), (rl + .60, away), (D - 1.50, away), (D - .80, over), (D - .50, on)),
         rot=lambda t: (.027 * wob(t - D, 3, 7), .015 * wob(t - D, 5, 8), .015 * wob(t - D, 8, 6)))
    # upper hand: flat palm on the front of the open drawer, drives it home, rests a moment, then leaves to the left
    p = hand(None, (.62, -WIDE, .98), (0, 0, 0), 1.5, (-.35, -1.25, -.60), True)
    def palm(t):
        a, b = smooth(home + .14, home + .50, t), smooth(home + .28, home + 1.0, t)
        return (.62 - 3.2 * b, -o2(t) - .03 - .35 * a - 2.6 * b, .98 - .5 * b)
    bake(p, loc=palm, rot=lambda t: (-.06 * smooth(0, .25, t) * (1 - smooth(home, home + .25, t)), 0, 0))
    front_lights()
    for loc, aim, e, c in (((5.0, -4.2, 3.3), (.8, .2, .9), 400, (1, .87, .68)), ((.8, -5.8, 2.9), (0, -.6, 1.2), 120, (1, .80, .54)),
                           ((-3.5, 3.5, 3.8), (0, .5, 1.0), 220, (.45, .75, 1)), ((4.6, 1.2, 2.4), (.9, .7, .9), 200, (1, .93, .80))):
        l = area(loc, aim, e, c, 1.5); bake_energy(l, lambda t, e=e: e * dim(t))
    # warm light climbs with the falling bars, then runs down the whole settled column
    q = point((1.35, .45, 1.0), 0, (1, .72, .40), .09)
    bake(q, loc=lambda t: (1.35, .45, lerp(lerp(.9, 2.2, smooth(home - .15, fa, t)), -1.0, smooth(fa + .15, back + .1, t))))
    bake_energy(q, lambda t: (8 + 14 * smooth(.2, home, t)) * dim(t))
    dust((.6, -1.2, .8), (1.3, .7, 1.3), 20, 3, (1, .8, .55), .005, -.05)
    # near-profile view: drawer travel runs across the picture, the four fronts line up on one edge
    camera(track((0, (6.70, -3.05, 1.75)), (fa, (5.90, -2.60, 1.60)), (back, (5.30, -3.25, 1.35)), (D, CAM0)),
           track((0, (.60, -.50, .55)), (fa, (.60, .15, .60)), (back, (.55, .12, .55)), (D, TGT0)), 45, 4.0,
           track((0, (.80, -.60, 1.1)), (fa, (.88, .50, 1.1)), (back, (.85, .40, .8)), (D - .25, (0, -.2, 0))), shake=.004,
           kick=lambda t: .022 * math.exp(-8 * (t - home)) + (.008 * math.exp(-9 * (t - fa)) if t >= fa else 0) if t >= home else 0)

def drawer_clear(r, i, o, folders=13, front=True):
    """Drawer whose steel block ends clear of the red column while it is shut: the nose starts at x = .24, the bars end at x = .17.
    It meets the catch after .39 of travel."""
    z = i * PITCH; d = empty((0, 0, z), r); bake(d, loc=lambda t: (-o(t), 0, z)); C = CREAMY()
    for y in (.25, 1.45): box((2.62, .04, .62), (.69, y, .29), C, d, .01)
    box((2.62, 1.2, .035), (.69, .85, -.01), C, d, 0); box((.04, 1.2, .62), (1.98, .85, .29), C, d, .01)
    box((2.60, .05, .035), (.69, .25, .615), STEEL(), d, .01)
    box((2.45, .012, .025), (.69, .226, .36), TEAL2(), d, .003)
    for j in range(8): ball(.030, (-.45 + j * .32, .178, .50), BRASS(), d, n=12)
    s, e = .24, 2.05
    prism([(s, 0), (e, 0), (e, RISE), (s + RUN, RISE)], .20, STEEL(), d, bevel=.008)
    box((1.06, .15, .24), (1.395, .17, .17), DARK(), d, .01)
    for x in (.88, 1.22, 1.57, 1.90): disc(.050, .03, BRASS(), d, (x, -.105, .18), 6); disc(.070, .012, DARK(), d, (x, -.101, .18), 24)
    rnd = random.Random(i * 7 + 2); cols = [(.86, .64, .30), (.84, .72, .48), (.20, .46, .48), (.88, .78, .58), (.34, .46, .26)]
    for j in range(folders):
        x, h, m = -.45 + j * 2.3 / folders, rnd.uniform(.76, .86), mat("vinyl", cols[int(rnd.random() * 5)], .75)
        box((.045, 1.0, h), (x, .84, .02 + h / 2), m, d, .006, (0, rnd.uniform(-.05, .05), 0)); box((.05, .22, .07), (x, rnd.uniform(.45, 1.2), .04 + h), m, d, .006)
    return face(d) if front else None

def cabinet_clear(r, pulls, folders=13):
    """Cabinet with drawer_clear drawers. pulls = travel of each drawer from shut; the catch starts to rise after .41."""
    shell(r); column(r, [lambda t, p=p: p(t) - .39 for p in pulls])
    return [drawer_clear(r, i, pulls[i], folders) for i in range(LEVELS)]

def close_column(r, o1, shut, home, land):
    """Red bars for the last shot. The catch of the closing drawer rides down its wedge and is home with the drawer;
    the bar above follows at once, the top catch falls last and lands at `land`. Each bar stays above the one below it."""
    fall = lambda t, a, b: 1 - clamp((t - a) / (b - a)) ** 2
    hop = lambda t, a, h: h * abs(ring(t - a, 1, 4, 8))
    mid = home + .12
    low = lambda t: offsets([0., o1(t), 0., 0.])
    up = [lambda t: low(t)[0], lambda t: low(t)[1], lambda t: low(t)[2], lambda t: low(t)[3],
          lambda t: lift(shut(t)) + hop(t, home, .020),
          lambda t: (RISE - GAP) * fall(t, home - .14, mid) + hop(t, mid, .035),
          lambda t: (RISE - 2 * GAP) * fall(t, mid - .04, land) + hop(t, land, .045)]
    for i in range(LEVELS):
        for j in range(2 if i < LEVELS - 1 else 1):
            k, z = 2 * i + j, i * PITCH + (.67 if j else 0)
            e = empty((0, 0, z), r)
            if j: link_bar(e)
            else: catch_bar(e)
            bake(e, loc=lambda t, k=k, z=z: (0, 0, z + up[k](t)))

def close_corner(dim):
    """Left side of the office, seen only from the side view: panelled wall, framed picture and a lit floor lamp."""
    fl, x = -2.02, -9.5; W, DW, B = OAK(), mat("wood", (.16, .075, .03), .6, scale=3), BRASS()
    box((.2, 24, 15), (x - .1, -4, fl + 7), mat("concrete", PETROL_WALL, .85, scale=2), None, 0)
    box((.12, 24, 2.2), (x + .05, -4, fl + 1.1), W, None, 0); box((.24, 24, .14), (x + .08, -4, fl + 2.28), DW, None, .02)
    for j in range(8): box((.06, .08, 2.0), (x + .13, 5.0 - j * 1.5, fl + 1.1), DW, None, .01)
    box((.10, 2.3, 1.7), (x + .06, -.9, 2.5), B, None, .03); box((.10, 2.0, 1.4), (x + .09, -.9, 2.5), CREAMY(), None, .01)
    box((.10, 1.6, .5), (x + .11, -.9, 2.2), mat("vinyl", (.10, .34, .32), .7), None, .01); disc_ = ball(.20, (x + .14, -.5, 2.75), mat("vinyl", (.85, .60, .22), .6), None, (.2, 1, 1), n=20)
    p = (-6.5, 1.8)
    lathe([(.001, 0), (.62, 0), (.64, .05), (.20, .13), (.07, .22), (.001, .22)], B, None, (p[0], p[1], fl), n=36)
    cyl(.055, 4.3, (p[0], p[1], fl + 2.25), B, None, n=16); ball(.11, (p[0], p[1], fl + 4.42), B, None, n=16)
    lathe([(.86, 0), (.84, .02), (.55, 1.12), (.53, 1.12)], mat("emit", (1, .68, .34), emit=1.5), None, (p[0], p[1], fl + 4.3), n=36)
    for rr, z in ((.875, 0), (.565, 1.12)): lathe([(rr - .02, -.03), (rr, -.03), (rr, .03), (rr - .02, .03)], B, None, (p[0], p[1], fl + 4.3 + z), n=36)
    l = point((p[0] + .2, p[1] - 1.0, fl + 4.0), 0, AMBER, .3); bake_energy(l, lambda t: 170 * dim(t))
    a = area((-3.0, -4.5, 4.5), (x, 1.5, .8), 0, (1, .84, .62), 2.0); bake_energy(a, lambda t: 420 * dim(t))
