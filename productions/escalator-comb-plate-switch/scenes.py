"""Scenes of escalator-comb-plate-switch, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
PI = math.pi
P = .11                      # pitch of grooves and teeth in the macro comb
STEP = .9                    # length of one macro step
SPEED = .8                   # belt speed, shared by the hook and the end of the last shot
CHIP_X, CHIP_Y = .11, -.46   # place of the grey trinket on the first frame of the film
HOOK_CAM = (0, .12, 0, 2.75, -.28, .78)
TOOTH = [(0, -.06), (.03, -.075), (.6, -.075), (.6, .10), (.42, .10), (.02, -.025)]
TIP = [(-.008, -.062), (.03, -.08), (.17, -.08), (.17, .029), (.018, -.018)]
# toy escalator, going down towards +X
ZU, X1, X2, FLAT, TURN = 1.3, -.95, .95, .8, .42
INC = math.hypot(X2 - X1, ZU)
LOOP = 2 * (2 * FLAT + INC) + 2 * PI * TURN
NSTEP = 26
PITCH = LOOP / NSTEP
CS = .67                     # scale of the comb inside the toy escalator


# --- materials ---------------------------------------------------------------
def yellow(): return mat("paint", (.95, .62, .03), .4)
def petrol(): return mat("paint", (.022, .115, .145), .45)
def petrol_light(): return mat("paint", (.05, .22, .26), .45)
def cream(): return mat("paint", (.80, .68, .50), .5)
def tread_metal(): return mat("metal", (.62, .65, .68), .42)
def grey(): return mat("concrete", (.42, .43, .45), .7, scale=9)
def oak(): return mat("wood", (.36, .18, .07), .5, scale=3)
def walnut(): return mat("wood", (.17, .08, .035), .55, scale=3)
def rubber(): return mat("vinyl", (.02, .022, .025), .5)
def sky(): return mat("emit", (.33, .60, .92), emit=1.15)
def glow(): return own("amberglow", AMBER, 1., 5., .4)


# --- small tools -------------------------------------------------------------
def eye(q):
    return (q[0] + q[3] * math.sin(q[4]) * math.cos(q[5]), q[1] - q[3] * math.cos(q[4]) * math.cos(q[5]), q[2] + q[3] * math.sin(q[5]))

def orbit(fn, lens=45, fstop=4.5, shake=.002, seed=1, kick=None):
    """fn(t) -> (target x, y, z, distance, azimuth, elevation)."""
    camera(lambda t: eye(fn(t)), lambda t: tuple(fn(t)[:3]), lens, fstop, None, shake, seed, kick)

def stopping(v, a, b):
    """Distance travelled at speed v that brakes evenly to zero between a and b."""
    def fn(t):
        x = clamp((t - a) / (b - a))
        return v * min(t, a) + v * (b - a) * (x - x * x / 2)
    return fn

def circ(r, n=48): return [(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)]

def sector(r0, r1, a0, a1, n=14):
    a = [math.radians(lerp(a0, a1, i / n)) for i in range(n + 1)]
    return [(r1 * math.cos(q), r1 * math.sin(q)) for q in a] + [(r0 * math.cos(q), r0 * math.sin(q)) for q in reversed(a)]

def screw(loc, m=None, parent=None, r=.035, axis="z"):
    rot = {"z": (0, 0, 0), "y": (PI / 2, 0, 0), "x": (0, PI / 2, 0)}[axis]
    cyl(r, .022, loc, m or BRASS(), parent, rot, 14)

def window(x, y, z, w, h, frame, nx=2, nz=2):
    box((w, .04, h), (x, y, z), sky(), None, 0)
    for i in range(nx + 1): box((.06, .09, h + .06), (x - w / 2 + w * i / nx, y - .04, z), frame, None, .01)
    for i in range(nz + 1): box((w + .06, .09, .06), (x, y - .04, z - h / 2 + h * i / nz), frame, None, .01)

def pendant(x, y, z, top, power=26, s=1.):
    tube([(x, y, z + .1), (x, y, top)], .012, DARK(), None, 8)
    lathe([(.20 * s, 0), (.19 * s, .04 * s), (.08 * s, .17 * s), (.03 * s, .22 * s)], BRASS(), None, (x, y, z), n=28)
    ball(.075 * s, (x, y, z + .01), mat("emit", (1, .72, .38), emit=5.), n=16)
    point((x, y - .1, z - .15), power, (1, .70, .40), .12)

def plant(x, y, z, s=1.):
    lathe([(.11 * s, 0), (.16 * s, .24 * s), (.17 * s, .28 * s), (.13 * s, .28 * s)], cream(), None, (x, y, z), n=24)
    for i in range(7):
        a = i * .9
        capsule(.05 * s, .012 * s, .42 * s, (x, y, z + .26 * s), mat("vinyl", (.07, .30, .13), .5), None, (PI - .55 * math.cos(a), .55 * math.sin(a), 0), 10)


# --- the comb, the plate that carries it, and the grooved steps ----------------
def tread_poly(n, p, gw, g, base, edge, cut=False):
    """Grooved section of a step, one groove for each tooth. cut: open the last groove towards the camera."""
    h, xl = gw / 2, (n - 1) / 2 * p
    w = n * p / 2 + edge
    pts = [(-w, -base), (xl + h, -base), (xl + h, -g)] if cut else [(-w, -base), (w, -base), (w, 0)]
    for i in reversed(range(n)):
        x = (i - (n - 1) / 2) * p
        if not (cut and i == n - 1): pts += [(x + h, 0), (x + h, -g)]
        pts += [(x - h, -g), (x - h, 0)]
    return pts + [(-w, 0)]

def comb(parent, shift):
    """Teeth on a steel bar, screwed to the vermilion plate. Tips at y=0, belt runs towards +Y, plate slides along +Y."""
    g = empty((0, 0, 0), parent)
    bake(g, loc=lambda t: (0, shift(t), .06 * shift(t)))
    for i in range(11):
        x = (i - 5) * P
        prism(TOOTH, .036, tread_metal(), g, (x, 0, 0), (0, 0, PI / 2), .004)
        prism(TIP, .044, yellow(), g, (x, 0, 0), (0, 0, PI / 2), .004)
    box((1.28, .20, .09), (0, .515, .06), STEEL(), g, .012)
    prism([(-.64, .62), (.64, .62), (.64, .95), (1.05, .95), (1.05, 1.8), (-1.05, 1.8), (-1.05, .95), (-.64, .95)], .105, SAFE(), g, (0, 0, .0675), (-PI / 2, 0, 0), .012)
    box((1.24, .045, .014), (0, .665, .124), yellow(), g, .004)
    for j in range(5): box((1.86, .035, .016), (0, 1.06 + j * .105, .125), SAFE(), g, .006)
    for i in range(5): screw((-.5 + i * .25, .515, .108), BRASS(), g, .032)
    for x in (-.94, .94): screw((x, .995, .124), BRASS(), g, .036)
    for x in (-.45, 0, .45): screw((x, .83, .124), BRASS(), g, .04)
    return g

def treads(parent, travel, idx, cut=False):
    """Row of flat steps gliding along +Y."""
    poly = tread_poly(11, P, .06, .11, .2, .035, cut)
    for i in idx:
        e = empty((0, i * STEP, 0), parent)
        bake(e, loc=lambda t, i=i: (0, i * STEP + travel(t), 0))
        prism(poly, STEP - .022, tread_metal(), e, bevel=.004)
        for sg in ((-1,) if cut else (-1, 1)): box((.034, STEP - .05, .012), (sg * .622, 0, .003), yellow(), e, .003)
        if cut:
            for x in (.46, -.45): prism([(-.07, -.53), (.07, -.53), (.38, -.2), (-.38, -.2)], .05, petrol_light(), e, (x, 0, 0), (0, 0, PI / 2), .01)
            cyl(.03, 1.1, (.03, 0, -.52), STEEL(), e, (0, PI / 2, 0), 14)
            cyl(.112, .08, (.56, 0, -.52), rubber(), e, (0, PI / 2, 0), 28)
            cyl(.05, .10, (.565, 0, -.52), BRASS(), e, (0, PI / 2, 0), 18)
            box((.06, .10, .09), (.50, -.33, -.245), BRASS(), e, .01)

def trinket(loc, rot=None):
    """Hard little grey charm; its lug hangs in one groove."""
    r = empty((CHIP_X, CHIP_Y, 0))
    lathe([(.062, .006), (.10, .045), (.088, .115), (.035, .15)], grey(), r, n=6, sharp=True)
    box((.044, .11, .075), (0, .045, -.028), grey(), r, .008)
    tube([(.042 * math.cos(a * PI / 8), 0, .185 + .042 * math.sin(a * PI / 8)) for a in range(17)], .010, STEEL(), r, 8)
    bake(r, loc=loc, rot=rot)
    return r

def hook_set(travel, shift, idx):
    """Everything around the macro comb: used by the first and the last shot, so the loop closes."""
    world((.10, .16, .18), .8, (.42, .46, .46))
    comb(None, shift)
    treads(None, travel, idx)
    F, S = petrol(), STEEL()
    for sg in (-1, 1):
        box((2.82, 6.945, .3), (sg * 2.09, -2.5275, -.03), F, None, .012)
        box((2.44, .9, .3), (sg * 2.28, 1.40, -.03), F, None, .01)
        box((.022, 6.9, .34), (sg * .667, -2.52, -.02), S, None, .004)
        for i in range(6): box((.05, 6.7, .016), (sg * (.84 + i * .17), -2.55, .124), petrol_light(), None, .006)
        for j in range(8): screw((sg * .752, .72 - j * .55, .124), BRASS(), None, .03)
        box((.37, .62, .02), (sg * .86, 1.10, -.13), glow(), None, 0)
        for j in range(3): screw((sg * 1.28, 1.02 + j * .22, .124), BRASS(), None, .035)
    box((7, 9, .09), (0, 6.12, .175), F, None, .01)
    box((7, .06, .10), (0, 1.60, .178), S, None, .012)
    for i in range(11): screw((-1.5 + i * .3, 1.72, .222), BRASS(), None, .03)
    for i in range(14): box((7, .05, .014), (0, 1.90 + i * .26, .224), petrol_light(), None, .005)
    box((8, 14, .1), (0, 0, -.75), DARK(), None, 0)
    box((16, .2, 8), (0, 9.5, 3), cream(), None, 0)
    three_lights((0, .2, 0), 1.7, 1.2)
    area((-1.3, -.9, 3.3), (0, .3, 0), 175, (1, .90, .76), 1.1)
    area((2.4, 1.8, 2.6), (.2, .5, 0), 90, (.62, .82, 1), 1.0)

def side_set(travel, shift, idx, wall, pit, frame):
    """The same comb seen from the side and cut open: belt runs towards +X."""
    r = empty((0, 0, 0), None, (0, 0, -PI / 2))
    comb(r, shift)
    treads(r, travel, idx, True)
    F, S = petrol(), STEEL()
    box((10, .03, .55), (0, .672, -.05), S, None, .005)
    box((10, 1.5, .3), (0, 1.44, 0), F, None, .01)
    box((5, 3.3, .09), (4.12, .55, .175), F, None, .01)
    box((.06, 3.3, .10), (1.60, .55, .178), S, None, .012)
    for i in range(4): screw((1.8 + i * .4, -1.104, .175), BRASS(), None, .026, "y")
    for i in range(6):
        x = -4.0 + i * 1.6
        box((1.5, .03, 1.7), (x + .8, 1.02, 1.03), glassy(), None, .01)
        cyl(.035, 1.85, (x, 1.0, 1.05), BRASS(), None, n=16)
        box((.14, .14, .08), (x, 1.0, .19), S, None, .02)
    tube([(-6, 1.0, 1.99), (6, 1.0, 1.99)], .085, rubber(), None, 14)
    box((10, .06, .05), (0, 1.0, 1.89), BRASS(), None, .01)
    box((12, .12, 3.4), (0, .92, -1.88), mat("concrete", pit, .85, scale=3), None, 0)
    for y in (-.56, .5): box((10, .12, .06), (0, y, -.665), S, None, .01)
    for z in (-1.02, -1.60): box((10, .10, .12), (0, .78, z), petrol_light(), None, .015)
    for i in range(9): box((.07, .08, .75), (-3.6 + i * .9, .77, -1.31), petrol_light(), None, .01, (0, .62 * (-1) ** i, 0))
    for i in range(8):
        x = -4.1 + i * 1.2
        box((.08, .10, 1.0), (x, -.50, -1.19), petrol_light(), None, .012)
        screw((x, -.56, -.80), BRASS(), None, .026, "y")
    box((12, 2.8, .2), (0, -.35, -1.78), mat("concrete", (.30, .27, .23), .8), None, .01)
    for i in range(12): box((.96, .22, .42), (-5.5 + i * 1.0, -1.72, -2.12), mat("concrete", (.36, .25, .16), .85, scale=5), None, .03)
    for i in range(12): box((.96, .22, .42), (-5.0 + i * 1.0, -1.72, -2.58), mat("concrete", (.32, .22, .14), .85, scale=5), None, .03)
    box((18, .2, 10), (0, 4.5, 3), mat("concrete", wall, .85, scale=2), None, 0)
    for x in (-3.5, -1.1, 1.3, 3.7): window(x, 4.36, 2.1, 1.35, 2.5, frame)
    return r

def side_lights(x, warm=1.):
    area((x - 2.8, -4.6, 3.6), (x, -.3, 0), 430 * warm, (1, .88, .72), 1.6)
    area((x + 3.2, -4.0, 1.4), (x, -.3, -.2), 210, (.55, .78, 1), 1.8)
    area((x + .6, 2.6, 3.4), (x, 0, .1), 190, (1, .74, .46), 1.2)
    area((x, .2, 3.6), (x, 4.4, 2.0), 230, (1, .90, .76), 2.)


# --- soft clog ----------------------------------------------------------------
def clog(parent, loc, rot=(0, 0, 0), scale=(1, 1, 1), leg=False, squash=None):
    """Child's soft foam clog, toe towards +X, sole on z=0."""
    r = empty(loc, parent, rot)
    r.scale = scale
    B, C = mat("vinyl", (.13, .47, .78), .5), mat("vinyl", (.86, .80, .68), .55)
    prism([(-.72, .05), (-.66, 0), (.36, 0), (.36, .17), (-.74, .17)], .58, C, r, bevel=.035)
    toe = empty((.34, 0, .04), r)
    prism([(-.03, -.035), (.16, -.035), (.33, .0), (.40, .06), (.36, .13), (-.03, .13)], .54, C, toe, bevel=.03)
    ball(.36, (.08, 0, .24), B, toe, (.90, .82, .66))
    ball(.10, (.33, 0, .045), C, toe, (1.0, 2.3, .6), n=20)
    ball(.5, (.16, 0, .36), B, r, (.86, .60, .56))
    ball(.36, (-.42, 0, .34), B, r, (.92, .80, .72))
    tube([(-.10, -.32, .43), (-.42, -.34, .52), (-.72, -.24, .50), (-.80, 0, .49), (-.72, .24, .50), (-.42, .34, .52), (-.10, .32, .43)], .042, C, r, 12)
    for sg in (-1, 1): ball(.055, (-.10, sg * .335, .43), BRASS(), r, (1, .5, 1), n=16)
    for x, z in ((.10, .46), (.24, .47), (.38, .43), (.17, .36), (.31, .34)):
        d = .30 * math.sqrt(max(0, 1 - ((x - .16) / .43) ** 2 - ((z - .36) / .28) ** 2))
        for sg in (-1, 1): ball(.034, (x, sg * d, z), rubber(), r, (1, .4, 1), n=14)
    if leg:
        lathe([(.20, .45), (.19, .8), (.205, 1.22)], C, r, (-.32, 0, 0), n=32)
        for z in (.86, .98, 1.10): lathe([(.20, -.025), (.213, 0), (.20, .025)], mat("vinyl", (.10, .40, .30), .6), r, (-.32, 0, z), n=32)
        lathe([(.25, 1.20), (.315, 1.19), (.325, 1.24), (.325, 1.36), (.30, 1.38), (.31, 2.2), (.36, 4.2)], mat("vinyl", (.12, .36, .22), .65), r, (-.32, 0, 0), n=36)
    if squash:
        bake(toe, scale=lambda t: (1 - .30 * squash(t), 1 + .07 * squash(t), 1 + .17 * squash(t)), rot=lambda t: (0, .13 * squash(t), 0))
    return r


