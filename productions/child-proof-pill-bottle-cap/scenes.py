"""Scenes of child-proof-pill-bottle-cap, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# FAILSAFE - child-resistant pill bottle cap
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
TOD = dict(coat=(.26, .54, .62), pants=(.10, .16, .26), hair=(.20, .09, .03), skin=(.84, .52, .36))
SKIN, TSKIN = (.78, .45, .30), (.84, .52, .36)
WHITE, INNER, RAMP, CUTC, TEAL = (.86, .85, .80), (.84, .62, .33), (.95, .80, .54), (.96, .62, .20), (.02, .22, .27)
RAD = math.pi / 180
PITCH = math.pi / 4                     # eight teeth, eight ramps, eight slots
RIDE, SINK = .14, .17                   # height of a ramp, depth of a slot
SPIN = 200 * RAD                        # speed of the slipping cap in the hook
CAM0, TGT0 = (-.35, -5.0, .75), (0, 0, -.15)
FACE0 = (.45, 3.15, -7.13)
OUT = [(.94, -.55), (1.0, -.52), (1.0, .60), (.96, .69), (.88, .72), (.001, .72)]
BOT = [(.95, -2.9), (1.02, -2.85), (1.02, -1.25), (.95, -1.05), (.74, -.94), (.64, -.90), (.64, -.04), (.62, 0), (.56, 0), (.54, -.04), (.54, -.92), (.88, -1.15), (.92, -2.75), (.001, -2.78)]


def V(c, r=.42):
    return mat("vinyl", c, r)

def WOOD(c=(.34, .17, .07)):
    return mat("wood", c, .5, scale=3)

def hop(u):
    """Height 0..1 of a tooth at phase u (in pitches): flat, climb, crest, sudden drop."""
    v = u % 1
    if v < .12: return 0.
    if v < .59: return (v - .12) / .47
    if v < .93: return 1.
    if v < .98: return 1 - (v - .93) / .05
    return 0.

def circle(r, n=48):
    return [(r * math.cos(6.28319 * i / n), r * math.sin(6.28319 * i / n)) for i in range(n)]

def annulus(r0, r1, z0, z1, m, parent=None):
    o = plate(circle(r1), circle(r0), z1 - z0, m, parent, (0, 0, (z0 + z1) / 2), .008)
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o

def sector(r0, r1, a0, a1, z0, z1, m, parent=None, n=10, bevel=.008):
    """Flat piece of a ring lying in XY between the angles a0 and a1."""
    b = [-a1 + (a1 - a0) * i / n for i in range(n + 1)]
    poly = [(r1 * math.cos(q), r1 * math.sin(q)) for q in b] + [(r0 * math.cos(q), r0 * math.sin(q)) for q in reversed(b)]
    return prism(poly, z1 - z0, m, parent, (0, 0, (z0 + z1) / 2), (math.pi / 2, 0, 0), bevel)

# --- the bottle and its two caps -------------------------------------------
def bottle(parent=None, pills=True):
    g = own("amberplastic", (.93, .43, .05), .80, .10, .12)
    lathe(BOT, g, parent, n=64)
    lathe([(1.03, -2.55), (1.036, -2.54), (1.036, -1.45), (1.03, -1.44)], mat("paint", (.82, .74, .58), .6), parent, n=64)
    lathe([(1.042, -1.76), (1.042, -1.60)], mat("paint", TEAL, .5), parent, n=64)
    n = 60
    tube([(.665 * math.cos(6.283 * 2.5 * i / n), .665 * math.sin(6.283 * 2.5 * i / n), -.72 + .60 * i / n) for i in range(n + 1)], .036, own("thread", (.97, .52, .10), 1., .08, .15), parent, 8)
    annulus(.60, .73, -.89, -.82, g, parent)
    if pills:
        rnd = random.Random(4)
        for i in range(14):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(.1, .62)
            ball(.13, (r * math.cos(a), r * math.sin(a), -1.32 + rnd.uniform(-.08, .08)), V((.88, .84, .72) if i % 2 else (.40, .66, .62)), parent, (1.5, .8, .8), (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), a), 14)

def cap_ribs(parent, angles):
    for k in angles:
        a = -math.pi / 2 + k * 2 * math.pi / 28; s = k % 7 == 0
        box((.10 if s else .05, .06, .95), (math.cos(a), math.sin(a), .02), V(TEAL if s else WHITE), parent, .015, (0, 0, a + math.pi / 2))

def solid_shell(parent):
    """Closed white outer cap: ribs, four petrol stripes, three moulded arrows on the roof."""
    lathe(OUT, V(WHITE), parent, n=72)
    cap_ribs(parent, range(28))
    for k in range(3):
        a = k * 120 * RAD
        sector(.60, .68, a, a + 70 * RAD, .715, .735, V(TEAL), parent, 12, .004)
        b = a + 76 * RAD
        prism([(-.12, -.09), (.12, -.09), (0, .11)], .02, V(TEAL), parent, (.64 * math.cos(b), .64 * math.sin(b), .725), (math.pi / 2, 0, b + math.pi), .004)

def drive(theta, z, gap):
    """Everything that turns with the outer cap: roof, vermilion teeth, amber leaf springs. gap: 0 riding, +RIDE on a crest, -SINK locked."""
    sp = empty(); bake(sp, loc=lambda t: (0, 0, z(t)), rot=lambda t: (0, 0, theta(t)))
    lathe([(.001, .64), (.90, .64), (.90, .712), (.001, .712)], V(WHITE), sp, n=64, sharp=True)
    annulus(.60, .83, .54, .645, SAFE(), sp)
    cyl(.15, .07, (0, 0, .61), V(WHITE), sp, n=28)
    tooth = [(-.075, 0), (.035, 0), (.075, .05), (.075, .33), (-.075, .33)]
    for k in range(8):
        a = -math.pi / 2 + k * PITCH
        prism(tooth, .20, SAFE(), sp, (.72 * math.cos(a), .72 * math.sin(a), .23), (0, 0, a + math.pi / 2), .010)
    for k in range(4):
        a = -math.pi / 2 + k * math.pi / 2; c, s = math.cos(a), math.sin(a)
        box((.10, .40, .02), (.70 * c, .70 * s, .716), V(TEAL), sp, .005, (0, 0, a + math.pi / 2))
        box((.10, .05, .09), (.925 * c, .925 * s, .678), V(TEAL), sp, .008, (0, 0, a + math.pi / 2))
        q = a + math.pi / 4
        e = empty((.38 * math.cos(q), .38 * math.sin(q), 0), sp, (0, 0, q + math.pi / 2))
        leaf = lambda zc, w: [(w * i / 3, 0, lerp(zc, .625, (i / 3) ** 2)) for i in range(-3, 4)]
        o = strap([leaf(.235, .27), leaf(.235 - RIDE, .25), leaf(.235 + SINK, .30)], .14, own("leafspring", (1., .60, .10), 1., .30, .3), e, .024)
        bake_keys(o, [lambda t: clamp(gap(t) / RIDE), lambda t: clamp(-gap(t) / SINK)])
        for x in (-.26, .26): ball(.030, (x, 0, .612), BRASS(), e, (1, 1, .7), n=12)
    return sp

def cut_wall(theta, z):
    """Skirt of the outer cap sliced open on the camera side. The cut stays, the ribs travel round it."""
    w = empty(); bake(w, loc=lambda t: (0, 0, z(t)))
    cutaway([(1.0, -.55), (1.0, .60), (.96, .69), (.90, .718)], V(WHITE), w, wall=.07, open_=150, rim=V(CUTC))
    sector(.895, .935, -165 * RAD, -15 * RAD, .65, .705, V(CUTC), w, 30, .004)
    r = empty(); bake(r, loc=lambda t: (0, 0, z(t)), rot=lambda t: (0, 0, theta(t)))
    for k in range(28):
        a = -math.pi / 2 + k * 2 * math.pi / 28; s = k % 7 == 0
        o = box((.10 if s else .05, .06, .95), (math.cos(a), math.sin(a), .02), V(TEAL if s else WHITE), r, .015, (0, 0, a + math.pi / 2))
        hid = lambda t, a=a: math.cos(a + theta(t) + math.pi / 2) > math.cos(78 * RAD)
        bake(o, scale=lambda t, hid=hid: (.001, .001, .001) if hid(t) else (1, 1, 1))
    return w

def inner_cap(theta, z):
    """Cream inner cap: threaded skirt, crown with eight slots open to the edge and a ramp beside each."""
    e = empty(); bake(e, loc=lambda t: (0, 0, z(t)), rot=lambda t: (0, 0, theta(t)))
    C, R, K = V(INNER), V(RAMP), V((.20, .11, .04), .7)
    lathe([(.80, -.60), (.84, -.57), (.84, .052), (.001, .052)], C, e, n=64, sharp=True)
    lathe([(.001, .04), (.56, .04), (.56, .22), (.001, .22)], C, e, n=48, sharp=True)
    lathe([(.001, .21), (.20, .21), (.20, .228), (.001, .228)], R, e, n=32)
    lathe([(.001, -.612), (.76, -.612), (.76, -.60)], K, e, n=40)
    hw = .17 * PITCH
    for k in range(8):
        a = -math.pi / 2 + k * PITCH
        sector(.55, .84, a + hw, a + PITCH - hw, .04, .22, C, e, 8, .010)
        sector(.555, .842, a - hw, a + hw, .046, .056, K, e, 4, 0)
        q = a + .525 * PITCH
        prism([(-.151, 0), (.151, 0), (.151, RIDE), (.107, RIDE)], .22, R, e, (.71 * math.cos(q), .71 * math.sin(q), .217), (0, 0, q + math.pi / 2), .006)
    for k in range(24):
        a = -math.pi / 2 + k * 15 * RAD; s = k % 6 == 0
        box((.10 if s else .035, .035, .54), (.842 * math.cos(a), .842 * math.sin(a), -.29), V(TEAL) if s else R, e, .01, (0, 0, a + math.pi / 2))
    return e

# --- hands ------------------------------------------------------------------
def small_hand(parent):
    """Toddler's hand coming from the left, fingertips at the origin."""
    K, N, C = V(TSKIN), V((.95, .68, .54), .3), V(TOD["coat"], .5)
    for i in range(3):
        z = (i - 1) * .225
        tube([(-.78, -.08, z * .75), (-.46, -.20, z), (-.18, -.13, z), (0, -.02, z)], .102, K, parent)
        ball(.104, (0, -.02, z), K, parent, n=20)
        ball(.055, (-.02, -.10, z + .01), N, parent, (1.1, .45, .9), n=14)
    ball(.37, (-.98, -.04, -.02), K, parent, (1.05, .62, 1.0))
    tube([(-.95, -.12, -.24), (-.62, -.20, -.50), (-.30, -.10, -.52)], .11, K, parent)
    ball(.112, (-.30, -.10, -.52), K, parent, n=18)
    tube([(-1.15, 0, -.05), (-1.62, .06, -.16)], .20, K, parent)
    tube([(-1.50, .05, -.13), (-1.66, .07, -.17)], .33, V((.85, .80, .66), .5), parent)
    tube([(-1.62, .06, -.16), (-2.4, .25, -.42), (-3.3, .7, -.9)], .30, C, parent)

