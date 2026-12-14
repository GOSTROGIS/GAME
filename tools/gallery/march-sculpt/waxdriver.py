"""Wax Driver • Spoken Destination. Blender 4.3 -- wax_driver/model.glb."""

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
rng = random.Random(75102)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Wax Driver", bpy.data.armatures.new("Hearthmere"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.06, 1.117))
chest = V((0, 0.048, 1.546))
head = V((0, -0.139, 2.136))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.229 * Z, "Chest")
legs = {}
arms = {}
hitch = V((0, -1.63, 0.827))
sign = hitch - 0.557 * Z
joint("Yoke", hitch, hitch + 0.156 * Z, "Root")
joint("Board", sign, sign + 0.101 * Z, "Yoke")
for s in sides:
    a = V((s * 0.159, 0.029, 1.112))
    k = V((s * 0.189, -0.107 + 0.087 * s, 0.561))
    b = V((s * 0.234, 0.163 * s, 0.128))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.231 * Y, f"Shin.{s}")
    a = V((s * 0.261, 0.011, 1.886))
    k = V((s * 0.338, 0.029 + 0.048 * s, 1.563))
    b = V((s * 0.279, -0.434 + 0.048 * s, 1.504 - 0.046 * s))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Cuff.{s}", b, b - 0.226 * Z, f"Forearm.{s}")
    joint(
        f"Fold.{s}", V((s * 0.184, 0.034, 1.317)), V((s * 0.217, 0.051, 0.429)), "Root"
    )
    joint(
        f"Line.{s}",
        V((0.185 * s, -0.612, 1.429)),
        V((s * 0.212, -0.937, 1.192)),
        "Root",
    )
    joint(
        f"Tear.{s}",
        head + 0.058 * s * X - 0.094 * Y,
        head + 0.058 * s * X - 0.094 * Y - 0.241 * Z,
        "Head",
    )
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
            np.array([0.28, 0.102, 0.024])
            if metal
            else (
                np.array([0.134, 0.079, 0.039])
                if rough > 0.7
                else np.array([0.479, 0.203, 0.022])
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


h.front = cloth = patina("Plague cloth", (0.034, 0.032, 0.028), 0.816, 0, 0.473)
ash = patina("Rotted wool", (0.079, 0.063, 0.047), 0.773, 0, 0.426)
inner = patina("Sleeve lining", (0.012, 0.009, 0.007), 0.791)
wood = patina("Burnt oak", (0.09, 0.061, 0.031), 0.822, 0, 0.693)
iron = patina("Iron weights", (0.077, 0.067, 0.053), 0.397, 0.617, 0.36)
gilt = patina("Cart fittings", (0.272, 0.164, 0.071), 0.39, 0.572, 0.311)
wax = patina("Tallow", (0.416, 0.217, 0.039), 0.339, 0.022, 0.347)
gold = patina("Fresh wax", (0.643, 0.379, 0.072), 0.249, 0.053, 0.292)
stain = patina("Clotted wax", (0.218, 0.105, 0.021), 0.405, 0.093, 0.231)
whisper = patina("Spoken letters", (0.692, 0.406, 0.127), 0.334, 0.141, 0.227, 0.229)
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


def drop(p, d, r, w, m=wax):
    # A shoulder of fluid, a thinning neck and a heavy terminal bead.
    bend = rf(-0.019, 0.012)
    tube(
        lambda t: p + t * d + X * bend * sin(t * pi) + Y * 0.003 * cos(t * 16),
        lambda t: r
        * profile(
            [(1.1,), (0.819,), (0.704,), (0.468,), (0.371,), (0.523,), (0.091,)], t
        )[0],
        w,
        m,
        11,
        6,
    )


def spatter(fn, w, k=17):
    for i in range(k):
        t = rf(0.143, 0.947)
        u = rf(0, 1)
        p = fn(t, u)
        d = rf(0.012, 0.071)
        drop(
            p,
            V((rf(-0.014, 0.018), rf(-0.014, 0.018), -d)),
            rf(0.0031, 0.0081),
            w(t) if callable(w) else w,
            stain if i % 3 else wax,
        )


def sleeve(a, b, r, q, w, empty=False):
    axis = (b - a).normalized()
    side = axis.orthogonal().normalized()
    up = axis.cross(side)

    def cloth_at(t, v, d=0):
        u = v * tau
        rho = (
            r * (1 - t)
            + q * t
            + 0.008 * sin(t * 39 + u * 3)
            + 0.005 * sin(u * 11 + 3 * t)
            + d
        )
        return (
            a.lerp(b, t)
            + rho * (side * cos(u) + up * sin(u))
            + 0.019 * axis * t * t * cos(u * 3)
        )

    grid(22, 28, lambda t, v: (cloth_at(t, v), w, (v, t)), cloth)
    for j in range(5):
        tube(lambda v: cloth_at((j + v) / 5, v, 0.001), 0.005, w, ash, 21, 5)
    if empty:
        grid(
            8,
            28,
            lambda t, v: (cloth_at(0.646 + 0.354 * t, v, -0.009), w, (v, t)),
            inner,
            True,
        )
        post(a.lerp(b, 0.626), a.lerp(b, 0.697), q * 0.922, w, inner)
        grid(2, 28, lambda t, v: (cloth_at(1, v, -0.009 * t), w, (v, t)), ash)
        for t in [0.831, 0.957]:
            tube(lambda v: cloth_at(t, v, 0.004), 0.009, w, gilt, 24, 6)
    spatter(cloth_at, w, 23)
    return cloth_at


for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    post(a, k, 0.096, thigh, cloth, 16, 0.074)
    sleeve(k, b, 0.086, 0.068, shin)
    oval(k, 0.083 * X, 0.089 * Y, 0.081 * Z, cloth, shin, 16, 11)
    d = V((s * 0.196, -0.982, 0))
    x = V((0.982, s * 0.196, 0))
    oval(
        b + d * 0.069 - 0.058 * Z, 0.092 * x, 0.187 * d, 0.069 * Z, cloth, foot, 21, 13
    )
    oval(b + d * 0.083 - 0.111 * Z, 0.09 * x, 0.196 * d, 0.0168 * Z, iron, foot, 22, 11)
    oval(b + d * 0.194 - 0.073 * Z, 0.087 * x, 0.099 * d, 0.052 * Z, iron, foot)
    for j in range(6):
        p = b + 0.033 * j * d - (0.021 + 0.009 * j) * Z
        ring(
            p,
            x * (0.092 - 0.001 * j),
            Z * (0.073 - 0.006 * j),
            0.006,
            foot,
            ash if j % 3 else gilt,
            21,
        )
        bead(p + 0.091 * x * s, 0.008, foot, gilt)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    sleeve(a, k, 0.109, 0.079, upper)
    oval(k, 0.082 * X, 0.079 * Y, 0.086 * Z, cloth, lower)
    cuff = sleeve(k, b, 0.084, 0.088, lower, True)
    # Only tarred ribbons and wax are visible through the open ends.
    w = group(f"Cuff.{s}")
    for j in range(11):
        p = cuff(0.989, j / 11)
        length = rf(0.149, 0.357)
        if j % 3 == 0:
            drop(p, -length * Z + 0.013 * s * X, 0.017, w, gold if j == 0 else wax)
        else:
            arc(
                [p, p + 0.021 * Y - 0.166 * Z, p + 0.045 * Y - length * Z],
                lambda t: 0.021 * (1 - 0.91 * t),
                w,
                cloth,
                11,
                6,
            )
    for j in [0, 1]:
        p = b + (j - 0.5) * 0.062 * X + 0.032 * Y
        drop(p, -Z * (0.221 + 0.116 * j), 0.023, w, wax)


# Rotting fabric radiates from a fitted yoke. The heaviest outer
# folds lie across the spine and flank the ankles on either side.
def robe(t, v, d=0):
    x, y, z = profile(
        [
            (0.139, 0.119, 2.013),
            (0.318, 0.196, 1.892),
            (0.337, 0.219, 1.707),
            (0.287, 0.197, 1.369),
            (0.312, 0.237, 0.939),
            (0.361, 0.268, 0.569),
            (0.473, 0.379, 0.227),
        ],
        t,
    )
    a = v * tau + 0.051 * t * sin(4 * pi * v)
    fold = (
        (0.017 + 0.021 * t) * sin(17 * a + 0.619 * sin(t * 9 + a * 4))
        + 0.013 * cos(38 * a - 11 * t)
        + 0.008 * sin(61 * a + 16 * t) * sin(pi * t)
    )
    r = d + fold
    return V(
        (
            (x + r) * sin(a),
            0.021 - 0.129 * (1 - t) ** 4 + 0.147 * t * t - (y + r) * cos(a),
            z + t**3 * (0.075 * cos(a) + 0.042 * sin(14 * a) + 0.038 * sin(39 * a)),
        )
    )


def rw(t, v):
    if t < 0.443:
        return mix("Chest", "Root", ease((t - 0.177) * 3.767))
    s = 1 if sin(v * tau) > 0 else -1
    return mix("Root", f"Fold.{s}", ease((t - 0.451) * 2.143))


grid(57, 126, lambda t, v: (robe(t, v, -0.039), rw(t, v), (v, t)), inner, True)
for i in range(25):
    v = i / 25
    stop = rf(0.917, 1.002)

    def skirt(t, u):
        a = v + 0.046 * u + 0.008 * sin(t * 12 + v * 6)
        return (
            robe(t * stop, a, 0.009 * cos(u * 14) + 0.008 * sin(t * 11))
            + 0.033 * sin(12 * u + 7 * v) * t * t * Z
        )

    def ww(t):
        return rw(t * stop, v + 0.019)

    m = rng.choice([cloth, cloth, cloth, ash])
    grid(34, 9, lambda t, u: (skirt(t, u), ww(t), (u, t)), m, True)
    for u in [0.043, 0.891]:
        tube(
            lambda t: skirt(t, u),
            lambda t: 0.0059 - 0.003 * t,
            ww,
            inner if i % 4 else ash,
            32,
            4,
        )
    for j in range(8):
        p = skirt(1, j / 8)
        d = V((rf(-0.011, 0.019), rf(-0.018, 0.026), -rf(0.006, 0.046)))
        arc(
            [p, p + 0.711 * d, p + d], lambda t: 0.009 * (1 - 0.954 * t), ww(1), m, 6, 4
        )
    # Isolated dribbles on the heaviest ridge of every fold.
    for j in range(13):
        t = rf(0.032, 0.79)
        u = rf(0.04, 0.943)
        p = skirt(t, u)
        d = V((sin(v * tau), -cos(v * tau), 0))
        arc(
            [p, p + d * 0.017 - 0.016 * Z, p + d * 0.023 - Z * rf(0.031, 0.067)],
            lambda t: 0.0048 * (1 - 0.894 * t),
            ww(t),
            wax if j % 5 else gold,
            6,
            4,
        )
    if i % 2:
        tube(
            lambda t: skirt(t * 0.434, 0.148),
            lambda t: 0.006 * (1 - 0.886 * t),
            lambda t: ww(t * 0.434),
            stain,
            19,
            5,
        )
# A ragged shorter cloak wraps each shoulder with a rolled, dripping hem.
for j in range(23):
    u = j / 23
    stop = rf(0.227, 0.418)

    def cape(t, v):
        a = u + 0.059 * v
        d = 0.026 + 0.033 * t + 0.027 * cos(v * 9 + 3 * t)
        return robe(t * stop, a, d) - Z * (0.084 * t * t * cos(v * 7 + u * 14))

    grid(19, 7, lambda t, v: (cape(t, v), body, (v, t)), cloth if j % 4 else ash, True)
    for v in [0, 1]:
        tube(lambda t: cape(t, v), 0.005, body, inner, 17, 4)
    for k in range(7):
        p = cape(0.971, k / 7)
        drop(
            p, -Z * rf(0.026, 0.093), rf(0.005, 0.015), body, cloth if k % 3 else stain
        )
    for k in range(6):
        p = cape(rf(0.084, 0.864), rf(0.019, 0.952))
        drop(p, 0.011 * Y - 0.065 * Z, 0.006, body, stain if k % 3 else gold)


# A sealed face. Brow, bridge and mouth are faintly modelled
# underneath the uneven skin of wax, with no visible eyes.
def headpoint(t, v, d=0):
    u = tau * v
    x, y, z = profile(
        [
            (0.096, 0.09, -0.182),
            (0.098, 0.123, -0.124),
            (0.102, 0.122, -0.054),
            (0.109, 0.126, 0.017),
            (0.102, 0.119, 0.066),
            (0.072, 0.081, 0.113),
            (0.027, 0.033, 0.136),
            (0.001, 0.002, 0.141),
        ],
        t,
    )
    bloom = (
        0.0042 * sin(17 * u + 11 * t)
        + 0.004 * cos(26 * u + 21 * t)
        + 0.004 * sin(19 * u - 17 * t)
        + 0.004 * cos(58 * t + 5 * u)
    )
    maskshaping = (
        0.038 * exp(-sin(u) ** 2 * 27 - 81 * (t - 0.319) ** 2)
        + 0.014 * exp(-49 * (t - 0.456) ** 2)
        - 0.013 * exp(-341 * (t - 0.401) ** 2 - 27 * (abs(sin(u)) - 0.359) ** 2)
        + 0.008 * exp(-631 * (t - 0.184) ** 2)
    ) * max(0, cos(u)) ** 5
    return head + V(
        ((x + bloom + d) * sin(u), -(y + bloom + d) * cos(u) - maskshaping, z)
    )


grid(55, 83, lambda t, v: (headpoint(t, v), mask, (v, t)), wax)
for i in range(36):
    v = (i + 0.433) / 36
    bank = 1 if sin(v * tau) > 0 else -1
    p = headpoint(0.058, v)
    a = rf(0.434, 0.821)
    r = rf(0.007, 0.018)
    tube(
        lambda t: headpoint(a * (1 - t) + 0.05 * t, v + 0.006 * sin(t * 10 + i)),
        lambda t: r * (0.243 + 0.562 * t + 0.361 * sin(pi * t) * cos(18 * t + i)),
        mask,
        wax if i % 3 else gold,
        21,
        6,
    )
    if cos(v * tau) > 0.463:
        d = rf(0.089, 0.319)
        if i in (1, 34):
            d = 0.407
        drop(
            p,
            V((0.016 * bank, -0.039, -d)),
            r * 1.37,
            group(f"Tear.{bank}"),
            wax if i % 3 else gold,
        )
    else:
        arc(
            [p, p + 0.038 * Y, p + 0.093 * Y - 0.034 * Z, robe(0.096, v, 0.023)],
            lambda t: r * (1 + 0.29 * sin(7 * t)),
            lambda t: mix("Head", "Chest", ease(t)),
            wax,
            14,
            7,
        )
for i in range(23):
    u = i / 23

    def waterfall(t, v):
        a = u + 0.061 * v
        return (
            robe(t * 0.123, a, 0.036 + 0.024 * cos(v * 7 + t * 4))
            - 0.013 * Z * sin(v * 17) * t
        )

    grid(
        9,
        7,
        lambda t, v: (waterfall(t, v), body, (v, t)),
        wax if i % 4 else stain,
        True,
    )
    for k in range(3):
        p = waterfall(0.979, k / 3)
        drop(
            p,
            V((0.034 * sin(u * tau), -0.034 * cos(u * tau), -rf(0.046, 0.234))),
            rf(0.009, 0.018),
            body,
            wax,
        )
# A long meniscus breaks over the breast of the cloak, leaving
# distinct, rounded streams below the otherwise featureless mouth.
for i in range(9):
    v = (i - 4) * 0.019
    p = headpoint(0.323, v, 0.004)
    q = V((0.018 * (i - 4), -0.316 - 0.019 * cos(i), 1.898 + 0.031 * sin(i)))
    length = [0.189, 0.311, 0.258, 0.143, 0.406, 0.287, 0.337, 0.173, 0.19][i]
    r = 0.0097 + 0.0041 * cos(i * 3) ** 2
    w = group("Tear.1" if i >= 4 else "Tear.-1")
    arc(
        [p, p + 0.036 * F - 0.071 * Z, q + 0.089 * Z, q],
        lambda t: r * (1 + 0.271 * sin(t * 16)),
        lambda t: mix("Head", "Tear.1" if i >= 4 else "Tear.-1", ease(t)),
        wax,
        19,
        8,
    )
    drop(q, V((0.004 * sin(i), -0.033, -length)), r, w, gold if i % 3 else wax)
# Neither rein touches a hand. The free spans are separately
# weighted, so a pull can straighten one before the other.
yoke = group("Yoke")
board = group("Board")
for s in sides:
    origin = head + V((s * 0.084, -0.083, -0.029))
    block = hitch + s * 0.263 * X

    def line(t):
        d = origin.lerp(block, t)
        return (
            d
            + 0.047 * s * X * sin(pi * t)
            + 0.13 * sin(pi * t) * Y
            - 0.266 * sin(pi * t) * Z
        )

    def lw(t):
        return (("Head", (1 - t) ** 2), (f"Line.{s}", 2 * t * (1 - t)), ("Yoke", t * t))

    tube(line, lambda t: 0.018 + 0.0013 * cos(33 * t), lw, wax, 44, 11)
    tube(lambda t: line(t) + 0.014 * F + 0.006 * s * X, 0.0047, lw, gold, 37, 5)
    for j in range(12):
        t = rf(0.641, 0.983)
        bead(line(t) + 0.014 * F, 0.006, lw(t), gold)
    oval(block, 0.034 * X, 0.063 * Y, 0.078 * Z, iron, yoke, 21, 12)
    post(block - 0.103 * Z, block, 0.051, yoke, iron, 19)
    for j in sides:
        p = block + j * 0.029 * X
        post(p, p + 0.019 * j * X, 0.049, yoke, gilt, 21)
        ring(p + 0.021 * j * X, 0.035 * Y, 0.036 * Z, 0.004, yoke, iron, 17)
        bead(p + 0.024 * j * X, 0.019, yoke, gilt)
    for z in [0.046, 0.011, -0.063, -0.093]:
        ring(block + z * Z, 0.053 * X, 0.054 * Y, 0.004, yoke, gilt, 19)
    for j in range(5):
        p = block + 0.037 * cos(j) * X - 0.049 * Y + 0.039 * Z
        drop(p, V((0, -0.019, -rf(0.074, 0.181))), rf(0.007, 0.017), yoke, wax)
    a = block - 0.102 * Z
    b = sign + 0.263 * s * X + 0.101 * Z
    for j in range(12):
        t = j / 11
        p = a.lerp(b, t)
        axis = Q(Z, 1.321 * (j % 2)) @ X
        ring(
            p,
            0.011 * axis,
            0.023 * Z,
            0.004,
            mix("Yoke", "Board", t),
            iron if j % 3 else gilt,
            15,
            6,
        )
    ring(b, 0.022 * X, 0.031 * Z, 0.006, board, gilt)


# Oak destination board, laminated from four split planks. The
# sign bears a two-way mark and five incised quarantine notches.
def plank(p, x, y, z, w, m):
    i = len(h.verts)
    for j in range(8):
        h.verts.append(
            p
            + x * (-1 if j & 1 else 1)
            + y * (-1 if j & 2 else 1)
            + z * (-1 if j & 4 else 1)
        )
        h.weights.append(w)
        h.uvs.append((float(j & 1), float((j >> 2) & 1)))
    if m not in h.materials:
        h.materials.append(m)
    for face in [
        (0, 1, 3, 2),
        (4, 6, 7, 5),
        (0, 4, 5, 1),
        (2, 3, 7, 6),
        (0, 2, 6, 4),
        (1, 5, 7, 3),
    ]:
        h.flat.add(len(h.faces))
        h.faces.append(tuple(i + j for j in face))
        h.indices.append(h.materials.index(m))


for j in range(4):
    p = sign + 0.029 * (2 * j - 3) * Z
    plank(p, 0.347 * X, 0.029 * Y, 0.028 * Z, board, wood)
    for k in range(9):
        t = rf(-0.308, 0.177)
        q = p + 0.03 * F + X * t + rf(-0.024, 0.024) * Z
        arc(
            [q, q + 0.063 * X + 0.003 * Z, q + rf(0.092, 0.148) * X],
            0.0016,
            board,
            iron if k % 3 else ash,
            6,
            4,
        )
for s in sides:
    p = sign + 0.329 * s * X
    plank(p, 0.023 * X, 0.038 * Y, 0.122 * Z, board, iron)
    for j in sides:
        bead(p + 0.041 * F + 0.083 * j * Z, 0.009, board, gilt)
    p = sign + 0.114 * s * Z
    post(p - 0.341 * X, p + 0.341 * X, 0.016, board, gilt, 11)
    for j in range(12):
        q = p + X * rf(-0.344, 0.344) + 0.027 * F
        drop(
            q,
            -Z * rf(0.031, 0.112) + 0.013 * F,
            rf(0.009, 0.026),
            board,
            gold if j % 3 else wax,
        )
    for k in range(2):
        p = sign + 0.136 * s * X + 0.041 * F + Z * (0.021 - 0.042 * k)
        arc([p - 0.053 * X, p + 0.069 * X], 0.007, board, whisper, 6)
        arc(
            [
                p + 0.016 * s * X + 0.041 * Z,
                p + 0.076 * s * X,
                p + 0.016 * s * X - 0.041 * Z,
            ],
            0.007,
            board,
            whisper,
            9,
        )
for j in range(5):
    p = sign + 0.016 * (j - 2) * X + 0.042 * F
    arc([p - 0.059 * Z, p + 0.059 * Z], 0.004, board, gilt, 5)
h.finish("Wax Driver • Spoken Destination")
counts = dict(Idle=132, Move=44, Attack=91, Hit=31, Victory=119, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 91, b / 91, c / 91, d / 91)

    step = float(name == "Move")
    read = cue(0, 16, 21, 38)
    lash = cue(12, 32, 34, 49)
    drag = cue(32, 51, 55, 79)
    settle = cue(53, 68, 71, 90)
    hit = beat("Hit", 0, 0.196, 0.213, 0.709)
    back = beat("Hit", 0.224, 0.641, 0.653, 0.994)
    salute = beat("Victory", 0.03, 0.339, 0.614, 0.911)
    toll = beat("Victory", 0.184, 0.471, 0.579, 0.853)
    kneel = beat("Yield", 0.042, 0.827)
    bow = beat("Yield", 0.229, 0.943)
    wind = sin(p)
    offset = V(
        (
            0.021 * wind
            + 0.039 * step * cos(p)
            - 0.081 * read
            + 0.107 * lash
            - 0.098 * drag
            + 0.041 * settle
            - 0.069 * hit
            + 0.014 * bow,
            -0.024 * wind
            - 0.133 * step
            + 0.136 * read
            - 0.071 * lash
            - 0.293 * drag
            + 0.154 * hit
            + 0.021 * bow,
            -0.027
            - 0.021 * wind
            - 0.069 * step
            - 0.027 * step * cos(p * 2)
            - 0.116 * read
            - 0.022 * lash
            - 0.163 * drag
            - 0.074 * hit
            - 0.201 * kneel
            - 0.033 * salute,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = b + step * (
            0.198 * F * cos(phase) + 0.109 * Z * max(0, sin(phase)) ** 2
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.323 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                0.017 * wind
                + 0.127 * step
                + 0.166 * drag
                + 0.176 * kneel
                + 0.084 * hit,
            )
            @ Q(Y, -s * (0.058 + 0.031 * step + 0.076 * lash + 0.087 * bow)),
            Z * (-0.971 * offset.z + 0.061 * step + 0.057 * drag + 0.081 * kneel),
        )
    turn = Q(
        Z,
        0.071 * wind
        + 0.147 * step * cos(p)
        + 0.174 * read
        - 0.269 * lash
        + 0.219 * drag
        + 0.218 * salute
        - 0.276 * hit,
    ) @ Q(
        X,
        0.037 * wind
        + 0.118 * step
        - 0.138 * read
        + 0.083 * lash
        + 0.311 * drag
        - 0.239 * hit
        + 0.149 * back
        + 0.294 * bow,
    )
    key("Chest", turn)
    tilt = (
        Q(Y, -0.066 + 0.116 * wind - 0.251 * read + 0.217 * hit - 0.084 * bow)
        @ Q(
            Z,
            0.018
            - 0.099 * wind
            + 0.259 * read
            + 0.431 * lash
            - 0.29 * salute
            + 0.152 * hit,
        )
        @ Q(
            X,
            0.063
            + 0.061 * sin(2 * p)
            + 0.193 * read
            - 0.386 * lash
            - 0.211 * drag
            + 0.241 * bow
            - 0.286 * toll,
        )
    )
    key("Head", tilt)
    for s in sides:
        upper = Q(
            X,
            0.023 * wind
            + 0.134 * s * step * cos(p)
            - 0.157 * read
            - 0.66 * lash
            - 0.493 * drag
            + 0.236 * hit
            - 0.516 * salute
            + 0.177 * bow,
        ) @ Q(Y, s * (0.032 * wind - 0.216 * lash - 0.127 * drag + 0.239 * toll))
        lower = Q(
            X, 0.081 * wind - 0.178 * read + 0.223 * drag - 0.711 * salute + 0.161 * bow
        )
        key(f"Arm.{s}", upper)
        key(f"Forearm.{s}", lower)
        key(
            f"Cuff.{s}",
            (turn @ upper @ lower).inverted()
            @ Q(
                X,
                0.083 * wind + 0.129 * step + 0.234 * drag - 0.116 * hit + 0.181 * bow,
            ),
        )
        key(
            f"Tear.{s}",
            Q(
                X,
                0.091 * wind
                + 0.237 * step
                - 0.161 * lash
                + 0.331 * drag
                + 0.317 * hit
                + 0.29 * toll,
            ),
        )
    swing = (
        0.073 * wind
        + 0.097 * step
        + 0.291 * read
        + 0.501 * lash
        - 0.17 * drag
        + 0.144 * hit
        - 0.039 * bow
    )
    yaw = (
        0.169 * wind
        + 0.318 * read
        - 0.412 * lash
        + 0.291 * settle
        + 0.484 * hit
        + 0.81 * toll
    )
    q = Q(Z, yaw) @ Q(X, swing)
    lift = V(
        (
            0.079 * wind - 0.222 * read + 0.229 * lash - 0.018 * drag + 0.078 * hit,
            -0.041 * wind + 0.164 * read - 0.174 * lash - 0.339 * drag + 0.037 * hit,
            0.045
            + 0.056 * cos(p)
            + 0.117 * step
            + 0.093 * read
            + 0.284 * lash
            + 0.151 * drag
            + 0.12 * hit
            + 0.46 * salute
            - 0.024 * bow
            - offset.z,
        )
    )
    key("Yoke", q, lift)
    key(
        "Board",
        Q(
            X,
            -0.074 * wind
            - 0.227 * read
            - 0.151 * lash
            + 0.251 * drag
            + 0.224 * hit
            + 0.124 * bow,
        ),
    )
    for s in sides:
        # Solve the midspan against the animated endpoints instead
        # of hinging the reins at the halfway knot.
        a = head + V((s * 0.084, -0.083, -0.029))
        b = hitch + s * 0.263 * X
        mid = (a + b) / 2 + V((0.047 * s, 0.13, -0.266))

        def from_head(point):
            return chest + turn @ (head - chest + tilt @ (point - head))

        def from_block(point):
            return hitch + lift + q @ (point - hitch)

        chord = (from_head(a) + from_block(b)) / 2
        sag = V(
            (
                0.047 * s + 0.018 * wind,
                0.13 + 0.089 * read,
                -0.266 - 0.053 * sin(2 * p) - 0.113 * read,
            )
        )
        desired = chord + sag * (1 - 0.821 * drag - 0.377 * lash)
        shift = desired * 2 - (from_head(mid) + from_block(mid)) * 0.5 - mid
        key(f"Line.{s}", Q(), shift)


bake(rig, tuple(counts.values()), pose)
