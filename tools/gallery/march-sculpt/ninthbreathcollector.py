"""Collector of the Ninth Breath • Ninth exhalation. Blender 4.3 -- model.glb."""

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
    "Collector of the Ninth Breath", bpy.data.armatures.new("breath-tithe")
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
rng = random.Random(62145)
rand = rng.uniform
hub = V((0, 0.041, 1.296))
bones["Root"].head = hub
bones["Root"].tail = hub + 0.291 * Z
joint("Bowl", hub + 0.041 * Z, hub + 0.426 * Z, "Root")
joint("Base", hub - 0.046 * Z, hub - 0.414 * Z, "Root")
joint("Lung", hub, hub + 0.213 * Y, "Root")
joint("Ghost", hub, hub - 0.139 * Y, "Lung")
masks = []
for i in range(9):
    a = tau * i / 9
    q = hub + V((0.789 * sin(a), -0.139 + 0.163 * sin(a * 3), 0.864 * cos(a)))
    n = (
        "Head"
        if i == 0
        else "Mask.1" if i == 1 else "Mask.-1" if i == 8 else f"Mask.{i}"
    )
    joint(n, q, q + 0.161 * Z, "Root")
    joint(f"Glow.{i}", q - 0.127 * Y, q - 0.214 * Y, n)
    joint(f"Line.{i}", q - 0.121 * Z, q - 0.371 * Z, n)
    masks.append((n, q, a))
for i in range(11):
    a = tau * i / 11
    q = hub + V((0.219 * sin(a), -0.213 * cos(a), -0.431))
    joint(f"Cord.{i}", q, q - 0.316 * Z, "Base")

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


noise = np.random.default_rng(62595)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.039
chip = (
    0.027 * np.sin(0.31 * x) * np.cos(0.216 * y)
    + 0.031 * np.cos(0.043 * x + 0.061 * y)
    + 0.023 * np.sin(0.271 * y + 0.216 * x)
)
shell = mesh.front = pigment(
    "Ashen respirator",
    np.array((0.183, 0.161, 0.154)) + (grain + chip)[:, :, None],
    0.417,
)
dark = finish("Bore", (0.003, 0.004, 0.006), 0.131, 0.539)
breath = finish("Last breath", (0.114, 0.631, 0.981), 0.163, 0.231, 1.67)
mist = finish("Smoke", (0.041, 0.193, 0.319), 0.317, 0.316, 0.249)
gilt = finish("Bellows", (0.191, 0.086, 0.043), 0.713, 0.313)
tin = finish("Tithe silver", (0.347, 0.319, 0.306), 0.671, 0.316)
latch = finish("Restitution", (0.461, 0.219, 0.119), 0.661, 0.381)
ash = finish("Oxide", (0.036, 0.029, 0.024), 0.241, 0.513)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# Scalloped bellows, copper ferrules, swept ribs and a suspended turbine.
for s in sides:
    w = group("Bowl" if s > 0 else "Base")

    def bell(t, v):
        a = tau * v
        r = 0.176 + 0.102 * sin(t * pi * 0.847) + 0.012 * cos(a * 21)
        return hub + V(
            (r * sin(a), -r * cos(a), s * (0.466 - 0.201 * t + 0.021 * sin(9 * a) * t))
        )

    grid(21, 84, lambda t, v: (bell(t, v), w, (v, t)), shell)
    for j, t in enumerate([0.031, 0.116, 0.207, 0.393, 0.814, 0.921, 0.994]):
        tube(
            lambda v: bell(t, v),
            0.014 if j in (0, 3, 6) else 0.008,
            w,
            gilt if j % 2 == 0 else latch,
            85,
            6,
        )
    for i in range(21):
        v = i / 21
        tube(lambda t: bell(t, v), 0.006, w, tin, 14)
        bead(bell(0.573, v), 0.013, w, latch)
    for i in range(12):
        a = i * tau / 12
        ring(
            hub + 0.153 * V((sin(a), cos(a), 0)) + 0.449 * s * Z,
            0.034 * V((cos(a), -sin(a), 0)),
            0.053 * Z,
            0.006,
            w,
            ash,
            13,
        )
w = group("Lung")
for i in range(23):
    a = i * tau / 23

    def rib(t):
        b = a + 0.189 * sin(tau * t)
        r = 0.139 + 0.109 * (1 - sin(pi * t))
        return hub + V((r * sin(b), -r * cos(b), 0.551 * (t - 0.5)))

    tube(rib, 0.008, w, tin if i % 2 else gilt, 24)
    for t in [0.19, 0.799]:
        bead(rib(t), 0.012, w, latch)
