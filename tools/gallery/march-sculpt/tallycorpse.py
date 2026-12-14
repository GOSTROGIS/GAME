"""Tally Corpse • Fifth Mark. Blender 4.3 -- tally_corpse/model.glb."""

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
rng = random.Random(39627)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Tally Corpse", bpy.data.armatures.new("Graven March")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.023, 1.139))
chest = V((0, 0.035, 1.433))
head = V((-0.012, -0.039, 2.139))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.227 * Z, "Chest")
legs = {}
arms = {}
pulley = V((0.711, -0.067, 1.933))
joint("Block", pulley, pulley + 0.092 * Z, "Root")
joint("Wheel", pulley, pulley + 0.054 * X, "Block")
for s in sides:
    a = V((s * 0.121, 0.019, 1.123))
    k = V((s * 0.151, -0.132 + 0.112 * s, 0.606))
    b = V((s * 0.167, 0.197 * s, 0.131))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.231 * Y, f"Shin.{s}")
    a = V((-0.253, 0.015, 1.779)) if s < 0 else pulley - 0.334 * Z
    k = V((-0.373, -0.117, 1.423)) if s < 0 else V((0.718, -0.079, 1.329))
    b = V((-0.437, -0.283, 1.102)) if s < 0 else V((0.692, -0.153, 0.967))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest" if s < 0 else "Root")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b - 0.109 * Z, "Root")
    joint(f"Marker.{s}", b + 0.072 * F, b + 0.072 * F - 0.337 * Z, f"Hand.{s}")
for i in range(5):
    p = V((0, -0.119, 1.568 + i * 0.057))
    joint(f"Hash.{i}", p, p + 0.073 * X, "Chest")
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


h.front = salt = patina("Cracked ivory", (0.513, 0.477, 0.428), 0.713, 0, 0.521)
wool = patina("Old paper", (0.311, 0.264, 0.213), 0.868, 0, 0.418)
ash = patina("Blackened bolt", (0.129, 0.108, 0.078), 0.681, 0, 0.523)
pitch = patina("Clockwork", (0.021, 0.017, 0.013), 0.794)
brine = patina("Ink bottle", (0.028, 0.062, 0.091), 0.247, 0.417, 0.039)
star = patina("Starry facets", (0.158, 0.261, 0.337), 0.184, 0.421, 0.042, 0.048)
ghost = patina("Counting light", (0.84, 0.619, 0.327), 0.316, 0.173, 0.071, 0.451)
ice = patina("Glaze", (0.764, 0.713, 0.621), 0.332, 0.236, 0.128)
brass = patina("Worn brass", (0.296, 0.157, 0.042), 0.341, 0.723, 0.273)
gilt = patina("Fine rule", (0.492, 0.294, 0.118), 0.295, 0.703, 0.173)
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


# A ruled tablet has bevelled corners, dots at each corner and
# individually inlaid lines following the taper into the next joint.
def tablet(a, b, x, y, w, m, n=12, d=0.007, ruling=0):
    up = (b - a).normalized()

    def point(t, v):
        u, pad = profile(
            [
                (0, 0.822),
                (0.043, 0.981),
                (0.127, 1),
                (0.873, 1),
                (0.957, 0.981),
                (1, 0.822),
            ],
            v,
        )
        return a.lerp(b, t) + (1 - 2 * u) * x + pad * y

    # octagonal profile, four long faces and four corner bevels
    loop = [
        (-1, -0.8),
        (-0.8, -1),
        (0.8, -1),
        (1, -0.8),
        (1, 0.8),
        (0.8, 1),
        (-0.8, 1),
        (-1, 0.8),
        (-1, -0.8),
    ]

    def panel(i, t, v):
        ph, qh = loop[i]
        pt, qt = loop[i + 1]
        r = 1 - 0.014 * sin(t * pi)
        return a.lerp(b, t) + r * (
            (ph * (1 - v) + pt * v) * x + (qh * (1 - v) + qt * v) * y
        )

    for i in range(8):
        grid(
            n,
            3,
            lambda t, v: (panel(i, t, v), w, (v, t)),
            m if i % 2 else brass,
            x.cross(y).dot(up) < 0,
        )
        if i % 2:
            tube(lambda t: panel(i, t, 0.042), d * 0.413, w, pitch, 9, 4)
            for j in [0, 1]:
                for k in [0, 1]:
                    bead(panel(i, 0.063 + 0.874 * j, 0.121 + 0.758 * k), d, w, gilt)
        if i in (1, 5) and ruling:
            for j in range(ruling):
                t = (j + 1) / (ruling + 1)
                arc([panel(i, t, 0), panel(i, t, 1)], 0.0018, w, ash, 4, 4)
    for t in [0, 1]:
        grid(
            5,
            6,
            lambda u, v: (
                a.lerp(b, t) + 0.89 * (2 * u - 1) * x + 0.89 * (2 * v - 1) * y,
                w,
                (v, u),
            ),
            ash,
            bool(t),
        )