def press_hand(parent, long=False):
    """Adult's flat palm; the origin is the point of contact on the roof of the cap."""
    K, N, C = V(SKIN), V((.92, .62, .46), .3), V(HERO["coat"], .5)
    ball(.52, (.05, 0, .25), K, parent, (1.22, 1.0, .48))
    for y in (-.36, -.12, .12, .36):
        tube([(-.25, y * .9, .22), (-.70, y, .15), (-1.0, y, .12), (-1.145, y, -.06), (-1.15, y, -.24)], .112, K, parent)
        ball(.114, (-1.15, y, -.24), K, parent, n=18); ball(.055, (-1.235, y, -.22), N, parent, (.45, 1, 1.3), n=12)
    tube([(.30, -.34, .24), (-.02, -.68, .14), (-.30, -.82, .125)], .118, K, parent); ball(.12, (-.30, -.82, .125), K, parent, n=18)
    tube([(.45, .05, .28), (.98, .28, .42)], .24, K, parent)
    tube([(.86, .22, .39), (1.04, .31, .44)], .35, V((.8, .75, .65), .5), parent)
    tube([(1.0, .29, .43), (1.45, 1.5, .35), (1.5, 4.0, -.75)] if long else [(1.0, .29, .43), (1.7, .7, 1.2), (2.3, 1.2, 3.6)], .31, C, parent)

# --- macro settings ----------------------------------------------------------
def jar(x, y, z, s, col, lid=None):
    lathe([(.30, 0), (.36, .04), (.36, .62), (.26, .74), (.24, .80)], own("jar" + str(col), col, 1., .03, .15), None, (x, y, z), scale=(s, s, s), n=28)
    lathe([(.27, .78), (.29, .80), (.29, .94), (.25, .98)], lid or BRASS(), None, (x, y, z), scale=(s, s, s), n=28)
    lathe([(.366, .18), (.366, .48)], mat("paint", (.80, .70, .52), .6), None, (x, y, z), scale=(s, s, s), n=28)

def window(x, y, z, w, h, col, frame, e=1.2):
    box((w, .03, h), (x, y, z), mat("emit", col, emit=e), None, 0)
    for sg in (-1, 1):
        box((.09 * w, .12, h * 1.12), (x + sg * w * .52, y - .04, z), frame, None, .01)
        box((w * 1.13, .12, .08 * h), (x, y - .04, z + sg * h * .52), frame, None, .01)
    box((.04 * w, .08, h), (x, y - .03, z), frame, None, .005); box((w, .08, .035 * h), (x, y - .03, z + h * .08), frame, None, .005)

def clicks(theta, on):
    """Little amber dashes that pop beside the cap at each notch."""
    m = mat("emit", (1, .66, .22), emit=3.)
    for sg in (-1, 1):
        for j in range(3):
            q = sg * (.25 + .5 * j)
            o = box((.034, .02, .17), (sg * .70 + .26 * math.sin(q), -.80, .84 + .26 * math.cos(q)), m, None, .008, (0, q, 0)); o.visible_shadow = False
            bake(o, scale=lambda t: (lambda e: (e, e, e))(max(.001, on(t) * clamp(1.15 - 2.3 * ((theta(t) / PITCH) % 1)))))

def stroke(tau):
    """Angle and lift of the small hand: drag the cap round, let go, come back."""
    p = (tau / .5) % 1
    a = -42 + 100 * p if p < .52 else lerp(10, -42, smooth(.52, 1, p))
    return a * RAD, .28 * math.sin(math.pi * clamp((p - .52) / .48))

def hook_set(theta, hand, face, wide, blinks, on):
    """Setting shared by the first and the last shot. Returns the empty holding the closed outer cap."""
    world((.02, .09, .12), .9, (.06, .22, .28))
    stage((.22, .11, .05), (.04, .21, .25), 7., -7.4, "wood", 34, 26)
    box((9, 4.2, .25), (0, -.8, -3.03), WOOD(), None, .04)
    for i, (x, z, r) in enumerate(((-2.1, 2.6, .20), (-1.5, .6, .13), (-2.3, -.6, .16), (2.7, 2.9, .15), (-.9, 3.1, .10))):
        ball(r, (x, 6.2, z), mat("emit", (1, .58, .22), emit=2.2), n=16)
    bottle()
    sp = empty(); bake(sp, loc=lambda t: (0, 0, RIDE * hop(theta(t) / PITCH)), rot=lambda t: (0, 0, theta(t)))
    sub = empty((0, 0, 0), sp); solid_shell(sub)
    piv = empty(); bake(piv, rot=lambda t: (0, 0, hand(t)[0]))
    h = empty((0, -1.15, -.02), piv); bake(h, loc=lambda t: (-hand(t)[2], -1.15 - hand(t)[1], -.02)); small_hand(h)
    p = empty(FACE0); p.scale = (6.5, 6.5, 6.5); bake(p, loc=face)
    f = person((0, 0, 0), parent=p, **TOD); f.arm["L"].scale = (.001, .001, .001)
    f.blink(blinks, wide); f.brow(lambda t: (.02 * (wide(t) - 1) * 6, -.10))
    bake(f.head, rot=lambda t: (.04 + .015 * math.sin(2.2 * t), .05 * math.sin(1.5 * t), 0))
    clicks(theta, on)
    area((-2.8, -4, 2.6), (0, 0, .1), 235, (1, .90, .78), 1.6); area((3.0, -3.4, .6), (0, 0, 0), 115, (.50, .76, 1), 1.8)
    area((2.7, .9, 1.4), (0, 0, .1), 150, (1, .55, .20), .8); area((-2.7, .9, 1.2), (0, 0, .1), 120, (1, .60, .25), .8)
    area((-4, 2, 5), (-1, 7, 1), 520, (.42, .82, 1), 3); area((-1.6, -2.2, 3.6), (.4, 1.6, 1.3), 90, (1, .86, .72), 1.2)
    dust((0, -1.2, .6), (1.3, .6, 1.2), 24, 3, (1, .8, .55), .007)
    return sub

def shot_hook(D, E):
    g = E["spin"]
    tau = lambda t: t + .40 * max(0, t - g)
    theta = lambda t: SPIN * tau(t)
    hand = lambda t: (*stroke(tau(t)), 0)
    lean = lambda t: smooth(0, 1.3, t)
    face = lambda t: (FACE0[0] - .22 * lean(t) + .10 * math.sin(1.4 * t), FACE0[1], FACE0[2] + .16 * lean(t))
    hook_set(theta, hand, face, lambda t: 1 + .16 * smooth(g, g + .25, t), [1.75, 3.0], lambda t: 1.)
    l = point((0, -2.0, 1.6), 0, (1, .72, .40), .2); bake_energy(l, lambda t: 8 + 22 * smooth(g - .1, g + .3, t))
    k = lambda t: smooth(.1, 1.6, t); q = lambda t: smooth(1.5, D + .3, t)
    camera(lambda t: vlerp(vlerp(CAM0, (.10, -4.65, .95), k(t)), (.95, -5.75, 1.50), q(t)), lambda t: vlerp(vlerp(TGT0, (.02, 0, -.08), k(t)), (.05, 0, .06), q(t)), 45, 1.3, lambda t: (0, -.85, .2), shake=.004)

