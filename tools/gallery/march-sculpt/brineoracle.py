"""Brine Oracle • Crystallize Choice. Blender 4.3 -- brine_oracle/model.glb."""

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
rng = random.Random(218181)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Brine Oracle", bpy.data.armatures.new("Salt Waste Frontier")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.025, 1.149))
chest = V((0, 0.033, 1.443))
head = V((0.007, -0.047, 2.064))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.222 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((0.137 * s, 0.019, 1.131))
    k = V((s * 0.187, -0.091 - 0.102 * s, 0.615))
    b = V((s * 0.168, -0.173 * s, 0.128))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.232 * Y, f"Shin.{s}")
    joint(f"Skirt.{s}", a, a - 0.646 * Z, "Root")
    a = V((s * 0.238, -0.021 * s, 1.773))
    k = V((s * 0.356, 0.057 + 0.089 * s, 1.419))
    b = V((0.408, -0.131, 1.111)) if s > 0 else V((-0.331, -0.418, 1.493))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b - 0.124 * Z, "Root")
    joint(f"Mantle.{s}", a, a - 0.717 * Z, "Chest")
oracles = [
    V((-0.817, -0.249, 1.331)),
    V((0.811, 0.213, 1.724)),
    V((0.881, -0.467, 0.784)),
]
for i, p in enumerate(oracles):
    joint(f"Ghost.{i}", p, p + 0.253 * Z, "Root")
    joint(f"Vision.{i}", p, p - 0.174 * Z, f"Ghost.{i}")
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
            np.array([0.305, 0.076, 0.017])
            if metal
            else (
                np.array([0.217, 0.189, 0.163])
                if rough > 0.7
                else np.array([0.139, 0.138, 0.127])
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


h.front = salt = patina("Salt bloom", (0.513, 0.477, 0.428), 0.713, 0, 0.521)
wool = patina("Grainy wool", (0.311, 0.264, 0.213), 0.868, 0, 0.418)
ash = patina("Leached leather", (0.129, 0.108, 0.078), 0.681, 0, 0.523)
pitch = patina("Inside the cowl", (0.021, 0.017, 0.013), 0.794)
brine = patina("Moonlit brine", (0.028, 0.062, 0.091), 0.247, 0.417, 0.039)
star = patina("Starry facets", (0.158, 0.261, 0.337), 0.184, 0.421, 0.042, 0.048)
ghost = patina("Spectral salt", (0.469, 0.539, 0.594), 0.316, 0.173, 0.107, 0.218)
ice = patina("Marsh crystals", (0.764, 0.713, 0.621), 0.332, 0.236, 0.128)
brass = patina("Offering brass", (0.296, 0.157, 0.042), 0.341, 0.723, 0.273)
gilt = patina("Chain glints", (0.492, 0.294, 0.118), 0.295, 0.703, 0.173)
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


# Faceted salt flowers. Every fragment has its own narrow waist and
# a broken tip. Sharp split normals preserve the distinct plane changes.
def crystal(p, axis, r, w, m, n=5):
    x = axis.orthogonal().normalized()
    y = axis.normalized().cross(x)
    base = len(h.verts)
    points = [p - axis * 0.23]
    for j in range(n):
        a = tau * j / n + rf(-0.127, 0.127)
        points.append(
            p
            + r * rf(0.773, 1.231) * (x * cos(a) + y * sin(a))
            + rf(0.003, 0.251) * axis
        )
    points.append(p + axis + 0.442 * r * y)
    for v in points:
        h.verts.append(v)
        h.weights.append(w)
        h.uvs.append((rf(0.11, 0.133), rf(0.223, 0.244)))
    if m not in h.materials:
        h.materials.append(m)
    for j in range(n):
        for face in [(0, 1 + (j + 1) % n, j + 1), (j + 1, 1 + (j + 1) % n, n + 1)]:
            h.flat.add(len(h.faces))
            h.faces.append(tuple(base + i for i in face))
            h.indices.append(h.materials.index(m))


def tessellate(fn, w, m, rows, cols, chance=0.158):
    base = len(h.verts)

    def lattice(t, v):
        u = t + 0.314 / rows * sin(t * pi) * cos(v * pi * cols)
        return fn(u, v)

    for i in range(rows + 1):
        for j in range(cols + 1):
            t, v = i / rows, j / cols
            h.verts.append(lattice(t, v))
            h.weights.append(w(t, v) if callable(w) else w)
            h.uvs.append((t, v))
    for i in range(rows):
        for j in range(cols):
            k = base + i * (cols + 1) + j
            b = k + cols + 1
            for tri in [(k, k + 1, b), (b, k + 1, b + 1)]:
                h.flat.add(len(h.faces))
                h.faces.append(tri)
                mat = star if rng.random() < chance else m
                if mat not in h.materials:
                    h.materials.append(mat)
                h.indices.append(h.materials.index(mat))


def chain(fn, w, n=0.024):
    last = fn(0)
    points = [last]
    for i in range(1, 100):
        p = fn(i / 99)
        if (p - last).length > n:
            points.append(p)
            last = p
    points.append(fn(1))
    for i, (p, q) in enumerate(zip(points, points[1:])):
        axis = (q - p).normalized()
        x = axis.orthogonal().normalized()
        t = (i + 0.5) / (len(points) - 1)
        ring(
            p.lerp(q, 0.5),
            axis * n * 0.849,
            (x if i % 2 else x.cross(axis)) * n * 0.428,
            0.0026,
            w(t) if callable(w) else w,
            brass if i % 3 else gilt,
            9,
            4,
        )


def hose(a, b, r, q, w, n=4):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def wrap(t, v):
        ang = tau * v
        rho = r * (1 - t) + t * q + 0.009 * sin(16 * t + ang * 2) * sin(t * pi)
        return a.lerp(b, t) + rho * (x * cos(ang) + y * sin(ang))

    grid(26, 27, lambda t, v: (wrap(t, v), w, (t, v)), wool)
    for i in range(n):

        def seam(t):
            return wrap((i + t) / n, t)

        tube(seam, 0.007, w, ash, 17, 6)
        tube(lambda t: wrap((i + t + 0.081) / n, t), 0.004, w, salt, 17, 5)
    for j in range(16):
        t = rf(0.051, 0.943)
        u = rf(0, 1)
        crystal(
            wrap(t, u),
            0.014 * (wrap(t, u) - a.lerp(b, t)).normalized() + 0.017 * d,
            0.008,
            w,
            ice if j % 3 else salt,
        )


for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    post(a, k, 0.088, thigh, ash, 15, 0.079)
    oval(k, 0.086 * X, 0.089 * Y, 0.09 * Z, wool, shin)
    hose(k, b, 0.086, 0.062, shin, 7)
    oval(b - 0.045 * Z - 0.067 * Y, 0.083 * X, 0.19 * Y, 0.0825 * Z, wool, foot, 23, 13)
    oval(b - 0.112 * Z - 0.071 * Y, 0.089 * X, 0.193 * Y, 0.0158 * Z, ash, foot, 22, 11)
    for j in range(6):
        c = b - 0.041 * Z - Y * (0.046 + j * 0.033) - j * 0.0048 * Z
        ring(c, 0.081 * X, 0.051 * Z, 0.007, foot, salt, 19)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    hose(a, k, 0.102, 0.071, upper, 6)
    oval(k, 0.071 * X, 0.072 * Y, 0.073 * Z, wool, lower)
    hose(k, b, 0.078, 0.048, lower, 7)
    w = group(f"Hand.{s}")
    d = -Z if s > 0 else F
    u = F if s > 0 else Z
    oval(b + 0.053 * d, 0.059 * X, 0.042 * u, 0.087 * d, ash, w, 21, 13)
    for i in range(4):
        p = b + 0.104 * d + s * (i * 0.027 - 0.042) * X
        q = p + d * (0.066 - 0.003 * abs(i - 1)) + u * 0.014
        a = q + d * 0.043 - u * (0.014 + s * 0.017)
        c = a + 0.024 * d - 0.031 * u
        if s < 0:
            c += 0.043 * u
        for j, (x, y) in enumerate(zip([p, q, a], [q, a, c])):
            r = 0.016 - j * 0.0017
            post(x, y, r, w, wool, 9, r * 0.768)
            oval(x, r * X, r * u, r * d, ash, w, 9, 6)
            ring(x + 0.007 * d, 0.869 * r * X, 0.888 * r * u, 0.002, w, salt, 9, 4)
        bead(c, 0.011, w, wool)
        arc([b + 0.029 * d, p + 0.019 * u, q], 0.012, w, ash, 8)
    arc(
        [
            b + 0.034 * d,
            b + 0.089 * d - 0.062 * s * X + 0.029 * u,
            b + 0.133 * d - 0.093 * s * X + 0.054 * u,
            b + 0.159 * d - 0.085 * s * X + 0.033 * u,
        ],
        lambda t: 0.023 - 0.009 * t,
        w,
        wool,
        12,
        9,
    )


# A crossed halite breastpiece under frost-coated netting.
def cw(t):
    return mix("Root", "Chest", ease((t - 0.171) * 2.866))


def corset(t, v, depth=0):
    x, y, z = profile(
        [
            (0.206, 0.158, 1.063),
            (0.149, 0.131, 1.241),
            (0.151, 0.14, 1.461),
            (0.193, 0.166, 1.612),
            (0.236, 0.139, 1.743),
            (0.136, 0.097, 1.873),
        ],
        t,
    )
    return V(((x + depth) * sin(v * tau), 0.026 - (y + depth) * cos(v * tau), z))


tessellate(corset, lambda t, v: cw(t), brine, 31, 33, 0.069)
for s in sides:
    for j in range(6):
        tube(
            lambda t: corset(0.111 + 0.764 * t, s * t * 0.663 + j / 6, 0.009),
            0.008,
            lambda t: cw(0.111 + 0.764 * t),
            salt,
            26,
            6,
        )
        for k in range(7):
            t = 0.09 + k * 0.135
            p = corset(0.111 + 0.764 * t, s * t * 0.663 + j / 6, 0.017)
            bead(p, 0.006, cw(0.111 + 0.764 * t), brass)


# The underskirt stays continuous with the belt and expands below
# the hips. Individual overlapping leaves cross it on the bias.
def skirt(t, v, d=0):
    ang = v * tau
    delta = 0.031 * sin(13 * ang + 3 * t) + 0.041 * cos(7 * ang - 6 * t)
    rad = 0.187 + t * 0.214 + t * t * 0.154 + d + delta * (0.181 + t * 0.81)
    z = 1.197 - 0.881 * t + 0.042 * t * t * sin(7 * ang) + 0.112 * t * t * cos(ang)
    return V((rad * sin(ang), 0.014 + 0.107 * t - (rad * 0.841) * cos(ang), z))


def sw(t, v):
    s = 1 if sin(v * tau) > 0 else -1
    return mix("Root", f"Skirt.{s}", ease((t - 0.037) * 1.43))


grid(29, 88, lambda t, v: (skirt(t, v, -0.049), sw(t, v), (t, v)), ash, True)
for j in range(19):
    start = j / 19
    stop = rf(0.816, 0.972)
    turn = 0.079 * sin(j * 7 + 0.04) + 0.053

    def train(t, v):
        u = start + 0.081 * (v - 0.489) * (1 - 0.871 * t * t) + turn * t
        return (
            skirt(
                t * stop,
                u,
                0.007
                + 0.017 * cos(v * 13 + 4 * t)
                + 0.013 * sin(17 * t + j)
                + 0.023 * (j % 3),
            )
            + 0.079 * t**3 * (v - 0.5) * Z
        )

    def tw(t):
        return sw(t * stop, start + turn * t)

    grid(
        26, 13, lambda t, v: (train(t, v), tw(t), (v, t)), salt if j % 4 else wool, True
    )
    for v in [0, 0.901]:
        tube(lambda t: train(t, v), lambda t: 0.006 * (1 - 0.7 * t), tw, ice, 31, 5)
    for k in range(32):
        t = rf(0.047, 0.959)
        v = rf(0.03, 0.961)
        p = train(t, v)
        crystal(
            p,
            0.028 * (p - V((0, 0, p.z))).normalized() - Z * rf(0.019, 0.062),
            rf(0.008, 0.024),
            tw(t),
            ice if k % 5 else wool,
        )


# Dark central orphrey and chains draped from the waist.
def band(t, v):
    return skirt(t, 0.068 * (v - 0.5) + 0.033 * t, 0.097) - 0.191 * t * Z


grid(31, 13, lambda t, v: (band(t, v), sw(t, 0.019), (t, v)), brine, True)
for v in [0.02, 0.11, 0.903, 0.987]:
    tube(
        lambda t: band(t, v),
        0.0046,
        lambda t: sw(t, 0.019),
        gilt if v < 0.05 or v > 0.96 else brass,
        37,
        5,
    )
for j in range(2):
    chain(
        lambda t: band(t, 0.376 + 0.227 * j) + 0.018 * F, lambda t: sw(t, 0.019), 0.032
    )
for j in range(3):
    chain(
        lambda t: skirt(
            0.047 + j * 0.036 + 0.044 * sin(t * 12 + j), t, 0.047 + j * 0.018
        ),
        waist,
        0.033,
    )
for s in sides:
    p = skirt(0.079, 0.138 * s, 0.071)
    chain(
        lambda t: p.lerp(band(0.161, 0.56), t)
        + 0.081 * F * sin(pi * t)
        - 0.096 * sin(pi * t) * Z,
        waist,
    )
    ring(p, 0.047 * X, 0.057 * Z, 0.006, waist, gilt, 23)
# A deep, split mantle with a rounded train and projecting crystals.
for s in sides:

    def cape(t, v):
        ang = s * pi * (0.119 + v * 0.899 + 0.053 * sin(t * 6 + v * 4) * t)
        radius, z = profile(
            [
                (0.139, 1.931),
                (0.279, 1.858),
                (0.354, 1.723),
                (0.316, 1.409),
                (0.368, 1.099),
                (0.49, 0.714),
                (0.642, 0.401),
            ],
            t,
        )
        radius += (
            0.021 * sin(26 * v + 4 * t)
            + 0.017 * cos(36 * v - 7 * t)
            + 0.018 * cos(63 * v + 5 * t)
        )
        return V(
            (
                radius * sin(ang),
                0.032 + 0.182 * t - (radius * 0.904) * cos(ang),
                z
                + 0.09 * t * t * cos(ang)
                + 0.04 * t * sin(31 * v)
                + 0.093 * t**4 * sin(13 * v),
            )
        )

    def mw(t):
        return mix("Chest", f"Mantle.{s}", ease((t - 0.139) * 1.633))

    grid(39, 39, lambda t, v: (cape(t, v), mw(t), (t, v)), ash, s > 0)
    for j in range(10):
        k = rf(0.88, 1) if j % 4 else rf(0.61, 0.914)

        def rag(t, v):
            u = j * 0.102 + 0.141 * v * (1 - 0.828 * t * t)
            return cape(t * k, u) + 0.039 * V(
                (s * sin(u * pi), -cos(u * pi), 0.721 - 0.692 * t)
            )

        grid(
            29,
            8,
            lambda t, v: (rag(t, v), mw(t * k), (v, t)),
            wool if j % 3 else salt,
            s > 0,
        )
        tube(lambda t: rag(t, 0.14), 0.004, lambda t: mw(t * k), salt, 26, 4)
        for i in range(19):
            t = rf(0.061, 0.93)
            p = rag(t, rf(0.078, 0.873))
            crystal(p, V((0.019 * s, 0.01, -0.057)), 0.018, mw(t * k), ice)
    for i in range(171):
        u = rf(0.021, 0.933)
        t = rf(0.027, 0.359)
        p = cape(t, u)
        d = V((s * sin(u * pi), -cos(u * pi), 0.027 + 0.731 * cos(pi * t * 2)))
        crystal(
            p, d * rf(0.041, 0.097), rf(0.019, 0.049), mw(t), ice if i % 3 else salt
        )
    p = V((0.162 * s, -0.261, 1.734))
    ring(p, 0.048 * X, 0.054 * Z, 0.008, body, brass, 22)
    ring(p, 0.033 * X, 0.038 * Z, 0.003, body, gilt)
    crystal(p, 0.042 * F, 0.023, body, brine, 8)
    chain(lambda t: p - 0.104 * t * Z + 0.011 * t * s * X, body, 0.019)
# Long crossed lappets frame the central blue sash so its gold
# margins stay visible as the skirt lifts away from the boots.
for s in sides:
    for row in range(3):

        def fall(t, v):
            u = v - 0.5
            x = 0.107 + 0.062 * row + 0.104 * u * (1 - 0.582 * t)
            return V(
                (
                    s * (x + 0.096 * sin(t * 5 + row * 0.391) * t + 0.099 * t),
                    -0.231
                    - 0.176 * t
                    + 0.036 * row
                    + 0.019 * sin(12 * v + 4 * t)
                    + 0.011 * u,
                    1.125 - t * (0.878 - 0.091 * row) - 0.041 * u * t,
                )
            )

        def wt(t):
            return sw(t, s * 0.128)

        grid(
            24,
            14,
            lambda t, v: (fall(t, v), wt(t), (v, t)),
            salt if row != 1 else wool,
            s > 0,
        )
        for v in [0.03, 0.94]:
            tube(lambda t: fall(t, v), 0.004, wt, ice, 23, 4)
        for j in range(41):
            t = rf(0.014, 0.911)
            crystal(
                fall(t, rf(0.019, 0.973)),
                0.017 * F - rf(0.027, 0.071) * Z,
                rf(0.011, 0.021),
                wt(t),
                ice,
            )
    for j in range(2):
        chain(
            lambda t: path(
                [
                    V((s * 0.067, -0.166, 1.924)),
                    V((s * 0.089, -0.224, 1.828)),
                    V((s * 0.033, -0.222, 1.756 - 0.047 * j)),
                    V((0, -0.206, 1.723 - 0.048 * j)),
                ],
                t,
            ),
            body,
            0.019,
        )
    chain(
        lambda t: path(
            [
                V((s * 0.257, -0.124, 1.111)),
                V((s * 0.174, -0.271, 1.017)),
                V((0.034, -0.316, 0.981)),
            ],
            t,
        ),
        waist,
        0.021,
    )
ring(V((0.034, -0.322, 0.965)), 0.043 * X, 0.053 * Z, 0.006, waist, gilt)
crystal(V((0.034, -0.322, 0.965)), 0.035 * F, 0.019, waist, brine, 8)


# Hollow knitted hood. Stand the gemstone back from the rim and
# allow a shadow line between the two surfaces.
def cowl(t, v, d=0):
    a = tau * v
    rx, y, rz = profile(
        [
            (0.105, -0.173, 0.166),
            (0.128, -0.123, 0.196),
            (0.147, -0.031, 0.207),
            (0.154, 0.077, 0.213),
            (0.127, 0.143, 0.174),
            (0.083, 0.19, 0.131),
            (0.001, 0.211, 0.003),
        ],
        t,
    )
    fold = 0.006 * sin(11 * a + 4 * t) + 0.003 * cos(31 * a - 7 * t)
    return head + V(
        (
            (rx + fold + d) * sin(a),
            y - 0.032 * cos(a) * (1 - t) + d * t,
            (rz + fold + d) * cos(a) - 0.041 * (1 - cos(a)) * 0.611,
        )
    )


grid(33, 52, lambda t, v: (cowl(t, v), mask, (v, t)), salt)
grid(28, 47, lambda t, v: (cowl(t, v, -0.019 * (1 - t)), mask, (v, t)), pitch, True)
grid(4, 53, lambda t, v: (cowl(0, v, -0.019 * t), mask, (v, t)), wool)
for j in range(17):
    v = j / 17
    tube(lambda t: cowl(t * 0.914, v, 0.003), 0.0044, mask, wool, 21, 5)
    for i in range(11):
        t = rf(0.024, 0.847)
        p = cowl(t, v)
        crystal(
            p, (p - head).normalized() * rf(0.016, 0.041), rf(0.009, 0.023), mask, ice
        )
for s in sides:
    p = head + s * 0.119 * X - 0.061 * Y - 0.061 * Z
    arc(
        [
            p,
            p + 0.021 * s * X - 0.123 * Z,
            p - 0.101 * Y - 0.194 * Z,
            V((0.041 * s, -0.179, 1.791)),
        ],
        lambda t: 0.043 + 0.012 * sin(13 * t),
        body,
        wool,
        19,
        11,
    )
    for i in range(8):
        t = i / 8
        crystal(p - 0.051 * Y - 0.272 * t * Z, 0.039 * F - 0.022 * Z, 0.022, body, salt)


# Blue facets and a pinpoint of sunlight on the brow.
def gem(t, v):
    a = tau * v
    r = sin(t * pi) ** 0.713 * (0.842 + 0.269 * t)
    return head + V(
        (0.089 * r * sin(a), -0.117 - 0.086 * r * cos(a), -0.021 - 0.139 * cos(t * pi))
    )


tessellate(gem, mask, brine, 13, 18, 0.074)
for i in range(6):
    t = rf(0.563, 0.787)
    p = gem(t, rf(-0.121, 0.072))
    crystal(p, 0.012 * F, 0.009, mask, star if i % 3 else ghost)
tube(lambda t: cowl(0, t, -0.013) - 0.013 * Y, 0.005, mask, brass, 58)
for j in range(12):
    p = cowl(0, j / 12, -0.013) - 0.013 * Y
    bead(p, 0.009, mask, gilt)
# The possible futures are built from separate salt facets rather
# than a skin. Each has an independently animated pelvis and cord.
for i, p in enumerate(oracles):
    w = group(f"Ghost.{i}")
    leg = group(f"Vision.{i}")
    aim = 1 if i else -1

    def stick(a, b, n=4, size=0.014, g=w):
        for k in range(n):
            delta = V((rf(-0.007, 0.007), rf(-0.009, 0.009), rf(-0.006, 0.006)))
            direction = (b - a) / n
            crystal(
                p + a.lerp(b, (k + 0.346) / n) + delta,
                direction * rf(0.714, 1.317),
                size * rf(0.764, 1.209),
                g,
                ghost if k % 3 else star,
            )

    for j in range(9):
        t = j * tau / 9
        a = 0.199 * Z + 0.033 * X * cos(t) + 0.05 * Z * sin(t)
        crystal(p + a, 0.034 * (-X * sin(t) + Z * cos(t)), 0.012, w, ghost)
    stick(0.129 * Z, 0.01 * Z, 4, 0.024)
    for s in sides:
        hip = 0.041 * s * X
        shoulder = 0.087 * s * X + 0.118 * Z
        elbow = shoulder + 0.057 * s * X - 0.071 * Z + 0.051 * F
        hand = elbow + 0.039 * s * X - 0.092 * Z
        if i == 1:
            hand += 0.182 * Z + 0.013 * s * X
        if i == 2 and s > 0:
            elbow += 0.089 * Z
            hand += 0.176 * Z
        stick(0.129 * Z, shoulder, 3, 0.016)
        stick(shoulder, elbow, 3)
        stick(elbow, hand, 3)
        stick(hand, hand + 0.027 * s * X + 0.023 * F, 2, 0.009)
        stick(0.091 * Z + 0.058 * s * X, hip, 3, 0.017)
        knee = hip - 0.167 * Z + s * 0.034 * X - 0.033 * Y
        ankle = knee - 0.161 * Z + 0.047 * s * X + 0.037 * Y
        if (s == 1 and i == 1) or (s < 0 and i == 0):
            knee += 0.083 * Z + 0.072 * F
            ankle += 0.093 * Z + 0.139 * Y
        stick(hip, knee, 4, 0.019, leg)
        stick(knee, ankle, 4, 0.017, leg)
        stick(ankle, ankle + 0.063 * F, 2, 0.013, leg)
    start = V((0.228 * aim, -0.039, 1.823)) if i != 2 else head - 0.189 * Y - 0.146 * Z
    for j in range(3):

        def thread(t):
            return (
                start.lerp(p + 0.118 * Z, t)
                - (0.116 + 0.013 * j) * sin(t * pi) * Z
                + 0.009 * sin(t * 18 + j * 2) * X
            )

        tube(
            thread,
            0.0034,
            lambda t: mix("Chest" if i != 2 else "Head", f"Ghost.{i}", t),
            ghost if j == 0 else star,
            32,
            5,
        )
h.finish("Brine Oracle • Crystallize Choice")
counts = dict(Idle=142, Move=43, Attack=107, Hit=33, Victory=121, Yield=106)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 107, b / 107, c / 107, d / 107)

    step = float(name == "Move")
    inhale = cue(0, 18, 24, 37)
    calls = [cue(a - 18, a, a + 2, a + 24) for a in [34, 53, 72]]
    left, right, final = calls
    fall = cue(73, 88, 91, 106)
    hit = beat("Hit", 0, 0.179, 0.212, 0.668)
    back = beat("Hit", 0.221, 0.617, 0.654, 0.981)
    salute = beat("Victory", 0.037, 0.349, 0.69, 0.968)
    prayer = beat("Victory", 0.181, 0.49, 0.574, 0.911)
    kneel = beat("Yield", 0.054, 0.813)
    bow = beat("Yield", 0.273, 0.961)
    wind = sin(p)
    offset = V(
        (
            0.014 * wind
            + 0.042 * step * cos(p)
            - 0.033 * inhale
            - 0.074 * left
            + 0.078 * right
            + 0.021 * final
            - 0.081 * hit
            + 0.041 * kneel,
            -0.017 * wind
            - 0.083 * step
            + 0.094 * inhale
            - 0.071 * left
            - 0.064 * right
            - 0.183 * final
            + 0.132 * hit
            + 0.038 * bow,
            -0.027
            - 0.021 * wind
            - 0.054 * step
            - 0.018 * step * cos(p * 2)
            - 0.041 * inhale
            - 0.038 * left
            - 0.032 * right
            - 0.093 * final
            - 0.086 * hit
            - 0.168 * kneel
            - 0.022 * salute,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = b + step * (
            0.184 * F * cos(phase) + 0.101 * Z * max(0, sin(phase)) ** 2
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.326 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Skirt.{s}",
            Q(
                X,
                0.061 * wind
                + 0.131 * step
                - 0.171 * final
                + 0.157 * hit
                + 0.471 * kneel
                + 0.129 * s * step * cos(p),
            )
            @ Q(Y, -s * (0.033 + 0.127 * kneel + 0.069 * fall)),
            Z * (-0.839 * offset.z),
        )
    turn = Q(
        Z,
        0.061 * wind
        + 0.113 * step * cos(p)
        + 0.128 * inhale
        + 0.397 * left
        - 0.417 * right
        + 0.021 * final
        + 0.162 * salute
        - 0.296 * hit,
    ) @ Q(
        X,
        0.027 * wind
        + 0.126 * step
        - 0.096 * inhale
        + 0.134 * left
        + 0.108 * right
        + 0.214 * final
        - 0.217 * hit
        + 0.183 * back
        + 0.294 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Y, -0.034 + 0.058 * wind - 0.134 * inhale + 0.221 * hit - 0.081 * bow)
        @ Q(
            Z,
            0.04
            - 0.071 * wind
            - 0.764 * left
            + 0.815 * right
            - 0.231 * salute
            + 0.152 * hit,
        )
        @ Q(
            X,
            -0.041
            + 0.048 * sin(2 * p)
            - 0.263 * inhale
            + 0.174 * left
            - 0.103 * right
            + 0.187 * final
            + 0.196 * bow
            - 0.241 * prayer,
        ),
    )
    for s, (a, k, b) in arms.items():
        start = chest + turn @ (a - chest)
        key(
            f"Mantle.{s}",
            Q(
                Y,
                -s
                * (
                    0.071
                    + 0.048 * sin(2 * p)
                    + 0.138 * final
                    + 0.143 * hit
                    + 0.19 * salute
                    + 0.171 * bow
                ),
            )
            @ Q(X, 0.051 * wind + 0.107 * step + 0.177 * final),
            Z * (-offset.z * 0.891),
        )
        demand = left if s < 0 else right
        move = V(
            (
                s
                * (
                    0.016 * wind
                    - 0.132 * inhale
                    - 0.108 * final
                    + 0.111 * demand
                    - 0.104 * salute
                    - 0.144 * bow
                )
                + 0.097 * hit,
                -0.113 * s * step * cos(p)
                - 0.108 * inhale
                - 0.389 * final
                - 0.219 * demand
                - 0.177 * salute
                + 0.169 * hit
                - 0.063 * bow,
                0.027 * wind
                + 0.034 * step
                + 0.214 * inhale
                + (0.294 + 0.146 * s) * final
                + (0.381 + 0.155 * s) * demand
                + (0.397 + 0.179 * s) * salute
                + 0.063 * prayer
                + 0.113 * hit
                - 0.023 * kneel,
            )
        )
        orient = Q(
            Y, s * (0.082 * wind + 0.236 * inhale + 0.417 * salute - 0.179 * demand)
        ) @ Q(
            X,
            -0.129 * s * step * cos(p)
            - 0.149 * wind
            - 0.432 * inhale
            - 0.668 * s * final
            - 0.783 * s * demand
            - 0.892 * s * salute
            - 0.435 * hit
            - 0.231 * bow,
        )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.004
        )
        top, bottom, shift = solve(
            a, k, b, start, target, s * 0.612 * X + 0.511 * Y - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ shift)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", orient, target - b)
    for i, pivot in enumerate(oracles):
        u = p + i * 2.011
        stage = calls[i]
        aim = V(([-0.529, 0.529, 0][i], -1.762, 1.216))
        drift = V(
            (
                0.074 * sin(u) + 0.081 * salute,
                0.126 * cos(u) + 0.111 * step + 0.231 * inhale + 0.261 * hit,
                0.091 * sin(2 * u) + 0.116 * inhale + 0.317 * salute - 0.191 * kneel,
            )
        )
        key(
            f"Ghost.{i}",
            Q(X, 0.157 * sin(u) + 0.254 * step + 0.161 * hit - 0.366 * stage)
            @ Q(Z, 0.271 * cos(u) + 0.226 * stage + 0.764 * prayer),
            drift.lerp(aim - pivot - offset, stage),
        )
        key(
            f"Vision.{i}",
            Q(Y, 0.197 * cos(u) + 0.341 * hit + 0.228 * stage + 0.171 * bow)
            @ Q(X, 0.294 * sin(2 * u) - 0.381 * stage),
        )


bake(rig, tuple(counts.values()), pose)
