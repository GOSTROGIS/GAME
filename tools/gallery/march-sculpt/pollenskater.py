"""Pollen Skater • Pollen Skater. Blender 4.3 -- model.glb."""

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
    "Pollen Skater", bpy.data.armatures.new("pollen_ferrymen")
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
rng = random.Random(78717)
rand = rng.uniform
hub = V((0, -0.184, 1.163))
head = V((0, -0.479, 1.237))
cask = V((0, 0.569, 1.014))
bones["Root"].head = hub
bones["Root"].tail = hub + 0.271 * Y
joint("Head", head, head - 0.167 * Y, "Root")
joint("Sack", cask, cask - 0.494 * Z, "Root")
legs = []
arms = []
for s in sides:
    u = hub + V((s * 0.077, -0.016, 0.031))
    joint(f"Wing.{s}", u, u + 0.861 * Y, "Root")
    p = head + V((s * 0.033, -0.107, 0.041))
    joint(f"Feeler.{s}", p, p - 0.421 * Y, "Head")
    for i in [0, 1]:
        q = V((s * 0.064, 0.669 if i else -0.066, 0.953 if i else 1.116))
        k = V((s * 0.354, 1.046 if i else 0.547, 0.473 if i else 0.683))
        h = V((s * 0.471, 1.379 if i else -0.276, 0.031))
        n = f"Leg.{s}.{i}"
        joint(n, q, k, "Root")
        joint(n + ".Shin", k, h, n)
        joint(n + ".Foot", h, h - 0.119 * Y, n + ".Shin")
        legs.append((n, q, k, h, s, i))
    q = hub + V((s * 0.069, -0.191, -0.034))
    k = V((s * 0.397, -0.717, 0.771))
    h = V((s * 0.423, -1.039, 0.867))
    n = f"Arm.{s}"
    joint(n, q, k, "Root")
    joint(n + ".Elbow", k, h, n)
    joint(f"Pole.{s}", h, h + 0.217 * Y - 0.867 * Z, n + ".Elbow")
    arms.append((n, q, k, h, s))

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


noise = np.random.default_rng(79287)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.021
scales = 0.026 * np.sin(0.317 * x + 0.167 * y) * np.cos(0.281 * y) + 0.019 * np.cos(
    0.053 * x + 0.101 * y
)
shell = mesh.front = pigment(
    "Tarnished cuticle",
    np.array((0.219, 0.143, 0.086)) + (grain + scales)[:, :, None],
    0.394,
)
vein = finish("Vein", (0.269, 0.171, 0.091), 0.391, 0.416)
wing = finish("Gossamer", (0.396, 0.291, 0.163), 0.217, 0.286)
wing.use_nodes = True
shader = wing.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = (0.396, 0.291, 0.163, 1)
shader.inputs["Alpha"].default_value = 0.309
if hasattr(wing, "blend_method"):
    wing.blend_method = "BLEND"
pollen = finish("Pollen", (0.843, 0.433, 0.051), 0.131, 0.676, 0.087)
amber = finish("Amber", (0.683, 0.317, 0.046), 0.413, 0.391)
eye = finish("Eye", (0.033, 0.021, 0.013), 0.349, 0.164)
black = finish("Lash", (0.049, 0.033, 0.024), 0.136, 0.629)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Root")


def back(t):
    return V((0, -0.493 + t * 1.307, 1.227 - 0.269 * t - 0.027 * sin(t * pi)))


tube(
    back,
    lambda t: 0.031 + 0.067 * (1 - t) ** 0.621 + 0.009 * sin(49 * t),
    w,
    shell,
    63,
    18,
)
for j in range(14):
    t = 0.041 + 0.069 * j
    r = 0.031 + 0.067 * (1 - t) ** 0.621
    ring(back(t), r * X, r * Z, 0.006, w, vein if j % 3 else amber)
