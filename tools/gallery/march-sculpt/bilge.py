"""Bilge Glutton. Tar seeps through the throat before the landing splash."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert Path(bpy.data.filepath).stem == "bilge_glutton"
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(1585)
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


front = paint("Saffron throat", folder / "march-concepts/bilge_glutton.webp")
rear = paint("Tar hide", folder / "march-back-paintings/bilge_glutton-rear.webp")
for m in (front, rear):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.31
    shader.inputs["Roughness"].default_value = 0.531


def tex(x, y):
    return (x / 560, 1 - y / 560)


sand = material("Salt", (0.517, 0.352, 0.223))
dust = material("Sienna", (0.234, 0.124, 0.067))
hide = material("Umber", (0.091, 0.047, 0.028))
lip = material("Lip", (0.384, 0.223, 0.139))
ink = material("Mouth", (0.012, 0.006, 0.004))
pupil = material("Pupil", (0.006, 0.003, 0.002))
iris = material("Iris", (0.446, 0.182, 0.039))
gold = material("Iris spark", (0.894, 0.504, 0.126))
glint = material("Eye reflection", (1, 0.957, 0.913))
hoof = material("Pitch", (0.025, 0.016, 0.014))
tar = material("Tar bubbles", (0.017, 0.008, 0.006))
slick = material("Oil flash", (0.43, 0.303, 0.227))
brown = material("Pitch spots", (0.058, 0.023, 0.013))
lake = material("Wake", (0.151, 0.102, 0.056))
for m in (tar, slick, pupil, iris, glint, lake):
    m.roughness = 0.152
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


root = V((0, 0.061, 0.669))
head = V((0, -0.17, 1.146))
chin = V((0, -0.515, 0.744))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.179
joint("Head", head, head - Y * 0.24)
joint("Throat", chin, chin - Y * 0.235)
joint("Wake", V((0, -0.76, 0.009)), V((0, -0.76, 0.109)))
legs = {}
sides = (-1, 1)
for s in sides:
    eye = V((s * 0.278, -0.424, 1.469))
    joint(f"Lid.{s}", eye, eye + Z * 0.086, "Head")
    joint(f"Iris.{s}", eye, eye - Y * 0.085, "Head")
    for fore in (True, False):
        label = ("Fore" if fore else "Hind") + f".{s}"
        a, e, w = [
            V((s * x, y, z))
            for x, y, z in (
                [(0.57, -0.292, 0.733), (0.849, -0.458, 0.512), (0.784, -0.873, 0.124)]
                if fore
                else [
                    (0.525, 0.391, 0.63),
                    (1.041, 0.134, 0.419),
                    (0.917, 0.789, 0.124),
                ]
            )
        ]
        joint(label, a, e)
        joint(label + ".Lower", e, w, label)
        joint(label + ".Foot", w, w - Y * 0.231, label + ".Lower")
        legs[label] = a, e, w, s, fore
seeds = []


def throat(t, v):
    a = tau * v
    return (
        chin
        + V(
            (
                0.655 * sin(t * pi) * cos(a),
                0.61 * sin(t * pi) * sin(a),
                -0.57 * cos(t * pi),
            )
        ),
        group("Throat"),
        tex(391 + 63 * cos(a) * sin(t * pi), 266 + 73 * cos(pi * t)),
    )


for i in range(15):
    t = 0.302 + 0.126 * (i // 5)
    v = 0.642 + 0.054 * (i % 5) + rng.uniform(-0.018, 0.018)
    c = throat(t, v)[0]
    seeds.append(c)
    joint(f"Bubble.{i}", c, c + Z * 0.073, "Throat")
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


def bead(p, r, m, w, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(p, q, r, w, m, steps=1, l=5, arc=Z * 0):
    tube(lambda t: p.lerp(q, t) + arc * sin(pi * t), r, w, m, steps, l)


def wart(p, n, r, w):
    a = n.orthogonal().normalized()
    b = n.cross(a)
    oval(
        p,
        a * r,
        b * r,
        n * r * 0.633,
        rng.choice((hide, dust, rear)),
        w,
        9,
        5,
        tex(318, 311),
    )
    if r > 0.026:
        bead(p + n * r * 0.498 + a * r * 0.163, r * 0.192, sand, w, 6)


body = group("Root")
skull = group("Head")


def mantle(t, v):
    a = tau * v
    side = sin(t * pi)
    h = cos(t * pi)
    x = 0.781 * side * cos(a) * (1 + 0.028 * sin(22 * a) * side)
    return (
        V(
            (
                x,
                0.153 + 0.84 * side * sin(a) + h * 0.206,
                0.813 - 0.669 * h + 0.053 * side * sin(a),
            )
        ),
        body,
        tex(287 + 154 * x, 278 + 178 * h),
    )


grid(61, 97, mantle, rear)
for i in range(717):
    t, v = rngf(0.236, 0.918), rngf(-0.118, 0.606)
    c = mantle(t, v)[0]
    n = (c - V((0, 0.15, 0.81))).normalized()
    rad = rngf(0.009, 0.048)
    wart(c, n, rad, body)
    if i % 8 == 0:
        bead(c, rad * 1.46, hide, body, 15)
        bead(c + n * rad * 0.64, rad, tar, body, 13)
        bead(c + n * rad * 1.53 + Z * 0.006, rad * 0.16, slick, body)
grid(57, 86, throat, front)
for i in range(192):
    t = rngf(0.182, 0.792)
    v = rngf(0.483, 0.989)
    radius = rngf(0.004, 0.047) ** 1.07
    c = throat(t, v)[0]
    bead(c, radius, brown, group("Throat"))
    for j in range(3):
        bead(
            throat(t + 0.011 * j, v + 0.003 * sin(j))[0],
            radius * (0.71 - 0.241 * j),
            tar,
            group("Throat"),
        )
for i, c in enumerate(seeds):
    w = group(f"Bubble.{i}")
    radius = rngf(0.043, 0.09)
    bead(c, radius, tar, w, 22)
    bead(c + radius * V((0.22, -0.707, 0.637)), radius * 0.174, slick, w)
    bead(c + radius * V((-0.238, -0.753, 0.599)), radius * 0.073, glint, w)
tube(
    lambda u: V((cos(u * tau), sin(u * tau) - 0.76, 0.014)),
    0.008,
    group("Wake"),
    lake,
    103,
    7,
)


def skullcap(t, v):
    a = tau * v
    return (
        V(
            (
                0.558 * sin(pi * t) * cos(a),
                -0.292 + 0.548 * sin(pi * t) * sin(a),
                1.239 - 0.29 * cos(pi * t) + 0.071 * sin(pi * t) * sin(a),
            )
        ),
        skull,
        tex(345 + 78 * cos(a), 153 + 39 * cos(t * pi)),
    )


grid(38, 63, skullcap, rear)
# Folded skin runs from the parotoid glands to the nostrils.
for s in sides:
    for j in range(4):
        tube(
            lambda t: skullcap(
                0.57 + 0.091 * t + 0.024 * j, 0.75 + s * (0.024 + 0.215 * t)
            )[0],
            lambda t: (0.014 + 0.004 * cos(t * 48 + j)) * sin(pi * t) ** 0.42,
            skull,
            rear,
            32,
            8,
            lambda t, v: tex(221 + t * 94 + v * 12, 186 + j * 8),
        )
for j in range(154):
    t = rngf(0.57, 0.914)
    c = skullcap(t, rngf(0.535, 0.967))[0]
    n = (c - V((0, -0.292, 1.239))).normalized()
    wart(c, n, rngf(0.006, 0.021), skull)


def smile(t):
    a = pi * (t - 0.5)
    return V(
        (
            0.533 * sin(a),
            -0.284 - 0.561 * cos(a),
            1.09 + 0.156 * cos(a) + 0.004 * sin(a * 17),
        )
    )


for d, r, m in [(0, 0.023, ink), (0.034, 0.027, rear), (-0.034, 0.031, lip)]:
    tube(
        lambda t: smile(t) + Z * d,
        r,
        skull,
        m,
        72,
        11,
        lambda t, v: tex(347 + 104 * t, 143 + 9 * cos(tau * v)),
    )
for i in range(39):
    t = 0.121 + 0.756 * i / 38
    c = smile(t)
    line(c - Z * 0.023, c + Z * rngf(0.003, 0.031), 0.003, skull, dust)
for s in sides:
    x = X * s
    eye = V((s * 0.278, -0.424, 1.469))
    forward = (0.48 * x - Y).normalized()
    across = Z.cross(forward)
    oval(
        eye + Y * 0.054 - Z * 0.039,
        X * 0.176,
        Y * 0.188,
        Z * 0.176,
        rear,
        skull,
        25,
        18,
        tex(261, 166),
    )
    c = eye + forward * 0.137
    for dx, r, m in [(0, 0.135, ink), (0.011, 0.119, iris)]:
        oval(
            c + forward * dx,
            across * r,
            forward * r * 0.66,
            Z * r * 0.803,
            m,
            group(f"Iris.{s}"),
            32,
            22,
        )
    for j in range(42):
        a = tau * j / 42
        q = across * cos(a) + Z * 0.796 * sin(a)
        line(
            c + forward * 0.093 + q * 0.037,
            c + forward * 0.078 + q * 0.081,
            rngf(0.0015, 0.0045),
            group(f"Iris.{s}"),
            rng.choice([hide, gold]),
        )
    oval(
        c + forward * 0.091,
        across * 0.096,
        forward * 0.023,
        Z * 0.023,
        pupil,
        group(f"Iris.{s}"),
        24,
        14,
    )
    bead(
        c + forward * 0.103 + Z * 0.023 + across * 0.025,
        0.011,
        glint,
        group(f"Iris.{s}"),
    )
    for h in [-1, 1]:
        tube(
            lambda t: c
            + across * 0.143 * cos(pi * t)
            + Z * h * 0.086 * sin(pi * t)
            + forward * 0.073 * sin(pi * t),
            0.028,
            group(f"Lid.{s}") if h == 1 else skull,
            rear,
            28,
            10,
            lambda u, v: tex(209 + 35 * u, 151 + 16 * v),
        )
    for j in range(12):
        a = rngf(0, pi)
        wart(
            eye + across * 0.135 * cos(a) + Z * 0.127 * sin(a),
            Z,
            rngf(0.01, 0.031),
            skull,
        )
    c = V((0.098 * s, -0.774, 1.338))
    bead(c, 0.055, hide, skull, 16)
    oval(c - Y * 0.042 + Z * 0.021, X * 0.029, Y * 0.014, Z * 0.017, ink, skull)
for label, (a, e, w, s, fore) in legs.items():
    x = X * s
    lower = label + ".Lower"
    foot = label + ".Foot"
    for j, (p, q, g) in enumerate([(a, e, label), (e, w, lower)]):
        profile = (
            (
                [0.174, 0.221, 0.188, 0.156, 0.127]
                if not j
                else [0.147, 0.171, 0.166, 0.109, 0.081]
            )
            if fore
            else (
                [0.217, 0.279, 0.26, 0.218, 0.173]
                if not j
                else [0.189, 0.201, 0.174, 0.114, 0.086]
            )
        )

        def radius(t):
            return smooth(profile, t * 4) * (1 + 0.047 * sin(t * 39))

        def shaft(t):
            return p.lerp(q, t) + x * (0.04 * sin(pi * t))

        def bone(t):
            return mix(g, foot if j else lower, 0.4 * ease((t - 0.693) * 3.25))

        mat = front if fore else rear
        tube(
            shaft,
            radius,
            bone,
            mat,
            26,
            21,
            lambda t, v: (
                tex(379 - 11 * t + 18 * sin(tau * v), 289 + 74 * t)
                if fore
                else tex(374 + 33 * sin(tau * v), 324 + 85 * t)
            ),
        )
        oval(
            p,
            X * profile[1],
            Y * profile[1],
            Z * profile[1],
            mat,
            group(g),
            17,
            11,
            tex(374, 318),
        )
        for i in range(33):
            t = rngf(0.046, 0.946)
            d = (q - p).normalized()
            n = Q(d, rngf(0, tau)) @ d.orthogonal().normalized()
            wart(shaft(t) + n * radius(t), n, rngf(0.007, 0.024), bone(t))
    fw = group(foot)
    d = (x * (0.27 if fore else 0.916) - Y).normalized()
    b = Z.cross(d)
    palm = w - Z * 0.042 + d * 0.036
    oval(palm, b * 0.154, d * 0.14, Z * 0.0816, hoof, fw, 22, 14)
    oval(w, b * 0.091, d * 0.113, Z * 0.086, hoof, fw)
    for j in range(4 if fore else 5):
        offset = j / (3 if fore else 4) - 0.5
        toe = Q(Z, offset * 1.895) @ d
        origin = palm + b * 0.218 * offset
        end = origin + toe * (0.27 - 0.132 * abs(offset)) - Z * 0.078

        def digit(t):
            return origin.lerp(end, t) + Z * (
                0.028 * sin(pi * t) - 0.011 * sin(tau * t)
            )

        tube(
            digit,
            lambda t: (0.044 + 0.007 * sin(4 * pi * t)) * (1 - t**5) + 0.0005,
            fw,
            hoof,
            16,
            10,
        )
        for i in range(11):
            p = (
                digit(rngf(0.02, 0.72))
                + Z * rngf(0.039, 0.046)
                + b * rngf(-0.012, 0.012)
            )
            bead(p, rngf(0.003, 0.008), rng.choice((sand, hide, dust)), fw, 5)
mesh = bpy.data.meshes.new("Tar and throat")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Bilge Glutton · Gloamharbor", mesh)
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
actor.modifiers.new("Tar", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=114, Move=44, Attack=82, Hit=21, Victory=82, Yield=66)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])

    def atk(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    def size(n, r):
        b = rig.pose.bones[n]
        b.scale = r if isinstance(r, tuple) else (r, r, r)
        b.keyframe_insert("scale", frame=f)

    walk = float(name == "Move")
    breath = sin(p)
    sink = beat("Yield", 0.03, 0.887)
    hit = beat("Hit", 0, 0.21, 0.286, 0.9)
    song = beat("Victory", 0.05, 0.26, 0.74, 0.963)
    fill = atk(2, 23, 31, 45)
    leap = max(0, 1 - ((f - 36.5) / 7.5) ** 2) if name == "Attack" else 0
    reach = atk(29, 44, 49, 80)
    thud = atk(41, 45, 46, 54)
    swing = Q(
        X, 0.024 * breath - 0.113 * leap + 0.124 * thud + 0.104 * sink - 0.126 * song
    ) @ Q(Y, 0.046 * walk * sin(p) - 0.141 * hit)
    shift = V(
        (
            0.058 * walk * sin(p),
            0.08 * fill - 0.883 * reach + 0.073 * hit,
            0.018 * breath + 0.401 * leap - 0.044 * fill - 0.046 * thud - 0.077 * sink,
        )
    )
    key("Root", swing, shift)
    key(
        "Head",
        Q(X, -0.039 * breath - 0.089 * fill + 0.126 * thud + 0.109 * hit + 0.134 * sink)
        @ Q(Z, 0.134 * sin(p) * walk + 0.17 * song * sin(3 * p)),
    )
    key(
        "Throat",
        Q(X, 0.049 * sin(2 * p)),
        V((0, -0.043 * fill, 0.073 * thud + 0.044 * sink)),
    )
    size(
        "Throat",
        1
        + 0.037 * breath
        + 0.147 * fill
        + 0.142 * song * sin(3 * p)
        - 0.129 * hit
        - 0.213 * sink
        - 0.131 * thud,
    )
    for i in range(15):
        tag = f"Bubble.{i}"
        grow = atk(5 + i, 15 + i, 29 + i * 0.52, 37 + i * 0.4)
        key(tag, Q(), Y * 0.091 * (1 - grow))
        size(tag, 0.012 + grow * (1 + 0.11 * sin(p * 7 + i)))
    for s in sides:
        blink = (
            beat("Idle", 0.336, 0.362, 0.391, 0.429)
            + atk(40, 44, 45, 52)
            + sink
            + 0.73 * hit
        )
        key(f"Lid.{s}", Q(X, 1.321 * blink + 0.073 * breath))
        key(f"Iris.{s}", Q(Z, 0.153 * sin(2 * p + s) + 0.181 * hit))
    radius = 0.0001 + 1.44 * atk(43, 60, 64, 66)
    key(
        "Wake",
        swing.inverted(),
        swing.inverted()
        @ (V((0, -1.29, 0.013 + 0.65 * (1 - atk(42, 43, 66, 67)))) - root - shift)
        - (V((0, -0.76, 0.009)) - root),
    )
    size("Wake", (radius, radius, 0.0001 + atk(43, 44, 51, 62)))
    for label, (a, e, w, s, fore) in legs.items():
        phase = p + pi * (s * (1 if fore else -1) < 0)
        stride = max(0, sin(phase)) ** 2 * walk
        first = 49 if (s > 0) == fore else 57
        land = sum(atk(29, 44, j, j + 7) for j in (first, first + 16)) * 0.5
        back = sum(atk(j, j + 3, j + 4, j + 7) for j in (first, first + 16))
        foot = w + V(
            (
                s * (0.026 * stride + 0.077 * leap),
                0.158 * cos(phase) * walk
                - 0.883 * land
                + (-0.161 if fore else 0.226) * leap,
                0.142 * stride + (0.396 if fore else 0.328) * leap + 0.123 * back,
            )
        )
        start = root + shift + swing @ (a - root)
        u, v = e - a, w - e
        axis = foot - start
        unit = axis.normalized()
        slip = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slip
        bias = u.normalized() - v.normalized()
        bend = (bias - unit * unit.dot(bias)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        joint = unit * length + bend * max(0, u.length_squared - length**2) ** 0.5
        upper = u.rotation_difference(joint)
        shin = v.rotation_difference(axis - joint)
        key(label, swing.inverted() @ upper, swing.inverted() @ slip)
        key(label + ".Lower", upper.inverted() @ shin)
        key(label + ".Foot", shin.inverted() @ Q(X, 0.186 * stride + 0.211 * leap))


bake(rig, tuple(counts.values()), pose)
