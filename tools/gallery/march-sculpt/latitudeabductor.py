"""Latitude Abductor • Parallel Seizure. Blender 4.3 -- latitude_abductor/model.glb."""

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
rng = random.Random(28151)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Latitude Abductor", bpy.data.armatures.new("Salt Waste Frontier")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.021, 0.751))
chest = V((0, 0.039, 1.334))
collar = V((0, 0.027, 1.733))
head = V((0.002, -0.049, 2.136))
mirror = V((0.067, -0.449, 1.293))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.151 * Z
joint("Pleats", root, root + 0.187 * Z, "Root")
joint("Chest", chest, chest + 0.153 * Z, "Root")
joint("Cape", collar, collar + 0.146 * Z, "Root")
joint("Head", head, head + 0.207 * Z, "Root")
joint("Mirror", mirror, mirror + 0.171 * Z, "Chest")
arms = {}
legs = {}
for s in sides:
    a = V((0.283 * s, 0.092 * s, 0.432))
    b = V((0.303 * s, 0.108 * s, 0.127))
    legs[s] = (a, b)
    joint(f"Shin.{s}", a, b, "Root")
    joint(f"Foot.{s}", b, b - 0.162 * Y, f"Shin.{s}")
    a = V((0.298 * s, 0.023, 1.466))
    k = V((0.327 * s, -0.157, 1.258))
    b = mirror + 0.148 * s * X - 0.079 * Z + 0.076 * Y
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.084 * F, "Mirror")
    joint(f"Spray.{s}", head + 0.134 * s * X, head + 0.774 * s * X, "Head")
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


h.front = salt = patina("Settled salt", (0.513, 0.477, 0.428), 0.713, 0, 0.521)
wool = patina("Grainy wool", (0.311, 0.264, 0.213), 0.868, 0, 0.418)
ash = patina("Leached leather", (0.129, 0.108, 0.078), 0.681, 0, 0.523)
pitch = patina("Inside the cowl", (0.021, 0.017, 0.013), 0.794)
brine = patina("Survey glass", (0.028, 0.062, 0.091), 0.247, 0.417, 0.039)
star = patina("Starry facets", (0.158, 0.261, 0.337), 0.184, 0.421, 0.042, 0.048)
ghost = patina("Latitude line", (0.469, 0.539, 0.594), 0.316, 0.173, 0.107, 0.218)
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


cape = group("Cape")
robe = group("Pleats")
glass = group("Mirror")


# All six sections are closed on both cut planes. The disks have
# inset concentric rules, a dark inner finish and a lip of white stone.
def section(center, rows, w, cloth, flutes=18):
    def wall(t, v, d=0):
        z, x, y = profile(rows, t)
        angle = tau * v
        fold = (0.009 + 0.012 * sin(t * pi)) * cos(
            flutes * angle + 0.473 * sin(6 * t)
        ) + 0.004 * sin(3 * flutes * angle)
        return center + V(
            ((x + fold + d) * sin(angle), -(y + fold + d) * cos(angle), z)
        )

    grid(17, flutes * 5, lambda t, v: (wall(t, v), w, (v, t)), cloth)
    for t in [0, 1]:
        z = rows[t * -1][0]
        core = center + z * Z

        def disk(r, v):
            return core.lerp(wall(t, v), r)

        grid(4, flutes * 5, lambda r, v: (disk(r, v), w, (r, v)), pitch, t == 1)
        for i, r in enumerate([0.163, 0.421, 0.673, 0.913, 0.991]):
            tube(
                lambda v: disk(r, v),
                0.0022 if i < 4 else 0.005,
                w,
                brass if i in [0, 3] else ash,
                flutes * 4,
                4,
            )
        for j in range(16):
            a = j / 16
            arc([disk(0.792, a), disk(0.936, a)], 0.0014, w, gilt, 4, 4)
    return wall


