"""Scenes of roller-coaster-anti-rollback-dog, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
FRIEND = dict(coat=(.10, .30, .55), pants=(.10, .08, .06), shirt=(.8, .75, .65), hair=(.16, .07, .025), skin=(.62, .34, .21))

# The ratchet. Train frame: X uphill along the track, Z away from it, dog pivot at (0, 0, ZP). Tooth crests at multiples of P.
P, H, R, ZP, FALL = 1.15, .26, 1.0, .62, .115
A0 = math.asin(ZP / R)
CH = R * math.cos(math.asin((ZP - H) / R))
SL = CH + FALL
TH = .24
PADR, PADA = math.hypot(.865, .69), math.atan2(.69, .865)
HV = P / .92
HOOK0 = (-.355, 0, .17, 2.15, .16, .10)
DOGP = [(-.785, -.62), (-.64, -.53), (-.42, -.38), (-.10, -.19)] + [(.2 * math.cos(math.radians(a)), .2 * math.sin(math.radians(a))) for a in range(-100, 111, 15)] + [(-.40, .02), (-.66, -.15), (-.785, -.30)]


def TEAL(): return mat("paint", (.035, .24, .26), .35)
def CREAMP(): return mat("paint", (.80, .67, .46), .4)
def NAVY(): return mat("vinyl", (.05, .10, .22), .5)
def WOOD(c=(.36, .18, .07)): return mat("wood", c, .5, scale=3)
def tw(th, x, z): return (x * math.cos(th) - z * math.sin(th), x * math.sin(th) + z * math.cos(th))
def circ(r, n=40): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def dog_rot(s, n=None, r=R, a0=A0):
    """Swing of the dog when its pivot is at s along the track: rides up the ramp, falls behind the steep face."""
    def an(l): return math.asin(clamp((ZP - l) / r, -1, 1))
    ch = r * math.cos(an(H))
    free = n is None
    if free: n = math.floor((s - ch) / P)
    l = 0.
    for q in range(12): l = H * clamp((s - r * math.cos(an(l)) - n * P) / P)
    af = s - ch - n * P
    if free and af < FALL: l = max(l, H * (1 - (af / FALL) ** 2))
    elif free and af < FALL * 2.4: l += .035 * math.sin(math.pi * (af - FALL) / (FALL * 1.4))
    return a0 - an(l)


def hook_s(t): return SL + HV * (t - 1.0)


def kf(t, ks):
    if t <= ks[0][0]: return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]: return vlerp(a[1], b[1], smooth(a[0], b[0], t))
    return ks[-1][1]


def camkeys(ks, lens=45, fstop=2.8, focus=None, shake=.004, kick=None, shift=None, seed=1):
    """Orbit camera. Keys: (time, (x, y, z of target, distance, azimuth, elevation))."""
    def tg(t):
        k = kf(t, ks); o = shift(t) if shift else (0, 0)
        return (k[0] + o[0], k[1], k[2] + o[1])
    def lo(t):
        k = kf(t, ks); c = tg(t)
        return (c[0] + k[3] * math.sin(k[4]) * math.cos(k[5]), c[1] - k[3] * math.cos(k[4]) * math.cos(k[5]), c[2] + k[3] * math.sin(k[5]))
    camera(lo, tg, lens, fstop, focus or tg, shake=shake, seed=seed, kick=kick)


def rig(c, k=1., e=1.7, key=(1, .88, .74), fill=(.50, .74, 1), rim=(1, .68, .38)):
    x, y, z = c
    area((x - 2.6 * k, y - 3.2 * k, z + 1.1 * k), c, 95 * e * k * k, key, 1.2 * k)
    area((x + 2.8 * k, y - 2.2 * k, z + .4 * k), c, 52 * e * k * k, fill, 1.4 * k)
    area((x + .5 * k, y + 2.4 * k, z + 1.3 * k), c, 62 * e * k * k, rim, 1.2 * k)


# --- recurring objects -------------------------------------------------------
def dog(T, rotfn, x=0., bracket=True):
    """The vermilion dog on its pin, hanging from a bracket. Returns the swinging pivot."""
    e = empty((x, 0, ZP), T); bake(e, rot=lambda t: (0, rotfn(t), 0))
    prism(DOGP, .30, SAFE(), e, bevel=.028)
    prism([(-.70, -.46), (-.60, -.43), (-.22, -.17), (-.26, -.07), (-.62, -.25), (-.70, -.32)], .345, SAFE(), e, bevel=.014)
    disc(.145, .37, BRASS(), e, n=32); disc(.088, .45, STEEL(), e, n=6); disc(.036, .49, DARK(), e, n=16)
    disc(.034, .37, BRASS(), e, (-.655, 0, -.375), 14)
    cyl(.07, .60, (x, .22, ZP), STEEL(), T, (math.pi / 2, 0, 0), 20)
    if bracket:
        prism([(-.17, -.22), (.17, -.22), (.27, .0), (.36, .39), (-.36, .39), (-.27, .0)], .08, TEAL(), T, (x, .34, ZP), bevel=.02)
        for a in (-.24, .24): disc(.036, .03, BRASS(), T, (x + a, .285, ZP + .30), 6)
        spring(.175, .11, 3, BRASS(), .015, T, (x, .29, ZP), (math.pi / 2, 0, 0))
        box((.30, .34, .06), (x + .30, .12, .96), STEEL(), T, .012)
    return e


def rack(T, s, k0, k1, post, lite=False):
    """Toothed strip, ties, rail and trestle: everything that belongs to the track, gliding under the train."""
    G = empty((0, 0, 0), T); bake(G, loc=lambda t: (-s(t), 0, 0))
    xa, xb = (k0 - 1) * P, k1 * P; mid, L = (xa + xb) / 2, xb - xa
    for k in range(k0, k1 + 1):
        x = k * P; prism([(x - P, -.20), (x, -.20), (x, H), (x - P, 0)], .56, STEEL(), G, bevel=.012)
        box((.24, 2.3, .20), (x - .5, .15, -.42), WOOD(), G, .02)
        if not lite:
            for a in (.28, .82): disc(.045, .05, BRASS(), G, (x - P + a, -.29, -.10), 6)
    box((L, .74, .10), (mid, 0, -.26), DARK(), G, .015)
    cyl(.07, L, (mid, .95, .12), STEEL(), G, (0, math.pi / 2, 0), 16); box((L, .06, .36), (mid, .95, -.12), DARK(), G, .01)
    box((L, .16, .20), (mid, -.62, -.62), post, G, .02); box((L, .16, .20), (mid, .85, -.62), post, G, .02)
    for i, k in enumerate(range(k0, k1 + 1, 2)):
        x = k * P - .5
        for y in (-.62, .85): box((.18, .16, 5.0), (x, y, -3.2), post, G, .02)
        box((.10, .08, 3.2), (x + P, -.62, -2.0), post, G, .015, (0, .80 if i % 2 else -.80, 0))
        box((.14, 1.5, .12), (x, .1, -1.35), post, G, .015)
    return G


def chain(T, x0, n, y=0., z=0., q=.30, m=None):
    """Straight roller chain: n links from the joint at x0."""
    m = m or STEEL()
    for i in range(n):
        prism(rrect(q + .13, .19, .09, 5), .045, m, T, (x0 + (i + .5) * q, y + (.035 if i % 2 else -.035), z), bevel=.008)
        disc(.055, .19, DARK(), T, (x0 + i * q, y, z), 12)


def torn(T, x, sg, y=0., z=0.):
    """Half of a broken link, jagged at the open end."""
    p = [(0, -.095), (.13, -.095), (.09, -.03), (.16, .02), (.115, .095), (0, .095)]
    if sg < 0: p = [(-a, b) for a, b in p][::-1]
    prism(p, .09, STEEL(), T, (x, y, z), bevel=.008); disc(.095, .09, STEEL(), T, (x, y, z), 20); disc(.05, .16, DARK(), T, (x, y, z), 12)


def return_chain(T, G, s, x0, x1, k0, k1):
    """The returning run of the lift chain on its gears, far side of the track. It runs downhill, against the train."""
    i0 = math.floor(x0 / .3); c = empty((0, 0, 0), T); chain(c, i0 * .3, int((x1 - x0) / .3), 1.42, .66)
    bake(c, loc=lambda t: (-2 * s(t), 0, 0))
    for k in range(k0, k1 + 1, 3):
        g = empty((k * P - .15, 1.42, .20), G); bake(g, rot=lambda t: (0, -s(t) / .42, 0))
        gear(.46, .10, 14, DARK(), g); disc(.30, .13, STEEL(), g); disc(.10, .20, BRASS(), g, n=20)
        for a in range(5): disc(.045, .15, DARK(), g, (.2 * math.cos(a * 1.2566), 0, .2 * math.sin(a * 1.2566)), 12)
        box((.12, .10, .9), (k * P - .15, 1.56, -.2), DARK(), G, .015)


def wheel(T, x, s, y=.95):
    w = empty((x, y, .53), T); bake(w, rot=lambda t: (0, s(t) / .34, 0))
    plate(circ(.34), circ(.23), .13, DARK(), w, bevel=.012); disc(.24, .07, CREAMP(), w); disc(.09, .20, BRASS(), w, n=24)
    for a in range(5): disc(.032, .10, DARK(), w, (.16 * math.cos(a * 1.2566), 0, .16 * math.sin(a * 1.2566)), 10)
    box((.16, .08, .52), (x, y + .13, .78), TEAL(), T, .015); cyl(.045, .42, (x, y, .53), STEEL(), T, (math.pi / 2, 0, 0), 14)


def chassis(T, s, pull=True):
    """Sliced car floor with its beams and wheels, plus the lift chain that travels with the car."""
    box((3.5, 1.50, .12), (0, .32, 1.06), WOOD((.42, .22, .09)), T, .01); box((3.5, .03, .13), (0, -.44, 1.06), BRASS(), T, .006)
    box((3.5, .08, .16), (0, .52, .92), TEAL(), T, .015)
    for x in (-1.62, -.72, .82, 1.62): box((.09, 1.30, .11), (x, .34, .945), STEEL(), T, .01)
    for i in range(9): disc(.022, .03, STEEL(), T, (-1.6 + i * .4, -.46, 1.06), 10)
    for x in (-1.25, 1.25): wheel(T, x, s)
    if pull:
        chain(T, -4.5, 31, .5, .55)
        box((.13, .10, .46), (.62, .5, .78), DARK(), T, .02); disc(.12, .13, DARK(), T, (.62, .47, .55), 24)


def rider(T, x, look, spec, z=.9, fs=1.35, arms=None, y=.35, style="short"):
    e = empty((x, y, z), T); e.scale = (fs, fs, fs)
    f = sit(person((0, 0, 0), parent=e, yaw=math.pi / 2 - .28, style=style, **spec))
    bake(f.head, rot=look); f.arms(arms or (lambda t: (-1.0 + .04 * math.sin(t * 5 + x), .10)))
    return f


def car(T, s, pull=True):
    """Doll's-house coaster car, near side removed."""
    chassis(T, s, pull)
    prism([(-1.75, 1.10), (1.95, 1.10), (2.03, 1.35), (1.75, 1.66), (1.30, 1.80), (.2, 1.72), (-1.0, 1.80), (-1.75, 2.05)], .08, TEAL(), T, (0, 1.06, 0), bevel=.02)
    box((3.1, .03, .07), (-.15, 1.0, 1.60), CREAMP(), T, .01)
    prism([(1.36, 1.12), (1.95, 1.12), (2.03, 1.35), (1.75, 1.64), (1.36, 1.76)], 1.42, TEAL(), T, (0, .34, 0), bevel=.03)
    prism([(1.42, 1.16), (1.90, 1.16), (1.96, 1.34), (1.72, 1.58), (1.42, 1.68)], .02, CREAMP(), T, (0, -.38, 0), bevel=.006)
    lathe([(.001, 0), (.10, 0), (.14, .10), (.12, .13), (.001, .13)], BRASS(), T, (1.98, .1, 1.40), (0, 1.35, 0), n=24)
    ball(.095, (2.11, .1, 1.43), mat("emit", (1, .72, .34), emit=4.), T, (.5, 1, 1), n=16)
    box((.08, 1.42, 1.0), (-1.75, .34, 1.60), TEAL(), T, .03); cyl(.05, 1.44, (-1.75, .34, 2.12), BRASS(), T, (math.pi / 2, 0, 0), 14)
    for x in (-1.05, .42):
        box((.66, 1.05, .29), (x, .36, 1.265), NAVY(), T, .06); box((.17, 1.05, 1.0), (x - .45, .36, 1.75), NAVY(), T, .07, (0, -.10, 0))
        cyl(.055, 1.07, (x - .50, .36, 2.27), CREAMP(), T, (math.pi / 2, 0, 0), 14)
        for a in (-.18, .10): box((.02, 1.07, .30), (x + a, .36, 1.265), CREAMP(), T, .004)
        cyl(.042, 1.15, (x + .42, .36, 1.74), BRASS(), T, (math.pi / 2, 0, 0), 16); box((.07, .05, .66), (x + .47, .93, 1.44), STEEL(), T, .015, (0, -.12, 0))