def axle(p, d, r, w, spokes=6):
    d = d.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    post(p - d * r * 0.33, p + d * r * 0.33, r, w, ash, 19)
    for s in sides:
        q = p + d * (s * 0.376 * r)
        ring(q, 0.884 * r * x, 0.884 * r * y, 0.082 * r, w, brass, 19, 5)
        post(q, q + s * d * 0.14 * r, 0.342 * r, w, gilt, 11, 0.212 * r)
        for j in range(spokes):
            a = j * tau / spokes
            bead(q + 0.712 * r * (x * cos(a) + y * sin(a)), r * 0.067, w, gilt)


def ampoule(a, b, r, w):
    d = b - a
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)

    def surface(t, v):
        rho = (
            r
            * profile(
                [
                    (0.29,),
                    (0.364,),
                    (0.849,),
                    (1,),
                    (0.97,),
                    (0.764,),
                    (0.326,),
                    (0.314,),
                ],
                t,
            )[0]
        )
        return a + d * t + rho * (x * cos(v * tau) + y * sin(v * tau))

    tessellate(surface, w, brine, 9, 11, 0.029)
    for t in [0, 0.841]:
        post(a + d * t, a + d * (t + 0.159), r * 0.673, w, brass, 11)
        ring(a + d * t, x * r * 0.656, y * r * 0.656, r * 0.071, w, gilt, 11)


def strut(a, b, r, q, w, face=True):
    z = (b - a).normalized()
    side = z.cross(Y).normalized()
    deep = z.cross(side)
    post(a, b, r * 0.827, w, pitch, 10, q * 0.816)
    for j in range(6):
        u = tau * j / 6
        normal = side * cos(u) + deep * sin(u)
        lateral = side * sin(u) - deep * cos(u)
        c = a + normal * r * 0.816
        d = b + normal * q * 0.816
        tablet(
            c,
            d,
            lateral * r * 0.411,
            normal * 0.009,
            w,
            salt if face else wool,
            7,
            0.0045,
            1,
        )
    for t in [0.014, 0.943]:
        width = r * (1 - t) + q * t
        post(a.lerp(b, t), a.lerp(b, t + 0.047), width * 1.063, w, brass, 12)
        ring(a.lerp(b, t), side * width, deep * width, 0.006, w, gilt, 15)