for j in range(14):

    def ghost(t):
        a = tau * j / 14 + 3 * t + sin(8 * t + j)
        return hub + V((0.103 * sin(a), -0.101 * cos(a), 0.721 * (t - 0.5)))

    tube(ghost, lambda t: 0.006 * sin(pi * t), w, mist, 24, 5)
w = group("Ghost")
for i in range(13):
    a = tau * i / 13
    d = V((sin(a), 0, cos(a)))
    tube(
        lambda t: hub
        + 0.041 * d * (0.73 + 1.21 * t)
        + V((0.014 * sin(i), 0.091 * (t - 0.5), 0.014 * cos(i))),
        lambda t: 0.011 * (1 - t),
        w,
        breath,
        8,
        6,
    )
for i in range(11):
    a = tau * i / 11
    q = hub + V((0.219 * sin(a), -0.213 * cos(a), -0.431))
    end = V((0.121 * sin(a), 0.121 * cos(a), 0.271 + rand(-0.126, 0.224)))
    w = group(f"Cord.{i}")

    def cord(t):
        return q.lerp(end, t) + 0.033 * sin(pi * t) * V(
            (cos(t * 13 + i), sin(t * 13 + i), 0)
        )

    tube(cord, lambda t: 0.008 + 0.009 * (1 - t), w, shell, 31, 7)
    for j in range(7):
        ring(
            cord((j + 0.5) / 7),
            0.017 * X,
            0.017 * Y,
            0.004,
            w,
            gilt if j % 3 else tin,
            10,
            4,
        )
    bead(end, 0.012, w, latch)

for i, (n, q, a) in enumerate(masks):
    w = group(n)

    # The outer shell sweeps around the occiput. Its return folds in
    # towards a real, closed recess rather than a hole through the mask.
    def rim(t, v):
        b = v * tau
        width = mesh.smooth([0.091, 0.114, 0.134, 0.139, 0.121, 0.071, 0], 6 * t)
        height = mesh.smooth([0.092, 0.144, 0.164, 0.181, 0.151, 0.093, 0], 6 * t)
        reach = mesh.smooth([-0.117, -0.109, -0.063, 0.021, 0.089, 0.119, 0.139], 6 * t)
        return q + V(
            (width * sin(b) * (1 + 0.106 * cos(b)), reach, height * cos(b) + 0.024 * t)
        )

    grid(17, 31, lambda t, v: (rim(t, v), w, (v, t)), shell)
    grid(8, 29, lambda t, v: (rim(0, v).lerp(q + 0.049 * Y, t), w, (v, t)), dark)
    for k, t in enumerate([0, 0.061, 0.419, 0.486]):
        tube(lambda v: rim(t, v), 0.007, w, gilt if k % 2 else ash, 38, 6)
    for j in range(13):
        bead(rim(0.417, j / 13), 0.008, w, tin)
        bead(rim(0.037, j / 13), 0.005, w, latch)
    for s in sides:
        c = q + V((s * 0.101, -0.064, -0.081))
        for j in range(3):
            ring(
                c - 0.011 * j * Y,
                (0.044 - j * 0.006) * X,
                (0.044 - j * 0.006) * Z,
                0.008,
                w,
                [ash, gilt, tin][j],
                17,
            )
        oval(c, 0.039 * X, 0.014 * Y, 0.039 * Z, dark, w, 11, 8)
        for j in range(5):
            tube(
                lambda t: c + V((0.011 * (j - 2), -0.026, 0.047 * (t - 0.5))),
                0.0023,
                w,
                latch,
                2,
                4,
            )
        arc(
            [c - 0.061 * s * X, c - 0.103 * Z, q + V((0.03 * s, -0.111, -0.204))],
            0.009,
            w,
            shell,
            13,
        )
    bead(q - 0.141 * Z - 0.116 * Y, 0.012, w, latch)
    if i == 0:
        # Blue mineral crazing remains when the ninth breath goes dark.
        for j in range(9):

            def fault(t):
                v = (j + 0.137 * sin(t * 21 + j) + 0.127 * sin(t * 11)) / 9
                return rim(0.331 * t, v) - Y * 0.011

            tube(fault, 0.0029, w, mist, 24, 5)
            arc(
                [fault(0.4), fault(0.36) + 0.011 * X, fault(0.511) + 0.027 * X],
                0.0011,
                w,
                breath,
                6,
                4,
            )
        tube(lambda t: rim(0.069, t) - 0.011 * Y, 0.0024, w, breath, 49, 5)
    # Eight small breaths, ninth principal exhalation.
    w = group(f"Glow.{i}")
    h = q - 0.127 * Y
    for j in range(4):

        def smoke(t):
            b = tau * t + 0.291 * j
            r = 0.096 + 0.017 * sin(7 * b + j) + 0.022 * j
            return h + V((r * sin(b), 0.041 * cos(5 * b + j), 1.176 * r * cos(b)))

        tube(smoke, 0.004, w, breath if j == 1 else mist, 49, 4)
        for l in range(7):
            p = smoke((l + 0.112 * j) / 7) + V(
                (rand(-0.044, 0.044), 0, rand(-0.029, 0.061))
            )
            bead(p, 0.005, w, breath)
    ring(h, 0.031 * X, 0.031 * Z, 0.006, w, breath, 22, 5)
    w = group(f"Line.{i}")

    def chain(t):
        return q + V(
            (
                0.096 * cos(pi * t),
                -0.019 - 0.081 * sin(pi * t),
                -0.081 - 0.231 * sin(pi * t),
            )
        )

    tube(chain, 0.004, w, ash, 22, 4)
    for j in range(16):
        k = (j + 0.5) / 16
        d = (chain(k + 0.013) - chain(k - 0.013)).normalized()
        ring(
            chain(k),
            d * 0.022,
            (Y if j % 2 else d.cross(Y)) * 0.01,
            0.004,
            w,
            gilt if j % 2 else tin,
            8,
            4,
        )

    k, r, b = masks[(i + 1) % 9]

    def bridge(t):
        return q.lerp(r, t) + 0.077 * Y - 0.041 * Z * sin(pi * t)

    def wire(t):
        return mix(n, k, t)

    tube(bridge, 0.009, wire, ash, 17)
    for j in range(12):
        h = (j + 0.5) / 12
        d = (r - q).normalized()
        ring(bridge(h), d.cross(Y) * 0.016, Y * 0.016, 0.005, wire(h), latch, 9, 4)
    t = hub + 0.239 * V((sin(a), 0, cos(a))) + 0.173 * Z * (1 if cos(a) > 0 else -1)
    anchor = "Bowl" if cos(a) > 0 else "Base"

    def line(v):
        return (q + 0.093 * Y).lerp(t, v) - 0.061 * sin(pi * v) * Z

    tube(line, 0.011, lambda v: mix(n, anchor, v), gilt, 14)
    for j in range(6):
        h = (j + 0.5) / 6
        bead(line(h), 0.016, mix(n, anchor, h), tin if j % 2 else ash)