# --- switch box and motor -------------------------------------------------------
def switch_box(loc, scale, press):
    """Cut-open switch. Origin at the resting face of its button, housing towards +X. press(t) 0..1."""
    r = empty(loc)
    r.scale = (scale,) * 3
    X = (0, PI / 2, 0)
    plate(rrect(.9, 1.0, .08), rrect(.74, .84, .05), .5, cream(), r, (.57, 0, 0), .012)
    box((.86, .04, .96), (.57, .23, 0), petrol_light(), r, .01)
    s = empty((0, 0, 0), r)
    bake(s, loc=lambda t: (.16 * press(t), 0, 0))
    cyl(.10, .20, (.10, 0, 0), BRASS(), s, X, 28)
    cyl(.035, .62, (.48, 0, 0), STEEL(), s, X, 18)
    box((.05, .13, .50), (.40, 0, 0), BRASS(), s, .012)
    cyl(.10, .03, (.545, 0, 0), STEEL(), s, X, 24)
    for sg in (-1, 1):
        cyl(.045, .03, (.372, 0, sg * .19), STEEL(), s, X, 16)
        box((.05, .15, .12), (.333, 0, sg * .19), BRASS(), r, .012)
        box((.04, .11, .22), (.333, 0, sg * .33), STEEL(), r, .01)
        box((.14, .16, .10), (.76, .10, sg * .30), walnut(), r, .015)
        screw((.76, .01, sg * .30), BRASS(), r, .035, "y")
    cyl(.15, .05, (.145, 0, 0), STEEL(), r, X, 28)
    sp = spring(.075, .37, 6, STEEL(), .014, r, (.94, 0, 0), (0, -PI / 2, 0))
    bake(sp, scale=lambda t: (1, 1, (.37 - .16 * press(t)) / .37))
    for x in (.17, .97):
        for z in (-.45, .45): screw((x, -.255, z), BRASS(), r, .026, "y")
    cyl(.085, .16, (.85, 0, -.56), BRASS(), r, n=6)
    return r

