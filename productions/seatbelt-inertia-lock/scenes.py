"""Scenes of seatbelt-inertia-lock, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
PET = (.025, .10, .12)
CHAR = (.065, .075, .08)
WOOD = (.27, .14, .065)
SKY = (.12, .23, .29)


def cabin(parent=None):
    paint = mat('paint', PET, .36)
    trim = mat('metal', (.22, .27, .28), .4)
    leather = mat('vinyl', (.16, .19, .19), .6)
    glass = glassy((.40, .66, .75), .16)
    box((2.6, 3.8, .18), (0, 0, .18), DARK(), parent, .05)
    box((2.6, 3.8, .13), (0, 0, 2.06), paint, parent, .04)
    for x in (-1.16, 1.16):
        for y in (-1.5, 1.45):
            box((.15, .18, 1.9), (x, y, 1.13), paint, parent, .04)
        box((.12, 3.1, .50), (x, 0, .52), paint, parent, .03)
        box((.055, 2.7, .035), (x, 0, 1.03), trim, parent, .01)
    box((2.25, .46, .34), (0, -1.35, .91), paint, parent, .10)
    box((2.13, .11, .13), (0, -1.60, 1.05), trim, parent, .03)
    for x in (-.65, -.34, .34, .65):
        box((.22, .025, .08), (x, -1.592, .96), DARK(), parent, .01)
    for x in (-.22, 0, .22):
        cyl(.045, .025, (x, -1.615, .93), BRASS(), parent, (math.pi / 2, 0, 0), 16)
    box((.75, .66, .16), (.35, .20, .55), leather, parent, .09)
    box((.75, .16, .82), (.35, .51, .93), leather, parent, .10, (-.12, 0, 0))
    box((.53, .15, .20), (.35, .53, 1.50), leather, parent, .08)
    for x in (.11, .35, .59):
        box((.015, .55, .015), (x, .18, .64), trim, parent, .005)
    for x in (-1.20, 1.20):
        box((.025, 2.68, .83), (x, 0, 1.49), glass, parent, .01)
    box((2.15, .035, .72), (0, -1.48, 1.51), glass, parent, .01)
    for x in (-.9, .9):
        box((.14, .25, .09), (x, -1.66, 1.08), BRASS(), parent, .02)
    tube([(-.35, -.98, .85), (-.35, -1.15, 1.07)], .035, STEEL(), parent)
    disc(.23, .035, DARK(), parent, (-.35, -1.17, 1.07))
    disc(.13, .04, trim, parent, (-.35, -1.20, 1.07))
    return paint


def wheels(parent=None):
    for x in (-1.23, 1.23):
        for y in (-1.15, 1.15):
            cyl(.38, .20, (x, y, .34), DARK(), parent, (0, math.pi / 2, 0), 32)
            cyl(.22, .21, (x, y, .34), STEEL(), parent, (0, math.pi / 2, 0), 24)
            for i in range(6):
                a = 2 * math.pi * i / 6
                ball(.028, (x + (.11 if x > 0 else -.11), y + .14 * math.cos(a), .34 + .14 * math.sin(a)), BRASS(), parent, n=10)


def driver(parent=None):
    f = person((.35, .12, .17), parent=parent, **HERO)
    sit(f)
    f.pose(L=(-.75, .35), R=(-.75, .35))
    return f


def belt(parent=None, fn=None):
    dark = mat('vinyl', CHAR, .75)
    p = [(.86, .40, 1.55), (.65, -.13, 1.18), (.35, -.18, .89), (.02, -.10, .67)]
    q = [(.86, .40, 1.55), (.65, -.30, 1.18), (.35, -.39, .89), (.02, -.10, .67)]
    web = strap([p, q], .115, dark, parent, across=(1, 0, 0))
    if fn:
        bake_keys(web, [fn])
    box((.14, .12, .12), (.02, -.10, .67), STEEL(), parent, .025)
    box((.17, .12, .12), (.86, .40, 1.55), DARK(), parent, .025)
    return web


def street():
    stage(floor=(.10, .11, .11), wall=(.035, .08, .10), depth=4.2, kind='concrete')
    box((12, .12, 2.2), (0, 4.05, 1.1), mat('paint', (.08, .15, .16), .7), None, .01)
    for x in (-5, -3, -1, 1, 3, 5):
        box((.08, .16, 2.2), (x, 3.95, 1.1), DARK(), None, .01)
        box((1.3, .025, .95), (x + .72, 3.95, 1.35), mat('emit', (.36, .28, .15), emit=.7), None, .01)
    for x in (-4, 0, 4):
        cyl(.045, 3.5, (x, 2.8, 1.75), DARK(), n=16)
        box((.48, .18, .10), (x, 2.7, 3.42), BRASS(), None, .03)
        point((x, 2.55, 3.25), 32, (1, .57, .25), .25)
    for x in (-4, -2, 0, 2, 4):
        box((1.0, .10, .012), (x, -1.3, .012), mat('paint', (.65, .57, .40), .8), None, .002)


def workshop():
    stage(floor=(.18, .12, .075), wall=(.025, .08, .09), depth=2.2, kind='wood')
    box((5, .16, 2.7), (0, 2.05, 1.25), mat('paint', (.045, .11, .12), .6), None, .02)
    for x in (-1.8, -.9, 0, .9, 1.8):
        box((.035, .06, 2.6), (x, 1.94, 1.3), DARK(), None, .006)
    for z in (.35, 1.2, 2.05):
        box((4, .06, .035), (0, 1.93, z), BRASS(), None, .006)
    box((3.5, 1.3, .14), (0, .1, .07), mat('wood', WOOD, .5), None, .02)


def mechanism(turn, tip, lift, feed):
    dark = mat('paint', (.07, .10, .11), .4)
    rubber = mat('vinyl', CHAR, .7)
    base = empty((0, 0, .20))
    box((1.38, .56, .10), (0, .12, .04), dark, base, .025)
    box((1.38, .12, 1.30), (0, .35, .68), dark, base, .025)
    for x in (-.65, .65):
        box((.10, .52, 1.30), (x, .12, .68), dark, base, .025)
        for z in (.15, .52, .91, 1.24):
            cyl(.035, .025, (x, -.155, z), BRASS(), base, (math.pi / 2, 0, 0), 12)
    for x in (-.50, .50):
        box((.055, .055, .85), (x, .27, .72), STEEL(), base, .01)
    reel = empty((-.20, .04, .77), base)
    bake(reel, rot=lambda t: (0, turn(t), 0))
    cyl(.33, .34, (0, 0, 0), rubber, reel, (math.pi / 2, 0, 0), 40)
    for y in (-.20, .20):
        disc(.38, .035, STEEL(), reel, (0, y, 0))
        disc(.13, .045, BRASS(), reel, (0, y - .025, 0))
    cog = gear(.43, .055, 18, DARK(), reel, (0, -.25, 0), tooth=.16)
    disc(.10, .07, BRASS(), reel, (0, -.30, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.025, .07, (.25 * math.cos(a), -.30, .25 * math.sin(a)), BRASS(), reel, (math.pi / 2, 0, 0), 10)
    strap([[(-.52, -.04, 1.08), (-.53, -.04, 1.34), (-.53, -.04, 1.55)]], .25, rubber, base, across=(1, 0, 0))
    for i in range(4):
        box((.30, .025, .025), (-.53, -.06, 1.10 + i * .075), STEEL(), base, .005)
    for x in (.29, .54):
        box((.055, .16, .40), (x, .02, .40), BRASS(), base, .012)
    cyl(.06, .34, (.42, -.02, .68), STEEL(), base, (math.pi / 2, 0, 0), 20)
    pend = empty((.42, -.13, .68), base)
    bake(pend, rot=lambda t: (0, tip(t), 0))
    cyl(.035, .35, (0, 0, -.18), SAFE(), pend, n=20)
    ball(.14, (0, 0, -.39), SAFE(), pend, (1, .78, .85), n=24)
    disc(.065, .05, BRASS(), pend, (0, -.04, 0), 20)
    paw = empty((.43, -.30, .85), base)
    bake(paw, rot=lambda t: (0, lift(t), 0))
    prism([(-.48, -.035), (.05, -.035), (.10, .04), (-.38, .07)], .065, DARK(), paw, bevel=.01)
    disc(.055, .085, BRASS(), paw, (0, -.045, 0), 20)
    cyl(.045, .15, (.42, -.19, .85), STEEL(), base, (math.pi / 2, 0, 0), 16)
    for x in (-.44, -.16, .12):
        box((.14, .08, .06), (x, .22, .14), BRASS(), base, .01)
    return base


def movingcamera(a, b, target, D, lens=45):
    camera(lambda t: vlerp(a, b, smooth(0, D, t)), lambda t: target, lens, 5.6, lambda t: target, shake=.002)


def shot_hook(D, E):
    world((.025, .05, .065), .7, (.10, .16, .18))
    brake = E['brake']
    brakingroad(D, brake)
    car, f = roadcar()
    stop = lambda t: smooth(brake, brake + .30, t)
    settle = lambda t: smooth(brake + .42, brake + 1.25, t)
    travel = lambda t: -.9 * (min(max(t, 0), brake) + .30 * (clamp((t - brake) / .30) - clamp((t - brake) / .30) ** 3 + .5 * clamp((t - brake) / .30) ** 4))
    pitch = lambda t: .19 * stop(t) - .15 * settle(t)
    bake(car, loc=lambda t: (0, travel(t), .10 * stop(t) - .08 * settle(t)), rot=lambda t: (pitch(t), 0, 0))
    lean = lambda t: .55 * smooth(brake, brake + .55, t) - .08 * smooth(E['lean'], E['lean'] + .55, t)
    bake(f.body, rot=lambda t: (lean(t), 0, 0))
    bake(f.head, rot=lambda t: (.16 * smooth(brake, brake + .40, t) - .08 * smooth(E['lean'], E['lean'] + .55, t), 0, 0))
    f.arms(lambda t: {'L': (-.65, .38), 'R': (-.65, .38)})
    fittedbelt(car, lambda t: lean(t) / .55, .55)
    three_lights((0, -.35, .95), 3, 1.8)
    area((2.5, -3, 3.5), (0, 0, 1), 180, (1, .68, .38), 1.6)
    camera(lambda t: (5.45 - .16 * smooth(0, D, t), travel(t) * .55, 1.65), lambda t: (0, travel(t) * .75, .84), 42, 8, lambda t: (0, travel(t), 1.05), shake=.001)


def shot_slack(D, E):
    world((.035, .07, .08), .7, (.14, .20, .22))
    brakingroad(D, 0)
    car, f = roadcar()
    reach = lambda t: smooth(E['reach'], E['reach'] + 1.0, t)
    prepare = lambda t: smooth(.12, E['reach'], t)
    angle = .48
    bake(f.body, rot=lambda t: (angle * reach(t), 0, 0))
    bake(f.head, rot=lambda t: (.05 * prepare(t) + .08 * reach(t), 0, 0))
    f.arms(lambda t: {'L': (-.22, .18), 'R': (lerp(-.25, -1.75, reach(t)), .08)})

    webmat = mat('vinyl', CHAR, .75)
    anchor = (.255, .56, 1.48)
    buckle = (.255, -.10, .69)
    def chest(a, height, front):
        c = math.cos(a)
        s = math.sin(a)
        return (.255, .15 - front * c - height * s, .68 - front * s + height * c)
    def webpath(a):
        upper = chest(a, .40, .145)
        middle = chest(a, .29, .19)
        lower = chest(a, .16, .205)
        return [anchor, vlerp(anchor, upper, .55), upper, middle, lower, buckle]
    web = strap([webpath(0), webpath(.16), webpath(.32), webpath(.48)], .14, webmat, car, across=(0, 1, 0))
    bake_keys(web, [lambda t: clamp(3 * reach(t)), lambda t: clamp(3 * reach(t) - 1), lambda t: clamp(3 * reach(t) - 2)])
    box((.14, .15, .12), anchor, DARK(), car, .02)
    box((.14, .13, .11), buckle, STEEL(), car, .02)
    for i in range(4):
        mark = box((.009, .045, .012), (.333, .4, 1.3), BRASS(), car, .002)
        def markpos(t, i=i):
            p = chest(angle * reach(t), .40, .145)
            u = .12 + ((i * .19 + .28 * reach(t)) % .76)
            q = vlerp(anchor, p, u)
            return (.333, q[1], q[2])
        bake(mark, loc=markpos)
    three_lights((0, -.25, 1.05), 2.8, 1.5)
    point((.6, -.9, 1.7), 20, (1, .62, .33), .2)
    camera(lambda t: (3.65 - .18 * smooth(0, D, t), -.40 - .08 * smooth(0, D, t), 1.58), lambda t: (0, -.27, 1.02), 42, 8, lambda t: (0, -.12, 1.13), shake=.001)


def shot_reveal(D, E):
    world((.025, .055, .06), .7, (.12, .17, .18))
    workshop()
    turn = lambda t: .35 * smooth(0, D, t)
    mechanism(turn, lambda t: 0, lambda t: 0, lambda t: 0)
    cover = empty((0, -.24, .94))
    box((1.36, .08, 1.38), (0, 0, 0), mat('paint', (.08, .14, .15), .4), cover, .035)
    for x in (-.53, .53):
        for z in (-.53, .53):
            cyl(.035, .03, (x, -.055, z), BRASS(), cover, (math.pi / 2, 0, 0), 12)
    bake(cover, loc=lambda t: (1.65 * smooth(E['open'], E['open'] + .8, t), -.24, .94))
    three_lights((0, 0, .95), 1.5, 1.2)
    point((-.6, -.8, 1.5), 16, (1, .55, .24), .15)
    movingcamera((1.4, -4.8, 2.1), (.7, -3.45, 1.55), (0, .05, .91), D, 45)


def shot_tip(D, E):
    world((.025, .05, .06), .7, (.10, .16, .18))
    workshop()
    sw = lambda t: smooth(E['swing'], E['swing'] + .48, t)
    turn = lambda t: .5 * min(max(t, 0), E['slow']) + .08 * smooth(E['slow'], E['slow'] + .32, t)
    mech = sensorsection(turn, lambda t: .50 * sw(t), sw, lambda t: .08 * turn(t))
    bake(mech, loc=lambda t: (.28 * (1 - smooth(E['slow'], E['slow'] + .32, t)), 0, 0))
    three_lights((0, 0, .95), 1.5, 1.1)
    point((.7, -.5, 1.1), 12, (1, .58, .28), .12)
    camera(lambda t: (1.0 - .22 * smooth(0, D, t), -3.7 + .18 * smooth(0, D, t), 1.62), lambda t: (.10, 0, .91), 45, 8, lambda t: (.20, -.10, .85), shake=.001)


def shot_pawl(D, E):
    world((.025, .05, .055), .75, (.12, .16, .16))
    workshop()
    contact = lambda t: smooth(E['engage'] - 1.05, E['engage'], t)
    turn = lambda t: -.18 * (1 - smooth(.1, E['engage'], t))
    proofretractor(turn, contact, lambda t: 0)
    three_lights((.12, -.10, 1.0), 1.7, .8)
    point((.18, -.65, 1.05), 18, (1, .64, .28), .08)
    camera(lambda t: (.32 - .10 * smooth(0, D, t), -2.25 + .12 * smooth(0, D, t), 1.13), lambda t: (.20, -.10, .96), 45, 8, lambda t: (.16, -.14, .99), shake=.001)


def shot_lock(D, E):
    world((.025, .05, .06), .7, (.12, .16, .18))
    workshop()
    halt = E['halt']
    motion = lambda t: smooth(0, halt, t)
    turn = lambda t: -.80 * (1 - motion(t))
    feed = lambda t: .24 * motion(t)
    lockproof(turn, feed, lambda t: .85 + .15 * motion(t))
    three_lights((-.12, .25, 1.05), 1.8, 1.0)
    area((2.4, -2.4, 2.7), (-.2, .3, 1.05), 65, (1, .62, .32), .8)
    point((-.8, -.2, 1.6), 12, (1, .65, .35), .12)
    camera(lambda t: (2.65 - .16 * smooth(0, D, t), -3.25 + .12 * smooth(0, D, t), 1.70), lambda t: (-.20, .30, 1.00), 45, 8, lambda t: (-.27, .32, 1.10), shake=.001)


def shot_close(D, E):
    world((.025, .05, .065), .7, (.10, .16, .18))
    brakingroad(D, 0)
    car, f = roadcar()
    restrain = lambda t: smooth(E['restrain'] - 1.0, E['restrain'], t)
    settle = lambda t: smooth(E['loop'], min(D, E['loop'] + .55), t)
    amount = lambda t: restrain(t) - .08 * settle(t)
    bake(f.body, rot=lambda t: (.46 * amount(t), 0, 0))
    bake(f.head, rot=lambda t: (.12 * restrain(t) - .04 * settle(t), 0, 0))
    f.arms(lambda t: {'L': (-.45, .25), 'R': (-.55, .25)})
    fittedbelt(car, amount, .46)
    clear_retractor(car, (.57, .73, .54), .32, turn=lambda t: 0, tip=lambda t: -.50, engage=lambda t: 1)
    three_lights((.2, 0, 1), 3, 1.8)
    area((3, -3, 3.4), (0, 0, 1), 210, (1, .67, .38), 1.8)
    point((1, .4, 1.2), 18, (1, .58, .27), .2)
    camera(lambda t: vlerp((4.45, -.38, 1.68), (3.85, -.18, 1.55), smooth(0, D, t)), lambda t: vlerp((0, .02, .99), (.15, .18, 1.0), smooth(0, D, t)), 42, 8, lambda t: (0, .12, 1.12), shake=.001)

def open_car(parent=None):
    paint = mat('paint', PET, .36)
    trim = mat('metal', (.22, .27, .28), .4)
    leather = mat('vinyl', (.16, .19, .19), .6)
    glass = glassy((.40, .66, .75), .14)
    box((1.9, 3.5, .18), (0, 0, .20), DARK(), parent, .04)
    box((.12, 3.5, 1.35), (-.90, 0, .92), paint, parent, .03)
    box((.025, 2.55, .72), (-.84, .05, 1.52), glass, parent, .01)
    for y in (-1.48, 1.35):
        box((.14, .16, 1.65), (-.88, y, 1.12), paint, parent, .025)
    box((.12, 3.0, .10), (-.88, 0, 1.94), trim, parent, .02)
    box((1.72, .42, .32), (0, -1.32, .95), paint, parent, .08)
    box((1.65, .08, .10), (0, -1.10, 1.08), trim, parent, .02)
    for x in (-.55, -.28, .28, .55):
        box((.18, .025, .07), (x, -1.075, 1.01), DARK(), parent, .01)
    for x in (-.16, 0, .16):
        cyl(.034, .022, (x, -1.06, .91), BRASS(), parent, (math.pi / 2, 0, 0), 16)
    box((.72, .66, .16), (0, .18, .55), leather, parent, .08)
    box((.72, .17, .84), (0, .51, .95), leather, parent, .09, (-.10, 0, 0))
    box((.48, .15, .20), (0, .53, 1.52), leather, parent, .07)
    for x in (-.22, 0, .22):
        box((.012, .50, .012), (x, .15, .64), trim, parent, .004)
    for x in (-.87, .87):
        for y in (-1.08, 1.08):
            cyl(.34, .18, (x, y, .34), DARK(), parent, (0, math.pi / 2, 0), 28)
            cyl(.19, .19, (x, y, .34), STEEL(), parent, (0, math.pi / 2, 0), 24)
            for i in range(5):
                a = 2 * math.pi * i / 5
                ball(.022, (x + (.105 if x > 0 else -.105), y + .12 * math.cos(a), .34 + .12 * math.sin(a)), BRASS(), parent, n=10)
    tube([(-.36, -1.10, .88), (-.36, -.93, 1.08)], .025, STEEL(), parent)
    disc(.19, .03, DARK(), parent, (-.36, -.94, 1.08))
    f = person((0, .08, .17), parent=parent, **HERO)
    sit(f)
    f.pose(L=(-.65, .30), R=(-.65, .30))
    return f

def side_belt(parent, amount):
    webmat = mat('vinyl', CHAR, .75)
    rest = [(.31, .45, 1.55), (.31, .02, 1.30), (.31, -.18, 1.10), (.31, -.18, .72)]
    extended = [(.31, .45, 1.55), (.31, -.22, 1.30), (.31, -.43, 1.10), (.31, -.18, .72)]
    web = strap([rest, extended], .115, webmat, parent, across=(0, 1, 0))
    bake_keys(web, [amount])
    box((.13, .16, .13), (.31, .45, 1.55), DARK(), parent, .02)
    box((.14, .14, .11), (.31, -.18, .72), STEEL(), parent, .02)
    return web

def clear_retractor(parent=None, loc=(0, 0, 0), size=1., turn=lambda t: 0, tip=lambda t: 0, engage=lambda t: 0, feed=lambda t: 0):
    root = empty(loc, parent)
    root.scale = (size, size, size)
    housing = mat('paint', (.07, .10, .11), .4)
    webmat = mat('vinyl', CHAR, .75)
    box((1.42, .50, .10), (0, .14, .10), housing, root, .02)
    box((1.42, .10, 1.25), (0, .37, .72), housing, root, .02)
    for x in (-.67, .67):
        box((.08, .48, 1.24), (x, .14, .72), housing, root, .02)
        for z in (.20, .55, .90, 1.22):
            cyl(.027, .022, (x, -.12, z), BRASS(), root, (math.pi / 2, 0, 0), 12)
    for x in (-.54, .54):
        box((.035, .05, .86), (x, .29, .72), STEEL(), root, .008)
    axle = empty((-.25, .04, .85), root)
    bake(axle, rot=lambda t: (0, turn(t), 0))
    cyl(.33, .34, (0, .06, 0), webmat, axle, (math.pi / 2, 0, 0), 40)
    disc(.36, .025, STEEL(), axle, (0, .25, 0))
    gear(.43, .055, 18, DARK(), axle, (0, -.22, 0), tooth=.16)
    disc(.10, .06, BRASS(), axle, (0, -.27, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.022, .06, (.25 * math.cos(a), -.27, .25 * math.sin(a)), BRASS(), axle, (math.pi / 2, 0, 0), 10)
    path = [(-.55, .04, .88), (-.54, .04, 1.06), (-.43, .04, 1.17), (-.25, .04, 1.18), (-.25, .04, 1.48)]
    strap([path], .22, webmat, root, across=(0, 1, 0))
    for i in range(4):
        mark = box((.025, .23, .025), (-.25, .04, 1.22 + i * .07), STEEL(), root, .004)
        bake(mark, loc=lambda t, i=i: (-.25, .04, 1.22 + ((i * .07 + feed(t)) % .28)))
    for x in (-.40, -.10):
        cyl(.025, .36, (x, .04, 1.48), BRASS(), root, (math.pi / 2, 0, 0), 16)
    for x in (.32, .54):
        box((.05, .13, .40), (x, .09, .42), BRASS(), root, .01)
    pend = empty((.43, -.05, .69), root)
    bake(pend, rot=lambda t: (0, tip(t), 0))
    cyl(.032, .34, (0, 0, -.17), SAFE(), pend, n=20)
    ball(.13, (0, 0, -.37), SAFE(), pend, (1, .8, .9), n=24)
    disc(.06, .045, BRASS(), pend, (0, -.03, 0), 20)
    cyl(.05, .24, (.43, .00, .69), STEEL(), root, (math.pi / 2, 0, 0), 16)
    paw = empty((.48, -.27, .85), root)
    prism([(-.32, -.018), (-.25, -.047), (.035, -.045), (.07, .025), (-.25, .045)], .06, DARK(), paw, bevel=.006)
    disc(.055, .075, BRASS(), paw, (0, -.04, 0), 20)
    bake(paw, loc=lambda t: (.56 - .08 * engage(t), -.27, .85))
    for x in (-.48, -.20, .08):
        box((.13, .08, .05), (x, .24, .17), BRASS(), root, .008)
    return root

def lockingsection(turn, engage, tip, feed):
    housing = mat('paint', (.07, .10, .11), .4)
    webmat = mat('vinyl', CHAR, .75)
    root = empty()
    box((1.55, .52, .10), (0, .18, .18), housing, root, .025)
    box((1.55, .10, 1.35), (0, .40, .86), housing, root, .025)
    for x in (-.72, .72):
        box((.10, .52, 1.30), (x, .18, .85), housing, root, .02)
        for z in (.32, .66, 1.00, 1.34):
            cyl(.028, .025, (x, -.09, z), BRASS(), root, (math.pi / 2, 0, 0), 12)
    for x in (-.60, .60):
        box((.035, .05, 1.05), (x, .33, .88), STEEL(), root, .006)
    reel = empty((-.25, .09, .87), root)
    bake(reel, rot=lambda t: (0, turn(t), 0))
    cyl(.30, .32, (0, .06, 0), webmat, reel, (math.pi / 2, 0, 0), 40)
    disc(.35, .03, STEEL(), reel, (0, .25, 0))
    gear(.43, .06, 18, DARK(), reel, (0, -.22, 0), tooth=.16)
    disc(.105, .075, BRASS(), reel, (0, -.27, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.022, .07, (.25 * math.cos(a), -.27, .25 * math.sin(a)), BRASS(), reel, (math.pi / 2, 0, 0), 10)
    path = [(-.55, .08, .88), (-.53, .08, 1.05), (-.42, .08, 1.16), (-.25, .08, 1.18), (-.25, .08, 1.52)]
    strap([path], .22, webmat, root, across=(0, 1, 0))
    for i in range(4):
        mark = box((.025, .23, .018), (-.25, .08, 1.21 + i * .07), STEEL(), root, .003)
        bake(mark, loc=lambda t, i=i: (-.25, .08, 1.21 + ((i * .07 + feed(t)) % .28)))
    for x in (-.40, -.10):
        cyl(.025, .35, (x, .08, 1.52), BRASS(), root, (math.pi / 2, 0, 0), 16)
    pend = empty((.48, -.04, .73), root)
    bake(pend, rot=lambda t: (0, tip(t), 0))
    cyl(.032, .34, (0, 0, -.17), SAFE(), pend, n=20)
    ball(.13, (0, 0, -.37), SAFE(), pend, (1, .8, .9), n=24)
    disc(.055, .05, BRASS(), pend, (0, -.035, 0), 20)
    cyl(.045, .24, (.48, .0, .73), STEEL(), root, (math.pi / 2, 0, 0), 16)
    paw = empty((0, -.22, .87), root)
    prism([(.22, -.025), (.30, -.055), (.64, -.055), (.68, 0), (.64, .055), (.30, .055)], .055, DARK(), paw, bevel=.005)
    disc(.055, .075, BRASS(), paw, (.58, -.04, 0), 20)
    bake(paw, loc=lambda t: (-.10 * engage(t), -.22, .87))
    for x in (-.48, -.20, .08):
        box((.13, .08, .05), (x, .25, .27), BRASS(), root, .008)
    return root

def roadcar():
    paint = mat('paint', PET, .38)
    leather = mat('vinyl', (.17, .20, .20), .65)
    trim = mat('metal', (.28, .31, .31), .35)
    car = empty()
    box((1.65, 2.65, .16), (0, 0, .28), DARK(), car, .04)
    box((.10, 2.65, .64), (-.78, 0, .61), paint, car, .03)
    box((.10, .13, 1.35), (-.78, .96, 1.17), paint, car, .025)
    box((.10, .13, 1.25), (-.78, -1.08, 1.15), paint, car, .025)
    box((.08, 2.05, .07), (-.78, 0, 1.78), trim, car, .015)
    box((1.48, .34, .30), (0, -1.07, .91), paint, car, .06)
    box((1.42, .06, .09), (0, -.88, 1.04), trim, car, .015)
    for x in (-.48, -.24, .24, .48):
        box((.15, .02, .055), (x, -.84, .97), DARK(), car, .008)
    for x in (-.12, .08):
        cyl(.032, .02, (x, -.83, .90), BRASS(), car, (math.pi / 2, 0, 0), 16)
    box((.68, .64, .16), (0, .25, .56), leather, car, .08)
    box((.68, .15, .78), (0, .56, .96), leather, car, .08, (-.10, 0, 0))
    box((.48, .14, .18), (0, .58, 1.48), leather, car, .06)
    for x in (-.22, 0, .22):
        box((.012, .48, .012), (x, .22, .65), trim, car, .004)
    for x in (-.78, .78):
        for y in (-.83, .83):
            cyl(.30, .14, (x, y, .30), DARK(), car, (0, math.pi / 2, 0), 28)
            cyl(.16, .15, (x, y, .30), STEEL(), car, (0, math.pi / 2, 0), 24)
            for i in range(5):
                a = 2 * math.pi * i / 5
                ball(.018, (x + (.08 if x > 0 else -.08), y + .10 * math.cos(a), .30 + .10 * math.sin(a)), BRASS(), car, n=10)
    f = person((0, .15, .18), parent=car, **HERO)
    sit(f)
    return car, f

def roadbelt(parent, amount):
    webmat = mat('vinyl', CHAR, .75)
    rest = [(.32, .55, 1.50), (.32, .15, 1.20), (.32, -.12, .94), (.32, -.10, .69)]
    taut = [(.32, .55, 1.50), (.32, -.02, 1.20), (.32, -.39, .94), (.32, -.10, .69)]
    web = strap([rest, taut], .115, webmat, parent, across=(0, 1, 0))
    bake_keys(web, [amount])
    box((.12, .14, .11), (.32, .55, 1.50), DARK(), parent, .02)
    box((.13, .13, .11), (.32, -.10, .69), STEEL(), parent, .02)
    return web

def brakingroad(D, brake):
    stage(floor=(.09, .11, .11), wall=(.035, .09, .10), depth=3.6, kind='concrete')
    wall = mat('paint', (.045, .10, .11), .65)
    glow = mat('emit', (.55, .34, .15), emit=.8)
    marking = mat('paint', (.70, .62, .43), .8)
    box((12, .14, 2.4), (0, 3.48, 1.2), wall, None, .01)
    for x in (-5, -3, -1, 1, 3, 5):
        box((.07, .10, 2.3), (x, 3.37, 1.15), DARK(), None, .008)
        box((1.2, .025, .8), (x + .7, 3.36, 1.55), glow, None, .01)
    for x in (-3, 0, 3):
        cyl(.045, 3.2, (x, 2.9, 1.6), DARK(), n=16)
        box((.40, .16, .09), (x, 2.82, 3.12), BRASS(), None, .025)
        point((x, 2.7, 2.98), 26, (1, .58, .27), .22)
    duration = .75
    def distance(t):
        u = clamp((t - brake) / duration)
        return 2.4 * (min(max(t, 0), brake) + duration * (u - u * u * u + .5 * u * u * u * u))
    for i in range(9):
        stripe = box((.17, .62, .018), (.95, -4.8 + i * 1.2, .015), marking, None, .004)
        bake(stripe, loc=lambda t, i=i: (.95, -4.8 + ((i * 1.2 + distance(t)) % 10.8), .015))

def fittedbelt(parent, amount, angle=.48):
    webmat = mat('vinyl', CHAR, .75)
    def path(a):
        c = math.cos(a)
        s = math.sin(a)
        return [(.285, .56, 1.48), (.285, .15 - .16 * c - .34 * s, .68 - .16 * s + .34 * c), (.285, -.10, .69)]
    web = strap([path(0), path(angle)], .13, webmat, parent, across=(0, 1, 0))
    bake_keys(web, [amount])
    box((.12, .14, .11), (.285, .56, 1.48), DARK(), parent, .02)
    box((.13, .13, .11), (.285, -.10, .69), STEEL(), parent, .02)
    return web

def sensorsection(turn, tip, engage, feed):
    housing = mat('paint', (.065, .11, .12), .42)
    webmat = mat('vinyl', CHAR, .75)
    root = empty()
    box((1.55, .55, .10), (0, .14, .18), housing, root, .025)
    box((1.55, .10, 1.35), (0, .40, .86), housing, root, .025)
    for x in (-.72, .72):
        box((.10, .55, 1.30), (x, .14, .85), housing, root, .02)
        for z in (.32, .66, 1.00, 1.34):
            cyl(.028, .025, (x, -.15, z), BRASS(), root, (math.pi / 2, 0, 0), 12)
    for x in (-.60, .60):
        box((.035, .05, 1.05), (x, .32, .88), STEEL(), root, .006)
    reel = empty((-.25, .08, .87), root)
    bake(reel, rot=lambda t: (0, turn(t), 0))
    cyl(.30, .34, (0, .06, 0), webmat, reel, (math.pi / 2, 0, 0), 40)
    disc(.34, .03, STEEL(), reel, (0, .25, 0))
    gear(.43, .06, 18, DARK(), reel, (0, -.22, 0), tooth=.16)
    disc(.105, .075, BRASS(), reel, (0, -.27, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.022, .07, (.25 * math.cos(a), -.27, .25 * math.sin(a)), BRASS(), reel, (math.pi / 2, 0, 0), 10)
    path = [(-.55, .14, .87), (-.55, .14, 1.12), (-.55, .14, 1.42), (-.55, .14, 1.62)]
    strap([path], .24, webmat, root, across=(0, 1, 0))
    for i in range(5):
        mark = box((.018, .245, .018), (-.55, .14, 1.13 + i * .09), STEEL(), root, .003)
        bake(mark, loc=lambda t, i=i: (-.55, .14, 1.13 + ((i * .09 + feed(t)) % .45)))
    for z in (1.54, 1.62):
        cyl(.025, .34, (-.55, .14, z), BRASS(), root, (math.pi / 2, 0, 0), 16)
    for x in (.34, .60):
        box((.045, .14, .44), (x, .12, .43), BRASS(), root, .008)
    pend = empty((.48, -.05, .73), root)
    bake(pend, rot=lambda t: (0, tip(t), 0))
    cyl(.032, .56, (0, 0, -.08), SAFE(), pend, n=20)
    ball(.13, (0, 0, -.37), SAFE(), pend, (1, .8, .9), n=24)
    disc(.055, .05, BRASS(), pend, (0, -.035, 0), 20)
    cyl(.045, .24, (.48, 0, .73), STEEL(), root, (math.pi / 2, 0, 0), 16)
    paw = empty((.50, -.22, .94), root)
    prism([(-.24, -.025), (-.20, -.045), (.08, -.045), (.10, .025), (-.20, .025)], .06, DARK(), paw, bevel=.005)
    box((.07, .08, .045), (-.02, .13, -.065), STEEL(), paw, .008)
    disc(.055, .075, BRASS(), paw, (.07, -.04, 0), 20)
    bake(paw, loc=lambda t: (.50 - .09 * engage(t), -.22, .94))
    for x in (-.46, -.20, .08):
        box((.13, .08, .05), (x, .25, .27), BRASS(), root, .008)
    return root

def slackweb(parent, amount):
    webmat = mat('vinyl', CHAR, .75)
    rest = [(.29, .56, 1.48), (.29, .28, 1.23), (.29, -.02, 1.02), (.29, -.10, .69)]
    extended = [(.29, .56, 1.48), (.29, .10, 1.21), (.29, -.34, .92), (.29, -.10, .69)]
    web = strap([rest, extended], .14, webmat, parent, across=(0, 1, 0))
    bake_keys(web, [amount])
    box((.14, .15, .12), (.29, .56, 1.48), DARK(), parent, .02)
    box((.14, .13, .11), (.29, -.10, .69), STEEL(), parent, .02)
    for i in range(3):
        mark = box((.008, .045, .014), (.367, .38 - .08 * i, 1.31 - .07 * i), BRASS(), parent, .002)
        bake(mark, loc=lambda t, i=i: (.367, .38 - .08 * i - .16 * amount(t), 1.31 - .07 * i - .04 * amount(t)))
    return web

def contactretractor(turn, engage, feed):
    housing = mat('paint', (.065, .11, .12), .42)
    webmat = mat('vinyl', CHAR, .75)
    root = empty()
    box((1.55, .55, .10), (0, .14, .18), housing, root, .025)
    box((1.55, .10, 1.35), (0, .40, .86), housing, root, .025)
    for x in (-.72, .72):
        box((.10, .55, 1.30), (x, .14, .85), housing, root, .02)
        for z in (.32, .66, 1.00, 1.34):
            cyl(.028, .025, (x, -.15, z), BRASS(), root, (math.pi / 2, 0, 0), 12)
    for x in (-.60, .60):
        box((.035, .05, 1.05), (x, .32, .88), STEEL(), root, .006)
    reel = empty((-.25, .08, .87), root)
    bake(reel, rot=lambda t: (0, turn(t), 0))
    cyl(.30, .34, (0, .06, 0), webmat, reel, (math.pi / 2, 0, 0), 40)
    disc(.34, .03, STEEL(), reel, (0, .25, 0))
    gear(.43, .06, 18, DARK(), reel, (0, -.22, 0), tooth=.16)
    disc(.105, .075, BRASS(), reel, (0, -.27, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.022, .07, (.25 * math.cos(a), -.27, .25 * math.sin(a)), BRASS(), reel, (math.pi / 2, 0, 0), 10)
    path = [(-.55, .14, .87), (-.55, .14, 1.12), (-.55, .14, 1.42), (-.55, .14, 1.62)]
    strap([path], .24, webmat, root, across=(0, 1, 0))
    for i in range(5):
        mark = box((.018, .245, .018), (-.55, .14, 1.13 + i * .09), STEEL(), root, .003)
        bake(mark, loc=lambda t, i=i: (-.55, .14, 1.13 + ((i * .09 + feed(t)) % .45)))
    for z in (1.54, 1.62):
        cyl(.025, .34, (-.55, .14, z), BRASS(), root, (math.pi / 2, 0, 0), 16)
    for x in (.34, .60):
        box((.045, .14, .44), (x, .12, .43), BRASS(), root, .008)
    pend = empty((.48, -.05, 1.12), root)
    bake(pend, rot=lambda t: (0, .42 * engage(t), 0))
    cyl(.032, .28, (0, 0, -.14), SAFE(), pend, n=20)
    ball(.13, (0, 0, -.28), SAFE(), pend, (1, .8, .9), n=24)
    disc(.055, .05, BRASS(), pend, (0, -.035, 0), 20)
    cyl(.045, .24, (.48, 0, 1.12), STEEL(), root, (math.pi / 2, 0, 0), 16)
    paw = empty((.56, -.22, .70), root)
    prism([(-.39, -.025), (-.36, -.045), (.02, -.045), (.05, .025), (-.36, .025)], .06, DARK(), paw, bevel=.005)
    disc(.055, .075, BRASS(), paw, (0, -.04, 0), 20)
    bake(paw, rot=lambda t: (0, .44 * engage(t), 0))
    for x in (-.46, -.20, .08):
        box((.13, .08, .05), (x, .25, .27), BRASS(), root, .008)
    return root

def proofretractor(turn, engage, feed):
    housing = mat('paint', (.065, .11, .12), .42)
    webmat = mat('vinyl', CHAR, .75)
    root = empty()
    box((1.65, .72, .12), (0, .20, .18), housing, root, .025)
    box((1.65, .10, 1.55), (0, .53, .94), housing, root, .025)
    for x in (-.77, .77):
        box((.10, .64, 1.48), (x, .20, .94), housing, root, .02)
        for z in (.33, .70, 1.07, 1.42):
            cyl(.026, .025, (x, -.13, z), BRASS(), root, (math.pi / 2, 0, 0), 12)
    for z in (.31, 1.55):
        box((1.38, .055, .045), (0, .45, z), STEEL(), root, .008)

    # Gear and spool are rigid children of the same axle.
    axle = empty((-.27, .06, .99), root)
    bake(axle, rot=lambda t: (0, turn(t), 0))
    cyl(.30, .48, (0, .10, 0), webmat, axle, (math.pi / 2, 0, 0), 40)
    disc(.34, .035, STEEL(), axle, (0, .35, 0))
    disc(.34, .035, STEEL(), axle, (0, -.15, 0))
    gear(.40, .06, 18, DARK(), axle, (0, -.20, 0), tooth=.14)
    disc(.095, .075, BRASS(), axle, (0, -.25, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.022, .065, (.235 * math.cos(a), -.25, .235 * math.sin(a)), BRASS(), axle, (math.pi / 2, 0, 0), 10)
    for y in (-.25, .35):
        cyl(.055, .10, (-.27, y, .99), BRASS(), root, (math.pi / 2, 0, 0), 20)

    # Webbing leaves the spool tangentially and runs through a guide.
    strap([[(-.57, .16, .99), (-.57, .16, 1.23), (-.57, .16, 1.55), (-.57, .16, 1.72)]], .28, webmat, root, across=(0, 1, 0))
    for z in (1.57, 1.66):
        cyl(.025, .38, (-.57, .16, z), BRASS(), root, (math.pi / 2, 0, 0), 16)
    for i in range(4):
        mark = box((.018, .285, .016), (-.57, .16, 1.25 + i * .08), STEEL(), root, .003)
        bake(mark, loc=lambda t, i=i: (-.57, .16, 1.25 + ((i * .08 + feed(t)) % .32)))

    # The pendulum moves the pawl about its fixed pivot. At full travel the
    # pawl tip reaches the right edge of the gear at the three-o'clock tooth.
    pend = empty((.43, -.22, 1.30), root)
    bake(pend, rot=lambda t: (0, .57 * engage(t), 0))
    cyl(.028, .36, (0, 0, -.18), SAFE(), pend, n=20)
    ball(.075, (0, 0, -.36), SAFE(), pend, (1, .8, 1), n=24)
    disc(.045, .055, BRASS(), pend, (0, -.035, 0), 20)
    cyl(.045, .16, (.43, -.16, 1.30), STEEL(), root, (math.pi / 2, 0, 0), 16)
    paw = empty((.55, -.14, .72), root)
    prism([(-.50, -.025), (-.50, .025), (-.39, .045), (.04, .045), (.07, 0), (.04, -.045), (-.39, -.045)], .07, DARK(), paw, bevel=.006)
    disc(.055, .08, BRASS(), paw, (0, -.045, 0), 20)
    bake(paw, rot=lambda t: (0, .57 * engage(t), 0))
    cyl(.045, .22, (.55, -.07, .72), STEEL(), root, (math.pi / 2, 0, 0), 16)
    for x in (.37, .68):
        box((.045, .12, .38), (x, .22, .49), BRASS(), root, .008)
    return root

def lockretractor(turn, engage, feed):
    housing = mat('paint', (.065, .11, .12), .42)
    webmat = mat('vinyl', CHAR, .75)
    root = empty()
    box((1.65, 1.12, .12), (0, .36, .18), housing, root, .025)
    box((1.65, .10, 1.55), (0, .95, .94), housing, root, .025)
    for x in (-.77, .77):
        box((.10, 1.05, 1.48), (x, .36, .94), housing, root, .02)
        for z in (.33, .70, 1.07, 1.42):
            cyl(.026, .025, (x, -.18, z), BRASS(), root, (math.pi / 2, 0, 0), 12)
    for z in (.31, 1.55):
        box((1.38, .055, .045), (0, .88, z), STEEL(), root, .008)

    axle = empty((-.27, 0, .99), root)
    bake(axle, rot=lambda t: (0, turn(t), 0))
    cyl(.30, .64, (0, .38, 0), webmat, axle, (math.pi / 2, 0, 0), 40)
    disc(.34, .035, STEEL(), axle, (0, .72, 0))
    disc(.34, .035, STEEL(), axle, (0, .04, 0))
    gear(.40, .06, 18, DARK(), axle, (0, -.02, 0), tooth=.14)
    disc(.095, .075, BRASS(), axle, (0, -.07, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.022, .065, (.235 * math.cos(a), -.07, .235 * math.sin(a)), BRASS(), axle, (math.pi / 2, 0, 0), 10)
    for y in (-.13, .82):
        cyl(.055, .12, (-.27, y, .99), BRASS(), root, (math.pi / 2, 0, 0), 20)

    path = [(-.57, .38, .99), (-.57, .38, 1.23), (-.57, .38, 1.55), (-.57, .38, 1.72)]
    strap([path], .44, webmat, root, across=(0, 1, 0))
    for z in (1.57, 1.66):
        cyl(.025, .52, (-.57, .38, z), BRASS(), root, (math.pi / 2, 0, 0), 16)
    for i in range(4):
        mark = box((.018, .445, .016), (-.57, .38, 1.25 + i * .08), STEEL(), root, .003)
        bake(mark, loc=lambda t, i=i: (-.57, .38, 1.25 + ((i * .08 + feed(t)) % .32)))

    pend = empty((.43, -.04, 1.30), root)
    bake(pend, rot=lambda t: (0, .57 * engage(t), 0))
    cyl(.028, .36, (0, 0, -.18), SAFE(), pend, n=20)
    ball(.075, (0, 0, -.36), SAFE(), pend, (1, .8, 1), n=24)
    disc(.045, .055, BRASS(), pend, (0, -.035, 0), 20)
    cyl(.045, .16, (.43, .02, 1.30), STEEL(), root, (math.pi / 2, 0, 0), 16)
    paw = empty((.55, .04, .72), root)
    prism([(-.50, -.025), (-.50, .025), (-.39, .045), (.04, .045), (.07, 0), (.04, -.045), (-.39, -.045)], .07, DARK(), paw, bevel=.006)
    disc(.055, .08, BRASS(), paw, (0, -.045, 0), 20)
    bake(paw, rot=lambda t: (0, .57 * engage(t), 0))
    cyl(.045, .22, (.55, .11, .72), STEEL(), root, (math.pi / 2, 0, 0), 16)
    for x in (.37, .68):
        box((.045, .12, .38), (x, .40, .49), BRASS(), root, .008)
    return root

def lockproof(turn, feed, engage):
    housing = mat('paint', (.065, .11, .12), .42)
    webmat = mat('vinyl', CHAR, .75)
    root = empty()
    box((1.55, 1.24, .12), (0, .34, .18), housing, root, .025)
    box((1.55, .09, 1.48), (0, 1.00, .92), housing, root, .025)
    box((.09, 1.20, 1.40), (-.73, .34, .90), housing, root, .02)
    box((.09, .38, 1.40), (.73, .76, .90), housing, root, .02)
    for x in (-.70, .70):
        for z in (.32, .67, 1.02, 1.37):
            cyl(.027, .025, (x, -.23, z), BRASS(), root, (math.pi / 2, 0, 0), 12)
    for z in (.30, 1.52):
        box((1.35, .045, .045), (0, .94, z), STEEL(), root, .008)

    axle = empty((-.30, 0, 1.02), root)
    bake(axle, rot=lambda t: (0, turn(t), 0))
    cyl(.30, .72, (0, .37, 0), webmat, axle, (math.pi / 2, 0, 0), 40)
    disc(.34, .035, STEEL(), axle, (0, .75, 0))
    disc(.34, .035, STEEL(), axle, (0, -.01, 0))
    gear(.37, .06, 18, DARK(), axle, (0, -.07, 0), tooth=.15)
    disc(.09, .07, BRASS(), axle, (0, -.12, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8
        cyl(.021, .065, (.22 * math.cos(a), -.12, .22 * math.sin(a)), BRASS(), axle, (math.pi / 2, 0, 0), 10)
        cyl(.014, .70, (.301 * math.cos(a), .37, .301 * math.sin(a)), STEEL(), axle, (math.pi / 2, 0, 0), 10)
    for y in (-.18, .84):
        cyl(.052, .12, (-.30, y, 1.02), BRASS(), root, (math.pi / 2, 0, 0), 20)

    strap([[(-.60, .37, 1.02), (-.60, .37, 1.28), (-.60, .37, 1.58), (-.60, .37, 1.82)]], .45, webmat, root, across=(0, 1, 0))
    for z in (1.58, 1.68):
        cyl(.025, .52, (-.60, .37, z), BRASS(), root, (math.pi / 2, 0, 0), 16)
    for i in range(4):
        mark = box((.018, .455, .018), (-.60, .37, 1.25 + i * .08), STEEL(), root, .003)
        bake(mark, loc=lambda t, i=i: (-.60, .37, 1.25 + ((i * .08 + feed(t)) % .32)))

    pend = empty((.40, -.08, 1.20), root)
    bake(pend, rot=lambda t: (0, .43 * engage(t), 0))
    cyl(.028, .28, (0, 0, -.14), SAFE(), pend, n=20)
    ball(.06, (0, 0, -.28), SAFE(), pend, (1, .8, 1), n=24)
    disc(.045, .055, BRASS(), pend, (0, -.035, 0), 20)
    cyl(.045, .18, (.40, -.01, 1.20), STEEL(), root, (math.pi / 2, 0, 0), 16)
    paw = empty((.53, -.07, .80), root)
    prism([(-.49, -.025), (-.49, .025), (-.38, .045), (.04, .045), (.07, 0), (.04, -.045), (-.38, -.045)], .06, DARK(), paw, bevel=.006)
    disc(.05, .075, BRASS(), paw, (0, -.04, 0), 20)
    bake(paw, rot=lambda t: (0, .43 * engage(t), 0))
    cyl(.045, .20, (.53, .01, .80), STEEL(), root, (math.pi / 2, 0, 0), 16)
    for x in (.34, .66):
        box((.045, .12, .38), (x, .43, .49), BRASS(), root, .008)
    return root
