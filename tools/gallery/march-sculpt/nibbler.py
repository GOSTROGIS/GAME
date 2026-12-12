"""Margin Nibbler. Paper ruff, ink whiskers and articulated ringed tail."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 37085
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(6172)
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
            (patch[0] + 0.023 * cos(a), patch[1] + 0.019 * sin(a) + 0.043 * (u - 0.5)),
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


F, R = -Y, X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 510, 1 - y / 510


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Abbey fur", folder / "march-concepts/margin_nibbler.webp")
back = paint("Reverse fur", folder / "march-back-paintings/margin_nibbler-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Oil-black pelt", (0.014, 0.011, 0.012))
umber = material("Sable", (0.039, 0.022, 0.019))
gloss = material("Blue guard hair", (0.049, 0.044, 0.059))
chestnut = material("Ear", (0.098, 0.051, 0.033))
rust = material("Cinnamon", (0.16, 0.096, 0.061))
mink = material("Mink", (0.218, 0.153, 0.104))
silt = material("Cream", (0.379, 0.276, 0.187))
ivory = material("Quill", (0.541, 0.439, 0.342))
honey = material("Brown iris", (0.194, 0.093, 0.027))
jet = material("Cornea", (0.005, 0.003, 0.002))
shine = material("Droplet", (0.568, 0.497, 0.394))
for m in (front, back, seal, gloss, charcoal, jet, honey, ink, shine):
    value = 0.156 if m in (jet, honey, ink, shine) else 0.442
    m.roughness = value
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = value


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)


def lock(p, q, r, d, w, m):
    strand = q - p
    side = strand.cross(d).normalized()
    if side.length < 0.5:
        side = strand.orthogonal().normalized()
    twist = rng.uniform(-0.641, 0.641)

    def sample(t, v):
        f = 2 * v - 1
        width = r * (0.449 + 0.662 * sin(pi * t)) * (1 - 0.958 * t**5)
        tip = (
            p.lerp(q, t)
            + d * width * (0.44 - 0.28 * abs(f))
            + side * width * (f + twist * t)
        )
        return tip, w, (t, v)

    grid(5, 3, sample, m)


root = P(0, -0.19, 0.392)
chest = P(0, 0.122, 0.441)
neck = P(0, 0.274, 0.605)
head = P(0, 0.495, 0.746)
nose = P(0, 0.879, 0.878)
jaw = P(0, 0.6, 0.719)
tail = [
    P(*p)
    for p in [
        (0, -0.472, 0.302),
        (-0.08, -0.615, 0.146),
        (-0.234, -0.691, 0.084),
        (-0.411, -0.648, 0.076),
        (-0.53, -0.514, 0.073),
        (-0.586, -0.328, 0.072),
        (-0.581, -0.115, 0.072),
        (-0.516, 0.09, 0.072),
        (-0.49, 0.282, 0.068),
        (-0.512, 0.449, 0.068),
        (-0.585, 0.597, 0.066),
        (-0.602, 0.742, 0.063),
    ]
]
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.11


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Neck", neck, head, "Root")
joint("Head", head, nose, "Neck")
joint("Jaw", jaw, P(0, 0.825, 0.778), "Head")
for i in range(11):
    joint(f"Tail.{i}", tail[i], tail[i + 1], f"Tail.{i-1}" if i else "Root")
for s in sides:
    joint(f"Ear.{s}", head + X * s * 0.119, head + X * s * 0.203 + Z * 0.15, "Head")
    joint(f"Fan.{s}", P(0.081 * s, 0.772, 0.823), P(0.245 * s, 0.883, 0.806), "Head")
    for fore in (True, False):
        n = ("Fore." if fore else "Hind.") + str(s)
        row = (
            [
                (0.144, 0.216, 0.452),
                (0.217, 0.109, 0.246),
                (0.218, 0.338, 0.059),
                (0.25, 0.485, 0.01),
            ]
            if fore
            else [
                (0.153, -0.32, 0.386),
                (0.253, -0.092, 0.24),
                (0.249, -0.358, 0.064),
                (0.278, -0.13, 0.01),
            ]
        )
        a, k, h, q = legs[n] = [P(x * s, d, z) for x, d, z in row]
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, q, n + ".Lower")
axis = (head - neck).normalized()
up = axis.cross(X)


def radial(a):
    return X * cos(a) + up * sin(a)


for j in range(16):
    d = radial(j * tau / 16)
    joint(f"Folio.{j}", neck + d * 0.15, neck + d * 0.377 - axis * 0.06, "Neck")
bpy.ops.object.mode_set(mode="OBJECT")
hair = [charcoal, gloss, umber, chestnut, seal, rust, mink]
skin = material("Pinna", (0.25, 0.103, 0.079))
pulse = material("Inner ear", (0.161, 0.055, 0.046))
stain = material("Manuscript ink", (0.009, 0.006, 0.027))
stain.roughness = 0.196


def fuzz(p, n, drift, w, amount, k=1):
    for _ in range(amount):
        d = V([r(-0.027, 0.027) for i in range(3)]) * k
        lock(
            p + d - n * 0.009 * k,
            p + d + drift * r(0.7, 1.42) + n * r(0.007, 0.035) * k,
            r(0.002, 0.009) * k,
            n,
            w,
            rng.choice(hair),
        )


trunk = [
    (-0.568, 0.359, 0, 0),
    (-0.48, 0.375, 0.207, 0.254),
    (-0.276, 0.406, 0.271, 0.314),
    (-0.072, 0.413, 0.252, 0.311),
    (0.153, 0.441, 0.222, 0.254),
    (0.27, 0.532, 0.196, 0.212),
    (0.406, 0.665, 0.153, 0.148),
    (0.524, 0.729, 0, 0),
]


def pelt(u, v):
    d, z, w, h = profile(trunk, u)
    a = tau * v
    p = P(w * cos(a), d, z + h * sin(a))
    return (
        p,
        mix("Root", "Neck", ease((u - 0.55) / 0.358)),
        uv(110 + 37 * cos(a * 2) + 66 * u, 296 - 87 * sin(a) - 73 * u),
    )


grid(43, 48, pelt, front)
for j in range(778):
    u = r(0.056, 0.911)
    a = r(0, tau)
    p, w, _ = pelt(u, a / tau)
    if p.z > 0.217:
        fuzz(p, X * cos(a) + Z * sin(a), -F * 0.088 - Z * 0.061, w, 2)
for n, (a, k, h, q) in legs.items():
    s = int(n.split(".")[1])
    fore = n.startswith("Fore")
    w = group(n)
    d = (a - k).normalized()
    wide = 0.084 if fore else 0.131
    oval(
        (a + k) / 2,
        X * wide,
        (d.cross(X)).normalized() * wide * 1.15,
        d * ((a - k).length * 0.52 + wide * 0.72),
        back,
        w,
        24,
        16,
        (0.352, 0.534),
    )
    for j in range(60 if fore else 138):
        u = r(0.18, 0.85)
        b = r(0, tau)
        v = X * cos(b) + d.cross(X).normalized() * sin(b)
        p = a.lerp(k, u) + v * wide * 0.98
        if p.z > 0.242:
            fuzz(p, v, -d * 0.092 - Z * 0.026, w, 2, 0.81)
    low = group(n + ".Lower")
    foot = group(n + ".Foot")
    tube(
        lambda t: k.lerp(h, t),
        lambda u: wide * (0.65 - 0.414 * u),
        low,
        front,
        16,
        13,
        patch(266, 336, 19, 43),
    )
    oval(k, X * wide * 0.65, Y * wide * 0.61, Z * wide * 0.78, chestnut, low)
    oval(h, X * 0.036, Y * 0.042, Z * 0.037, pulse, foot)
    palm = h.lerp(q, 0.55)
    oval(
        palm,
        X * 0.057,
        Y * (0.081 if fore else 0.117),
        Z * 0.031,
        front,
        foot,
        18,
        10,
        (0.331, 0.212),
    )
    for j in range(-2, 3):
        a0 = palm + X * (j * 0.021) + F * 0.026
        tip = q + X * j * 0.04 + F * (0.034 - 0.013 * abs(j))
        tip.z = 0.014
        tube(
            lambda u: a0.lerp(tip, u) + Z * 0.016 * sin(pi * u),
            lambda u: 0.017 - u * 0.006,
            foot,
            skin,
            8,
            6,
        )
        tube(
            lambda u: tip + F * 0.034 * u + Z * (0.011 * sin(pi * u) - 0.0135 * u),
            lambda u: 0.0095 * (1 - u) + 0.00023,
            foot,
            ink,
            7,
            6,
        )


def tailwt(t):
    j = max(0, t * 11 - 0.5)
    i = int(j)
    return mix(f"Tail.{i}", f"Tail.{i+1}", j - i) if i < 10 else group("Tail.10")


tube(
    lambda t: path(tail, t),
    lambda u: (0.042 * (1 - u) ** 0.66 + 0.002) * (1 + 0.096 * cos(tau * 72 * u)),
    tailwt,
    front,
    432,
    14,
    patch(81, 435, 28, 17),
)
for i in range(2, 71):
    t = i / 72
    c = path(tail, t)
    d = (path(tail, t + 0.003) - path(tail, t - 0.003)).normalized()
    b = d.cross(Z).normalized()
    tube(
        lambda u: c
        + (0.042 * (1 - t) ** 0.66 + 0.002)
        * 0.942
        * (b * cos(tau * u) + b.cross(d) * sin(tau * u)),
        0.0017,
        tailwt(t),
        pulse,
        12,
        4,
    )
# Angular folded triangles of printed rag paper. Each leaf turns around
# its own crease and the inner and outer pages lift together.
paper = material("Deckle", (0.417, 0.274, 0.162))
for j in range(16):
    a = j * tau / 16
    w = group(f"Folio.{j}")
    for layer in (0, 1):
        phi = a + layer * 0.163
        normal = radial(phi)
        side = radial(phi + pi / 2)
        length = r(0.141, 0.197) + layer * 0.035
        skew = r(-0.068, 0.064)
        center = neck + axis * (0.115 - layer * 0.049)

        def paperpoint(u, v):
            fold = (1 - abs(v)) * 0.032 + (abs(v) * 2 % 1) * 0.002

            return (
                center
                + normal * (0.142 + length * u + fold * 0.562)
                + side * (v * (0.031 + u * 0.064) + skew * u * u)
                + axis * ((-0.159 - 0.038 * layer) * u**1.47 + fold + v * 0.013)
                + Z * (-0.033 * u)
            )

        def leaf(u, v):
            z = v * 2 - 1
            return paperpoint(u, z), w, uv(258 + 28 * z + 7 * u, 176 + 89 * u)

        grid(10, 8, leaf, front)
        tube(lambda u: paperpoint(u, 0), 0.0019, w, paper, 9, 4)
        tube(lambda u: paperpoint(u, -1), 0.0016, w, paper, 9, 4)
        for v in (-0.6, 0.52):
            for k in range(2, 9):
                t = k / 10 + r(-0.02, 0.02)
                if rng.random() > 0.19:
                    tube(
                        lambda u: paperpoint(t, v + (u - 0.5) * 0.49) + axis * 0.0014,
                        0.0014,
                        w,
                        stain,
                        5,
                        3,
                    )
# Slender raised muzzle, eye socket, helix and lower incisors.
face = [
    (0.401, 0.734, 0, 0),
    (0.502, 0.777, 0.144, 0.131),
    (0.576, 0.796, 0.15, 0.134),
    (0.677, 0.815, 0.128, 0.111),
    (0.759, 0.832, 0.094, 0.079),
    (0.824, 0.857, 0.063, 0.054),
    (0.88, 0.88, 0, 0),
]
hw = group("Head")


def skull(u, v):
    d, z, x, h = profile(face, u)
    a = v * tau
    return P(x * cos(a), d, z + h * sin(a)), hw, uv(296 + 114 * u, 150 - 37 * sin(a))


grid(38, 48, skull, front)
for j in range(594):
    u = r(0.147, 0.835)
    a = r(0, tau)
    pos = skull(u, a / tau)[0]
    if abs(pos.y + 0.682) < 0.076 and pos.z > 0.827:
        continue
    fuzz(pos, X * cos(a) + Z * sin(a), -F * 0.051 - Z * 0.018, hw, 2, 0.56)
oval(nose, X * 0.043, F * 0.032, Z * 0.028, pulse, hw, 18, 12)
jw = group("Jaw")
tube(
    lambda u: jaw.lerp(P(0, 0.817, 0.774), u),
    lambda u: 0.066 - 0.038 * u,
    jw,
    front,
    18,
    12,
    patch(359, 161, 19, 24),
)
for s in sides:
    ear = group(f"Ear.{s}")
    c = P(s * 0.162, 0.482, 0.886)
    a = P(-0.023 * s, 0.103, -0.019)
    b = P(0.055 * s, 0.015, 0.115)
    normal = P(s, 0.31, -0.19).normalized()

    def dish(t, v):
        sn = sin(tau * v)
        p = (
            c
            + (a * cos(tau * v) + b * sn) * t
            + normal * (0.044 * t * t - 0.026 + 0.009 * sn)
        )
        return p, ear, uv(298 + t * 19 * cos(tau * v), 131 - 21 * t * sn)

    grid(11, 38, dish, front, s < 0)
    tube(lambda u: dish(1, u)[0], 0.006, ear, skin, 38, 6)
    tube(
        lambda u: dish(0.828 - 0.683 * u, 0.12 + 0.756 * u)[0] + normal * 0.008,
        lambda u: 0.002 + 0.009 * sin(u * pi),
        ear,
        pulse,
        29,
        6,
    )
    oval(c - normal * 0.027, Z * 0.026, F * 0.027, normal * 0.008, chestnut, ear)
    eye = P(0.113 * s, 0.677, 0.859)
    oval(eye, X * 0.028, F * 0.041, Z * 0.033, ink, hw)
    oval(eye + X * 0.009 * s, X * 0.025, F * 0.033, Z * 0.028, honey, hw)
    oval(eye + X * 0.017 * s + F * 0.004, X * 0.023, F * 0.027, Z * 0.026, jet, hw)
    oval(
        eye + X * 0.038 * s + F * 0.01 + Z * 0.007,
        X * 0.004,
        F * 0.006,
        Z * 0.006,
        shine,
        hw,
        9,
        6,
    )
    tube(
        lambda u: eye
        + P(
            (0.009 + 0.019 * sin(u * pi)) * s,
            0.047 - 0.094 * u,
            0.029 * sin(u * pi) - 0.006 * u,
        ),
        lambda t: 0.002 + 0.007 * sin(pi * t),
        hw,
        chestnut,
        13,
        6,
    )
    oval(nose + P(s * 0.024, 0.018, 0.007), X * 0.008, F * 0.009, Z * 0.005, jet, hw)
    tube(
        lambda u: P(0.013 * s, 0.829 + 0.017 * sin(pi * u), 0.833 - 0.05 * u),
        lambda u: 0.014 - u * 0.004,
        hw,
        ivory,
        9,
        7,
    )
    tube(
        lambda u: P(0.014 * s, 0.814 + 0.011 * u, 0.774 + 0.035 * u),
        0.009,
        jw,
        ivory,
        7,
        6,
    )
    fan = group(f"Fan.{s}")
    for i in range(19):
        p = P(s * r(0.055, 0.087), r(0.758, 0.822), r(0.814, 0.843))
        drift = P(s * r(0.118, 0.211), r(-0.096, 0.16), r(-0.082, 0.067))
        tube(
            lambda u: p + drift * u - Z * 0.048 * u * u,
            lambda u: 0.0015 * (1 - u) + 0.00016,
            fan,
            rng.choice([gloss, ink, silt]),
            10,
            3,
        )
    for i in range(23):
        u = r(0.623, 0.916)
        p = skull(u, r(0.931, 1.065) if s == 1 else r(0.435, 0.57))[0]
        oval(p, X * 0.0025, F * 0.004, Z * 0.0025, stain, hw, 6, 4)
tube(
    lambda u: P(0.025, 0.816, 0.766 - 0.083 * u), lambda u: 0.006 - 0.004 * u, jw, stain
)
oval(P(0.025, 0.816, 0.68), X * 0.008, Y * 0.008, Z * 0.014, stain, jw)
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.754
for s in sides:
    for i in range(42):
        a = r(0.02, 0.98)
        p = P(0.113 * s, 0.677, 0.859) + P(
            (0.014 + 0.019 * sin(a * pi)) * s,
            0.053 - 0.106 * a,
            0.033 * sin(a * pi) + 0.005,
        )
        lock(
            p,
            p - F * r(0.019, 0.048) + Z * r(-0.01, 0.016),
            0.0029,
            X * s,
            hw,
            rng.choice(hair),
        )
    for i in range(150):
        p = P(s * r(0.101, 0.14), r(0.342, 0.509), r(0.684, 0.76))
        fuzz(p, X * s, -F * 0.064 - Z * 0.041, group("Neck"), 1, 0.55)
# Sink the tail root into a collar of short guard hairs.
for i in range(176):
    a = r(0, tau)
    c = P(0.106 * cos(a), -0.55, 0.362 + 0.132 * sin(a))
    fuzz(
        c,
        -F * 0.88 + X * 0.24 * cos(a),
        P(0.026 * cos(a), -0.036, -0.063),
        group("Root"),
        1,
        0.86,
    )
for n, (_, _, h, q) in legs.items():
    palm = h.lerp(q, 0.55)
    oval(
        palm - P(0, 0.018, 0.006),
        X * 0.052,
        F * 0.077,
        Z * 0.026,
        skin,
        group(n + ".Foot"),
        12,
        8,
    )
mesh = bpy.data.meshes.new("Quires and guard hair")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Margin Nibbler · Hollow Abbey", mesh)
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
actor.modifiers.new("Paper ruff", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=86, Move=28, Attack=66, Hit=17, Victory=68, Yield=49)


def pose(name, t, p, key, beat):
    f = t * counts[name]
    run = float(name == "Move")
    hit = beat("Hit", 0, 0.25, 0.31, 1)
    bow = beat("Attack", 0, 0.31, 0.346, 0.46)
    rise = beat("Victory", 0.071, 0.313, 0.659, 0.9)
    fall = beat("Yield", 0, 0.826)
    spring = beat("Attack", 25 / 66, 34 / 66, 45 / 66, 57 / 66)
    backhop = sin(pi * (f - 45) / 12) if name == "Attack" and 45 < f < 57 else 0
    air = sin(pi * (f - 25) / 17) if name == "Attack" and 25 < f < 42 else 0
    breath = sin(2 * p)
    shift = P(
        0.029 * run * sin(p),
        0.754 * spring - 0.042 * bow - 0.12 * hit,
        0.011 * breath
        + 0.008 * run * sin(2 * p)
        + 0.359 * air
        + 0.189 * backhop
        - 0.014 * bow
        - 0.014 * fall
        + 0.043 * rise,
    )
    key("Root", Q(), shift)
    key(
        "Neck",
        Q(Z, 0.086 * sin(p) + 0.21 * hit + 0.63 * fall)
        @ Q(
            X, 0.088 * breath + 0.37 * bow + 0.218 * spring - 0.443 * rise + 0.73 * fall
        ),
    )
    key("Head", Q(X, 0.061 * sin(4 * p) + 0.17 * spring - 0.126 * hit + 0.214 * fall))
    key(
        "Jaw",
        Q(
            X,
            0.032 * (1 - cos(p * 3))
            + 0.332 * beat("Attack", 0.31, 0.423, 0.457, 0.522)
            + 0.225 * hit
            + 0.184 * rise,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.163 * sin(2 * p + s * 0.62)
                    + 0.61 * spring
                    + 0.871 * hit
                    + 0.41 * fall
                ),
            ),
        )
        key(f"Fan.{s}", Q(Z, s * (0.103 * sin(4 * p) + 0.154 * spring)))
    for i in range(11):
        key(
            f"Tail.{i}",
            Q(
                Z,
                (0.024 + 0.034 * run) * sin(2 * p - i * 0.64)
                + 0.047 * spring
                + 0.024 * rise,
            ),
        )
    for j in range(16):
        a = j * tau / 16
        cue = beat("Attack", (4 + j * 0.88) / 66, (10 + j * 0.88) / 66, 0.35, 0.458)
        key(
            f"Folio.{j}",
            Q(
                radial(a).cross(axis),
                0.068 * sin(2 * p + a)
                + 0.62 * cue
                - 0.16 * air
                + 0.138 * rise
                - 0.07 * fall,
            ),
        )
    for n in legs:
        fore = n.startswith("Fore")
        sign = int(n.split(".")[1]) * (1 if fore else -1)
        lift = run * max(0, sign * sin(p)) ** 2
        push = 0.071 * run * sign * cos(p)
        k = beat(
            "Attack", 0.31 if fore else 25 / 66, 0.477, 0.518, 42 / 66 if fore else 0.72
        )
        off = P(
            0,
            push + k * (0.116 if fore else -0.109),
            lift * 0.102
            + 0.189 * backhop
            + air * 0.359
            + k * 0.074
            + (rise * 0.177 if fore else 0),
        )
        plant(legs, key, n, off - shift + F * (0.754 * spring - 0.12 * hit))


bake(rig, tuple(counts.values()), pose)
