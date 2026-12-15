"""Ruth Sandlace • Wet nurse to foundlings. Blender 4.3 -- model.glb."""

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
    "Ruth Sandlace", bpy.data.armatures.new("The Court of Hide and Horn")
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
rng = random.Random(411287)
rand = rng.uniform
root = V((0, 0.021, 0.869))
chest = V((0, 0.026, 1.042))
head = V((0, -0.133, 1.682))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.157, 0.047, 0.864))
    knee = V((s * 0.192, -0.094, 0.498))
    ankle = V((s * 0.191, 0.061 + s * 0.071, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.316, 0, 1.393))
    elbow = V((s * 0.467, -0.113, 1.105))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.533, -0.431, 1.543)) if s < 0 else V((0.574, -0.366, 1.076))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.068 * Z, f"Hand.{s}")
    joint(
        f"Ear.{s}",
        head + 0.196 * s * X + 0.06 * Z,
        head + 0.267 * s * X + 0.129 * Z,
        "Head",
    )
grip = {s: arms[s][2] - 0.039 * Z + 0.059 * F for s in sides}
joint("Driftwood", grip[-1], grip[-1] + 0.482 * Z, "Hand.-1")
joint("Mobile", grip[1], grip[1] - 0.164 * Z, "Hand.1")
for j in range(5):
    p = grip[1] - 0.164 * Z + 0.061 * (j - 2) * X
    joint(f"Shell.{j}", p, p - 0.227 * Z, "Mobile")
joint("Chin", head + 0.214 * F - 0.086 * Z, head + 0.284 * F - 0.339 * Z, "Head")
joint(
    "Sling",
    chest + 0.218 * X + 0.294 * F,
    chest + 0.298 * X + 0.261 * F - 0.214 * Z,
    "Root",
)


def sweep(t):
    return path(
        [
            V((0, 0.237, 0.698)),
            V((0.081, 0.408, 0.567)),
            V((0.211, 0.594, 0.326)),
            V((0.451, 0.639, 0.279)),
            V((0.589, 0.501, 0.243)),
            V((0.731, 0.306, 0.237)),
        ],
        t,
    )


for j in range(4):
    joint(
        f"Tail.{j}",
        sweep(0.25 * j),
        sweep(0.25 * (j + 1)),
        "Root" if j == 0 else f"Tail.{j-1}",
    )

