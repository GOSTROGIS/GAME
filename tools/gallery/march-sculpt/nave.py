"""Drowned Nave · the processional bay, Dunmire.
blender -t 1 -b -P nave.py -- drowned-nave.glb /tmp/drowned_nave/model.glb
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
assert len(old.data.vertices) == 10517
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Drowned Nave"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "pelvis":
        bones.remove(bone)
F = -Y
rng = random.Random(847)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.017, 1.417))
bones["pelvis"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15

chest = V((0, 0.013, 1.658))
neck = V((0, -0.288, 2.515))
head = V((0, -0.343, 2.694))
halo = V((0, -0.201, 2.737))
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
        V((s * 0.407, -0.032, 2.293)),
        V((s * 0.627, 0.006, 1.926)),
        V((s * 0.668, -0.438, 1.821)),
    )
    arms[s] = a, b, c
    joint("Arm" + k, a, b, "Chest")
    joint("Fore" + k, b, c, "Arm" + k)
    joint("Hand" + k, c, c + F * 0.134, "Fore" + k)
    joint("Fingers" + k, c + F * 0.118, c + F * 0.266, "Hand" + k)
    p = V((s * 0.235, 0.01, 1.417))
    q = V((s * 0.378, -0.397, 0.887)) if s < 0 else V((s * 0.376, -0.66, 1.161))
    r = V((s * 0.469, 0.16, 0.229)) if s < 0 else V((s * 0.661, -0.817, 0.46))
    legs[s] = p, q, r
    joint("Thigh" + k, p, q, "Root")
    joint("Shin" + k, q, r, "Thigh" + k)
    joint("Foot" + k, r, r - Z * 0.226, "Shin" + k)
    chain(
        "Train" + k,
        [
            a,
            a + V((s * 0.242, 0.196, -0.268)),
            V((s * 0.811, 0.574, 1.618)),
            V((s * 0.773, 0.846, 1.457)),
        ],
        "Chest",
    )
    chain(
        "Cuff" + k,
        [
            b,
            b + V((s * 0.178, 0.178, -0.27)),
            V((s * 0.876, 0.228, 1.287)),
            V((s * 0.926, 0.382, 0.963)),
        ],
        "Arm" + k,
    )
chain(
    "Chasuble",
    [
        root + Y * 0.22,
        V((0.04, 0.377, 1.169)),
        V((0.062, 0.457, 0.909)),
        V((0, 0.681, 0.527)),
    ],
    "Root",
)
chain(
    "Stole",
    [
        root + F * 0.241,
        V((0.009, -0.332, 1.148)),
        V((0.046, -0.315, 0.911)),
        V((0.045, -0.237, 0.544)),
    ],
    "Root",
)
shadow = V((0, -0.194, 0.054))
joint("Bay", shadow, shadow + Y * 0.14, "Root")
for i in range(9):
    p = V((rf(-0.087, 0.087), rf(-0.163, 0.114), 1.569 + 0.087 * i))
    joint(f"Rain.{i}", p, p + Z * 0.124, "Chest")
h.sculpt()
master = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/drowned-parish/drowned-nave-v5.png"
)
h.front = feathers = paint("Drowned parish", master)


def tex(x, y):
    return x / 544, 1 - y / 816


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


robe = layer("Nave vestments", 0.623, 0.116)
skin = layer("Marbled skin", 0.372, 0.07)
body = layer("Silt in the joints", 0.446, 0.118)
stitch = layer("Dull gold stole", 0.47, 0.331)
crown = layer("Drowned nimbus", 0.471, 0.427)
bone = layer("Processional arch", 0.438, 0.473)
deep = pbr("Depth", (0.009, 0.013, 0.016))
tin = pbr("Pewter", (0.084, 0.081, 0.073), 0.383, 0.464)
ash = pbr("Calcite", (0.192, 0.179, 0.156), 0.441)
jade = pbr("Verdigris", (0.034, 0.076, 0.069), 0.381, 0.287)
brass = pbr("Faded brass", (0.256, 0.152, 0.066), 0.392, 0.647)
gold = pbr("Gilt thread", (0.499, 0.324, 0.143), 0.327, 0.608)
tarnish = pbr("Black bronze", (0.071, 0.042, 0.022), 0.492, 0.451)
black = pbr("Fissure", (0.008, 0.006, 0.007))
silver = pbr("Runoff", (0.288, 0.374, 0.414), 0.278, 0.647)
fin = pbr("Fin", (0.092, 0.146, 0.177), 0.318, 0.262)
shine = pbr("Dripping rain", (0.546, 0.693, 0.821), 0.135, 0.391)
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
        head + V((1.14 * r * sin(a), offset - 1.14 * d * cos(a), 1.17 * z)),
        face,
        tex(277 + 11 * sin(a), 99 - 38 * t - 4 * cos(a)),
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
    lambda t, v: tex(252 + 4 * cos(v * tau), 156 - 33 * t),
)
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
            tex(364, 315),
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
    oval(palm, X * 0.074, F * 0.102, Z * 0.041, skin, w3, 18, 12, tex(277, 74))
    ring(c, X * 0.046, Z * 0.043, 0.006, w3, brass)
    for i in range(5):
        thumb = i == 0
        x = i - 2.5
        d = (
            X * s * (-0.084 if thumb else x * 0.359)
            + F * (0.421 if thumb else 1)
            + Z * (1 if thumb else -0.462 - 0.164 * x)
        ).normalized()
        start = (
            palm
            + X * s * (-0.057 if thumb else x * 0.033)
            + F * (0.007 if thumb else 0.067)
        )
        w = w3 if thumb else group("Fingers" + k)
        arc([c, palm + X * x * s * 0.021 + Z * 0.033, start], 0.007, w3, tin)
        length = 0.184 - 0.029 * abs(x - 0.011) if not thumb else 0.129
        positions = [
            start,
            start + d * length * 0.471,
            start + d * length * 0.811 + Z * 0.011,
            start + d * length + Z * (-0.028 if not thumb else 0.015),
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
                lambda t, v: tex(273 + 5 * t, 65 + 8 * v),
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

    # Fluted support shafts clad in ashlar with protruding rolls.
    def stanchion(a, b, size, w, steps):
        d = (b - a).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def section(t, v):
            phi = tau * v
            r = size * (
                1
                + 0.09 * cos(phi * 8)
                + 0.16 * cos(t * tau)
                + 0.061 * cos(steps * t * tau)
            )
            return (
                a.lerp(b, t) + (x * sin(phi) - y * cos(phi)) * r,
                w,
                tex(407 + 13 * sin(phi), 448 + 68 * t),
            )

        grid(steps * 5, 40, section, body)
        for i in range(steps + 1):
            tube(lambda v: section(i / steps, v)[0], 0.004, w, tarnish, 36, 5)
        for i in range(8):
            tube(
                lambda t: section(t, i / 8)[0], 0.005, w, brass if i % 2 else tin, 22, 5
            )
        for i in [0.087, 0.919]:
            ring(a.lerp(b, i), x * size * 1.17, y * size * 1.17, 0.012, w, tin)

    stanchion(p, q, 0.116, t1, 5)
    stanchion(q, r, 0.091, t2, 6)
    oval(q, X * 0.144, F * 0.146, Z * 0.149, body, t2, 21, 13, tex(369, 371))
    ring(q + F * 0.117, X * 0.093, Z * 0.097, 0.009, t2, brass)
    bead(q + F * 0.14, 0.021, t2, tin)

    # Octagonal plinth, recessed lancets and stepped molding.
    def foot(t, v):
        z, size = profile(
            [
                (-0.229, 0.001),
                (-0.229, 0.166),
                (-0.196, 0.168),
                (-0.169, 0.162),
                (-0.158, 0.143),
                (-0.091, 0.127),
                (0.013, 0.098),
                (0.05, 0.091),
                (0.061, 0.015),
            ],
            t,
        )
        phi = tau * v
        octagon = cos(pi / 8) / cos(phi % (pi / 4) - pi / 8)
        return (
            r
            + Z * max(-0.229, z)
            + (X * sin(phi) - Y * 1.108 * cos(phi)) * size * octagon,
            t3,
            tex(438 + 21 * sin(phi), 621 - 73 * t),
        )

    grid(26, 40, foot, body)
    for level in [0.168, 0.364, 0.495, 0.784]:
        tube(lambda v: foot(level, v)[0], 0.006, t3, tin if level < 0.48 else brass, 32)
    for i in range(8):
        arc(
            [
                foot(tv, (i + vv) / 8)[0]
                for tv, vv in [
                    (0.419, 0.144),
                    (0.629, 0.174),
                    (0.741, 0.5),
                    (0.629, 0.826),
                    (0.419, 0.856),
                ]
            ],
            0.005,
            t3,
            tarnish,
        )
    for a1, a2, w in [(a, b, w1), (b, c, w2)]:
        d = (a2 - a1).normalized()
        x = d.cross(X).normalized()
        z = d.cross(x)

        def sleeve(t, v):
            angle = tau * v
            r = (
                0.083
                + 0.022 * cos(t * pi)
                + 0.005 * sin(angle * 13 + 7 * t)
                + 0.006 * cos(t * 38 + angle)
            )
            return (
                a1.lerp(a2, t) + (x * sin(angle) - z * cos(angle)) * r,
                w,
                tex(97 + 9 * sin(angle), 273 + 46 * t),
            )

        grid(17, 23, sleeve, robe)
        for t in [0.069, 0.17, 0.477, 0.734, 0.874]:
            tube(lambda v: sleeve(t, v)[0], 0.004, w, brass, 21, 5)
# Continuous arcade through three distinct bays, with a pierced east end.
slate = layer("Dunmire slate", 0.494, 0.188)
for s in sides:

    def pillar(t, y):
        x, z = profile(
            [
                (0.021, 1.303),
                (0.174, 1.388),
                (0.26, 1.655),
                (0.302, 2.024),
                (0.271, 2.273),
                (0.176, 2.417),
                (0.001, 2.563),
            ],
            t,
        )
        return V((s * x, y, z))

    # Bracing returns inside the chapel, attached to lintel and sill.
    for j, y in enumerate([-0.278, 0.013, 0.292]):
        tube(
            lambda t: pillar(t, y),
            0.052,
            torso,
            body,
            36,
            13,
            lambda t, v: tex(172 + 11 * sin(tau * v), 336 - 142 * t),
        )
        for i in range(15):
            t = i / 15
            tube(
                lambda u: pillar(t + 0.063 * u, y),
                lambda u: 0.056 + 0.009 * sin(pi * u),
                torso,
                slate,
                5,
                9,
                lambda t, v: tex(212 + 13 * sin(tau * v), 131 + 14 * t),
            )
        for k in [-1, 1]:
            tube(
                lambda t: pillar(t, y + 0.052 * k),
                0.009,
                torso,
                brass if j == 0 else tin,
                29,
                6,
            )
        for u in [0.199, 0.637, 0.804]:
            bead(pillar(u, y - 0.068), 0.014, torso, gold)
    for i in range(7):
        h0 = 1.551 + i * 0.111
        a = pillar(0.267 + i * 0.066, -0.282)
        b = pillar(0.267 + i * 0.066, 0.282)
        end = 0.114 + 0.039 * sin(i * 0.618)
        tube(
            lambda t: path(
                [
                    a,
                    V((0.28 * s, -0.127, h0 + 0.063)),
                    V((0.307 * s, 0.164, h0 + 0.082)),
                    b,
                ],
                t,
            ),
            0.024,
            torso,
            tarnish,
            18,
            8,
        )
        for sign in sides:

            def rib(t):
                e = a if sign < 0 else b
                return path(
                    [
                        e,
                        V((0.225 * s, sign * 0.302, h0 + 0.01)),
                        V((0.184 * s, sign * 0.309, h0 - 0.026)),
                        V((end * s, sign * 0.324, h0 - 0.022)),
                    ],
                    t,
                )

            tube(
                rib,
                lambda t: 0.026 - 0.019 * t,
                torso,
                bone,
                16,
                9,
                lambda t, v: tex(196 + 8 * sin(tau * v), 197 + 29 * t),
            )
            tube(
                lambda t: rib(t) + Z * (0.024 - 0.018 * t), 0.0029, torso, brass, 13, 4
            )
            bead(rib(1), 0.009, torso, gold)
        if i % 2 == 0:
            stream(rib(0.81), 0.092, torso)

    # Serrated overlapping rows of shingles follow the curved roof pitch.
    def roof(u, v):
        return V(
            (
                s * 0.469 * u,
                0.674 * (v - 0.5),
                2.544 - 0.198 * u - 0.086 * u * u + 0.019 * sin(pi * v),
            )
        )

    grid(
        9,
        23,
        lambda u, v: (roof(u, v), torso, tex(185 + 26 * v, 133 + 19 * u)),
        slate,
        s > 0,
    )
    for i in range(6):
        for j in range(8):
            u0 = i / 6
            v0 = j / 8
            noise = rf(-0.011, 0.011)

            def tile(u, v):
                pos = roof(u0 + u * 0.187, v0 + v * 0.123)
                return (
                    pos + Z * (0.003 + 0.021 * u + noise * u * u + 0.003 * sin(7 * v)),
                    torso,
                    tex(171 + 37 * v, 127 + u * 16),
                )

            grid(3, 4, tile, slate, s > 0)
            tube(lambda t: tile(1, t)[0], 0.0045, torso, tin, 4, 4)
            tube(lambda t: tile(t, 0)[0], 0.0029, torso, deep, 4, 4)
    for v in [0, 1]:
        tube(lambda t: roof(t, v) + Z * 0.014, 0.022, torso, tarnish, 19, 7)
        tube(lambda t: roof(t, v) + Z * 0.034, 0.006, torso, brass, 19, 5)
    tube(lambda t: roof(1, t), 0.032, torso, tin, 24, 8)
    for y in [-0.304, 0.304]:
        arc(
            [
                V((s * 0.47, y, 2.253)),
                V((s * 0.384, y, 2.126)),
                V((s * 0.32, y, 1.745)),
                V((s * 0.251, y, 1.444)),
            ],
            0.027,
            torso,
            tin,
            19,
            7,
        )
    # Tattered curtain hangs between the inner arches and outer buttress.
    for sign in sides:

        def curtain(t, v):
            a = pillar(0.13 + 0.764 * t, 0.285 * sign)
            a.x += s * (0.073 + (0.124 + 0.039 * sin(7 * t)) * v)
            a.z -= 0.193 * v * (1 - t)
            a.y += sign * (0.027 * sin(v * 19 + 7 * t) - 0.027 * sin(t * 7))
            return a, torso, tex(162 + 11 * v, 360 - 156 * t)

        grid(20, 15, curtain, robe)
        for v in [0, 0.27, 0.941]:
            tube(lambda t: curtain(t, v)[0], 0.0043, torso, brass, 22, 4)
# A long rain channel ties the front and back arch keys together.
tube(lambda t: roof(0.001, t), 0.026, torso, brass, 24, 9)
oval(
    root - Z * 0.047, X * 0.316, Y * 0.312, Z * 0.114, robe, hip, 26, 14, tex(250, 438)
)
for s in sides:
    arc(
        [root + X * s * 0.206, root + Y * 0.122 + X * s * 0.268, pillar(0.411, 0.02)],
        0.072,
        hip,
        tin,
    )
    arc(
        [root + X * s * 0.211, root + X * s * 0.267 + F * 0.181, pillar(0.294, -0.286)],
        0.053,
        hip,
        tarnish,
    )
# Rain remains within the vaulted interior.
rain = film("Procession rain", (0.257, 0.491, 0.651), 0.764, 0.336)
for i in range(9):
    w = group(f"Rain.{i}")
    for j in range(8):
        p = V(
            (rf(-0.119, 0.119), rf(-0.237, 0.26), 1.557 + 0.089 * i + rf(-0.045, 0.046))
        )
        oval(p, X * 0.0022, Y * 0.0022, Z * rf(0.016, 0.054), rain, w, 6, 4)
        bead(p - Z * 0.023, 0.0036, w, shine, 6)
# Shadow of the rose window replaces the rectangular tile in the old rig.
umber = film("Bay shade", (0.004, 0.009, 0.012), 0.679, 0.012)
line = film("Bay reflection", (0.104, 0.236, 0.267), 0.724, 0.236)
w = group("Bay")


def trace(v, r=1):
    a = v * tau
    return shadow + r * (X * sin(a) - Y * cos(a)) * (
        0.608 + 0.055 * cos(a * 8) + 0.014 * cos(a * 16)
    )


grid(4, 76, lambda t, v: (trace(v, t), w, (0.5, 0.5)), umber, True)
tube(lambda v: trace(v, 0.997), 0.008, w, line, 88, 5)
for i in range(8):
    a = i * tau / 8
    x = X * cos(a) + Y * sin(a)
    y = Z.cross(x)
    ring(shadow + x * 0.293 + Z * 0.004, x * 0.238, y * 0.098, 0.004, w, line)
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
        length = rf(0.763, 0.995)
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
                        0.608 * s * n + 0.047 * sin(14 * n + j) * n,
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
                tex(165 + 9 * d + 7 * cos(12 * n), 295 + 136 * n),
            )

        m = stitch if label == "Stole" and j in (1, 2) else robe
        grid(31, 7, train, m)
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
for p in h.verts:
    p.z = max(0.0004, p.z)
h.finish("Processional Bay")


def pose(name, t, p, key, beat):
    moving = name == "Move"
    breath = sin(p) * (name == "Idle")
    look = beat("Idle", 0.137, 0.416, 0.632, 0.906)
    stride = moving * sin(p)
    pace = moving * cos(p)

    def at(*frames):
        return beat("Attack", *(i / 94 for i in frames))

    load = at(0, 23, 25, 34)
    gather = at(15, 26, 29, 42)
    launch = at(26, 38, 39, 46)
    flight = max(0, 1 - ((t * 94 - 39) / 6) ** 2) if name == "Attack" else 0
    advance = at(27, 45, 53, 83)
    fall = at(38, 46, 48, 64)
    settle = at(46, 52, 55, 67)
    recoil = at(53, 67, 72, 91)
    flinch = beat("Hit", 0, 0.159, 0.234, 0.581)
    pain = beat("Hit", 0.155, 0.421, 0.474, 1)
    raiseup = beat("Victory", 0, 0.422, 0.576, 0.951)
    solemn = beat("Victory", 0.346, 0.639, 0.709, 0.948)
    sink = beat("Yield", 0, 0.727)
    fold = beat("Yield", 0.364, 0.908)
    sag = beat("Yield", 0.661, 0.958)
    yaw = (
        0.066 * breath
        + 0.11 * look
        - 0.15 * stride
        - 0.253 * load
        - 0.13 * launch
        + 0.213 * advance
        + 0.11 * fall
        + 0.307 * flinch
        - 0.12 * pain
        + 0.13 * raiseup
        - 0.292 * sink
    )
    pitch = (
        0.032 * breath
        + 0.078 * moving
        + 0.184 * load
        + 0.063 * gather
        - 0.154 * launch
        + 0.164 * fall
        + 0.17 * settle
        - 0.161 * recoil
        - 0.211 * flinch
        + 0.212 * pain
        - 0.19 * raiseup
        + 0.155 * solemn
        + 0.267 * sink
        + 0.457 * fold
    )
    roll = (
        0.016 * breath
        - 0.119 * pace
        - 0.139 * load
        + 0.084 * advance
        + 0.083 * fall
        + 0.174 * flinch
        + 0.088 * pain
        + 0.046 * raiseup
        - 0.211 * fold
        - 0.124 * sag
    )
    shift = V(
        (
            -0.026 * breath
            - 0.084 * pace
            - 0.185 * load
            - 0.097 * advance
            + 0.085 * flinch
            + 0.131 * pain
            - 0.124 * raiseup
            - 0.135 * sink,
            0.011 * breath
            - 0.133 * moving
            + 0.094 * load
            - 1.168 * advance
            + 0.106 * flinch
            + 0.058 * pain
            - 0.093 * raiseup
            + 0.113 * sink
            + 0.09 * fold,
            -0.018 * breath
            - 0.068 * moving
            + 0.054 * pace * pace
            - 0.237 * load
            + 0.194 * flight
            - 0.13 * advance
            - 0.104 * fall
            - 0.063 * settle
            - 0.082 * recoil
            - 0.083 * flinch
            - 0.189 * pain
            + 0.039 * raiseup
            - 0.069 * solemn
            - 0.277 * sink
            - 0.212 * fold,
        )
    )
    rootQ = Q(Z, yaw * 0.264) @ Q(X, pitch * 0.148) @ Q(Y, roll * 0.257)
    chestQ = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", rootQ, shift)
    key("Chest", rootQ.inverted() @ chestQ)
    key("Neck", Q(X, -0.296 * pitch + 0.128 * load + 0.06 * fold))
    key(
        "Head",
        Q(Z, 0.19 + 0.305 * look - 0.741 * yaw - 0.293 * advance - 0.27 * raiseup)
        @ Q(
            X,
            0.072
            + 0.083 * breath
            + 0.179 * gather
            - 0.109 * launch
            + 0.216 * fall
            - 0.272 * flinch
            - 0.327 * raiseup
            + 0.213 * solemn
            + 0.39 * sag,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.161 * breath
            + 0.217 * stride
            - 0.379 * gather
            + 0.58 * launch
            + 0.287 * settle
            + 0.23 * flinch
            + 0.971 * raiseup
            - 0.762 * fold,
        ),
    )
    # Sweep the rose window into the next bay. It remains independent
    # of the elevated chest, preserving the projected orientation.
    shadowtravel = at(2, 34, 54, 77)
    target = V((0, -0.194 - 1.846 * shadowtravel, 0.054))
    key(
        "Bay",
        rootQ.inverted() @ Q(Z, 0.34 * shadowtravel),
        rootQ.inverted() @ (target - root - shift) - (shadow - root),
    )
    scale = 0.024 + 0.976 * shadowtravel
    obj = rig.pose.bones["Bay"]
    obj.scale = (scale,) * 3
    obj.keyframe_insert(
        data_path="scale",
        frame=round(
            t
            * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
        ),
    )
    for i in range(9):
        wave = sin(3 * p + i * 1.23)
        key(
            f"Rain.{i}",
            Q(X, -pitch * 0.66),
            V(
                (
                    0.021 * cos(2 * p + 2 * i),
                    0.044 * wave,
                    0.092 * wave - 0.071 * fall + 0.088 * launch + 0.051 * raiseup,
                )
            ),
        )
    for s in sides:
        k = f".{s}"
        a, b, c = legs[s]
        ankle = c.copy()
        rise = 0.231 if s > 0 else 0
        if moving:
            # Constant stance travel. The swing reverses smoothly through
            # toe-off and heel-strike with matching endpoint velocity.
            u = ((t + (0.25 if s > 0 else 0.75)) % 1) * 2
            ankle.y = 0.01 + 0.293 * (
                (1 - 2 * ease(u) + 2 * u * (u - 1) * (2 * u - 1))
                if u < 1
                else (2 * u - 3)
            )
            ankle.x = s * 0.391
            rise = 0.231 * max(0, s * pace) ** 1.371
        elif s > 0:
            target = at(28, 45, 60, 73)
            recovery = at(60, 73, 83, 94)
            ankle.x = c.x * (1 - target) - 0.27 * recovery
            ankle.y = c.y - 1.223 * target + 0.491 * recovery
            rise = (
                0.231 * (1 - at(33, 45, 83, 94))
                + 0.271 * gather
                + 0.345 * flight
                + 0.172 * at(60, 67, 67, 73)
            )
            rise += (
                0.05 * breath
                + 0.067 * look
                + 0.061 * flinch
                - 0.195 * pain
                + 0.211 * raiseup
                - 0.198 * solemn
                - 0.231 * sink
            )
            ankle.y += 0.417 * sink
        else:
            ankle.y -= 0.916 * at(33, 56, 73, 83)
            rise = 0.34 * at(33, 40, 42, 56) + 0.173 * at(73, 78, 78, 83)
        ankle.z = 0.2294 + rise
        origin = root + shift + rootQ @ (a - root)
        top, bottom, offset = solve(
            a, b, c, origin, ankle, F + X * s * (0.264 + 0.323 * sink)
        )
        key("Thigh" + k, rootQ.inverted() @ top, rootQ.inverted() @ offset)
        key("Shin" + k, top.inverted() @ bottom)
        key("Foot" + k, bottom.inverted() @ Q(X, -0.568 * rise))
        key(
            "Arm" + k,
            Q(
                Y,
                -s
                * (
                    0.034 * breath
                    + 0.093 * moving
                    + 0.215 * load
                    + 0.433 * launch
                    + 0.245 * fall
                    + 0.169 * flinch
                    + 0.119 * pain
                    + 0.849 * raiseup
                    + 0.122 * fold
                ),
            )
            @ Q(
                X,
                0.277 * s * stride
                + 0.128 * load
                + 0.471 * launch
                - 0.233 * fall
                - 0.167 * flinch
                - 0.293 * raiseup
                + 0.267 * fold,
            ),
        )
        key(
            "Fore" + k,
            Q(
                X,
                -0.069 * breath
                - 0.154 * stride * s
                - 0.427 * load
                + 0.257 * launch
                + 0.322 * fall
                + 0.34 * flinch
                - 0.218 * pain
                - 0.448 * raiseup
                + 0.324 * solemn
                + 0.319 * sink,
            ),
        )
        key(
            "Hand" + k,
            Q(
                X,
                0.633
                + 0.089 * breath
                + 0.084 * stride
                - 0.242 * load
                + 0.211 * launch
                + 0.318 * fall
                - 0.378 * flinch
                - 0.516 * raiseup
                + 0.163 * fold,
            )
            @ Q(Y, s * (0.171 * breath + 0.173 * advance - 0.316 * raiseup)),
        )
        key(
            "Fingers" + k,
            Q(
                X,
                0.311
                + 0.103 * breath
                + 0.157 * stride
                + 0.425 * load
                - 0.246 * launch
                + 0.216 * fall
                + 0.315 * flinch
                - 0.284 * raiseup
                + 0.343 * solemn
                + 0.461 * fold,
            ),
        )
    for j, (name0, pts) in enumerate(trains.items()):
        for i in range(len(pts) - 1):
            weight = 1 / (1 + 0.574 * i)
            wave = sin(2 * p - 0.729 * i + j * 0.811) - sin(-0.729 * i + j * 0.811)
            drift = (
                0.075 * wave
                + 0.238 * moving
                + 0.052 * load
                + 0.311 * launch
                - 0.249 * fall
                + 0.129 * settle
                - 0.181 * recoil
                + 0.15 * flinch
                - 0.102 * pain
                + 0.217 * raiseup
                + 0.224 * fold
            )
            key(
                f"{name0}.{i}",
                Q(X, drift * weight)
                @ Q(
                    Z,
                    weight
                    * (
                        0.074 * wave
                        + 0.173 * launch
                        - 0.153 * settle
                        + 0.215 * flinch
                        + 0.167 * raiseup
                    ),
                ),
            )


counts = (116, 52, 94, 24, 96, 76)
bake(rig, counts, pose)