def clacks(T, times, amp=26., n=14, x=-.77):
    """Sharp flash and a few warm sparks each time the dog lands."""
    l = point((x + .05, -.40, .14), 0, (1, .72, .40), .05, T); bake_energy(l, lambda t: sum(amp * math.exp(-((t - c - .02) / .065) ** 2) for c in times))
    for i, c in enumerate(times): sparks((x, -.22, .06), max(0, c), c + .07, n, (1, .62, .22), (-.25, -.8, .8), 1.5, .55, i, T, .006)


# --- settings ----------------------------------------------------------------
def night_yard(G, xa=-10., xb=9.):
    """Petrol lift structure at dusk with amber bulbs, gliding past with the track."""
    mid, L = (xa + xb) / 2, xb - xa
    box((L + 8, .2, 14), (mid, 3.5, 1), mat("concrete", (.045, .19, .22), .85, scale=2), G, 0)
    for z in (-.55, 1.45, 3.6): box((L + 6, .14, .18), (mid, 3.0, z), mat("paint", (.03, .13, .15), .45), G, .02)
    n = int(L / 1.6)
    for i in range(n):
        x = xa + i * 1.6; box((.20, .16, 9), (x, 3.1, 1), mat("paint", (.03, .13, .15), .45), G, .02)
        box((.09, .08, 2.5), (x + .8, 3.05, .45), mat("paint", (.05, .20, .22), .45), G, .01, (0, .66 if i % 2 else -.66, 0))
        ball(.085, (x + .55, 2.7, 1.08), mat("emit", (1, .52, .16), emit=5.), G, n=12); ball(.085, (x + .55, 2.7, 3.2), mat("emit", (1, .52, .16), emit=5.), G, n=12)
    cyl(.02, L, (mid, 2.72, 1.18), DARK(), G, (0, math.pi / 2, 0), 8); cyl(.02, L, (mid, 2.72, 3.3), DARK(), G, (0, math.pi / 2, 0), 8)


