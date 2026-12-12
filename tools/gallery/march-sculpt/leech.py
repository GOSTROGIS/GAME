"""Pump Leech. Open the restored pump_leech.blend in Blender 4.3.

The candidate's fused silhouette cannot uncoil. Rebuild along the path between
the two painted openings, keeping the lower loop inside the broken pump band.
"""

import sys, bpy, random
import numpy as np
from pathlib import Path
from math import sin, cos, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from portrait import material

base = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 29144
rig = body.find_armature()
bpy.data.objects.remove(body, do_unlink=True)
rng = random.Random(3189)
size = 0.42
tau = 2 * pi
# Control stations from the rear sucker to the anterior funnel.
path = [
    V(p)
    for p in [
        (0.097, 0.594, 0.146),
        (0.066, 0.335, 0.136),
        (0.102, 0.096, 0.149),
        (0.144, -0.146, 0.157),
        (0.075, -0.352, 0.174),
        (-0.131, -0.406, 0.176),
        (-0.351, -0.347, 0.169),
        (-0.479, -0.181, 0.162),
        (-0.466, 0.036, 0.164),
        (-0.355, 0.22, 0.166),
        (-0.189, 0.281, 0.229),
        (0.033, 0.25, 0.363),
        (0.288, 0.218, 0.396),
        (0.46, 0.113, 0.411),
        (0.433, -0.055, 0.425),
        (0.265, -0.099, 0.433),
        (0.053, -0.129, 0.404),
        (-0.158, -0.155, 0.406),
        (-0.269, -0.017, 0.424),
        (-0.221, 0.146, 0.516),
        (-0.063, 0.166, 0.659),
        (0.128, 0.075, 0.716),
        (0.298, -0.082, 0.699),
        (0.407, -0.302, 0.652),
        (0.416, -0.469, 0.474),
        (0.367, -0.629, 0.303),
        (0.332, -0.743, 0.294),
    ]
]
end = len(path) - 1


