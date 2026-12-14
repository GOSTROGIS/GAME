"""Puddle Face • Connected Blink. Blender 4.3 -- model.glb."""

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
    "Puddle Face", bpy.data.armatures.new("Black Sluice")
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
rng = random.Random(60764)
rand = rng.uniform
origin = V((0, 0, 0.042))
bones["Root"].head = origin
bones["Root"].tail = origin + 0.216 * Y
joint("Head", origin, origin + 0.112 * Y, "Root")
lips = V((0.031, -0.294, 0.066))
joint("Mouth", lips, lips - 0.117 * Y, "Head")
joint("Lip", lips, lips - 0.053 * Y, "Mouth")
ponds = []
for i, (x, y, a, b, r) in enumerate(
    [
        (0.393, 0.333, 0.299, 0.184, 0.187),
        (-0.327, 0.329, 0.233, 0.133, 0.237),
        (-0.439, 0.094, 0.138, 0.128, 1.08),
        (-0.567, -0.243, 0.156, 0.097, 0.953),
        (-0.226, -0.492, 0.167, 0.121, 0.911),
        (0.048, -0.711, 0.206, 0.116, 0.274),
        (0.514, -0.351, 0.253, 0.151, 0.331),
        (0.613, -0.016, 0.129, 0.081, 0.847),
        (-0.637, 0.593, 0.157, 0.096, 0.063),
    ]
):
    c = V((x, y, 0.039))
    n = "Eye.1" if i == 0 else "Eye.-1" if i == 1 else f"Drain.{i}"
    joint(n, c, c + 0.071 * Y, "Root")
    joint(f"Wave.{i}", c, c + 0.122 * X, n)
    joint(f"Sight.{i}", c, c + 0.041 * X, n)
    for s in sides:
        joint(f"Lid.{i}.{s}", c, c + s * 0.061 * Y, n)
    ponds.append((n, c, a, b, r))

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


noise = np.random.default_rng(17141)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.014
fibers = np.sin(x * 0.094 + np.cos(y * 0.137) * 3) * 0.018 + 0.013 * np.cos(
    y * 0.037 - x * 0.161
)
silver = mesh.front = pigment(
    "Mercury", np.array((0.161, 0.179, 0.201)) + (grain + fibers)[:, :, None], 0.151
)
deep = finish("Well water", (0.008, 0.009, 0.014), 0.461, 0.136)
pearl = finish("Pearl", (0.214, 0.221, 0.247), 0.571, 0.192)
black = finish("Sight", (0.003, 0.002, 0.004), 0.274, 0.193)
blue = finish("Iris", (0.081, 0.109, 0.141), 0.541, 0.133)
light = finish("Glint", (0.623, 0.731, 0.822), 0.477, 0.213, 0.166)
gold = finish("Drain gold", (0.273, 0.167, 0.071), 0.697, 0.267)
lip = finish("River lead", (0.067, 0.069, 0.079), 0.711, 0.266)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# Low-relief pools. Nested crests are offset vertically for a side-on read.
def axes(r):
    return X * cos(r) + Y * sin(r), Y * cos(r) - X * sin(r)


def pool(c, w, a, b, r, seed):
    u, v = axes(r)

    def bank(t):
        k = tau * t
        d = 1 + 0.094 * sin(5 * k + seed) + 0.057 * cos(8 * k + seed)
        return a * d * cos(k) * u + b * d * sin(k) * v

    grid(
        12,
        57,
        lambda t, v: (c + bank(v) * t - Z * (0.005 + 0.019 * t**3), w, (v, t)),
        deep,
    )
    for k in range(3):
        tube(
            lambda t: c
            + bank(t) * (1 + 0.067 * k)
            + Z * (0.008 - 0.012 * k + 0.006 * cos(t * tau * 7 + seed)),
            0.011 - 0.002 * k,
            w,
            [silver, pearl, deep][k],
            57,
            6,
        )
    for j in range(13):
        p = c + bank(rand(0, 1)) * rand(1.03, 1.29)
        bead(p, rand(0.003, 0.011), w, pearl if j % 4 else light)