def park(ground, hill, cloud, big=True, wheel_x=3.2):
    """Amusement park far below: hills, trees, tents, a big wheel and clouds."""
    g, h, c = mat("vinyl", ground, .8), mat("vinyl", hill, .85), mat("vinyl", cloud, .95)
    box((90, 60, .3), (0, 34, -7.5), g, None, 0)
    for x, y, r in ((-9, 19, 6.0), (0, 23, 7.2), (9, 20, 5.6), (17, 26, 8)): ball(1, (x, y, -7.2), h, None, (r * 1.3, 3, r), n=32)
    rnd = random.Random(4)
    for i in range(12):
        x = -9 + i * 1.6 + rnd.uniform(-.4, .4); r = rnd.uniform(.5, .9); ball(r, (x, 14.5 + rnd.uniform(-1, 1), -5.4 + r), g, None, (1, 1, 1.5), n=14)
    for x, m in ((-5.2, CREAMP()), (-2.8, TEAL()), (.4, CREAMP())):
        lathe([(1.0, -6.6), (1.0, -5.0), (1.25, -4.9), (.45, -4.0), (.03, -3.3)], m, None, (x, 12.5, 0), n=10); ball(.12, (x, 12.5, -3.25), BRASS(), n=10)
    for i in range(16):
        k = i % 4; q = (-6.5, 1.5, 7.5, -1.8)[k]; z = (5.4, 7.0, 3.9, 9.4)[k]
        ball(rnd.uniform(.6, 1.15), (q + rnd.uniform(-1.4, 1.4), 17 + rnd.uniform(-.5, .5), z + rnd.uniform(-.25, .4)), c, None, (1.25, .7, .75), n=18)
    if big:
        w = empty((wheel_x, 13.5, -1.6)); bake(w, rot=lambda t: (0, .10 * t, 0)); m = CREAMP()
        for r in (3.1, 2.7): plate(circ(r, 48), circ(r - .10, 48), .16, m, w, bevel=0)
        for i in range(12):
            a = i * math.pi / 6; box((.07, .07, 3.0), (1.5 * math.sin(a), 0, 1.5 * math.cos(a)), m, w, 0, (0, a, 0))
            ball(.27, (3.1 * math.sin(a), -.1, 3.1 * math.cos(a)), TEAL() if i % 2 else mat("vinyl", (.85, .52, .10), .5), w, n=12)
        for sg in (-1, 1): box((.18, .18, 5.6), (wheel_x + sg * 1.0, 13.2, -4.3), m, None, 0, (0, -sg * .36, 0))


# --- shots -------------------------------------------------------------------
def night_train(s, k0, k1, xa, xb, c0, c1):
    """Exactly the same scene for the hook and the closing shot, so the film can loop."""
    world((.03, .11, .13), .75, (.07, .22, .27)); T = empty((0, 0, 0), None, (0, -TH, 0))
    G = rack(T, s, k0, k1, mat("paint", (.04, .17, .19), .45)); night_yard(G, xa, xb); return_chain(T, G, s, c0, c1, k0, k1)
    car(T, s); dog(T, lambda t: dog_rot(s(t)))
    rig((-.3, 0, .4), 1., 1.9); point((.55, .70, .80), 16, (1, .55, .20), .12, T); point((-1.0, .72, .72), 12, (1, .55, .20), .12, T)
    area((-2.4, -4.6, 4.2), (0, .3, 2.2), 330, (1, .84, .66), 1.6); area((3.0, -3.6, 3.0), (0, .3, 2.2), 150, (.5, .75, 1), 1.8)
    area((0, 1.5, 4.4), (0, 3.4, 1.0), 130, (.55, .85, 1), 2.5)
    return T


def shot_hook(D, E):
    # uneven beats: the tip clears a crest at t = 0, seats against the steep face at .27, then three more full lifts and drops
    c = E["clack"]; beats = [(.20, .43), (c, c + .23), (c + .92, c + 1.20), (D - .33, D + 9)]
    s = lambda t: hook_beat(t, beats)[0]
    T = hook_train(s, lambda t: hook_beat(t, beats)[1], -4, 7, -5., 9., -3.6, 11.)
    hits = [b[0] + .07 for b in beats]; fx = -R * math.cos(A0)                                # contact of dog and steep face, fixed in the train frame
    fl = point((fx + .16, -.42, .16), 0, (1, .74, .42), .05, T)
    bake_energy(fl, lambda t: sum(38 * math.exp(-((t - h - .01) / .055) ** 2) for h in hits))
    for i, h in enumerate(hits):                                                             # short burst that dies at the contact point
        o = empty((fx, -.19, .07), T); bake(o, scale=lambda t, h=h: (max(.001, 1 - smooth(h + .14, h + .27, t)),) * 3)
        sparks((0, 0, 0), h, h + .04, 18, (1, .62, .22), (.25, -.7, .9), 1.7, .55, i, o, .008)
    # warm light that reaches the steep faces, which look away from the key light
    w = point((-.15, -.80, .26), 0, (1, .80, .54), .10, T); bake_energy(w, lambda t: 14 * smooth(0, .25, t))
    bob = lambda t: sum(ring(t - h, .04, 3, 6) for h in hits)
    rider(T, .42, lambda t: (bob(t), 0, -.5), HERO); rider(T, -1.05, lambda t: (bob(t), 0, -.4), FRIEND)
    p = E["chainpass"]; l = point((.35, 1.0, 1.0), 0, (1, .70, .40), .15, T); bake_energy(l, lambda t: 8 + 26 * smooth(p - .7, p, t))
    dust((-.3, -.5, .4), (.9, .4, .8), 18, col=(1, .8, .55), size=.004)
    # starts on the closing frame of the film, recoils at once, then looks slightly from uphill so the steep face and the contact stay visible
    camkeys([(0, HOOK0), (.20, (-.55, 0, .12, 3.0, .20, .12)), (1.7, (-.55, 0, .13, 2.85, .30, .10)), (D + .3, (-.54, 0, .14, 3.05, .14, .13))], 45, 1.3, lambda t: (-.60, -.15, .15), .003,
            lambda t: .011 * sum(math.exp(-14 * (t - h)) for h in hits if t >= h))


def shot_ride(D, E):
    world((.62, .76, .88), .85, (.10, .32, .66)); T = empty((0, 0, 0), None, (0, -TH, 0))
    sd, per = E["snapdown"], (E["snapdown"] - E["under"]) / 2
    s = lambda t: SL + P / per * (t - sd)
    G = rack(T, s, -8, 7, CREAMP()); car(T, s); dog(T, lambda t: dog_rot(s(t))); park((.22, .42, .16), (.30, .52, .28), (.92, .94, .96))
    cl = [sd - per * i for i in range(4)]; clacks(T, cl, 30, 14)
    r = E["reveal"]; op = lambda t: 2.72 * smooth(r - .55, r + .32, t)                       # skirt opens like a doll's house
    for sg in (-1, 1):
        d = empty((sg * 1.03, -.48, 0), T); bake(d, rot=lambda t, sg=sg: (0, 0, sg * op(t)))
        box((1.0, .05, .84), (-sg * .51, 0, .58), TEAL(), d, .02); box((.86, .02, .70), (-sg * .51, .03, .58), CREAMP(), d, .01)
        box((.80, .02, .06), (-sg * .51, -.03, .82), CREAMP(), d, .008); ball(.045, (-sg * .92, -.05, .58), BRASS(), d, n=14)
        for z in (.30, .86): cyl(.035, .14, (0, 0, z), BRASS(), d, n=12)
    u = E["under"]
    dn = lambda t: .34 * smooth(u - .25, u + .25, t) * (1 - smooth(sd - .9, sd - .5, t)) + .28 * smooth(sd - .05, sd + .2, t)
    bob = lambda t: sum(ring(t - c, .05, 3, 6) for c in cl)
    a = rider(T, .42, lambda t: (dn(t) + bob(t), .04 * math.sin(2 * t), -.62), HERO)
    b = rider(T, -1.05, lambda t: (.7 * dn(t - .15) + bob(t), .05 * math.sin(2 * t + 1), -.50), FRIEND)
    a.blink([1.2, 3.1]); b.blink([.9, 2.6]); a.brow(lambda t: (.02 * smooth(u, u + .2, t), .05)); b.brow(lambda t: (.015, -.05))
    rig((-.1, 0, 1.4), 2.1, 1.25, (1, .92, .78), (.65, .82, 1), (1, .85, .62)); area((-.8, -3.0, .3), (-.3, 0, .4), 95, (1, .90, .75), 1.0)
    camkeys([(0, (-.30, 0, .42, 3.3, .30, .06)), (1.45, (-.18, 0, 1.28, 7.9, .10, .10)), (2.6, (-.20, 0, 1.22, 7.4, -.06, .09)), (sd + .1, (-.34, 0, .98, 5.9, -.20, .05)), (D + .3, (-.32, 0, 1.00, 5.7, -.26, .05))],
            45, 3.2, lambda t: (-.35, 0, .6), .004, lambda t: .006 * sum(math.exp(-10 * (t - c)) for c in cl if t >= c))


