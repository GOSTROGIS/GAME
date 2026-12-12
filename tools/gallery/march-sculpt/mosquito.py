"""Docklamp Mosquito. Gloamharbor | luminous copper, a burning wick and a torn hindwing."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 19393
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7263)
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


front = paint("Dock copper", folder / "march-concepts/docklamp_mosquito.webp")
rear = paint("Chitin", folder / "march-back-paintings/docklamp_mosquito-rear.webp")
for m in (front, rear):
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.373 if m == front else 0.518
    bs.inputs["Metallic"].default_value = 0.421 if m == front else 0.186


def tex(x, y):
    return (x / 560, 1 - y / 560)


metal = material("Brass ribs", (0.267, 0.112, 0.038))
tan = material("Silk vein", (0.321, 0.193, 0.116))
black = material("Lamp soot", (0.021, 0.013, 0.011))
rust = material("Oiled seam", (0.103, 0.042, 0.019))
gold = material("Braided wick", (0.557, 0.278, 0.089))
light = material("Eye reflection", (0.826, 0.767, 0.662))
pupil = material("Eye", (0.027, 0.016, 0.017))
iris = material("Compound eye", (0.068, 0.039, 0.034))
for m in (metal, pupil, iris, rust):
    m.roughness = 0.2
metal.metallic = 0.678


def glow(name, color, strength):
    m = material(name, color)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Emission Color"].default_value = (*color, 1)
    bs.inputs["Emission Strength"].default_value = strength
    return m


fire = glow("Hot amber", (1, 0.227, 0.026), 2.034)
spark = glow("Wick light", (1, 0.668, 0.112), 4.491)
silk = front.copy()
silk.name = "Veined silk"
silk.surface_render_method = "BLENDED"
bs = silk.node_tree.nodes["Principled BSDF"]
bs.inputs["Alpha"].default_value = 0.486
bs.inputs["Metallic"].default_value = 0.142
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


root = V((0, -0.066, 1.193))
head = V((0, -0.387, 1.172))
wick = head - Y * 0.128 - Z * 0.043
tip = wick - Y * 0.424 - Z * 0.486
abd = V((0, 0.071, 1.132))
end = V((0, 1.135, 0.518))
axis = (end - abd).normalized()
normal = X.cross(axis)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.132
joint("Head", head, head - Y * 0.107)
joint("Wick", wick, tip, "Head")
joint("Abdomen", abd, end)


def belly(t):
    return abd.lerp(end, t) + Z * 0.112 * sin(pi * t)


def radius(t):
    return smooth(
        [0.119, 0.137, 0.197, 0.226, 0.214, 0.177, 0.118, 0.052, 0.004], t * 8
    )


for j in range(6):
    q = belly(0.162 + j * 0.106)
    joint(f"Lantern.{j}", q, q + axis * 0.066, "Abdomen")
legs = {}
sides = (-1, 1)
for s in sides:
    x = X * s
    k = f".{s}"
    joint(
        "Antenna" + k,
        head + x * 0.051,
        head + x * 0.187 - Y * 0.133 + Z * 0.201,
        "Head",
    )
    joint("Palp" + k, wick + x * 0.026, wick + x * 0.063 - Z * 0.153, "Head")
    for hind in (False, True):
        label = ("Hindwing" if hind else "Wing") + k
        p = (
            root
            + x * 0.086
            + Y * (0.128 if hind else 0.033)
            + Z * (0.066 if hind else 0.127)
        )
        joint(label, p, p + x * 0.366)
        joint(label + ".Tip", p + x * 0.366, p + x * 0.611, label)
    for j in range(3):
        label = f"Leg.{j}.{s}"
        a, b, e, w = [
            V((s * u, v, h))
            for u, v, h in [
                [
                    (0.093, -0.212, 1.099),
                    (0.161, -0.324, 0.963),
                    (0.401, -0.512, 1.055),
                    (0.651, -0.701, 0.051),
                ],
                [
                    (0.117, -0.066, 1.079),
                    (0.237, -0.043, 0.939),
                    (0.579, 0.027, 1.217),
                    (0.817, 0.071, 0.051),
                ],
                [
                    (0.127, 0.061, 1.11),
                    (0.181, 0.175, 0.981),
                    (0.317, 0.416, 1.202),
                    (0.461, 0.846, 0.051),
                ],
            ][j]
        ]
        joint(label, a, b)
        joint(label + ".Femur", b, e, label)
        joint(label + ".Tibia", e, w, label + ".Femur")
        joint(label + ".Toe", w, w + x * 0.102, label + ".Tibia")
        legs[label] = (a, b, e, w, s, j)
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


body = group("Root")
face = group("Head")
back = group("Abdomen")
oval(root, X * 0.198, Y * 0.314, Z * 0.201, rear, body, 34, 23, tex(289, 155))
for i in range(7):
    t = i / 6
    p = root + Y * (0.416 * t - 0.192)
    oval(
        p,
        X * (0.151 + 0.047 * sin(t * pi)),
        Y * 0.081,
        Z * (0.167 + 0.046 * sin(t * pi)),
        rear,
        body,
        21,
        11,
        tex(275, 162),
    )
for j in range(301):
    a = rngf(-pi, pi)
    b = rngf(0.297, 2.863)
    n = V((cos(a) * sin(b), sin(a) * sin(b), cos(b)))
    p = root + V((0.197 * n.x, 0.317 * n.y, 0.201 * n.z))
    bristle(
        p,
        n * rngf(0.026, 0.089) + Y * 0.036,
        rngf(0.002, 0.006),
        body,
        rng.choice((black, black, rust, tan)),
        Z * 0.011,
    )


# Copper abdominal plates open over six successive bands of light.
def mantle(t, a, offset=0):
    return belly(t) + (X * cos(a) + normal * sin(a)) * (radius(t) + offset)


def plate(t, v):
    return (
        mantle(t, tau * v),
        back,
        tex(235 - 127 * t + 13 * cos(tau * v), 201 + 112 * t + 12 * cos(tau * v)),
    )


grid(54, 39, plate, front, True)
for j in range(6):
    u = 0.162 + j * 0.106
    label = f"Lantern.{j}"
    w = group(label)

    def lamp(t, v):
        h = u + (t - 0.5) * 0.074
        return mantle(h, v * tau, -0.009), w, (t, v)

    grid(9, 39, lamp, fire, True)
    for k in (-1, 1):
        h = u + 0.048 * k
        tube(
            lambda v: mantle(h, v * tau, 0.003),
            0.008,
            back,
            metal if k < 0 else black,
            34,
            6,
        )
    for i in range(7):
        a = tau * i / 7
        bead(mantle(u, a, 0.005), 0.009, fire, back)
for i in range(11):
    a = tau * i / 11
    tube(
        lambda t: mantle(t, a, 0.004),
        lambda t: 0.006 * (1 - t) + 0.0003,
        back,
        rust,
        37,
        5,
    )
    for j in range(5):
        u = rngf(0.326, 0.937)
        n = X * cos(a) + normal * sin(a)
        bristle(mantle(u, a), axis * 0.103 + n * 0.036, 0.004, back, black)
# A short charred braid with separate interleaved warm and pale fibres.
oval(head, X * 0.128, Y * 0.129, Z * 0.119, rear, face, 26, 18, tex(281, 156))
line(root - Y * 0.182, head, 0.086, body, black, 8, 12)
w = group("Wick")
along = (tip - wick).normalized()
for j in range(4):

    def fibre(t):
        a = j * pi / 2 + t * 27
        return (
            wick.lerp(tip, t)
            + Z * 0.038 * sin(pi * t)
            + (X * cos(a) + along.cross(X) * sin(a)) * 0.009
        )

    tube(fibre, lambda t: 0.011 - 0.006 * t, w, (gold, black, tan, rust)[j], 49, 6)
bead(tip, 0.015, fire, w)
bead(tip + along * 0.011, 0.011, spark, w)
for j in range(19):
    d = V((rngf(-0.044, 0.044), rngf(-0.061, 0.041), rngf(-0.047, 0.034)))
    bristle(tip, d, 0.0026, w, fire if j % 2 else spark)
for s in sides:
    x = X * s
    k = f".{s}"
    eye = head + x * 0.103 - Y * 0.032
    n = (x - Y * 0.54 + Z * 0.071).normalized()
    a = Z.cross(n)
    b = n.cross(a)
    oval(eye, a * 0.103, b * 0.106, n * 0.082, pupil, face, 29, 17)
    for j in range(14):
        u = 0.122 + j * 0.216
        for i in range(round(16 * sin(u))):
            v = 0.088 + (i + 0.5 * (j % 2)) * 0.192 / sin(u)
            p = (
                eye
                + a * 0.103 * cos(v) * sin(u)
                + n * 0.082 * sin(v) * sin(u)
                - b * 0.106 * cos(u)
            )
            oval(
                p,
                a * 0.008,
                b * 0.008,
                n * 0.006,
                rng.choice([iris, iris, pupil]),
                face,
                6,
                4,
            )
    bead(eye + n * 0.082 + b * 0.023, 0.009, light, face)
    bead(eye + n * 0.082 + b * 0.012 + a * 0.012, 0.004, light, face)
    oval(eye - n * 0.028, a * 0.112, b * 0.118, n * 0.031, metal, face, 19, 13)
    for j in range(3):
        p = wick + x * 0.026
        line(
            p,
            p
            + x * (0.027 + 0.01 * j)
            - Y * (0.09 - 0.024 * j)
            - Z * (0.188 - 0.024 * j),
            lambda t: 0.009 * (1 - t) + 0.0001,
            group("Palp" + k),
            rust,
            8,
            7,
            x * 0.024,
        )
    for j in (0, 1):
        w = group("Antenna" + k)

        def hair(t):
            return (
                head
                + x * (0.044 + t * (0.217 + j * 0.184))
                - Y * (0.079 + t * (0.327 - 0.093 * j))
                + Z * (0.051 + t * (0.266 - 0.14 * j) + 0.143 * sin(pi * t))
            )

        tube(hair, lambda t: 0.009 * (1 - t) ** 0.71 + 0.0006, w, black, 31, 6)
        for i in range(16):
            p = hair((i + 0.5) / 16)
            bristle(p, x * 0.024 + Z * 0.038 - Y * 0.026, 0.0028, w, tan)
            bead(p, 0.005, metal, w, 5)
    for hind in (False, True):
        label = ("Hindwing" if hind else "Wing") + k
        p = (
            root
            + x * 0.086
            + Y * (0.128 if hind else 0.033)
            + Z * (0.066 if hind else 0.127)
        )
        broken = hind and s < 0

        def weight(t):
            return mix(label, label + ".Tip", ease((t - 0.201) * 3.093))

        def sail(t, v):
            u = t * (0.63 if broken else 1)
            r = 0.154 if hind else 0.224
            chord = r * sin(pi * t) ** 0.671 * (0.47 + t)
            fringe = 1 - 0.11 * max(0, cos(49 * t)) ** 8 * v - 0.057 * sin(74 * t) * v
            point = (
                p
                + x * (u * (0.773 if hind else 1.136))
                + Y * (u * (0.741 if hind else 0.572) + chord * v * fringe)
                + Z
                * (
                    u * (-0.081 if hind else 0.443)
                    + 0.112 * sin(pi * t)
                    - v * chord * 0.393
                    + 0.009 * sin(38 * t) * v
                )
            )
            if broken:
                point -= x * 0.055 * v * sin(44 * v) * t**7
            return point, weight(t), tex(299 - 221 * t, 122 - 72 * t + 31 * v)

        grid(66, 13, sail, silk, s < 0)
        for v in (-1, -0.477, 0.146, 1):
            tube(
                lambda t: sail(t, v)[0],
                lambda t: 0.009 * (1 - t) + 0.0014,
                weight,
                black if v == -1 else metal,
                38,
                5,
            )
        for j in range(9):
            u = 0.026 + j * 0.094
            for k2 in (-1, 1):
                tube(
                    lambda t: sail(u + 0.183 * t, k2 * t)[0],
                    lambda t: 0.0041 * (1 - t) + 0.0007,
                    lambda t: weight(u + 0.183 * t),
                    tan,
                    16,
                    4,
                )
        for j in range(13):
            u = 0.244 + 0.054 * j
            bristle(sail(u, 1)[0], Y * 0.03 - Z * 0.036, 0.0024, weight(u), tan)
for label, (a, b, e, w, s, j) in legs.items():
    x = X * s
    for l, (p, q, k, r) in enumerate(
        (
            (a, b, label, 0.029),
            (b, e, label + ".Femur", 0.025),
            (e, w, label + ".Tibia", 0.017),
        )
    ):
        wt = group(k)
        d = (q - p).normalized()
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r * (1 - 0.619 * t + 0.059 * cos(43 * t)),
            wt,
            rear,
            21,
            8,
            lambda t, v: tex(293 + 11 * sin(tau * v), 193 + 59 * t),
        )
        bead(p, r * 1.14, black, wt, 11)
        for i in range(7):
            t = (i + 0.51) / 7
            c = p.lerp(q, t)
            hoop(c, d, r * (1 - 0.584 * t), r * 0.112, wt, metal)
            if l:
                bristle(
                    c + (x if i % 2 else -x) * r * 0.417,
                    d * 0.046 + x * (0.022 if i % 2 else -0.022),
                    0.0037,
                    wt,
                    black,
                )
    foot = group(label + ".Toe")
    toe = w + x * 0.059 - Z * 0.039
    bead(toe, 0.0116, black, foot)
    line(w, toe, 0.009, foot, black, 5, 6, -Z * 0.006)
    for h in sides:
        line(
            toe,
            toe + x * 0.069 + Y * h * 0.018 - Z * 0.01,
            lambda t: 0.008 * (1 - t) + 0.0006,
            foot,
            rust,
            6,
            5,
            Z * 0.007,
        )
mesh = bpy.data.meshes.new("Charred wick")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Docklamp Mosquito · Gloamharbor", mesh)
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
actor.modifiers.new("Firefly", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=88, Move=32, Attack=74, Hit=18, Victory=72, Yield=52)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def atk(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    active = name == "Attack"
    idle = sin(p) if name == "Idle" else 0
    walk = name == "Move"
    step = sin(p) * walk
    charge = atk(6, 22, 23, 32)
    leap = atk(24, 28, 38, 43)
    thrust = atk(24, 33, 33, 43)
    recoil = atk(33, 37, 38, 45)
    land = atk(40, 44, 45, 59)
    hurt = beat("Hit", 0, 0.226, 0.253, 0.937)
    rise = beat("Victory", 0.011, 0.362)
    chirp = sin(p * 3) * rise
    sink = beat("Yield", 0.027, 0.861)
    spin = (
        Q(
            Z,
            0.062 * idle
            + 0.066 * step
            - 0.167 * charge
            + 0.131 * recoil
            + 0.276 * hurt
            + 0.318 * rise
            - 0.334 * sink,
        )
        @ Q(
            X,
            -0.027 * idle
            + 0.049 * step
            - 0.186 * charge
            + 0.051 * thrust
            + 0.121 * land
            - 0.188 * hurt
            - 0.088 * rise
            + 0.189 * sink,
        )
        @ Q(Y, 0.051 * step + 0.137 * charge - 0.201 * hurt + 0.281 * sink)
    )
    shift = V(
        (
            0.048 * step + 0.063 * charge - 0.097 * hurt,
            0.041 * step
            + 0.154 * charge
            - 1.067 * thrust
            + 0.217 * hurt
            + 0.149 * sink,
            0.021 * idle
            - 0.044 * step**2
            - 0.093 * charge
            + 0.149 * leap
            - 0.281 * thrust
            - 0.153 * land
            - 0.118 * hurt
            + 0.064 * rise
            - 0.438 * sink,
        )
    )
    key("Root", spin, shift)
    key(
        "Head",
        Q(
            Z,
            0.139 * idle
            - 0.077 * step
            + 0.171 * charge
            - 0.147 * hurt
            + 0.199 * rise
            - 0.216 * sink,
        )
        @ Q(
            X,
            -0.103 * idle
            + 0.141 * step
            + 0.206 * charge
            - 0.184 * thrust
            - 0.174 * hurt
            + 0.221 * rise
            + 0.067 * chirp
            + 0.192 * sink,
        ),
    )
    key(
        "Wick",
        Q(
            X,
            0.091 * idle
            - 0.169 * step
            + 0.171 * charge
            - 0.425 * thrust
            + 0.191 * recoil
            - 0.203 * hurt
            - 0.221 * rise
            - 0.179 * sink,
        ),
    )
    key(
        "Abdomen",
        Q(
            Z,
            0.131 * idle
            + 0.163 * step
            - 0.217 * charge
            + 0.409 * recoil
            - 0.337 * hurt
            + 0.089 * rise
            + 0.286 * sink,
        )
        @ Q(
            X,
            0.068 * idle
            + 0.061 * step
            + 0.419 * charge
            + 0.218 * leap
            + 0.231 * hurt
            + 0.37 * rise
            + 0.099 * chirp
            + 0.18 * sink,
        ),
    )
    for j in range(6):
        label = f"Lantern.{j}"
        heat = atk(6 + 2 * j, 12 + 2 * j, 31 + j, 38 + 2 * j) + rise * (
            0.671 + 0.249 * chirp
        )
        key(label)
        b = rig.pose.bones[label]
        b.scale = (1 + 0.105 * heat, 1, 1 + 0.105 * heat)
        b.keyframe_insert("scale", frame=f)
    for s in sides:
        k = f".{s}"
        key(
            "Antenna" + k,
            Q(
                Z,
                s
                * (
                    0.121 * idle
                    + 0.12 * step
                    + 0.276 * charge
                    + 0.384 * leap
                    - 0.151 * hurt
                    + 0.219 * chirp
                    + 0.48 * sink
                ),
            )
            @ Q(
                X,
                0.141 * idle
                + 0.147 * step
                - 0.111 * charge
                + 0.326 * thrust
                + 0.191 * recoil
                - 0.257 * hurt
                - 0.392 * rise
                + 0.269 * sink,
            ),
        )
        key(
            "Palp" + k,
            Q(
                Y,
                s
                * (
                    0.226 * idle
                    + 0.254 * step
                    + 0.471 * charge
                    - 0.243 * leap
                    + 0.157 * hurt
                    + 0.219 * chirp
                    + 0.741 * sink
                ),
            ),
        )
        for hind in (False, True):
            label = ("Hindwing" if hind else "Wing") + k
            pulse = 8 if walk else 4
            buzz = sin(p * pulse + 0.18 * s - 0.374 * hind) * (
                0.058 if name == "Idle" else 0.296 if walk else 0
            )
            flutter = sin(f * 2.227 + 0.074 * s - 0.529 * hind)
            wing = (
                buzz
                + flutter
                * (
                    0.203 * charge
                    + 0.587 * leap
                    + 0.19 * land
                    + 0.117 * hurt
                    + 0.356 * rise
                )
                + 0.246 * charge
                + 0.143 * rise
                - 0.227 * sink
            )
            key(
                label,
                Q(
                    Z,
                    s
                    * (
                        0.103 * idle
                        + 0.176 * step
                        + 0.127 * charge
                        + 0.247 * leap
                        + 0.18 * hurt
                        + 0.359 * sink
                    ),
                )
                @ Q(Y, -s * wing),
            )
            key(label + ".Tip", Q(Y, s * (wing * 0.541 + 0.119 * leap + 0.166 * sink)))
    for label, (a, b, e, w, s, j) in legs.items():
        phase = p + (pi if s * (-1) ** j < 0 else 0)
        stride = max(0, sin(phase)) ** 2 * walk
        target = w + V(
            (
                s * (0.037 * stride - 0.077 * leap + 0.045 * land + 0.13 * sink),
                0.167 * cos(phase) * walk - 0.91 * thrust + 0.218 * leap,
                0.157 * stride + (0.329 - 0.038 * j) * leap,
            )
        )
        start = root + shift + spin @ (a - root)
        upper = Q(Y, -s * (0.134 * step + 0.291 * leap + 0.186 * hurt + 0.23 * sink))
        # Select the coxa direction inside the reachable annulus of the
        # femur and tibia. The whole leg stays connected through compression.
        u, v = e - b, w - e
        c = b - a
        reach = target - start
        axis = reach.normalized()
        desired = upper @ c.normalized()
        angle = axis.dot(desired)
        base = reach.length_squared + c.length_squared
        den = 2 * reach.length * c.length
        near = (base - (abs(u.length - v.length) + 0.0003) ** 2) / den
        far = (base - (u.length + v.length - 0.0003) ** 2) / den
        alpha = max(-1, min(1, min(near, max(far, angle))))
        offset = (desired - axis * angle).normalized()
        upper = c.rotation_difference(axis * alpha + offset * (1 - alpha**2) ** 0.5)
        axis = reach - upper @ c
        unit = axis.normalized()
        slip = unit * (
            min(0, axis.length - abs(u.length - v.length) - 0.0001)
            + max(0, axis.length - u.length - v.length + 0.0001)
        )
        if slip.length > 0.001:
            print("Slip", name, f, label, slip.length)
        axis -= slip
        key(label, spin.inverted() @ upper)
        bias = u.normalized() - v.normalized()
        bend = (bias - unit * unit.dot(bias)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        joint = unit * length + bend * max(0, u.length_squared - length**2) ** 0.5
        thigh = u.rotation_difference(joint)
        shin = v.rotation_difference(axis - joint)
        key(label + ".Femur", upper.inverted() @ thigh, upper.inverted() @ slip)
        key(label + ".Tibia", thigh.inverted() @ shin)
        key(label + ".Toe", shin.inverted() @ Q(X, 0.283 * leap))


bake(rig, tuple(counts.values()), pose)
