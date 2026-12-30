"""Scenes of revolving-door-folding-wings, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# ---------------------------------------------------------------- constants
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
S = .26                      # scale of the detent mechanism on top of the post
WR = 1.30                    # wing radius
HW = 1.72                    # wing height
ZA, ZB = 2.10, 1.879         # height of the upper and lower detent tiers
BR, AL = .34, .329           # ball radius, half angle of a notch (collar radius = 1)
FLAT = .68                   # wing rotation when folded flat
QP = math.pi / 4
CAM0, TGT0 = (.03, -.19, 3.02), (0, .245, 2.09)   # first frame of the hook = last frame of the film

WOOD = lambda: mat("wood", (.42, .22, .08), .42, scale=4.)
OAK = lambda: mat("wood", (.24, .12, .05), .5, scale=3.)
CREAMP = lambda: mat("paint", (.74, .62, .45), .5)
TEAL = lambda: mat("paint", (.03, .15, .18), .45)
TEAL2 = lambda: mat("paint", (.10, .30, .32), .45)
CHROME = lambda: mat("metal", (.70, .73, .76), .2)
RUBBER = lambda: mat("vinyl", (.02, .022, .025), .6)
REDBALL = lambda: own("detentball", VERMILION, 1., .22, .12)


# ---------------------------------------------------------------- small helpers
def ballr(p):
    """Distance of the ball centre from the post axis when its wing is turned by p against the collar."""
    q = AL - abs(p)
    if q <= 0: return 1 + BR
    return math.cos(q) + math.sqrt(max(0, BR * BR - math.sin(q) ** 2))

def flat(poly, h, m, parent=None, loc=(0, 0, 0), bevel=.01):
    """Extrude a plan outline (x, y) vertically, centred on loc."""
    return prism(poly, h, m, parent, loc, (-math.pi / 2, 0, 0), bevel)

def sector(r0, r1, a0, a1, h, m, parent=None, loc=(0, 0, 0), n=20, bevel=.006):
    p = [(r1 * math.cos(lerp(a0, a1, i / n)), r1 * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]
    p += [(r0 * math.cos(lerp(a1, a0, i / n)), r0 * math.sin(lerp(a1, a0, i / n))) for i in range(n + 1)]
    return flat(p, h, m, parent, loc, bevel)

def track(keys):
    """Smooth camera path through [(time, point), ...]."""
    def at(t):
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t <= b: return vlerp(p, q, smooth(a, b, t))
        return keys[-1][1]
    return at

def run(t, t0, a=.5):
    """Distance covered at unit speed when starting gently at t0."""
    x = max(0, t - t0)
    return x * x / (2 * a) if x < a else x - a / 2


# ---------------------------------------------------------------- the revolving door
def collar_outline():
    r0, p = ballr(0), []
    be = math.atan2(math.sin(AL), r0 - math.cos(AL))
    for k in range(4):
        a, b = k * math.pi / 2 + AL, (k + 1) * math.pi / 2 - AL
        p += [(math.cos(lerp(a, b, i / 14)), math.sin(lerp(a, b, i / 14))) for i in range(15)]
        c = (k + 1) * math.pi / 2
        for i in range(1, 14):
            g = lerp(-(math.pi - be), -(math.pi + be), i / 14)
            x, y = r0 + BR * math.cos(g), BR * math.sin(g)
            p.append((x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)))
    return p

def post(H, mech=True):
    """Central post with its notched collar, cut level with the middle of the balls."""
    cyl(.10, 1.74, (0, 0, .87), BRASS(), H)
    lathe([(.20, 0), (.20, .04), (.13, .08), (.11, .16)], BRASS(), H, (0, 0, .02), n=32)
    if not mech: return
    g = empty((0, 0, ZA), H); g.scale = (S, S, S)
    flat(collar_outline(), 1.5, STEEL(), g, (0, 0, -.70), .014)
    cyl(.92, .16, (0, 0, -1.52), DARK(), g)
    lathe([(.68, 0), (.68, .035), (.58, .035), (.58, 0)], BRASS(), g, (0, 0, .045), n=48)
    gear(.52, 1.8, 16, DARK(), g, (0, 0, -.76), (-math.pi / 2, 0, 0), .14)
    lathe([(.30, 0), (.30, .14), (.25, .17)], BRASS(), g, (0, 0, .14), n=6, sharp=True)
    ball(.15, (0, 0, .30), CHROME(), g, (1, 1, .55))
    for k in range(4):
        for d in (-.24, .24):
            a = QP + k * math.pi / 2 + d
            cyl(.055, .06, (.84 * math.cos(a), .84 * math.sin(a), .06), BRASS(), g, n=12)

def detent(w, i, phi):
    """Spring housing of one wing, sliced open from above: spring, cup and vermilion ball."""
    up = i % 2 == 0
    m = empty((0, 0, ZA if up else ZB), w); m.scale = (S, S, S)
    box((1.25, .92, .06), (2.05, 0, -.45), STEEL(), m, .012)
    for sg in (-1, 1):
        box((1.2, .10, .50), (2.03, sg * .41, -.19), BRASS(), m, .02)
        cyl(.062, .50, (1.43, sg * .41, -.19), BRASS(), m, n=16)
        for x in (1.68, 2.36): cyl(.034, .04, (x, sg * .41, .07), DARK(), m, n=10)
    box((.16, .72, .46), (2.55, 0, -.20), DARK(), m, .02)
    cyl(.07, .32, (2.70, 0, -.08), CHROME(), m, (0, math.pi / 2, 0), 14)
    cyl(.12, .07, (2.68, 0, -.08), BRASS(), m, (0, math.pi / 2, 0), 6)
    if up:
        box((.52, .34, .10), (2.80, 0, -.45), STEEL(), m, .02)
        box((.16, .16, 1.06), (2.92, 0, -.95), STEEL(), m, .02)
    else: box((.6, .20, .20), (2.0, 0, -.56), STEEL(), m, .02)
    f = phi or (lambda t: 0.)
    r0 = ballr(f(0))
    b = ball(BR, (r0, 0, 0), REDBALL(), m, n=44)
    c = cyl(.25, .06, (r0 + .30, 0, 0), DARK(), m, (0, math.pi / 2, 0), 24)
    s = spring(.235, 1., 6, CHROME(), .043, m, (2.47, 0, 0), (0, -math.pi / 2, 0))
    s.scale = (1, 1, 2.47 - r0 - .33)
    if phi:
        bake(b, loc=lambda t: (ballr(f(t)), 0, 0), rot=lambda t: (0, 0, 3 * f(t)))
        bake(c, loc=lambda t: (ballr(f(t)) + .30, 0, 0))
        bake(s, scale=lambda t: (1, 1, 2.47 - ballr(f(t)) - .33))
    return b

def wing(H, i, phi=None, mech=True):
    """One glazed wing: oak frame, brass kick plate, push bar, hinge sleeves, detent on top."""
    a0 = i * math.pi / 2
    w = empty((0, 0, 0), H, (0, 0, a0))
    if phi: bake(w, rot=lambda t: (0, 0, a0 + phi(t)))
    L, xm = WR - .30, (WR + .30) / 2
    box((L, .05, .10), (xm, 0, HW - .05), WOOD(), w, .012)
    box((L, .05, .24), (xm, 0, .17), WOOD(), w, .012)
    box((.075, .052, HW - .06), (.337, 0, HW / 2 + .02), WOOD(), w, .012)
    box((.075, .052, HW - .06), (WR - .037, 0, HW / 2 + .02), WOOD(), w, .012)
    box((L - .12, .014, 1.36), (xm, 0, .95), glassy((.66, .86, .92), .17), w, 0)
    box((L - .22, .060, .14), (xm, 0, .17), BRASS(), w, .008)
    box((.014, .035, HW - .08), (WR + .005, 0, HW / 2 + .02), RUBBER(), w, 0)
    cyl(.020, .74, (xm, -.075, .90), BRASS(), w, (0, math.pi / 2, 0), 14)
    for x in (-.32, .32): cyl(.014, .07, (xm + x, -.045, .90), BRASS(), w, (math.pi / 2, 0, 0), 10)
    for z in (.36, 1.34):
        z += .10 * (i % 2)
        box((.24, .04, .05), (.21, 0, z), BRASS(), w, .008)
        cyl(.122, .08, (0, 0, z), BRASS(), w, n=28)
    if mech: detent(w, i, phi)
    return w

def drum(parent=None, rot=0., sides=(0, 1), roof=False):
    """Round housing: tiled floor, curved glass walls on oak plinths, brass rims."""
    g = empty((0, 0, 0), parent, (0, 0, rot))
    for k in range(12):
        a, b = k * math.pi / 6, (k + 1) * math.pi / 6
        sector(.12, .74, a, b, .03, TEAL() if k % 2 else TEAL2(), g, (0, 0, .006), 5, .003)
        sector(.75, 1.33, a, b, .03, TEAL2() if k % 2 else TEAL(), g, (0, 0, .006), 7, .003)
    lathe([(1.40, 0), (1.40, .026), (1.33, .026), (1.33, 0)], BRASS(), g, (0, 0, 0), n=72)
    for s in sides:
        a0, a1 = s * math.pi - .76, s * math.pi + .76
        sector(1.36, 1.46, a0, a1, .36, WOOD(), g, (0, 0, .18), 26)
        sector(1.35, 1.47, a0, a1, .04, BRASS(), g, (0, 0, .38), 26)
        sector(1.40, 1.42, a0, a1, 1.30, glassy((.66, .86, .92), .15), g, (0, 0, 1.04), 26, 0)
        sector(1.35, 1.47, a0, a1, .07, BRASS(), g, (0, 0, 1.715), 26)
        for k in range(4):
            a = lerp(a0, a1, k / 3)
            cyl(.045 if k in (0, 3) else .024, 1.72, (1.41 * math.cos(a), 1.41 * math.sin(a), .86), BRASS(), g, n=18)
    if roof:
        lathe([(.001, 0), (1.49, 0), (1.52, .03), (1.52, .10), (1.48, .13), (1.48, .32), (1.55, .36), (1.55, .42), (1.40, .46), (.001, .50)], CREAMP(), g, (0, 0, 1.75), n=72)
        lathe([(1.500, 0), (1.500, .05)], BRASS(), g, (0, 0, 1.96), n=72)
    return g

def door(parent=None, a0=0., psi=None, phis=None, mech=True, drot=0., sides=(0, 1), roof=False):
    """Complete revolving door at the origin of parent. psi(t) turns post and wings, phis fold single wings."""
    drum(parent, drot, sides, roof)
    H = empty((0, 0, 0), parent, (0, 0, a0))
    if psi: bake(H, rot=lambda t: (0, 0, psi(t)))
    post(H, mech)
    for i in range(4): wing(H, i, phis[i] if phis else None, mech)
    return H

def bookfold(fn):
    """All four wings close pairwise like book pages."""
    return [lambda t, s=s: s * fn(t) for s in (1, -1, 1, -1)]


# ---------------------------------------------------------------- people
COATS = [(.10, .30, .52), (.17, .38, .17), (.34, .20, .42), (.72, .62, .44), (.05, .36, .36), (.40, .27, .14)]
SKINS = [(.78, .45, .30), (.42, .22, .13), (.86, .58, .42), (.60, .34, .20)]
HAIRS = [(.05, .025, .015), (.02, .015, .015), (.34, .17, .06), (.22, .20, .19)]
def folk(i, loc, yaw=0., parent=None, style=None, simple=False, face=True):
    return person(loc, COATS[i % 6], SKINS[i % 4], HAIRS[(i * 3 + 1) % 4], (.05, .07, .10), style or ("short", "bun", "short")[i % 3], parent, yaw, simple=simple, face=face, shirt=(.75, .72, .64) if i % 2 == 0 else None)

def stride(f, ph, amp):
    """Walking legs: hips swing, feet follow. ph(t) phase in radians, amp(t) swing in radians."""
    for o in list(f.root.children):
        if o.type != "MESH" or abs(o.location[0]) < .1: continue
        x0, sg, hip = o.location[0], (1 if o.location[0] > 0 else -1), o.location[2] > .4
        a = lambda t, sg=sg: sg * amp(t) * math.sin(ph(t))
        if hip: bake(o, rot=lambda t, a=a: (a(t), 0, 0))
        else: bake(o, loc=lambda t, a=a, x0=x0: (x0, -.05 * math.cos(a(t)) + .43 * math.sin(a(t)), .5 - .05 * math.sin(a(t)) - .43 * math.cos(a(t))), rot=lambda t, a=a: (.6 * a(t), 0, 0))

def pusher(f, ph, amp, lean=.12):
    """Figure parented to the post, hands on the push bar of its wing."""
    f.root.rotation_euler = (lean, 0, math.pi)
    f.arms(lambda t: (-1.46 + .03 * math.sin(ph(t)), .06))
    stride(f, ph, amp)
    bake(f.head, rot=lambda t: (.05 * math.sin(ph(t) * 2), 0, .10 * math.sin(t * 1.7)))

def walker(f, x, y0, t0, v, amp=.42):
    """Calm walk towards -Y starting at t0."""
    s = lambda t: v * run(t, t0, .35)
    bake(f.root, loc=lambda t: (x, y0 - s(t), .02 + .018 * abs(math.sin(s(t) * 5.2))))
    on = lambda t: smooth(t0, t0 + .3, t)
    stride(f, lambda t: s(t) * 5.2, lambda t: amp * on(t))
    f.arms(lambda t: {"L": (.45 * on(t) * math.sin(s(t) * 5.2), .16), "R": (-.45 * on(t) * math.sin(s(t) * 5.2), .16)})


# ---------------------------------------------------------------- settings
def plant(loc, s=1., parent=None, seed=0):
    g = empty(loc, parent); g.scale = (s, s, s); rnd = random.Random(seed)
    lathe([(.001, 0), (.15, 0), (.21, .34), (.235, .36), (.235, .42), (.20, .42), (.19, .37), (.001, .37)], BRASS(), g, n=28)
    G = [mat("vinyl", (.07, .26, .11), .5), mat("vinyl", (.13, .36, .13), .5)]
    for k in range(10):
        a, q = k * 2.4 + rnd.uniform(-.2, .2), rnd.uniform(.35, .85) if k else 0
        ball(.17, (.17 * q * 1.4 * math.cos(a), .17 * q * 1.4 * math.sin(a), .66 - .10 * q), G[k % 2], g, (.42, .42, 1.7), (-q * math.sin(a), q * math.cos(a), 0), 12)

def surround():
    """Street in front (-Y), cut facade beside the drum, warm lobby behind (+Y)."""
    J = mat("concrete", (.20, .22, .22), .9)
    box((12, 8, .2), (0, -4, -.1), mat("concrete", (.42, .45, .44), .85, scale=3.), None, 0)
    for k in range(6): box((12, .03, .012), (0, -.9 - k * 1.0, .001), J, None, 0)
    for k in range(7): box((.03, 8, .012), (-3.0 + k * 1.0, -4, .001), J, None, 0)
    box((12, 8, .2), (0, 4, -.1), mat("wood", (.40, .21, .085), .45, scale=2.), None, 0)
    for k in range(15): box((.018, 8, .010), (-3.15 + k * .45, 4, .002), OAK(), None, 0)
    for sg in (-1, 1):
        box((3.2, .28, 1.60), (sg * 3.07, 0, .80), CREAMP(), None, .01)
        box((3.2, .33, .07), (sg * 3.07, 0, 1.635), WOOD(), None, .012)
        box((3.2, .33, .18), (sg * 3.07, 0, .09), TEAL(), None, .01)
        box((1.5, .85, .03), (0, sg * 2.05, .012), BRASS(), None, .01)
        box((1.42, .77, .04), (0, sg * 2.05, .016), TEAL(), None, .01)
        for k in range(5): box((1.36, .03, .012), (0, sg * 2.05 - .3 + k * .15, .038), RUBBER(), None, 0)
        plant((sg * 1.78, .62, 0), .95, None, 3 + sg)
        lathe([(.11, 0), (.11, .05), (.06, .08), (.06, .62), (.085, .66), (.05, .74), (.001, .76)], BRASS(), None, (sg * 1.25, -2.9, 0), n=24)
    plant((-1.80, -.72, 0), .8, None, 9)
    lathe([(.13, 0), (.15, .46), (.135, .46), (.12, .04)], DARK(), None, (1.78, -.58, 0), n=28)
    for k, c in enumerate(((.10, .30, .52), (.70, .52, .16), (.12, .32, .22))):
        lathe([(.008, 0), (.045, .3), (.02, .62), (.012, .80)], mat("vinyl", c, .5), None, (1.74 + k * .045, -.62 + k * .05, .05), (.10 * k - .1, .12 * k - .1, 0), n=12)
    box((1.3, .46, .10), (1.75, 3.1, .42), WOOD(), None, .03); box((1.2, .40, .10), (1.75, 3.1, .51), mat("vinyl", (.66, .46, .12), .7), None, .04)
    for x in (1.2, 2.3): box((.07, .40, .38), (x, 3.1, .19), BRASS(), None, .01)
    box((1.9, .6, 1.0), (-1.5, 4.1, .5), WOOD(), None, .03); box((2.05, .74, .07), (-1.5, 4.1, 1.03), CREAMP(), None, .02)
    for k in range(4): box((.36, .03, .68), (-2.15 + k * .43, 3.79, .5), OAK(), None, .01)
    lathe([(.12, 0), (.12, .02), (.02, .04), (.02, .34)], BRASS(), None, (-1.0, 4.1, 1.06), n=20); lathe([(.20, 0), (.10, .2)], mat("emit", (1, .72, .38), emit=2.2), None, (-1.0, 4.1, 1.38), n=24)
    box((12, .2, 4.5), (0, 6.3, 2.25), mat("paint", (.52, .40, .25), .6), None, 0); box((12, .08, 1.1), (0, 6.17, .55), WOOD(), None, 0)

def room_lights(e=1.):
    three_lights((0, 0, 1.5), 1.5 * e, 1.5)
    area((-1.7, -1.0, 5.6), (0, 0, 1.5), 230 * e, (1, .90, .78), 1.4)
    area((1.5, 2.7, 3.7), (0, .2, 1.9), 130 * e, (1, .58, .26), .8)
    area((0, 3.0, 5.5), (0, 3.6, 0), 170 * e, (1, .80, .56), 2.)

def home(psi=None, a0=0., phis=None):
    """The recurring set: hook, normal use, folding and the end of the film all happen here."""
    world((.05, .12, .14), .8, (.20, .27, .29))
    surround(); room_lights()
    return door(None, a0, psi, phis)


# ---------------------------------------------------------------- shots
def shot_hook(D, E):
    s = E["strain"]
    full = math.degrees(FLAT)
    go = lambda t: smooth(s - .20, s + .50, t)
    settle = lambda t: ring(t - s - .50, .03, 2.5, 5)
    def lead(t):       # ball already half out at t = 0, the wing is forced 15 degrees round, then the ball clears the rim
        g = 3.6 + 5.4 * smooth(-.12, .35, t) + 6.2 * smooth(.30, .95, t) + 1.3 * smooth(0, .3, t) * wob(t, 3, 7)
        return math.radians(lerp(g, full, go(t))) - settle(t)
    def rest(t):       # the other wings give way a moment later
        g = 8 * smooth(.9, s - .25, t) + 1.5 * smooth(.3, .8, t) * wob(t, 5, 7)
        return math.radians(lerp(g, full, go(t))) - settle(t)
    world((.05, .12, .14), .8, (.20, .27, .29))
    surround(); room_lights()
    H, W = door_parts(math.pi / 2, None, [lead, lambda t: -rest(t), rest, lambda t: -rest(t)])
    for w in W: stout_rail(w)
    dust((0, .2, 2.35), (.25, .3, .18), 16, 4, (1, .8, .55), .0016, .02)
    dust((0, 0, 1.9), (1.3, 1.3, .8), 18, 9, (1, .8, .55), .006, .03)
    for k in range(4):
        a = math.pi / 2 * (k + 1) + (AL if k % 2 == 0 else -AL)
        sparks((S * math.cos(a), S * math.sin(a), ZA + .03), s, s + .35, 7, (1, .72, .32), (.5 * math.cos(a), .5 * math.sin(a), 1), .8, .25, 2 + k, None, .004)
    l = point((-.25, -.35, 2.75), 0, (1, .80, .52), .08); bake_energy(l, lambda t: 14 * smooth(s - .15, s + .25, t))
    # macro of ball and spring, then along the straining wing, then back until the whole door fills the width
    camera(track([(0, CAM0), (.95, (-.62, -.66, 3.10)), (s - .05, (-2.00, -5.30, 4.70)), (D + .1, (-1.80, -5.05, 4.50))]),
           track([(0, TGT0), (.95, (-.06, .40, 1.85)), (s - .05, (0, 0, .82)), (D + .1, (0, 0, .84))]), 45, 4.0,
           track([(0, (0, .275, 2.15)), (.95, (-.03, .36, 2.08)), (s - .05, (0, -.2, 1.7)), (D + .1, (0, -.2, 1.7))]), shake=.0008, seed=2,
           kick=lambda t: .0010 * smooth(.05, .3, t) + (.010 * math.exp(-5 * (t - s)) if t >= s else 0))

def shot_catch(D, E):
    p, c, q = E["push"], E["seat"], E["spin"]
    psi = lambda t: -.90 + .62 * run(t, p, .45) + .85 * run(t, q - .15, .4)
    def phi(t):        # two small gives; each time the spring presses the ball straight home, then it stays seated
        a = .05 * smooth(p - .12, p + .22, t) * (1 - smooth(p + .42, p + .58, t))
        return a + .045 * smooth(c - .80, c - .55, t) * (1 - smooth(c - .38, c - .24, t))
    calm = lambda t: 0.
    world((.05, .12, .14), .8, (.20, .27, .29))
    surround(); room_lights()
    H, W = door_parts(-.90, psi, [phi, calm, phi, calm], True)
    walk, on = lambda t: (psi(t) + .9) * 5.6, lambda t: .40 * smooth(p, p + .35, t)
    h = person((.80, -.56, .02), parent=H, yaw=math.pi, **HERO); pusher(h, walk, on)
    h.blink([1.1, 3.6]); h.brow(lambda t: (.012 + .01 * math.sin(t * 2), -.05))
    g = folk(0, (-.80, .56, .02), 0, H); pusher(g, lambda t: walk(t) + 1.2, on); g.root.rotation_euler = (.12, 0, 0)
    w = folk(1, (-.75, 2.9, .02), .3); w.pose((0, .2), (-.5, .2)); bake(w.head, rot=lambda t: (.12, 0, .3 * math.sin(t * 1.1)))
    l = point((0, -.35, 2.65), 0, (1, .84, .62), .08)
    bake(l, loc=lambda t: (.62 * math.cos(psi(t) - .7), .62 * math.sin(psi(t) - .7), 2.62))
    bake_energy(l, lambda t: 1.5 + 6 * smooth(c - .8, c, t) * (1 - smooth(q - .3, q + .3, t)))
    dust((0, 0, 2.6), (1.4, 1.4, .8), 24, 5, size=.006)
    # wide on the push, then the camera rides round with one wing: ball, notch and spring stand still while the room turns
    k = lambda t: smooth(.65, c - .15, t) * (1 - smooth(q - .40, D + .1, t))
    def ride(t):
        a, r = psi(t) - 1.10 + .10 * smooth(c - .2, q, t), 1.15 - .05 * smooth(c - .2, q - .4, t)
        return (r * math.cos(a), r * math.sin(a), 3.05 - .05 * smooth(c - .2, q - .4, t))
    def spot(t, r=.36, z=2.01): return (r * math.cos(psi(t)), r * math.sin(psi(t)), z)
    wide = lambda t: vlerp((.60, -3.30, 5.40), (1.90, -2.70, 5.60), smooth(c, q - .4, t))
    aim = lambda t: vlerp((0, -.10, 1.10), (0, 0, 1.05), smooth(c, q - .4, t))
    camera(lambda t: vlerp(wide(t), ride(t), k(t)), lambda t: vlerp(aim(t), spot(t), k(t)), 45, 4.5,
           lambda t: vlerp((0, -.2, 1.7), spot(t, .30, 2.12), k(t)), shake=.0015, seed=4)

def crowd_hall():
    """Cream hall with tall windows on a blue evening, seen from the side of the door."""
    stage((.36, .20, .09), (.60, .48, .32), 3.4)
    for k in range(9): box((16, .02, .010), (0, -3.6 + k * .8, .002), OAK(), None, 0)
    box((9, .10, .95), (0, 3.26, .47), WOOD(), None, .01); box((9, .16, .07), (0, 3.24, .97), BRASS(), None, .01)
    for k in range(7): box((.62, .04, .62), (-2.4 + k * .8, 3.20, .47), OAK(), None, .02)
    for sg in (-1, 1):
        x = sg * 1.12
        box((1.06, .06, 1.86), (x, 3.27, 2.12), CREAMP(), None, .02); box((.90, .05, 1.70), (x, 3.24, 2.12), mat("emit", (.20, .46, .80), emit=1.15), None, 0)
        box((.045, .06, 1.70), (x, 3.21, 2.12), CREAMP(), None, .006)
        for z in (1.70, 2.26): box((.90, .06, .045), (x, 3.21, z), CREAMP(), None, .006)
        cyl(.012, 1.2, (sg * 1.25, 1.9, 3.45), BRASS(), None, n=8); lathe([(.24, 0), (.20, .10), (.05, .22)], BRASS(), None, (sg * 1.25, 1.9, 2.72), n=28)
        ball(.10, (sg * 1.25, 1.9, 2.72), mat("emit", (1, .72, .38), emit=5), None, n=16); point((sg * 1.25, 1.75, 2.5), 26)
    box((9, .5, .30), (0, 3.1, 3.55), WOOD(), None, .02)

def shot_crowd(D, E):
    s, r = E["shove"], E["release"]
    A0 = math.radians(75)                  # left wing points at the camera: its crowd leans in profile; right wing faces us
    world((.12, .14, .15), .85, (.30, .33, .36)); crowd_hall(); room_lights(.95)
    press = lambda t: .45 + .55 * smooth(s - .30, s + .15, t)
    def f(t):
        strain = .02 + .07 * press(t) + .05 * press(t) * wob(t, 2, 7)
        return lerp(strain, FLAT, smooth(r + .03, r + .62, t))
    amp = lambda t: lerp(.022, .066, smooth(.2, r - .2, t)) * (1 - smooth(r, r + .3, t))
    psi = lambda t: A0 + amp(t) * (math.sin(11.5 * t) + .4 * wob(t, 6, 9))
    H = door(None, A0, psi, bookfold(f), drot=math.pi / 2, sides=(0,))
    clear_glass(H)
    TB = .24                               # heads tipped back, foreheads and noses on the glass
    def touch(a, sc):                      # distance of the feet from the wing when the face touches the pane
        return .035 + sc * ((1.04 + .25 * math.cos(TB)) * math.sin(a) - .25 * math.sin(TB) * math.cos(a) + .31)
    # each group hangs on an empty that turns exactly like the wing it pushes: palms never leave the bar
    for j, (sd, base, sg) in enumerate(((-1, math.pi, 1), (1, 1.5 * math.pi, -1))):
        W = empty((0, 0, 0), H, (0, 0, base))
        bake(W, rot=lambda t, base=base, sg=sg: (0, 0, base + sg * f(t)))
        if sd > 0:                         # push bar on the crowd's side of the right wing
            cyl(.020, .74, (.80, .075, .90), BRASS(), W, (0, math.pi / 2, 0), 14)
            for x in (-.32, .32): cyl(.014, .07, (.80 + x, .045, .90), BRASS(), W, (math.pi / 2, 0, 0), 10)
        si, so, sb = ((1.04, .92, 1.17), (.84, .95, 1.17))[j]
        inner = folk((1, 3)[j], (0, 0, 0), 0, W, "short")
        outer = person((0, 0, 0), parent=W, **HERO) if j == 0 else folk(0, (0, 0, 0), 0, W, "short")
        back = folk((2, 5)[j], (0, 0, 0), 0, W, "short")
        specs = ((inner, .43, si, (.345, .145, .90), (.60, .145, .90), .31, .12),
                 (outer, 1.0, so, (.80, .145, .90), (1.15, .145, .90), .31, .12),
                 (back, .72, sb, (.46, .64, .80), (.96, .66, .84), .22, .09))
        for n, (g, u, sc, tin, tout, a0, da) in enumerate(specs):
            def slip(t, n=n, j=j):         # feet skid back, then a quick step regains the ground
                x = (t * 1.35 + n * .37 + j * .21) % 1
                return smooth(0, .50, x) * (1 - smooth(.72, 1, x)) * press(t)
            lean = lambda t, a0=a0, da=da, slip=slip: a0 + .04 * press(t) + da * slip(t)
            if n < 2: dist = lambda t, sc=sc, lean=lean: touch(lean(t), sc)
            else: dist = lambda t, sc=sc, lean=lean, j=j: (.95 if j == 0 else .90) + .9 * sc * math.sin(lean(t))
            presser(g, sd, u, sc, lean, dist, tin, tout)
            brace(g, lean, slip, 1 if (n + j) % 2 else -1)
            g.brow(lambda t: (.015 + .02 * press(t), .22 + .26 * press(t))); g.blink([.55 + n * .3 + .1 * j, 2.1 + .22 * n])
            bake(g.head, rot=lambda t, n=n, j=j: (-TB + .04 * wob(t, n + 40 + 3 * j, 4), .07 * wob(t, n + 60 + 3 * j, 3), .10 * wob(t, n + 50 + 3 * j, 2)))
    area((-.6, -4.6, 2.6), (-.2, 0, 1.0), 110, (1, .93, .84), 1.6)
    dust((0, -.8, 1.2), (1.2, .6, .9), 16, 8)
    turn = lambda x, y, z: (.866 * x - .5 * y, .5 * x + .866 * y, z)      # the released wings close towards 300 degrees
    for q in (-1, 1): sparks(turn(q * .17, -.17, 2.12), r + .05, r + .25, 9, (1, .72, .32), (.15, -.26, 1), .6, .22, 5 + q, None, .002)
    low, aim = push((-.02, -6.45, 1.02), (-.30, -5.20, .98), 0, r), push((-.14, 0, .72), (-.22, 0, .80), 0, r)
    mac, mai = push(turn(-.10, -1.02, 3.10), turn(.10, -1.16, 3.24), r, D + .1), push(turn(0, -.235, 2.05), turn(0, -.27, 2.05), r, D + .1)
    camera(lambda t: low(t) if t < r else mac(t), lambda t: aim(t) if t < r else mai(t), 45, 4.0,
           lambda t: (-.4, -.75, 1.1) if t < r else turn(0, -.20, 2.08), shake=.0012, seed=6,
           kick=lambda t: .003 + .007 * smooth(s - .3, s + .15, t) if t < r else .003 * math.exp(-5 * (t - r)))

def shot_fold(D, E):
    a, o = E["flatten"], E["open"]
    f = lambda t: FLAT * (.26 + .74 * smooth(.05, a + .70, t)) - ring(t - a - .70, .03, 2.5, 5)
    home(None, QP, bookfold(f))
    for sg in (-1, 1):                     # amber light runs out along both free lanes, between wings and curved wall
        light_lane(sg * .64, o)
        l = area((sg * .66, .2, 4.6), (sg * .64, 0, 0), 0, (1, .60, .22), .6); bake_energy(l, lambda t: 130 * smooth(o - .3, o + .4, t))
        for y in (-1.25, 1.25):
            q = point((sg * .64, y, .75), 0, (1, .56, .18), .2); bake_energy(q, lambda t: 9 * smooth(o - .1, o + .5, t))
    P = [person((0, 0, 0), **HERO), folk(0, (0, 0, 0)), folk(1, (0, 0, 0)), folk(3, (0, 0, 0))]
    for n, (g, x, y, t0) in enumerate(zip(P, (-.64, .64, .65, -.65), (2.05, 2.30, 3.30, 3.10), (.80, .92, 1.0, .88))):
        walker(g, x, y, t0, 1.35); g.blink([1.5 + n * .2])
        bake(g.head, rot=lambda t, n=n: (-.10, 0, .12 * math.sin(t * 2 + n)))
    c = point((0, -.05, 2.62), 0, (1, .86, .66), .08); bake_energy(c, lambda t: 2 + 9 * smooth(o, o + .5, t))
    dust((0, 0, 2.4), (1.3, 1.6, .6), 20, 6)
    camera(track([(0, (.10, -.95, 7.9)), (o, (0, -1.05, 8.5)), (D + .1, (-.10, -1.10, 7.9))]), track([(0, (0, .02, 1.2)), (o, (0, -.05, 1.2)), (D + .1, (0, -.10, 1.2))]), 45, 5.6, shake=.004, seed=8)

def shot_story(D, E):
    st, dm = E["still"], E["dim"]
    world((.05, .09, .14), .9, (.12, .20, .30))
    WL, TR, GV = mat("concrete", (.22, .31, .36), .85, scale=2.5), mat("paint", (.58, .54, .45), .55), mat("concrete", (.12, .18, .22), .9)
    box((14, 9, .2), (0, -4.2, -.1), mat("concrete", (.27, .31, .34), .75, scale=2.5), None, 0)          # pavement
    for k in range(7): box((14, .03, .012), (0, -1.0 - k * .95, .001), GV, None, 0)
    for k in range(9): box((.03, 9, .012), (-4 + k * 1.0, -4.2, .001), GV, None, 0)
    for x, y, a, b in ((-.9, -2.7, .62, .26), (1.2, -3.4, .75, .30), (.2, -4.3, .5, .2)): lathe([(.98, 0), (1, .004)], own("puddle", (.05, .09, .12), .75, 0, .04), None, (x, y, .006), (0, 0, .2), (a, b, 1), 40)
    for sg in (-1, 1):                                                                                 # facade
        box((3.4, .3, 6.6), (sg * 3.17, .1, 3.3), WL, None, 0)
        box((.34, .30, 2.62), (sg * 1.72, -.14, 1.31), TR, None, .02); box((.46, .40, .20), (sg * 1.72, -.16, .10), TR, None, .02); box((.46, .40, .14), (sg * 1.72, -.16, 2.56), TR, None, .02)
        for k in range(9): box((3.0, .02, .025), (sg * 3.45, -.055, .55 + k * .5), GV, None, 0)
        x = sg * .98
        box((.98, .12, 1.32), (x, -.07, 3.92), TR, None, .02); box((1.12, .24, .09), (x, -.13, 3.24), TR, None, .02)
        box((.80, .06, 1.14), (x, -.12, 3.92), own("nightpane", (.05, .11, .16), 1., .05, .08), None, 0)
        for o_, z in ((.24, 4.21), (.24, 3.63)):
            for dx in (-.20, .20):
                p = box((.36, .02, .54), (x + dx, -.156, z), mat("emit", (1, .66, .30), emit=1.0), None, 0)
                show_from(p, 0, (2.5 if sg < 0 else 4.7) + (.0 if z > 4 else .0))
        box((.04, .05, 1.14), (x, -.17, 3.92), TR, None, .004); box((.80, .05, .04), (x, -.17, 3.92), TR, None, .004)
        plant((sg * 2.08, -.85, 0), 1.05, None, 14 + sg)
        cyl(.07, .26, (sg * 1.72, -.34, 1.86), BRASS(), None, n=16); ball(.075, (sg * 1.72, -.34, 2.0), own("deadlamp", (.55, .56, .52), 1., 0, .2), None, n=16)
    box((3.0, .3, 4.5), (0, .1, 4.46), WL, None, 0)
    box((4.2, .46, .16), (0, -.16, 2.74), TR, None, .03); box((4.4, .56, .06), (0, -.18, 2.85), BRASS(), None, .015)
    door(None, QP, None, None, mech=False, roof=True)
    box((7, 5, .1), (0, 2.6, -.04), OAK(), None, 0); box((7, .2, 4), (0, 4.4, 2), mat("paint", (.40, .27, .15), .6), None, 0)                 # empty hall behind the glass
    box((7, .1, .9), (0, 4.25, .45), WOOD(), None, 0); point((0, 2.6, 1.9), 34, (1, .66, .36), .3)
    for sg in (-1, 1): box((.62, .05, .8), (sg * .8, 4.27, 1.6), CREAMP(), None, .02); box((.50, .06, .68), (sg * .8, 4.25, 1.6), TEAL2(), None, .01)
    tube([(0, -.05, 3.18), (0, -.5, 3.42), (0, -1.2, 3.38), (0, -1.66, 3.06)], .028, BRASS()); cyl(.10, .05, (0, -.08, 3.18), BRASS(), None, (math.pi / 2, 0, 0), 20)
    lathe([(.05, .18), (.12, .14), (.31, 0), (.29, 0), (.10, .12), (.04, .15)], TEAL2(), None, (0, -1.68, 2.88), n=36)
    glow = lambda t: 1 - .16 * smooth(0, st, t) + .02 * wob(t, 3, 1.5) - .58 * smooth(dm - .9, dm + 1.3, t)
    b = ball(.115, (0, -1.68, 2.90), mat("emit", (1, .66, .30), emit=5), None, n=20); bake(b, scale=lambda t: (.45 + .55 * glow(t),) * 3)
    l = point((0, -1.75, 2.66), 0, (1, .62, .28), .12); bake_energy(l, lambda t: 120 * glow(t))
    l2 = area((0, -3.2, 3.6), (0, -1.0, 1.0), 0, (1, .68, .36), .9); bake_energy(l2, lambda t: 95 * glow(t))
    car = point((-6, -5.5, 1.1), 0, (.90, .92, 1), .25)                                               # one distant car passes, then nothing moves
    bake(car, loc=lambda t: (lerp(-6, 6, clamp((t - .4) / 5.2)), -5.6, 1.1)); bake_energy(car, lambda t: 150 * smooth(.4, 2., t) * (1 - smooth(4., 5.6, t)))
    area((-4.5, -6, 5.5), (0, 0, 1.6), 430, (.50, .70, 1), 2.4); area((4.5, -5, 3.5), (0, 0, 1.6), 170, (.55, .74, 1), 2.4)
    k = lambda t: .82 * smooth(-1.5, dm + 1.5, t) + .18 * clamp(t / D)
    camera(lambda t: vlerp((.75, -8.5, 1.25), (0, -5.9, 1.30), k(t)), lambda t: vlerp((0, 0, 1.72), (0, 0, 1.18), k(t)), 45, 4.0, lambda t: (0, -1.2, 1.2), shake=.002, seed=10)

def entrance(root, x0, x1, hinged):
    """Tabletop model of an entrance: plinth, pavement, lobby floor, facade cut level with the wing tops."""
    w, xm = x1 - x0, (x0 + x1) / 2
    box((w, 3.9, .16), (xm, 0, -.09), CREAMP(), root, .03); box((w + .08, 3.98, .06), (xm, 0, -.13), BRASS(), root, .02)
    box((w - .08, 1.88, .02), (xm, -.95, -.004), mat("concrete", (.46, .49, .48), .85, scale=3.), root, 0); box((w - .08, 1.88, .02), (xm, .95, -.004), WOOD(), root, 0)
    for k in range(3): box((w - .08, .02, .008), (xm, -.5 - k * .5, .007), GREY(), root, 0)
    segs = [(1.46, x1 - .04)] + ([(x0 + .04, -2.56), (-1.64, -1.46)] if hinged else [(x0 + .04, -1.46)])
    for a, b in segs:
        box((b - a, .22, 1.70), ((a + b) / 2, 0, .85), CREAMP(), root, .01); box((b - a, .25, .06), ((a + b) / 2, 0, 1.72), WOOD(), root, .01)
    box((w - .08, .12, 1.9), (xm, 1.86, .95), mat("paint", (.62, .42, .18), .6), root, .01); box((w - .08, .16, .55), (xm, 1.84, .28), WOOD(), root, .01); box((w - .08, .17, .05), (xm, 1.86, 1.92), BRASS(), root, .01)
    for k in range(3):
        x = lerp(x0 + .6, x1 - .6, k / 2)
        box((.50, .04, .62), (x, 1.78, 1.18), BRASS(), root, .015); box((.42, .05, .54), (x, 1.77, 1.18), TEAL2(), root, .01); ball(.13, (x, 1.75, 1.12), CREAMP(), root, (1, .15, 1), n=16)
    plant((x1 - .24, -.55, 0), .62, root, 21); plant((x1 - .24, 1.45, 0), .75, root, 22); plant((x0 + .24, -.55, 0) if not hinged else (-1.5, -.95, 0), .62, root, 23)

GREY = lambda: mat("concrete", (.22, .24, .24), .9)
def shot_law(D, E):
    s, f = E["swing"], E["folds"]
    ST = .85                               # the second model stands on a step behind the first: both fit the portrait frame whole
    world((.08, .15, .17), .9, (.26, .32, .34)); stage((.05, .20, .23), (.40, .33, .23), 5.2, 0., "paint")
    box((9, 4.1, ST), (0, 3.11, ST / 2), TEAL2(), None, .02); box((9, .04, .05), (0, 1.05, ST - .05), BRASS(), None, .008)
    for k in range(9): box((.72, .03, .50), (-3.2 + k * .8, 1.05, .42), TEAL(), None, .01)
    A, B = empty((.15, 0, .09)), empty((.42, 2.10, ST + .09)); A.scale = B.scale = (.5, .5, .5)
    entrance(A, -2.80, 1.68, True); entrance(B, -1.66, 1.66, False)
    door(A, .3, lambda t: .3 + .55 * t, None, mech=False); lathe([(.001, 0), (.42, 0), (.42, .06), (.12, .12), (.001, .13)], BRASS(), A, (0, 0, 1.73), n=40)
    fo = lambda t: .015 * wob(t, 2, 3) * (1 - smooth(f - .3, f, t)) + FLAT * smooth(f - .22, f + .36, t) - ring(t - f - .36, .03, 3, 5)
    door(B, QP, None, bookfold(fo))
    # ordinary hinged door beside the revolving one: a tall portal, a head higher than the people
    for x in (-2.60, -1.60): box((.08, .27, 2.12), (x, 0, 1.06), WOOD(), A, .01)
    box((1.12, .29, .10), (-2.10, 0, 2.155), WOOD(), A, .01); box((1.20, .34, .04), (-2.10, 0, 2.225), BRASS(), A, .008)
    sw = lambda t: 1.78 * smooth(s - .12, s + .55, t) + ring(t - s - .55, .07, 2, 4) + .05 * smooth(s - .5, s - .2, t)
    hg = empty((-2.54, -.05, 0), A); bake(hg, rot=lambda t: (0, 0, -sw(t)))
    for x in (.05, .83): box((.10, .06, 2.02), (x, 0, 1.03), WOOD(), hg, .01)
    for z, hh in ((.15, .26), (.86, .10), (1.98, .11)): box((.88, .06, hh), (.44, 0, z), WOOD(), hg, .01)
    box((.70, .014, 1.70), (.44, 0, 1.09), glassy((.66, .86, .92), .08), hg, 0); box((.70, .07, .14), (.44, 0, .15), BRASS(), hg, .008)
    for sg in (-1, 1): cyl(.020, .34, (.76, sg * .085, 1.0), BRASS(), hg, n=12); [cyl(.013, .08, (.76, sg * .05, 1.0 + z), BRASS(), hg, (math.pi / 2, 0, 0), 8) for z in (-.13, .13)]
    for z in (.3, 1.05, 1.8): cyl(.03, .14, (0, 0, z), BRASS(), hg, n=12)
    spill = point((-2.1, .75, 1.75), 0, (1, .64, .28), .15, A); bake_energy(spill, lambda t: 5 + 30 * smooth(s - .1, s + .5, t))
    sp2 = area((-2.1, 1.3, 1.7), (0, 0, 0), 0, (1, .66, .30), .4, A); sp2.rotation_euler = (-1.15, 0, 0); bake_energy(sp2, lambda t: 40 * smooth(s - .1, s + .5, t))
    glow = point((.6, .9, 1.9), 0, (1, .66, .32), .15, B); bake_energy(glow, lambda t: 7 + 22 * smooth(f - .1, f + .4, t))
    g = folk(4, (-2.09, .70, 0), 0, A, "short"); stroller(g, -2.09, .70, s + .08, 1.75, 1.25); g.blink([1.6, 2.75])
    g.brow(lambda t: (.015 * smooth(s, s + .4, t), -.05))
    g.arms(lambda t: {"L": (-.3 * smooth(s, s + .5, t) * math.sin(6 * t), .10), "R": (-1.35 * smooth(s - .5, s - .1, t) * (1 - smooth(s + .35, s + .8, t)), .05)})
    h = person((.74, 1.42, 0), parent=B, yaw=0, **HERO); walker(h, .77, 1.46, f - .02, 2.0); h.blink([3.7]); h.brow(lambda t: (.015, -.05))
    # workshop clutter on the step, beside and behind the second model
    for k in range(6): box((.17 + .02 * (k % 3), .7, .85 + .14 * (k % 4)), (-1.78 + k * .205, 3.15, ST + .425 + .07 * (k % 4)), mat("vinyl", ((.70, .52, .18), (.12, .34, .36), (.72, .64, .50), (.20, .32, .48))[k % 4], .6), None, .02)
    for k in range(3): lathe([(.24, 0), (.26, .05), (.26, .55), (.18, .66), (.18, .74)], (CREAMP(), BRASS(), TEAL2())[k], None, (-.25 + k * .68, 4.0, ST), scale=(1.1, 1.1, 1.75), n=28)
    gear(.27, .08, 16, BRASS(), None, (-.98, 1.75, ST + .27), (0, 0, .25), .14); cyl(.08, .14, (-.98, 1.75, ST + .27), DARK(), None, (math.pi / 2, 0, .25), 20)
    lathe([(.14, 0), (.15, .03), (.15, .20), (.10, .24)], CREAMP(), None, (-1.45, 1.95, ST), n=24)
    for k in range(3): cyl(.018, .55, (-1.48 + k * .035, 1.95, ST + .40), WOOD(), None, (.10 * k - .1, .14 * k - .14, 0), 8)
    lathe([(.26, 0), (.26, .05), (.035, .09), (.035, 1.1)], BRASS(), None, (1.75, 3.7, ST), n=28); lathe([(.40, 0), (.19, .38)], mat("emit", (1, .72, .40), emit=1.6), None, (1.75, 3.7, ST + 1.05), n=32)
    area((-1.9, -2.8, 3.7), (-.3, 0, .5), 150, (1, .88, .72), 1.2); area((1.3, 1.2, 3.0), (0, 0, .7), 50, (1, .62, .30), .8)
    area((-1.0, -.6, 4.7), (.42, 2.1, 1.4), 140, (1, .88, .72), 1.2); area((1.5, 4.4, 3.7), (.42, 2.1, 1.5), 55, (1, .62, .30), .8)
    three_lights((0, .9, .9), 1.25, 1.6); area((0, 1.8, 5.2), (0, 5.0, 1.5), 160, (1, .84, .62), 2.)
    m0, m1 = s + .88, f - .10
    # both models whole, then the ordinary door, then up to the folding one
    camera(track([(0, (.10, -5.36, 4.55)), (1.05, (-.04, -5.18, 4.42)), (s - .12, (-.56, -3.05, 1.95)), (m0, (-.64, -2.70, 1.72)), (m1, (.16, -.90, 3.80)), (D + .1, (.56, -.65, 3.65))]),
           track([(0, (0, .80, .55)), (1.05, (-.01, .79, .55)), (s - .12, (-.66, -.05, .48)), (m0, (-.69, -.15, .46)), (m1, (.40, 2.10, 1.35)), (D + .1, (.42, 2.10, 1.37))]), 45, 5.6, shake=.002, seed=12)

def shot_close(D, E):
    d, s = E["dive"], E["strain"]
    psi = lambda t: math.pi / 2 - 1.35 * (1 - clamp(t / 2.55)) ** 2
    grow = lambda t: smooth(s - .1, D + .25, t)
    end = 2 + 7 * smooth(-.12, .35, 0)                   # exactly the strain of the hook's first frame
    phi = lambda t: math.radians(end * smooth(s - .1, D, t) + .5 * grow(t) * (1 - smooth(D - .3, D, t)) * wob(t, 3, 8)) + ring(t - .15, .02, 4, 4)
    H = home(psi, psi(0), [phi, lambda t: 0., lambda t: ring(t - .1, .025, 4, 4), lambda t: 0.])
    h = person((-.80, .56, .02), parent=H, yaw=0, **HERO)
    walk = lambda t: (psi(t) - psi(0)) * 6.0
    pusher(h, walk, lambda t: .40 * (1 - smooth(1.9, 2.5, t))); h.root.rotation_euler = (.12, 0, 0)
    h.blink([.8, 2.0]); h.brow(lambda t: (.012 + .015 * smooth(.3, .7, t), -.05))
    dust((0, .2, 2.35), (.25, .3, .18), 16, 4, (1, .8, .55), .0016, .02)
    k = lambda t: .965 * smooth(d - .25, s + .45, t) + .035 * smooth(s, D, t)
    lift = lambda t: .55 * math.sin(math.pi * clamp(k(t))) ** 2
    def loc(t):
        a = vlerp((.95, -4.7, 3.35), (.70, -4.25, 3.45), smooth(0, d + .3, t)); p = vlerp(a, CAM0, k(t))
        return (p[0], p[1], p[2] + lift(t))
    camera(loc, lambda t: vlerp((-.22, -.05, 1.12), TGT0, smooth(d - .35, s + .1, t)), 45, 4.0, lambda t: vlerp((-.4, -.3, 1.3), (0, .275, 2.15), smooth(d - .3, s, t)), shake=.0008, seed=2)

def clear_glass(H):
    """Nearly invisible panes in the four wings of one door, so that figures behind them keep their full colour."""
    m = glassy((.70, .88, .92), .035)
    for w in list(H.children):
        for o in list(w.children):
            if o.type == "MESH" and len(o.data.materials) and o.data.materials[0].name.startswith("glassy"):
                o.data.materials[0] = m
                o.visible_shadow = False

def presser(f, sd, u, s, lean, dist, tin, tout):
    """Figure (child of an empty that turns with a wing) leaning on that wing, both palms held on fixed points.
    u = distance from the post along the wing, dist(t) = distance of the feet from the wing, sd = side of the wing (+1 / -1 in its local y).
    tin, tout = (u, distance from the wing, height) of the inner and outer palm."""
    f.root.scale = (s, s, s)
    bake(f.root, loc=lambda t: (u, sd * dist(t), .05), rot=lambda t: (lean(t), 0, 0 if sd > 0 else math.pi))
    for side, tg in ((-1, tin), (1, tout)):
        k = "L" if side * sd < 0 else "R"
        xs = -.225 if k == "L" else .225
        def vec(t, tg=tg, xs=xs):          # shoulder to palm, in the frame of the leaning body
            a, y, z = lean(t), tg[1] - dist(t), tg[2] - .05
            return (sd * (tg[0] - u) / s - xs, (y * math.cos(a) + z * math.sin(a)) / s, (-y * math.sin(a) + z * math.cos(a)) / s - .9)
        def size(t, vec=vec):
            d = vec(t)
            return max(.05, math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2))
        def aim(t, vec=vec, size=size):
            d = vec(t)
            return (-math.acos(clamp(-d[2] / size(t), -1, 1)), 0, math.atan2(d[0], -d[1]))
        bake(f.arm[k], rot=aim, scale=lambda t, size=size: (1, 1, clamp(size(t) / .335, .8, 1.3)))

def light_lane(x, t0):
    """Soft amber pool of light on the floor along Y: thin transparent layers, each narrower than the last, give feathered edges.
    It rolls out from the middle of the door at t0; tiles and mats stay visible through it."""
    m = own("lanelight", (.30, .14, .03), .035, 2.0, .9, (1, .50, .12))
    for i in range(7):
        w, h = .70 - i * .085, 5.1 - i * .22
        o = flat(rrect(w, h, w * .49, 12), .0015, m, None, (x, 0, .052 + i * .003), 0)
        o.visible_shadow = False
        bake(o, scale=lambda t, i=i: (max(.001, smooth(t0 - .35, t0 + .10, t)), 1, max(.001, smooth(t0 - .35 + i * .03, t0 + .50 + i * .04, t))))

def stroller(f, x, y0, t0, dist, T):
    """Walk of a given length towards -Y that starts and stops gently."""
    s = lambda t: dist * smooth(t0, t0 + T, t)
    on = lambda t: smooth(t0, t0 + .25, t) * (1 - smooth(t0 + T - .3, t0 + T, t))
    bake(f.root, loc=lambda t: (x, y0 - s(t), .02 + .018 * abs(math.sin(s(t) * 5.2))))
    stride(f, lambda t: s(t) * 5.2, lambda t: .42 * on(t))

def door_parts(a0, psi, phis, level=False):
    """Same revolving door as door(), returning the post empty and the four wings.
    level=True puts all four detents on the upper tier, each ball in its own closed socket: no notch looks empty from above."""
    drum()
    H = empty((0, 0, 0), None, (0, 0, a0))
    if psi: bake(H, rot=lambda t: (0, 0, psi(t)))
    post(H)
    W = [wing(H, i, phis[i], not level) for i in range(4)]
    if level:
        g = empty((0, 0, ZA), H); g.scale = (S, S, S)
        for i in range(4):
            detent(W[i], 0, phis[i])
            c = i * math.pi / 2
            sector(.60, .99, c - AL - .01, c + AL + .01, 1.0, STEEL(), g, (0, 0, -.93), 10)
    return H, W

def stout_rail(w):
    """Thick oak top rail with brass inlay and end cap, plus a second push bar: makes the wing obvious from above."""
    box((.855, .105, .11), (.9075, 0, 1.69), WOOD(), w, .014)
    box((.46, .035, .012), (1.05, 0, 1.748), BRASS(), w, .004)
    box((.02, .12, .125), (1.326, 0, 1.69), BRASS(), w, .006)
    for x in (.84, 1.27): cyl(.014, .014, (x, .030, 1.748), DARK(), w, n=10)
    cyl(.026, .58, (.89, .085, 1.35), BRASS(), w, (0, math.pi / 2, 0), 18)
    for x in (-.24, .24):
        cyl(.015, .085, (.89 + x, .043, 1.35), BRASS(), w, (math.pi / 2, 0, 0), 12)
        ball(.030, (.89 + x * 1.2, .085, 1.35), BRASS(), w, n=14)

def brace(f, lean, slip, lead):
    """Legs of a figure that shoves with all its weight: front foot under the body, rear leg stretched far back.
    Leg length is solved so that both feet stay on the floor whatever the lean; slip(t) 0..1 lets the rear foot skid."""
    for o in list(f.root.children):
        if o.type != "MESH" or abs(o.location[0]) < .1: continue
        x0, hip = o.location[0], o.location[2] > .4
        rear = (x0 > 0) == (lead > 0)
        def ang(t, rear=rear): return .34 + .10 * slip(t) if rear else -.42 + .08 * slip(t)
        def reach(t, ang=ang):
            a, b = ang(t), lean(t)
            return (.5 * math.cos(b) - .05 * math.sin(a + b) - .045) / math.cos(a + b)
        if hip:
            bake(o, rot=lambda t, ang=ang: (ang(t), 0, 0), scale=lambda t, reach=reach: (1, 1, reach(t) / .43))
        else:
            bake(o, loc=lambda t, ang=ang, reach=reach, x0=x0: (x0, -.05 * math.cos(ang(t)) + reach(t) * math.sin(ang(t)), .5 - .05 * math.sin(ang(t)) - reach(t) * math.cos(ang(t))),
                 rot=lambda t, rear=rear: ((.30 if rear else 0) - lean(t), 0, 0))