def spline(t, points=path):
    i = min(end - 1, max(0, int(t)))
    a, b, c, d = [points[min(end, max(0, k))] for k in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


def tangent(t, points=path):
    return (spline(t + 0.001, points) - spline(t - 0.001, points)).normalized()


def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


labels = [f"Segment.{i}" for i in range(end)] + ["Head"]


def weights(t):
    i = min(end - 1, max(0, int(t)))
    return ((labels[i], 1 - (t - i)), (labels[i + 1], t - i))


def rigid(name):
    return ((name, 1),)


# Parallel transport from the mouth to avoid a twisting dorsal seam.
steps = 20
axes = []
A = X.copy()
for k in reversed(range(end * steps + 1)):
    t = k / steps
    d = tangent(t)
    A = (A - d * A.dot(d)).normalized()
    axes.append(A)
axes.reverse()


def frame(t):
    d = tangent(t)
    k = min(end * steps - 1, max(0, int(t * steps)))
    a = axes[k].lerp(axes[k + 1], t * steps - k)
    b = d.cross(a).normalized()
    return b.cross(d), b, d


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "Root":
        bones.remove(bone)
root = bones["Root"]
root.head = (0, 0, 0)
root.tail = (0, 0.05, 0)
for i, n in enumerate(labels):
    bone = bones.new(n)
    a, b, d = frame(i)
    bone.head = path[i] * size
    bone.tail = bone.head + d * 0.05
    bone.align_roll(b)
    bone.parent = root
collar = spline(4.35) + Z * 0.009
ca, cb, cd = frame(4.35)
for n, p in [("Collar", collar), ("Maw", path[-1])]:
    bone = bones.new(n)
    bone.head = p * size
    bone.tail = bone.head + (cd if n == "Collar" else tangent(end)) * 0.05
    bone.align_roll(cb if n == "Collar" else frame(end)[1])
    bone.parent = root if n == "Collar" else bones["Head"]
bpy.ops.object.mode_set(mode="OBJECT")


# Skin albedo. Use small samples from each painting, rotated to run around
# the annuli. Layer capillary colour, peat stains and fine wet flecks.
def image_patch(file, x, y, w, h):
    image = bpy.data.images.load(str(base / file))
    image.pack()
    pixels = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    rgb = pixels.reshape(image.size[1], image.size[0], 4)[::-1, :, :3]
    return rgb[
        round(y * image.size[1]) : round((y + h) * image.size[1]),
        round(x * image.size[0]) : round((x + w) * image.size[0]),
    ]


front = image_patch("march-concepts/pump_leech.webp", 0.675, 0.462, 0.145, 0.16)
rear = image_patch(
    "march-back-paintings/pump_leech-rear.webp", 0.49, 0.575, 0.141, 0.157
)


def mottling():
    rand = np.random.default_rng(553)
    h, w = 512, 2048
    y, x = np.indices((h, w), dtype=np.float32)

    def noise(rows, cols):
        grid = rand.standard_normal((rows, cols))
        i, j = y / h * rows, x / w * cols
        a, b = i.astype(int), j.astype(int)
        c, d = (a + 1) % rows, (b + 1) % cols
        u, v = i - a, j - b
        return (1 - u) * ((1 - v) * grid[a, b] + v * grid[a, d]) + u * (
            (1 - v) * grid[c, b] + v * grid[c, d]
        )

    under = noise(8, 24)
    flecks = noise(193, 713)
    veins = noise(29, 196)
    rings = noise(12, 453)
    flow = x / w + 0.003 * noise(6, 44) + 0.0012 * veins
    u = 0.5 + 0.49 * np.cos(tau * (y / h * 2 + under * 0.11))
    v = 0.5 + 0.49 * np.sin(tau * flow * 10)

    def sample(a):
        return a[(v * (len(a) - 1)).astype(int), (u * (a.shape[1] - 1)).astype(int)]

    blend = np.clip(0.45 + 0.31 * under + 0.13 * veins, 0, 1)[:, :, None]
    paint = (1 - blend) * sample(front) + blend * sample(rear)
    colour = 0.48 * np.minimum(0.26, paint) + 0.52 * np.array([0.153, 0.061, 0.031])
    colour += np.tanh(under[:, :, None]) * [0.051, -0.012, -0.008]
    colour *= np.clip(
        1 + 0.36 * veins + 0.31 * rings + 0.36 * flecks + 0.22 * noise(h, w), 0.12, 2.2
    )[:, :, None]
    colour += np.maximum(0, flecks - 1.94)[:, :, None] * [0.15, 0.13, 0.103]
    image = bpy.data.images.new(
        "Peat, rust and capillaries", width=w, height=h, alpha=False
    )
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(colour * [1.08, 0.87, 0.72], 0.004, 0.8) ** 0.78
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    return image


texture = mottling()


def surface(name, rgb, rough=0.4, metal=0):
    mat = material(name, rgb)
    mat.metallic = metal
    mat.roughness = rough
    return mat


skin = surface("Waterlogged annuli", (0.1, 0.043, 0.023), 0.209)
skin.use_nodes = True
tree = skin.node_tree
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = texture
tree.links.new(tex.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"])
lip = surface("Madder flesh", (0.133, 0.047, 0.034), 0.282)
gullet = surface("Oxblood", (0.058, 0.014, 0.012), 0.31)
black = surface("Flooded vents", (0.009, 0.003, 0.003), 0.47)
rim = surface("Bleached pore rims", (0.122, 0.068, 0.039), 0.32)
ivory = surface("Horn teeth", (0.431, 0.232, 0.129), 0.37)
gold = surface("Burnished brass", (0.518, 0.286, 0.109), 0.34, 0.77)
brass = surface("Tarnished collar", (0.301, 0.152, 0.062), 0.43, 0.67)
oxide = surface("Spalled brass", (0.083, 0.046, 0.023), 0.59, 0.57)
verdigris = surface("Verdigris", (0.043, 0.069, 0.052), 0.66, 0.38)
water = surface("Pump water", (0.119, 0.168, 0.171), 0.137, 0.32)

verts = []
faces = []
uvs = []
groups = []
face_mats = []
materials = []


def grid(rows, cols, point, mat, invert=False):
    start = len(verts)
    for i in range(rows + 1):
        for j in range(cols + 1):
            u, v = i / rows, j / cols
            p, w, uv = point(u, v)
            p.z = max(0.0006, p.z)
            verts.append(p * size)
            groups.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                idx = start + i * (cols + 1) + j
                q = (idx, idx + 1, idx + cols + 2, idx + cols + 1)
                faces.append(q[::-1] if invert else q)
                m = mat(u, v) if callable(mat) else mat
                if m not in materials:
                    materials.append(m)
                face_mats.append(materials.index(m))


def tube(curve, radius, w, mat, n=14, m=8):
    basis = []
    for i in range(n + 1):
        u = i / n
        d = (curve(u + 0.0001) - curve(u - 0.0001)).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        basis.append((a, b))

    def pt(u, v):
        a, b = basis[round(u * n)]
        return curve(u) + radius(u) * (a * cos(tau * v) + b * sin(tau * v)), w, (u, v)

    grid(n, m, pt, mat)


def radial(a, b, theta):
    return a * cos(theta) + b * sin(theta)


def radius(t):
    return (
        0.145
        + 0.013 * sin(t * 1.69)
        + 0.012 * sin(t * 0.68)
        + 0.035 * ease((t - 17) / 4)
        - 0.043 * (1 - ease(t / 0.91))
        - 0.004 * ease((t - 24) / 2)
    )


def skin_point(t, angle):
    a, b, d = frame(t)
    n = radial(a, b, angle)
    phase = t * 4.42 + 0.136 * sin(angle * 4 + t * 2) + 0.057 * sin(11 * angle + 2 * t)
    r = (
        radius(t)
        + 0.0032 * sin(tau * phase)
        + 0.0014 * sin(39 * angle + t * 17)
        + 0.0041 * sin(3 * angle + t)
    )
    r += 0.005 * (1 - ease(t / 0.98)) * sin(11 * angle + 0.9 * t)
    pos = spline(t) + r * n
    pos.z = max(0.0006, pos.z)
    return pos


def hide(u, v):
    t = u * end
    return skin_point(t, tau * v), weights(t), (u, v)


grid(end * steps, 80, hide, skin)

# Rear puckering narrows into a closed star.
A, B, D = frame(0)


def pucker(u, v):
    n = radial(A, B, tau * v)
    p = skin_point(0, tau * v).lerp(path[0], u)
    p -= D * (0.032 + 0.015 * cos(11 * tau * v + 0.64 * u)) * sin(pi * u)
    p += D * 0.031 * u * u
    return p, weights(0), (u, v)


grid(20, 80, pucker, lambda u, v: lip if u < 0.66 else gullet, True)

# Triradiate flared funnel, pleated throat and recurved crown of teeth.
A, B, D = frame(end)
origin = path[-1]
maw = rigid("Maw")


def gape(theta):
    return 1 + 0.236 * cos(3 * theta + 0.65) + 0.092 * sin(2 * theta)


def mouth(u, theta):
    n = radial(A, B, theta)
    r = (0.167 + 0.006 * u + 0.014 * sin(pi * u)) * (1 + (gape(theta) - 1) * u)
    return origin + n * r + D * (0.092 * u + 0.041 * sin(3 * theta + 0.24) * u)


def funnel(u, v):
    theta = tau * v
    p = mouth(u, theta)
    p += (skin_point(end, theta) - mouth(0, theta)) * (1 - u)
    p += (
        radial(A, B, theta)
        * (0.004 * sin(theta * 34 + 2 * u) + 0.003 * sin(34 * u))
        * sin(pi * u)
    )
    w = ease(u)
    return p, (("Head", 1 - w), ("Maw", w)), (0.842 + 0.112 * u, v)


grid(22, 100, funnel, lambda u, v: skin if u < 0.49 else lip)


def throat(u, v):
    theta = tau * v
    n = radial(A, B, theta)
    p = mouth(1, theta).lerp(origin - D * 0.127, u)
    p += n * (0.006 * sin(43 * theta + 1.6 * u) - 0.026) * sin(pi * u)
    return p, maw, (u, v)


grid(26, 100, throat, lambda u, v: lip if u < 0.065 else gullet if u < 0.43 else black)
for i in range(39):
    theta = tau * (i + rng.uniform(-0.09, 0.09)) / 39
    n = radial(A, B, theta)
    tip = mouth(1, theta) - D * 0.012
    length = rng.uniform(0.035, 0.063)
    width = rng.uniform(0.0065, 0.011)
    tube(
        lambda u: tip + n * (0.003 - u * length) - D * (u * u * 0.023 - 0.002),
        lambda u: width * (1 - u) ** 0.84,
        maw,
        ivory,
        10,
        9,
    )
for i in range(24):
    theta = tau * (i + 0.5) / 24
    n = radial(A, B, theta)
    tip = throat(0.154, theta / tau)[0]
    tube(
        lambda u: tip - u * n * 0.019 - D * 0.02 * u * u,
        lambda u: 0.005 * (1 - u),
        maw,
        rim,
        7,
        7,
    )


# Tapered pierced vents. Seat the dark cores inside swollen rolled rims.
def outlet(t, aim, diameter):
    a, b, d = frame(t)
    from math import atan2

    theta = atan2(aim.dot(b), aim.dot(a))
    direction = radial(a, b, theta)
    p = skin_point(t, theta)
    side = direction.cross(d)
    r = diameter

    def socket(u, v):
        tangent = d * cos(tau * v) * 0.85 + side * sin(tau * v) * 1.11
        return (
            p
            + tangent * r * (1.31 - u) * 1.02
            + direction * (0.003 + 0.005 * sin(pi * u) - 0.007 * (1 - u) ** 6),
            weights(t),
            (u, v),
        )

    grid(6, 14, socket, lambda u, v: rim if u < 0.42 else black)
    grid(
        1,
        14,
        lambda u, v: (
            p
            + 0.003 * direction
            + (d * cos(tau * v) * 0.85 + side * sin(tau * v) * 1.11) * r * 0.36 * u,
            weights(t),
            (u, v),
        ),
        black,
        True,
    )
    return p + direction * 0.006


for start, stop, aim, step in [
    (1.2, 3.55, X + 0.26 * Z, 0.52),
    (5.1, 9.8, -Y - X + 0.51 * Z, 0.43),
    (8.99, 14.7, Y + 0.2 * Z, 0.46),
    (12.7, 16.9, Z - X * 0.35, 0.65),
    (18.5, 25.39, Z - X * 0.4, 0.44),
    (18.6, 25.08, -Y - X + 0.06 * Z, 0.51),
    (17.3, 23.88, Y + 0.1 * Z, 0.59),
    (21.38, 24.95, Z + X, 0.62),
]:
    t = start
    while t < stop:
        outlet(t, aim + Z * rng.uniform(-0.11, 0.11), rng.uniform(0.008, 0.019))
        t += step * rng.uniform(0.79, 1.13)
for i, t in enumerate([5.22, 5.59, 6.08, 6.95, 7.41]):
    p = outlet(t, -Y - X * 0.29 - Z * 0.22, 0.018)
    w = weights(t)
    flow = p.z - 0.022

    def stream(u):
        return p + V((0.002 * sin(16 * u + i), -0.015 * (1 - exp(-8 * u)), -flow * u))

    tube(
        stream,
        lambda u: 0.0029 + 0.0068 * exp(-8 * u) + 0.0013 * cos(13 * u),
        w,
        water,
        22,
        7,
    )
    bulb = stream(1)
    tube(
        lambda u: bulb + Z * (u - 0.5) * 0.019,
        lambda u: 0.0055 * sin(pi * u) ** 0.67,
        w,
        water,
        10,
        8,
    )


# Narrow jets draining from the elevated arch. Their roots travel with the
# weighted skin, but the water hangs downward through the snapping turn.
jets = []
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for j, t in enumerate((19.44, 20.52, 21.09, 21.53, 22.04, 22.59, 23.46, 24.25)):
    label = f"Jet.{j}"
    pos = outlet(t, -Y - X * 0.8 - Z * 0.45, 0.017)
    bone = rig.data.edit_bones.new(label)
    bone.head = pos * size
    bone.tail = bone.head + 0.018 * Z
    bone.parent = rig.data.edit_bones["Root"]
    jets.append((t, pos, label))
    distance = rng.uniform(0.079, 0.163)

    def jet(u):
        return pos + V((-0.009 * sin(u * pi), -0.012 * sin(u * pi / 2), -u * distance))

    tube(
        jet,
        lambda u: 0.0038 + 0.005 * exp(-8 * u) + 0.0016 * cos(16 * u),
        rigid(label),
        water,
        20,
        7,
    )
    center = jet(1)
    tube(
        lambda u: center + Z * (u - 0.5) * 0.024,
        lambda u: 0.006 * sin(pi * u) ** 0.68,
        rigid(label),
        water,
        10,
        8,
    )
bpy.ops.object.mode_set(mode="OBJECT")

# Beading along the top follows the hide rather than the hanging jets.
for j in range(187):
    t = rng.uniform(5.1, 25.63)
    angle = rng.uniform(0, tau)
    pos = skin_point(t, angle)
    if pos.z < 0.102:
        continue
    n = radial(*frame(t)[:2], angle)
    r = rng.uniform(0.002, 0.0078)
    tube(
        lambda u: pos + n * r * u,
        lambda u: r * sqrt(1 - u * u),
        weights(t),
        water,
        6,
        6,
    )

# Split brass cuff. Build the inner wall and broken faces as well as the rim.
band = rigid("Collar")
cb = Z - cd * Z.dot(cd)
cb.normalize()
ca = cb.cross(cd)


def cuff(x, r, theta):
    return (
        collar
        + x * cd
        + r
        * (1 + 0.012 * sin(7 * theta) + 0.009 * cos(12 * theta))
        * radial(ca, cb, theta)
    )


def plate(a0, a1, x0, x1, r0, r1, mat):
    def shell(x, r, v):
        angle = a0 + (a1 - a0) * v
        return cuff(x, r, angle), band, (x, v)

    n = max(3, int((a1 - a0) * 21))
    grid(1, n, lambda u, v: shell(x0 + (x1 - x0) * u, r1, v), mat)
    grid(1, n, lambda u, v: shell(x0 + (x1 - x0) * u, r0, v), oxide, True)
    for x in (x0, x1):
        grid(1, n, lambda u, v: shell(x, r0 + (r1 - r0) * u, v), mat, x == x1)
    for v in (0, 1):
        grid(
            1,
            1,
            lambda u, s: shell(x0 + (x1 - x0) * u, r0 + (r1 - r0) * s, v),
            oxide,
            v == 1,
        )


for i in range(14):
    a = 0.255 + i * (tau - 0.58) / 14
    b = 0.255 + (i + 1) * (tau - 0.58) / 14 - 0.004
    plate(a, b, -0.105, 0.108, 0.145, 0.172, brass if i % 5 else oxide)
    for x in (-0.093, 0.078):
        plate(a, b, x, x + 0.019, 0.17, 0.18, gold if i % 4 else brass)
    r = (a + b) * 0.5
    normal = radial(ca, cb, r)
    for x in (-0.045, 0.039):
        p = cuff(x, 0.171, r)
        tube(
            lambda u: p + normal * 0.009 * u,
            lambda u: 0.012 * (1 - 0.27 * u),
            band,
            oxide,
            4,
            9,
        )
        tube(
            lambda u: p + normal * (0.008 + 0.004 * u),
            lambda u: 0.009 * (1 - u**4),
            band,
            gold,
            5,
            10,
        )
    for j in range(8):
        angle = r + rng.uniform(-0.156, 0.156)
        p = cuff(rng.uniform(-0.053, 0.049), 0.171, angle)
        n = radial(ca, cb, angle)
        radius = rng.uniform(0.002, 0.008)
        tube(
            lambda u: p + n * 0.003 * u,
            lambda u: radius * (1 - u * u),
            band,
            verdigris if j % 4 == 0 else oxide,
            3,
            6,
        )
for i in range(11):
    for sign in (-1, 1):
        a = 0.255 if sign == 1 else -0.325
        b = a - sign * rng.uniform(0.009, 0.175)
        x = -0.105 + 0.019 * i
        plate(
            min(a, b), max(a, b), x, x + 0.019, 0.145, 0.173, brass if i % 2 else oxide
        )
for theta in (-0.463, 1.14, 2.91):
    normal = radial(ca, cb, theta)
    p = cuff(0, 0.169, theta)
    for depth, r, m in (
        (0.018, 0.042, oxide),
        (0.028, 0.034, gold),
        (0.041, 0.023, brass),
    ):
        tube(lambda u: p + normal * depth * u, lambda u: r * (1 - u**9), band, m, 9, 14)
    lateral = cd.cross(normal)
    p += normal * 0.04
    tube(
        lambda u: p
        + lateral * (0.038 * sin(tau * u))
        + normal * (0.038 * cos(tau * u) + 0.028),
        lambda u: 0.006,
        band,
        brass,
        22,
        8,
    )

mesh = bpy.data.meshes.new("Water-pierced hide")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Pump Leech", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, face_mats):
    f.material_index = i
    f.use_smooth = materials[i] not in (gold, brass, oxide)
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, group in enumerate(groups):
    for n, w in group:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Loop tension", "ARMATURE").object = rig

# The lower loop remains inside the cuff. A pressure wave travels away
# from it before the upper loop straightens. The lip folds on contact.
counts = dict(Idle=86, Move=36, Attack=58, Hit=16, Victory=54, Yield=44)
strike = [
    (-0.304, -0.193, 0.612),
    (-0.311, -0.347, 0.745),
    (-0.274, -0.538, 0.752),
    (-0.191, -0.74, 0.704),
    (-0.099, -0.961, 0.551),
    (-0.038, -1.192, 0.444),
    (0.012, -1.382, 0.391),
    (0.051, -1.532, 0.378),
]


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    moving = name == "Move"
    charge = beat("Attack", 0, 0.325, 0.375, 0.538)
    jump = beat("Attack", 0.359, 0.563, 0.603, 0.965)
    bite = beat("Attack", 0.535, 0.621, 0.702, 0.85)
    hit = beat("Hit", 0, 0.18, 0.245, 0.71)
    recover = beat("Hit", 0.2, 0.455, 0.484, 1)
    display = beat("Victory", 0, 0.379)
    gulp = beat("Victory", 0.31, 0.43, 0.52, 0.61) + beat(
        "Victory", 0.64, 0.72, 0.78, 0.875
    )
    limp = beat("Yield", 0.12, 0.91)
    wilt = beat("Yield", 0.02, 0.205, 0.236, 0.53)
    points = []
    scales = []
    for i, point in enumerate(path):
        lag = max(0, i - 4) * 0.011
        pulse = beat("Attack", lag, 0.185 + lag, 0.255 + lag, 0.424 + lag)
        pressure = sin(p * 2 - 0.59 * i)
        stretch = ease((i - 13) / 13)
        surge = beat(
            "Attack",
            0.292 + 0.013 * (i - 18),
            0.535 + 0.004 * (i - 18),
            0.585 + 0.006 * (i - 18),
            0.89 + 0.012 * (i - 18),
        )
        if i > 18:
            point = point.lerp(V(strike[i - 19]), surge)
        # A muscular wave ripples through the exposed arch. During Move
        # the rear sucker rocks and the anterior end searches laterally.
        w = sin(p - 0.42 * i)
        q = point.copy()
        if i < 4:
            f = (1 - i / 4) ** 2
            q += f * (
                X
                * (0.024 * w * idle + 0.134 * w * moving - 0.095 * hit + 0.06 * charge)
                + Y * (0.057 * sin(p) * moving - 0.069 * jump)
                + Z * (0.04 * (1 + w) * moving + 0.051 * hit)
            )
        if i > 9:
            q += (
                X
                * stretch
                * (
                    0.047 * sin(p - 0.4) * idle
                    + 0.144 * w * moving
                    - 0.146 * charge
                    + 0.183 * hit
                    - 0.119 * recover
                    - 0.15 * display
                    + 0.077 * gulp
                    + 0.352 * limp
                )
            )
            q += (
                Y
                * stretch
                * (
                    0.019 * pressure * idle
                    + 0.028 * cos(p) * moving
                    + 0.099 * charge
                    + 0.096 * hit
                    + 0.082 * display
                    - 0.141 * limp
                )
            )
            q += (
                Z
                * stretch
                * (
                    0.036 * sin(p) * idle
                    + 0.096 * (1 + cos(p)) * moving
                    + 0.223 * charge
                    + 0.059 * hit
                    + 0.286 * display
                    - 0.087 * gulp
                    + 0.096 * wilt
                    - 0.089 * limp
                )
            )
            q -= Z * 0.211 * limp * sin(pi * ease((i - 18) / 8))
            q += X * 0.15 * limp * sin(pi * ease((i - 18) / 8))
        r = (
            1
            + 0.019 * idle * pressure
            + 0.053 * moving * pressure
            + 0.188 * pulse
            + 0.041 * charge
            - 0.078 * jump * stretch
            + 0.064 * hit
            - 0.143 * limp
        )
        if i < 11:
            if i in (4, 5):
                r = 1 + (r - 1) * 0.32
            if i >= 5 and i <= 8:
                r = 1 + max(0, r - 1)
            q.z += max(0, r - 1) * 0.17
        points.append(q)
        scales.append(r)

    def swell(n, xyz):
        control = rig.pose.bones[n]
        control.scale = xyz
        control.keyframe_insert("scale", frame=round(t * counts[name]))

    rotations = []
    for i, n in enumerate(labels):
        q = tangent(i).rotation_difference(tangent(i, points))
        rotations.append(q)
        key(n, q, (points[i] - path[i]) * size)
        swell(n, (scales[i], 1, scales[i]))
    for j, (station, point, label) in enumerate(jets):
        root = V((0, 0, 0))
        for n, w in weights(station):
            i = labels.index(n)
            delta = point - path[i]
            d = tangent(i)
            radial = delta - d * delta.dot(d)
            root += w * (points[i] + rotations[i] @ (delta + radial * (scales[i] - 1)))
        lag = (
            0.57 * jump
            - 0.77 * bite
            + 0.23 * hit
            + 0.083 * sin(p + j) * (idle or moving)
        )
        key(label, Q(X, lag) @ Q(Y, 0.071 * sin(p + j) * moving), (root - point) * size)
        length = 1 + 0.22 * sin(2 * p + j) + 0.36 * charge - 0.43 * jump - 0.61 * limp
        swell(label, (1, length, 1))
    key(
        "Maw",
        Q(
            tangent(end),
            0.11 * sin(p) * idle
            + 0.21 * hit
            - 0.159 * charge
            + 0.216 * bite
            - 0.172 * limp,
        ),
    )
    opening = (
        0.088 * sin(p) * idle
        + 0.121 * sin(p) * moving
        + 0.29 * charge
        + 0.295 * jump
        - 0.705 * bite
        - 0.233 * hit
        + 0.27 * display
        - 0.56 * gulp
        - 0.716 * limp
    )
    swell("Maw", (1 + 0.68 * opening, 1 + 0.16 * opening, 1 + opening))
    key("Collar", Q(cd, 0.026 * charge - 0.011 * hit))


bake(rig, tuple(counts.values()), pose)
