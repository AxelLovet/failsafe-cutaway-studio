"""Shared parts and effects on top of the kit, taken from the first three episodes so later ones do not write them again.
Scenes written by an agent may only use kit, fx, math and random (see studio/guard.py). XZ is the picture plane, camera looks to +Y."""
import bpy, math, random
from mathutils import Vector
import kit
from kit import *

def mat(kind, col=(.5, .5, .5), rough=.4, emit=0., scale=8.):
    """kit.mat, with painted surfaces satin instead of mirror-like: lamps no longer show as white rectangles on walls."""
    m = kit.mat(kind, col, rough, emit, scale)
    if kind == "paint": next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Coat Roughness"].default_value = .45
    return m

def own(name, col, alpha=1., emit=0., rough=.1, ecol=None):
    """Named material with transparency and glow. alpha<1 = see-through. Reuse the same name for the same look."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; I = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = rough; I["Alpha"].default_value = alpha; I["Coat Weight"].default_value = 1 if rough < .3 else 0
    I["Emission Color"].default_value = (*(ecol or col), 1); I["Emission Strength"].default_value = emit
    if alpha < 1: m.surface_render_method = "BLENDED"
    return m

def glassy(col=(.62, .84, .92), alpha=.22, emit=0.): return own(f"glassy{col}{alpha}{emit}", col, alpha, emit, .05)

def puff_mat(col, strength, density, seed):
    """Soft, uneven, self-coloured volume look on a sphere: flames, smoke, steam."""
    m = bpy.data.materials.new("puff"); m.use_nodes = True; m.surface_render_method = "BLENDED"; n, L = m.node_tree.nodes, m.node_tree.links; I = next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs
    I["Base Color"].default_value = (0, 0, 0, 1); I["Specular IOR Level"].default_value = 0; I["Emission Color"].default_value = (*col, 1); I["Emission Strength"].default_value = strength
    lw, mr, ns, cr, mu, tc, mp = [n.new("ShaderNode" + k) for k in ("LayerWeight", "MapRange", "TexNoise", "MapRange", "Math", "TexCoord", "Mapping")]
    mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .05, .72, density, 0
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 3.2, 2; cr.inputs[1].default_value, cr.inputs[2].default_value = .30, .72; mp.inputs["Location"].default_value = (seed * 3.1, seed * 1.7, 0)
    L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], ns.inputs["Vector"]); L.new(ns.outputs[0], cr.inputs[0]); L.new(lw.outputs["Facing"], mr.inputs[0]); mu.operation = "MULTIPLY"
    L.new(mr.outputs[0], mu.inputs[0]); L.new(cr.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], I["Alpha"]); return m

PUFFS = {"fire": [((1, .47, .075), 1.25, .55), ((1, .20, .012), .95, .55), ((1, .065, .002), .62, .50)], "smoke": [((.16, .16, .17), 1, .42), ((.10, .10, .11), 1, .5)], "steam": [((.62, .68, .74), 1, .26), ((.50, .56, .62), 1, .30)]}
def plume(c, w, h, n, amount, kind="fire", rate=1.1, seed=0, parent=None):
    """Rising fire, smoke or steam at c, width w, height h, n puffs (15-45). amount(t) in 0..1."""
    if kind == "fire": n = int(n * 1.9)
    rnd = random.Random(seed); ms = [puff_mat(*p, seed + i + j * .37) for i, p in enumerate(PUFFS[kind]) for j in range(2)]
    for i in range(n):
        ph, x, y, tw, k = i / n + rnd.uniform(0, .5 / n), rnd.gauss(0, .38) * w, rnd.gauss(0, .30) * w, rnd.uniform(-3, 3), rnd.uniform(.75, 1.25)
        m = ms[min(len(ms) - 1, int(min(.999, abs(x) / (.62 * w + 1e-6) + rnd.uniform(0, .25)) * len(ms)))] if kind == "fire" else ms[int(rnd.random() * len(ms))]; o = ball(1, c, m, parent, n=20); o.visible_shadow = False
        def st(t, ph=ph, k=k): return (t * rate * k + ph) % 1
        def loc(t, x=x, y=y, i=i, st=st):
            u = st(t); q = (1 - .82 * u) if kind == "fire" else (1 + 1.1 * u)
            return (c[0] + x * q + .10 * w * wob(t, i + seed, 1.6), c[1] + y * q, c[2] + h * (u ** .85) * (.35 + .65 * amount(t)))
        def scl(t, st=st):
            u = st(t); a = amount(t); e = min(1, u * 7, (1 - u) * 5); s = (.25 * (1 - .60 * u) if kind == "fire" else .26 + .42 * u) * w * e * (a ** .6 if a > .01 else 0)
            return (s, s, s * (2.9 if kind == "fire" else 1))
        bake(o, loc=loc, rot=lambda t, tw=tw, i=i: (i, tw * t, i * 2), scale=scl)

def fire_light(c, energy, amount, seed=0, r=.25):
    """Flickering orange light to go with a fire plume."""
    l = point(c, 0, (1, .40, .09), r); bake_energy(l, lambda t: energy * amount(t) * (1 + .35 * wob(t, seed, 7))); return l

def spray(c, on, n=150, r0=.5, v=(1.5, 2.9), fall=3.2, size=.020, g=6.5, seed=0, parent=None):
    """Umbrella of falling drops around c while on(t) > 0."""
    rnd, m = random.Random(seed), own("drop", (.42, .70, .95), .72, .16, .04); T = v[0] * .25 + math.sqrt(2 * fall / g)
    for i in range(n):
        a, s, ph, up = rnd.uniform(0, 6.283), rnd.uniform(*v), rnd.random(), rnd.uniform(-.5, .5); o = ball(size * rnd.uniform(.6, 1.3), c, m, parent, n=8)
        def u(t, ph=ph): return (t / T + ph) % 1
        def loc(t, a=a, s=s, up=up, u=u): x = u(t) * T; return (c[0] + math.cos(a) * (r0 + s * x), c[1] + math.sin(a) * (r0 + s * x), c[2] + up * x - g / 2 * x * x)
        def rot(t, a=a, s=s, up=up, u=u): x = u(t) * T; return Vector((math.cos(a) * s, math.sin(a) * s, up - g * x)).to_track_quat("Z", "Y").to_euler()
        bake(o, loc=loc, rot=rot, scale=lambda t, u=u: (lambda e: (e, e, e * 3.4))(on(t) * min(1, u(t) * 12, (1 - u(t)) * 12)))

def _along(path, u):
    P = [Vector(p) for p in path]; L = [(b - a).length for a, b in zip(P, P[1:])]; s = u * sum(L)
    for a, b, l in zip(P, P[1:], L):
        if s <= l: return tuple(a.lerp(b, s / max(l, 1e-6)))
        s -= l
    return tuple(P[-1])
def flow(path, amount, m, n=24, speed=.5, size=.03, spread=.0, seed=0, parent=None):
    """Beads travelling along a path [(x,y,z), ...]: water, air, current, fuel. speed = path lengths per second, amount(t) 0..1 shows them."""
    rnd = random.Random(seed)
    for i in range(n):
        j = tuple(rnd.gauss(0, spread) for _ in range(3)); ph = i / n; o = ball(size, path[0], m, parent, n=10); o.visible_shadow = False
        def u(t, ph=ph): return (t * speed + ph) % 1
        bake(o, loc=lambda t, u=u, j=j: tuple(a + b for a, b in zip(_along(path, u(t)), j)), scale=lambda t, u=u: (lambda e: (e, e, e))(clamp(amount(t)) * min(1, u(t) * 10, (1 - u(t)) * 10)))

def shatter(c, t0, m, n=60, size=.06, speed=2., r=.15, g=5., seed=0):
    """Flat shards bursting from c at time t0 (invisible before)."""
    rnd = random.Random(seed)
    for _ in range(n):
        a, L = rnd.uniform(0, 6.283), size * rnd.uniform(.4, 1.2); p = (c[0] + r * math.cos(a), c[1] + r * .5 * math.sin(a), c[2] + rnd.uniform(-r, r)); s = speed * rnd.uniform(.3, 1.2)
        v = (math.cos(a) * s, math.sin(a) * s - .3, rnd.uniform(-.4, 1.) * speed * .6); w = [rnd.uniform(-14, 14) for _ in range(3)]; o = prism([(0, 0), (L, .2 * L), (.45 * L, L)], .008, m, bevel=0, loc=p)
        bake(o, loc=lambda t, p=p, v=v: (lambda x: (p[0] + v[0] * x, p[1] + v[1] * x, p[2] + v[2] * x - g / 2 * x * x))(max(0, t - t0)), rot=lambda t, w=w: tuple(q * max(0, t - t0) for q in w), scale=lambda t: (1, 1, 1) if t >= t0 else (0, 0, 0))

def _sweep(pts, r, m, parent=None, sides=16):
    P = [Vector(p) for p in pts]; n = len(P); v = []; ref = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); ref = ref or (Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0)))
        a = (ref - d * ref.dot(d)).normalized(); ref = a; b = d.cross(a); v += [tuple(p + (a * math.cos(6.28319 * k / sides) + b * math.sin(6.28319 * k / sides)) * r) for k in range(sides)]
    f = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(n - 1) for k in range(sides)]
    return kit._obj("tube", v, f + [tuple(range(sides - 1, -1, -1)), tuple((n - 1) * sides + k for k in range(sides))], m, parent)
def tube(path, r, m, parent=None, sides=16):
    """Smooth pipe, hose, wire or bar through the points of path, with rounded corners."""
    pts = []
    for a, b in zip(path, path[1:]): pts += line(a, b, max(r * .6, .02))[:-1]
    pts.append(tuple(path[-1])); return _sweep(_round(pts), r, m, parent, sides)
def _round(pts, k=6):
    out = []
    for i in range(len(pts)):
        j = min(k, i, len(pts) - 1 - i); w = pts[i - j: i + j + 1]; out.append(tuple(sum(p[a] for p in w) / len(w) for a in range(3)))
    return out

def spring(r, h, turns, m, wire=.03, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Coil spring standing on Z from loc up to loc+h. Animate its compression by baking scale z."""
    n = int(turns * 20); o = _sweep([(r * math.cos(6.283 * i / 20), r * math.sin(6.283 * i / 20), h * i / n) for i in range(n + 1)], wire, m, parent, 10); o.location, o.rotation_euler = loc, rot; return o