for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    strut(a.lerp(k, 0.094), a.lerp(k, 0.907), 0.082, 0.067, thigh)
    strut(k.lerp(b, 0.094), k.lerp(b, 0.797), 0.068, 0.059, shin)
    ampoule(k.lerp(b, 0.781), b, 0.052, shin)
    for p, r, w in [(a, 0.104, thigh), (k, 0.082, shin), (b, 0.067, foot)]:
        post(p - 0.087 * X, p + 0.087 * X, 0.677 * r, w, pitch, 14)
        axle(p + 0.076 * s * X, s * X, r, w)
    forward = V((s * 0.264, -0.965, 0))
    side = V((0.965, s * 0.264, 0))
    p = b + 0.073 * forward
    tablet(p - 0.1278 * Z, p - 0.069 * Z, 0.092 * side, 0.172 * forward, foot, pitch, 6)
    tablet(p - 0.069 * Z, p - 0.028 * Z, 0.081 * side, 0.169 * forward, foot, ash, 6)
    for i in range(4):
        q = p + 0.076 * i * forward - 0.117 * forward
        tablet(
            q - 0.041 * Z,
            q + (0.013 - i * 0.007) * Z,
            0.087 * side,
            0.033 * forward,
            foot,
            ash,
            5,
            0.006,
        )
    post(b - 0.116 * Z, b + 0.018 * Z, 0.057, foot, brass, 11)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    if s < 0:
        strut(a.lerp(k, 0.084), a.lerp(k, 0.937), 0.071, 0.048, upper)
    else:
        ampoule(a.lerp(k, 0.01), a.lerp(k, 0.889), 0.048, upper)
        for j in sides:
            post(a + j * 0.049 * X, k + j * 0.049 * X, 0.009, upper, brass, 8)
    axle(a + 0.036 * s * X, s * X, 0.068, upper)
    axle(k + 0.046 * s * X, s * X, 0.062, lower)
    strut(k.lerp(b, 0.116), k.lerp(b, 0.918), 0.061, 0.039, lower)
    w = group(f"Hand.{s}")
    tablet(b - 0.091 * Z, b + 0.033 * Z, 0.049 * X, 0.032 * Y, w, wool, 6, 0.006, 4)
    for i in range(4):
        p = b + (i * 0.023 - 0.036) * X - 0.076 * Z
        a = p - 0.017 * Z + 0.058 * F
        q = a + 0.042 * F + 0.009 * Z
        c = q + 0.043 * Z - 0.006 * F
        for d, e in [(p, a), (a, q), (q, c)]:
            post(d, e, 0.011, w, brass, 7, 0.009)
            bead(d, 0.013, w, pitch)
        bead(c, 0.009, w, gilt)
    arc(
        [
            b - 0.036 * s * X,
            b - 0.062 * s * X + 0.043 * F - 0.011 * Z,
            b - 0.019 * s * X + 0.071 * F - 0.031 * Z,
        ],
        0.014,
        w,
        brass,
        11,
        6,
    )
    w = group(f"Marker.{s}")
    p = b + 0.072 * F
    post(p + 0.016 * Z, p - 0.146 * Z, 0.018, w, brass, 11, 0.022)
    for j in [0.009, -0.103, -0.141]:
        ring(p + j * Z, 0.026 * X, 0.026 * Y, 0.006, w, gilt, 14)
    post(
        p - 0.139 * Z,
        p - (0.571 if s < 0 else 0.361) * Z,
        0.022,
        w,
        salt if s < 0 else ash,
        10,
        0.001,
    )
# Hinged waist case, rear date plate and glass sternum.
tablet(root - 0.074 * Z, root + 0.097 * Z, 0.164 * X, 0.115 * Y, waist, pitch, 9)
tablet(
    root - 0.041 * Z + 0.131 * F,
    root + 0.064 * Z + 0.131 * F,
    0.127 * X,
    0.023 * Y,
    waist,
    ash,
    6,
)
axle(root + 0.163 * F, F, 0.031, waist)
tablet(
    root + 0.091 * Z, chest + 0.006 * Z, 0.116 * X, 0.097 * Y, waist, ash, 9, 0.008, 7
)
for s in sides:
    strut(
        root + 0.126 * s * X + 0.076 * Z,
        chest + 0.127 * s * X,
        0.037,
        0.046,
        waist,
        False,
    )
    arc(
        [
            root + 0.179 * s * X + 0.084 * Z,
            root + 0.161 * s * X + 0.241 * Z,
            chest + 0.201 * s * X + 0.162 * Z,
        ],
        0.009,
        waist,
        brass,
    )
post(chest - 0.031 * Z, chest + 0.114 * Z, 0.102, body, pitch)
ampoule(chest + 0.096 * Z, chest + 0.441 * Z, 0.076, body)
for t in [0.094, 0.288, 0.421]:
    post(chest + (t - 0.011) * Z, chest + (t + 0.011) * Z, 0.109, body, brass, 17)
