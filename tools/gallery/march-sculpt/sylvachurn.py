"""Sylva Churn • Bedstead joiner. Blender 4.3 -- model.glb."""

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
    "Sylva Churn", bpy.data.armatures.new("Headboard")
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
rng = random.Random(425127)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.129, 0, 1.05))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.179, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.247, 0, 1.647))
    elbow = V((s * 0.429, -0.011, 1.363))
    wrist = V((-0.502, -0.289, 1.038)) if s < 0 else V((0.558, -0.283, 1.566))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    t = V((0.113 * s, 0.217, 1.09))
    joint(f"Tail.{s}", t, t + 0.573 * Y - 0.683 * Z, "Root")
bill = head + V((0, -0.139, -0.046))
joint("Bill", bill, bill + 0.271 * F, "Head")
mallet = arms[-1][2] + 0.093 * F
joint("Mallet", mallet, mallet + 0.238 * F, "Hand.-1")
pin = arms[1][2] + 0.081 * F + 0.089 * Z
joint("Nail", pin, pin + 0.057 * Z, "Hand.1")
mortise = V((0, -2.019, 0.045))
joint("Mortise", mortise, mortise + 0.321 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/sylva_churn.png"
)
panel = mesh.front = paint(
    "Abbey stain", painting if painting.is_file() else Path("sylva_churn.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.193, 0.074, 0.038), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.013, 0.007, 0.009), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.194, 0.161, 0.126), rough=0.784)
olive = finish("Leaf green", (0.139, 0.137, 0.022), rough=0.851)
olive2 = finish("Willow", (0.076, 0.098, 0.018), rough=0.616)
lime = finish("Pollen", (0.311, 0.244, 0.047), rough=0.687)
indigo = finish("Woad", (0.033, 0.046, 0.067), rough=0.907)
coal = finish("Ink mask", (0.009, 0.006, 0.007), rough=0.713)
bone = finish("Shell", (0.456, 0.339, 0.201), rough=0.548)
cream = finish("Pearl", (0.718, 0.601, 0.393), rough=0.427)
grey = finish("Scales", (0.127, 0.093, 0.069), rough=0.773)
iris = finish("Wax", (0.759, 0.408, 0.067), rough=0.324)
pupil = finish("Lens", (0.002, 0.001, 0.003), rough=0.146)
red = finish("Crimson", (0.377, 0.008, 0.004), rough=0.763)
oxblood = finish("Wine", (0.138, 0.003, 0.004), rough=0.766)
glint = finish("Spark", (0.923, 0.804, 0.556), rough=0.261, glow=0.494)
beak = finish("Chisel", (0.261, 0.219, 0.177), rough=0.427)
gilt = finish("Boxwood", (0.422, 0.194, 0.047), rough=0.629)
ruler = finish("Rule", (0.577, 0.328, 0.103), rough=0.619)
tar = finish("Oiled boot", (0.058, 0.023, 0.013), rough=0.691)
brass = finish("Tarnish", (0.416, 0.233, 0.089), 0.732, 0.321)
wire = finish("Cut nail", (0.551, 0.512, 0.493), 0.819, 0.331)
hot = finish("Candlelight", (0.933, 0.461, 0.138), 0.026, 0.491, 2.146)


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


# Barbs converge on an offset rachis with a ridge catching the key light.
def quill(p, q, wid, axis, w, m, bow=0, vein=False):
    normal = (q - p).cross(axis).normalized()

    def vane(u, v):
        d = sin(pi * u) ** 0.711
        return (
            p.lerp(q, u)
            + wid * (v * 2 - 1) * d * (1.31 - u * 0.718) * axis
            + normal * d * (bow + 0.271 * wid * (1 - abs(2 * v - 1)))
        )

    grid(8, 4, lambda u, v: (vane(u, v), w, (u, v)), m)
    if vein:
        tube(lambda t: vane(t, 0.5), lambda t: 0.002 * (1 - t), w, ash, 11, 4)


oval(head + 0.027 * Y, 0.145 * X, 0.164 * Y, 0.143 * Z, olive, H, 32, 24)
oval(head + 0.012 * Y - 0.076 * Z, 0.115 * X, 0.131 * Y, 0.133 * Z, bone, H, 26, 16)
oval(head + 0.037 * Y - 0.191 * Z, 0.112 * X, 0.117 * Y, 0.183 * Z, bone, torso, 24, 14)
for i in range(73):
    a = rand(-1.37, 1.37)
    d = cos(a) * F + sin(a) * X
    b = cos(a) * X - sin(a) * F
    p = head + 0.093 * d - 0.103 * Z
    q = p + rand(0.017, 0.056) * d + 0.061 * Y - rand(0.106, 0.193) * Z
    quill(p, q, 0.021, b, torso, rng.choice([bone, ash, bone, cream]), -0.008)
# Separate upper and lower blade, with a raised culmen and dark cutting line.
for j in [1, -1]:
    w = H if j == 1 else group("Bill")

    def blade(t, v):
        a = (v - 0.5) * pi
        return (
            head
            + (0.093 + 0.361 * t) * F
            + (0.094 - 0.092 * t) * sin(a) * X
            + (
                -0.026
                - 0.076 * t
                + 0.013 * sin(pi * t)
                + j * (0.002 + (0.089 if j > 0 else 0.051) * cos(a) * (1 - t) ** 1.33)
            )
            * Z
        )

    grid(26, 18, lambda t, v: (blade(t, v), w, (t, v)), beak if j > 0 else bone)
    grid(19, 7, lambda t, v: (blade(t, 0).lerp(blade(t, 1), v), w, (t, v)), coal)
    for k in range(5):
        tube(
            lambda t: blade(t, 0.5 + 0.169 * k if k < 3 else 0.5 - 0.169 * (k - 2)),
            lambda t: 0.0024 * sin(t * pi),
            w,
            cream if k == 0 else ash,
            16,
            5,
        )
    for i in [0, 1]:
        tube(lambda t: blade(t, i), 0.0015, w, coal, 16, 5)
    if j > 0:
        for s in sides:
            p = blade(0.248, 0.5 + s * 0.246)
            oval(p, 0.008 * X, 0.027 * Y + 0.005 * Z, 0.003 * Z, coal, H, 14, 7)
for s in sides:
    d = 0.805 * s * X + 0.594 * F
    b = 0.594 * s * X + 0.805 * Y
    c = head + 0.144 * d + 0.011 * Z
    oval(c - 0.018 * d, 0.121 * b, 0.041 * d, 0.061 * Z, coal, H, 22, 14)
    oval(
        c - 0.073 * Z + 0.011 * b - 0.044 * d,
        0.088 * b,
        0.049 * d,
        0.049 * Z,
        bone,
        H,
        23,
        16,
    )
    for i in range(61):
        a = rand(-1, 1)
        p = c + 0.014 * d + 0.024 * a * Z + 0.011 * b
        q = p + rand(0.059, 0.144) * b - 0.067 * d + (0.039 * a - 0.024) * Z
        quill(
            p,
            q,
            0.011,
            Z,
            H,
            rng.choice([cream, ash, bone]) if a < -0.44 else coal,
            0.009,
        )
    for j in range(11):
        p = c - 0.119 * b - 0.037 * Z + 0.006 * d + 0.002 * j * Z
        q = c + 0.013 * b - 0.074 * Z + 0.004 * j * Z + 0.003 * d
        quill(p, q, 0.017, Z, H, red if 3 <= j <= 5 else coal, 0.016 * s)
    c += 0.019 * d
    oval(c, 0.041 * b, 0.019 * d, 0.039 * Z, coal, H, 28, 15)
    ring(c + 0.013 * d, 0.032 * b, 0.031 * Z, 0.004, H, grey)
    oval(c + 0.014 * d, 0.029 * b, 0.01 * d, 0.028 * Z, iris, H, 27, 14)
    oval(c + 0.019 * d - 0.003 * b, 0.018 * b, 0.011 * d, 0.018 * Z, pupil, H, 27, 14)
    bead(c + 0.029 * d + 0.01 * Z - 0.008 * b, 0.0048, H, glint)
    bead(c + 0.029 * d - 0.009 * Z + 0.005 * b, 0.0019, H, glint)
    for i in range(24):
        p = c - 0.082 * b - 0.049 * d + (0.026 + 0.0012 * i) * Z
        q = c + 0.117 * b - 0.051 * d + (0.026 + 0.002 * i) * Z
        arc(
            [p, c + 0.046 * Z - 0.015 * d + 0.0016 * i * Z, q],
            lambda t: 0.005 * sin(pi * t) ** 0.52,
            H,
            lime if i % 4 == 0 else olive,
            13,
            5,
        )
# The swept crest is layered from the poll to the forehead.
oval(head + 0.094 * Z + 0.042 * Y, 0.105 * X, 0.145 * Y, 0.057 * Z, oxblood, H, 26, 14)
for i in range(87):
    x = rand(-0.109, 0.109)
    p = head + x * X - 0.106 * Y + (0.098 - 0.024 * (x / 0.109) ** 2) * Z
    q = (
        head
        + (0.861 * x) * X
        + rand(0.163, 0.243) * Y
        + (0.168 + rand(-0.043, 0.056) - 0.096 * (x / 0.116) ** 2) * Z
    )
    mid = p.lerp(q, 0.421) + 0.053 * Z
    arc(
        [p, mid, q],
        lambda t: 0.028 * sin(pi * t) ** 0.47 * (1.03 - t) ** 0.697,
        H,
        red if i % 3 else oxblood,
        13,
        6,
    )
# Merge the barbs into the nape and join the red cap to an olive brow.
for i in range(81):
    a = rand(-1.2, 1.2)
    p = head + 0.128 * sin(a) * X - 0.123 * cos(a) * Y + 0.067 * Z
    q = p + 0.054 * Y + 0.051 * Z
    arc(
        [p, p.lerp(q, 0.41) + 0.003 * Z, q],
        lambda t: 0.008 * sin(pi * t) ** 0.61,
        H,
        rng.choice([lime, olive, olive2]),
        7,
        5,
    )
for i in range(97):
    a = rand(-1.391, 1.391)
    d = sin(a) * X + cos(a) * Y
    p = head + 0.152 * d + 0.011 * Y + 0.053 * Z
    q = head + 0.101 * d + 0.034 * Y - rand(0.117, 0.157) * Z
    quill(
        p,
        q,
        0.028,
        cos(a) * X - sin(a) * Y,
        H,
        rng.choice([olive2, olive, olive, lime]),
        -0.013,
    )
for s in sides:
    for i in range(23):
        z = rand(-0.095, -0.031)
        p = head + 0.112 * s * X + 0.074 * F + z * Z
        q = p + 0.107 * Y + rand(-0.021, 0.018) * X - 0.023 * Z
        quill(p, q, 0.015, Z, H, bone if i % 3 else ash, s * 0.008)
for i in range(43):
    a = rand(-1.25, 1.25)
    p = (
        head
        + 0.105 * sin(a) * X
        - (0.127 * cos(a)) * Y
        + (0.093 - 0.012 * abs(sin(a))) * Z
    )
    q = head + 0.098 * sin(a) * X + 0.125 * Y + (0.217 - 0.054 * abs(sin(a))) * Z
    arc(
        [p, p + 0.031 * Y + 0.039 * Z, p.lerp(q, 0.53) + 0.024 * Z, q],
        lambda t: 0.012 * sin(pi * t) ** 0.52,
        H,
        red if i % 3 else oxblood,
        12,
        5,
    )


# Split wool skirt under an uneven leather joiner’s apron.
def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.383, 0.331, 0.394),
            (0.381, 0.329, 0.519),
            (0.389, 0.336, 0.742),
            (0.321, 0.274, 1.036),
            (0.242, 0.193, 1.281),
            (0.289, 0.223, 1.483),
            (0.284, 0.187, 1.623),
            (0.101, 0.107, 1.764),
        ],
        t,
    )
    r = (0.023 * sin(17 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.557:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.339))
    return mix("Root", "Chest", ease((t - 0.552) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(321 + 21 * sin(tau * v), 1191 - 71 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    indigo,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, indigo, 46, 7)


def apron(t, v):
    a = (v - 0.5) * (3.942 - 2.461 * t**3)
    u = (
        0.094
        + 0.699 * t
        + 0.161 * exp(-(((v - 0.646) / 0.069) ** 2)) * (1 - t) ** 3
        + 0.063 * sin(a) * (1 - t)
    )
    return gown(u, a, 0.031 + 0.011 * sin(12 * a + 6 * t)), gw(u, a)


grid(35, 54, lambda t, v: (*apron(t, v), uv(321 + 73 * v, 979 - 168 * t)), panel)
for t in [0, 1]:
    tube(lambda v: apron(t, v)[0], 0.0051, lambda v: apron(t, v)[1], tar, 57, 5)
    stitch(lambda v: apron(t, v)[0] + 0.007 * F, lambda v: apron(t, v)[1], ash, 37)
for v in [0, 1]:
    tube(lambda t: apron(t, v)[0], 0.007, lambda t: apron(t, v)[1], tar, 27, 5)
for s in sides:

    def strap(t):
        return path(
            [
                apron(1, 0.5 + 0.261 * s)[0],
                V((s * 0.184, -0.087, 1.728)),
                V((s * 0.19, 0.021, 1.748)),
                V((s * 0.161, 0.197, 1.613)),
                V((-0.117 * s, 0.249, 1.274)),
            ],
            t,
        )

    grid(
        29,
        5,
        lambda t, v: (strap(t) + 0.058 * (v - 0.5) * X + 0.013 * s * Y, torso, (t, v)),
        tar,
    )
    ring(strap(0.027), 0.032 * X, 0.028 * Z, 0.006, torso, brass, 18)
    for j in sides:
        tube(lambda t: strap(t) + j * 0.027 * X, 0.005, torso, tar, 24, 5)
    arc(
        [
            head - 0.137 * Z + 0.039 * s * X,
            head - 0.204 * Z + 0.098 * s * X + 0.087 * F,
            head - 0.287 * Z + 0.032 * s * X + 0.162 * F,
        ],
        lambda t: 0.024 * sin(pi * t),
        torso,
        bone,
    )
for j in range(2):
    tube(lambda v: gown(0.543 + 0.017 * j, v * tau, 0.061), 0.023, waist, tar, 51, 8)
ring(0.291 * F + 1.252 * Z, 0.038 * X, 0.023 * Z, 0.006, waist, brass)
# A boxwood rule folds behind the rolled rim of the sewn pocket.
verts = [V((0.077 * (j - 2), -0.292, 1.443 + 0.117 * (j % 2))) for j in range(5)]
for i, (a, b) in enumerate(zip(verts, verts[1:])):
    d = F.cross(b - a).normalized()
    grid(
        9,
        6,
        lambda t, v: (
            a.lerp(b, t) + 0.034 * (v - 0.5) * d + 0.003 * i * F,
            torso,
            (t, v),
        ),
        ruler if i % 2 else gilt,
    )
    for j in range(1, 13):
        p = a.lerp(b, j / 14) + 0.015 * d + 0.014 * F
        arc([p, p - d * (0.024 if j % 3 == 0 else 0.013)], 0.0012, torso, fold, 2, 4)
    bead(a + 0.011 * F, 0.012, torso, brass)


def pocket(t, v):
    return V(
        (
            0.329 * (v - 0.5),
            -0.286 - 0.046 * sin(pi * v) - 0.009 * sin(v * 18),
            1.306 + 0.169 * t - 0.02 * sin(pi * v),
        )
    )


grid(13, 22, lambda t, v: (pocket(t, v), torso, uv(384 + 112 * v, 538 - 73 * t)), panel)
tube(lambda v: pocket(1, v), 0.009, torso, tar, 24, 5)
stitch(lambda v: pocket(0.913, v) + 0.003 * F, torso, ash, 22)
for s in sides:
    tw = group(f"Tail.{s}")
    for i in range(7):
        p = V((0.131 * s, 0.239, 1.093 + 0.009 * i))
        q = V((s * (-0.03 + 0.099 * i), 0.969 - 0.061 * i, 0.269 + 0.037 * i))
        quill(p, q, 0.112, X, tw, olive2 if i % 2 else coal, -0.041, True)
        quill(
            p + 0.02 * Z,
            p.lerp(q, 0.783) + 0.06 * Z,
            0.083,
            X,
            tw,
            olive if i % 3 else lime,
            -0.031,
            True,
        )
for s in sides:
    textile(
        V((s * 0.181, 0, 1.654)), 0.106 * X, 0.141 * Y, 0.101 * Z, torso, (249, 409)
    )
for j in range(9):
    a = (j - 4) * 0.139
    p = V((0, 0.342, 1.043))
    q = V((0.931 * sin(a), 0.984 * cos(a), 0.181 + 0.013 * j))
    quill(
        p,
        q,
        0.114,
        X,
        group(f"Tail.{1 if j>4 else -1}"),
        olive2 if j % 3 else coal,
        -0.037,
        True,
    )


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

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    u = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    arc(
        [a, k, h],
        lambda t: 0.089 - 0.057 * t,
        lambda t: mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.386) / 0.227)),
        grey,
        26,
        12,
    )
    for j in range(13):
        t = 0.256 + 0.059 * j
        r = 0.059 - 0.026 * t
        ring(k.lerp(h, t), r * X, r * Y, 0.006, shin, ash if j % 3 else grey, 13, 5)
    oval(h - 0.034 * Z, 0.061 * X, 0.067 * Y, 0.046 * Z, grey, u, 17, 11)
    # Opposing toe pairs, two projecting forward and two behind.
    for i in [-2, -1, 1, 2]:
        d = (
            F * (1 if abs(i) == 1 else -1) + (0.424 if i < 0 else -0.378) * s * X
        ).normalized()
        b = h + d * (0.206 if abs(i) == 1 else 0.163) - 0.071 * Z
        arc(
            [h - 0.023 * Z, h + 0.069 * d - 0.067 * Z, b],
            lambda t: 0.03 - 0.011 * t,
            u,
            grey,
            17,
            8,
        )
        for j in range(6):
            p = (h - 0.061 * Z).lerp(b, (j + 2) / 8)
            ring(
                p,
                0.021 * Z,
                0.023 * d.cross(Z),
                0.005,
                u,
                ash if j % 2 else grey,
                13,
                5,
            )
        arc(
            [b, b + 0.043 * d + 0.004 * Z, b + 0.069 * d - 0.0396 * Z],
            lambda t: 0.0186 * (1.001 - t),
            u,
            coal,
            13,
            8,
        )
    a, k, h = arms[s]
    w = group(f"Hand.{s}")
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.101, 0.106, 0.092, 0.089, 0.069, 0.074, 0.058, 0.043, 0.029],
        lambda u, v: uv(242 + 17 * sin(tau * v), 576 + 76 * u),
    )

    def robe(t, v):
        x = 0.642 * t
        d = (sleeve(x, v) - path([a, k, h], x)).normalized()
        return (
            sleeve(x, v)
            + d
            * (0.021 + 0.029 * t + 0.011 * sin(17 * t + v * 31) + 0.006 * cos(29 * t))
            - 0.017 * t * Z
        )

    grid(
        29,
        37,
        lambda t, v: (
            robe(t, v),
            sw(0.642 * t),
            uv(244 + 23 * sin(v * tau), 571 - 151 * t),
        ),
        panel,
    )
    textile(a, 0.111 * X, 0.114 * Y, 0.109 * Z, group(upper), (277, 391))
    for t in [0.602, 0.668, 0.708, 1]:
        tube(
            lambda v: robe(t, v), 0.012, sw(0.642 * t), indigo if t < 1 else bone, 39, 7
        )
    for j in sides:
        p = robe(0.671, 0.25 if s == 1 else 0.75)
        arc(
            [p, p + 0.042 * s * X + 0.027 * j * Y, p + 0.026 * s * X - 0.132 * Z],
            0.009,
            group(upper),
            indigo,
        )
    axis = (h - k).normalized()
    x = axis.cross(X).normalized()
    y = axis.cross(x)
    for i in range(31):
        v = tau * i / 31
        d = x * cos(v) + y * sin(v)
        quill(
            k.lerp(h, 0.239) + 0.074 * d,
            k.lerp(h, 0.864) + 0.041 * d,
            0.022,
            d.cross(axis),
            group(lower),
            [olive, olive2, lime, olive][i % 4],
            0.012,
            True,
        )

    w = group(f"Hand.{s}")
    oval(h + 0.034 * F, 0.039 * X, 0.069 * Y, 0.043 * Z, grey, w, 18, 14)
    if s < 0:
        for j in range(3):
            p = mallet + (0.033 - 0.032 * j) * Z
            pts = [
                p + 0.061 * Y,
                p - 0.034 * X + 0.021 * Y,
                p - 0.051 * X + 0.036 * F,
                p + 0.026 * F,
            ]
            arc(pts, lambda t: 0.019 - 0.009 * t, w, grey, 17, 8)
            arc(
                [
                    pts[3],
                    p + 0.028 * X + 0.032 * F,
                    p + 0.053 * X + 0.029 * F - 0.031 * Z,
                ],
                lambda t: 0.013 * (1 - t),
                w,
                coal,
                12,
                6,
            )
        arc(
            [
                mallet + 0.041 * Y,
                mallet + 0.047 * X + 0.026 * Z,
                mallet + 0.017 * X + 0.044 * F + 0.036 * Z,
            ],
            0.014,
            w,
            ash,
        )
    else:
        for j in range(3):
            p = pin - 0.014 * j * Z
            pts = [
                h + 0.047 * F,
                p + 0.051 * X - 0.042 * Z + 0.015 * j * F,
                p + 0.018 * X + 0.016 * j * F,
            ]
            arc(pts, lambda t: 0.017 - 0.007 * t, w, grey, 11, 8)
            arc(
                [pts[-1], p + 0.009 * Z + 0.016 * j * F, p - 0.012 * X + 0.016 * j * F],
                lambda t: 0.011 * (1 - t),
                w,
                coal,
                11,
                7,
            )
        arc(
            [h + 0.032 * F, pin - 0.03 * X - 0.034 * Z, pin - 0.011 * X],
            lambda t: 0.017 - 0.006 * t,
            w,
            ash,
            13,
            7,
        )

