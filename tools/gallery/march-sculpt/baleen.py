"""Irin Baleen. Use the separate afterward-studio model in the restored package."""

import bpy, bmesh, sys, random
from pathlib import Path
from math import cos, sin, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["Irin Baleen"]
rig = body.find_armature()
assert len(body.data.vertices) == 29323 and len(rig.data.bones) == 14
rig.name = "Irin Baleen • filter bearer"
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)


# Keep the stitched water-carrier dress. Replace detached accessories,
# floating boots and solid painted chest with independent volumes.
def label(side):
    return "." + str(side)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


scale = 0.512
hip = V((0, 0, 0.892))
face = V((0.006, -0.078, 1.776))
basin = V((0, -0.237, 1.375))


def lip_point(a):
    return basin + V(
        (0.268 * sin(a), -0.236 * cos(a), -0.055 * cos(a) + 0.006 * sin(7 * a))
    )


m = bmesh.new()
m.from_mesh(body.data)
weights = m.verts.layers.deform.active
remove = []
for v in m.verts:
    group = body.vertex_groups[max(v[weights].keys(), key=v[weights].get)].name
    if group != "Body" or any(
        f.material_index in (14, 15, 16, 17) for f in v.link_faces
    ):
        remove.append(v)
        continue
    v.co *= scale
bmesh.ops.delete(m, geom=remove, context="VERTS")
m.to_mesh(body.data)
m.free()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for old, new in [
    ("Silt left", "Thigh.-1"),
    ("Silt right", "Thigh.1"),
    ("Body", "Spine"),
    ("Water carrier", "Head"),
]:
    bones[old].name = new


def joint(name, start, end, parent):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = start
    bone.tail = end
    bone.parent = bones[parent] if parent else None


joint("Root", hip - Z * 0.181, hip, None)
joint("Spine", hip, V((0, 0, 1.552)), "Root")
joint("Filter nape", V((0, 0, 1.552)), face - Z * 0.064, "Spine")
joint("Head", face - Z * 0.064, face + Z * 0.082, "Filter nape")
legs = {}
arms = {}
grips = {}
drops = []
joint("Chest trough", V((0, -0.061, 1.303)), basin, "Spine")
canteen = V((-0.201, -0.162, 1.126))
joint("Water can", canteen, canteen - Z * 0.188, "Spine")
for i in range(11):
    p = lip_point((i - 5) * 0.067)
    joint("Surge." + str(i), p, p + Z * 0.047, "Chest trough")
for i in range(6):
    p = lip_point((i - 2.5) * 0.145)
    drops.append(("Drip." + str(i), p, 0))
for side in (-1, 1):
    s = label(side)
    d = str(side)
    ankle = V((side * 0.156, side * 0.056, 0.125))
    start = hip + X * 0.11 * side
    knee = start.lerp(ankle, 0.533) - Y * 0.166
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
    a = V((side * 0.217, 0.005, 1.504))
    e = V((side * 0.349, -0.019, 1.174))
    w = V((side * 0.474, -0.116, 0.917))
    grip = w + V((side * 0.024, -0.039, -0.054))
    arms[side] = (a, e, w)
    grips[side] = grip
    joint("Carrier sleeve" + d + ".proximal", a, e, "Spine")
    joint(
        "Carrier sleeve" + d + ".distal",
        e,
        e - Z * 0.115,
        "Carrier sleeve" + d + ".proximal",
    )
    joint("Bucket wrist" + d + ".proximal", e, w, "Carrier sleeve" + d + ".proximal")
    joint("Bucket wrist" + d + ".distal", w, grip, "Bucket wrist" + d + ".proximal")
    joint("Pail" + s, grip, grip - Z * 0.405, "Bucket wrist" + d + ".distal")
    for j in range(4):
        p = grip - Z * 0.486 + X * (j - 1.5) * 0.042 - Y * 0.045
        drops.append(("Leak" + s + "." + str(j), p, side))
for name, p, side in drops:
    joint(name, p, p + Z * 0.035, "Pail" + label(side) if side else "Chest trough")
bpy.ops.object.mode_set(mode="OBJECT")


def bind(v, pairs):
    for i in [g.group for g in v.groups]:
        body.vertex_groups[i].remove([v.index])
    for name, w in pairs.items():
        if w > 0:
            group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            group.add([v.index], w, "REPLACE")


b = portrait(rig)
rng = random.Random(99)
front = paint("Hearthmere water carrier", folder / "march-concepts/irin_baleen.webp")
back = paint("Wet flax", folder / "march-back-paintings/irin_baleen-rear.webp")
for v in body.data.vertices:
    f = ease((v.co.z - 0.695) / 0.53)
    bind(v, {"Spine": f, "Root": 1 - f})
flesh = material("Vellum", (0.255, 0.141, 0.096))
faint = material("Horn", (0.38, 0.218, 0.154))
night = material("Umber", (0.034, 0.017, 0.012))
rim = material("Flush", (0.262, 0.119, 0.089))
lip = material("Quiet mouth", (0.117, 0.051, 0.039))
white = material("Pale cornea", (0.62, 0.494, 0.367))
white.roughness = 0.31
hemp = material("Ecru thread", (0.241, 0.152, 0.093))
knot = material("Wet hide", (0.095, 0.056, 0.029))
wine = material("Dyed lace", (0.121, 0.032, 0.027))
wood = material("Oak soles", (0.059, 0.032, 0.015))
copper = material("Brass", (0.366, 0.187, 0.069))
copper.metallic = 0.78
iron = material("Oxide", (0.13, 0.072, 0.038))
iron.metallic = 0.72


