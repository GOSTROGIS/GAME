"""Mirror Beetle · salt waste. Blender -- <catalog original.glb> <model.glb>."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

original, output = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(original))
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 22015
rig = scan.find_armature()
assert rig.name == "mirror_beetle" and "shell" in rig.data.bones
# The old mesh contains an isolated 432-vertex limb, and the right
# front and middle leg chains are absent. Refit the entire thorax.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rig.name = "Mirror Beetle"
rng = random.Random(4739)
rngf = rng.uniform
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


master = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/salt-waste/mirror-beetle-v1.png"
)
shell = paint("Salt carapace", master)


def tex(x, y):
    return (x / 760, 1 - y / (760 / 1.5))


def painted(name, rough, spec, metal):
    m = shell.copy()
    m.name = name
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = rough
    node.inputs["Specular IOR Level"].default_value = spec
    node.inputs["Metallic"].default_value = metal
    return m


diadem = painted("Blue diadem", 0.428, 0.242, 0.181)
mirror = painted("Elsewhere", 0.578, 0.031, 0)
rootnode = mirror.node_tree.nodes["Principled BSDF"]
mirror.node_tree.links.new(
    mirror.node_tree.nodes.get("Image Texture").outputs[0],
    rootnode.inputs["Emission Color"],
)
rootnode.inputs["Emission Strength"].default_value = 0.071


def alloy(name, rgb, rough=0.393, metal=0.266):
    m = material(name, rgb)
    m.roughness = rough
    m.metallic = metal
    return m


gilt = alloy("Old gold", (0.414, 0.218, 0.074), 0.366, 0.67)
rim = alloy("Burnished lip", (0.594, 0.392, 0.181), 0.297, 0.653)
bronze = alloy("Tarnished filigree", (0.145, 0.07, 0.022), 0.532, 0.537)
out = alloy("Salt spike", (0.396, 0.351, 0.309), 0.48, 0.146)
scale = alloy("Halite", (0.232, 0.189, 0.143), 0.597, 0.132)
under = alloy("Pitted iron", (0.062, 0.046, 0.036), 0.608, 0.208)
blue = alloy("Blue chitin", (0.041, 0.057, 0.089))
onyx = alloy("Eye socket", (0.008, 0.011, 0.017), 0.219, 0.115)
iris = alloy("Glacier iris", (0.153, 0.377, 0.563), 0.211, 0.264)
white = alloy("Eye reflection", (0.783, 0.916, 0.994), 0.168, 0.066)
ray = alloy("Eastward ray", (0.487, 0.69, 0.818), 0.266, 0.163)
for m, n in ((ray, 1.512), (iris, 0.588), (white, 1.142)):
    m.use_nodes = True
    a = m.node_tree.nodes["Principled BSDF"]
    a.inputs["Emission Color"].default_value = m.diffuse_color
    a.inputs["Emission Strength"].default_value = n
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "shell":
        bones.remove(b)
bones["shell"].name = "Root"


def joint(n, a, b, parent="Root"):
    j = bones.new(n)
    j.head = a
    j.tail = b
    j.parent = bones[parent]


root = V((0, 0.093, 0.512))
head = V((0, -0.672, 0.446))
glass = V((0, 0.091, 0.928))
frame = Q(X, 0.462)
up = frame @ Z
long = frame @ Y
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.172
joint("Head", head, head - Y * 0.319 - Z * 0.11)
joint("Mantle", glass, glass + up * 0.146)
joint("Reflection", glass - long * 0.154, glass - long * 0.154 + up * 0.107, "Mantle")
legs = {}
sides = (-1, 1)
for s in sides:
    k = f".{s}"
    p = head + V((s * 0.131, -0.18, -0.057))
    joint("Jaw" + k, p, p - Y * 0.293, "Head")
    for i in range(3):
        label = f"Leg.{i}" + k
        a = V(
            (
                s * [0.395, 0.506, 0.486][i],
                [-0.495, -0.149, 0.352][i],
                [0.4, 0.438, 0.487][i],
            )
        )
        b = V(
            (
                s * [0.726, 0.962, 0.878][i],
                [-0.677, -0.113, 0.59][i],
                [0.584, 0.714, 0.79][i],
            )
        )
        c = V((s * [0.951, 1.295, 1.103][i], [-0.997, -0.259, 0.829][i], 0.121))
        foot = V(
            (s * [0.669, 0.9, 0.609][i], [-0.729, -0.413, 0.787][i], 0)
        ).normalized()
        joint(label, a, b)
        joint(label + ".Tibia", b, c, label)
        joint(label + ".Foot", c, c + foot * 0.178 - Z * 0.101, label + ".Tibia")
        legs[label] = (a, b, c, foot, i, s)
bpy.ops.object.mode_set(mode="OBJECT")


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

cap = group("Mantle")


# Overlapping dark sternal plates with a barb-rimmed underbelly.
def bowl(t, a):
    r = 0.791 + 0.206 * sin((t + 0.035) * pi) - 0.794 * t**3
    return glass + V(
        (
            0.689 * sin(a) * r,
            0.847 * cos(a) * r,
            -0.097 - 0.561 * t + 0.315 * cos(a) * (1 - t) ** 1.29,
        )
    )


grid(
    27,
    64,
    lambda t, v: (
        bowl(t, tau * v),
        body,
        tex(336 + 33 * sin(tau * v), 252 + t * 22 + 22 * cos(tau * v)),
    ),
    shell,
)
oval(root - Z * 0.066, X * 0.506, Y * 0.696, Z * 0.204, under, body, 31, 16)
for i in range(8):
    t = 0.049 + 0.112 * i
    tube(
        lambda u: bowl(t, u * tau),
        0.019 - i * 0.0006,
        body,
        bronze if i in (1, 7) else under,
        63,
        6,
    )
for i in range(7):
    t = 0.088 + 0.126 * i
    for j in range(28):
        a = (j + i * 0.5) * tau / 28
        o = bowl(t, a)
        n = V((sin(a), cos(a), -0.273 - t)).normalized()
        d = Z.cross(n).normalized()
        oval(
            o,
            d * 0.084,
            n * 0.029,
            n.cross(d) * 0.057,
            shell,
            body,
            9,
            6,
            tex(327 + rngf(-23, 16), 266),
        )


# A shallow tray and shrinking concentric root plates close the rear seam.
def ellipse(a):
    return X * 0.637 * cos(a) + long * 0.807 * sin(a)


def bezel(t, h=0.0, r=1):
    a = tau * t
    return glass + ellipse(a) * r + up * h


def tray(t, v):
    a = tau * v
    return (
        bezel(v, -0.018 - 0.339 * t, 1.113 - 0.24 * t)
        + Z * 0.184 * t * (1 - sin(a)) * 0.53,
        cap,
        tex(368 + 21 * sin(a), 255 + 27 * t),
    )


grid(15, 90, tray, shell, True)
for depth, r, m in [
    (-0.039, 1.082, under),
    (-0.151, 1.013, bronze),
    (-0.203, 0.96, under),
]:
    tube(lambda t: bezel(t, depth, r), 0.024, cap, m, 96, 9)


def thorn(o, x, n, w, m):
    # Unequal triangular facets with a chipped mineral tip.
    y = x.cross(n).normalized() * x.length * 0.714

    def sample(t, v):
        a = v * tau
        r = smooth([0.493, 1, 0.694, 0.033], t * 3)
        return (
            o + n * t + (x * cos(a) + y * sin(a)) * r,
            w,
            tex(389 + 15 * cos(a), 268 + t * 14),
        )

    grid(3, 5, sample, m, True)


for j in range(179):
    t = j / 179
    a = t * tau
    n = X * cos(a) + long * sin(a)
    x = up.cross(n)
    for layer in range(2):
        p = bezel(t, -0.034 - layer * 0.056, 1.094)
        thorn(
            p,
            x * rngf(0.016, 0.036),
            n * rngf(0.026, 0.071) + up * rngf(0.009, 0.059) + x * rngf(-0.021, 0.024),
            cap,
            rng.choice([out, scale, shell]),
        )


# The surrounding rays refer to a far horizon. A continuous weighted
# optical surface advances the reflected figure without a sliding decal.
def echo(t, v):
    a = tau * v
    u = t * cos(a)
    z = t * sin(a)
    x = 382 + 113 * u - 91 * z
    y = 172 - 49 * u - 66 * z
    return (
        bezel(v, 0.016 * (1 - t * t), 0.999 * t),
        mix("Mantle", "Reflection", 1 - ease((t - 0.356) / 0.626)),
        tex(x, y),
    )


grid(43, 92, echo, mirror, True)
# Streaks of starlight embedded in the same optical membrane.
for i, v in enumerate([0.041, 0.054, 0.202, 0.304, 0.339, 0.458, 0.585, 0.603, 0.918]):

    def glint(t, u):
        radius = 0.48 + 0.093 * sin(13.71 * i) + t * 0.385
        p, w, uv = echo(radius, v + (u - 0.5) * 0.00145 * sin(t * pi))
        return p + up * 0.0022, w, uv

    grid(14, 1, glint, ray, True)

for r, h, width, m in [
    (1.016, -0.032, 0.051, bronze),
    (0.998, 0.008, 0.0095, rim),
    (1.034, 0.013, 0.014, gilt),
    (1.071, -0.005, 0.013, bronze),
    (1.088, -0.018, 0.008, rim),
]:
    tube(lambda t: bezel(t, h, r), width, cap, m, 121, 8)
for i in range(57):
    t = i / 57
    tube(
        lambda q: bezel(
            t + 0.0157 * q, 0.001 + 0.007 * sin(pi * q), 1.057 + 0.024 * cos(pi * q)
        ),
        0.0046,
        cap,
        rim,
        6,
        5,
    )
    bead(bezel(t, 0.009, 1.061), 0.0068, gilt, cap)
for t in (0, 0.25, 0.5, 0.75):
    p = bezel(t, 0.016, 1.047)
    n = ellipse(t * tau).normalized()
    x = n.cross(up)
    w = 1.43 if t == 0.75 else 1
    oval(p, x * 0.061 * w, n * 0.056 * w, up * 0.018, bronze, cap, 18, 10)
    for i in sides:
        line(
            p - x * 0.123 * w,
            p + n * 0.058 * i * w,
            0.0077,
            cap,
            gilt,
            9,
            6,
            n * 0.009 * i,
        )
        line(
            p + n * 0.058 * i * w,
            p + x * 0.123 * w,
            0.0077,
            cap,
            gilt,
            9,
            6,
            n * 0.009 * i,
        )
    hoop(p + up * 0.022, up, 0.036 * w, 0.0063, cap, rim)
    oval(p + up * 0.024, x * 0.029 * w, n * 0.029 * w, up * 0.017, blue, cap, 12, 7)
    bead(p + up * 0.041, 0.011, ray, cap)
# A broad iron mask tapers to a central keel. Each jaw has its own
# visible basal ball and nested rows of articulated-looking enamel.
sections = [
    (0.091, -0.021, 0.173, 0.079),
    (-0.031, 0.033, 0.227, 0.158),
    (-0.174, 0.022, 0.211, 0.164),
    (-0.294, 0.003, 0.156, 0.121),
    (-0.414, -0.059, 0.082, 0.081),
    (-0.502, -0.134, 0.006, 0.006),
]


def mask(t, v):
    a = v * tau
    y, z, w, h = [smooth([r[j] for r in sections], t * 5) for j in range(4)]
    return (
        head + V((w * sin(a), y, z + h * cos(a))),
        face,
        tex(494 + 68 * t + 18 * sin(a), 265 + 114 * t - 14 * cos(a)),
    )


grid(40, 37, mask, diadem, True)
oval(head, X * 0.194, Y * 0.146, Z * 0.137, blue, face, 21, 13)
tube(lambda t: mask(t, 0)[0], lambda t: 0.011 - 0.009 * t, face, rim, 28, 6)
for s in sides:
    for k in range(2):
        tube(
            lambda t: mask(t, s * (0.086 + 0.074 * k + 0.017 * sin(t * 7)))[0],
            lambda t: 0.009 - 0.007 * t,
            face,
            gilt if k else bronze,
            25,
            6,
        )
    for j in range(10):
        u = 0.033 + j * 0.051
        tube(
            lambda t: mask(u + 0.036 * t, s * (0.083 + 0.111 * t))[0],
            0.0033,
            face,
            bronze,
            9,
            4,
        )
    p = head + V((s * 0.19, -0.193, 0.07))
    n = V((s * 0.746, -0.489, 0.467)).normalized()
    d = Z.cross(n).normalized()
    l = n.cross(d)
    oval(p, n * 0.037, d * 0.084, l * 0.041, onyx, face, 19, 12)
    oval(p + n * 0.019, n * 0.021, d * 0.068, l * 0.024, iris, face, 21, 11)
    oval(p + n * 0.027, n * 0.016, d * 0.054, l * 0.021, blue, face, 19, 10)
    for j in range(6):
        q = p + n * 0.042 + d * (j - 2.5) * 0.012
        bead(q, 0.0039, iris, face)
    bead(p + n * 0.044 + l * 0.009 + d * 0.013 * s, 0.0057, white, face)
    line(
        p - d * 0.073 + l * 0.021,
        p + d * 0.073 + l * 0.022,
        0.0079,
        face,
        gilt,
        15,
        6,
        l * 0.014 + n * 0.022,
    )
    w = group(f"Jaw.{s}")

    def palp(t):
        return head + V(
            (
                s * (0.132 + 0.116 * sin(t * pi) - 0.037 * t),
                -0.172 - 0.416 * t,
                -0.049 - 0.071 * t + 0.036 * sin(t * pi),
            )
        )

    tube(palp, lambda t: 0.074 * (1 - t) ** 0.598 + 0.001, w, blue, 32, 13)
    for j in range(6):
        t = j * 0.092
        d = palp(t + 0.021) - palp(t)
        hoop(palp(t), d, 0.078 * (1 - t) ** 0.599, 0.008, w, bronze)
        oval(
            palp(t),
            X * 0.061 * (1 - t),
            Y * 0.061 * (1 - t),
            Z * 0.068 * (1 - t),
            shell,
            w,
            10,
            7,
            tex(502, 335),
        )
    for j in range(4):
        t = 0.43 + 0.119 * j
        thorn(palp(t), Z * 0.013, -s * X * 0.067 - Y * 0.043, w, bronze)
    tube(
        lambda t: palp(0.46 + t * 0.53) + Z * 0.054 * (1 - t) ** 0.684,
        0.0029,
        w,
        gilt,
        15,
        5,
    )
# Individual coxae, ribbed femora and sharp tarsal hooks. Each knee
# stays visible on both sides of its segment throughout the stride.
for label, (a, b, c, d, i, s) in legs.items():
    w = group(label)
    x = group(label + ".Tibia")
    y = group(label + ".Foot")
    bead(a, 0.117, under, body, 15)
    for j, (p, q, r, f) in enumerate(((a, b, 0.113, w), (b, c, 0.087, x))):
        axis = (q - p).normalized()
        normal = axis.cross(Z).normalized()
        n = axis.cross(normal)

        def radius(t):
            return r * (1 - 0.39 * t + 0.057 * sin(t * 62))

        tube(
            lambda t: p.lerp(q, t),
            radius,
            f,
            shell,
            43,
            14,
            lambda t, v: tex(
                174 - 61 * t + 7 * cos(tau * v), 256 + 64 * t + 9 * sin(tau * v)
            ),
        )
        for t in (0.073, 0.17, 0.86, 0.917):
            hoop(p.lerp(q, t), axis, radius(t) + 0.003, 0.008, f, under)
            hoop(
                p.lerp(q, t) + axis * 0.009,
                axis,
                radius(t) + 0.005,
                0.0034,
                f,
                gilt if t == 0.073 else scale,
            )
        for k in range(7):
            for l in range(8):
                v = tau * (l + 0.43 * (k % 2)) / 8
                o = normal * cos(v) + n * sin(v)
                t = 0.081 + k * 0.113
                source = p.lerp(q, t) + o * radius(t) * 0.931
                h = rngf(0.036, 0.069) if j else rngf(0.017, 0.038)
                thorn(
                    source,
                    axis.cross(o) * rngf(0.014, 0.029),
                    axis * h + o * rngf(0.014, 0.034),
                    f,
                    rng.choice([shell, shell, out, scale]),
                )
    bead(b, 0.097, under, w, 18)
    bead(b, 0.089, scale, x, 18)
    for k in range(18):
        angle = k * tau / 18
        o = X * cos(angle) + Y * sin(angle)
        thorn(
            b + o * 0.069 + Z * 0.028,
            Z.cross(o) * 0.028,
            o * 0.026 + Z * rngf(0.036, 0.088),
            w,
            shell,
        )
    for z in (0.059, 0.092):
        hoop(b + Z * z, Z, 0.061 if z < 0.08 else 0.037, 0.0062, w, gilt)
    bead(c, 0.055, blue, y, 14)

    def claw(t):
        return c + d * 0.241 * t + Z * (0.014 * sin(t * pi) - 0.121 * t**3)

    tube(claw, lambda t: 0.054 * (1 - t) ** 0.694 + 0.0004, y, blue, 22, 11)
    for t in (0.076, 0.174, 0.32, 0.441):
        hoop(
            claw(t),
            claw(t + 0.014) - claw(t),
            0.056 * (1 - t) ** 0.694,
            0.0058,
            y,
            bronze,
        )
    tube(
        lambda t: claw(0.441 + 0.55 * t) + Z * 0.036 * (1 - t) ** 0.749,
        0.0019,
        y,
        rim,
        14,
        4,
    )
# The optical tray rocks independently. Relieve the tops of the
# thoracic plates to leave room for the forward lip at full tilt.
for q, w in zip(verts, weights):
    if w == body:
        delta = q - glass
        q -= up * max(
            0,
            delta.dot(up) + 0.031 + abs(delta.dot(long)) * 0.115 + abs(delta.x) * 0.096,
        )

    if q.z < 0.0004:
        q.z = 0.0004
mesh = bpy.data.meshes.new("Bezel and burnished chitin")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Mirror Beetle · Salt Waste", mesh)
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
actor.modifiers.new("Elsewhere", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=96, Move=30, Attack=76, Hit=20, Victory=72, Yield=54)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    atk = lambda a, b, c, d: beat("Attack", a / 76, b / 76, c / 76, d / 76)
    idle = name == "Idle"
    move = name == "Move"
    breath = idle * sin(p)
    sweep = beat("Idle", 0.167, 0.309, 0.452, 0.762)
    bob = move * sin(p * 2)
    sway = move * sin(p)
    warning = atk(4, 18, 21, 32)
    gather = atk(16, 21, 22, 31)
    plunge = atk(22, 35, 35, 47)
    drive = atk(19, 35, 41, 66)
    recover = atk(36, 46, 48, 57)
    hit = beat("Hit", 0, 0.175, 0.264, 0.719)
    sting = beat("Hit", 0.176, 0.37, 0.496, 1)
    flash = beat("Victory", 0.044, 0.227, 0.669, 0.93)
    clamp = beat("Victory", 0.22, 0.33, 0.38, 0.51) + beat(
        "Victory", 0.57, 0.616, 0.668, 0.743
    )
    give = beat("Yield", 0.078, 0.561)
    settle = beat("Yield", 0.463, 0.864)
    shift = V(
        (
            0.044 * sway
            + 0.098 * hit
            - 0.026 * sting
            + 0.064 * flash * sin(p * 2)
            + 0.056 * give,
            0.073 * gather
            - 0.743 * drive
            - 0.116 * plunge
            + 0.088 * hit
            - 0.048 * flash
            + 0.071 * give,
            0.014 * breath
            + 0.033 * bob
            - 0.05 * gather
            - 0.104 * plunge
            + 0.078 * recover
            - 0.065 * hit
            + 0.041 * sting
            + 0.07 * flash
            - 0.133 * give
            - 0.037 * settle,
        )
    )
    turn = (
        Q(
            Z,
            0.056 * sway
            - 0.196 * hit
            + 0.086 * sting
            + 0.193 * flash * sin(p * 2)
            + 0.224 * settle,
        )
        @ Q(
            Y,
            0.064 * sway
            - 0.151 * hit
            + 0.107 * sting
            + 0.079 * flash * sin(3 * p)
            + 0.094 * give,
        )
        @ Q(
            X,
            0.039 * bob
            + 0.041 * plunge
            - 0.107 * recover
            - 0.073 * hit
            - 0.079 * flash
            + 0.028 * give,
        )
    )
    key("Root", turn, shift)
    key(
        "Head",
        Q(
            X,
            0.045 * breath
            - 0.077 * sweep
            + 0.071 * bob
            - 0.093 * gather
            + 0.074 * plunge
            - 0.097 * recover
            + 0.162 * hit
            - 0.186 * flash
            + 0.097 * clamp
            + 0.121 * give,
        )
        @ Q(
            Z,
            0.19 * sweep
            + 0.058 * sway
            - 0.154 * hit
            + 0.176 * sting
            + 0.199 * flash * sin(3 * p)
            - 0.243 * settle,
        ),
    )
    for s in sides:
        key(
            f"Jaw.{s}",
            Q(
                Z,
                s
                * (
                    0.054 * breath
                    + 0.117 * sweep
                    + 0.063 * bob
                    + 0.449 * gather
                    - 0.146 * plunge
                    + 0.279 * recover
                    + 0.187 * hit
                    + 0.373 * flash
                    - 0.416 * clamp
                    - 0.108 * settle
                ),
            )
            @ Q(
                X,
                0.039 * sweep
                - 0.044 * bob
                - 0.068 * gather
                + 0.079 * hit
                - 0.048 * flash
                - 0.119 * give,
            ),
        )
    key(
        "Mantle",
        Q(
            X,
            0.016 * breath
            + 0.027 * bob
            + 0.082 * gather
            - 0.061 * plunge
            + 0.074 * recover
            - 0.08 * hit
            + 0.061 * sting
            + 0.114 * flash
            - 0.064 * settle,
        )
        @ Q(
            Y,
            0.036 * sweep
            + 0.051 * sway
            + 0.078 * hit
            - 0.094 * sting
            + 0.076 * flash * sin(p * 2)
            + 0.063 * give,
        ),
    )
    # The reflected insect arrives before the actual head. Its bone is
    # perpendicular to the glass so the advancing image remains coplanar.
    key(
        "Reflection",
        Q(
            up,
            0.038 * sweep
            + 0.024 * sway
            + 0.06 * hit
            - 0.037 * sting
            + 0.102 * flash * sin(3 * p)
            + 0.094 * give,
        ),
        long
        * (
            0.017 * breath
            + 0.029 * bob
            - 0.151 * warning
            + 0.063 * plunge
            - 0.067 * recover
            + 0.065 * hit
            - 0.051 * flash
            + 0.078 * give
        )
        + X
        * (
            0.07 * sweep
            + 0.041 * sway
            - 0.052 * hit
            + 0.113 * flash * sin(p * 2)
            + 0.067 * give
        ),
    )
    echo = rig.pose.bones["Reflection"]
    echo.scale = V((1, 1, 1)) * (
        1 + 0.211 * warning - 0.099 * plunge + 0.073 * flash - 0.22 * settle
    )
    echo.keyframe_insert("scale", frame=f)
    for label, (a, b, c, d, i, s) in legs.items():
        # Opposite front and rear contacts share the middle leg's support
        # triangle. The beetle braces all six tarsi during the reflected rush.
        side = s * (-1 if i == 1 else 1)
        phase = p + pi * (side < 0)
        lift = move * max(0, sin(phase)) ** 2
        advance = 0
        rise = 0
        if name == "Attack":
            for j in range(2):
                z = 17 + 9 * j + 4 * (side < 0)
                u = 39 + 12 * j + 6 * (side > 0)
                spring = ease((f - z) / 5)
                fall = ease((f - u) / 6)
                advance += 0.374 * (spring - fall)
                rise += 0.144 * sin(spring * pi) + 0.116 * sin(fall * pi)
        if i == 0 and name == "Victory":
            rise = 0.164 * beat("Victory", 0.121, 0.284, 0.59, 0.769)
            advance = 0.514 * rise
        goal = c + V(
            (
                s * (0.017 * lift + 0.034 * rise - 0.054 * give),
                0.196 * cos(phase) * move - advance,
                0.151 * lift + rise,
            )
        )
        hip = root + shift + turn @ (a - root)
        u = b - a
        v = c - b
        axis = goal - hip
        unit = axis.normalized()
        offset = unit * max(0, axis.length - u.length - v.length + 0.003)
        axis -= offset
        bias = Z + X * s * 0.24 + Y * (i - 1) * 0.053
        pole = (bias - unit * unit.dot(bias)).normalized()
        reach = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        knee = unit * reach + pole * max(0, u.length_squared - reach**2) ** 0.5
        upper = u.rotation_difference(knee)
        lower = v.rotation_difference(axis - knee)
        key(label, turn.inverted() @ upper, turn.inverted() @ offset)
        key(label + ".Tibia", upper.inverted() @ lower)
        key(
            label + ".Foot",
            lower.inverted()
            @ Q(Z, s * (0.126 * lift + 0.366 * rise))
            @ Q(d.cross(Z), 0.168 * lift + 0.477 * rise),
        )


bake(rig, tuple(counts.values()), pose)
