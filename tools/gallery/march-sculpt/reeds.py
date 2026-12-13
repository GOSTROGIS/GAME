"""Mother of Reeds, Marsh Knots. Blender -- model.glb, 24 fps."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mere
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
    umber,
    bronze,
    gold,
    iron,
    ease,
)

painted = mere.front = paint(
    "Dunmire",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/reed-coven/mother-of-reeds-v3.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = mere.rig = bpy.data.objects.new(
    "Marsh Knots", bpy.data.armatures.new("The reed coven")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mere.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -18 * pi / 180)
R = mere.R = turn @ X
F = mere.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(414)


def uv(x, y):
    return x / 852, 1 - y / 1278


def woven(u, v):
    return uv(393 + 35 * v, 103 + 91 * u)


def straw(u, v):
    return uv(400 + 38 * v, 818 + 156 * u)


flax = material("Dry tips", (0.353, 0.234, 0.109))
bark = material("Peat", (0.087, 0.055, 0.027))
vine = material("Willow", (0.034, 0.024, 0.011))
dusk = material("Cord", (0.013, 0.011, 0.013))
husk = material("Cane", (0.209, 0.119, 0.047))
tin = material("Dented gold", (0.384, 0.226, 0.077))
lead = material("Pale bell", (0.313, 0.269, 0.173))
for m in (tin, lead, husk):
    m.metallic = 0.628
    m.roughness = 0.441
mist = material("Marsh light", (0.209, 0.467, 0.242))
mist.use_nodes = True
bs = mist.node_tree.nodes.get("Principled BSDF")
bs.inputs["Emission Color"].default_value = (0.34, 0.707, 0.469, 1)
bs.inputs["Emission Strength"].default_value = 1.096
silt = material("Shadow", (0.012, 0.038, 0.031))
silt.use_nodes = True
silt.surface_render_method = "BLENDED"
bs = silt.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.012, 0.021, 0.013, 1)
bs.inputs["Alpha"].default_value = 0.64


def ring(c, x, y, r, w, m=bronze, n=14, k=4):
    tube(lambda t: c + x * cos(tau * t) + y * sin(tau * t), r, w, m, n, k)


def binding(c, d, r, w, n=3):
    d = d.normalized()
    x = d.orthogonal().normalized()
    y = x.cross(d)
    tube(
        lambda t: c
        + (x * cos(n * t * tau) + y * sin(n * t * tau)) * (r + 0.003 * sin(t * 41))
        + d * ((t - 0.5) * n * 0.016),
        0.008,
        w,
        tin,
        n * 10,
        4,
    )
    bead(c + x * (r + 0.004), 0.012, w, husk)


def leaf(a, b, c, r, w, m=painted, n=7):
    def strand(t, u):
        p = a.lerp(b, t).lerp(b.lerp(c, t), t)
        d = (b.lerp(c, t) - a.lerp(b, t)).normalized()
        side = d.cross(R if abs(d.dot(R)) < 0.9 else F).normalized()
        return (
            p
            + r
            * (1.013 - t * t)
            * (side * cos(u * tau) + d.cross(side) * 0.493 * sin(u * tau)),
            w(t) if callable(w) else w,
            woven(t, u),
        )

    grid(n, 4, strand, m)


def bell(p, h, w):
    ring(p, R * (h * 0.128), Z * (h * 0.176), 0.004, w, lead, 8)
    c = p - Z * (h * 0.562)
    oval(
        c,
        R * (h * 0.226),
        -F * (h * 0.247),
        Z * (h * 0.427),
        painted,
        w,
        9,
        6,
        uv(111, 691),
    )
    ring(c, R * (h * 0.235), F * (h * 0.249), 0.0037, w, tin, 11)
    tube(
        lambda t: c - Z * h * (0.422 + 0.346 * t),
        lambda t: 0.007 * (1 - 0.73 * t),
        w,
        tin,
        5,
        4,
    )


hip = P(0, 0.013, 1.406)
chest = P(0, -0.036, 2.057)
neck = P(0, -0.056, 2.203)
mere.root_at(hip, neck)


def bone(n, p, parent="Root"):
    joint(n, p, p + Z * 0.071, parent)


bone("Pelvis", hip)
bone("Chest", chest)
bells = P(0, 0.178, 2.657)
bone("Chimes", bells, "Head")
stick = P(-0.518, 0.472, 0.021)
grip = P(-0.631, 0.569, 1.584)
crown = P(-0.777, 0.636, 2.594)
pendant = P(-0.798, 0.669, 2.552)
mask = P(-0.805, 0.673, 1.983)
bone("Crook", stick)
bone("Living mask", pendant, "Crook")
hands = {}
for s in sides:
    a = chest + P(0.283 * s, 0.018, 0.071)
    k = chest + P(0.431 * s, -0.041, -0.239)
    h = grip if s < 0 else P(0.773, 0.151, 1.426)
    hands[s] = a, k, h
    bone(f"Arm.{s}", a)
    bone(f"Sleeve.{s}", k)
    bone(f"Hand.{s}", h, "Crook" if s < 0 else "Root")
    for i in range(5):
        bone(f"Tip.{s}.{i}", h + P(0.059 * s, 0.079, 0.083 - 0.039 * i), f"Hand.{s}")
for j in range(8):
    a = j * tau / 8 + 0.18
    p = P(0.531 * sin(a), 0.443 * cos(a), 0.017)
    bone(f"Hem.{j}", p)
loops = [
    [
        (-0.209, -0.091, 1.632),
        (-0.594, -0.36, 1.88),
        (-0.66, -0.454, 2.173),
        (-0.983, -0.361, 2.348),
        (-1.044, -0.138, 2.251),
    ],
    [
        (0.187, -0.061, 2.132),
        (0.465, -0.34, 2.37),
        (0.744, -0.386, 2.16),
        (0.5, -0.412, 1.771),
        (0.528, -0.48, 1.39),
        (0.926, -0.252, 1.098),
    ],
    [
        (0.127, -0.131, 1.416),
        (0.481, -0.562, 1.084),
        (0.402, -0.738, 0.767),
        (0.687, -0.681, 0.402),
        (0.465, -0.539, 0.101),
    ],
    [
        (-0.153, 0.028, 1.346),
        (-0.392, -0.467, 1.061),
        (-0.727, -0.501, 0.751),
        (-0.491, -0.608, 0.443),
        (-0.746, -0.311, 0.146),
    ],
]
loops = [[P(*p) for p in line] for line in loops]
for j, line in enumerate(loops):
    for i, p in enumerate(line):
        bone(f"Twine.{j}.{i}", p)
target = P(0, 2.11, 0.015)
seed = P(0, 0, 0.038)
ratio = 0.045
bone("Shadow", seed)
segments = 12


def point(j, u):
    a = j * pi + tau * 1.482 * u
    r = 0.842 - 0.694 * u
    return target + P(
        r * cos(a), r * sin(a), 0.042 + 0.824 * u + 0.117 * sin(11 * u) ** 2
    )


for j in range(2):
    for i in range(segments + 1):
        bone(f"Knot.{j}.{i}", seed + ratio * (point(j, i / segments) - target))
mere.sculpt()
body = group("Pelvis")
upper = group("Chest")
hood = group("Head")
# A hollow arch. Each cane runs over the crown and bends down into a hooked lip.
arch = [
    (-0.054, 2.082, 0.23, 0.172),
    (-0.126, 2.301, 0.204, 0.125),
    (-0.093, 2.499, 0.193, 0.097),
    (0.029, 2.668, 0.184, 0.085),
    (0.197, 2.751, 0.153, 0.077),
    (0.346, 2.662, 0.103, 0.058),
    (0.439, 2.467, 0.051, 0.039),
    (0.476, 2.304, 0.012, 0.011),
]


def rim(t, a, f=1):
    d, z, x, r = profile(arch, t)
    y1, z1, *_ = profile(arch, min(1, t + 0.001))
    y0, z0, *_ = profile(arch, max(t - 0.001, 0))
    v = P(0, z0 - z1, y1 - y0).normalized()
    return P(x * sin(a) * f, d, z) + v * r * cos(a) * f


grid(32, 22, lambda t, v: (rim(t, v * tau, 0.92), hood, woven(t, v)), bark, True)
for i in range(34):
    a = tau * i / 34
    h = rng.uniform(0.791, 1.016)
    tube(
        lambda t: rim(
            min(1, t * h), a + 0.072 * sin(17 * t + i), 1.0 + 0.06 * sin(9 * t + i)
        ),
        lambda t: 0.017 * (1 - 0.824 * t**2),
        hood,
        rng.choice([painted, painted, husk, bark, vine]),
        21,
        5,
        woven,
    )
for i in range(47):
    u = rng.uniform(0.196, 0.744)
    a = tau * rng.random()
    p = rim(u, a)
    leaf(
        p,
        rim(u + 0.124, a, 1.134),
        rim(u + 0.211, a) + P(0.034 * sin(i), 0.036, -0.04),
        0.015,
        hood,
        flax if i % 7 == 0 else painted,
    )
for s in sides:
    for i in range(13):
        a = s * (0.711 + 0.117 * i)
        p = rim(0.48, a)
        leaf(
            p,
            rim(0.26, a, 1.26),
            P(
                s * rng.uniform(0.168, 0.318),
                -0.21 - rng.random() * 0.131,
                2.104 + rng.random() * 0.281,
            ),
            0.016,
            hood,
        )
# Deep, empty mask socket. Chimes hang from the small seed inside.
w = group("Chimes")
oval(bells - Z * 0.076, R * 0.094, -F * 0.067, Z * 0.107, ink, w, 18, 11)
ring(bells - Z * 0.076 + F * 0.021, R * 0.085, Z * 0.109, 0.009, w, husk, 22)
for j in range(3):
    d = (j - 1) * 0.068
    c = bells + P(d, 0, -0.114)
    length = 0.092 + 0.061 * (j == 1)
    tube(lambda t: c - Z * length * t, 0.004, w, tin, 5, 4)
    bell(c - Z * length, 0.104 if j == 1 else 0.076, w)
    bead(c + Z * 0.018, 0.008, w, lead)


# Woven hourglass bodice with a corded rim, overlapping V panels and back lacing.
def form(t, a):
    z, x, d, r = profile(
        [
            (1.304, 0.248, 0.034, 0.204),
            (1.556, 0.186, 0.023, 0.154),
            (1.76, 0.141, -0.002, 0.139),
            (1.991, 0.227, -0.03, 0.182),
            (2.142, 0.304, -0.033, 0.204),
            (2.226, 0.111, -0.052, 0.146),
        ],
        t,
    )
    return P(x * sin(a), d + r * cos(a), z)


def bodice(t):
    return mix("Pelvis", "Chest", ease(t))


grid(17, 22, lambda t, v: (form(t, tau * v), bodice(t), straw(t, v)), painted)
for i in range(37):
    a = tau * i / 37
    tube(
        lambda t: form(t, a + 0.091 * sin(t * 5 + i)) + 0.016 * P(sin(a), cos(a), 0),
        lambda t: 0.015 + 0.003 * sin(t * 17 + i),
        bodice,
        painted,
        14,
        5,
        woven,
    )
for u in [0.129, 0.83]:
    for j in range(3):

        def collar(t):
            a = tau * t
            return form(u, a) + P(
                0.024 * sin(a), 0.024 * cos(a), 0.013 * j - 0.131 * max(cos(a), 0) ** 4
            )

        tube(collar, 0.0095, bodice(u), tin if j == 1 else bark, 32, 4)
for s in sides:
    for j in range(7):
        z = 1.453 + 0.088 * j
        p = P(0.084 * s, -0.16, z)
        q = P(-0.084 * s, -0.16, z + 0.079)
        tube(
            lambda t: p.lerp(q, t) - F * 0.037 * sin(pi * t),
            0.006,
            lambda t: bodice(0.213 + 0.087 * (j + t)),
            gold,
            7,
            4,
        )
        bead(p, 0.011, bodice(0.209 + 0.087 * j), tin)
# Anchored hem and separated trailing roots. Each sector has its own step.
for j in range(8):
    a = j * tau / 8 + 0.18
    n = f"Hem.{j}"

    def weight(t):
        return mix("Pelvis", n, ease(t * 1.459 - 0.134))

    for i in range(10):
        b = a + (i - 4.5) * 0.072
        reach = rng.uniform(0.824, 1.157)
        h = 0.017 if i in (0, 4, 8) else rng.uniform(0.049, 0.372)
        k = 0.021 * sin(i + 29 * j)
        line = [
            form(0.148, b),
            P(0.327 * sin(b), 0.244 * cos(b), 1.23),
            P(0.348 * sin(b) + k, 0.297 * cos(b), 0.882),
            P(0.449 * sin(b), 0.316 * cos(b) - 0.045, 0.439),
            P(0.614 * sin(b) * reach, 0.541 * cos(b) * reach - 0.062, h),
        ]
        if i == 4:
            line[-1] = P(0.574 * sin(a), 0.504 * cos(a) - 0.064, 0.018)
        tube(
            lambda t: path(line, t),
            lambda t: 0.027 * (1 - 0.612 * t + 0.081 * sin(17 * t + i)),
            weight,
            rng.choice([painted, painted, bark, umber]),
            15,
            5,
            straw,
        )
        p = path(line, 0.259)
        leaf(
            p,
            path(line, 0.543) + P(k, k, 0.117),
            path(line, 0.713) + P(0.052 * sin(b), 0.041 * cos(b), 0.017),
            0.02,
            lambda t: weight(0.26 + 0.451 * t),
        )
        if i == 4:
            for t in [0.278, 0.533]:
                binding(
                    path(line, t),
                    path(line, t + 0.074) - path(line, t),
                    0.061,
                    weight(t),
                    2,
                )
            if j in (1, 3, 6, 7):
                bell(
                    path(line, 0.412) + P(0.051 * sin(a), 0.052 * cos(a), 0.052),
                    0.135,
                    weight(0.411),
                )
    # Slightly bent runners meet the floor on their lower surface.
    p = P(0.574 * sin(a), 0.504 * cos(a) - 0.064, 0.018)
    oval(p, R * 0.021, F * 0.023, Z * 0.018, bark, group(n), 7, 4)
# Rear root loops remain visible between the split reed panels.
for j, line in enumerate(loops):

    def vineweight(t):
        u = t * (len(line) - 1)
        i = min(int(u), len(line) - 2)
        return mix(f"Twine.{j}.{i}", f"Twine.{j}.{i+1}", u - i)

    tube(
        lambda t: path(line, t),
        lambda t: 0.031 * (1 - 0.942 * t**7),
        vineweight,
        dusk,
        34,
        7,
    )
    for a in range(2):
        tube(
            lambda t: path(line, t)
            + P(0.024 * sin(t * 42 + pi * a), 0.024 * cos(t * 42 + pi * a), 0),
            lambda t: 0.01 * (1 - 0.966 * t**5),
            vineweight,
            vine,
            42,
            4,
        )
    t = 0.642 + 0.041 * j
    binding(
        path(line, t), path(line, t + 0.03) - path(line, t), 0.038, vineweight(t), 4
    )
    if j < 2:
        for i in range(4):
            p = path(line, 0.841)
            leaf(
                p,
                p - F * 0.066,
                P(
                    p.dot(R) + 0.067 * sin(i * 6),
                    p.dot(F) + 0.061 * cos(i),
                    p.z - 0.162 - 0.113 * i,
                ),
                0.014,
                vineweight(0.841),
            )
# Broken upright sheaves break the contour between belt and train.
for i in range(31):
    a = tau * (i + 0.154) / 31
    l = 0.436 + 0.262 * sin(i * 12.46)
    x = P(sin(a), cos(a), 0)
    p = form(0.182, a) + x * 0.022
    q = p - Z * l + x * (0.196 + l * 0.243) + P(0.116 * sin(i * 4), 0.039 * cos(i), 0)
    j = int(round((a - 0.18) * 8 / tau)) % 8
    leaf(
        p,
        p.lerp(q, 0.54) + x * 0.108,
        q,
        0.032,
        lambda t: mix("Pelvis", f"Hem.{j}", ease(t * l)),
        painted,
    )
    tube(
        lambda t: p.lerp(q, t) + x * (0.051 * sin(pi * t)),
        lambda t: 0.009 * (1 - 0.811 * t),
        lambda t: mix("Pelvis", f"Hem.{j}", ease(t * l)),
        husk if i % 2 else vine,
        9,
        4,
    )
# Bundles are bound above and below each joint. Free ends remain uneven.
for s in sides:
    a, k, h = hands[s]
    for p, q, w in [(a, k, group(f"Arm.{s}")), (k, h, group(f"Sleeve.{s}"))]:
        d = (q - p).normalized()
        x = d.orthogonal().normalized()
        y = x.cross(d)
        tube(
            lambda t: p.lerp(q, t), lambda t: 0.059 - 0.027 * t, w, painted, 9, 9, woven
        )
        for j in range(11):
            b = tau * j / 11
            normal = x * cos(b) + y * sin(b)
            tube(
                lambda t: p.lerp(q, t)
                + normal * (0.063 - 0.031 * t + 0.006 * sin(t * 11 + j)),
                0.011,
                w,
                painted if j % 3 else husk,
                8,
                4,
                woven,
            )
        for t in (0.17, 0.84):
            binding(p.lerp(q, t), d, 0.072 - 0.031 * t, w, 2)
        oval(p, R * 0.069, -F * 0.057, Z * 0.062, bark, w, 9, 6)
    for i in range(19):
        p = a + P(s * 0.086 * sin(i), 0.108 * cos(i), 0.044)
        c = p + P(
            s * (0.042 + 0.021 * sin(3 * i)), -0.046, 0.125 - rng.uniform(0.209, 0.37)
        )
        leaf(p - P(s * 0.186, 0, 0.05), p + Z * 0.135, c, 0.028, upper)
    palm = group(f"Hand.{s}")
    oval(h, R * 0.073, F * 0.062, Z * 0.089, painted, palm, 13, 8, uv(721, 664))
    for i in range(5):
        phalanx = group(f"Tip.{s}.{i}")
        if s < 0:
            d = 0.073 - i * 0.036
            line = [
                h + P(0.017, 0, d),
                h + P(0.018, 0.057, d),
                h + P(-0.051, 0.064, d - 0.004),
                h + P(-0.08, 0.013, d - 0.016),
                h + P(-0.061, -0.038, d - 0.031),
            ]
            if i == 4:
                line = [
                    h,
                    h + P(0.064, 0.036, -0.018),
                    h + P(0.038, 0.079, -0.073),
                    h + P(0.01, 0.083, -0.079),
                    h + P(-0.02, 0.079, -0.072),
                ]
        else:
            j = i - 2
            line = [
                h + P(0.024, 0.037, 0.064 - 0.029 * i),
                h + P(0.088 + 0.03 * j, 0.068, -0.05 - 0.032 * i),
                h + P(0.126 + 0.06 * j, 0.113, -0.192 - 0.023 * i),
                h + P(0.116 + 0.064 * j, 0.164, -0.292 - 0.032 * i),
                h + P(0.057 + 0.07 * j, 0.221, -0.323 - 0.039 * i),
            ]
            if i == 0:
                line = [
                    h,
                    h + P(-0.03, 0.053, -0.068),
                    h + P(-0.10, 0.124, -0.126),
                    h + P(-0.144, 0.136, -0.191),
                    h + P(-0.132, 0.164, -0.267),
                ]
        tube(
            lambda t: path(line, t),
            lambda t: 0.017 * (1.046 - t**3),
            lambda t: mix(f"Hand.{s}", f"Tip.{s}.{i}", ease(3 * t)),
            painted,
            15,
            6,
            woven,
        )
        for c in line[1:4]:
            bead(c, 0.018 if s > 0 else 0.016, phalanx, tin)
# Crooked reed staff. The suspended object is the coven's living mask.
w = group("Crook")
rod = [stick, P(-0.563, 0.478, 0.721), grip, P(-0.681, 0.57, 2.198), crown]
oval(stick, R * 0.021, F * 0.021, Z * 0.021, iron, w, 11, 6)
tube(lambda t: path(rod, t), lambda t: 0.031 + 0.013 * t, w, vine, 22, 8)
for i in range(9):
    a = tau * i / 9
    tube(
        lambda t: path(rod, t)
        + P(0.031 * cos(a + t * 3), 0.031 * sin(a + t * 3), 0.003),
        0.011,
        w,
        painted,
        18,
        5,
        woven,
    )
for t in [0.108, 0.261, 0.389, 0.601, 0.732, 0.879]:
    c = path(rod, t)
    binding(c, path(rod, t + 0.039) - c, 0.043, w, 3)
for i in range(18):
    a = tau * i / 18
    p = crown + P(0.062 * sin(a), 0.051 * cos(a), 0.028)
    leaf(
        crown + P(-0.096, 0, 0.067),
        p + F * 0.093,
        p + P(0.157 * sin(a), -0.179, -rng.uniform(0.137, 0.328)),
        0.019,
        w,
    )
binding(crown, R - F * 0.592, 0.047, w)
w = group("Living mask")


def portrait(t, v):
    b = (v - 0.5) * pi * 1.193
    width = 0.113 * (0.72 + 0.354 * t) * sin(pi * t) ** 0.437
    x = width * sin(b)
    z = (t - 0.5) * 0.32
    d = 0.094 * (sin(pi * t) ** 0.381) * cos(b)
    for s in sides:
        d -= 0.015 * exp(-(((x - 0.043 * s) / 0.022) ** 2) - ((z - 0.031) / 0.017) ** 2)
        d += 0.012 * exp(-(((x - 0.053 * s) / 0.03) ** 2) - ((z + 0.013) / 0.032) ** 2)
    return mask + P(x, d, z), w, uv(46 + 75 * v, 453 - 103 * t)


oval(mask - F * 0.019, R * 0.093, -F * 0.062, Z * 0.153, umber, w, 16, 11)
grid(24, 32, portrait, painted)
for s in sides:
    p = mask + P(0.043 * s, 0.084, 0.029)
    oval(p, R * 0.023, F * 0.012, Z * 0.013, ink, w, 11, 7)
    tube(
        lambda t: p
        + P(
            s * 0.052 * (t - 0.5),
            0.013 * sin(pi * t),
            0.017 * sin(pi * t) + 0.009 * (t - 0.5),
        ),
        0.006,
        w,
        lead,
        10,
        5,
    )
    tube(
        lambda t: p
        + P(
            s * 0.04 * (t - 0.5),
            0.009 * sin(pi * t),
            -0.01 * sin(pi * t) + 0.004 * (t - 0.5),
        ),
        0.004,
        w,
        husk,
        10,
        5,
    )
    bead(p + F * 0.013, 0.004, w, mist)
    tube(
        lambda t: mask
        + P(
            s * (0.052 + 0.062 * sin(pi * t)),
            0.028 + 0.009 * sin(t * 23),
            0.169 - 0.303 * t,
        ),
        0.008,
        w,
        gold,
        18,
        5,
    )
    for j in range(2):
        c = mask + P(s * (0.031 + 0.062 * j), 0, -0.12 + 0.066 * j)
        length = 0.186 + 0.159 * j + 0.086 * (s > 0)
        tube(
            lambda t: c - Z * t * length + R * 0.018 * sin(t * pi) * s,
            0.004,
            w,
            bronze,
            9,
            4,
        )
        bell(c - Z * length, 0.097 + 0.033 * j, w)
    tube(
        lambda t: pendant.lerp(mask + P(0.093 * s, 0.016, 0.097), t)
        + R * s * 0.016 * sin(pi * t),
        0.005,
        w,
        gold,
        9,
        4,
    )
oval(
    mask + P(0, 0.093, 0.004),
    R * 0.014,
    -F * 0.019,
    Z * 0.044,
    painted,
    w,
    10,
    7,
    uv(84, 416),
)
oval(mask + P(0, 0.091, -0.022), R * 0.023, F * 0.019, Z * 0.014, lead, w, 11, 7)
for s in sides:
    tube(
        lambda t: mask
        + P(
            0.066 * (t - 0.5),
            0.094 + 0.004 * sin(pi * t),
            -0.052 + 0.006 * s * sin(pi * t),
        ),
        0.004,
        w,
        umber,
        10,
        5,
    )
tube(
    lambda t: mask
    + P(
        0.102 * (t - 0.5),
        0.07 + 0.014 * sin(t * pi),
        0.117 - 0.151 * t + 0.007 * cos(t * 28),
    ),
    0.003,
    w,
    tin,
    16,
    4,
)


# The shadow pools beneath a double knot. Each spine is skinned continuously.
def knotname(j, i):
    return f"Knot.{j}.{i}"


for j in range(2):

    def weight(t):
        i = min(int(t * segments), segments - 1)
        return mix(knotname(j, i), knotname(j, i + 1), t * segments - i)

    tube(
        lambda t: point(j, t), lambda t: 0.036 * (1 - 0.911 * t**5), weight, vine, 66, 7
    )
    tube(
        lambda t: point(j, t)
        + P(0.029 * sin(t * 51), 0.029 * cos(t * 51), 0.027) * (1 - 0.91 * t**5),
        lambda t: 0.009 * (1 - 0.91 * t**5),
        weight,
        mist,
        66,
        5,
    )
    for i in range(17):
        t = (i + 0.5) / 17
        p = point(j, t)
        b = j * pi + t * 11
        leaf(
            p,
            p + P(0.064 * cos(b), 0.064 * sin(b), 0.093),
            p + P(0.108 * cos(b), 0.108 * sin(b), 0.131),
            0.027,
            weight(t),
            husk,
        )
ring(target, R * 0.813, F * 0.813, 0.012, group("Shadow"), mist, 50, 4)
grid(
    1,
    48,
    lambda t, v: (
        target + t * 0.811 * (R * cos(tau * v) + F * sin(tau * v)),
        group("Shadow"),
        (t, v),
    ),
    silt,
)
# At bind and outside the cast interval the knot rests under the hem.
for i, w in enumerate(mere.weights):
    if w[0][0].startswith(("Shadow", "Knot.")):
        mere.verts[i] = seed + ratio * (mere.verts[i] - target)
mere.finish("Mother of Reeds")
counts = dict(Idle=116, Move=44, Attack=86, Hit=22, Victory=88, Yield=74)


def pose(name, t, phase, key, beat):
    frame = round(t * counts[name])
    rest = name == "Idle"
    walk = name == "Move"
    attack = name == "Attack"
    draw = beat("Attack", 0, 0.306, 0.437, 56 / 86)
    bind = beat("Attack", 0.431, 56 / 86, 0.697, 0.941)
    shock = beat("Attack", 56 / 86, 0.703, 0.738, 0.883)
    hurt = beat("Hit", 0, 0.187, 0.259, 0.669)
    settle = beat("Hit", 0.247, 0.564, 0.617, 1)
    chant = beat("Victory", 0, 0.273, 0.736, 0.966)
    toll = beat("Victory", 0.246, 0.441, 0.458, 0.609) + beat(
        "Victory", 0.598, 0.706, 0.725, 0.864
    )
    fold = beat("Yield", 0.02, 0.768)
    sink = beat("Yield", 0.472, 0.953)
    flutter = rest * sin(phase)
    step = walk * sin(phase)
    key("Root")
    pelvic = Q(Z, 0.049 * step + 0.064 * hurt - 0.09 * draw + 0.223 * fold) @ Q(
        F, 0.041 * step - 0.097 * fold
    )
    shift = P(
        0.036 * step + 0.062 * hurt,
        0.086 * bind - 0.023 * draw - 0.076 * fold,
        0.017 * flutter
        + 0.029 * walk * cos(phase * 2)
        - 0.051 * bind
        - 0.058 * hurt
        - 0.413 * fold,
    )
    key("Pelvis", pelvic, shift)
    turn = (
        Q(
            Z,
            -0.078 * step
            - 0.231 * draw
            - 0.29 * bind
            + 0.341 * hurt
            - 0.202 * settle
            - 0.162 * fold,
        )
        @ Q(
            R,
            0.044 * flutter
            + 0.519 * bind
            - 0.126 * draw
            - 0.296 * hurt
            + 0.143 * settle
            - 0.087 * chant
            + 0.381 * fold
            + 0.303 * sink,
        )
        @ Q(F, 0.141 * bind - 0.131 * shock - 0.298 * hurt + 0.097 * settle)
    )
    shoulder = hip + shift + turn.slerp(pelvic, 0.274) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    throat = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(Z, 0.158 * flutter + 0.216 * bind - 0.286 * hurt - 0.233 * fold)
        @ Q(
            R,
            0.047 * walk * cos(phase * 2)
            + 0.124 * draw
            - 0.177 * bind
            + 0.227 * shock
            - 0.168 * chant
            + 0.221 * toll
            + 0.402 * sink,
        )
    )
    key("Head", nod, throat - neck)
    key(
        "Chimes",
        nod.inverted()
        @ Q(
            F,
            0.059 * rest * sin(2 * phase)
            + 0.127 * step
            + 0.316 * bind
            - 0.139 * shock
            - 0.383 * hurt
            + 0.132 * settle,
        )
        @ Q(R, 0.147 * walk * cos(phase) + 0.313 * shock - 0.147 * toll),
    )
    for i in range(8):
        u = (t - 0.193 * i) % 1
        swing = max(0, (u - 0.594) / 0.406)
        a = i * tau / 8 + 0.18
        travel = 0.127 - 0.254 * min(1, u / 0.594) + 0.254 * ease(swing)
        key(
            f"Hem.{i}",
            Q(),
            P(
                0.036 * walk * sin(swing * pi) * sin(a) + 0.093 * fold * sin(a),
                walk * travel + 0.088 * fold * cos(a),
                0.093 * walk * sin(pi * swing) ** 2,
            ),
        )
    # Outer roots flex separately. Their bases stay attached at chest or pelvis.
    for j, line in enumerate(loops):
        for i, c in enumerate(line):
            u = i / (len(line) - 1)
            s = 1 if j in (1, 2) else -1
            if j == 1:
                base = shoulder + turn @ (c - chest) - c
            else:
                base = shift + pelvic @ (c - hip) - (c - hip)
            wave = (
                sin(phase * 2 - i * 0.83 + j) * walk + sin(phase - 0.716 * i + j) * rest
            )
            extra = P(
                s * (0.059 * wave + 0.108 * chant - 0.073 * hurt + 0.09 * bind),
                0.082 * wave + 0.359 * bind + 0.122 * toll,
                0.094 * wave + 0.201 * draw + 0.087 * settle + 0.206 * chant,
            )
            if j > 1:
                extra.z = max(-0.021, extra.z) + 0.048 * fold
            else:
                extra.z -= 0.414 * fold
            key(f"Twine.{j}.{i}", Q(), base.lerp(extra, ease(u)))
    # Rotate the entire root staff about its foot. The mask is a pendulum
    # suspended from the crook. It follows the hand translation, then lags.
    staff = Q(
        F,
        0.022 * flutter
        + 0.038 * step
        + 0.054 * draw
        - 0.042 * bind
        + 0.074 * hurt
        + 0.016 * chant
        - 0.134 * fold,
    ) @ Q(
        R,
        0.024 * step
        - 0.051 * draw
        + 0.062 * bind
        + 0.072 * settle
        - 0.048 * chant
        + 0.246 * fold
        - 0.076 * hurt,
    )
    lift = P(
        0,
        0.142 * walk * sin(phase),
        0.139 * walk * max(0, sin(phase)) ** 2
        + 0.231 * draw
        + 0.073 * chant
        + 0.097 * toll,
    )
    key("Crook", staff, lift)
    lag = Q(
        R,
        0.049 * rest * sin(phase * 2)
        + 0.153 * walk * cos(phase)
        + 0.211 * draw
        - 0.166 * bind
        + 0.193 * shock
        - 0.176 * hurt
        + 0.091 * settle
        + 0.134 * toll
        + 0.182 * fold,
    ) @ Q(
        Z, 0.183 * flutter + 0.158 * step + 0.228 * bind - 0.361 * hurt + 0.173 * fold
    )
    key("Living mask", staff.inverted() @ lag)
    for s in sides:
        a, k, h = hands[s]
        p = shoulder + turn @ (a - chest)
        if s < 0:
            targethand = stick + lift + staff @ (h - stick)
        else:
            base = h + P(
                0.038 * flutter,
                -0.119 * step + 0.071 * flutter,
                0.061 * step + 0.029 * flutter,
            )
            targethand = base + P(
                -0.073 * draw - 0.343 * bind + 0.148 * hurt - 0.123 * fold,
                0.396 * draw + 0.859 * bind + 0.169 * hurt + 0.24 * fold,
                1.031 * draw
                - 0.023 * bind
                - 0.138 * shock
                + 0.26 * hurt
                + 0.629 * chant
                + 0.246 * toll
                - 0.673 * fold,
            )
            targethand = p + (targethand - p).normalized() * min(
                (targethand - p).length, 0.986 * ((k - a).length + (h - k).length)
            )
        q, v, extra = solve(a, k, h, p, targethand, P(s * 0.271, -0.311, -0.106))
        assert extra.length < 0.0001, (name, frame, s, extra.length)
        key(f"Arm.{s}", q, p + extra - a)
        key(f"Sleeve.{s}", v, p + extra + q @ (k - a) - k)
        if s > 0:
            hand = Q(
                R,
                -0.372 * draw
                + 0.478 * bind
                - 0.545 * chant
                - 0.243 * hurt
                + 0.26 * fold,
            ) @ Q(F, 0.664 * draw - 0.324 * bind + 0.347 * chant + 0.162 * flutter)
            key(f"Hand.{s}", hand, targethand - h)
        else:
            key(f"Hand.{s}")
        for i in range(5):
            close = beat("Attack", 0.455 + i * 0.026, 56 / 86, 0.722, 0.943)
            curl = (
                0.072 * rest * sin(phase * 2 + i)
                + 0.124 * step
                + 0.623 * close
                - 0.184 * draw
                + 0.22 * toll
                + 0.168 * hurt
                + 0.383 * sink
            )
            key(
                f"Tip.{s}.{i}",
                (
                    Q(F, (0.52 if i == 0 else -1) * curl) @ Q(R, -0.24 * close)
                    if s > 0
                    else Q()
                ),
            )
    # A shallow pool marks the cast. The two helices rise separately,
    # countertwist and collapse onto the circle on the closing frame.
    warning = beat("Attack", 0.093, 0.312, 0.791, 0.956)
    emerge = beat("Attack", 0.296, 0.538, 0.726, 0.911)
    squeeze = beat("Attack", 0.483, 56 / 86, 56 / 86, 0.797)

    def grow(n, x):
        b = rig.pose.bones[n]
        b.scale = (x, x, x)
        b.keyframe_insert("scale", frame=frame)

    origin = target if attack and 5 <= frame <= 84 else seed
    key("Shadow", Q(), origin - seed)
    grow("Shadow", max(0.0002, warning / ratio))
    for j in range(2):
        for i in range(segments + 1):
            n = knotname(j, i)
            u = i / segments
            a = (
                j * pi
                + tau * 1.482 * u
                + (0.781 * emerge + 1.36 * squeeze) * (u + 0.25)
            )
            rad = (0.823 - 0.228 * u - 0.399 * squeeze * u) * warning
            height = (
                0.042
                + 0.052 * emerge
                + u * (0.302 * emerge + 0.861 * squeeze)
                + 0.061 * sin(11 * u + j) ** 2 * emerge
            )
            # One cord passes over and then under its opposite as they cinch.
            knot = ease((u - 0.168) / 0.378) * squeeze * sin(pi * u)
            rad -= knot * (0.238 + 0.336 * sin(13 * u + j * pi))
            height += knot * 0.121 * sin(11 * u + pi * j)
            p = origin + P(cos(a) * rad, sin(a) * rad, height if emerge else 0)
            key(
                n,
                Q(Z, (0.781 * emerge + 1.36 * squeeze) * (u + 0.25)),
                p - (seed + ratio * (point(j, u) - target)),
            )
            grow(n, max(0.0002, emerge / ratio))


bake(rig, tuple(counts.values()), pose)
