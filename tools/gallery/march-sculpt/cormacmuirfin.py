"""Cormac Muirfin • Bonded ring diver. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Cormac Muirfin", bpy.data.armatures.new("The bond")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(291816)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.079, 2.147))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.146, 0, 1.067))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.231, 0.003 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.279, 0, 1.651))
    elbow = V((s * 0.463, -0.083, 1.421))
    wrist = V((-0.522, -0.134, 1.079)) if s < 0 else V((0.502, -0.363, 1.854))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.211 * s * X, root + 0.325 * s * X - 0.462 * Z, "Root")
    t = wrist + 0.071 * F - 0.041 * Z if s < 0 else wrist + 0.069 * F + 0.167 * Z
    joint("Line" if s < 0 else "Band", t, t + 0.135 * Z, f"Hand.{s}")
    q = V((s * 0.214, -0.151, 1.191))
    joint(f"Tie.{s}", q, q - 0.423 * Z, "Root")
jaw = head + 0.066 * F - 0.021 * Z
joint("Mandible", jaw, jaw + 0.264 * F, "Head")
c = V((0, -2.072, 0.046))
joint("Tide", c, c + 0.34 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/cormac_muirfin.png"
)
panel = mesh.front = paint(
    "Net coat", painting if painting.is_file() else Path("cormac_muirfin.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.016, 0.013, 0.027), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.006, 0.005, 0.009), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.194, 0.161, 0.126), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
iron = finish("White steel", (0.512, 0.531, 0.581), 0.89, 0.231)
chalk = finish("Chalk", (0.692, 0.557, 0.443), 0.028, 0.686)
cedar = finish("Cedar cut", (0.351, 0.138, 0.033), 0.037, 0.648)
reed = finish("Split rush", (0.142, 0.078, 0.031), 0.017, 0.837)
scour = finish("Cedar stain", (0.436, 0.332, 0.203), rough=0.711)
blush = finish("Soft crease", (0.113, 0.034, 0.021), rough=0.914)
nail = finish("Shell", (0.349, 0.171, 0.113), rough=0.611)
sock = finish("Lost wool", (0.326, 0.013, 0.008), rough=0.911)
rib = finish("Spun wool", (0.493, 0.024, 0.009), rough=0.867)
blue = finish("Night teal", (0.008, 0.031, 0.046), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (1, 0.581, 0.081), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Mussel", (0.014, 0.031, 0.023), rough=0.896)
wine = finish("Port", (0.151, 0.011, 0.023), rough=0.638)
warm = finish("Tomorrow", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Tidal light", (0.029, 0.741, 0.717), 0.017, 0.501, 2.281)
iris = finish("Malachite", (0.021, 0.309, 0.084), 0.137, 0.211, 0.394)
pupil = finish("Pitch", (0.001, 0.003, 0.002), 0.171, 0.146)
gular = finish("Yellow cheek", (0.941, 0.392, 0.007), 0.029, 0.738)
quill = finish("Seaslick", (0.019, 0.021, 0.031), 0.247, 0.488)
ivory = finish("Ivory", (0.677, 0.532, 0.376), 0.056, 0.441)


def uv(x, y):
    return (x / 1024, 1 - y / 1536)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000564


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


# The neck follows a shallow S rather than pivoting on the collar seam.
def nape(t):
    return path(
        [
            V((0, 0, 1.679)),
            V((0, -0.076, 1.797)),
            V((0, 0.042, 1.975)),
            head + 0.026 * Y,
        ],
        t,
    )


def neck(t):
    return mix("Chest", "Head", ease((t - 0.339) / 0.511))


tube(
    nape,
    lambda t: 0.107 - 0.032 * sin(t * pi) + 0.014 * cos(t * 7),
    neck,
    quill,
    39,
    21,
)
for j in range(12):
    for i in range(13):
        a = (i + j * 0.43) * tau / 13
        d = sin(a) * X + cos(a) * Y
        e = cos(a) * X - sin(a) * Y
        t = 0.167 + j * 0.067
        p = nape(t) + (0.103 - 0.031 * sin(t * pi) + 0.014 * cos(t * 7)) * d
        oval(
            p,
            0.019 * e,
            0.011 * d,
            0.047 * Z - 0.019 * d,
            hair if i % 4 else quill,
            neck(t),
            9,
            6,
        )
oval(head, 0.117 * X, 0.168 * Y, 0.093 * Z, hair, H, 32, 21)
oval(head + 0.057 * F - 0.032 * Z, 0.096 * X, 0.119 * Y, 0.081 * Z, quill, H, 31, 17)
for s in sides:
    for i in range(26):
        p = head + 0.047 * Z + 0.061 * s * X + 0.034 * F
        q = head + rand(0.077, 0.117) * s * X + rand(0.062, 0.137) * Z + 0.099 * Y
        r = (
            head
            + rand(0.051, 0.144) * s * X
            + rand(0.149, 0.274) * Y
            + rand(-0.151, 0.081) * Z
        )
        arc(
            [p, q, r], lambda t: 0.016 * (1.043 - t), H, quill if i % 4 else hair, 19, 6
        )
    oval(
        head + 0.079 * s * X + 0.074 * F - 0.041 * Z,
        0.023 * X,
        0.091 * Y,
        0.044 * Z,
        gular,
        H,
        21,
        13,
    )
    for i in range(9):
        p = head + (0.106 - 0.002 * i) * s * X + 0.057 * F + (0.003 - 0.006 * i) * Z
        arc(
            [p, p + 0.046 * Y + 0.016 * s * X - 0.019 * Z, p + 0.081 * Y - 0.024 * Z],
            lambda t: 0.008 * (1.01 - t),
            H,
            linen,
            9,
            5,
        )
    d = 0.817 * s * X + 0.576 * F
    e = 0.576 * X - 0.817 * s * F
    p = head + 0.089 * s * X + 0.086 * F + 0.019 * Z
    oval(p, 0.029 * d, 0.037 * e, 0.029 * Z, scour, H, 18, 13)
    q = p + 0.016 * d
    oval(q, 0.019 * d, 0.026 * e, 0.024 * Z, iris, H, 23, 15)
    oval(q + 0.016 * d, 0.008 * d, 0.013 * e, 0.013 * Z, pupil, H, 19, 13)
    bead(q + 0.022 * d + 0.007 * Z - 0.003 * X, 0.0037, H, pearl)
    arc(
        [
            p + 0.041 * Y + 0.033 * Z,
            p + 0.021 * d + 0.034 * Z,
            p + 0.061 * F + 0.011 * Z,
        ],
        lambda t: 0.014 * (1.17 - t),
        H,
        quill,
    )
under = group("Mandible")


def beak(t, v, bottom):
    y, z, r, h = profile(
        (
            [
                (0.083, -0.031, 0.071, 0.033),
                (0.161, -0.041, 0.056, 0.027),
                (0.276, -0.029, 0.032, 0.014),
                (0.362, -0.031, 0.019, 0.009),
                (0.383, -0.037, 0.003, 0.003),
            ]
            if bottom
            else [
                (0.093, 0.009, 0.069, 0.036),
                (0.179, 0.002, 0.051, 0.021),
                (0.293, -0.003, 0.027, 0.014),
                (0.361, -0.006, 0.021, 0.016),
                (0.391, -0.023, 0.014, 0.014),
                (0.398, -0.051, 0.002, 0.002),
            ]
        ),
        t,
    )
    return head + y * F + (z + h * cos(tau * v)) * Z + r * sin(tau * v) * X


for lower in [False, True]:
    w = under if lower else H
    grid(27, 23, lambda t, v: (beak(t, v, lower), w, (t, v)), ivory)
    for s in sides:
        tube(
            lambda t: beak(t, 0.25 * s, lower),
            lambda t: 0.0036 * (1.019 - t),
            w,
            scour if lower else ash,
            22,
            5,
        )
for s in sides:
    tube(
        lambda t: beak(0.21 + 0.239 * t, 0.24 * s, False),
        lambda t: 0.003 * sin(pi * t),
        H,
        fold,
        13,
        5,
    )


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.391, 0.316, 0.642),
            (0.377, 0.289, 0.816),
            (0.311, 0.256, 1.017),
            (0.243, 0.206, 1.193),
            (0.246, 0.209, 1.311),
            (0.279, 0.206, 1.475),
            (0.308, 0.189, 1.651),
            (0.101, 0.107, 1.764),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.379:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.203))
    return mix("Root", "Chest", ease((t - 0.381) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(698 + 19 * sin(tau * v), 878 - 142 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    blue,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, linen, 46, 7)
for j in range(7):
    bead(gown(0.179 + 0.097 * j, 0, 0.013), 0.012, gw(0.179 + 0.097 * j, 0), brass)
for j in range(5):
    tube(
        lambda v: gown(0.406 + 0.013 * j + 0.021 * sin(tau * v + j), tau * v, 0.039),
        0.021,
        waist,
        wine,
        48,
        7,
    )
tube(
    lambda v: gown(0.394 + 0.016 * sin(tau * v), tau * v, 0.041),
    0.022,
    waist,
    tar,
    51,
    6,
)
ring(gown(0.397, 0.176, 0.059), 0.051 * X, 0.037 * Z, 0.008, waist, brass, 8, 6)
# Fishing net. Bands hang below alternating knots, even round the back.
for row in range(6):
    t = 0.056 + row * 0.129
    for i in range(12):
        a = tau * (i + 0.5 * (row % 2)) / 12
        p = gown(t, a, 0.023)
        w = gw(t, a)
        bead(p, 0.016, w, reed)
        if row < 5:
            for s in sides:
                tube(
                    lambda u: gown(t + 0.129 * u, a + s * pi * u / 12, 0.024),
                    0.008,
                    lambda u: gw(t + 0.129 * u, a + s * pi * u / 12),
                    reed,
                    9,
                    5,
                )
        if (i + row) % 3 != 2 and row != 3:
            e = cos(a) * X - sin(a) * F
            d = sin(a) * X + cos(a) * F
            ring(
                p - 0.034 * Z + 0.017 * d,
                0.027 * e,
                0.034 * Z,
                0.006,
                w,
                gilt if i % 4 else silver,
                15,
                6,
            )
for s in sides:
    grid(
        9,
        33,
        lambda t, v: (
            gown(0.841 + 0.119 * t, s * (0.719 + 2.409 * v), 0.023 + 0.017 * t)
            + 0.081 * t * Z,
            torso,
            (t, v),
        ),
        plum,
    )
    tube(
        lambda v: gown(0.961, s * (0.719 + 2.409 * v), 0.039) + 0.081 * Z,
        0.008,
        torso,
        scour,
        36,
        6,
    )
    for j in range(2):

        def tie(t, v):
            return (
                V(
                    (
                        0.243 + 0.034 * s + 0.063 * t,
                        -0.197 - 0.104 * t + 0.018 * cos(t * 13 + j),
                        1.211 - (0.462 + 0.111 * j) * t,
                    )
                )
                + (0.059 + 0.017 * j) * (v - 0.5) * X
            )

        grid(23, 7, lambda t, v: (tie(t, v), group(f"Tie.{s}"), (t, v)), wine)
p = V((-0.209, -0.253, 1.064))
oval(p, 0.093 * X, 0.076 * Y, 0.131 * Z, tar, waist, 19, 11)
arc(
    [p + 0.071 * Z, p + 0.079 * F + 0.036 * Z, p + 0.076 * F - 0.021 * Z],
    0.017,
    waist,
    reed,
)
ring(p + 0.093 * F, 0.027 * X, 0.029 * Z, 0.004, waist, brass, 8, 5)
for i in range(2):
    q = p + 0.113 * X + 0.059 * i * X
    arc([q + 0.114 * Z, q], 0.009, waist, tar)
    oval(q, 0.026 * X, 0.027 * Y, 0.051 * Z, charcoal, waist, 16, 8)


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        plum if upper.startswith("Arm.") else panel,
    )
    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.127, 0.144, 0.146, 0.137, 0.106, 0.073, 0.047, 0.039, 0.043],
        lambda u, v: uv(392 + 32 * sin(tau * v), 1041 + 118 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    oval(h + 0.041 * F - 0.09 * Z, 0.061 * X, 0.067 * Y, 0.0206 * Z, skin, shoe, 23, 10)
    oval(h, 0.044 * X, 0.048 * Y, 0.057 * Z, skin, shoe, 15, 10)

    def toe(t, j):
        return (
            h
            + t * (0.142 * (j - 1) * X + (0.292 - 0.041 * (j - 1) ** 2) * F)
            - (0.083 + 0.009 * t) * Z
        )

    arc([h + 0.089 * Z, h, h + 0.047 * F - 0.063 * Z], 0.037, shoe, skin, 16, 9)
    for j in range(3):
        if j < 2:
            grid(
                13,
                7,
                lambda t, v: (
                    toe(t * (1 - 0.106 * sin(pi * v)), j + v) + 0.014 * sin(pi * v) * Z,
                    shoe,
                    (t, v),
                ),
                quill,
            )
        tube(lambda t: toe(t, j), lambda t: 0.026 - 0.014 * t, shoe, skin, 18, 8)
        p = toe(1, j)
        arc(
            [p, p + 0.017 * F + 0.011 * Z, p + 0.039 * F - 0.017 * Z],
            lambda t: 0.011 * (1.031 - t),
            shoe,
            pupil,
        )
    arc(
        [h - 0.066 * Z, h + 0.086 * Y - 0.089 * Z],
        lambda t: 0.023 * (1.09 - t),
        shoe,
        skin,
    )

    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.127, 0.129, 0.117, 0.116, 0.109, 0.113, 0.107, 0.071, 0.049],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.138 * X, 0.137 * Y, 0.121 * Z, group(upper), (357, 384))
    w = group(f"Hand.{s}")
    u = group(f"Arm.{s}")
    for i in range(27):
        a0 = i * 2.4
        d = cos(a0) * s * X + sin(a0) * F
        e = cos(a0) * F - sin(a0) * s * X
        p = a + 0.119 * d + (0.133 - 0.006 * i) * Z

        def scale(t, v):
            return (
                p
                + 0.097 * t * d
                - 0.151 * t * Z
                + 0.046 * (2 * v - 1) * sin(pi * t) ** 0.811 * e
                + 0.016 * sin(pi * v) * Z
            )

        grid(10, 6, lambda t, v: (scale(t, v), u, (t, v)), quill if i % 4 else hair)
        tube(lambda t: scale(t, 1), 0.0017, u, brass, 9, 4)
    for t in [0.596, 0.663, 0.714, 0.846, 0.891]:
        tube(lambda v: sleeve(t, v), 0.011, sw(t), plum if t < 0.846 else reed, 32, 6)
    if s < 0:
        p = h + 0.071 * F - 0.041 * Z
        oval(h + 0.037 * F, 0.049 * X, 0.066 * Y, 0.041 * Z, skin, w, 15, 11)
        for j in range(4):
            q = p + 0.023 * (j - 1.5) * X
            arc(
                [
                    q + 0.047 * Y + 0.037 * Z,
                    q + 0.054 * Z,
                    q + 0.046 * F + 0.013 * Z,
                    q + 0.036 * F - 0.021 * Z,
                    q - 0.027 * Z,
                ],
                lambda t: 0.015 * (1.1 - 0.679 * t),
                w,
                skin,
            )
        arc(
            [h + 0.031 * X, p + 0.064 * X + 0.022 * Z, p + 0.024 * X - 0.021 * Z],
            0.017,
            w,
            skin,
        )
        rope = group("Line")
        for j in range(9):
            a0 = j * 0.692
            r = 0.223 + 0.051 * sin(a0)
            center = p - r * Z + 0.029 * cos(a0) * X + 0.027 * sin(a0) * F

            def line(t):
                a = tau * t
                return (
                    center
                    + r * cos(a) * Z
                    + 0.117 * sin(a) * X
                    + 0.026 * sin(2 * a + a0) * F
                )

            tube(line, 0.015, rope, reed, 42, 7)
            tube(
                lambda t: line(t) + 0.014 * (X * sin(81 * t) + F * cos(81 * t)),
                0.003,
                rope,
                scour,
                91,
                4,
            )
        arc(
            [p, p + 0.161 * F - 0.241 * Z, p + 0.147 * F - 0.474 * Z, p - 0.619 * Z],
            0.013,
            rope,
            reed,
            27,
            7,
        )
    else:
        p = h + 0.069 * F + 0.167 * Z
        oval(h + 0.071 * Z, 0.051 * X, 0.043 * Y, 0.089 * Z, skin, w, 17, 9)
        arc([h + 0.042 * Z, p - 0.071 * X - 0.068 * Z, p - 0.049 * X], 0.015, w, skin)
        arc(
            [h + 0.107 * Z, p + 0.061 * X - 0.021 * Z, p + 0.046 * X + 0.017 * Z],
            0.014,
            w,
            skin,
        )
        for j in range(3):
            arc(
                [
                    h + 0.079 * Z,
                    p + (0.051 + 0.019 * j) * X + 0.021 * F - 0.066 * Z,
                    p + 0.036 * X - 0.041 * Z,
                ],
                0.012,
                w,
                skin,
            )
        ring(p, 0.047 * X, 0.047 * Z, 0.009, group("Band"), warm, 29, 9)
        ring(p + 0.009 * F, 0.047 * X, 0.047 * Z, 0.003, group("Band"), gilt, 29, 7)

p = V((0, -2.072, 0.046))
w = group("Tide")
for j in range(7):
    r = 0.557 - 0.037 * j
    ring(p + j * 0.077 * Z, r * X, r * Y, 0.006, w, cold, 39, 5)
ring(p + 0.539 * Z, 0.273 * X, 0.273 * Y, 0.019, w, warm, 39, 6)
for i in range(19):
    a = i * tau / 19
    bead(
        p + 0.271 * (sin(a) * X + cos(a) * Y) + (0.611 + 0.097 * sin(4 * a)) * Z,
        0.021,
        w,
        cold,
    )

mesh.finish("The bond")
counts = dict(Idle=135, Move=61, Attack=102, Hit=31, Victory=127, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 102, b / 102, c / 102, d / 102)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(1, 13, 16, 27)
    rise = cue(12, 24, 27, 37)
    draw = cue(34, 54, 58, 71)
    close = cue(56, 66, 69, 83)
    stagger = cue(66, 79, 83, 101)
    knock = beat("Hit", 0.009, 0.193, 0.243, 0.689)
    catch = beat("Hit", 0.202, 0.419, 0.516, 0.951)
    recognise = beat("Victory", 0.037, 0.279, 0.683, 0.968)
    lift = beat("Victory", 0.261, 0.539, 0.67, 0.867)
    grieve = beat("Yield", 0.049, 0.601)
    fall = beat("Yield", 0.294, 0.953)
    shift = V(
        (
            0.017 * sin(p)
            + 0.047 * walk * cos(p)
            - 0.035 * trace
            + 0.094 * listen
            - 0.061 * rise
            - 0.067 * draw
            + 0.083 * close
            + 0.07 * knock
            - 0.069 * fall,
            0.011 * cos(p)
            + 0.049 * listen
            + 0.059 * rise
            - 0.231 * draw
            - 0.131 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.063 * draw
            - 0.051 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.199 * cos(phase) * Y + 0.148 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.244 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.016 * sin(p)
                    + 0.107 * walk
                    + 0.111 * listen
                    + 0.097 * close
                    + 0.086 * knock
                    + 0.077 * grieve
                ),
            )
            @ Q(X, -0.027 - 0.149 * walk * cos(phase) - 0.063 * draw - 0.116 * grieve),
        )
    key(
        "Hem",
        Q(
            X,
            -0.039
            - 0.233 * walk
            - 0.061 * listen
            - 0.081 * close
            - 0.114 * knock
            - 0.206 * fall,
        ),
    )
    turn = Q(
        Z,
        0.029 * sin(p)
        + 0.133 * walk * cos(p)
        + 0.143 * trace
        - 0.149 * press
        - 0.296 * listen
        - 0.407 * rise
        + -0.327 * draw
        + 0.176 * close
        + 0.127 * stagger
        - 0.323 * knock
        + 0.21 * recognise
        - 0.137 * grieve,
    ) @ Q(
        X,
        0.014 * cos(p)
        + 0.089 * walk
        + 0.067 * trace
        + 0.093 * listen
        - 0.126 * rise
        + +0.176 * draw
        + 0.064 * close
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.219 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.371
            + 0.119 * sin(p)
            - 0.196 * walk
            + 0.211 * trace
            - 0.614 * press
            - 0.319 * listen
            + 0.146 * rise
            - 0.109 * draw
            - 0.593 * close
            + 0.129 * knock
            - 0.179 * recognise
            + 0.136 * lift
            - 0.63 * fall,
        )
        @ Q(
            X,
            0.077 * cos(p)
            + 0.146 * walk
            + 0.034 * trace
            + 0.217 * press
            + 0.071 * listen
            - 0.193 * rise
            + 0.086 * draw
            + 0.211 * close
            - 0.163 * knock
            - 0.176 * recognise
            + 0.266 * fall,
        )
        @ Q(
            Y,
            0.066 * sin(p)
            + 0.184 * trace
            - 0.213 * press
            + 0.316 * listen
            - 0.191 * draw
            + 0.291 * knock,
        ),
    )
    key(
        "Mandible",
        Q(
            X,
            0.029
            + 0.016 * cos(p)
            + 0.061 * press
            + 0.107 * rise
            + 0.316 * draw
            + 0.129 * knock
            + 0.276 * lift
            + 0.167 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.016 * cos(p)
                    - 0.094 * walk
                    - 0.093 * trace
                    + 0.127 * press
                    - 0.247 * listen
                    + 0.223 * rise
                    - 0.39 * draw
                    + 0.116 * close
                    + 0.154 * knock
                    - 0.126 * recognise
                    + 0.081 * lift
                    + 0.123 * fall,
                    -0.127 * walk * cos(p)
                    - 0.114 * trace
                    + 0.076 * press
                    - 0.146 * listen
                    + 0.127 * rise
                    - 0.471 * draw
                    - 0.031 * close
                    + 0.117 * knock
                    - 0.166 * catch
                    - 0.178 * recognise
                    - 0.119 * fall,
                    0.034 * sin(p)
                    - 0.361 * walk
                    + 0.029 * trace
                    - 0.116 * press
                    - 0.237 * listen
                    + 0.215 * rise
                    - 0.56 * draw
                    - 0.206 * close
                    - 0.224 * stagger
                    + 0.086 * knock
                    + 0.077 * recognise
                    + 0.171 * lift
                    - 0.674 * grieve,
                )
            )
            tilt = Q(
                Y,
                0.103 * cos(p)
                + 0.161 * walk
                + 0.214 * press
                - 0.137 * rise
                + 0.211 * draw
                + 0.274 * knock
                - 0.361 * recognise
                + 0.411 * fall,
            )
        else:
            goal = h + V(
                (
                    -0.086 * walk
                    + 0.037 * trace
                    - 0.151 * press
                    + 0.276 * listen
                    - 0.073 * rise
                    - 0.22 * draw
                    + 0.103 * close
                    - 0.139 * knock
                    + 0.131 * recognise
                    - 0.086 * lift
                    - 0.116 * fall,
                    0.139 * walk * cos(p)
                    - 0.119 * trace
                    - 0.118 * press
                    - 0.384 * listen
                    + 0.077 * rise
                    - 0.311 * draw
                    - 0.241 * close
                    - 0.046 * knock
                    - 0.419 * recognise
                    + 0.081 * lift
                    - 0.171 * grieve,
                    0.022 * cos(p)
                    + 0.097 * walk
                    + 0.091 * trace
                    + 0.173 * press
                    + 0.621 * listen
                    + 0.221 * rise
                    + 0.319 * draw
                    + 0.126 * close
                    + 0.116 * knock
                    + 0.474 * recognise
                    + 0.247 * lift
                    - 0.043 * grieve,
                )
            )
            tilt = Q(
                Y,
                0.139
                + 0.086 * sin(p)
                + 0.231 * walk * sin(p)
                - 0.207 * press
                - 0.121 * listen
                + 0.124 * rise
                + 0.169 * draw
                + 0.251 * close
                + 0.337 * knock
                - 0.174 * lift,
            ) @ Q(
                X,
                -0.063
                + 0.061 * sin(p)
                - 0.127 * walk
                - 0.196 * rise
                - 0.217 * close
                - 0.173 * fall,
            )
        rot = Q(
            Y, s * (0.077 * sin(p) - 0.147 * press + 0.173 * knock - 0.119 * draw)
        ) @ Q(
            X,
            0.079 * cos(p)
            + 0.106 * walk
            + 0.165 * listen
            - 0.219 * rise
            + 0.317 * draw
            - 0.183 * recognise
            + 0.139 * fall,
        )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.721 * s * X + 0.197 * Y - 0.79 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key("Band" if s > 0 else "Line", rot.inverted() @ tilt)
        key(
            f"Tie.{s}",
            Q(
                X,
                -0.161
                + 0.071 * cos(p + s)
                - 0.19 * walk
                - 0.113 * draw
                - 0.077 * close
                - 0.116 * fall,
            )
            @ Q(Y, -0.056 * s + 0.111 * sin(p) + 0.144 * draw - 0.123 * close),
        )
    key("Tide", Q(), -shift)
    b = rig.pose.bones["Tide"]
    b.scale = (0.0002 + 0.9998 * cue(48, 56, 61, 74),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