def motor(loc, scale, ang, rot=(0, 0, 0)):
    """Chunky toy motor, shaft towards local +X."""
    r = empty(loc, None, rot)
    r.scale = (scale,) * 3
    X, T = (0, PI / 2, 0), mat("paint", (.05, .31, .34), .4)
    lathe([(.30, -.62), (.44, -.58), (.46, -.5), (.46, .5), (.44, .58), (.30, .62)], T, r, rot=X)
    for i in range(9): cyl(.505, .035, (-.44 + i * .11, 0, 0), T, r, X, 44)
    lathe([(.46, -.60), (.46, -.80), (.36, -.88), (.10, -.89)][::-1], DARK(), r, rot=X)
    cyl(.33, .07, (.63, 0, 0), STEEL(), r, X)
    for i in range(6): screw((.67, .25 * math.cos(i * PI / 3), .25 * math.sin(i * PI / 3)), BRASS(), r, .035, "x")
    for x in (-.36, .36):
        box((.24, .84, .09), (x, 0, -.51), T, r, .02)
        for y in (-.36, .36): cyl(.045, .06, (x, y, -.445), BRASS(), r, n=6)
    box((1.6, 1.0, .10), (0, 0, -.60), STEEL(), r, .015)
    box((.42, .36, .22), (-.2, 0, .57), T, r, .03)
    box((.46, .40, .04), (-.2, 0, .69), cream(), r, .012)
    for x in (-.36, -.04): screw((x, -.13, .715), BRASS(), r, .025)
    tube([(.3 + .07 * math.cos(a * PI / 8), 0, .60 + .07 * math.sin(a * PI / 8)) for a in range(17)], .02, BRASS(), r, 10)
    s = empty((.68, 0, 0), r)
    bake(s, rot=lambda t: (ang(t), 0, 0))
    cyl(.07, .52, (.24, 0, 0), STEEL(), s, X, 20)
    cyl(.31, .09, (.17, 0, 0), DARK(), s, X)
    cyl(.27, .03, (.23, 0, 0), STEEL(), s, X)
    for i in range(6): cyl(.042, .05, (.255, .19 * math.cos(i * PI / 3), .19 * math.sin(i * PI / 3)), BRASS(), s, X, 6)
    gear(.16, .13, 12, BRASS(), s, (.42, 0, 0), (0, 0, PI / 2), .2)
    return r


# --- the whole toy escalator ------------------------------------------------------
def loop_at(s):
    """Place on the closed step loop: x, z and turn of the step around Y."""
    n = math.floor(s / LOOP)
    s, a = s - n * LOOP, 2 * PI * n
    xa, xb, low = X1 - FLAT, X2 + FLAT, 2 * TURN
    if s < FLAT: return xa + s, ZU, a
    s -= FLAT
    if s < INC: return lerp(X1, X2, s / INC), ZU * (1 - s / INC), a
    s -= INC
    if s < FLAT: return X2 + s, 0, a
    s -= FLAT
    if s < PI * TURN: q = s / TURN; return xb + TURN * math.sin(q), -TURN + TURN * math.cos(q), a + q
    s -= PI * TURN
    if s < FLAT: return xb - s, -low, a + PI
    s -= FLAT
    if s < INC: return lerp(X2, X1, s / INC), ZU * s / INC - low, a + PI
    s -= INC
    if s < FLAT: return X1 - s, ZU - low, a + PI
    s -= FLAT
    q = PI + s / TURN
    return xa + TURN * math.sin(q), ZU - TURN + TURN * math.cos(q), a + q

def band(lo, hi, x=1.45): return [(-x, ZU + lo), (X1, ZU + lo), (X2, lo), (x, lo), (x, hi), (X2, hi), (X1, ZU + hi), (-x, ZU + hi)]

def drive_wheel(loc, ang):
    w = empty(loc)
    bake(w, rot=lambda t: (0, ang(t), 0))
    gear(.35, .05, 22, DARK(), w, (0, .09, 0))
    plate(circ(.37), circ(.285), .11, STEEL(), w, (0, 0, 0), .012)
    for i in range(6):
        a = i * PI / 3
        box((.26, .06, .055), (.17 * math.cos(a), 0, -.17 * math.sin(a)), petrol_light(), w, .01, (0, a, 0))
        screw((.327 * math.cos(a), -.062, .327 * math.sin(a)), BRASS(), w, .024, "y")
    disc(.085, .15, BRASS(), w)
    disc(.04, .19, DARK(), w)

def stop_post(x, z, press):
    """Pedestal with the big stop button."""
    y = -.85
    lathe([(.15, 0), (.15, .03), (.085, .07), (.075, .12), (.075, .66), (.11, .70)], petrol_light(), None, (x, y, z), n=32)
    lathe([(.09, 0), (.155, .01), (.165, .05), (.15, .075), (.10, .08)], yellow(), None, (x, y, z + .685), n=36)
    for i in range(4): screw((x + .12 * math.cos(i * PI / 2 + .8), y + .12 * math.sin(i * PI / 2 + .8), z + .035), BRASS(), None, .016)
    b = lathe([(.06, -.06), (.06, .02), (.135, .03), (.145, .06), (.12, .105), (.06, .13), (.001, .135)], SAFE(), None, (x, y, z + .775), n=36)
    bake(b, loc=lambda t: (x, y, z + .775 - .05 * press(t)))

