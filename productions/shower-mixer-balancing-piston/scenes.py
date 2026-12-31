"""Scenes of shower-mixer-balancing-piston, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
FACE = (math.pi / 2, 0, 0)        # lathe axis towards the camera
SIDE = (0, math.pi / 2, 0)        # lathe axis along +X
VALVE_AT = (0, .55, -1.10)        # valve centre inside the wall, handle at the origin
TRAVEL = .22                      # full travel of the piston in valve units


# ---------------------------------------------------------------- materials
def chrome(): return mat("metal", (.74, .78, .82), .20)
def bronze(): return mat("metal", (.52, .33, .13), .38)
def tile_mat(): return mat("paint", (.028, .150, .180), .28)
def grout_mat(): return mat("concrete", (.13, .27, .30), .8)
def wood_mat(): return mat("wood", (.36, .19, .08), .55, scale=3)
def cream_mat(): return mat("paint", (.80, .69, .52), .5)
def ceramic(): return mat("paint", (.84, .80, .72), .25)
def hot_water(): return own("hotwater", (1, .46, .06), .62, .38, .1)
def cold_water(): return own("coldwater", (.08, .40, .95), .62, .34, .1)
def mix_water(): return own("mixwater", (.78, .80, .70), .32, .16, .1)
def hot_bead(): return own("hotbead", (1, .68, .22), .92, .7, .1)
def cold_bead(): return own("coldbead", (.55, .82, 1), .92, .6, .1)
def hot_paint(): return mat("paint", (1, .52, .08), .35)
def cold_paint(): return mat("paint", (.08, .36, .85), .35)


# ---------------------------------------------------------------- small shared parts
def bolt(loc, r=.05, parent=None, m=None):
    lathe([(r * 1.5, 0), (r * 1.5, .012)], STEEL(), parent, loc, FACE, n=20)
    lathe([(r, .012), (r, .05), (r * .8, .062)], m or DARK(), parent, loc, FACE, n=6, sharp=True)


def circle(r): return rrect(2 * r, 2 * r, r * .985)


def handle(parent=None, loc=(0, 0, 0), ang=lambda t: .45):
    """Chrome shower handle: escutcheon on the wall plane y=0, lever pointing down to the left."""
    r = empty(loc, parent)
    C = chrome()
    lathe([(.001, 0), (.62, 0), (.64, .015), (.635, .04), (.56, .075), (.40, .095), (.001, .10)], C, r, (0, 0, 0), FACE, n=80)
    lathe([(.42, .08), (.44, .112), (.47, .112), (.49, .075)], BRASS(), r, (0, 0, 0), FACE, n=72)
    lathe([(.29, .09), (.29, .13), (.25, .15), (.22, .15)], C, r, (0, 0, 0), FACE, n=60)
    cyl(.20, .20, (0, -.19, 0), C, r, FACE, 48)
    for i in range(14):
        a = 2 * math.pi * i / 14
        box((.03, .10, .02), (.205 * math.cos(a), -.205, .205 * math.sin(a)), DARK(), r, .006, (0, -a, 0))
    for i in range(9):
        a = math.radians(30 + i * 15)
        box((.055, .02, .012), (.55 * math.cos(a), -.078, .55 * math.sin(a)), DARK(), r, .004, (0, -a, 0))
    ball(.042, (-.555, -.070, .10), hot_paint(), r, (1, .5, 1), n=18)
    ball(.042, (.555, -.070, .10), cold_paint(), r, (1, .5, 1), n=18)
    for x in (-.40, .40):
        cyl(.038, .03, (x, -.098, -.36), STEEL(), r, FACE, 18)
        box((.055, .012, .010), (x, -.114, -.36), DARK(), r, .002, (0, .6, 0))
    k = empty((0, -.28, 0), r)
    lathe([(.001, 0), (.25, 0), (.27, .02), (.27, .14), (.245, .20), (.15, .245), (.001, .262)], C, k, (0, 0, 0), FACE, n=60)
    lathe([(.272, .05), (.283, .07), (.272, .09)], BRASS(), k, (0, 0, 0), FACE, n=60)
    lathe([(.10, .23), (.105, .262), (.08, .275), (.001, .278)], BRASS(), k, (0, 0, 0), FACE, n=36)
    lv = capsule(.125, .085, .62, (0, -.13, -.12), C, k, n=32)
    lv.scale = (1.15, .72, 1)
    lathe([(.092, -.02), (.104, 0), (.092, .02)], BRASS(), k, (0, -.13, -.56), (0, 0, 0), (1.12, .74, 1), 30)
    bake(k, rot=lambda t: (0, ang(t), 0))
    return r


def spool(parent, shift, loc=(0, 0, 0), sc=1.):
    """The protecting part: vermilion balancing piston, axis along X, shift(t) in valve units towards the cold side."""
    e = empty(loc, parent)
    e.scale = (sc, sc, sc)
    s = empty((0, 0, 0), e)
    half = [(.001, -.90), (.27, -.90), (.325, -.86), (.325, -.82), (.30, -.81), (.30, -.77), (.325, -.76), (.325, -.66),
            (.305, -.62), (.24, -.585), (.12, -.57), (.12, -.06), (.15, -.04)]
    lathe(half + [(r, -z) for r, z in half[::-1]], SAFE(), s, (0, 0, 0), SIDE, n=56)
    for x in (-.79, .79):
        lathe([(.300, -.018), (.320, 0), (.300, .018)], DARK(), s, (x, 0, 0), SIDE, n=48)
    bake(s, loc=lambda t: (shift(t), 0, 0))
    return s


def valve(shift, parent=None, loc=(0, 0, 0), sc=1., cut=True):
    """Brass balancing valve. Hot enters bottom left, cold bottom right, mixed water leaves at the top.
    cut=True: section through the middle. cut=False: closed body with a small window."""
    v = empty(loc, parent)
    v.scale = (sc, sc, sc)
    B, N, S = BRASS(), bronze(), STEEL()

    def block(x0, x1, z0, z1): box((x1 - x0, .5, z1 - z0), ((x0 + x1) / 2, .262, (z0 + z1) / 2), B, v, .012)
    block(-1.30, -.20, .37, .62)
    block(.20, 1.30, .37, .62)
    block(-1.30, -.63, -.62, -.37)
    block(-.27, .27, -.62, -.37)
    block(.63, 1.30, -.62, -.37)
    block(-1.30, -1.15, -.38, .38)
    block(1.15, 1.30, -.38, .38)
    box((2.6, .08, 1.24), (0, .54, 0), N, v, .015)
    ax = empty((0, 0, 0), v, SIDE)
    for x0, x1, op, spin in ((-1.15, -.63, 180, 0), (-.63, -.27, 220, 20), (-.27, -.20, 180, 0), (-.20, .20, 220, -20),
                             (.20, .27, 180, 0), (.27, .63, 220, 20), (.63, 1.15, 180, 0)):
        cutaway([(.40, x0), (.40, x1)], N, ax, (0, 0, 0), (0, 0, math.radians(spin)), .04, op, 30)
    for sg in (-1, 1):
        lathe([(.30, 0), (.30, .05), (.24, .08), (.24, .13), (.10, .15)], B, v, (sg * 1.30, .20, 0), (0, sg * math.pi / 2, 0), n=36, sharp=True)
        tube([(sg * .62, .05, -.92), (sg * 1.52, .05, -.92), (sg * 1.52, .05, 0), (sg * 1.40, .05, 0)], .045, S, v, 14)
        lathe([(.075, -.04), (.075, .04)], B, v, (sg * .72, .05, -.92), SIDE, n=6, sharp=True)
    if cut:
        for x, z0, z1, r in ((-.45, -2.9, -.62, .22), (.45, -2.9, -.62, .22), (0, .62, 2.7, .24)):
            cutaway([(r, z0), (r, z1)], S, v, (x, 0, 0), (0, 0, 0), .04, 165, 36)
            zf = z0 if z0 > 0 else z1 - .14
            cutaway([(r + .10, zf), (r + .10, zf + .14)], B, v, (x, .0, 0), (0, 0, 0), .10, 170, 36)
            zg = 1.25 if z0 > 0 else -1.55
            cutaway([(r + .06, zg), (r + .06, zg + .10)], N, v, (x, .0, 0), (0, 0, 0), .06, 170, 36)
    else:
        for x, z0, z1, r in ((-.45, -2.9, -.62, .20), (.45, -2.9, -.62, .20), (0, .62, 3.6, .20)):
            cyl(r, z1 - z0, (x, .1, (z0 + z1) / 2), S, v, n=32)
            zf = z0 + .08 if z0 > 0 else z1 - .08
            lathe([(r + .10, -.08), (r + .10, .08)], B, v, (x, .1, zf), n=6, sharp=True)
        cyl(.212, .16, (-.45, .1, -1.12), hot_paint(), v, n=32)
        cyl(.212, .16, (.45, .1, -1.12), cold_paint(), v, n=32)
        plate(rrect(2.6, 1.24, .10), rrect(2.14, .68, .14), .40, B, v, (0, -.20, 0), .02)
        plate(rrect(2.28, .82, .20), rrect(2.10, .64, .14), .05, S, v, (0, -.42, 0), .012)
        prism(rrect(2.14, .68, .14), .012, glassy((.75, .90, .95), .10), v, (0, -.40, 0), bevel=0)
    yb = 0 if cut else -.40
    for x, z in ((-1.2, .5), (-.62, .5), (.62, .5), (1.2, .5), (-1.2, -.5), (0, -.5), (1.2, -.5)):
        bolt((x, yb + .008, z), .042, v)
    spool(v, shift)
    return v


def gauge(loc, col, ang, r=.36):
    """Needle gauge without numbers."""
    g = empty(loc)
    lathe([(r, 0), (r + .05, .02), (r + .05, .12), (r + .02, .15), (r, .15), (r - .02, .06), (.001, .06)], BRASS(), g, (0, 0, 0), FACE, n=60)
    disc(r - .015, .02, mat("paint", (.88, .82, .68), .5), g, (0, -.07, 0))
    for i in range(9):
        a = -1.2 + 2.4 * i / 8
        box((.018, .012, .07 if i % 2 == 0 else .04), (math.sin(a) * r * .80, -.085, math.cos(a) * r * .80), DARK(), g, .002, (0, a, 0))
    for i in range(5):
        a = -.55 + 1.1 * i / 4
        box((r * .24, .010, .035), (math.sin(a) * r * .52, -.085, math.cos(a) * r * .52), col, g, .004, (0, a, 0))
    n = empty((0, -.105, 0), g)
    prism([(-.026, -.07), (.026, -.07), (.007, r * .82), (-.007, r * .82)], .014, DARK(), n, bevel=0)
    cyl(.045, .04, (0, -.01, 0), BRASS(), n, FACE, 20)
    bake(n, rot=lambda t: (0, ang(t), 0))
    return g


def shower_head(loc, sc=1., parent=None):
    """Round shower rose, origin in the centre of its lower face."""
    h = empty(loc, parent)
    h.scale = (sc, sc, sc)
    lathe([(.27, 0), (.31, .02), (.32, .05), (.29, .09), (.13, .16), (.07, .20), (.06, .32)], chrome(), h, n=48)
    lathe([(.315, .025), (.332, .045), (.315, .065)], BRASS(), h, n=48)
    ball(.085, (0, 0, .28), BRASS(), h, n=20)
    for q, k in ((.09, 5), (.20, 10)):
        for i in range(k):
            a = 2 * math.pi * i / k
            ball(.018, (q * math.cos(a), q * math.sin(a), -.002), DARK(), h, n=8)
    return h


# ---------------------------------------------------------------- the shower wall of hook, piston and close
def grid_wall(x0, x1, z0, z1):
    """Petrol tiled wall with the opening (x +-1.2, z -1.92..0.96) that panel() fills."""
    T, G = tile_mat(), grout_mat()

    def slab(a, b, c, d): box((b - a, .1, d - c), ((a + b) / 2, .05, (c + d) / 2), T, None, 0)
    slab(x0, -1.2, z0, z1)
    slab(1.2, x1, z0, z1)
    slab(-1.2, 1.2, .96, z1)
    slab(-1.2, 1.2, z0, -1.92)

    def vert(x, a, b): box((.02, .012, b - a), (x, 0, (a + b) / 2), G, None, 0)
    def hori(z, a, b): box((b - a, .012, .02), ((a + b) / 2, 0, z), G, None, 0)
    for i in range(-14, 12):
        x = .24 + .48 * i
        if x0 < x < x1:
            if abs(x) < 1.19:
                vert(x, z0, -1.92)
                vert(x, .96, z1)
            else: vert(x, z0, z1)
    for j in range(-8, 12):
        z = .48 * j
        if z0 < z < z1:
            if -1.91 < z < .95:
                hori(z, x0, -1.2)
                hori(z, 1.2, x1)
            else: hori(z, x0, x1)


def panel(parent=None, off=0., vis=None):
    """The piece of wall that carries the handle. vis(t, distance) in 0..1 dissolves it tile by tile."""
    T = tile_mat()
    for i in range(-2, 3):
        for j in range(-4, 2):
            x, z = .48 * i, .24 + .48 * j
            o = box((.46, .06, .46), (off + x, .03, z), T, parent, .012)
            if vis:
                d = math.sqrt(x * x + (z + 1.1) ** 2)
                bake(o, scale=lambda t, d=d: (lambda s: (s, s, s))(max(.001, vis(t, d))))
    b = box((2.4, .03, 2.88), (off, .075, -.48), grout_mat(), parent, 0)
    if vis: bake(b, scale=lambda t: (1, 1, 1) if vis(t, 0) > .97 and vis(t, 2.2) > .97 else (.001, .001, .001))


def cavity(shift):
    """Inside of the wall: timber studs, laths, pipes and the balancing valve."""
    W, L = wood_mat(), mat("wood", (.52, .32, .15), .6, scale=3)
    box((4.6, .1, 5.4), (0, 1.45, -.5), mat("concrete", (.60, .46, .30), .85, scale=3), None, 0)
    for i in range(9): box((3.0, .05, .20), (0, 1.36, -2.7 + i * .52), L, None, .01)
    for x in (-1.36, 1.36): box((.26, 1.1, 5.2), (x, .72, -.5), W, None, .02)
    box((2.6, .9, .16), (0, .75, 1.10), W, None, .02)
    box((2.6, .9, .16), (0, .75, -2.12), W, None, .02)
    v = valve(shift, None, VALVE_AT, .8, False)
    cyl(.17, .42, (0, .42, 0), BRASS(), None, FACE, 32)
    lathe([(.24, -.05), (.24, .05)], chrome(), None, (0, .30, 0), FACE, n=6, sharp=True)
    for x, z in ((-.36, -1.86), (.36, -1.86)):
        box((.46, .06, .07), (x, .42, z), DARK(), None, .01)
        for sg in (-1, 1): bolt((x + sg * .19, .39, z), .022)
    point((-.95, .10, .45), 26, (1, .70, .38), .12)
    point((.95, .10, -.35), 20, (1, .78, .52), .12)
    return v


def rain(n, on, clock, m, x0, x1, zt, zb, seed=0, size=.020):
    """Streaks falling in front of the wall; they pass in front of the handle, never through it."""
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1)
        y = rnd.uniform(-1.0, -.72) if abs(x) < .74 else rnd.uniform(-.95, -.10)
        T, ph, s = rnd.uniform(.50, .80), rnd.random(), size * rnd.uniform(.6, 1.35)
        o = ball(s, (x, y, zt), m, n=8)
        def u(t, T=T, ph=ph): return (clock(t) / T + ph) % 1
        bake(o, loc=lambda t, x=x, y=y, u=u: (x, y, zt - (zt - zb) * u(t) * (.65 + .35 * u(t))),
             scale=lambda t, u=u: (lambda e: (e, e, e * 4.6))(clamp(on(t)) * min(1, u(t) * 14, (1 - u(t)) * 14)))


def lever_shadow(dip):
    """Shadow of the toilet lever on the tiles."""
    s = prism([(.07, -.07), (.07, .07), (-.20, .045), (-.46, .08), (-.52, 0), (-.46, -.08), (-.20, -.045)], .004,
              own("levershade", (.004, .012, .016), .55, 0, .9), None, (.62, -.016, .86), bevel=0)
    bake(s, rot=lambda t: (0, -.48 * dip(t), 0))


def handle_scene(clock, hot, amt, jolt, dip, warm=True):
    """Everything the first and the last frame of the film share. clock(t) = 0 is the first frame of the hook.
    warm=False leaves out the hot drops when hot(t) stays 0."""
    grid_wall(-6.2, 4.2, -3.0, 5.4)
    h = handle(None, (0, 0, 0), lambda t: .45 + jolt(t))
    rain(66, lambda t: amt(t) * (1 - .92 * hot(t)), clock, own("drop", (.42, .70, .95), .72, .22, .04), -1.25, 1.35, 1.9, -2.3, 3)
    if warm: rain(50, lambda t: amt(t) * hot(t), clock, hot_bead(), -1.15, 1.25, 1.9, -2.3, 8)
    # broken water sheet: three rivulets over the dome (one runs down the lever and drips off its tip), four over plate and rim
    runs = [
        ([(-.07, -.46, 1.9), (-.07, -.46, .34), (-.12, -.51, .20), (-.235, -.50, .02), (-.23, -.51, -.16), (-.24, -.52, -.30), (-.25, -.51, -2.4)], .060),
        ([(.06, -.46, 1.9), (.06, -.46, .34), (.12, -.51, .20), (.235, -.50, .02), (.21, -.50, -.16), (.17, -.48, -.30), (.17, -.47, -2.4)], .050),
        ([(0, -.49, 1.9), (0, -.49, .31), (-.04, -.55, .14), (-.06, -.585, 0), (-.09, -.545, -.20), (-.34, -.495, -.70), (-.365, -.455, -.86), (-.37, -.45, -2.4)], .070),
        ([(-.42, -.03, 1.9), (-.42, -.03, .64), (-.42, -.06, .47), (-.40, -.13, .32), (-.40, -.13, .05), (-.47, -.125, -.22), (-.45, -.075, -.46), (-.45, -.06, -2.4)], .055),
        ([(.38, -.03, 1.9), (.38, -.03, .64), (.37, -.07, .49), (.37, -.13, .30), (.45, -.13, 0), (.41, -.125, -.25), (.40, -.075, -.50), (.40, -.06, -2.4)], .065),
        ([(-.60, -.03, 1.9), (-.60, -.03, .42), (-.675, -.05, .15), (-.69, -.05, -.08), (-.63, -.045, -.30), (-.60, -.03, -2.4)], .045),
        ([(.18, -.03, 1.9), (.18, -.04, .70), (.18, -.075, .60), (.23, -.13, .40), (.34, -.13, .18), (.36, -.13, -.12), (.24, -.125, -.38), (.22, -.075, -.60), (.21, -.05, -2.4)], .040)]
    for i, (p, w) in enumerate(runs): rill(p, amt, clock, 7, w, 20 + i, .80 + .05 * (i % 4))
    for i, c in enumerate(((0, -.44, .285), (-.42, -.07, .50), (.37, -.07, .53))): crown(c, amt, clock, 31 + i)
    rnd, D1 = random.Random(12), glassy((.80, .94, 1), .55, .10)
    for i in range(30):                                                  # beads clinging to the chrome, trembling
        if i < 22:
            a, q = rnd.uniform(0, 6.283), rnd.uniform(.32, .57)
            p = (q * math.cos(a), -.098 if q < .45 else -.082, q * math.sin(a))
        else:
            a, q = rnd.uniform(0, 6.283), rnd.uniform(.12, .22)
            p = (q * math.cos(a), -.535 + .25 * (q - .10), q * math.sin(a))
        o = ball(rnd.uniform(.014, .030), p, D1, n=10)
        bake(o, loc=lambda t, p=p, i=i: (p[0] + .016 * wob(clock(t), i, 9), p[1], p[2] + .022 * wob(clock(t), i + 40, 8)),
             scale=lambda t, i=i: (1, .6, 1.15 + .3 * wob(clock(t), i + 80, 7)))
    lever_shadow(dip)
    three_lights((0, -.2, -.1), 1.35, 1.3)
    area((-.3, -1.7, 2.7), (0, -.2, -.1), 60, (.86, .95, 1), .5, sy=1.8)
    area((0, -4.6, -1.8), (0, 0, -.2), 45, (.70, .88, 1), 1.6)
    l = point((-.95, -1.35, .75), 0, (1, .52, .16), .10)
    bake_energy(l, lambda t: 16 + 80 * hot(t) + 5 * wob(clock(t), 9, 4) * hot(t))
    return h


def hook_cam(t):
    k = t / 2.46
    return vlerp((-.75, -3.15, .30), (.42, -2.78, .12), k), vlerp((0, -.15, -.22), (0, -.20, -.17), k)


# ---------------------------------------------------------------- 1 hook
def shot_hook(D, E):
    world((.05, .13, .16), .75, (.30, .42, .46))
    fl, st = E["flush"], E["steam"]
    hot = lambda t: .75 * smooth(fl, fl + .30, t) + .25 * smooth(st - .15, st + .15, t)
    jolt = lambda t: ring(t - fl, .16, 6, 5) + ring(t - st, .10, 8, 5) + .012 * wob(t, 2, 9)
    dip = lambda t: smooth(fl - .12, fl, t) * (1 - smooth(fl + .55, fl + .95, t))
    panel()
    handle_scene(lambda t: t, hot, lambda t: 1., jolt, dip)
    plume((.05, -.72, -.75), .80, 1.9, 22, lambda t: .22 * smooth(fl, fl + .5, t) + .78 * smooth(st - .03, st + .18, t), "steam", 1.15, 5)
    plume((-.45, -.35, -.35), .50, 1.5, 12, lambda t: smooth(st - .03, st + .12, t), "steam", 1.5, 9)
    glow = point((.55, -.9, -.65), 0, (1, .50, .14), .15)
    bake_energy(glow, lambda t: 55 * smooth(st - .05, st + .12, t) + 45 * math.exp(-5 * max(0, t - st)) * smooth(st - .05, st, t))
    camera(lambda t: hook_cam(t)[0], lambda t: hook_cam(t)[1], 45, 5.6, lambda t: (0, -.38, 0), shake=.003,
           kick=lambda t: .008 * math.exp(-7 * (t - fl)) * (t >= fl) + .012 * math.exp(-6 * (t - st)) * (t >= st))


# ---------------------------------------------------------------- 2 piston
def shot_piston(D, E):
    world((.16, .13, .10), .7, (.42, .36, .28))
    op, tw = E["open"], E["twitch"]
    grid_wall(-4.2, 4.2, -3.6, 3.4)
    for x in (-1.17, 1.17): box((.06, .30, 2.88), (x, .20, -.48), BRASS(), None, .01)
    for z in (-1.89, .93): box((2.4, .30, .06), (0, .20, z), BRASS(), None, .01)
    # door carrying tiles and handle, hinged on the left: already ajar at t = 0, wide open right after the event
    hinge = empty((-1.2, 0, 0))
    panel(hinge, 1.2)
    box((2.36, .10, 2.84), (1.2, .14, -.48), wood_mat(), hinge, .015)
    for z in (-1.5, .1): box((2.1, .05, .16), (1.2, .21, z), mat("wood", (.52, .32, .15), .6, scale=3), hinge, .01)
    handle(hinge, (1.2, 0, 0), lambda t: .45 + ring(t - .02, .14, 4, 4))
    for z in (-1.45, .50):
        cyl(.045, .34, (-1.2, -.04, z), BRASS(), None, n=20)
        for q in (-.19, .19): ball(.05, (-1.2, -.04, z + q), BRASS(), None, n=14)
        box((.30, .02, .24), (.17, -.012, z), BRASS(), hinge, .006)
        for q in (-.07, .07): cyl(.020, .02, (.22, -.028, z + q), DARK(), hinge, FACE, 12)
    swing = lambda t: 2.05 * smooth(op - .56, op + .36, t) + ring(t - op - .36, .06, 1.5, 3)
    bake(hinge, rot=lambda t: (0, 0, -swing(t)))

    # piston: parked at the left end of the window, shivers when the cold weakens, waits, then snaps to the right and stays
    def shift(t):
        feel = smooth(tw - 1.5, tw - 1.1, t) * (1 - smooth(tw - .65, tw - .45, t))
        q = clamp((t - tw) / .14)
        go = 1 - (1 - q) ** 3
        return lerp(-.17 + .022 * wob(t, 4, 9) * feel, .21, go) + ring(t - tw - .12, .036, 5, 7)
    v = cavity(shift)
    for o in list(v.children):                                           # the pane would wash out the red: leave the window open
        if o.type == "MESH" and o.data.materials[0].name.startswith("glassy"): o.scale = (.001, .001, .001)
    # water at both ends: the blue gap on the right closes while the orange gap on the left opens
    a = lathe([(.35, 0), (.35, 1)], hot_water(), v, (-1.148, 0, 0), SIDE, n=40)
    bake(a, scale=lambda t: (1, 1, max(.01, .245 + shift(t))))
    b = lathe([(.35, 0), (.35, 1)], cold_water(), v, (1.148, 0, 0), (0, -math.pi / 2, 0), n=40)
    bake(b, scale=lambda t: (1, 1, max(.01, .245 - shift(t))))
    # fixed index across the window: the red disc is left of it before the move and right of it afterwards
    mark, CR = -.745, cream_mat()
    prism([(mark - .085, .45), (mark, .29), (mark + .085, .45)], .04, CR, v, (0, -.465, 0), bevel=.006)
    prism([(mark - .085, -.45), (mark + .085, -.45), (mark, -.29)], .04, CR, v, (0, -.465, 0), bevel=.006)
    cyl(.013, .62, (mark, -.455, 0), CR, v, n=12)
    for i in range(9): box((.016, .012, .055 if i % 2 == 0 else .035), (mark + .15 + i * .17, -.450, -.365), DARK(), v, .002)
    # streams around the thin waist: the cold one fades before the piston answers
    x, y, z = VALVE_AT
    cold = lambda t: smooth(.5, .9, t) * (1 - .85 * smooth(tw - 1.6, tw - .9, t))
    hot = lambda t: smooth(.5, .9, t) * (1 - .45 * smooth(tw + .05, tw + .4, t))
    flow([(-.36, y - .10, z - .27), (-.24, y - .24, z - .10), (0, y - .24, z + .06), (0, y - .10, z + .27)], hot, hot_bead(), 10, .9, .022, .022, 2)
    flow([(.36, y - .10, z - .27), (.24, y - .24, z - .10), (0, y - .24, z + .06), (0, y - .10, z + .27)], cold, cold_bead(), 10, .9, .022, .022, 3)
    dust((0, -.6, -.5), (1.1, .5, 1.1), 20, col=(1, .85, .6), size=.006)
    three_lights((0, 0, -.7), 1.8, 1.5)
    area((.4, -4.4, -.2), (0, .4, -1.1), 90, (1, .90, .76), 1.2)
    sweep = point((-1.3, -.55, -.72), 0, (1, .92, .8), .06)              # a glint travelling over the brass
    bake(sweep, loc=lambda t: (lerp(-1.3, 1.3, smooth(1.2, 2.9, t)), -.55, -.72))
    bake_energy(sweep, lambda t: 14 * smooth(1.0, 1.4, t))
    # one short approach while the door flies open, then practically locked on the window
    k = lambda t: smooth(0, 1.9, t)
    camera(lambda t: vlerp(vlerp((.60, -5.1, -.10), (.30, -4.05, -.80), k(t)), (.24, -3.97, -.82), smooth(1.9, D + .5, t)),
           lambda t: vlerp((0, 0, -.55), (0, .25, -1.32), k(t)), 45, 5.6, lambda t: (0, lerp(-.1, .25, k(t)), lerp(-.3, -1.1, k(t))), shake=.002,
           kick=lambda t: .006 * math.exp(-8 * (t - tw)) if t >= tw else 0)


# ---------------------------------------------------------------- 3 starve
def water_run(a, b, r, m, amt):
    """Straight clear pipe between two points with a water core whose thickness follows amt(t)."""
    flat = abs(a[0] - b[0]) > .001
    L = abs(a[0] - b[0]) if flat else abs(a[2] - b[2])
    c, q = tuple((p + s) / 2 for p, s in zip(a, b)), SIDE if flat else (0, 0, 0)
    cyl(r * 1.35, L, c, own("pipeshell", (.80, .92, .96), .13, 0, .5), None, q, 24)
    w = cyl(r, L, c, m, None, q, 20)
    bake(w, scale=lambda t: (max(.001, amt(t)), max(.001, amt(t)), 1))
    for p in (a, b): lathe([(r * 1.75, -.035), (r * 1.75, .035)], BRASS(), None, p, q, n=16, sharp=True)


def shot_starve(D, E):
    world((.24, .38, .52), .6, (.18, .38, .66))
    pr, th = E["press"], E["thin"]
    W, WD, CR = wood_mat(), mat("wood", (.22, .11, .05), .6, scale=3), cream_mat()
    box((40, .1, 30), (0, 9, 4), mat("emit", (.20, .43, .72), emit=1.0), None, 0)
    box((40, 16, .1), (0, 2, -.36), mat("concrete", (.14, .27, .13), .9), None, 0)
    for x, z, s in ((-2.6, 4.2, .7), (-2.0, 4.0, .5), (2.7, 3.2, .7), (3.3, 3.0, .5)):
        ball(s, (x, 8, z), mat("emit", (.75, .84, .92), emit=.9), None, (1.5, .4, .6))
    # the doll's house
    box((2.8, 1.8, .28), (0, .12, -.17), mat("concrete", (.38, .33, .28), .9), None, .02)
    box((2.7, 1.7, .05), (0, .12, -.01), W, None, 0)
    for i in range(8): box((.012, 1.7, .01), (-1.2 + i * .34, .12, .018), WD, None, 0)
    box((2.8, 1.8, .12), (0, .12, 2.04), W, None, .015)
    box((2.8, 1.8, .12), (0, .12, 4.42), W, None, .015)
    prism([(-1.65, 4.48), (1.65, 4.48), (0, 5.35)], 1.8, mat("paint", (.10, .24, .28), .6), None, (0, .12, 0))
    for sg in (-1, 1): box((.10, 1.8, 4.42), (sg * 1.36, .12, 2.2), CR, None, .015)
    box((2.7, .1, 2.0), (0, 1.0, 1.0), mat("paint", (.66, .44, .23), .6), None, 0)
    for i in range(9): box((.10, .012, 1.98), (-1.2 + i * .3, .945, 1.0), mat("paint", (.76, .57, .34), .6), None, 0)
    box((2.7, .03, .12), (0, .93, .08), CR, None, .01)
    # upstairs: deep teal tiles, so that blue pipe and white spray stand out
    TL, GR = mat("paint", (.035, .17, .20), .5), mat("paint", (.12, .32, .35), .6)
    box((2.7, .1, 2.3), (0, 1.0, 3.24), TL, None, 0)
    for i in range(8): box((.014, .012, 2.3), (-1.2 + i * .34, .945, 3.24), GR, None, 0)
    for i in range(6): box((2.7, .012, .014), (0, .945, 2.3 + i * .34), GR, None, 0)
    for x, z, w, h in ((-.72, 1.42, .50, .60), (-.78, 3.30, .50, .66)):       # windows
        box((w, .03, h), (x, .935, z), mat("emit", (.42, .66, .90), emit=1.2), None, 0)
        plate(rrect(w + .14, h + .14, .03), rrect(w, h, .02), .07, CR, None, (x, .91, z))
        box((.03, .05, h), (x, .91, z), CR, None, .005)
        box((w, .05, .03), (x, .91, z), CR, None, .005)
    C, H, y = vivid_cold(), vivid_hot(), .16
    # toilet, tank cut open
    P, tx, ty = ceramic(), .48, .28
    lathe([(.15, 0), (.17, .03), (.11, .12), (.12, .22), (.21, .36), (.235, .42), (.225, .44), (.17, .43), (.10, .32)], P, None, (tx, -.12, 0), (0, 0, 0), (1, 1.25, 1), 36)
    lathe([(.20, 0), (.235, .012), (.235, .03), (.17, .035)], W, None, (tx, -.12, .44), (0, 0, 0), (1, 1.25, 1), 36)
    box((.36, .22, .40), (tx, .22, .36), P, None, .04)
    box((.58, .04, .60), (tx, ty + .17, .92), P, None, .015)
    for sg in (-1, 1): box((.04, .36, .60), (tx + sg * .28, ty, .92), P, None, .012)
    box((.60, .38, .05), (tx, ty, .62), P, None, .015)
    level = lambda t: 1 - .78 * smooth(pr + .05, pr + .75, t) + .62 * smooth(th + .1, D + .2, t)
    wb = empty((tx, ty - .01, .645))
    box((.51, .30, .46), (0, 0, .23), C, wb, .01)
    bake(wb, scale=lambda t: (1, 1, max(.02, level(t))))
    fb = empty((tx + .12, ty - .06, 1.10))
    ball(.065, (0, 0, 0), BRASS(), fb, n=20)
    cyl(.010, .20, (-.10, 0, .03), STEEL(), fb, (0, 1.3, 0), 10)
    bake(fb, loc=lambda t: (tx + .12, ty - .06, .665 + .46 * level(t)))
    cyl(.035, .42, (tx - .12, ty, .85), STEEL(), None, n=16)
    lv = empty((.215, .06, .98))
    cyl(.035, .05, (0, 0, 0), chrome(), lv, FACE, 20)
    capsule(.022, .030, .26, (0, -.03, 0), chrome(), lv, (0, math.pi / 2, 0), 14)
    press = lambda t: smooth(pr - .10, pr + .10, t) * (1 - smooth(pr + .75, pr + 1.05, t))
    bake(lv, rot=lambda t: (0, -.30 * press(t), 0))
    # person at the lever
    f = person((-.36, .33, .02), (.10, .36, .40), hair=(.16, .07, .03), pants=(.12, .10, .16), style="bun", yaw=1.35, shirt=(.8, .75, .65))
    f.arms(lambda t: {"L": (lerp(-2.0, -1.74, press(t)) + .9 * smooth(pr + 1.0, pr + 1.7, t), .02), "R": (-.15, .22)})
    bake(f.head, rot=lambda t: (.14 * press(t) - .30 * smooth(th, th + .6, t), 0, -.35 * smooth(th - .1, th + .5, t)))
    bake(f.body, rot=lambda t: (.07 * press(t), 0, 0))
    f.blink([.95, 2.4])
    # pipes: the branch to the tank swells exactly while the shower's pipe shrinks to a thread
    steal = lambda t: smooth(th, th + 1.15, t)
    branch = lambda t: .50 * smooth(pr + .10, pr + .50, t) + .72 * steal(t)
    left = lambda t: 1 - .84 * steal(t) + .02 * wob(t, 3, 8)
    water_run((1.05, y, -.5), (1.05, y, 1.62), .115, C, lambda t: 1 + .03 * wob(t, 1, 8))
    water_run((1.05, y, 1.62), (1.05, y, 4.08), .115, C, left)
    water_run((.62, y, 1.62), (1.05, y, 1.62), .080, C, branch)
    water_run((.62, y, 1.14), (.62, y, 1.62), .080, C, branch)
    water_run((.05, y, 4.08), (1.05, y, 4.08), .090, C, left)
    water_run((-1.10, y, -.5), (-1.10, y, 4.08), .080, H, lambda t: 1 + .03 * wob(t, 2, 8))
    water_run((-1.10, y, 4.08), (-.05, y, 4.08), .080, H, lambda t: 1)
    ball(.17, (1.05, y, 1.62), BRASS(), None, n=24)
    ball(.12, (.62, y, 1.62), BRASS(), None, n=20)
    flow([(1.05, .01, -.4), (1.05, .01, 1.62), (.62, .02, 1.62), (.62, .04, .95)], lambda t: clamp(branch(t)), cold_bead(), 20, .80, .036, .012, 1)
    flow([(1.05, .01, 1.7), (1.05, .01, 4.08), (.1, .02, 4.08)], lambda t: clamp(1.1 * left(t) - .10), cold_bead(), 18, .55, .036, .012, 2)
    flow([(-1.10, .05, -.4), (-1.10, .05, 4.08), (-.1, .05, 4.08)], lambda t: 1., hot_bead(), 16, .40, .030, .012, 3)
    # shower upstairs: a full bright cone that dies together with the blue pipe
    lathe([(.13, -.09), (.15, 0), (.13, .09)], BRASS(), None, (0, y, 4.08), SIDE, n=24)
    shower_head((0, y, 3.86), .80)
    tub_shower((0, y, 3.84), lambda t: clamp((left(t) - .16) / .84), 96, 6)
    lathe([(.42, 0), (.50, .05), (.55, .40), (.58, .42), (.52, .42), (.50, .33)], P, None, (0, .14, 2.12), (0, 0, 0), (1.35, .92, 1), 48)
    lathe([(.51, 0), (.51, .01)], C, None, (0, .14, 2.47), (0, 0, 0), (1.33, .90, 1), 40)
    for x in (-.45, .45): ball(.07, (x, -.18, 2.13), BRASS(), None, n=14)
    h = person((0, .20, 2.14), yaw=.12, **HERO)
    h.arms(lambda t: {"L": (-.5 - .9 * smooth(th + .3, th + .9, t), .35), "R": (-.4 - 1.5 * smooth(th + .5, th + 1.2, t) + .08 * wob(t, 8, 2), .35)})
    bake(h.head, rot=lambda t: (-.32 * smooth(th + .4, th + 1.0, t), .05 * wob(t, 5, 2), .18 * smooth(th + 1.3, D, t)))
    h.brow(lambda t: (.035 * smooth(th + .3, th + .8, t), .25 * smooth(th + .3, th + .8, t)))
    h.blink([.7, 2.75])
    # furnishings
    cyl(.05, .16, (.98, .80, .72), P, None, SIDE, 24)
    box((.40, .10, .03), (.86, .86, 1.30), W, None, .008)
    for i, c in enumerate(((.10, .36, .40), (.85, .60, .15), (.30, .45, .30))): lathe([(.035, 0), (.035, .10), (.014, .13), (.014, .16)], mat("vinyl", c, .4), None, (.74 + i * .11, .86, 1.315), n=14)
    box((.75, .45, .025), (-.45, -.30, .03), mat("vinyl", (.20, .40, .42), .9), None, .01)
    tube([(.40, .88, 3.25), (.86, .88, 3.25)], .015, BRASS(), None, 10)
    box((.30, .04, .46), (.63, .87, 3.02), mat("vinyl", (.86, .62, .22), .9), None, .015)
    point((-.1, -.35, 1.82), 22, (1, .74, .44), .12)
    point((-.45, -.35, 4.15), 20, (1, .86, .68), .12)
    three_lights((0, 0, 1.2), 2.5, 1.8)
    area((-1.5, -7, 4.5), (0, 0, 2.4), 300, (1, .92, .80), 2.5)
    # lever close-up, fast pull-out that arrives before the theft, then a push towards the dying shower
    k = lambda t: smooth(pr + .10, th - .12, t)
    k2 = lambda t: smooth(th + .55, D + .35, t)

    def cam_at(t):
        a = vlerp((-.75, -3.55, 1.25), (-.55, -3.50, 1.25), t / D)
        b = vlerp((.75, -7.0, 2.60), (.20, -5.75, 2.80), k2(t))
        return vlerp(a, b, k(t))

    def look_at(t):
        return vlerp((.06, .1, .82), vlerp((0, .1, 2.0), (.03, .1, 2.38), k2(t)), k(t))
    camera(cam_at, look_at, 45, 5.6, lambda t: (0, .1, lerp(.9, 2.5, k(t))), shake=.004)


# ---------------------------------------------------------------- 4 slide
def push_arrow(loc, m, flip, move, size):
    a = prism([(0, -.045), (.20, -.045), (.20, -.115), (.38, 0), (.20, .115), (.20, .045), (0, .045)], .07, m, None, loc, (0, math.pi if flip else 0, 0), .012)
    bake(a, loc=lambda t: (loc[0] + move(t), loc[1], loc[2]), scale=lambda t: (size(t), 1, size(t)))


def shot_slide(D, E):
    world((.025, .085, .105), .6, (.10, .24, .29))
    wk, gl = E["weaken"], E["glide"]
    S0, S1 = -.12, .235                                                  # more than one head width of travel
    weak = lambda t: smooth(wk - .05, wk + .75, t)
    shove = lambda t: smooth(gl - .10, gl + .95, t)

    def shift(t):
        strain = weak(t) * (1 - smooth(gl - .1, gl + .1, t))
        return min(.240, lerp(S0, S1, shove(t)) + (.004 + .010 * strain) * wob(t, 3, 9) + ring(t - gl - .9, -.010, 3, 4))
    # inside of the wall: petrol laths and studs, brass service pipes, warm work light from behind
    LA, ST = mat("wood", (.045, .150, .175), .6, scale=3), mat("wood", (.030, .100, .120), .55, scale=3)
    box((9, .1, 9), (0, 1.75, 0), mat("concrete", (.030, .095, .115), .85, scale=2), None, 0)
    for i in range(13): box((8, .06, .36), (0, 1.62, -3.0 + i * .50), LA, None, .012)
    for x in (-2.0, 2.0): box((.36, .8, 9), (x, 1.2, 0), ST, None, .02)
    box((4, .5, .26), (0, 1.3, 1.72), ST, None, .02)
    for x in (-1.0, 1.0):
        tube([(x, 1.35, -4), (x, 1.35, 1.55)], .07, BRASS(), None, 16)
        for z in (1.05, -1.35): box((.36, .10, .08), (x, 1.30, z), DARK(), None, .01)
    v = valve(shift, None, (0, 0, 0), 1., True)
    # fixed cream pointer and scale on the body: the left seal starts under the pointer and leaves it
    mark, CR = -.79 + S0, cream_mat()
    prism([(mark - .065, .56), (mark, .40), (mark + .065, .56)], .04, CR, v, (0, 0, 0), bevel=.005)
    for i in range(1, 5): box((.016, .02, .045), (mark + i * .089, .004, .400), DARK(), v, .002)
    H, C = vivid_hot(), vivid_cold()
    M, OUT = own("slidemix", (.70, .82, .80), .10, .03, .5), own("slideout", (.45, .66, .66), .42, .10, .4)
    # pressure chambers at both ends of the piston: orange grows, blue is squeezed to a sliver
    a = lathe([(.35, 0), (.35, 1)], H, None, (-1.148, 0, 0), SIDE, n=40)
    bake(a, scale=lambda t: (1, 1, max(.004, .245 + shift(t))))
    b = lathe([(.35, 0), (.35, 1)], C, None, (1.148, 0, 0), (0, -math.pi / 2, 0), n=40)
    bake(b, scale=lambda t: (1, 1, max(.004, .245 - shift(t))))
    # mixing chamber: barely tinted, the red shaft stays visible from head to head
    m = lathe([(.33, -.55), (.33, .55)], M, None, (0, 0, 0), SIDE, n=40)
    bake(m, loc=lambda t: (shift(t), 0, 0))
    hc = cyl(.172, 2.5, (-.45, 0, -1.60), H, None, n=32)
    bake(hc, scale=lambda t: (1 + .02 * wob(t, 1, 9), 1, 1))
    cc = cyl(.172, 2.5, (.45, 0, -1.60), C, None, n=32)
    bake(cc, scale=lambda t: (lambda q: (q, q, 1))(1 - .74 * weak(t) + .02 * wob(t, 2, 9)))
    oc = cyl(.19, 2.3, (0, 0, 1.50), OUT, None, n=32)
    bake(oc, scale=lambda t: (lambda q: (q, q, 1))(1 - .22 * weak(t) - .20 * shove(t)))
    flow([(-.45, -.19, -2.8), (-.45, -.19, -.38), (-.22, -.25, -.02), (-.03, -.22, .35), (-.03, -.20, 2.4)],
         lambda t: 1 - .45 * shove(t), hot_bead(), 30, .42, .034, .040, 4)
    flow([(.45, -.19, -2.8), (.45, -.19, -.38), (.22, -.25, -.02), (.05, -.22, .35), (.05, -.20, 2.4)],
         lambda t: 1 - .55 * weak(t), cold_bead(), 20, .36, .032, .024, 5)
    for sg, mt, am in ((-1, hot_bead(), lambda t: 1.), (1, cold_bead(), lambda t: 1 - .7 * weak(t))):       # sensing lines to the end chambers
        flow([(sg * .62, -.02, -.92), (sg * 1.52, -.02, -.92), (sg * 1.52, -.02, 0), (sg * 1.32, -.02, 0)], am, mt, 9, .5, .026, 0, 6)
    # arrows ride on the piston: their tips stay at its end faces
    cream, blue = mat("paint", (.95, .88, .70), .4), mat("paint", (.45, .74, .98), .4)
    beat = lambda t, q: .018 * (1 + math.sin(2 * math.pi * (1.6 * t - q)))
    big = lambda t: .50 + .16 * weak(t) + .20 * shove(t)
    small = lambda t: .74 - .28 * weak(t) - .14 * shove(t)
    for i, z in enumerate((.215, 0, -.215)):
        push_arrow((0, -.46, z), cream, False, lambda t, i=i: shift(t) - .91 - .38 * big(t) - beat(t, .12 * i), big)
    for i, z in enumerate((.13, -.13)):
        push_arrow((0, -.46, z), blue, True, lambda t, i=i: shift(t) + .91 + .38 * small(t) + beat(t, .12 * i), small)
    dust((0, -1, 0), (1.2, .5, 1.5), 16, col=(1, .9, .7), size=.006)
    three_lights((0, 0, 0), 1.6, 1.6)
    area((0, -4.8, 2.8), (0, 0, 0), 70, (1, .93, .82), 1.4)
    point((-1.45, .95, 1.25), 26, (1, .62, .28), .15)
    point((1.45, .95, -1.25), 26, (1, .66, .34), .15)
    push_glow = point((-1.05, -.85, .10), 0, (1, .60, .22), .1)
    bake_energy(push_glow, lambda t: 2 + 7 * shove(t))
    # three-quarter approach while the cold thins, then locked on the valve body: only a straight, slow push along the axis
    lock = lambda t: smooth(0, gl - .55, t)
    camera(lambda t: vlerp((-1.55, -5.35, .95), vlerp((0, -6.25, .30), (0, -6.0, .28), smooth(gl - .8, D + .4, t)), lock(t)),
           lambda t: vlerp((-.10, 0, -.30), (0, 0, -.36), lock(t)), 45, 5.6, lambda t: (0, -.2, 0), shake=.002)


# ---------------------------------------------------------------- 5 squeeze
def shot_squeeze(D, E):
    world((.30, .42, .50), .7, (.55, .68, .76))
    na, ma = E["narrow"], E["match"]
    sc, hx, cx, pr = 2.4, -.50, .60, .23                                 # ports at z = 0, below the stem and clear of it
    ax, ay, az = .55, -.88, .54                                          # rest position of the piston centre
    go = lambda t: .10 * smooth(.15, na - .1, t) + .90 * smooth(na - .1, ma, t)
    shift = lambda t: TRAVEL * go(t) + .002 * wob(t, 2, 8)
    wall, trim, B, S = mat("paint", (.10, .29, .36), .5), mat("paint", (.16, .40, .47), .5), BRASS(), STEEL()
    # back of the bore with two round ports
    for x, m, name, col in ((hx, hot_water(), "hotglow", (1, .50, .08)), (cx, cold_water(), "coldglow", (.10, .42, .92))):
        plate(rrect(1.10, 1.30, .02), circle(pr), .16, trim, None, (x, .08, 0), .006)
        plate(circle(pr + .08), circle(pr), .07, B, None, (x, -.03, 0), .010)
        plate(circle(pr + .19), circle(pr + .09), .03, S, None, (x, -.012, 0), .006)
        for i in range(8):
            q = 2 * math.pi * (i + .5) / 8
            cyl(.020, .03, (x + (pr + .14) * math.cos(q), -.035, (pr + .14) * math.sin(q)), DARK(), None, FACE, 12)
        disc(pr + .02, .03, own(name, col, 1, .75 if x < 0 else .55, .3), None, (x, .11, 0))
        cyl(pr + .10, .9, (x, .64, 0), S, None, FACE, 40)
        tube([(x, -.03, 1.66), (x, -.03, .30)], .032, S, None, 14)       # line from the port to its gauge
        for z in (1.40, .50): box((.17, .05, .06), (x, -.03, z), B, None, .008)
    for a, b in ((-4.2, -1.05), (1.15, 4.2)): box((b - a, .16, 6.8), ((a + b) / 2, .08, .3), wall, None, 0)
    box((2.2, .16, 3.0), (.05, .08, 2.15), wall, None, 0)
    box((2.2, .16, 2.4), (.05, .08, -1.85), wall, None, 0)
    for z in (1.54, -.72):
        box((6, .05, .09), (0, -.025, z), B, None, .012)
        for x in (-1.0, .05, 1.10): bolt((x, -.05, z), .028)
    box((6, .05, .07), (0, -.025, 2.46), B, None, .012)
    box((.05, .04, 1.24), (.05, -.02, 0), B, None, .010)
    # the piston, its shoulder carried by a brass sleeve on the left
    spool(None, shift, (ax, ay, az), sc)
    cutaway([(.86, 1.25), (.86, 3.2)], B, None, (0, ay, az), (0, -math.pi / 2, 0), .06, 178, 44)
    # trough collecting both streams
    box((3.6, .70, .06), (0, -.36, -1.60), B, None, .012)
    box((3.6, .05, .24), (0, -.70, -1.49), B, None, .012)
    box((3.5, .62, .14), (0, -.36, -1.50), mix_water(), None, 0)
    # the two streams: the hot one leaves from whatever part of its round port is still open
    prof = [(1 + .07 * math.sin(i * 1.3), -1.45 + 1.40 * i / 14) for i in range(15)] + [(.92, .02), (.70, .08), (.38, .12), (.001, .135)]
    hot_r = lambda t: lerp(.185, .068, go(t))
    hot_x = lambda t: lerp(hx, hx + .165, go(t))
    hs = lathe(prof, hot_water(), None, (hx, -.14, 0), n=30)
    bake(hs, loc=lambda t: (hot_x(t), -.14, -.03 * go(t)),
         scale=lambda t: (hot_r(t) * (1 + .08 * wob(t, 1, 10)), min(.11, hot_r(t)), 1))
    cs = lathe(prof, cold_water(), None, (cx, -.14, -.03), n=30)
    bake(cs, scale=lambda t: (.068 * (1 + .08 * wob(t, 2, 10)), .068, 1))
    he = empty((hx, 0, 0))
    flow([(0, .06, 0), (0, -.16, -.05), (0, -.25, -.35), (0, -.25, -1.45)], lambda t: 1., hot_bead(), 24, .95, .024, .075, 3, he)
    bake(he, loc=lambda t: (hot_x(t), 0, 0), scale=lambda t: (lerp(1.15, .40, go(t)), 1, 1))
    flow([(cx, .06, 0), (cx, -.16, -.05), (cx, -.22, -.35), (cx, -.22, -1.45)], lambda t: 1., cold_bead(), 14, .95, .022, .02, 4)
    for x, m, am in ((hx, hot_bead(), lambda t: lerp(1, .45, go(t))), (cx, cold_bead(), lambda t: .45)):     # splash in the trough
        spray((x, -.36, -1.42), am, 10, .05, (.25, .6), .12, .016, 5.5, 7)
    # gauges
    level = lambda t: lerp(.95, -.62, .10 * smooth(.2, na, t) + .90 * smooth(na, ma, t)) + ring(t - ma, .10, 3, 5) + .025 * wob(t, 6, 5)
    for x, col, fn in ((hx, hot_paint(), level), (cx, cold_paint(), lambda t: -.62 + .025 * wob(t, 7, 5))):
        gauge((x, -.03, 2.02), col, fn, .31)
        lathe([(.05, -.05), (.05, .05)], B, None, (x, -.04, 1.63), n=6, sharp=True)
    three_lights((0, -.3, .4), 1.45, 1.5)
    area((.1, -4.6, .2), (0, 0, .2), 70, (1, .95, .88), 1.4)
    point((-.45, -1.2, -.75), 7, (1, .66, .28), .12)
    # close on the round port while the shoulder crosses it, then back to compare streams and gauges
    k = lambda t: smooth(na + .25, ma + .10, t)
    camera(lambda t: vlerp(vlerp((-.52, -3.60, -.08), (-.36, -3.35, -.05), t / D), vlerp((.12, -5.15, -.05), (.02, -4.95, -.02), t / D), k(t)),
           lambda t: vlerp((-.56, -.1, .16), (.05, -.1, .42), k(t)), 45, 5.6, lambda t: (hx, -.35, 0), shake=.004)


# ---------------------------------------------------------------- 6 burn
def shot_burn(D, E):
    world((.50, .44, .36), .7, (.80, .74, .64))
    cl, no = E["climb"], E["notch"]
    CR, W = cream_mat(), wood_mat()
    # warm cream bathroom
    box((8, .1, 5), (0, .98, 2.0), mat("paint", (.80, .62, .40), .6), None, 0)
    box((8, .06, 1.34), (0, .92, .67), CR, None, 0)
    box((8, .10, .07), (0, .89, 1.37), W, None, .015)
    for i in range(17): box((.012, .012, 1.34), (-2.4 + i * .30, .888, .67), mat("paint", (.55, .44, .30), .6), None, 0)
    for i in range(4): box((8, .012, .012), (0, .888, .30 + i * .30), mat("paint", (.55, .44, .30), .6), None, 0)
    box((8, 7, .1), (0, -1.8, -.05), mat("paint", (.62, .47, .30), .5), None, 0)
    for i in range(12):
        for j in range(3):
            if (i + j) % 2 == 0: box((.30, .30, .012), (-1.65 + i * .30, .62 - j * .30, .004), mat("paint", (.16, .36, .38), .4), None, 0)
    # window with sky behind the shower
    box((.62, .03, .78), (.86, .925, 1.86), mat("emit", (.36, .62, .90), emit=1.3), None, 0)
    plate(rrect(.78, .94, .04), rrect(.62, .78, .03), .08, CR, None, (.86, .90, 1.86))
    box((.03, .05, .78), (.86, .90, 1.86), CR, None, .005)
    box((.62, .05, .03), (.86, .90, 1.86), CR, None, .005)
    # shower: tray, arm, rose, water, steam
    lathe([(.46, 0), (.50, .03), (.50, .10), (.45, .11), (.43, .05)], ceramic(), None, (.86, .22, .0), (0, 0, 0), (1.05, 1, 1), 44)
    tube([(.86, .92, 2.62), (.86, .55, 2.70), (.86, .22, 2.66), (.86, .22, 2.56)], .035, chrome(), None, 14)
    cyl(.09, .04, (.86, .90, 2.62), BRASS(), None, FACE, 24)
    shower_head((.86, .22, 2.32), .80)
    heat = lambda t: smooth(cl - .1, no + .3, t)
    spray((.86, .22, 2.30), lambda t: 1., 120, .12, (.05, .30), 2.15, .017, 6.5, 3)
    plume((.86, .15, .25), .42, 1.9, 14, lambda t: .15 + .75 * heat(t), "steam", .55, 8)
    # curtain on its rail, drawn across between child and water
    cu = empty((.24, .82, 1.22), None, (0, 0, .20))
    strap([[(.045 * (1 if i % 2 else -1), -.10 * i, 0) for i in range(14)]], 2.05, own("curtain", (.66, .84, .84), .86, .06, .6), cu, .012, (0, 0, 1))
    draw = lambda t: lerp(.32, 1., smooth(.55, 1.75, t))
    bake(cu, scale=lambda t: (1 + .8 * (1 - draw(t)), draw(t), 1))
    tube([(.24, .90, 2.29), (.52, -.60, 2.29)], .022, BRASS(), None, 12)
    ball(.045, (.52, -.60, 2.29), BRASS(), None, n=16)
    for i in range(7): lathe([(.030, -.008), (.040, 0), (.030, .008)], BRASS(), cu, (0, -.10 - i * .19, 1.06), FACE, n=18)
    # adult draws the child back: both share the same step, so the hand stays on the shoulder
    step = lambda t: .42 * (1 - smooth(.30, 1.45, t))
    ad = person((-.58, .12, 0), (.16, .36, .46), hair=(.10, .045, .02), pants=(.16, .12, .10), yaw=1.0, shirt=(.80, .75, .65))
    bake(ad.root, loc=lambda t: (-.58 + step(t), .12, .018 * abs(math.sin(5.5 * t)) * (1 - smooth(1.3, 1.5, t))))
    ad.arms(lambda t: {"L": (-.75 + .03 * wob(t, 3, 2), .0), "R": (lerp(-1.15, -.70, smooth(.4, 1.4, t)), .10)})
    bake(ad.head, rot=lambda t: (lerp(.26, .16, smooth(1.4, 2.0, t)) - .34 * smooth(cl, cl + .5, t), 0, lerp(-.10, .28, smooth(cl, cl + .5, t))))
    ad.blink([1.1, 2.9, 4.6])
    ad.brow(lambda t: (.02, .16 * (1 - .5 * smooth(1.6, 2.4, t))))
    small = empty((-.33, -.24, 0))
    small.scale = (.60, .60, .60)
    bake(small, loc=lambda t: (-.33 + step(t), -.24, .016 * abs(math.sin(6.5 * t + 1)) * (1 - smooth(1.3, 1.5, t))))
    ch = person((0, 0, 0), (.88, .70, .26), hair=(.22, .10, .04), pants=(.20, .34, .40), parent=small, yaw=0)
    bake(ch.root, rot=lambda t: (0, 0, lerp(.95, -.25, smooth(.6, 1.7, t))))
    ch.arms(lambda t: {"L": (lerp(-1.25, -.15, smooth(.25, 1.0, t)), .15), "R": (lerp(-1.45, -.35, smooth(.25, 1.1, t)), .15)})
    bake(ch.head, rot=lambda t: (-.10 - .18 * smooth(cl, cl + .6, t), .05 * wob(t, 4, 1.5), .30 * smooth(cl, cl + .6, t)))
    ch.blink([.8, 2.5, 4.2])
    # thermometer of solid shapes
    tx, tz = .06, 2.20
    prism(rrect(.34, 1.16, .15), .05, W, None, (tx, .86, tz))
    prism(rrect(.27, 1.08, .12), .03, mat("paint", (.90, .86, .74), .5), None, (tx, .83, tz))
    amber = own("ambercolumn", (1, .55, .08), 1, .75, .25)
    ball(.085, (tx, .78, tz - .39), amber, None, n=28)
    col = lathe([(.030, 0), (.030, 1)], amber, None, (tx, .78, tz - .36), n=20)
    bake(col, scale=lambda t: (1, 1, .20 + .05 * smooth(.2, cl, t) + .55 * smooth(cl - .1, no - .1, t) + .010 * wob(t, 5, 4)))
    cyl(.048, .86, (tx, .78, tz + .06), glassy((.85, .95, 1), .22), None, n=24)
    for i in range(8): box((.07 if i % 2 == 0 else .045, .012, .014), (tx + .092, .81, tz - .22 + i * .085), DARK(), None, .002)
    for z in (-.52, .52): bolt((tx, .815, tz + z * .98), .014)
    # clock with a single hand
    cx, cz = -.58, 2.24
    lathe([(.29, 0), (.33, .02), (.33, .08), (.30, .11), (.28, .11), (.27, .05), (.001, .05)], BRASS(), None, (cx, .92, cz), FACE, n=60)
    disc(.275, .02, mat("paint", (.90, .86, .74), .5), None, (cx, .86, cz))
    for i in range(12):
        a = i * math.pi / 6
        box((.020, .014, .055), (cx + .225 * math.sin(a), .845, cz + .225 * math.cos(a)), DARK(), None, .003, (0, a, 0))
    hand = empty((cx, .825, cz))
    prism([(-.018, -.06), (.018, -.06), (.010, .20), (-.010, .20)], .014, mat("paint", (.05, .17, .20), .4), hand, bevel=0)
    cyl(.030, .03, (0, 0, 0), BRASS(), hand, FACE, 18)
    bake(hand, rot=lambda t: (0, -.05 * smooth(no - .25, no - .03, t) + (math.pi / 6 + .05) * smooth(no - .02, no + .10, t) + ring(t - no - .10, .07, 6, 7), 0))
    # towel and stool in the foreground
    lathe([(.17, .36), (.19, .38), (.19, .42), (.17, .43)], W, None, (-1.02, -.75, 0), n=32)
    for i in range(3): cyl(.022, .38, (-1.02 + .11 * math.cos(i * 2.1), -.75 + .11 * math.sin(i * 2.1), .19), W, None, n=12)
    box((.26, .20, .08), (-1.02, -.75, .47), mat("vinyl", (.80, .78, .70), .9), None, .03)
    three_lights((-.1, 0, 1.2), 2.5, 1.7)
    area((-.4, -4.5, 3.4), (0, .4, 1.6), 170, (1, .93, .82), 1.8)
    g = point((tx - .05, .35, tz - .1), 0, (1, .60, .20), .1)
    bake_energy(g, lambda t: 3 + 9 * heat(t))
    # small push only: the child's head stays above the caption band, thermometer and clock stay in the upper third
    k = lambda t: smooth(1.0, no + .3, t)
    camera(lambda t: vlerp(vlerp((-.70, -4.20, 1.15), (-.55, -4.20, 1.18), t / D), vlerp((-.48, -4.08, 1.38), (-.25, -3.95, 1.42), t / D), k(t)),
           lambda t: vlerp((.02, 0, .97), (-.02, .2, 1.00), k(t)), 45, 5.6, lambda t: vlerp((-.2, -.1, .9), (-.1, .25, 1.4), k(t)), shake=.004)


# ---------------------------------------------------------------- 7 close, looping into the hook
def shot_close(D, E):
    world((.05, .13, .16), .75, (.30, .42, .46))
    so, rv, dp = E["soften"], E["reveal"], E["dip"]
    op = rv - 1.20                                                        # the wall opens on the word "piston"; at rv the piston takes a push and holds
    back = dp - .22                                                       # the wall closes again
    def vis(t, d): return 1 - smooth(op - .12 + .16 * d, op + .18 + .16 * d, t) + smooth(back + .14 * d, back + .30 + .14 * d, t)
    amt = lambda t: 1 - .50 * smooth(so, so + 1.0, t) - .20 * smooth(op - .4, op, t) + .70 * smooth(back, back + .8, t)
    jolt = lambda t: .010 * wob(t, 2, 9) + ring(t - dp, .05, 5, 5)
    dip = lambda t: smooth(dp - .10, dp + .08, t) * (1 - smooth(dp + .60, dp + 1.0, t))
    panel(None, 0., vis)
    handle_scene(lambda t: t - D, lambda t: 0., amt, jolt, dip, False)
    box((2.4, .015, 2.88), (0, .105, -.48), own("closepane", (.60, .85, .92), .03, 0, .5), None, 0)
    v = cavity(lambda t: min(.242, TRAVEL + .008 * wob(t, 3, 7) + ring(t - op - .30, .025, 3, 4) + ring(t - rv, -.10, 1.8, 3.2)))
    for o in list(v.children):                                           # the pane would wash out the red: leave the window open
        if o.type == "MESH" and o.data.materials[0].name.startswith("glassy"): o.scale = (.001, .001, .001)
    x, y, z = VALVE_AT
    seen = lambda t: smooth(op, op + .4, t)
    flow([(.36, y - .10, z - .27), (.30, y - .24, z - .10), (.05, y - .24, z + .06), (0, y - .10, z + .27)], seen, cold_bead(), 7, .8, .020, .02, 3)
    flow([(-.36, y - .10, z - .27), (-.30, y - .24, z - .10), (-.05, y - .24, z + .06), (0, y - .10, z + .27)], seen, hot_bead(), 5, .8, .018, .02, 4)
    spot = point((.30, -.60, -.85), 0, (1, .86, .68), .08)               # warm light on the piston while it is named
    bake_energy(spot, lambda t: (9 * seen(t) + 9 * math.exp(-3 * max(0, t - rv)) * smooth(rv - .08, rv, t)) * (1 - smooth(back - .1, back + .4, t)))
    # the hero in three-quarter profile, left of the handle, the shower rose above the forehead
    dx = .80
    rx, ry, rz = -3.35 + dx, -1.35, 3.05
    fx0, fy0, fl = -3.70 + dx, -1.15, -2.75
    g = empty((fx0, fy0, fl))
    g.scale = (2.6, 2.6, 2.6)
    f = person((0, 0, 0), parent=g, yaw=.85, **HERO)
    up = lambda t: smooth(so - .16, so + .24, t)                          # head goes back while the water dies
    bake(f.head, rot=lambda t: (.16 - .54 * up(t) + ring(t - so - .24, .04, 2, 4) + .015 * wob(t, 3, 2), .06 * smooth(1.2, 1.8, t), .04 * wob(t, 6, 1)))
    for e in f.lids:                                                      # eyes travel up the face towards the rose
        ex, ey, ez = e.location
        bake(e, loc=lambda t, ex=ex, ey=ey, ez=ez: (ex, ey + .008 * up(t), ez + .034 * up(t)))
    f.arms(lambda t: {"L": (-.15 - .20 * smooth(1.3, 2.0, t), .28), "R": (lerp(-.35, -1.90, smooth(so + .25, so + 1.0, t)) + .05 * wob(t, 8, 2), .12)})
    f.brow(lambda t: (.045 * up(t), .20 * up(t)))
    f.blink([1.25, 2.1])
    shower_head((rx, ry, rz), 1.9)
    tube([(rx, 0, rz + .83), (rx, -.8, rz + .98), (rx, ry, rz + .88), (rx, ry, rz + .53)], .10, chrome(), None, 16)
    lathe([(.26, 0), (.26, .04), (.16, .09)], BRASS(), None, (rx, 0, rz + .83), FACE, n=36)
    # wide drenching cone first; from so - .2 on only a thin dribble leaves the rose, the old water falls out of the picture
    rose_spray((rx, ry, rz - .02), (fx0, fy0), (-3.62 + dx, -1.22, .60), (-3.88 + dx, -.99, .56), so - .20, lambda t: 1 - smooth(3.2, 3.6, t), 100, 22, 4)
    # floor and shelf of the shower
    box((10.4, 5, .1), (-1.0, -2.4, fl - .05), mat("paint", (.36, .42, .40), .5), None, 0)
    sx = -4.90 + dx
    box((1.15, .42, .07), (sx, -.21, .95), wood_mat(), None, .015)
    for q in (-.42, .42): box((.05, .34, .16), (sx + q, -.18, .84), BRASS(), None, .01)
    for i, c in enumerate(((.85, .60, .15), (.74, .70, .58), (.30, .50, .34))):
        lathe([(.12, 0), (.13, .03), (.13, .36), (.05, .44), (.05, .54), (.07, .55), (.07, .61)], mat("vinyl", c, .35), None, (sx - .35 + i * .34, -.22, .985), n=24)
    # lights for the figure fade while the camera leaves it, so that the handle is lit as in the first frame
    fade = lambda t: 1 - smooth(2.3, 3.3, t)
    for loc, en, col, sz in (((-6.3 + dx, -5.6, 2.4), 470, (1, .80, .58), 2.0), ((-1.2 + dx, -5.8, .8), 330, (.66, .85, 1), 2.0), ((-3.4 + dx, -4.4, -2.2), 100, (1, .86, .68), 1.5)):
        l = area(loc, (fx0 + .2, fy0, 1.1), en, col, sz)
        bake_energy(l, lambda t, en=en: en * fade(t))
    w = point((-4.9 + dx, -.9, 2.7), 0, (1, .62, .28), .2)
    bake_energy(w, lambda t: 55 * fade(t))
    # camera: figure and rose from below, swing on "in many showers", handle centred by "it's this",
    # hold on the open wall with the red piston, return to the first frame of the hook
    s1 = lambda t: smooth(1.75, 2.95, t)
    s2 = lambda t: smooth(back - .15, D + .10, t)
    first = hook_cam(0)

    def cam_at(t):
        a = vlerp((-3.28 + dx, -8.1, -1.00), (-3.42 + dx, -7.7, -.95), t / 3.4)
        b = vlerp((.60, -4.9, -.60), (.05, -4.30, -.88), smooth(2.7, 6.0, t))
        return vlerp(vlerp(a, b, s1(t)), first[0], s2(t))

    def look_at(t):
        a = vlerp((-3.50 + dx, -1.2, .92), (-3.52 + dx, -1.2, .86), t / 3.4)
        return vlerp(vlerp(a, (0, .1, -1.0), s1(t)), first[1], s2(t))
    camera(cam_at, look_at, 45, 5.6, lambda t: vlerp(vlerp((-3.5 + dx, -1.7, .9), (0, .15, -.9), s1(t)), (0, -.38, 0), s2(t)), shake=.003,
           kick=lambda t: .004 * math.exp(-7 * (t - dp)) if t >= dp else 0)

def rill(path, amt, clock, n, w, seed, speed=.85):
    """Broken rivulet: tapering streaks run down the path, long and thin in free fall, short and flat on the chrome."""
    rnd = random.Random(seed)
    m = own("rillwater", (.60, .84, .96), .52, .20, .04)
    tear = [(.001, -.50), (.30, -.46), (.47, -.36), (.50, -.24), (.40, -.04), (.25, .16), (.12, .36), (.001, .50)]
    cost = [math.dist(a, b) * (2. if math.hypot((a[0] + b[0]) / 2, (a[2] + b[2]) / 2) < .72 else 1.) for a, b in zip(path, path[1:])]
    total = sum(cost)

    def at(u):
        s = clamp(u) * total
        for a, b, c in zip(path, path[1:], cost):
            if s <= c: return vlerp(a, b, s / c)
            s -= c
        return path[-1]
    for i in range(n):
        ph, wi, li = (i + rnd.uniform(-.25, .25)) / n, w * rnd.uniform(.6, 1.45), rnd.uniform(.7, 1.35)
        jx = rnd.uniform(-.018, .018)
        o = lathe(tear, m, None, path[0], n=10)

        def u(t, ph=ph): return (clock(t) * speed + ph) % 1

        def loc(t, u=u, jx=jx):
            p, q = at(u(t) - .018), at(u(t) + .018)
            return ((p[0] + q[0]) / 2 + jx, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2)

        def rot(t, u=u):
            p, q = at(u(t) - .018), at(u(t) + .018)
            l = max(1e-5, math.dist(p, q))
            dx, dy, dz = (q[0] - p[0]) / l, (q[1] - p[1]) / l, (q[2] - p[2]) / l
            return (math.asin(clamp(dy, -1, 1)), math.atan2(-dx, -dz), 0)

        def scl(t, u=u, wi=wi, li=li):
            p = at(u(t))
            on = 1 - smooth(.60, .86, math.hypot(p[0], p[2]))
            e = clamp(amt(t)) * min(1, u(t) * 14, (1 - u(t)) * 14)
            return (e * wi * (1 + .75 * on), e * wi * .45, e * li * lerp(.58, .23, on))
        bake(o, loc=loc, rot=rot, scale=scl)

def crown(c, amt, clock, seed):
    """Small splash crown where falling water hits the chrome: a widening cup and five thrown drops."""
    rnd = random.Random(seed)
    m = own("rillwater", (.60, .84, .96), .52, .20, .04)
    cup = lathe([(.45, .02), (.55, 0), (.80, .40), (1, .80), (.92, .80), (.72, .42)], m, None, c, n=16)
    def v(t): return (clock(t) * 4.5 + seed * .37) % 1
    bake(cup, scale=lambda t: (.10 * amt(t) * (.5 + .8 * v(t)) + .001, .06 * amt(t) * (.5 + .8 * v(t)) + .001, .10 * amt(t) * (1 - v(t)) + .001))
    for i in range(5):
        a, k, ph = math.pi * (i + rnd.uniform(.2, .8)) / 5, rnd.uniform(.7, 1.3), rnd.random()
        o = ball(.017 * rnd.uniform(.7, 1.3), c, m, n=8)
        def q(t, ph=ph): return (clock(t) * 3.2 + ph) % 1
        bake(o, loc=lambda t, a=a, k=k, q=q: (c[0] + .24 * k * math.cos(a) * q(t), c[1] - .13 * k * math.sin(a) * q(t), c[2] + .02 + .42 * k * q(t) - .52 * q(t) ** 2),
             scale=lambda t, q=q: (lambda e: (e, e, e * 1.8))(clamp(amt(t)) * min(1, q(t) * 10, (1 - q(t)) * 6)))

def shower_cone(c, n, wide, reach, dens, seed=0, crown_drop=1.32):
    """Streaks leaving the nozzles of a big shower rose at c in straight diverging lines.
    wide(t): opening of the cone 0..1, reach(t): fall length, dens(t): share of streaks shown. Inner streaks end on the head below."""
    rnd = random.Random(seed)
    m = own("drop", (.42, .70, .95), .72, .22, .04)
    tear = [(.001, -.50), (.34, -.45), (.50, -.30), (.42, -.06), (.24, .20), (.001, .50)]
    for i in range(n):
        a, r0, ph = rnd.uniform(0, 6.283), .17 if i % 4 == 0 else .38, rnd.random()
        slope, w = r0 * rnd.uniform(.60, 1.30), rnd.uniform(.040, .068)
        hits = r0 + slope * crown_drop < .80
        T = rnd.uniform(.26, .34) if hits else rnd.uniform(.55, .75)
        o = lathe(tear, m, None, c, n=8)
        def u(t, T=T, ph=ph): return (t / T + ph) % 1

        def loc(t, a=a, r0=r0, slope=slope, hits=hits, u=u):
            s = u(t) * (min(reach(t), crown_drop) if hits else reach(t))
            r = r0 * lerp(.75, 1, wide(t)) + slope * wide(t) * s
            return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] - s)

        def rot(t, a=a, slope=slope):
            q = slope * wide(t)
            l = math.sqrt(1 + q * q)
            return (math.asin(q * math.sin(a) / l), math.atan2(-q * math.cos(a), 1), 0)

        def scl(t, i=i, w=w, u=u):
            e = clamp((dens(t) - i / n) * 14) * min(1, u(t) * 12, (1 - u(t)) * 12)
            return (e * w, e * w, e * lerp(.17, .38, clamp((reach(t) - 1.2) / 3.)))
        bake(o, loc=loc, rot=rot, scale=scl)

def rose_spray(c, foot, skull0, skull1, cut, gone, n_full=100, n_weak=22, seed=0):
    """Shower water that remembers when it left the nozzle. Streaks launched before `cut` belong to a wide, fast, long cone;
    those launched later are a sparse, slow, narrow dribble. Every streak ends where it meets the head, the body, the wall or the floor.
    foot: (x, y) axis of the figure; skull0 / skull1: centre of the head before and after it tilts; gone(t): 1..0 fades the dribble."""
    rnd = random.Random(seed)
    m = own("drop", (.42, .70, .95), .72, .22, .04)
    tear = [(.001, -.50), (.34, -.45), (.50, -.30), (.42, -.06), (.24, .20), (.001, .50)]

    def fall(a, r0, slope, hc):
        for i in range(8, 60):
            s = i * .08
            r = r0 + slope * s
            p = (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] - s)
            if math.dist(p, hc) < .80 or p[1] > -.06: return s
            if p[2] < -.10 and math.hypot(p[0] - foot[0], p[1] - foot[1]) < .72: return s
        return 4.8
    for i in range(n_full + n_weak):
        full = i < n_full
        inner = i % 3 == 0 if full else i % 5 != 0
        r0, holes = (.17, 5) if inner else (.38, 10)
        a = 2 * math.pi * rnd.randrange(holes) / holes + (rnd.gauss(0, .14) if full else 0)
        slope = r0 * rnd.uniform(.72, 1.12) if full else (rnd.uniform(.03, .09) if inner else 0.)
        L, w = (rnd.uniform(.50, .74), rnd.uniform(.050, .072)) if full else (rnd.uniform(.15, .22), rnd.uniform(.042, .058))
        S = fall(a, r0, slope, skull0 if full else skull1)
        s0 = L / 2
        s1 = max(s0 + .1, S - L / 2)
        T, ph = max(.16, (s1 - s0) / (11. if full else 4.2)), rnd.random()
        o = lathe(tear, m, None, c, n=8)
        l = math.sqrt(1 + slope * slope)
        o.rotation_euler = (math.asin(slope * math.sin(a) / l), math.atan2(-slope * math.cos(a), 1), 0)
        def u(t, T=T, ph=ph): return (t / T + ph) % 1

        def loc(t, a=a, r0=r0, slope=slope, s0=s0, s1=s1, u=u):
            s = lerp(s0, s1, u(t))
            r = r0 + slope * s
            return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] - s)

        def scl(t, full=full, T=T, L=L, w=w, u=u):
            launched = t - u(t) * T
            on = (1. if launched < cut else 0.) if full else (gone(t) if launched >= cut else 0.)
            e = max(.0001, on * min(1, .35 + u(t) * 8, (1 - u(t)) * 10))
            return (e * w, e * w, e * L)
        bake(o, loc=loc, scale=scl)
    # droplets jumping off the hair where the water lands
    for i in range(8):
        a, k, ph = 2 * math.pi * (i + rnd.uniform(.1, .9)) / 8, rnd.uniform(.7, 1.3), rnd.random()
        o = ball(.030 * rnd.uniform(.7, 1.3), c, m, n=8)
        def q(t, ph=ph): return (t * 3.4 + ph) % 1

        def hop(t, a=a, k=k, q=q):
            b = vlerp((skull0[0] + .12, skull0[1] - .06, skull0[2] + .82), (skull1[0] + .42, skull1[1] - .28, skull1[2] + .64), smooth(cut, cut + .35, t))
            return (b[0] + .55 * k * math.cos(a) * q(t), b[1] + .40 * k * math.sin(a) * q(t), b[2] + .75 * k * q(t) - .95 * q(t) ** 2)

        def size(t, q=q):
            e = max(.0001, lerp(1, .55, smooth(cut + .1, cut + .35, t)) * gone(t) * min(1, q(t) * 10, (1 - q(t)) * 6))
            return (e, e, e * 1.6)
        bake(o, loc=hop, scale=size)

def vivid_hot():
    """Saturated, satin orange water: no clear coat, so lamps do not bleach it."""
    return own("vividhot", (1, .40, .02), .92, .40, .35)

def vivid_cold():
    """Saturated, satin blue water: no clear coat, so lamps do not bleach it."""
    return own("vividcold", (.02, .24, .95), .92, .40, .35)

def tub_shower(c, amt, n=90, seed=6):
    """Bright thick streaks from a small rose at c into the tub 1.36 below. amt(t) 1..0: the wide cone loses its streaks
    from the outside until only a dribble on the head below is left."""
    rnd = random.Random(seed)
    m = own("tubdrop", (.72, .90, 1), .95, .85, .35)
    for i in range(n):
        a, ph, w = rnd.uniform(0, 6.283), rnd.random(), rnd.uniform(.015, .023)
        o = ball(w, c, m, n=8)
        if i % 9 == 0:                                                   # inner dribble, ends on the hair
            r0 = rnd.uniform(.03, .13)
            def ui(t, ph=ph): return (t / .24 + ph) % 1
            bake(o, loc=lambda t, a=a, r0=r0, ui=ui: (c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a), c[2] - .03 - .27 * ui(t)),
                 scale=lambda t, ui=ui: (lambda e: (e, e, e * 2.6))(max(.001, min(1, ui(t) * 8, (1 - ui(t)) * 8))))
            continue
        s, T, lim = rnd.uniform(.35, 1.0), .49, i / n
        q = s / 3.0
        l = math.sqrt(1 + q * q)
        o.rotation_euler = (math.asin(.7 * q * math.sin(a) / l), math.atan2(-q * math.cos(a), 1), 0)
        def u(t, ph=ph, T=T): return (t / T + ph) % 1

        def loc(t, a=a, s=s, T=T, u=u):
            x = u(t) * T
            r = .20 + s * x
            return (c[0] + r * math.cos(a), c[1] + .7 * r * math.sin(a), c[2] - 1.2 * x - 3.2 * x * x)

        def scl(t, lim=lim, u=u):
            e = max(.001, clamp((amt(t) + .07 - lim) * 9) * min(1, u(t) * 9, (1 - u(t)) * 12))
            return (e, e, e * (3.2 + 2.6 * u(t)))
        bake(o, loc=loc, scale=scl)