for s in sides:
    tube(
        lambda t: back(t) + V((s * (0.041 + 0.031 * (1 - t)), 0, 0.043)),
        0.007,
        w,
        black,
        26,
    )


def bone(a, b, r, w):
    d = (b - a).normalized()
    u = d.cross(X).normalized()
    v = d.cross(u)
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (1 + 0.209 * cos(t * 2 * pi) + 0.119 * cos(t * 5 * pi)),
        w,
        shell,
        19,
        9,
    )
    for t in [0.041, 0.106, 0.824, 0.893]:
        ring(a.lerp(b, t), r * 1.137 * u, r * 1.137 * v, 0.003, w, vein, 12, 5)
    for s in sides:
        tube(lambda t: a.lerp(b, t) + r * u * s, 0.003, w, black, 13, 4)
        p = a.lerp(b, 0.731)
        arc(
            [p, p + u * s * 0.076 - d * 0.063], lambda t: 0.004 * (1 - t), w, vein, 5, 4
        )
    bead(a, 0.041, w, shell)
    bead(b, 0.029, w, vein)


for n, q, k, h, s, i in legs:
    bone(q, k, 0.027 if i else 0.021, group(n))
    bone(k, h, 0.013, group(n + ".Shin"))
    w = group(n + ".Foot")
    oval(h, 0.017 * X, 0.026 * Y, 0.03016 * Z, black, w, 13, 10)
    sign = 1 if i else -1
    arc(
        [h, h + 0.039 * Z + 0.081 * sign * Y, h - 0.019 * Z + 0.191 * sign * Y],
        lambda t: 0.012 * (1 - t),
        w,
        vein,
        11,
    )
for n, q, k, h, s in arms:
    bone(q, k, 0.019, group(n))
    bone(k, h, 0.014, group(n + ".Elbow"))
    w = group(f"Pole.{s}")
    d = V((0, -0.217, 0.867))
    u = d.cross(X).normalized()
    tube(
        lambda t: h + d * (t * 1.364 - 1),
        lambda t: 0.013 * max(0.011, sin(pi * t) ** 0.39),
        w,
        black,
        32,
        9,
    )
    for i in range(4):
        c = h + (i - 1.5) * 0.018 * d

        def curl(t):
            a = t * 5.347
            return c + 0.019 * (s * cos(a) * X + sin(a) * u)

        tube(curl, 0.005, w, vein, 14, 5)
        bead(curl(0.031), 0.007, w, amber)
        arc([h + 0.023 * s * X, curl(0.031)], 0.005, w, shell)

w = group("Head")
p = head - 0.041 * Y
oval(p, 0.091 * X, 0.147 * Y, 0.071 * Z, shell, w, 27, 15)
for s in sides:
    c = p + 0.079 * s * X - 0.033 * Y + 0.021 * Z
    oval(c, 0.034 * X, 0.056 * Y, 0.054 * Z, eye, w, 21, 13)
    for j in range(19):
        a = j * 2.413
        bead(c + V((s * 0.029, 0.024 * cos(a), 0.026 * sin(a))), 0.003, w, amber)
    arc(
        [
            p,
            p - 0.139 * Y - 0.017 * Z,
            p - 0.211 * Y - 0.094 * Z,
            p - 0.283 * Y - 0.193 * Z,
        ],
        lambda t: 0.026 * (1 - t),
        w,
        black,
        17,
    )
    c = head + V((s * 0.033, -0.107, 0.041))
    w = group(f"Feeler.{s}")
    arc(
        [
            c,
            c + V((s * 0.061, -0.163, 0.137)),
            c + V((s * 0.143, -0.341, 0.146)),
            c + V((s * 0.218, -0.517, 0.031)),
        ],
        lambda t: 0.009 - 0.007 * t,
        w,
        vein,
        26,
    )
    for j in range(4):
        bead(c + V((0.009 * s * j, -0.027 * j, 0.024 * j)), 0.011, w, black)