def escalator(travel, press_low):
    poly = tread_poly(11, P * CS, .06 * CS, .055, .075, .035 * CS)
    body = [(-.19, -.09), (.15, -.205), (.195, -.205), (.195, -.07), (-.19, -.07)]
    for i in range(NSTEP):
        e = empty()
        bake(e, loc=lambda t, i=i: (lambda q: (q[0], 0, q[1]))(loop_at(i * PITCH + travel(t))), rot=lambda t, i=i: (0, loop_at(i * PITCH + travel(t))[2], 0))
        prism(poly, PITCH - .012, tread_metal(), e, rot=(0, 0, PI / 2), bevel=0)
        prism(body, .84, petrol_light(), e, bevel=.008)
        box((.022, .84, .012), (.183, 0, .004), yellow(), e, .003)
        cyl(.042, .92, (-.03, 0, -.115), BRASS(), e, (PI / 2, 0, 0), 14)
    for sg in (-1, 1):
        r = empty((sg * 1.3, 0, 0 if sg > 0 else ZU), None, (0, 0, -sg * PI / 2))
        r.scale = (CS,) * 3
        comb(r, lambda t: 0.)
        z = .02 if sg > 0 else ZU + .02
        box((2.4, 2.9, .12), (sg * 3.72, .35, z), petrol(), None, .012)
        box((3.6, .38, .12), (sg * 3.12, -.92, z), petrol(), None, .012)
        box((3.6, 1.1, .12), (sg * 3.12, 1.27, z), petrol(), None, .012)
        box((.05, 1.4, .02), (sg * 2.53, 0, z + .065), STEEL(), None, .006)
        for i in range(4): screw((sg * (1.5 + i * .3), -1.112, z), BRASS(), None, .022, "y")
        stop_post(sg * 1.85, z + .06, press_low if sg > 0 else (lambda t: 0.))
    # skirts, glass and handrails
    prism(band(-.12, .13), .025, STEEL(), None, (0, .49, 0), bevel=.004)
    prism(band(-.09, .035), .025, STEEL(), None, (0, -.49, 0), bevel=.004)
    prism(band(.13, .78), .02, glassy(), None, (0, .50, 0), bevel=0)
    for y in (-.50, .50):
        tube([(1.45 * -1, y, ZU + .17), (-1.66, y, ZU + .30), (-1.70, y, ZU + .62), (-1.50, y, ZU + .86), (X1, y, ZU + .86), (X2, y, .86), (1.50, y, .86), (1.70, y, .62), (1.66, y, .30), (1.45, y, .17)], .042, rubber(), None, 14)
        for x in (-1.3, -.65, 0, .65, 1.3):
            z = loop_at(FLAT + INC * clamp((x - X1) / (X2 - X1)) if abs(x) < X2 else (0. if x < 0 else FLAT + INC + .1))[1]
            cyl(.016, .84, (x, y, z + .43), BRASS(), None, n=12)
    # truss behind the steps
    for lo in (-.30, -1.0): prism(band(lo, lo + .07, 2.2), .06, petrol_light(), None, (0, .60, 0), bevel=.006)
    for i in range(9):
        x = -1.9 + i * .475
        z = ZU * (1 - clamp((x - X1) / (X2 - X1))) - .62
        box((.045, .05, .78), (x, .60, z), petrol_light(), None, .006, (0, .5 * (-1) ** i, 0))
    ang = lambda t: travel(t) / TURN
    drive_wheel((X1 - FLAT, -.60, ZU - TURN), ang)
    drive_wheel((X2 + FLAT, -.60, -TURN), ang)
    for x, z in ((X1 - FLAT, ZU - TURN), (X2 + FLAT, -TURN)): cyl(.035, 1.5, (x, .05, z), STEEL(), None, (PI / 2, 0, 0), 16)
    motor((X1 - FLAT, -.20, .0), .42, lambda t: 3 * ang(t), (0, 0, -PI / 2))
    for sg in (-1, 1): tube([(X1 - FLAT + sg * .065, -.69, 0), (X1 - FLAT + sg * .10, -.69, ZU - TURN)], .013, rubber(), None, 8)
    box((1.9, 1.5, .10), (-2.15, -.12, -.325), oak(), None, .015)
    for x in (-2.9, -1.4): box((.10, .10, .70), (x, -.75, -.71), oak(), None, .012)

def brake_shoe(clamp_on):
    """Vermilion shoe left of the drive wheel. clamp_on(t) 0 open .. 1 pressed on the rim."""
    cx, cz, y = X1 - FLAT, ZU - TURN, -.60
    a = math.radians(185)
    g = empty((cx, y, cz))
    bake(g, loc=lambda t: (cx + math.cos(a) * .13 * (1 - clamp_on(t)), y, cz + math.sin(a) * .13 * (1 - clamp_on(t))))
    prism(sector(.375, .52, 135, 235), .17, SAFE(), g, bevel=.012)
    box((.14, .13, .18), (-.565, 0, -.05), SAFE(), g, .02)
    for q in (150, 185, 220): screw((.45 * math.cos(math.radians(q)), -.092, .45 * math.sin(math.radians(q))), BRASS(), g, .026, "y")
    cyl(.032, .34, (-.74, 0, -.05), STEEL(), g, (0, PI / 2, 0), 18)
    cyl(.10, .26, (cx - .98, y, cz - .05), petrol_light(), None, (0, PI / 2, 0), 28)
    for x in (-.86, -1.10): cyl(.115, .03, (cx + x, y, cz - .05), BRASS(), None, (0, PI / 2, 0), 28)
    box((.30, .24, .80), (cx - .99, y, cz - .52), petrol(), None, .02)
    return g

def house(wall, base):
    """Doll's house around the escalator, open towards the camera."""
    world((.16, .20, .22), .8, (.45, .52, .58))
    W = mat("concrete", wall, .8, scale=2)
    box((10, .2, 13), (0, 1.95, 2.4), W, None, 0)
    for x in (-1.75, 0, 1.75): window(x, 1.83, 2.85, 1.25, 1.5, cream(), 2, 3)
    window(2.55, 1.83, .98, .95, 1.1, cream())
    box((10, .06, .10), (0, 1.80, 1.86), oak(), None, .01)
    box((10, .05, .16), (0, 1.80, 3.78), cream(), None, .01)
    box((10, .08, 1.1), (0, .98, -.58), mat("concrete", (.42, .25, .13), .85, scale=5), None, 0)
    box((3.0, .08, 1.25), (-2.75, .98, .60), oak(), None, 0)
    for i in range(7): box((.02, .02, 1.25), (-4.1 + i * .42, .93, .60), walnut(), None, 0)
    box((10, 3.0, .16), (0, .35, -1.13), mat("concrete", (.34, .32, .29), .8), None, .01)
    B = mat("concrete", base, .85, scale=4)
    box((10, 2.9, 3.4), (0, .40, -2.92), B, None, .01)
    for j in range(5):
        for i in range(8): box((.98, .10, .36), (-3.75 + i * 1.02 + .5 * (j % 2), -1.09, -1.45 - j * .40), B, None, .03)
    box((10, 3.0, .20), (0, .35, 4.12), cream(), None, .015)
    box((10, .20, .12), (0, -1.12, 3.98), oak(), None, .015)
    for i in range(9): box((.12, 2.6, .12), (-3.8 + i * .95, .4, 3.96), oak(), None, .01)
    box((10, .16, 2.6), (0, -.80, 5.50), W, None, .01)
    for i in range(5): box((.95, .06, .9), (-2.7 + i * 1.35, -.90, 5.15), mat("emit", (1, .72, .40), emit=.9), None, 0); box((1.05, .10, .08), (-2.7 + i * 1.35, -.92, 4.68), oak(), None, .01)
    for x, z in ((-1.1, 3.05), (.55, 2.85), (2.0, 2.65)): pendant(x, .75, z, 3.95, 30)
    plant(2.75, 1.30, .08, 1.2)
    plant(-2.35, 1.35, 1.38, 1.0)
    box((.55, .05, .42), (1.55, 1.82, 1.12), oak(), None, .01)
    box((.45, .05, .32), (1.55, 1.80, 1.12), mat("paint", (.12, .42, .40), .5), None, .005)
    area((-4.2, -7, 5.2), (0, 0, 1.0), 1150, (1, .89, .74), 2.2)
    area((4.8, -6, 2.8), (0, 0, .8), 560, (.60, .80, 1), 2.4)
    area((0, -3.4, -.6), (0, .5, .1), 120, (1, .72, .44), 1.6)


# --- walking legs ------------------------------------------------------------------
def foot_path(y0, v, seq):
    """Foot carried by the step, then a list of strides (t0, t1, landing y). Returns world y and height."""
    def fn(t):
        y, up = y0 + v * min(t, seq[0][0]), 0
        for a, b, land in seq:
            if t >= a:
                y = lerp(y, land, smooth(a, b, t))
                up = .30 * math.sin(PI * clamp((t - a) / (b - a)))
        return y, up + .12 * smooth(.05, .5, y) + .10 * smooth(1.25, 1.55, y)
    return fn

def walk(f, s, fa, fb, x=0.):
    """Figure with yaw=pi walks towards +Y; both feet follow their own world paths."""
    ry = lambda t: (fa(t)[0] + fb(t)[0]) / 2
    rz = lambda t: min(fa(t)[1], fb(t)[1])
    bake(f.root, loc=lambda t: (x, ry(t), rz(t)))
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            px, fn = o.location[0], (fa if o.location[0] < 0 else fb)
            fwd = lambda t, fn=fn: (fn(t)[0] - ry(t)) / s
            hz = lambda t, fn=fn: .07 + (fn(t)[1] - rz(t)) / s
            if o.location[2] > .4:
                bake(o, rot=lambda t, fwd=fwd, hz=hz: (-math.atan2(fwd(t), .5 - hz(t)), 0, 0), scale=lambda t, fwd=fwd, hz=hz: (1, 1, math.hypot(fwd(t), .5 - hz(t)) / .43))
            else:
                bake(o, loc=lambda t, px=px, fwd=fwd, hz=hz: (px, -fwd(t) - .05, hz(t)))