for s in sides:
    for j in range(3):
        u = (0.071 + 0.083 * j) * s
        a = chest + u * X - 0.072 * Y + 0.066 * Z
        b = chest + u * X * 1.211 - 0.091 * Y + Z * (0.414 + 0.011 * j)
        if j == 0:
            a += 0.022 * s * X
            b += 0.013 * s * X
        tablet(a, b, 0.041 * X + 0.008 * s * Y, 0.052 * Y, body, salt, 11, 0.005, 9)
        tablet(
            a + 0.153 * Y,
            b + 0.174 * Y,
            0.041 * X - 0.008 * s * Y,
            0.041 * Y,
            body,
            wool,
            9,
            0.005,
            6,
        )
    p = chest + 0.287 * s * X + 0.36 * Z
    axle(p, s * X, 0.093, body)
    post(p, p - 0.143 * s * X, 0.053, body, pitch, 15)
    p = chest + 0.095 * s * X + 0.431 * Z
    arc(
        [p, p + 0.089 * Y - 0.033 * Z, p + 0.077 * Y - 0.317 * Z],
        0.014,
        body,
        brass,
        13,
    )
    for j in range(4):
        q = chest + 0.064 * s * X + 0.135 * Y + (0.144 + 0.058 * j) * Z
        arc([q, q + 0.153 * s * X], 0.004, body, gilt, 7)
# Slots for the four uncounted dead. Each inlay emerges separately,
# followed by the single long diagonal that closes the group.
for i in range(5):
    w = group(f"Hash.{i}")
    z = 1.568 + 0.057 * i
    p = V((0, -0.119, z))
    if i < 4:
        for s in sides:
            q = p + 0.047 * s * X
            r = p + 0.271 * s * X
            post(q + 0.009 * Y, r + 0.009 * Y, 0.006, body, pitch, 8)
            post(q, r, 0.0047, w, ghost, 8)
    else:
        post(
            p - 0.14 * X + 0.011 * Y,
            p + 0.119 * X + 0.011 * Y - 0.258 * Z,
            0.009,
            body,
            pitch,
            8,
        )
        post(p - 0.14 * X, p + 0.119 * X - 0.258 * Z, 0.006, w, ghost, 9)
# Articulated neck and the four-sided ledger head. Fine ruler marks
# wrap round to the reverse. Gilded bosses pivot at the temples.
post(chest + 0.382 * Z, head - 0.086 * Z, 0.051, body, brass, 17)
for j in range(5):
    ring(chest + Z * (0.414 + 0.027 * j), 0.056 * X, 0.056 * Y, 0.008, body, pitch, 18)
tablet(head - 0.126 * Z, head + 0.139 * Z, 0.09 * X, 0.087 * Y, mask, pitch, 14)
for s in sides:
    p = head + s * 0.094 * X
    tablet(p - 0.096 * Z, p + 0.116 * Z, 0.017 * X, 0.069 * Y, mask, ash, 7, 0.006)
    axle(p + 0.014 * s * X, s * X, 0.054, mask)
    tablet(
        head + 0.042 * s * X + 0.099 * F - 0.123 * Z,
        head + 0.031 * s * X + 0.082 * F + 0.131 * Z,
        0.04 * X,
        0.011 * Y,
        mask,
        salt,
        9,
        0.004,
        9,
    )
    tablet(
        head + 0.031 * s * X + 0.092 * Y - 0.108 * Z,
        head + 0.028 * s * X + 0.091 * Y + 0.116 * Z,
        0.026 * X,
        0.012 * Y,
        mask,
        wool,
        8,
        0.004,
        9,
    )
    for i in range(6):
        p = head + s * 0.068 * X + 0.111 * F + (0.115 - 0.042 * i) * Z
        bead(p, 0.0047, mask, brass)
for i in range(4):
    p = head + (0.124 + 0.023 * i) * Z
    post(
        p,
        p + 0.026 * Z,
        0.082 - 0.017 * i,
        mask,
        brass if i % 2 else ash,
        12,
        0.063 - 0.014 * i,
    )
    ring(p, (0.082 - 0.017 * i) * X, (0.082 - 0.017 * i) * Y, 0.004, mask, gilt, 18)
