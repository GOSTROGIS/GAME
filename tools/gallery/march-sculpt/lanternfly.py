"""Bog Lantern Fly. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Bog Lantern Fly"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 24380
rng = random.Random(1051)
b = portrait(rig)
front = paint("Rush pile", src.parent / "march-concepts/bog_lantern_fly.webp")
back = paint(
    "Marsh pelt", src.parent / "march-back-paintings/bog_lantern_fly-rear.webp"
)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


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


def cloth(name, fn, n, k, m, pixel):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    return obj


for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
dark = material("Chitin", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))

glint = material("Sky reflection", (0.95, 0.93, 0.873))
horn = material("Claw", (0.232, 0.164, 0.102))


def section(rows, t):
    n = len(rows) - 1
    i = max(0, min(n - 1, int(t * n)))
    a, p, q, c = [rows[max(0, min(n, h))] for h in (i - 1, i, i + 1, i + 2)]
    w = t * n - i
    return [
        y
        + 0.5
        * w
        * (z - x + w * (2 * x - 5 * y + 4 * z - h + w * (3 * y - x - 3 * z + h)))
        for x, y, z, h in zip(a, p, q, c)
    ]


def shaped(rows, u, v):
    y, z, width, height = section(rows, v)
    a = u * tau
    return V((sin(a) * width, y, cos(a) * height + z))


hair = material("Sedge", (0.125, 0.08, 0.04))
silk = material("Flax", (0.237, 0.157, 0.082))
lacquer = material("Bistre", (0.058, 0.026, 0.009))
lacquer.roughness = 0.457
honey = material("Sap", (0.34, 0.177, 0.034))
honey.metallic = 0.326
ink.roughness = 0.15
bronze = material("Cornea", (0.027, 0.016, 0.011))
bronze.roughness = 0.203
for mat in (front, back):
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Roughness"].default_value = 0.762
    node.inputs["Specular IOR Level"].default_value = 0.171
membrane = back.copy()
membrane.name = "Smoky silk"
membrane.surface_render_method = "BLENDED"
m = membrane.node_tree.nodes.get("Principled BSDF")
m.inputs["Alpha"].default_value = 0.68
m.inputs["Roughness"].default_value = 0.483
m.inputs["Metallic"].default_value = 0.173
glow = front.copy()
glow.name = "Lamp light"
node = glow.node_tree.nodes.get("Principled BSDF")
glow.node_tree.links.new(
    node.inputs["Base Color"].links[0].from_socket, node.inputs["Emission Color"]
)
node.inputs["Emission Strength"].default_value = 0.711
node.inputs["Roughness"].default_value = 0.369
node.inputs["Metallic"].default_value = 0.103
spark = material("Fire speck", (0.993, 0.664, 0.153))
spark.use_nodes = True
m = spark.node_tree.nodes.get("Principled BSDF")
m.inputs["Emission Color"].default_value = (1, 0.392, 0.036, 1)
m.inputs["Emission Strength"].default_value = 2.67


def smooth(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def lathe(p, d, rows, m, n=12):
    d = d.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def surface(u, v):
        z, r = section(rows, v)
        return p + d * z + r * (x * cos(u * tau) + y * sin(u * tau))

    b.grid("Turned", surface, n, (len(rows) - 1) * 2, m)


def bristle(p, d, r=0.002, m=hair):
    drift = V(tuple(rng.uniform(-0.012, 0.012) for _ in range(3)))
    tube(
        lambda t: p + d * t + drift * sin(t * pi), lambda t: r * (1 - t) + 0.00011, m, 4
    )


def spike(p, d, r, m):
    lathe(
        p,
        d,
        [
            (0, r),
            (0.183 * d.length, r * 0.752),
            (0.677 * d.length, r * 0.242),
            (d.length, 0.00028),
        ],
        m,
        8,
    )


root = V((0, 0, 0.841))
head = V((0, -0.159, 0.979))
waist = V((0, 0.098, 0.798))
axis = V((0, 0.826, -0.565)).normalized()
normal = axis.cross(X)
center = waist + axis * 0.371
sides = (-1, 1)
legs = {}
wings = {}
feelers = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, q, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = p
    bone.tail = q
    if parent:
        bone.parent = bones[parent]


joint("Root", root, root + Z * 0.106)
joint("Head", head, head - Y * 0.112 + Z * 0.061, "Root")
joint("Tail", waist, center, "Root")
joint("Lantern", center, center + axis * 0.191, "Tail")
joint("Siphon", V((0, -0.377, 1.014)), V((0, -0.419, 0.857)), "Head")
for s in sides:
    k = "." + str(s)

    def feel(t, s=s):
        return V(
            (
                s * (0.05 + 0.243 * abs(t) ** 1.67),
                -0.287 - 0.097 * t + 0.032 * sin(t * pi),
                1.132 + 0.237 * sin(1.78 * t) + 0.019 * t,
            )
        )

    feelers[s] = feel
    joint("Fan" + k, feel(0), feel(0.463), "Head")
    joint("Comb" + k, feel(0.463), feel(1), "Fan" + k)
    for j in range(2):
        label = ("Wing" if j == 0 else "Hindwing") + k
        start = V((s * 0.119, -0.028 + 0.084 * j, 0.955 - 0.044 * j))
        end = start + V((s * (0.908 - 0.136 * j), 0.172 + 0.372 * j, 0.561 - 0.689 * j))
        pivot = start.lerp(end, 0.586)
        joint(label, start, pivot, "Root")
        joint(label + ".Tip", pivot, end, label)
        wings[label] = (start, s, j)
    for i in range(3):
        a = V((s * 0.126, -0.108 + 0.103 * i, 0.781 - 0.031 * i))
        e = V((s * (0.244 + 0.062 * i), -0.325 + 0.221 * i, 0.747 - 0.099 * i))
        w = V((s * (0.311 + 0.066 * i), -0.418 + 0.326 * i, 0.461 - 0.107 * i))
        h = V((s * (0.313 + 0.095 * i), -0.52 + 0.466 * i, 0.238 - 0.076 * i))
        label = f"Leg.{s}.{i}"
        legs[label] = (a, e, w, h, s, i)
        joint(label, a, e, "Root")
        joint(label + ".Shin", e, w, label)
        joint(label + ".Foot", w, h, label + ".Shin")
bpy.ops.object.mode_set(mode="OBJECT")


# A warm undercoat of layered tufts is interspersed with guard hairs.
def tuft(p, d, w, n, mat, tex):
    side = n.cross(d).normalized()

    def tendril(u, t):
        x = 2 * u - 1
        r = (1 - t) ** 0.631 * (0.766 + 0.204 * sin(pi * t) + 0.113 * cos(t * 29))
        return p + d * t + side * (x * w * r) + n * w * (0.43 - 0.42 * abs(x)) * r

    cloth("Down", tendril, 4, 7, mat, lambda u, t: (tex[0] + 10 * u, tex[1] + 25 * t))


b.bone = "Root"
rows = [
    (-0.289, 0.911, 0, 0),
    (-0.252, 0.913, 0.097, 0.111),
    (-0.182, 0.906, 0.138, 0.151),
    (-0.073, 0.873, 0.181, 0.179),
    (0.028, 0.841, 0.19, 0.181),
    (0.124, 0.819, 0.143, 0.148),
    (0.22, 0.792, 0.106, 0.116),
    (0.292, 0.759, 0, 0),
]


def barrel(u, v):
    return shaped(rows, u, v)


body = cloth(
    "Wool",
    barrel,
    53,
    28,
    back,
    lambda u, v: (316 + 24 * sin(tau * u), 179 + 91 * v - 4 * cos(tau * u)),
)


def fur(fn, count, length, width, tex):
    for i in range(count):
        u = i * 0.618033 % 1
        v = rng.uniform(0.117, 0.876)
        p = fn(u, v)
        n = V((sin(tau * u), 0, cos(tau * u)))
        d = (n * 0.46 + Y * 0.817 - Z * 0.41) * rng.uniform(0.62, 1.13) * length
        tuft(p, d, width, n, back, (tex[0] + 8 * sin(tau * u), tex[1] + 34 * v))
        if i % 2 == 0:
            bristle(p, d * 1.26, 0.0022, hair if i % 4 == 0 else silk)


fur(barrel, 219, 0.117, 0.019, (307, 165))
# A falling ruff covers the hollow between the jaws and forelegs.
for i in range(76):
    x = (i * 0.618033 % 1 - 0.5) * 0.251
    h = rng.uniform(0.877, 0.988)
    p = V((x, -0.266 + 0.053 * abs(x / 0.133), h))
    d = V((x * 0.119, -0.036, rng.uniform(-0.142, -0.059)))
    tuft(p, d, 0.024, -Y, front, (221 + 18 * x / 0.127, 226 + 19 * sin(i)))
    bristle(p, d * 1.13, 0.0035, hair if i % 2 else silk)
# The abdomen is a lantern inside a rigid branched cage. A varied
# thickness to the luminous panels lets the light die from the edges in.
b.bone = "Tail"


def bulb(u, v, scale=1):
    a = u * tau + 0.109 * sin(v * 4)
    r = sin(pi * v) * (0.249 - 0.027 * cos(pi * v) + 0.004 * sin(13 * a + 14 * v))
    return (
        center
        + axis * (-0.376 * cos(pi * v))
        + scale * r * (X * sin(a) - normal * cos(a))
    )


def channel(j, t):
    return j / 8 + 0.011 * sin(t * 9 + (j % 8) * 5) * sin(t * pi)


def latitude(i, u):
    return (
        [0.053, 0.204, 0.332, 0.489, 0.638, 0.786, 0.948][i]
        + 0.012 * sin(u * 8 * pi + i)
        + 0.008 * cos(u * 16 * pi)
    )


cloth(
    "Smoked caul",
    lambda u, v: bulb(u, v, 0.928),
    86,
    43,
    back,
    lambda u, v: (323 + 45 * sin(tau * u), 253 + 39 * v + 7 * cos(tau * u)),
)
for j in range(8):
    tube(
        lambda t: bulb(channel(j, t), t, 1.026),
        lambda t: 0.006 + 0.006 * sin(pi * t),
        lacquer,
        37,
    )
    tube(lambda t: bulb(channel(j, t), t, 1.065), 0.0029, hair, 39)
for i in range(7):
    tube(lambda t: bulb(t, latitude(i, t), 1.036), 0.0089, lacquer, 88)
    tube(lambda t: bulb(t, latitude(i, t), 1.062), 0.0026, hair, 88)
    for j in range(8):
        t = latitude(i, j / 8)
        p = bulb(channel(j, t), t, 1.038)
        orb(p, (0.014, 0.014, 0.015), dark, 10)
        out = (p - center).normalized()
        spike(p, out * 0.027 + axis * 0.027, 0.007, bronze)
        bristle(p, out * 0.023 + axis * 0.053, 0.002, horn)
for i in range(6):
    for j in range(8):

        def pane(u, v):
            a = (j + u) / 8
            t = (1 - v) * latitude(i, a) + v * latitude(i + 1, a)
            return (
                a
                + (1 - u) * (channel(j, t) - j / 8)
                + u * (channel(j + 1, t) - (j + 1) / 8),
                t,
            )

        def amber(u, v):
            a, t = pane(u, v)
            return bulb(a, t, 0.972 + 0.048 * sin(pi * u) * sin(pi * v))

        b.bone = "Lantern"
        dx = rng.uniform(-5, 7)
        dy = rng.uniform(-7, 7)
        cloth(
            "Amber pane",
            amber,
            11,
            9,
            glow,
            lambda u, v: (
                404 + dx + 36 * (u - 0.5),
                347 + dy + 23 * (v - 0.5) + 125 * (0.6 - (v + i) / 6) ** 2,
            ),
        )
        for n in range(2):
            a = rng.uniform(0.12, 0.82)
            t = rng.uniform(0.14, 0.86)
            p = amber(a, t)
            orb(p + (p - center).normalized() * 0.002, (0.003, 0.003, 0.0039), spark, 7)
        b.bone = "Tail"
        for n in range(2):
            a = rng.uniform(0.12, 0.76)
            t = rng.uniform(0.216, 0.752)

            def thread(f):
                x, y = pane(a + 0.143 * sin(f * 7 + n) + 0.069 * f, t * f)
                return bulb(x, y, 1.034)

            tube(thread, 0.0019 if n else 0.0013, hair, 9)
for j in range(73):
    u = j * 0.61803 % 1
    p = bulb(u, rng.uniform(0.096, 0.299), 1.039)
    n = (p - center).normalized()
    tuft(p, n * 0.044 + axis * 0.116, 0.022, n, back, (302 + 16 * sin(tau * u), 221))
for j in range(31):
    a = tau * j / 31
    n = X * sin(a) - normal * cos(a)
    p = bulb(j / 31, 0.881, 1.042)
    bristle(p, n * 0.02 + axis * rng.uniform(0.049, 0.133), 0.0049, hair)
p = center + axis * 0.367
lathe(p, axis, [(0, 0.059), (0.02, 0.035), (0.043, 0.017), (0.087, 0.0009)], dark)
# Outline stations are measured on the independent rear painting.
# Membrane, costa, cross-veins and torn trailing edges share the same
# deformation weights, keeping each translucent panel attached in flight.
fore = [
    (353, 208, 209),
    (381, 177, 209),
    (415, 137, 211),
    (448, 101, 204),
    (482, 74, 193),
    (512, 57, 183),
    (544, 47, 166),
    (573, 45, 136),
    (593, 51, 105),
    (604, 58, 86),
    (608, 69, 71),
]
hind = [
    (354, 219, 220),
    (376, 216, 237),
    (399, 216, 254),
    (424, 218, 275),
    (449, 217, 296),
    (474, 216, 306),
    (497, 214, 314),
    (521, 217, 315),
    (544, 224, 311),
    (561, 239, 303),
    (575, 259, 295),
    (577, 276, 279),
]


def flex(obj, label, weight):
    tip = label + ".Tip"
    base = obj.vertex_groups[label]
    g = obj.vertex_groups.new(name=tip)
    for i in range(len(obj.data.vertices)):
        w = smooth((weight(i) - 0.393) / 0.368)
        base.add([i], 1 - w, "REPLACE")
        if w > 0:
            g.add([i], w, "REPLACE")


for label, (a, s, j) in wings.items():
    b.bone = label

    def station(t, r):
        x, top, bottom = section(hind if j else fore, t)
        return x, top + (bottom - top) * r

    def foil(t, r):
        x, z = station(t, r)
        span = (x - 353) / 255
        notch = (max(0, sin(24 * t + 3 * s)) ** 17) * r**4
        return a + V(
            (
                s * 0.91 * span,
                (0.548 if j else 0.144) * span
                + 0.038 * sin(4 * t)
                + (0.196 * r - 0.063) * sin(pi * t),
                0.00366 * ((219 if j else 209) - z)
                + 0.026 * notch
                + 0.008 * sin(t * 21) * r * r,
            )
        )

    obj = cloth(
        "Fritillary silk",
        foil,
        67,
        14,
        membrane,
        lambda t, r: station(t, 0.038 + 0.916 * r),
    )
    flex(obj, label, lambda i: (i % 68) / 67)

    def veins(lo, hi, fn, r, m, n):
        def loc(t):
            return lo + t * (hi - lo)

        tube(lambda t: foil(loc(t), fn(t)), lambda t: r * (1 - 0.78 * t), m, n)
        obj = bpy.context.collection.objects[-1]
        flex(obj, label, lambda i: loc((i % (n + 1)) / n))

    veins(0, 1, lambda t: 0, 0.0084, hair, 51)
    veins(0, 1, lambda t: 1, 0.0043, hair, 54)
    veins(0, 1, lambda t: 0.492 + 0.133 * sin(t * 4.69), 0.0067, honey, 51)
    veins(0, 0.798, lambda t: 0.142 + 0.086 * sin(t * 3.34), 0.0047, hair, 37)
    for i in range(8):
        t = 0.047 + 0.094 * i
        start = 0.492 + 0.133 * sin(t * 4.69)
        veins(
            t,
            t + 0.165,
            lambda u: start + (1 - start) * u - 0.061 * sin(pi * u),
            0.0034,
            hair,
            11,
        )
        veins(
            t,
            t + 0.146,
            lambda u: start * (1 - u) + 0.076 * sin(pi * u),
            0.0031,
            hair,
            11,
        )
        veins(t + 0.081, t + 0.166, lambda u: 0.167 + 0.191 * u, 0.0024, honey, 7)
        veins(t + 0.077, t + 0.173, lambda u: 0.777 + 0.076 * u, 0.0024, honey, 7)
    for j2 in range(15):
        r = j2 / 15
        p = foil(r * 0.171, r)
        bristle(p, V((s * 0.082, 0.031, 0.009 if j else 0.065)), 0.0032, hair)
# Head and eyes. Separate comb bones carry two opposed rows of barbs.
b.bone = "Head"
skull = [
    (-0.386, 1.021, 0, 0),
    (-0.344, 1.041, 0.08, 0.078),
    (-0.297, 1.054, 0.116, 0.109),
    (-0.243, 1.041, 0.127, 0.111),
    (-0.186, 1.016, 0.119, 0.095),
    (-0.125, 0.986, 0, 0),
]


def mask(u, v):
    return shaped(skull, u, v)


cloth(
    "Face",
    mask,
    48,
    26,
    front,
    lambda u, v: (249 + 11 * sin(tau * u), 188 - 22 * cos(tau * u) + 11 * v),
)
fur(mask, 118, 0.071, 0.012, (310, 149))
for s in sides:
    k = "." + str(s)
    b.bone = "Head"
    n = V((s * 0.744, -0.654, 0.149)).normalized()
    x = Z.cross(n).normalized()
    z = n.cross(x)
    axes = (x, z, n)
    c = V((s * 0.074, -0.316, 1.049))
    orb(c, (0.058, 0.065, 0.038), dark, 20, axes)
    ring(c + n * 0.024, x * 0.051, z * 0.057, 0.0052, lacquer)
    orb(c + n * 0.026, (0.048, 0.055, 0.036), ink, 31, axes)
    for i in range(86):
        a = i * 0.618033 * tau
        r = 0.948 * ((i + 0.037) / 86) ** 0.5
        h = (1 - r * r) ** 0.5
        t = n * h + (x * cos(a) + z * sin(a)) * r
        p = c + n * (0.026 + 0.035 * h) + r * (x * 0.047 * cos(a) + z * 0.054 * sin(a))
        d = t.cross(z).normalized()
        orb(
            p,
            (0.0055, 0.0055, 0.0036),
            bronze if i % 8 == 3 else ink,
            6,
            (d, t.cross(d), t),
        )
    orb(c + n * 0.06 + z * 0.021 - x * 0.011, (0.0048, 0.0061, 0.0022), glint, 9, axes)
    orb(c + n * 0.063 + z * 0.012 - x * 0.003, (0.002, 0.0026, 0.0014), glint, 8, axes)
    for i in range(31):
        a = i * tau / 31
        p = c + n * 0.011 + x * 0.051 * cos(a) + z * 0.057 * sin(a)
        d = V((s * 0.027, 0.03, 0.043 * sin(a)))
        tuft(p, d, 0.012, n, front, (216, 197 + 0.059 * i))
    for i in range(29):
        p = V((s * i * 0.0023, -0.351 + 0.0013 * i, 1.095 - 0.002 * i))
        bristle(
            p, V((s * 0.011, 0.023, 0.066 - 0.001 * i)), 0.0036, silk if i % 4 else hair
        )
    for i in range(23):
        p = V((s * (0.026 + 0.0012 * i), -0.336 - 0.0012 * i, 1.011 - 0.001 * i))
        bristle(p, V((s * 0.023, -0.024, -0.054 - 0.021 * rng.random())), 0.0028, hair)
    curve = feelers[s]
    for j, (lo, hi) in enumerate(((0, 0.463), (0.463, 1))):
        b.bone = ("Fan" if not j else "Comb") + k
        tube(
            lambda t: curve(lo + (hi - lo) * t),
            lambda t: 0.009 - 0.0076 * (lo + (hi - lo) * t),
            lacquer,
            21,
        )
        orb(curve(lo), (0.008, 0.008, 0.008), dark, 10)
        for i in range(14):
            t = lo + (hi - lo) * (i + 0.58) / 14
            p = curve(t)
            along = (curve(t + 0.001) - p).normalized()
            for sign in sides:
                width = sin(pi * t) ** 0.737 * (0.061 if sign == 1 else 0.026)
                d = V((s * along.z, 0, -s * along.x)) * sign
                tube(
                    lambda f: p
                    + width * (d * f + along * abs(f) ** 1.6)
                    + Y * 0.009 * sin(pi * f),
                    lambda f: 0.0027 * (1 - f) + 0.00016,
                    hair if sign < 0 else horn,
                    8,
                )
b.bone = "Siphon"
for s in sides:

    def sucker(t):
        return V(
            (
                s * (0.018 - 0.012 * t),
                -0.375 - 0.042 * t - 0.029 * sin(t * pi),
                1.019 - 0.183 * t,
            )
        )

    tube(sucker, lambda t: 0.013 * (1 - t) + 0.0017, lacquer, 23)
    tube(
        lambda t: sucker(t) - Y * 0.011 * (1 - t),
        lambda t: 0.0033 * (1 - t) + 0.00031,
        horn,
        17,
    )
for label, (a, e, w, h, s, i) in legs.items():
    for j, (p, q, r) in enumerate(((a, e, 0.032), (e, w, 0.018), (w, h, 0.012))):
        b.bone = label + ("", ".Shin", ".Foot")[j]
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def segment(u, v):
            return p.lerp(q, v) + (x * cos(tau * u) + y * sin(tau * u)) * r * (
                0.874 - 0.272 * v + 0.131 * sin(pi * v) + 0.079 * sin(33 * v)
            )

        cloth(
            "Joint",
            segment,
            14,
            14,
            front,
            lambda u, t: (326 + 8 * sin(u * tau), 337 + 52 * t),
        )
        orb(p, (r, r, r), dark)
        tube(
            lambda t: segment(0.177, t), lambda t: 0.0027 * (1 - t) + 0.00014, hair, 14
        )
        for z in range((13, 6, 4)[j]):
            t = (z + 0.531) / (13, 6, 4)[j]
            for sign in sides:
                p2 = segment(0.184 * sign, t)
                d2 = y * 0.027 * sign + d * 0.024
                if j == 0:
                    bristle(p2, d2 - Z * 0.019, 0.0034)
                else:
                    spike(p2, d2, 0.0051, horn if z % 3 == 1 else hair)
    for sign in sides:
        tube(
            lambda t: h
            + V(
                (
                    0.026 * s * t + 0.011 * sign * t,
                    -0.066 * t,
                    0.006 * sin(t * pi) - 0.044 * t,
                )
            ),
            lambda t: 0.007 * (1 - t) + 0.00028,
            dark,
            12,
        )
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Dunmire cresset"
counts = dict(Idle=84, Move=30, Attack=72, Hit=18, Victory=66, Yield=54)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    idle = name == "Idle"
    walk = name == "Move"
    hover = sin(p) * idle
    swerve = sin(p) * walk
    travel = sin(pi * t) ** 2 * walk
    gather = atk(0, 6, 8, 16)
    climb = atk(6, 24, 26, 39)
    darken = atk(6, 12, 25, 29)
    flare = atk(25, 29, 33, 41)
    drop = atk(24, 36, 38, 48)
    sweep = atk(27, 38, 39, 62)
    catch = atk(37, 45, 49, 59)
    drift = atk(47, 55, 57, 69)
    hit = beat("Hit", 0, 0.148, 0.196, 0.531)
    recoil = beat("Hit", 0.171, 0.537, 0.593, 1)
    show = beat("Victory", 0.04, 0.467)
    bloom = beat("Victory", 0.19, 0.46, 0.597, 0.853)
    tail = beat("Victory", 0.531, 0.755)
    weak = beat("Yield", 0.068, 0.683)
    shut = beat("Yield", 0.396, 0.934)
    bodyroll = (
        0.053 * hover
        + 0.141 * swerve
        - 0.137 * gather
        + 0.163 * climb
        - 0.096 * drop
        + 0.144 * catch
        + 0.334 * hit
        - 0.118 * recoil
        + 0.137 * show
        - 0.261 * weak
    )
    pitch = (
        0.027 * hover
        + 0.023 * swerve
        + 0.223 * travel
        + 0.132 * gather
        - 0.293 * climb
        + 0.572 * drop
        - 0.257 * catch
        + 0.083 * drift
        - 0.257 * hit
        + 0.118 * recoil
        - 0.123 * show
        + 0.211 * weak
    )
    yaw = (
        0.162 * hover
        - 0.17 * swerve
        + 0.064 * gather
        - 0.19 * climb
        + 0.026 * drop
        + 0.327 * catch
        - 0.196 * drift
        + 0.258 * hit
        - 0.143 * recoil
        + 0.917 * show
        - 0.464 * tail
        - 0.346 * weak
    )
    spin = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, bodyroll)
    shift = V(
        (
            0.062 * hover
            + 0.084 * swerve
            + 0.04 * gather
            - 0.144 * climb
            + 0.046 * drop
            + 0.115 * catch
            - 0.096 * hit
            + 0.076 * recoil
            + 0.103 * show
            - 0.07 * weak,
            0.038 * hover
            + 0.053 * swerve
            + 0.132 * gather
            + 0.184 * climb
            - 0.752 * sweep
            + 0.094 * drift
            + 0.128 * hit
            + 0.112 * show
            + 0.078 * weak,
            0.057
            + 0.043 * hover
            + 0.083 * travel
            + 0.062 * sin(2 * p) * walk
            + 0.786 * climb
            + 0.126 * drop
            + 0.093 * catch
            + 0.062 * drift
            + 0.089 * hit
            + 0.048 * recoil
            + 0.142 * show
            + 0.102 * bloom
            - 0.053 * weak,
        )
    )
    key(
        "Head",
        Q(
            Z,
            -0.237 * hover
            + 0.124 * swerve
            - 0.116 * gather
            + 0.244 * climb
            - 0.188 * catch
            + 0.232 * hit
            - 0.138 * show
            + 0.116 * weak,
        )
        @ Q(
            X,
            0.063 * hover
            - 0.086 * travel
            + 0.127 * climb
            + 0.091 * drop
            + 0.12 * recoil
            - 0.117 * show
            + 0.349 * shut,
        ),
    )
    key(
        "Siphon",
        Q(
            X,
            0.137 * hover
            + 0.328 * gather
            + 0.48 * climb
            - 0.518 * drop
            + 0.317 * catch
            + 0.241 * hit
            - 0.157 * bloom
            + 0.586 * weak,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.071 * hover
            + 0.152 * swerve
            - 0.206 * gather
            + 0.267 * climb
            - 0.17 * catch
            - 0.238 * hit
            + 0.136 * show
            + 0.231 * weak,
        )
        @ Q(
            X,
            0.077 * hover
            - 0.085 * travel
            - 0.068 * gather
            + 0.107 * climb
            - 0.207 * drop
            + 0.266 * catch
            + 0.147 * recoil
            - 0.134 * show
            + 0.234 * tail
            - 0.136 * weak,
        ),
    )
    key("Lantern")
    brightness = (
        1
        + 0.005 * hover
        + 0.004 * swerve
        - 0.31 * darken
        + 0.012 * flare
        - 0.278 * hit
        - 0.146 * bloom * (1 + cos(p * 5))
        - 0.438 * shut
    )
    lamp = rig.pose.bones["Lantern"]
    lamp.scale = V((1, 1, 1)) * brightness
    lamp.keyframe_insert("scale", frame=round(t * counts[name]))
    for s in sides:
        k = "." + str(s)
        key(
            "Fan" + k,
            Q(
                X,
                0.121 * hover
                + 0.11 * travel
                + 0.21 * gather
                + 0.304 * climb
                - 0.157 * drop
                + 0.326 * catch
                + 0.296 * hit
                - 0.115 * bloom
                + 0.508 * shut,
            )
            @ Q(
                Y,
                s
                * (
                    0.124 * hover
                    + 0.086 * swerve
                    - 0.291 * gather
                    + 0.267 * climb
                    - 0.156 * flare
                    + 0.119 * drop
                    - 0.16 * hit
                    + 0.13 * show
                    + 0.144 * weak
                ),
            ),
        )
        key(
            "Comb" + k,
            Q(
                Z,
                s
                * (
                    0.124 * hover
                    - 0.138 * travel
                    + 0.374 * climb
                    - 0.333 * drop
                    + 0.241 * catch
                    + 0.442 * hit
                    + 0.193 * bloom
                    + 0.537 * weak
                ),
            ),
        )
    for label, (a, s, j) in wings.items():
        phase = p * dict(Idle=10, Move=5, Attack=9, Hit=2, Victory=9, Yield=4)[name]
        stroke = sin(phase - 0.618 * j)
        drag = cos(phase - 0.618 * j)
        force = (
            1 - 0.633 * weak - 0.227 * shut - 0.666 * drop - 0.554 * hit - 0.611 * flare
        )
        open_angle = (
            (0.571 + 0.144 * travel + 0.114 * climb) * stroke * force
            - 0.327 * gather
            + 0.33 * flare
            + 0.523 * drop
            - 0.492 * catch
            + 0.17 * drift
            + (0.262 + 0.217 * s) * hit
            - 0.312 * recoil
            + 0.219 * bloom
            - 0.691 * weak
        )
        fan = (
            0.223 * drag * force
            + 0.141 * travel
            - 0.186 * gather
            + 0.213 * climb
            + 0.441 * drop
            - 0.221 * catch
            + 0.267 * hit
            + 0.493 * weak
            + 0.311 * shut
        )
        key(
            label,
            Q(Z, s * fan)
            @ Q(Y, s * open_angle)
            @ Q(X, 0.184 * stroke - 0.163 * j * drag + 0.17 * drop + 0.327 * weak),
        )
        key(
            label + ".Tip",
            Q(
                Y,
                s
                * (
                    -0.231 * drag * force
                    + 0.087 * stroke
                    + 0.131 * drop
                    + 0.236 * hit
                    - 0.239 * weak
                ),
            )
            @ Q(Z, s * (0.098 * stroke * force + 0.142 * flare + 0.317 * weak)),
        )
    clearance = 1
    for label, (a, e, w, h, s, i) in legs.items():
        wave = sin(p + 1.11 * i + 0.736 * s) * (idle or walk)
        fore = i == 0
        hook = Q(
            X,
            0.112 * wave
            - 0.386 * travel
            + 0.281 * gather
            - 0.352 * climb
            - 0.437 * drop * fore
            + 0.297 * catch
            + 0.237 * hit
            - 0.123 * show
            + 0.178 * weak,
        )
        lift = Q(
            Y,
            s
            * (
                0.103 * wave
                + 0.132 * travel
                + 0.115 * gather
                + 0.183 * climb
                - 0.235 * drop
                + 0.091 * catch
                + 0.189 * hit
                - 0.167 * show
                + 0.274 * weak
            ),
        )
        thigh = hook @ lift
        shin = Q(
            X,
            -0.144 * wave
            - 0.238 * travel
            - 0.231 * gather
            - 0.172 * climb
            - 0.348 * drop * fore
            + 0.247 * catch
            + 0.241 * recoil
            - 0.093 * show
            + 0.463 * shut,
        )
        toe = Q(
            X,
            0.107 * wave
            + 0.207 * gather
            + 0.212 * climb
            - 0.288 * drop * fore
            - 0.165 * catch
            + 0.361 * hit
            + 0.379 * shut,
        )
        key(label, thigh)
        key(label + ".Shin", shin)
        key(label + ".Foot", toe)
        for sign in sides:
            tip = h + V((s * 0.026 + sign * 0.011, -0.066, -0.044))
            pos = a + thigh @ (e - a + shin @ (w - e + toe @ (tip - w)))
            clearance = min(clearance, (root + shift + spin @ (pos - root)).z)
    shift.z += max(0.045 - clearance, 0)
    key("Root", spin, shift)


bake(rig, tuple(counts.values()), pose)
