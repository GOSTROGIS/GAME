"""Etty Glasswick · Bubble of witness.
blender -b -t 1 -P etty.py -- /tmp/etty_glasswick/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1934)
rf = rng.uniform
art = (
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/etty_glasswick.png"
)
h.front = scale = paint("Glass blower", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 1024, 1 - v / 1536


arm = bpy.data.armatures.new("Ember Gate")
rig = h.rig = bpy.data.objects.new("Etty Glasswick", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return X * x + F * d + Z * z


def ellipse(p, x, y, z, w, m, u, v, n=16, k=10):
    oval(p, X * x, Y * y, Z * z, m, w, n, k, uv(u, v))


def patch(u, v, x=15, y=28):
    return lambda t, r: uv(u + x * cos(tau * r) * 0.5, v - y * (t - 0.5))


def rim(fn, r, w, m, n=19, k=5):
    tube(fn, r, w, m, n, k)


def loft(p, rows, w, m, box, n=16, k=24, rough=0, exp=1):
    # height, offset along the sagittal plane and two cross-section radii
    x, y, l, d = box

    def at(t, v):
        z, o, rx, ry = profile(rows, t)
        a = tau * v
        u = sin(a)
        g = cos(a)
        frill = 1 + rough * (sin(8 * a + t * 3) + 0.43 * sin(13 * a - 5 * t))
        return (
            p
            + P(
                rx * frill * u * abs(u + 0.000001) ** (exp - 1),
                o + ry * frill * g * abs(g + 0.000001) ** (exp - 1),
                z,
            ),
            w(t) if callable(w) else w,
            uv(x + u * l * 0.5, y + d * (0.5 - t)),
        )

    grid(n, k, at, m)


def velvet(line, r, w, m, u, v, n=17, k=9):
    tube(lambda t: path(line, t), r, w, m, n, k, patch(u, v, 19, 22))


# The bell mouth travels on the same axis as the handle, including through recoil.
axis = P(0, 0, 0.968)
chest = P(0, 0, 1.213)
head = P(0, 0.071, 1.823)
joint("Pelvis", axis, chest, "Root")
joint("Chest", chest, head, "Pelvis")
joint("Head", head, head + F * 0.161, "Chest")
joint("Jaw", head + P(0, 0.081, -0.072), head + P(0, 0.209, -0.121), "Head")
arms = {}
legs = {}
mount = P(-0.084, 0.387, 1.187)
forward = P(0.574, 0.294, 0.751).normalized()
end = mount + forward * 1.322
flask = P(0.332, 0.369, 1.463)
tail = [
    P(0.011, -0.142, 0.956),
    P(-0.059, -0.324, 0.781),
    P(-0.201, -0.396, 0.591),
    P(-0.358, -0.351, 0.452),
    P(-0.456, -0.213, 0.391),
    P(-0.497, -0.113, 0.411),
    P(-0.516, -0.044, 0.486),
]
for i in range(len(tail) - 1):
    joint(f"Brush.{i}", tail[i], tail[i + 1], "Pelvis" if not i else f"Brush.{i-1}")
for s in sides:
    a = P(s * 0.206, 0, 1.529)
    b = P(s * 0.338, 0.068, 1.214)
    c = mount + P(-0.074, -0.046, 0.003) if s < 0 else flask + P(-0.013, -0.072, -0.142)
    arms[s] = a, b, c
    grip = mount if s < 0 else flask
    joint(f"Arm.{s}", a, b, "Chest")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, grip, f"Forearm.{s}")
    joint(f"Grip.{s}", grip, grip + F * 0.078, f"Hand.{s}")
    joint(f"Cuff.{s}", b, b + 0.093 * F, f"Forearm.{s}")
    a = P(0.121 * s, 0, 0.962)
    b = P(0.141 * s, 0.074, 0.495)
    c = P(0.164 * s, -0.034 - 0.048 * s, 0.078)
    legs[s] = a, b, c
    joint(f"Thigh.{s}", a, b, "Pelvis")
    joint(f"Shin.{s}", b, c, f"Thigh.{s}")
    joint(f"Boot.{s}", c, c + F * 0.137, f"Shin.{s}")
    joint(
        f"Lid.{s}",
        head + P(0.049 * s, 0.111, 0.031),
        head + P(0.049 * s, 0.111, 0.014),
        "Head",
    )
    joint(
        f"Ear.{s}",
        head + P(0.082 * s, -0.016, 0.072),
        head + P(0.143 * s, 0.017, 0.214),
        "Head",
    )
    joint(
        f"Skirt.{s}", P(0.101 * s, 0.107, 0.951), P(0.166 * s, 0.166, 0.666), "Pelvis"
    )
joint("Pipe", mount, end, "Grip.-1")
joint("Bell mouth", end, end + forward * 0.081, "Pipe")
joint("Flask", flask, flask + Z * 0.151, "Grip.1")
joint("Bubble", flask + F * 0.066, flask + Z * 0.046 + F * 0.066, "Flask")
h.sculpt()
C = group("Chest")
W = group("Head")
B = group("Pelvis")
J = group("Jaw")
fur = layer("Russet", 0.861, 0.012)
pale = layer("Bib", 0.842, 0.014)
suede = layer("Scorched hide", 0.768, 0.067)
gown = layer("Madder", 0.79, 0.027)
satin = layer("Underskirt", 0.739, 0.031)
silver = ink("Welt", (0.267, 0.113, 0.033), 0.479, 0.297)
umber = ink("Bark", (0.084, 0.034, 0.013), 0.547)
iris = ink("Ringed amber", (0.359, 0.145, 0.016), 0.151, 0.091, 0.163)
ivory = ink("White star", (0.626, 0.495, 0.336), 0.59)
gold = ink("Brass", (0.531, 0.239, 0.067), 0.29, 0.723)
coal = ink("Soot", (0.021, 0.011, 0.009))
chestnut = ink("Fox red", (0.244, 0.066, 0.012))
rust = ink("Copper", (0.336, 0.11, 0.031))
burnt = ink("Singed fur", (0.124, 0.032, 0.009))
pearl = ink("Winter coat", (0.441, 0.311, 0.187))
cream = ink("Belly", (0.327, 0.209, 0.129))
chocolate = ink("Brown", (0.064, 0.029, 0.021))
rose = ink("Blush", (0.196, 0.073, 0.039))
jet = ink("Nose", (0.019, 0.009, 0.006), 0.231)


def hair(line, w, m, r=0.0016):
    arc(line, lambda t: r * (1 - 0.994 * t), w, m, 6, 4)


# Tapered cheeks, russet guard hairs, long nasal ridge and a soot-dark orbital mask.
fox_sections = [
    (-0.134, 0.052, 0.011, 0.014),
    (-0.116, 0.032, 0.073, 0.088),
    (-0.083, 0.019, 0.108, 0.106),
    (-0.044, 0.004, 0.126, 0.111),
    (0.009, 0.002, 0.119, 0.116),
    (0.064, 0.001, 0.105, 0.107),
    (0.104, -0.013, 0.078, 0.083),
    (0.129, -0.022, 0.041, 0.045),
    (0.132, -0.024, 0.002, 0.002),
]
loft(head, fox_sections, W, fur, (484, 117, 72, 51), 32, 47, 0.009)
loft(
    head,
    [
        (-0.124, 0.134, 0.002, 0.011),
        (-0.114, 0.148, 0.043, 0.058),
        (-0.083, 0.154, 0.051, 0.061),
        (-0.059, 0.149, 0.044, 0.072),
        (-0.022, 0.118, 0.037, 0.056),
        (0.026, 0.093, 0.026, 0.033),
        (0.057, 0.089, 0.006, 0.022),
    ],
    W,
    fur,
    (533, 152, 21, 49),
    19,
    23,
)
loft(
    head,
    [
        (-0.136, 0.12, 0.004, 0.013),
        (-0.129, 0.123, 0.043, 0.068),
        (-0.118, 0.141, 0.044, 0.067),
        (-0.106, 0.137, 0.034, 0.064),
    ],
    J,
    pale,
    (543, 213, 19, 9),
    12,
    21,
)
oval(head + P(0, 0.222, -0.069), X * 0.026, F * 0.017, Z * 0.016, jet, W, 22, 11)
arc(
    [head + P(0, 0.239, -0.068), head + P(0, 0.22, -0.094), head + P(0, 0.212, -0.111)],
    0.0017,
    W,
    coal,
)
for s in sides:
    for i in range(19):
        p = head + P(0.052 * s, 0.141, -0.087)
        q = p + P(0.026 * s, -0.046, rf(-0.024, 0.019))
        hair(
            [p + F * rf(-0.011, 0.012), q, q + P(0.026 * s, -0.023, 0.002)],
            W,
            cream,
            0.006,
        )

    oval(head + P(s * 0.013, 0.235, -0.069), X * 0.006, F * 0.004, Z * 0.004, black, W)
    oval(head + P(s * 0.021, 0.177, -0.092), X * 0.036, F * 0.043, Z * 0.022, cream, W)
    line = [
        head + P(s * x, d, z)
        for x, d, z in [
            (0, 0.214, -0.104),
            (0.021, 0.208, -0.111),
            (0.051, 0.163, -0.109),
            (0.062, 0.128, -0.091),
        ]
    ]
    arc(line, 0.0021, J, coal, 17)
    for i in range(9):
        p = head + P(0.049 * s, 0.172 + rf(-0.01, 0.014), rf(-0.099, -0.083))
        bead(p, 0.0014, W, chocolate)
        hair(
            [
                p,
                p + P(s * 0.044, 0.027, rf(-0.009, 0.006)),
                p + P(s * rf(0.094, 0.139), rf(0.018, 0.041), rf(-0.043, 0.017)),
            ],
            W,
            ivory if i % 3 else chocolate,
            0.00081,
        )
    for i in range(82):
        a = rf(0.312, 1.26)
        y = rf(-0.04, 0.045)
        p = head + P(s * 0.113 * sin(a), 0.105 * cos(a), y - 0.037)
        d = P(0.046 * s, -0.057, -0.031)
        hair(
            [p, p + d * 0.533 + F * 0.009, p + d * rf(0.623, 1.174)],
            W,
            (
                rng.choice([pearl, cream, ivory])
                if y < -0.011
                else rng.choice([burnt, chestnut, rust])
            ),
            rf(0.003, 0.009),
        )
    eye = head + P(0.054 * s, 0.107, 0.009)
    out = P(0.443 * s, 0.897, 0)
    tangent = P(-0.897 * s, 0.443, 0)
    oval(eye - out * 0.009, tangent * 0.042, Z * 0.028, out * 0.013, burnt, W, 18, 11)
    oval(eye, tangent * 0.029, Z * 0.017, out * 0.014, coal, W, 23, 14)
    oval(eye + out * 0.01, tangent * 0.015, Z * 0.014, out * 0.008, iris, W, 21, 13)
    oval(eye + out * 0.016, tangent * 0.007, Z * 0.011, out * 0.003, black, W, 18, 11)
    bead(eye + out * 0.019 + Z * 0.005 + tangent * 0.003, 0.0021, W, sun)
    bead(eye + out * 0.019 - Z * 0.002 - tangent * 0.005, 0.00096, W, sun)
    for j in sides:

        def lid(t):
            x = t * 2 - 1
            return (
                eye
                + tangent * 0.033 * x
                + Z * (j * 0.013 * (1 - x * x) - 0.008 * x)
                + out * (0.017 - 0.011 * x * x)
            )

        rim(lid, 0.003, W if j < 0 else group(f"Lid.{s}"), coal, 16)
        rim(lambda t: lid(t) + Z * 0.005 * j, 0.004, W, burnt if j > 0 else cream)
    for i in range(26):
        y = rf(0.006, 0.03)
        line = [
            eye + out * 0.01 + tangent * 0.028 + Z * y,
            eye + out * 0.011 - tangent * 0.005 + Z * (y + 0.017),
            eye - out * 0.022 - tangent * rf(0.051, 0.081) + Z * (y + 0.023),
        ]
        hair(line, W, rng.choice([burnt, chestnut, chestnut, rust]), 0.0048)
    E = group(f"Ear.{s}")

    def ear(t, v):
        a = v * 2 - 1
        return head + P(
            s
            * (
                0.061 + 0.082 * t + a * (0.046 + 0.013 * sin(t * pi)) * (1 - t) ** 0.673
            ),
            0.017 - 0.039 * (1 - a * a) * sin(t * pi) + 0.014 * t - 0.023 * t * t,
            0.043 + 0.176 * t - 0.017 * a * (1 - t),
        )

    grid(
        24, 19, lambda t, v: (ear(t, v), E, uv(448 - 31 * v, 105 - 62 * t)), fur, s < 0
    )
    grid(
        24,
        19,
        lambda t, v: (
            ear(t, v) - F * 0.014 * (1 - t),
            E,
            uv(463 - 41 * v, 113 - 61 * t),
        ),
        fur,
        s > 0,
    )
    for j in (0, 1):
        rim(
            lambda t: ear(t, j) - F * 0.006 * (1 - t),
            lambda t: 0.012 * (1 - t) ** 0.741,
            E,
            burnt,
        )
    for i in range(38):
        t = rf(0.06, 0.667)
        v = rf(0.03, 0.905)
        p = ear(t, v)
        hair(
            [
                p,
                p + F * 0.013 + Z * 0.016,
                p + F * 0.004 + Z * rf(0.021, 0.047) + s * X * 0.015,
            ],
            E,
            rng.choice([chestnut, cream, burnt]),
            0.0039,
        )
    for i in range(24):
        a = rf(0.321, 1.75)
        p = head + P(s * 0.094 * sin(a), 0.083 * cos(a), 0.061)
        hair(
            [p, p + P(0.014 * s, 0.012, 0.028), p + P(0.037 * s, -0.012, 0.046)],
            W,
            rng.choice([burnt, chestnut, rust]),
            0.004,
        )
# Narrow five-pointed blaze, individual wisps ending just below each ray.
for i in range(5):
    a = tau * i / 5

    def star(t, v):
        q = 0.039 * t
        x = sin(a) * q + 0.015 * (2 * v - 1) * (1 - t) * cos(a)
        z = 0.074 + cos(a) * q - 0.015 * (2 * v - 1) * (1 - t) * sin(a)
        lo, hi = 0.41, 1.0
        for _ in range(12):
            mid = (lo + hi) * 0.5
            height, offset, rx, rd = profile(fox_sections, mid)
            if height > z:
                hi = mid
            else:
                lo = mid
        return head + P(x, offset + rd * max(0, 1 - (x / rx) ** 2) ** 0.5 + 0.004, z)

    grid(13, 6, lambda t, v: (star(t, v), W, (0, 0)), ivory)
    for j in range(9):
        t = rf(0.14, 0.91)
        p = star(t, rf(0, 1))
        hair(
            [p, p + F * 0.001 + Z * 0.004, p + X * rf(-0.004, 0.004) + Z * 0.009],
            W,
            pearl,
            0.0015,
        )
neck = [P(0, 0.034, 1.481), P(0, 0.066, 1.595), P(0, 0.031, 1.721), head]
tube(
    lambda t: path(neck, t),
    lambda t: path([0.147, 0.106, 0.087, 0.098], t),
    lambda t: h.mix("Chest", "Head", ease((t - 0.324) / 0.672)),
    pale,
    26,
    32,
    patch(514, 266, 52, 65),
)
for i in range(116):
    a = rf(-1.81, 1.81)
    t = rf(0.412, 0.763)
    p = path(neck, t) + P(0.091 * sin(a), 0.091 * cos(a), 0)
    d = P(0.017 * sin(a), 0.042 * cos(a), -0.081)
    hair(
        [p, p + d * 0.59 + F * 0.009 + X * 0.004, p + d * rf(0.681, 1.242)],
        h.mix("Chest", "Head", ease((t - 0.324) / 0.672)),
        rng.choice([cream, pearl, cream]),
        0.008,
    )
# Madder overdress, gathered lining and a separately cut hide apron.
loft(
    V(),
    [
        (0.948, 0, 0.20, 0.172),
        (1.089, 0, 0.177, 0.149),
        (1.254, 0, 0.158, 0.13),
        (1.409, 0.024, 0.204, 0.171),
        (1.51, 0, 0.223, 0.141),
        (1.584, 0, 0.179, 0.115),
        (1.639, 0, 0.086, 0.071),
    ],
    C,
    gown,
    (366, 431, 72, 97),
    28,
    49,
    0.043,
)


def skirt(t, v, r=0):
    a = tau * v
    hem = (
        0.198
        + 0.021 * cos(a)
        + 0.013 * sin(5 * a)
        + 0.009 * sin(41 * a)
        + 0.013 * cos(21 * a)
    )
    radius = (
        0.166
        + 0.159 * (1 - t)
        + 0.016 * sin(16 * a + 1.161 * t)
        + 0.008 * cos(29 * a - 0.506 * t)
        + r
    )
    return P(
        radius * sin(a),
        radius * 0.872 * cos(a) - 0.031 * (1 - t),
        hem + (1.172 - hem) * t,
    )


def drape(t, v):
    return h.mix("Pelvis", f"Skirt.{1 if sin(tau*v)>0 else -1}", 1 - ease(t / 0.81))


grid(
    39,
    141,
    lambda t, v: (
        skirt(t, v),
        drape(t, v),
        uv(476 + 134 * sin(v * tau * 2), 1318 - 446 * t),
    ),
    gown,
)
grid(
    8,
    126,
    lambda t, v: (
        skirt(t * 0.271, v, -0.021) - Z * 0.038,
        drape(0, v),
        uv(413 + 122 * sin(v * tau * 3), 1376 - 26 * t),
    ),
    satin,
)
for j in (0, 1, 2):
    rim(
        lambda v: skirt(0.037 + 0.008 * j, v, 0.003),
        0.0025,
        lambda v: drape(0, v),
        silver if j != 1 else brass,
        172,
    )


def apron(t, v):
    x = 2 * v - 1
    d = path([0.311, 0.281, 0.236, 0.201, 0.173, 0.167, 0.224, 0.191], t)
    return P(
        0.172 * x - 0.059 * (1 - t) ** 2,
        d - 0.044 * x * x + 0.006 * sin(18 * x + 6 * t),
        0.517 + 0.981 * t + 0.097 * x * (1 - t) ** 3 + 0.017 * x * x,
    )


def lining(t, v):
    return (
        h.mix("Pelvis", "Chest", ease((t - 0.497) / 0.198))
        if t > 0.471
        else h.mix(f"Skirt.{1 if v>.5 else -1}", "Pelvis", ease(t / 0.461))
    )


grid(
    36,
    26,
    lambda t, v: (
        apron(t, v),
        lining(t, v),
        uv(433 + 161 * v, 1038 - 301 * t if t < 0.658 else 466 - 167 * (t - 0.658)),
    ),
    suede,
)
for j in (0, 1):
    rim(lambda v: apron(j, v), 0.003, lambda v: lining(j, v), umber, 22)
    rim(lambda t: apron(t, j), 0.003, lambda t: lining(t, j), umber, 32)
    for i in range(38):
        t = (i + 0.5) / 39
        arc(
            [apron(t, j) + F * 0.002, apron(t + 0.014, j) + F * 0.002],
            0.0012,
            lining(t, j),
            silver,
            4,
            4,
        )
for s in sides:
    v = (1 + s) * 0.5
    anchor = apron(1, v)
    ring(anchor, X * 0.021, Z * 0.021, 0.005, C, brass)
    strap = [
        anchor,
        anchor + P(s * 0.021, -0.026, 0.076),
        P(0.184 * s, 0.051, 1.621),
        P(0.157 * s, -0.059, 1.619),
        P(0.111 * s, -0.133, 1.495),
        P(-0.093 * s, -0.17, 1.152),
    ]
    grid(
        32,
        9,
        lambda t, v: (
            path(strap, t) + X * 0.046 * (v - 0.5),
            C,
            uv(426 + 47 * v, 871 - 192 * t),
        ),
        suede,
    )
    for j in (-1, 1):
        rim(lambda t: path(strap, t) + X * 0.021 * j, 0.002, C, silver, 38)
    bead(anchor + Z * 0.039 - F * 0.012, 0.006, C, gold)
for j in range(3):
    ring(Z * (1.133 + 0.018 * j), X * 0.193, F * 0.18, 0.016, C, umber, 45, 9)
for i in range(2):
    line = [
        P(0.162, 0.108, 1.149),
        P(0.198, 0.126, 1.093),
        P(0.21 + 0.049 * i, 0.099, 0.928),
        P(0.257 + 0.038 * i, 0.138, 0.79 - 0.13 * i),
    ]
    velvet(line, 0.017, B, suede, 488, 613)
    for j in range(9):
        hair(
            [
                line[-1] + X * 0.003 * (j - 4),
                line[-1] - Z * 0.025,
                line[-1] - Z * 0.052 + X * 0.006 * (j - 4),
            ],
            B,
            silver,
        )
for s in sides:
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    a, b, c = arms[s]
    sleeve = [a, a.lerp(b, 0.436), b, b.lerp(c, 0.251), b.lerp(c, 0.433)]
    tube(
        lambda t: path(sleeve, t),
        lambda t: path([0.093, 0.109, 0.127, 0.117, 0.087], t) + 0.011 * sin(65 * t),
        lambda t: h.mix(f"Arm.{s}", f"Forearm.{s}", ease((t - 0.386) / 0.195)),
        gown,
        46,
        29,
        patch(377, 431, 63, 91),
    )
    ellipse(a, 0.102, 0.097, 0.097, upper, gown, 391, 369)
    velvet([b, c], lambda t: 0.061 - 0.024 * t, lower, fur, 458, 559, 21, 21)
    d = (c - b).normalized()
    u = d.cross(X).normalized()
    v = d.cross(u).normalized()

    def cuff(t, x):
        a = tau * x
        return (
            b.lerp(c, 0.415 + 0.192 * t)
            + (u * cos(a) + v * sin(a))
            * (0.095 + 0.011 * cos(t * 5 * pi) + 0.008 * sin(9 * a))
            + Z * min(0, u.z * cos(a) + v.z * sin(a)) * 0.067 * t
        )

    w = group(f"Cuff.{s}")
    grid(
        19,
        36,
        lambda t, x: (cuff(t, x), w, uv(347 + 21 * t, 607 - 79 * cos(x * tau))),
        satin,
    )
    for i in (0, 1):
        rim(lambda x: cuff(i, x), 0.0024, w, cream, 43)
    hip, knee, ankle = legs[s]
    velvet([hip, knee], 0.066, group(f"Thigh.{s}"), gown, 423, 937)
    shin = group(f"Shin.{s}")
    foot = group(f"Boot.{s}")
    velvet(
        [knee, ankle],
        lambda t: 0.032 + 0.031 * (1 - t) ** 2 + 0.014 * t**9,
        shin,
        fur,
        363,
        1424,
        17,
        16,
    )
    center = ankle + P(0, 0.026, -0.024)
    oval(center, X * 0.056, F * 0.091, Z * 0.054, chocolate, foot, 19, 12)
    for i in range(4):
        p = center + P((i - 1.5) * 0.036, 0.072 + 0.013 * sin(i * pi / 3), -0.023)
        oval(p, X * 0.021, F * 0.043, Z * 0.029, umber, foot)
        arc(
            [p + F * 0.028, p + F * 0.047 + Z * 0.004, p + F * 0.057 - Z * 0.013],
            lambda t: 0.009 * (1 - 0.977 * t),
            foot,
            jet,
            8,
        )
        for j in range(5):
            hair(
                [
                    p + Z * 0.024,
                    p + Z * 0.032 + F * 0.017,
                    p + Z * 0.008 + F * 0.041 + X * 0.007 * (j - 2),
                ],
                foot,
                burnt,
                0.0036,
            )


# Articulated brush with a cream tip, guard hair following the lay of the fur.
def brush(t):
    f = t * 6
    i = min(5, int(f))
    if i == 5:
        return group("Brush.5")
    return h.mix(f"Brush.{i}", f"Brush.{min(i+1,5)}", ease(f - i))


def width(t):
    return path([0.052, 0.089, 0.117, 0.134, 0.116, 0.067, 0.009], t)


for i in range(6):
    tube(
        lambda t: path(tail, (t + i) / 6),
        lambda t: width((t + i) / 6),
        lambda t: brush((t + i) / 6),
        fur if i < 4 else pale,
        9,
        27,
        patch(244, 981, 64, 97) if i < 4 else patch(163, 1164, 51, 107),
    )
for i in range(334):
    t = rf(0.072, 0.996)
    q = path(tail, t)
    d = (path(tail, t + 0.004) - q).normalized()
    a = rf(0, tau)
    u = d.cross(Z).normalized()
    v = d.cross(u)
    r = u * cos(a) + v * sin(a)
    p = q + r * width(t) * 0.933
    line = [
        p,
        p + d * 0.053 + r * 0.021,
        p + d * rf(0.072, 0.129) + r * (0.02 - 0.059 * t * t),
    ]
    hair(
        line,
        brush(t),
        (
            rng.choice([rust, burnt, chestnut])
            if t < rf(0.593, 0.713)
            else rng.choice([cream, pearl, cream])
        ),
        0.009,
    )
# Wire-thin highlights enclose the visible bubble under the green glass.
glass = ink("Forest glass", (0.047, 0.14, 0.083), 0.15, 0.21, 0.086, 0.718)
rimlight = ink("Kiln light", (0.537, 0.487, 0.301), 0.181, 0.263, 0.367)
bubble = ink("Stolen voice", (0.031, 0.131, 0.121), 0.174, 0.117, 0.347)
amber = ink("Cane", (0.223, 0.061, 0.021), 0.184, 0.287, 0.19, 0.787)
dusk = ink("Wine red", (0.097, 0.024, 0.009), 0.264, 0.381)
L = group("Flask")
loft(
    flask,
    [
        (-0.082, 0, 0.001, 0.001),
        (-0.077, 0, 0.049, 0.049),
        (-0.061, 0, 0.073, 0.073),
        (-0.032, 0, 0.086, 0.086),
        (0.003, 0, 0.089, 0.089),
        (0.046, 0, 0.074, 0.074),
        (0.083, 0, 0.042, 0.042),
        (0.107, 0, 0.026, 0.026),
        (0.152, 0, 0.026, 0.026),
        (0.155, 0, 0.019, 0.019),
        (0.083, 0, 0.017, 0.017),
    ],
    L,
    glass,
    (0, 0, 0, 0),
    23,
    35,
)
ring(flask + Z * 0.149, X * 0.029, F * 0.029, 0.007, L, glass)
arc(
    [flask + Z * 0.133, flask + Z * 0.194],
    lambda t: 0.021 + 0.005 * t,
    L,
    h.rust,
    9,
    21,
)
for j in range(29):
    a = rf(0, tau)
    z = rf(0.155, 0.193)
    bead(flask + P(0.024 * cos(a), 0.024 * sin(a), z), rf(0.0007, 0.0022), L, h.seal, 6)
w = group("Bubble")
p = flask + F * 0.066
bead(p, 0.028, w, bubble, 23)
ring(p + F * 0.009, X * 0.026, Z * 0.026, 0.0019, w, rimlight)
bead(p + P(-0.009, 0.025, 0.008), 0.004, w, sun)
for i in range(16):
    a = rf(0.082, 2.91)
    b = rf(-0.831, 0.923)
    p = flask + P(0.079 * sin(a) * sin(b), 0.079 * sin(a) * cos(b), 0.077 * cos(a))
    bead(p, rf(0.001, 0.003), L, rimlight, 7)
A = group("Pipe")
perp = forward.cross(F).normalized()
side = forward.cross(perp).normalized()
start = mount - forward * 0.389


def tube_radius(t):
    return 0.012 + 0.033 * t**34


for j in (0, 1):

    def cane(t, v):
        radius = tube_radius(t) - 0.004 * j
        return (
            start.lerp(end, t) + radius * (perp * cos(tau * v) + side * sin(tau * v)),
            A,
            (0, 0),
        )

    grid(57, 19, cane, amber if j == 0 else dusk, j == 1)
for a in (0.181, 2.35, 4.781):
    rim(
        lambda t: start.lerp(end, t) + (perp * cos(a) + side * sin(a)) * tube_radius(t),
        0.00091,
        A,
        rimlight,
        49,
        4,
    )
for t in (0, 0.071, 0.186, 0.268, 0.801, 0.914, 0.93, 0.948, 1):
    r = tube_radius(t)
    ring(
        start.lerp(end, t), perp * r, side * r, 0.0028, A, gold if t != 1 else rimlight
    )
for s in sides:
    hand = group(f"Hand.{s}")
    if s < 0:
        p = mount + P(-0.036, -0.023, 0.011)
        oval(p, X * 0.057, F * 0.042, Z * 0.058, umber, hand, 19, 11)
        for i in range(5):
            if i < 4:
                q = mount + forward * 0.026 * (i - 1.5)
                line = [
                    q + P(-0.051, 0.017, 0.009),
                    q + P(-0.019, 0.033, 0.009),
                    q + P(0.011, 0.029, -0.009),
                    q + P(0.021, 0.007, -0.021),
                    q + P(0.013, -0.013, -0.018),
                ]
            else:
                line = [
                    p,
                    p + P(0.018, -0.018, 0.032),
                    p + P(0.054, -0.011, 0.019),
                    p + P(0.069, 0.021, 0.008),
                ]
            arc(line, lambda t: 0.014 - 0.005 * t, hand, umber, 13, 8)
            arc(
                [
                    line[-2].lerp(line[-1], 0.841) + X * 0.009,
                    line[-1] + X * 0.007,
                    line[-1] + P(0, -0.012, -0.009),
                ],
                lambda t: 0.006 * (1 - 0.91 * t),
                hand,
                jet,
                6,
            )
    else:
        p = flask - Z * 0.113
        velvet([arms[s][2], p], 0.046, hand, fur, 721, 448)
        oval(p, X * 0.055, F * 0.057, Z * 0.031, umber, hand)
        for i in range(5):
            a = -1.846 if i == 4 else -0.273 + 0.556 * i
            d = P(sin(a), cos(a), 0)
            line = [
                p + d * 0.019,
                p + d * 0.064 + Z * 0.018,
                p + d * 0.089 + Z * 0.049,
                p + d * 0.094 + Z * (0.079 + 0.012 * cos(i)),
            ]
            arc(line, lambda t: 0.015 - 0.006 * t, hand, umber, 12, 9)
            arc(
                [
                    line[-1] + d * 0.005,
                    line[-1] + Z * 0.011,
                    line[-1] + Z * 0.022 - d * 0.008,
                ],
                lambda t: 0.008 * (1 - 0.967 * t),
                hand,
                jet,
                6,
            )
h.finish("The foreman's testimony")
counts = (114, 42, 82, 22, 94, 73)


def pose(name, t, p, key, beat):
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def weigh(*args):
        return beat("Attack", *(v / 82 for v in args))

    def size(label, x):
        bone = rig.pose.bones[label]
        bone.scale = (max(0.0001, x),) * 3
        bone.keyframe_insert("scale", frame=frame)

    breath = sin(p) * (name == "Idle")
    snort = beat("Idle", 0.187, 0.336, 0.419, 0.676)
    blink = beat("Idle", 0.221, 0.256, 0.271, 0.315) + beat(
        "Idle", 0.719, 0.757, 0.779, 0.821
    )
    step = sin(p) * (name == "Move")
    bob = sin(2 * p) * (name == "Move")
    tuck = weigh(1, 13, 17, 28)
    sight = weigh(11, 24, 28, 41)
    thrust = weigh(29, 43, 44, 61)
    clang = weigh(36, 43, 44, 54)
    settle = weigh(49, 59, 62, 82)
    rattle = weigh(41, 46, 49, 57) * sin(p * 9)
    wound = beat("Hit", 0, 0.231, 0.266, 0.764)
    sag = beat("Hit", 0.293, 0.618, 0.681, 1)
    nod = beat("Victory", 0, 0.213, 0.272, 0.55)
    feast = beat("Victory", 0.137, 0.46, 0.661, 0.948)
    bark = beat("Victory", 0.356, 0.484, 0.582, 0.763)
    slump = beat("Yield", 0, 0.411)
    kneel = beat("Yield", 0.324, 0.878)
    swing = (
        0.041 * breath
        + 0.167 * step
        + 0.138 * tuck
        - 0.191 * sight
        + 0.251 * thrust
        - 0.238 * settle
        + 0.041 * rattle
        - 0.295 * wound
        + 0.146 * sag
        + 0.126 * nod
        - 0.194 * feast
        + 0.146 * slump
        - 0.108 * kneel
    )
    shift = P(
        0.033 * step
        + 0.021 * tuck
        - 0.048 * thrust
        + 0.082 * wound
        - 0.037 * feast
        + 0.053 * kneel,
        0.011 * breath
        - 0.031 * tuck
        + 0.171 * thrust
        - 0.046 * settle
        - 0.103 * wound
        - 0.039 * slump
        - 0.037 * kneel,
        -0.013 * snort
        - 0.024 * abs(step)
        - 0.052 * tuck
        - 0.061 * thrust
        - 0.028 * settle
        - 0.051 * sag
        - 0.046 * nod
        - 0.043 * slump
        - 0.041 * kneel,
    )
    turn = Q(
        Z,
        0.077 * step
        - 0.094 * tuck
        + 0.048 * thrust
        - 0.136 * wound
        + 0.132 * feast
        - 0.093 * slump,
    )
    spine = Q(
        X,
        0.023 * breath
        + 0.046 * snort
        + 0.039 * bob
        + 0.088 * tuck
        - 0.146 * sight
        + 0.329 * thrust
        - 0.038 * settle
        - 0.191 * wound
        + 0.177 * sag
        + 0.143 * nod
        - 0.154 * feast
        + 0.116 * slump
        + 0.196 * kneel,
    ) @ Q(
        Z,
        -0.168 * step
        - 0.155 * tuck
        - 0.203 * thrust
        - 0.177 * settle
        - 0.161 * wound
        + 0.203 * feast
        + 0.172 * kneel,
    )
    headq = (
        Q(
            Z,
            0.149 * breath
            - 0.212 * snort
            + 0.077 * step
            + 0.118 * tuck
            - 0.238 * sight
            + 0.109 * thrust
            + 0.19 * settle
            + 0.218 * wound
            - 0.164 * feast
            + 0.208 * kneel,
        )
        @ Q(
            X,
            0.059 * breath
            + 0.17 * snort
            + 0.044 * bob
            + 0.117 * tuck
            + 0.174 * sight
            - 0.233 * thrust
            + 0.071 * settle
            + 0.021 * rattle
            - 0.227 * wound
            + 0.262 * sag
            + 0.199 * nod
            - 0.187 * bark
            + 0.174 * slump
            + 0.152 * kneel,
        )
        @ Q(
            Y,
            0.081 * snort
            - 0.083 * step
            + 0.114 * sight
            - 0.131 * clang
            + 0.263 * wound
            - 0.134 * feast
            + 0.129 * slump,
        )
    )
    key("Root")
    key("Pelvis", turn, shift)
    key("Chest", spine)
    key("Head", headq)
    key(
        "Jaw",
        Q(
            X,
            0.033 * breath
            + 0.073 * snort
            + 0.042 * bob
            + 0.134 * clang
            + 0.159 * wound
            + 0.144 * bark * (1 + 0.591 * sin(10 * p))
            + 0.073 * slump,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(X, swing * 0.561)
            @ Q(
                Y,
                s
                * (
                    0.086 * snort
                    + 0.14 * bob
                    + 0.292 * clang
                    - 0.168 * settle
                    + 0.239 * wound
                    + 0.267 * bark
                    - 0.117 * kneel
                ),
            ),
        )
        key(
            f"Lid.{s}",
            shift=-Z * 0.017 * (blink + 0.83 * wound + 0.65 * clang + 0.87 * slump),
        )
        a, b, c = legs[s]
        phase = (t + 0.5 * (s < 0)) % 1
        v = min(1, phase / 0.421)
        stride = (
            0.114
            * (2 * ease(v) - 1 if phase < 0.421 else 1 - 2 * (phase - 0.421) / 0.579)
            * (name == "Move")
        )
        lift = (
            0.068 * sin(pi * v) * (name == "Move")
            + 0.127 * wound * (s < 0)
            + 0.086 * nod * (s > 0)
        )
        target = c + P(
            0.087 * s * kneel,
            stride - 0.099 * slump * (s < 0) - 0.099 * wound * (s < 0),
            lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), target, P(0.153 * s, 1, 0)
        )
        key(f"Thigh.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Boot.{s}", v.inverted() @ Q(X, 0.781 * lift))
        key(
            f"Skirt.{s}",
            Q(
                X,
                -0.461 * max(0, stride)
                - 0.371 * lift
                - 0.073 * thrust
                - 0.031 * slump
                - 0.019 * kneel,
            )
            @ Q(Y, -s * (0.083 * thrust + 0.097 * kneel)),
        )
        a, b, c = arms[s]
        if s < 0:
            parent = turn @ spine
            shoulder = axis + shift + turn @ (chest - axis + spine @ (a - chest))
            aim = weigh(9, 27, 45, 66)
            reach = weigh(30, 43, 43, 59)
            orient = Q(
                Z,
                0.06 * breath
                - 0.247 * step
                - 0.226 * tuck
                - 0.031 * settle
                - 0.542 * wound
                + 0.174 * feast,
            ) @ Q(
                X,
                0.033 * breath
                + 0.066 * snort
                - 0.121 * step
                - 0.227 * tuck
                + 0.197 * settle
                + 0.292 * wound
                + 0.119 * sag
                - 0.176 * nod
                + 0.136 * feast
                + 0.732 * slump
                + 0.279 * kneel,
            )
            direction = P(0.086, 0.994, -0.048).normalized()
            line = forward.rotation_difference(direction)
            hand = orient.slerp(line, aim)
            target = (
                shoulder
                + parent @ (c - a)
                + P(
                    -0.034 * step - 0.051 * wound,
                    0.052 * breath + 0.089 * step - 0.036 * tuck + 0.089 * settle,
                    -0.057 * snort
                    + 0.028 * bob
                    - 0.064 * tuck
                    - 0.053 * settle
                    + 0.103 * feast
                    - 0.129 * slump,
                )
            )
            target = target.lerp(P(-0.151, 0.5, 1.471) - line @ (mount - c), aim)
            target = target.lerp(P(0, 2.14, 1.21) - line @ (end - c), reach)
            u, v, slide = solve(a, b, c, shoulder, target, P(-1, 0.098, -0.514))
            key(f"Arm.{s}", parent.inverted() @ u, parent.inverted() @ slide)
            key(f"Forearm.{s}", u.inverted() @ v)
            key(f"Hand.{s}", v.inverted() @ hand)
            key("Pipe")
            key("Bell mouth")
        else:
            u = Q(
                Y,
                -0.033 * breath
                - 0.182 * step
                - 0.089 * tuck
                - 0.119 * sight
                - 0.911 * thrust
                - 0.387 * wound
                - 0.13 * feast
                - 0.417 * kneel,
            ) @ Q(
                X,
                0.044 * breath
                - 0.181 * step
                - 0.173 * tuck
                - 0.491 * sight
                + 0.428 * thrust
                - 0.171 * settle
                + 0.252 * wound
                - 0.457 * feast
                + 0.129 * slump,
            )
            v = Q(
                X,
                0.037 * breath
                - 0.144 * snort
                + 0.091 * step
                - 0.268 * tuck
                + 0.037 * sight
                + 0.693 * thrust
                - 0.432 * wound
                - 0.314 * nod
                - 0.261 * feast
                + 0.191 * kneel,
            )
            hand = Q(Y, -0.43 * swing) @ Q(
                X, -0.27 * swing + 0.213 * wound - 0.288 * feast + 0.341 * kneel
            )
            key(f"Arm.{s}", u)
            key(f"Forearm.{s}", v)
            key(f"Hand.{s}", (turn @ spine @ u @ v).inverted() @ hand)
            key("Flask")
            key(
                "Bubble",
                Q(Z, 0.573 * swing),
                Z * (0.01 * sin(p) - 0.018 * wound + 0.024 * thrust)
                + X * 0.022 * swing,
            )
        key(f"Grip.{s}")
        key(f"Cuff.{s}", Q(X, 0.219 * swing))
    for i in range(6):
        wave = sin(p - 0.47 * i) - sin(-0.47 * i)
        sway = (
            wave * (0.039 * (name == "Idle") + 0.091 * (name == "Move") + 0.151 * feast)
            + 0.087 * tuck
            - 0.123 * sight
            + 0.148 * thrust
            + 0.083 * wound
            - 0.163 * slump
        )
        key(
            f"Brush.{i}",
            Q(Z, sway)
            @ Q(X, -0.341 * swing + 0.052 * wave - 0.106 * slump + 0.09 * sight),
        )


bake(rig, counts, pose)
