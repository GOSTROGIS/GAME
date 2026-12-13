"""Heel Crab. Blender -- original.glb model.glb. Oldest Step, Graven March."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import Q, V, X, Y, Z, bake
import harbor_mesh as h
from harbor_mesh import grid, oval, tube, group, joint, path, ease, mix, material, paint

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
old = next(o for o in parts if o.find_armature())
rig = h.rig = old.find_armature()
assert "heel.left" in rig.data.bones
for obj in parts:
    bpy.data.objects.remove(obj, do_unlink=True)
rig.animation_data_clear()
for act in list(bpy.data.actions):
    bpy.data.actions.remove(act)
rig.matrix_world.identity()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for b in list(bones):
    bones.remove(b)
bones.new("Root")
h.R = X
F = h.F = -Y
rng = random.Random(374)
r = rng.uniform
art = Path(__file__).resolve().parents[3]
ivory = h.front = paint(
    "Ossuary heel", art / "assets/bestiary/forms/ossuary-vermin/heel-crab-v1.png"
)
shader = ivory.node_tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.769
pit = material("Tarsal pit", (0.018, 0.013, 0.007))
marrow = material("Marrow", (0.154, 0.086, 0.034))
knot = material("Lashing", (0.063, 0.061, 0.033))
moss = material("Dark olive", (0.117, 0.108, 0.066))
bone = material("Polished tooth", (0.341, 0.273, 0.185))
salt = material("Chalk", (0.506, 0.412, 0.267))
tar = material("Black socket", (0.008, 0.006, 0.004))
tar.roughness = 0.21
cork = material("Scored shaft", (0.136, 0.105, 0.074))
trace = material("Oldest step", (0.751, 0.658, 0.479))
trace.use_nodes = True
bsdf = trace.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.609, 0.525, 0.378, 1)
bsdf.inputs["Emission Color"].default_value = (1, 0.815, 0.528, 1)
bsdf.inputs["Emission Strength"].default_value = 0.26
sides = (-1, 1)


def UV(x, y):
    return x / 850, 1 - y / 567


def bulb(p, x, y, z, w, m=ivory, n=12, k=7, patch=(387, 309)):
    oval(p, X * x, Y * y, Z * z, m, w, n, k, UV(*patch))


def line(pts, width, w, m, tip=1, n=12, k=6):
    tube(
        lambda t: path(pts, t),
        lambda t: width * (1 - t + t * tip),
        w,
        m,
        n,
        k,
        lambda t, v: UV(381 + 12 * sin(t * tau), 277 + 20 * cos(tau * v)),
    )


def rim(c, b, d, radius, w, m=knot, n=15):
    tube(lambda t: c + b * cos(tau * t) + d * sin(tau * t), radius, w, m, n, 5)


def axes(d):
    b = d.orthogonal().normalized()
    return b, d.normalized().cross(b)


def unit(a):
    return X * cos(a) + F * sin(a)


root = Z * 0.453
head = h.P(0, 0.546, 0.387)
h.root_at(root, head)
legs = {}
arms = {}
pad = h.P(0, 0.442, 0.014)
joint("Oldest", pad, pad + Z * 0.12, "Root")
joint("Dust", pad, pad + Z * 0.17, "Root")
for i in range(5):
    p = Y * (1.216 + 0.32 * i) + Z * 0.014
    joint(f"Track.{i}", p, p + Z * 0.14, "Root")
for s in sides:
    joint(f"Heel.{s}", Z * 0.464 + s * X * 0.156, Z * 0.717 + s * X * 0.171, "Root")
    joint(f"Eye.{s}", head + s * 0.071 * X, head + s * 0.147 * X + Z * 0.083, "Head")
    a = h.P(s * 0.187, 0.388, 0.371)
    k = h.P(s * 0.612, 0.709, 0.526)
    wrist = h.P(s * 0.225, 0.866, 0.294)
    arms[s] = a, k, wrist
    joint(f"Chela.{s}", a, k, "Root")
    joint(f"Carpus.{s}", k, wrist, f"Chela.{s}")
    joint(f"Pincer.{s}", wrist, wrist + F * 0.23, f"Carpus.{s}")
    joint(f"Hook.{s}", wrist + F * 0.077, wrist + F * 0.298, f"Pincer.{s}")
    for j in range(12):
        a = -1.373 + 2.48 * j / 11
        u = unit(a)
        length = 0.985 + 0.22 * cos(a) + 0.044 * sin(1.4 * j)

        def pos(scale, z, turn=0):
            v = unit(a + turn)
            return h.P(s * v.x * scale, -v.y * scale * 1.05, z)

        base = pos(0.407, 0.367 + 0.025 * cos(4 * a))
        elbow = pos(
            0.793 + 0.077 * cos(a), 0.516 + 0.063 * sin(a * 3), 0.061 * cos(j * 0.76)
        )
        toe = pos(length, 0.147, -0.026)
        target = pos(length - 0.049, 0.002, -0.042)
        ident = f"Toe.{j}.{s}"
        legs[ident] = (base, elbow, toe, target, j, s)
        joint(ident, base, elbow, "Root")
        joint(ident + ".Middle", elbow, toe, ident)
        joint(ident + ".Tip", toe, target, ident + ".Middle")
h.sculpt()
body = group("Root")
face = group("Head")
# A horizontal, segmented sternum sits below the two heel bones.
bulb(root - Z * 0.064, 0.484, 0.615, 0.219, body, pit, 33, 19)
for j in range(10):
    u = (j - 4.5) / 5
    breadth = (1 - u * u) ** 0.5
    p = h.P(0, u * 0.575, 0.368 - 0.021 * cos(4 * u))
    bulb(p, 0.517 * breadth, 0.093, 0.183, body, ivory, 24, 12, (401 + 12 * u, 312))
    line(
        [
            p + X * breadth * t * 0.448 - Z * (0.191 - 0.071 * t * t)
            for t in (-1, -0.6, 0, 0.6, 1)
        ],
        0.0117,
        body,
        knot,
    )
    for s in sides:
        pivot = p + X * s * 0.381 * breadth - Z * 0.07
        bulb(pivot, 0.081, 0.051, 0.07, body, moss)
        line(
            [
                pivot,
                pivot + h.P(s * 0.062, 0.019, -0.066),
                pivot + h.P(s * 0.075, -0.03, -0.088),
            ],
            0.023,
            body,
            cork,
            0.04,
        )

for s in sides:
    w = group(f"Heel.{s}")

    # The posterior tuber rises behind a deep concave saddle. The two
    # volumes touch only along the underside of the median cleft.
    def calc(t, v, height=0):
        x, y, z, a, b = h.profile(
            [
                (0.183, -0.655, 0.433, 0.013, 0.016),
                (0.191, -0.612, 0.479, 0.148, 0.126),
                (0.228, -0.53, 0.523, 0.199, 0.172),
                (0.251, -0.376, 0.567, 0.222, 0.204),
                (0.276, -0.119, 0.569, 0.264, 0.21),
                (0.274, 0.088, 0.556, 0.269, 0.211),
                (0.25, 0.286, 0.575, 0.249, 0.222),
                (0.215, 0.433, 0.614, 0.207, 0.245),
                (0.174, 0.531, 0.594, 0.159, 0.236),
                (0.161, 0.621, 0.557, 0.111, 0.131),
                (0.142, 0.638, 0.518, 0.011, 0.017),
            ],
            t,
        )
        sa, ca = sin(tau * v), cos(tau * v)
        saddle = 0.118 * exp(-(((t - 0.722) / 0.124) ** 2)) * max(0, ca) ** 4
        irregular = (
            0.011 * sin(3 * v * tau + 12 * t) * sin(pi * t)
            + 0.005 * cos(11 * v * tau - 9 * t)
            + 0.007 * sin(t * 31 - v * 6 * tau)
        )
        q = V(
            (
                s * (x + sa * (a + irregular + height)),
                y + 0.03 * s * sin(t * pi),
                z
                + ca * (b + irregular + height)
                - saddle
                + 0.055 * sa * exp(-(((t - 0.736) / 0.211) ** 2)),
            )
        )
        return (
            q,
            w,
            UV(
                (422 if s < 0 else 516) + 96 * (q.x - 0.232 * s) - 58 * q.y,
                (326 if s < 0 else 307) - 68 * q.y + 9 * q.x - 23 * (q.z - 0.527),
            ),
        )

    grid(56, 48, calc, ivory, s < 0)
    for e in (0, 1):
        p = calc(e, 0)[0]
        bulb(p, 0.023, 0.018, 0.02, w, marrow)
    # Broken, imbricated polygonal plates follow the heel surface.
    for j in range(17):
        for i in range(-8, 9):
            t = 0.122 + 0.046 * j + 0.017 * (i % 2) + r(-0.004, 0.004)
            v = i * 0.037 + r(-0.004, 0.004)
            if j > 12 and abs(i) < 3:
                continue
            tall = r(0.0038, 0.012)

            def chip(u, l):
                angle = l * tau + 0.154 * sin(7 * t)
                size = 0.46 if u < 0.5 else 0.565 if u < 1 else 0.04
                dt = t + 0.046 * size * sin(angle)
                dv = v + 0.037 * size * cos(angle)
                return calc(dt, dv, [-0.009, tall, tall + 0.002][round(u * 2)])

            grid(2, 6, chip, ivory if r(0, 1) > 0.094 else bone, s < 0)
    # Weathered pores interrupt the edge where the bone turns under.
    for j in range(28):
        t = r(0.15, 0.864)
        v = r(0.257, 0.381)
        p = calc(t, v, 0.004)[0]
        radius = r(0.009, 0.025)
        bulb(p, radius, radius * 0.83, radius * 0.77, w, marrow, 8, 5)
        bulb(
            p + X * s * radius * 0.36,
            radius * 0.85,
            radius * 0.66,
            radius * 0.639,
            w,
            pit,
            8,
            5,
        )
    # Waxed cord wrapped over the rear cradle of each heel.
    for j in range(4):

        def tie(t):
            return calc(
                0.808
                + 0.014 * j
                + 0.032 * cos(t * tau + 1)
                + 0.005 * sin(14 * t * tau + j),
                t,
                0.021,
            )[0]

        tube(tie, 0.009, w, knot if j != 2 else moss, 73, 6)
        for i in range(9):
            a = (i + 0.37) / 9
            bulb(tie(a), 0.011, 0.014, 0.011, w, knot, 7, 4)
    for j in range(5):
        line(
            [
                calc(0.581 + 0.041 * j, v, 0.013)[0]
                for v in [-0.154, -0.138, -0.125, -0.112]
            ],
            0.008,
            w,
            bone,
            0.085,
            n=7,
        )
# Deep-set eyes and needle-like maxillae in the notch under the heels.
bulb(head, 0.171, 0.137, 0.121, face, cork, 18, 11)
for s in sides:
    e = group(f"Eye.{s}")
    q = head + h.P(s * 0.115, 0.049, 0.064)
    bulb(q, 0.06, 0.056, 0.055, e, pit)
    bulb(q + F * 0.026, 0.046, 0.052, 0.048, e, tar)
    bulb(q + F * 0.069 + Z * 0.016, 0.016, 0.012, 0.018, e, marrow)
    bulb(q + F * 0.079 + Z * 0.023, 0.006, 0.003, 0.006, e, salt, 8, 5)
    line(
        [
            head + h.P(s * 0.016, 0.06, 0.116),
            q + Z * 0.039,
            q + h.P(s * 0.062, 0.009, -0.005),
        ],
        0.014,
        e,
        ivory,
        0.63,
    )
    for j in range(5):
        p = head + h.P(s * (0.037 + j * 0.023), 0.078, 0.044 - j * 0.025)
        line(
            [
                p,
                p + h.P(-s * 0.017, 0.079, -0.037),
                p + h.P(-s * (0.031 + j * 0.016), 0.106, -0.074),
            ],
            0.018,
            face,
            ivory,
            0.006,
            n=8,
        )


def shank(a, b, w, radius, quality=1):
    # Paired condyles and a raised interosseous ridge along every digit.
    axis = (b - a).normalized()
    x, y = axes(axis)

    def shaft(t, v):
        ang = v * tau
        rr = radius * h.smooth(
            [0.64, 1.11, 0.845, 0.68, 0.758, 0.97, 1.25, 0.639], t * 7
        )
        out = V((a.x + b.x, a.y + b.y, 0)).normalized()
        arc = sin(t * pi) * (0.053 * out if axis.z < -0.31 else 0.019 * Z)
        p = (
            a.lerp(b, t)
            + arc
            + rr * (x * cos(ang) + y * sin(ang)) * (1 + 0.117 * cos(ang * 5))
        )
        return p, w, UV(395 + 27 * t + 10 * sin(ang), 357 + 14 * cos(ang))

    grid(13 * quality, 10 * quality, shaft, ivory)
    # The toe joints are wound with two loops of green funerary thread.
    for index in range(2):

        def binding(v):
            t = 0.441 + 0.074 * index + 0.028 * sin(tau * v)
            p = shaft(t, v)[0]
            return p + radius * 0.14 * (x * cos(tau * v) + y * sin(tau * v))

        tube(binding, radius * 0.184, w, knot if index else moss, 16, 5)
    for j in range(3):
        tube(
            lambda t: shaft(0.138 + 0.648 * t, j / 3)[0],
            lambda t: 0.0052 * sin(pi * t),
            w,
            knot,
            11,
            5,
        )
    for side in sides:
        p = b + x * side * radius * 0.66
        bulb(
            p,
            radius * 0.79,
            radius * 0.93,
            radius * 1.06,
            w,
            bone,
            8 * quality,
            5 * quality,
        )
        tube(
            lambda t: shaft(0.188 + 0.571 * t, 0.226 * side)[0],
            radius * 0.233,
            w,
            cork,
            8,
            5,
        )
    for i in range(2):
        rim(
            b - axis * radius * (0.584 + i * 0.42),
            x * radius * 1.264,
            y * radius * 1.259,
            0.235 * radius,
            w,
            knot if i else moss,
        )
    bulb(a, radius * 1.1, radius * 1.07, radius * 1.08, w, cork, n=9, k=5)


for label, (a, k, b, tip, j, s) in legs.items():
    top = group(label)
    middle = group(label + ".Middle")
    toe = group(label + ".Tip")
    radius = 0.028 + 0.009 * (1 + cos(j * 0.98)) * 0.5
    shank(a, k, top, radius)
    shank(k, b, middle, radius * 0.864)
    # Ligaments tether paired phalanges. Foot anchors remain at the
    # joint above the curved horn, so the tip can stay exactly planted.
    d = (k - a).normalized()
    x, y = axes(d)
    for i in (0, 1):
        p = a.lerp(k, 0.239 + 0.091 * i)
        rim(p, x * radius, y * radius, radius * 0.266, top, knot)
    bend = b.lerp(tip, 0.45) + (tip - Z * tip.z).normalized() * 0.032
    line([b, bend, tip], radius * 0.913, toe, ivory, 0.018, n=11, k=8)
    line([b.lerp(bend, 0.68), bend, tip], radius * 0.52, toe, marrow, 0.013, n=8)
    bulb(tip, 0.003, 0.003, 0.002, toe, pit, n=6, k=4)

for s in sides:
    a, k, b = arms[s]
    upper = group(f"Chela.{s}")
    lower = group(f"Carpus.{s}")
    fixed = group(f"Pincer.{s}")
    moving = group(f"Hook.{s}")
    shank(a, k, upper, 0.063, 2)
    shank(k, b, lower, 0.054, 2)
    axis = (b - k).normalized()
    x, y = axes(axis)
    for i in range(5):
        p = k.lerp(b, 0.23 + 0.112 * i)
        line(
            [
                p,
                p + x * 0.061 * s + Z * 0.033,
                p + x * 0.093 * s + Z * 0.09 + axis * 0.059,
            ],
            0.028,
            lower,
            ivory,
            0.013,
        )
    bulb(b, 0.089, 0.124, 0.081, fixed, ivory, 17, 12)
    rim(b, X * 0.077, Z * 0.076, 0.011, fixed, knot, 29)
    for w, curve in [
        (
            fixed,
            [
                (0, 0.029, 0),
                (-0.011, 0.135, 0.017),
                (-0.066, 0.254, 0.013),
                (-0.143, 0.328, -0.009),
                (-0.209, 0.34, -0.024),
            ],
        ),
        (
            moving,
            [
                (0.011, 0.06, 0),
                (-0.088, 0.115, -0.027),
                (-0.158, 0.187, -0.03),
                (-0.212, 0.261, -0.014),
                (-0.219, 0.311, -0.017),
            ],
        ),
    ]:
        pts = [b + h.P(s * x, y, z) for x, y, z in curve]
        line(pts, 0.067, w, ivory, 0.023, n=23, k=14)
        for j in range(7):
            t = 0.31 + j * 0.072
            p = path(pts, t)
            dx = s * (-1 if w == fixed else 1)
            line(
                [p, p + h.P(dx * 0.049, 0.008, 0), p + h.P(dx * 0.067, -0.004, 0)],
                0.016 * (1 - t * 0.51),
                w,
                bone,
                0.028,
                n=5,
            )
        line([path(pts, 0.76), path(pts, 0.89), pts[-1]], 0.017, w, marrow, 0.065, n=9)
        line(
            [
                path(pts, t) + Z * (0.066 * (1 - t))
                for t in (0, 0.231, 0.462, 0.698, 0.912)
            ],
            0.006,
            w,
            cork,
            0.187,
        )
    line(
        [
            b + h.P(0, 0.022, 0.073),
            b + h.P(0.033 * s, 0.067, 0.091),
            b + h.P(0, 0.104, 0.073),
        ],
        0.009,
        fixed,
        moss,
    )

# The negative space between heel and ball and the five unequal toes
# read as a human print from any elevated camera. Short inlaid grains
# mark the outline even when the floor lies almost edge-on.
track_centers = []


def footmark(p, w, s, scale, rot, solid):
    axis = Q(Z, rot) @ F
    across = axis.cross(Z) * s

    def spot(x, y):
        return p + scale * (axis * y + across * x)

    def padshape(t, v):
        y, x, width = h.profile(
            [
                (-0.214, 0.013, 0.002),
                (-0.201, 0.016, 0.041),
                (-0.17, 0.014, 0.059),
                (-0.104, 0.011, 0.06),
                (-0.042, 0.039, 0.037),
                (0.019, 0.016, 0.066),
                (0.075, 0.006, 0.095),
                (0.107, 0.004, 0.079),
                (0.133, 0.001, 0.037),
                (0.138, 0.002, 0.002),
            ],
            t,
        )
        return spot(x + width * (2 * v - 1), y), w, (t, v)

    if solid:
        grid(27, 9, padshape, trace)
    for e in (0, 1):
        for i in range(28):
            q = padshape(i / 27, e)[0]
            d = 0.0075 * scale
            bulb(q, d, d, 0.0038, w, salt, 6, 3)
    for j in range(5):
        x = -0.086 + j * 0.042
        y = 0.171 - 0.0032 * j * j
        width = 0.025 - 0.0027 * j
        q = spot(x, y)
        if solid:
            bulb(q, width * scale, width * scale, 0.006, w, trace, 10, 4)
        rim(q, X * width * scale, Y * width * scale, 0.0038 * scale, w, salt, 11)


for i in range(5):
    s = (-1) ** i
    p = (
        Y * (1.216 + 0.32 * i)
        + X * ((0.185 * s - 0.135 * i) if i < 3 else (0.594 + 0.242 * (i - 3)))
        + Z * 0.014
    )
    track_centers.append(p)
    footmark(
        p,
        group(f"Track.{i}"),
        s,
        0.963 if i < 3 else 0.481,
        0.177 * s + pi * (i >= 3),
        i == 2,
    )
footmark(pad, group("Oldest"), 1, 1.34, -0.092, True)
for i in range(89):
    angle = r(0, tau)
    distance = r(0.015, 0.199)
    q = pad + unit(angle) * distance + Z * (0.006 + r(0.007, 0.31) * (1 - distance * 2))
    z = r(0.004, 0.016)
    bulb(
        q, z, z, 0.012 + r(0.001, 0.014), group("Dust"), trace if i % 3 else salt, 7, 4
    )
for i in range(7):
    axis = unit(tau * i / 7)
    p = pad + axis * 0.127
    line(
        [p, p + axis * 0.082 + Z * 0.147, p + axis * 0.211 + Z * 0.217],
        0.022,
        group("Dust"),
        salt,
        0.021,
    )
h.finish("Heel Crab")
counts = dict(Idle=112, Move=44, Attack=88, Hit=24, Victory=86, Yield=68)


def pose(name, t, p, key, beat):
    def a(i, j, k, l):
        return beat("Attack", i / 88, j / 88, k / 88, l / 88)

    run = float(name == "Move")
    alarm = a(2, 21, 28, 42)
    drop = a(26, 46, 49, 76)
    lock = a(36, 46, 46, 61)
    signal = a(8, 18, 46, 52)
    spray = a(44, 46, 46, 58)
    jolt = beat("Hit", 0, 0.218, 0.354, 0.97)
    crow = beat("Victory", 0.024, 0.307, 0.711, 0.994)
    fold = beat("Yield", 0.046, 0.887)
    wave = sin(p)
    shift = h.P(
        0.017 * wave + 0.055 * run * sin(p * 2) + 0.082 * jolt,
        0.5 * drop - 0.065 * alarm - 0.096 * jolt,
        0.012 * wave
        + 0.037 * run * cos(p * 2)
        + 0.084 * alarm
        - 0.112 * drop
        - 0.083 * jolt
        + 0.058 * crow
        - 0.119 * fold,
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(X, 0.114 * wave - 0.341 * alarm + 0.178 * drop - 0.285 * crow + 0.288 * fold)
        @ Q(Z, 0.113 * wave + 0.278 * jolt),
    )

    # Countertranslate prints out of the torso gait. The distant chalk
    # mark vanishes as the current quarry's heel fills at the target.
    def display(label, size):
        b = rig.pose.bones[label]
        b.scale = (size,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))

    for i in range(len(track_centers)):
        key(f"Track.{i}", Q(), -shift + Y * (run * 0.086 * sin(p - 0.65 * i)))
        display(f"Track.{i}", 1 - 0.93 * signal * (i == 2) - 0.42 * fold)
    for label, size in (("Oldest", signal), ("Dust", spray)):
        key(label, Q(), h.P(0, 2.11, 0.014) - pad - shift)
        display(label, 0.0001 + size)
    for s in sides:
        key(
            f"Heel.{s}",
            Q(
                Y,
                s
                * (
                    0.046 * wave
                    + 0.271 * alarm
                    - 0.038 * drop
                    + 0.214 * crow
                    - 0.119 * fold
                ),
            )
            @ Q(X, -0.058 * wave - 0.119 * jolt),
        )
        key(
            f"Eye.{s}",
            Q(Z, s * (0.174 * wave + 0.384 * jolt - 0.469 * alarm - 0.59 * fold)),
        )
        a0, k, b = arms[s]
        # Bring the arms forward together. On frame 46 the closed tips
        # arrive at opposite edges of a single print.
        target = (
            b
            + shift
            + h.P(
                s * (0.026 * wave + 0.462 * alarm + 0.257 * crow + 0.201 * fold),
                -0.069 * alarm + 0.087 * crow,
                0.037 * wave + 0.257 * alarm + 0.28 * crow - 0.024 * jolt,
            )
        )
        target = target.lerp(h.P(s * 0.225, 1.77, 0.166), drop)
        arm, fore, extra = h.solve(a0, k, b, a0 + shift, target, h.P(s, -0.123, 0.426))
        key(f"Chela.{s}", arm, extra)
        key(f"Carpus.{s}", arm.inverted() @ fore)
        tool = Q(Z, s * (0.56 + 0.126 * wave + 0.417 * alarm) * (1 - lock)) @ Q(
            X, (0.077 * wave + 0.311 * alarm - 0.607 * crow + 0.153 * fold) * (1 - lock)
        )
        key(f"Pincer.{s}", fore.inverted() @ tool)
        key(
            f"Hook.{s}",
            Q(
                Z,
                -s * (0.213 + 0.081 * wave + 0.419 * alarm + 0.22 * crow) * (1 - lock),
            ),
        )
    for label, (a0, k, b, tip, j, s) in legs.items():
        # Two interleaved waves transfer weight across the twenty-four
        # knuckles. The three banks stride to the print and back in turn.
        phase = p - 0.64 * j + s * pi * 0.5
        bank = (j + int(s > 0)) % 3
        start = 23 + bank * 5
        finish = 52 + bank * 5
        step = a(start, start + 9, finish, finish + 9)
        lift = a(start, start + 4, start + 5, start + 9) + a(
            finish, finish + 4, finish + 5, finish + 9
        )
        d = h.P(
            0.074 * run * sin(phase),
            0.5 * step - 0.136 * run * cos(phase),
            0.11 * lift + 0.139 * run * max(0, sin(phase)) ** 2,
        )
        high, low, extra = h.solve(a0, k, b, a0 + shift, b + d, Z)
        key(label, high, extra)
        key(label + ".Middle", high.inverted() @ low)
        key(label + ".Tip", low.inverted())


bake(rig, counts.values(), pose)
