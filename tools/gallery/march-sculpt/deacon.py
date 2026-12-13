"""Drowned Deacon · submerged benediction, Dunmire.
blender -t 1 -b -P deacon.py -- drowned-deacon.glb /tmp/drowned_deacon/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
src, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    joint,
    profile,
    material,
    paint,
    path,
    ease,
    solve,
)
from performance import bake, X, Y, Z, Q, V

old = bpy.data.objects["Painted drowned vestment fittings"]
assert len(old.data.vertices) == 15042
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Drowned Deacon"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "pelvis":
        bones.remove(bone)
F = -Y
rng = random.Random(1127)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.047, 1.184))
bones["pelvis"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15
chest = V((0, 0.016, 1.398))
neck = V((0, -0.022, 1.879))
head = V((0, -0.116, 2.081))
halo = V((0, 0.115, 2.123))
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + Z * 0.143, "Neck")
joint("Halo", halo, halo + Z * 0.173, "Chest")
arms = {}
legs = {}
trains = {}
shoal = {}
bubbles = {}


def chain(label, points, parent):
    trains[label] = points
    for i, (a, b) in enumerate(zip(points, points[1:])):
        n = f"{label}.{i}"
        joint(n, a, b, parent)
        parent = n


for s in sides:
    k = f".{s}"
    a, b, c = (
        V((0.223 * s, -0.023, 1.768)),
        V((0.332 * s, 0.029, 1.345)),
        V((0.476 * s, -0.236, 1.169)),
    )
    arms[s] = a, b, c
    joint("Arm" + k, a, b, "Chest")
    joint("Fore" + k, b, c, "Arm" + k)
    joint("Hand" + k, c, c + F * 0.134, "Fore" + k)
    joint("Fingers" + k, c + F * 0.118, c + F * 0.266, "Hand" + k)
    p, q, r = (
        V((s * 0.104, 0.034, 1.126)),
        V((s * 0.082, -0.009 - 0.084 * s, 0.712 + 0.041 * s)),
        V((s * 0.077, 0.117 - 0.114 * s, 0.413 + 0.048 * s)),
    )
    legs[s] = p, q, r
    joint("Thigh" + k, p, q, "Root")
    joint("Shin" + k, q, r, "Thigh" + k)
    joint("Foot" + k, r, r - Z * 0.166 + F * 0.057, "Shin" + k)
    joint(
        "Lung" + k,
        V((s * 0.092, -0.042, 1.426)),
        V((s * 0.086, -0.042, 1.606)),
        "Chest",
    )
    chain(
        "Cuff" + k,
        [
            c.lerp(b, 0.283)
            + Y * (t * 0.451)
            + Z * (-0.822 * t)
            + X * (s * 0.091 * t + 0.117 * t * t)
            for t in [0, 0.25, 0.5, 0.75, 1]
        ],
        "Fore" + k,
    )
    chain(
        "Side" + k,
        [
            V(
                (
                    s * (0.204 + 0.194 * t) + 0.226 * t * t,
                    0.016 + 0.746 * t,
                    1.216 - 1.023 * t,
                )
            )
            for t in [0, 0.25, 0.5, 0.75, 1]
        ],
        "Root",
    )
    chain(
        "Train" + k,
        [
            V(
                (
                    s * (0.196 + 0.226 * t) + 0.609 * t * t,
                    0.077 + 1.051 * t,
                    1.801 - 0.864 * t,
                )
            )
            for t in [0, 0.2, 0.4, 0.6, 0.8, 1]
        ],
        "Chest",
    )
chain(
    "Stole",
    [
        V(
            (
                -0.103 + 0.367 * t * t,
                -0.173 - 0.014 * sin(t * 5) + 0.277 * t**3,
                1.125 - 0.831 * t,
            )
        )
        for t in [0, 0.25, 0.5, 0.75, 1]
    ],
    "Root",
)
chain(
    "Chasuble",
    [
        V((0.261 * t * t, 0.142 + 0.787 * t, 1.234 - 0.919 * t))
        for t in [0, 0.25, 0.5, 0.75, 1]
    ],
    "Root",
)
for i in range(12):
    p = halo + V(
        (
            (i % 4 - 1.5) * 0.078,
            -0.024,
            0.069 + 0.052 * (i // 4) - 0.03 * abs(i % 4 - 1.5),
        )
    )
    shoal[i] = p
    joint(f"Shoal.{i}", p, p + F * 0.052, "Root")
for i in range(13):
    p = V((0.027 * sin(4 * i), -0.19 - 0.03 * cos(i), 1.546 + 0.037 * i))
    bubbles[i] = p
    joint(f"Bubble.{i}", p, p + Z * 0.027, "Root")
h.sculpt()
master = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/drowned-parish/drowned-deacon-v2.png"
)
h.front = feathers = paint("Drowned parish", master)


def tex(x, y):
    return x / 527, 1 - y / 790


def layer(title, r=0.669, m=0.0):
    mat = feathers.copy()
    mat.name = title
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = r
    node.inputs["Metallic"].default_value = m
    return mat


def pbr(title, color, r=0.66, m=0):
    a = material(title, color)
    a.roughness = r
    a.metallic = m
    return a


robe = layer("Sunken brocade", 0.623, 0.116)
skin = layer("Marbled skin", 0.372, 0.07)
body = layer("Silt in the joints", 0.446, 0.118)
stitch = layer("Dull gold stole", 0.47, 0.331)
crown = layer("Drowned nimbus", 0.471, 0.427)
bone = layer("Ministry ribs", 0.438, 0.473)
deep = pbr("Depth", (0.009, 0.013, 0.016))
tin = pbr("Pewter", (0.084, 0.081, 0.073), 0.383, 0.464)
ash = pbr("Calcite", (0.192, 0.179, 0.156), 0.441)
jade = pbr("Verdigris", (0.034, 0.076, 0.069), 0.381, 0.287)
brass = pbr("Faded brass", (0.256, 0.152, 0.066), 0.392, 0.647)
gold = pbr("Gilt thread", (0.499, 0.324, 0.143), 0.327, 0.608)
tarnish = pbr("Black bronze", (0.071, 0.042, 0.022), 0.492, 0.451)
black = pbr("Fissure", (0.008, 0.006, 0.007))
silver = pbr("Small silver fish", (0.288, 0.374, 0.414), 0.278, 0.647)
fin = pbr("Fin", (0.092, 0.146, 0.177), 0.318, 0.262)
shine = pbr("Scale glint", (0.546, 0.693, 0.821), 0.135, 0.391)
cornea = pbr("Fish pupil", (0.004, 0.007, 0.009), 0.115)


def film(title, tint, alpha, emission):
    m = pbr(title, tint)
    m.use_nodes = True
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = 0.167
    node.inputs["Base Color"].default_value = (*tint, 1)
    node.inputs["Alpha"].default_value = alpha
    node.inputs["Emission Strength"].default_value = emission
    node.inputs["Emission Color"].default_value = (*tint, 1)
    m.surface_render_method = "BLENDED"
    return m


glass = film("Air in water", (0.153, 0.247, 0.316), 0.213, 0.131)
water = film("Compline", (0.048, 0.119, 0.149), 0.406, 0.181)
spark = film("Bubble spark", (0.596, 0.838, 0.974), 0.941, 0.654)
shaft = film("Silver benediction", (0.239, 0.454, 0.574), 0.785, 0.292)
torso = group("Chest")
hip = group("Root")
face = group("Head")


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(c, a, b, r, w, m, n=22, k=6):
    tube(lambda v: c + a * cos(v * tau) + b * sin(v * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def stream(p, l, w):
    arc(
        [p, p - Z * l * 0.37 + X * 0.002, p - Z * l],
        lambda t: 0.0018 * (1 - t) ** 0.7 + 0.00037,
        w,
        water,
        9,
        4,
    )
    for i in range(3):
        q = p - Z * l * rf(0.14, 0.97)
        r = rf(0.0018, 0.0047)
        oval(q, X * r, Y * r, Z * r * 1.61, glass, w, 6, 4)
        bead(q + F * r * 0.79, r * 0.41, w, shine, 6)
    oval(p - Z * l, X * 0.0031, Y * 0.0031, Z * 0.0062, silver, w, 7, 5)


def fish(p, d, v, w, r, leader=False):
    # Forked tail, dark dorsal, gill covers, opposing eyes. The fish in the
    # chest are smaller than the ones leaving the nimbus for the benediction.
    d = d.normalized()
    x = d.cross(v).normalized()
    v = x.cross(d).normalized()
    oval(p, x * 0.193 * r, d * 0.841 * r, v * 0.344 * r, silver, w, 14, 8)
    for s in sides:
        q = p + d * 0.427 * r + x * 0.154 * r * s + v * 0.057 * r
        bead(q, 0.065 * r, w, cornea, 7)
        bead(q + x * 0.046 * s * r + v * 0.027 * r, 0.027 * r, w, spark, 5)
        oval(
            p - d * 0.967 * r + v * 0.134 * r * s,
            d * 0.347 * r - v * 0.222 * r * s,
            x * 0.024 * r,
            v * 0.122 * r,
            fin,
            w,
            9,
            5,
        )
        oval(
            p + x * 0.176 * r * s,
            d * 0.374 * r + v * 0.079 * r,
            x * 0.009 * r,
            v * 0.056 * r,
            shine,
            w,
            10,
            4,
        )
        if leader:
            arc(
                [
                    p + d * 0.126 * r + v * 0.266 * r + x * 0.093 * r * s,
                    p + d * 0.062 * r + x * 0.206 * r * s,
                    p + d * 0.126 * r - v * 0.249 * r + x * 0.086 * r * s,
                ],
                0.021 * r,
                w,
                fin,
                7,
                4,
            )
            oval(
                p + x * 0.163 * s * r - v * 0.171 * r,
                x * 0.049 * r,
                v * 0.133 * r,
                d * 0.323 * r,
                shaft,
                w,
                8,
                4,
            )
    oval(
        p + v * 0.327 * r - d * 0.216 * r,
        d * 0.31 * r - v * 0.121 * r,
        v * 0.113 * r,
        x * 0.031 * r,
        fin,
        w,
        7,
        5,
    )


def bubble(p, w, r):
    oval(p, X * r, Y * r, Z * r, glass, w, 14, 9)
    ring(p, X * r, Z * r, r * 0.041, w, shaft, 14, 4)
    bead(p + F * 0.766 * r + X * 0.443 * r + Z * 0.422 * r, 0.166 * r, w, spark)
    bead(p + F * 0.739 * r - X * 0.617 * r - Z * 0.187 * r, 0.089 * r, w, shine)


for i, p in bubbles.items():
    bubble(p, group(f"Bubble.{i}"), rf(0.005, 0.014) * (1 if i > 2 else 0.57))
for i, p in shoal.items():
    fish(p, X, Z, group(f"Shoal.{i}"), 0.067 if i == 0 else rf(0.041, 0.054), True)
# The hollow thorax has an exposed vertebral column down its reverse.
# Each hoop starts against the spine and ends in a capped front clasp.
for i in range(16):
    a = i / 15
    p = V((0, 0.102 + 0.051 * sin(pi * a), 1.134 + 0.741 * a))
    w = mix("Root", "Chest", ease(a / 0.314))
    oval(p, X * 0.042, Y * 0.048, Z * 0.034, body, w, 12, 7, tex(177, 283))
    oval(p + Y * 0.041, X * 0.019, Y * 0.038, Z * 0.013, tin, w, 10, 5)
    ring(p, X * 0.044, Y * 0.049, 0.0031, w, brass, 15, 4)
    for s in sides:
        arc(
            [
                p,
                p + X * s * 0.051 + Y * 0.022,
                p + X * s * 0.067 + Y * 0.041 + Z * 0.015,
            ],
            lambda t: 0.016 * (1 - 0.723 * t),
            w,
            tin,
            7,
            5,
        )
for s in sides:
    k = f".{s}"
    for i in range(7):
        t = i / 6
        z = 1.236 + 0.514 * t
        r = 0.181 + 0.041 * sin(t * pi)

        def beam(u):
            a = pi * u * 0.897
            return V(
                (
                    s * r * sin(a),
                    0.013 + (0.164 + 0.019 * sin(pi * t)) * cos(a),
                    z + 0.041 * cos(a) - 0.021 * sin(u * 5 + t),
                )
            )

        def rib(u, v):
            a = pi * u * 0.897
            out = X * s * sin(a) + Y * cos(a)
            b = tau * v
            q = beam(u) + out * 0.017 * cos(b) + Z * 0.016 * sin(b)
            return q, torso, tex(181 + 17 * u + 4 * sin(b), 301 - 57 * t + 3 * cos(b))

        grid(34, 9, rib, bone, s < 0)
        for hgt in [-0.013, 0.013]:
            tube(lambda u: beam(u) + Z * hgt, 0.00236, torso, brass, 29, 4)
        for t1 in [0.074, 0.479, 0.946, 1]:
            a = pi * t1 * 0.897
            n = X * s * sin(a) + Y * cos(a)
            ring(
                beam(t1),
                n * 0.019,
                Z * 0.018,
                0.0034,
                torso,
                gold if t1 == 1 else jade,
                14,
                4,
            )
            if t1 == 1:
                bead(beam(t1), 0.016, torso, tarnish)
                bead(beam(t1) + F * 0.015, 0.0048, torso, gold)
    chestP = V((0.087 * s, -0.056, 1.432))
    w = group("Lung" + k)
    oval(chestP, X * 0.071, Y * 0.106, Z * 0.221, water, w, 25, 17)
    ring(chestP + F * 0.082, X * 0.064, Z * 0.198, 0.0062, w, tin, 33, 6)
    for j in range(9):
        a = j / 8
        p = chestP + V(
            (
                s * (0.008 + 0.016 * sin(j * 2)),
                -0.081 + 0.022 * cos(j * 3.11),
                -0.159 + 0.331 * a,
            )
        )
        fish(
            p,
            X * s * (-1) ** j + F * 0.533 + Z * 0.424,
            Z,
            w,
            0.041 + 0.013 * sin(a * pi),
        )
        bubble(p + Z * 0.019 + F * 0.016, w, rf(0.0038, 0.0097))
    arc(
        [
            chestP + X * 0.073 * s + Z * 0.184,
            chestP + X * 0.083 * s,
            chestP + X * 0.059 * s - Z * 0.149,
            chestP - Z * 0.247,
        ],
        0.0064,
        w,
        brass,
    )


# A curved, eyeless mineral mask. Pitting, branching enamel cracks, a high
# reflected brow and a narrow lower face preserve the blank painting.
def mask(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.137, 0.004, 0.014, -0.044),
            (-0.119, 0.044, 0.061, -0.037),
            (-0.077, 0.071, 0.093, -0.027),
            (-0.009, 0.091, 0.107, -0.011),
            (0.037, 0.086, 0.104, 0.002),
            (0.079, 0.062, 0.071, 0.004),
            (0.103, 0.0001, 0.0001, 0.009),
        ],
        t,
    )
    return (
        head + V((r * sin(a), offset - d * cos(a), z)),
        face,
        tex(223 + 18 * sin(a), 95 - 29 * t - 4 * cos(a)),
    )


grid(38, 37, mask, skin)
for i in range(18):
    t = rf(0.12, 0.861)
    a = rf(-0.5, 0.5)
    for j in range(4):
        p = mask(t, a)[0]
        t = max(0.12, min(0.914, t + rf(-0.076, 0.081)))
        a += rf(-0.053, 0.051)
        q = mask(t, a)[0]
        arc(
            [p, p.lerp(q, 0.57) + Z * 0.0016, q],
            0.00082,
            face,
            black if j < 3 else brass,
            4,
            3,
        )
    bead(q, rf(0.0009, 0.0027), face, ash, 6)
for i in range(26):
    p = mask(rf(0.068, 0.837), rf(-0.43, 0.43))[0]
    bead(p, rf(0.0016, 0.0034), face, tin, 6)
for s in sides:
    p = head + X * s * 0.084 + Z * 0.004
    ring(p, Y * 0.036, Z * 0.048, 0.004, face, tin)
    bead(p + X * s * 0.008, 0.009, face, brass)
    stream(p - Z * 0.022, 0.19, face)
tube(
    lambda t: neck.lerp(head, t),
    lambda t: 0.068 - 0.021 * sin(pi * t),
    group("Neck"),
    body,
    19,
    14,
    lambda t, v: tex(215 + 4 * cos(v * tau), 156 - 33 * t),
)
for s in sides:
    arc(
        [
            neck - X * 0.071 * s,
            neck - X * 0.046 * s - Z * 0.217,
            neck - Z * 0.325 + F * 0.117,
        ],
        0.018,
        torso,
        tin,
    )
    arc([neck, neck + X * s * 0.113 - Z * 0.019, arms[s][0]], 0.036, torso, body)
# Three independent circlets behind the head carry votive spines and beads.
w = group("Halo")
for i, r in enumerate([0.162, 0.189, 0.211]):
    ring(
        halo + Y * 0.009 * i,
        X * r,
        Z * r,
        0.004 + 0.001 * i,
        w,
        [brass, tarnish, gold][i],
        61,
        6,
    )
for i in range(35):
    a = tau * i / 35
    n = X * cos(a) + Z * sin(a)
    v = Y.cross(n)
    p = halo + n * 0.19
    d = rf(0.026, 0.056)
    arc(
        [p - n * 0.029, p + v * 0.017 + Y * 0.011, p + n * d + v * 0.036 + Y * 0.013],
        lambda t: 0.0046 * (1 - t) + 0.00065,
        w,
        brass,
        9,
        5,
    )
    bead(p, 0.006, w, jade)
    bead(p + n * 0.022 + Y * 0.014, 0.0048, w, shine if i % 4 == 0 else gold)
    if abs(cos(a)) > 0.817 and i % 2:
        stream(p, rf(0.081, 0.254), w)
# Hand anatomy uses an opposed thumb, tapered digits and cuticles, plus
# droplets attached to fingertips instead of hanging from the sleeve.
for s in sides:
    k = f".{s}"
    a, b, c = arms[s]
    p, q, r = legs[s]
    w1, w2, w3 = [group(tag + k) for tag in ["Arm", "Fore", "Hand"]]

    def bonepart(start, end, w, size):
        d = end - start
        n = d.cross(X).normalized()
        x = n.cross(d.normalized())
        oval(
            start.lerp(end, 0.5),
            x * size,
            n * size,
            d * 0.586,
            body,
            w,
            19,
            11,
            tex(358, 339),
        )
        for sign in sides:
            tube(
                lambda t: start.lerp(end, t) + (n * sign * 0.681 + x * 0.637) * size,
                lambda t: size * (0.141 + 0.279 * sin(pi * t)),
                w,
                tin,
                14,
                7,
            )
        for t in [0.083, 0.911]:
            ring(start.lerp(end, t), x * size * 0.927, n * size * 0.939, 0.0047, w, tin)

    bonepart(a, b, w1, 0.041)
    bonepart(b, c, w2, 0.039)
    bead(b, 0.047, w2, tin)
    palm = c + F * 0.078
    oval(palm, X * 0.074, F * 0.102, Z * 0.041, skin, w3, 18, 12, tex(69, 363))
    ring(c, X * 0.046, Z * 0.043, 0.006, w3, brass)
    for i in range(5):
        thumb = i == 0
        x = i - 2.5
        d = (
            X * s * (-0.084 if thumb else x * 0.359)
            + F * (0.421 if thumb else 1)
            + Z * (1 if thumb else -0.116 - 0.164 * x)
        ).normalized()
        start = (
            palm
            + X * s * (-0.057 if thumb else x * 0.033)
            + F * (0.007 if thumb else 0.067)
        )
        w = w3 if thumb else group("Fingers" + k)
        arc([c, palm + X * x * s * 0.021 + Z * 0.033, start], 0.007, w3, tin)
        length = 0.145 - 0.029 * abs(x - 0.011) if not thumb else 0.129
        positions = [
            start,
            start + d * length * 0.471,
            start + d * length * 0.811 + Z * 0.011,
            start + d * length + Z * (0.038 if not thumb else 0.015),
        ]
        for j, (u, v) in enumerate(zip(positions, positions[1:])):
            r0 = 0.0143 - 0.002 * j
            tube(
                lambda t: u.lerp(v, t),
                lambda t: r0 * (1 - 0.163 * sin(pi * t)),
                w,
                skin,
                6,
                8,
                lambda t, v: tex(64 + 5 * t, 361 + 8 * v),
            )
            bead(u, r0 * 1.138, w, tin)
            if j == 1:
                n = (v - u).normalized()
                v1 = n.cross(X).normalized()
                ring(
                    u + n * 0.006,
                    v1 * r0 * 1.08,
                    n.cross(v1) * r0 * 1.08,
                    0.0027,
                    w,
                    gold,
                    11,
                    4,
                )
        bead(positions[-1], 0.01, w, ash)
        stream(positions[-1], rf(0.062, 0.153), w)
    t1, t2, t3 = [group(tag + k) for tag in ["Thigh", "Shin", "Foot"]]
    bonepart(p, q, t1, 0.061)
    bonepart(q, r, t2, 0.045)
    bead(q, 0.059, t2, tin)
    oval(
        r - Z * 0.071 + F * 0.028,
        X * 0.051,
        F * 0.044,
        Z * 0.113,
        skin,
        t3,
        21,
        11,
        tex(231, 702),
    )
    for i in range(5):
        x = i - 2
        v = r - Z * (0.162 - 0.009 * x) + F * 0.063 + X * s * 0.021 * x
        oval(
            v,
            X * (0.013 - 0.0014 * x),
            F * 0.017,
            Z * 0.038,
            skin,
            t3,
            11,
            8,
            tex(232, 717),
        )
        oval(v + F * 0.013 - Z * 0.019, X * 0.009, Y * 0.006, Z * 0.011, tin, t3, 10, 5)
        if i == 1:
            stream(v - Z * 0.036, 0.039, t3)


# Heavy wet cloth turns back over both shoulders. The vestment is open at
# the front only, allowing the paired glass lungs to remain visible.
def vest(t, v):
    a = (v - 0.5) * (pi + 0.139 + 0.443 * sin(pi * t))
    r = 0.214 + 0.039 * sin(pi * t) - 0.031 * t
    n = X * sin(a) + Y * cos(a)
    q = V((0, 0.032, 1.083 + 0.739 * t)) + n * (
        r + 0.011 * sin(13 * a + t * 9) + 0.007 * sin(21 * a - 5 * t)
    )
    q += Z * (0.041 * t**4 * cos(a) - 0.061 * abs(sin(a)) ** 5 * t**4)
    return (
        q,
        mix("Root", "Chest", ease((t - 0.251) / 0.396)),
        tex(151 + 12 * sin(a), 354 - 168 * t),
    )


grid(51, 61, vest, robe, True)
for i in range(13):
    v = i / 12
    tube(
        lambda t: vest(t, v)[0],
        0.0039 if i % 3 == 0 else 0.0019,
        lambda t: vest(t, v)[1],
        brass if i % 3 == 0 else jade,
        35,
        4,
    )
for s in sides:
    k = f".{s}"
    arm = group("Arm" + k)
    fore = group("Fore" + k)
    a, b, c = arms[s]
    for j, (p, q, r, w) in enumerate(
        [(a, b, 0.089, arm), (b, c.lerp(b, 0.357), 0.098, fore)]
    ):
        d = (q - p).normalized()
        v = d.cross(X).normalized()
        n = v.cross(d)

        def sleeve(t, u):
            phi = u * tau
            out = n * cos(phi) + v * sin(phi)
            width = r * (
                0.929 + 0.089 * sin(7 * phi + t * 5) + 0.193 * t - 0.239 * sin(pi * t)
            )
            return (
                p.lerp(q, t) + out * width + d * 0.019 * sin(phi * 3),
                w,
                tex(132 + 13 * cos(phi), 224 + 67 * t + 32 * j),
            )

        grid(29, 28, sleeve, robe)
        for t in [0.041, 0.791, 0.884, 0.996]:
            tube(
                lambda u: sleeve(t, u)[0],
                0.0057 if t > 0.8 else 0.0026,
                w,
                gold if t > 0.88 else tin,
                28,
                5,
            )
        for u in [0.142, 0.607, 0.821]:
            tube(lambda t: sleeve(t, u)[0], 0.0026, w, brass, 19, 4)
        oval(p, X * r, Y * r, Z * r, robe, w, 17, 13, tex(153, 215))

    # A continuous stole around the gaping chest.
    def edging(t, v):
        d = v - 0.5
        p = path(
            [
                V((-0.09, -0.191, 1.062)),
                V((s * 0.201, -0.111, 1.227)),
                V((s * 0.223, -0.073, 1.463)),
                V((s * 0.234, -0.101, 1.725)),
                V((s * 0.106, -0.027, 1.873)),
                V((s * 0.032, 0.048, 1.914)),
            ],
            t,
        )
        p += (
            X * s * (d * 0.076)
            + Y * (d * 0.057 + 0.011 * sin(4 * pi * v + 13 * t))
            + Z * (d * 0.035 * cos(t * 6))
        )
        return (
            p,
            mix("Root", "Chest", ease((t - 0.073) / 0.361)),
            tex(172 + 21 * d, 357 - 186 * t),
        )

    grid(59, 11, edging, stitch, s < 0)
    for v in [0.013, 0.241, 0.871]:
        tube(
            lambda t: edging(t, v)[0],
            0.0036,
            lambda t: edging(t, v)[1],
            gold if v == 0.241 else brass,
            45,
            5,
        )
    for j in range(21):
        p, w, _ = edging((j + 0.1) / 21, 0.451)
        bead(p + F * 0.006, 0.0046, w, brass, 6)
oval(
    root - Z * 0.062, X * 0.209, Y * 0.174, Z * 0.141, robe, hip, 23, 17, tex(186, 404)
)
for j in range(4):
    p = root - Z * (0.112 + j * 0.018)
    ring(p, X * 0.212, Y * 0.175, 0.007, hip, tarnish if j % 2 else brass, 32, 5)
for s in sides:
    k = f".{s}"
    for j in range(3):
        p, q, r = legs[s]
        arc(
            [
                root + X * s * 0.053,
                p + X * s * (0.012 + j * 0.047) + F * 0.061,
                q + X * s * (0.021 + j * 0.038) + F * 0.063,
            ],
            0.035,
            group("Thigh" + k),
            robe,
        )
# Wind shears the back of the robe into separate long streamers. Their
# wet hems have a gold selvedge and frayed threads caught in eddies.
for label, pts in trains.items():
    cuff = label.startswith("Cuff")
    trail = label.startswith("Train")
    panel = label in ("Stole", "Chasuble")
    N = len(pts) - 1

    def fabricWeight(t):
        q = min(t, 1) * N
        i = min(N - 2, max(0, int(q - 0.5)))
        return mix(f"{label}.{i}", f"{label}.{i+1}", ease(q - i - 0.5))

    strips = 5 if trail else 4 if panel else 3
    width = 0.124 if panel else 0.087 if cuff else 0.118
    for j in range(strips):
        s = j / (strips - 1) - 0.5
        length = rf(0.777, 1.02)
        offset = rf(0, tau)

        def train(t, v):
            d = v * 2 - 1
            n = (
                t
                * length
                * (1 + 0.042 * sin(v * 17 + j) * t**7 + 0.036 * sin(v * 39) * t**6)
            )
            q = path(pts, n)
            lateral = Z if trail else X
            out = X if trail else Y
            if trail:
                q += V(
                    (
                        0.163 * sin(3 * n + j) * n,
                        0.149 * cos(5 * n + j) * n,
                        0.837 * s * n + 0.047 * sin(14 * n + j) * n,
                    )
                )
            else:
                q += V(
                    (
                        0.183 * t * s + 0.096 * sin(7 * n + j) * t,
                        0.083 * sin(5 * n + j) * n,
                        0.096 * t * s,
                    )
                )
            w = width * (0.769 + 0.324 * sin(pi * n) - 0.699 * t**3)
            q += lateral * (
                s * width * 1.86 + d * w * 0.576 + 0.043 * t * sin(t * 13 + offset)
            )
            q += out * (0.022 * sin(v * 9 + n * 17 + offset) + 0.017 * sin(t * 7 + j))
            return (
                q,
                fabricWeight(n),
                tex(183 + 19 * d + 7 * cos(12 * n), 435 + 137 * n),
            )

        m = stitch if label == "Stole" and j in (1, 2) else robe
        grid(42, 9, train, m)
        for v in (0, 0.93):
            tube(
                lambda t: train(t, v)[0],
                lambda t: 0.0036 * (1 - 0.773 * t),
                lambda t: train(t, v)[1],
                gold if v == 0 and j % 3 == 0 else brass,
                37,
                4,
            )
        for i in range(6):
            p, w, _ = train(1, i / 6)
            arc(
                [p, p + Y * 0.021 - Z * 0.021, p + Y * 0.063 - Z * rf(0.011, 0.061)],
                0.00094,
                w,
                brass if j % 2 == 0 else tin,
                6,
                3,
            )
h.finish("Submerged benediction")
counts = {"Idle": 108, "Move": 44, "Attack": 92, "Hit": 24, "Victory": 86, "Yield": 68}


def pose(name, t, p, key, beat):
    f = round(t * counts[name])

    def cast(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    idle = name == "Idle"
    move = name == "Move"
    breath = idle * sin(p)
    inspect = beat("Idle", 0.091, 0.302, 0.448, 0.731)
    preach = beat("Idle", 0.379, 0.545, 0.662, 0.89)
    drift = move * sin(p)
    roll = move * sin(2 * p)
    dip = cast(1, 13, 15, 26)
    lift = cast(9, 26, 28, 38)
    gather = cast(3, 19, 27, 39)
    utter = cast(20, 31, 32, 39)
    strike = cast(26, 39, 40, 57)
    blade = cast(31, 44, 44, 58)
    driftBack = cast(43, 61, 64, 88)
    hush = cast(52, 67, 71, 86)
    hurt = beat("Hit", 0, 0.134, 0.192, 0.586)
    bow = beat("Hit", 0.183, 0.47, 0.537, 0.991)
    triumph = beat("Victory", 0.028, 0.431, 0.672, 0.97)
    praise = beat("Victory", 0.146, 0.276, 0.336, 0.473) + beat(
        "Victory", 0.451, 0.596, 0.644, 0.826
    )
    sink = beat("Yield", 0.036, 0.609)
    drown = beat("Yield", 0.292, 0.963)
    shift = V(
        (
            0.037 * breath
            + 0.082 * drift
            - 0.029 * dip
            + 0.072 * lift
            - 0.047 * driftBack
            + 0.164 * hurt
            - 0.08 * bow
            + 0.04 * triumph * sin(2 * p)
            + 0.069 * sink,
            0.034 * inspect
            + 0.08 * roll
            + 0.122 * lift
            - 0.474 * strike
            + 0.151 * driftBack
            + 0.147 * hurt
            - 0.071 * bow
            - 0.119 * triumph
            + 0.107 * sink,
            0.042 * breath
            + 0.083 * move
            + 0.046 * roll
            - 0.052 * dip
            + 0.267 * lift
            + 0.082 * strike
            + 0.06 * driftBack
            + 0.041 * hurt
            - 0.036 * bow
            + 0.238 * triumph
            + 0.061 * praise
            - 0.072 * sink
            - 0.047 * drown,
        )
    )
    yaw = (
        0.128 * inspect
        - 0.096 * preach
        + 0.184 * drift
        - 0.137 * dip
        + 0.216 * lift
        - 0.131 * driftBack
        + 0.264 * hurt
        - 0.159 * bow
        + 0.226 * praise
        + 0.249 * sink
    )
    pitch = (
        0.026 * breath
        + 0.083 * move
        + 0.038 * roll
        + 0.074 * dip
        - 0.147 * lift
        + 0.188 * strike
        + 0.04 * hush
        - 0.166 * hurt
        + 0.213 * bow
        - 0.077 * triumph
        + 0.133 * sink
    )
    bank = (
        -0.077 * drift
        + 0.062 * dip
        - 0.068 * lift
        + 0.117 * driftBack
        + 0.21 * hurt
        - 0.116 * bow
        + 0.08 * praise
        - 0.123 * sink
    )
    rootQ = Q(Z, yaw * 0.47) @ Q(X, pitch * 0.45) @ Q(Y, bank * 0.549)
    chestQ = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, bank)
    center = root + shift + rootQ @ (chest - root)
    key("Root", rootQ, shift)
    key("Chest", rootQ.inverted() @ chestQ)
    look = (
        0.557 * inspect
        - 0.211 * preach
        + 0.166 * drift
        + 0.241 * dip
        - 0.135 * lift
        + 0.139 * driftBack
        + 0.361 * hurt
        - 0.193 * bow
        + 0.47 * triumph
        - 0.619 * praise
        - 0.297 * drown
    )
    nod = (
        0.061 * breath
        + 0.289 * inspect
        - 0.16 * preach
        + 0.071 * roll
        + 0.296 * dip
        - 0.353 * lift
        + 0.156 * strike
        + 0.317 * hush
        - 0.331 * hurt
        + 0.46 * bow
        - 0.36 * triumph
        - 0.242 * praise
        + 0.416 * sink
        + 0.347 * drown
    )
    neckQ = Q(Z, 0.367 * look) @ Q(X, nod * 0.571)
    headQ = (
        Q(Z, look)
        @ Q(X, nod)
        @ Q(
            Y,
            0.129 * inspect
            - 0.174 * dip
            + 0.237 * hurt
            - 0.147 * bow
            + 0.123 * praise
            - 0.281 * drown,
        )
    )
    key("Neck", chestQ.inverted() @ neckQ)
    key("Head", neckQ.inverted() @ headQ)
    haloQ = (
        Q(Z, 0.382 * yaw)
        @ Q(
            X,
            -0.057 * breath
            - 0.044 * move
            - 0.133 * gather
            + 0.223 * strike
            - 0.141 * hurt
            + 0.217 * bow
            - 0.251 * triumph
            + 0.516 * drown,
        )
        @ Q(
            Y,
            0.226 * breath
            + 0.232 * drift
            + 0.47 * lift
            - 0.477 * blade
            + 0.268 * driftBack
            + 0.631 * hurt
            - 0.473 * bow
            + 0.71 * praise
            + 0.951 * drown,
        )
    )
    key(
        "Halo",
        chestQ.inverted() @ haloQ,
        Z * (0.061 * lift - 0.038 * strike + 0.066 * triumph + 0.041 * hurt),
    )
    for s in sides:
        k = f".{s}"
        a, b, c = arms[s]
        shoulder = center + chestQ @ (a - chest)
        # Hands rise to enclose a prayer, then sweep apart to let the
        # benediction pass. The elbows stay on their own side of the ribs.
        local = V(
            (
                s
                * (
                    0.451
                    + 0.023 * breath
                    + 0.113 * preach
                    + 0.047 * roll
                    - 0.289 * gather
                    - 0.077 * utter
                    - 0.06 * strike
                    + 0.164 * driftBack
                    - 0.121 * hurt
                    - 0.118 * bow
                    + 0.193 * triumph
                    - 0.111 * sink
                ),
                -0.218
                - 0.073 * breath
                - 0.138 * inspect
                - 0.084 * drift * s
                - 0.164 * gather
                + 0.038 * utter
                - 0.458 * strike
                + 0.126 * driftBack
                + 0.083 * hurt
                - 0.159 * bow
                + 0.073 * triumph
                - 0.16 * drown,
                1.193
                + 0.063 * breath
                + 0.152 * preach * (s + 0.861)
                + 0.098 * move
                + 0.117 * drift * s
                + 0.426 * gather
                + 0.109 * utter
                + 0.347 * strike
                + 0.146 * driftBack
                + 0.08 * hurt * s
                + 0.133 * bow
                + 0.567 * triumph
                + 0.244 * praise
                - 0.054 * sink
                - 0.041 * drown,
            )
        )
        target = center + chestQ @ (local - chest)
        reach = (b - a).length + (c - b).length - 0.003
        if (target - shoulder).length > reach:
            target = shoulder + (target - shoulder).normalized() * reach
        top, lo, extra = solve(
            a, b, c, shoulder, target, X * 0.729 * s + Y * 0.619 - Z * 0.688
        )
        key("Arm" + k, chestQ.inverted() @ top, chestQ.inverted() @ extra)
        key("Fore" + k, top.inverted() @ lo)
        handQ = (
            Q(
                Z,
                s
                * (
                    0.177
                    + 0.077 * breath
                    + 0.228 * roll
                    - 0.396 * gather
                    - 0.234 * strike
                    + 0.421 * driftBack
                    - 0.375 * hurt
                    + 0.416 * triumph
                    + 0.379 * sink
                ),
            )
            @ Q(
                X,
                -0.164 * breath
                - 0.239 * preach
                + 0.193 * move
                - 0.367 * gather
                - 0.681 * utter
                + 0.037 * strike
                + 0.286 * driftBack
                + 0.519 * hurt
                + 0.454 * bow
                - 0.374 * triumph
                - 0.671 * praise
                + 0.841 * sink,
            )
            @ Q(
                Y,
                s
                * (
                    0.294 * inspect
                    + 0.171 * drift
                    + 0.951 * gather
                    - 0.464 * strike
                    + 0.473 * hurt
                    - 0.326 * triumph
                    - 0.762 * drown
                ),
            )
        )
        key("Hand" + k, lo.inverted() @ handQ)
        key(
            "Fingers" + k,
            Q(
                X,
                -0.176 * breath
                - 0.179 * preach
                - 0.184 * roll
                - 0.742 * dip
                - 0.378 * gather
                + 0.379 * strike
                - 0.52 * driftBack
                - 0.792 * hurt
                - 0.538 * bow
                + 0.146 * praise
                - 0.793 * drown,
            ),
        )
        key(
            "Lung" + k,
            Q(
                X,
                0.117 * breath
                + 0.141 * roll
                + 0.221 * dip
                - 0.286 * lift
                + 0.177 * strike
                - 0.193 * hurt
                + 0.173 * triumph
                + 0.21 * drown,
            )
            @ Q(
                Z,
                s
                * (
                    0.137 * breath
                    + 0.171 * drift
                    + 0.216 * gather
                    - 0.141 * strike
                    + 0.328 * hurt
                    + 0.163 * triumph
                    - 0.195 * sink
                ),
            ),
            X * s * (0.01 * breath + 0.016 * lift - 0.009 * strike + 0.011 * triumph),
        )
        thigh = Q(
            X,
            0.036 * breath
            + 0.328 * move
            + 0.218 * drift * s
            - 0.103 * dip
            + 0.313 * lift
            - 0.167 * strike
            + 0.111 * driftBack
            + 0.228 * hurt
            - 0.249 * bow
            + 0.227 * triumph
            - 0.672 * sink,
        ) @ Q(
            Y,
            s
            * (
                -0.036 * breath
                + 0.079 * roll
                - 0.082 * gather
                + 0.097 * strike
                + 0.102 * hurt
                - 0.071 * triumph
                - 0.186 * sink
            ),
        )
        shin = Q(
            X,
            0.078 * breath
            + 0.617 * move
            + 0.132 * roll * s
            + 0.139 * preach
            + 0.093 * dip
            + 0.689 * lift
            + 0.293 * strike
            + 0.493 * driftBack
            - 0.152 * hurt
            + 0.326 * bow
            + 0.322 * triumph
            + 0.871 * sink
            + 0.223 * drown,
        )
        key("Thigh" + k, rootQ.inverted() @ thigh)
        key("Shin" + k, thigh.inverted() @ shin)
        key(
            "Foot" + k,
            Q(
                X,
                0.119 * breath
                + 0.32 * move
                - 0.093 * drift * s
                + 0.183 * lift
                - 0.12 * strike
                + 0.251 * hurt
                + 0.167 * triumph
                + 0.236 * drown,
            )
            @ Q(
                Z,
                s
                * (
                    0.107 * breath
                    - 0.167 * dip
                    + 0.157 * drift
                    + 0.184 * lift
                    + 0.153 * triumph
                    - 0.264 * sink
                ),
            ),
        )
        prev = lo
        for i in range(4):
            phi = p - i * 0.471
            q = Q(
                X,
                0.092 * idle * sin(phi)
                + 0.214 * move
                + 0.131 * move * sin(2 * phi)
                + 0.163 * gather
                - 0.143 * utter
                + 0.328 * strike
                - 0.31 * driftBack
                - 0.186 * hurt
                + 0.176 * bow
                + 0.131 * praise
                + 0.361 * sink,
            ) @ Q(
                Y,
                s
                * (
                    -0.116
                    - 0.084 * breath
                    - 0.073 * roll
                    - 0.213 * dip
                    + 0.201 * strike
                    - 0.187 * driftBack
                    - 0.172 * hurt
                    + 0.107 * triumph
                    - 0.194 * drown
                ),
            )
            key(f"Cuff{k}.{i}", prev.inverted() @ q)
            prev = q
    for j, label in enumerate(trains):
        if label.startswith("Cuff"):
            continue
        skirt = label.startswith("Side") or label == "Stole" or label == "Chasuble"
        prev = rootQ if skirt else chestQ
        for i in range(len(trains[label]) - 1):
            phase = p - i * 0.473 + j * 1.315
            lag = i * 1.08
            trail = cast(25 + lag, 39 + lag, 42 + lag, 59 + lag)
            q = (
                Q(
                    X,
                    0.097 * idle * sin(phase)
                    + 0.346 * move
                    + 0.131 * move * sin(phase * 2)
                    + 0.237 * lift
                    + 0.269 * trail
                    - 0.146 * driftBack
                    + 0.192 * hurt
                    + 0.067 * bow
                    + 0.173 * triumph
                    + 0.136 * praise
                    + 0.273 * sink
                    + 0.159 * drown,
                )
                @ Q(
                    Z,
                    0.107 * idle * sin(phase)
                    + 0.291 * move * sin(phase)
                    + 0.159 * dip
                    - 0.136 * lift
                    + 0.193 * trail
                    - 0.119 * driftBack
                    + 0.287 * hurt
                    - 0.117 * bow
                    - 0.197 * praise
                    + 0.219 * drown,
                )
                @ Q(
                    Y,
                    0.043 * idle * cos(phase)
                    + 0.094 * roll
                    - 0.079 * dip
                    - 0.081 * lift
                    + 0.111 * trail
                    - 0.129 * hurt
                    + 0.091 * triumph
                    - 0.126 * sink,
                )
            )
            key(f"{label}.{i}", prev.inverted() @ q)
            prev = q
    # Fish first face the nave in a ring, then the lead fish crosses the
    # impact point once. The others turn back by way of the open chest.
    for i, home in shoal.items():
        phi = tau * i / 12
        crown = center + chestQ @ (halo - chest)
        h0 = crown + haloQ @ (home - halo + Z * 0.009 * sin(2 * p + phi))
        ringA = phi + 0.429 * lift + 0.076 * sin(p)
        radius = 0.202 + 0.041 * lift + 0.021 * praise
        h1 = (
            crown
            + X * (radius * cos(ringA))
            + Z * (radius * sin(ringA))
            + F * (0.296 + 0.017 * sin(2 * phi))
        )
        form = cast(5, 22, 33, 46) + triumph
        pathQ = h0.lerp(h1, form)
        lag = i * 0.533
        fly = cast(29 + lag, 44 + lag, 44 + lag, 64 + lag)
        target = V((0.201 * sin(phi), -2.159 + i * 0.063, 1.218 + 0.136 * sin(2 * phi)))
        pathQ = pathQ.lerp(target, fly)
        pathQ += X * 0.39 * sin(phi * 3 + 0.323) * sin(fly * pi) + Z * 0.18 * sin(
            phi * 2 + 1
        ) * sin(fly * pi)
        pathQ += V((0.089 * sin(p + i), 0, -0.107)) * hurt
        pathQ += V((0.013 * sin(i), -0.207, -0.623)) * drown
        angle = (
            1.287
            - pi / 2
            + 0.389 * sin(2 * p + phi)
            - 1.254 * fly
            - 0.351 * form
            + 0.443 * drown
        )
        orient = (
            Q(Z, angle)
            @ Q(X, 0.133 * sin(3 * p + phi) + 0.316 * sin(fly * pi))
            @ Q(Y, 0.172 * sin(p + phi) + 0.23 * fly)
        )
        key(
            f"Shoal.{i}",
            rootQ.inverted() @ orient,
            rootQ.inverted() @ (pathQ - root - shift) - (home - root),
        )
    for i, home in bubbles.items():
        u = (i / 13 + 2 * t) % 1
        q = center + chestQ @ (
            V((0.021 * sin(i * 3 + 11 * u), -0.192 - 0.093 * u, 1.444 + 0.604 * u))
            - chest
        )
        label = f"Bubble.{i}"
        key(
            label,
            rootQ.inverted(),
            rootQ.inverted() @ (q - root - shift) - (home - root),
        )
        b = rig.pose.bones[label]
        size = 0.001 + sin(pi * u) ** 1.38 * (
            1.116
            + 0.511 * preach
            + 0.561 * move
            + 0.667 * lift
            + 0.963 * strike
            + 0.524 * hurt
            + 0.998 * triumph
            - 0.85 * drown
        )
        b.scale = (size,) * 3
        b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