n = group("Nail")
arc([pin - 0.034 * Z, pin + 0.059 * Z], 0.006, n, wire)
oval(pin + 0.059 * Z, 0.019 * X, 0.019 * Y, 0.006 * Z, wire, n)
m = group("Mallet")
d = (0.316 * F - 0.943 * Z).normalized()
e = d.cross(X)
block = mallet + 0.324 * d
arc(
    [mallet - 0.114 * d, block + 0.066 * d],
    lambda t: 0.021 + 0.013 * t,
    m,
    panel,
    16,
    11,
    sampled(86, 983, 61, 37),
)


def oak(a, b, c, r, w, mat):
    for i in sides:
        for u, v, normal in [(a, b, c), (b, c, a), (c, a, b)]:
            grid(
                3,
                5,
                lambda t, x: (
                    r + u * (2 * t - 1) + v * (2 * x - 1) + i * normal,
                    w,
                    uv(67 + 58 * x, 963 + 47 * t),
                ),
                mat,
            )


oak(0.142 * X, 0.071 * e, 0.091 * d, block, m, panel)
for s in sides:
    p = block + s * 0.143 * X
    for j in range(4):
        ring(p, (0.027 + 0.012 * j) * e, (0.027 + 0.018 * j) * d, 0.002, m, tar, 19, 4)
    for k in sides:
        arc(
            [p + 0.068 * k * e - 0.087 * d, p + 0.068 * k * e + 0.087 * d],
            0.004,
            m,
            gilt,
        )