def gear(r, depth, teeth, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), tooth=.12):
    """Toothed wheel in the XZ picture plane: turn it by baking rot y."""
    p = []
    for i in range(teeth):
        for f, q in ((0, 1 - tooth), (.25, 1 - tooth), (.35, 1), (.65, 1), (.75, 1 - tooth)): a = 6.2832 * (i + f) / teeth; p.append((r * q * math.cos(a), r * q * math.sin(a)))
    return prism(p, depth, m, parent, loc, rot, .006)

def disc(r, depth, m, parent=None, loc=(0, 0, 0), n=48):
    """Round plate facing the camera (axis along Y)."""
    return prism([(r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n)) for i in range(n)], depth, m, parent, loc)

def rrect(w, h, r, n=9):
    """Rounded rectangle outline in XZ, for prism() and plate()."""
    return [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)) for i in range(n + 1)]

def plate(outer, inner, depth, m, parent=None, loc=(0, 0, 0), bevel=.02):
    """Panel with an opening, for cutaways and pipes seen in section: outer and inner outlines need the same number of points."""
    n, d = len(outer), depth / 2; v = [(x, y, z) for y in (-d, d) for pts in (outer, inner) for x, z in pts]; f = []
    for i in range(n):
        j = (i + 1) % n; f += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    o = kit._obj("plate", v, f, m, parent, loc)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method = bevel, 2, "ANGLE"
    return o

