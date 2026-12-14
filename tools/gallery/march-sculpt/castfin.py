"""Castfin • Last ray. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Castfin", bpy.data.armatures.new("tarn_netters"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(64907)
rand = rng.uniform
hub = V((0, 0, 0.393))
snout = V((0, -0.443, 0.391))
bones["Root"].head = hub
bones["Root"].tail = hub - 0.243 * Y
joint("Back", hub, hub + 0.374 * Y, "Root")
joint("Head", snout, snout - 0.294 * Y, "Back")
joint("Lip", snout - 0.271 * Y, snout - 0.382 * Y, "Head")
for s in sides:
    p = hub + 0.169 * s * X
    joint(f"Wing.{s}", p, p + 0.661 * s * X, "Back")
    p += 0.661 * s * X
    joint(f"Curl.{s}", p, p + 0.231 * s * X, f"Wing.{s}")
    p = snout + V((s * 0.079, -0.236, -0.031))
    joint(f"Barb.{s}", p, p - 0.191 * Y, f"Head")
for i in range(4):
    p = hub + Y * (0.421 + 0.284 * i)
    joint(f"Tail.{i}", p, p + Y * 0.284, "Back" if i == 0 else f"Tail.{i-1}")
# A grounded net. The central swivel stays in place while a rolling
# sequence of weights hits the mud around it.
anchor = V((0, -0.114, 0.029))
joint("Net", anchor, anchor + 0.131 * Y, "Root")
nodes = []
for i in range(18):
    a = tau * i / 18
    c = anchor + V((1.317 * sin(a), -1.317 * cos(a), 0.047))
    nodes.append((f"Knot.{i}", c))
    joint(f"Knot.{i}", c, c + 0.101 * Z, "Net")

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


noise = np.random.default_rng(65377)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.042
mottle = (
    np.sin(x * 0.079 + 2 * np.sin(y * 0.063))
    + np.cos(y * 0.047 + x * 0.034 + 1.41 * np.sin(x * 0.071 + y * 0.079))
    + 0.431 * np.sin(0.183 * y + 0.216 * x)
    + 0.171 * np.cos(0.241 * y + 0.392 * x)
    + grain * 6
)
tint = (
    0.126 * (mottle > 1.16)
    + 0.046 * (mottle > 1.39)
    - 0.083 * (mottle < -0.661)
    + 0.071 * (mottle < -1.53)
)
hide = mesh.front = pigment(
    "Dappled mantle",
    np.array((0.211, 0.164, 0.129)) + (grain + tint)[:, :, None],
    0.463,
)
pale = finish("Cartilage", (0.177, 0.146, 0.121))
deep = finish("Gill", (0.031, 0.019, 0.016))
net = finish("Cast net", (0.096, 0.176, 0.174), 0.169, 0.371)
cord = finish("Drawstring", (0.263, 0.291, 0.247), 0.247, 0.321)
knot = finish("Reed knots", (0.291, 0.119, 0.054), 0.417, 0.291)
iris = finish("Amber", (0.683, 0.369, 0.079), 0.327, 0.194)
pupil = finish("Wet pupil", (0.004, 0.003, 0.004), 0.191, 0.119)
glint = finish("Gleam", (0.814, 0.791, 0.716), 0.197, 0.174, 0.216)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Back")
start_uv = len(mesh.verts)
oval(hub, 0.312 * X, 0.669 * Y, 0.179 * Z, hide, w, 42, 26, (0.481, 0.463))
oval(hub - 0.089 * Z, 0.247 * X, 0.576 * Y, 0.111 * Z, pale, w, 26, 18)
for s in sides:

    def wing(t, v):
        y = 0.129 * t + (-0.614 + 0.134 * t + 0.453 * t**4) * cos(tau * v)
        z = (
            0.127 * sin(tau * v) * (0.971 - t**1.976)
            + 0.107 * t**6
            + 0.043 * sin(t * 7.7)
            + 0.076 * t
            + 0.016 * cos(39 * t + 6 * v)
        )
        return hub + V((s * (0.113 + 1.046 * t), y, z))

    def bind(t):
        return (
            mix("Back", f"Wing.{s}", ease(t / 0.326))
            if t < 0.326
            else mix(
                f"Wing.{s}", f"Curl.{s}", ease(min(1, max(0, (t - 0.553) / 0.356)))
            )
        )

    grid(58, 57, lambda t, v: (wing(t, v), bind(t), (t, v)), hide)
    tube(lambda t: wing(t, 0.5), 0.011, bind, knot, 41, 6)
    for i in range(24):
        f = 0.061 + 0.038 * i

        def ray(t):
            return wing(f + 0.029 * t, 0.286 - 0.294 * t) + 0.003 * Z

        tube(
            ray,
            lambda t: 0.0039 * sin(pi * t),
            lambda t: bind(f + 0.029 * t),
            pale,
            19,
            5,
        )
    for j in range(5):
        p = hub + s * 0.196 * X - 0.199 * Y + 0.049 * j * Y - 0.109 * Z
        arc([p, p - 0.058 * Z, p - 0.107 * Z - s * 0.099 * X], 0.006, w, deep, 11)
for i in range(4):
    w = group(f"Tail.{i}")
    c = hub + Y * (0.421 + 0.284 * i)

    def spine(t):
        return c + t * 0.287 * Y

    tube(spine, lambda t: 0.029 + 0.117 * (1 - (t + i) / 4) ** 1.437, w, hide, 19, 17)
    for j in range(8):
        q = spine(j / 8) + Z * (0.029 + 0.116 * (1 - (i + j / 8) / 4) ** 1.437)
        arc(
            [q, q + 0.023 * Z, q + 0.061 * Y + 0.043 * Z],
            lambda t: 0.014 * (1 - t),
            w,
            pale,
            6,
            5,
        )
    for s in sides:
        if i in [0, 2, 3]:

            def tip(t, v):
                return c + V(
                    (
                        s * (0.031 + 0.109 * sin(t * pi) * v),
                        0.341 * t + 0.056 * v,
                        0.109 * t * v - 0.041 * sin(pi * t),
                    )
                )

            grid(17, 11, lambda t, v: (tip(t, v), w, (v, t)), hide)
            tube(lambda t: tip(t, 0.976), 0.005, w, knot, 14, 5)

w = group("Head")
oval(snout, 0.211 * X, 0.291 * Y, 0.139 * Z, hide, w, 37, 21)
oval(snout - 0.193 * Y - 0.044 * Z, 0.169 * X, 0.121 * Y, 0.051 * Z, deep, w)
oval(snout - 0.213 * Y - 0.081 * Z, 0.133 * X, 0.091 * Y, 0.041 * Z, pale, group("Lip"))
for s in sides:
    q = snout + V((s * 0.146, -0.134, 0.071))
    d = V((s * 0.517, -0.611, 0.599)).normalized()
    u = Z.cross(d).normalized()
    v = u.cross(d)
    oval(q, 0.069 * u, 0.061 * v, 0.036 * d, hide, w, 21, 12)
    oval(q + 0.019 * d, 0.044 * u, 0.041 * v, 0.039 * d, pupil, w, 18, 11)
    ring(q + 0.051 * d, 0.023 * u, 0.023 * v, 0.004, w, iris, 28)
    bead(q + 0.058 * d + 0.013 * u - 0.009 * v, 0.006, w, glint)
    arc([q - 0.061 * u, q - 0.051 * v + 0.063 * d, q + 0.066 * u], 0.013, w, hide, 17)
    for i in range(13):
        p = snout + V((s * (0.029 + 0.009 * i), -0.293 + 0.004 * i, 0.019 - 0.003 * i))
        bead(p, 0.006, w, knot)
    c = snout + V((s * 0.079, -0.236, -0.031))
    w2 = group(f"Barb.{s}")
    for j in range(6):
        d = c + V((0.021 * j * s, 0, 0))
        q = d + V((0.081 * s, -0.131, -0.047))
        tip = q + V((s * 0.044, -0.041 - 0.023 * j, -0.091 - 0.013 * j))
        arc(
            [d, q, tip],
            lambda t: 0.011 * (1 - 0.876 * t),
            w2,
            pale if j % 2 else hide,
            13,
        )
# Bind-space marbling runs continuously from the head to the curling fins.
# A shared field avoids a hard seam where the raised central body meets the
# softer lateral disc and carries over the jointed tail.
for i in range(start_uv, len(mesh.verts)):
    p = mesh.verts[i] - hub
    mesh.uvs[i] = (0.426 + p.x * 0.427 + 0.089 * p.z, 0.519 + p.y * 0.467 + 0.127 * p.z)
for i in range(23):
    t = i / 27
    p = hub + V(
        (0, -0.517 + 1.109 * t, 0.179 * sqrt(1 - ((-0.517 + 1.109 * t) / 0.669) ** 2))
    )
    arc(
        [p, p + 0.019 * Z, p + 0.029 * Z + 0.047 * Y],
        lambda t: 0.013 * (1 - t),
        group("Back"),
        pale,
        8,
    )

# Translucency comes from the gaps between the fibres. The two outer
# rows hang lower than the radial drawstrings, even as the net folds.
w = group("Net")
oval(anchor, 0.077 * X, 0.077 * Y, 0.029 * Z, knot, w, 17, 10)
for i, (n, c) in enumerate(nodes):
    m, d = nodes[(i + 1) % len(nodes)]
    w = group(n)
    oval(c, 0.034 * X, 0.034 * Y, 0.039 * Z, knot, w, 12, 8)
    ring(c, 0.041 * X, 0.041 * Y, 0.005, w, cord, 16)
    for j in range(3):

        def line(t):
            return (
                anchor.lerp(c, t)
                + Z * (0.083 * sin(pi * t) + 0.011 * sin(5 * t + j) * t * (1 - t))
                + (c - anchor).cross(Z) * (0.011 * j * sin(pi * t))
            )

        tube(
            line,
            0.0041 if j else 0.0081,
            lambda t: mix("Net", n, t),
            net if j else cord,
            21,
            5,
        )
    for j in range(1, 6):
        a = j / 5

        def loop(t):
            return (
                anchor.lerp(c.lerp(d, t), a)
                + Z * (0.081 * sin(a * pi) - 0.011 * sin(pi * t))
                + (anchor - c.lerp(d, t)) * (0.043 * sin(pi * t))
            )

        def bind(t):
            return (("Net", 1 - a), (n, a * (1 - t)), (m, a * t))

        tube(loop, 0.0071 if j == 5 else 0.0041, bind, cord if j % 2 else net, 19, 5)
        if j == 5:
            for k in range(15):
                side = 1 if k % 2 else 0

                def fan(t):
                    return (
                        loop(side * (1 - t) + t * k / 15)
                        + (anchor - c.lerp(d, side)) * (0.123 * t * (1 - t))
                        + 0.016 * sin(pi * t) * Z
                    )

                tube(
                    fan,
                    0.0029,
                    lambda t: bind(side * (1 - t) + t * k / 15),
                    net if k % 3 else cord,
                    14,
                    4,
                )

mesh.finish("Tarn netter")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    load = cue(3, 16, 21, 39)
    spread = cue(14, 29, 39, 57)
    cast = cue(38, 50, 50.01, 77)
    pull = cue(56, 71, 76, 94)
    hit = beat("Hit", 0.013, 0.219, 0.33, 0.816)
    lift = beat("Hit", 0.239, 0.517, 0.671, 0.993)
    show = beat("Victory", 0.027, 0.33, 0.496, 0.848)
    wheel = beat("Victory", 0.174, 0.561, 0.659, 0.961)
    sink = beat("Yield", 0.012, 0.941)
    sag = beat("Yield", 0.217, 0.936)
    root = Q(
        Z,
        0.019 * sin(p)
        + 0.093 * step * sin(p)
        - 0.091 * load
        + 0.103 * hit
        - 0.161 * wheel
        + 0.091 * sink,
    )
    key("Root", root)
    key(
        "Back",
        Q(
            Z,
            0.037 * sin(p)
            + 0.104 * step
            - 0.091 * load
            + 0.061 * cast
            + 0.319 * hit
            - 0.417 * wheel
            + 0.117 * sink,
        )
        @ Q(
            X,
            0.033 * cos(p)
            - 0.034 * step
            - 0.061 * spread
            + 0.031 * cast
            - 0.061 * hit
            - 0.097 * show
            + 0.037 * sag,
        ),
        V(
            (
                0.013 * sin(p) + 0.081 * step * cos(p) - 0.086 * load + 0.114 * hit,
                0.023 * cos(p)
                + 0.096 * step * sin(p)
                + 0.104 * load
                - 0.273 * cast
                + 0.049 * hit
                - 0.083 * show,
                0.031 * sin(p)
                + 0.071 * step
                + 0.169 * spread
                + 0.081 * cast
                + 0.133 * hit
                + 0.221 * show
                - 0.039 * sink,
            )
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.064 * sin(p)
            - 0.087 * step
            + 0.109 * load
            - 0.139 * spread
            + 0.081 * cast
            + 0.163 * hit
            - 0.184 * show
            + 0.041 * sink,
        )
        @ Q(
            Z,
            0.037 * cos(p)
            + 0.134 * step
            - 0.104 * spread
            + 0.091 * cast
            - 0.314 * hit
            + 0.214 * wheel,
        ),
    )
    key(
        "Lip",
        Q(
            X,
            0.061 * cos(2 * p)
            + 0.113 * step
            + 0.271 * load
            + 0.311 * cast
            - 0.213 * hit
            + 0.186 * show
            - 0.197 * sag,
        ),
    )
    for s in sides:
        phase = p + 0.941 * s
        key(
            f"Wing.{s}",
            Q(
                Y,
                s
                * (
                    0.107 * sin(p)
                    + 0.147 * step * sin(2 * p)
                    - 0.281 * load
                    - 0.331 * spread
                    + 0.119 * cast
                    - 0.183 * pull
                    - 0.281 * hit
                    + 0.139 * lift
                    - 0.383 * show
                    - 0.219 * wheel
                    + 0.039 * sink
                ),
            ),
        )
        key(
            f"Curl.{s}",
            Q(
                Y,
                s
                * (
                    -0.131
                    + 0.106 * cos(phase)
                    + 0.142 * step * cos(2 * p)
                    - 0.411 * load
                    + 0.263 * spread
                    - 0.109 * cast
                    - 0.216 * hit
                    + 0.281 * show
                    + 0.121 * sag
                ),
            ),
        )
        key(
            f"Barb.{s}",
            Q(
                Z,
                s
                * (
                    0.073 * sin(phase)
                    + 0.104 * step
                    + 0.131 * load
                    + 0.314 * cast
                    - 0.331 * hit
                    + 0.211 * wheel
                    + 0.134 * sink
                ),
            ),
        )
    for i in range(4):
        phase = p - i * 0.647
        key(
            f"Tail.{i}",
            Q(
                Z,
                0.114 * sin(phase)
                + 0.147 * step * sin(phase)
                - 0.213 * load
                + 0.227 * cast
                - 0.261 * hit
                + 0.239 * show
                + 0.091 * sink,
            )
            @ Q(
                X,
                0.061
                + 0.037 * sin(phase)
                + 0.031 * step
                + 0.066 * load
                - 0.037 * cast
                + 0.067 * hit
                + 0.161 * show
                - 0.037 * sag,
            ),
        )
    key(
        "Net",
        root.inverted()
        @ Q(
            Z,
            0.021 * cos(p)
            - 0.033 * step * sin(p)
            + 0.137 * load
            - 0.166 * hit
            + 0.173 * wheel
            - 0.132 * sink,
        ),
    )
    for i, (n, c) in enumerate(nodes):
        phase = p + i * 0.631
        drop = cue(9 + 2 * i, 16 + 2 * i, 52 + i, 67 + i)
        r = (
            0.751
            + 0.023 * sin(phase)
            + 0.031 * step
            - 0.147 * load
            + 0.207 * drop
            + 0.291 * cast
            - 0.233 * hit
            + 0.242 * show
            - 0.294 * sink
        )
        h = (
            0.073
            + 0.036 * sin(phase)
            + 0.047 * step
            + 0.104 * load
            + 0.159 * hit
            + 0.263 * show
            + 0.071 * sink
        )
        d = c - anchor
        d.z = 0
        r += (1.236 - r) * cast
        key(
            n,
            Q(
                Z,
                0.061 * cos(phase)
                + 0.146 * step
                - 0.163 * load
                + 0.133 * cast
                - 0.191 * hit
                + 0.241 * wheel
                - 0.137 * sag,
            ),
            (r - 1) * d + Z * (0.039 - c.z + h * (1 - drop)),
        )


bake(rig, tuple(counts.values()), pose)