w = group("Mortise")
for i in range(3):
    r = 0.451 - 0.071 * i
    ring(mortise, r * X, r * Y, 0.005, w, hot, 44, 6)
for i in range(23):
    a = tau * i / 23
    u = cos(a) * X + sin(a) * Y
    v = u.cross(Z)
    height = rand(0.147, 0.573)

    def shaving(t):
        return (
            mortise
            + (0.027 + 0.311 * t + 0.039 * sin(16 * t)) * u
            + 0.037 * cos(16 * t) * v
            + height * t * Z
        )

    tube(shaving, lambda t: 0.012 * (1 - t), w, hot if i % 2 else ruler, 19, 5)
    for j in range(3):
        bead(
            mortise + rand(0.064, 0.416) * u + rand(0.027, 0.457) * Z,
            rand(0.003, 0.014),
            w,
            hot,
        )

mesh.finish("Headboard")
counts = dict(Idle=127, Move=54, Attack=92, Hit=31, Victory=118, Yield=94)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    walk = float(name == "Move")
    trace = beat("Idle", 0.027, 0.164, 0.309, 0.581)
    press = beat("Idle", 0.446, 0.579, 0.702, 0.889)
    listen = cue(1, 10, 12, 22)
    rise = cue(12, 22, 24, 31)
    draw = cue(26, 31, 32, 37) + cue(37, 42, 43, 48) + cue(48, 53, 55, 62)
    close = cue(33, 37, 38, 42) + cue(44, 48, 49, 53)
    stagger = cue(49, 54, 59, 79)
    knock = beat("Hit", 0.013, 0.189, 0.274, 0.713)
    catch = beat("Hit", 0.21, 0.46, 0.57, 0.949)
    recognise = beat("Victory", 0.02, 0.236, 0.703, 0.981)
    lift = beat("Victory", 0.217, 0.39, 0.599, 0.773)
    grieve = beat("Yield", 0.047, 0.529)
    fall = beat("Yield", 0.373, 0.954)
    shift = V(
        (
            0.019 * cos(p)
            + 0.03 * walk * sin(p)
            + 0.059 * trace
            + 0.082 * listen
            + 0.106 * rise
            - 0.11 * draw
            + 0.043 * close
            + 0.02 * stagger
            + 0.078 * knock
            - 0.063 * grieve,
            0.008 * sin(p)
            + 0.043 * listen
            + 0.083 * rise
            - 0.204 * draw
            - 0.034 * close
            - 0.094 * stagger
            + 0.137 * knock
            - 0.113 * fall,
            -0.018
            + 0.011 * cos(p)
            - 0.031 * walk
            - 0.019 * walk * cos(2 * p)
            - 0.058 * listen
            - 0.111 * draw
            - 0.061 * stagger
            - 0.088 * knock
            - 0.043 * catch
            - 0.103 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.209 * cos(phase) * Y + 0.166 * max(0, sin(phase)) ** 2 * Z)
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
            - 0.127 * close
            - 0.114 * knock
            - 0.206 * fall,
        ),
    )
    turn = Q(
        Z,
        0.049 * cos(p)
        + 0.16 * walk * cos(p)
        + 0.181 * trace
        - 0.139 * press
        - 0.23 * listen
        - 0.419 * rise
        + 0.315 * draw
        - 0.203 * close
        + 0.176 * stagger
        - 0.201 * knock
        + 0.25 * recognise
        - 0.214 * grieve,
    ) @ Q(
        X,
        0.026 * sin(p)
        + 0.074 * walk
        + 0.077 * trace
        + 0.096 * listen
        - 0.146 * rise
        + 0.293 * draw
        - 0.084 * close
        + 0.151 * stagger
        - 0.219 * knock
        + 0.183 * catch
        - 0.119 * recognise
        + 0.343 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.481
            + 0.134 * sin(p)
            + 0.293 * walk
            + 1.364 * trace
            - 0.334 * press
            + 0.813 * listen
            + 0.734 * rise
            + 0.129 * draw
            + 0.562 * close
            + 0.419 * stagger
            + 0.578 * knock
            + 1.297 * recognise
            - 0.961 * lift
            + 0.596 * fall,
        )
        @ Q(
            X,
            0.019 * sin(3 * p)
            + 0.137 * trace
            - 0.129 * press
            + 0.147 * listen
            - 0.071 * rise
            + 0.214 * draw
            - 0.041 * close
            + 0.171 * stagger
            + 0.209 * catch
            + 0.11 * recognise
            - 0.253 * lift
            + 0.319 * fall,
        )
        @ Q(
            Y,
            0.023
            + 0.083 * sin(p)
            + 0.207 * trace
            - 0.19 * press
            - 0.261 * listen
            + 0.139 * rise
            - 0.131 * knock
            - 0.19 * recognise
            + 0.117 * fall,
        ),
    )
    key(
        "Bill",
        Q(
            X,
            0.024
            + 0.017 * sin(6 * p)
            + 0.113 * press
            + 0.136 * draw
            + 0.181 * knock
            + 0.156 * lift
            + 0.029 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                X,
                0.024
                + 0.041 * sin(p)
                + 0.096 * walk
                + 0.121 * draw
                + 0.104 * stagger
                + 0.088 * knock
                + 0.126 * grieve,
            )
            @ Q(
                Z,
                -s
                * (
                    0.043
                    + 0.053 * cos(p)
                    + 0.071 * walk
                    + 0.104 * rise
                    + 0.13 * draw
                    + 0.087 * knock
                    + 0.079 * lift
                ),
            ),
        )
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.033 * sin(p)
                    - 0.046 * walk
                    + 0.047 * trace
                    + 0.093 * listen
                    - 0.077 * rise
                    + 0.301 * draw
                    + 0.086 * close
                    + 0.094 * stagger
                    - 0.079 * knock
                    + 0.149 * recognise
                    - 0.147 * lift
                    - 0.079 * fall,
                    0.129 * walk * cos(p)
                    + 0.032 * trace
                    - 0.156 * listen
                    - 0.054 * rise
                    - 0.461 * draw
                    - 0.203 * close
                    - 0.018 * stagger
                    + 0.177 * knock
                    - 0.068 * recognise
                    - 0.163 * lift
                    + 0.101 * fall,
                    0.014 * cos(p)
                    + 0.093 * walk
                    + 0.161 * trace
                    + 0.21 * listen
                    + 0.794 * rise
                    + 0.207 * draw
                    + 0.638 * close
                    - 0.095 * stagger
                    + 0.087 * knock
                    + 0.19 * catch
                    + 0.407 * recognise
                    + 0.306 * lift
                    - 0.079 * grieve,
                )
            )
            rot = Q(
                X,
                0.026 * sin(p)
                - 0.214 * walk
                - 0.259 * trace
                - 0.311 * listen
                - 2.343 * rise
                - 0.861 * draw
                - 2.163 * close
                + 0.283 * stagger
                + 0.394 * knock
                - 0.979 * recognise
                - 0.941 * lift
                + 0.294 * fall,
            ) @ Q(
                Y,
                0.071 * cos(p)
                + 0.162 * walk
                - 0.113 * listen
                + 0.443 * rise
                - 0.241 * draw
                + 0.299 * close
                + 0.214 * knock
                + 0.094 * fall,
            )
        else:
            goal = h + V(
                (
                    0.017 * cos(p)
                    + 0.027 * walk
                    - 0.22 * trace
                    - 0.131 * listen
                    + 0.097 * rise
                    + 0.169 * draw
                    + 0.144 * close
                    + 0.043 * stagger
                    - 0.199 * knock
                    - 0.161 * recognise
                    - 0.076 * lift
                    - 0.031 * fall,
                    -0.099 * walk * cos(p)
                    - 0.093 * trace
                    - 0.134 * listen
                    + 0.103 * rise
                    + 0.29 * draw
                    + 0.176 * close
                    + 0.133 * stagger
                    - 0.087 * knock
                    - 0.054 * recognise
                    - 0.136 * lift
                    + 0.123 * fall,
                    0.027 * sin(p)
                    - 0.214 * walk
                    + 0.11 * trace
                    - 0.076 * press
                    + 0.036 * listen
                    - 0.173 * rise
                    + 0.038 * draw
                    - 0.117 * close
                    - 0.173 * stagger
                    - 0.063 * knock
                    + 0.097 * catch
                    + 0.134 * recognise
                    + 0.206 * lift
                    - 0.391 * grieve
                    - 0.17 * fall,
                )
            )
            rot = Q(
                Y,
                -0.091
                + 0.031 * sin(p)
                + 0.153 * trace
                + 0.117 * press
                - 0.071 * listen
                + 0.341 * draw
                - 0.14 * close
                + 0.147 * stagger
                + 0.303 * knock
                - 0.121 * lift
                - 0.193 * fall,
            ) @ Q(
                X,
                0.079 * cos(p)
                + 0.166 * walk
                - 0.113 * trace
                + 0.261 * listen
                + 0.219 * draw
                + 0.231 * knock
                - 0.189 * recognise
                + 0.276 * fall,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.712 * s * X + 0.11 * Y - 0.653 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
    key("Mallet")
    key("Nail")
    key("Mortise", Q(), -shift)
    b = rig.pose.bones["Mortise"]
    b.scale = (
        0.0002
        + 0.9998
        * (
            0.677 * cue(26, 31, 32, 37)
            + 0.831 * cue(37, 42, 43, 48)
            + cue(48, 53, 56, 72)
        ),
    ) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