# === SHOTS ==========================================================================
def shot_hook(D, E):
    tj, touch = E["jolt"], .45
    shift = lambda t: .17 * smooth(tj, tj + .20, t) + ring(t - tj - .18, .012, 7, 6) + (.004 * math.sin(t * 46) * smooth(touch, touch + .1, t) if t < tj else 0)
    travel = lambda t: SPEED * min(t, tj) + .17 * smooth(tj, tj + .20, t) + .03 * smooth(tj + .3, D, t)
    hook_set(travel, shift, range(-6, 4))
    grind = lambda t: smooth(touch, touch + .08, t) * (1 - smooth(tj, tj + .15, t))
    def place(t):
        y = CHIP_Y + SPEED * min(t, touch) - .055 * abs(ring(t - touch, 1., 2.2, 5)) + (.17 * smooth(tj, tj + .20, t))
        return (CHIP_X + .006 * math.sin(t * 39) * grind(t), y, .010 * abs(math.sin(t * 27)) * grind(t) + .012 * smooth(tj - .3, tj, t))
    trinket(place, lambda t: (-.30 * smooth(tj - .35, tj + .05, t) + .07 * math.sin(t * 31) * grind(t), .05 * math.sin(t * 23) * grind(t), .28 * smooth(touch, tj, t)))
    # the soft shoe rides in beside it: its toe meets the yellow teeth, squashes and stays caught
    soft_shoe(lambda t: SPEED * min(t, touch) + .09 * smooth(touch, touch + .6, t) - .03 * abs(ring(t - touch, 1., 2.2, 5)) + .17 * smooth(tj, tj + .20, t),
              lambda t: .90 * smooth(touch - .03, touch + .30, t) + .08 * math.sin(t * 19) * grind(t),
              lambda t: .06 * smooth(touch, touch + .5, t) + .018 * math.sin(t * 21) * grind(t))
    sparks((CHIP_X, -.01, .02), touch, touch + .25, 14, speed=1.0, spread=.35, seed=3, size=.005)
    sparks((CHIP_X, .0, .03), tj, tj + .28, 34, speed=1.7, spread=.6, seed=4, size=.006)
    for sg in (-1, 1):
        l = point((sg * .86, 1.02, -.02), 0, AMBER, .04)
        bake_energy(l, lambda t: .5 + 7 * smooth(tj, tj + .2, t))
    dust((0, 0, .6), (1.0, 1.2, .5), 24, 2, size=.004)
    def cam(t):
        return vlerp(HOOK_CAM, (.06, .42, 0, 4.15, .20, .74), smooth(.15, tj + .15, t) * .93 + .07 * smooth(tj, D, t))
    orbit(cam, 45, 5.6, .002, 1, lambda t: .022 * math.exp(-7 * (t - tj)) if t >= tj else 0)


def shot_shoe(D, E):
    tc, v = E["catch"], .75
    world((.30, .27, .22), .8, (.62, .58, .50))
    slide = stopping(v, tc, tc + .9)
    side_set(lambda t: slide(t) + .07 * max(0, t - tc), lambda t: 0., range(-4, 4), (.72, .60, .43), (.46, .30, .17), oak())
    side_lights(-.3, 1.1)
    q = lambda t: .25 * smooth(tc - .04, tc + .22, t) + .75 * smooth(tc + .15, tc + 1.5, t)
    x = lambda t: -.64 - v * (tc - min(t, tc)) + .10 * smooth(tc, tc + 1.3, t)
    near = clog(None, (0, -.27, 0), leg=True, squash=q)
    bake(near, loc=lambda t: (x(t), -.27, .012 * abs(math.sin(t * 9)) * (1 - smooth(tc - .3, tc, t))), rot=lambda t: (0, .035 * q(t) - .02 * ring(t - tc, 1, 1.5, 3), 0))
    far = clog(None, (0, .36, 0), leg=True)
    bake(far, loc=lambda t: (x(t) - .42 + .05 * smooth(tc, D, t), .36, .05 * math.sin(PI * clamp((t - tc - .5) / .7))), rot=lambda t: (0, .06 * math.sin(PI * clamp((t - tc - .5) / .7)), 0))
    # shopping bag swinging behind the child, a bench and lamps in the hall
    bag = empty((0, .95, 0))
    bake(bag, loc=lambda t: (x(t) - .55, .36, 1.95), rot=lambda t: (0, .10 * math.sin(t * 3.1) + .14 * ring(t - tc, 1, .9, 1.2), 0))
    prism([(-.26, -.85), (.26, -.85), (.31, -.22), (-.31, -.22)], .22, mat("vinyl", (.85, .62, .25), .7), bag, bevel=.02)
    tube([(-.16, 0, -.24), (-.14, 0, -.03), (.14, 0, -.03), (.16, 0, -.24)], .014, walnut(), bag, 8)
    box((2.4, .5, .10), (1.6, 3.4, .75), oak(), None, .03)
    for bx in (.7, 2.5): box((.10, .45, .7), (bx, 3.4, .38), BRASS(), None, .02)
    box((14, 2.4, .12), (0, 3.4, .06), mat("concrete", (.50, .40, .28), .6), None, 0)
    plant(-1.9, 3.2, .12, 2.2)
    for px in (-1.6, .9): pendant(px, 2.7, 2.25, 6, 22, 1.5)
    l = point((.25, -1.05, .45), 0, (1, .74, .44), .10)
    bake_energy(l, lambda t: 2 + 11 * smooth(tc - .3, tc + .4, t))
    dust((-.2, -.7, .7), (1.3, .5, 1.1), 28, 5, size=.005)
    def cam(t):
        a = vlerp((-.95, -.25, .30, 5.5, .30, .20), (-.32, -.25, .16, 4.9, .10, .15), smooth(0, tc + .1, t))
        return vlerp(a, (-.12, -.25, .10, 3.75, -.12, .20), smooth(tc, D + .4, t))
    orbit(cam, 45, 4, .002, 7)