for i, (n, c, a, b, r) in enumerate(ponds):
    w = group(n)
    u, v = axes(r)
    pool(c, w, a, b, r, i)
    for j in range(3):
        h = c + Z * (0.011 - 0.011 * j)
        ring(
            h,
            a * (0.746 + 0.089 * j) * u,
            b * (0.693 + 0.104 * j) * v,
            0.007 - j * 0.0014,
            group(f"Wave.{i}"),
            silver if j != 1 else blue,
            41,
        )
# Capillaries pass between pools without filling the gaps.
w = group("Root")
for i, j, b in [
    (0, 1, 0.097),
    (0, 7, 0.261),
    (1, 2, -0.057),
    (2, 3, -0.063),
    (3, 4, 0.081),
    (4, 5, 0.033),
    (5, 6, -0.142),
    (6, 7, 0.071),
    (1, 8, 0.089),
    (3, 5, 0.104),
    (0, 6, 0.444),
]:
    a = ponds[i][1]
    d = ponds[j][1]

    def rivulet(t):
        return (
            a.lerp(d, t)
            + (d - a).cross(Z).normalized() * b * sin(pi * t)
            + Z * (0.006 * sin(19 * t) - 0.012)
        )

    tube(rivulet, lambda t: 0.013 + 0.004 * cos(41 * t), w, deep, 36, 7)
    tube(lambda t: rivulet(t) + 0.014 * Z, 0.004, w, pearl, 32, 5)
for i, d in [
    (0, V((0.494, 0.496, 0))),
    (1, V((-0.643, 0.307, 0))),
    (3, V((-0.536, 0.182, 0))),
    (4, V((-0.481, -0.321, 0))),
    (5, V((0.406, -0.173, 0))),
    (6, V((0.416, 0.365, 0))),
    (7, V((0.301, 0.517, 0))),
]:
    c = ponds[i][1]

    def flow(t):
        return (
            c
            + d * t
            + d.cross(Z) * (0.089 * sin(9 * t) + 0.126 * sin(4 * t))
            - 0.019 * Z
        )

    tube(flow, lambda t: 0.016 * (1 - t) + 0.003, w, silver, 28, 6)
    for j in range(18):
        q = flow(rand(0.241, 1)) + V((rand(-0.033, 0.033), rand(-0.062, 0.062), 0.001))
        bead(q, rand(0.002, 0.009), w, blue if j % 4 else pearl)
oval(V((0, 0, 0.013)), 0.106 * X, 0.144 * Y, 0.013 * Z, deep, w, 21, 10)

# Each eye is a lens with sliding lids and a contracting pupil.
for i, (n, c, a, b, r) in enumerate(ponds):
    u, v = axes(r)
    w = group(f"Sight.{i}")
    q = c + 0.018 * Z
    oval(q, 0.689 * a * u, 0.504 * b * v, 0.019 * Z, pearl, w, 23, 10)
    oval(q + 0.018 * Z, b * 0.437 * u, b * 0.437 * v, 0.011 * Z, blue, w, 21, 8)
    ring(q + 0.027 * Z, b * 0.377 * u, b * 0.377 * v, 0.003, w, light, 19)
    for j in range(21):
        k = tau * j / 21
        h = cos(k) * u + sin(k) * v
        tube(
            lambda t: q + 0.029 * Z + b * h * (0.237 + 0.161 * t),
            0.0017,
            w,
            black if j % 3 else gold,
            2,
            4,
        )
    oval(q + 0.028 * Z, b * 0.227 * u, b * 0.227 * v, 0.008 * Z, black, w, 14, 6)
    bead(q + 0.038 * Z + 0.123 * b * (v - u), 0.009, w, light)
    for s in sides:

        def lid(t, k):
            x = 2 * k - 1
            return (
                c
                + u * (x * 0.779 * a)
                + v * (s * b * (0.557 + 0.243 * t) * sin(pi * k) ** 0.747)
                + Z * (0.031 + 0.019 * sin(pi * k) - 0.033 * t)
            )

        g = group(f"Lid.{i}.{s}")
        grid(8, 29, lambda t, k: (lid(t, k), g, (k, t)), silver)
        for j in range(3):
            tube(
                lambda k: lid(j * 0.431, k),
                lambda k: 0.004 + 0.009 * sin(pi * k),
                g,
                [lip, pearl, deep][j],
                31,
                7,
            )
        if s > 0:
            for j in range(17):
                x = (j + 0.3) / 17
                q0 = lid(0.693, x)
                tube(
                    lambda t: q0 + v * 0.033 * t + Z * 0.009 * sin(pi * t),
                    lambda t: 0.0025 * (1 - t),
                    g,
                    black,
                    4,
                    4,
                )