w = group("Sack")
p = cask - 0.407 * Z
oval(p, 0.211 * X, 0.273 * Y, 0.196 * Z, pollen, w, 33, 18)
for j in range(231):
    a = j * 2.4
    b = pi * (j + 0.21) / 232
    q = p + V((0.207 * cos(a) * sin(b), 0.269 * sin(a) * sin(b), 0.192 * cos(b)))
    bead(q, rand(0.01, 0.021), w, amber if j % 5 == 0 else pollen)
for j in range(11):
    a = tau * j / 11

    def basket(t):
        b = t * pi
        return p + V(
            (0.221 * sin(a + t) * sin(b), 0.286 * cos(a + t) * sin(b), 0.207 * cos(b))
        )

    tube(basket, 0.005, w, vein, 24, 5)
    arc([cask, cask - 0.116 * Z, basket(0.119)], 0.006, w, black)

for s in sides:
    w = group(f"Wing.{s}")
    root = hub + V((s * 0.077, -0.016, 0.031))

    def goss(t, v):
        width = sin(pi * t) ** 0.643
        return (
            root
            + V((s * t * 0.236, 0.931 * t, 0.111 * t))
            + width
            * V(
                (
                    s * (v - 0.413) * 0.216,
                    0.012 * cos(3 * v),
                    0.041 * sin(v * pi) + 0.083 * (v - 0.376),
                )
            )
        )

    grid(34, 13, lambda t, v: (goss(t, v), w, (t, v)), wing, s < 0)
    for j in range(5):
        tube(lambda t: goss(t, j / 4), 0.005 if j == 4 else 0.0026, w, vein, 27, 4)
    for j in range(16):
        t = 0.014 + 0.054 * j
        for k in range(2):
            tube(lambda v: goss(t + 0.089 * v, (v + k) / 2), 0.002, w, vein, 9, 4)
    for j in range(26):
        p = goss(rand(0.189, 0.817), rand(0.539, 0.959))
        bead(p, 0.004, w, amber)