for s in sides:
    a, b = legs[s]
    w = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    u = V((s * 0.416, -0.909, 0))
    x = V((0.909, s * 0.416, 0))
    oval(b + 0.096 * u - 0.054 * Z, 0.098 * x, 0.203 * u, 0.072 * Z, wool, foot, 26, 12)
    oval(
        b + 0.083 * u - 0.1087 * Z, 0.105 * x, 0.208 * u, 0.0181 * Z, ash, foot, 24, 11
    )
    oval(b + 0.226 * u - 0.076 * Z, 0.091 * x, 0.108 * u, 0.049 * Z, wool, foot, 18, 11)
    for i in range(7):
        p = b + u * (0.024 + i * 0.042) - Z * (0.029 + i * 0.007)
        ring(p, x * (0.097 - 0.003 * i), Z * (0.063 - 0.004 * i), 0.005, foot, ash, 18)
        bead(p + 0.013 * s * x + Z * (0.065 - 0.004 * i), 0.007, foot, brass)
    top = section(
        a,
        [
            (-0.321, 0.083, 0.081),
            (-0.216, 0.087, 0.098),
            (-0.146, 0.118, 0.124),
            (-0.033, 0.127, 0.14),
            (0.006, 0.139, 0.144),
        ],
        w,
        wool,
        12,
    )
    for i in range(5):
        tube(lambda t: top(0.07 + i * 0.139 + 0.164 * t, t, 0.004), 0.006, w, ash, 26)
    for j in range(17):
        p = top(0.804, j / 17)
        crystal(p, 0.287 * (p - a) - 0.064 * Z, 0.026, w, ice)
    p = a + s * 0.061 * X
    post(p, p + 0.821 * s * X, 0.011, w, ghost, 11, 0.006)
    crystal(p + 0.796 * s * X, 0.079 * s * X, 0.022, w, ice)
# Pleats describe complete turns of the skirt. The individual tabs
# have a bias, a bronze seam and several crystalline chipped corners.
skirt = section(
    root,
    [
        (-0.206, 0.456, 0.381),
        (-0.113, 0.434, 0.344),
        (0.044, 0.392, 0.317),
        (0.153, 0.347, 0.289),
        (0.178, 0.373, 0.303),
    ],
    robe,
    ash,
    26,
)
for i in range(29):
    angle = i / 29

    def tab(t, v):
        a = angle + 0.036 * (v - 0.5) + 0.017 * t
        return (
            skirt(0.949 - 0.867 * t, a, 0.032 + 0.024 * sin(v * pi) + 0.027 * t * t)
            + 0.027 * t * t * sin(v * pi * 2) * Z
        )

    grid(15, 7, lambda t, v: (tab(t, v), robe, (v, t)), salt if i % 6 else wool, True)
    for v in [0.038, 0.949]:
        tube(lambda t: tab(t, v), 0.0037, robe, ice, 15, 4)
    for j in range(7):
        t = rf(0.119, 0.954)
        p = tab(t, rf(0.028, 0.979))
        d = p - root
        crystal(p, V((0.08 * d.x, 0.08 * d.y, -0.048)), 0.014, robe, ice)
    p = tab(0, 0.5)
    crystal(p, -0.043 * Z, 0.021, robe, brass)
tube(lambda t: skirt(0.946, t, 0.021), 0.011, robe, brass, 84)
# Capped torso, marble sleeves and separated shell fingers.
trunk = section(
    chest,
    [
        (-0.223, 0.324, 0.256),
        (-0.147, 0.291, 0.193),
        (0.033, 0.24, 0.183),
        (0.128, 0.27, 0.21),
        (0.164, 0.297, 0.222),
    ],
    body,
    wool,
    21,
)
for j in range(17):
    tube(lambda t: trunk(t, j / 17 + 0.136 * t, 0.004), 0.006, body, salt, 17, 5)
for j in range(3):
    tube(
        lambda t: trunk(0.366 + 0.104 * j + 0.021 * sin(t * 12), t, 0.024),
        0.014,
        body,
        ash,
        62,
        7,
    )
for s in sides:
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    hose(a, k, 0.089, 0.077, upper, 4)
    oval(k, 0.082 * X, 0.077 * Y, 0.079 * Z, wool, lower)
    hose(k, b, 0.076, 0.053, lower, 5)
    hand = group(f"Hand.{s}")
    p = b + 0.066 * F - 0.021 * s * X
    oval(p, 0.061 * X, 0.079 * Y, 0.049 * Z, wool, hand, 17, 13)
    for i in range(4):
        q = p + 0.038 * F + 0.024 * s * X + (0.031 - 0.023 * i) * Z
        pts = [
            q,
            q + 0.047 * F - 0.016 * s * X,
            q + 0.063 * F - 0.064 * s * X,
            q + 0.049 * F - 0.094 * s * X,
        ]
        for j, (u, v) in enumerate(zip(pts, pts[1:])):
            post(u, v, 0.014 - 0.001 * j, hand, wool, 7, 0.01)
            bead(u, 0.014 - 0.001 * j, hand, ash)
        bead(pts[-1], 0.011, hand, ice)
    arc(
        [
            b,
            b - 0.056 * s * X + 0.041 * F,
            b - 0.084 * s * X + 0.113 * F + 0.052 * Z,
            b - 0.053 * s * X + 0.133 * F + 0.071 * Z,
        ],
        lambda t: 0.022 - 0.009 * t,
        hand,
        ash,
        13,
        8,
    )