mesh.finish("Nine accounts")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    pull = cue(2, 28, 34, 48)
    arrest = cue(17, 39, 41, 54)
    toll = cue(39, 50, 50.01, 73)
    rest = cue(57, 74, 79, 94)
    jolt = beat("Hit", 0.013, 0.223, 0.279, 0.711)
    restore = beat("Hit", 0.247, 0.433, 0.577, 0.997)
    praise = beat("Victory", 0.019, 0.276, 0.413, 0.739)
    turn = beat("Victory", 0.223, 0.581, 0.688, 0.966)
    yield_down = beat("Yield", 0.023, 0.974)
    fold = beat("Yield", 0.217, 0.936)
    breath = sin(p) + 0.31 * sin(2 * p)
    wind = (
        0.036 * breath
        + 0.031 * step
        - 0.079 * pull
        + 0.086 * toll
        - 0.067 * jolt
        + 0.096 * praise
        - 0.071 * fold
    )
    shift = V(
        (
            0.016 * sin(p)
            + 0.063 * step * cos(p)
            - 0.083 * pull
            + 0.016 * toll
            - 0.127 * jolt
            + 0.036 * turn,
            0.019 * cos(p)
            + 0.137 * step * sin(p)
            + 0.049 * pull
            - 0.214 * toll
            + 0.139 * jolt
            - 0.091 * turn,
            0.029 * sin(p)
            + 0.057 * step
            + 0.039 * arrest
            + 0.061 * toll
            + 0.066 * jolt
            + 0.141 * praise
            + 0.073 * yield_down,
        )
    )
    body = Q(
        Y,
        0.029 * sin(p)
        + 0.083 * step
        - 0.131 * pull
        + 0.163 * toll
        + 0.211 * jolt
        + 0.133 * turn
        - 0.116 * yield_down,
    ) @ Q(
        Z,
        0.041 * cos(p)
        + 0.064 * step
        - 0.154 * pull
        + 0.214 * toll
        - 0.331 * jolt
        + 0.217 * turn
        - 0.104 * fold,
    )
    key("Root", body, shift)
    for s in sides:
        key(
            "Bowl" if s > 0 else "Base",
            Q(
                Z,
                s
                * (
                    0.071 * sin(p)
                    + 0.241 * step
                    - 0.341 * pull
                    + 0.319 * toll
                    - 0.246 * jolt
                    + 0.461 * turn
                    - 0.144 * yield_down
                ),
            ),
            s * wind * Z,
        )
    lung = Q(
        Z,
        0.141 * sin(p)
        + 0.129 * step
        + 0.483 * pull
        - 0.387 * toll
        - 0.411 * jolt
        + 0.614 * turn
        - 0.169 * fold,
    )
    key("Lung", lung)
    key(
        "Ghost",
        Q(
            Y,
            0.193 * breath
            + 0.137 * step
            - 0.461 * pull
            + 0.913 * toll
            - 0.221 * jolt
            + 0.281 * turn
            - 0.231 * fold,
        ),
        (body @ lung).inverted() @ (V((0, -1.884, 1.177)) - hub - shift) * toll,
    )
    b = rig.pose.bones["Ghost"]
    r = 1 + 0.219 * sin(p) + 0.761 * arrest + 1.281 * toll - 0.461 * fold
    r += (0.001 - r) * cue(50, 54, 73, 89)
    b.scale = (r,) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for i, (n, q, a) in enumerate(masks):
        phase = p - a
        awake = cue(
            1 + 4 * ((i - 1) % 9), 5 + 4 * ((i - 1) % 9), 51 + 2 * i, 59 + 2 * i
        )
        radius = (
            1
            + 0.029 * cos(phase)
            + 0.013 * step
            + 0.074 * pull
            - 0.133 * toll
            + 0.047 * jolt
            + 0.139 * praise
            - 0.271 * yield_down
        )
        orbit = (
            0.046 * sin(p)
            + 0.139 * step
            - 0.181 * pull
            + 0.149 * toll
            - 0.171 * jolt
            + 0.347 * turn
            - 0.121 * fold
        )
        delta = (
            Q(Y, orbit) @ (q - hub) * radius
            - (q - hub)
            + Y
            * (
                0.054 * sin(phase)
                - 0.113 * awake
                - 0.106 * toll
                + 0.091 * rest
                + 0.073 * restore
                - 0.147 * turn
                + 0.087 * fold
            )
        )
        twist = Q(
            Z,
            0.083 * sin(phase)
            - 0.312 * sin(a)
            + 0.103 * step
            - 0.147 * awake
            + 0.118 * toll
            - 0.233 * jolt
            + 0.347 * turn
            - 0.143 * fold,
        ) @ Q(
            X,
            0.063 * cos(phase)
            + 0.103 * step
            - 0.169 * pull
            + 0.173 * toll
            - 0.196 * jolt
            - 0.311 * praise
            + 0.713 * fold,
        )
        key(n, twist, delta)
        key(
            f"Line.{i}",
            twist.inverted()
            @ Q(
                X,
                0.073 * sin(phase)
                + 0.171 * step
                + 0.113 * pull
                - 0.181 * toll
                + 0.141 * jolt
                + 0.139 * turn
                - 0.167 * fold,
            ),
        )
        key(
            f"Glow.{i}",
            Q(
                Y,
                0.146 * cos(phase)
                + 0.139 * step
                - 0.341 * pull
                + 0.371 * toll
                - 0.294 * jolt
                + 0.421 * turn
                - 0.116 * fold,
            ),
        )
        b = rig.pose.bones[f"Glow.{i}"]
        r = (0.871 + 0.071 * sin(phase)) * (1 if i == 0 else 0.002)
        if name == "Attack":
            r = 0.001 + 0.973 * awake
        elif name == "Victory":
            r += 0.919 * praise * (i != 0)
        r *= 1 - 0.981 * yield_down
        b.scale = (r,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for i in range(11):
        phase = p - i * 0.714
        key(
            f"Cord.{i}",
            Q(
                Y,
                0.089 * sin(phase)
                + 0.106 * step
                - 0.133 * pull
                + 0.161 * toll
                - 0.214 * jolt
                + 0.117 * turn
                + 0.181 * fold,
            )
            @ Q(
                X,
                0.061 * cos(phase)
                + 0.269 * step
                + 0.163 * pull
                - 0.421 * toll
                + 0.241 * jolt
                + 0.314 * turn
                - 0.244 * fold,
            ),
        )


bake(rig, tuple(counts.values()), pose)