mesh.sculpt()
panel = mesh.front = paint(
    "Tide wool",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/ruth_sandlace.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Unlit eye", (0.137, 0.052, 0.016), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.257, 0.154, 0.076), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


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


skin = finish("Salt skin", (0.254, 0.138, 0.091))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.014, 0.013, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000519
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
import numpy as np

guard = finish("Seal brown", (0.058, 0.024, 0.017), rough=0.679)
gold = finish("Golden cheek", (0.392, 0.229, 0.117), rough=0.771)
honey = finish("Dawn stripe", (0.483, 0.314, 0.163))
chin = finish("Chin nap", (0.516, 0.362, 0.209))
ivory = finish("Salt whisker", (0.623, 0.532, 0.381))
fur = finish("Tide otter", (0.284, 0.173, 0.097))
nacre = finish("Pearl", (0.682, 0.571, 0.583), 0.419, 0.252)
spiral = finish("Coral shell", (0.397, 0.109, 0.081))
kelp = finish("Kelp", (0.103, 0.072, 0.016), 0.14, 0.481)
reed = finish("Wet blade", (0.196, 0.147, 0.036), 0.21, 0.383)
mist = finish("Lost cap", (0.109, 0.108, 0.124))


# Broaden the muzzle across the nostrils and sink the eye sockets
# into the bridge before flaring out into a low, round otter skull.
def face(t, a, r=0):
    f, z, x, h = profile(
        [
            (0.292, -0.006, 0.012, 0.026),
            (0.263, -0.013, 0.107, 0.092),
            (0.207, -0.003, 0.151, 0.139),
            (0.164, 0.014, 0.189, 0.167),
            (0.099, 0.021, 0.219, 0.186),
            (0.017, 0.019, 0.232, 0.203),
            (-0.114, 0.029, 0.191, 0.179),
            (-0.218, 0.029, 0.062, 0.078),
            (-0.227, 0.029, 0.002, 0.01),
        ],
        t,
    )
    dx = sin(a) * (x + r + 0.033 * max(0, -cos(a)) * sin(pi * t))
    dz = z + (h + r) * cos(a)
    c = 0.024 * exp(
        -(
            ((abs(dx) - 0.114) / 0.039) ** 2
            + ((dz - 0.057) / 0.037) ** 2
            + ((f - 0.187) / 0.066) ** 2
        )
    )
    return head + V((dx, -f + c, dz))


D, W = 256, 412
rngv = np.random.default_rng(176191)
t, v = np.mgrid[0 : 1 : D * 1j, 0 : 1 : W * 1j]
gray = np.clip(0.91 - 1.12 * t - 0.37 * np.cos(v * tau), 0, 1)[:, :, None]
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = (
    np.array([0.349, 0.222, 0.142]) + gray * np.array([0.541, 0.503, 0.406])
) * (rngv.uniform(0.824, 1.146, (D, W, 1)))
fur.use_nodes = True
tex = bpy.data.images.new("Ruth • cream and seal", width=W, height=D)
tex.pixels.foreach_set(pix.ravel())
tex.pack()
nt = fur.node_tree
node = nt.nodes.new("ShaderNodeTexImage")
node.image = tex
nt.links.new(node.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
grid(57, 73, lambda t, v: (face(t, v * tau), H, (v, t)), fur)
for i in range(1314):
    t = rand(0.147, 0.809)
    a = rand(0, tau)
    p = face(t, a, -0.005)
    q = face(t + rand(0.037, 0.116), a + rand(-0.027, 0.047), rand(0.003, 0.016))
    arc(
        [p, q],
        lambda u: 0.00191 * (1 - u),
        H,
        rng.choice(
            [gold, honey, chin] if t < 0.441 or cos(a) < 0 else [gold, hemp, guard]
        ),
        2,
        3,
    )
nose = head + 0.282 * F + 0.029 * Z


def bridge(t, v):
    a = tau * v
    return nose + V(
        (
            (0.024 + 0.046 * t) * sin(a),
            -0.033 * cos(a),
            -0.046 + 0.093 * t - 0.024 * t**4 * cos(2 * a),
        )
    )


grid(18, 43, lambda t, v: (bridge(t, v), H, (t, v)), tar)
oval(nose + 0.023 * Z, 0.063 * X, 0.041 * Y, 0.036 * Z, tar, H)
oval(head + 0.213 * F - 0.091 * Z, 0.107 * X, 0.073 * F, 0.052 * Z, chin, H)
for s in sides:
    w = group(f"Ear.{s}")
    p = head + 0.219 * s * X + 0.073 * Z
    oval(p, 0.051 * X, 0.041 * Y, 0.057 * Z, guard, w, 17, 11)
    ring(p + 0.021 * F, 0.044 * X, 0.047 * Z, 0.011, w, gold)
    oval(p + 0.034 * F, 0.033 * X, 0.011 * Y, 0.037 * Z, tar, w)
    p = nose + 0.036 * s * X + 0.031 * F
    oval(p, 0.012 * X, 0.009 * F, 0.017 * Z, sable, H, 13, 9)
    arc(
        [p + 0.012 * Z, p + 0.021 * s * X + 0.011 * Z, p + 0.024 * s * X - 0.017 * Z],
        0.003,
        H,
        tear,
        9,
    )
    c = head + 0.119 * s * X + 0.193 * F + 0.069 * Z
    oval(c, 0.033 * X, 0.027 * Y, 0.032 * Z, tar, H, 22, 12)
    oval(c + 0.018 * F, 0.024 * X, 0.018 * F, 0.023 * Z, eye, H, 17, 11)
    oval(c + 0.031 * F, 0.018 * X, 0.009 * F, 0.018 * Z, tear, H, 16, 12)
    bead(c + 0.041 * F + 0.008 * Z - 0.004 * X, 0.0047, H, pearl)
    arc(
        [
            c - 0.043 * s * X - 0.019 * Z,
            c - 0.024 * s * X + 0.021 * Z + 0.024 * F,
            c + 0.017 * s * X + 0.038 * Z,
            c + 0.061 * s * X + 0.004 * Z - 0.038 * F,
        ],
        0.011,
        H,
        hemp,
        23,
    )
    arc(
        [
            c - 0.031 * s * X,
            c + 0.011 * s * X - 0.026 * Z + 0.016 * F,
            c + 0.042 * s * X - 0.013 * Z - 0.018 * F,
        ],
        0.007,
        H,
        gold,
        15,
    )
    p = head + 0.063 * s * X + 0.246 * F - 0.038 * Z
    oval(p, 0.078 * X, 0.066 * F, 0.061 * Z, honey, H, 19, 14)
    for i in range(26):
        a = rand(0.119, 1.391)
        d = sin(a) * s * X + cos(a) * F
        q = p + 0.067 * d + rand(-0.029, 0.021) * Z
        bead(q, 0.0021, H, hemp)
        arc(
            [
                q,
                q + 0.069 * s * X + 0.039 * F + 0.029 * Z,
                q + rand(0.123, 0.266) * s * X + 0.068 * F + rand(-0.138, 0.042) * Z,
            ],
            lambda t: 0.00117 * (1 - 0.95 * t),
            H,
            ivory,
            13,
            4,
        )
    arc(
        [
            nose - 0.041 * Z + 0.021 * F,
            p - 0.047 * s * X + 0.054 * F - 0.048 * Z,
            p + 0.037 * s * X + 0.022 * F - 0.056 * Z,
        ],
        0.0042,
        H,
        guard,
    )


def fan(p, r, w, m):
    def shell(t, v):
        a = (v - 0.5) * 1.691
        return p + r * (
            X * t * sin(a)
            - Z * t * cos(a)
            + F * (0.23 * sin(t * pi) + 0.061 * sin(v * 53) * t)
        )

    grid(11, 36, lambda t, v: (shell(t, v), w, (t, v)), m)
    for j in range(9):
        tube(lambda t: shell(t, j / 8), 0.0018, w, nacre, 8, 4)


for i in range(117):
    x = rand(-0.094, 0.094)
    q = head + 0.243 * F + x * X - 0.095 * Z
    d = rand(0.119, 0.293) - abs(x) * 0.79
    tube(
        lambda t: q
        + (0.026 * t + 0.009 * cos(t * 13 + i)) * F
        + 0.007 * sin(t * 18 + i) * X
        - d * t * Z,
        lambda t: 0.0029 * (1 - t),
        lambda t: mix("Head", "Chin", ease(t / 0.343)),
        rng.choice([chin, honey, ivory]),
        17,
        4,
    )
fan(head + 0.287 * F + 0.013 * X - 0.229 * Z, 0.051, group("Chin"), spiral)


def coat(t, v, r=0):
    a = tau * v
    size, z = profile(
        [
            (0.507, 0.287),
            (0.449, 0.632),
            (0.406, 0.91),
            (0.397, 1.166),
            (0.373, 1.386),
            (0.179, 1.557),
        ],
        t,
    )
    size += r + 0.014 * cos(a * 17 + t * 8) + 0.009 * cos(23 * a + t * 3)
    return V(
        (
            size * sin(a),
            0.014 - (size - 0.061) * cos(a),
            z - 0.028 * sin(7 * a) * (1 - t) + 0.019 * cos(11 * a - t * 27),
        )
    )


def cw(t, v):
    if t < 0.442:
        return mix(
            "Root",
            f"Apron.{1 if v%1<.5 else -1}",
            ease(1 - t / 0.442) * ease(abs(sin(v * tau)) * 3.5),
        )
    return mix("Root", "Chest", ease((t - 0.442) / 0.248))


grid(
    39,
    99,
    lambda t, v: (coat(t, v), cw(t, v), uv(302 + 29 * sin(v * tau), 941 - 243 * t)),
    panel,
)
for s in sides:

    def lap(t, v, d=0):
        return coat(t, s * (0.057 + 0.103 * v), 0.029 + d)

    w = lambda t: cw(t, s * 0.107)
    grid(
        35, 22, lambda t, v: (lap(t, v), w(t), uv(291 + 86 * v, 1131 - 623 * t)), panel
    )
    for j in range(3):
        tube(
            lambda t: lap(t, 0.437 + 0.163 * cos(t * 61 + 2.094 * j), 0.004),
            0.0043,
            w,
            honey,
            99,
            5,
        )
    for i in range(8):
        bead(lap(0.113 * i, 0.035, 0.007), 0.016, w(0.113 * i), brass)
grid(
    29,
    23,
    lambda t, v: (
        coat(0.512 * t, 0.126 * (v - 0.5), 0.024),
        cw(0.512 * t, 0.126 * (v - 0.5)),
        uv(447 + 127 * v, 1129 - 387 * t),
    ),
    panel,
)
# Wet kelp fans over the shoulder. Nodes swell along the ribs.
for j in range(3):
    for i in range(31):
        a = tau * (i + 0.217 * j) / 31
        if cos(a) > 0.876:
            continue
        d = sin(a) * X + cos(a) * F
        u = d.cross(Z)

        def blade(t, v):
            r = 0.151 + 0.368 * sin(t * 1.717) - 0.009 * j
            return (
                V((0, -0.027, 1.539))
                + r * d
                + 0.059 * (2 * v - 1) * u * (sin(t * pi) ** 0.6)
                + Z
                * (
                    0.029 * j
                    + 0.019 * cos(21 * t + i)
                    + 0.024 * sin(v * pi)
                    - (0.394 - 0.116 * j) * t**2
                )
            )

        grid(
            12,
            4,
            lambda t, v: (blade(t, v), torso, (t, v)),
            kelp if (i + j) % 3 else reed,
        )
        tube(lambda t: blade(t, 0.51), 0.0023, torso, reed, 14, 4)
        if i % 2:
            bead(blade(0.861, 0.376), 0.016, torso, reed)


def sling(t):
    return path(
        [
            V((-0.258, 0.251, 1.347)),
            V((-0.268, -0.103, 1.543)),
            V((-0.232, -0.311, 1.364)),
            V((0.06, -0.414, 1.167)),
            V((0.309, -0.397, 0.919)),
            V((0.432, -0.127, 1.164)),
            V((0.304, 0.279, 1.218)),
            V((-0.132, 0.373, 1.138)),
            V((-0.258, 0.251, 1.347)),
        ],
        t,
    )


def swrap(t):
    return mix(
        "Chest", "Sling", ease((t - 0.239) / 0.196) * (1 - ease((t - 0.654) / 0.194))
    )


for i in range(4):
    tube(
        lambda t: sling(t) + Q(X, 99 * t + tau * i / 4) @ (0.041 * Z),
        0.022,
        swrap,
        kelp if i % 2 else reed,
        177,
        6,
    )
w = group("Sling")
p = V((0.25, -0.359, 1.064))
oval(p, 0.169 * X, 0.131 * Y, 0.159 * Z, kelp, w, 21, 14)
for j in range(3):
    ring(
        p + (0.051 * j - 0.076) * Z,
        0.159 * X,
        0.127 * Y,
        0.022,
        w,
        reed if j % 2 else kelp,
    )
p += 0.083 * Z
oval(p, 0.139 * X, 0.121 * F, 0.128 * Z, mist, w, 26, 13)
ring(p, 0.139 * X, 0.124 * Y, 0.021, w, tar)
oval(p + 0.103 * F, 0.119 * X, 0.086 * Y, 0.017 * Z, mist, w, 21, 9)
for i in range(17):
    a = rand(-1, 1)
    u = Q(X, rand(0.067, 0.849)) @ (Q(Z, a) @ F)
    ring(p + 0.132 * u, 0.009 * X, 0.011 * Z, 0.004, w, ivory, 11, 4)
fan(p + 0.131 * F + 0.047 * Z, 0.041, w, spiral)


# Sea otters have a short broad muscular tail, compressed towards its tip.
def tw(t):
    v = max(0, min(3, 4 * t - 0.5))
    return mix(f"Tail.{int(v)}", f"Tail.{min(3,int(v)+1)}", ease(v - int(v)))


tube(sweep, lambda t: 0.119 * (1 - 0.963 * t * t), tw, guard, 57, 17)
for j in range(327):
    t = rand(0.091, 0.947)
    q = Q(Y, tau * rand(0, 1)) @ X
    arc(
        [
            sweep(t) + 0.111 * (1 - t * t) * q,
            sweep(t + 0.041) + 0.119 * (1 - t * t) * q,
        ],
        lambda u: 0.0027 * (1 - 0.97 * u),
        tw(t),
        tar if j % 3 else hemp,
        3,
        3,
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

    limit = 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
    )
    if limit < 1:
        grid(
            16,
            29,
            lambda u, v: (
                point(limit + u * (1 - limit), v),
                weights(limit + u * (1 - limit)),
                (u, v),
            ),
            skin,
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
        [0.149, 0.151, 0.147, 0.144, 0.132, 0.116, 0.102, 0.082, 0.064],
        lambda u, v: uv(337 + 14 * sin(v * tau), 1243 + 104 * u),
    )
    p = h - 0.057 * Z
    oval(p, 0.123 * X, 0.176 * F, 0.0539 * Z, guard, shoe, 24, 11)
    oval(p + 0.138 * F - 0.017 * Z, 0.149 * X, 0.119 * F, 0.032 * Z, guard, shoe, 22, 9)
    for j in range(5):
        q = p + 0.062 * (j - 2) * X + (0.239 - 0.012 * (j - 2) ** 2) * F - 0.019 * Z
        arc(
            [p + 0.024 * (j - 2) * X, q, q + 0.05 * F - 0.011 * Z],
            lambda t: 0.039 * (1 - 0.39 * t),
            shoe,
            guard,
            13,
            9,
        )
        arc(
            [q + 0.016 * Z, q + 0.066 * F, q + 0.074 * F - 0.019 * Z],
            lambda t: 0.017 * (1 - t),
            shoe,
            tar,
            9,
            5,
        )
    for i in range(46):
        t = rand(0.829, 0.971)
        v = rand(0.003, 0.991)
        c = leg(t, v)
        arc(
            [c, c - 0.071 * Z + 0.014 * F],
            lambda u: 0.004 * (1 - u),
            lw(t),
            guard,
            4,
            4,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.127, 0.137, 0.153, 0.128, 0.132, 0.133, 0.113, 0.091, 0.063],
        lambda u, v: uv(331 + 19 * sin(tau * v), 638 + 239 * u),
    )
    oval(a, 0.138 * X, 0.145 * F, 0.126 * Z, guard, group(upper))
    for j in range(5):
        t = 0.773 + 0.027 * j
        tube(
            lambda v: sleeve(t + 0.026 * sin(7 * tau * v), v),
            0.025,
            group(lower),
            hemp if j % 2 else honey,
            43,
            6,
        )
    w = group(f"Hand.{s}")
    c = grip[s]
    oval(h, 0.063 * X, 0.058 * Y, 0.074 * Z, guard, w)
    for j in range(4):
        p = c + (0.049 - 0.031 * j) * Z
        seq = [
            p - 0.047 * F + 0.037 * s * X,
            p + 0.021 * F + 0.058 * s * X,
            p + 0.048 * F + 0.024 * s * X,
            p + 0.043 * F - 0.026 * s * X,
            p + 0.013 * F - 0.033 * s * X,
        ]
        arc(seq, lambda t: 0.019 - 0.008 * t, w, guard, 15, 7)
        arc(
            [seq[-1], seq[-1] - 0.021 * s * X - 0.021 * Z],
            lambda t: 0.009 * (1 - t),
            w,
            tar,
            5,
            5,
        )
    arc(
        [
            h,
            h - 0.053 * s * X + 0.043 * F,
            c - 0.037 * s * X + 0.062 * Z + 0.031 * F,
            c + 0.067 * Z + 0.033 * F,
        ],
        lambda t: 0.024 - 0.012 * t,
        group(f"Thumb.{s}"),
        guard,
    )
c = grip[-1]
w = group("Driftwood")


def cane(t):
    return c + V((0.017 * sin(39 * t), 0.021 * cos(t * 37), -1.291 + 1.622 * t))


tube(cane, lambda t: 0.033 + 0.006 * sin(64 * t), w, wood, 96, 11)
for j in range(5):
    tube(
        lambda t: cane(t) + Q(Z, 11 * t + tau * j / 5) @ (0.031 * X),
        0.006,
        w,
        hemp if j == 0 else guard,
        79,
        5,
    )
p = c + 0.376 * Z


def nautilus(t):
    return p + (0.138 - 0.111 * t) * (Q(Y, t * 9 + pi) @ Z)


tube(nautilus, lambda t: 0.081 * (1.043 - t), w, nacre, 81, 12)
for j in range(29):
    t = j / 30
    r = 0.082 * (1.04 - t)
    ring(
        nautilus(t), r * Y, r * (nautilus(t) - p).normalized(), 0.004, w, spiral, 16, 4
    )
p = grip[1] - 0.164 * Z
w = group("Mobile")
arc([grip[1], p], 0.005, w, hemp)
arc([p - 0.141 * X, p + 0.141 * X], 0.01, w, wood, 9)
for j in range(5):
    w = group(f"Shell.{j}")
    q = p + (j - 2) * 0.061 * X
    c = q - (0.134 + 0.042 * (j % 2) + 0.153 * (j == 2)) * Z + 0.017 * (j - 2) * X
    arc([q, c], 0.0037, w, hemp, 7)
    fan(c, 0.072 + 0.042 * (j == 2), w, nacre)

mesh.finish("The eldest foundling")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        -0.041
        + 0.055 * breath
        + 0.073 * step * cos(p)
        - 0.313 * inhale
        + 0.218 * vent
        - 0.187 * hit
        + 0.188 * trace,
    ) @ Q(
        X,
        0.022
        + 0.018 * cos(p)
        + 0.072 * step
        - 0.113 * inhale
        + 0.121 * vent
        - 0.178 * hit
        + 0.137 * back
        + 0.213 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.047
            + 0.106 * breath
            + 0.213 * inhale
            - 0.211 * vent
            + 0.167 * hit
            + 0.386 * trace,
        )
        @ Q(X, -0.129 + 0.043 * cos(p) - 0.096 * inhale + 0.185 * trace + 0.171 * bow),
    )
    key(
        "Chin",
        Q(
            X,
            -0.036
            + 0.059 * breath
            - 0.163 * step * cos(p)
            - 0.098 * inhale
            - 0.184 * vent
            + 0.193 * hit
            - 0.171 * trace
            - 0.146 * kneel,
        ),
    )
    key(
        "Sling",
        Q(
            X,
            -0.018
            + 0.031 * breath
            - 0.077 * step * cos(p)
            - 0.046 * inhale
            - 0.081 * vent
            + 0.048 * hit
            - 0.097 * trace
            - 0.068 * kneel,
        ),
    )
    key(
        "Driftwood",
        Q(
            X,
            0.029 * sin(p)
            - 0.036 * step * cos(p)
            + 0.062 * inhale
            - 0.061 * vent
            - 0.057 * hit
            + 0.079 * trace,
        ),
    )
    key(
        "Mobile",
        Q(
            X,
            0.043 * sin(p - 0.317)
            - 0.184 * step * cos(p - 0.38)
            - 0.246 * inhale
            + 0.269 * vent
            + 0.188 * hit
            - 0.219 * trace,
        ),
    )
    for j in range(4):
        key(
            f"Tail.{j}",
            Q(
                Z,
                0.061 * sin(p + j * 0.517)
                + 0.043 * step * cos(p + j * 0.721)
                - 0.052 * inhale
                + 0.081 * vent
                - 0.044 * hit
                + 0.036 * trace,
            ),
        )
    for j in range(5):
        key(
            f"Shell.{j}",
            Q(
                X,
                -0.087
                + 0.167 * sin(2 * p - j * 0.481)
                - 0.361 * step * cos(p - 0.311 * j)
                - 0.214 * inhale
                - 0.253 * vent
                + 0.261 * hit
                - 0.332 * trace
                - 0.123 * kneel,
            )
            @ Q(
                Y,
                0.053 * sin(p + j)
                + 0.044 * step * cos(p)
                - 0.076 * inhale
                + 0.091 * vent
                - 0.074 * hit
                + 0.177 * trace,
            ),
        )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.048
                    + 0.084 * breath
                    + 0.163 * step
                    - 0.227 * inhale
                    + 0.191 * vent
                    - 0.344 * hit
                    + 0.157 * trace
                    - 0.114 * bow
                ),
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.019
                + 0.014 * breath
                - 0.227 * step * max(0, cos(p) * s)
                - 0.078 * vent
                - 0.077 * hit
                - 0.043 * trace
                - 0.096 * kneel,
            ),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.027 * breath
                + 0.031 * step * cos(p)
                + 0.061 * inhale
                - 0.054 * vent
                + 0.044 * hit
                - 0.081 * listen
                + 0.027 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.056
                + 0.03 * breath
                - 0.037 * step
                - 0.243 * inhale
                + 0.059 * vent
                + 0.181 * hit
                - 0.117 * trace,
            ) @ Q(
                X,
                0.041
                + 0.029 * breath
                + 0.137 * step * cos(p)
                - 0.631 * inhale
                + 1.527 * vent
                - 0.314 * hit
                + 0.141 * trace
                - 0.083 * kneel,
            )
            target = h + V(
                (
                    -0.025 * breath
                    - 0.039 * step
                    - 0.144 * inhale
                    + 0.304 * vent
                    - 0.084 * hit
                    - 0.112 * trace,
                    -0.029 * breath
                    - 0.102 * step * cos(p)
                    + 0.183 * inhale
                    - 0.716 * vent
                    + 0.127 * hit
                    - 0.126 * trace
                    - 0.149 * bow,
                    0.019
                    + 0.024 * cos(p)
                    + 0.071 * step
                    + 0.211 * inhale
                    - 0.079 * vent
                    + 0.106 * hit
                    + 0.058 * trace
                    + 0.036 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.043
                + 0.061 * breath
                - 0.087 * step * cos(p)
                - 0.111 * inhale
                + 0.093 * vent
                + 0.071 * hit
                - 0.137 * listen
                - 0.031 * kneel,
            )
            target = h + V(
                (
                    0.022 * breath
                    + 0.036 * step
                    + 0.093 * inhale
                    + 0.197 * vent
                    - 0.037 * hit
                    - 0.188 * trace,
                    -0.031 * breath
                    + 0.094 * step * cos(p)
                    - 0.178 * inhale
                    + 0.213 * vent
                    + 0.067 * hit
                    - 0.223 * trace
                    - 0.193 * bow,
                    0.033
                    + 0.018 * breath
                    + 0.061 * step
                    + 0.207 * inhale
                    + 0.163 * vent
                    + 0.147 * hit
                    + 0.472 * trace
                    - 0.116 * bow,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.421 * s * X + 0.637 * Y - 0.781 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
