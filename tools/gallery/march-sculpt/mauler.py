"""Scoria Mauler. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Scoria Mauler"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 51160
rng = random.Random(9043)
b = portrait(rig)
front = paint("Forge hide", src.parent / "march-concepts/scoria_mauler.webp")
back = paint(
    "Blistered basalt", src.parent / "march-back-paintings/scoria_mauler-rear.webp"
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
dark = material("Umber", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))

glint = material("Sky reflection", (0.95, 0.93, 0.873))
horn = material("Mottled horn", (0.232, 0.164, 0.102))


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


for m in (front, back):
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.743
    shader.inputs["Specular IOR Level"].default_value = 0.174


# Glassy patches on the broken crust are interspersed with old cooled ash.
def glow(name, rgb, energy):
    m = material(name, rgb)
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Specular IOR Level"].default_value = 0.147
    shader.inputs["Emission Color"].default_value = (*rgb, 1)
    shader.inputs["Emission Strength"].default_value = energy
    return m


coal = material("Carbon", (0.012, 0.006, 0.005))
hide = material("Leather", (0.065, 0.021, 0.015))
hair = material("Oxide", (0.093, 0.036, 0.017))
red = glow("Cooling seam", (0.472, 0.031, 0.001), 0.61)
orange = glow("Kiln", (0.93, 0.081, 0.002), 1.31)
hot = glow("Inclusion", (1, 0.314, 0.018), 3.42)
amber = glow("Eye amber", (0.397, 0.106, 0.004), 0.671)
copper = material("Copper growth", (0.453, 0.193, 0.067))
copper.metallic = 0.821
copper.roughness = 0.36
bright = material("Worn copper", (0.743, 0.484, 0.217))
bright.metallic = 0.61
bright.roughness = 0.31
ink.roughness = 0.19
fog = material("Sulphur vapour", (0.626, 0.557, 0.494))
fog.use_nodes = True
fog.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.073
fog.surface_render_method = "BLENDED"


def smooth(v):
    t = max(0, min(1, v))
    return t * t * (3 - 2 * t)


def square(x, p=0.59):
    return abs(x) ** p * (1 if x >= 0 else -1)


root = V((0, -0.069, 1.028))
neck = V((0, -0.59, 1.164))
head = V((0, -0.967, 1.17))
tail = V((0, 1.046, 1.166))
sides = (-1, 1)
eyes = {}
ears = {}
legs = {}
vent = V((0.069, -1.791, 0.837))
stored = V((0.01, -1.163, 1.048))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, q, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = p
    j.tail = q
    if parent:
        j.parent = bones[parent]


joint("Root", root, root + Z * 0.239)
joint("Neck", neck, head, "Root")
joint("Head", head, head - Y * 0.43 - Z * 0.16, "Neck")
joint("Jaw", V((0, -1.093, 0.931)), V((0, -1.574, 0.744)), "Head")
joint("Tail", tail, tail + V((0, 0.147, -0.491)), "Root")
joint("Switch", tail + V((0, 0.147, -0.491)), tail + V((0, 0.153, -0.857)), "Tail")
joint("Dorsal detail", V((0, -0.417, 1.612)), V((0, -0.163, 1.984)), "Root")
for i in range(4):
    joint(f"Breath.{i}", stored, stored - Y * 0.127, "Head")
for s in sides:
    k = f".{s}"
    eyes[s] = V((s * 0.216, -1.319, 1.162))
    ears[s] = V((s * 0.224, -1.095, 1.327))
    joint("Eye" + k, eyes[s], eyes[s] - Y * 0.05, "Head")
    joint("Ear" + k, ears[s], ears[s] + V((s * 0.214, 0.124, 0.251)), "Head")
    joint(
        "Ruff" + k, V((s * 0.231, -1.124, 1.002)), V((s * 0.361, -0.764, 0.857)), "Head"
    )
    for f in sides:
        fore = f < 0
        label = ("Fore" if fore else "Hind") + k
        a = V((s * 0.314, -0.477, 1.051)) if fore else V((s * 0.301, 0.701, 0.973))
        e = V((s * 0.412, -0.337, 0.632)) if fore else V((s * 0.386, 1.011, 0.568))
        w = V((s * 0.457, -0.682, 0.179)) if fore else V((s * 0.407, 0.84, 0.167))
        h = w - Y * 0.146 - Z * 0.123
        joint(label, a, e, "Root")
        joint(label + ".Lower", e, w, label)
        joint(label + ".Foot", w, h, label + ".Lower")
        legs[label] = a, e, w, h, s, f
bpy.ops.object.mode_set(mode="OBJECT")


# A curved lock with a darker root and thin, kinked hair tips.
def lock(p, vector, width, m=None, n=6):
    x = vector.orthogonal().normalized()
    y = vector.normalized().cross(x)
    wave = rng.uniform(-0.141, 0.141) * vector.length
    bend = rng.uniform(-0.219, 0.219) * vector.length

    def tuft(t, u):
        q = p + vector * t + x * (wave * sin(t * 4.21) * t) + y * (bend * sin(t * pi))
        return q + width * (x * cos(tau * u) + y * 0.61 * sin(tau * u)) * (
            (1 - t) ** 1.346 + 0.021
        )

    b.grid("Bristle", tuft, n, 4, m or rng.choice([coal, coal, dark, hide, hair]))


# The shoulder mass rises sharply in front of the narrower hindquarters.
rows = [
    (-1.079, 1.101, 0, 0),
    (-0.926, 1.139, 0.317, 0.373),
    (-0.722, 1.164, 0.463, 0.575),
    (-0.507, 1.166, 0.542, 0.667),
    (-0.277, 1.129, 0.574, 0.648),
    (-0.027, 1.059, 0.546, 0.601),
    (0.242, 1.042, 0.489, 0.514),
    (0.503, 1.041, 0.446, 0.469),
    (0.784, 1.007, 0.449, 0.438),
    (1.013, 0.995, 0.321, 0.341),
    (1.142, 0.988, 0, 0),
]


def trunk(u, v):
    p = shaped(rows, u, v)
    a = tau * u
    p.z += 0.049 * cos(3 * a) * sin(v * pi) - 0.059 * sin(5 * a) ** 2 * sin(v * pi) ** 3
    p.x *= 1 + 0.017 * sin(a * 9 + v * 41)
    return p


def bark(u, v):
    p = trunk(u, v)
    return (184 + 107 * p.y, 308 - 117 * (p.z - 1) + 21 * p.x)


b.bone = "Root"
body = cloth("Kiln flank", trunk, 72, 55, front, bark)


# Individual spalls use an irregular broken lip and a raised elliptical
# ridge. Their source texture is taken from different patches of crust.
def flake(pt, x, y, n, r, q, h, heat=True):
    phase = rng.random() * tau
    c, d = rng.choice([(274, 171), (313, 156), (164, 239), (117, 262), (249, 216)])
    h0 = rng.uniform(0.66, 1.166)

    def shape(u, t):
        a = tau * u
        edge = (
            1
            + 0.098 * sin(5 * a + phase)
            + 0.051 * cos(7 * a - 3 * phase)
            + 0.043 * cos(11 * a)
        )
        rad = (0.904 + 0.111 * sin(pi * t)) * (1 - smooth((t - 0.482) / 0.518))
        w = rad * edge
        along = square(sin(a), 0.691) * w
        cross = square(cos(a), 0.733) * w
        relief = (
            -0.977
            + 1.703 * smooth(t / 0.477)
            + 0.264 * t
            + 0.352 * along
            + 0.116 * sin(3 * a + phase) * w
        ) * h0
        return pt + x * (r * cross) + y * (q * along) + n * (h * relief)

    def tex(u, t):
        p = shape(u, t) - pt
        return c + 149 * p.dot(x), d + 142 * p.dot(y)

    panel = cloth("Vesicular basalt", shape, 16, 6, front, tex)
    for face in panel.data.polygons:
        face.use_smooth = False
    if heat:
        a = rng.random()
        length = rng.uniform(0.212, 0.513)

        def seam(t):
            return shape(a + t * length, 0.424)

        tube(seam, lambda t: 0.001 + 0.008 * sin(pi * t), red, 12)
        tube(
            lambda t: seam(0.132 + 0.661 * t) + n * 0.004,
            lambda t: 0.0007 + 0.0044 * sin(pi * t),
            orange,
            8,
        )
        for i in range(3):
            p = seam(rng.random()) + n * 0.006
            orb(p, (0.004, 0.006, 0.004), hot if i == 0 else red, 5)
    return shape


for side in sides:
    for i in range(9):
        v = 0.117 + 0.093 * i
        for j in range(5 if 1 <= i <= 7 else 4):
            u = side * (
                0.014 + 0.052 * j + 0.019 * (i % 2) + rng.uniform(-0.009, 0.009)
            )
            t = v + rng.uniform(-0.013, 0.013)
            p = trunk(u, t)
            x = (trunk(u + 0.009, t) - trunk(u - 0.009, t)).normalized()
            y = (trunk(u, t + 0.031) - trunk(u, t - 0.031)).normalized()
            n = x.cross(y).normalized()
            if n.dot(p - V((0, p.y, 1.08))) < 0:
                n = -n
            flake(
                p + n * 0.012,
                x,
                n.cross(x),
                n,
                rng.uniform(0.124, 0.178),
                rng.uniform(0.139, 0.204),
                rng.uniform(0.049, 0.096),
                rng.random() < 0.79,
            )
    for i in range(116):
        u = rng.uniform(0.226, 0.497) * side
        v = rng.uniform(0.103, 0.912)
        p = trunk(u, v)
        lock(
            p,
            V(
                (
                    side * rng.uniform(0.026, 0.085),
                    rng.uniform(0.061, 0.176),
                    max(0.433 - p.z, rng.uniform(-0.232, -0.091)),
                )
            ),
            rng.uniform(0.009, 0.036),
        )
b.bone = "Dorsal detail"
for i in range(178):
    v = rng.uniform(0.072, 0.534)
    u = rng.uniform(-0.056, 0.056)
    p = trunk(u, v) + Z * 0.025
    length = 1.157 - abs(0.29 - v) * 2.36
    lock(
        p,
        V(
            (
                rng.uniform(-0.097, 0.097),
                rng.uniform(0.137, 0.416),
                rng.uniform(0.167, 0.271),
            )
        )
        * length,
        rng.uniform(0.019, 0.048),
        n=8,
    )

# The deep wedge of the skull sits beneath a raised brow. A ribbed bridge
# rolls into a separate flattened disk of cartilage.
b.bone = "Neck"
bridge = [
    (-1.246, 1.064, 0.01, 0.01),
    (-1.084, 1.099, 0.319, 0.38),
    (-0.889, 1.126, 0.404, 0.436),
    (-0.712, 1.151, 0.381, 0.394),
    (-0.437, 1.138, 0.039, 0.041),
]
cloth(
    "Deep neck",
    lambda u, v: shaped(bridge, u, v),
    41,
    24,
    front,
    lambda u, v: (371 - 66 * v, 319 - 53 * cos(tau * u)),
)
b.bone = "Head"
skull = [
    (-1.758, 0.837, 0.1, 0.117),
    (-1.623, 0.885, 0.131, 0.143),
    (-1.496, 0.956, 0.153, 0.193),
    (-1.391, 1.033, 0.211, 0.244),
    (-1.253, 1.088, 0.296, 0.289),
    (-1.112, 1.086, 0.354, 0.355),
    (-0.984, 1.102, 0.319, 0.334),
    (-0.882, 1.093, 0.208, 0.212),
    (-0.791, 1.107, 0.001, 0.001),
]


def face(u, v):
    p = shaped(skull, u, v)
    p.x *= 1 - 0.181 * exp(
        -(((p.z - 1.159) / 0.049) ** 2) - ((p.y + 1.313) / 0.071) ** 2
    )
    p.z += max(0, cos(u * tau)) ** 2 * (
        0.012 * sin(98 * v) * max(0, 1 - v * 2.15) + 0.019 * sin(tau * u * 6) ** 2
    )
    return p


def skin(u, v):
    p = face(u, v)
    return (411 - 104 * (p.y + 1.2) + 18 * p.x, 288 - 105 * (p.z - 1))


cloth("Blunt muzzle", face, 63, 55, front, skin)
for i in range(5):
    t = 0.057 + i * 0.046
    tube(
        lambda u: face((u - 0.5) * 0.54, t),
        lambda u: 0.001 + 0.006 * sin(pi * u),
        hide,
        22,
    )
    tube(lambda u: face((u - 0.5) * 0.54, t + 0.009), 0.0031, horn, 19)
snout = V((0, -1.755, 0.839))


def disk(u, v):
    a = u * tau
    r = sin(v * pi) ** 0.648
    return snout + V(
        (
            0.158 * square(cos(a), 0.89) * r,
            0.063 * cos(v * pi) + 0.021 * r * sin(a),
            0.126 * r * sin(a) - 0.023 * r * cos(a) ** 4,
        )
    )


cloth(
    "Snout",
    disk,
    47,
    26,
    front,
    lambda u, v: (
        515 + 19 * cos(tau * u) * sin(pi * v),
        341 - 16 * sin(tau * u) * sin(pi * v),
    ),
)
tube(lambda u: disk(u, 0.619), 0.008, hide, 38)
for s in sides:
    x = V((s * 0.958, 0.27, 0.039)).normalized()
    n = V((s * 0.273, -0.958, 0.183)).normalized()
    z = n.cross(x).normalized() * s
    p = V((s * 0.069, -1.81, 0.836))
    ring(p, x * 0.046, z * 0.053, 0.009, hide)
    ring(p + n * 0.006, x * 0.036, z * 0.043, 0.008, coal)

    def nostril(u, v):
        a = u * tau
        return (
            p
            + n * (0.021 - 0.019 * v)
            + (0.032 * x * cos(a) + 0.039 * z * sin(a)) * (1 - v) ** 0.54
        )

    b.grid("Nasal cavity", nostril, 26, 8, coal)
    ring(p + n * 0.014, x * 0.034, z * 0.042, 0.007, coal)
    tube(
        lambda t: p + n * 0.013 + x * (0.041 * cos(t * pi)) + z * (0.051 * sin(pi * t)),
        lambda t: 0.001 + 0.004 * sin(pi * t),
        horn,
        13,
    )
# The exhale is four independently drifting shells. Their origin is inside
# the snout so a resting face is completely clear.
for i in range(4):
    b.bone = f"Breath.{i}"

    def cloud(u, v):
        a = u * tau
        w = sin(v * pi) * (0.11 + 0.026 * sin(a * 3 + i + v * 13) + 0.009 * cos(a * 7))
        return stored + V((w * cos(a), 0.174 * cos(v * pi), 0.777 * w * sin(a)))

    b.grid("Snort", cloud, 17, 13, fog)
b.bone = "Jaw"
jaw = [
    (-1.729, 0.76, 0.003, 0.005),
    (-1.594, 0.738, 0.124, 0.074),
    (-1.387, 0.771, 0.189, 0.103),
    (-1.21, 0.843, 0.232, 0.138),
    (-1.073, 0.939, 0.211, 0.127),
    (-0.939, 1.068, 0.011, 0.001),
]
cloth(
    "Mandible",
    lambda u, v: shaped(jaw, u, v),
    36,
    28,
    front,
    lambda u, v: (515 - 129 * v, 371 - 17 * cos(tau * u)),
)
for i in range(88):
    p = shaped(jaw, rng.uniform(0.267, 0.733), rng.uniform(0.121, 0.888))
    lock(
        p,
        V((p.x * 0.311, rng.uniform(0.057, 0.205), rng.uniform(-0.123, -0.046))),
        rng.uniform(0.011, 0.034),
    )
for s in sides:
    k = f".{s}"

    # The great lower tusk curls outward, then rolls back toward the brow.
    def tusk(t):
        return V(
            (
                s * (0.138 + 0.314 * sin(1.98 * t)),
                -1.449 - 0.186 * sin(t * pi * 0.77),
                0.78 + 0.096 * t + 0.407 * t * t,
            )
        )

    def radius(t):
        return 0.087 * max(1 - t, 0) ** 0.796 + 0.002

    def hornwall(u, v):
        d = (tusk(v + 0.0001) - tusk(v - 0.0001)).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)
        return tusk(v) + (x * cos(tau * u) + y * sin(tau * u)) * radius(v) * (
            1 + 0.021 * cos(63 * v) + 0.017 * cos(7 * tau * u)
        )

    wall = cloth(
        "Copper tusk",
        hornwall,
        21,
        42,
        front,
        lambda u, v: (
            453 - 39 * sin(pi * v * 0.692) + 11 * sin(tau * u) * (1 - v),
            343 - 66 * v * v + 7 * cos(tau * u),
        ),
    )
    for i in range(8):
        a = 0.061 + 0.097 * i
        tube(
            lambda t: hornwall(t, a + 0.006 * sin(t * tau)),
            0.0021 * (1 - a) + 0.0005,
            bright if i in (2, 6) else copper,
            22,
        )
    for i in range(7):
        tube(
            lambda t: hornwall((i + 0.027 * sin(t * 10)) / 7, t),
            lambda t: 0.00021 + 0.0024 * (1 - t),
            copper if i % 3 else bright,
            27,
        )
    tube(
        lambda t: tusk(0.856 + 0.144 * t),
        lambda t: radius(0.856 + 0.144 * t) + 0.00061,
        bright,
        12,
    )
    b.bone = "Head"

    def ward(t):
        return V(
            (
                s * (0.161 + 0.101 * sin(t * 2.1)),
                -1.449 - 0.113 * t,
                0.851 + 0.268 * t * t - 0.047 * sin(pi * t),
            )
        )

    tube(ward, lambda t: 0.062 * (1 - t) ** 0.76 + 0.0014, copper, 22)
    for i in range(4):
        q = 0.141 + 0.183 * i
        d = (ward(q + 0.001) - ward(q)).normalized()
        x = d.cross(Y).normalized()
        ring(
            ward(q),
            x * (0.062 * (1 - q) ** 0.76),
            d.cross(x) * (0.062 * (1 - q) ** 0.76),
            0.0028,
            bright,
        )
    # Inset irises sit under tapered armored brow ridges.
    x = V((s * 0.716, -0.676, 0.172)).normalized()
    y = Z.cross(x).normalized()
    z = x.cross(y)
    c = eyes[s]
    orb(c, (0.039, 0.064, 0.046), coal, 23, (x, y, z))
    for i in range(3):

        def lid(t):
            a = pi * t
            return (
                c
                + x * (0.042 - 0.008 * i)
                + y * (0.059 + 0.014 * i) * cos(a)
                + z * ((0.019 + 0.019 * i) * sin(a) + s * 0.024 * cos(a))
            )

        tube(lid, lambda t: 0.006 + 0.009 * sin(pi * t), [dark, hide, dark][i], 17)
    tube(
        lambda t: c
        + x * 0.043
        + y * 0.057 * cos(pi * t)
        + z * (-0.026 * sin(pi * t) + s * 0.016 * cos(pi * t)),
        0.009,
        horn,
        17,
    )
    b.bone = "Eye" + k
    orb(c + x * 0.032, (0.019, 0.043, 0.024), hide, 22, (x, y, z))
    orb(c + x * 0.048, (0.014, 0.024, 0.019), amber, 21, (x, y, z))
    orb(c + x * 0.058, (0.009, 0.015, 0.016), ink, 19, (x, y, z))
    orb(
        c + x * 0.067 - y * 0.007 + z * 0.003,
        (0.002, 0.0039, 0.003),
        glint,
        9,
        (x, y, z),
    )
    orb(c + x * 0.067 + y * 0.007 - z * 0.006, (0.002, 0.002, 0.002), orange, 7)
    b.bone = "Head"
    for i in range(7):
        u = s * (0.024 + 0.029 * (i % 3))
        v = 0.35 + 0.083 * (i // 3) + 0.023 * (i % 2)
        p = face(u, v)
        n = V((sin(tau * u), -0.452, cos(tau * u))).normalized()
        tx = Y.cross(n).normalized()
        flake(p, tx, n.cross(tx), n, 0.066, 0.081, 0.031, i == 3)
    b.bone = "Ear" + k
    base = ears[s]

    def ear(u, t):
        a = 2 * u - 1
        w = max(1 - t, 0) ** 0.66 * (0.117 + 0.066 * sin(t * pi))
        return base + V(
            (
                s * (0.243 * t + a * w),
                0.146 * t + 0.093 * a * a * (1 - t) - 0.021 * sin(t * 6),
                0.301 * t - 0.49 * a * w - 0.042 * a * a * (1 - t),
            )
        )

    cloth("Ear pinna", ear, 17, 21, front, lambda u, v: (414 + 17 * u, 223 - 53 * v))
    for i in (0, 1):
        tube(lambda t: ear(i, t), lambda t: 0.016 * (1 - t) + 0.001, hair, 18)
    for i in range(37):
        u = rng.random()
        v = rng.random()
        lock(
            ear(u, v),
            V((s * 0.043, rng.uniform(0.011, 0.105), rng.uniform(0.033, 0.111))),
            rng.uniform(0.006, 0.017),
        )
    b.bone = "Ruff" + k
    for i in range(138):
        u = s * rng.uniform(0.194, 0.376)
        v = rng.uniform(0.416, 0.697)
        p = face(u, v)
        lock(
            p,
            V(
                (
                    s * rng.uniform(0.081, 0.193),
                    rng.uniform(0.167, 0.416),
                    rng.uniform(-0.098, -0.266),
                )
            ),
            rng.uniform(0.009, 0.043),
            rng.choice([horn, dark, dark, hair, coal, coal, hide]),
            7,
        )
    b.bone = "Jaw"


# Long brush hangs behind the haunch, articulated independently at its tip.
def tailpath(t):
    return tail + V(
        (
            0.04 * sin(7 * t),
            0.159 * (1 - exp(-8 * t)) + 0.027 * sin(6 * t),
            0.061 * t - 0.913 * max(t, 0) ** 1.31,
        )
    )


for i in range(2):
    b.bone = ("Tail", "Switch")[i]
    a, c = ((0, 0.714), (0.686, 1))[i]
    tube(
        lambda t: tailpath(a + (c - a) * t),
        lambda t: 0.061 * (1 - a - (c - a) * t) + 0.007,
        hide,
        19,
    )
    for j in range(67):
        v = rng.uniform(a, c)
        lock(
            tailpath(v),
            V(
                (
                    rng.uniform(-0.081, 0.081),
                    rng.uniform(0.012, 0.083),
                    rng.uniform(-0.204, -0.073),
                )
            ),
            rng.uniform(0.009, 0.018),
            rng.choice([hair, dark, coal, horn]),
        )

# Heavy upper thigh, projecting hock and a split pair of weight bearing toes.
for label, (a, e, w, h, s, f) in legs.items():
    for j, (p, q, r0, r1) in enumerate(((a, e, 0.246, 0.163), (e, w, 0.163, 0.103))):
        b.bone = label + ("", ".Lower")[j]
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def muscle(u, t):
            angle = u * tau
            r = (
                (r0 * (1 - t) + r1 * t)
                + (0.047 if j == 0 else 0.006) * sin(pi * t)
                + 0.006 * cos(5 * angle + 6 * t)
            )
            return p.lerp(q, t) + r * (
                x * cos(angle) + y * sin(angle) * (1.12 + 0.087 * cos(t * 4))
            )

        cloth(
            "Haunch",
            muscle,
            24,
            18,
            back,
            lambda u, v: (
                214 + 31 * cos(tau * u),
                319 + 86 * j + 94 * v + 17 * sin(tau * u),
            ),
        )
        for ctr, r in ((p, r0), (q, r1)):

            def knuckle(u, v):
                return ctr + r * V(
                    (
                        cos(tau * u) * sin(v * pi),
                        sin(tau * u) * sin(pi * v) * 1.104,
                        cos(pi * v),
                    )
                )

            cloth(
                "Hock",
                knuckle,
                16,
                13,
                back,
                lambda u, v: (274 + 27 * cos(tau * u), 363 + 91 * j + 51 * v),
            )
        for i in range(12):
            v = 0.193 + 0.647 * i / 12
            t = 0.618033 * i % 1
            r = muscle(t, v)
            n = (r - p.lerp(q, v)).normalized()
            tx = d.cross(n).normalized()
            scale = 0.65 if j else 1
            if f == -1 or n.x * s > 0.24:
                flake(
                    r,
                    tx,
                    n.cross(tx),
                    n,
                    0.104 * scale,
                    0.134 * scale,
                    0.034 * scale,
                    f == -1 and i % 4 == 1,
                )
            else:
                for _ in range(5):
                    lock(
                        r,
                        V(
                            (
                                s * rng.uniform(0.026, 0.069),
                                rng.uniform(0.041, 0.171) * (0.34 if j else 1),
                                rng.uniform(-0.181, -0.077) * (0.26 if j else 1),
                            )
                        ),
                        rng.uniform(0.011, 0.028),
                    )
    b.bone = label + ".Foot"
    for k in sides:

        def toe(u, v):
            a = u * tau
            t = 0.5 - 0.5 * cos(v * pi)
            w0 = 0.984 - 0.419 * t
            return w + V(
                (
                    k * (0.067 - 0.024 * t) + 0.062 * w0 * square(cos(a)),
                    0.141 * w0 * square(sin(a)) - 0.136 + 0.109 * t,
                    0.0002 - w.z + 0.211 * t,
                )
            )

        cloth(
            "Hoof wall",
            toe,
            22,
            15,
            front,
            lambda u, v: (287 + 13 * cos(u * tau), 521 - 34 * v + 8 * sin(u * tau)),
        )
        for i in (0, 1):
            b.grid(
                "Sole",
                lambda u, v: toe(u, i).lerp((toe(0.25, i) + toe(0.75, i)) * 0.5, v),
                22,
                2,
                coal,
            )
        tube(lambda t: toe(t, 0.668), 0.0057, coal, 21)
        lock(
            w + V((k * 0.067, 0.041, 0.022)), V((k * 0.019, 0.065, -0.104)), 0.039, horn
        )

bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Crust and cinders"
counts = dict(Idle=88, Move=30, Attack=82, Hit=23, Victory=84, Yield=62)


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])

    def charge(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    idle = name == "Idle"
    run = name == "Move"
    breath = idle * sin(p)
    trot = run * sin(p)
    nod = idle * beat("Idle", 0.216, 0.354, 0.399, 0.641)
    sniff = charge(0, 6, 8, 17)
    stomp = charge(4, 15, 15, 24)
    lead = charge(14, 34, 46, 74)
    lower = charge(7, 18, 27, 34)
    scoop = charge(27, 36, 39, 56)
    ram = charge(26, 34, 34, 43)
    rebound = charge(42, 55, 57, 74)
    tremor = sin((frame - 34) * 1.42) * charge(34, 36, 38, 49)
    hurt = beat("Hit", 0, 0.162, 0.181, 0.477)
    shake = beat("Hit", 0.113, 0.413, 0.53, 0.987)
    rise = beat("Victory", 0.046, 0.44)
    roar = beat("Victory", 0.197, 0.489, 0.597, 0.897)
    toss = beat("Victory", 0.17, 0.387, 0.388, 0.794) * sin(t * 17)
    bow = beat("Yield", 0, 0.436)
    fold = beat("Yield", 0.218, 0.861)
    settle = beat("Yield", 0.425, 0.635, 0.693, 0.984)
    move = charge(12, 20, 29, 35) + charge(46, 50, 69, 75)
    pound = move * sin((frame - 15) * pi / 5)
    shift = V(
        (
            0.047 * trot
            + 0.029 * nod
            - 0.061 * stomp
            + 0.033 * ram
            + 0.049 * hurt
            + 0.051 * toss
            - 0.053 * fold,
            0.013 * breath
            + 0.103 * stomp
            - 1.012 * lead
            - 0.097 * ram
            + 0.091 * hurt
            - 0.036 * rise
            + 0.069 * bow,
            0.012 * breath
            + 0.034 * trot * trot
            - 0.092 * stomp
            - 0.033 * lower
            + 0.016 * ram
            + 0.019 * tremor
            + 0.037 * pound
            - 0.089 * hurt
            - 0.072 * shake
            + 0.019 * rise
            - 0.177 * bow
            - 0.172 * fold
            + 0.031 * settle,
        )
    )
    pitch = (
        0.012 * breath
        + 0.029 * trot
        + 0.022 * pound
        + 0.037 * stomp
        - 0.029 * ram
        + 0.048 * hurt
        - 0.038 * rise
        + 0.053 * bow
        + 0.053 * settle
    )
    spin = (
        Q(
            Z,
            0.035 * trot
            - 0.044 * nod
            + 0.048 * stomp
            - 0.061 * ram
            + 0.077 * hurt
            + 0.063 * toss
            - 0.091 * fold,
        )
        @ Q(X, pitch)
        @ Q(Y, 0.034 * trot + 0.037 * stomp + 0.055 * hurt - 0.079 * fold)
    )
    key("Root", spin, shift)
    key(
        "Neck",
        Q(
            X,
            0.023 * breath
            + 0.031 * trot
            + 0.034 * pound
            - 0.091 * sniff
            + 0.129 * lower
            - 0.121 * scoop
            + 0.074 * rebound
            + 0.068 * hurt
            + 0.026 * shake
            - 0.157 * roar
            + 0.088 * bow
            - 0.058 * fold,
        )
        @ Q(
            Z,
            0.106 * nod
            + 0.063 * stomp
            - 0.055 * ram
            + 0.118 * hurt
            - 0.104 * shake
            + 0.16 * toss
            - 0.127 * fold,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.028 * breath
            - 0.066 * nod
            + 0.047 * trot
            - 0.062 * sniff
            + 0.167 * lower
            - 0.243 * scoop
            + 0.049 * rebound
            + 0.039 * tremor
            - 0.115 * hurt
            + 0.203 * shake
            - 0.134 * roar
            - 0.112 * rise
            + 0.119 * bow
            - 0.061 * fold,
        )
        @ Q(
            Z,
            0.118 * nod
            - 0.052 * trot
            - 0.123 * stomp
            + 0.091 * ram
            + 0.163 * hurt
            - 0.147 * shake
            + 0.113 * toss
            - 0.112 * fold,
        )
        @ Q(
            Y,
            0.067 * nod
            - 0.112 * ram
            + 0.046 * tremor
            - 0.136 * hurt
            + 0.148 * toss
            + 0.144 * fold,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.016 * (breath + idle)
            + 0.037 * trot * trot
            + 0.087 * sniff
            + 0.042 * lower
            + 0.154 * scoop
            + 0.087 * rebound
            + 0.171 * hurt
            + 0.051 * shake
            + 0.273 * roar
            + 0.062 * fold,
        ),
    )
    key(
        "Dorsal detail",
        Q(
            X,
            0.049 * breath
            + 0.067 * trot
            + 0.115 * lower
            - 0.117 * scoop
            + 0.133 * tremor
            + 0.076 * pound
            + 0.113 * hurt
            - 0.108 * roar
            + 0.114 * bow,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.116 * breath
            + 0.064 * trot
            + 0.229 * lower
            + 0.281 * lead
            - 0.161 * ram
            + 0.231 * hurt
            + 0.284 * roar
            - 0.039 * bow
            + 0.297 * fold,
        )
        @ Q(
            Y,
            0.211 * breath
            + 0.183 * trot
            - 0.192 * stomp
            + 0.209 * ram
            - 0.167 * hurt
            + 0.288 * toss
            - 0.182 * fold,
        ),
    )
    key(
        "Switch",
        Q(
            Y,
            0.292 * sin(2 * p) * idle
            + 0.193 * trot
            + 0.119 * stomp
            - 0.296 * ram
            + 0.251 * tremor
            + 0.188 * shake
            - 0.438 * toss
            - 0.611 * fold,
        )
        @ Q(
            X,
            0.171 * trot + 0.232 * ram - 0.183 * rebound + 0.162 * roar + 0.397 * fold,
        ),
    )
    for s in sides:
        k = f".{s}"
        flick = idle * beat(
            "Idle",
            0.47 + 0.108 * s,
            0.52 + 0.108 * s,
            0.53 + 0.108 * s,
            0.638 + 0.108 * s,
        )
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.069 * breath
                    + 0.106 * trot
                    + 0.383 * flick
                    + 0.324 * lower
                    + 0.143 * scoop
                    - 0.197 * tremor
                    + 0.146 * hurt
                    + 0.387 * fold
                ),
            )
            @ Q(
                X,
                -0.069 * breath
                - 0.093 * trot
                - 0.311 * lead
                + 0.138 * sniff
                + 0.198 * hurt
                - 0.111 * roar
                - 0.131 * fold,
            ),
        )
        key(
            "Ruff" + k,
            Q(
                X,
                0.068 * breath
                + 0.176 * trot
                + 0.157 * sniff
                - 0.182 * lower
                + 0.212 * scoop
                + 0.182 * tremor
                + 0.171 * hurt
                - 0.184 * roar
                + 0.127 * fold,
            ),
        )
        key(
            "Eye" + k,
            Q(
                Z,
                -0.214 * nod
                + 0.123 * stomp
                - 0.167 * ram
                + 0.163 * hurt
                + 0.188 * toss
                - 0.106 * fold,
            ),
        )
    for i in range(4):
        a = frame - 3 - 2 * i
        u = max(0, min(1, a / 14))
        show = sin(pi * u) ** 0.733 if name == "Attack" else 0
        label = f"Breath.{i}"
        key(
            label,
            Q(X, 0.851 * u if show > 0.001 else 0),
            (
                vent
                - stored
                + V(
                    (
                        0.072 * u + 0.051 * sin(5 * u + i) * show,
                        -0.497 * u - 0.047,
                        0.383 * u * u - 0.076 * u,
                    )
                )
                if show > 0.001
                else V((0, 0, 0))
            ),
        )
        joint = rig.pose.bones[label]
        joint.scale = (max(0.001, show * (0.534 + 0.72 * u)),) * 3
        joint.keyframe_insert("scale", frame=frame)
    # Two diagonal pairs accelerate, set both forefeet before the scoop
    # and back out one pair at a time. IK keeps the soles horizontal.
    for label, (a, e, w, h, s, f) in legs.items():
        phase = p + (pi if s * f < 0 else 0)
        gait = max(0, sin(phase)) ** 2 * run
        lift = advance = 0
        if name == "Attack":
            for i in range(2):
                start = 13 + 10 * i + (5 if s * f < 0 else 0)
                end = 47 + 13 * i + (6 if s * f > 0 else 0)
                q1 = smooth((frame - start) / 5)
                q2 = smooth((frame - end) / 6)
                advance += 0.506 * (q1 - q2)
                lift += sin(q1 * pi) + sin(q2 * pi)
            if s == 1 and f == -1:
                lift += charge(4, 8, 8, 13)
                advance += 0.09 * charge(4, 8, 8, 13) - 0.062 * charge(8, 11, 12, 15)
        target = w + V(
            (
                0.017 * s * gait,
                0.194 * cos(phase) * run - advance,
                0.132 * gait + 0.159 * lift,
            )
        )
        start = root + shift + spin @ (a - root)
        u = e - a
        v = w - e
        axis = target - start
        unit = axis.normalized()
        slide = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slide
        bias = V((s * (0.269 + 0.307 * fold), 1, 0.128))
        normal = (bias - unit * unit.dot(bias)).normalized()
        along = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        bend = unit * along + normal * max(0, u.length_squared - along * along) ** 0.5
        top = u.rotation_difference(bend)
        low = v.rotation_difference(axis - bend)
        key(label, spin.inverted() @ top, spin.inverted() @ slide)
        key(label + ".Lower", top.inverted() @ low)
        key(label + ".Foot", low.inverted() @ Q(X, 0.233 * gait + 0.193 * lift))


bake(rig, tuple(counts.values()), pose)