def shot_spring(D, E):
    ts, tq, tc = E["shove"], E["squeeze"], 1.0
    world((.05, .11, .13), .8, (.16, .26, .30))
    # total travel .32: the coil loses about 45% of its length, the plunger stops just short of the switch button
    shift = lambda t: .18 * smooth(ts, ts + .28, t) + .14 * smooth(tq - .60, tq + .12, t) + (.004 * math.sin(t * 50) * smooth(tc, tc + .1, t) if t < ts else ring(t - tq - .1, .005, 6, 5))
    travel = lambda t: 1.0 * min(t, tc) + .10 * max(0, min(t, ts) - tc) + (shift(t) if t > ts else 0)
    side_set(travel, shift, range(-5, 4), (.06, .20, .23), (.30, .19, .10), petrol_light())
    side_lights(1.0, 1.15)
    # the hard block, its lugs sit in the grooves; it stays wedged on the yellow teeth for the whole push
    b = empty((-1, -.30, 0))
    G = grey()
    prism([(-.46, .01), (-.03, .01), (.05, .11), (.02, .46), (-.10, .60), (-.36, .55), (-.50, .24)], .50, G, b, bevel=.025)
    for y in (-.25, -.14, -.03, .08, .19): box((.36, .042, .08), (-.20, y, -.025), G, b, .008)
    for bx, bz in ((-.34, .40), (-.17, .24), (-.12, .47)): ball(.04, (bx, -.25, bz), mat("concrete", (.25, .26, .28), .9), b, (1, .4, 1), n=12)
    grind = lambda t: smooth(tc, tc + .08, t) * (1 - smooth(ts + .2, ts + .5, t))
    bake(b, loc=lambda t: (-1.0 * (1 - min(t, tc)) - .05 * abs(ring(t - tc, 1, 2, 6)) + (shift(t) if t > ts else 0), -.30, .012 * abs(math.sin(t * 24)) * grind(t)), rot=lambda t: (0, .10 * smooth(tc, ts, t) + .015 * math.sin(t * 33) * grind(t), 0))
    # bracket, plunger and chunky coil spring in the bay beside the steps
    y, z, X = -.90, -.36, (0, PI / 2, 0)
    m = empty((0, 0, 0))
    bake(m, loc=lambda t: (shift(t), 0, 0))
    box((.14, .38, .64), (1.05, y, -.30), SAFE(), m, .02)
    cyl(.275, .04, (1.135, y, z), STEEL(), m, X)
    cyl(.07, 1.04, (1.62, y, z), SAFE(), m, X, 24)
    cyl(.135, .09, (2.15, y, z), SAFE(), m, X, 30)
    for dy in (-.11, .11): screw((.972, y + dy, -.15), BRASS(), m, .035, "x")
    for sz in (-.10, -.52): screw((1.05, y - .20, sz), BRASS(), m, .036, "y")
    sp = spring(.225, .725, 4.5, BRASS(), .042, None, (1.88, y, z), (0, -PI / 2, 0))
    bake(sp, scale=lambda t: (1, 1, (.725 - shift(t)) / .725))
    # fixed abutment, bushing and table
    box((.12, .48, .66), (1.94, y, -.40), petrol_light(), None, .02)
    cyl(.12, .20, (1.94, y, z), STEEL(), None, X, 28)
    for sz in (-.13, -.62): screw((1.94, y - .25, sz), BRASS(), None, .03, "y")
    prism([(0, 0), (.22, 0), (0, .34)], .08, petrol_light(), None, (2.0, y - .16, -.70), bevel=.01)
    box((2.6, .50, .10), (2.15, y, -.75), STEEL(), None, .015)
    for bx in (.98, 1.45, 1.82, 2.2, 2.6, 3.0): cyl(.036, .05, (bx, y - .16, -.685), BRASS(), None, n=6)
    for bx in (1.1, 2.0, 2.95): box((.14, .34, .92), (bx, y, -1.25), petrol_light(), None, .02); box((.26, .44, .06), (bx, y, -1.66), STEEL(), None, .015)
    switch_box((2.53, y, z), .55, lambda t: 0.)
    tube([(3.0, y, -.69), (3.0, y, -1.0), (2.45, y, -1.1), (2.45, y, -1.6)], .035, glow(), None, 12)
    # what stands under the table: pipes on clips, an oak tool crate and an oil can
    for pz, pm in ((-.92, BRASS()), (-1.04, cream()), (-1.16, STEEL())): cyl(.042, 7.0, (.8, -.64, pz), pm, None, X, 18)
    for bx in (.35, 1.55, 2.62): box((.07, .04, .40), (bx, -.70, -1.04), petrol_light(), None, .01); screw((bx, -.725, -.87), BRASS(), None, .02, "y")
    box((.62, .40, .32), (1.55, -.98, -1.52), oak(), None, .02)
    box((.66, .44, .06), (1.55, -.98, -1.345), walnut(), None, .015)
    for bx in (1.33, 1.77): box((.05, .02, .30), (bx, -1.19, -1.51), BRASS(), None, .005)
    tube([(1.46, -1.19, -1.44), (1.46, -1.25, -1.48), (1.64, -1.25, -1.48), (1.64, -1.19, -1.44)], .014, BRASS(), None, 10)
    lathe([(.13, 0), (.14, .02), (.14, .16), (.05, .27), (.03, .30)], BRASS(), None, (.62, -1.15, -1.68), n=28)
    tube([(.62, -1.15, -1.39), (.66, -1.15, -1.30), (.80, -1.15, -1.22)], .014, BRASS(), None, 10)
    # hall behind
    for px, pm in ((2.9, BRASS()), (3.2, petrol_light())): tube([(px, 3.6, -.1), (px, 3.6, 4.5)], .10, pm, None, 16)
    for px in (-.6, 1.9): pendant(px, 2.6, 1.05, 6, 45, 1.4)
    l = point((1.5, -2.0, -.10), 0, (1, .70, .40), .14)
    bake_energy(l, lambda t: 8 + 20 * smooth(ts - .5, ts + .3, t))
    c = point((-.05, -1.35, .55), 0, (1, .78, .50), .10)
    bake_energy(c, lambda t: 3 + 7 * smooth(tc - .2, tc + .2, t))
    point((2.4, -1.8, -1.1), 9, AMBER, .1)
    point((.75, -1.8, -1.1), 7, AMBER, .1)
    sparks((.02, -.55, .03), tc, tc + .22, 14, direction=(-.7, -.7, .8), speed=1.2, spread=.4, seed=6, size=.006)
    sparks((.05, -.55, .04), ts, ts + .25, 26, direction=(-.7, -.7, .8), speed=1.7, spread=.6, seed=8, size=.007)
    sparks((.28, -.55, .04), tq - .35, tq, 20, direction=(-.7, -.7, .8), speed=1.5, spread=.5, seed=9, size=.007)
    dust((1.0, -1.4, -.1), (1.6, .4, 1.0), 26, 4, size=.004)
    # the block meets the teeth, then the view slides right and in: bracket, coil and plunger fill the frame before the shove
    def cam(t):
        a = vlerp((-.42, -.5, -.12, 5.1, -.22, .24), (1.08, -.88, -.43, 5.0, .02, .20), smooth(tc - .05, ts - .05, t))
        return vlerp(a, (1.42, -.90, -.45, 4.85, .08, .19), .88 * smooth(ts + .15, tq + .2, t) + .12 * smooth(ts, D, t))
    orbit(cam, 45, 5, .002, 11, lambda t: .013 * math.exp(-7 * (t - ts)) if t >= ts else 0)


def shot_switch(D, E):
    tt, td = E["trip"], E["dark"]
    world((.20, .14, .09), .8, (.42, .32, .22))
    # warm wooden workshop wall with a bench
    for i in range(13): box((.58, .10, 6.5), (-3.6 + i * .6, .72, 1.6), oak() if i % 2 else mat("wood", (.44, .24, .10), .5, scale=3), None, .012)
    box((8, .9, .14), (0, .15, -1.27), walnut(), None, .02)
    for i in range(5):
        box((1.3, .12, .70), (-2.8 + i * 1.4, -.22, -1.75), oak(), None, .025)
        ball(.06, (-2.8 + i * 1.4, -.32, -1.70), BRASS(), n=16)
    box((8, 3, .1), (0, -.4, -2.5), mat("concrete", (.34, .27, .20), .8), None, 0)
    box((8, .2, .9), (0, .1, -2.0), walnut(), None, 0)
    box((3.8, .42, .07), (.1, .46, 2.46), walnut(), None, .015)
    for i, c in enumerate(((.10, .40, .40), (.85, .62, .20), (.75, .66, .52), (.16, .34, .55), (.80, .50, .14))):
        lathe([(.12, 0), (.13, .03), (.13, .28), (.09, .33), (.09, .38)], mat("vinyl", c, .35), None, (-1.15 + i * .52, .42, 2.50), n=24)
        cyl(.10, .05, (-1.15 + i * .52, .42, 2.90), BRASS(), None, n=24)
    # vermilion plunger arriving from its spring
    X, z, y = (0, PI / 2, 0), 1.55, .30
    push_ = lambda t: smooth(.02, tt, t) ** 1.4
    press = lambda t: smooth(tt - .02, tt + .12, t)
    px = lambda t: -.72 + .37 * push_(t) + .16 * press(t)
    r = empty((0, y, z))
    bake(r, loc=lambda t: (px(t), y, z))
    cyl(.165, .12, (-.06, 0, 0), SAFE(), r, X, 36)
    cyl(.085, 1.5, (-.85, 0, 0), SAFE(), r, X, 28)
    cyl(.115, .05, (-.15, 0, 0), SAFE(), r, X, 28)
    box((.16, .50, .95), (-1.12, y, z - .02), petrol_light(), None, .02)
    cyl(.16, .24, (-1.12, y, z), BRASS(), None, X, 32)
    for sz in (-.36, .36): screw((-1.12, y - .26, z + sz), BRASS(), None, .04, "y")
    sp = spring(.23, .5, 3, BRASS(), .04, None, (-1.20, y, z), (0, -PI / 2, 0))
    bake(sp, scale=lambda t: (1, 1, 1.3 - .5 * push_(t)))
    switch_box((-.35, y, z), 1., press)
    sparks((.0, y - .06, z + .19), tt + .02, tt + .16, 16, (.45, .70, 1), (.2, -1, .4), 1.1, .5, 2, size=.006)
    # cable: dark hose with a glowing sleeve that goes out piece by piece
    way = [(.5, .30, 1.06), (.5, .30, .82), (1.13, .30, .82), (1.13, .30, .44), (-1.06, .30, .44), (-1.06, .16, .03), (-.50, .0, .03)]
    raw = []
    for a, b in zip(way, way[1:]): raw += line(a, b, .05)[:-1]
    raw.append(way[-1])
    pts = []
    for i in range(len(raw)):
        w = min(2, i, len(raw) - 1 - i)
        part = raw[i - w:i + w + 1]
        pts.append(tuple(sum(q[k] for q in part) / len(part) for k in range(3)))
    tube(pts, .046, rubber(), None, 14)
    n = (len(pts) - 1) // 4
    t0, t1 = td - .12, td + .62
    for i in range(n):
        seg = pts[i * 4:i * 4 + 5] if i < n - 1 else pts[i * 4:]
        o = tube(seg, .066, glow(), None, 14)
        show_from(o, 0, lerp(t0, t1, i / n))
    for k in (.05, .35, .62, .95):
        q = pts[int(k * (len(pts) - 1))]
        l = point((q[0], q[1] - .30, q[2]), 0, AMBER, .08)
        bake_energy(l, lambda t, k=k: 9 * (1 - smooth(lerp(t0, t1, k) - .05, lerp(t0, t1, k) + .08, t)))
    for cx, cz in ((.82, .82), (.75, .44), (.15, .44), (-.62, .44)):
        box((.07, .34, .19), (cx, .50, cz), BRASS(), None, .015)
        screw((cx, .325, cz + .08), STEEL(), None, .02, "y")
    # motor runs down once its feed is gone
    spin = stopping(13., t1 - .1, D + .25)
    motor((-.10, .0, -.55), 1., spin)
    lamp = ball(.055, (-.30, -.17, .02), glow(), n=16)
    show_from(lamp, 0, t1)
    # small dial beside the switch: its needle falls with the power
    disc(.24, .08, cream(), None, (1.12, .60, 1.62))
    plate(circ(.27), circ(.225), .12, BRASS(), None, (1.12, .58, 1.62), .01)
    for i in range(7): a = math.radians(-30 + i * 40); box((.045, .02, .014), (1.12 + .17 * math.cos(a), .55, 1.62 + .17 * math.sin(a)), DARK(), None, 0, (0, -a, 0))
    nd = empty((1.12, .53, 1.62))
    box((.024, .015, .19), (0, 0, .07), DARK(), nd, .004)
    ball(.03, (0, 0, 0), BRASS(), nd, n=14)
    bake(nd, rot=lambda t: (0, .8 + .04 * math.sin(t * 21) - 2.6 * smooth(t0, t1 + .1, t), 0))
    area((-2.8, -4.2, 3.6), (0, .2, .5), 390, (1, .87, .70), 1.5)
    area((3.0, -3.6, 1.2), (0, .1, .2), 200, (.58, .80, 1), 1.6)
    area((.6, -1.6, 3.6), (0, .6, 1.4), 90, (1, .80, .55), .9)
    dust((0, -.8, .6), (1.3, .4, 1.4), 26, 8, size=.005)
    def cam(t):
        a = vlerp((-.18, .2, 1.36, 3.5, -.30, .10), (.02, .2, .62, 5.7, .18, .10), smooth(tt + .1, td + .05, t))
        return vlerp(a, (.05, .1, .05, 5.0, .42, .15), smooth(td, D + .2, t))
    orbit(cam, 45, 4, .002, 15, lambda t: .012 * math.exp(-9 * (t - tt)) if t >= tt else 0)