def shot_catch(D, E):
    th = .22; world((.90, .58, .36), .58, (.20, .36, .62)); T = empty((0, 0, 0), None, (0, -th, 0))
    b, sl, hd = E["break"], E["slip"], E["hold"]; im = lerp(sl, hd, .62); s0, v = R * math.cos(A0), .80; st = sl - .14
    top = .265 + v * b + v * (st - b) / 2
    def rel(t):
        """Distance between dog and the tooth that will catch it."""
        if t < b: return .265 + v * t
        if t < st: x = t - b; return .265 + v * b + v * x - v * x * x / (2 * (st - b))
        if t < sl: return top
        if t < im: return top * (1 - ((t - sl) / (im - sl)) ** 1.8)
        x = t - im; return .06 * math.exp(-5.5 * x) * abs(math.sin(8 * x))
    s = lambda t: s0 + rel(t)
    G = rack(T, s, -5, 7, mat("paint", (.07, .26, .27), .45)); car(T, s, False); dog(T, lambda t: dog_rot(s(t), 0))
    park((.34, .34, .15), (.52, .40, .30), (1, .82, .68), True, -3.4)
    # dark guard behind the teeth and bright worn edges on the steep faces: the gap and the contact read clearly
    box((13 * P, .04, .40), (.5 * P, .32, .13), mat("paint", (.012, .045, .055), .5), G, .01)
    worn = own("wornedge", (.95, .84, .62), 1., .55, .3)
    for i in range(-4, 6):
        box((.012, .10, .24), (i * P + .007, -.225, .125), worn, G, 0); box((.026, .010, .25), (i * P - .014, -.285, .125), worn, G, 0)
    # lift chain in three pieces: slack tail, loose end on the clasp, upper run that keeps going
    box((.13, .10, .46), (.62, .5, .78), DARK(), T, .02); disc(.13, .15, DARK(), T, (.60, .47, .55), 24)
    dr = lambda t: max(0, t - b)
    A = empty((.60, .5, .55), T); chain(A, -4.8, 16); bake(A, rot=lambda t: (0, -.10 * smooth(b, b + .5, t) + ring(dr(t), .03, 3, 4), 0))
    B = empty((.60, .5, .55), T); chain(B, 0, 1); torn(B, .30, 1); bake(B, rot=lambda t: (0, 1.32 * smooth(b, b + .34, t) + ring(max(0, dr(t) - .3), .35, 1.6, 2.6), 0))
    C = empty((0, .5, .55), T); torn(C, 1.20, -1); chain(C, 1.20, 14)
    bake(C, loc=lambda t: (.012 * wob(t, 3, 14) * smooth(0, b, t) + (.55 * (1 - math.exp(-9 * dr(t))) + v * t - (rel(t) - rel(0)) if t > b else 0), .5, .55 + ring(dr(t), .10, 4, 3)))
    sparks((1.05, .40, .55), b, b + .12, 34, (1, .66, .26), (0, -.8, .6), 2.0, .9, 3, T, .009)
    l = point((1.05, .05, .60), 0, (1, .78, .50), .06, T); bake_energy(l, lambda t: 6 + 75 * math.exp(-((t - b - .03) / .09) ** 2))
    # impact: flash and sparks at the contact, then a steady warm light on the held tooth
    clacks(T, [im], 55, 26, -s0)
    g = point((-.38, -.62, .22), 0, (1, .80, .52), .08, T); bake_energy(g, lambda t: 5 * smooth(sl, im, t) + 4 * smooth(im, im + .5, t) + 60 * math.exp(-((t - im - .02) / .07) ** 2))
    x = lambda t: max(0, t - im)
    fear = lambda t: smooth(b, b + .2, t) * (1 - smooth(im + .5, hd, t))
    f1 = rider(T, .42, lambda t: (-.10 * fear(t) + ring(x(t), .26, 1.3, 3.2), .0, -.62 + .10 * smooth(b, b + .3, t)), HERO, arms=lambda t: (-1.0 - .06 * fear(t), .10))
    f2 = rider(T, -1.05, lambda t: (-.10 * fear(t) + ring(x(t) - .05, .26, 1.3, 3.2), .0, -.50), FRIEND, arms=lambda t: (-1.0 - .06 * fear(t), .10))
    for f in (f1, f2): f.brow(lambda t: (.045 * fear(t), .22 * fear(t))); f.blink([.2, hd - .3], lambda t: 1 + .18 * fear(t))
    rig((0, 0, 1.4), 2.1, 1.08, (1, .84, .62), (.62, .78, 1), (1, .62, .32)); area((-.8, -3.0, .2), (-.3, 0, .4), 48, (1, .88, .72), 1.0)
    def sh(t):
        """Camera follows the track more than the car, so the car is seen sliding back; zero once the dog holds."""
        k = -.6 * rel(t) * smooth(b + .12, sl, t); return (k * math.cos(th), k * math.sin(th))
    # both riders and the open gap first, then a push onto the contact, seen from uphill so the steep face shows
    camkeys([(0, (.40, 0, 1.42, 4.7, .20, .03)), (b + .12, (.38, 0, 1.44, 4.6, .17, .04)), (sl + .10, (-.17, 0, .88, 6.4, .22, .07)), (im - .04, (-.40, 0, .03, 3.35, .28, .12)), (hd + .1, (-.41, 0, .05, 3.2, .33, .11)), (D + .3, (-.40, 0, .09, 3.5, .27, .09))],
            45, 3.2, lambda t: vlerp((.5, .2, .9), (-.68, -.16, .02), smooth(b + .2, im - .3, t)), .004, lambda t: (.026 * math.exp(-9 * (t - im)) if t >= im else 0) + (.012 * math.exp(-9 * (t - b)) if t >= b else 0), sh)