mesh.finish("Punt crew")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    pull = cue(3, 19, 24, 46)
    raise_up = cue(14, 32, 44, 67)
    thrust = cue(35, 50, 50.01, 66)
    brace = cue(51, 65, 71, 93)
    hit = beat("Hit", 0.021, 0.169, 0.299, 0.744)
    recover = beat("Hit", 0.217, 0.521, 0.617, 0.973)
    floatup = beat("Victory", 0.031, 0.336, 0.539, 0.913)
    hover = beat("Victory", 0.229, 0.527, 0.686, 0.961)
    sink = beat("Yield", 0.037, 0.971)
    fall = beat("Yield", 0.297, 0.991)
    offset = V(
        (
            0.017 * sin(p)
            + 0.061 * step * cos(p)
            - 0.113 * pull
            + 0.099 * thrust
            + 0.117 * hit
            - 0.066 * fall,
            -0.029 * cos(p)
            - 0.071 * step * sin(p)
            + 0.143 * pull
            - 0.229 * thrust
            + 0.171 * hit
            - 0.117 * hover,
            -0.021
            + 0.017 * cos(p)
            - 0.039 * step
            - 0.117 * pull
            + 0.071 * raise_up
            - 0.091 * thrust
            - 0.091 * hit
            + 0.051 * floatup
            - 0.293 * sink,
        )
    )
    body = Q(
        Z,
        0.033 * sin(p)
        + 0.086 * step * cos(p)
        - 0.162 * pull
        + 0.113 * thrust
        - 0.227 * hit
        + 0.191 * hover
        - 0.163 * fall,
    ) @ Q(
        X,
        0.021 * cos(p)
        + 0.054 * step
        + 0.116 * pull
        - 0.084 * thrust
        - 0.146 * hit
        - 0.174 * floatup
        + 0.106 * fall,
    )
    key("Root", body, offset)
    key(
        "Head",
        Q(
            Z,
            0.061 * sin(p)
            + 0.146 * step
            + 0.231 * pull
            - 0.141 * thrust
            + 0.323 * hit
            - 0.521 * hover
            + 0.191 * sink,
        )
        @ Q(
            X,
            0.079 * cos(p)
            + 0.131 * step
            - 0.144 * raise_up
            + 0.263 * thrust
            + 0.277 * recover
            - 0.261 * floatup
            + 0.317 * fall,
        ),
    )
    key(
        "Sack",
        Q(
            Y,
            0.153 * sin(p)
            + 0.279 * step * cos(p)
            + 0.861 * pull
            - 0.341 * thrust
            + 0.241 * brace
            + 0.461 * hit
            - 0.771 * hover
            + 0.673 * fall,
        )
        @ Q(
            X,
            0.076 * sin(p)
            + 0.293 * step * sin(p)
            + 0.317 * pull
            + 0.691 * thrust
            - 0.249 * hit
            + 0.544 * floatup
            + 0.196 * fall,
        ),
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                X,
                0.061 * cos(p)
                + 0.154 * step * cos(4 * p)
                + 0.271 * pull
                + 0.079 * thrust
                + 0.339 * hit
                + 0.441 * floatup
                + 0.211 * hover * cos(6 * p)
                - 0.214 * fall,
            )
            @ Q(
                Z,
                -s
                * (
                    0.071 * sin(p)
                    + 0.263 * step
                    + 0.119 * pull
                    + 0.471 * raise_up
                    + 0.317 * hit
                    + 0.484 * hover
                    - 0.163 * sink
                ),
            ),
        )
        key(
            f"Feeler.{s}",
            Q(
                X,
                0.091 * sin(p + s)
                + 0.191 * step
                + 0.147 * pull
                - 0.214 * thrust
                - 0.326 * hit
                + 0.271 * hover
                + 0.471 * fall,
            ),
        )

    def bend(n, q, k, h, target, orient, plane, end):
        a = hub + offset + body @ (q - hub)
        top, low, slide = solve(q, k, h, a, target, plane)
        key(n, body.inverted() @ top, body.inverted() @ slide)
        key(end, low.inverted() @ orient)
        key(n + (".Elbow" if end.startswith("Pole") else ".Shin"), top.inverted() @ low)

    for n, q, k, h, s, i in legs:
        phase = p + pi * ((s < 0) ^ (i == 1))
        lift = step * max(0, sin(phase)) ** 2
        target = h - 0.191 * step * cos(phase) * Y + 0.119 * lift * Z
        bend(n, q, k, h, target, Q(), s * X + 0.941 * Y + 0.046 * Z, n + ".Foot")
    for n, q, k, h, s in arms:
        side = float(s > 0)
        phase = p + pi * (s < 0)
        lift = step * max(0, sin(phase)) ** 2
        shove = raise_up * side
        target = h + V(
            (
                s
                * (
                    0.013 * sin(p)
                    + 0.041 * step
                    - 0.063 * pull
                    + 0.061 * hit
                    + 0.191 * hover
                ),
                0.189 * step * cos(phase)
                + 0.041 * pull
                - 0.321 * thrust * side
                + 0.061 * hit
                - 0.031 * floatup,
                0.093 * lift
                + 0.071 * pull
                + 0.199 * shove
                + 0.047 * brace
                + 0.081 * hit
                + 0.249 * hover
                - 0.069 * fall,
            )
        )
        turn = Q(
            X,
            0.014 * cos(phase)
            + 0.037 * step
            + 0.051 * pull
            - 0.531 * shove
            - 1.067 * thrust * side
            + 0.121 * hit
            - 0.193 * recover
            + 0.419 * hover
            + 0.841 * fall,
        )
        target.z = max(target.z, 0.897)
        bend(n, q, k, h, target, turn, X * s - 0.913 * Z, f"Pole.{s}")


bake(rig, tuple(counts.values()), pose)
