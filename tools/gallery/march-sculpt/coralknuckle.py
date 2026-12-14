"""Coral Knuckle • Borrowed Lights. Blender 4.3 -- coral_knuckle/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as harbor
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
)

F = -Y
sides = (-1, 1)
rng = random.Random(891432)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Coral Knuckle", bpy.data.armatures.new("Veil Coast Frontier")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = harbor.bones = rig.data.edit_bones
root = V((0, 0, 1.239))
chest = V((0, -0.022, 1.457))
head = V((0, -0.246, 2.258))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.329 * Z, "Chest")
joint("Cord", root + 0.276 * F, root + 0.315 * F - 0.579 * Z, "Root")
legs = {}
arms = {}
for s in sides:
    a = V((0.169 * s, 0, 1.211))
    k = V((0.258 * s, -0.161, 0.683))
    b = V((0.351 * s, 0.047 * s, 0.147))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.241 * F, f"Shin.{s}")
    a = V((s * 0.334, 0.019, 2.033))
    k = V((s * 0.638, -0.033, 1.711))
    b = V((s * 0.779, -0.261, 1.216))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b - 0.191 * Z, f"Forearm.{s}")
    joint(f"Fan.{s}", a + 0.082 * Y, a + 0.389 * Z + 0.139 * Y, f"Arm.{s}")
    p = root + 0.24 * s * X
    joint(f"Skirt.{s}", p, p - 0.439 * Z, "Root")
harbor.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.497, 0.287, 0.121])
            if rough > 0.5
            else np.array([0.613, 0.736, 0.851])
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


harbor.front = indigo = patina(
    "Midnight carapace", (0.026, 0.049, 0.066), 0.484, 0.569, 0.091
)
blue = patina("Veil coast enamel", (0.051, 0.101, 0.138), 0.344, 0.493, 0.129)
rust = patina("Reef copper", (0.176, 0.083, 0.039), 0.493, 0.684, 0.148)
amber = patina("Copper flash", (0.347, 0.18, 0.059), 0.324, 0.681, 0.216)
crust = patina("Coral knuckle", (0.233, 0.045, 0.024), 0.681, 0.137, 0.191)
pink = patina("Coral crown", (0.429, 0.114, 0.064), 0.541, 0.218, 0.141)
rope = patina("Kelp twine", (0.119, 0.083, 0.047), 0.687, 0.033, 0.081)
coal = patina("Air channel", (0.008, 0.009, 0.011), 0.559, 0.034)
lamp = patina("Captured pearl", (0.071, 0.349, 0.582), 0.194, 0.371, 0, 0.446)
lentil = patina("Pearl heart", (0.677, 0.917, 1), 0.177, 0.414, 0, 1.127)


def arc(points, r, w, m, n=10, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def timber(q, x, y, z, w, m):
    # Flat boards with grain in the longest direction.
    for s in sides:
        for u, v, n in [(x, y, z * s), (x, z, -y * s), (y, z, x * s)]:
            grid(
                1,
                1,
                lambda a, b: (q + n + u * (2 * a - 1) + v * (2 * b - 1), w, (a, b)),
                m,
                u.cross(v).dot(n) > 0,
            )


C = group("Chest")
H = group("Head")
R = group("Root")


def cloth(a, t):
    w, d, y, z = profile(
        [
            (0.281, 0.21, 0, 1.081),
            (0.307, 0.237, 0, 1.324),
            (0.266, 0.211, -0.006, 1.419),
            (0.314, 0.239, -0.021, 1.71),
            (0.379, 0.268, -0.044, 1.927),
            (0.344, 0.244, -0.047, 2.036),
            (0.191, 0.164, -0.124, 2.159),
            (0.146, 0.134, -0.188, 2.266),
        ],
        t,
    )
    f = 0.019 * cos(17 * a) + 0.007 * sin(24 * a + 12 * t)
    return V(((w + f) * sin(a), y - (d + f) * cos(a), z))


def torso(t):
    return mix("Root", "Chest", ease((t - 0.189) * 3.186))


grid(40, 64, lambda t, v: (cloth(tau * v, t), torso(t), (t, v)), indigo)
for j in range(8):
    for i in range(15):
        a = (i + 0.5 * (j % 2)) * tau / 15
        t = 0.219 + 0.081 * j
        n = X * sin(a) + F * cos(a)

        def scale(u, v):
            b = a + (v - 0.5) * 0.526 * (0.27 + 0.73 * sin(pi * u) ** 0.53)
            z = t + 0.139 * u - 0.052 * abs(v - 0.5)
            return (
                cloth(b, z) + (0.009 + 0.024 * (1 - u) + 0.007 * sin(pi * v)) * n,
                torso(z),
                (u, v),
            )

        grid(8, 6, scale, indigo if (j + i) % 3 else blue)
        tube(lambda v: scale(0.03, v)[0], 0.0024, torso(t), rust, 5, 4)
        bead(scale(0.154, 0.5)[0], 0.0054, torso(t), amber)
# Six lanterns in copper cages in the chest wall.
for x, y, z, r in [
    (0, -0.311, 1.761, 0.091),
    (-0.183, -0.294, 1.899, 0.064),
    (0.183, -0.294, 1.899, 0.064),
    (0.165, -0.269, 1.664, 0.046),
    (-0.165, -0.269, 1.664, 0.046),
    (0.067, -0.274, 1.561, 0.032),
]:
    p = V((x, y, z))
    oval(p, r * X, r * 0.772 * Y, r * Z, lamp, C, 23, 14)
    ring(p, r * X, r * Z, 0.011, C, rust, 29, 6)
    ring(p - 0.014 * F, r * 1.13 * X, r * 1.13 * Z, 0.009, C, amber, 27, 5)
    for a in [pi / 4, pi * 0.75]:
        tube(
            lambda t: p
            + r * ((X * cos(a) + Z * sin(a)) * cos(pi * t) + 0.788 * F * sin(pi * t)),
            0.0041,
            C,
            rust,
            19,
            6,
        )
    bead(p + 0.741 * r * F, 0.238 * r, C, lentil)
# Each lamp sits proud of the breastplate.

# Deep helm with a fluted spine and outward-curling side spurs.
oval(head + 0.037 * Y - 0.041 * Z, 0.107 * X, 0.097 * Y, 0.144 * Z, indigo, H, 26, 16)
for j in range(4):

    def helm(t, v):
        a = tau * v
        w, d, z = profile(
            [
                (0.159, 0.201, -0.114),
                (0.166, 0.186, -0.021),
                (0.097, 0.159, 0.117),
                (0.041, 0.117, 0.213),
                (0.003, 0.006, 0.309),
            ],
            t,
        )
        f = 0.019 * cos(9 * a) * (1 - t)
        return (
            head
            + V(
                (
                    ((w + f) * (1 - 0.097 * j)) * sin(a),
                    0.028 * j + 0.091 * t - (d + f) * cos(a),
                    z + 0.048 * j - 0.137 * (1 - t) ** 3 * max(0, cos(a)) ** 6,
                )
            ),
            H,
            (t, v),
        )

    grid(24, 39, helm, blue if j == 0 else indigo)
    tube(lambda v: helm(0.014, v)[0], 0.009, H, rust, 41, 6)
    for s in sides:
        p = helm(0.147, 0.25 * s)[0]
        arc(
            [
                p,
                p + 0.036 * s * X + 0.067 * Z,
                p + 0.031 * s * X + 0.101 * Z + 0.051 * Y,
            ],
            lambda t: 0.026 * (1 - 0.969 * t),
            H,
            blue,
            11,
            6,
        )
        for a in [0.036, 0.126, 0.213]:
            tube(
                lambda t: helm(t, s * a)[0],
                lambda t: 0.007 * (1 - 0.821 * t),
                H,
                indigo if a < 0.1 else rust,
                18,
                5,
            )
        if j == 0:
            for i in range(5):

                def ridge(t):
                    p = helm(0.093 + 0.097 * i + 0.199 * t, s * (0.003 + 0.161 * t))[0]
                    return p + (p - head).normalized() * 0.006

                tube(ridge, lambda t: 0.012 * (1 - 0.87 * t), H, indigo, 17, 6)
                tube(
                    lambda t: ridge(t) + 0.009 * F,
                    lambda t: 0.0034 * (1 - 0.79 * t),
                    H,
                    rust,
                    17,
                    4,
                )
                bead(ridge(0.453) + 0.013 * F, 0.006, H, amber)
arc(
    [
        head + 0.203 * F - 0.237 * Z,
        head + 0.224 * F - 0.018 * Z,
        head + 0.171 * F + 0.133 * Z,
        head + 0.083 * F + 0.297 * Z,
        head + 0.089 * Y + 0.454 * Z,
    ],
    lambda t: 0.026 * sin(pi * t) + 0.003,
    H,
    blue,
    27,
    8,
)
for i in range(6):
    p = head + 0.216 * F + (0.037 * i - 0.134) * Z
    bead(p, 0.005, H, amber)
for j in range(4):
    p = root + (0.039 + 0.023 * j) * Z
    ring(p, 0.315 * X, 0.266 * Y + (0.032 - 0.009 * j) * Z, 0.016, R, rope, 46, 6)
for s in sides:
    W = group(f"Skirt.{s}")
    for j in range(4):

        def scale(t, v):
            a = (0.293 + v * 2.729) * s
            d = 0.337 + 0.046 * t + 0.013 * j + 0.017 * sin(v * 34)
            return (
                V(
                    (
                        d * sin(a),
                        -0.765 * d * cos(a),
                        1.322
                        - 0.084 * j
                        - 0.213 * t
                        - 0.116 * sin(v * pi)
                        + 0.034 * cos(18 * v) * t,
                    )
                ),
                mix("Root", f"Skirt.{s}", (j + t) / 4),
                (t, v),
            )

        grid(17, 53, scale, indigo, s > 0)
        tube(lambda v: scale(0.988, v)[0], 0.007, W, rust, 55, 5)
        p = scale(0.573, 0.135)[0]
        oval(p, 0.037 * X, 0.039 * Y, 0.037 * Z, rust, W)
        ring(p + 0.029 * F, 0.018 * X, 0.021 * Z, 0.007, W, amber, 13)
for i in range(5):
    p = root + 0.273 * F + 0.059 * Z
    w = group("Cord")
    arc(
        [
            p,
            p + 0.111 * F - 0.077 * Z,
            p + 0.189 * F + (i - 2) * 0.036 * X - 0.372 * Z,
            p + 0.181 * F + (i - 2) * 0.057 * X - (0.483 + 0.069 * (i % 3)) * Z,
        ],
        0.012,
        w,
        rope,
        15,
        5,
    )
    q = p + 0.181 * F + (i - 2) * 0.057 * X - (0.483 + 0.069 * (i % 3)) * Z
    oval(q, 0.02 * X, 0.021 * Y, 0.041 * Z, rust, w)
    ring(q, 0.024 * X, 0.024 * Y, 0.006, w, amber, 12)


def limb(a, b, d, u, v, radii):
    def at(t, x):
        p = path([a, b, d], t)
        axis = (
            path([a, b, d], min(1, t + 0.001)) - path([a, b, d], max(0, t - 0.001))
        ).normalized()
        normal = X.cross(axis).normalized()
        r = harbor.smooth(radii, t * (len(radii) - 1)) * (
            1 + 0.048 * cos(11 * x * tau + 3 * t)
        )
        return (
            p + r * (normal * cos(tau * x) + axis.cross(normal) * sin(tau * x)),
            mix(u, v, ease((t - 0.363) * 3.781)),
            (t, x),
        )

    grid(31, 24, at, indigo)
    return at


for s in sides:
    a, k, b = legs[s]
    leg = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.164, 0.142, 0.115, 0.12, 0.129, 0.112, 0.091],
    )
    for start in [0.551, 0.861]:
        for j in range(4):
            t = start + j * 0.021
            tube(lambda v: leg(t, v)[0], 0.009, leg(t, 0)[1], rope, 24, 5)
    shin = group(f"Shin.{s}")
    oval(k + 0.079 * F, 0.111 * X, 0.071 * Y, 0.126 * Z, blue, shin, 18, 12)
    for j in range(4):
        p = b.lerp(k, 0.192 + 0.191 * j)
        oval(p + 0.089 * Y, 0.057 * X, 0.126 * Y - 0.096 * Z, 0.046 * Z, blue, shin)
        ring(p, 0.108 * X, 0.116 * Y - 0.083 * Z, 0.006, shin, rust, 24)
    # Four load-bearing toe rays and three cupped membranes, each
    # recessed from the raised knuckle ridges and cut back at the tip.
    foot = group(f"Foot.{s}")
    oval(b - 0.039 * Z, 0.098 * X, 0.121 * Y, 0.108 * Z, indigo, foot, 24, 14)
    toes = []
    for i in range(4):
        a = (i - 1.5) * 0.424 + 0.156 * s
        d = X * sin(a) + F * cos(a)
        tip = V((b.x, b.y, 0.016)) + d * (0.387 - 0.031 * abs(i - 1.5))
        pts = [b, b + 0.146 * d - 0.078 * Z, tip - 0.089 * d + 0.024 * Z, tip]
        toes.append(pts)
        arc(pts, lambda t: 0.032 - 0.021 * t, foot, blue, 18, 8)
        oval(tip, 0.013 * X, 0.016 * Y, 0.016 * Z, rust, foot, 15, 8)
        for j in range(3):
            q = path(pts, 0.287 + 0.216 * j)
            bead(q, 0.031 - 0.006 * j, foot, blue)
    for i in range(3):

        def web(t, v):
            u = 0.114 + 0.791 * t - 0.176 * sin(pi * v) * t**3
            p = path(toes[i], u).lerp(path(toes[i + 1], u), v)
            return p - 0.018 * sin(pi * v) * sin(pi * t) * Z, foot, (t, v)

        grid(16, 12, web, indigo, True)
        tube(lambda v: web(1, v)[0], 0.0041, foot, rust, 13, 5)
    a, k, b = arms[s]
    arm = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.142, 0.148, 0.131, 0.116, 0.159, 0.154, 0.143],
    )
    upper = group(f"Arm.{s}")
    fore = group(f"Forearm.{s}")
    fist = group(f"Hand.{s}")
    # Shoulder shells and branching sea fan.
    for i in range(3):
        p = a + (0.044 * i + 0.036) * s * X - 0.039 * i * Z

        def shell(t, v):
            u = t * (1.298 + 0.154 * cos(8 * v * tau))
            return (
                p
                + (0.171 + 0.032 * i)
                * sin(u)
                * (cos(v * tau) * s * X + sin(v * tau) * Y)
                + (0.146 * cos(u) + 0.014) * Z,
                upper,
                (t, v),
            )

        grid(13, 34, shell, blue if i == 0 else indigo, s > 0)
        tube(lambda v: shell(1, v)[0], 0.007, upper, rust, 34, 5)
        for j in range(9):
            bead(shell(0.821, j / 9)[0], 0.008, upper, amber)
            tube(lambda t: shell(t, j / 9)[0], 0.004, upper, rust, 9, 4)

    def branch(p, x, d, w):
        q = p + x
        arc([p, p + 0.517 * x + 0.011 * Y, q], 0.0037 * d, w, crust, 5, 4)
        if d < 2:
            bead(q, 0.006, w, pink)
            return
        for k in sides:
            branch(
                q,
                0.635 * x
                + V((k * rf(0.008, 0.037), rf(-0.017, 0.017), rf(-0.012, 0.042))),
                d - 1,
                w,
            )

    for j in range(3):
        branch(
            a + 0.119 * Y + 0.047 * s * X,
            ((0.023 + 0.064 * j) * s) * X + 0.143 * Z + 0.037 * Y,
            4,
            group(f"Fan.{s}"),
        )
    # Corallites encircle the forearm, with sunken wells and ribbed mouths.
    axis = (b - k).normalized()
    x = X.cross(axis).normalized()
    y = axis.cross(x)
    post(k, b, 0.157, fore, crust, 26, 0.137)
    for j in range(5):
        for i in range(7):
            a0 = (i + 0.46 * (j % 2)) * tau / 7
            d = x * cos(a0) + y * sin(a0)
            n = y * cos(a0) - x * sin(a0)
            p = k.lerp(b, 0.097 + 0.19 * j) + 0.143 * d
            post(p - 0.022 * d, p + 0.038 * d, 0.06, fore, crust, 12, 0.049)
            post(p + 0.036 * d, p + 0.041 * d, 0.039, fore, coal, 12)
            ring(p + 0.04 * d, 0.043 * axis, 0.043 * n, 0.009, fore, pink, 16, 6)
            ring(p + 0.041 * d, 0.026 * axis, 0.026 * n, 0.005, fore, crust, 13, 4)
            for m in range(6):
                bead(
                    p
                    + 0.046 * d
                    + 0.043 * (cos(m * tau / 6) * axis + sin(m * tau / 6) * n),
                    0.006,
                    fore,
                    crust,
                )
    center = b - 0.129 * Z + 0.021 * F
    oval(center, 0.186 * X, 0.192 * Y, 0.198 * Z, crust, fist, 31, 18)
    for j in range(19):
        a0 = j * tau / 19
        n = X * sin(a0) + Y * cos(a0)

        def knuckle(t):
            b0 = (t - 0.5) * 2.394
            return (
                center
                + 0.191 * Z * sin(b0)
                + (0.196 + 0.004 * cos(17 * t)) * cos(b0) * n
                + 0.016 * sin(7 * t) * X
            )

        tube(knuckle, lambda t: 0.012 + 0.013 * sin(pi * t), fist, crust, 22, 7)
        for i in range(5):
            bead(knuckle(i * 0.157 + 0.171) + 0.019 * n, 0.008, fist, pink)
harbor.finish("Coral Knuckle • Borrowed Lights")
counts = dict(Idle=121, Move=42, Attack=111, Hit=33, Victory=137, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 111, b / 111, c / 111, d / 111)

    gait = float(name == "Move")
    sink = cue(0, 17, 26, 39)
    wind = cue(20, 39, 44, 59)
    drive = cue(42, 59, 62, 83)
    settle = cue(61, 81, 91, 108)
    hit = beat("Hit", 0, 0.233, 0.288, 0.636)
    check = beat("Hit", 0.227, 0.569, 0.618, 0.993)
    fan = beat("Victory", 0.041, 0.361, 0.633, 0.952)
    spread = beat("Victory", 0.354, 0.632, 0.774, 0.988)
    kneel = beat("Yield", 0.029, 0.843)
    drop = beat("Yield", 0.32, 0.947)
    w = sin(p)
    shift = V(
        (
            0.019 * w
            + 0.061 * gait * cos(p)
            - 0.097 * sink
            + 0.112 * wind
            - 0.142 * drive
            + 0.129 * hit,
            0.037 * w
            + 0.11 * wind
            - 0.427 * drive
            + 0.061 * settle
            + 0.179 * hit
            + 0.082 * kneel,
            -0.034
            + 0.026 * w
            - 0.051 * gait
            - 0.037 * gait * cos(2 * p)
            - 0.113 * sink
            - 0.134 * drive
            - 0.113 * hit
            - 0.276 * kneel,
        )
    )
    key("Root", Q(), shift)
    turn = Q(
        Z,
        0.077 * w
        + 0.186 * gait * sin(p)
        - 0.289 * sink
        + 0.633 * wind
        - 0.637 * drive
        - 0.329 * hit
        + 0.216 * fan
        - 0.129 * drop,
    ) @ Q(
        X,
        0.024 * w
        + 0.097 * gait
        - 0.137 * wind
        + 0.251 * drive
        - 0.196 * hit
        + 0.146 * check
        - 0.127 * fan
        + 0.383 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.106 * cos(p)
            - 0.097 * gait * sin(p)
            + 0.239 * sink
            - 0.518 * wind
            + 0.472 * drive
            - 0.243 * settle
            - 0.171 * hit
            + 0.373 * spread,
        )
        @ Q(
            X,
            0.047 * sin(2 * p)
            + 0.228 * sink
            - 0.083 * wind
            - 0.168 * drive
            - 0.184 * hit
            + 0.176 * check
            + 0.217 * fan
            - 0.361 * spread
            + 0.371 * drop,
        ),
    )
    key(
        "Cord",
        Q(
            X,
            0.06 * w
            + 0.073 * gait
            - 0.216 * wind
            - 0.437 * drive
            + 0.221 * settle
            + 0.237 * hit
            - 0.173 * kneel,
        )
        @ Q(Y, 0.14 * cos(p) - 0.239 * wind + 0.373 * drive),
    )
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = b + gait * (
            0.267 * cos(phase) * F + 0.174 * max(0, sin(phase)) ** 2 * Z
        )
        top, bottom, slide = solve(a, k, b, a + shift, target, F + 0.219 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.074
                    + 0.063 * sin(p + s)
                    + 0.123 * gait
                    + 0.196 * drive
                    + 0.247 * kneel
                ),
            )
            @ Q(X, 0.042 * w + 0.184 * wind + 0.169 * drive + 0.126 * kneel),
        )
    for s, (a, k, b) in arms.items():
        start = chest + turn @ (a - chest)
        motion = V(
            (
                0.046 * s * w,
                0.211 * s * gait * cos(p) - 0.057 * w,
                0.032 * cos(2 * p) + 0.061 * gait,
            )
        )
        if s > 0:
            motion += V(
                (
                    -0.228 * sink
                    - 0.29 * wind
                    - 0.83 * drive
                    - 0.15 * settle
                    - 0.437 * fan
                    + 0.354 * spread,
                    -0.273 * sink
                    - 0.161 * wind
                    - 1.132 * drive
                    - 0.234 * settle
                    - 0.411 * fan
                    + 0.254 * spread,
                    0.231 * sink
                    + 1.024 * wind
                    + 0.441 * drive
                    + 0.213 * settle
                    + 0.247 * hit
                    + 0.796 * fan
                    + 0.613 * spread,
                )
            )
            rot = Q(
                Y,
                -0.291 * w
                - 0.687 * wind
                + 0.321 * drive
                - 0.783 * fan
                + 0.413 * spread,
            ) @ Q(
                X,
                -0.116 * w
                - 0.667 * sink
                - 0.416 * wind
                - 1.632 * drive
                - 0.391 * settle
                - 0.416 * hit
                - 1.206 * fan
                - 0.183 * spread,
            )
        else:
            motion += V(
                (
                    -0.211 * sink
                    + 0.228 * wind
                    - 0.341 * drive
                    + 0.421 * fan
                    - 0.365 * spread,
                    -0.031 * sink
                    - 0.427 * wind
                    + 0.439 * drive
                    - 0.347 * fan
                    + 0.237 * spread,
                    0.063 * sink
                    + 0.486 * wind
                    + 0.274 * drive
                    + 0.136 * settle
                    + 0.298 * hit
                    + 0.731 * fan
                    + 0.631 * spread,
                )
            )
            rot = Q(
                Y,
                0.226 * w + 0.072 * wind - 0.473 * drive + 0.613 * fan - 0.413 * spread,
            ) @ Q(
                X,
                0.12 * w
                - 0.434 * sink
                - 1.122 * wind
                + 0.327 * drive
                - 0.436 * hit
                - 1.263 * fan
                - 0.133 * spread,
            )
        target = b + motion
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, X * s + 0.482 * Y - 0.214 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rot)
        key(
            f"Fan.{s}",
            Q(
                Y,
                s
                * (
                    0.053 * sin(p + s)
                    + 0.13 * gait
                    - 0.173 * wind
                    + 0.327 * drive
                    - 0.157 * settle
                    + 0.247 * hit
                    + 0.312 * fan
                    - 0.226 * drop
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