post(head + 0.213 * Z, head + 0.244 * Z, 0.02, mask, gilt, 11, 0.004)
# No bridge across the empty shoulder. Two very fine spans run
# from the head and shoulder to an exposed pulley. The hanging arm
# has two diverging cords on each side of the bottle.
w = group("Wheel")
axle(pulley, X, 0.067, w, 8)
ring(pulley, 0.062 * Y, 0.062 * Z, 0.006, w, brass, 27)
p = arms[1][0]
for s in sides:
    a = pulley + 0.036 * s * X
    arc(
        [a, a + 0.011 * s * X - 0.087 * Z, pulley - 0.123 * Z],
        0.006,
        group("Block"),
        gilt,
        9,
    )
    for i in sides:
        q = p + 0.051 * s * X + 0.028 * i * Y
        tube(
            lambda t: (pulley - 0.112 * Z).lerp(q, t),
            0.0029,
            lambda t: mix("Block", "Arm.1", t),
            brass,
            8,
            5,
        )
        bead(q, 0.009, group("Arm.1"), gilt)
for a, b, parent in [
    (head + 0.109 * X - 0.018 * Z, pulley + 0.062 * Z, "Head"),
    (chest + 0.341 * X + 0.36 * Z, pulley - 0.058 * Z, "Chest"),
]:
    tube(lambda t: a.lerp(b, t), 0.0033, lambda t: mix(parent, "Block", t), gilt, 17, 5)
    for end, g in [(a, parent), (b, "Block")]:
        bead(end, 0.011, group(g), brass)
        ring(end, 0.011 * X, 0.012 * Z, 0.002, group(g), gilt, 9, 4)
