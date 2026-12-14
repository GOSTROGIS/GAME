"""Redaction Warden • Black Bracket. Blender 4.3 -- redaction_warden/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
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
rng = random.Random(86371)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Redaction Warden", bpy.data.armatures.new("Hearthmere")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.018, 1.138))
chest = V((0, 0.022, 1.483))
head = V((0, -0.038, 2.162))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Neck", head, head + 0.183 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.153, 0.037, 1.097))
    k = V((s * 0.207, -0.113 + 0.089 * s, 0.624))
    b = V((s * 0.246, 0.164 * s, 0.129))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.232 * Y, f"Shin.{s}")
    a = V((s * 0.278, 0.012 + 0.043 * s, 1.787))
    k = V((s * 0.411, 0.094 + 0.164 * s, 1.428))
    b = V((0.451, -0.014, 1.129)) if s > 0 else V((-0.527, -0.427, 1.568))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b - 0.12 * Z, "Root")
    joint(
        f"Page.{s}", V((s * 0.176, 0.011, 1.311)), V((s * 0.216, 0.047, 0.415)), "Root"
    )
    joint(
        f"Upper.{s}",
        V((s * 0.162, 0.001, 1.751)),
        V((s * 0.118, 0.001, 1.422)),
        "Chest",
    )
    joint(
        f"Lower.{s}", V((s * 0.175, 0.016, 1.327)), V((s * 0.175, 0.021, 0.921)), "Root"
    )
    joint(
        "Head" if s == 1 else "Jaw.-1",
        head + s * 0.075 * X,
        head + s * 0.075 * X + 0.169 * Z,
        "Neck",
    )
staff = arms[-1][2] + 0.073 * F - 0.026 * Z
joint("Seal", staff, staff + 0.269 * Z, "Hand.-1")
joint("Scrolls", V((0.298, -0.093, 1.281)), V((0.317, -0.103, 0.922)), "Root")
h.sculpt()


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
            np.array([0.173, 0.072, 0.032])
            if metal
            else (
                np.array([0.067, 0.043, 0.029])
                if rough > 0.7
                else np.array([0.083, 0.043, 0.024])
            )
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


h.front = steel = patina("Blasted steel", (0.241, 0.213, 0.174), 0.482, 0.513, 0.573)
rim = patina("Gilt edges", (0.387, 0.287, 0.169), 0.361, 0.632, 0.489)
iron = patina("Brackets", (0.054, 0.049, 0.046), 0.496, 0.693, 0.313)
worn = patina("Broken paving", (0.327, 0.276, 0.213), 0.666, 0.269, 0.473)
wool = patina("Ledger cloth", (0.067, 0.054, 0.043), 0.763, 0, 0.624)
inside = patina("Heavy lining", (0.027, 0.022, 0.018), 0.784, 0, 0.348)
glove = patina("Gloves", (0.058, 0.043, 0.031), 0.586, 0, 0.43)
pitch = patina("Redaction", (0.009, 0.007, 0.006), 0.843)
ribbon = patina("Soot ribbon", (0.138, 0.099, 0.068), 0.586, 0, 0.311)
paper = patina("Tobacco paper", (0.32, 0.211, 0.127), 0.788, 0, 0.654)
wax = patina("Sealing wax", (0.152, 0.043, 0.021), 0.433, 0, 0.297)
body = group("Chest")
waist = group("Root")
mask = group("Head")


def arc(points, r, w, m, n=12, k=6):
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


def stud(p, d, r, w, m=rim):
    post(p, p + d * r * 0.632, r, w, m, 7)
    bead(p + d * r * 0.707, r * 0.316, w, steel)


# Gilded trims follow the dents and hairline cracks in each plate.
def wear(surface, w, pieces=9):
    for j in range(pieces):
        x, y = rf(0.113, 0.679), rf(0.061, 0.894)
        d = rf(-0.063, 0.065)
        points = [
            surface(x + t * 0.033, y + rf(-0.004, 0.004) + d * t * 0.141)
            for t in range(8)
        ]
        arc(points, lambda t: 0.0017 * (1 - 0.893 * t), w, pitch, 9, 4)
        arc(
            [points[3], surface(x + 0.148, y - 0.021), surface(x + 0.191, y - 0.036)],
            lambda t: 0.0011 * (1 - 0.773 * t),
            w,
            iron,
            5,
            4,
        )


def armor(a, b, r, q, m, w, hard=False):
    z = (b - a).normalized()
    x = z.orthogonal().normalized()
    y = z.cross(x)

    def shell(t, v):
        ang = tau * v
        d = x * cos(ang) + y * sin(ang)
        rho = r * (1 - t) + q * t
        fold = (
            0.003 * cos(13 * ang + t * 4)
            if hard
            else 0.009 * sin(28 * t + 3 * ang) + 0.005 * sin(41 * t - 4 * ang)
        )
        return (
            a.lerp(b, t) + (rho + fold * sin(pi * t)) * d + 0.016 * z * t * sin(ang * 2)
        )

    grid(23, 31, lambda t, v: (shell(t, v), w, (v, t)), m)
    for t in [0, 1]:
        tube(lambda v: shell(t, v), 0.005, w, iron, 27)
        for j in range(8):
            bead(shell(t, j / 8), 0.005, w, rim)
    if hard:
        wear(shell, w)
    else:
        for j in range(3):
            tube(
                lambda v: shell(0.127 + 0.147 * j + 0.147 * v, v),
                0.005,
                w,
                ribbon,
                24,
                4,
            )
    return shell


for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    armor(a + 0.043 * Z, k, 0.096, 0.076, wool, thigh)
    oval(k, 0.079 * X, 0.09 * Y, 0.081 * Z, glove, shin)
    armor(k, b, 0.083, 0.061, glove, shin)
    armor(k - 0.066 * Z, b + 0.048 * Z, 0.084, 0.078, iron, shin, True)
    length = V((0.251 * s, -0.968, 0))
    side = V((0.968, 0.251 * s, 0))
    oval(
        b + 0.064 * length - 0.054 * Z,
        0.091 * side,
        0.183 * length,
        0.075 * Z,
        glove,
        foot,
        19,
        13,
    )
    oval(
        b + 0.074 * length - 0.113 * Z,
        0.092 * side,
        0.199 * length,
        0.0159 * Z,
        iron,
        foot,
        22,
        13,
    )
    for j in range(6):
        p = b + 0.034 * j * length - (0.034 + 0.008 * j) * Z
        ring(p, 0.088 * side, Z * (0.077 - 0.008 * j), 0.008, foot, iron, 19)
        for u in sides:
            bead(p + 0.087 * u * side, 0.006, foot, rim)
    oval(
        b + 0.181 * length - 0.071 * Z,
        0.083 * side,
        0.091 * length,
        0.052 * Z,
        iron,
        foot,
        22,
        11,
    )
    p = b + 0.036 * Z
    armor(p, p + 0.076 * length - 0.068 * Z, 0.089, 0.097, steel, foot, True)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    armor(a, k, 0.094, 0.061, wool, upper)
    oval(k, 0.069 * X, 0.067 * Y, 0.072 * Z, glove, lower)
    armor(k, b, 0.073, 0.048, glove, lower)
    armor(k.lerp(b, 0.154), b, 0.081, 0.063, iron, lower, True)
    # Raised flanged vambraces.
    axis = (b - k).normalized()
    edge = (s * X - axis.dot(s * X) * axis).normalized()
    depth = axis.cross(edge)

    def gaunt(t, v):
        theta = (v - 0.5) * 2.487
        rho = 0.098 - 0.029 * t
        return (
            k.lerp(b, 0.037 + 0.901 * t)
            + rho * (edge * cos(theta) + depth * sin(theta))
            - 0.041 * axis * (1 - t) * cos(3 * theta)
        )

    grid(14, 19, lambda t, v: (gaunt(t, v), lower, (v, t)), steel)
    wear(gaunt, lower, 6)
    for j in [0, 1]:
        tube(lambda t: gaunt(t, j), 0.006, lower, rim, 19)
        tube(lambda v: gaunt(j, v), 0.006, lower, iron, 19)
    # Two overlapping dished shoulder plates turn with the elbow.
    for row in [1, 0]:

        def cap(t, v):
            theta = tau * v
            u = 0.161 + 1.238 * t
            d = 0.156 + 0.011 * sin(theta * 3)
            return a + V(
                (
                    s * (0.068 * row + 0.046) * t + d * sin(u) * cos(theta),
                    0.167 * sin(theta) * sin(u),
                    0.147 * cos(u)
                    - 0.121 * row
                    - 0.071 * t
                    - 0.039 * t * t * s * cos(theta),
                )
            )

        grid(
            18,
            36,
            lambda t, v: (cap(t, v), upper, (v, t)),
            steel if row else worn,
            True,
        )
        for t in [0.911, 1]:
            tube(lambda v: cap(t, v), 0.006 if t == 1 else 0.003, upper, rim, 37, 5)
        wear(cap, upper, 15)
        for j in range(14):
            bead(cap(0.952, j / 14), 0.006, upper, iron)
    oval(a, 0.127 * X, 0.139 * Y, 0.138 * Z, glove, upper, 16, 11)
    w = group(f"Hand.{s}")
    p = b + (0.029 * F - 0.033 * Z if s < 0 else 0.013 * F - 0.054 * Z)
    oval(p, 0.058 * X, 0.049 * Y, 0.082 * Z, glove, w, 21, 13)
    for i in range(4):
        if s < 0:
            q = p + Z * (0.048 - i * 0.028)
            chain = [
                q - 0.036 * X,
                q - 0.053 * X + 0.044 * F,
                q - 0.021 * X + 0.087 * F,
                q + 0.023 * X + 0.073 * F,
                q + 0.042 * X + 0.038 * F,
            ]
        else:
            q = p + X * (0.031 * i - 0.047) - 0.057 * Z
            chain = [
                q,
                q - 0.061 * Z + 0.017 * F,
                q - 0.104 * Z - 0.011 * Y,
                q - 0.121 * Z + 0.019 * Y,
            ]
        for j, (u, v) in enumerate(zip(chain, chain[1:])):
            post(u, v, 0.016 - j * 0.001, w, glove, 8, 0.012)
            bead(u, 0.017, w, iron)
        bead(chain[-1], 0.012, w, glove)
    if s < 0:
        chain = [
            p + 0.042 * X,
            p + 0.072 * X + 0.048 * F + 0.034 * Z,
            p + 0.037 * X + 0.067 * F + 0.064 * Z,
            p + 0.007 * X + 0.068 * F + 0.063 * Z,
        ]
    else:
        chain = [
            p - 0.028 * X,
            p - 0.066 * X + 0.037 * F - 0.019 * Z,
            p - 0.081 * X + 0.046 * F - 0.079 * Z,
            p - 0.063 * X + 0.043 * F - 0.109 * Z,
        ]
    arc(chain, lambda t: 0.022 - 0.008 * t, w, glove, 13, 8)
# Left and right halves never share a surface across the erased
# column. A separate deep lining covers the raw vertical cut faces.
for s in sides:

    def ww(t):
        return mix(f"Lower.{s}", f"Upper.{s}", ease((t - 0.422) * 3.41))

    def coat(t, v, d=0):
        z, r, y = profile(
            [
                (0.759, 0.184, 0.186),
                (1.132, 0.16, 0.151),
                (1.301, 0.123, 0.129),
                (1.587, 0.164, 0.154),
                (1.742, 0.19, 0.159),
                (1.867, 0.127, 0.123),
                (1.984, 0.063, 0.119),
            ],
            t,
        )
        a = pi * v
        rho = 0.005 * sin(14 * a + t * 4) + 0.004 * cos(34 * t + a)
        return V(
            (s * (0.078 + (r + rho + d) * sin(a)), 0.034 - (y + rho + d) * cos(a), z)
        )

    grid(34, 27, lambda t, v: (coat(t, v), ww(t), (v, t)), wool, s < 0)
    grid(
        33,
        9,
        lambda t, v: (coat(t, 0).lerp(coat(t, 1), v), ww(t), (v, t)),
        pitch,
        s > 0,
    )
    for v in [0, 1]:
        tube(lambda t: coat(t, v), 0.011, ww, glove, 28)
    for row in [0, 1]:

        def facing(t, v):
            return coat(
                t, (0.073 + 0.094 * v) if not row else (0.927 - 0.094 * v), 0.026
            )

        grid(
            27,
            7,
            lambda t, v: (facing(t, v), ww(t), (v, t)),
            ribbon if row else steel,
            s < 0,
        )
        for j in [0, 1]:
            tube(lambda t: facing(t, j), 0.0036, ww, iron, 27)
        for i in range(14):
            bead(facing(0.031 + i * 0.069, 0.863), 0.0039, ww(0.031 + i * 0.069), rim)
    w = group(f"Upper.{s}")
    for j in range(3):
        tube(
            lambda v: coat(0.791 + 0.071 * j + 0.031 * sin(v * pi), v, 0.044),
            0.031,
            w,
            inside if j < 2 else steel,
            22,
            9,
        )
        for v in [0, 1]:
            p = coat(0.791 + 0.071 * j, v, 0.044)
            oval(p, 0.008 * X, 0.031 * Y, 0.032 * Z, pitch, w, 12, 8)
    # Two broken halves of a leather girdle.
    for j in range(2):
        w = group(f"Lower.{s}")
        tube(lambda v: coat(0.291 + j * 0.029, v, 0.059), 0.013, w, glove, 24)
        for k in range(6):
            p = coat(0.291 + j * 0.029, k / 6, 0.072)
            bead(p, 0.005, w, iron)

    # A second tapered tab across each thigh prevents a straight
    # break at the knee and exposes its lining as the leg moves.
    def strip(t, v):
        return V(
            (
                s * (0.124 + 0.113 * v + 0.074 * t + 0.014 * sin(v * 9 + t)),
                -0.197 - 0.178 * t + 0.041 * v + 0.029 * sin(11 * v + 2 * t),
                1.262 - 0.887 * t + 0.048 * t * t * sin(v * 18),
            )
        )

    def tab_weight(t):
        return mix(f"Lower.{s}", f"Page.{s}", ease(t * 1.338))

    grid(24, 14, lambda t, v: (strip(t, v), tab_weight(t), (v, t)), wool, s > 0)
    for v in [0, 1]:
        tube(lambda t: strip(t, v), 0.005, tab_weight, ribbon, 29, 5)
        for j in range(16):
            p = strip(0.045 + 0.051 * j, v)
            arc([p, p - 0.013 * Z], 0.0026, tab_weight(0.045 + 0.051 * j), rim, 3, 4)

    def pw(t):
        return mix(f"Lower.{s}", f"Page.{s}", ease((t - 0.076) * 1.247))

    # Outer wool panels split around the knee. The jagged tails are
    # lined, and individual torn threads follow the moving hem.
    def robe(t, v, d=0):
        a = v * pi
        f = 0.027 * sin(14 * a + 6 * t) + 0.008 * sin(31 * a + t)
        r = 0.151 + 0.038 * t + 0.153 * t * t + 0.82 * f + d
        return V(
            (
                s * (0.089 + 0.083 * t + r * sin(a)),
                0.031 + 0.111 * t - (r + 0.018) * cos(a),
                1.298
                - t * 1.044
                + t * t * (0.116 * cos(a) + 0.046 * sin(15 * a) + 0.057 * sin(39 * a)),
            )
        )

    grid(23, 51, lambda t, v: (robe(t, v, -0.034), pw(t), (v, t)), inside, s > 0)
    for i in range(9):

        def panel(t, v):
            u = (i + 0.124 + 1.01 * v) / 9.218
            return (
                robe(t, u, 0.009 + 0.014 * sin(v * 6))
                + 0.041 * t * t * sin(v * 9 + i) * Z
            )

        grid(
            18,
            9,
            lambda t, v: (panel(t, v), pw(t), (v, t)),
            ribbon if i == 0 else wool,
            s > 0,
        )
        for v in [0, 1]:
            tube(lambda t: panel(t, v), 0.0046, pw, glove, 18, 4)
        for j in range(7):
            p = panel(1, rf(0.021, 0.971))
            q = p - rf(0.016, 0.059) * Z
            arc(
                [p, p.lerp(q, 0.317) + 0.008 * X, q],
                lambda t: 0.0046 * (1 - 0.948 * t),
                pw(1),
                ribbon,
                5,
                4,
            )
    # The upper plate and lower tab of each bracket move with the
    # corresponding rim, including the solitary pair at the brow.
    for i, t in enumerate([-0.014, 0.218, 0.401, 0.671, 0.843]):
        w = ww(t)
        p = coat(t, 0) + 0.012 * F
        d = -s * X
        post(p - 0.021 * d, p + 0.056 * d, 0.013, w, iron, 7, 0.011)
        for sign in sides:
            arc(
                [
                    p + 0.03 * d,
                    p + 0.013 * d + 0.006 * sign * Z,
                    p + 0.008 * sign * Z,
                    p + 0.004 * d + 0.049 * sign * Z,
                ],
                lambda u: 0.014 - 0.006 * u,
                w,
                iron,
                10,
                6,
            )
            stud(p + 0.039 * sign * Z, F, 0.007, w, steel)
        bead(p + 0.054 * d, 0.009, w, steel)
    # Helmet half. The notch in the visor and the inner wall are
    # solid, even at a grazing view down the center of the erasure.
    w = group("Head" if s == 1 else "Jaw.-1")

    def helm(t, v, d=0):
        z, x, y, gap = profile(
            [
                (-0.195, 0.105, 0.152, 0.063),
                (-0.161, 0.088, 0.151, 0.055),
                (-0.091, 0.083, 0.149, 0.047),
                (-0.034, 0.079, 0.142, 0.052),
                (0.023, 0.075, 0.151, 0.072),
                (0.069, 0.081, 0.159, 0.067),
                (0.098, 0.098, 0.151, 0.041),
                (0.138, 0.084, 0.132, 0.043),
                (0.184, 0.052, 0.081, 0.043),
                (0.207, 0.003, 0.008, 0.053),
            ],
            t,
        )
        a = v * pi
        dent = 0.0021 * cos(a * 6 + 4 * t) + 0.002 * cos(t * 17 - v * 6)
        return head + V(
            (
                s * (gap + (x + d + dent) * sin(a)),
                0.016 - (y + d) * cos(a),
                z + 0.022 * sin(a) * (1 - t) - 0.022 * cos(a) * (1 - t),
            )
        )

    grid(41, 33, lambda t, v: (helm(t, v), w, (v, t)), steel, s < 0)
    grid(41, 12, lambda t, v: (helm(t, 0).lerp(helm(t, 1), v), w, (v, t)), pitch, s > 0)
    for t in [0.016, 0.092, 0.627]:
        tube(lambda v: helm(t, v, 0.002), 0.004, w, rim, 28, 5)
    for v in [0.014, 0.298, 0.733, 0.988]:
        tube(
            lambda t: helm(t, v, 0.002),
            0.004,
            w,
            iron if v not in [0.014, 0.988] else rim,
            34,
            5,
        )
        for j in range(8):
            bead(helm(j * 0.111 + 0.029, v, 0.004), 0.0044, w, rim)
    for j in range(4):
        u = 0.111 + j * 0.233
        p = helm(0.516, u, 0.011)
        d = V((s * sin(u * pi), -cos(u * pi), 0))
        stud(p, d, 0.007, w, iron)
        ring(p, 0.011 * Z, 0.011 * d.cross(Z), 0.002, w, rim, 10, 4)
    for j in range(7):
        p = helm(0.273 + j * 0.056, 0.042, 0.004)
        arc([p, p + 0.011 * Y], 0.0026, w, iron, 4)
    wear(helm, w, 26)
    p = helm(0.643, 0.011)
    post(p, p - s * 0.032 * X, 0.006, w, iron, 8)
    stud(p, F, 0.009, w, rim)
# A case of three sealed depositions swings away from the right hip.
w = group("Scrolls")
post(V((0.202, -0.164, 1.157)), V((0.41, -0.118, 1.157)), 0.064, w, glove, 9)
for i in range(3):
    p = V((0.221 + 0.073 * i, -0.212 + 0.034 * i, 1.268 - 0.061 * (i % 2)))
    d = V((0.059, 0.008, -0.37))
    x = d.normalized().cross(Y)
    y = x.cross(d.normalized())
    post(p, p + d, 0.032, w, paper, 19)
    for t in [0.047, 0.129, 0.438, 0.886, 0.973]:
        ring(p + t * d, 0.034 * x, 0.034 * y, 0.006, w, iron, 17)
    post(p + 0.061 * d, p - 0.022 * d, 0.035, w, steel, 16)
    post(p + 0.91 * d, p + 1.018 * d, 0.037, w, iron, 16)
    stud(p + 0.411 * d + 0.031 * F, F, 0.014, w, wax)
    for j in range(5):
        tube(
            lambda t: p
            + (0.531 + 0.028 * j) * d
            + 0.032 * (x * cos(pi * t) + y * sin(pi * t)),
            0.0018,
            w,
            glove,
            11,
            4,
        )
# The staff terminates in a cylindrical archive seal. Its low end
# is planted in the idle, with a deliberate lift before the spell.
w = group("Seal")
post(staff - 1.462 * Z, staff + 0.749 * Z, 0.027, w, iron, 17, 0.031)
post(staff - 1.459 * Z, staff - 1.537 * Z, 0.031, w, steel, 16, 0.022)
for t in [-1.457, -1.427, -0.131, 0.118, 0.361, 0.417, 0.481, 0.711, 0.759, 0.819]:
    ring(
        staff + t * Z,
        0.034 * X,
        0.034 * Y,
        0.008,
        w,
        rim if t in [-0.131, 0.417, 0.711] else iron,
    )
p = staff + 0.404 * Z
post(p, p + 0.356 * Z, 0.057, w, worn, 24)
for s in sides:
    arc(
        [
            p,
            p + 0.071 * s * X + 0.013 * Z,
            p + 0.072 * s * X + 0.228 * Z,
            p + 0.043 * s * X + 0.262 * Z,
        ],
        0.009,
        w,
        iron,
        13,
    )
for j in range(5):
    post(
        p + 0.096 * j * Z,
        p + (0.096 * j + 0.034) * Z,
        0.062,
        w,
        iron if j % 2 == 0 else ribbon,
        17,
    )
    ring(p + 0.096 * j * Z, 0.061 * X, 0.061 * Y, 0.004, w, rim, 21)
for i in range(9):
    p = staff + 0.826 * Z
    arc(
        [
            p + 0.016 * X * cos(i * tau / 9) + 0.016 * Y * sin(i * tau / 9),
            p + 0.051 * X * cos(i * tau / 9) + 0.051 * Y * sin(i * tau / 9),
        ],
        0.004,
        w,
        rim,
        5,
    )
h.finish("Redaction Warden • Black Bracket")
counts = dict(Idle=118, Move=42, Attack=96, Hit=31, Victory=105, Yield=99)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    stretch = cue(0, 19, 24, 43)
    frame = cue(17, 35, 38, 53)
    snap = cue(39, 54, 57, 74)
    lower = cue(54, 68, 72, 95)
    hit = beat("Hit", 0, 0.191, 0.214, 0.693)
    back = beat("Hit", 0.223, 0.588, 0.61, 0.978)
    salute = beat("Victory", 0.034, 0.336, 0.619, 0.92)
    mark = beat("Victory", 0.177, 0.424, 0.56, 0.863)
    kneel = beat("Yield", 0.056, 0.842)
    bow = beat("Yield", 0.226, 0.92)
    wind = sin(p)
    offset = V(
        (
            0.016 * wind
            + 0.051 * step * cos(p)
            - 0.137 * stretch
            + 0.071 * frame
            - 0.093 * snap
            - 0.078 * hit
            + 0.031 * kneel,
            -0.014 * wind
            - 0.086 * step
            + 0.112 * stretch
            - 0.101 * frame
            - 0.313 * snap
            + 0.169 * hit
            + 0.021 * bow,
            -0.019
            - 0.017 * wind
            - 0.058 * step
            - 0.026 * step * cos(p * 2)
            - 0.081 * stretch
            - 0.021 * frame
            - 0.161 * snap
            - 0.122 * hit
            - 0.211 * kneel
            - 0.031 * salute,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = b + step * (
            0.201 * F * cos(phase) + 0.114 * Z * max(0, sin(phase)) ** 2
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.422 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Page.{s}",
            Q(
                X,
                0.031 * wind
                + 0.154 * step
                + 0.317 * snap
                + 0.224 * kneel
                + 0.114 * hit,
            )
            @ Q(Y, -s * (0.043 + 0.067 * step + 0.091 * frame + 0.261 * bow)),
            Z * (-0.938 * offset.z),
        )
        key(
            f"Lower.{s}",
            Q(),
            s
            * X
            * (
                0.004 * wind + 0.028 * frame - 0.009 * snap + 0.031 * hit + 0.015 * mark
            ),
        )
    key(
        "Scrolls",
        Q(X, 0.071 * wind + 0.118 * step + 0.313 * snap - 0.196 * hit + 0.142 * kneel)
        @ Q(Y, -0.047 * wind - 0.128 * frame - 0.087 * salute),
    )
    turn = Q(
        Z,
        0.041 * wind
        + 0.129 * step * cos(p)
        + 0.416 * stretch
        - 0.189 * frame
        - 0.322 * snap
        + 0.209 * salute
        - 0.316 * hit,
    ) @ Q(
        X,
        0.018 * wind
        + 0.101 * step
        - 0.096 * stretch
        + 0.09 * frame
        + 0.191 * snap
        - 0.227 * hit
        + 0.136 * back
        + 0.292 * bow,
    )
    key("Chest", turn)
    key(
        "Neck",
        Q(Y, -0.016 + 0.046 * wind - 0.143 * stretch + 0.208 * hit - 0.067 * bow)
        @ Q(
            Z,
            0.047
            - 0.069 * wind
            - 0.281 * stretch
            + 0.312 * snap
            - 0.26 * salute
            + 0.136 * hit,
        )
        @ Q(
            X,
            -0.049
            + 0.047 * sin(2 * p)
            - 0.121 * frame
            + 0.171 * snap
            + 0.177 * bow
            - 0.163 * mark,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            "Head" if s == 1 else "Jaw.-1",
            Q(Y, s * (0.042 * wind + 0.126 * frame + 0.079 * hit + 0.068 * mark)),
            X
            * s
            * (
                0.005 * wind
                + 0.026 * stretch
                + 0.074 * frame
                - 0.009 * snap
                + 0.042 * hit
                + 0.018 * mark
            ),
        )
        key(
            f"Upper.{s}",
            Q(),
            s
            * X
            * (
                0.005 * wind
                + 0.019 * stretch
                + 0.052 * frame
                - 0.011 * snap
                + 0.043 * hit
                + 0.013 * mark
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    0.013 * wind
                    - 0.123 * stretch
                    - 0.076 * frame
                    + 0.312 * snap
                    + 0.087 * lower
                    + 0.131 * hit
                    + 0.064 * salute,
                    0.036 * wind
                    + 0.123 * step * cos(p)
                    + 0.122 * stretch
                    - 0.063 * frame
                    - 0.194 * snap
                    + 0.129 * hit
                    + 0.114 * salute,
                    0.081 * step
                    + 0.146 * stretch
                    + 0.211 * frame
                    + 0.138 * snap
                    + 0.087 * lower
                    + 0.061 * hit
                    + 0.147 * salute
                    + 0.034 * kneel
                    - offset.z,
                )
            )
            orient = Q(
                Y,
                0.026 * wind
                - 0.14 * stretch
                + 0.141 * frame
                + 0.341 * snap
                + 0.163 * salute,
            ) @ Q(
                X,
                0.131 * step
                + 0.037 * wind
                - 0.256 * stretch
                + 0.313 * frame
                + 0.439 * snap
                - 0.244 * hit
                - 0.311 * salute
                + 0.197 * bow,
            )
        else:
            move = V(
                (
                    0.019 * wind
                    + 0.193 * stretch
                    + 0.233 * frame
                    - 0.38 * snap
                    - 0.167 * lower
                    + 0.049 * hit
                    - 0.346 * salute
                    - 0.166 * bow,
                    -0.178 * step * cos(p)
                    - 0.439 * stretch
                    - 0.571 * frame
                    - 0.784 * snap
                    - 0.226 * lower
                    + 0.113 * hit
                    - 0.311 * salute
                    - 0.199 * bow,
                    0.026 * wind
                    + 0.104 * step
                    + 0.439 * stretch
                    + 0.548 * frame
                    + 0.473 * snap
                    + 0.219 * lower
                    + 0.16 * hit
                    + 0.611 * salute
                    + 0.071 * mark
                    - 0.103 * bow,
                )
            )
            orient = Q(
                Y,
                0.085 * wind
                + 0.344 * stretch
                + 0.277 * frame
                - 0.526 * snap
                - 0.841 * salute,
            ) @ Q(
                X,
                -0.166 * step * cos(p)
                - 1.12 * stretch
                - 1.71 * frame
                - 1.218 * snap
                - 0.437 * lower
                - 0.517 * hit
                - 1.672 * salute
                - 0.36 * bow,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.003
        )
        top, bottom, shift = solve(
            a, k, b, start, target, s * 0.716 * X + 0.411 * Y - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ shift)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", orient, target - b)
    key("Seal")


bake(rig, tuple(counts.values()), pose)