def shot_slip(D, E):
    world((.16, .10, .06), .8, (.34, .24, .14))
    stage((.42, .22, .09), (.46, .28, .14), 4., -2.9, "wood", 18, 14)
    cols = [(.28, .14, .04), (.05, .30, .32), (.70, .58, .36), (.12, .22, .14)]
    for j, z in enumerate((-1.75, -.25, 1.25)):
        box((9, .9, .10), (0, 3.45, z), WOOD((.24, .11, .045)), None, .02)
        for i in range(8): jar(-3.1 + i * .88 + .2 * (j % 2), 3.4, z + .05, .95 + .12 * ((i * 3 + j) % 3), cols[(i + j) % 4])
    for x in (-3.7, 0, 3.7): box((.12, .92, 6), (x, 3.46, 0), WOOD((.20, .09, .035)), None, .02)
    u = lambda t: .12 + (t - E["ride"]) * .83 / (E["tick"] - E["ride"])     # climb on "ride", drop on "tick"
    theta = lambda t: PITCH * u(t); gap = lambda t: RIDE * hop(u(t))
    bottle(); inner_cap(lambda t: 0., lambda t: .004 * math.sin(40 * t) * hop(u(t))); drive(theta, gap, gap); cut_wall(theta, gap)
    pan = empty(); o0 = E["open"]; k0 = lambda t: smooth(o0 - .42, o0 + .36, t)
    sector(.93, 1.0, -165 * RAD, -15 * RAD, -.55, .63, V(WHITE), pan, 30)
    for i in range(-5, 6):
        a = -math.pi / 2 + i * 2 * math.pi / 28; box((.10 if i == 0 else .05, .06, .95), (math.cos(a), math.sin(a), .02), V(TEAL if i == 0 else WHITE), pan, .015, (0, 0, a + math.pi / 2))
    bake(pan, loc=lambda t: (2.9 * k0(t) ** 2, -.9 * k0(t), -.25 * k0(t)), rot=lambda t: (0, 0, .7 * k0(t)), scale=lambda t: (1, 1, 1) if t < o0 + .40 else (.001, .001, .001))
    for x, y, r in ((-1.75, -1.2, .3), (1.8, -.9, 1.1), (1.45, -1.6, -.5)): ball(.16, (x, y, -2.78), V((.88, .84, .72)), None, (1.6, .8, .8), (0, 0, r), 16)
    three_lights((0, 0, .1), 1.7, 1.3); area((0, -3.6, .5), (0, -.5, .25), 55, (1, .92, .80), .8); area((0, 1.0, 5), (0, 4, 0), 330, (1, .74, .44), 3)
    l = point((0, -1.7, .55), 0, (1, .80, .55), .1); tk = E["tick"]; bake_energy(l, lambda t: 7 + 5 * smooth(1.3, 1.8, t) + 22 * math.exp(-8 * abs(t - tk)))
    dust((0, -1, .5), (1.3, .7, 1.1), 22, 5, (1, .8, .5), .006)
    k = lambda t: smooth(0, 1.9, t); q = lambda t: smooth(1.8, D + .4, t)
    camera(lambda t: vlerp(vlerp((-1.55, -4.75, 2.05), (-.25, -4.15, 1.50), k(t)), (.95, -3.75, 1.25), q(t)), lambda t: vlerp(vlerp((0, 0, -.12), (0, -.2, .02), k(t)), (.05, -.3, .08), q(t)), 45, 1.4, lambda t: (0, -.72, .3), shake=.004, kick=lambda t: .010 * math.exp(-14 * (t - tk)) if t >= tk else 0.)

def shot_push(D, E):
    world((.34, .26, .17), .6, (.55, .46, .34))
    stage((.46, .28, .13), (.60, .44, .25), 7., -4.7, "wood", 26, 20)
    box((9, 4.2, .25), (0, -.8, -3.03), WOOD((.44, .24, .10)), None, .04)
    window(-2.6, 6.8, 2.0, 2.3, 3.0, (.45, .70, .95), V((.85, .78, .62)), 1.2)
    box((4.2, .8, .12), (3.6, 6.4, 1.4), WOOD(), None, .02)
    for i in range(5): jar(1.9 + i * .85, 6.35, 1.46, 1.05, [(.05, .30, .32), (.70, .58, .36), (.28, .14, .04)][i % 3])
    p, s, st = E["press"], E["squash"], E["seat"]
    # the springs hold the caps apart; the palm takes up a little, then the springs give, then the teeth drop home
    gap = lambda t: RIDE - .03 * smooth(p, p + .25, t) - .15 * smooth(s - .28, s + .38, t) - .13 * smooth(st - .42, st, t) + abs(ring(t - st, .03, 4, 6))
    theta = lambda t: -3 * RAD * (1 - smooth(-.1, .55, t)) + 1.7 * RAD * smooth(st + .55, st + .85, t)
    bottle(); inner_push(lambda t: .4 * RAD * smooth(st + .7, st + .95, t), lambda t: -abs(ring(t - st, .018, 5, 7))); drive_push(theta, gap); cut_wall(theta, gap)
    h = empty(); bake(h, loc=lambda t: (0, .02, .725 + gap(t) + .55 * (1 - smooth(p - .35, p + .06, t))), rot=lambda t: (.02 * math.sin(3 * t), .05 * (1 - smooth(s, st, t)), theta(t) * .5)); press_hand(h, True)
    a = empty((.5, 4.2, -4.6)); a.scale = (5, 5, 5); f = person((0, 0, 0), parent=a, **HERO); f.arm["R"].scale = (.001, .001, .001)
    bake(a, loc=lambda t: (.5, 4.2, -4.6 - .22 * smooth(s, st, t))); bake(f.head, rot=lambda t: (.10 + .10 * smooth(s, st, t), 0, .10)); f.blink([.55, 2.45]); f.brow(lambda t: (-.012 * smooth(s, st, t), -.18 * smooth(s, st, t)))
    three_lights((0, 0, .1), 1.1, 1.3); area((0, -3.4, .3), (0, -.5, .3), 36, (1, .93, .82), .8); area((-3, 2, 5), (0, 7, 1), 420, (1, .86, .62), 3); area((-2.5, 0, 3.8), (.6, 3.2, 1.6), 140, (1, .88, .72), 1.5)
    l = point((0, -1.75, .40), 0, (1, .76, .46), .1); bake_energy(l, lambda t: 7 + 4 * smooth(s - .2, s + .3, t) + (18 * math.exp(-3.0 * (t - st)) + 3 if t >= st else 0))
    m = mat("emit", (1, .70, .28), emit=2.6)                                 # small bump marks when the teeth seat
    for sg in (-1, 1):
        for j in range(3):
            b = box((.13, .02, .026), (sg * (.98 + .03 * j), -.72, .02 + .13 * j), m, None, .006, (0, -sg * (.0 + .3 * j), 0)); b.visible_shadow = False
            bake(b, scale=lambda t: (lambda e: (e, e, e))(max(.001, smooth(st, st + .07, t) * (1 - smooth(st + .22, st + .45, t)))))
    k = lambda t: smooth(0, st + .5, t); q = lambda t: smooth(st, D + .4, t)
    camera(lambda t: vlerp(vlerp((1.05, -3.85, .74), (.22, -3.35, .52), k(t)), (-.12, -3.55, .60), q(t)), lambda t: vlerp((.03, -.1, .22), (.0, -.3, .12), k(t)), 45, 2.0, lambda t: (0, -.78, .3), shake=.004, kick=lambda t: .022 * math.exp(-9 * (t - st)) if t >= st else 0.)

def shot_turn(D, E):
    world((.30, .42, .52), .9, (.45, .62, .80))
    stage((.52, .34, .18), (.42, .58, .64), 6., -2.9, "wood", 24, 18)
    window(.3, 5.8, 1.9, 4.2, 4.6, (.34, .62, .95), V((.86, .82, .72)), 1.25)
    for x, z, s in ((-.9, 2.7, .42), (-.4, 2.8, .52), (.1, 2.66, .38), (1.5, 1.5, .34), (1.9, 1.56, .42)): ball(s, (x, 5.72, z), mat("emit", (.90, .94, 1), emit=1.3), None, (1.3, .08, .6), n=18)
    for sg in (-1, 1): [box((.26, .16, 6.4), (.3 + sg * (2.35 + j * .24), 5.45 - .06 * (j % 2), 1.6), mat("paint", (.80, .58, .26), .8), None, .06) for j in range(4)]
    for i, x in enumerate((-2.5, -1.75, 1.9, 2.7)): jar(x, 4.6, -2.9, 1.7 + .3 * (i % 2), [(.05, .30, .32), (.70, .58, .36)][i % 2])
    b, li = E["together"], E["lift"]
    turn = lambda t: 12 * smooth(-.2, b, t) + 34 * smooth(b - .1, li, t) + 36 * smooth(li - .45, li + .55, t)
    theta = lambda t: (-42 + turn(t)) * RAD
    climb = lambda t: .0075 * turn(t) + 1.05 * smooth(li, li + .80, t) + .04 * math.sin(3 * t) * smooth(li + .6, D, t)
    zz = lambda t: climb(t) - SINK
    bottle(); inner_cap(theta, climb); drive(lambda t: theta(t) + 1.7 * RAD, zz, lambda t: -SINK); cut_wall(theta, zz)
    h = empty(); bake(h, loc=lambda t: (0, .02, .725 + zz(t) - .012 * math.sin(9 * t) * (1 - smooth(b, li, t))), rot=lambda t: (0, 0, theta(t) + 24 * RAD)); press_hand(h)
    three_lights((0, 0, .3), 2.3, 1.4); area((0, -4.4, .6), (0, -.3, .3), 90, (1, .93, .82), 1.); area((-3, 1, 5), (0, 6, 0), 420, (.80, .92, 1), 3)
    l = point((.2, -1.0, .55), 0, (1, .62, .24), .15); bake_energy(l, lambda t: 5 + 48 * smooth(li, li + .7, t)); r = point((0, 0, -.45), 0, (1, .66, .28), .2); bake_energy(r, lambda t: 20 * smooth(li, li + .6, t))
    dust((0, -.6, .3), (1.1, .5, 1.0), 26, 8, (1, .82, .5), .009, .16)
    k = lambda t: smooth(0, D + .2, t)
    camera(lambda t: vlerp((-1.9, -5.3, 1.55), (.85, -6.2, 1.75), k(t)), lambda t: vlerp((0, 0, .02), (0, 0, .42), k(t)), 45, 1.6, lambda t: (0, -.7, .2 + .5 * climb(t)), shake=.004)