# A separate shoulder shelf. The scales overlap front and rear in
# four hipped tiers down to a crisp equator.
mantle = section(
    collar,
    [
        (-0.124, 0.611, 0.327),
        (-0.098, 0.509, 0.303),
        (-0.043, 0.431, 0.287),
        (0.063, 0.345, 0.279),
        (0.113, 0.215, 0.194),
        (0.138, 0.172, 0.149),
    ],
    cape,
    wool,
    24,
)
for row in range(4):
    count = 26 + 4 * row
    for i in range(count):
        t = 0.785 - row * 0.164 + rf(-0.03, 0.031)
        u = (i + 0.5 * (row % 2)) / count
        p = mantle(t, u, 0.023)
        d = V((sin(u * tau), -cos(u * tau), 0))
        q = p + d * rf(0.049, 0.108) - Z * rf(0.027, 0.047)
        crystal(p, q - p, rf(0.019, 0.038), cape, ice if i % 4 else salt, 6)
        bead(p, 0.006, cape, wool)
for j in range(3):
    tube(
        lambda v: mantle(0.879 - j * 0.088 + 0.031 * cos(v * tau), v, 0.016),
        0.017,
        cape,
        salt,
        47,
        7,
    )
    for s in sides:
        a = mantle(0.729, 0.161 * s, 0.098)
        b = mantle(0.327 - 0.073 * j, 0.021 * s, 0.091)
        chain(
            lambda t: a.lerp(b, t) + 0.039 * sin(pi * t) * F - 0.036 * Z * sin(t * pi),
            cape,
            0.021,
        )
        if j == 0:
            p = mantle(0.551, 0.109 * s, 0.093)
            ring(p, 0.033 * X, 0.038 * Z, 0.005, cape, brass, 15)
            bead(p, 0.014, cape, gilt)
            chain(lambda t: p - 0.078 * t * Z, cape, 0.014)


# The two mirrors echo each other, faceted inside heavy bronze
# settings. The lower glass bears the chain of the royal survey.
def jewel(p, x, y, z, w, n):
    def surface(t, v):
        a = tau * v
        r = sin(t * pi) ** 0.871 * (0.934 + 0.112 * t)
        return p + V((x * r * sin(a), -y * r * cos(a), -z * cos(t * pi)))

    tessellate(surface, w, brine, n, n + 5, 0.096)
    for k in range(9):
        point = surface(rf(0.591, 0.828), rf(-0.131, 0.038))
        crystal(point, 0.011 * F, 0.008, w, star if k % 5 else ghost)
    for i in range(4):
        d = 0.011 * i
        ring(
            p,
            (x + d) * X,
            (z + d) * Z,
            0.007 if i % 2 else 0.011,
            w,
            brass if i % 2 else gilt,
            44,
        )
    for j in range(24):
        a = j * tau / 24
        q = p + (x + 0.022) * X * cos(a) + (z + 0.022) * Z * sin(a)
        bead(q + 0.009 * F, 0.006, w, gilt)
        if j % 6 == 0:
            crystal(q, 0.046 * (q - p).normalized(), 0.017, w, brass)


jewel(mirror, 0.132, 0.062, 0.177, glass, 17)
for s in sides:
    a = mirror + 0.152 * s * X + 0.069 * Z
    b = mirror + 0.068 * F - 0.021 * Z
    for j in range(2):
        chain(
            lambda t: a.lerp(b, t)
            + 0.031 * sin(pi * t) * F
            - 0.039 * j * sin(pi * t) * Z,
            glass,
            0.013,
        )
    chain(
        lambda t: mirror + 0.114 * s * X - 0.11 * Z + 0.053 * F + t * 0.149 * Z,
        glass,
        0.017,
    )
p = mirror + 0.072 * F - 0.021 * Z
oval(p, 0.026 * X, 0.016 * Y, 0.042 * Z, brass, glass)
bead(p + 0.016 * F, 0.008, glass, pitch)
# Rounded hood with a dark underside, embroidered ribs and a
# flared collar. No open seam on the back of the head.
hood = section(
    head,
    [
        (-0.186, 0.193, 0.193),
        (-0.153, 0.173, 0.167),
        (-0.096, 0.164, 0.162),
        (0.068, 0.153, 0.156),
        (0.146, 0.104, 0.119),
        (0.183, 0.024, 0.03),
    ],
    mask,
    wool,
    15,
)
for j in range(19):
    u = j / 19
    tube(lambda t: hood(t, u, 0.011), 0.004, mask, salt, 18)
    for k in range(8):
        t = rf(0.196, 0.846)
        p = hood(t, u)
        crystal(p, 0.171 * (p - head) - 0.006 * Z, 0.016, mask, salt if k % 3 else ice)