def shot_brake(D, E):
    tc, th = E["clamp"], E["halt"]
    house((.20, .40, .52), (.40, .28, .18))
    travel = stopping(.62, tc + .04, th)
    escalator(travel, lambda t: 0.)
    on = lambda t: smooth(tc - .22, tc, t)
    brake_shoe(on)
    sparks((X1 - FLAT - .30, -.70, ZU - TURN - .24), tc, th - .25, 34, direction=(-.2, -.7, -.5), speed=1.2, spread=.45, seed=5, size=.006)
    l = point((X1 - FLAT - .25, -1.25, .85), 0, (1, .66, .34), .10)
    bake_energy(l, lambda t: 9 + 12 * math.exp(-((t - tc - .1) / .3) ** 2))
    # the hero rides down with a hand on the rail and rocks as the steps halt
    f = person((0, -.20, 0), yaw=1.05, **HERO)
    bake(f.root, loc=lambda t: (lambda q: (q[0], -.20, q[1] + .004))(loop_at(3 * PITCH + travel(t))))
    sway = lambda t: .10 * smooth(tc, tc + .5, t) * (1 - smooth(th - .1, th + .3, t)) + ring(t - th, .06, 1.6, 3.5)
    bake(f.body, rot=lambda t: (sway(t), 0, 0))
    bake(f.head, rot=lambda t: (.10 * smooth(th, th + .4, t) - .4 * sway(t), 0, -.25 * smooth(th, th + .5, t)))
    f.arms(lambda t: {"L": (-.88 + sway(t), .16), "R": (-.15 - 2.2 * sway(t), .30 + 1.6 * sway(t))})
    f.brow(lambda t: (.022 * smooth(tc + .2, th, t), .16 * smooth(tc + .2, th, t) * (1 - smooth(th + .3, D, t))))
    f.blink([.3, th + .45])
    g = person((-2.15, .75, ZU + .08), (.16, .42, .44), hair=(.22, .10, .04), style="bun", yaw=.75, simple=True)
    g.arms(lambda t: (-.25 - .5 * smooth(th - .3, th + .2, t), .25))
    bake(g.head, rot=lambda t: (.12, 0, .25 * math.sin(t * 1.4)))
    dust((0, -1.0, 1.4), (2.0, .6, 1.8), 34, 9, size=.008)
    def cam(t):
        a = vlerp((-1.86, -.6, .86, 2.9, -.26, .02), (-1.80, -.6, .84, 3.1, -.16, .03), smooth(0, tc + .1, t))
        return vlerp(a, (-.05, -.1, 1.02, 8.7, .10, .09), smooth(tc + .12, D + .12, t))
    orbit(cam, 45, 5.6, .003, 21, lambda t: .012 * math.exp(-7 * (t - tc)) if t >= tc else 0)