# Nose, nostril rims, philtrum and two bowed lips divided by a black seam.
w = group("Head")
pool(origin, w, 0.156, 0.248, 0.031, 9)


def nose(t, v):
    a = tau * v
    x = mesh.smooth([0.029, 0.054, 0.059, 0.076, 0.116, 0.106, 0.011], t * 6)
    z = mesh.smooth([0.003, 0.033, 0.066, 0.081, 0.118, 0.093, 0.003], t * 6)
    return V((x * sin(a), 0.219 - 0.368 * t, 0.049 + z * (1 + cos(a)) * 0.5))


grid(33, 37, lambda t, v: (nose(t, v), w, (v, t)), silver)
for s in sides:
    c = origin + s * 0.091 * X - 0.097 * Y + 0.041 * Z
    oval(c, 0.056 * X, 0.051 * Y, 0.049 * Z, lip, w)
    oval(c + 0.034 * Z - 0.016 * Y, 0.032 * X, 0.018 * Y, 0.014 * Z, black, w)
    arc(
        [c + s * 0.041 * X, c + 0.014 * Y + 0.041 * Z, c + 0.036 * Z - 0.041 * Y],
        0.009,
        w,
        pearl,
    )
    tube(lambda t: c.lerp(lips + s * 0.027 * X, t), 0.009, w, silver, 11)
w = group("Mouth")
pool(lips, w, 0.173, 0.078, 0.123, 11)
oval(lips + 0.017 * Z, 0.164 * X, 0.039 * Y, 0.023 * Z, black, w)
for s in sides:

    def line(t):
        return (
            lips
            + 0.157 * (2 * t - 1) * X
            + Y
            * (
                0.018 * sin(2 * pi * t)
                + s * 0.031 * sin(pi * t)
                + 0.009 * cos(5 * pi * t)
            )
            + 0.034 * Z
        )

    g = w if s > 0 else group("Lip")
    tube(line, lambda t: 0.004 + 0.019 * sin(pi * t), g, silver, 29, 11)
    tube(lambda t: line(t) + 0.021 * Z, lambda t: 0.003 * sin(pi * t), g, pearl, 22)