jewel(head + 0.161 * F, 0.09, 0.076, 0.138, mask, 14)
# Small overlaid scales and two pairs of brass rings track around
# the back, protecting the change of plane at the cape's hem.
for j in range(289):
    t = rf(0.169, 0.824)
    u = rf(0, 1)
    p = mantle(t, u, 0.038)
    crystal(
        p,
        V((sin(u * tau) * 0.031, -cos(u * tau) * 0.031, -0.024)),
        0.021,
        cape,
        salt if j % 4 else wool,
        6,
    )
for s in sides:
    for offset in [0, 0.5]:
        p = mantle(0.491, s * 0.093 + offset, 0.136)
        d = V((s * 0.472, -0.882, 0)) * (1 - offset * 4)
        y = Z.cross(d)
        ring(p, 0.046 * y, 0.046 * Z, 0.007, cape, brass, 21)
        ring(p, 0.031 * y, 0.032 * Z, 0.003, cape, gilt, 17)
        bead(p, 0.017, cape, brass)
        chain(lambda t: p + t * 0.101 * Z - d * t * 0.083, cape, 0.019)
        chain(
            lambda t: p
            - 0.051 * Z
            + t * 0.197 * s * X * (4 * offset - 1)
            - 0.047 * sin(pi * t) * Z
            + 0.051 * sin(pi * t) * d,
            cape,
            0.017,
        )
for v in [0.044, 0.533]:
    chain(
        lambda t: skirt(0.88 - 0.156 * sin(t * pi), v + 0.278 * t, 0.038), robe, 0.022
    )
# The salt horizons share the height of the sliced planes, but the
# four bands move at different rates. Simple knurled tips and large
# salt blooms replace the empty ends on the old flattened version.
for s in sides:
    for start, z, r, w in [
        (head, 0, 0.973, group(f"Spray.{s}")),
        (collar, -0.122, 1.31, cape),
        (chest, -0.215, 1.186, body),
    ]:
        p = start + z * Z
        post(p, p + r * s * X, 0.013, w, ghost, 9, 0.008)
        for j in range(19):
            a = p + s * X * (0.146 + j * (r - 0.169) / 18)
            ring(a, 0.011 * Z, 0.011 * Y, 0.002, w, ice, 8, 4)
        for k in range(14):
            q = p + s * X * (r - rf(0.022, 0.166))
            u = tau * k / 14
            crystal(
                q, 0.037 * s * X + 0.019 * (cos(u) * Y + sin(u) * Z), 0.011, w, salt
            )
        crystal(p + 0.946 * r * s * X, 0.095 * s * X, 0.023, w, ice)