def shot_button(D, E):
    tp, tb = E["press"], E["both"]
    house((.80, .67, .47), (.46, .36, .25))
    press = lambda t: smooth(tp - .06, tp + .05, t) * (1 - .25 * smooth(tp + .5, tp + .8, t))
    travel = stopping(.55, tp, tp + .42)
    escalator(travel, press)
    halted = lambda t: smooth(tp, tp + .42, t)
    # child held by the tip of one soft shoe under the yellow teeth: other foot set back, leaning gently away, never hurt
    s = .8
    c = person((1.10, .16, .02), (.10, .42, .30), hair=(.30, .14, .05), pants=(.12, .20, .42), yaw=1.25)
    c.root.scale = (s,) * 3
    reach = lambda x: .12 if x < 0 else -.08
    for o in list(c.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            px = o.location[0]
            if o.location[2] > .4:
                o.rotation_euler = (-math.atan2(reach(px), .43), 0, 0)
                o.scale = (1, 1, math.hypot(reach(px), .43) / .43)
            else:
                o.location = (px, -reach(px) - .05, .07)
    tug = lambda t: math.sin(t * 5.2) * (1 - .92 * halted(t))
    pull = lambda t: max(0, tug(t))
    bake(c.body, rot=lambda t: (-.15 - .07 * tug(t) + .07 * smooth(tp + .4, tp + 1.0, t), .04 * tug(t + .4), 0))
    look = lambda t: smooth(.75, 1.25, t)
    bake(c.head, rot=lambda t: (lerp(.34, -.04, look(t)), .05 * tug(t), lerp(-.10, -.48, look(t))))
    c.arms(lambda t: {"L": (-.65 - .25 * tug(t), .40 - .15 * halted(t)), "R": (lerp(-.60, -1.15, look(t) * (1 - .6 * halted(t))) + .2 * tug(t), .35)})
    c.brow(lambda t: (.012, .34 - .30 * smooth(tp + .3, tp + .9, t)))
    c.blink([.7, 1.9, 3.2, 4.4])
    near = clog(c.root, (-.12, -.13, .0), (0, .08, -PI / 2), (.34, .40, .33), squash=lambda t: .85 + .15 * tug(t))
    bake(near, loc=lambda t: (-.12, -.13, .004 + .018 * pull(t)), rot=lambda t: (0, .08 + .10 * pull(t), -PI / 2))
    clog(c.root, (.12, .07, .0), (0, 0, -PI / 2), (.31, .40, .33))
    point((1.30, -1.0, .75), 4, (1, .80, .54), .10)
    # the grown-up steps in and presses
    S, yaw, floor = 1.2, -1.0, .085
    fx_, fy_ = math.sin(yaw), -math.cos(yaw)
    rx, ry = 1.85 - S * (.225 * math.cos(yaw) + .312 * fx_), -.85 - S * (.225 * math.sin(yaw) + .312 * fy_)
    a = person((rx, ry, floor), yaw=yaw, **HERO)
    a.root.scale = (S,) * 3
    go = lambda t: smooth(.1, 1.65, t)
    bake(a.root, loc=lambda t: (rx + .62 * (1 - go(t)), ry + .10 * (1 - go(t)), floor + .035 * abs(math.sin(t * 6.5)) * (1 - smooth(1.3, 1.65, t))))
    lift, hit = (lambda t: smooth(1.2, tp - .32, t)), (lambda t: smooth(tp - .26, tp + .03, t))
    a.arms(lambda t: {"R": (lerp(-.35 + .3 * math.sin(t * 6.5) * (1 - go(t)), lerp(-2.05, -1.2, hit(t)), lift(t)), .02), "L": (-.25 - .3 * math.sin(t * 6.5) * (1 - go(t)) - .5 * lift(t), .30)})
    bake(a.head, rot=lambda t: (.12 + .12 * lift(t) - .10 * smooth(tp + .4, tp + .8, t), 0, -.10 + .32 * lift(t) - .45 * smooth(tp + .4, tp + 1.0, t)))
    a.brow(lambda t: (.004, -.16 * lift(t) + .20 * smooth(tp + .4, tp + 1, t)))
    a.blink([1.0, tp + .5, 4.1])
    # a second passenger waits beside the matching button at the top
    b = person((-2.28, -.20, ZU + .08), (.20, .36, .58), hair=(.03, .025, .02), style="bun", yaw=.75, simple=True)
    show = lambda t: smooth(tb - .45, tb, t)
    b.arms(lambda t: {"R": (-.95 * show(t), .10), "L": (-.2, .22)})
    bake(b.head, rot=lambda t: (.15 * show(t), 0, .15 * math.sin(t * 1.2) * (1 - show(t))))
    for x, z, t0 in ((1.85, 1.75, tp), (-1.85, 3.0, tb)):
        l = point((x - .1, -1.55, z), 0, (1, .80, .52), .10)
        bake_energy(l, lambda t, t0=t0: 8 + 26 * math.exp(-((t - t0) / .35) ** 2) + 12 * smooth(t0, t0 + .3, t))
    box((1.1, .40, .08), (3.35, 1.25, .42), oak(), None, .02)
    for x in (2.95, 3.75): box((.07, .34, .32), (x, 1.25, .24), BRASS(), None, .01)
    dust((.6, -1.0, 1.3), (2.0, .6, 1.5), 30, 12, size=.007)
    # the view passes between the brass post and the curved end of the handrail, straight onto the caught toe
    def cam(t):
        q = vlerp((1.38, -.10, .36, 2.9, .18, .46), (1.62, -.35, .62, 3.8, .10, .42), .10 * smooth(0, .8, t) + .90 * smooth(.6, tp - .2, t))
        return vlerp(q, (.02, -.2, 1.02, 9.9, -.10, .12), smooth(tp + .35, tb + .25, t) * .96 + .04 * smooth(tb, D, t))
    orbit(cam, 45, 5.6, .003, 25)


def shot_close(D, E):
    tc, dv = E["cross"], E["dive"]
    # calm belt, so shoe and trinket stay in view during the warning; it reaches the hook's speed on the last frame
    V, R = .35, .7
    def travel(t):
        b = D - t
        if b > R: return -(V * (b - R) + R * (SPEED + V) / 2)
        return -(SPEED * b - (SPEED - V) * b * b / (2 * R))
    hook_set(travel, lambda t: 0., range(-6, 6))
    # the same trinket and the same soft shoe arrive exactly where the film begins
    trinket(lambda t: (CHIP_X, CHIP_Y + travel(t), 0))
    soft_shoe(travel, lambda t: 0., lambda t: .018 * math.sin(t * 6.) * (1 - smooth(D - .9, D - .15, t)))
    # more hall to the right, seen only by the low side view
    box((6, 16, .09), (6.5, 3.0, .172), petrol(), None, .01)
    for i in range(8): box((.05, 15, .014), (3.9 + i * .6, 3.0, .222), petrol_light(), None, .005)
    box((.2, 24, 8), (9.4, 2.0, 3.8), cream(), None, 0)
    for i in range(6):
        cyl(.05, 1.5, (3.3, -1.6 + i * 1.5, .95), BRASS(), None, n=18)
        cyl(.10, .05, (3.3, -1.6 + i * 1.5, .235), STEEL(), None, n=24)
    for i in range(5): box((.03, 1.34, 1.2), (3.3, -.85 + i * 1.5, .92), glassy(), None, .01)
    # knee-down view of the hero: one shoe high over the teeth, planted on the plate, then the other
    s = 2.2
    f = person((0, -1, 0), yaw=PI, **HERO)
    f.root.scale = (s,) * 3
    a0, b0 = tc - .38, tc + .30
    lead = over_path(-.62 - V * a0, V, [(a0, a0 + .80, 1.05, .42), (2.20, 2.62, 2.50, .24), (2.88, 3.24, 5.0, .24), (3.52, 3.84, 6.6, .2)])
    trail = over_path(-.51 - V * b0, V, [(b0, b0 + .75, 1.12, .40), (2.52, 2.92, 3.70, .24), (3.20, 3.54, 6.2, .24), (3.80, 4.0, 6.6, .1)])
    stride_over(f, s, lead, trail, .95)
    st = lambda t: math.sin((t - a0) * 4.2) * smooth(.1, a0 + .2, t)
    bake(f.body, rot=lambda t: (.04, .03 * st(t), .05 * st(t)))
    f.arms(lambda t: {"L": (.35 * st(t), .22), "R": (-.35 * st(t), .22)})
    # soft light on the plate as each shoe lands
    l = point((-.75, .95, .75), 0, (1, .78, .48), .08)
    bake_energy(l, lambda t: 6 * math.exp(-((t - a0 - .85) / .30) ** 2) + 5 * math.exp(-((t - b0 - .80) / .30) ** 2) if t < D - 1.2 else 0)
    # warm light on the shoe and trinket while they are named, gone before the loop point
    w = point((.55, -1.65, 1.15), 0, (1, .80, .54), .12)
    bake_energy(w, lambda t: 11 * smooth(1.4, 2.1, t) * (1 - smooth(dv + .4, D - .2, t)))
    for sg in (-1, 1): point((sg * .86, 1.02, -.02), .5, AMBER, .04)
    dust((0, 0, .6), (1.0, 1.2, .5), 24, 2, size=.004)
    # crossing from the side, then back to the shoe and trinket riding towards the teeth, then the dive into the first frame
    def cam(t):
        a = vlerp((0, .05, .12, 3.5, -.85, .52), (0, .50, .14, 3.5, -.80, .54), smooth(.3, 1.3, t))
        a = vlerp(a, (-.03, -1.0, .05, 4.0, -.42, .72), smooth(1.15, 2.15, t))
        a = vlerp(a, (-.02, -.72, .04, 3.65, -.38, .74), smooth(2.1, dv + .2, t))
        return vlerp(a, HOOK_CAM, smooth(dv - .05, D - .04, t))
    orbit(cam, 45, 5.6, .002, 1)

def soft_shoe(go, squash, nod):
    """Empty soft clog riding the macro steps beside the trinket, toe towards the teeth. go(t): distance from its place on the first frame of the film."""
    r = clog(None, (-.24, -.82, .004), (0, 0, PI / 2), (.66, .66, .66), squash=squash)
    ball(.25, (-.44, 0, .55), mat("vinyl", (.04, .13, .24), .7), r, (.95, .86, .22))
    tube([(-.44 + .235 * math.cos(a * PI / 12), .21 * math.sin(a * PI / 12), .565) for a in range(25)], .030, mat("vinyl", (.86, .80, .68), .55), r, 10)
    bake(r, loc=lambda t: (-.24, -.82 + go(t), .004 + .10 * abs(nod(t))), rot=lambda t: (0, nod(t), PI / 2))
    return r

def over_path(y0, v, seq):
    """Foot carried by the step, then strides (t0, t1, landing y, lift). Returns world y and height above the steps."""
    def fn(t):
        y, up = y0 + v * min(t, seq[0][0]), 0.
        for a, b, land, h in seq:
            if t >= a:
                y = lerp(y, land, smooth(a, b, t))
                up = h * math.sin(PI * clamp((t - a) / (b - a)))
        return y, up + .125 * smooth(-.3, .3, y) + .10 * smooth(1.25, 1.55, y)
    return fn

def stride_over(f, s, lead, trail, hip):
    """Figure with yaw=pi walks towards +Y on long legs (hip height in figure units), so a knee-down framing stays free of the coat. The lead foot is the one at world -X."""
    ry = lambda t: (lead(t)[0] + trail(t)[0]) / 2
    rz = lambda t: min(lead(t)[1], trail(t)[1])
    bake(f.root, loc=lambda t: (0, ry(t), rz(t)))
    f.body.location = (0, 0, hip)
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            px, fn = o.location[0], (lead if o.location[0] > 0 else trail)
            fwd = lambda t, fn=fn: (fn(t)[0] - ry(t)) / s
            hz = lambda t, fn=fn: .07 + (fn(t)[1] - rz(t)) / s
            if o.location[2] > .4:
                o.location = (px, 0, hip)
                bake(o, rot=lambda t, fwd=fwd, hz=hz: (-math.atan2(fwd(t), hip - hz(t)), 0, 0), scale=lambda t, fwd=fwd, hz=hz: (1, 1, math.hypot(fwd(t), hip - hz(t)) / .43))
            else:
                bake(o, loc=lambda t, px=px, fwd=fwd, hz=hz: (px, -fwd(t) - .05, hz(t)))
