"""Wreath Sifter. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from mathutils import Matrix
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Wreath Sifter"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 52041
rng = random.Random(706)
b = portrait(rig)
front = paint("Winter crow", src.parent / "march-concepts/wreath_sifter.webp")
back = paint(
    "Black mantle", src.parent / "march-back-paintings/wreath_sifter-rear.webp"
)
for mat in (front, back):
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Roughness"].default_value = 0.88
    node.inputs["Specular IOR Level"].default_value = 0.17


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
dark = material("Peat", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))
amber = material("Amber", (0.498, 0.203, 0.038))
glint = material("Sky reflection", (0.95, 0.93, 0.873))
horn = material("Claw", (0.232, 0.164, 0.102))
russet = material("Wattle", (0.263, 0.113, 0.073))
ash = material("Chipped slate", (0.135, 0.108, 0.089))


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


night = material("Blue black", (0.017, 0.015, 0.023))
stem = material("Winter willow", (0.101, 0.045, 0.021))
straw = material("Rachis", (0.118, 0.072, 0.051))
berry = material("Hawthorn", (0.247, 0.012, 0.018))
for m in (ink, berry, amber):
    m.roughness = 0.181
glint.use_nodes = True
white = glint.node_tree.nodes.get("Principled BSDF")
white.inputs["Emission Color"].default_value = (0.84, 0.87, 1, 1)
white.inputs["Emission Strength"].default_value = 0.84
base = V((0, 0, 0.654))
head = V((0, -0.226, 1.081))
jaw = head - Y * 0.067 - Z * 0.027
crop = V((0, -0.231, 0.708))
tail = V((0, 0.227, 0.606))
legs = {}
wings = {}


def ribbon(t):
    return V(
        (
            0.157 + 0.058 * t + 0.023 * sin(t * 11),
            -0.315 - 0.072 * t - 0.019 * sin(17 * t),
            0.683 - 0.307 * t + 0.017 * sin(13 * t),
        )
    )


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, end, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = p
    j.tail = end
    if parent:
        j.parent = bones[parent]


joint("Root", base, base + Z * 0.173)
joint("Neck", V((0, -0.089, 0.821)), head, "Root")
joint("Head", head, head - Y * 0.164, "Neck")
joint("Jaw", jaw, jaw - Y * 0.143 - Z * 0.053, "Head")
joint("Tail", tail, tail + Y * 0.34 - Z * 0.413, "Root")
joint("Wreath", crop + Z * 0.153, crop - Z * 0.094, "Root")
for j in range(3):
    joint(
        f"Ribbon.{j}",
        ribbon(j / 3),
        ribbon((j + 1) / 3),
        "Wreath" if j == 0 else f"Ribbon.{j-1}",
    )
for s in (-1, 1):
    k = "." + str(s)
    joint(
        "Berries" + k,
        crop + V((0.131 * s, -0.089, -0.061)),
        crop + V((0.167 * s, -0.108, -0.202)),
        "Wreath",
    )
    a = V((0.129 * s, -0.107, 0.874))
    e = V((0.213 * s, 0.137, 0.754))
    w = V((0.229 * s, -0.089, 0.791))
    d = V((s * 0.016, 0.722, -0.691)).normalized()
    wings[s] = (a, e, w, d)
    joint("Wing" + k, a, e, "Root")
    joint("Ulna" + k, e, w, "Wing" + k)
    joint("Wrist" + k, w, w + d * 0.391, "Ulna" + k)
    joint("Fan" + k, w + d * 0.391, w + d * 0.803, "Wrist" + k)
    a = V((0.091 * s, 0.012, 0.623))
    knee = V((0.143 * s, -0.083, 0.443))
    hock = V((0.166 * s, 0.116 - 0.038 * s, 0.245))
    ankle = V((0.182 * s, 0.014 - 0.078 * s, 0.047))
    legs[s] = (a, knee, hock, ankle)
    joint("Leg" + k + ".0", a, knee, "Root")
    joint("Leg" + k + ".1", knee, hock, "Leg" + k + ".0")
    joint("Leg" + k + ".2", hock, ankle, "Leg" + k + ".1")
    joint("Foot" + k, ankle, ankle - Y * 0.132 - Z * 0.031, "Leg" + k + ".2")
    joint("Talons" + k, ankle - Y * 0.027, ankle - Y * 0.158 - Z * 0.037, "Foot" + k)
bpy.ops.object.mode_set(mode="OBJECT")


# Each vane has a ridged shaft and asymmetrical, notched edges, with
# longer overlapping primaries registering to the reverse painting.
def feather(p, end, width, w, normal, mat, tex, detail=0, flex=None):
    phase = rng.uniform(0, tau)
    drift = rng.uniform(-0.29, 0.29)

    def vane(u, v):
        v = max(0, min(1, v))
        x = 2 * u - 1
        f = 0.049 + 0.94 * sin(pi * v**0.78) ** 0.68
        n = 0.162 * sin(v * 41 + phase) + 0.074 * cos(67 * v + phase)
        if 0.43 < v < 0.92 and cos(32 * v + phase) > 0.865:
            n -= 0.38
        h = x * f * (1 + n * x * x) * (1 + 0.136 * x)
        return p.lerp(end, v) + width * (
            w * (h + drift * sin(pi * v))
            + normal * ((0.31 - 0.25 * abs(x)) * f + 0.064 * sin(v * 11 + phase))
        )

    n, j = (8, 27) if detail == 2 else ((6, 15) if detail else (4, 8))
    obj = cloth(
        "Flight feather" if detail == 2 else "Covert",
        vane,
        n,
        j,
        mat,
        lambda u, v: (
            tex[0] + tex[2] * v + width * 391 * (u - 0.5),
            tex[1] + tex[3] * v + 0.86 * (u - 0.5),
        ),
    )
    if flex:
        obj.vertex_groups.clear()
        for i in range(n + 1):
            for a in range(j + 1):
                v = a / j
                mix = smooth((v - 0.331) / 0.341)
                for name, weight in ((b.bone, 1 - mix), (flex, mix)):
                    if weight > 0:
                        (
                            obj.vertex_groups.get(name)
                            or obj.vertex_groups.new(name=name)
                        ).add([a * (n + 1) + i], weight, "REPLACE")
    if detail and not flex:
        tube(
            lambda t: vane(0.5, 0.944 * t) + normal * 0.001,
            lambda t: 0.0014 * (1 - t) + 0.00021,
            straw,
            12,
        )


b.bone = "Root"
bodyrows = [
    (-0.274, 0.756, 0.045, 0.089),
    (-0.213, 0.741, 0.131, 0.168),
    (-0.109, 0.723, 0.188, 0.219),
    (0.012, 0.691, 0.207, 0.238),
    (0.129, 0.637, 0.169, 0.209),
    (0.219, 0.593, 0.127, 0.157),
    (0.278, 0.554, 0.074, 0.083),
    (0.297, 0.542, 0.021, 0.027),
]


def barrel(u, v):
    return shaped(bodyrows, u, v)


body = cloth(
    "Mantle",
    barrel,
    46,
    28,
    back,
    lambda u, v: (316 + 91 * sin(u * tau), 162 + 197 * v - 34 * cos(u * tau)),
)
for i in range(147):
    u = i * 0.618033 % 1
    v = rng.uniform(0.051, 0.822)
    a = tau * u
    p = barrel(u, v)
    n = V((sin(a), 0, cos(a)))
    end = p + V((0.012 * sin(a), rng.uniform(0.091, 0.196), -0.119)) + n * 0.042
    feather(
        p,
        end,
        0.038,
        V((cos(a), 0, -sin(a))),
        n,
        back,
        (318 + 68 * sin(a), 148 + 172 * v, -19, 69),
    )

b.bone = "Neck"


def neck(u, v):
    a = tau * u
    r = 0.134 - 0.06 * v + 0.005 * sin(11 * a + 4 * v)
    return V((0, -0.064, 0.801)).lerp(head, v) + V((r * sin(a), -r * cos(a), 0))


cloth("Nape", neck, 47, 26, back, lambda u, v: (325 + 28 * sin(u * tau), 154 - 106 * v))
for i in range(102):
    u = i * 0.618033 % 1
    a = tau * u
    p = neck(u, rng.uniform(0.13, 0.952))
    n = V((sin(a), -cos(a), 0))
    feather(
        p,
        p + V((0.028 * sin(a), 0.068, -0.117)) + n * 0.044,
        0.018,
        V((cos(a), sin(a), 0)),
        n,
        back,
        (314 + 31 * sin(a), 42 + 49 * (i % 7) / 7, -11, 53),
    )

b.bone = "Head"
skull = [
    (-0.361, 1.084, 0.018, 0.023),
    (-0.334, 1.089, 0.066, 0.049),
    (-0.286, 1.096, 0.097, 0.076),
    (-0.238, 1.098, 0.109, 0.091),
    (-0.183, 1.094, 0.107, 0.088),
    (-0.137, 1.083, 0.072, 0.067),
    (-0.122, 1.078, 0.0, 0.0),
]


def mask(u, v):
    p = shaped(skull, u, v)
    d = exp(-(((p.y + 0.282) / 0.029) ** 2) - ((p.z - 1.115) / 0.019) ** 2)
    p.x *= 1 - 0.098 * d
    return p


cloth(
    "Raven skull",
    mask,
    68,
    34,
    front,
    lambda u, v: (433 - 22 * v, 48 - 11 * cos(tau * u)),
)
for i in range(84):
    u = i * 0.618033 % 1
    v = rng.uniform(0.318, 0.956)
    a = tau * u
    p = mask(u, v)
    n = V((sin(a), 0, cos(a)))
    feather(
        p,
        p + Y * rng.uniform(0.047, 0.113) + n * 0.018 - Z * 0.014,
        0.012,
        V((cos(a), 0, -sin(a))),
        n,
        front,
        (438 - 17 * v, 41 - 15 * cos(a), -19, 19),
    )
state = rng.getstate()
for j in range(39):
    u = rng.uniform(-0.153, 0.153)
    p = mask(u, 0.164 + 0.267 * rng.random())
    n = V((sin(u * tau), 0, cos(u * tau)))
    feather(
        p,
        p + Y * 0.074 + Z * 0.021 + n * 0.011,
        0.015,
        V((cos(u * tau), 0, -sin(u * tau))),
        n,
        front,
        (441, 25, -22, 18),
    )
# Cap the occiput in short overlapping rows following the nape painting.
for row in range(7):
    for i in range(10):
        u = (i - 4.5 + 0.46 * (row % 2)) / 5
        p = V(
            (
                u * (0.064 + 0.023 * sin(pi * row / 6)),
                -0.128 - 0.04 * u * u - 0.029 * abs(2 * row / 6 - 1),
                1.158 - 0.021 * row - 0.019 * u**2,
            )
        )
        q = p + V(
            (
                u * 0.014,
                0.046 + rng.uniform(0.008, 0.04),
                -0.041 - rng.uniform(0.004, 0.029),
            )
        )
        feather(p, q, 0.021, X, Y, back, (321 + 32 * u, 29 + row * 7, -12, 34))
rng.setstate(state)
# The beak turns down sharply past the nostrils. The jaw hinge, palate
# and tongue are separate so the inner mouth remains visible when calling.
rostrum = [
    (-0.298, 1.084, 0.061, 0.039),
    (-0.357, 1.089, 0.052, 0.031),
    (-0.415, 1.084, 0.042, 0.025),
    (-0.466, 1.067, 0.034, 0.019),
    (-0.496, 1.044, 0.024, 0.016),
    (-0.511, 1.012, 0.012, 0.009),
    (-0.514, 0.987, 0.001, 0.001),
]


def hook(u, v):
    y, z, w, r = section(rostrum, v)
    a = tau * u
    slope = smooth((v - 0.18) / 0.844) * 1.53
    p = V((w * sin(a), y - r * cos(a) * sin(slope), z + r * cos(a) * cos(slope)))
    return p


cloth(
    "Keratin hook",
    hook,
    41,
    36,
    front,
    lambda u, v: (473 + 66 * v, 44 + 33 * v**3 - 7 * cos(u * tau)),
)
for s in (-1, 1):
    k = "." + str(s)
    tube(lambda t: hook(0.381 * s, t), lambda t: 0.0029 * (1 - t) + 0.00031, horn, 26)
    p = hook(0.197 * s, 0.226)
    orb(p, (0.004, 0.014, 0.006), ink, 15)
    ring(p + X * 0.003 * s, Y * 0.017, Z * 0.008, 0.00183, ash, 19)
    n = V((s * 0.878, -0.432, 0.098)).normalized()
    c = V((s * 0.082, -0.279, 1.115))
    side = n.cross(Z).normalized()
    top = side.cross(n)
    axes = (side, n, top)
    orb(c, (0.032, 0.021, 0.028), dark, 22, axes)
    ring(c + n * 0.013, side * 0.025, top * 0.023, 0.0034, ash)
    orb(c + n * 0.016, (0.022, 0.011, 0.021), dark, 27, axes)
    ring(c + n * 0.022, side * 0.015, top * 0.015, 0.0027, amber)
    orb(c + n * 0.022, (0.014, 0.008, 0.014), ink, 23, axes)
    orb(
        c + n * 0.03 + top * 0.007 - side * 0.005,
        (0.0035, 0.002, 0.0035),
        glint,
        10,
        axes,
    )
    orb(
        c + n * 0.03 - top * 0.004 + side * 0.007,
        (0.0014, 0.0012, 0.0014),
        glint,
        9,
        axes,
    )
    for j in range(11):
        p = c + n * 0.013 + top * (0.021 + 0.001 * j)
        tube(
            lambda t: p
            + V((s * 0.019 * t, 0.055 * t, 0.013 * t + 0.006 * sin(t * 6 + j))),
            lambda t: 0.0033 * (1 - t) + 0.00023,
            night if j % 2 else dark,
            11,
        )
    for j in range(16):
        p = mask(0.112 * s, 0.184 + rng.random() * 0.117)
        d = V((s * 0.016, -rng.uniform(0.023, 0.067), rng.uniform(0.004, 0.023)))
        tube(
            lambda t: p + t * d + Z * 0.003 * sin(pi * t),
            lambda t: 0.00149 * (1 - t) + 0.00019,
            night,
            7,
        )
b.bone = "Jaw"


def lower(u, v):
    v = max(0, min(1, v))
    a = u * tau
    return jaw + V(
        (
            0.048 * (1 - v**1.43) * sin(a),
            -0.162 * v,
            0.015 * cos(a) * (1 - v**3) - 0.073 * v**1.69,
        )
    )


cloth(
    "Mandible",
    lower,
    35,
    19,
    front,
    lambda u, v: (461 + 47 * v, 53 + 28 * v - 4 * cos(u * tau)),
)
tube(lambda t: lower(0, t * 0.803), lambda t: 0.011 * (1 - t) + 0.0018, russet, 18)
for s in (-1, 1):
    tube(lambda t: lower(0.129 * s, t), lambda t: 0.0032 * (1 - t) + 0.00033, horn, 19)

# Bark-coloured crop caught in an open nest of forked twigs. The red
# ribbon's free tip follows the armature three joints after the body.
b.bone = "Root"


def breast(u, v):
    a = tau * u
    r = sin(pi * v)
    return crop + V((0.156 * r * sin(a), -0.147 * r * cos(a), 0.193 * cos(pi * v)))


cloth(
    "Pale crop",
    breast,
    52,
    26,
    front,
    lambda u, v: (463 + 22 * sin(tau * u), 218 - 27 * cos(pi * v)),
)
b.bone = "Wreath"


def twig(a, v):
    r = 0.169 - 0.026 * cos(v * pi * 2) + 0.009 * sin(7 * a + 8 * v)
    if 0.183 < v < 0.821:
        v += (
            0.194
            * max(0, cos(a)) ** 7
            * (-1 if v < 0.5 else 1)
            * sin(pi * (v - 0.183) / 0.638) ** 2
        )
    return crop + V(
        (
            r * sin(a),
            -0.967 * r * cos(a),
            0.18 - 0.336 * v + 0.024 * sin(3 * a + 19 * v),
        )
    )


for i in range(13):
    v = (i + 0.5) / 13

    def braid(t):
        a = t * tau
        return twig(a, v + 0.049 * sin(a + i * 3))

    tube(braid, 0.0035 if i % 2 else 0.0058, stem if i % 3 else horn, 68)
    for j in range(4):
        a = rng.random()
        p = braid(a)
        d = V(
            (
                rng.uniform(-0.067, 0.067),
                rng.uniform(-0.047, 0.047),
                rng.uniform(0.031, 0.078),
            )
        )
        tube(
            lambda t: p + d * t + X * 0.009 * sin(pi * t),
            lambda t: 0.0031 * (1 - t) + 0.0007,
            stem,
            8,
        )
        rod(p + 0.48 * d, p + 0.7 * d - Y * 0.032, 0.0018, horn, 5)
        if i % 3 == 1:
            orb(p + d, (0.009, 0.009, 0.01), berry, 9)


def leaf(p, s, u):
    # Cupped, five-lobed dry leaves caught in the loose strings.
    v = V((0.04 * s, 0.034 * u, -0.065))
    wide = V((s * 0.016, 0.029, 0.011))

    def lobes(x, t):
        h = 2 * x - 1
        return (
            p
            + v * t
            + wide * h * (abs(sin(pi * t)) ** 0.82 * (0.77 + 0.292 * cos(31 * t)))
            + X * s * 0.012 * (1 - h * h) * sin(pi * t)
        )

    cloth("Oak", lobes, 6, 23, front, lambda u, v: (369 + 21 * (u - 0.5), 239 + 40 * v))
    tube(lambda t: lobes(0.5, t), 0.0011, horn, 9)


for s in (-1, 1):
    for i in range(6):
        leaf(twig((0.79 + 0.365 * sin(i * 19.51)) * s, 0.319 + 0.11 * i), s, sin(9 * i))
    for i in range(3):
        p = V((0.111 * s + 0.012 * i, -0.069, 0.896))
        q = twig(0.925 * s, 0.477)
        tube(
            lambda t: p.lerp(q, t)
            + V(
                (0.061 * s * sin(t * pi), -0.023 * sin(t * pi), 0.023 * sin(9 * t + i))
            ),
            0.0051,
            horn if i else dark,
            18,
        )
    b.bone = "Berries." + str(s)
    p = V((0.131 * s, -0.32, 0.647))
    q = p + V((0.036 * s, -0.031, -0.176))
    rod(p, q, 0.004, stem)
    for j in range(10):
        a = j * 2.4
        c = p.lerp(q, 0.3 + 0.065 * j)
        d = c + V((0.023 * sin(a), 0.027 * cos(a), -0.012))
        rod(c, d, 0.0019, stem, 4)
        orb(d, (0.012, 0.012, 0.014), berry, 11)
    b.bone = "Wreath"
for j in range(3):
    b.bone = f"Ribbon.{j}"

    def tape(u, v):
        t = (j + v) / 3
        return (
            ribbon(t)
            + V((0.026 * cos(12 * t), 0.019 * sin(12 * t), 0.009 * sin(15 * t)))
            * (u - 0.5)
            * 2.0
        )

    b.grid("Weathered silk", tape, 5, 15, russet)
    for u in (0, 1):
        tube(lambda v: tape(u, v), 0.0019, horn, 14)
for i in range(6):
    p = tape(i / 5, 1)
    rod(p, p - Z * rng.uniform(0.009, 0.04), 0.0011, russet, 5)
# Fan the tail and build overlapping rows of primaries, secondaries and
# coverts. The two outer rows roll around the ulna as the wrist unfolds.
b.bone = "Tail"
for i in range(14):
    x = (i - 6.5) / 6.5
    p = tail + X * 0.071 * x
    q = V(
        (
            0.168 * x,
            0.635 - 0.061 * x * x + 0.027 * sin(19 * i),
            0.103 + 0.062 * x * x + 0.015 * sin(9 * i),
        )
    )
    feather(p, q, 0.047, X, V((0, 0.87, 0.36)), back, (351 + 23 * x, 256, -107, 197), 1)
for s, (a, e, w, d) in wings.items():
    k = "." + str(s)
    n = X * s
    b.bone = "Wing" + k
    rod(a, e, lambda t: 0.036 + 0.022 * sin(pi * t), night)
    cloth(
        "Scapular",
        lambda t, u: a
        + V(
            (
                0.049 * cos(t * tau) * sin(pi * u),
                0.046 * sin(t * tau) * sin(pi * u),
                0.045 * cos(pi * u),
            )
        ),
        22,
        13,
        back,
        lambda t, u: (341 + 25 * cos(t * tau), 145 + 41 * u),
    )
    for i in range(11):
        v = i / 10
        p = a.lerp(e, v)
        feather(
            p,
            p + V((0.027 * s, 0.168 - 0.067 * v, -0.189 + 0.021 * v)),
            0.043,
            Y,
            n,
            back,
            (309 + 42 * s * v, 144, -44, 103),
            1,
        )
    state = rng.getstate()
    for i in range(42):
        f = i * 0.61803 % 1
        p = a.lerp(e, f) + n * rng.uniform(-0.039, 0.035) + Z * 0.034
        end = (
            p + n * rng.uniform(0.036, 0.074) + Y * 0.144 - Z * rng.uniform(0.04, 0.16)
        )
        feather(
            p, end, 0.035, Y * 0.39 + Z * 0.929, n, back, (303 + 47 * f, 111, -53, 91)
        )
    for i in range(14):
        p = a.lerp(e, i / 13) + n * 0.033
        end = p + n * 0.028 + Y * 0.176 - Z * 0.18
        feather(p, end, 0.031, Y * 0.75 + Z * 0.66, n, back, (307, 146, -44, 85), 1)
    rng.setstate(state)
    b.bone = "Ulna" + k
    rod(e, w, 0.037, dark)
    orb(e, (0.038, 0.039, 0.038), night)
    for j in range(3):
        for i in range(12):
            f = i / 11
            p = e.lerp(w, f) + n * 0.012 * j
            # This edge becomes the trailing fan during the downstroke.
            length = 0.369 + 0.131 * sin(pi * f) - 0.108 * j
            tip = p + V((s * 0.018, 0.42 * length + 0.07 * (1 - f), -0.81 * length))
            feather(
                p,
                tip,
                0.049 - 0.004 * j,
                V((0, 0.891, 0.452)),
                n,
                back,
                (311 + 48 * s * f, 172 + 47 * f, -76, 159 - 21 * j),
                1,
            )
    b.bone = "Wrist" + k
    cloth(
        "Wrist cap",
        lambda t, u: w
        + V(
            (
                0.041 * cos(t * tau) * sin(pi * u),
                0.039 * sin(t * tau) * sin(pi * u),
                0.036 * cos(pi * u),
            )
        ),
        22,
        13,
        back,
        lambda t, u: (346 + 24 * cos(t * tau), 126 + 39 * u),
    )
    cross = V((0, 0.691, 0.722)).normalized()
    for j in range(3):
        for i in range(13):
            f = i / 12
            length = 0.738 + 0.164 * sin(pi * f) - 0.163 * f - 0.201 * j
            offset = (0.18 - 0.389 * f) * (0.971 - 0.16 * j)
            p = w + n * (0.009 * j + 0.011 * f) + cross * (0.078 - 0.17 * f)
            tip = p + d * length + cross * offset + n * (0.011 + 0.022 * sin(f * pi))
            m = back if s > 0 else front
            tex = (
                (317 + 51 * f, 158 + 63 * f, -141, 257 - 49 * j)
                if s > 0
                else (334 - 33 * f, 143 + 58 * f, -218 + 22 * j, 276 - 53 * j)
            )
            feather(
                p,
                tip,
                0.054 - 0.005 * j,
                cross,
                n,
                m,
                tex,
                2 if j == 0 else 1,
                "Fan" + k if j == 0 else None,
            )
    for i in range(15):
        f = i / 14
        p = w + n * 0.034 + cross * (0.073 - 0.131 * f)
        feather(
            p,
            p + Y * 0.205 - Z * (0.059 + 0.164 * f),
            0.024,
            cross,
            n,
            back,
            (314 + 49 * f, 136, -49, 89),
        )
    # Broken stems and a few berries trail from the upturned wing edge.
    for i in range(3):
        p = w + cross * (0.073 - 0.031 * i) + n * 0.051
        c = p + d * 0.342 + n * 0.033
        tube(lambda t: p.lerp(c, t) + cross * 0.011 * sin(t * 16 + i), 0.0025, stem, 20)
        for j in range(3):
            start = p.lerp(c, rng.random())
            tip = start + V((s * 0.019, 0.031, 0.013))
            rod(start, tip, 0.0017, stem)
            if j % 2 == 0:
                orb(tip, (0.007, 0.007, 0.008), berry, 8)

    leaf(w + d * 0.173 + n * 0.059, s, -0.413)
    leaf(w + d * 0.323 + n * 0.053, s, 0.741)
    b.bone = "Root"
    for i in range(5):

        def lashing(t):
            return V(
                (
                    s * (0.042 * i + 0.062 * sin(pi * t)),
                    t * 0.448 - 0.156,
                    0.92 - 0.191 * t**2 - 0.017 * i + 0.026 * sin(t * 14 + 7 * i),
                )
            )

        tube(lashing, 0.0034, horn if i == 3 else stem, 28)
        for j in range(4):
            p = lashing(0.22 + 0.173 * j)
            q = p + V((s * 0.054, 0.039, 0.023 * sin(5 * j + i)))
            rod(p, q, 0.0026, stem, 6)
            if j == 1 and i > 1:
                orb(q, (0.009, 0.009, 0.01), berry, 10)
for s, (a, knee, hock, ankle) in legs.items():
    k = "." + str(s)
    label = "Leg" + k
    for j, (p, q, r0, r1) in enumerate(
        (
            (a, knee, 0.084, 0.069),
            (knee, hock, 0.071, 0.025),
            (hock, ankle, 0.026, 0.016),
        )
    ):
        b.bone = label + "." + str(j)
        along = (q - p).normalized()
        x = along.cross(X).normalized()
        y = along.cross(x)

        def leg(u, t):
            r = r0 + (r1 - r0) * t + (0.018 if j == 0 else 0.003) * sin(pi * t)
            return p.lerp(q, t) + r * (x * cos(tau * u) + y * sin(tau * u))

        cloth(
            "Scaly hock",
            leg,
            22,
            14,
            front,
            lambda u, v: (303 - 21 * j + 6 * cos(tau * u), 306 + 71 * j + 69 * v),
        )
        orb(q, (r1, r1, r1), night if j < 2 else dark, 12)
        if j < 2:
            for i in range(32):
                u = 0.618033 * i % 1
                v = rng.uniform(0.157, 0.904)
                f = leg(u, v)
                outward = (f - p.lerp(q, v)).normalized()
                feather(
                    f,
                    f + (q - p) * 0.26 + outward * 0.023 - Z * 0.044,
                    0.021,
                    outward.cross(along),
                    outward,
                    back,
                    (304 + 13 * cos(tau * u), 274, 17, 61),
                )
        else:
            for i in range(13):
                tube(
                    lambda t: leg(t, (i + 0.65) / 14),
                    0.0026,
                    horn if i % 3 == 0 else dark,
                    15,
                )
    b.bone = "Foot" + k
    orb(ankle - Z * 0.018, (0.044, 0.058, 0.0285), dark, 16)
    b.bone = "Talons" + k
    for i in range(4):
        direction = V(
            ([-0.69, 0.039, 0.697, 0.191][i], [-0.725, -0.995, -0.701, 0.984][i], 0)
        )
        p = ankle - 0.016 * Z
        q = ankle + direction * [0.119, 0.143, 0.127, 0.087][i] - 0.032 * Z

        def toe(t):
            return p.lerp(q, t) + Z * 0.004 * sin(pi * t)

        tube(toe, lambda t: 0.015 - 0.005 * t, dark, 15)
        for j in range(6):
            t = 0.156 + j * 0.136
            r = 0.016 - 0.005 * t
            ring(toe(t), Z * r, direction.cross(Z) * r, 0.0019, horn, 12)
        orb(q, (0.013, 0.013, 0.013), dark, 12)
        tube(
            lambda t: q + 0.039 * t * direction + Z * (0.018 * sin(pi * t) - 0.014 * t),
            lambda t: 0.011 * (1 - t) + 0.00018,
            ink,
            15,
        )
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Hawthorn crop"


def frame(x, y):
    x = x.normalized()
    z = x.cross(y).normalized()
    return Matrix((x, z.cross(x), z)).transposed().to_quaternion()


def pose(name, t, p, key, beat):
    walk = name == "Move"
    step = sin(p) * walk
    hush = sin(p) * (name == "Idle")

    def atk(a, b, c, d):
        return beat("Attack", a / 68, b / 68, c / 68, d / 68)

    rattle = atk(0, 5, 11, 17)
    coil = atk(7, 14, 15, 19)
    flight = atk(17, 25, 26, 47)
    fly = atk(17, 24, 41, 48)
    dive = atk(24, 35, 36, 44)
    brake = atk(35, 44, 45, 53)
    stepin = atk(17, 37, 48, 66)
    land = atk(47, 51, 53, 64)
    display = atk(10, 19, 49, 61)
    launch = atk(12, 17, 17.5, 22)
    clap = atk(17, 21, 22, 26)
    second = atk(22, 27, 28, 33)
    toss = sin(p * 7) * rattle
    hit = beat("Hit", 0, 0.169, 0.201, 0.716)
    recoil = beat("Hit", 0.182, 0.424, 0.527, 1)
    lift = beat("Victory", 0.01, 0.356, 0.39, 0.629)
    call = beat("Victory", 0.312, 0.639)
    cry = beat("Victory", 0.621, 0.758, 0.811, 0.941)
    low = beat("Yield", 0.062, 0.694)
    tuck = beat("Yield", 0.361, 0.949)
    height = 0.642 * flight + 0.238 * fly
    shift = V(
        (
            0.033 * step + 0.041 * toss - 0.039 * dive - 0.033 * recoil + 0.063 * low,
            0.029 * coil - 0.556 * stepin + 0.109 * hit + 0.057 * low,
            height
            + 0.012 * hush
            - 0.029 * step**2
            - 0.105 * coil
            - 0.067 * land
            - 0.072 * hit
            + 0.021 * call
            - 0.231 * low,
        )
    )
    pitch = (
        0.033 * hush
        + 0.058 * step
        + 0.148 * coil
        - 0.206 * launch
        + 0.232 * fly
        + 0.682 * dive
        - 0.201 * brake
        + 0.129 * land
        - 0.172 * hit
        + 0.077 * recoil
        + 0.156 * lift
        - 0.162 * call
        + 0.446 * low
    )
    spin = (
        0.051 * hush
        + 0.102 * step
        + 0.151 * toss
        - 0.138 * dive
        + 0.134 * brake
        + 0.244 * hit
        - 0.319 * lift
        + 0.176 * call
        - 0.273 * tuck
    )
    root = (
        Q(Z, spin)
        @ Q(X, pitch)
        @ Q(Y, 0.064 * step + 0.122 * hit - 0.116 * lift + 0.107 * low)
    )
    key("Root", root, shift)
    key(
        "Neck",
        Q(
            X,
            -0.042 * hush
            - 0.047 * step
            + 0.106 * coil
            - 0.158 * launch
            + 0.238 * dive
            - 0.116 * brake
            + 0.153 * recoil
            - 0.144 * call
            + 0.233 * tuck,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.226 * hush
            - 0.132 * step
            - 0.235 * toss
            + 0.169 * brake
            - 0.386 * recoil
            + 0.334 * lift
            - 0.193 * call
            + 0.167 * tuck,
        )
        @ Q(
            X,
            0.078 * hush
            - 0.117 * coil
            - 0.121 * launch
            + 0.161 * dive
            - 0.214 * brake
            - 0.118 * hit
            + 0.276 * recoil
            - 0.164 * cry
            + 0.264 * tuck,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.079 * max(0, hush)
            + 0.122 * rattle
            + 0.261 * dive
            + 0.144 * hit
            + 0.093 * lift
            + 0.394 * cry
            + 0.077 * low,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.072 * hush
            + 0.016 * step
            + 0.233 * coil
            + 0.081 * launch
            + 0.423 * fly
            - 0.417 * dive
            + 0.285 * land
            + 0.379 * hit
            + 0.196 * call
            + 0.644 * low,
        )
        @ Q(Z, 0.138 * step + 0.251 * toss + 0.271 * brake - 0.118 * low),
    )
    key(
        "Wreath",
        Q(
            X,
            0.034 * hush
            + 0.093 * step
            + 0.151 * toss
            + 0.116 * coil
            - 0.211 * launch
            - 0.151 * dive
            + 0.244 * brake
            - 0.134 * recoil
            + 0.102 * cry
            + 0.111 * low,
        ),
    )
    for j in range(3):
        wave = sin(p - j * 0.61) * (walk or name == "Idle")
        shake = sin(p * 7 - 0.84 * j) * rattle
        key(
            f"Ribbon.{j}",
            Q(
                X,
                0.166 * wave
                + 0.268 * shake
                + 0.228 * fly
                + 0.386 * dive
                - 0.291 * brake
                + 0.151 * land
                - 0.207 * hit
                + 0.173 * recoil
                + 0.098 * cry
                + 0.207 * low,
            )
            @ Q(
                Y,
                0.133 * wave
                + 0.307 * shake
                + 0.257 * dive
                - 0.173 * brake
                + 0.191 * recoil,
            ),
        )
    for s, (a, e, w, d) in wings.items():
        k = "." + str(s)
        pulse = sin(p + s * 0.816) * (walk or name == "Idle")
        key(
            "Berries" + k,
            Q(
                X,
                0.091 * pulse
                + 0.354 * toss
                + 0.15 * fly
                + 0.189 * dive
                - 0.32 * brake
                + 0.217 * land
                - 0.262 * hit
                + 0.229 * cry
                + 0.148 * low,
            ),
        )
        # Open shoulder, unfold the elbow and then let the outer primary
        # feathers trail the wrist through the downstroke.
        spread = display + 0.379 * hit + 0.692 * call + 0.157 * low
        flap = (
            0.927 * launch
            - 0.271 * clap
            + 0.583 * second
            - 0.193 * dive
            + 0.639 * brake
            + 0.242 * cry
        )
        shoulder = frame(V((s * 0.776, 0.466, 0.249)), Y) @ frame(e - a, Z).inverted()
        ulna = frame(V((s * 0.899, -0.461, 0.113)), Y) @ frame(w - e, -Z).inverted()
        wrist = frame(V((s, 0.041, -0.063)), Y) @ frame(d, Z).inverted()
        roll = Q(
            Y,
            -s
            * (
                0.044 * pulse
                + flap
                + 0.049 * hit
                + 0.181 * recoil
                + 0.269 * lift
                + 0.133 * call
                + 0.23 * low
            ),
        )
        upper = roll @ Q().slerp(shoulder, spread)
        lower = roll @ Q().slerp(ulna, spread)
        tip = roll @ Q().slerp(wrist, spread)
        key("Wing" + k, upper)
        key("Ulna" + k, upper.inverted() @ lower)
        key("Wrist" + k, lower.inverted() @ tip)
        key(
            "Fan" + k,
            Q(
                Z,
                -s
                * (
                    0.039 * pulse
                    + 0.178 * launch
                    + 0.239 * clap
                    - 0.128 * second
                    + 0.11 * dive
                    - 0.157 * brake
                    + 0.176 * call
                    - 0.233 * low
                ),
            ),
        )
        a, knee, hock, ankle = legs[s]
        phase = max(0, step * s) ** 2
        gait = 0.079 * phase
        # Stagger the steps back, keeping the supporting foot planted.
        back = atk(17, 37, 51, 58) if s == 1 else atk(17, 37, 58, 65)
        gait += 0.087 * (atk(51, 54, 54, 58) if s == 1 else atk(58, 61, 61, 65))
        target = ankle + V(
            (
                s * 0.084 * fly,
                0.113 * s * cos(p) * walk - 0.454 * back + 0.187 * fly - 0.289 * dive,
                gait + height + 0.319 * fly + 0.186 * brake * fly,
            )
        )
        ankleq = Q(X, 0.614 * fly - 0.788 * dive)
        footq = Q(X, 0.976 * fly - 1.14 * dive)
        start = base + shift + root @ (a - base)
        axis = target + ankleq @ (hock - ankle) - start
        u = knee - a
        v = hock - knee
        unit = axis.normalized()
        excess = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= excess
        normal = (
            V((s * 0.194, -0.98, 0.216))
            - unit * (unit.dot(V((s * 0.194, -0.98, 0.216))))
        ).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        bend = (
            unit * length + normal * max(0, u.length_squared - length * length) ** 0.5
        )
        thigh = u.rotation_difference(bend)
        shin = v.rotation_difference(axis - bend)
        key("Leg" + k + ".0", root.inverted() @ thigh, root.inverted() @ excess)
        key("Leg" + k + ".1", thigh.inverted() @ shin)
        key("Leg" + k + ".2", shin.inverted() @ ankleq)
        key("Foot" + k, ankleq.inverted() @ footq)
        key("Talons" + k, Q(X, 0.514 * fly - 0.568 * dive + 0.112 * phase))


bake(rig, (86, 30, 68, 17, 62, 44), pose)