def person(*a, **k):
    """Figure with the mouth seated on the face. Same arguments as Figure."""
    f = Figure(*a, **k)
    if f.mouth and not k.get("beard"): f.mouth.location = (0, -.247, .125)
    return f

def stage(floor=(.20, .10, .05), wall=(.03, .11, .13), depth=3., z=0., kind="wood", w=16., h=12.):
    """Floor at height z and a back wall behind the subject: use it so no shot floats in a void."""
    box((w, depth * 2 + 4, .2), (0, depth - (depth * 2 + 4) / 2, z - .1), mat(kind, floor, .5), None, 0); box((w, .2, h), (0, depth, z + h / 2 - 2), mat("concrete", wall, .85, scale=2), None, 0)

def three_lights(target=(0, 0, .6), e=1., size=1.2):
    """Warm key from the left, cool fill from the right, amber rim from behind. e scales with subject size squared (1 = about 1 unit tall)."""
    x, y, z = target; area((x - 2.6, y - 3.2, z + .9), target, 95 * e, (1, .88, .74), size); area((x + 2.8, y - 2., z + .3), target, 48 * e, (.45, .72, 1), size * 1.2); area((x + .4, y + 2.4, z + 1.2), target, 60 * e, (1, .72, .45), size)

def push(a, b, t0=0., t1=None):
    """Smooth move from point a to point b, for camera(loc, target)."""
    return lambda t: vlerp(a, b, smooth(t0, t1 if t1 is not None else kit.NF / kit.FPS, t))

