"""Orven Tack. Use the separate afterward-studio model in the restored package."""

import bpy, bmesh, sys, random
from pathlib import Path
from math import cos, sin, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["Orven Tack"]
rig = body.find_armature()
assert len(body.data.vertices) == 29496 and len(rig.data.bones) == 15
rig.name = "Orven Tack • mute drummer"
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)


# Keep the two studio drums and the original undercoat. Refit their outer
# ribcages at marching scale, replace the ungrounded boots and printed head.
def label(side):
    return "." + str(side)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


scale = 0.54
hip = V((0, 0, 0.892))
face = V((0.012, -0.128, 1.763))
center = {i: V((i * 0.294, -0.143, 1.519)) for i in (-1, 1)}
m = bmesh.new()
m.from_mesh(body.data)
weights = m.verts.layers.deform.active
remove = []
for v in m.verts:
    group = body.vertex_groups[max(v[weights].keys(), key=v[weights].get)].name
    if not group.startswith(("Body", "Rib drum")) or any(
        f.material_index in (16, 17) for f in v.link_faces
    ):
        remove.append(v)
        continue
    if group != "Body":
        v.co.x -= 0.06
    v.co *= scale
bmesh.ops.delete(m, geom=remove, context="VERTS")
m.to_mesh(body.data)
m.free()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for old, new in [
    ("Marcher left", "Thigh.-1"),
    ("Marcher right", "Thigh.1"),
    ("Body", "Spine"),
    ("Silent face", "Head"),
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
joint("Central nape", V((0, 0, 1.552)), face - Z * 0.064, "Spine")
joint("Head", face - Z * 0.064, face + Z * 0.082, "Central nape")
legs = {}
arms = {}
bells = {}
pad = 0.039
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
    a = V((side * 0.481, 0.004, 1.783))
    e = V((side * 0.638, -0.206, 1.424))
    w = center[side] - Y * pad
    arms[side] = (a, e, w)
    joint("Rib drum" + d, V((side * 0.017, 0, 1.586)), a, "Spine")
    joint("Sounding skin" + s, center[side], center[side] + Y * 0.083, "Rib drum" + d)
    joint("Wrist drapery" + d + ".proximal", a, e, "Rib drum" + d)
    joint(
        "Wrist drapery" + d + ".distal",
        e,
        e - Z * 0.397,
        "Wrist drapery" + d + ".proximal",
    )
    joint("Beating arm" + d + ".proximal", e, w, "Wrist drapery" + d + ".proximal")
    joint(
        "Beating arm" + d + ".distal",
        w,
        w - side * X * 0.078 - Z * 0.061,
        "Beating arm" + d + ".proximal",
    )
    bell = V((-0.134 + 0.036 * side, -0.216, 1.183 + 0.018 * side))
    bells[side] = bell
    joint("Bell" + s, bell, bell - Z * 0.164, "Spine")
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
front = paint("Hearthmere vesper", folder / "march-concepts/orven_tack.webp")
back = paint("Sinew", folder / "march-back-paintings/orven_tack-rear.webp")
# The concept painting includes both wrists across the front. Sample the
# clean reverse membrane for the struck surface to avoid a second hand.
mesh = body.data
mesh.materials[10] = back
for poly in mesh.polygons:
    if poly.material_index != 10:
        continue
    for li in poly.loop_indices:
        p = mesh.vertices[mesh.loops[li].vertex_index].co
        side = 1 if p.x > 0 else -1
        u = 0.5 - side * (0.176 + 0.379 * (abs(p.x) - 0.294))
        v = 0.751 + 0.322 * (p.z - 1.519)
        mesh.uv_layers.active.data[li].uv = (u, v)
for v in mesh.vertices:
    g = body.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
    if g == "Spine":
        f = ease((v.co.z - 0.695) / 0.53)
        bind(v, {"Spine": f, "Root": 1 - f})
        continue
    side = 1 if g.endswith("m1") else -1
    c = center[side]
    dist = ((v.co.x - c.x) ** 2 + (v.co.z - c.z) ** 2) ** 0.5
    # A clear, flat striking zone between raised spars. The transition
    # carries the wave through the connective tissue; edges stay on bone.
    if v.co.y < -0.045:
        v.co.y += (c.y - v.co.y) * ease((0.131 - dist) / 0.051)
    weight = ease((0.352 - dist) / 0.254)
    bind(v, {g: 1 - weight, "Sounding skin" + label(side): weight})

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
copper = material("Bell metal", (0.366, 0.187, 0.069))
copper.metallic = 0.78
iron = material("Oxide", (0.13, 0.072, 0.038))
iron.metallic = 0.72


def surface(name, fn, n, m, mat, uvfn):
    o = b.grid(name, fn, n, m, mat)
    uv(o, lambda i: uvfn((i % (n + 1)) / n, (i // (n + 1)) / m))
    return o


def tube(fn, r, mat, n=18):
    b.tube("Binding", fn, r if callable(r) else lambda t: r, mat, n)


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


# Bald, small upturned head. Cross-sections follow the painted jaw, brow
# and crown in the 627 px portrait. Recess both sockets and hollow the cheeks.
b.bone = "Head"
turn = Q(Z, 0.217) @ Q(X, -0.178)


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
        - 0.009 * node(0.027, 0.004, 0.019, 0.011)
        + 0.006 * node(0.035, -0.012, 0.021, 0.01)
        - 0.007 * node(0.041, -0.03, 0.016, 0.013)
        + 0.006 * node(0.021, 0.021, 0.024, 0.007)
        + 0.007 * node(0, -0.06, 0.022, 0.01)
    )


def cheek(u, v, rear=False):
    z = -0.076 + 0.162 * v
    w, _, back_y = section(z)
    a = pi * (u - 0.5)
    x = sin(a) * w
    y = back_y * cos(a) if rear else depth(x, z)
    return local(x, y, z)


def portrait_uv(u, v):

    p = cheek(u, v) - face
    edge = abs(u - 0.5) * 2
    limit = 340.8 + 4.8 * sin(v * pi)
    x = limit + 178 * p.x
    y = 65.2 - 182 * p.z
    # Temple UVs roll inward to stay inside the narrow crown.
    return (
        (x + (331 + 6 * v - x) * ease((edge - 0.41) / 0.59)) / 627,
        1 - (y + (66 - 13 * v - y) * ease((edge - 0.7) / 0.3)) / 627,
    )


surface("Small portrait", cheek, 64, 49, front, portrait_uv)
surface(
    "Occiput",
    lambda u, v: cheek(u, v, True),
    39,
    38,
    front,
    lambda u, v: ((331 + 6 * v + 1.5 * sin(tau * u)) / 627, 1 - (66 - 13 * v) / 627),
)


def nasal(u, v):
    x = (u - 0.5) * (0.024 + 0.012 * v)
    z = 0.019 - 0.04 * v
    y = depth(x, z) + 0.021 * sin(pi * v**1.88) * sin(pi * u) ** 1.3
    return local(x, y, z)


surface(
    "Bridge",
    nasal,
    27,
    27,
    front,
    lambda u, v: ((348.7 + 7 * (u - 0.5)) / 627, 1 - (60 + 10 * v) / 627),
)
for side in (-1, 1):
    form(local(side * 0.009, 0.071, -0.014), (0.006, 0.005, 0.004), flesh)
    form(local(side * 0.008, 0.075, -0.016), (0.003, 0.0018, 0.0016), night, 10)
    ear = local(side * 0.067, -0.009, -0.016)
    form(ear, (0.011, 0.012, 0.021), flesh, 18)
    form(ear + side * X * 0.008, (0.005, 0.009, 0.014), lip)
    ring(ear + X * 0.009 * side, Y * 0.01, Z * 0.018, 0.0034, faint)

    def lid(t, v):
        x = side * (0.014 + 0.027 * t)
        z = 0.004 + 0.002 * t + v * 0.004 * sin(pi * t)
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
    z = -0.034 - 0.005 * (x / 0.022) ** 2 + d * 0.0035 * sin(pi * u)
    return local(x, depth(x, z) + 0.002 * sin(pi * u), z)


for k, mat in [(-1, rim), (1, lip), (0, night)]:
    tube(
        lambda t: mouth(t, k) - Y * (0.001 if k == 0 else 0),
        lambda t: 0.0003 + (0.0012 if k == 0 else 0.002) * sin(pi * t),
        mat,
    )
b.bone = "Central nape"
form(face + V((-0.008, 0.049, -0.058)), (0.052, 0.054, 0.057), knot, 24)


def sinew(u, v):
    r = 0.063 + 0.011 * cos(tau * v) + 0.007 * cos(11 * tau * u + 3 * v)
    return V(
        (0.011 * v + r * sin(tau * u), -0.095 * v - r * cos(tau * u), 1.459 + 0.261 * v)
    )


surface(
    "Gullet",
    sinew,
    59,
    33,
    front,
    lambda u, v: (0.545 + 0.018 * sin(tau * u), 0.681 + 0.173 * v),
)
for i in range(7):
    tube(lambda t: sinew(i / 7 + 0.022 * t, t), 0.004, hemp if i % 3 == 1 else knot)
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
        lambda t, v: (0.507 + 0.079 * side + 0.021 * sin(t * tau), 0.061 + 0.092 * v),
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

# A separate turnable bell at each end of the forked waist strap.
for side in (-1, 1):
    s = "." + str(side)
    b.bone = "Bell" + s
    bell = bells[side]
    tube(lambda t: bell - Y * 0.042 * t - Z * 0.113 * t, 0.007, wood)
    tube(
        lambda t: bell - X * side * 0.017 * sin(pi * t) - Y * 0.042 * t - Z * 0.113 * t,
        0.003,
        hemp,
    )
    ring(bell - Y * 0.042 - Z * 0.104, X * 0.014, Z * 0.018, 0.004, copper)

    def casting(u, v):
        r = 0.017 + 0.028 * v**2 + 0.004 * cos(5 * pi * v) ** 5
        return (
            bell
            - Y * 0.042
            - Z * (0.114 + 0.068 * v)
            + (X * cos(tau * u) + Y * sin(tau * u)) * r
        )

    b.grid("Mute bell", casting, 32, 22, copper)
    tube(lambda t: casting(t, 1), 0.004, iron, 30)
    form(bell - Y * 0.042 - Z * 0.174, (0.014, 0.014, 0.019), iron)
    # Cream and madder side panels under the original belt.
    b.bone = "Root"
    for i in range(5):

        def flap(u, v):
            a = side * (0.731 + 0.478 * i + 0.792 * (u - 0.5) + 0.088 * v)
            w = 0.159 + 0.228 * v + 0.024 * sin(11 * a + 3 * v)
            dy = 0.203 + 0.063 * v + 0.012 * sin(15 * a + v)
            return V(
                (
                    w * sin(a),
                    0.018 - dy * cos(a),
                    1.177
                    - (0.669 + 0.049 * i) * v
                    - 0.081 * u * v
                    + 0.034 * v**4 * sin(19 * u + i),
                )
            )

        mat = front if i < 2 else back
        base = 0.5 + side * 0.121 if i < 2 else 0.5 - side * 0.095
        surface(
            "Split skirt",
            flap,
            20,
            28,
            mat,
            lambda u, v: (base + 0.072 * (u - 0.5), 0.588 - 0.337 * v),
        )
        tube(lambda t: flap(0.03, t), 0.0033, wine if i % 2 else hemp, 21)
        for j in range(6):
            p = flap(rng.random(), 1)
            z = rng.uniform(0.017, 0.067)
            tube(
                lambda t: p - Z * t * z + Y * 0.005 * sin(11 * t + j),
                lambda t: 0.0027 * (1 - 0.87 * t),
                rng.choice((wine, knot, hemp)),
                6,
            )
    for i in range(2):

        def apron(u, v):
            angle = side * (1.242 * u - 0.174 + 0.109 * i + 0.072 * sin(pi * v))
            w = 0.191 + 0.197 * v
            depth = 0.217 + 0.113 * v + 0.015 * sin(19 * u + 3 * v + i) + 0.022 * i
            return V(
                (
                    w * sin(angle),
                    -depth * cos(angle),
                    1.191
                    - (0.821 - 0.162 * i) * v
                    + 0.023 * sin(12 * u + side + i) * v**3
                    - 0.126 * v * (u - 0.5) * side
                    + 0.022 * v**3 * sin(27 * u + 4 * i + side),
                )
            )

        surface(
            "Scalloped tabard",
            apron,
            31,
            26,
            front,
            lambda u, v: (
                0.504 + side * 0.081 * u + 0.027 * i,
                0.581 - (0.343 - 0.046 * i) * v,
            ),
        )
        tube(lambda t: apron(t, 1), 0.0027, wine if i == 1 else hemp, 33)
        for j in range(12):
            p = apron((j + 0.5) / 12, 1)
            reach = 0.018 + 0.032 * rng.random()
            tube(
                lambda t: p - Z * t * reach + X * 0.005 * sin(t * 7 + j),
                lambda t: 0.0029 * (1 - 0.76 * t),
                knot if j % 3 else hemp,
                7,
            )
    # Rags extend from the edges of the bony drums below the wrist drapery.
    d = str(side)
    b.bone = "Rib drum" + d
    for i in range(4):

        def streamer(u, v):
            x = 0.438 + 0.042 * sin(i) + 0.127 * (u - 0.5) - 0.103 * v
            return V(
                (
                    side * x,
                    (0.037 + 0.021 * i + 0.022 * sin(9 * u + i + 3 * v)) * v,
                    1.56 - (0.473 + 0.104 * i) * v - 0.058 * v * sin(8 * u + 2 * i),
                )
            )

        surface(
            "Frayed train",
            streamer,
            19,
            26,
            back,
            lambda u, v: (0.5 - 0.17 * side + 0.04 * u, 0.633 - 0.379 * v),
        )
        tube(lambda t: streamer(0, t), 0.004, wine, 24)
        for j in range(4):
            p = streamer(rng.random(), 1)
            tube(
                lambda t: p - Z * t * 0.096 + X * 0.003 * sin(t * 9 + i),
                lambda t: 0.0027 * (1 - 0.85 * t),
                wine,
                9,
            )
    a, e, w = arms[side]
    crest = V((side * 0.348, 0.057, 1.942))
    form(a, (0.073, 0.069, 0.07), wine)
    for height in (0.032, 0.051):
        ring(a - Z * height, X * 0.072, Y * 0.071, 0.0052, knot)

    def bridge(u, v):
        p = crest.lerp(a, v)
        r = 0.026 + 0.038 * v + 0.007 * cos(5 * tau * u + v)
        return p + r * (Y * cos(tau * u) + (X * side + Z) * 0.707 * sin(tau * u))

    surface(
        "Spar",
        bridge,
        26,
        17,
        back,
        lambda u, v: (0.5 - 0.211 * side + 0.014 * cos(tau * u), 0.973 - 0.119 * v),
    )
    for i in range(3):
        tube(
            lambda t: bridge(0.214 + 0.106 * i + 0.05 * sin(pi * t), t),
            0.006,
            knot if i == 1 else hemp,
            16,
        )
    form(crest, (0.036, 0.036, 0.032), knot)
    # Shreds of rawhide are still laced through the rib that runs
    # from the top of each drum to the elbow drapery.
    tear = random.Random(59 + side)
    outward = (X * side + Z).normalized()
    for j in range(12):
        v0 = j * 0.071
        length = tear.uniform(0.043, 0.115)
        curl = tear.uniform(-0.036, 0.039)

        def shred(u, v):
            origin = bridge(0.25 + 0.12 * (u - 0.5), v0 + 0.14 * u)
            taper = 0.77 + 0.13 * cos(9 * u + j) + 0.1 * cos(22 * u)
            return (
                origin
                + outward * length * v * taper
                + Y * (curl * v + 0.011 * sin(7 * u + 3 * v) * v)
                + X * side * (0.017 * sin(v * pi) + v * v * 0.024)
                - Z * length * v * v * (0.26 + 0.091 * (j % 5))
            )

        surface(
            "Spar fray",
            shred,
            16,
            9,
            back,
            lambda u, v: (0.5 - side * (0.21 + u * 0.03), 0.856 - 0.072 * v),
        )
        tube(
            lambda t: shred(0.22, t),
            lambda t: 0.0039 - 0.0026 * t,
            wine if j % 3 else hemp,
            11,
        )
        q = shred(0.22, 1)
        tube(
            lambda t: q
            + X * side * 0.024 * t
            + Y * 0.009 * sin(t * 7)
            - Z * t * t * length * 0.49,
            lambda t: 0.0026 - 0.0022 * t,
            knot,
            9,
        )
    for j in range(5):
        p = crest + X * (j - 2) * 0.011
        tube(
            lambda t: p
            + Z * (0.046 + 0.006 * j) * sin(2.25 * t)
            + X * side * (0.011 * j - 0.031) * t
            + Y * t * 0.024,
            lambda t: 0.009 - 0.007 * t,
            wine if j % 2 else knot,
            12,
        )
    upper = "Wrist drapery" + d + ".proximal"
    train = "Wrist drapery" + d + ".distal"
    fore = "Beating arm" + d + ".proximal"
    wrist = "Beating arm" + d + ".distal"
    for start, end, width, end_width, bone in (
        (a, e, 0.071, 0.061, upper),
        (e, w, 0.058, 0.036, fore),
    ):
        b.bone = bone
        axis = (end - start).normalized()
        across = axis.cross(Y).normalized()
        along = across.cross(axis)

        def arm(u, v):
            theta = tau * u
            r = (
                width * (1 - v)
                + end_width * v
                + 0.008 * sin(pi * v)
                + 0.002 * cos(5 * theta + v)
            )
            return start.lerp(end, v) + r * (cos(theta) * across + sin(theta) * along)

        if bone == upper:
            surface(
                "Upper drape",
                arm,
                29,
                24,
                back,
                lambda u, v: (0.813 + 0.021 * sin(tau * u), 0.821 - 0.196 * v),
            )
            form(e, (0.064, 0.061, 0.063), hemp)
            b.grid("Sleeve end", lambda u, v: arm(u, 0).lerp(a, v), 29, 5, wine)
            for i in range(5):
                tube(
                    lambda t: arm(t, 0.591 + 0.076 * i + 0.021 * sin(11 * t + i)),
                    0.006,
                    hemp if i % 2 else knot,
                    27,
                )
        else:

            def forearm_uv(u, v):
                x = 528 - 49 * v
                y = 190 - 26 * v
                return (x / 627, 1 - (y + 5 * sin(tau * u)) / 627)

            surface("Long forearm", arm, 29, 23, front, forearm_uv)
            for j in range(3):
                tube(
                    lambda t: arm(t, 0.061 + 0.043 * j + 0.019 * sin(9 * t + 2 * j)),
                    0.0034,
                    knot if j != 1 else hemp,
                    22,
                )
            for j in range(3):
                tube(
                    lambda t: arm(
                        0.686 + 0.062 * j + 0.027 * sin(7 * t + j), 0.15 + 0.813 * t
                    ),
                    lambda t: 0.001 + 0.0027 * sin(pi * t),
                    faint if j % 2 else rim,
                    22,
                )
    b.bone = train
    for j in range(6):
        length = 0.287 + rng.random() * 0.286

        def tassel(u, v):
            theta = side * (j * 0.803 + 0.608 + 1.07 * (u - 0.5))
            r = 0.076 + 0.025 * v + 0.012 * cos(11 * u + v * 3)
            return e + V(
                (
                    sin(theta) * r,
                    -cos(theta) * r,
                    0.051
                    + 0.017 * sin(8 * u + j)
                    - length * v
                    + 0.046 * v * sin(18 * u + j),
                )
            )

        surface(
            "Wrist tassels",
            tassel,
            18,
            24,
            front,
            lambda u, v: (0.5 + side * 0.318 + 0.047 * (u - 0.5), 0.773 - 0.191 * v),
        )
        tube(lambda t: tassel(0, t), 0.003, hemp, 18)
        for i in range(4):
            p = tassel(rng.random(), 1)
            tube(
                lambda t: p - Z * t * 0.056 + X * 0.004 * cos(9 * t + j),
                lambda t: 0.0027 * (1 - 0.79 * t),
                hemp,
                6,
            )
    # The heel of the wrist is the contact point. The palm and fingertips
    # curl away from the skin, so the hand can rebound without clipping.
    b.bone = wrist
    form(w, (0.043, pad, 0.042), flesh, 28)
    palm = w - side * X * 0.047 - Y * 0.008 - Z * 0.022
    form(palm, (0.061, 0.028, 0.043), flesh, 24)
    for i in range(4):
        p = palm - side * X * (0.014 + 0.018 * i) - Z * (0.033 - 0.008 * i) - Y * 0.007

        def finger(t):
            return p + V(
                (
                    -side * (0.015 + 0.048 * i / 3) * t,
                    -0.022 * sin(pi * t) + 0.007 * t,
                    -(0.083 + 0.018 * sin(i * pi / 3) - 0.018 * i / 3) * t,
                )
            )

        tube(finger, lambda t: 0.011 - 0.004 * t + 0.001 * cos(t * 4 * pi), flesh, 16)
        form(finger(0.99), (0.008, 0.007, 0.008), flesh, 10)
        form(finger(0.917) - Y * 0.007, (0.005, 0.002, 0.008), faint, 10)
        tube(
            lambda t: w.lerp(p, t) - Y * (0.034 + 0.005 * t),
            lambda t: 0.0018 + 0.001 * sin(pi * t),
            rim,
            12,
        )
    tube(
        lambda t: palm
        + V(
            (-side * (0.044 + 0.049 * t), 0.003 - 0.013 * t, 0.015 + 0.027 * sin(t * 2))
        ),
        lambda t: 0.015 - 0.007 * t,
        flesh,
        19,
    )
    form(palm + V((-0.093 * side, -0.01, 0.04)), (0.009, 0.008, 0.009), flesh)
# Wind the under-sash from the lumbar spine into the sternum and
# overlap both edges of the crossed belts as the trunk flexes.
b.bone = "Spine"
for i in range(3):

    def sash(u, v):
        a = tau * u
        r = (
            0.214
            - 0.009 * i
            + 0.007 * sin(13 * a + 4 * v + i)
            - (0.014 if i < 2 else 0.118) * v
        )
        return V(
            (
                r * sin(a),
                -r * cos(a),
                1.054 + 0.119 * i + 0.221 * v + 0.014 * sin(4 * a + i),
            )
        )

    surface(
        "Sash",
        sash,
        64,
        11,
        back,
        lambda u, v: (0.503 + 0.063 * sin(tau * u), 0.619 + 0.028 * v + 0.016 * i),
    )
    tube(lambda t: sash(t, 0.054), 0.007, knot, 48)
for j in (-1, 1):

    def belt(t, v):
        a = t * tau
        r = 0.207 + 0.009 * j * sin(a)
        return V((r * sin(a), -r * cos(a), 1.202 + 0.075 * j * sin(a) + 0.044 * v))

    surface(
        "Crossbelt",
        belt,
        58,
        6,
        back,
        lambda u, v: (0.52 + 0.073 * sin(tau * u), 0.607 + 0.017 * v),
    )
    for edge in [0, 1]:
        tube(lambda t: belt(t, edge), 0.0039, knot, 52)
    for i in range(15):
        form(belt(i / 15, 0.47), (0.005, 0.005, 0.005), copper, 8)
form(V((0.009, -0.208, 1.221)), (0.036, 0.011, 0.028), copper)
b.bone = "Root"


def tail(u, v):
    a = (u - 0.5) * 1.79
    r = 0.205 + 0.059 * v + 0.018 * sin(13 * a + 4 * v)
    return V(
        (
            r * sin(a),
            r * cos(a),
            1.148 - (0.539 + 0.07 * sin(pi * u)) * v + 0.026 * v**3 * cos(21 * u),
        )
    )


surface(
    "Rear pleat",
    tail,
    47,
    31,
    back,
    lambda u, v: (0.487 + 0.174 * (u - 0.5), 0.578 - 0.239 * v),
)
tube(lambda t: tail(t, 1), 0.0039, wine, 36)
# Sweep the reverse ribs over the original concave drum instead of
# mirroring the front relief, then share the central recoil weights.
from mathutils.bvhtree import BVHTree

tree = BVHTree.FromPolygons(
    [v.co for v in mesh.vertices],
    [tuple(f.vertices) for f in mesh.polygons if f.material_index == 11],
)
for side in (-1, 1):
    b.bone = "Rib drum" + str(side)
    # Trace the outer fold from the actual shell so that torn tags
    # stay seated when the drum tilts. Vary the direction of each split.
    fringe = random.Random(940 + side)
    for j in range(26):
        angle = 0.42 + j * 0.091
        radial = side * X * sin(angle) + Z * cos(angle)
        tangent = side * X * cos(angle) - Z * sin(angle)
        for k in range(85, 23, -1):
            origin = V((side * 0.263, 0.51, 1.515)) + radial * (0.0062 * k)
            seat, *_ = tree.ray_cast(origin, -Y)
            if seat is not None:
                break
        if seat is None:
            continue
        extent = fringe.uniform(0.027, 0.075)
        drift = fringe.uniform(-0.009, 0.035)
        bend = fringe.uniform(-0.023, 0.018)

        def tag(u, v):
            cut = 0.84 + 0.16 * cos(11 * u + j)
            return (
                seat
                + radial * (extent * v * cut - 0.007)
                + tangent * ((u - 0.5) * 0.034 * (1 - 0.81 * v) + drift * v)
                + Y * (bend * v + 0.006 * sin(6 * u + 5 * v))
                - Z * extent * 0.76 * v * v
            )

        surface(
            "Torn rim",
            tag,
            11,
            9,
            back,
            lambda u, v: (0.5 - side * (0.225 + 0.035 * u), 0.89 - 0.23 * v),
        )
        tube(
            lambda t: tag(0.18, t),
            lambda t: 0.0033 * (1 - 0.78 * t),
            knot if j % 4 else hemp,
            10,
        )
        start = tag(0.18, 1)
        tube(
            lambda t: start
            + radial * 0.013 * t
            - Z * (0.021 + 0.006 * (j % 5)) * t * t
            + tangent * 0.004 * sin(8 * t),
            lambda t: 0.0017 * (1 - 0.86 * t),
            wine,
            9,
        )
    for i, (x, z) in enumerate(
        (
            (0.336, 1.907),
            (0.428, 1.81),
            (0.503, 1.69),
            (0.526, 1.559),
            (0.49, 1.412),
            (0.41, 1.268),
            (0.338, 1.081),
        )
    ):
        path = []
        for j in range(41):
            t = j / 40
            p = V(
                (
                    side * (0.047 + (x - 0.047) * t),
                    0.51,
                    1.669 + (z - 1.669) * t + 0.047 * sin(pi * t),
                )
            )
            point, *_ = tree.ray_cast(p, -Y)
            if point is not None:
                path.append(point + Y * 0.002)
        if len(path) < 10:
            continue

        def arc(t):
            n = len(path) - 1
            j = max(0, min(n - 1, int(t * n)))
            return path[j].lerp(path[j + 1], t * n - j)

        tube(arc, lambda t: 0.008 - 0.0054 * t, hemp if i % 3 else knot, len(path) - 1)
        tube(lambda t: arc(t) + Z * 0.009, lambda t: 0.0023 * (1 - 0.75 * t), wine, 23)
first = len(body.data.vertices)
finish(body, rig, None)
for v in body.data.vertices:
    if v.index < first:
        continue
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Rib drum") and v.co.y > 0 and v.co.z > 1:
        side = 1 if name.endswith("m1") else -1
        c = center[side]
        weight = ease(
            (0.352 - ((v.co.x - c.x) ** 2 + (v.co.z - c.z) ** 2) ** 0.5) / 0.254
        )
        bind(v, {name: 1 - weight, "Sounding skin" + label(side): weight})
    if name == "Root" and v.co.y < -0.058:
        t = ease((0.931 - v.co.z) / 0.537) * ease((-v.co.y - 0.058) / 0.104)
        right = ease((v.co.x + 0.113) / 0.226)
        bind(v, {"Root": 1 - t, "Shin.-1": t * (1 - right), "Shin.1": t * right})
# The two preparatory notes, then one paired warning. The skin moves under
# each hand on contact and overshoots briefly as the hand springs clear.
counts = dict(Idle=100, Move=34, Attack=66, Hit=18, Victory=68, Yield=48)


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


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    breath = sin(p) * (name == "Idle")
    tick = t * counts[name]

    def note(frame, width):
        return ease(1 - abs(tick - frame) / width)

    prime = beat("Attack", 0.035, 0.143, 0.224, 0.393)
    lift = beat("Attack", 0.326, 0.482, 0.494, 0.575)
    drop = beat("Attack", 0.481, 0.576, 0.615, 0.843)
    echo = beat("Attack", 0.617, 0.754, 0.773, 0.992)
    emerge = beat("Victory", 0.064, 0.336, 0.51, 0.725)
    pride = beat("Victory", 0.578, 0.835)
    bruise = beat("Hit", 0, 0.131, 0.22, 0.711)
    rattle = beat("Hit", 0.196, 0.372, 0.548, 0.988)
    bow = beat("Yield", 0.076, 0.865)
    fold = beat("Yield", 0.231, 0.954)
    sway = beat("Idle", 0.093, 0.448, 0.554, 0.957)
    shift = (
        X * (0.046 * stride - 0.043 * prime + 0.024 * bruise)
        + Y * (0.049 * lift - 0.085 * drop + 0.069 * bruise)
        + Z
        * (
            0.013 * breath
            - 0.018 * stride**2
            + 0.026 * lift
            - 0.089 * drop
            - 0.101 * bow
            - 0.063 * bruise
            + 0.021 * pride
        )
    )
    yaw = (
        0.083 * stride
        - 0.174 * prime
        + 0.152 * lift
        + 0.123 * bruise
        - 0.104 * pride
        + 0.054 * breath
    )
    spine = (
        Q(Z, yaw)
        @ Q(
            X,
            0.022 * breath
            - 0.103 * lift
            + 0.235 * drop
            - 0.07 * echo
            - 0.159 * bruise
            + 0.268 * bow
            - 0.093 * pride,
        )
        @ Q(Y, 0.041 * stride + 0.122 * rattle - 0.056 * prime)
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Central nape",
        Q(X, -0.074 * lift + 0.137 * drop + 0.115 * bow - 0.059 * emerge),
    )
    key(
        "Head",
        Q(
            Z,
            -0.53 * yaw + 0.276 * sway - 0.139 * lift + 0.183 * stride + 0.312 * emerge,
        )
        @ Q(
            X,
            0.036 * breath
            + 0.117 * drop
            - 0.171 * bruise
            + 0.137 * rattle
            - 0.137 * pride
            + 0.274 * fold,
        ),
    )
    for side, (a, e, w) in arms.items():
        d = str(side)
        s = label(side)
        first = 13 if side < 0 else 23
        events = {
            "Idle": [(29 if side < 0 else 65, 0.39)],
            "Move": [(9 if side < 0 else 25, 0.54)],
            "Attack": [(first, 0.72), (38, 1)],
            "Victory": [
                (14 if side < 0 else 23, 0.58),
                (34 if side < 0 else 41, 0.74),
                (52, 0.87),
            ],
            "Hit": [],
            "Yield": [(12 if side < 0 else 16, 0.46)],
        }[name]
        touch = sum(note(f, 4) for f, _ in events)
        dent = sum(
            k
            * (
                0.026 * note(f, 2.6)
                - 0.009 * note(f + 3, 2.25)
                + 0.004 * note(f + 6, 2)
            )
            for f, k in events
        )
        cock = sum(k * (note(f - 5, 4) + 0.72 * note(f + 4, 4)) for f, k in events)
        if name == "Attack":
            cock += 0.321 * lift
        if name == "Victory":
            cock += 0.642 * pride
        drum = Q(
            Z,
            side
            * (
                0.117
                + side * 0.025
                + 0.041 * breath
                + 0.049 * stride * side
                + 0.125 * lift
                - 0.166 * drop
                + 0.139 * echo
                + 0.135 * bruise
                - 0.261 * fold
                + 0.171 * pride
            ),
        ) @ Q(
            Y,
            side
            * (
                0.052
                - side * 0.037
                + 0.037 * stride * side
                - 0.086 * lift
                + 0.079 * drop
                + 0.118 * fold
                - 0.068 * emerge
            ),
        )
        key("Rib drum" + d, drum)
        key("Sounding skin" + s, Q(), Y * dent)
        # Solve from the surface outward in the drum's own coordinates.
        # At contact the offset and wrist rotation both go exactly to zero.
        gap = 1 - touch
        sweep = (
            0.061
            + 0.16 * cock
            + 0.071 * bruise
            + 0.027 * stride * side
            + 0.024 * breath * side
            + 0.059 * fold
        )
        target = (
            w
            + Y * dent
            + gap
            * (
                -Y * sweep
                + Z * (0.101 * cock - 0.061 * bruise - 0.166 * fold + 0.026 * side)
                + X * side * (0.049 * cock + 0.093 * fold)
            )
        )
        top, lower, extension = solve(a, e, w, target - a)
        assert extension.length < 0.00001
        key("Wrist drapery" + d + ".proximal", top)
        key(
            "Wrist drapery" + d + ".distal",
            (spine @ drum @ top).inverted()
            @ Q(
                X,
                0.091 * stride * side
                - 0.277 * cock
                + 0.172 * drop
                - 0.191 * rattle
                + 0.12 * fold,
            )
            @ Q(Y, -side * (0.086 + 0.141 * cock)),
        )
        key("Beating arm" + d + ".proximal", top.inverted() @ lower)
        loose = Q(
            Y,
            side * gap * (0.136 * breath + 0.681 * cock - 0.251 * fold + 0.24 * rattle),
        ) @ Q(Z, side * gap * (0.13 + 0.37 * cock + 0.201 * bruise))
        key("Beating arm" + d + ".distal", lower.inverted() @ loose)
        key(
            "Bell" + s,
            spine.inverted()
            @ Q(
                X,
                -0.15
                - 0.188 * stride
                - 0.126 * prime
                + 0.191 * lift
                - 0.463 * drop
                + 0.246 * echo
                - 0.303 * rattle
                - 0.121 * bow,
            )
            @ Q(Y, side * (-0.113 - 0.079 * breath - 0.103 * stride - 0.226 * drop)),
        )
        start, knee, ankle = legs[s]
        toe = beat("Attack", 0.286, 0.471, 0.667, 0.984) if side < 0 else 0
        foot = (
            ankle
            + Y * (0.136 * side * cos(p) * walk - 0.148 * toe)
            + Z * (0.069 * max(0, side * stride) ** 2 + 0.227 * toe * (1 - toe))
        )
        top, lower, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, top, ext)
        key("Shin" + s, top.inverted() @ lower)
        key("Foot" + s, lower.inverted())


bake(rig, tuple(counts.values()), pose)
