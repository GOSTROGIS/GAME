"""Falsewater Camel of the Mirage Carriers. Blender -- model.glb, 24 fps."""

import bpy, sys, random
from math import sin, cos, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as salt
from harbor_mesh import (
    P,
    grid,
    oval,
    tube,
    bead,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    solve,
    ink,
    ease,
)

front = salt.front = paint(
    "Blue grey",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/mirage_carriers/falsewater-camel-v1.png",
)
front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.684
rig = salt.rig = bpy.data.objects.new(
    "Horizon beasts", bpy.data.armatures.new("Mirage Carriers")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = salt.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 64 * pi / 180)
R = salt.R = turn @ X
F = salt.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(249)


def uv(x, y):
    return x / 840, 1 - y / 644


def tex(x, y, w, h):
    return lambda t, v: uv(x + w * t, y + v * h)


black = material("Matted sable", (0.016, 0.011, 0.009))
rust = material("Dried peat", (0.067, 0.038, 0.021))
flax = material("Cream", (0.361, 0.243, 0.162))
dun = material("Burr", (0.136, 0.082, 0.049))
rat = material("Ash brown", (0.062, 0.051, 0.042))
bone = material("Ghost", (0.54, 0.481, 0.365))


def tuft(a, b, c, w, r, m, patch=(223, 231)):
    # Taper each wet lock around its own spine so it reads edge on too.
    d = (c - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def fiber(t, u):
        v = (a.lerp(b, t)).lerp(b.lerp(c, t), t)
        p = v + (x * cos(tau * u) + y * 0.661 * sin(tau * u)) * r * (
            0.09 + 0.91 * min(1, t * 3)
        ) * (1 - 0.942 * t * t)
        return p, w, uv(patch[0] + u * 9, patch[1] + t * 21)

    grid(3, 4, fiber, m)


def ring(c, u, v, w, r, m, n=26):
    tube(lambda t: c + u * cos(t * tau) + v * sin(t * tau), r, w, m, n, 6)


def coatlock(p, d, w, r, patch, lean):
    tuft(p, p + d * 0.546 + lean, p + d, w, r, front, patch)


body = group("Root")
face = group("Head")
silt = material("Brine", (0.018, 0.089, 0.086))
azure = material("Turquoise", (0.062, 0.276, 0.285))
tide = material("Opaline", (0.236, 0.517, 0.529))
foam = material("Spray", (0.726, 0.886, 0.879))
sun = material("Sun glare", (1, 0.716, 0.368))
ochre = material("Copper", (0.535, 0.291, 0.169))
sand = material("Calcite", (0.413, 0.292, 0.239))
for m in (silt, azure, tide, foam, sun):
    m.roughness = 0.188
    m.metallic = 0.252


def glaze(name, color, alpha):
    mat = material(name, color)
    mat.use_nodes = True
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Alpha"].default_value = alpha
    bs.inputs["Metallic"].default_value = 0.174
    bs.inputs["Roughness"].default_value = 0.294
    mat.surface_render_method = "BLENDED"
    return mat


saltglass = glaze("Mineral glass", (0.253, 0.326, 0.479), 0.324)
flume = glaze("Mirage", (0.053, 0.386, 0.444), 0.659)
black.roughness = 0.246
origin = P(0, 0, 2.012)
neck = P(0, 1.076, 2.133)
skull = P(0, 1.807, 2.898)
chin = skull + P(0, 0.054, -0.104)
basin = P(0, -0.082, 2.394)
lip = basin - R * 0.491
ray = Q(Z, -48 * pi / 180) @ F
cross = Q(Z, -48 * pi / 180) @ R
impact = ray * 2.217 + Z * 0.019
salt.root_at(origin, skull)
joint("Neck", neck, skull, "Root")
joint("Jaw", chin, chin + F * 0.267, "Head")
joint("Pool", basin, basin + Z * 0.111, "Root")
joint("Surface", basin, basin + R * 0.103, "Pool")
well = basin - Z * 0.13
joint("Wave", well, well + Z * 0.139, "Root")
joint("Crown", well, well + Z * 0.281, "Root")
jet = [well - Z * 0.006 * i for i in range(13)]
for i, p in enumerate(jet):
    joint(f"Spill.{i}", p, p - Z * 0.097, "Root")
tail = [
    P(0, -1.109, 2.111),
    P(0, -1.401, 1.851),
    P(-0.097, -1.539, 1.475),
    P(-0.215, -1.698, 1.146),
    P(-0.268, -1.766, 0.873),
]
for j in range(4):
    joint(f"Tail.{j}", tail[j], tail[j + 1], "Root")
for s in sides:
    ear = skull + P(s * 0.122, -0.079, 0.043)
    joint(f"Ear.{s}", ear, ear + R * s * 0.144, "Head")
legs = []
for s in sides:
    for j in range(2):
        if j == 0:
            p = P(0.278 * s, 0.731, 2.057)
            k = P(0.334 * s, 0.61 + s * 0.129, 1.097)
            h = P(0.421 * s, 0.62 + 0.297 * s, 0.282)
        else:
            p = P(0.252 * s, -0.925, 2.089)
            k = P(0.344 * s, -1.119 + s * 0.076, 1.108)
            h = P(0.389 * s, -1.169 + 0.297 * s, 0.302)
        n = f"Leg.{j}.{s}"
        joint(n, p, k, "Root")
        joint(n + ".Lower", k, h, "Root")
        joint(n + ".Foot", h, h + F * 0.167, "Root")
        legs.append((n, p, k, h, j, s))
salt.sculpt()


# The bottom of the basin rides the arch of the back.
def fur(sample, amount, direction, length, radius):
    for i in range(amount):
        t, v = rng.uniform(0.042, 0.965), rng.random()
        p, w, st = sample(t, v)
        d = direction(t, v) * length * rng.uniform(0.4, 1.3)
        coatlock(
            p - d * 0.074,
            d,
            w,
            radius * rng.uniform(0.65, 1.32),
            (840 * st[0], 644 * (1 - st[1]) - 5),
            R * 0.013 * sin(39 * t) + F * 0.019 * sin(44 * v),
        )


def pelt(t, v):
    a = tau * (v - 0.5)
    d, z, x, h = profile(
        [
            (1.089, 2.087, 0.055, 0.123),
            (0.934, 2.077, 0.276, 0.261),
            (0.717, 2.056, 0.424, 0.419),
            (0.443, 2.01, 0.44, 0.365),
            (0.163, 1.942, 0.457, 0.368),
            (-0.189, 1.981, 0.455, 0.336),
            (-0.543, 2.061, 0.383, 0.284),
            (-0.885, 2.092, 0.431, 0.374),
            (-1.135, 2.094, 0.336, 0.289),
            (-1.279, 2.102, 0.097, 0.12),
        ],
        t,
    )
    ripple = (
        1
        + 0.017 * sin(29 * t + 9 * a)
        + 0.015 * sin(67 * t + 4 * a)
        + 0.007 * sin(116 * t - 7 * a)
    )
    p = P(x * sin(a) * ripple, d, z + h * ripple * cos(a))
    return (
        p,
        body,
        uv(
            518 - 321 * t + 12 * sin(a * 2 + t * 7),
            223 - 16 * cos(a) + 13 * sin(7 * t) + 7 * sin(a * 6 + t * 11),
        ),
    )


grid(47, 36, pelt, front)
fur(
    pelt,
    316,
    lambda t, v: P(0.22 * sin(t * 44), -0.33, -0.677 - 0.386 * cos(v * tau)),
    0.153,
    0.019,
)
for i in range(162):
    t = rng.uniform(0.114, 0.516)
    v = rng.choice([0.075, 0.925]) + rng.uniform(-0.079, 0.079)
    p, w, st = pelt(t, v)
    coatlock(
        p,
        P(0.064 * sin(i), -0.018, -rng.uniform(0.154, 0.341)),
        w,
        0.017,
        (373 + 27 * cos(i), 225),
        F * 0.022,
    )


# Flex the entire S curve from breast to poll.
def mane(t, v):
    a = tau * v
    d, z, x, h, bend = profile(
        [
            (0.721, 2.132, 0.27, 0.361, 0.062),
            (1, 2.034, 0.274, 0.298, -0.248),
            (1.251, 1.997, 0.241, 0.246, 0.043),
            (1.489, 2.146, 0.205, 0.234, 0.996),
            (1.573, 2.407, 0.175, 0.205, 1.309),
            (1.631, 2.681, 0.161, 0.18, 1.163),
            (1.739, 2.873, 0.146, 0.152, 0.819),
            (1.904, 2.938, 0.066, 0.067, 0.318),
        ],
        t,
    )
    p = P(x * sin(a), d - h * cos(a) * sin(bend), z + h * cos(a) * cos(bend))
    w = (
        mix("Root", "Neck", ease(t / 0.418))
        if t < 0.418
        else mix("Neck", "Head", ease((t - 0.418) / 0.582))
    )
    return (
        p,
        w,
        uv(
            527 + 156 * sin(t * 1.333) - 19 * cos(a) + 12 * sin(a * 3),
            205 - 154 * t * t + 22 * sin(t * 5) + 6 * sin(11 * a),
        ),
    )


grid(37, 25, mane, front, True)
fur(
    mane,
    342,
    lambda t, v: P(0.17 * sin(v * 31), -0.23 - 0.394 * cos(v * tau), -0.987),
    0.199,
    0.018,
)
for i in range(108):
    p, w, st = mane(rng.uniform(0.252, 0.797), rng.uniform(0.344, 0.667))
    coatlock(
        p,
        P(0.053 * sin(i), 0.049, -rng.uniform(0.185, 0.321)),
        w,
        0.017,
        (658 + 21 * sin(i), 116 + 28 * cos(i)),
        F * 0.031 * sin(i),
    )
for j in range(4):
    w = group(f"Tail.{j}")
    tube(
        lambda t: tail[j].lerp(tail[j + 1], t),
        lambda t: 0.058 - 0.011 * (t + j),
        w,
        front,
        9,
        9,
        tex(174, 192, 31, 41),
    )
    for i in range(11 if j < 2 else 38):
        a = i * 2.39
        p = tail[j] + P(0.051 * sin(a), 0.051 * cos(a), 0)
        coatlock(
            p,
            P(0.114 * sin(a), -0.19 + j * 0.003, -0.474),
            w,
            0.024 if j == 2 else 0.017,
            (650 + i, 119),
            R * 0.057 * cos(a),
        )
# Mineral growth. A textured amber core shows through facets of blue salt.
pool = group("Pool")
surface = group("Surface")
for s in sides:
    centre = P(0, -0.084 + 0.736 * s, 2.297)

    def crystal(t, v):
        a = tau * v
        z, x, y, d = profile(
            [
                (-0.24, 0.303, 0.354, 0.032),
                (-0.023, 0.469, 0.441, 0.039),
                (0.093, 0.462, 0.384, 0.042),
                (0.236, 0.382, 0.316, 0.036),
                (0.426, 0.281, 0.241, 0.064),
                (0.547, 0.182, 0.139, 0.073),
                (0.618, 0.074, 0.083, 0.046),
                (0.652, 0.003, 0.009, 0.018),
            ],
            t,
        )
        facet = (
            1
            + 0.074 * sin(3 * a + 11 * t)
            + 0.075 * sin(7 * a - 7 * t)
            + 0.022 * sin(11 * a + 21 * t)
        )
        p = centre + P(
            x * cos(a) * facet - 0.091 * s * t,
            y * sin(-a) * facet + d * s,
            z * (1.107 if s < 0 else 0.987) + 0.031 * sin(4 * a + 6 * t) * sin(pi * t),
        )
        w = mix("Root", "Pool", 0.443 * ease(1.46 * t))
        return (
            p,
            w,
            uv(
                (259 if s < 0 else 519) + 49 * sin(a) + 8 * sin(4 * a),
                119 - 83 * t + 6 * cos(3 * a),
            ),
        )

    def inside(t, v):
        p, w, st = crystal(t, v)
        return centre + (p - centre) * 0.919, w, st

    for n, m, func, mat in [(11, 17, inside, front), (9, 16, crystal, saltglass)]:
        start = len(salt.faces)
        grid(n, m, func, mat)
        salt.flat.update(range(start, len(salt.faces)))
    for i in range(27):
        v = i / 27 + 0.018 * sin(i * 7)
        p, w, _ = crystal(0.265, v)
        a = tau * v
        u = P(cos(a), -sin(a), 0)
        h = 0.153 + 0.096 * sin(i * 11)
        tip = p + Z * h - u * 0.082
        tube(
            lambda t: p.lerp(tip, t) - Z * 0.071 * (1 - t),
            lambda t: 0.043 * (1 - t**2),
            w,
            front,
            4,
            5,
            tex(239 + 13 * cos(i), 103, 18, 23),
        )
        if i % 3 == 0:
            tuft(
                p,
                p + u * 0.032,
                p + u * 0.047 - Z * (0.129 + 0.047 * cos(i)),
                w,
                0.034,
                sand,
            )
    for i in range(11):
        v = (0.439 + i * 0.017) if s < 0 else (0.412 + i * 0.021)

        def cleave(t):
            return crystal(0.32 + t * 0.412, v + 0.018 * sin(t * 7 + i))[0]

        tube(
            cleave,
            lambda t: 0.004 * sin(t * pi) + 0.001,
            lambda t: crystal(0.32 + t * 0.412, v)[1],
            sand if i % 3 else bone,
            9,
            4,
        )
    # Citrine inclusions are lodged just beneath the outer facets.
    for i in range(16):
        v = i / 16
        p, w, _ = crystal(0.41 + 0.084 * sin(i * 3), v)
        q = centre + (p - centre) * 0.941
        tuft(
            q - Z * 0.034,
            q,
            q + Z * (0.039 + 0.036 * sin(2 * i)),
            w,
            0.023,
            ochre if i % 3 else sun,
        )


# The top of the geode is a shallow trough with a ragged mineral lip.
def edge(t, v):
    a = tau * v
    r, h = profile(
        [
            (0.778, -0.293),
            (1.024, -0.197),
            (1.053, -0.059),
            (1.023, 0.048),
            (0.953, 0.062),
            (0.902, 0.029),
            (0.889, -0.132),
            (0.011, -0.164),
        ],
        t,
    )
    f = 0.013 * sin(21 * a) + 0.007 * sin(36 * a) + 0.014 * sin(13 * a)
    p = basin + P(
        0.518 * (r + f) * cos(a), -0.823 * (r + f) * sin(a), h + f + 0.123 * sin(a) ** 4
    )
    w = mix("Root", "Pool", ease(t / 0.39))
    return p, w, uv(368 + 82 * sin(a), 171 - 21 * t - 12 * sin(4 * a) + 5 * sin(a * 21))


grid(21, 89, edge, front)
for i in range(96):
    v = i / 96 + 0.008 * sin(i * 5)
    p, w, st = edge(0.396, v)
    if abs(cos(tau * v)) > 0.457:
        drop = rng.uniform(0.079, 0.371)
        d = P(0.046 * cos(tau * v), -0.06 * sin(tau * v), 0)
        tuft(
            p,
            p + d - Z * 0.061,
            p + d - Z * drop,
            w,
            0.033,
            front,
            (341 + 42 * sin(i), 153),
        )
        bead(p + Z * 0.024, 0.018 + rng.random() * 0.018, w, sand if i % 2 else bone)


def mirror(t, v):
    a = tau * v
    p = basin + P(
        0.481 * t * cos(a),
        -0.751 * t * sin(a),
        0.007 * sin(28 * t + a * 2) * t + 0.019 * t**3,
    )
    return p, surface, uv(374 + 62 * t * sin(a), 138 + 13 * t * cos(a))


grid(16, 47, mirror, front, True)
oval(basin - Z * 0.047, R * 0.479, -F * 0.736, Z * 0.059, silt, surface, 36, 11)
for k in range(6):
    h = 0.021 + 0.008 * k
    a = 0.21 + k * 0.094
    tube(
        lambda t: basin
        + P(0.446 * a * cos(t * 3 + k), -0.647 * a * sin(t * 3 + k), h * 0.464),
        lambda t: 0.0036 * sin(pi * t) + 0.0002,
        surface,
        tide if k % 3 else azure,
        21,
        4,
    )
for i in range(15):
    p = basin + P(0.225 * sin(i * 0.416), 0.062 * sin(11 * i), 0.024 + 0.002 * cos(i))
    oval(
        p,
        R * 0.009,
        F * (0.024 + 0.028 * rng.random()),
        Z * 0.004,
        sun if i % 4 else foam,
        surface,
        7,
        4,
    )


def muscle(a, b, row, w, patch):
    axis = (b - a).normalized()
    u = axis.cross(F).normalized()
    v = axis.cross(u)

    def span(t, f):
        height, r, forward = profile(row, t)
        rad = r * (1 + 0.042 * sin(t * 31 + f * 17))
        p = (
            a.lerp(b, height)
            + F * forward
            + u * cos(tau * f) * rad
            + v * sin(tau * f) * rad * 1.188
        )
        return (
            p,
            w,
            uv(patch[0] + 12 * cos(tau * f), patch[1] + 55 * t + 4 * sin(f * 21)),
        )

    grid(18, 13, span, front)
    fur(span, 32, lambda t, v: P(0.135 * sin(v * 31), -0.39, -0.88), 0.044, 0.008)


for n, p, k, h, j, s in legs:
    u = group(n)
    calf = group(n + ".Lower")
    shoe = group(n + ".Foot")
    oval(
        p + Z * 0.041,
        R * 0.198,
        -F * 0.219,
        Z * 0.337,
        front,
        u,
        17,
        11,
        uv(493 if not j else 203, 204),
    )
    if not j:
        row = [
            (-0.238, 0.089, 0.031),
            (-0.034, 0.173, 0.022),
            (0.194, 0.163, -0.052),
            (0.355, 0.134, -0.094),
            (0.546, 0.092, -0.079),
            (0.718, 0.069, -0.062),
            (0.931, 0.088, -0.008),
            (1.06, 0.061, 0),
        ]
    else:
        row = [
            (-0.259, 0.064, 0),
            (-0.011, 0.172, 0.016),
            (0.241, 0.158, 0.072),
            (0.432, 0.138, 0.109),
            (0.611, 0.097, 0.052),
            (0.822, 0.075, -0.016),
            (0.969, 0.086, -0.033),
            (1.083, 0.051, -0.012),
        ]
    muscle(p, k, row, u, (477, 217) if not j else (187, 185))
    oval(
        k,
        R * 0.097,
        -F * 0.111,
        Z * 0.114,
        front,
        calf,
        15,
        10,
        uv(427 if not j else 132, 398 if not j else 382),
    )
    muscle(
        k,
        h,
        [
            (-0.079, 0.055, 0),
            (0.015, 0.087, -0.006),
            (0.176, 0.061, -0.019),
            (0.437, 0.046, -0.019),
            (0.739, 0.049, -0.016),
            (0.941, 0.083, -0.01),
            (1.067, 0.071, 0),
        ],
        calf,
        (425, 396) if not j else (126, 361),
    )
    # Callus on the front knee and a salt line following the cannon.
    oval(
        k + F * (0.084 if not j else -0.084),
        R * 0.066,
        F * 0.037,
        Z * 0.078,
        front,
        calf,
        11,
        7,
        uv(426, 405),
    )
    tube(
        lambda t: k.lerp(h, t) + P(0.054 * s, -0.026, 0),
        0.008,
        calf,
        front,
        8,
        4,
        tex(421, 409, 6, 21),
    )
    oval(
        h + Z * 0.019,
        R * 0.081,
        -F * 0.087,
        Z * 0.117,
        front,
        shoe,
        13,
        9,
        uv(396, 546),
    )
    heel = P(h.dot(R), h.dot(F) + 0.036, 0.116)
    tube(
        lambda t: h.lerp(heel, t),
        lambda t: 0.076 + 0.006 * sin(t * 8),
        shoe,
        front,
        7,
        11,
        tex(391, 542, 21, 32),
    )

    # A broad common pad with two nail-bearing toes on each foot.
    def pad(t, v):
        z, r, d = profile(
            [
                (0, 0.748, 0.044),
                (0.017, 0.932, 0.044),
                (0.053, 1, 0.039),
                (0.092, 0.953, 0.033),
                (0.127, 0.712, 0.011),
                (0.164, 0.567, -0.009),
                (0.187, 0.029, -0.017),
            ],
            t,
        )
        return (
            heel + P(0.122 * r * cos(v * tau), d - 0.184 * r * sin(v * tau), z - 0.116),
            shoe,
            uv(405 + 18 * cos(v * tau), 605 - 25 * t),
        )

    grid(12, 18, pad, front)
    sole = heel + P(0, 0.044, -0.116)
    grid(1, 18, lambda t, v: (sole.lerp(pad(0, v)[0], t), shoe, (t, v)), rat)
    for d in sides:
        toe = heel + P(0.065 * d, 0.158, -0.048)
        oval(
            toe,
            R * 0.068,
            -F * 0.106,
            Z * 0.066,
            front,
            shoe,
            14,
            8,
            uv(406 + 12 * d, 593),
        )
        oval(
            toe + F * 0.079,
            R * 0.061,
            -F * 0.039,
            Z * 0.052,
            front,
            shoe,
            12,
            7,
            uv(412 + d * 11, 602),
        )
        tube(
            lambda t: toe
            + P(0.058 * cos(t * pi), 0.077 + 0.014 * sin(t * pi), 0.058 * sin(t * pi)),
            0.005,
            shoe,
            dun,
            12,
            4,
        )
    for i in range(19):
        a = i * 2.39
        p = h + P(0.081 * sin(a), 0.078 * cos(a), 0.042 * rng.random())
        coatlock(
            p,
            P(0.026 * sin(a), 0.025 * cos(a), -0.104),
            shoe,
            0.013,
            (391 + 8 * sin(i), 542),
            F * 0.01,
        )


# A deep bridge, pinched nostrils, two velvet upper lips and hinged jaw.
def head(t, v):
    d, z, x, h = profile(
        [
            (-0.211, -0.016, 0.017, 0.033),
            (-0.124, 0.014, 0.169, 0.132),
            (-0.028, 0.033, 0.192, 0.166),
            (0.076, 0.039, 0.169, 0.153),
            (0.178, 0.036, 0.138, 0.128),
            (0.29, 0.025, 0.129, 0.123),
            (0.368, 0.014, 0.132, 0.111),
            (0.418, -0.012, 0.113, 0.069),
            (0.436, -0.036, 0.056, 0.031),
        ],
        t,
    )
    a = tau * v
    return (
        skull + P(x * sin(a), d, z - h * cos(a)),
        face,
        uv(684 + 91 * t + 4 * sin(a * 3), 47 + 16 * cos(a) + 9 * t),
    )


grid(32, 28, head, front)
fur(head, 106, lambda t, v: P(0.207 * sin(tau * v), -0.593, -0.781), 0.061, 0.007)
jaw = group("Jaw")
oval(
    chin + F * 0.124, R * 0.129, -F * 0.204, Z * 0.078, front, jaw, 21, 12, uv(733, 65)
)
oval(
    chin + P(0, 0.252, -0.009),
    R * 0.117,
    -F * 0.106,
    Z * 0.055,
    front,
    jaw,
    17,
    11,
    uv(763, 62),
)
oval(chin + P(0, 0.223, 0.029), R * 0.119, -F * 0.145, Z * 0.032, black, jaw, 15, 7)
for s in sides:
    d = P(s * 0.832, 0.553, 0.081).normalized()
    x = Z.cross(d).normalized()
    o = skull + P(s * 0.172, 0.066, 0.066)
    oval(o, x * 0.058, Z * 0.044, d * 0.025, black, face, 14, 9)
    oval(o + d * 0.011, x * 0.037, Z * 0.03, d * 0.022, dun, face, 14, 9)
    oval(o + d * 0.027, x * 0.024, Z * 0.016, d * 0.013, ink, face, 12, 7)
    bead(o + d * 0.04 + Z * 0.008 + x * 0.009, 0.0062, face, foam)
    for j in sides:

        def lid(t):
            return (
                o
                + d * (0.005 + 0.021 * sin(t * pi))
                + x * s * (0.059 - 0.119 * t)
                + Z * (j * (0.029 * sin(pi * t)) + 0.017 * (0.5 - t))
            )

        tube(
            lid,
            lambda t: (0.012 + 0.003 * j) * (0.49 + sin(pi * t)),
            face,
            front,
            13,
            7,
            tex(690, 31, 16, 12),
        )
        tube(lambda t: lid(t) - Z * j * 0.009 + d * 0.011, 0.0037, face, rat, 11, 4)
        if j == 1:
            for i in range(11):
                p = lid(i / 12) + d * 0.008
                tuft(
                    p,
                    p + d * 0.026,
                    p + d * 0.038 + Z * 0.014 - x * s * 0.009,
                    face,
                    0.0029,
                    black,
                )
    for i in range(27):
        p = skull + P(s * rng.uniform(0.094, 0.147), rng.uniform(-0.059, 0.069), 0.147)
        coatlock(
            p,
            P(0.039 * s, -0.052, 0.027),
            face,
            0.009,
            (681 + 8 * sin(i), 32),
            Z * 0.009,
        )
    c = skull + P(s * 0.122, -0.079, 0.043)
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = tau * v
        r = 0.077 * sin(t * pi) ** 0.576
        return (
            c
            + P(
                s * (t * 0.156 - r * 0.622 * cos(a)),
                -0.129 * t + 0.052 * sin(a) * sin(pi * t),
                0.125 * t + r * 0.819 * cos(a),
            ),
            w,
            uv(669 - 14 * t, 44 + 6 * cos(a) - 17 * t),
        )

    grid(15, 12, ear, front)
    for i in range(23):
        p = ear(0.121 + rng.uniform(0, 0.63), 0.129 + 0.255 * rng.random())[0]
        coatlock(p, P(s * 0.057, 0.023, 0.039), w, 0.008, (658, 33), F * 0.021)
    lipcentre = skull + P(0.062 * s, 0.371, -0.037)
    oval(lipcentre, x * 0.078, d * 0.066, Z * 0.066, front, face, 17, 11, uv(767, 53))
    nostril = skull + P(s * 0.109, 0.381, 0.047)
    long = P(0.607 * s, -0.779, 0.237).normalized()
    up = d.cross(long).normalized() * s
    oval(nostril, long * 0.047, up * 0.021, d * 0.02, black, face, 14, 7)
    tube(
        lambda t: nostril
        + long * 0.054 * cos(t * tau)
        + up * 0.022 * sin(t * tau)
        + d * 0.009,
        0.009,
        face,
        front,
        16,
        6,
        tex(751, 36, 17, 8),
    )
    tube(
        lambda t: skull
        + P(
            s * 0.124 * sin(t * pi * 0.5),
            0.427 - 0.169 * t,
            -0.084 - 0.017 * t + 0.004 * sin(8 * t),
        ),
        0.005,
        face,
        black,
        11,
        4,
    )
    for i in range(31):
        p = chin + P(
            s * rng.uniform(0.016, 0.09), 0.274 + rng.uniform(-0.061, 0.042), -0.032
        )
        coatlock(
            p,
            P(s * 0.027, -0.012, -0.076 * rng.uniform(0.5, 1.89)),
            jaw,
            0.006,
            (744 + 12 * sin(i), 61),
            F * 0.019,
        )
    for i in range(13):
        p = lipcentre + F * 0.053 + Z * (0.029 * sin(i))
        tuft(p, p + d * 0.044, p + d * 0.066 - Z * 0.044, face, 0.0023, flax)
tube(
    lambda t: skull + P(0, 0.433 - 0.004 * sin(t * pi), 0.013 - 0.099 * t),
    0.005,
    face,
    rat,
    9,
    4,
)
# Stow the mirage inside the basin until the water clears the raised lip.
for j in range(-4, 5):

    def ribbon(t, v):
        i = min(11, int(t * 12))
        a = t * 12 - i
        r = 0.0021 + 0.0006 * cos(17 * t + j)
        u = (j * 0.0041 + 0.0025 * sin(t * 13 + j)) * (0.878 + 0.194 * sin(t * 9))
        p = (
            jet[i].lerp(jet[i + 1], a)
            + cross * (u + r * cos(tau * v))
            + ray * (r * 0.696 * sin(tau * v) + 0.004 * sin(t * 14 + j))
        )
        return p, mix(f"Spill.{i}", f"Spill.{i+1}", a), (t, v)

    grid(36, 6, ribbon, flume if j % 3 else azure)
    for i in range(7):
        t = rng.uniform(0.026, 0.979)
        p, w, _ = ribbon(t, 0.11)
        bead(p + cross * 0.003 * sin(j), 0.0009, w, foam if i % 3 else sun)
for k in range(3):
    r = 0.031 - 0.007 * k
    ring(
        well + Z * 0.0002 * k,
        R * r,
        F * r,
        group("Wave"),
        0.00076,
        tide if k else foam,
        39,
    )
oval(well, R * 0.031, -F * 0.031, Z * 0.00036, flume, group("Wave"), 36, 7)
for i in range(27):
    a = i * 2.39
    d = R * cos(a) + F * sin(a)
    w = group("Crown")
    h = rng.uniform(0.009, 0.024)

    def crest(t):
        return well + d * (0.004 + t * 0.023) + Z * (0.0013 + h * sin(t * 2.437))

    tube(crest, lambda t: 0.0026 * (1 - 0.91 * t), w, tide if i % 3 else foam, 7, 4)
    bead(crest(1) + Z * 0.003, 0.0013, w, sun if i % 4 == 0 else foam)
salt.finish("Falsewater Camel")
counts = dict(Idle=116, Move=48, Attack=90, Hit=24, Victory=92, Yield=78)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])
    calm = name == "Idle"
    step = name == "Move"
    look = beat("Idle", 0.171, 0.398, 0.43, 0.769)
    sniff = beat("Idle", 0.021, 0.151, 0.266, 0.416)
    draw = beat("Attack", 0.018, 0.221, 0.269, 0.516)
    list_to_port = beat("Attack", 0.207, 0.444, 0.619, 0.787)
    crest = beat("Attack", 0.331, 0.51, 0.585, 0.698)
    recover = beat("Attack", 0.644, 0.836, 0.852, 0.998)
    flinch = beat("Hit", 0, 0.168, 0.239, 0.653)
    check = beat("Hit", 0.233, 0.59, 0.647, 1)
    high = beat("Victory", 0.059, 0.326, 0.459, 0.751)
    grunt = beat("Victory", 0.549, 0.69, 0.717, 0.947)
    sit = beat("Yield", 0.038, 0.523)
    fold = beat("Yield", 0.457, 0.937)
    # A camel paces on the two ipsilateral legs. Transfer weight to the
    # opposite pair before lifting either pad on the near side.
    roll = (
        0.043 * step * sin(phase + 0.219)
        - 0.056 * draw
        + 0.244 * list_to_port
        - 0.078 * recover
        - 0.126 * flinch
        + 0.048 * check
        + 0.081 * high * sin(phase * 2)
        - 0.106 * fold
    )
    angle = Q(F, roll) @ Q(
        R, 0.087 * flinch - 0.049 * high + 0.168 * sit - 0.195 * fold
    )
    shift = P(
        0.062 * step * sin(phase + 0.219)
        + 0.059 * draw
        - 0.163 * list_to_port
        + 0.074 * recover
        + 0.113 * flinch
        - 0.048 * check
        + 0.189 * fold,
        -0.016 * step * cos(phase * 2)
        - 0.115 * draw
        + 0.091 * crest
        - 0.136 * flinch
        + 0.092 * grunt
        - 0.165 * sit,
        -0.036
        - 0.036 * step * cos(phase * 2)
        - 0.052 * draw
        - 0.082 * list_to_port
        - 0.044 * flinch
        - 0.074 * grunt
        - 0.538 * sit
        - 0.301 * fold,
    )
    key("Root", angle, shift)
    tilt = Q(
        F,
        0.017 * calm * sin(phase)
        + 0.022 * step * sin(phase)
        - 0.031 * draw
        + 0.183 * list_to_port
        + 0.055 * crest
        - 0.098 * recover
        - 0.091 * flinch
        + 0.042 * check
        + 0.056 * high * sin(phase * 2)
        - 0.089 * fold,
    )
    key("Pool", tilt)
    level = (
        0.012 * calm * sin(phase * 2)
        + 0.014 * step * cos(phase * 2)
        - 0.032 * draw
        + 0.077 * crest
        - 0.013 * recover
        + 0.017 * flinch
        - 0.022 * check
        + 0.016 * high * sin(phase * 3)
        - 0.055 * fold
    )
    key(
        "Surface",
        Q(F, -0.295 * roll + 0.08 * draw - 0.018 * list_to_port + 0.059 * recover),
        Z * level,
    )
    # Swing the S curve into the dry flank while keeping the eyes on the spill.
    pitch = (
        0.073 * calm * sin(phase)
        + 0.068 * step * sin(phase * 2)
        - 0.084 * sniff
        - 0.205 * draw
        + 0.318 * list_to_port
        - 0.093 * recover
        - 0.147 * flinch
        + 0.151 * check
        - 0.289 * high
        + 0.281 * grunt
        + 0.643 * fold
    )
    yaw = (
        -0.267 * look
        + 0.097 * step * sin(phase)
        + 0.246 * draw
        - 0.513 * list_to_port
        + 0.145 * recover
        + 0.43 * flinch
        - 0.241 * check
        + 0.194 * high * sin(phase * 2)
        + 0.512 * fold
    )
    arc = Q(Z, yaw * 0.576) @ Q(R, pitch * 0.779) @ Q(F, -0.48 * roll)
    head = Q(Z, yaw) @ Q(R, pitch) @ Q(F, -0.349 * roll + 0.041 * calm * sin(phase * 3))
    key("Neck", arc)
    key("Head", head, neck + arc @ (skull - neck) - skull)
    key(
        "Jaw",
        Q(
            R,
            0.098 * calm * sin(phase * 3) ** 2
            + 0.073 * step * sin(phase * 2) ** 2
            + 0.176 * look
            + 0.339 * crest
            + 0.273 * flinch
            + 0.456 * high
            + 0.278 * grunt
            + 0.183 * fold,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.169 * calm * sin(phase * 3 + s)
                    + 0.223 * step * cos(phase * 2 + s)
                    - 0.47 * flinch
                    + 0.419 * high
                    - 0.39 * fold
                ),
            )
            @ Q(Z, -s * (0.496 * draw + 0.231 * crest)),
        )

    # The stream accelerates over the edge. Its tail pulls free later.
    def scale(n, r):
        b = rig.pose.bones[n]
        b.scale = (r,) * 3
        b.keyframe_insert("scale", frame=f)

    def world(n, p, v, r):
        scale(n, r)
        key(n, angle.inverted(), origin + angle.inverted() @ (v - origin - shift) - p)

    start = origin + angle @ (basin - origin + tilt @ (lip - basin + Z * 0.057)) + shift
    end = impact.copy()
    if name == "Attack":
        headway = max(0, min(1, (f - 37) / 20))
        drain = max(0, min(1, (f - 55) / 16))
    else:
        headway = drain = 0
    for i, p in enumerate(jet):
        u = drain + (headway - drain) * i / 12
        # Preserve a high arc clear of the shoulder and wet-side knee.
        point = (
            start.lerp(end, u)
            + Z * ((start.z - end.z + 0.376) * u * (1 - u))
            + cross * 0.047 * sin(pi * u) * sin(22 * t + u * 5)
        )
        size = 0.0001 + beat("Attack", 0.397, 0.476, 0.716, 0.796) * (
            8.194 + 0.994 * sin(42 * t - i * 0.77) + u * 1.413
        )
        if size < 0.001:
            point = origin + angle @ (p - origin) + shift
        world(f"Spill.{i}", p, point, size)
    if name != "Attack" or f < 54 or f > 81:
        end = origin + angle @ (well - origin) + shift
    world(
        "Wave", well, end, 0.0001 + 21.21 * beat("Attack", 0.619, 0.757, 0.796, 0.884)
    )
    world(
        "Crown", well, end, 0.0001 + 19.41 * beat("Attack", 0.622, 0.676, 0.699, 0.786)
    )
    for n, p, k, h, j, s in legs:
        goal = h.copy()
        if step:
            u = (t + 0.5 * (s > 0) + 0.129 * j) % 1
            fly = max(0, (u - 0.579) / 0.421)
            goal += P(
                0.041 * s * sin(pi * fly),
                0.268 - 0.536 * min(1, u / 0.579) + 0.536 * ease(fly),
                0.234 * sin(pi * fly) ** 2,
            )
        if j == 1:
            goal -= F * 0.196 * fold
        else:
            goal += F * 0.373 * sit
            if s == 1:
                paw = beat("Victory", 0.064, 0.216, 0.264, 0.371) + beat(
                    "Victory", 0.529, 0.673, 0.72, 0.834
                )
                goal += P(0.066, 0.294, 0.303) * paw
        foot = origin + angle.inverted() @ (goal - origin - shift)
        a, b, extra = solve(p, k, h, p, foot, (1 - j * 2) * F + s * 0.137 * R)
        key(n, a, extra)
        key(n + ".Lower", b, p + extra + a @ (k - p) - k)
        key(n + ".Foot", angle.inverted(), foot - h)
    offset = V()
    for i in range(4):
        q = Q(
            F,
            0.458 * sin(phase * 2 - i * 0.677) * calm
            + 0.243 * sin(phase * 2 - i * 0.43) * step
            - 0.267 * draw
            + 0.416 * list_to_port
            - 0.352 * flinch
            + 0.238 * high * sin(phase * 4 - i * 0.49),
        ) @ Q(
            R,
            0.323 * high
            + 0.931 * fold
            + 0.178 * crest
            + 0.241 * flinch
            + 0.106 * cos(i * 1.73),
        )
        key(f"Tail.{i}", q, offset)
        offset += q @ (tail[i + 1] - tail[i]) - (tail[i + 1] - tail[i])


bake(rig, tuple(counts.values()), pose)