h.finish("Tally Corpse • Fifth Mark")
counts = dict(Idle=125, Move=68, Attack=109, Hit=32, Victory=117, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 109, b / 109, c / 109, d / 109)

    step = float(name == "Move")
    tally = cue(0, 14, 52, 69)
    knocks = [cue(i - 6, i, i + 1, i + 6) for i in [17, 28, 39, 50]]
    scratch = sum(knocks)
    turnpage = cue(48, 61, 64, 76)
    write = cue(61, 76, 78, 101)
    lost = cue(78, 89, 91, 108)
    hit = beat("Hit", 0, 0.186, 0.221, 0.672)
    back = beat("Hit", 0.221, 0.59, 0.616, 0.976)
    salute = beat("Victory", 0.021, 0.296, 0.641, 0.89)
    check = beat("Victory", 0.211, 0.472, 0.576, 0.92)
    kneel = beat("Yield", 0.067, 0.834)
    bow = beat("Yield", 0.204, 0.938)
    wind = sin(p)
    # Four short beats then a single long displacement and recovery.
    phase = 6 * p
    pace = sin(3 * p)
    stride = beat("Move", 0.47, 0.658, 0.829, 1)
    offset = V(
        (
            0.016 * wind
            + 0.049 * step * cos(3 * p)
            - 0.045 * tally
            + 0.029 * scratch
            + 0.119 * turnpage
            - 0.123 * write
            + 0.036 * lost
            - 0.071 * hit
            + 0.033 * kneel,
            -0.024 * wind
            - 0.104 * step
            - 0.129 * stride
            - 0.091 * tally
            + 0.052 * turnpage
            - 0.369 * write
            + 0.166 * hit
            + 0.037 * bow,
            -0.019
            - 0.016 * wind
            - 0.071 * step
            - 0.029 * step * cos(phase)
            - 0.046 * tally
            - 0.027 * scratch
            - 0.09 * turnpage
            - 0.13 * write
            - 0.077 * hit
            - 0.192 * kneel
            - 0.023 * salute,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        u = 3 * p + pi * (s < 0)
        target = (
            b
            + (
                (0.113 + 0.156 * stride) * cos(u) * F
                + (0.062 + 0.099 * stride) * max(0, sin(u)) ** 2 * Z
            )
            * step
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.366 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.061 * wind
        + 0.156 * step * cos(3 * p)
        - 0.178 * tally
        + 0.076 * scratch
        + 0.447 * turnpage
        - 0.511 * write
        + 0.203 * salute
        - 0.371 * hit,
    ) @ Q(
        X,
        0.037 * wind
        + 0.119 * step
        + 0.152 * tally
        - 0.077 * turnpage
        + 0.271 * write
        - 0.276 * hit
        + 0.117 * back
        + 0.297 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Y, -0.017 + 0.084 * wind + 0.142 * hit - 0.071 * bow)
        @ Q(
            Z,
            0.043
            - 0.071 * wind
            - 0.212 * tally
            + 0.421 * write
            - 0.411 * salute
            + 0.157 * hit,
        )
        @ Q(
            X,
            -0.031
            + 0.052 * sin(2 * p)
            + 0.283 * tally
            + 0.101 * scratch
            - 0.276 * write
            + 0.257 * bow
            - 0.273 * check,
        ),
    )
    for i, f in enumerate([17, 28, 39, 50, 76]):
        expose = cue(f - 3, f, 81 + i * 3, 106)
        key(
            f"Hash.{i}",
            Q(),
            F
            * (
                0.046 * expose
                + 0.053 * salute
                + 0.019 * hit
                + 0.012 * step
                + 0.009 * bow
                + 0.003 * wind
                - 0.008
            ),
        )
    deploy = V(
        (
            0.064 * wind
            + 0.089 * step * pace
            + 0.082 * scratch
            + 0.18 * turnpage
            - 0.48 * write
            + 0.231 * hit
            - 0.179 * salute
            - 0.11 * bow,
            0.109 * wind
            + 0.169 * step * cos(3 * p)
            - 0.161 * tally
            + 0.019 * turnpage
            - 0.771 * write
            + 0.121 * hit
            - 0.398 * salute
            + 0.039 * bow,
            0.043 * wind
            + 0.119 * stride
            + 0.053 * scratch
            + 0.181 * turnpage
            + 0.126 * write
            - 0.157 * hit
            + 0.287 * salute
            - 0.126 * bow,
        )
    )
    key(
        "Block",
        Q(Z, 0.217 * wind + 0.353 * write + 0.421 * hit + 0.46 * salute),
        deploy,
    )
    key("Wheel", Q(X, p + 0.179 * sin(2 * p) + 0.996 * step * pace + 1.611 * write))
    for s, (a, k, b) in arms.items():
        if s < 0:
            start = chest + turn @ (a - chest)
            delta = V(
                (
                    0.021 * wind
                    + 0.151 * tally
                    + 0.061 * scratch
                    - 0.151 * turnpage
                    + 0.391 * write
                    + 0.221 * salute
                    + 0.171 * bow,
                    0.026 * wind
                    - 0.156 * step * pace
                    - 0.184 * tally
                    + 0.031 * scratch
                    - 0.111 * turnpage
                    - 0.512 * write
                    + 0.131 * hit
                    - 0.287 * salute,
                    0.019 * wind
                    + 0.031 * step
                    + 0.097 * tally
                    + 0.061 * scratch
                    + 0.268 * turnpage
                    + 0.442 * write
                    + 0.79 * salute
                    + 0.117 * hit
                    - 0.037 * bow,
                )
            )
            orient = Q(
                X, -0.086 * wind - 0.273 * step * pace - 0.069 * hit - 0.288 * bow
            )
            count = sum(j * strength for j, strength in enumerate(knocks))
            goal = V((-0.089, -0.119, 1.568 + 0.057 * count))
            aim = chest + turn @ (goal - chest) - (b + delta)
            inward = (-Z).rotation_difference(aim.normalized())
            orient = orient.slerp(inward, tally)
            orient = orient.slerp(Q(X, -1.521), write)
            orient = orient.slerp(Q(X, -2.974), salute)
        else:
            start = (
                a
                + deploy
                + V((0.046 * sin(2 * p), 0.062 * wind + 0.071 * step, 0.017 * cos(p)))
            )
            delta = deploy + V(
                (
                    0.077 * sin(p * 2) - 0.151 * write,
                    0.131 * cos(p) - 0.337 * write,
                    0.041 * wind + 0.297 * write + 0.175 * salute,
                )
            )
            orient = Q(
                X,
                0.141 * wind
                + 0.337 * step * pace
                - 1.633 * write
                + 0.367 * hit
                - 1.229 * salute
                + 0.143 * bow,
            ) @ Q(Y, 0.133 * sin(2 * p) + 0.173 * scratch + 0.432 * turnpage)
        target = b + delta
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (b - k).length + 0.003
        )
        top, bottom, shift = solve(
            a, k, b, start, target, s * 0.654 * X + 0.517 * Y - Z
        )
        if s < 0:
            key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ shift)
        else:
            key(f"Arm.{s}", top, start - a + shift)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", orient, target - b)
        key(f"Marker.{s}")


bake(rig, tuple(counts.values()), pose)
