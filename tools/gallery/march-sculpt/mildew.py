"""Mildew Lantern. Hearthmere Underways | night-green gills and double-pulse bell."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 88268
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(23841)
tau = 2 * pi


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def smooth(line, t):
    n = len(line) - 1
    i = max(0, min(n - 1, int(t)))
    a, b, c, d = [line[min(n, max(j, 0))] for j in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


verts = []
weights = []
uvs = []
faces = []
indices = []
materials = []


def group(n):
    return ((n, 1),)


def mix(n, m, t):
    return ((n, 1 - t), (m, t))


def grid(rows, cols, sample, mat, reverse=False):
    base = len(verts)
    if mat not in materials:
        materials.append(mat)
    index = materials.index(mat)
    for i in range(rows + 1):
        for j in range(cols + 1):
            p, w, uv = sample(i / rows, j / cols)
            verts.append(p)
            weights.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


def oval(p, x, y, z, mat, w, n=14, m=9, patch=(0.453, 0.357)):
    def at(u, v):
        a = tau * v
        point = p + sin(u * pi) * (x * cos(a) + y * sin(a)) - z * cos(u * pi)
        return (
            point,
            w,
            (
                patch[0] + 0.033 * cos(a) * sin(pi * u),
                patch[1] + 0.028 * sin(a) * sin(pi * u) + 0.041 * (u - 0.5),
            ),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def tube(curve, radius, w, mat, n=10, k=6, texture=None):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (curve(min(1, u + 0.0001)) - curve(max(0, u - 0.0001))).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def at(u, v):
        a, b = frames[round(u * n)]
        r = radius(u) if callable(radius) else radius
        weight = w(u) if callable(w) else w
        coords = texture(u, v) if texture else (u, v)
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, coords

    grid(n, k, at, mat)


front = paint("Sclerotium", folder / "march-concepts/mildew_lantern.webp")
rear = paint(
    "Mottled mycelium", folder / "march-back-paintings/mildew_lantern-rear.webp"
)


def tex(x, y):
    return (x / 560, 1 - y / 560)


def luminous(name, col, alpha, glow):
    m = material(name, col)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = 0.353
    if alpha < 1:
        m.surface_render_method = "BLENDED"
        bs.inputs["Alpha"].default_value = alpha
    bs.inputs["Emission Color"].default_value = (*col, 1)
    bs.inputs["Emission Strength"].default_value = glow
    return m


def curtain(src, name, a, rough):
    m = src.copy()
    m.name = name
    bs = m.node_tree.nodes["Principled BSDF"]
    m.surface_render_method = "BLENDED"
    bs.inputs["Alpha"].default_value = a
    bs.inputs["Roughness"].default_value = rough
    return m


def matte(m, r):
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.281
    bs.inputs["Roughness"].default_value = r


matte(rear, 0.472)
matte(front, 0.371)
membrane = curtain(front, "Spore skin", 0.751, 0.41)
frill = curtain(rear, "Spongy mantle", 0.619, 0.447)
film = luminous("Olive veil", (0.177, 0.228, 0.047), 0.471, 0.089)
cord = material("Ochre hypha", (0.331, 0.196, 0.049))
spore = luminous("Sporelight", (0.714, 0.917, 0.191), 1, 1.139)
gold = luminous("Luminous beads", (0.829, 0.559, 0.193), 1, 0.933)
silk = luminous("Luminous threads", (0.637, 0.451, 0.119), 1, 0.268)
roe = luminous("Lantern roe", (0.394, 0.602, 0.112), 0.549, 0.312)
core = luminous("Luciferin", (0.491, 0.834, 0.084), 1, 0.827)
rot = material("Dead moss", (0.106, 0.069, 0.023))
fungus = material("Mycelium", (0.269, 0.206, 0.092))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = V((0, 0, 0))
bones["Root"].tail = Z * 0.211


def joint(n, a, b, parent="Root"):
    j = bones.new(n)
    j.head = a
    j.tail = b
    j.parent = bones[parent]


root = V((0, 0, 1.878))
head = root + Z * 0.053
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.137
joint("Head", head, head + Z * 0.221)
joint("Brim", root, root - Z * 0.092)
joint("Phosphor", root, root + Z * 0.113)
arms = {}
for i in range(20):
    broad = i < 5
    a = tau * (i / 5 if broad else (i - 5 + 0.197) / 15)
    d = X * sin(a) - Y * cos(a)
    length = (
        [1.628, 1.307, 1.563, 1.245, 1.491][i] if broad else rng.uniform(0.931, 1.649)
    )
    p = root + d * (0.107 if broad else 0.247 + 0.068 * sin(i)) + Z * 0.041
    count = 7 if broad else 5
    parent = "Root"
    for j in range(count):
        label = f"Hypha.{i}.{j}"
        joint(
            label,
            p - Z * (j * length / count),
            p - Z * ((j + 1) * length / count),
            parent,
        )
        parent = label
    arms[i] = p, length, count, d, a
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


def bead(p, r, m, w, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(p, q, r, w, m, steps=1, l=5, arc=Z * 0):
    tube(lambda t: p.lerp(q, t) + arc * sin(pi * t), r, w, m, steps, l)


def bristle(p, d, r, w, m, curve=-Z * 0.006):
    line(p, p + d, lambda t: r * (1 - t) ** 1.58 + 0.00009, w, m, 3, 4, curve)


def hoop(p, d, r, t, w, m):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    tube(lambda u: p + r * (a * cos(tau * u) + b * sin(tau * u)), t, w, m, 17, 6)


def radial(a):
    return X * cos(a) + Y * sin(a)


def lid(t, a):
    phase = 19 * a + 0.687 * sin(3 * a + 2 * t) + 0.554 * t
    ripple = (
        0.027 * cos(phase) + 0.014 * sin(phase * 2 + 0.672) + 0.006 * cos(phase * 3)
    )
    spread = smooth([0, 0.255, 0.434, 0.559, 0.706, 0.836, 0.814], 6 * t)
    r = spread + (ripple + 0.047 * cos(4 * a)) * t
    h = smooth([0.516, 0.485, 0.393, 0.297, 0.211, 0.063, -0.026], 6 * t)
    h += t * (0.064 * cos(3 * a + 0.327) + 0.041 * sin(5 * a) + ripple * 2.06)
    return root + radial(a + 0.091 * t) * r + Z * h + X * 0.093 * (1 - t)


def top(t):
    return mix("Head", "Brim", ease((t - 0.272) / 0.647))


def pore(t, a):
    return tex(309 + 126 * t * cos(a), 27 + 114 * t + 14 * sin(2 * a) * t)


grid(32, 192, lambda t, v: (lid(t, tau * v), top(t), pore(t, tau * v)), membrane, True)
grid(
    19,
    119,
    lambda t, v: (
        lid(0.812 * t, tau * v) - 0.027 * Z,
        top(0.812 * t),
        pore(0.812 * t, tau * v),
    ),
    front,
    True,
)
tube(lambda t: lid(1, t * tau), 0.0054, top(1), cord, 224, 6)
for i in range(19):
    a = tau * i / 19
    tube(
        lambda t: lid(t, a - 0.033 * t), lambda t: 0.0078 * t + 0.0003, top, cord, 32, 6
    )
    for k in range(3):
        u = 0.209 + k * 0.232 + 0.021 * cos(i)
        tube(
            lambda t: lid(u + 0.262 * t, a - 0.133 * t),
            lambda t: 0.0027 * (1 - t) + 0.0002,
            lambda t: top(u + 0.262 * t),
            silk,
            14,
            5,
        )
    # Under each lobe there is a folded gill with a swollen bioluminescent vesicle.
    d = radial(a)
    tangent = Z.cross(d)
    p = lid(0.951, a) - d * 0.105 - Z * 0.022
    oval(p, d * 0.121, tangent * 0.119, Z * 0.098, roe, top(0.931), 19, 14)
    oval(p - Z * 0.044, d * 0.046, tangent * 0.051, Z * 0.033, spore, top(0.931), 11, 7)
    for j in range(3):

        def gill(t, v):
            ang = a + 0.096 * (j - 1) + 0.041 * sin(t * 9)
            q = (
                root.lerp(p, t)
                + radial(ang) * 0.035
                + Z * (0.189 - 0.279 * v) * sin(pi * t) ** 0.494
            )
            return (
                q + tangent * (j - 1) * 0.071 * t,
                top(t),
                tex(283 + 47 * t, 91 + 17 * v),
            )

        grid(16, 6, gill, frill)
        tube(lambda t: gill(t, 1)[0], 0.0031, top, silk, 14, 4)
    for j in range(2):
        q = lid(1, a + 0.079 * j)
        r = q - Z * rngf(0.046, 0.188)
        line(q, r, 0.0024, top(1), silk, 5, 4, d * 0.009)
        oval(
            r,
            X * 0.007,
            Y * 0.007,
            Z * 0.015,
            gold if i % 3 == 1 else cord,
            top(1),
            8,
            5,
        )
# Fruiting bodies collect in clumps rather than evenly over all ridges.
for i in range(47):
    t = rngf(0.064, 0.921)
    a = rngf(0, tau)
    p = lid(t, a)
    w = top(t)
    for j in range(8):
        q = p + X * rngf(-0.031, 0.031) + Y * rngf(-0.031, 0.031)
        r = rngf(0.009, 0.022)
        oval(q, X * r, Y * r, Z * r * 1.174, rot if j % 3 else fungus, w, 7, 5)
        if j % 3 == 0:
            line(q, q + Z * r * 1.671, 0.003, w, fungus)
            bead(q + Z * r * 1.672, r * 0.481, cord, w, 6)
w = group("Phosphor")
oval(root - Z * 0.042, X * 0.221, Y * 0.221, Z * 0.236, core, w, 28, 17)
for j in range(15):
    a = tau * j / 15
    q = root + radial(a) * 0.213 - Z * 0.149
    oval(q, X * 0.066, Y * 0.066, Z * 0.116, roe, w, 11, 8)
    oval(q - Z * 0.035, X * 0.029, Y * 0.029, Z * 0.062, gold, w, 9, 6)
    # Small ducts press up through the cap in two distinct waves of light.
    n = radial(a)
    for r, h in (
        (0.147, 0.309),
        (0.214, 0.276),
        (0.289, 0.233),
        (0.362, 0.186),
        (0.457, 0.132),
    ):
        p = root + n * r + Z * (h-.019) + X * 0.052
        oval(p, n * 0.054, Z.cross(n) * 0.016, Z * 0.026, core, w, 9, 6)
# Five long oral veils surrounded by thirty fine glimmering feelers.
for i, (p, length, count, d, a) in arms.items():
    b = Z.cross(d)

    def weight(t):
        h = max(0, min(count - 1, t * count - 0.5))
        k = min(int(h), count - 2)
        return mix(f"Hypha.{i}.{k}", f"Hypha.{i}.{k+1}", h - k)

    def axis(t):
        return (
            p
            - Z * length * t
            + (0.027 + 0.053 * t)
            * (d * sin(13 * t + i) + b * sin(11 * t + a))
            * sin(pi * t)
            + d * 0.046 * t
        )

    if i < 5:
        tube(axis, lambda t: 0.021 * (1 - t) + 0.0009, weight, silk, 47, 7)
        for side in (-1, 1):

            def ruffle(t, v):
                ang = a + 8.663 * t + side * (0.431 + 0.872 * v) + 0.123 * sin(t * 19)
                out = radial(ang)
                width = (0.139 + 0.048 * cos(17 * t + a)) * (1 - t) ** 0.448
                bias = sin(43 * t + a + v)
                q = (
                    axis(t)
                    + out * width * v * (1 + 0.333 * bias)
                    + Z * v * width * 0.38 * cos(37 * t + 0.872 * v)
                )
                return (
                    q,
                    weight(t),
                    tex(279 + 19 * v + 16 * cos(a + t * 11), 163 + 199 * t),
                )

            grid(77, 9, ruffle, frill if side > 0 else film, side > 0)
            tube(
                lambda t: ruffle(t, 1)[0],
                lambda t: 0.0033 * (1 - t) + 0.0003,
                weight,
                cord,
                81,
                5,
            )
            for j in range(12):
                t = 0.029 + 0.078 * j
                bead(ruffle(t, 1)[0], 0.0062, spore if j % 3 else gold, weight(t), 6)
    else:
        for side in (-1, 1):

            def thread(t):
                return (
                    axis(t)
                    + b * 0.053 * side * sin(14 * t + i)
                    + d * 0.046 * side * (sin(t * 17) + 0.5)
                )

            tube(
                thread,
                lambda t: 0.0037 * (1 - t) + 0.0013,
                weight,
                silk if side > 0 else cord,
                46,
                5,
            )
            for j in range(4):
                t = 0.126 + j * 0.219
                bead(thread(t), 0.0057, spore if j % 2 else cord, weight(t), 7)
            q = thread(1)
            oval(
                q,
                X * 0.012,
                Y * 0.012,
                Z * 0.022,
                gold if i % 2 else spore,
                weight(1),
                11,
                7,
            )
mesh = bpy.data.meshes.new("Glowcap")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Mildew Lantern · Hearthmere Underways", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = True
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Fruiting body", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=112, Move=48, Attack=92, Hit=22, Victory=84, Yield=62)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    drift = name == "Idle"
    swim = name == "Move"
    sway = drift * sin(p)
    pump = sin(2 * p) * drift + swim * cos(p)
    first = atk(2, 11, 11, 19)
    second = atk(19, 28, 28, 36)
    pulse = first + second
    tuck = atk(26, 35, 35, 41)
    cast = atk(35, 44, 44, 64)
    returnflow = atk(46, 58, 61, 86)
    recoil = beat("Hit", 0, 0.229, 0.294, 0.772)
    shock = beat("Hit", 0.128, 0.471, 0.533, 0.983)
    high = beat("Victory", 0.036, 0.381)
    blossom = beat("Victory", 0.256, 0.493, 0.832, 0.991)
    swell = high * sin(3 * p)
    fall = beat("Yield", 0.102, 0.931)
    fold = beat("Yield", 0, 0.586)
    spin = (
        Q(
            Z,
            0.176 * sway
            + 0.169 * swim * sin(p)
            - 0.112 * tuck
            + 0.414 * recoil
            + 0.834 * high
            - 0.415 * fall,
        )
        @ Q(
            X,
            0.036 * pump
            - 0.121 * swim
            - 0.137 * pulse
            + 0.083 * tuck
            + 0.321 * cast
            - 0.154 * returnflow
            + 0.184 * shock
            + 0.176 * swell
            + 0.247 * fall,
        )
        @ Q(
            Y,
            0.111 * sway
            + 0.153 * swim * sin(p)
            + 0.194 * first
            - 0.137 * second
            + 0.367 * recoil
            + 0.614 * fall,
        )
    )
    shift = V(
        (
            0.146 * sway
            + 0.167 * swim * sin(p)
            + 0.087 * first
            - 0.091 * second
            - 0.133 * recoil
            + 0.144 * fall,
            0.064 * pump
            + 0.171 * tuck
            - 0.678 * cast
            + 0.221 * recoil
            + 0.144 * blossom
            - 0.173 * fall,
            0.066 * pump
            + 0.067 * sway
            + 0.126 * pulse
            + 0.074 * tuck
            - 0.434 * cast
            + 0.132 * returnflow
            + 0.193 * recoil
            - 0.061 * shock
            + 0.226 * high
            + 0.094 * swell
            - 0.749 * fall,
        )
    )
    key("Root", spin, shift)
    key(
        "Head",
        Q(
            Y,
            0.051 * pump
            - 0.117 * pulse
            - 0.146 * recoil
            + 0.186 * swell
            - 0.184 * fall,
        ),
        Z
        * (
            0.021 * pump
            - 0.066 * pulse
            + 0.104 * tuck
            - 0.103 * cast
            + 0.176 * high
            - 0.217 * fall
        ),
    )
    key(
        "Brim",
        Q(
            X,
            0.071 * pump
            + 0.152 * pulse
            - 0.131 * tuck
            - 0.046 * cast
            + 0.196 * shock
            + 0.183 * swell
            - 0.158 * fall,
        ),
    )
    key(
        "Phosphor",
        Q(
            Z,
            0.148 * pump
            - 0.616 * pulse
            + 0.204 * cast
            + 0.217 * recoil
            + 0.343 * swell
            + 0.144 * fall,
        ),
        Z * (0.018 * pump - 0.047 * pulse + 0.097 * tuck - 0.059 * high + 0.032 * fall),
    )

    def inflate(bone, width, height):
        b = rig.pose.bones[bone]
        b.scale = (width, height, width)
        b.keyframe_insert("scale", frame=round(counts[name] * t))

    spread = (
        0.074 * pump
        + 0.178 * pulse
        - 0.251 * tuck
        + 0.193 * cast
        - 0.136 * returnflow
        - 0.196 * recoil
        + 0.141 * shock
        + 0.251 * blossom
        + 0.079 * swell
        + 0.106 * fall
    )
    inflate("Head", 1 + 0.391 * spread, 1 - 0.236 * spread - 0.571 * fall)
    inflate("Brim", 1 + spread, 1 - 0.719 * spread - 0.389 * fall)
    glow = (
        0.417
        + 0.054 * pump
        + 1.061 * pulse
        - 0.257 * tuck
        + 0.317 * cast
        - 0.197 * recoil
        + 0.615 * blossom
        + 0.134 * swell
        - 0.389 * fall
    )
    inflate("Phosphor", glow, glow)
    for i, (point, length, count, d, a) in arms.items():
        parent = spin
        for j in range(count):
            u = (j + 0.5) / count
            phase = (p if drift else 2 * p) - u * 4.137 + 0.679 * i
            wave = sin(phase) * (swim or drift)
            # The bell fires twice, but only the second pulse rolls the tips back.
            puff = atk(3 + 3 * u, 12 + 3 * u, 12 + 3 * u, 20 + 3 * u) + atk(
                21, 27 + 2 * u, 28 + 2 * u, 35
            )
            pull = atk(26 + 2 * u, 33 + 2 * u, 35, 40 + 2 * u)
            lash = atk(35 + 2 * u, 41 + 3 * u, 44.01, 55 + 9 * u)
            eddy = atk(48 + 3 * u, 59 + 4 * u, 62 + 4 * u, 81 + 6 * u)
            startle = beat(
                "Hit",
                0.156 * u,
                0.247 + 0.132 * u,
                0.337 + 0.146 * u,
                0.777 + 0.223 * u,
            )
            bend = 0.206 + 0.168 * cos(5 * u + a) + 0.134 * wave
            bend += 0.364 * puff + 0.604 * startle + 0.527 * blossom + 0.107 * swell
            bend += fold * (0.449 + 1.681 * u**1.297)
            lift = (
                d * bend
                + X * (0.107 * wave + 0.091 * sway)
                + Y * (0.232 * swim + 0.051 * pump + 0.244 * eddy)
            )
            # Curl the lower half back toward the crown. The arc length is
            # conserved, as is the delay along every hanging strand.
            retreat = Q(Z, 1.36 * u) @ d * (0.129 + 2.739 * u**1.332)
            lift = lift.lerp(retreat, pull)
            target = Q(Z, 0.939 * d.x + 0.237 * sin(2 * a)) @ (-Y)
            lift = lift.lerp(
                target * (0.927 + 0.398 * u if i < 5 else 0.816 + 0.315 * u), lash
            )
            direction = (
                Q(Z.cross(lift).normalized(), -lift.length) @ (-Z)
                if lift.length
                else -Z
            )
            absolute = (-Z).rotation_difference(direction) @ Q(
                Z,
                0.316 * wave
                + 0.211 * puff
                + 0.783 * pull
                + 0.549 * lash
                + 0.176 * startle
                + 0.487 * blossom
                + 0.549 * fold,
            )
            key(f"Hypha.{i}.{j}", parent.inverted() @ absolute)
            parent = absolute


bake(rig, tuple(counts.values()), pose)
