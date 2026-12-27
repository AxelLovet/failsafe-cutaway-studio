"""Scenes of pressure-cooker-locking-pin, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
CREAMWALL = (.57, .53, .43)
WOOD = (.31, .17, .075)
PALE = (.72, .81, .81)


def kitchen(warm=True):
    wall = CREAMWALL if warm else (.11, .20, .22)
    stage(floor=(.28, .18, .10), wall=wall, depth=2.7, z=-.9, kind='wood', w=12, h=8)
    counter = mat('wood', WOOD, .48, scale=4)
    tile = mat('paint', (.47, .52, .48), .65)
    grout = mat('paint', (.22, .28, .27), .7)
    box((7, 2.2, .13), (0, .15, -.07), counter, bevel=.025)
    box((7, 2.2, .78), (0, .15, -.52), mat('wood', (.19, .10, .045), .55), bevel=.02)
    box((7, .08, 2.1), (0, 2.55, .58), tile, bevel=0)
    for x in range(-8, 9):
        box((.018, .04, 2.1), (x * .42, 2.49, .58), grout, bevel=0)
    for z in range(6):
        box((7, .04, .018), (0, 2.49, -.45 + z * .42), grout, bevel=0)
    box((2.0, .36, .075), (-2.25, 2.20, 1.44), counter, bevel=.015)
    for x in (-2.9, -2.45, -2.0, -1.55):
        cyl(.13, .35, (x, 2.18, 1.65), mat('paint', (.67, .62, .50), .42), n=24)
        cyl(.14, .04, (x, 2.18, 1.85), BRASS(), n=24)
    box((1.4, .07, 1.5), (2.0, 2.45, 1.05), mat('paint', (.78, .70, .54), .45), bevel=.03)
    box((1.17, .04, 1.26), (2.0, 2.39, 1.05), mat('emit', (.42, .62, .69), emit=.8), bevel=.02)
    for x in (1.42, 2.0, 2.58):
        box((.045, .06, 1.3), (x, 2.36, 1.05), counter, bevel=.008)
    box((1.2, .06, .045), (2.0, 2.36, 1.05), counter, bevel=.008)
    area((-1.8, -.5, 3.1), (0, 0, .6), 180, (1, .76, .48), 1.4)
    point((2.0, 1.9, 1.6), 25, (1, .72, .43), .2)


def cooker(pinfn, vapour, showinside=True):
    steel = STEEL()
    dark = mat('paint', (.075, .095, .095), .38)
    brass = BRASS()
    food = mat('vinyl', (.67, .59, .38), .65)
    green = mat('vinyl', (.29, .42, .22), .65)
    steam = own('cookersteam', (.76, .86, .86), .19, .08, .8)
    root = empty()
    # The vessel, lid, handles and guide use the same dimensions in every view.
    profile = [(.38, .02), (.57, .08), (.62, .18), (.62, 1.04), (.59, 1.13)]
    if showinside:
        cutaway(profile, steel, root, wall=.055, open_=150, rim=brass)
    else:
        lathe(profile, steel, root, n=48)
    lathe([(.30, .015), (.50, .015), (.57, .045), (.57, .08)], dark, root, n=48)
    lathe([(.57, 1.08), (.64, 1.10), (.64, 1.16), (.57, 1.18)], brass, root, n=48)
    # A shallow round lid remains seated throughout all views.
    lid = [(.62, 1.15), (.60, 1.22), (.48, 1.29), (.23, 1.34), (.04, 1.35)]
    if showinside:
        cutaway(lid, steel, root, wall=.035, open_=150, rim=brass)
    else:
        lathe(lid, steel, root, n=48)
    cyl(.12, .10, (0, 0, 1.39), dark, root, n=32)
    ball(.13, (0, 0, 1.46), dark, root, (1, 1, .5), n=24)
    for sg in (-1, 1):
        box((.34, .24, .12), (sg * .73, 0, 1.03), dark, root, .035)
        box((.15, .27, .16), (sg * .58, 0, 1.03), steel, root, .025)
        for y in (-.08, .08):
            cyl(.025, .035, (sg * .66, y, 1.12), brass, root, n=12)
    # Fixed guide, cap and a visible lid lug. The pin is the only vermilion part.
    cyl(.10, .25, (.48, -.04, 1.24), brass, root, n=32)
    cyl(.073, .035, (.48, -.04, 1.38), dark, root, n=32)
    pin = empty((.48, -.04, 1.20), root)
    cyl(.041, .38, (0, 0, 0), SAFE(), pin, n=24)
    cyl(.068, .035, (0, 0, .205), SAFE(), pin, n=24)
    bake(pin, loc=lambda t: (.48, -.04, 1.20 + .18 * pinfn(t)))
    box((.20, .13, .065), (.30, -.04, 1.43), steel, root, .012)
    for x in (.23, .35):
        cyl(.018, .025, (x, -.04, 1.47), brass, root, n=12)
    for x, y, z, s in [(-.29, .12, .25, .16), (.02, .17, .22, .19), (.31, .13, .24, .15), (-.13, .13, .43, .13), (.21, .10, .41, .12)]:
        ball(s, (x, y, z), food if x < .2 else green, root, (1, .85, .72), n=20)
    # Animated suspended vapour stays inside the pot and changes continuously.
    for i in range(14):
        x = -.43 + (i % 5) * .20
        y = .10 + (i % 3) * .07
        z = .54 + (i % 4) * .12
        puff = ball(.10 + .015 * (i % 3), (x, y, z), steam, root, n=16)
        bake(puff, loc=lambda t, x=x, y=y, z=z, i=i: (x + .025 * math.sin(t * 1.7 + i), y, z + .045 * math.sin(t * 1.2 + i)), scale=lambda t, i=i: (lambda s: (s, s * .65, s * .8))(.03 + vapour(t) * (.75 + .12 * math.sin(t * 1.8 + i))))
    return root


def roomlights():
    three_lights((0, 0, .75), 2.5, 1.5)
    area((1.8, -2.2, 2.8), (0, 0, .9), 100, (.72, .86, 1), 1.5)


def mechanismback(col=(.30, .37, .36)):
    stage(floor=(.26, .17, .09), wall=col, depth=2.5, z=-.3, kind='wood', w=10, h=8)
    box((4.5, 1.8, .13), (0, .25, -.07), mat('wood', WOOD, .5), bevel=.025)
    for x in (-1.5, -1.0, -.5, 0, .5, 1.0, 1.5):
        box((.018, .04, 2.8), (x, 2.38, 1), mat('paint', (.36, .41, .39), .7), bevel=0)
    for z in (.0, .5, 1.0, 1.5, 2.0):
        box((4, .04, .018), (0, 2.38, z), mat('paint', (.36, .41, .39), .7), bevel=0)
    roomlights()


def pathoutline(move):
    # A translucent neutral outline illustrates the direction of the lid lug.
    ghost = empty((.30, -.19, 1.43))
    m = own('lidoutline', (.78, .85, .82), .26, .12, .45)
    for z in (-.045, .045):
        box((.24, .025, .015), (0, 0, z), m, ghost, .004)
    for x in (-.12, .12):
        box((.015, .025, .09), (x, 0, 0), m, ghost, .004)
    bake(ghost, loc=lambda t: (.30 + move(t), -.19, 1.43))


def shot_hook(D, E):
    world((.08, .10, .10), .7, (.25, .24, .20))
    kitchen(False)
    cook = person((-1.08, .32, 0), yaw=-.30, **HERO)
    cook.arms(lambda t: {'L': (-.15, .32), 'R': (-.38 - .28 * smooth(.08, .72, t), .42)})
    bake(cook.head, rot=lambda t: (.04 + .10 * smooth(.12, .8, t), .08, -.16))
    bake(cook.root, loc=lambda t: (-1.08 - .10 * smooth(.15, 1.1, t), .32 + .05 * smooth(.15, 1.1, t), 0))
    pressure = lambda t: .10 + .65 * smooth(.04, .78, t) + .23 * smooth(E['reveal'] - .35, E['reveal'] + .65, t)
    cooker(lambda t: smooth(.15, .95, t), pressure)
    roomlights()
    area((-.6, -1.5, 2.2), (0, .1, .85), 85, (1, .82, .58), 1.1)
    dust((0, -.5, 1.4), (1.4, .5, .8), 18, col=(1, .8, .6), size=.004)
    camera(lambda t: vlerp((.12, -4.75, 1.85), (.18, -3.75, 1.55), smooth(0, D, t)), lambda t: vlerp((-.16, 0, .76), (-.06, 0, .82), smooth(0, D, t)), 45, 8, lambda t: (0, .05, .95), shake=.002)


def shot_hidden(D, E):
    world((.11, .13, .12), .75, (.28, .31, .27))
    mechanismback((.50, .46, .37))
    reveal = lambda t: smooth(E['reveal'] - .4, E['reveal'] + .55, t)
    sectioncooker(lambda t: .25 + .75 * reveal(t), lambda t: .65, lambda t: 0.)
    point((.35, -.65, 1.7), 18, (1, .76, .48), .15)
    camera(lambda t: vlerp((.65, -3.0, 2.05), (.55, -1.75, 1.62), smooth(0, D, t)), lambda t: vlerp((.25, 0, 1.13), (.43, -.04, 1.29), smooth(0, D, t)), 45, 7, lambda t: (.48, -.04, 1.30), shake=.0015)


def shot_steam(D, E):
    world((.09, .14, .16), .8, (.30, .36, .35))
    mechanismback((.28, .38, .40))
    cooker(lambda t: .65 + .35 * smooth(E['gather'], E['gather'] + .8, t), lambda t: .16 + .80 * smooth(E['gather'] - .65, E['gather'] + .85, t))
    area((-.8, -1.8, 2.7), (0, 0, .8), 80, (1, .88, .7), 1.2)
    camera(lambda t: vlerp((-1.15, -3.7, 1.55), (-.65, -3.45, 1.35), smooth(0, D, t)), lambda t: (0, 0, .65), 45, 8, lambda t: (0, .1, .78), shake=.0015)


def shot_rises(D, E):
    world((.13, .13, .11), .8, (.32, .30, .23))
    mechanismback((.49, .43, .32))
    rise = lambda t: smooth(E['rise'] - .35, E['rise'] + .55, t)
    cooker(rise, lambda t: .45 + .4 * rise(t))
    point((.35, -.5, 1.65), 22, (1, .74, .45), .12)
    camera(lambda t: vlerp((-.45, -2.15, 1.38), (-.12, -1.9, 1.48), smooth(0, D, t)), lambda t: (.43, -.02, 1.31), 45, 8, lambda t: (.48, -.04, 1.36), shake=.001)


def shot_blocks(D, E):
    world((.11, .15, .16), .8, (.32, .38, .37))
    mechanismback((.38, .48, .47))
    # The tab starts visibly clear of the pin and travels to its left surface.
    # At contact its centre is .339: .339 + .10 = .48 - .041.
    nudge = lambda t: lerp(-.17, .039, smooth(max(0., E['stop'] - .76), E['stop'], t))
    blockdetail(nudge)
    area((.15, -1.3, 2.2), (.42, 0, 1.43), 60, (1, .85, .65), .8)
    camera(lambda t: vlerp((.16, -1.65, 1.52), (.25, -1.48, 1.49), smooth(0, D, t)), lambda t: (.29, -.04, 1.42), 45, 9, lambda t: (.38, -.04, 1.43), shake=.0005)


def shot_drops(D, E):
    world((.11, .12, .11), .8, (.32, .31, .27))
    mechanismback((.53, .47, .37))
    drop = lambda t: smooth(E['drop'] - .3, E['drop'] + .55, t)
    cooker(lambda t: 1 - drop(t), lambda t: .8 - .65 * smooth(.2, E['drop'] + .3, t))
    camera(lambda t: vlerp((.05, -2.25, 1.70), (.40, -2.05, 1.60), smooth(0, D, t)), lambda t: (.40, 0, 1.27), 45, 8, lambda t: (.48, -.04, 1.32), shake=.0015)


def shot_indicator(D, E):
    world((.13, .13, .11), .8, (.38, .34, .27))
    kitchen(True)
    settle = lambda t: smooth(E['settle'] - .35, E['settle'] + .3, t)
    cooker(lambda t: .25 * (1 - settle(t)), lambda t: .12)
    cook = person((-.84, .68, 0), yaw=-.32, **HERO)
    cook.arms(lambda t: {'L': (-.10, .25), 'R': (-.35 + .12 * settle(t), .30)})
    bake(cook.head, rot=lambda t: (.04 + .08 * settle(t), 0, -.16))
    roomlights()
    area((.6, -1.8, 2.5), (.48, 0, 1.35), 85, (1, .83, .62), 1.0)
    camera(lambda t: vlerp((-.12, -3.65, 1.82), (.03, -3.05, 1.69), smooth(0, D, t)), lambda t: vlerp((-.12, .12, 1.08), (-.08, .04, 1.16), smooth(0, D, t)), 45, 9, lambda t: (.42, -.04, 1.35), shake=.0015)


def shot_close(D, E):
    world((.09, .13, .14), .8, (.27, .33, .32))
    mechanismback((.33, .42, .41))
    retreat = lambda t: smooth(E['return'] - .35, E['return'] + .15, t)
    contact = lambda t: smooth(E['block'] - .45, E['block'], t)
    movement = lambda t: .039 - .055 * retreat(t) + .055 * contact(t)
    sectioncooker(lambda t: 1., lambda t: .83, movement)
    area((.3, -1.4, 2.35), (.45, 0, 1.36), 60, (1, .82, .62), .9)
    pull = lambda t: smooth(E['return'], D, t)
    camera(lambda t: vlerp((.42, -1.28, 1.50), (.35, -3.5, 1.70), pull(t)), lambda t: vlerp((.42, -.04, 1.36), (.12, 0, .80), pull(t)), 45, 8, lambda t: vlerp((.45, -.04, 1.40), (.25, 0, 1.05), pull(t)), shake=.0015)

def sectioncooker(pinfn, vapour, movement):
    """Cooker section with an exposed pin guide and a translucent lid lug.

    The lug's right edge meets the raised pin at x=.439. Its translucent
    material marks the attempted opening movement, not a second solid lid.
    """
    steel = STEEL()
    brass = BRASS()
    dark = mat('paint', (.075, .095, .095), .38)
    food = mat('vinyl', (.67, .59, .38), .65)
    green = mat('vinyl', (.29, .42, .22), .65)
    steam = own('cookersteam', (.76, .86, .86), .19, .08, .8)
    ghost = own('sectionlidghost', (.78, .85, .82), .36, .10, .45)
    edge = mat('paint', (.75, .79, .74), .5)
    root = empty()

    # The body and lid retain the dimensions and materials of the shared cooker.
    profile = [(.38, .02), (.57, .08), (.62, .18), (.62, 1.04), (.59, 1.13)]
    cutaway(profile, steel, root, wall=.055, open_=150, rim=brass)
    lathe([(.30, .015), (.50, .015), (.57, .045), (.57, .08)], dark, root, n=48)
    cutaway([(.57, 1.08), (.64, 1.10), (.64, 1.16), (.57, 1.18)], brass, root, wall=.035, open_=150, rim=steel)
    lid = [(.62, 1.15), (.60, 1.22), (.48, 1.29), (.23, 1.34), (.04, 1.35)]
    cutaway(lid, steel, root, wall=.035, open_=150, rim=brass)
    cyl(.12, .10, (0, 0, 1.39), dark, root, n=32)
    ball(.13, (0, 0, 1.46), dark, root, (1, 1, .5), n=24)

    for sg in (-1, 1):
        box((.34, .24, .12), (sg * .73, 0, 1.03), dark, root, .035)
        box((.15, .27, .16), (sg * .58, 0, 1.03), steel, root, .025)
        for y in (-.08, .08):
            cyl(.025, .035, (sg * .66, y, 1.12), brass, root, n=12)

    # Removing the camera-facing sector exposes the shaft inside its guide.
    guide = empty((.48, -.04, 0), root)
    cutaway([(.10, 1.115), (.10, 1.365)], brass, guide, wall=.034, open_=170, rim=steel)
    cutaway([(.073, 1.365), (.073, 1.40)], dark, guide, wall=.025, open_=170, rim=steel)
    for z in (1.15, 1.23, 1.31):
        cutaway([(.103, z), (.103, z + .012)], brass, guide, wall=.012, open_=170, rim=steel)
    pin = empty((.48, -.04, 1.20), root)
    cyl(.041, .38, (0, 0, 0), SAFE(), pin, n=24)
    cyl(.068, .035, (0, 0, .205), SAFE(), pin, n=24)
    bake(pin, loc=lambda t: (.48, -.04, 1.20 + .18 * pinfn(t)))

    # The ghosted lug translates horizontally in the lid's opening path.
    # Its end face reaches the pin's left surface without passing through it.
    lug = empty((.30, -.04, 1.43), root)
    box((.20, .13, .065), (0, 0, 0), ghost, lug, .008)
    for z in (-.033, .033):
        box((.20, .012, .009), (0, -.071, z), edge, lug, .003)
    for x in (-.10, .10):
        box((.009, .012, .066), (x, -.071, 0), edge, lug, .003)
    for x in (-.065, .045):
        cyl(.018, .018, (x, 0, .041), brass, lug, n=12)
    bake(lug, loc=lambda t: (.30 + movement(t), -.04, 1.43))

    # Neutral handle hardware and food keep the section recognisable when
    # the closing camera pulls back.
    for x, y, z, s in [(-.29, .12, .25, .16), (.02, .17, .22, .19), (.31, .13, .24, .15), (-.13, .13, .43, .13), (.21, .10, .41, .12)]:
        ball(s, (x, y, z), food if x < .2 else green, root, (1, .85, .72), n=20)
    for i in range(14):
        x = -.43 + (i % 5) * .20
        y = .10 + (i % 3) * .07
        z = .54 + (i % 4) * .12
        puff = ball(.10 + .015 * (i % 3), (x, y, z), steam, root, n=16)
        bake(puff, loc=lambda t, x=x, y=y, z=z, i=i: (x + .025 * math.sin(t * 1.7 + i), y, z + .045 * math.sin(t * 1.2 + i)), scale=lambda t, i=i: (lambda s: (s, s * .65, s * .8))(.03 + vapour(t) * (.75 + .12 * math.sin(t * 1.8 + i))))
    return root

def blockdetail(move):
    steel = STEEL()
    brass = BRASS()
    dark = mat('paint', (.075, .095, .095), .38)
    pale = mat('paint', (.72, .77, .73), .5)
    ghost = own('blockmotionoutline', (.82, .88, .85), .35, .08, .5)
    root = empty()
    profile = [(.38, .02), (.57, .08), (.62, .18), (.62, 1.04), (.59, 1.13)]
    cutaway(profile, steel, root, wall=.055, open_=150, rim=brass)
    lathe([(.30, .015), (.50, .015), (.57, .045), (.57, .08)], dark, root, n=48)
    cutaway([(.57, 1.08), (.64, 1.10), (.64, 1.16), (.57, 1.18)], brass, root, wall=.035, open_=150, rim=steel)
    lid = [(.62, 1.15), (.60, 1.22), (.48, 1.29), (.23, 1.34), (.04, 1.35)]
    cutaway(lid, steel, root, wall=.035, open_=150, rim=brass)
    cyl(.12, .10, (0, 0, 1.39), dark, root, n=32)
    ball(.13, (0, 0, 1.46), dark, root, (1, 1, .5), n=24)
    for sg in (-1, 1):
        box((.34, .24, .12), (sg * .73, 0, 1.03), dark, root, .035)
        box((.15, .27, .16), (sg * .58, 0, 1.03), steel, root, .025)
        for y in (-.08, .08):
            cyl(.025, .035, (sg * .66, y, 1.12), brass, root, n=12)
    guide = empty((.48, -.04, 0), root)
    cutaway([(.10, 1.115), (.10, 1.365)], brass, guide, wall=.034, open_=170, rim=steel)
    cutaway([(.073, 1.365), (.073, 1.40)], dark, guide, wall=.025, open_=170, rim=steel)
    for z in (1.15, 1.23, 1.31):
        cutaway([(.103, z), (.103, z + .012)], brass, guide, wall=.012, open_=170, rim=steel)
    pin = empty((.48, -.04, 1.38), root)
    cyl(.041, .38, (0, 0, 0), SAFE(), pin, n=24)
    cyl(.068, .035, (0, 0, .205), SAFE(), pin, n=24)
    tab = empty((.30, -.04, 1.43), root)
    box((.20, .13, .065), (0, 0, 0), pale, tab, .006)
    for x in (-.065, .045):
        cyl(.018, .018, (x, 0, .041), brass, tab, n=12)
    bake(tab, loc=lambda t: (.30 + move(t), -.04, 1.43))
    outline = empty((.30, -.125, 1.43), root)
    for z in (-.046, .046):
        box((.22, .008, .008), (0, 0, z), ghost, outline, .002)
    for x in (-.11, .11):
        box((.008, .008, .10), (x, 0, 0), ghost, outline, .002)
    bake(outline, loc=lambda t: (.30 + move(t), -.125, 1.43))
    return root