def surface(name, fn, n, m, mat, uvfn):
    o = b.grid(name, fn, n, m, mat)
    uv(o, lambda i: uvfn((i % (n + 1)) / n, (i // (n + 1)) / m))
    return o


def tube(fn, r, mat, n=18):
    b.tube(
        "Binding",
        lambda t: fn(min(1, max(0, t))),
        r if callable(r) else lambda t: r,
        mat,
        n,
    )


def ring(p, x, y, r, mat, n=24):
    tube(lambda u: p + x * cos(u * tau) + y * sin(u * tau), r, mat, n)


def form(p, r, mat, n=14):
    return b.grid(
        "Form",
        lambda u, v: p
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                r[2] * cos(pi * v),
            )
        ),
        n,
        n // 2,
        mat,
    )


ivory = material("Whalebone", (0.59, 0.429, 0.282))
bone = material("Tooth root", (0.391, 0.266, 0.158))
hair = [
    material("Damp hair " + str(i), (0.067 * r, 0.041 * r, 0.029 * r))
    for i, r in enumerate((0.26, 0.42, 0.71, 1, 1.45))
]
water = material("Rain", (0.183, 0.317, 0.346))
water.roughness = 0.13
water.metallic = 0.34
spark = material("Silver thread", (0.578, 0.74, 0.729))
spark.roughness = 0.16
# The painted profile ends just below the mouth. The chin is a tooth ridge
# with a narrow dark underside that receives the individual filter roots.
b.bone = "Head"
turn = Q(Z, 0.274) @ Q(X, -0.392)


def local(x, y, z):
    return face + turn @ V((x, -y, z))


profiles = [
    (-0.076, 0.002, 0.051, 0.049),
    (-0.073, 0.024, 0.063, 0.018),
    (-0.066, 0.043, 0.069, -0.011),
    (-0.054, 0.055, 0.068, -0.036),
    (-0.038, 0.058, 0.067, -0.052),
    (-0.022, 0.065, 0.062, -0.067),
    (-0.011, 0.07, 0.063, -0.075),
    (0.003, 0.069, 0.061, -0.08),
    (0.019, 0.067, 0.068, -0.082),
    (0.04, 0.065, 0.062, -0.076),
    (0.057, 0.059, 0.051, -0.065),
    (0.071, 0.046, 0.038, -0.052),
    (0.081, 0.027, 0.019, -0.032),
    (0.086, 0, -0.006, -0.006),
]


def section(z):
    for a, c in zip(profiles, profiles[1:]):
        if z <= c[0]:
            t = (z - a[0]) / (c[0] - a[0])
            return [p + (q - p) * t for p, q in zip(a[1:], c[1:])]
    return profiles[-1][1:]


def depth(x, z):
    w, f, _ = section(z)
    dx = abs(x)

    def node(a, b, r, h):
        return exp(-(((dx - a) / r) ** 2) - ((z - b) / h) ** 2)

    return (
        f * sqrt(max(0, 1 - (x / max(0.0001, w)) ** 2))
        - 0.009 * node(0.027, 0.004, 0.021, 0.013)
        + 0.006 * node(0.035, -0.012, 0.021, 0.01)
        - 0.004 * node(0.04, -0.026, 0.018, 0.015)
        + 0.006 * node(0.021, 0.021, 0.024, 0.007)
        + 0.007 * node(0, -0.06, 0.022, 0.01)
    )


def cheek(u, v, rear=False):
    z = -0.046 + 0.132 * v
    w, _, back_y = section(z)
    a = pi * (u - 0.5)
    x = sin(a) * w
    y = back_y * cos(a) if rear else depth(x, z)
    return local(x, y, z)


def portrait_uv(u, v):
    p = cheek(u, v) - face
    return ((315.9 + 189 * p.x) / 627, 1 - (30.3 - 214 * p.z) / 627)


surface("Filter portrait", cheek, 64, 47, front, portrait_uv)
b.grid("Hairline", lambda u, v: cheek(u, v, True), 37, 31, hair[1])


def nasal(u, v):
    x = (u - 0.5) * (0.024 + 0.012 * v)
    z = 0.019 - 0.04 * v
    y = depth(x, z) + 0.017 * sin(pi * v**1.64) * sin(pi * u) ** 1.3
    return local(x, y, z)


surface(
    "Bridge",
    nasal,
    27,
    27,
    front,
    lambda u, v: ((329.6 + 7 * (u - 0.5)) / 627, 1 - (20 + 10 * v) / 627),
)
for side in (-1, 1):
    form(local(side * 0.009, 0.071, -0.014), (0.006, 0.005, 0.004), flesh)
    form(local(side * 0.008, 0.075, -0.016), (0.003, 0.0018, 0.0016), night, 10)
    ear = local(side * 0.067, -0.009, -0.016)
    form(ear, (0.011, 0.012, 0.021), flesh, 18)
    form(ear + side * X * 0.008, (0.005, 0.009, 0.014), lip)
    ring(ear + X * 0.009 * side, Y * 0.01, Z * 0.018, 0.0034, faint)

    def lid(t, v):
        x = side * (0.012 + 0.031 * t)
        z = 0.006 + 0.002 * t + v * 0.0026 * sin(pi * t)
        return local(
            x, depth(x, z) + 0.001 + 0.005 * sin(pi * t) * (1 - 0.33 * v * v), z
        )

    b.grid("Milk eye", lambda u, v: lid(u, 2 * v - 1), 24, 10, white)
    form(lid(0.5, 0.18) - Y * 0.00032, (0.0028, 0.00052, 0.0027), hemp)
    form(lid(0.5, 0.24) - Y * 0.00084, (0.0014, 0.00043, 0.0014), knot)
    form(lid(0.464, 0.42) - Y * 0.00114, (0.00072, 0.00038, 0.00076), white)
    for sign in (-1, 1):
        tube(lambda t: lid(t, sign), lambda t: 0.00064 + 0.00091 * sin(pi * t), rim, 18)
    tube(
        lambda t: lid(t, 1) - Y * 0.001, lambda t: 0.0003 + 0.00048 * sin(pi * t), night
    )

    def brow(t):
        x = side * (0.011 + 0.038 * t)
        z = 0.016 + 0.006 * sin(pi * t) - 0.003 * t
        return local(x, depth(x, z), z)

    tube(brow, lambda t: 0.0005 + 0.0023 * sin(pi * t), knot)


def mouth(u, d):
    x = (u - 0.5) * 0.044
    z = -0.033 - 0.006 * (x / 0.022) ** 2 + d * 0.0035 * sin(pi * u)
    return local(x, depth(x, z) + 0.002 * sin(pi * u), z)


for k, mat in [(-1, rim), (1, lip), (0, night)]:
    tube(
        lambda t: mouth(t, k) - Y * (0.001 if k == 0 else 0),
        lambda t: 0.0003 + (0.0012 if k == 0 else 0.002) * sin(pi * t),
        mat,
    )
# Wind the loose hair back into a low, knotted coil. Flyaways are
# distributed separately from the heavy locks along each temple.
bun = face + V((-0.018, 0.127, -0.025))
form(bun, (0.059, 0.054, 0.052), hair[0], 22)
for i in range(81):
    a = tau * i / 81
    radius = 0.074 + rng.uniform(-0.005, 0.005)
    phase = rng.random() * tau

    def lock(t):
        w = (radius + 0.004 * sin(17 * t + phase)) * (0.68 + 0.32 * ease(t / 0.209))
        angle = a + 0.121 * sin(7 * t + phase) + 0.73 * t * t
        origin = local(
            w * sin(angle), 0.014 + 0.031 * cos(a) - 0.102 * t, w * cos(angle) + 0.014
        )
        return origin.lerp(bun, ease((t - 0.42) / 0.58)) + 0.011 * X * sin(
            13 * t + phase
        )

    tube(
        lock,
        lambda t: 0.0053 * (1 - 0.81 * t * t) * (0.19 + 0.81 * ease(t / 0.146)),
        rng.choice(hair),
        22,
    )
for i in range(28):
    side = 1 if i % 2 else -1
    a = 0.514 + 0.112 * (i // 2)
    phase = i * 0.637

    def wisp(t):
        u = a + 0.119 * sin(9 * t + phase)
        r = 0.079 + 0.013 * sin(pi * t) + 0.005 * sin(18 * t + phase)
        return local(
            side * r * sin(u),
            0.019 + 0.009 * cos(a) - 0.139 * t,
            0.014 + r * cos(u) - 0.031 * t + 0.012 * sin(8 * t + phase),
        )

    tube(wisp, lambda t: 0.0029 * sin(pi * t) ** 0.54 + 0.0003, hair[i % 5], 25)
for i in range(29):
    alpha = i * tau / 29

    def coil(t):
        a = t * tau + 0.72 * alpha
        r = 0.051 + 0.019 * sin(2 * a + alpha)
        return bun + V(
            (r * cos(a), 0.058 * cos(alpha) + 0.021 * sin(4 * a + i), r * sin(a))
        )

    tube(coil, lambda t: 0.0031 + 0.0015 * sin(5 * t + alpha), rng.choice(hair), 26)
ring(bun - Y * 0.039, X * 0.056, Z * 0.042, 0.006, wood)
b.bone = "Filter nape"


def nape(u, v):
    a = tau * u
    r = 0.048 + 0.066 * (1 - v) ** 2 + 0.007 * cos(13 * a + v)
    return V((r * sin(a), -0.043 * v - r * cos(a), 1.394 + 0.37 * v))


surface(
    "Corded nape",
    nape,
    52,
    24,
    back,
    lambda u, v: (0.493 + 0.028 * sin(tau * u), 0.788 + 0.091 * v),
)
for i in range(15):
    tube(
        lambda t: nape(0.25 + 0.5 * i / 14 + 0.022 * sin(4 * t + i), t),
        lambda t: 0.004 + 0.002 * cos(7 * t + i),
        bone,
    )
# Full boots, soles and puttees beneath the torn central gown.
for side in (-1, 1):
    suffix = "." + str(side)
    base = legs[suffix][2] - Z * 0.125
    b.bone = "Foot" + suffix

    def boot(t, v):
        z, w, l, off = [
            (0.0, 0.067, 0.141, -0.067),
            (0.025, 0.072, 0.147, -0.067),
            (0.061, 0.075, 0.149, -0.067),
            (0.089, 0.07, 0.133, -0.052),
            (0.124, 0.059, 0.089, -0.021),
            (0.158, 0.057, 0.07, 0),
            (0.208, 0.061, 0.069, 0),
        ][round(v * 6)]
        return base + V(
            (
                w * sin(t * tau) + 0.11 * side * (l * cos(t * tau) - off),
                off - l * cos(t * tau),
                z,
            )
        )

    surface(
        "Marsh boots",
        boot,
        37,
        6,
        front,
        lambda t, v: (0.5 + 0.085 * side + 0.021 * sin(t * tau), 0.061 + 0.092 * v),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix
    form(base + Z * 0.265, (0.064, 0.063, 0.159), night)
    for j in range(8):
        tube(
            lambda t: base
            + V(
                (
                    0.069 * sin(tau * t),
                    0.075 * cos(tau * t),
                    0.162 + 0.023 * j + 0.012 * sin(tau * t + j),
                )
            ),
            0.009,
            knot if j % 2 else wood,
            27,
        )
    for k in (-1, 1):
        tube(
            lambda t: base
            + V(
                (
                    0.072 * sin(k * tau * 2 * t),
                    -0.076 * cos(k * tau * 2 * t),
                    0.143 + 0.206 * t,
                )
            ),
            0.005,
            hemp,
            44,
        )

# Hollow chest trough. The two walls curve back to the sternum around
# an inset water surface. Reinforce the rim above each vertical stave.
b.bone = "Chest trough"


def basin_wall(u, v, inside=False):
    a = tau * u
    radius = 0.718 + 0.282 * (1 - v) ** 0.56 - (0.042 if inside else 0)
    p = lip_point(a)
    return V(
        (
            p.x * radius,
            -0.237 + (p.y + 0.237) * radius + 0.054 * v,
            p.z * (1 - v) + (1.142 + 0.009 * cos(5 * a)) * v,
        )
    )


surface(
    "Weathered trough",
    basin_wall,
    72,
    19,
    front,
    lambda u, v: (0.619 + 0.104 * sin(tau * u), 0.711 - 0.054 * v),
)
b.grid("Inside", lambda u, v: basin_wall(u, v, True), 72, 14, knot)
b.grid(
    "Lower plate",
    lambda u, v: basin_wall(u, 1).lerp(V((0, -0.181, 1.135)), v),
    72,
    8,
    wood,
)


def pool(u, v):
    a = tau * u
    return V(
        (
            0.217 * v * sin(a),
            -0.217 - 0.188 * v * cos(a),
            1.302 + 0.004 * v * sin(6 * a + 9 * v),
        )
    )


b.grid("Clear water", pool, 64, 15, water)
for v in [0.648, 0.936]:
    tube(lambda t: pool(t, v), 0.0015, spark, 49)
tube(lambda t: lip_point(t * tau), 0.0167, bone, 62)
tube(lambda t: lip_point(t * tau) + Z * 0.009, 0.0058, ivory, 62)
tube(lambda t: basin_wall(t, 0.935), 0.008, wood, 61)
for i in range(18):
    a = i / 18
    tube(lambda t: basin_wall(a, t), 0.0067, knot, 14)
    form(basin_wall(a, 0.094), (0.009, 0.009, 0.009), copper, 9)
# Skin the combs to the jaw and the rim independently. Register a
# temporary vertex group here and replace it after joining the surfaces.
b.bone = "Head"


def ridge(u):
    a = pi * (u - 0.5)
    return local(0.057 * sin(a), 0.065 * cos(a), -0.046 + 0.007 * abs(sin(a)))


tube(ridge, 0.0067, rim, 32)
surface(
    "Palate",
    lambda u, v: ridge(u).lerp(cheek(u, 0, True), v),
    32,
    10,
    front,
    lambda u, v: (0.526 + 0.024 * (u - 0.5), 0.936 - 0.008 * v),
)
b.bone = "Comb guides"
for i in range(24):
    u = i / 23
    x = 2 * u - 1
    start = ridge(u)
    end = lip_point(x * 1.823)

    def reed(t):
        # Tip of each comb stays anchored to the painted rim through
        # breathing and the full downward tip of the trough.
        return V(
            (
                start.x + (end.x - start.x) * t**2.34,
                start.y + (end.y - start.y) * t**2.14,
                start.z + (end.z - start.z) * (1 - (1 - t) ** 1.52),
            )
        )

    tube(
        reed,
        lambda t: 0.0047 + 0.0014 * cos(6 * t) + 0.0029 * t * t,
        ivory if i % 4 else bone,
        36,
    )
    tube(
        lambda t: reed(t) - Y * 0.0042,
        lambda t: 0.0013 + 0.0007 * sin(pi * t),
        bone if i % 2 else faint,
        24,
    )
# Layer the back of the carrier's shawl over the roots of the filter.
b.bone = "Spine"


# Folds continue up to both acromia. Cap the sleeve seams with a soft
# shawl, adding over-shoulder straps to support the iron can.
def mantle(u, v):
    angle = u * tau
    z = 1.592 - 0.214 * v + 0.028 * cos(angle * 7 + v * 4)
    radius = 0.126 + 0.093 * v + 0.012 * sin(angle * 13 + v)
    return V(((0.207 + 0.028 * v) * sin(angle), radius * cos(angle), z))


surface(
    "Shoulder mantle",
    mantle,
    67,
    29,
    back,
    lambda u, v: (0.482 + 0.107 * sin(tau * u), 0.813 - 0.088 * v),
)
tube(lambda t: mantle(t, 0.073), 0.006, hemp, 49)
for side in [-1, 1]:

    def cord(t, v):
        angle = (t - 0.5) * 3.03
        return V(
            (
                side * (0.175 + 0.043 * (v - 0.5) + 0.017 * sin(angle * 3)),
                -0.211 * sin(angle),
                1.474 + 0.141 * cos(angle),
            )
        )

    surface(
        "Shoulder straps",
        cord,
        37,
        6,
        back,
        lambda u, v: (0.549 + 0.021 * v, 0.791 - 0.119 * u),
    )
    for v in [0, 1]:
        tube(lambda t: cord(t, v), 0.0051, wood, 33)


def shawl(u, v):
    a = (u - 0.5) * 3.8
    r = 0.174 + 0.027 * cos(a * 11 + v) + 0.027 * v
    return V(
        (
            (0.231 + 0.014 * v) * sin(a),
            0.022 + r * cos(a),
            1.581
            - 0.051 * cos(a)
            - 0.247 * v
            + 0.038 * v * sin(a * 8 + u)
            - 0.149 * u * v,
        )
    )


surface(
    "Torn shawl",
    shawl,
    62,
    18,
    back,
    lambda u, v: (0.5 - 0.269 * (u - 0.5), 0.802 - 0.138 * v),
)
for v in [0.054, 0.987]:
    tube(lambda t: shawl(t, v), 0.005, hemp, 49)
for i in range(29):
    p = shawl(rng.random(), 1)
    reach = 0.035 + rng.random() * 0.064
    tube(
        lambda t: p - Z * t * reach + X * 0.007 * sin(9 * t + i),
        lambda t: 0.0029 * (1 - 0.77 * t),
        hemp if i % 3 else wine,
        8,
    )
# The brass can and the split strap are distinct from both wooden pails.
for rear in (False, True):

    def belt(t, v):
        z = 1.561 - 0.481 * v
        return V(
            (
                -0.191 + 0.067 * v + 0.048 * (t - 0.5) + 0.054 * sin(4 * v),
                (0.153 + 0.09 * sin(v * 2.4)) * (1 if rear else -1),
                z,
            )
        )

    surface(
        "Water strap",
        belt,
        7,
        29,
        back,
        lambda u, v: (0.599 - 0.077 * v + 0.017 * (u - 0.5), 0.845 - 0.187 * v),
    )
    for edge in [0, 1]:
        tube(lambda t: belt(edge, t), 0.0052, knot, 26)
    for i in range(10):
        form(belt(0.5, 0.13 + 0.074 * i), (0.006, 0.006, 0.006), copper, 8)
    for x in [0.0, 1.0]:
        tube(lambda t: belt(x, 0.498 + t * 0.086), 0.005, copper, 11)
        tube(lambda t: belt(t, 0.498 + x * 0.086), 0.005, copper, 11)
b.bone = "Water can"
tube(lambda t: canteen.lerp(V((-0.166, -0.237, 1.102)), t), 0.012, wood)


def can(u, v):
    r = 0.041 + 0.047 * ease((v - 0.164) / 0.27)
    return canteen + V(
        (r * sin(tau * u) - 0.033, -r * cos(tau * u) - 0.081, -0.339 * v)
    )


surface(
    "Old can",
    can,
    37,
    22,
    front,
    lambda u, v: (0.405 + 0.038 * sin(tau * u), 0.582 - 0.158 * v),
)
b.grid(
    "Can floor",
    lambda u, v: can(u, 1).lerp(canteen + V((-0.033, -0.081, -0.339)), v),
    38,
    5,
    iron,
)
for h in [0.026, 0.134, 0.462, 0.917, 0.997]:
    tube(lambda t: can(t, h), 0.0061, iron if h == 0.462 else copper, 31)
# Stitch cream and madder panels to the inherited shift.
b.bone = "Root"
for side in (-1, 1):
    for j in range(6):
        length = 0.635 + rng.random() * 0.237

        def flap(u, v):
            a = side * (0.154 + 0.545 * j + 0.806 * (u - 0.5) + 0.101 * v)
            depth = 0.224 + 0.092 * v + 0.025 * sin(13 * u + v * 4 + j)
            return V(
                (
                    (0.208 + 0.126 * v) * sin(a),
                    -depth * cos(a),
                    1.114 - length * v - 0.067 * v * u + 0.039 * sin(18 * u + j) * v**4,
                )
            )

        mat = front if j < 3 else back
        mid = 0.521 + side * 0.053 * j if j < 3 else 0.5 - side * 0.044 * (5 - j)
        surface(
            "Loose panel",
            flap,
            18,
            26,
            mat,
            lambda u, v: (mid + 0.061 * (u - 0.5), 0.602 - 0.386 * v),
        )
        tube(lambda t: flap(t, 0.977), 0.0026, knot if j % 2 else wine, 21)
        for k in range(5):
            p = flap(rng.random(), 1)
            reach = rng.uniform(0.017, 0.067)
            tube(
                lambda t: p - Z * t * reach + Y * 0.004 * sin(t * 9 + k),
                lambda t: 0.0029 * (1 - 0.88 * t),
                rng.choice((wine, knot, hemp)),
                7,
            )

# An ochre belt traps the two looser folds of madder underneath.
for j in range(2):

    def panel(u, v):
        a = (u - 0.5) * 1.48 + 0.29 + 0.21 * v + 0.073 * j
        r = 0.263 + 0.081 * v + 0.024 * sin(18 * u + 3 * v) + 0.016 * j
        return V(
            (
                r * sin(a),
                -r * cos(a),
                1.125
                - (0.417 + 0.188 * u - 0.087 * j) * v
                + 0.032 * sin(17 * u + 2 * j) * v**3,
            )
        )

    surface(
        "Madder wrap",
        panel,
        28,
        22,
        front,
        lambda u, v: (0.577 + 0.111 * (u - 0.5), 0.633 - 0.257 * v),
    )
    tube(lambda t: panel(t, 1), 0.0034, wine, 26)
    for i in range(12):
        p = panel((i + 0.5) / 12, 1)
        tube(
            lambda t: p - Z * t * (0.033 + 0.019 * sin(i)) + X * 0.005 * sin(8 * t + i),
            lambda t: 0.0029 * (1 - 0.81 * t),
            wine,
            6,
        )
b.bone = "Spine"
for j in range(3):

    def wrap(u, v):
        a = tau * u
        r = 0.254 + 0.031 * cos(a) - 0.008 * j
        return V(
            (
                0.241 * sin(a),
                -r * cos(a),
                1.089 + 0.037 * j + 0.059 * v + 0.033 * sin(3 * a + j),
            )
        )

    surface(
        "Wet sash",
        wrap,
        52,
        8,
        back,
        lambda u, v: (0.488 + 0.064 * sin(tau * u), 0.615 + 0.032 * v),
    )
    tube(lambda t: wrap(t, 0.093), 0.0046, wood if j == 1 else wine, 37)
# The elbow and forearm share a cuff. Fingers curl around a single
# hardwood grip, the pivot of the pail's independent swinging bail.
for side, (a, e, w) in arms.items():
    d = str(side)
    s = label(side)
    grip = grips[side]
    top = "Carrier sleeve" + d + ".proximal"
    elbow = "Carrier sleeve" + d + ".distal"
    lower = "Bucket wrist" + d + ".proximal"
    hand = "Bucket wrist" + d + ".distal"
    for start, end, r0, r1, bone_name in (
        (a, e, 0.087, 0.071, top),
        (e, w, 0.051, 0.029, lower),
    ):
        b.bone = bone_name
        axis = (end - start).normalized()
        across = axis.cross(Y).normalized()
        along = across.cross(axis)

        def sleeve(u, v):
            theta = tau * u
            r = r0 * (1 - v) + r1 * v + 0.007 * sin(pi * v)
            if bone_name == top:
                r += 0.012 * sin(7 * theta + v * 7) + 0.009 * cos(v * 19 + theta)
            return start.lerp(end, v) + r * (cos(theta) * across + sin(theta) * along)

        if bone_name == top:
            surface(
                "Frayed sleeve",
                sleeve,
                36,
                24,
                front,
                lambda u, v: (
                    0.395 + 0.021 * sin(tau * u) - 0.071 * v,
                    0.821 - 0.196 * v,
                ),
            )
            form(a, (0.076, 0.074, 0.068), knot, 22)

            def shoulder(u, v):
                angle = tau * u
                r = (0.097 + 0.008 * sin(9 * angle + 3 * v)) * sin(pi * 0.85 * v)
                return a + V((r * sin(angle), r * cos(angle), 0.077 - 0.176 * v))

            surface(
                "Sleeve head",
                shoulder,
                42,
                18,
                front,
                lambda u, v: (
                    0.408 + 0.025 * sin(tau * u) - 0.026 * v,
                    0.833 - 0.124 * v,
                ),
            )
            tube(lambda t: shoulder(t, 0.692), 0.0049, knot, 26)
            tube(lambda t: sleeve(t, 0.121), 0.005, wine, 27)
            form(e, (0.069, 0.065, 0.063), knot)
        else:
            surface(
                "Forearm",
                sleeve,
                24,
                18,
                front,
                lambda u, v: (
                    0.308 + 0.008 * sin(tau * u) - 0.056 * v,
                    0.586 - 0.089 * v,
                ),
            )
            for j in range(3):
                tube(
                    lambda t: sleeve(
                        0.676 + 0.067 * j + 0.021 * sin(7 * t + j), 0.211 + 0.772 * t
                    ),
                    lambda t: 0.0013 + 0.0017 * sin(pi * t),
                    flesh,
                    20,
                )
    b.bone = elbow

    def cuff(t, v):
        r = 0.074 + 0.033 * v + 0.013 * cos(8 * tau * t + v)
        return e + V(
            (
                r * sin(t * tau),
                -r * cos(t * tau),
                0.074 - v * (0.169 + 0.026 * sin(14 * tau * t)),
            )
        )

    surface(
        "Tattered cuff",
        cuff,
        65,
        13,
        front,
        lambda u, v: (0.319 + 0.025 * sin(u * tau), 0.658 - 0.059 * v),
    )
    tube(lambda t: cuff(t, 0.892), 0.003, hemp, 43)
    b.bone = hand
    form(grip + V((-0.007 * side, 0.011, 0.026)), (0.048, 0.039, 0.049), flesh, 20)
    for j in range(4):

        def finger(t):
            return grip + V(
                (
                    (j - 1.5) * 0.019,
                    -0.026 * cos(pi * (t - 0.37)),
                    0.028 - 0.059 * sin(t * 2.22),
                )
            )

        tube(finger, lambda t: 0.0109 - 0.002 * t, flesh, 14)
        form(finger(0.987), (0.008, 0.008, 0.008), faint, 8)
    tube(
        lambda t: grip
        + V(
            (side * (0.045 - 0.019 * t), 0.014 + 0.012 * sin(pi * t), 0.042 - 0.063 * t)
        ),
        lambda t: 0.014 - 0.004 * t,
        flesh,
        15,
    )
    b.bone = "Pail" + s
    tube(lambda t: grip + X * 0.112 * (t - 0.5), 0.013, wood)
    for end in (-1, 1):
        tube(
            lambda t: grip
            + V((end * (0.051 + 0.089 * sin(t * pi * 0.5)), 0, -0.221 * t)),
            0.0061,
            iron,
            21,
        )
        ring(grip + X * end * 0.14 - Z * 0.219, X * 0.014, Z * 0.02, 0.004, copper, 17)

    def pail(u, v):
        angle = tau * u
        r = 0.135 - 0.037 * v + 0.002 * cos(17 * angle)
        return grip + V((r * cos(angle), r * sin(angle), -0.186 - 0.303 * v))

    surface(
        "Staved pail",
        pail,
        68,
        15,
        front,
        lambda u, v: (0.249 + 0.052 * cos(tau * u), 0.372 - 0.134 * v),
    )
    b.grid("Water", lambda t, v: pail(t, 0.049).lerp(grip - Z * 0.201, v), 58, 7, water)
    b.grid("Foot", lambda t, v: pail(t, 1).lerp(grip - Z * 0.489, v), 58, 6, wood)
    for j in range(17):
        tube(lambda t: pail(j / 17, t), 0.0027, wood, 8)
        for v in (0.092, 0.817):
            form(pail(j / 17, v), (0.006, 0.006, 0.006), copper, 7)
    for h in (0.009, 0.092, 0.297, 0.817, 0.97):
        tube(lambda t: pail(t, h), 0.0074, iron if h < 0.93 else copper, 40)
# Each isolated drop expands as it leaves its lip, accelerates and then
# vanishes before its parent bone returns to the start of another drip.
for name, p, side in drops:
    b.bone = name
    form(p, (0.005, 0.005, 0.013), water, 10)
    tube(
        lambda t: p + Z * (0.04 * t) - Y * 0.003,
        lambda t: 0.0019 * (1 - 0.83 * t),
        spark,
        7,
    )
for i in range(11):
    b.bone = "Surge." + str(i)
    p = lip_point((i - 5) * 0.067)
    form(p, (0.011, 0.012, 0.038), water, 12)
    tube(
        lambda t: p + Z * (0.106 * t) - Y * 0.006,
        lambda t: 0.0042 * (1 - 0.76 * t),
        spark,
        10,
    )
    form(p + Z * 0.126, (0.004, 0.004, 0.008), spark, 9)
    for k in range(4):
        q = (
            p
            + Z * (0.032 * k + 0.019)
            + X * (0.017 * cos(3 * i + k))
            + Y * 0.029 * sin(i + 2 * k)
        )
        form(q, (0.005, 0.005, 0.009), water if k % 2 else spark, 8)
    tube(
        lambda t: p + Z * 0.156 * t + X * 0.013 * sin(5 * t + i) + Y * 0.018 * t,
        lambda t: 0.0071 * (1 - 0.836 * t),
        water,
        13,
    )
first = len(body.data.vertices)
finish(body, rig, None)
for v in body.data.vertices:
    if v.index < first:
        continue
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Comb guides":
        h = ease((v.co.z - 1.45) / 0.251)
        bind(v, {"Head": h, "Chest trough": 1 - h})
    if name == "Root" and v.co.y < -0.058:
        t = ease((0.931 - v.co.z) / 0.537) * ease((-v.co.y - 0.058) / 0.104)
        right = ease((v.co.x + 0.113) / 0.226)
        bind(v, {"Root": 1 - t, "Shin.-1": t * (1 - right), "Shin.1": t * right})


def solve(a, k, h, d):
    upper = k - a
    lower = h - k
    unit = d.normalized()
    extension = unit * max(0, d.length - upper.length - lower.length + 0.0001)
    d = d - extension
    plane = (upper - unit * upper.dot(unit)).normalized()
    along = (upper.length_squared - lower.length_squared + d.length_squared) / (
        2 * d.length
    )
    p = unit * along + plane * sqrt(max(0, upper.length_squared - along * along))
    return upper.rotation_difference(p), lower.rotation_difference(d - p), extension


counts = dict(Idle=104, Move=36, Attack=64, Hit=18, Victory=72, Yield=52)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    breath = sin(p) * (name == "Idle")
    tick = round(t * counts[name])
    prime = beat("Attack", 0.032, 0.307, 0.352, 0.486)
    drop = beat("Attack", 0.31, 0.489, 0.581, 0.852)
    echo = beat("Attack", 0.54, 0.678, 0.748, 0.989)
    advance = beat("Attack", 0.302, 0.481, 0.635, 0.961)
    emerge = beat("Victory", 0.01, 0.39, 0.54, 0.829)
    pride = beat("Victory", 0.403, 0.827)
    bruise = beat("Hit", 0, 0.151, 0.23, 0.693)
    rattle = beat("Hit", 0.191, 0.404, 0.593, 0.99)
    bow = beat("Yield", 0.04, 0.88)
    fold = beat("Yield", 0.284, 0.941)
    sway = beat("Idle", 0.104, 0.429, 0.539, 0.966)
    shift = (
        X * (0.043 * stride - 0.026 * prime + 0.023 * bruise)
        + Y * (0.06 * prime - 0.121 * drop + 0.058 * bruise)
        + Z
        * (
            0.013 * breath
            - 0.019 * stride**2
            + 0.024 * prime
            - 0.063 * drop
            - 0.149 * bow
            - 0.077 * bruise
            + 0.018 * pride
        )
    )
    yaw = (
        0.094 * stride
        - 0.144 * prime
        + 0.098 * bruise
        - 0.162 * emerge
        + 0.041 * breath
    )
    spine = (
        Q(Z, yaw)
        @ Q(
            X,
            0.019 * breath
            - 0.138 * prime
            + 0.274 * drop
            - 0.06 * echo
            - 0.136 * bruise
            + 0.195 * bow
            - 0.068 * pride,
        )
        @ Q(Y, 0.023 * stride + 0.071 * rattle - 0.04 * prime)
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Filter nape",
        Q(X, -0.063 * prime + 0.129 * drop + 0.094 * bow - 0.059 * emerge),
    )
    key(
        "Head",
        Q(
            Z,
            -0.31 * yaw
            + 0.134 * sway
            - 0.058 * prime
            + 0.049 * stride
            + 0.149 * emerge,
        )
        @ Q(
            X,
            0.027 * breath
            + 0.091 * drop
            - 0.111 * bruise
            + 0.067 * rattle
            - 0.062 * pride
            + 0.185 * fold,
        ),
    )
    trough = Q(
        X,
        0.024 * breath
        - 0.125 * prime
        + 0.232 * drop
        - 0.085 * echo
        + 0.114 * rattle
        + 0.092 * bow
        - 0.043 * pride,
    )
    key("Chest trough", trough)
    key(
        "Water can",
        spine.inverted()
        @ Q(
            X,
            -0.14
            - 0.221 * stride
            + 0.092 * prime
            - 0.238 * drop
            + 0.182 * echo
            - 0.101 * rattle
            - 0.116 * bow,
        )
        @ Q(Y, 0.107 + 0.055 * breath - 0.052 * stride + 0.159 * drop),
    )
    orientation = {0: spine @ trough}
    for side, (a, e, w) in arms.items():
        d = str(side)
        s = label(side)
        left = side < 0
        hoist = emerge * (1 if left else 0.29) + pride * (0.146 if left else 0.516)
        upper = Q(
            X,
            -0.048
            - 0.237 * stride * side
            - 0.337 * prime
            + 0.118 * drop
            - 0.211 * echo
            + 0.152 * bruise
            - 0.371 * hoist
            - 0.118 * bow,
        ) @ Q(
            Y,
            -side
            * (0.053 + 0.214 * prime + 0.255 * drop + 0.288 * hoist + 0.117 * bow),
        )
        lower = Q(
            X,
            -0.06
            - 0.058 * breath
            - 0.43 * prime
            - 0.094 * drop
            + 0.104 * echo
            - 0.267 * rattle
            - 0.613 * hoist
            - 0.164 * fold,
        )
        wrist = Q(
            X,
            0.032 * breath
            + 0.142 * prime
            - 0.117 * drop
            + 0.087 * bruise
            + 0.217 * hoist,
        )
        key("Carrier sleeve" + d + ".proximal", upper)
        key(
            "Carrier sleeve" + d + ".distal",
            Q(X, 0.115 * stride * side + 0.082 * echo - 0.087 * rattle),
        )
        key("Bucket wrist" + d + ".proximal", lower)
        key("Bucket wrist" + d + ".distal", wrist)
        # Delayed pendulum loosely follows the wrist while each pail
        # stays attached to the axis through the fingers.
        swing = Q(
            X,
            0.067 * breath * side
            + 0.231 * side * cos(p) * walk
            + 0.269 * prime
            - 0.453 * drop
            + 0.483 * echo
            + 0.259 * bruise
            - 0.267 * rattle
            - 0.215 * hoist
            - 0.181 * bow,
        ) @ Q(
            Y,
            -side
            * (0.094 + 0.05 * breath + 0.144 * prime + 0.167 * drop + 0.123 * hoist),
        )
        key("Pail" + s, (spine @ upper @ lower @ wrist).inverted() @ swing)
        orientation[side] = swing
        start, knee, ankle = legs[s]
        toe = advance if left else 0
        foot = (
            ankle
            + Y * (0.139 * side * cos(p) * walk - 0.183 * toe)
            + Z * (0.069 * max(0, side * stride) ** 2 + 0.229 * toe * (1 - toe))
        )
        top, shin, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, top, ext)
        key("Shin" + s, top.inverted() @ shin)
        key("Foot" + s, shin.inverted())

    def liquid(bone, turn, offset, scale):
        key(bone, turn, offset)
        control = rig.pose.bones[bone]
        control.scale = V(tuple(max(0.001, k) for k in scale))
        control.keyframe_insert("scale", frame=tick)

    for i, (bone, point, side) in enumerate(drops):
        n = max(1, round(counts[name] / (7 if side else 11)))
        u = (n * t + 0.618033 * i) % 1
        life = ease(u / 0.128) * ease((1 - u) / 0.179)
        fall = (0.238 if side else 0.647) * u * u
        inverse = orientation[side].inverted()
        delta = -Z * fall - Y * (0.012 + 0.017 * u)
        liquid(bone, inverse, inverse @ delta, (life, life, life * (1 + 1.7 * u)))
    # The eleven crest strands begin behind the rim, then fan out and
    # fall past the lip. The tail points against the tangent of the flow.
    for i in range(11):
        phase = (tick - 29 - abs(i - 5) * 0.63) / 13 if name == "Attack" else 0
        u = max(0, min(1, phase)) if phase <= 1.1 else 0
        life = ease(u / 0.211) * ease((1 - u) / 0.241)
        travel = V(
            (
                (i - 5) * 0.045 * u,
                -1.22 * u,
                (0.488 + 0.131 * sin((i - 5) * 3.84)) * u - 0.982 * u * u,
            )
        )
        direction = V(
            (-(i - 5) * 0.045, 1.22, 1.964 * u - 0.488 - 0.131 * sin((i - 5) * 3.84))
        )
        inverse = orientation[0].inverted()
        liquid(
            "Surge." + str(i),
            inverse @ Z.rotation_difference(direction),
            inverse @ travel,
            (1.46 * life, 1.76 * life, (2.54 + 0.627 * sin(i * 3)) * life),
        )


bake(rig, tuple(counts.values()), pose)