def shot_six(D, E):
    world((.70, .82, .90), .85, (.08, .36, .74)); th, K, SP = .80, .48, P * 7 / 6; T = empty((0, 0, 0), None, (0, -th, 0)); T.scale = (K, K, K)
    c, n = E["cable"], E["count"]; go = c - .12
    def s(t): x = max(0, t - go); return .35 + 1.55 * (x - .25 * (1 - math.exp(-x / .25)))
    rack(T, s, -7, 12, CREAMP(), True)
    cols = (TEAL(), mat("paint", (.80, .52, .12), .4), mat("paint", (.10, .30, .50), .4)); X0 = 3.1
    for i in range(6):                                                                      # six dogs, each behind its own hatch
        x = X0 - i * SP; dog(T, lambda t, x=x: dog_rot(s(t) + x), x)
        to = c + .10 + i * (n - c - .35) / 6; h = empty((x - .28, -.50, 1.02), T); bake(h, rot=lambda t, to=to: (-2.92 * smooth(to, to + .32, t) + ring(t - to - .32, .16, 3, 6), 0, 0))
        box((SP - .05, .05, .88), (0, 0, -.45), cols[i // 2], h, .02); box((SP - .22, .02, .70), (0, .03, -.45), CREAMP(), h, .01); ball(.05, (0, -.05, -.78), BRASS(), h, n=12)
    specs = [HERO, FRIEND, dict(coat=(.16, .42, .22), pants=(.05, .06, .10), hair=(.45, .26, .08)), dict(coat=(.78, .70, .56), pants=(.12, .08, .05), skin=(.36, .19, .12)), dict(coat=(.36, .22, .50), pants=(.05, .06, .10), hair=(.02, .015, .012)), dict(coat=(.08, .36, .38), pants=(.10, .07, .05), hair=(.30, .14, .05))]
    for j in range(3):
        xc = X0 - .28 - (2 * j + .5) * SP; m = cols[j]
        box((2 * SP - .10, 1.5, .12), (xc, .30, 1.06), DARK(), T, .02); box((2 * SP - .10, .06, .58), (xc, -.45, 1.38), m, T, .03); box((2 * SP - .10, .06, .58), (xc, 1.04, 1.38), m, T, .03)
        cyl(.045, 2 * SP - .12, (xc, -.45, 1.69), BRASS(), T, (0, math.pi / 2, 0), 12); box((.16, .2, .12), (xc - SP, .3, 1.02), STEEL(), T, .02)
        for sg in (-1, 1):
            x = xc + sg * SP / 2 - .12; box((.16, 1.0, .95), (x - .42, .33, 1.68), NAVY(), T, .06); box((.60, 1.0, .26), (x, .33, 1.24), NAVY(), T, .05)
            f = rider(T, x, lambda t, i=j * 2 + sg: (.08 * math.sin(3 * t + i) - .16 * smooth(go, go + .3, t) * (1 - smooth(go + .5, go + 1.1, t)), 0, -.62), specs[2 * j + (0 if sg > 0 else 1)], .88, 1.2, None, .33, "cap")
            wheel(T, xc + sg * .95, s)
    prism([(3.52, 1.0), (4.12, 1.0), (4.26, 1.22), (3.98, 1.56), (3.52, 1.68)], 1.5, TEAL(), T, (0, .30, 0), bevel=.04)
    box((.40, .22, .12), (4.02, 0, .86), STEEL(), T, .02); cyl(.05, .5, (4.16, 0, .82), BRASS(), T, (math.pi / 2, 0, 0), 14)
    # grey catch car on its taut cable
    q = empty((0, 0, 0), T); bake(q, loc=lambda t: (1.7 * (1 - smooth(-.3, c - .42, t)) - .02 * smooth(go, go + .1, t), 0, ring(t - go, .05, 6, 5)))
    prism([(4.55, .42), (5.85, .42), (6.05, .60), (5.70, .98), (4.75, 1.06), (4.55, .90)], .80, mat("paint", (.40, .43, .45), .4), q, bevel=.04)
    prism([(4.70, .55), (5.72, .55), (5.60, .86), (4.80, .92)], .84, STEEL(), q, bevel=.02)
    for x in (4.85, 5.60): disc(.20, .98, DARK(), q, (x, 0, .42), 28); disc(.08, 1.04, BRASS(), q, (x, 0, .42), 16)
    hk = empty((4.62, 0, .92), q); bake(hk, rot=lambda t: (0, .75 * (1 - smooth(c - .45, c - .22, t)), 0))
    prism([(.06, -.06), (.06, .08), (-.62, .08), (-.62, -.22), (-.52, -.22), (-.40, -.04)], .16, STEEL(), hk, bevel=.015); disc(.08, .26, BRASS(), hk, n=16)
    cyl(.055, 14, (12.9, 0, .72), STEEL(), q, (0, math.pi / 2, 0), 12); cyl(.10, .4, (6.1, 0, .72), BRASS(), q, (0, math.pi / 2, 0), 16)
    sparks((4.2, -.15, .85), c - .22, c - .12, 16, (1, .7, .3), (0, -1, .6), 2., .7, 2, T, .014)
    park((.20, .44, .18), (.28, .54, .32), (.95, .96, .97), False)
    rig((0, 0, .8), 2.0, 1.35, (1, .94, .82), (.62, .82, 1), (1, .88, .66)); area((-.6, -4.4, -2.0), (0, 0, .2), 330, (1, .92, .80), 1.6)
    def pt(x, z, d, az, el): a = tw(th, x, z); return (a[0] * K, 0, a[1] * K, d, az, el)
    camkeys([(0, pt(3.7, .5, 4.9, -.42, -.16)), (c - .1, pt(3.4, .5, 5.2, -.34, -.17)), (n - .35, pt(-.2, .3, 8.6, -.20, -.18)), (D + .3, pt(-.3, -.1, 6.5, -.02, -.20))], 45, 4., None, .004)


def shot_quiet(D, E):
    world((.55, .56, .48), .75, (.70, .72, .62)); th = .10; T = empty((0, 0, 0), None, (0, -th, 0)); p, so = E["pad"], E["soft"]
    tc, stp, go = .55, .90, so - .84
    # the train creeps one tooth further, the shoe drops behind the steep face at `so`, then the train settles back onto it at `ct`
    SQ = .15; tf = so - .10; ct = so + .38; s1, s2 = SL + 1.2 * (stp - tc) + .10, 2.21
    top, low = pad_rot(2.17), pad_rot(2.10, False)
    sc = P + (.785 + .08 * (1 - SQ)) * math.cos(low) + .66 * math.sin(low)                   # sole corner touches the steep face here
    def s(t):
        if t < stp: return SL + 1.2 * (t - tc)
        if t < go: return SL + 1.2 * (stp - tc) + .10 * (1 - math.exp(-(t - stp) / .0833))
        a = lerp(s1, s2, smooth(go, go + (tf - go) / .863, t))
        return lerp(a, sc, clamp((t - so - .08) / (ct - so - .08)) ** 1.7)
    def shoe(t):
        if t < tf: return pad_rot(min(s(t), 2.17))
        return max(pad_rot(max(s(t), 2.10), False), top * (1 - clamp((t - tf) / .12) ** 2))
    lf = lambda t: smooth(stp + .02, p - .34, t) * (1 - smooth(p + .28, go + .12, t))
    def ro(t): return lerp(dog_rot(s(t)) if t < p else shoe(t), .62, lf(t))
    G = rack(T, s, -3, 7, mat("paint", (.10, .30, .28), .45)); chassis(T, s); e = dog(T, ro)
    for x in (-1.05, .42): box((.9, 1.05, .34), (x, .36, 1.30), NAVY(), T, .06); box((.92, .03, .05), (x, -.18, 1.32), CREAMP(), T, .01)
    # cream nylon shoe, pushed on by a gloved hand
    ux, uz = -.785, -.62; k = lambda t: smooth(p - .42, p + .06, t); cr = mat("vinyl", (.88, .76, .54), .6)
    pad = empty((ux, 0, uz), e); q = lambda t: math.exp(-((t - so - .02) / .08) ** 2)
    pr = lambda t: SQ * smooth(ct - .07, ct + .03, t) + ring(t - ct - .03, .035, 3.5, 6)     # squeezed between dog and steep face
    bake(pad, loc=lambda t: (ux + ux * 2.2 * (1 - k(t)), 0, uz + uz * 2.2 * (1 - k(t)) - .01 * q(t)), scale=lambda t: (1 + .09 * q(t) - pr(t), 1 + .10 * q(t) + .6 * pr(t), 1 - .15 * q(t) + .4 * pr(t)))
    prism([(-.045, -.07), (.10, -.045), (.24, .055), (.22, .27), (.18, .30), (-.05, .30), (-.08, .27), (-.08, -.04)], .44, cr, pad, bevel=.035)
    for a, z in ((.03, .20), (.12, .08)): disc(.030, .46, BRASS(), pad, (a, 0, z), 14)
    box((.27, .455, .03), (.065, 0, .275), mat("vinyl", (.66, .50, .28), .6), pad, .01)
    hd = empty((ux, 0, uz), e); bake(hd, loc=lambda t: (lambda w: (ux + ux * w, 0, uz + uz * w))(2.2 * (1 - k(t)) + 3.4 * smooth(p + .10, p + .48, t)))
    gl, sv = mat("vinyl", (.62, .42, .20), .6), mat("vinyl", (.10, .30, .50), .5)
    ball(.20, (ux * .36, 0, uz * .36 + .06), gl, hd, (1.1, 1.1, .95)); capsule(.17, .22, 1.7, (ux * .58, 0, uz * .58 + .06), sv, hd, (0, .902, 0)); cyl(.21, .12, (ux * .58, 0, uz * .58 + .06), cr, hd, (0, .902, 0), 24)
    for y in (-.25, .25): capsule(.062, .052, .24, (ux * .30, y, uz * .30 + .08), gl, hd, (0, .902 - math.pi, 0), 14)
    clacks(T, [tc], 46, 26)
    for t0, big in ((so, .22), (so + .12, .15), (ct, .20)):                                  # only small ripples this time, centred on the contact
        o = tube([(math.cos(a * .2618), 0, math.sin(a * .2618)) for a in range(25)], .035, own("ripple", (.95, .88, .70), .40, .5, .4), T, 8); o.location = (-.90, -.32, .06)
        bake(o, scale=lambda t, t0=t0, big=big: (lambda x: (x, x, x))(.05 + big * smooth(t0, t0 + .36, t) if t0 < t < t0 + .40 else 0.))
    # tiled maintenance bay
    box((16, .2, 12), (0, 2.75, 1), mat("concrete", (.60, .58, .46), .85, scale=2), None, 0)
    for i in range(9):
        for j in range(9): box((.50, .06, .50), (-2.16 + (i - 1) * .54, 2.62, -1.7 + j * .54), mat("paint", (.30, .50, .42) if (i + j) % 2 else (.36, .56, .47), .35), None, .015)
    box((5, .5, .08), (0, 2.35, 1.42), WOOD(), None, .015)
    for i in range(9): x = -1.9 + i * .48; h = (.30, .44, .24)[i % 3]; cyl(.15, h, (x, 2.32, 1.46 + h / 2), (cr, BRASS(), TEAL())[i % 3], n=24); cyl(.17, .035, (x, 2.32, 1.48 + h), DARK() if i % 3 else WOOD(), n=24)
    box((14, 6, .2), (0, 0, -3.2), mat("concrete", (.40, .36, .28), .8), None, 0)
    rig((-.45, 0, .4), 1., 1.75, (1, .92, .80), (.75, .90, 1), (1, .84, .60)); area((0, -.2, 3.6), (0, 2.6, .6), 170, (1, .92, .78), 2.0); point((-.9, .75, .75), 9, (1, .75, .45), .12, T)
    g = point((-.55, -.85, .30), 0, (1, .84, .60), .12, T); bake_energy(g, lambda t: 9 * smooth(go, so, t))
    dust((-.4, -.5, .4), (.9, .4, .8), 16, col=(1, .9, .7), size=.004)
    camkeys([(0, (-.34, 0, .30, 3.3, -.62, .26)), (p - .4, (-.42, 0, .34, 3.1, -.40, .16)), (p + .3, (-.58, 0, .34, 3.2, -.16, .10)), (so, (-.64, 0, .18, 3.15, .10, .09)), (D + .3, (-.66, 0, .16, 2.95, .18, .10))], 45, 1.8, lambda t: (-.65, -.18, .15), .003,
            lambda t: .012 * math.exp(-12 * (t - tc)) if t >= tc else 0)


def workshop():
    """Inventor's room: plank wall, window, tools, shelf, bench."""
    w, d = WOOD((.46, .25, .10)), WOOD((.22, .11, .045))
    for i in range(13): box((.58, .10, 7), (-3.6 + i * .60, 3.2, 1.4), w if i % 2 else WOOD((.40, .21, .085)), None, .02)
    box((14, 12, .2), (0, 0, -1.65), WOOD((.26, .13, .055)), None, 0)
    for z in (-.3, 3.5): box((9, .12, .16), (0, 3.1, z), d, None, .02)
    box((1.6, .04, 1.9), (1.15, 3.12, 2.1), mat("emit", (.60, .78, .95), emit=1.25), None, 0)
    for a in (-.82, 0, .82): box((.09, .12, 2.05), (1.15 + a, 3.05, 2.1), CREAMP(), None, .01)
    for z in (1.1, 2.1, 3.1): box((1.72, .12, .09), (1.15, 3.05, z), CREAMP(), None, .01)
    box((1.9, .30, .08), (1.15, 2.95, 1.02), CREAMP(), None, .015)
    box((1.9, .40, .07), (-1.35, 2.9, 2.55), d, None, .01)
    for i in range(6): h = (.32, .22, .40)[i % 3]; x = -2.15 + i * .32; cyl(.10, h, (x, 2.85, 2.59 + h / 2), (BRASS(), TEAL(), CREAMP())[i % 3], n=20)
    for i in range(5):                                                                      # hanging tools
        x = -2.1 + i * .38; box((.07, .05, .52), (x, 3.08, 1.75), WOOD((.55, .32, .14)), None, .02); (box((.24, .07, .12), (x, 3.06, 2.03), STEEL(), None, .02) if i % 2 else prism([(-.05, 0), (.05, 0), (.03, .34), (-.03, .34)], .03, STEEL(), None, (x, 3.06, 1.98)))
    gear(.34, .08, 16, BRASS(), None, (-2.2, 3.05, 1.05)); gear(.22, .08, 11, STEEL(), None, (-1.66, 3.05, 1.12))
    box((5.0, 1.75, .14), (0, .05, -.07), WOOD((.50, .28, .12)), None, .03); box((4.8, .08, .22), (0, -.74, -.25), d, None, .02)
    for x in (-2.2, 2.2):
        for y in (-.65, .75): box((.18, .18, 1.45), (x, y, -.85), d, None, .02)
    cyl(.012, 2.2, (-.25, 1.0, 3.75), DARK(), n=8); lathe([(.36, 0), (.33, .06), (.12, .26), (.05, .34)], TEAL(), None, (-.25, 1.0, 2.55), n=32); ball(.12, (-.25, 1.0, 2.56), mat("emit", (1, .74, .40), emit=5.), n=16)
    point((-.25, .7, 2.35), 85, (1, .72, .40), .15)
    box((.62, .44, .012), (-.62, -.46, .008), mat("paint", (.80, .74, .60), .7), None, .003, (0, 0, .2)); cyl(.022, .5, (-.35, -.52, .035), mat("vinyl", (.85, .55, .10), .4), None, (0, math.pi / 2, .5), 6)
    for i, a in enumerate((.95, 1.12, 1.05)): disc(.06, .05, (BRASS(), STEEL(), BRASS())[i], None, (a, -.45 - .1 * i, .06), 6)


def shot_track(D, E):
    world((.42, .30, .18), .65, (.55, .42, .28)); workshop(); th = .16; T = empty((0, 0, .42), None, (0, -th, 0)); g, cl = E["grab"], E["clamp"]; b = E["row"] - .15
    q, xp, zc = .36, -.5, .44; xh = xp + .355
    def c(t):
        if t < b: return .42 - .26 * (b - t)
        if t < g: return .42 * (1 - clamp((t - b - .05) / (g - b - .05)) ** 1.7)
        x = t - g; return .035 * math.exp(-5 * x) * abs(math.sin(9 * x))
    # wooden model track, front half cut away
    wd, lt = WOOD((.55, .31, .13)), WOOD((.66, .42, .20))
    box((4.2, .10, .34), (.1, .34, .14), wd, T, .015); box((4.2, .05, .04), (.1, .34, .325), BRASS(), T, .006); box((4.2, .40, .06), (.1, .12, -.05), lt, T, .01); box((4.2, .07, .09), (.1, -.32, -.05), wd, T, .012)
    for i in range(11): box((.10, .74, .06), (-1.85 + i * .39, .0, -.11), wd, T, .01)
    for x in (-1.3, -.45, .5, 1.45):
        h = .28 + x * .16
        for y in (-.30, .32): box((.10, .10, h), (x, y, h / 2), wd, None, .012)
        box((.08, .56, .07), (x, 0, h * .5), lt, None, .01)
    # chain with cross pins
    A = empty((0, 0, 0), T); bake(A, loc=lambda t: (c(t), 0, 0)); B = empty((0, 0, 0), T); bake(B, loc=lambda t: (c(t) if t < b else .42 + 2.2 * (t - b) + 3 * (t - b) ** 2, 0, .0))
    def links(o, k0, k1):
        for k in range(k0, k1 + 1):
            x = xh + k * q; cyl(.036, .40, (x, -.01, zc), STEEL(), o, (math.pi / 2, 0, 0), 16); disc(.055, .03, DARK(), o, (x, -.20, zc), 16)
            if k < k1: prism(rrect(q + .13, .15, .07, 5), .04, STEEL(), o, (x + q / 2, .13 + (.04 if k % 2 else 0), zc), bevel=.007)
    links(A, -6, 3); links(B, 4, 9); torn(A, xh + 3 * q, 1, .13, zc); torn(B, xh + 4 * q, -1, .13, zc)
    gr = empty((2.1, .16, .20), T); bake(gr, rot=lambda t: (0, (.26 * t if t < b else .26 * b + 2.5 * (t - b)) / .24, 0)); gear(.28, .08, 12, DARK(), gr); disc(.09, .14, BRASS(), gr, n=20)
    sparks((xh + 3.5 * q + .42, 0, zc), b, b + .1, 22, (1, .68, .28), (0, -.8, .6), 1.5, .6, 5, T, .007)
    # the dog that lives on the track: rear drops, hooked front rises
    dg = empty((xp, 0, .14), T); up = lambda t: smooth(g - .60, g - .29, t)
    bake(dg, rot=lambda t: (0, .42 * (1 - up(t)) + .035 * math.sin(26 * t) * smooth(b, b + .1, t) * (1 - up(t)) + ring(t - g, .05, 5, 7), 0))
    prism([(-.48, -.10), (-.10, -.12), (.10, -.12), (.30, .0), (.45, .09), (.45, .17), (.335, .185), (.318, .40), (.27, .43), (.20, .41), (.12, .15), (-.10, .12), (-.48, .07)], .17, SAFE(), dg, bevel=.016)
    box((.15, .21, .19), (-.42, 0, -.015), SAFE(), dg, .02); disc(.085, .22, BRASS(), dg, n=24); disc(.045, .30, STEEL(), dg, n=6)
    for y in (-.17, .17): prism([(-.13, -.17), (.13, -.17), (.05, .04), (-.05, .04)], .05, STEEL(), T, (xp, y, .13), bevel=.01)
    # toy car clamped to the chain
    C = empty((0, 0, 0), T); bake(C, loc=lambda t: (c(t), 0, 0), rot=lambda t: (0, ring(t - g, .035, 3, 4), 0)); cx = .36
    box((.92, .70, .07), (cx, .06, .755), lt, C, .015); box((.92, .02, .075), (cx, -.295, .755), BRASS(), C, .005)
    prism([(-.46, 0), (.40, 0), (.52, .10), (.46, .24), (.22, .32), (.10, .22), (-.30, .22), (-.46, .36)], .60, TEAL(), C, (cx, .08, .79), bevel=.025); prism([(-.38, .05), (.36, .05), (.43, .11), (.38, .19), (.20, .24), (.12, .15), (-.38, .15)], .02, CREAMP(), C, (cx, -.23, .79), bevel=.006)
    lathe([(.001, .0), (.13, .0), (.15, .10), (.09, .27), (.001, .29)], mat("vinyl", (.90, .50, .06), .5), C, (cx - .10, .04, .98), n=24); ball(.145, (cx - .10, .04, 1.36), mat("vinyl", (.78, .45, .30), .42), C); ball(.152, (cx - .11, .06, 1.39), mat("vinyl", (.05, .025, .015), .4), C, (1, 1, .85))
    for a in (-.30, .30):
        w = empty((cx + a, .34, .465), C); bake(w, rot=lambda t: (0, c(t) / .12, 0)); disc(.12, .08, DARK(), w, n=28); disc(.05, .12, BRASS(), w, n=16); box((.05, .05, .26), (cx + a, .30, .62), STEEL(), C, .01)
    px = xh + q; sq = lambda t: .045 * (1 - smooth(cl - .22, cl + .04, t)) * smooth(g + .3, g + .9, t)       # big grey clamp, one last squeeze
    box((.44, .40, .10), (px, -.10, .69), mat("paint", (.42, .45, .47), .4), C, .02)
    for sg in (-1, 1):
        j = empty((px, 0, 0), C); bake(j, loc=lambda t, sg=sg: (px + sg * sq(t), 0, 0))
        pl = [(.036, .36), (.09, .29), (.20, .33), (.23, .50), (.20, .68), (.06, .68), (.05, .52), (.036, .48)]
        prism(pl if sg > 0 else [(-a, z) for a, z in pl][::-1], .30, mat("paint", (.42, .45, .47), .4), j, (0, -.12, 0), bevel=.014); disc(.036, .33, BRASS(), j, (sg * .135, -.12, .56), 6); disc(.026, .33, DARK(), j, (sg * .135, -.12, .41), 12)
    cyl(.028, .66, (px, -.30, .60), BRASS(), C, (0, math.pi / 2, 0), 12)
    for sg in (-1, 1): cyl(.065, .06, (px + sg * .30, -.30, .60), STEEL(), C, (0, math.pi / 2, 0), 6)
    # John Miller stand-in, behind his bench
    box((1.1, .7, 1.1), (-.78, 1.40, -1.0), WOOD(), None, .03); fe = empty((-.78, 1.38, -.45)); fe.scale = (1.5, 1.5, 1.5)
    f = person((0, 0, 0), (.34, .22, .12), hair=(.20, .12, .07), pants=(.08, .07, .06), shirt=(.82, .78, .68), hat="bowler", parent=fe, yaw=.30)
    joy = lambda t: smooth(g, g + .25, t)
    f.arms(lambda t: {"L": (lerp(-.75, -1.0, joy(t)) + .05 * math.sin(3 * t), .30), "R": (-1.15 - .20 * math.sin(2.2 * t) * (1 - joy(t)), .35 + .9 * joy(t))})
    bake(f.head, rot=lambda t: (.22 - .10 * joy(t) + ring(t - g, .10, 2, 3), .05 * math.sin(1.7 * t), .22 - .30 * smooth(b, b + .3, t) + .28 * smooth(cl - .5, cl, t))); f.blink([.8, 2.0, 4.3]); f.brow(lambda t: (.035 * smooth(b, b + .1, t), .10 * (1 - joy(t))))
    rig((0, 0, .9), 1.4, 1.35, (1, .86, .64), (.70, .84, 1), (1, .72, .40)); area((1.1, 2.6, 2.6), (0, 0, .6), 120, (.70, .85, 1), 1.2)
    l = point((xh, -.75, .75), 0, (1, .82, .58), .08); bake_energy(l, lambda t: 5 + 9 * smooth(b, b + .3, t) + 45 * math.exp(-((t - g - .02) / .08) ** 2)); l2 = point((.30, -.95, 1.05), 0, (1, .90, .74), .1); bake_energy(l2, lambda t: 22 * smooth(cl - .4, cl, t))
    sparks((xh, -.12, zc), g, g + .07, 18, (1, .68, .28), (.2, -.8, .7), 1.4, .5, 8, T, .006); dust((0, -.4, 1.2), (1.4, .5, .9), 22, col=(1, .85, .6), size=.005)
    camkeys([(0, (.02, 0, .92, 5.9, .30, .16)), (b - .2, (.16, 0, .90, 5.5, .12, .12)), (g - .25, (-.16, 0, .72, 3.7, -.10, .08)), (g + .55, (-.12, 0, .74, 3.4, -.14, .07)), (cl, (.10, 0, .92, 3.3, .16, .05)), (D + .3, (.10, 0, .94, 3.7, .24, .07))], 45, 3.2, lambda t: (0, 0, .8), .004,
            lambda t: .010 * math.exp(-10 * (t - g)) if t >= g else 0)


def shot_close(D, E):
    li, rd = E["listen"], E["ready"]
    # the last full drop lands about .8 s before the cut, seats and holds; then the dog climbs to the crest where the hook begins
    beats = [(.20, .42), (li + .24, li + .50), (rd - .07, rd + .18), (D - .86, D - .60)]
    s = lambda t: close_beat(t, beats, D)[0]
    T = hook_train(s, lambda t: close_beat(t, beats, D)[1], -9, 4, -11., 4., -14., 4.2)
    hits = [b[0] + .07 for b in beats]; fx = -R * math.cos(A0); k = lambda t: smooth(li - .35, li + .12, t)
    fl = point((fx + .16, -.42, .16), 0, (1, .74, .42), .05, T)
    bake_energy(fl, lambda t: sum(40 * math.exp(-((t - h - .01) / .06) ** 2) for h in hits))
    for i, h in enumerate(hits[2:]):                                                         # short burst that dies at the contact point
        o = empty((fx, -.19, .07), T); bake(o, scale=lambda t, h=h: (max(.001, 1 - smooth(h + .14, h + .27, t)),) * 3)
        sparks((0, 0, 0), h, h + .04, 18, (1, .62, .22), (.25, -.7, .9), 1.7, .55, i, o, .008)
    # warm light on the steep face during the last drop, gone again at the cut like in the first frame of the hook
    w = point((-.15, -.80, .26), 0, (1, .80, .54), .10, T); bake_energy(w, lambda t: 15 * smooth(rd - .3, rd + .3, t) * (1 - smooth(D - .35, D - .04, t)))
    f = rider(T, .42, lambda t: (.10 * k(t) + sum(ring(t - h, .03, 3, 6) for h in hits), .34 * k(t) + .03 * math.sin(3 * t), -.72 - .18 * k(t)), HERO,
              arms=lambda t: {"L": (-1.0, .10), "R": (lerp(-1.0, -.35, k(t)), lerp(.10, 2.35, k(t)))})
    f.blink([.45, 1.5], lambda t: 1 + .12 * k(t)); f.brow(lambda t: (.035 * k(t), -.06 * k(t)))
    rider(T, -1.05, lambda t: (.05 * math.sin(2 * t), 0, -.45), FRIEND)
    l = point((.9, -1.5, 3.1), 0, (1, .80, .55), .15, T); bake_energy(l, lambda t: 42 * (1 - smooth(rd - .8, rd + .4, t)))
    g = point((.35, 1.0, 1.0), 0, (1, .70, .40), .15, T); bake_energy(g, lambda t: 8)
    dust((-.3, -.5, 1.2), (1., .4, 1.6), 24, col=(1, .8, .55), size=.004)
    a = tw(TH, .46, 2.36); m = tw(TH, .02, 1.22); t0, t1 = li + .3, rd + .38
    path = [(0, (a[0], 0, a[1], 3.7, .42, .02)), (t0, (a[0] + .02, 0, a[1] + .02, 3.15, .30, .03))]
    # whole dog in frame from pivot to tip; the pivot sits where it sits in the first frame of the hook
    e0, e1 = (-.52, 0, .03, 3.05, .26, .13), (-.47, 0, .0, 2.8, .17, .11)
    def mv(t):
        if t < t0: return kf(t, path)
        x = smooth(t0, t1, t); p0 = path[1][1]; p1 = (m[0], 0, m[1], 3.2, .14, .12); p2 = vlerp(e0, e1, clamp((t - t0) / (D - t0)))
        return vlerp(vlerp(p0, p1, x), vlerp(p1, p2, x), x)
    tg = lambda t: mv(t)[:3]
    def lo(t): x, y, z, d, az, el = mv(t); return (x + d * math.sin(az) * math.cos(el), y - d * math.cos(az) * math.cos(el), z + d * math.sin(el))
    fz = tw(TH, .42, 2.6)
    camera(lo, tg, 45, 1.3, lambda t: vlerp((fz[0], -.05, fz[1]), (-.60, -.15, .15), smooth(li + .5, t1 - .1, t)), shake=.003,
           kick=lambda t: .010 * sum(math.exp(-14 * (t - h)) for h in hits if t >= h))

def pad_rot(s, down=True):
    """Swing of the dog wearing its nylon shoe, resting on the teeth with the real outline of the sole.
    down=True lowers it from above (riding the ramp up to the crest), down=False lifts it from below (lying behind the steep face)."""
    c = [(-.865, -.66), (-.83, -.69), (-.685, -.665), (-.545, -.565)]
    pts = [vlerp(a, b, i / 4) for a, b in zip(c, c[1:]) for i in range(5)]
    def clear(a):
        ca, sa = math.cos(a), math.sin(a)
        for x, z in pts:
            u = (s + x * ca + z * sa) / P
            if -x * sa + z * ca + ZP < H * (u - math.floor(u)): return False
        return True
    best = .64
    for i in range(321):
        a = .64 - .002 * i if down else .002 * i
        if down and not clear(a): return best
        if not down and clear(a): return a
        best = a
    return best

def hook_beat(t, beats):
    """Ratchet rhythm of the hook: climb the ramp, hop over the crest, slap down, sag back flush against the steep face, hold.
    beats = [(slap time, end of the hold), ...]. Returns (train position, swing of the dog)."""
    seat, top = R * math.cos(A0), A0 - math.asin((ZP - H) / R)
    i = min(len(beats) - 1, sum(1 for b in beats if t >= b[1])); m = i - 1; c = beats[i][0]
    base = m * P; high = base + CH + .03; a = c - .12
    hop = .09 * math.sin(math.pi * clamp((t - c + .20) / .11))
    if t < a:
        t0, s0 = (0., hook_s(0)) if i == 0 else (beats[i - 1][1], seat + base - P)
        x = clamp((t - t0) / (a - t0)); s = lerp(s0, high, (x + smooth(0, 1, x)) / 2)
        return s, dog_rot(s, m - 1) + hop
    x = clamp((t - c + .05) / .12); s = high - (high - base - seat) * x * x
    q = t - c - .07
    if q > 0: s += .03 * math.exp(-16 * q) * abs(math.sin(20 * q))
    r = max(dog_rot(s, m), top * (1 - clamp((t - a) / .12) ** 2)) + hop
    if t > c: r += .03 * math.exp(-14 * (t - c)) * abs(math.sin(22 * (t - c)))
    return s, r

def hook_train(s, rot, k0, k1, xa, xb, c0, c1):
    """Same set and light as night_train, with the swing of the dog given separately."""
    world((.03, .11, .13), .75, (.07, .22, .27)); T = empty((0, 0, 0), None, (0, -TH, 0))
    G = rack(T, s, k0, k1, mat("paint", (.04, .17, .19), .45)); night_yard(G, xa, xb); return_chain(T, G, s, c0, c1, k0, k1)
    car(T, s); dog(T, rot)
    rig((-.3, 0, .4), 1., 1.9); point((.55, .70, .80), 16, (1, .55, .20), .12, T); point((-1.0, .72, .72), 12, (1, .55, .20), .12, T)
    area((-2.4, -4.6, 4.2), (0, .3, 2.2), 330, (1, .84, .66), 1.6); area((3.0, -3.6, 3.0), (0, .3, 2.2), 150, (.5, .75, 1), 1.8)
    area((0, 1.5, 4.4), (0, 3.4, 1.0), 130, (.55, .85, 1), 2.5)
    return T

def close_beat(t, beats, D):
    """Ratchet rhythm of the closing shot. Same beats as the hook, then one last climb that ends exactly on the hook's first frame.
    Returns (train position, swing of the dog); at t = D the position is hook_s(0)."""
    n = len(beats); m = n - 2; t1 = beats[-1][1]; off = n * P
    if t < t1:
        s, r = hook_beat(t, beats)
        return s - off, r
    x = clamp((t - t1) / (D - t1)); s = lerp(m * P + R * math.cos(A0), hook_s(0) + off, (x + smooth(0, 1, x)) / 2)
    return s - off, dog_rot(s, m)