# --- the ward ------------------------------------------------------------------
ROWS = (.3, 1.55, 2.8, 4.05)
BLANKETS = [(.18, .42, .46), (.82, .58, .20), (.36, .50, .30), (.30, .38, .60)]
HAIRS = [(.12, .05, .02), (.45, .24, .07), (.04, .025, .02), (.62, .40, .14)]
SKINS = [(.80, .48, .32), (.46, .24, .13), (.86, .58, .42), (.62, .36, .20)]

def bed(i):
    """Small iron bed with its head at the side wall and a sleeping child. Returns (bed root, child empty)."""
    sg = -1 if i % 2 == 0 else 1; root = empty((sg * 2.10, ROWS[i // 2], 0), None, (0, 0, 0 if sg > 0 else math.pi))
    I, S, B = mat("paint", (.80, .78, .68), .4), V((.86, .84, .78), .7), V(BLANKETS[(i * 3 + i // 2) % 4], .8)
    box((1.0, .54, .06), (-.55, 0, .28), I, root); box((.98, .54, .12), (-.55, 0, .37), S, root, .04)
    box((.64, .61, .13), (-.72, 0, .395), B, root, .05); box((.10, .62, .135), (-.41, 0, .398), S, root, .04); box((.30, .44, .11), (-.22, 0, .47), S, root, .05)
    for x, h in ((-.03, .86), (-1.07, .62)):
        tube([(x, -.28, 0), (x, -.28, h), (x, .28, h), (x, .28, 0)], .022, I, root, 10); tube([(x, -.28, h - .2), (x, .28, h - .2)], .014, I, root, 8)
    kid = empty((0, 0, 0), root); K = V(SKINS[i % 4]); c = (-.25, 0, .645)
    ball(.19, c, K, kid, n=22); ball(.20, (c[0] + .045, 0, c[2] + .008), V(HAIRS[(i + i // 4) % 4], .5), kid, n=22)
    for s in (-1, 1): capsule(.012, .012, .045, (c[0] - .108, s * .076 + .022, c[2] + .142), V((.02, .012, .012)), kid, (math.pi / 2, 0, 0), 8)
    ball(.022, (c[0] - .155, 0, c[2] + .112), K, kid, n=10); ball(.2, (-.68, 0, .455), B, kid, (1.6, 1.05, .62), n=20)
    return root, kid

def ward():
    """The children's ward seen through its missing front wall."""
    W, G, T, F = mat("paint", (.80, .68, .47), .7), mat("paint", (.24, .46, .42), .5), WOOD((.30, .15, .06)), mat("paint", (.56, .43, .27), .5)
    box((4.8, 7.3, .1), (0, 2.25, -.05), F, None, 0)
    for i in range(7): box((.015, 7.3, .006), (-1.8 + i * .6, 2.25, .002), T, None, 0)
    for i in range(12): box((4.6, .015, .006), (0, -1.2 + i * .6, .002), T, None, 0)
    for sg in (-1, 1):
        box((.2, 7.3, 2.75), (sg * 2.3, 2.25, 1.37), W, None, 0); box((.05, 7.3, .95), (sg * 2.18, 2.25, .48), G, None, 0); box((.08, 7.3, .06), (sg * 2.17, 2.25, .97), T, None, .01)
        window(sg * 1.35, 5.76, 1.70, .85, 1.15, (.32, .44, .72), T, 1.1); box((1.4, .05, .95), (sg * 1.45, 5.78, .48), G, None, 0)
        for y in ROWS: box((.03, .26, .34), (sg * 2.185, y, 1.42), T, None, .008); box((.035, .20, .26), (sg * 2.18, y, 1.41), mat("paint", (.86, .82, .70), .7), None, 0)
    box((4.8, .2, 2.75), (0, 5.9, 1.37), W, None, 0); box((4.8, 7.3, .1), (0, 2.25, 2.78), mat("paint", (.70, .62, .47), .7), None, 0)
    box((.86, .08, 1.85), (0, 5.78, .92), T, None, .02); box((.62, .04, .55), (0, 5.73, 1.35), mat("emit", (1, .74, .40), emit=1.3), None, 0); ball(.04, (.32, 5.70, .85), BRASS(), n=12)
    for y in (.6, 2.6, 4.6):
        cyl(.010, .5, (0, y, 2.5), DARK(), n=8); lathe([(.05, .14), (.09, .12), (.24, 0), (.22, 0)], mat("paint", TEAL, .4), None, (0, y, 2.14), n=28); ball(.075, (0, y, 2.14), mat("emit", (1, .78, .45), emit=5), n=14); point((0, y, 1.98), 15, (1, .74, .42), .1)
    return [bed(i) for i in range(8)]

def ward_lights(e=1.):
    area((0, .9, 2.65), (0, .9, 0), 75 * e, (1, .84, .62), 1.8); area((0, 3.9, 2.65), (0, 3.9, 0), 95 * e, (1, .84, .62), 1.8)
    area((-2.2, -4.4, 3.1), (0, .8, .8), 400 * e, (1, .86, .68), 2.); area((2.5, -3.8, 1.7), (0, 1., .8), 190 * e, (.60, .78, 1), 2.)

def walk(f, pos, yaw, go, rate=2.1, swing=True):
    """Toy walk: legs, feet, arms and a small bob while go(t) > 0."""
    s = lambda t: math.sin(6.2832 * rate * t) * go(t)
    bake(f.root, loc=lambda t: (lambda p: (p[0], p[1], p[2] + .035 * abs(s(t))))(pos(t)), rot=lambda t: (0, .05 * s(t), yaw(t)))
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            x, y, z = tuple(o.location); sg = 1 if x > 0 else -1
            if z > .4: bake(o, rot=lambda t, sg=sg: (.55 * sg * s(t), 0, 0))
            else: bake(o, loc=lambda t, x=x, y=y, z=z, sg=sg: (x, y + .23 * sg * s(t), z + .03 * abs(s(t))))
    if swing: f.arms(lambda t: {"L": (.6 * s(t), .18), "R": (-.6 * s(t), .18)})

def mini(loc, s, cap=WHITE, body=None):
    """Whole bottle at figure scale, standing on loc. Returns (root, cap empty)."""
    r = empty(loc); r.scale = (s, s, s); q = empty((0, 0, 2.9), r)
    lathe(BOT, body or own("amberplastic", (.93, .43, .05), .80, .10, .12), q, n=32); lathe([(1.03, -2.5), (1.05, -2.49), (1.05, -1.5), (1.03, -1.49)], mat("paint", (.82, .74, .58), .6), q, n=32)
    lathe([(1.06, -1.85), (1.06, -1.65)], mat("paint", TEAL, .5), q, n=32)
    c = empty((0, 0, 0), q); lathe(OUT, V(cap), c, n=32)
    for k in range(14): a = k * 6.2832 / 14; box((.11, .10, .95), (math.cos(a), math.sin(a), .02), V(TEAL if k % 7 == 0 else cap), c, .02, (0, 0, a + math.pi / 2))
    return r, c

def house(x, y, s, col, on, i):
    r = empty((x, y, 0), None, (0, 0, .12 * (-1) ** i)); r.scale = (s, s, s)
    box((1, .9, .9), (0, 0, .45), mat("paint", col, .7), r, .02); prism([(-.62, 0), (.62, 0), (0, .55)], 1.06, mat("wood", (.10, .14, .18), .7, scale=4), r, (0, 0, .9)); box((.14, .14, .4), (.3, .1, 1.25), mat("concrete", (.36, .22, .15), .8), r)
    box((.2, .04, .42), (0, -.46, .21), WOOD(), r)
    for sg in (-1, 1):
        box((.24, .03, .26), (sg * .3, -.455, .56), V((.05, .08, .12)), r, .005); w = box((.20, .03, .22), (sg * .3, -.468, .56), mat("emit", (1, .66, .26), emit=3.), r, 0)
        bake(w, scale=lambda t, sg=sg: (lambda e: (e, 1, e))(max(.001, smooth(on + i * .07, on + .12 + i * .07 + .05 * sg, t))))

def shot_story(D, E):
    world((.62, .32, .18), .9, (.10, .20, .42)); beds = ward(); ward_lights(1.05)
    box((50, 44, .1), (0, 12, -.16), mat("concrete", (.17, .24, .15), .9), None, 0); box((50, 2.4, .04), (0, -3.6, -.09), mat("concrete", (.16, .17, .19), .9), None, 0); box((1.3, 1.1, .08), (0, -1.95, -.07), mat("concrete", (.45, .40, .33), .9), None, .02)
    C, R = mat("paint", (.82, .74, .58), .6), mat("concrete", (.42, .27, .18), .85, scale=5)
    for sg in (-1, 1): box((.32, .32, 2.95), (sg * 2.45, -1.45, 1.42), C, None, .03); box((.42, .42, .16), (sg * 2.45, -1.45, .04), C, None, .03)
    box((5.4, .36, .34), (0, -1.45, 2.95), C, None, .03); prism([(-2.75, 0), (2.75, 0), (0, 1.6)], .12, R, None, (0, -1.42, 3.1)); prism([(-3.0, 0), (0, 1.78), (3.0, 0), (3.0, .16), (0, 1.96), (-3.0, .16)], 7.7, mat("wood", (.10, .16, .20), .7, scale=4), None, (0, 2.2, 3.08))
    disc(.44, .06, C, None, (0, -1.52, 3.78)); disc(.37, .08, mat("paint", TEAL, .5), None, (0, -1.54, 3.78)); [box(s, (0, -1.60, 3.78), V(WHITE), None, .01) for s in ((.46, .05, .15), (.15, .05, .46))]
    for i, (x, y, s, c) in enumerate(((-1.75, -5.0, .85, (.60, .48, .30)), (1.80, -4.9, .80, (.26, .42, .46)), (-3.9, 2.4, 1.9, (.66, .52, .28)), (4.0, 3.0, 2.0, (.36, .46, .34)), (-4.6, 7.5, 2.4, (.40, .46, .52)), (4.8, 8.0, 2.5, (.62, .50, .34)))): house(x, y, s, c, E["town"], i)
    for x, y in ((-1.05, -2.6), (1.15, -2.7)):
        cyl(.025, 1.5, (x, y, .66), DARK(), n=10); ball(.09, (x, y, 1.45), mat("emit", (1, .72, .36), emit=5), n=14); lathe([(.12, 0), (.02, .1)], DARK(), None, (x, y, 1.5), n=14); point((x, y - .12, 1.4), 10, (1, .64, .30), .08)
    for x, y in ((-3.1, -.8), (3.1, -.9), (-1.15, -5.7), (1.2, -5.8)): cyl(.05, .3, (x, y, .05), WOOD(), n=10); lathe([(.34, 0), (.20, .35), (.24, .35), (.12, .68), (.15, .68), (.001, 1.1)], V((.08, .24, .16), .8), None, (x, y, .16), n=18)
    box((.72, .46, .05), (.62, -.72, .50), WOOD(), None, .015); [box((.05, .05, .48), (.62 + a * .31, -.72 + b * .18, .24), WOOD(), None, .008) for a in (-1, 1) for b in (-1, 1)]; box((.62, .36, .03), (.62, -.72, .16), WOOD(), None, .01)
    mini((.40, -.76, .525), .075, (.10, .13, .14)); mini((.56, -.63, .525), .062, (.10, .13, .14)); mini((.60, -.82, .525), .055, (.10, .13, .14))
    lathe([(.09, 0), (.10, .02), (.10, .20), (.04, .28), (.04, .31)], V((.80, .76, .62)), None, (.75, -.66, .525), n=24); cyl(.05, .05, (.75, -.66, .855), V(TEAL), n=18); tube([(.80, -.68, .80), (.89, -.70, .76), (.85, -.69, .64)], .014, V((.80, .76, .62)), None, 8)
    cyl(.075, .20, (.88, -.84, .625), mat("paint", (.72, .52, .12), .4), n=24); cyl(.05, .03, (.88, -.84, .74), STEEL(), n=18)
    for i, (root, kid) in enumerate(beds): bake(kid, scale=lambda t, i=i: (1, 1, 1 + .035 * math.sin(2.6 * t + i)))
    kd = E["kids"]; n = person((0, 3, 0), (.52, .72, .80), hair=(.30, .14, .05), style="bun", shirt=(.86, .84, .78)); lathe([(.17, 0), (.20, .13), (.001, .14)], V((.88, .87, .82)), n.head, (0, -.04, .50), (-.12, 0, 0), (1, .7, 1), 24)
    go = lambda t: 1 - smooth(kd - .35, kd - .05, t); at = lambda t: smooth(kd - .25, kd + .15, t)
    walk(n, lambda t: vlerp((.12, 3.3, 0), (-.52, .42, 0), clamp(t / (kd - .1)) * .75 + .25 * smooth(kd - 1.4, kd - .1, t)), lambda t: -1.45 * at(t) + .12 * math.sin(2 * t) * go(t), go, 1.9, False)
    sw = lambda t: math.sin(6.2832 * 1.9 * t) * go(t); n.arms(lambda t: {"L": (.5 * sw(t) - 1.05 * at(t) - .12 * math.sin(8 * t) * at(t), .15), "R": (-.5 * sw(t) - 1.05 * at(t) + .12 * math.sin(8 * t) * at(t), .15)}); bake(n.head, rot=lambda t: (.22 * at(t), 0, .55 * math.sin(2.1 * t) * go(t))); n.blink([1.2, 2.7, 4.1])
    area((-6, -9, 6), (0, -1, 2.2), 900, (1, .66, .42), 3); area((7, -6, 6), (0, 0, 3), 520, (.45, .60, 1), 3)
    k = lambda t: smooth(-.5, D + .3, t)
    camera(lambda t: vlerp((.25, -11.4, 3.0), (.10, -3.75, 1.65), k(t)), lambda t: vlerp((0, .2, 1.30), (-.08, .8, .62), k(t)), 45, 3.2, lambda t: (0, .6, .8), shake=.005)

def pitch_for(rel, L=.36):
    """Arm pitch that puts the hand rel above the shoulder, in front of the body."""
    return -(math.pi / 2 + math.asin(clamp(rel / L, -.98, .98)))

def shot_doctor(D, E):
    world((.34, .28, .20), .8, (.40, .42, .46)); ward(); ward_lights(1.15); tc = E["cap"]; go = lambda t: 1 - smooth(.90, 1.12, t)
    box((1.12, .52, .05), (0, .25, .495), WOOD((.42, .20, .08)), None, .015); box((1.02, .42, .12), (0, .25, .41), WOOD((.32, .15, .06)), None, .01)
    for x in (-.46, .46): [box((.07, .07, .36), (x, y, .18), WOOD((.32, .15, .06)), None, .01) for y in (.06, .44)]
    for x in (-.25, .25): box((.40, .02, .085), (x, .03, .41), WOOD((.46, .24, .10)), None, .008); ball(.018, (x, .012, .41), BRASS(), n=12)
    box((.24, .30, .012), (-.32, .24, .527), mat("paint", (.86, .82, .70), .7), None, 0, (0, 0, .2)); box((.20, .15, .045), (.40, .16, .543), mat("paint", (.16, .32, .36), .6), None, .008, (0, 0, -.2)); box((.18, .14, .035), (.40, .16, .583), mat("paint", (.74, .54, .18), .6), None, .008, (0, 0, .1))
    d = person((0, 2.4, 0), (.86, .86, .82), hair=(.42, .40, .38), pants=(.10, .12, .16), shirt=(.30, .48, .56)); tube([(-.13, -.10, .50), (-.12, -.215, .36), (0, -.235, .22), (.12, -.215, .36), (.13, -.10, .50)], .013, DARK(), d.body, 8); disc(.032, .02, STEEL(), d.body, (0, -.245, .21))
    walk(d, lambda t: (0, lerp(2.35, .74, clamp(t / 1.05) * .6 + .4 * smooth(.2, 1.1, t)), 0), lambda t: 0., go, 2.2, False)
    up = lambda t: smooth(1.38, 1.62, t) * (1 - smooth(tc - .20, tc, t) ** 1.6)
    pr = lambda t: smooth(1.68, 1.84, t) * (1 - smooth(2.22, 2.38, t)); base = lambda t: .52 + .15 * up(t)
    b, c = mini((.10, .43, .52), .085); bake(b, loc=lambda t: (.10, .43 - .02 * up(t), base(t))); bake(c, loc=lambda t: (0, 0, .12 - .42 * pr(t)), rot=lambda t: (0, 0, 1.9 * smooth(1.86, 2.22, t)))
    s = lambda t: math.sin(6.2832 * 2.2 * t) * go(t); r = lambda t: smooth(.98, 1.34, t); off = lambda t: smooth(tc + .10, tc + .45, t)
    bake(d.arm["R"], rot=lambda t: (lerp(-.6 * s(t), pitch_for(base(t) + .355 - .034 * pr(t) - .9) + .25 * off(t), r(t)), -.12 * (1 - r(t)), (-.41 + .30 * off(t)) * r(t)))
    bake(d.arm["L"], rot=lambda t: (lerp(.6 * s(t), pitch_for(base(t) + .14 - .9), r(t)), .12 * (1 - r(t)), .62 * r(t)))
    bake(d.head, rot=lambda t: (.20 * r(t) * (1 - off(t)) + .03 * math.sin(6 * t) * go(t), 0, .10 * math.sin(2 * t))); d.blink([.6, 1.5, 2.95]); d.brow(lambda t: (.02 * off(t), 0))
    for i, (x, y, yaw, coat, hair, st) in enumerate(((-.74, -.28, 2.40, (.20, .40, .44), (.10, .045, .02), "short"), (.78, -.22, -2.35, (.74, .54, .18), (.36, .17, .06), "bun"), (-.92, .92, 1.25, (.36, .46, .28), (.05, .03, .02), "short"))):
        p = person((x, y, 0), coat, hair=hair, style=st, yaw=yaw, skin=SKINS[i], shirt=(.84, .80, .70)); p.arms(lambda t, i=i: (-.35 - .08 * math.sin(2.5 * t + i), .10))
        nod = lambda t, i=i: .26 * max(0, math.sin((t - tc + .25 - .09 * i) * 9.5)) * smooth(tc - .25, tc, t) + .16 * smooth(1.6, 1.8, t) * (1 - smooth(2.3, 2.5, t))
        bake(p.head, rot=lambda t, i=i, nod=nod: (nod(t), 0, .08 * math.sin(1.7 * t + 2 * i)))
    area((-1.2, -2.0, 2.2), (0, .6, .8), 70, (1, .90, .76), .9); l = point((.1, -.25, 1.0), 0, (1, .76, .44), .12); bake_energy(l, lambda t: 2 + 7 * smooth(1.4, 1.8, t) + (16 * math.exp(-7 * (t - tc)) if t >= tc else 0))
    k = lambda t: smooth(0, D + .2, t)
    camera(lambda t: vlerp((-.85, -3.65, 1.95), (.42, -2.95, 1.45), k(t)), lambda t: vlerp((0, .8, .72), (.03, .5, .70), k(t)), 45, 2.4, lambda t: (0, .5, .9), shake=.005, kick=lambda t: .018 * math.exp(-10 * (t - tc)) if t >= tc else 0.)

def shot_result(D, E):
    """Seen from above into the open ward: seven of eight children leave by the back door, seven beds fold into the walls, one stays."""
    world((.40, .31, .20), .6, (.42, .42, .42)); ward_top(); beds = [bed(i) for i in range(8)]; dr = E["drop"]
    who = (0, 1, 2, 4, 5, 6, 7); up_at = (.02, .30, .60, 1.20, 1.50, 1.75, 2.05)
    fold = (.95, 1.36, dr, dr + .23, dr + .46, dr + .69, dr + .92)
    coats = [(.82, .55, .12), (.14, .42, .48), (.36, .52, .26), (.30, .38, .64), (.76, .68, .52), (.80, .50, .16), (.20, .44, .40)]
    pale = mat("paint", (.76, .63, .43), .5)
    for j, i in enumerate(who):
        root, kid = beds[i]; t0, tf = up_at[j], fold[j]; sg = -1 if i % 2 == 0 else 1; y = ROWS[i // 2]; yaw0 = 0 if sg > 0 else math.pi
        box((1.02, .54, .005), (sg * 1.55, y, .0075), pale, None, 0)            # clean patch left on the floor where the bed stood
        bake(kid, scale=lambda t, t0=t0: (1, 1, 1) if t < t0 else (.001, .001, .001))
        bake(root, loc=lambda t, sg=sg, y=y, tf=tf: (sg * (2.10 + .40 * smooth(tf + .30, tf + .60, t)), y, 0),
             rot=lambda t, yaw0=yaw0, tf=tf: (0, 1.55 * smooth(tf, tf + .42, t) + .03 * math.sin(40 * (t - tf)) * smooth(tf - .15, tf - .05, t) * (1 - smooth(tf - .05, tf + .05, t)), yaw0),
             scale=lambda t, tf=tf: (1, 1, 1) if t < tf + .62 else (.001, .001, .001))
        a, b, t1 = (sg * 1.40, y, .44), (sg * .34, y + .10, 0), t0 + .38
        way, T = route([b, (sg * .28, 5.45, 0), (sg * .22, 6.50, 0), (1.70, 6.60, 0)], t1, 3.4)
        def pos(t, a=a, b=b, t0=t0, t1=t1, way=way):
            if t >= t1: return way(t)
            k = clamp((t - t0) / (t1 - t0)); p = vlerp(a, b, k)
            return (p[0], p[1], p[2] + .45 * math.sin(math.pi * k))
        f = person((0, 0, 0), coats[j], hair=HAIRS[(i + i // 4) % 4], skin=SKINS[i % 4], style="skirt" if j in (1, 3, 6) else "short", simple=True)
        go = lambda t, t1=t1: smooth(t1 - .08, t1 + .05, t)
        qd = -sg; out = math.pi / 2 if qd > 0 else -1.5 * math.pi
        yaw = lambda t, qd=qd, out=out, t1=t1, T=T: lerp(lerp(qd * math.pi / 2, qd * math.pi, smooth(t1 - .05, t1 + .18, t)), out, smooth(T[2] - .05, T[2] + .1, t))
        walk(f, pos, yaw, go, 3.0, False)
        def size(t, t0=t0, end=T[3]):
            if t < t0 or t > end: return (.001, .001, .001)
            return (.72, .72, lerp(.36, .72, smooth(t0, t0 + .14, t)))
        bake(f.root, scale=size)
        def swing(t, go=go, t0=t0, t1=t1):
            s = .8 * math.sin(6.2832 * 3.0 * t) * go(t); fly = smooth(t0, t0 + .12, t) * (1 - smooth(t1 - .08, t1 + .10, t))
            return {"L": (s - .5 * fly, .25 + 1.3 * fly), "R": (-s - .5 * fly, .25 + 1.3 * fly)}
        f.arms(swing)
    stay = beds[3][1]; bake(stay, scale=lambda t: (1, 1, 1 + .04 * math.sin(2.8 * t)))
    for sg, coat, hair, st, tl in ((-1, (.16, .36, .24), (.08, .04, .02), "short", 3.05), (1, (.36, .25, .50), (.40, .20, .07), "bun", 3.42)):   # parents at the door
        p = person((0, 0, 0), coat, hair=hair, style=st, simple=True)
        way, T = route([(sg * .98, 5.20, 0), (sg * .12, 5.55, 0), (.05, 6.50, 0), (1.60, 6.60, 0)], tl, 2.2)
        lv = lambda t, tl=tl: smooth(tl - .05, tl + .10, t)
        cheer = lambda t, sg=sg, lv=lv: .06 * abs(math.sin(5.5 * t + sg)) * (1 - lv(t))
        walk(p, lambda t, way=way, cheer=cheer: (lambda w: (w[0], w[1], cheer(t)))(way(t)), lambda t, sg=sg, tl=tl: -sg * lerp(.40, math.pi, smooth(tl - .10, tl + .25, t)), lv, 2.4, False)
        p.arms(lambda t, sg=sg, lv=lv: (lerp(-1.25 + .22 * math.sin(7 * t + sg), -.15 + .4 * math.sin(6.2832 * 2.4 * t), lv(t)), lerp(.65, .18, lv(t))))
        bake(p.head, rot=lambda t, sg=sg: (.10 + .06 * math.sin(4 * t + sg), .06 * math.sin(3 * t), 0))
    # foreground: bedside table with the new white-capped bottle
    TW = WOOD((.36, .18, .07)); box((.56, .44, .05), (-1.62, -.78, .52), TW, None, .015); box((.48, .36, .16), (-1.62, -.78, .42), TW, None, .01); box((.60, .02, .05), (-1.62, -.78, .20), TW, None, .005)
    for a in (-1, 1):
        for b in (-1, 1): box((.05, .05, .50), (-1.62 + a * .23, -.78 + b * .17, .25), TW, None, .008)
    mini((-1.62, -.78, .545), .11)
    g = lambda t: smooth(.5, D - .2, t)
    area((-1.7, -5.0, 6.6), (0, 1.8, .3), 700, (1, .87, .70), 1.8); area((1.9, -5.0, 4.2), (0, 1.5, .4), 190, (.58, .77, 1), 2.); area((0, 2.2, 6.2), (0, 2.2, 0), 210, (1, .84, .62), 2.5)
    door = area((0, 5.65, 1.55), (0, 1.0, .1), 0, (1, .56, .20), .9); bake_energy(door, lambda t: 25 + 120 * g(t))
    last = area((.9, 1.2, 3.4), (1.6, 1.55, .4), 0, (1, .70, .36), .6); bake_energy(last, lambda t: 4 + 60 * smooth(dr, D - .3, t))
    dust((0, 1.6, 1.6), (1.6, 2.2, .8), 12, 9, (1, .78, .42), .012, .06); k = lambda t: smooth(-.2, D + .3, t)
    camera(lambda t: vlerp((.15, -4.35, 6.05), (-.25, -3.70, 5.65), k(t)), lambda t: vlerp((0, 1.85, .35), (.28, 1.95, .42), k(t)), 32, 4., lambda t: (.3 * k(t), 1.7, .5), shake=.005)

def shot_limit(D, E):
    world((.30, .20, .11), .8, (.44, .32, .20)); stage((.46, .25, .11), (.70, .50, .27), .95, 0., "wood", 14, 12); L, DK = WOOD((.48, .26, .11)), WOOD((.30, .14, .055)); CR = mat("paint", (.80, .70, .50), .5)
    window(-.95, .82, 1.72, .72, .95, (.10, .18, .38), CR, 1.3); [ball(.012, (-1.2 + .11 * i, .79, 1.75 + .28 * math.sin(i * 2.3)), mat("emit", (1, .92, .7), emit=4), n=8) for i in range(6)]
    box((14, .04, .12), (0, .83, .06), CR, None, .01); box((1.5, .50, .72), (1.05, .62, .36), mat("paint", (.10, .32, .34), .5), None, .02); box((1.58, .56, .05), (1.05, .60, .745), L, None, .015)
    for x in (.58, 1.12): box((.46, .03, .52), (x, .36, .38), mat("paint", (.14, .40, .42), .5), None, .015); ball(.022, (x + .16, .33, .42), BRASS(), n=12)
    for i in range(6): [box((.215, .02, .19), (.42 + i * .23, .84, .88 + j * .205), mat("paint", (.80, .74, .58) if (i + j) % 2 else (.40, .58, .56), .35), None, .008) for j in range(2)]
    lathe([(.11, 0), (.13, .03), (.10, .16), (.04, .19), (.001, .20)], BRASS(), None, (.92, .58, .77), n=28); tube([(1.01, .56, .82), (1.10, .55, .90), (1.13, .55, .95)], .018, BRASS()); tube([(.83, .58, .92), (.84, .58, 1.05), (1.0, .58, 1.05), (1.01, .58, .92)], .012, DARK())
    X0, X1, Z0, Z1 = .36, 1.06, 1.39, 2.16                                        # the high cupboard
    box((X1 - X0, .03, Z1 - Z0), (.71, .83, 1.775), DK, None, 0); [box((.035, .50, Z1 - Z0), (x, .60, 1.775), L, None, .006) for x in (X0, X1)]; [box((X1 - X0 + .06, .52, .04), (.71, .60, z), L, None, .008) for z in (Z0 - .005, 1.80, Z1)]
    for x, z in ((.85, 1.41), (.52, 1.82), (.72, 1.82), (.92, 1.82)): jar(x, .68, z, .24, (.05, .30, .32) if x > .8 else (.70, .58, .36))
    sh, up = E["shut"], E["up"]; do = empty((X1, .335, 1.775)); bake(do, rot=lambda t: (0, 0, 1.95 * (1 - smooth(up + .06, up + .50, t)))); fr = plate(rrect(.70, .78, .02), rrect(.54, .62, .02), .03, L, do, (-.35, 0, 0), .006); box((.55, .008, .63), (-.35, 0, 0), glassy(), do, 0); ball(.022, (-.66, -.03, 0), BRASS(), do, n=12)
    box((.95, .42, .05), (-.10, .10, .275), DK, None, .015); [box((.05, .34, .25), (x, .10, .125), DK, None, .01) for x in (-.48, .28)]
    kb = lambda t: smooth(sh + .06, up - .28, t); yaw = lambda t: lerp(.35, 1.52, kb(t)); X = lambda t: lerp(-.26, .04, kb(t)); f = person((-.26, .10, .30), yaw=.35, **HERO)
    walk(f, lambda t: (X(t), .10, .30), yaw, lambda t: math.sin(math.pi * clamp((t - sh - .06) / (up - .34 - sh))) * .5, 2.2, False)
    pR = lambda t: lerp(-1.25, -2.30, kb(t)) + .30 * smooth(up, up + .4, t); qR = lambda t: lerp(-.42, .10, kb(t)); tw = lambda t: math.sin(2 * math.pi * 1.72 * t) * (1 - smooth(sh - .08, sh, t))
    bake(f.arm["R"], rot=lambda t: (pR(t), 0, qR(t))); bake(f.arm["L"], rot=lambda t: (lerp(-1.92 + .10 * smooth(0, sh, t), -.25, smooth(sh + .08, sh + .5, t)), 0, (.60 + .20 * tw(t)) * (1 - smooth(sh + .08, sh + .5, t))))
    def held(t):
        y0, zz = .37 * math.sin(pR(t)), -.37 * math.cos(pR(t)); x, y = .225 - y0 * math.sin(qR(t)) - .10, y0 * math.cos(qR(t)) - .01; c, s = math.cos(yaw(t)), math.sin(yaw(t))
        return (X(t) + x * c - y * s, .10 + x * s + y * c, 1.20 + zz - .12)
    def bpos(t):
        h = held(t); k, kz = smooth(up - .26, up, t), smooth(up - .42, up - .16, t); return (lerp(h[0], .56, k), lerp(h[1], .56, k), lerp(h[2], 1.408, kz))
    b, c = mini((0, 0, 1), .082); bake(b, loc=bpos); bake(c, loc=lambda t: (0, 0, .75 * (1 - smooth(0, sh, t)) + abs(ring(t - sh, .10, 5, 8))), rot=lambda t: (0, 0, -6.5 * smooth(-.1, sh, t) - .35 * tw(t)))
    bake(f.head, rot=lambda t: (.20 * (1 - kb(t)) - .14 * kb(t), 0, -.10 + .15 * kb(t))); f.blink([.9, 2.0, 3.35]); f.brow(lambda t: (.015 * kb(t), -.10 * (1 - kb(t))))
    q = empty((.50, -.88, -.20)); q.scale = (.56, .56, .56); d = sit(person((0, 0, 0), parent=q, yaw=.45, **TOD)); bake(d.head, rot=lambda t: (.18 + .05 * math.sin(3 * t), .06 * math.sin(2 * t), .30 + .22 * math.sin(1.6 * t))); d.blink([.7, 1.9, 3.0])
    d.arms(lambda t: {"L": (-1.0 + .22 * math.sin(4 * t), .10), "R": (-1.05 - .25 * math.sin(4 * t + 1), .05)})
    BL = [(.82, .60, .16), (.12, .40, .44), (.82, .74, .56), (.40, .54, .32)]
    for i, (x, y, z, r) in enumerate(((.12, -1.10, .06, .3), (.02, -.92, .06, -.2), (.08, -1.02, .18, .1), (.86, -1.28, .06, .5), (.26, -1.30, .06, .8))): box((.12, .12, .12), (x, y, z), V(BL[i % 4]), None, .015, (0, 0, r))
    m = box((.12, .12, .12), (.3, -1.2, .3), V(BL[3]), None, .015); bake(m, loc=lambda t: vlerp((.44, -1.22, .27 + .05 * math.sin(4 * t)), (.08, -1.02, .30), smooth(.8, 1.7, t)), rot=lambda t: (0, 0, .8 - .5 * smooth(.8, 1.7, t)))
    cyl(.008, 1.2, (-.45, .30, 2.85), DARK(), n=8); lathe([(.05, .20), (.08, .18), (.24, 0), (.225, 0)], mat("paint", (.82, .56, .16), .4), None, (-.45, .30, 2.10), n=28); ball(.07, (-.45, .30, 2.12), mat("emit", (1, .78, .44), emit=6), n=14); point((-.45, .12, 1.98), 24, (1, .68, .34), .1)
    area((-1.9, -3.4, 2.7), (.1, .2, 1.0), 235, (1, .84, .62), 1.4); area((2.3, -3.0, 1.4), (.3, 0, .8), 95, (.62, .78, 1), 1.5); area((.2, -.9, 2.9), (.6, .5, 1.6), 45, (1, .76, .46), .7); l = point((.70, .30, 1.72), 0, (1, .72, .38), .08); bake_energy(l, lambda t: 3 + 5 * kb(t))
    k = lambda t: smooth(0, D + .2, t)
    camera(lambda t: vlerp((-.75, -3.55, 1.45), (.42, -4.05, 1.25), k(t)), lambda t: vlerp((-.02, .1, .92), (.22, .1, 1.02), k(t)), 45, 2.8, lambda t: (0, 0, 1.2), shake=.005, kick=lambda t: .008 * math.exp(-10 * (t - up - .5)) if t >= up + .5 else 0.)

def shot_close(D, E):
    g, r = E["grab"], E["reveal"]; b = min(r + .78, D - .75); slow = .65
    raw = lambda t: t - D + slow * clamp(b - t, 0, b - r)                          # turns slower while the inside is shown, ends exactly on the hook's first frame
    ts = max(g + .05, D - 3.0 - slow * (b - r)); tau = lambda t: raw(max(t, ts)); theta = lambda t: SPIN * tau(t)
    gh = lambda t: smooth(r - .15, r + .15, t) * (1 - smooth(b - .05, b + .30, t))
    hand = lambda t: (lambda s: (s[0] - .35 * gh(t), s[1] + .10 * gh(t) + .35 * (1 - smooth(g - .3, g, t)), 1.5 * (1 - smooth(-.25, g, t)) + .55 * gh(t)))(stroke(tau(t)))
    ar = lambda t: smooth(g - .1, g + 1.0, t)
    face = lambda t: (lerp(3.3, FACE0[0], ar(t)), FACE0[1] + .25 * (1 - ar(t)), FACE0[2] - .35 * (1 - ar(t)) + .06 * math.sin(math.pi * smooth(1.6, D, t)))
    on = lambda t: smooth(ts, ts + .1, t) * (1 - gh(t))
    sub = hook_set(theta, hand, face, lambda t: 1 + .16 * gh(t), [1.9, 3.75], on)
    gap = lambda t: RIDE * hop(theta(t) / PITCH); inner_cap(lambda t: 0., lambda t: 0.); drive(theta, lambda t: gap(t) - .004, gap)
    bake(sub, scale=lambda t: (.001, .001, .001) if r <= t < b + .10 else (1, 1, 1))
    ghost = empty(); bake(ghost, loc=lambda t: (0, 0, gap(t)))
    for al, wins in ((.62, ((r, r + .09), (b + .02, b + .10))), (.36, ((r + .09, r + .18), (b - .06, b + .02))), (.13, ((r + .18, b - .06),))):   # the shell dissolves to a ghost and returns
        o = lathe(OUT[:4], own("ghost" + str(al), (.80, .88, .90), al, .05, .15), ghost, n=64); o.visible_shadow = False
        bake(o, scale=lambda t, wins=wins: (1.004, 1.004, 1) if any(p <= t < q for p, q in wins) else (.001, .001, .001))
    l = point((0, -1.8, .75), 0, (1, .82, .58), .12); bake_energy(l, lambda t: 34 * gh(t)); l2 = point((0, -2.0, 1.6), 0, (1, .72, .40), .2); bake_energy(l2, lambda t: 8)
    k = lambda t: smooth(0, r, t); q = lambda t: smooth(b - .25, D, t)
    camera(lambda t: vlerp(vlerp((1.25, -5.9, 1.05), (.30, -4.35, 1.40), k(t)), CAM0, q(t)), lambda t: vlerp(vlerp((-.05, 0, -.05), (0, -.1, -.02), k(t)), TGT0, q(t)), 45, 1.3, lambda t: (0, -.85, .2), shake=.004)

def inner_push(theta, z):
    """Inner cap of the pressing shot: same body, slots and ramps; the front ramps leave a flat track in front of them where the springs stand."""
    e = empty(); bake(e, loc=lambda t: (0, 0, z(t)), rot=lambda t: (0, 0, theta(t)))
    C, R, K = V(INNER), V(RAMP), V((.20, .11, .04), .7)
    lathe([(.80, -.60), (.84, -.57), (.84, .052), (.001, .052)], C, e, n=64, sharp=True)
    lathe([(.001, .04), (.56, .04), (.56, .22), (.001, .22)], C, e, n=48, sharp=True)
    lathe([(.001, .21), (.20, .21), (.20, .228), (.001, .228)], R, e, n=32)
    lathe([(.001, -.612), (.76, -.612), (.76, -.60)], K, e, n=40)
    hw = .17 * PITCH
    for k in range(8):
        a = -math.pi / 2 + k * PITCH
        sector(.55, .84, a + hw, a + PITCH - hw, .04, .22, C, e, 8, .010)
        sector(.555, .842, a - hw, a + hw, .046, .056, K, e, 4, 0)
        q = a + .525 * PITCH; front = k in (0, 1, 6, 7)
        w, r, d = (.88, .625, .11) if front else (1., .71, .22)
        prism([(-.151 * w, 0), (.151 * w, 0), (.151 * w, RIDE), (.107 * w, RIDE)], d, R, e, (r * math.cos(q), r * math.sin(q), .217), (0, 0, q + math.pi / 2), .006)
    for k in range(24):
        a = -math.pi / 2 + k * 15 * RAD; s = k % 6 == 0
        box((.10 if s else .035, .035, .54), (.842 * math.cos(a), .842 * math.sin(a), -.29), V(TEAL) if s else R, e, .01, (0, 0, a + math.pi / 2))
    return e

def drive_push(theta, z):
    """Outer cap seen in the pressing shot: roof, vermilion teeth and four broad amber leaf springs standing on the inner cap between the front teeth.
    z(t) runs from +RIDE (springs tall) to -SINK (springs flat); the foot of each spring stays on the inner cap."""
    sp = empty(); bake(sp, loc=lambda t: (0, 0, z(t)), rot=lambda t: (0, 0, theta(t)))
    lathe([(.001, .64), (.90, .64), (.90, .712), (.001, .712)], V(WHITE), sp, n=64, sharp=True)
    annulus(.56, .70, .54, .645, SAFE(), sp)
    cyl(.15, .07, (0, 0, .61), V(WHITE), sp, n=28)
    tooth = [(-.075, 0), (.035, 0), (.075, .05), (.075, .412), (-.075, .412)]
    for k in range(8):
        a = -math.pi / 2 + k * PITCH
        prism(tooth, .20, SAFE(), sp, (.72 * math.cos(a), .72 * math.sin(a), .23), (0, 0, a + math.pi / 2), .010)
    for k in range(4):
        a = -math.pi / 2 + k * math.pi / 2; c, s = math.cos(a), math.sin(a)
        box((.10, .40, .02), (.70 * c, .70 * s, .716), V(TEAL), sp, .005, (0, 0, a + math.pi / 2))
        box((.10, .05, .09), (.925 * c, .925 * s, .678), V(TEAL), sp, .008, (0, 0, a + math.pi / 2))
    amber = own("leafbold", (.98, .40, .01), 1., .10, .3, (1, .40, .02))
    form = ((-1, 1), (-.88, .62), (-.58, .18), (-.24, 0), (.24, 0), (.58, .18), (.88, .62), (1, 1))
    top, foot = .572, .220 + .026
    def leaf(g, w):
        b = foot - g
        return [(x * w, 0, b + (top - b) * h) for x, h in form]
    for k in (-1.5, -.5, .5, 1.5):
        q = -math.pi / 2 + k * PITCH
        e = empty((.785 * math.cos(q), .785 * math.sin(q), 0), sp, (0, 0, q + math.pi / 2))
        box((.41, .15, .085), (0, 0, .600), BRASS(), e, .012)
        for x in (-.14, .14): ball(.022, (x, -.076, .602), STEEL(), e, (1, .5, 1), n=12)
        o = strap([leaf(RIDE, .165), leaf(-SINK, .200)], .15, amber, e, .050)
        bake_keys(o, [lambda t: clamp((RIDE - z(t)) / (RIDE + SINK))])
    return sp

def route(P, t0, v):
    """Walk through the points P from time t0 at speed v. Returns (position function, arrival times)."""
    T = [t0]
    for a, b in zip(P, P[1:]): T.append(T[-1] + max(.02, math.dist(a, b) / v))
    def at(t):
        for i in range(len(P) - 1):
            if t < T[i + 1]: return vlerp(P[i], P[i + 1], clamp((t - T[i]) / (T[i + 1] - T[i])))
        return tuple(P[-1])
    return at, T

def ward_top():
    """The same ward with its ceiling lifted off like a doll's house lid, and the back door open to a warm corridor."""
    W, G, T, F = mat("paint", (.80, .68, .47), .7), mat("paint", (.24, .46, .42), .5), WOOD((.30, .15, .06)), mat("paint", (.56, .43, .27), .5)
    box((50, 50, .1), (0, 14, -.26), mat("concrete", (.13, .25, .19), .9), None, 0); box((1.5, 2.2, .08), (0, -2.5, -.17), mat("concrete", (.45, .40, .33), .9), None, .02)
    box((4.8, 7.3, .1), (0, 2.25, -.05), F, None, 0); box((4.8, .10, .16), (0, -1.43, -.06), T, None, .015)
    for i in range(7): box((.015, 7.3, .006), (-1.8 + i * .6, 2.25, .002), T, None, 0)
    for i in range(12): box((4.6, .015, .006), (0, -1.2 + i * .6, .002), T, None, 0)
    for sg in (-1, 1):
        box((.2, 7.3, 2.75), (sg * 2.3, 2.25, 1.37), W, None, 0); box((.05, 7.3, .95), (sg * 2.18, 2.25, .48), G, None, 0); box((.08, 7.3, .06), (sg * 2.17, 2.25, .97), T, None, .01)
        box((.28, 7.4, .09), (sg * 2.3, 2.25, 2.78), T, None, .015)
        box((1.85, .2, 2.75), (sg * 1.475, 5.9, 1.37), W, None, 0); box((1.55, .05, .95), (sg * 1.42, 5.78, .48), G, None, 0)
        window(sg * 1.40, 5.76, 1.75, .80, 1.05, (.32, .44, .72), T, 1.1); box((.10, .26, 1.98), (sg * .59, 5.88, .98), T, None, .012)
        for y in ROWS: box((.03, .26, .34), (sg * 2.185, y, 1.42), T, None, .008); box((.035, .20, .26), (sg * 2.18, y, 1.41), mat("paint", (.86, .82, .70), .7), None, 0)
        for y in (.92, 3.42):                                                  # wall lamps between the beds
            tube([(sg * 2.2, y, 1.95), (sg * 2.0, y, 2.10), (sg * 1.92, y, 2.02)], .016, BRASS(), None, 8)
            lathe([(.04, .12), (.07, .10), (.17, 0), (.155, 0)], mat("paint", TEAL, .4), None, (sg * 1.92, y, 1.90), n=24)
            ball(.05, (sg * 1.92, y, 1.90), mat("emit", (1, .78, .45), emit=5), n=12); point((sg * 1.88, y, 1.78), 5, (1, .74, .42), .08)
    box((1.1, .2, .80), (0, 5.9, 2.35), W, None, 0); box((1.30, .26, .10), (0, 5.88, 2.00), T, None, .012); box((4.8, .28, .09), (0, 5.9, 2.78), T, None, .015)
    box((4.8, 1.6, .1), (0, 6.75, -.05), T, None, 0); box((4.8, .1, 2.0), (0, 7.45, 1.0), mat("emit", (1, .58, .24), emit=1.3), None, 0)
    box((.06, 1.0, 1.85), (-.62, 6.52, .93), T, None, .015); ball(.04, (-.57, 6.92, .90), BRASS(), n=12)
    for i in range(7): ball(1.1 + .2 * (i % 2), (-6.0 + i * 2.0, 10.0 + .6 * (i % 2), .9), V((.07, .24, .17), .8), None, (1.15, .8, 1.2), n=18)