def sit(f):
    """Bend the legs of a person/Figure forward so it sits: use it for every driver, passenger or seated figure. The seat top belongs at the figure's z + 0.38."""
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            if o.location[2] > .4: o.rotation_euler = (-1.45, 0, 0)
            else: o.location = (o.location[0], -.47, .46); o.rotation_euler = (-.2, 0, 0)
    return f

def strap(paths, width, m, parent=None, thick=.012, across=(0, 1, 0)):
    """Flat flexible band (seat belt, webbing, ribbon, leaf spring, film) through the points of paths[0], corners rounded, broad side along `across`.
    Give more paths with the same number of points and animate with bake_keys(o, [lambda t: 0..1, ...]) to bend or tighten it. End it at a real anchor or buckle.
    Over a seated figure use points just in front of the coat: shoulder (x, y-.05, z+.95), chest (x, y-.25, z+.75), hip (x, y-.25, z+.50), with across=(1, 0, 0)."""
    def build(path):
        pts = []
        for a, b in zip(path, path[1:]): pts += [tuple(Vector(a).lerp(Vector(b), i / 14)) for i in range(14)]
        P = [Vector(p) for p in _round(pts + [tuple(path[-1])], 4)]; v = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = Vector(across); a = (a - d * a.dot(d)); a = a.normalized() if a.length > 1e-3 else d.orthogonal().normalized(); n = d.cross(a)
            v += [tuple(p + a * x * width / 2 + n * y * thick / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return v
    v = build(paths[0]); n = len(v) // 4; f = [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(n - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * n - 4 + k for k in range(4))]
    o = kit._obj("strap", v, f, m, parent, smooth_=False)
    if len(paths) > 1:
        o.shape_key_add(name="Basis")
        for j, p in enumerate(paths[1:]): o.shape_key_add(name=f"k{j}").data.foreach_set("co", [c for q in build(p) for c in q])
    return o

def cutaway(profile, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), wall=.04, open_=150, n=60, rim=None):
    """Round object sliced open towards the camera: pot, tank, cylinder, pipe, bottle, valve body, bell. profile = outer [(radius, z), ...] from bottom to top like lathe;
    `wall` is the thickness, `open_` the missing angle in degrees (0 < open_ < 300). The cut faces show the thickness, in material `rim` (default BRASS()). Put the inner parts at the axis."""
    a0 = math.radians(-90 + open_ / 2); span = 2 * math.pi - math.radians(open_); prof = [(max(r, 1e-3), z) for r, z in profile]; k = len(prof)
    inner = [(max(r - wall, 5e-4), z + (wall if i == 0 and r - wall <= wall else 0)) for i, (r, z) in enumerate(prof)]; ring_ = prof + inner[::-1]; q = len(ring_); v = []
    for i in range(n + 1): a = a0 + span * i / n; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in ring_]
    f = [(i * q + j, (i + 1) * q + j, (i + 1) * q + (j + 1) % q, i * q + (j + 1) % q) for i in range(n) for j in range(q)]; c = len(f)
    for e in (0, n * q): f += [(e + j, e + j + 1, e + q - 2 - j, e + q - 1 - j) for j in range(k - 1)]
    o = kit._obj("cutaway", v, f, m, parent, loc, rot); o.data.materials.append(rim or BRASS())
    for p in o.data.polygons[c:]: p.material_index, p.use_smooth = 1, False
    b = o.modifiers.new("b", "EDGE_SPLIT"); b.split_angle = math.radians(35); return o
