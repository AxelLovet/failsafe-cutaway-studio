"""Scenes of pocket-lighter-gas-valve, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# ---------------------------------------------------------------------------
# POCKET LIGHTER: one lighter model, used by every shot.
# Local frame: lever pivot at the origin, button and spring on the right (+X), nozzle, seal and flame on the left (-X).
# press(t) = 1: button held down, lever tipped, seal lifted.  press(t) = 0: spring has closed the valve.
# ---------------------------------------------------------------------------
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
TILT, BX, NX = .34, .42, -.36
FLOOR = -1.82
SKIN = (.78, .45, .30)
HOOK_LOC, HOOK_AIM = (.35, -3.12, .85), (.03, 0, .34)


def TEAL(): return mat("vinyl", (.012, .27, .31), .32)
def IVORY(): return mat("vinyl", (.80, .68, .50), .45)
def TAN(): return mat("vinyl", (.50, .39, .25), .55)
def FRAME(): return mat("paint", (.03, .13, .16), .4)
def RUBBER(): return mat("vinyl", (.018, .018, .022), .55)
def OAK(): return mat("wood", (.34, .17, .07), .5, scale=3)
def GAS(): return own("gasbead", (.72, .92, 1.), .62, .75, .35)


def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


def drop(p): return BX * math.sin(TILT * p)


# --- lighter parts ----------------------------------------------------------
def oval(a, b, y0, y1, z0, z1, m, parent):
    """Horizontal oval slab, clipped between y0 and y1."""
    pts = []
    for i in range(56):
        q = 2 * math.pi * (i + .5) / 56
        pts.append((a * math.cos(q), -clamp(b * math.sin(q), y0, y1)))
    return prism(pts, z1 - z0, m, parent, (0, 0, (z0 + z1) / 2), (math.pi / 2, 0, 0), .006)


def shell_half(front, parent):
    """Half of the oval housing: thick vinyl wall, cream lining, brass trim and its half of the top plate."""
    turn = (0, 0, math.pi if front else 0)
    parts = [
        cutaway([(.001, -1.76), (.64, -1.76), (.72, -1.68), (.72, .22)], TEAL(), parent, rot=turn, wall=.05, open_=180),
        cutaway([(.668, -1.66), (.668, .215)], IVORY(), parent, rot=turn, wall=.02, open_=180, rim=IVORY()),
        cutaway([(.736, .12), (.736, .20)], BRASS(), parent, rot=turn, wall=.03, open_=180),
        cutaway([(.729, -.46), (.729, -.34)], IVORY(), parent, rot=turn, wall=.03, open_=180),
        cutaway([(.732, -1.62), (.732, -1.55)], BRASS(), parent, rot=turn, wall=.03, open_=180),
    ]
    for o in parts: o.scale = (1, .6, 1)
    if front: oval(.72, .432, -1, 0, .22, .28, STEEL(), parent)
    else: oval(.72, .432, 0, 1, .22, .28, STEEL(), parent)


def flame(loc, amt, parent=None, h=.85, w=.135, thin=False, seed=0, light=16.):
    """Neat teardrop flame in nested layers; amt(t) 0 = out, 1 = full."""
    root = empty(loc, parent)
    layers = [("flameouter", (1, .40, .045), .50, 1.7, 1., 1., 0.),
              ("flamemid", (1, .60, .12), .72, 2.5, .70, .82, -.012),
              ("flamecore", (1, .86, .46), .94, 3.6, .40, .58, -.024),
              ("flameblue", (.10, .30, 1.), .45, 1.3, .80, .20, -.036)]
    for i, (name, col, alpha, glow, kw, kh, dy) in enumerate(layers):
        prof = []
        for j in range(25):
            u = j / 24
            prof.append((max(.0008, w * kw * max(0, math.sin(math.pi * u ** .55)) ** 1.1), h * kh * u))
        o = lathe(prof, own(name, col, alpha, glow, .7), root, (0, dy, 0), n=28)
        o.visible_shadow = False

        def size(t, i=i):
            a = max(0., amt(t))
            if a < .01: return (.0005, .0005, .0005)
            x = a ** (.95 if thin else .55)
            z = a ** (.40 if thin else .95)
            return (x * (1 + .10 * wob(t, seed + i, 6)), x, z * (1 + .16 * wob(t, seed + i + 4, 5)))
        bake(o, rot=lambda t, i=i: (.05 * wob(t, seed + i + 9, 3), .16 * wob(t, seed + .3 * i + 2, 3.2), 0), scale=size)
    l = point((loc[0], loc[1] - .30, loc[2] + .38), 0, (1, .55, .18), .10, parent)
    bake_energy(l, lambda t: light * min(1.3, max(0., amt(t))) * (1 + .35 * wob(t, seed + 5, 6)))
    return root


def head_parts(r, spin):
    """Hood, burner tube, spark wheel: everything that stands on the top plate."""
    lathe([(.105, .235), (.062, .30), (.05, .48), (.066, .50), (.066, .52)], BRASS(), r, (NX, 0, 0), n=28)
    cutaway([(.23, .28), (.23, .72), (.205, .80)], STEEL(), r, (NX, 0, 0), wall=.02, open_=130, rim=STEEL())
    cutaway([(.243, .285), (.243, .33)], BRASS(), r, (NX, 0, 0), wall=.03, open_=130)
    cutaway([(.240, .67), (.240, .70)], DARK(), r, (NX, 0, 0), wall=.02, open_=130, rim=DARK())
    for q in (-.35, .35, math.pi - .35, math.pi + .35):
        ball(.017, (NX + .236 * math.cos(q), .236 * math.sin(q), .52), BRASS(), r, n=10)
    w = empty((.04, 0, .46), r)
    gear(.16, .15, 24, DARK(), w, tooth=.13)
    for y in (-.09, .09): disc(.143, .03, STEEL(), w, (0, y, 0), 36)
    disc(.06, .23, BRASS(), w, n=24)
    for i in range(5):
        q = 2 * math.pi * i / 5
        disc(.014, .016, DARK(), w, (.102 * math.cos(q), -.11, .102 * math.sin(q)), 10)
    if spin: bake(w, rot=lambda t: (0, -spin(t), 0))
    for y in (-.145, .145): box((.055, .03, .24), (.04, y, .38), STEEL(), r, .01)
    cyl(.026, .36, (.04, 0, .46), BRASS(), r, (math.pi / 2, 0, 0), 16)


def lever_parts(r, press):
    """The life-saving parts in vermilion: see-saw lever and its spring. The seal is dark rubber."""
    lv = empty((0, 0, 0), r)
    bake(lv, rot=lambda t: (0, TILT * press(t), 0))
    outline = [(-.455, -.045), (-.20, -.055), (-.10, -.105), (.10, -.105), (.20, -.06), (.50, -.06), (.54, -.025), (.54, .025),
               (.50, .055), (.20, .06), (.10, .115), (-.10, .115), (-.20, .05), (-.45, .03), (-.48, .0)]
    prism(outline, .22, SAFE(), lv, bevel=.012)
    for x in (-.24, .27): box((.20, .02, .035), (x, -.113, 0), SAFE(), lv, .008)
    for x in (NX, BX): disc(.027, .024, BRASS(), lv, (x, -.114, 0), 18)
    disc(.075, .245, STEEL(), lv, n=30)
    ball(.06, (BX, 0, -.07), SAFE(), lv, (1, 1, .8), n=18)
    lathe([(.050, -.052), (.085, -.060), (.088, -.125), (.075, -.14), (.001, -.14)], RUBBER(), lv, (NX, 0, 0), n=30)
    lathe([(.092, -.070), (.096, -.060), (.092, -.045)], BRASS(), lv, (NX, 0, 0), n=30)
    hs = .405
    sp = spring(.10, hs, 5, SAFE(), .022, r, (BX, 0, -.51))

    def squash(t):
        k = (hs - drop(press(t))) / hs
        return (1 + .30 * (1 - k), 1 + .30 * (1 - k), k)
    bake(sp, scale=squash)
    lathe([(.15, -.55), (.155, -.50), (.135, -.50), (.13, -.515), (.03, -.515)], BRASS(), r, (BX, 0, 0), n=32)
    cyl(.028, .20, (BX, 0, -.415), STEEL(), r, n=16)
    for y in (-.15, .15):
        prism([(-.17, -.55), (.17, -.55), (.05, .045), (-.05, .045)], .035, FRAME(), r, (0, y, 0), bevel=.008)
        box((.38, .07, .03), (0, y, -.535), FRAME(), r, .008)
    cyl(.034, .40, (0, 0, 0), BRASS(), r, (math.pi / 2, 0, 0), 18)
    cyl(.055, .03, (0, -.185, 0), BRASS(), r, (math.pi / 2, 0, 0), 6)
    return lv


def button_parts(r, press):
    b = empty((BX, 0, 0), r)
    bake(b, loc=lambda t: (BX, 0, -drop(press(t))))
    cyl(.045, .375, (0, 0, .24), STEEL(), b, n=20)
    box((.36, .36, .12), (.01, 0, .48), IVORY(), b, .035)
    for i in range(5): box((.026, .28, .018), (-.11 + i * .06, 0, .542), TAN(), b, .006)
    lathe([(.085, .20), (.085, .279), (.055, .279)], BRASS(), r, (BX, 0, 0), n=24)


def tank_parts(r):
    """Steel deck, nozzle in section, fuel tank with dip tube."""
    oval(.74, .45, -1, 1, FLOOR, -1.745, STEEL(), r)
    oval(.645, .385, -.20, 1, -.62, -.55, STEEL(), r)
    for x in (-.57, -.19, .22): cyl(.03, .03, (x, -.13, -.535), BRASS(), r, n=6)
    cutaway([(.16, -.55), (.16, -.49), (.095, -.43), (.082, -.22), (.062, -.14)], BRASS(), r, (NX, 0, 0), wall=.034, open_=140)
    lathe([(.11, -.70), (.13, -.68), (.13, -.62)], BRASS(), r, (NX, -.02, 0), n=28)
    cyl(.05, .09, (NX, -.02, -.73), STEEL(), r, n=20)
    tube([(NX, -.06, -.74), (NX, -.06, -1.25), (NX + .05, -.06, -1.62)], .027, STEEL(), r, 10)
    oval(.64, .375, -.02, 1, -1.72, -.98, own("fuelbody", (.42, .74, .62), .42, .16, .08), r)
    for x in (-.46, -.16, .16, .46):
        y = .385 * math.sqrt(1 - (x / .65) ** 2) - .03
        box((.032, .05, .74), (x, y, -.17), TAN(), r, .008)
    box((1.10, .03, .045), (0, .33, -.80), TAN(), r, .008)
    flow([(.25, -.05, -1.66), (.28, -.05, -1.3), (.24, -.05, -1.0)], lambda t: 1., GAS(), 7, .35, .018, .05, 3, r)


def gas_parts(r, press, n=9, size=.02, rate=1.):
    """Gas waiting in the nozzle, and the stream that escapes round the seal while it is lifted."""
    on = lambda t: smooth(.25, .70, press(t)) * rate
    m = GAS()
    for i in range(5):
        bake(ball(size * .75, (NX, 0, 0), m, r, n=10),
             loc=lambda t, i=i: (NX + .016 * wob(t, i, 5), -.02 + .01 * wob(t, i + 3, 5), -.44 + i * .058 + .014 * wob(t, i + 7, 6)))
    top = [(NX, -.02, .26), (NX, 0, .50)]
    for j, side in enumerate(((-.555, -.05), (-.40, -.195), (-.27, -.19))):
        x, y = side
        flow([(NX, -.02, -.34), (NX, -.02, -.155), (x, y, -.07), (x, y, .11)] + top, on, m, n, .95, size, .010, 20 + j, r)


def lighter(press, burn, loc=(0, 0, 0), s=1., door=None, gas=True, spin=None, thin=False, tall=.85, glow=16., seed=0):
    """The complete push-button lighter. door=None: cut open. door(t) = opening angle of the front half."""
    r = empty(loc)
    r.scale = (s, s, s)
    shell_half(False, r); tank_parts(r); head_parts(r, spin); button_parts(r, press); lever_parts(r, press)
    for z in (-1.35, -.72, -.02):
        cyl(.030, .17, (-.745, 0, z), BRASS(), r, n=16)
        ball(.032, (-.745, 0, z + .09), BRASS(), r, n=12)
    if door:
        hinge = empty((-.735, 0, 0), r)
        leaf = empty((.735, 0, 0), hinge)
        shell_half(True, leaf)
        disc(.13, .05, BRASS(), leaf, (0, -.435, -.95)); disc(.10, .06, IVORY(), leaf, (0, -.438, -.95))
        for i in range(3): box((.022, .02, .11), (-.04 + i * .04, -.47, -.95), TEAL(), leaf, .006)
        ball(.04, (.66, -.17, -.10), BRASS(), leaf, n=16)
        bake(hinge, rot=lambda t: (0, 0, -door(t)))
    if gas: gas_parts(r, press)
    flame((NX, 0, .50), burn, r, tall, .135, thin, seed, glow * s * s)
    return r


def thumb(r, press, lift, far=1.):
    """Big vinyl thumb on the button; lift(t) 0 = resting on it, 1 = gone."""
    K, e = mat("vinyl", SKIN, .42), empty((BX - .12, 0, .55), r)
    capsule(.19, .215, .50, (.15, 0, .19), K, e, (0, -(math.pi / 2 + .10), 0), 32)
    capsule(.215, .25, .70, (.65, 0, .245), K, e, (0, -(math.pi / 2 + .35), 0), 32)
    ball(.13, (.115, 0, .362), mat("vinyl", (.93, .70, .56), .25), e, (1.05, .85, .35), (0, -.25, 0))
    ball(.42, (1.62, 0, .62), K, e, (1.15, .85, .95))
    capsule(.37, .44, 2.2, (1.95, 0, .74), mat("vinyl", HERO["coat"], .5), e, (0, -(math.pi / 2 + .35), 0), 30)
    cyl(.43, .17, (1.98, 0, .75), IVORY(), e, (0, math.pi / 2 - .35, 0), 32)
    bake(e, loc=lambda t: (BX - .12 + .32 * far * lift(t), 0, .55 - drop(press(t)) + .75 * far * lift(t)),
         rot=lambda t: (0, .20 * lift(t) + .012 * wob(t, 4, 3), 0))
    return e


def wisp(r, t0):
    """Thread of smoke left behind when a flame has gone out."""
    plume((NX, 0, .58), .13, .85, 9, lambda t: .7 * smooth(t0, t0 + .15, t) * (1 - smooth(t0 + .5, t0 + 1.3, t)), "smoke", .9, 5, r)


# --- settings ---------------------------------------------------------------
def room(wall, floor, z=FLOOR, y=3., kind="wood", glow=170., tint=(1, .90, .78)):
    stage(floor, wall, y, z, kind)
    box((16, .07, .22), (0, y - .13, z + .11), IVORY(), None, .02)
    area((-.4, y - 2.0, z + 5.2), (0, y, z + 1.8), glow, tint, 2.2)


def window(x, y, z, w, h, sky=(.34, .58, .88), e=1.):
    box((w, .03, h), (x, y, z), mat("emit", sky, emit=e), None, 0)
    plate(rrect(w + .30, h + .30, .09), rrect(w - .04, h - .04, .05), .14, IVORY(), None, (x, y - .05, z))
    box((.06, .09, h), (x, y - .05, z), IVORY(), None, .01)
    box((w, .09, .06), (x, y - .05, z + .1 * h), IVORY(), None, .01)
    box((w + .46, .30, .08), (x, y - .14, z - h / 2 - .17), IVORY(), None, .02)
    for a, b, q in ((-.26, .18, .30), (.20, .30, .22), (.05, .24, .26)):
        ball(q * w * .55, (x + a * w, y - .02, z + b * h), mat("emit", (.86, .92, 1.), emit=1.), None, (1.5, .03, .6), n=18)


def shelf(x, y, z, w, seed=0):
    rnd = random.Random(seed)
    box((w, .42, .07), (x, y - .2, z), OAK(), None, .012)
    for sg in (-1, 1): prism([(-.03, -.26), (.03, -.26), (.03, 0), (-.03, 0)], .30, BRASS(), None, (x + sg * w * .38, y - .17, z - .03))
    n = max(2, int(w / .32))
    cols = [(.80, .66, .42), (.05, .24, .26), (.62, .40, .14), (.30, .42, .30), (.70, .68, .62)]
    for i in range(n):
        h, q = rnd.uniform(.24, .46), rnd.uniform(.085, .125)
        p = (x - w / 2 + (i + .5) * w / n, y - .2, z + .035)
        lathe([(q * .9, 0), (q, .03), (q, h * .7), (q * .55, h * .86), (q * .55, h)], mat("vinyl", cols[(i + seed) % 5], .35), None, p, n=22)
        cyl(q * .62, .05, (p[0], p[1], p[2] + h + .02), BRASS(), None, n=18)


def pendant(x, y, z, e=45.):
    tube([(x, y, z + .28), (x, y, z + 1.5), (x, y, z + 4.)], .018, DARK(), None, 8)
    cutaway([(.38, 0), (.32, .12), (.14, .26), (.05, .32)], BRASS(), None, (x, y, z), wall=.02, open_=10)
    ball(.12, (x, y, z + .05), mat("emit", (1, .78, .45), emit=3.), None, n=18)
    point((x, y - .1, z - .18), e, (1, .74, .42), .12)


def planks(y, z, col=(.36, .19, .085)):
    a, b = mat("wood", col, .55, scale=3), mat("wood", tuple(c * .72 for c in col), .6, scale=3)
    for i in range(13): box((.47, .07, 7), (-3. + i * .5, y, z + 3.2), a if i % 2 else b, None, .015)


def tiles(y, z):
    a, b = mat("paint", (.74, .63, .46), .35), mat("paint", (.30, .50, .48), .35)
    for i in range(9):
        for j in range(10): box((.47, .06, .47), (-2. + i * .5, y, z + .3 + j * .5), b if (i * 2 + j * 3) % 7 == 0 else a, None, .02)


def hook_set():
    """Setting, light and lighter surroundings shared by the first and the last shot."""
    world((.16, .24, .30), .75, (.34, .46, .55))
    room((.17, .36, .48), (.40, .21, .09), y=3., glow=230, tint=(.90, .95, 1))
    box((16, .09, .10), (0, 2.85, -.55), IVORY(), None, .02)
    shelf(1.30, 2.9, 1.45, 1.5, 2)
    three_lights((0, 0, .25), 2.1, 1.3)
    area((.6, -3.6, 2.4), (0, 0, .2), 95, (1, .93, .84), 1.4)
    dust((0, -.5, .5), (.9, .4, .9), 18, 1, size=.004)


# --- shots ------------------------------------------------------------------
def shot_hook(D, E):
    a, b = E["lift"], E["shrink"]
    hook_set()
    press = lambda t: 1 - smooth(a, b + .05, t)
    lift = lambda t: smooth(a + .02, D - .5, t)
    burn = lambda t: (1 + .22 * bump(t, .24, .13) + .10 * bump(t, .80, .14)) * (1 - .88 * smooth(b, D - .05, t))
    r = lighter(press, burn, door=lambda t: 0., gas=False, glow=20)
    thumb(r, press, lift)
    camera(push(HOOK_LOC, (-.22, -2.70, .72), 0, D), push(HOOK_AIM, (-.05, 0, .42), 0, D), 45, 1.6, lambda t: (-.05, -.22, .45), shake=.003)


def shot_snap(D, E):
    o, tip = E["open"], E["tip"]
    world((.12, .08, .05), .7, (.30, .21, .13))
    room((.30, .17, .08), (.30, .15, .06), y=2.7, glow=190, tint=(1, .82, .60))
    planks(2.58, FLOOR)
    shelf(1.15, 2.5, .95, 1.7, 4); shelf(-1.35, 2.5, 1.75, 1.3, 1)
    for x, z, q in ((-1.35, .75, .26), (-.95, .32, .17), (1.5, .15, .22)):
        gear(q, .06, 16, BRASS(), None, (x, 2.47, z)); disc(q * .35, .09, DARK(), None, (x, 2.47, z), 20)
    for i in range(3):
        lathe([(.09, 0), (.11, .03), (.11, .12), (.06, .16)], BRASS() if i % 2 else STEEL(), None, (1.0 + .24 * i, -.75 + .2 * i, FLOOR), n=20)
    press = lambda t: 1 - smooth(tip - .05, tip + .07, t) + abs(ring(t - tip - .07, .16, 3.5, 7))
    lift = lambda t: smooth(tip - .16, tip + .42, t)
    door = lambda t: .05 * abs(math.sin(t * 16)) * smooth(0, .2, t) * (1 - smooth(.3, .45, t)) + 2.15 * smooth(o - .22, tip - .10, t) + ring(t - tip + .10, .07, 2.5, 4)
    burn = lambda t: (1 + .12 * bump(t, .45, .15)) * (1 - smooth(tip, tip + .22, t))
    r = lighter(press, burn, door=door, glow=20, seed=3)
    thumb(r, press, lift, 1.3)
    wisp(r, tip + .16)
    three_lights((0, 0, 0), 2., 1.3)
    area((1.1, -3.4, .9), (0, 0, -.1), 85, (1, .90, .78), 1.1)
    dust((0, -.8, .2), (1.1, .5, 1.2), 18, 2, size=.005)
    camera(push((1.30, -4.20, .72), (.62, -3.45, .30), 0, D), push((-.06, 0, .06), (-.02, 0, .10), 0, D), 45, 2., lambda t: (0, -.1, 0), shake=.004,
           kick=lambda t: .012 * math.exp(-8 * (t - tip)) if t >= tip else 0)


def shot_press(D, E):
    a, b = E["push"], E["squash"]
    world((.34, .28, .20), .75, (.55, .47, .36))
    room((.62, .50, .34), (.42, .24, .11), y=2.7, glow=150)
    tiles(2.57, FLOOR)
    window(-1.15, 2.50, 1.45, .95, 1.25)

    def press(t):
        p = .50 * smooth(a + .08, a + .95, t) + .12 * smooth(a + 1.0, b - .15, t) + .38 * smooth(b - .15, b + .28, t)
        return p - .05 * bump(t, a + 1.25, .12) - ring(t - b - .28, .05, 4, 6) * .6 - .13 * bump(t, b + .80, .16)
    lift = lambda t: .30 * (1 - smooth(-.10, a + .08, t))
    r = lighter(press, lambda t: 0., gas=False, glow=0)
    gas_parts(r, press, 6, .016)
    thumb(r, press, lift)
    three_lights((.1, 0, 0), 1.7, 1.2)
    area((1.6, -2.6, .5), (.3, 0, -.25), 55, (1, .92, .80), .8)
    l = point((.72, -.65, -.20), 0, (1, .72, .42), .1); bake_energy(l, lambda t: 2 + 9 * smooth(b - .2, b + .3, t))
    dust((.1, -.5, .1), (.7, .3, .7), 16, 3, size=.004)
    camera(push((.20, -3.05, .42), (.92, -2.20, .02), .2, D), push((.06, 0, .14), (.25, 0, -.06), .2, D), 45, 2.2, lambda t: (.2, -.1, -.05), shake=.003,
           kick=lambda t: .006 * bump(t, b + .22, .10))


def shot_gas(D, E):
    u, g = E["unseal"], E["ignite"]
    world((.03, .09, .11), .7, (.08, .24, .29))
    room((.03, .145, .175), (.10, .075, .05), y=2.6, glow=170, tint=(.74, .92, 1))
    # machine-room wall: upright pipes with collars, a riveted band and a round gauge
    for i, x in enumerate((-2.45, -1.85, -1.50, -.30, .10, .75)):
        M = BRASS() if i % 2 else STEEL()
        tube([(x, 2.34, FLOOR), (x, 2.34, .8), (x, 2.34, 3.6)], .07, M, None, 12)
        for z in (-.85, .15, 1.25): cyl(.105, .10, (x, 2.34, z), DARK() if i % 2 else BRASS(), None, n=20)
    box((6, .08, .20), (-.8, 2.47, -.35), FRAME(), None, .02)
    for i in range(12): ball(.030, (-3.2 + i * .42, 2.42, -.35), BRASS(), None, n=10)
    disc(.34, .10, BRASS(), None, (-.90, 2.44, .95)); disc(.29, .12, IVORY(), None, (-.90, 2.42, .95))
    box((.03, .03, .24), (-.84, 2.34, 1.02), DARK(), None, .005, (0, .6, 0))

    press = lambda t: clamp(.035 * (1 + wob(t, 3, 14)) * smooth(0, u, t) * (1 - smooth(u, u + .1, t)) + smooth(u, u + .42, t) - ring(t - u - .42, .12, 2.6, 4) + .03 * wob(t, 8, 4) * smooth(u + .5, u + .9, t), 0, 1.03)
    # sparks fly from s0 to s1; the burner stays dark until f0, so the sparks are seen alone first and then overlap the small flame
    s0, s1, f0 = g - .15, g + .50, g + .27
    burn = lambda t: smooth(f0, f0 + .68, t) * (1 + .10 * bump(t, f0 + .78, .16))
    spin = lambda t: -.25 * smooth(g - .60, g - .28, t) + 2.9 * smooth(s0 - .06, s1 + .05, t)
    r = lighter(press, burn, gas=False, spin=spin, tall=.74, glow=13, seed=6)
    gas_parts(r, press, 13, .017)
    flow([(NX, -.02, .52), (NX + .01, -.03, .66), (NX - .01, -.03, .84)], lambda t: smooth(u + .45, u + .85, t) * (1 - smooth(f0 - .05, f0 + .12, t)), GAS(), 7, 1.1, .014, .014, 31, r)
    plume((NX, -.15, -.12), .17, .42, 10, lambda t: .8 * smooth(.3, .8, press(t)) * (1 - .6 * smooth(g, g + .4, t)), "steam", 1., 8, r)
    thumb(r, press, lambda t: .18 * (1 - smooth(u - .3, u, t)))
    spark_stream(r, s0, s1, 10)
    three_lights((-.3, 0, .05), 1.35, .9)
    area((-1.5, -2.0, .5), (NX, 0, -.1), 32, (.72, .92, 1), .7)

    # seen from the button side: seal on its nozzle -> wheel and burner, held through the sparks -> back with the grown flame
    k1 = lambda t: smooth(0, g - 1.1, t)
    k2 = lambda t: smooth(g - 1.30, g - .45, t)
    k3 = lambda t: smooth(g + .30, D + .15, t)
    camera(lambda t: vlerp(vlerp(vlerp((.14, -1.30, -.06), (.04, -1.20, .03), k1(t)), (.24 - .03 * (t - g), -1.68, .66), k2(t)), (.08, -2.32, .70), k3(t)),
           lambda t: vlerp(vlerp(vlerp((-.31, 0, -.10), (-.32, 0, -.02), k1(t)), (-.165, 0, .42), k2(t)), (-.20, 0, .48), k3(t)), 45, 3.2,
           lambda t: vlerp((NX, -.10, -.08), (-.20, -.11, .55), k2(t)), shake=.002,
           kick=lambda t: .004 * bump(t, g - .08, .08))


def shot_release(D, E):
    a, c, out = E["let"], E["clamp"], E["out"]
    world((.13, .17, .11), .75, (.30, .37, .24))
    room((.19, .29, .17), (.34, .18, .08), y=3., glow=260, tint=(1, .95, .80))
    window(2.15, 2.85, 2.35, 1.15, 1.6, (.42, .66, .92), 1.1)
    for x in (-1.6, .1, 1.8): box((.22, 6, .26), (x, .6, 4.35), OAK(), None, .03)
    box((16, .10, .12), (0, 2.84, .75), IVORY(), None, .02)
    shelf(.55, 2.9, 1.30, 1.25, 3)

    def press(t):
        k = clamp((t - a - .10) / (c - a - .10))
        return 1 - .03 * abs(wob(t, 2, 9)) * (1 - k) - k ** 3 * (1 - .03 * abs(wob(t, 2, 9))) * 1. + abs(ring(t - c, .17, 2.8, 6))
    lift = lambda t: smooth(a - .05, c + .10, t)
    burn = lambda t: (1 + .14 * bump(t, .25, .15)) * (1 - .25 * smooth(c - .1, c + .1, t) - .75 * smooth(c + .05, out, t))
    r = lighter(press, burn, thin=True, tall=.95, glow=19, seed=9)
    thumb(r, press, lift, 1.9)
    wisp(r, out - .08)
    three_lights((0, 0, .1), 1.9, 1.2)
    area((-1.3, -2.6, -.5), (0, 0, 0), 48, (1, .92, .80), .9)
    l = point((-.75, -.60, -.15), 0, (1, .80, .55), .08); bake_energy(l, lambda t: 3 + 11 * bump(t, c + .05, .16))
    dust((0, -.5, .3), (.9, .4, .9), 18, 5, size=.004)
    camera(push((-1.05, -2.02, -.44), (-.66, -1.84, -.36), 0, D), push((.02, 0, .30), (-.04, 0, .37), 0, D), 32, 2.4, lambda t: (-.15, -.1, 0), shake=.004,
           kick=lambda t: .020 * math.exp(-7 * (t - c)) if t >= c else 0)


def lid_lighter(loc, opening, burn):
    """Lid-top lighter: brass case, hinged lid, perforated chimney with a wick. Nothing in it closes by itself."""
    r, B, S, K = empty(loc), BRASS(), STEEL(), DARK()
    box((1.0, .50, 1.44), (0, 0, -1.10), B, r, .07)
    box((1.015, .515, .05), (0, 0, -.42), S, r, .015)
    for z in (-1.55, -.66): box((.84, .02, .025), (0, -.252, z), S, r, .006)
    for x in (-.42, .42): box((.025, .02, .91), (x, -.252, -1.105), S, r, .006)
    prism([(0, -.20), (.17, 0), (0, .20), (-.17, 0)], .03, IVORY(), r, (0, -.255, -1.10))
    box((.90, .42, .09), (0, 0, -.345), S, r, .02)
    box((.54, .34, .40), (-.02, 0, -.11), S, r, .03)
    box((.46, .26, .02), (-.02, 0, .092), K, r, .004)
    for i in range(4):
        for j in range(2): disc(.036, .02, K, r, (-.20 + i * .12, -.167, -.20 + j * .15), 16)
    lathe([(.055, .02), (.06, .10), (.05, .17), (.02, .19)], mat("vinyl", (.72, .66, .52), .9), r, (-.02, 0, 0), n=16)
    gear(.10, .14, 18, K, r, (.34, 0, -.17)); disc(.035, .20, B, r, (.34, 0, -.17), 16)
    for y in (-.10, .10): box((.05, .03, .18), (.34, y, -.24), S, r, .008)
    prism([(-.05, -.10), (.03, -.10), (.05, .06), (-.03, .09)], .08, B, r, (-.38, 0, -.20))
    # hinge barrel on the top left edge of the case: fixed steel knuckles, brass knuckles that turn with the lid
    hx, hz = -.55, -.385
    h = empty((hx, 0, hz), r)
    bake(h, rot=lambda t: (0, -opening(t), 0))
    for y in (-.20, 0, .20): cyl(.060, .094, (hx, y, hz), S, r, (math.pi / 2, 0, 0), 22)
    for y in (-.10, .10): cyl(.060, .094, (0, y, 0), B, h, (math.pi / 2, 0, 0), 22)
    cyl(.026, .54, (hx, 0, hz), B, r, (math.pi / 2, 0, 0), 16)
    box((.024, .44, .24), (-.506, 0, -.53), S, r, .006)
    box((.024, .44, .24), (.044, 0, .17), S, h, .006)
    # the lid carries the same engraved frame and half of the diamond, so it reads as the top of this case
    box((1.0, .50, .60), (.55, 0, .305), B, h, .07)
    box((1.015, .515, .045), (.55, 0, .030), S, h, .012)
    box((.88, .40, .03), (.55, 0, .003), K, h, .006)
    for z in (.11, .51): box((.84, .02, .025), (.55, -.252, z), S, h, .006)
    for x in (.13, .97): box((.025, .02, .42), (x, -.252, .31), S, h, .006)
    prism([(-.13, -.07), (.13, -.07), (0, .09)], .03, IVORY(), h, (.55, -.255, .30))
    flame((-.02, 0, .13), burn, r, .98, .17, False, 14, 24)
    return r


def shot_lid(D, E):
    b, s = E["burn"], E["shut"]
    world((.13, .09, .06), .75, (.30, .22, .15))
    room((.34, .20, .10), (.018, .085, .10), y=3., kind="paint", glow=300, tint=(1, .80, .56))
    planks(2.90, FLOOR - 4.2, (.24, .12, .05))
    box((16, .16, .12), (0, 2.84, 2.53 + FLOOR), OAK(), None, .02)
    shelf(-1.30, 2.88, 2.15, 2.1, 5); shelf(1.40, 2.88, 2.60, 1.8, 2)
    pendant(.12, 1.9, 2.60, 60)
    for i, (x, y) in enumerate(((-1.38, -1.05), (-1.10, -1.30), (.12, -1.05), (1.30, -1.15))):
        cyl(.10 + .02 * (i % 2), .05, (x, y, FLOOR + .025), BRASS() if i % 2 else STEEL(), None, n=6)
        cyl(.05, .11, (x, y, FLOOR + .075), STEEL() if i % 2 else BRASS(), None, n=18)
    # the lid stands upright at about 100 degrees; lid + case + right lighter span x = -1.73 ... 1.73
    opening = lambda t: 1.42 + .33 * smooth(-.05, .40, t) + ring(t - .38, .07, 2.4, 4)
    left = lambda t: .85 + .15 * smooth(0, .4, t) + .30 * bump(t, b + .1, .22) + .12 * bump(t, 2.1, .25) + .26 * bump(t, s + .75, .28)
    lid_lighter((-.40, 0, 0), opening, left)

    def press(t):
        k = clamp((t - s + .36) / .36)
        return 1 - .10 * bump(t, 1.85, .14) - k ** 3 + abs(ring(t - s, .17, 3, 6))
    lift = lambda t: smooth(s - .44, s + .45, t)
    r = lighter(press, lambda t: (1 + .10 * bump(t, .7, .2)) * (1 - smooth(s, s + .36, t)), loc=(.985, 0, 0), glow=20, seed=2)
    thumb(r, press, lift, 1.3)
    wisp(r, s + .28)
    three_lights((0, 0, -.1), 2.3, 1.6)
    area((1.0, -4.6, 1.2), (.5, 0, -.4), 190, (1, .91, .80), 1.6)
    area((-2.3, -3.6, 1.0), (-1.35, 0, .05), 70, (1, .88, .70), 1.)
    l = point((1.38, -.95, -.10), 0, (1, .82, .58), .1); bake_energy(l, lambda t: 4 + 16 * smooth(s - .6, s, t))
    dust((0, -1, .3), (1.5, .6, 1.5), 20, 6, size=.007)
    camera(push((-.50, -9.25, 1.15), (.32, -8.75, .66), 0, D), push((-.03, 0, -.30), (-.02, 0, -.26), 0, D), 45, 1.8, lambda t: (0, -.1, 0), shake=.004,
           kick=lambda t: .008 * math.exp(-7 * (t - s)) if t >= s else 0)


def stopwatch(loc, q, angle, click):
    """Giant stopwatch without figures: cream face, petrol case, amber wedge for the first two seconds."""
    r, P, B, K = empty(loc), mat("paint", (.025, .16, .19), .35), BRASS(), mat("vinyl", (.012, .03, .04), .4)
    ringpts = lambda a: [(a * math.cos(2 * math.pi * i / 64), a * math.sin(2 * math.pi * i / 64)) for i in range(64)]
    disc(q + .09, .20, P, r, n=64)
    plate(ringpts(q + .06), ringpts(q - .005), .09, B, r, (0, -.09, 0), .012)
    disc(q, .03, mat("vinyl", (.82, .73, .56), .5), r, (0, -.105, 0), 64)
    arc = [(q * .86 * math.sin(WEDGE * i / 30), q * .86 * math.cos(WEDGE * i / 30)) for i in range(31)]
    prism([(0, 0)] + arc[::-1], .012, mat("paint", (1., .52, .07), .4), r, (0, -.125, 0), bevel=0)
    for i in range(30):
        a, big = 2 * math.pi * i / 30, i % 5 == 0
        h = .10 if big else .055
        box((.022 if big else .012, .014, h), ((q * .95 - h / 2) * math.sin(a), -.130, (q * .95 - h / 2) * math.cos(a)), K, r, 0, (0, a, 0))
    e = empty((0, -.155, 0), r)
    bake(e, rot=lambda t: (0, angle(t), 0))
    prism([(-.022, -.15), (.022, -.15), (.016, q * .70), (0, q * .84), (-.016, q * .70)], .018, K, e, bevel=.003)
    ball(.05, (0, 0, -.15), K, e, (1, .3, 1), n=18)
    disc(.05, .05, B, e, n=24)
    cyl(.065, .12, (0, 0, q + .13), P, r, n=24)
    c = empty((0, 0, q + .24), r)
    cyl(.105, .11, (0, 0, 0), B, c, n=14)
    bake(c, loc=lambda t: (0, 0, q + .24 - .045 * click(t)))
    for sg in (-1, 1):
        x = sg * (q + .14) * math.sin(.62); z = (q + .14) * math.cos(.62)
        cyl(.045, .12, (x, 0, z), B, r, (0, sg * .62, 0), 16)
    return r


WEDGE = 2 * math.pi / 3


def shot_limit(D, E):
    a, v, s = E["let"], E["vanish"], E["stop"]
    world((.18, .13, .19), .75, (.38, .29, .38))
    room((.27, .17, .29), (.42, .23, .10), z=0, y=2.6, glow=230, tint=(1, .90, .88))
    for i in range(15): box((.42, .05, 1.15), (-3.1 + i * .45, 2.47, .78), IVORY(), None, .03)
    box((16, .12, .09), (0, 2.43, 1.40), IVORY(), None, .02)
    window(1.50, 2.48, 2.55, .95, 1.35)
    shelf(-1.50, 2.5, 2.25, 1.1, 1)
    # stopwatch on its stand
    sweep = lambda t: WEDGE * .97 * clamp((t - a) / (s - a)) + ring(t - s, .05, 4, 6)
    stopwatch((-.10, .72, 2.06), .58, sweep, lambda t: bump(t, a, .10) + bump(t, s, .10))
    cyl(.05, 1.42, (-.10, .80, .71), BRASS(), None, n=20)
    lathe([(.34, 0), (.34, .06), (.27, .10), (.10, .13), (.07, .20)], OAK(), None, (-.10, .80, 0), n=40)
    lathe([(.08, 0), (.10, .05), (.08, .10)], BRASS(), None, (-.10, .80, 1.28), n=24)
    # lighter on a low block, button towards the figure
    press = lambda t: 1 - smooth(a + .05, a + .36, t) + abs(ring(t - a - .36, .15, 3, 7))
    burn = lambda t: (1 + .15 * bump(t, .30, .15)) * (1 - .45 * smooth(a + .25, a + .5, t) - .55 * smooth(a + .45, v, t))
    r = lighter(press, burn, loc=(-.35, -.05, .805), s=.42, tall=.95, glow=32, seed=4)
    wisp(r, v - .06)
    oval(.36, .24, -1, 1, 0, .04, OAK(), empty((-.35, -.05, 0)))
    # the recurring hero
    f = person((.38, 0, 0), **HERO)
    K = mat("vinyl", SKIN, .42)
    capsule(.036, .033, .085, (0, -.02, -.355), K, f.arm["L"], n=16)
    up = lambda t: smooth(a - .03, a + .42, t)
    f.arms(lambda t: {"L": (-.12, 1.98 + .62 * up(t) + .05 * wob(t, 2, 2) * up(t) - .03 * bump(t, a - .12, .1)),
                      "R": (-.25 - .55 * smooth(v, v + .5, t) + .10 * wob(t, 5, 1.5), .28 + .35 * smooth(v, v + .5, t))})
    bake(f.head, rot=lambda t: (-.05 - .20 * smooth(v + .1, v + .6, t) + .10 * bump(t, s + .25, .2), .04 * wob(t, 6, 1), -.50 + .18 * smooth(v + .1, v + .6, t)))
    bake(f.body, rot=lambda t: (0, .05 * smooth(a, a + .4, t) + .015 * wob(t, 7, 1.2), 0))
    f.blink([.30, 1.75, 3.25], lambda t: 1 + .14 * bump(t, v, .4))
    f.brow(lambda t: (.035 * smooth(a, a + .3, t), -.10))
    # foreground odds and ends on the table
    for i, (x, y) in enumerate(((-.66, -.75), (.60, -.70), (.74, -.58))):
        cyl(.07, .035, (x, y, .018), STEEL() if i % 2 else BRASS(), None, n=6); cyl(.03, .08, (x, y, .05), BRASS(), None, n=14)
    box((.52, .09, .025), (-.18, -.78, .013), IVORY(), None, .006, (0, 0, .12))
    three_lights((0, 0, 1.05), 2., 1.4)
    area((-1.3, -2.9, 2.5), (-.1, .6, 1.9), 75, (1, .93, .82), 1.2)
    dust((0, -.6, 1.2), (.9, .4, 1.), 18, 8, size=.004)
    camera(push((.28, -4.25, 1.45), (-.20, -3.75, 1.22), 0, D), push((.0, .1, 1.08), (-.02, .1, 1.13), 0, D), 45, 2.4, lambda t: (0, .0, 1.1), shake=.005)


def shot_close(D, E):
    g, v = E["glow"], E["reveal"]
    hook_set()
    calm = lambda t: 1 - smooth(D - 1.5, D - .25, t)                # every movement settles back into the first frame of the hook
    press = lambda t: 1 - calm(t) * (.05 + .05 * math.sin(5.2 * t) + .09 * bump(t, v + .75, .16))
    burn = lambda t: 1 + calm(t) * (.20 * bump(t, g + .05, .18) + .12 * bump(t, v + .9, .22))
    door = lambda t: (.30 + .10 * bump(t, g, .2) + 1.30 * smooth(g + .25, v + .10, t) + ring(t - v - .10, .07, 2, 3)) * (1 - smooth(D - 1.35, D - .12, t))
    r = lighter(press, burn, door=door, glow=20)
    thumb(r, press, lambda t: 0.)
    l = point((.55, -1.0, -.12), 0, (1, .80, .55), .12)
    bake_energy(l, lambda t: calm(t) * (4 + 12 * bump(t, g, .3) + 24 * smooth(g + .5, v, t) * (1 + .25 * math.sin(4 * t))))
    a = area((1.5, -2.4, .3), (0, 0, -.05), 0, (1, .92, .82), .8)
    bake_energy(a, lambda t: 42 * calm(t))
    k1, k2 = (lambda t: smooth(0, v + .7, t)), (lambda t: smooth(v + .85, D, t))
    camera(lambda t: vlerp(vlerp((.95, -3.25, .74), (1.05, -2.72, .22), k1(t)), HOOK_LOC, k2(t)),
           lambda t: vlerp(vlerp((.03, 0, .30), (.02, 0, .20), k1(t)), HOOK_AIM, k2(t)), 45, 1.6,
           lambda t: vlerp((.0, -.12, .05), (-.05, -.22, .45), k2(t)), shake=.003)

def spark_stream(r, t0, t1, n=10):
    """Thick amber streaks thrown in an arc from the upper left rim of the spark wheel into the burner mouth between t0 and t1."""
    rnd = random.Random(12)
    hot, amber = mat("emit", (1, .72, .28), emit=8.), mat("emit", (1, .40, .05), emit=5.)
    on = lambda t: smooth(t0 - .03, t0 + .02, t) * (1 - smooth(t1 - .05, t1 + .03, t))
    for i in range(n):
        a = (-.070 + rnd.uniform(-.015, .015), -.125, .580 + rnd.uniform(-.02, .02))
        b = (-.20 + rnd.uniform(-.02, .02), -.185, .70 + rnd.uniform(-.08, .09))
        c = (NX + rnd.uniform(-.02, .04), -.060, .550 + rnd.uniform(-.005, .04))
        ph, k = i / n, rnd.uniform(1.9, 2.7)
        o = ball(.014, a, hot if i % 2 else amber, r, n=10)
        o.visible_shadow = False

        def u(t, ph=ph): return ((t - t0) / .30 + ph) % 1

        def loc(t, a=a, b=b, c=c, u=u):
            q = u(t)
            return vlerp(vlerp(a, b, q), vlerp(b, c, q), q)

        def rot(t, a=a, b=b, c=c, u=u):
            d = vlerp(tuple(y - x for x, y in zip(a, b)), tuple(y - x for x, y in zip(b, c)), u(t))
            size = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) + 1e-6
            return (-math.asin(clamp(d[1] / size, -1, 1)), math.atan2(d[0], d[2]), 0)

        def scl(t, u=u, k=k):
            e = max(.001, on(t) * min(1, .4 + u(t) * 6, (1 - u(t)) * 7))
            return (e, e, e * k)
        bake(o, loc=loc, rot=rot, scale=scl)
    # a few thin strays spraying off the same contact point
    sparks((-.07, -.125, .59), t0, t1 - .1, 14, (1, .50, .12), (-.8, -.25, .75), 1.3, .22, 7, r, .006)
    # glowing contact point on the wheel rim
    f = ball(.026, (-.066, -.118, .575), hot, r, n=14)
    f.visible_shadow = False
    bake(f, scale=lambda t: (lambda e: (e, e, e))(max(.001, on(t) * (.85 + .35 * wob(t, 3, 14)))))
    l = point((-.17, -.36, .64), 0, (1, .66, .28), .04, r)
    bake_energy(l, lambda t: 7 * on(t) * (1 + .5 * wob(t, 8, 12)))