h.finish("Latitude Abductor • Parallel Seizure")
counts = dict(Idle=129, Move=48, Attack=103, Hit=36, Victory=118, Yield=112)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 103, b / 103, c / 103, d / 103)

    step = float(name == "Move")
    halt = cue(0, 12, 16, 29)
    north = cue(11, 29, 31, 52)
    center = cue(30, 48, 50, 72)
    south = cue(48, 67, 69, 97)
    lag = cue(67, 79, 83, 102)
    hit = beat("Hit", 0, 0.181, 0.212, 0.687)
    back = beat("Hit", 0.219, 0.628, 0.649, 0.992)
    salute = beat("Victory", 0.033, 0.381, 0.677, 0.966)
    prayer = beat("Victory", 0.173, 0.46, 0.568, 0.893)
    kneel = beat("Yield", 0.039, 0.834)
    bow = beat("Yield", 0.239, 0.962)
    wind = sin(p)
    key("Root")
    for s, (a, b) in legs.items():
        phase = p + pi * (s < 0)
        rise = step * max(0, sin(phase)) ** 2
        move = V((0.031 * rise * s, -0.186 * step * cos(phase), 0.073 * rise))
        spin = Q(Z, 0.107 * wind + 0.219 * rise + 0.267 * hit - 0.175 * s * bow)
        key(f"Shin.{s}", spin, move)
        key(f"Foot.{s}", spin.inverted(), spin.inverted() @ (b - a) - (b - a))
        key(
            f"Spray.{s}",
            Q(),
            s * X * (0.032 * wind + 0.061 * hit + 0.078 * salute + 0.083 * north),
        )
    key(
        "Pleats",
        Q(
            Z,
            0.083 * wind
            + 0.154 * step * cos(p)
            - 0.338 * lag
            + 0.369 * hit
            + 0.55 * prayer
            + 0.16 * bow,
        ),
        V(
            (
                0.047 * wind
                - 0.133 * halt
                + 0.24 * north
                - 0.31 * center
                + 0.413 * south
                - 0.251 * lag
                - 0.241 * hit
                + 0.093 * step * sin(p)
                + 0.269 * salute,
                -0.069 * wind + 0.071 * step + 0.092 * hit - 0.397 * lag - 0.114 * bow,
                0.018 * wind + 0.094 * step + 0.037 * salute - 0.036 * kneel,
            )
        ),
    )
    key(
        "Chest",
        Q(
            Z,
            0.071 * sin(2 * p)
            + 0.219 * step
            - 0.256 * halt
            + 0.229 * north
            - 0.31 * center
            + 0.213 * hit
            - 0.304 * prayer,
        ),
        V(
            (
                0.088 * sin(p + 1.1)
                - 0.142 * halt
                + 0.337 * north
                - 0.272 * center
                - 0.171 * lag
                + 0.372 * hit
                - 0.211 * salute
                + 0.154 * step * cos(p)
                + 0.163 * bow,
                0.021 * wind
                - 0.14 * step
                - 0.163 * center
                - 0.463 * south
                + 0.084 * hit
                - 0.214 * bow,
                0.013 * wind
                + 0.086 * step
                + 0.071 * salute
                - 0.063 * kneel
                + 0.077 * south,
            )
        ),
    )
    key(
        "Cape",
        Q(
            Z,
            -0.114 * wind
            - 0.314 * step
            + 0.16 * halt
            - 0.16 * north
            + 0.333 * south
            - 0.126 * hit
            + 0.286 * salute,
        ),
        V(
            (
                0.104 * sin(p + 2.58)
                + 0.19 * halt
                - 0.389 * north
                + 0.512 * center
                + 0.314 * south
                - 0.381 * hit
                + 0.098 * lag
                - 0.146 * step * cos(p)
                + 0.18 * salute
                - 0.114 * bow,
                0.076 * wind
                - 0.16 * step
                - 0.26 * north
                - 0.514 * center
                + 0.076 * hit
                - 0.051 * bow,
                0.009 * wind + 0.107 * step + 0.096 * salute - 0.056 * kneel,
            )
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.174 * wind
            + 0.109 * step
            + 0.163 * halt
            + 0.573 * north
            - 0.521 * center
            - 0.663 * hit
            + 0.209 * back
            + 0.467 * prayer,
        )
        @ Q(X, 0.049 * wind + 0.189 * hit - 0.134 * salute + 0.214 * bow),
        V(
            (
                0.054 * sin(p + 0.49)
                + 0.16 * step * cos(p)
                + 0.255 * halt
                - 0.452 * north
                + 0.391 * center
                + 0.238 * lag
                + 0.229 * hit
                - 0.248 * salute
                + 0.267 * bow,
                -0.039 * wind
                - 0.151 * step
                - 0.328 * north
                + 0.276 * hit
                - 0.149 * salute
                - 0.324 * bow,
                0.023 * wind
                + 0.114 * step
                + 0.094 * halt
                + 0.044 * north
                + 0.067 * hit
                + 0.176 * salute
                - 0.056 * kneel,
            )
        ),
    )
    orient = Q(
        X,
        0.099 * wind
        + 0.119 * step
        + 0.187 * halt
        - 0.146 * south
        + 0.242 * hit
        - 0.261 * salute
        + 0.162 * bow,
    ) @ Q(Y, 0.124 * wind + 0.21 * north - 0.183 * center + 0.176 * hit)
    move = V(
        (
            0.023 * wind + 0.031 * step + 0.016 * south,
            -0.016 * wind
            + 0.071 * halt
            - 0.033 * north
            - 0.071 * south
            + 0.049 * hit
            - 0.062 * salute,
            0.013 * wind
            + 0.021 * step
            + 0.037 * halt
            + 0.021 * hit
            + 0.021 * salute
            - 0.011 * bow,
        )
    )
    key("Mirror", orient, move)
    for s, (a, k, b) in arms.items():
        target = mirror + move + orient @ (b - mirror)
        top, bottom, shift = solve(
            a, k, b, a, target, s * 0.717 * X + 0.331 * Y - 0.42 * Z
        )
        key(f"Arm.{s}", top, shift)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}")


bake(rig, tuple(counts.values()), pose)
