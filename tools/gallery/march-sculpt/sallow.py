"""Uma Sallow, sheet listener. Run on the restored Afterward stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv, fit_face

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Uma Sallow"]
body = bpy.data.objects["uma_sallow · fitted organs, hands and dress"]
assert len(body.data.vertices) == 48297
rng = random.Random(86)
b = portrait(rig)
front = paint("The Listener", src.parent / "march-concepts/uma_sallow.webp")
back = paint(
    "Cloth of the mire", src.parent / "march-back-paintings/uma_sallow-rear.webp"
)
for mat in (front, back):
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Roughness"].default_value = 0.88
    node.inputs["Specular IOR Level"].default_value = 0.17
skin = material("Cold skin", (0.211, 0.109, 0.083))
horn = material("Horn", (0.127, 0.07, 0.052))
oxblood = material("Torn madder", (0.086, 0.018, 0.024))
russet = material("Thin vein", (0.113, 0.037, 0.027))
leather = material("Ribbon edge", (0.041, 0.024, 0.016))
flax = material("Flax", (0.25, 0.156, 0.091))
brass = material("Bell metal", (0.337, 0.182, 0.075))
brass.metallic = 0.78
brass.roughness = 0.34
bronze = material("Old brass", (0.112, 0.067, 0.033))
bronze.metallic = 0.74


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def rod(a, c, r, m, n=7):
    tube(lambda u: a.lerp(c, u), r, m, n)


def ring(p, x, y, r, m, n=32):
    tube(lambda u: p + x * cos(tau * u) + y * sin(tau * u), r, m, n)


def orb(p, r, m, n=16, axes=(X, Y, Z)):
    x, y, z = axes
    return b.grid(
        "Volume",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def bind(o, fn, n, k):
    o.vertex_groups.clear()
    for i in range((n + 1) * (k + 1)):
        weights = fn((i % (n + 1)) / n, (i // (n + 1)) / k)
        for name, w in weights.items():
            if w > 1e-6:
                (o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add(
                    [i], w, "REPLACE"
                )


def cloth(name, fn, n, k, m, pixel, weights=None):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    if weights:
        bind(obj, weights, n, k)
    return obj


# Rebuild the drapery separately from the trapped voices. The restored blockout
# merges all three depths, including the sockets, into a single opaque shell.
for obj in (body, bpy.data.objects["geometry_0"], bpy.data.objects["Icosphere"]):
    bpy.data.objects.remove(obj, do_unlink=True)
ash = material("Hollow cheeks", (0.071, 0.035, 0.039))
ink = material("Empty sockets", (0.014, 0.008, 0.009))
nail = material("Horn tips", (0.34, 0.217, 0.132))
locks = [
    material(f"Reed hair {i}", c)
    for i, c in enumerate(
        (
            (0.024, 0.012, 0.009),
            (0.043, 0.025, 0.017),
            (0.058, 0.031, 0.021),
            (0.092, 0.059, 0.039),
        )
    )
]


def airy(name, base, opacity):
    mat = base.copy()
    mat.name = name
    mat.surface_render_method = "BLENDED"
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Alpha"].default_value = opacity
    return mat


veil = airy("Translucent sheet", back, 0.474)
bandage = airy("Drawn threads", back, 0.176)
gauze = airy("Salt-stained muslin", back, 0.53)


def glow(m, c):
    base = m.diffuse_color[:]
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    if not shader.inputs["Base Color"].is_linked:
        shader.inputs["Base Color"].default_value = base
    shader.inputs["Emission Color"].default_value = (*c, 1)
    shader.inputs["Emission Strength"].default_value = 1


lining = back.copy()
lining.name = "Firelight through skin"
glow(lining, (0.189, 0.114, 0.079))
node = lining.node_tree.nodes.get("Principled BSDF")
pigment = next(o for o in lining.node_tree.nodes if o.type == "TEX_IMAGE")
lining.node_tree.links.new(pigment.outputs["Color"], node.inputs["Emission Color"])
node.inputs["Emission Strength"].default_value = 1.67
mist = material("Waxen", (0.248, 0.146, 0.093))
glow(mist, (0.103, 0.061, 0.032))
glow(veil, (0.019, 0.008, 0.004))
glow(ash, (0.023, 0.011, 0.009))
hip = V((-0.035, 0.018, 0.923))
pivot = V((0.027, -0.253, 1.776))
legs = {}
arms = {}
bells = {}


def rail(u):
    return V(
        (
            0.403 * u,
            -0.212 - 0.079 * u * u,
            1.59 - 0.113 * u + 0.081 * u * u + 0.018 * sin(7 * u),
        )
    )


def lintel(u):
    return rail(u) - Y * (0.029 + 0.117 * (1 - u * u))


def hem(u):
    return (
        0.423
        - 0.148 * u * u
        + 0.061 * sin(7 * u)
        + 0.019 * cos(u * 38)
        + 0.009 * sin(57 * u)
    )


def depth(u, v):
    return -0.241 - 0.196 * (1 - u * u) + 0.049 * v * v - 0.072 * sin(v * pi)


def captive(x, z, hand=False):
    u = x / 0.403
    v = (lintel(u).z - z) / (lintel(u).z - hem(u))
    return V((x, depth(u, v) + (0.041 if hand else 0.061), z))


echoes = [
    captive(x, z)
    for x, z in [(-0.248, 1.38), (0.223, 1.19), (-0.043, 1.072), (0.113, 0.817)]
]
palms = [captive(x, z, True) for x, z in [(0.094, 1.335), (-0.195, 0.908)]]
for s in (-1, 1):
    a = hip + X * 0.085 * s
    h = V((-0.038 + 0.155 * s, 0.071 * s, 0.103))
    legs[s] = (a, a.lerp(h, 0.505) - Y * 0.144, h)
    arms[s] = (
        V((0.164 * s, -0.018, 1.524 - 0.069 * s)),
        V((0.266 * s, -0.109, 1.328 - 0.062 * s)),
        rail(s) + Y * 0.061 - Z * 0.04,
    )
    bells[s] = rail(s) + V((s * 0.058, -0.046, -0.18))

bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, a, c, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = a
    j.tail = c
    if parent:
        j.parent = bones[parent]


joint("Root", hip - Z * 0.218, hip)
joint("Spine", hip, pivot - Z * 0.16, "Root")
joint("Head", pivot - Z * 0.089, pivot + Z * 0.086, "Spine")
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = arms[s]
    joint("Veil spar" + k, rail(0), rail(s), "Spine")
    joint("Membrane" + k, rail(s), bells[s], "Veil spar" + k)
    joint("Bell" + k, bells[s], bells[s] - Z * 0.158, "Membrane" + k)
    joint("Arm" + k, a, e, "Spine")
    joint("Forearm" + k, e, w, "Arm" + k)
    joint("Hand" + k, w, rail(s), "Veil spar" + k)
    joint("Train" + k, hip + X * 0.333 * s, hip + X * 0.639 * s - Z * 0.813, "Root")
    joint("Lock" + k, pivot + X * 0.079 * s, pivot + X * 0.115 * s - Z * 0.273, "Head")
    a, knee, h = legs[s]
    joint("Thigh" + k, a, knee, "Root")
    joint("Shin" + k, knee, h, "Thigh" + k)
    joint("Foot" + k, h, h - Y * 0.124 - Z * 0.067, "Shin" + k)
voices = {}
for i, p in enumerate(echoes):
    voices["Veiled presence " + str(i)] = p
for i, p in enumerate(palms):
    voices["Press " + str(i)] = p
for name, p in voices.items():
    joint(name, p, p - Y * 0.091, "Spine")
bpy.ops.object.mode_set(mode="OBJECT")

# Her measured portrait already includes the lean of the face and an open
# mouth. Close the underside of the lips and add the lines of a drawn brow.
b.bone = "Head"
local, right, forward, up, verts, shade = fit_face(
    src.parent,
    "uma_sallow",
    rig,
    b,
    front,
    pivot,
    0.102,
    0.191,
    2.774,
    False,
    0.518,
    0.0036,
)
face = bpy.data.objects["Measured portrait"]
orb(local(0, -0.013, 0.003), (0.081, 0.071, 0.103), shade, 30, (right, forward, Z))
orb(local(0, -0.039, 0.017), (0.094, 0.082, 0.111), locks[0], 33)
# Comb across the temple seam of the tilted brow.
orb(local(-0.017, 0.034, 0.059), (0.069, 0.032, 0.048), locks[0], 27)
for j in range(23):
    side = 1 if j % 2 else -1

    def fringe(u):
        a = (0.42 + 0.89 * u) * side
        return local(
            -0.018 + 0.103 * sin(a) * u,
            0.068 + 0.012 * cos(j) + 0.004 * sin(17 * u + j) - 0.043 * u**2,
            0.078
            + 0.029 * sin(pi * u)
            - 0.054 * u**2
            + 0.008 * cos(j * 4 + u * 6)
            - 0.026 * side * u,
        )

    tube(fringe, lambda u: 0.006 * (1 - u**3) + 0.0004, locks[j % 4], 17)
top = [61, 78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 291]
bottom = [61, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 291]
b.grid(
    "Speaking lips",
    lambda u, v: verts[top[round(u * 12)]].lerp(verts[bottom[round(u * 12)]], v)
    - forward * 0.001,
    12,
    3,
    ink,
)
for brow in ([70, 63, 105, 66, 107], [336, 296, 334, 293, 300]):

    def arch(t):
        x = max(0, min(t * 4, 4))
        i = min(3, int(x))
        return verts[brow[i]].lerp(verts[brow[i + 1]], x - i) + forward * 0.0018

    tube(arch, lambda u: 0.00057 + 0.0013 * sin(pi * u), locks[1], 24)
for s in (-1, 1):
    orb(local(0.079 * s, 0.001, -0.027 - 0.023 * s), (0.011, 0.016, 0.027), skin)
    ring(
        local(0.085 * s, 0.009, -0.061 - 0.023 * s),
        right * 0.011,
        Z * 0.015,
        0.0019,
        bronze,
    )
# Layer the hair from a crooked centre part, over the skull, to the collar.
for i in range(69):
    a = 0.704 + (tau - 1.408) * i / 68
    s = 1 if sin(a) > 0 else -1
    length = 0.231 + rng.random() * 0.268 - 0.125 * cos(a)
    phase = rng.random() * tau
    width = 0.0035 + rng.random() * 0.008

    def hair(t):
        bend = min(t / 0.391, 1)
        d = smooth(bend)
        tail = max(0, (t - 0.391) / 0.609)
        wave = 0.008 * sin(22 * t + phase) + 0.003 * cos(58 * t + phase)
        r = 0.017 + 0.089 * sin(pi * bend * 0.5) + wave + 0.061 * tail
        return local(
            r * sin(a) - 0.019 * (1 - d) - 0.022 * tail,
            -0.032
            + r * cos(a)
            + 0.022 * (1 - d)
            - 0.038 * tail
            + 0.009 * sin(27 * t + phase),
            0.126 * cos(pi * bend * 0.5)
            - 0.019 * d
            - length * tail
            + 0.007 * sin(a * 9 + phase),
        )

    b.bone = "Lock." + str(s)
    m = locks[rng.choice((0, 0, 1, 1, 2, 2, 2, 3))]
    tube(hair, lambda t: width * (0.7 + 0.21 * sin(t * pi)) * (1 - 0.99 * t**4), m, 30)
    if i % 2 == 0:
        tube(
            lambda t: hair(t) + V((sin(a), -cos(a), 0)) * width * 0.87,
            lambda t: 0.0013 * (1 - t * t) + 0.0002,
            locks[3],
            30,
        )
b.bone = "Spine"


def torso(u, v):
    a = tau * u
    p = hip.lerp(V((0, -0.022, 1.544)), v)
    r = 0.136 - 0.044 * sin(pi * v) + 0.036 * v + 0.011 * cos(8 * a + v * 3)
    return p + V((sin(a) * r, -cos(a) * r, 0.033 * cos(a) - 0.061 * sin(a) * v))


cloth(
    "Wrapped trunk",
    torso,
    52,
    28,
    back,
    lambda u, v: (317 + 54 * sin(tau * u), 328 - 224 * v),
)
start = V((0, -0.023, 1.477))
end = pivot - Z * 0.058


def throat(u, v):
    r = 0.062 + 0.031 * (1 - v) ** 2 + 0.006 * sin(u * tau * 14 + 3 * v)
    return start.lerp(end, v) + V(
        (r * sin(tau * u), -r * cos(tau * u), 0.024 * cos(u * tau))
    )


cloth(
    "Veined throat",
    throat,
    49,
    17,
    front,
    lambda u, v: (292 + 13 * sin(u * tau), 109 - 57 * v),
)
for i in range(7):
    tube(lambda t: throat((i - 3) * 0.039 + 0.022 * t, t), 0.0026, skin)
for s, (a, e, w) in arms.items():
    k = "." + str(s)
    b.bone = "Spine"
    rod(start, a, 0.077, shade)
    orb(a, (0.079, 0.078, 0.083), shade)
    b.bone = "Arm" + k
    rod(a, e, lambda t: 0.047 + 0.006 * sin(pi * t) - 0.009 * t, skin)
    orb(e, (0.042, 0.042, 0.042), skin)
    b.bone = "Forearm" + k
    rod(e, w, lambda t: 0.038 + 0.009 * sin(pi * t) - 0.014 * t, skin)
    for j in range(4):
        tube(
            lambda t: e.lerp(w, t) + X * (0.012 * (j - 1.5)) + Y * (0.03 - 0.012 * t),
            0.0026,
            shade,
        )
    # A bent spar passes beneath a grasping fist at each outer corner.
    b.bone = "Veil spar" + k
    tube(lambda t: rail(s * t), lambda t: 0.032 + 0.003 * sin(22 * t), leather, 33)
    for i in range(6):
        a = i * pi / 3
        tube(
            lambda t: rail(s * t) + V((0, 0.031 * cos(a + t), 0.031 * sin(a + t))),
            0.0047,
            shade,
            26,
        )
    for j in range(4):
        ring(rail(s * (0.73 + 0.018 * j)), Y * 0.035, Z * 0.035, 0.0043, oxblood)
    b.bone = "Hand" + k
    orb(w + Z * 0.032, (0.045, 0.026, 0.061), skin)
    for i in range(4):
        x = (i - 1.5) * 0.019

        def knuckle(t):
            a = t * pi
            return rail(s) + V(
                (
                    x + s * 0.018 * t,
                    0.051 * cos(a),
                    0.063 * sin(a) - 0.006 * i - 0.009 * t,
                )
            )

        tube(knuckle, lambda t: 0.011 - 0.003 * t, skin, 19)
        orb(knuckle(0.96), (0.007, 0.004, 0.011), nail, 9)
    tube(
        lambda t: w.lerp(rail(s) - s * 0.061 * X - Y * 0.028, t)
        + Z * 0.039 * sin(pi * t),
        0.012,
        skin,
    )
    b.bone = "Membrane" + k
    tube(
        lambda t: rail(s).lerp(bells[s], t) + s * X * 0.021 * sin(pi * t),
        0.024,
        leather,
    )
    for j in range(5):
        t = 0.39 + 0.05 * j
        ring(
            rail(s).lerp(bells[s], t) + s * X * 0.021 * sin(pi * t),
            X * 0.027,
            Y * 0.027,
            0.004,
            oxblood,
        )
    b.bone = "Bell" + k
    p = bells[s] - Y * 0.035
    ring(p, X * 0.032, Z * 0.033, 0.004, bronze)
    for j in range(4):
        ring(
            p - Z * (0.04 + 0.016 * j),
            (0.007 * X if j % 2 else 0.007 * Y),
            Z * 0.011,
            0.0023,
            brass,
            15,
        )
    c = p - Z * 0.095

    def bell(u, v):
        r = 0.017 + 0.016 * v**3 + 0.005 * sin(v * pi)
        return c + V((r * cos(u * tau), r * sin(u * tau), -0.061 * v))

    b.grid("Listener bell", bell, 29, 10, brass)
    ring(c - Z * 0.061, X * 0.033, Y * 0.033, 0.004, brass)
    ring(c - Z * 0.009, X * 0.018, Y * 0.018, 0.0029, bronze)
    rod(c, c - Z * 0.072, 0.003, bronze)
    orb(c - Z * 0.074, (0.008, 0.008, 0.008), brass, 10)

# Breadth and depth of the sheet in front of each moving face. Project
# the sculpted landmarks onto a fine grid, stretch a tension envelope over
# the sockets, then feather it toward the surrounding loose folds.
from mathutils.bvhtree import BVHTree
import numpy as np

pressure = {}


def projection(points, triangles, anchor):
    finder = BVHTree.FromPolygons(points, triangles, all_triangles=True)
    depth = np.zeros((173, 173))
    for row in range(173):
        for col in range(173):
            start = (
                anchor + X * ((col - 86) * 0.002) - Y * 0.281 + Z * ((row - 86) * 0.002)
            )
            hit = finder.ray_cast(start, Y)[0]
            if hit is not None:
                depth[row, col] = max(0, anchor.y - hit.y)
    # Restrict adjacent drops to a little under 45 degrees. Crease
    # radius is smaller at the ridge than at the lifted edge of the jaw.
    skin = depth.copy()
    for i in range(32):
        stretch = skin.copy()
        for axis in (0, 1):
            for j in (-1, 1):
                stretch = np.maximum(stretch, np.roll(skin, j, axis) - 0.00194)
        skin = stretch

    def blur(a, r):
        for _ in range(r):
            for axis in (0, 1):
                a = (2 * a + np.roll(a, 1, axis) + np.roll(a, -1, axis)) * 0.25
        return a

    skin = 0.706 * blur(skin, 4) + 0.294 * blur(skin, 28)
    skin = np.maximum(skin, depth - 0.002)

    def at(x, z):
        u = 86 + (x - anchor.x) * 500
        v = 86 + (z - anchor.z) * 500
        if not (0 < u < 172 and 0 < v < 172):
            return 0.0
        i, j = int(v), int(u)
        u -= j
        v -= i
        return float(
            (1 - v) * ((1 - u) * skin[i, j] + u * skin[i, j + 1])
            + v * ((1 - u) * skin[i + 1, j] + u * skin[i + 1, j + 1])
        )

    return at


# Four different reliefs under the skin. Fit the captured face into each
# silhouette, changing chin, proportions, direction and hollowing the eyes.
tri = [tuple(f.vertices) for f in face.data.polygons]
# Start from Uma's eye line. The original portrait is thrown backward
# and tilted. Remove that angle before turning each separate neck.
eyes = (verts[33] + verts[263]) * 0.5
side = (verts[263] - verts[33]).normalized()
out = side.cross(verts[10] - verts[152]).normalized()
brow = out.cross(side).normalized()
contour = [
    10,
    338,
    297,
    332,
    284,
    251,
    389,
    356,
    454,
    323,
    361,
    288,
    397,
    365,
    379,
    378,
    400,
    377,
    152,
    148,
    176,
    149,
    150,
    136,
    172,
    58,
    132,
    93,
    234,
    127,
    162,
    21,
    54,
    103,
    67,
    109,
    10,
]
wax = material("Tarnished wax", (0.143, 0.076, 0.058))
glow(wax, (0.054, 0.031, 0.019))
for i, c in enumerate(echoes):
    b.bone = "Veiled presence " + str(i)
    yaw = [0.52, -0.28, 0.134, -0.281][i]
    pitch = [0.151, 0.082, -0.346, 0.258][i]
    lean = [-0.349, 0.096, -0.107, 0.358][i]
    turn = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    size = [0.861, 0.788, 0.817, 0.829][i]

    def mask(x, y, z):
        return c - Y * 0.038 + turn @ V((x, -y, z)) * size

    orb(
        mask(0, -0.013, 0.008),
        (0.072 * size, 0.073 * size, 0.101 * size),
        ash,
        23,
        tuple(turn @ axis for axis in (X, Y, Z)),
    )
    knots = []
    for pt in verts:
        d = pt - eyes
        x = d.dot(side) * (0.883 + 0.041 * i)
        z = d.dot(brow) * (0.961 + 0.023 * i) + 0.026
        contact_depth = 0.073 + d.dot(out) * 0.91
        knots.append(mask(x, contact_depth, z))
    # Different pressure on the bridge, brow ridge, chin and parted lips
    # for each voice. Reuse the measured eyelid, jaw and philtrum topology.
    normal = turn @ (-Y)
    for idx in [1, 2, 4, 5, 6, 19, 94, 97, 98, 168, 195, 197, 326, 327]:
        knots[idx] += normal * (0.006 + 0.001 * i)
    for indices in [[70, 63, 105, 66, 107], [336, 296, 334, 293, 300]]:
        for j, idx in enumerate(indices):
            knots[idx] += normal * (0.006 + 0.007 * sin(pi * j / 4))

        def ridge(t):
            q = max(0, min(4, 4 * t))
            j = min(3, int(q))
            return knots[indices[j]].lerp(knots[indices[j + 1]], q - j)

        tube(
            lambda t: ridge(t) + normal * 0.001,
            lambda t: 0.0011 + 0.0028 * sin(pi * t),
            ash,
            17,
        )
    for indices in (top, bottom):
        for j, idx in enumerate(indices):
            knots[idx] += normal * (0.006 * sin(pi * j / 12))

    # Turn the cheek, jaw, temples and hairline back into the nape.
    # The captive heads have no floating portrait edges when seen in profile.
    def return_plane(u, v):
        p = knots[contour[round(u * 36)]]
        d = turn.inverted() @ (p - mask(0, 0, 0)) / size
        q = mask(d.x * 0.677, -0.044, d.z * 0.779)
        return p.lerp(q, v) + turn @ V((d.x * 0.089, -0.007, d.z * 0.062)) * sin(v * pi)

    b.grid("Jaw and temples", return_plane, 36, 7, wax)
    pressure[b.bone] = (c, projection(knots, tri, c))
    for idx in (98, 327):
        orb(
            knots[idx] + normal * 0.0006,
            (0.0031, 0.0017, 0.0018),
            ink,
            10,
            tuple(turn @ axis for axis in (X, Y, Z)),
        )
    b.grid(
        "Hollow cry",
        lambda u, v: knots[top[round(u * 12)]].lerp(knots[bottom[round(u * 12)]], v)
        - normal * 0.001,
        12,
        4,
        ink,
    )
    mesh = bpy.data.meshes.new("Pressed face")
    mesh.from_pydata(knots, [], tri)
    mesh.materials.append(mist)
    o = bpy.data.objects.new("Afterimage", mesh)
    bpy.context.collection.objects.link(o)
    o.parent = rig
    o.vertex_groups.new(name=b.bone).add(list(range(468)), 1, "REPLACE")
    o.modifiers.new("Voice", "ARMATURE").object = rig
    for poly in mesh.polygons:
        poly.use_smooth = True
    for a, c1, h in ((33, 133, 159), (362, 263, 386)):
        tube(
            lambda t: knots[a].lerp(knots[c1], t) - Y * 0.003 * sin(pi * t),
            lambda t: 0.0006 + 0.0031 * sin(pi * t),
            ink,
            15,
        )
    tube(
        lambda t: knots[61].lerp(knots[291], t).lerp(knots[13], sin(t * pi))
        - 0.002 * Y,
        lambda t: 0.0006 + (0.002 + i * 0.0013) * sin(t * pi),
        ink,
    )

    def sleeve(u, v):
        r = 0.041 + 0.016 * sin(pi * v)
        return (
            c
            + Y * 0.295 * v
            - Z * 0.244 * v
            + (X * sin(u * tau) + Y * 0.7 * cos(u * tau) + Z * 0.7 * cos(u * tau)) * r
        )

    volume = b.grid("Fading torso", sleeve, 14, 18, ash)
    bind(volume, lambda u, v: {b.bone: 1 - smooth(v), "Spine": smooth(v)}, 14, 18)

for i, c in enumerate(palms):
    b.bone = "Press " + str(i)
    s = 1 if i else -1
    hand = Q(Y, 0.164 + 0.14 * i)

    def palm(x, z, y=0):
        return c + hand @ V((x * s, y, z))

    orb(c, (0.042, 0.022, 0.06), ash, 18, tuple(hand @ axis for axis in (X, Y, Z)))

    def wrist(u, v):
        return palm(-0.044 * v, -0.03 - 0.271 * v, 0.336 * v) + (
            X * sin(u * tau) + Y * cos(u * tau)
        ) * (0.024 + 0.049 * v)

    arm = b.grid("Fading wrist", wrist, 17, 13, ash)
    bind(arm, lambda u, v: {b.bone: 1 - smooth(v), "Spine": smooth(v)}, 17, 13)
    for j in range(5):
        x = [-0.028, -0.01, 0.011, 0.03, 0.034][j]
        z = 0.038 if j < 4 else -0.012
        tip = [
            (-0.072, 0.114),
            (-0.031, 0.149),
            (0.017, 0.151),
            (0.052, 0.131),
            (0.091, 0.051),
        ][j]

        def finger(t):
            return palm(
                x + (tip[0] - x) * t, z + (tip[1] - z) * t, -0.007 * sin(t * pi)
            )

        tube(finger, lambda t: 0.0105 - 0.0034 * t, ash, 15)
        orb(finger(1), (0.007, 0.008, 0.008), ash, 9)
        orb(finger(0.57), (0.009, 0.009, 0.009), ash, 9)


# Skin contact is strongest beneath each nose and knuckle. Bind the local
# surface to its own pressure point and fade to the two anchors at the edges.
def drape(u, v):
    w = u * 2 - 1
    top = lintel(w)
    z = top.z * (1 - v) + hem(w) * v
    x = w * 0.403
    y = depth(w, v)
    force = []
    for name, p in voices.items():
        hand = name.startswith("Press")
        d = ((x - p.x) / (0.149 if hand else 0.154)) ** 2 + (
            (z - p.z - (0.046 if hand else 0.002)) / (0.218 if hand else 0.163)
        ) ** 2
        strength = 1 - smooth((d**0.5 - 0.536) / 0.46)
        if strength > 0.00001:
            force.append((strength, name))
            y -= (0.051 if hand else 0.031) * strength
    r = (
        0.008 * cos(56 * w + v * 4)
        + 0.005 * sin(123 * w - v * 11)
        + 0.007 * sin(27 * w + 8 * v)
    )
    floating = smooth(v / 0.177)
    pos = V((x + r * v, y + r * floating, z)) + Y * 0.012 * sin(16 * w + v * 19) * v
    corner = smooth((abs(w) - 0.235) / 0.647) * (1 - smooth(v / 0.848))
    train = smooth((v - 0.55) / 0.418)
    k = ".1" if w >= 0 else ".-1"
    weights = {
        "Spine": (1 - corner) * (1 - train),
        "Veil spar" + k: corner,
        "Train" + k: (1 - corner) * train,
    }
    if force:
        force.sort(reverse=True)
        total = sum(f for f, n in force)
        q = min(1, total) * floating
        weights = {k: w * (1 - q) for k, w in weights.items()}
        for f, n in force:
            weights[n] = q * f / total
    # At a face retain the voice's original transform even in the lunge.
    # A small clearance and radial folds bridge the raised features.
    for name, (p, at) in pressure.items():
        if abs(pos.x - p.x) > 0.172 or abs(z - p.z) > 0.172:
            continue
        height = at(pos.x, z)
        contact = (
            smooth(height / 0.042)
            * smooth(v / 0.067)
            * smooth((0.172 - max(abs(pos.x - p.x), abs(z - p.z))) / 0.033)
        )
        if not contact:
            continue
        pos.y += contact * (p.y - height - 0.013 - pos.y)
        weights = {key: value * (1 - contact) for key, value in weights.items()}
        weights[name] = weights.get(name, 0) + contact
    weights = dict(sorted(weights.items(), key=lambda item: -item[1])[:4])
    return pos, {n: w / sum(weights.values()) for n, w in weights.items()}


b.bone = "Spine"


def backing(u, v):
    w = u * 2 - 1
    return V(
        (
            0.374 * w,
            depth(w, v) + 0.18 + 0.021 * sin(18 * w + 5 * v),
            (lintel(w).z - 0.057 - 0.142 * w * w) * (1 - v) + (hem(w) + 0.017) * v,
        )
    )


cloth(
    "Memories",
    backing,
    67,
    47,
    lining,
    lambda u, v: (198 + 216 * u, 128 + 316 * v),
    lambda u, v: {
        "Spine": 1 - smooth((v - 0.48) / 0.464),
        "Root": smooth((v - 0.48) / 0.464),
    },
)
sheet = cloth(
    "The listening sheet",
    lambda u, v: drape(u, v)[0],
    203,
    242,
    veil,
    lambda u, v: (203 + 231 * u + 21 * sin(5 * v), 121 + 345 * v + 25 * sin(u * pi)),
    lambda u, v: drape(u, v)[1],
)


# Raised selvedge and branching capillaries cross the same deformed surface.
def seam(fn, width, mat, n):
    def pos(t, v):
        pt = drape(*fn(t))[0]
        d = (drape(*fn(t + 0.0001))[0] - drape(*fn(t - 0.0001))[0]).normalized()
        return pt - Y * 0.002 + d.cross(Y) * width * (v - 0.5) * 2

    o = b.grid("Vein", pos, n, 2, mat)
    bind(o, lambda t, v: drape(*fn(t))[1], n, 2)


for v in (0, 1):
    seam(lambda t: (t, v), 0.0048, flax, 117)
# Draped strips catch the light above the moving shapes.
for j in range(3):

    def ribbon(u, v):
        return (
            0.03 + v * 0.412 + u * 0.073 + 0.212 * j,
            0.143 * j + 0.665 * v + 0.04 * sin(u * pi),
        )

    def over(u, v):
        x, y = ribbon(u, v)
        return drape(x, y)[0] - Y * (0.008 + 0.012 * sin(17 * u + v * 6))

    cloth(
        "Reinforced seam",
        over,
        9,
        72,
        bandage,
        lambda u, v: (245 + 23 * u + 48 * v, 115 + 286 * v),
        lambda u, v: drape(*ribbon(u, v))[1],
    )
    seam(lambda t: ribbon(0, t), 0.0017, flax, 72)
for j in range(14):
    u = (j + 0.5) / 14
    reach = 0.32 + 0.61 * rng.random()

    def stem(t):
        return (
            max(
                0,
                min(
                    1, u + 0.049 * sin(t * 4 + u * 9) * t + 0.006 * sin(29 * t + u * 21)
                ),
            ),
            reach * t,
        )

    seam(stem, 0.0011, russet if j % 3 else flax, 43)
    for i in range(3):
        x, y = stem(0.176 + i * 0.223)
        seam(
            lambda t: (
                max(0, min(1, x + 0.049 * t + 0.008 * sin(t * 6))),
                y + 0.106 * t,
            ),
            0.00077,
            russet,
            11,
        )

# A separate back painting on a tent of pleats. Keep the crown of each
# fold tight around the spar and drag the trailing tips across the floor.
for s in (-1, 1):
    k = "." + str(s)
    for j in range(3):

        def shroud(u, v):
            a = pi * u * 0.697
            start = rail(min(1, 1.28 * (1 - u)) * s)
            start.y += 0.12 * u + 0.017 * sin(a) - 0.016
            start.z += 0.168 * u - 0.108 * sin(pi * u) - 0.033
            end = V(
                (
                    s
                    * (0.407 + 0.45 * v**4 + 0.036 * j)
                    * sin(pi * (0.704 + 0.296 * u)),
                    -0.267 + 0.684 * u + 0.207 * v**3,
                    0.048
                    + 0.031 * j
                    + 0.018 * sin(27 * u + 6 * j)
                    + 0.011 * cos(51 * u),
                )
            )
            end.x += s * 0.135 * sin(pi * u)
            p = start.lerp(end, v)
            fold = (
                0.019 * sin(45 * u + 6 * v)
                + 0.011 * cos(78 * u - v * 5)
                + 0.008 * sin(117 * u + 7 * v)
            )
            p.x += s * (0.022 * j + fold + 0.089 * sin(v * pi)) * cos(pi * u * 0.5)
            p.y += (
                sin(pi * u * 0.5) * (0.021 * j + fold + 0.122 * sin(pi * v))
                + 0.042 * sin(10 * u + v) * v
            )
            p.z += 0.038 * sin(16 * u + 3 * v + j) * sin(pi * v)
            return p

        def flowing(u, v):
            train = smooth((v - 0.237) / 0.633)
            spar = (1 - smooth((u - 0.05) / 0.599)) * (1 - train)
            return {
                "Spine": 1 - spar - train,
                "Veil spar" + k: spar,
                "Train" + k: train,
            }

        cloth(
            "Sweeping train",
            shroud,
            68,
            42,
            (back, back, gauze)[j],
            lambda u, v: (315 + s * (1 - u) * (108 + 69 * v), 74 + v * 487),
            flowing,
        )

    # Draw a pair of muslin panels over the folded shoulder frame.
    def cowl(u, v):
        p = shroud(u, 0)
        return p.lerp(rail(s * (1 - u)), v) + Z * 0.031 * sin(pi * v)

    cloth(
        "Draped shoulder",
        cowl,
        34,
        8,
        back,
        lambda u, v: (316 + s * (1 - u) * 119, 92 - 42 * v),
        lambda u, v: flowing(u, 0),
    )
    for j in range(2):

        def fold(u, v):
            q = 0.311 + 0.14 * j + 0.399 * v + 0.193 * u + 0.039 * sin(11 * v)
            return shroud(q, 0.065 + 0.816 * v) + V(
                (s * 0.035, 0.039 + 0.021 * sin(22 * u + 4 * v), 0.041 * sin(7 * v + u))
            )

        cloth(
            "Crossed gauze",
            fold,
            18,
            44,
            gauze,
            lambda u, v: (310 + s * 51 * u, 128 + 383 * v),
            lambda u, v: flowing(0.48 + 0.41 * v, 0.065 + 0.816 * v),
        )
    # A projecting edge in wine-coloured rags.
    for j in range(3):

        def rag(u, v):
            p = shroud(0.023 + 0.035 * u + 0.083 * j, v)
            p += V(
                (
                    0.026 * s + 0.033 * s * sin(14 * v + j),
                    -0.071 - 0.05 * u,
                    0.023 * sin(29 * v + u) * sin(pi * v),
                )
            )
            return p

        cloth(
            "Wine edging",
            rag,
            6,
            50,
            back,
            lambda u, v: (176 + 13 * u, 290 + 211 * v),
            lambda u, v: flowing(0.023 + 0.035 * u + 0.083 * j, v),
        )
    b.bone = "Spine"

    # Close the gap where the sweeping back train meets the listening skin.
    def gusset(u, v):
        p = drape((s + 1) * 0.5, v)[0]
        return p.lerp(shroud(0, v), u) + X * s * 0.017 * sin(8 * u + v * 7)

    cloth(
        "Broken fold",
        gusset,
        21,
        54,
        gauze,
        lambda u, v: (298 + s * (103 + 23 * u), 130 + 354 * v),
        lambda u, v: flowing(0, v),
    )

    def cap(u, v):
        p = rail(s * u)
        p.y -= (0.029 + 0.112 * (1 - u * u)) * v
        p.z += 0.025 * sin(pi * v)
        return p

    cloth(
        "Shoulder wrap",
        cap,
        45,
        7,
        front,
        lambda u, v: (298 + s * 104 * u, 80 + 21 * v),
        lambda u, v: {"Veil spar" + k: 1},
    )

for s, (a, knee, h) in legs.items():
    k = "." + str(s)
    b.bone = "Thigh" + k
    rod(a, knee, lambda t: 0.069 - 0.024 * t, shade)
    b.bone = "Shin" + k
    rod(knee, h, lambda t: 0.041 + 0.012 * sin(1.3 * pi * t), skin)
    for i in range(4):
        tube(
            lambda t: knee.lerp(h, t) + V((0.012 * (i - 1.5), -0.043 + 0.013 * t, 0)),
            0.0029,
            shade,
        )
    b.bone = "Foot" + k

    # A narrow heel, raised instep and a distinct fan of five toes.
    def foot(u, v):
        a = tau * u
        w, d, l, z = [
            (0.047, 0.096, -0.048, 0),
            (0.051, 0.11, -0.052, 0.017),
            (0.05, 0.11, -0.053, 0.038),
            (0.043, 0.08, -0.032, 0.062),
            (0.039, 0.055, -0.01, 0.089),
            (0.036, 0.038, 0, 0.121),
        ][round(v * 5)]
        return V(
            (h.x + w * sin(a) + s * 0.173 * (d * cos(a) - l), h.y - d * cos(a) + l, z)
        )

    cloth(
        "Bare sole",
        foot,
        27,
        5,
        front,
        lambda u, v: ((234 if s < 0 else 325) + 9 * sin(tau * u), 589 - 37 * v),
    )
    for i in range(5):
        x = 0.022 * (i - 2) * s + 0.027 * s
        r = 0.0147 - 0.00164 * i
        p = V((h.x + x, h.y - 0.165 + i * 0.006, 0.0158))
        orb(p, (r, 0.037 - 0.003 * i, r), skin, 14)
        orb(p + V((0, -0.019, r * 0.83)), (r * 0.67, r * 0.82, 0.0033), nail, 9)
        tube(
            lambda t: p.lerp(h + X * 0.008 * i, t) + Z * 0.015 * sin(pi * t),
            0.0034,
            skin,
        )
b.bone = "Root"
for j in range(3):

    def slip(u, v):
        a = u * tau
        r = (
            0.132
            + 0.148 * v
            + 0.017 * j
            + 0.019 * sin(a * 17 + 3 * v)
            + 0.01 * sin(a * 34 + 8 * v)
        )
        return hip + V(
            (
                sin(a) * r,
                -cos(a) * r,
                0.239
                - v
                * (
                    0.864 - 0.083 * j + 0.036 * sin(23 * a) + 0.073 * sin(7 * a + 2 * j)
                ),
            )
        )

    cloth(
        "Gathered slips",
        slip,
        71,
        23,
        back if j else front,
        lambda u, v: (300 + 61 * sin(tau * u), 238 + 271 * v),
    )
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    if o.type == "MESH" and o.find_armature() == rig:
        o.select_set(True)
bpy.context.view_layer.objects.active = face
bpy.ops.object.join()
face.name = "The voices within"


def pose(name, t, p, key, beat):
    walk = name == "Move"
    cycle = name in ("Idle", "Move")
    step = sin(p) * walk
    hush = sin(p) * (name == "Idle")
    wind = beat("Attack", 0, 0.264, 0.341, 0.49)
    lean = beat("Attack", 0.18, 0.473, 0.621, 0.969)
    burst = beat("Attack", 0.334, 0.507, 0.557, 0.783)
    wake = beat("Attack", 0.532, 0.675, 0.706, 0.961)
    hit = beat("Hit", 0, 0.166, 0.218, 0.688)
    rock = beat("Hit", 0.171, 0.414, 0.484, 1)
    listen = beat("Victory", 0.01, 0.374, 0.427, 0.773)
    call = beat("Victory", 0.272, 0.695)
    echo = beat("Victory", 0.681, 0.837, 0.88, 1)
    sink = beat("Yield", 0.018, 0.592)
    still = beat("Yield", 0.403, 0.963)
    shift = V(
        (
            0.042 * step - 0.081 * wind + 0.039 * lean - 0.053 * listen + 0.068 * sink,
            -0.112 * burst + 0.056 * wind + 0.089 * hit + 0.014 * sink,
            0.009 * hush
            - 0.029 * step**2
            - 0.032 * wind
            - 0.059 * burst
            - 0.036 * hit
            + 0.022 * call
            - 0.179 * sink,
        )
    )
    pitch = (
        0.014 * hush
        - 0.158 * wind
        + 0.309 * burst
        - 0.16 * hit
        + 0.085 * rock
        + 0.181 * listen
        - 0.146 * call
        + 0.381 * sink
    )
    spin = (
        0.062 * hush
        + 0.101 * step
        + 0.314 * wind
        - 0.257 * burst
        + 0.126 * wake
        + 0.247 * hit
        - 0.116 * rock
        - 0.324 * listen
        + 0.122 * call
        + 0.286 * still
    )
    spine = (
        Q(Z, spin)
        @ Q(Y, 0.04 * step - 0.15 * wind + 0.137 * hit - 0.109 * listen + 0.183 * sink)
        @ Q(X, pitch)
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(Z, -0.79 * spin + 0.138 * hush + 0.215 * listen - 0.208 * still)
        @ Q(Y, 0.049 * hush + 0.176 * wind - 0.219 * rock + 0.21 * call + 0.331 * still)
        @ Q(
            X,
            -0.059 * hush
            + 0.183 * wind
            - 0.145 * burst
            - 0.324 * hit
            + 0.159 * rock
            + 0.203 * listen
            - 0.173 * call
            + 0.297 * sink,
        ),
    )
    for i, (n, c) in enumerate(voices.items()):
        rhythm = sin(p - 1.19 * i) * cycle
        a = (0.327, 0.389, 0.446, 0.498, 0.511, 0.547)[i]
        reach = beat("Attack", a - 0.107, a, a + 0.044, a + 0.255)
        sing = beat(
            "Victory",
            0.19 + 0.073 * i,
            0.347 + 0.079 * i,
            0.478 + 0.074 * i,
            0.736 + 0.049 * i,
        )
        strength = 0.158 if i < 4 else 0.286
        push = (
            strength * (reach + 0.26 * sing + 0.12 * rhythm)
            - 0.044 * wind
            - 0.04 * hit
            + 0.036 * rock
            - 0.062 * still
        )
        key(
            n,
            Q(Z, 0.183 * rhythm + 0.241 * sing - 0.188 * reach + 0.1 * hit)
            @ Q(X, 0.104 * rhythm - 0.183 * reach + 0.289 * still),
            V(
                (
                    0.016 * rhythm + 0.046 * reach * (1 if i % 2 else -1),
                    -push,
                    0.017 * rhythm + 0.025 * reach - 0.049 * still + 0.026 * sing,
                )
            ),
        )
    for s, (a, e, w) in arms.items():
        k = "." + str(s)
        pulse = sin(p + s * 0.619) * cycle
        lift = (
            0.055 * pulse
            + 0.062 * s * step
            + 0.26 * s * wind
            + 0.156 * burst
            - 0.115 * wake
            - 0.211 * hit
            + 0.09 * rock
            + 0.227 * s * listen
            + 0.278 * call
            - 0.053 * echo
            - 0.327 * sink
        )
        sweep = (
            0.041 * pulse
            - 0.185 * wind
            + 0.32 * burst
            - 0.11 * wake
            - 0.16 * hit
            + 0.095 * rock
            + 0.133 * listen
            - 0.13 * call
            + 0.302 * still
        )
        spar = Q(Y, -s * lift) @ Q(Z, -s * sweep)
        key("Veil spar" + k, spar)
        key(
            "Membrane" + k,
            Q(
                X,
                0.053 * pulse
                - 0.22 * wind
                + 0.293 * burst
                - 0.337 * wake
                + 0.17 * rock
                + 0.12 * call
                - 0.29 * sink,
            ),
        )
        key(
            "Bell" + k,
            spar.inverted()
            @ Q(
                X,
                0.222 * pulse
                + 0.574 * wind
                - 0.738 * burst
                + 0.542 * wake
                - 0.552 * hit
                + 0.253 * rock
                + 0.293 * call
                - 0.245 * echo
                + 0.121 * sink,
            )
            @ Q(Y, 0.18 * step + 0.167 * burst - 0.296 * wake),
        )
        key(
            "Hand" + k,
            Q(X, 0.062 * pulse + 0.107 * wind - 0.112 * burst + 0.136 * sink),
        )
        key(
            "Lock" + k,
            Q(
                Y,
                s
                * (
                    0.038 * pulse
                    + 0.081 * wind
                    + 0.172 * wake
                    + 0.141 * hit
                    + 0.114 * echo
                    + 0.097 * still
                ),
            )
            @ Q(
                X,
                0.053 * pulse
                - 0.132 * burst
                + 0.183 * wake
                - 0.194 * rock
                + 0.081 * call,
            ),
        )
        key(
            "Train" + k,
            Q(
                Z,
                0.185 * s * step
                + 0.226 * wind
                - 0.197 * wake
                - 0.129 * rock
                + 0.111 * echo
                + 0.187 * s * still,
            ),
            V(
                (
                    -0.3 * shift.x,
                    0.106 * step * s + 0.098 * burst + 0.058 * hit - 0.069 * sink,
                    -shift.z + 0.018 * step**2,
                )
            ),
        )
        # Guide both raised wrists with the bending frame.
        goal = rail(0) + spar @ (w - rail(0))
        elbow = (
            e + (goal - w) * 0.46 + V((s * 0.071 * burst, 0.051 * wind, -0.057 * sink))
        )
        upper = (e - a).rotation_difference(elbow - a)
        fore = (w - e).rotation_difference(goal - elbow)
        key("Arm" + k, upper)
        key(
            "Forearm" + k,
            upper.inverted() @ fore,
            upper.inverted() @ (goal - a - fore @ (w - e)) - (e - a),
        )
        top, knee, ankle = legs[s]
        lead = lean if s > 0 else 0
        toe = 0.077 * max(0, step * s) ** 2 + 0.269 * lead * (1 - lead)
        target = (
            ankle
            - top
            - shift
            + Y * (0.134 * s * cos(p) * walk - 0.194 * lead)
            + Z * toe
        )
        thigh = knee - top
        lower = ankle - knee
        unit = target.normalized()
        extend = unit * max(0, target.length - thigh.length - lower.length + 0.0001)
        target -= extend
        axis = (thigh - unit * thigh.dot(unit)).normalized()
        length = (
            thigh.length_squared - lower.length_squared + target.length_squared
        ) / (2 * target.length)
        bend = (
            unit * length + axis * max(0, thigh.length_squared - length * length) ** 0.5
        )
        upper = thigh.rotation_difference(bend)
        calf = lower.rotation_difference(target - bend)
        key("Thigh" + k, upper, extend)
        key("Shin" + k, upper.inverted() @ calf)
        key("Foot" + k, calf.inverted())


bake(rig, (104, 36, 56, 18, 74, 54), pose)