mesh.finish("Connected blink")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    murmur = cue(3, 16, 23, 37)
    hush = cue(18, 31, 43, 56)
    leap = cue(36, 50, 50.01, 76)
    recede = cue(54, 68, 76, 94)
    hit = beat("Hit", 0.011, 0.224, 0.319, 0.811)
    lift = beat("Hit", 0.276, 0.561, 0.717, 0.998)
    grin = beat("Victory", 0.011, 0.327, 0.431, 0.821)
    scatter = beat("Victory", 0.316, 0.641, 0.69, 0.941)
    sink = beat("Yield", 0.031, 0.913)
    shut = beat("Yield", 0.066, 0.987)
    drift = V(
        (
            0.013 * sin(p)
            + 0.089 * step * sin(p)
            - 0.061 * murmur
            + 0.081 * hit
            + 0.061 * grin,
            0.021 * cos(p)
            + 0.107 * step * cos(p)
            + 0.031 * hush
            - 0.084 * leap
            + 0.171 * hit
            - 0.097 * grin,
            0,
        )
    )
    root = Q(
        Z,
        0.021 * sin(p)
        + 0.136 * step * cos(p)
        - 0.091 * murmur
        + 0.033 * leap
        - 0.173 * hit
        + 0.301 * grin
        - 0.219 * sink,
    )
    key("Root", root, drift)
    aim = V(
        (
            0.033 * cos(p)
            + 0.136 * step * sin(2 * p)
            + 0.231 * murmur
            - 0.133 * hush
            - 0.109 * hit
            - 0.171 * grin,
            0.021 * sin(p)
            + 0.144 * step * cos(p)
            + 0.064 * murmur
            - 0.141 * hush
            + 0.156 * hit
            - 0.071 * grin,
            0,
        )
    )
    twist = Q(
        Z,
        0.076 * cos(p)
        + 0.163 * step * sin(p)
        + 0.141 * murmur
        - 0.318 * hush
        + 0.517 * hit
        - 0.216 * lift
        + 0.317 * scatter
        - 0.076 * shut,
    )
    aim = aim.lerp(root.inverted() @ (V((0, -1.179, 0.042)) - origin - drift), leap)
    key("Head", twist, aim)
    key(
        "Mouth",
        Q(
            Z,
            0.062 * sin(p)
            + 0.041 * step
            + 0.173 * murmur
            + 0.091 * leap
            - 0.247 * hit
            + 0.161 * grin
            - 0.117 * sink,
        ),
        Y
        * (
            0.018 * sin(p)
            + 0.037 * step
            + 0.019 * hush
            - 0.037 * leap
            + 0.041 * hit
            + 0.047 * grin
        ),
    )
    key(
        "Lip",
        Q(
            Z,
            0.033 * sin(3 * p)
            - 0.091 * murmur
            + 0.159 * hit
            - 0.133 * grin
            + 0.073 * sink,
        ),
        Y
        * (
            -0.011
            - 0.011 * cos(3 * p)
            - 0.013 * step
            - 0.037 * murmur
            - 0.063 * leap
            - 0.041 * hit
            - 0.067 * grin
            + 0.009 * shut
        ),
    )
    for i, (n, c, a, b, r) in enumerate(ponds):
        phase = p - i * 0.736
        wake = cue(4 + i * 2, 12 + i * 2, 51 + i, 64 + i)
        blink = (0.5 + 0.5 * sin(phase)) ** 21
        blink = min(1, max(blink * (1 - wake), wake if i != 5 else 0, hit, shut))
        scale = (
            1
            + 0.093 * sin(phase)
            + 0.053 * step
            - 0.041 * hush
            + 0.231 * leap
            - 0.113 * hit
            + 0.317 * grin
            - 0.133 * shut
        )
        key(
            n,
            Q(
                Z,
                0.069 * cos(phase)
                + 0.111 * step * sin(phase)
                + 0.161 * wake
                - 0.326 * hit
                + 0.217 * scatter
                - 0.317 * sink,
            ),
            V(
                (
                    0.043 * sin(phase)
                    + 0.053 * step * cos(phase)
                    - 0.076 * hush
                    + 0.074 * hit
                    + 0.091 * grin,
                    0.024 * cos(phase)
                    + 0.061 * step * sin(phase)
                    - 0.041 * murmur
                    - 0.636 * (i == 5) * leap
                    + 0.062 * lift
                    - 0.103 * scatter,
                    0,
                )
            ),
        )
        key(
            f"Wave.{i}",
            Q(
                Z,
                0.097 * sin(phase)
                - 0.131 * step
                + 0.116 * wake
                + 0.134 * hit
                - 0.176 * grin
                + 0.121 * sink,
            ),
        )
        key(
            f"Sight.{i}",
            Q(
                Z,
                0.121 * sin(phase)
                + 0.121 * step * cos(p)
                + 0.147 * wake
                - 0.091 * hit
                + 0.153 * grin
                - 0.147 * shut,
            ),
        )
        for joint, radius in [(f"Wave.{i}", scale), (f"Sight.{i}", 1 - 0.998 * blink)]:
            bone = rig.pose.bones[joint]
            bone.scale = (radius, radius, 1)
            bone.keyframe_insert("scale", frame=round(t * counts[name]))
        for s in sides:
            joint = f"Lid.{i}.{s}"
            key(
                joint,
                Q(
                    Z,
                    0.063 * sin(phase)
                    + 0.021 * step
                    + 0.073 * wake
                    + 0.147 * hit
                    - 0.136 * grin
                    + 0.039 * sink,
                ),
                -s * b * 0.394 * blink * axes(r)[1],
            )


bake(rig, tuple(counts.values()), pose)
