"""Basin Skate • Mara Wick’s Ablution. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Basin Skate", bpy.data.armatures.new("Water beneath the skin")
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
rng = random.Random(63614)
rand = rng.uniform
origin = V((0, 0, 0.819))
poll = V((0, -0.413, 0.826))
snout = V((0, -0.877, 0.831))
bones["Root"].head = origin
bones["Root"].tail = poll
joint("Head", poll, snout, "Root")
joint("Jaw", poll - Z * 0.043, snout - Z * 0.087, "Head")
joint("Spill", snout, snout + 0.154 * F, "Head")
for s in sides:
    parent = "Root"
    for name, a, b in [
        ("Wing", 0.152, 0.522),
        ("Vane", 0.522, 0.853),
        ("Curl", 0.853, 1.088),
        ("Tip", 1.088, 1.32),
    ]:
        n = f"{name}.{s}"
        joint(n, origin + s * a * X, origin + s * b * X, parent)
        parent = n
    parent = "Head"
    q = V((s * 0.124, -0.624, 0.921))
    joint(f"Lid.{s}", q, q + 0.041 * Z, parent)
# Two bends before the narrow translucent terminal fin.
tail = [
    V((x, y, z))
    for x, y, z in [
        (0, 0.267, 0.813),
        (-0.043, 0.512, 0.861),
        (-0.184, 0.676, 0.939),
        (-0.34, 0.849, 0.954),
        (-0.307, 1.067, 0.933),
        (-0.155, 1.198, 0.929),
        (0.083, 1.269, 0.971),
        (0.268, 1.348, 1.012),
        (0.354, 1.487, 1.081),
    ]
]


def tailname(i):
    return f"Wake.{i}" if i else "Tail"


for i, (p, q) in enumerate(zip(tail, tail[1:])):
    joint(tailname(i), p, q, "Root" if i == 0 else tailname(i - 1))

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


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
def pigment(name, pixels, rough=0.76):
    image = bpy.data.images.new(
        name, width=pixels.shape[1], height=pixels.shape[0], alpha=False
    )
    image.colorspace_settings.name = "sRGB"
    rgba = np.ones((*pixels.shape[:2], 4), dtype="float32")
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = finish(name, (0.18, 0.1, 0.07), rough=rough)
    mat.use_nodes = True
    bs = mat.node_tree
    tex = bs.nodes.new("ShaderNodeTexImage")
    tex.image = image
    bs.links.new(tex.outputs["Color"], bs.nodes["Principled BSDF"].inputs["Base Color"])
    bs.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.197
    return mat


noise = np.random.default_rng(28927)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


ripples = (
    np.sin(x * 0.144 + 1.321 * np.sin(y * 0.036))
    * np.cos(y * 0.073 - x * 0.026)
    * 0.027
)
patina = np.sin(x * 0.047 + y * 0.064) * 0.023 + np.cos(y * 0.022) * 0.049
hue = noise.normal(size=x.shape) * 0.023
pearl = mesh.front = pigment(
    "Ablution pearl",
    np.array((0.552, 0.498, 0.464)) + (ripples + patina + hue)[:, :, None],
    0.369,
)
sea = finish("Weathered gill", (0.314, 0.178, 0.089), 0.139, 0.487)
silk = finish("Ivory lining", (0.321, 0.238, 0.172), 0.179, 0.403)
rim = finish("Verdigris lace", (0.517, 0.264, 0.083), 0.643, 0.301)
fold = finish("Gullet", (0.057, 0.014, 0.013), 0.081, 0.414)
opal = finish("White opal", (0.559, 0.527, 0.465), 0.343, 0.224, 0.064)
pool = finish("Pale mirror", (0.273, 0.326, 0.292), 0.347, 0.277)
amber = finish("Lamp iris", (0.563, 0.239, 0.041), 0.293, 0.194, 0.137)
eye = finish("Ocellus", (0.007, 0.004, 0.002), 0.136, 0.149)
glint = finish("Reflection", (0.979, 0.884, 0.734), 0.517, 0.124, 0.652)
water = finish("Water bead", (0.299, 0.464, 0.491), 0.162, 0.127, 0.211)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# Bilateral fins are continuous with the back. Material ripples are
# subordinate to the deeper travelling crests of the four fin joints.
root = group("Root")


def wingweight(s, t):
    u = t * 1.296
    side = "Root"
    for a, b, part in [
        (0.083, 0.294, "Wing"),
        (0.341, 0.668, "Vane"),
        (0.706, 0.967, "Curl"),
        (0.982, 1.218, "Tip"),
    ]:
        if u < a:
            return group(side)
        n = f"{part}.{s}"
        if u < b:
            return mix(side, n, ease((u - a) / (b - a)))
        side = n
    return group(side)


def skin(s, t, v, top=1):
    sweep = mesh.smooth([-0.002, -0.046, -0.086, -0.029, 0.118, 0.214, 0.281], t * 6)
    width = mesh.smooth([0.56, 0.508, 0.474, 0.413, 0.321, 0.194, 0.019], t * 6)
    d = 2 * v - 1
    z = 0.811 - 0.107 * t + 0.211 * sin(3.51 * t - 0.329) ** 2 + 0.216 * t**6
    z += 0.034 * cos(19 * t + 5 * v) * t * t + 0.023 * sin(37 * v + 6 * t) * (0.27 + t)
    z += 0.049 * (1 - v) * t + 0.021 * sin(pi * t) * cos(pi * v)
    thick = 0.103 * (1 - t) ** 1.329 + 0.009
    return V((s * 1.296 * t, sweep + d * width, z + top * thick * sin(v * pi) ** 0.724))


for s in sides:

    def wing(t):
        return wingweight(s, t)

    for sign, m in [(1, pearl), (-1, silk)]:
        grid(
            79, 64, lambda t, v: (skin(s, t, v, sign), wing(t), (v, t)), m, s * sign > 0
        )
    for j in [0, 1]:
        tube(lambda t: skin(s, t, j), lambda t: 0.011 - 0.006 * t, wing, rim, 79, 7)
    for j in range(47):
        t = 0.031 + j * 0.0197
        end = 0.241 + 0.076 * sin(j * 0.411)
        tube(
            lambda u: skin(s, t + 0.016 * sin(pi * u), end * u, -1) - Z * 0.003,
            lambda u: 0.0051 * sin(pi * u) ** 0.27,
            wing(t),
            sea,
            14,
            5,
        )
        if j % 3 == 1:
            tube(
                lambda u: skin(s, t - 0.009 * (1 - u), 0.67 + 0.33 * u) + 0.002 * Z,
                lambda u: 0.003 * sin(pi * u) ** 0.63,
                wing(t),
                rim,
                15,
                5,
            )

    # Inset mother-of-pearl eyespots and bands of gold solder.
    def pearlspot(t, v, high=0):
        a = tau * v
        u = 0.411 + 0.107 * t * cos(a)
        d = 0.403 + 0.211 * t * sin(a)
        return (
            skin(s, u, d) + Z * (0.009 + 0.012 * (1 - t * t) + high),
            wing(u),
            (0.5 + 0.5 * t * cos(a), 0.5 + 0.5 * t * sin(a)),
        )

    grid(19, 43, pearlspot, opal, s < 0)
    for i in [0.527, 0.741, 1, 1.186]:
        tube(
            lambda v: pearlspot(i, v, 0.003)[0],
            0.0059 if i == 1 else 0.0036,
            lambda v: pearlspot(i, v)[1],
            rim if i != 0.741 else pool,
            43,
        )
    for j in range(26):
        t, v = rand(0.021, 0.879), rand(0.01, 0.97)
        p, w, _ = pearlspot(t, v, 0.003)
        r = rand(0.004, 0.021)
        oval(
            p,
            X * r,
            Y * r * 0.79,
            Z * r * 0.357,
            rng.choice([opal, glint, pool]),
            w,
            9,
            5,
        )
    for j in range(5):

        def vein(t):
            v = (
                0.137
                + j * 0.179
                + 0.049 * sin(t * 19 + j)
                + 0.026 * cos(t * 29 + j * 0.713)
            )
            return skin(s, 0.036 + 0.897 * t, v) + Z * 0.004

        tube(
            vein,
            lambda t: 0.0053 * (1 - 0.845 * t),
            lambda t: wing(0.036 + 0.897 * t),
            rim,
            67,
            5,
        )
    for i in range(127):
        t, v = rand(0.041, 0.981), rand(0.012, 0.977)
        p = skin(s, t, v) + Z * 0.002
        r = rand(0.0011, 0.006)
        bead(p, r, wing(t), rim if i % 5 else opal)
# The back continues into a curling tail and translucent rudder.
oval(origin + 0.036 * Y, 0.254 * X, 0.517 * Y, 0.163 * Z, pearl, root, 39, 29)


def tw(t):
    u = t * 8
    i = max(0, min(7, int(u)))
    return (
        mix(tailname(i), tailname(i + 1), ease((u - i - 0.511) / 0.489))
        if i < 7
        else group(tailname(7))
    )


def ribbon(t, v, top=1):
    c = path(tail, t)
    tangent = (
        path(tail, min(1, t + 0.001)) - path(tail, max(t - 0.001, 0))
    ).normalized()
    cross = tangent.cross(Z).normalized()
    r = 0.182 * (1 - t) ** 3 + 0.014 + 0.056 * sin(t * pi) ** 2
    r += 0.079 * sin(pi * ease((t - 0.759) / 0.241))
    return (
        c
        + cross * (2 * v - 1) * r
        + Z
        * (
            top * (0.121 * (1 - t) ** 4 + 0.009) * sin(pi * v)
            + 0.022 * sin(24 * t + 3 * v) * abs(2 * v - 1)
        )
    )


for sign, m in [(1, pearl), (-1, silk)]:
    grid(79, 28, lambda t, v: (ribbon(t, v, sign), tw(t), (v, t)), m, sign < 0)
for j in [0, 1, 0.5]:
    tube(
        lambda t: ribbon(t, j),
        lambda t: 0.013 * (1 - 0.674 * t),
        tw,
        rim if j != 0.5 else sea,
        83,
        7,
    )
for i in range(33):
    t = 0.011 + i * 0.029
    p = ribbon(t, 0.5)
    d = (ribbon(min(1, t + 0.013), 0.5) - p).normalized()
    arc(
        [p, p + Z * 0.049 + d * 0.031, p + d * 0.083 + Z * 0.071],
        lambda u: 0.014 * (1 - 0.963 * u) * (1 - 0.829 * t),
        tw(t),
        rim if i % 4 == 0 else silk,
        11,
        7,
    )

# Low vaulted rostrum. The gold ridge bends down towards the lip,
# leaving the bright irises high enough to read from both sides.
face = group("Head")
jaw = group("Jaw")


def bill(t, v):
    a = v * tau
    r = mesh.smooth([0.239, 0.229, 0.169, 0.119, 0.072, 0.031, 0.004], 6 * t)
    h = mesh.smooth([0.159, 0.146, 0.117, 0.088, 0.051, 0.023, 0.006], 6 * t)
    return poll + V(
        (r * sin(a), 0.148 - 0.619 * t, h * cos(a) + 0.071 * sin(pi * t) - 0.024 * t)
    )


grid(57, 47, lambda t, v: (bill(t, v), face, (v, t)), pearl)
for s in sides:
    for j in [0.034, 0.152, 0.237]:
        tube(
            lambda t: bill(t, s * (j + 0.011 * sin(19 * t))) + 0.002 * Z,
            lambda t: 0.0069 * (1 - 0.821 * t),
            face,
            rim,
            47,
            6,
        )
    c = V((s * 0.126, -0.627, 0.927))
    d = V((0.566 * s, -0.801, 0.191)).normalized()
    u = d.cross(Z).normalized()
    oval(c + Y * 0.029, u * 0.059, d * 0.05, 0.058 * Z, sea, face, 29, 16)
    oval(c, u * 0.056, d * 0.041, Z * 0.052, eye, face, 26, 17)
    oval(c + d * 0.021, u * 0.046, d * 0.034, Z * 0.036, amber, face, 26, 15)
    oval(c + d * 0.039, u * 0.024, d * 0.026, Z * 0.029, eye, face, 23, 15)
    bead(c + d * 0.067 + Z * 0.009 + u * 0.008, 0.006, face, glint)
    bead(c + d * 0.066 + Z * 0.003 - u * 0.006, 0.0027, face, glint)
    for k in [-1, 1]:

        def lid(t):
            a = pi * t
            return (
                c
                + u * 0.057 * cos(a)
                + d * (0.006 + 0.023 * sin(a))
                + Z * k * 0.043 * sin(a)
            )

        w = group(f"Lid.{s}") if k == 1 else face
        tube(lid, lambda t: 0.009 + 0.003 * sin(pi * t), w, rim, 22, 7)
        if k == 1:
            tube(lambda t: lid(t) + Y * 0.016 + Z * 0.017, 0.019, w, pearl, 23, 9)
            for j in range(8):
                bead(lid(j / 8) + Z * 0.012, 0.004, w, opal)
    # Split gill fans within arched eye sockets. Nothing is attached to
    # the floor or the wash basin in Mara Wick's painting.
    for j in range(9):
        v = j / 9
        p = V((s * (0.124 + 0.131 * v), -0.537 + 0.141 * v, 0.831 + 0.091 * v))
        q = V((s * (0.193 + 0.223 * v), -0.404 + 0.053 * v, 0.698 + 0.123 * v))
        arc(
            [p, p + V((s * 0.091, -0.061, -0.081)), q],
            lambda t: 0.008 * (1 - 0.762 * t),
            face,
            silk if j % 2 else sea,
            19,
            6,
        )
    for i in range(6):
        p = V((s * 0.098, -0.427 + 0.046 * i, 0.713))
        arc(
            [p, p + X * s * 0.046, p + X * s * 0.101 + Y * 0.034 + Z * 0.087],
            lambda t: 0.011 * sin(pi * t) ** 0.584,
            root,
            fold,
            17,
            6,
        )
oval(poll + F * 0.116 - 0.068 * Z, 0.093 * X, 0.169 * Y, 0.03 * Z, fold, face, 19, 11)
oval(poll + F * 0.119 - 0.092 * Z, 0.091 * X, 0.158 * Y, 0.028 * Z, silk, jaw, 24, 14)
arc(
    [poll - 0.081 * Z, poll + F * 0.131 - 0.103 * Z, snout - 0.022 * Z],
    lambda t: 0.029 * (1 - 0.872 * t),
    jaw,
    rim,
    24,
    11,
)

# A single bead is released. The smaller three beads are its wake.
w = group("Spill")
for j in range(4):
    p = snout + Y * 0.034 * j - 0.012 * Z
    r = 0.028 / (1 + j * 0.461)
    oval(p, r * X, r * 1.22 * Y, r * Z, water, w, 17, 11)
    bead(p + Z * 0.67 * r - X * r * 0.62, r * 0.231, w, glint)
for i in range(21):
    p = V((0, -0.382 + 0.038 * i, 0.911 + 0.08 * sin(pi * i / 21)))
    oval(p, X * 0.042, Y * 0.067, Z * 0.033, pearl, root, 14, 9)
    arc([p - X * 0.031, p + Z * 0.036, p + X * 0.031], 0.005, root, rim, 14, 6)

mesh.finish("The water beneath the skin")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    swim = float(name == "Move")
    gather = cue(4, 27, 31, 43)
    press = cue(31, 42, 49, 64)
    cast = cue(38, 50, 50.01, 71)
    float_up = cue(51, 64, 72, 93)
    strike = beat("Hit", 0.013, 0.23, 0.313, 0.602)
    flinch = beat("Hit", 0.292, 0.561, 0.614, 0.966)
    circle = beat("Victory", 0.019, 0.253, 0.444, 0.771)
    toss = beat("Victory", 0.391, 0.642, 0.714, 0.93)
    sink = beat("Yield", 0.011, 0.896)
    tuck = beat("Yield", 0.281, 0.958)
    shift = V(
        (
            0.026 * sin(p)
            + 0.113 * swim * sin(p)
            - 0.077 * gather
            + 0.097 * strike
            + 0.143 * circle
            - 0.106 * toss,
            0.074 * swim * sin(2 * p)
            + 0.11 * gather
            - 0.224 * press
            + 0.132 * strike
            - 0.089 * tuck,
            0.046 * sin(p)
            + 0.052 * swim * cos(p)
            + 0.121 * gather
            - 0.104 * press
            + 0.076 * float_up
            + 0.126 * strike
            - 0.087 * flinch
            + 0.144 * toss
            - 0.384 * sink,
        )
    )
    body = (
        Q(
            Z,
            0.069 * cos(p)
            + 0.139 * swim * cos(p)
            - 0.227 * gather
            + 0.167 * press
            + 0.261 * strike
            - 0.565 * circle
            + 0.281 * toss,
        )
        @ Q(
            X,
            0.044 * cos(p)
            - 0.082 * swim * sin(p)
            - 0.149 * gather
            + 0.086 * press
            - 0.071 * float_up
            - 0.187 * strike
            + 0.09 * flinch
            - 0.22 * toss
            + 0.113 * sink,
        )
        @ Q(
            Y,
            0.036 * sin(p)
            + 0.068 * swim * sin(p)
            + 0.118 * gather
            - 0.142 * strike
            - 0.284 * circle
            + 0.189 * toss,
        )
    )
    key("Root", body, shift)
    headQ = Q(
        Z,
        0.068 * sin(p)
        + 0.089 * swim * sin(p)
        + 0.17 * gather
        - 0.202 * press
        - 0.311 * strike
        - 0.279 * circle
        + 0.197 * toss
        - 0.282 * sink,
    ) @ Q(
        X,
        -0.086
        + 0.034 * cos(2 * p)
        + 0.067 * swim * cos(p)
        - 0.145 * gather
        + 0.101 * press
        + 0.143 * cast
        - 0.233 * strike
        - 0.093 * circle
        - 0.18 * toss
        + 0.262 * sink,
    )
    key("Head", headQ)
    key(
        "Jaw",
        Q(
            X,
            0.038
            + 0.024 * sin(p)
            + 0.043 * swim
            + 0.274 * gather
            + 0.161 * press
            + 0.291 * strike
            + 0.23 * toss
            + 0.167 * tuck,
        ),
    )
    for s in sides:
        key(
            f"Lid.{s}",
            Q(
                X,
                0.082 * sin(p)
                + 0.474 * max(0, cos(p + 0.441)) ** 21
                + 0.349 * press
                + 0.451 * strike
                - 0.069 * toss
                + 0.718 * sink,
            ),
        )
        for i, n in enumerate(["Wing", "Vane", "Curl", "Tip"]):
            wave = p - 0.737 * i + s * 0.186
            lift = (
                (0.124 + 0.119 * swim) * sin(wave)
                + (0.318 - 0.064 * i) * gather
                - 0.148 * press
                + 0.21 * float_up
                + 0.184 * strike
                - 0.118 * flinch
                + 0.171 * s * circle
                + 0.224 * toss
                + (-0.096 + 0.133 * i) * tuck
            )
            key(
                f"{n}.{s}",
                Q(Y, -s * lift)
                @ Q(
                    X,
                    0.031 * cos(wave)
                    + 0.069 * swim * sin(wave)
                    + 0.062 * gather
                    - 0.034 * press
                    - 0.049 * strike
                    + 0.073 * circle
                    - 0.032 * toss
                    + 0.117 * tuck,
                ),
            )
    for j in range(8):
        k = 2 * p - 0.932 * j
        key(
            tailname(j),
            Q(
                Z,
                (0.092 + 0.161 * swim) * sin(k)
                + 0.084 * gather
                - 0.132 * press
                + 0.121 * strike
                - 0.13 * circle
                + 0.127 * toss
                - 0.151 * tuck,
            )
            @ Q(
                X,
                0.052 * cos(k)
                + 0.057 * swim * sin(k)
                + 0.043 * gather
                + 0.023 * press
                - 0.034 * strike
                - 0.021 * circle
                + 0.061 * toss
                + 0.046 * tuck,
            ),
        )
    # One drop breaks away then resurfaces on the lip.
    world = origin + shift + body @ (poll - origin) + body @ headQ @ (snout - poll)
    delta = (body @ headQ).inverted() @ (V((0, -1.607, 0.663)) - world)
    key("Spill", Q(), delta * cast)
    bead_rig = rig.pose.bones["Spill"]
    size = 1 + 0.694 * gather + 0.392 * press + 0.557 * cast
    size += (0.001 - size) * cue(50, 54, 71, 86)
    bead_rig.scale = (size,) * 3
    bead_rig.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
