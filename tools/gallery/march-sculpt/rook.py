"""Ventwing Rook. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from mathutils import Matrix
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Ventwing Rook"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 33884
rng = random.Random(12972)
b = portrait(rig)
front = paint("Cinder crow", src.parent / "march-concepts/ventwing_rook.webp")
back = paint(
    "Black mantle", src.parent / "march-back-paintings/ventwing_rook-rear.webp"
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
dark = material("Cinder", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))
amber = material("Iris", (0.498, 0.203, 0.038))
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
straw = material("Rachis", (0.118, 0.072, 0.051))
for m in (ink, amber):
    m.roughness = 0.181
glint.use_nodes = True
white = glint.node_tree.nodes.get("Principled BSDF")
white.inputs["Emission Color"].default_value = (0.84, 0.87, 1, 1)
white.inputs["Emission Strength"].default_value = 0.84
smoke = material("Quill", (0.044, 0.031, 0.029))
ivory = material("Ash", (0.472, 0.392, 0.326))
gold = material("Copper rim", (0.681, 0.264, 0.091))
gold.roughness = 0.334
gold.metallic = 0.811
bill = material("Bill", (0.024, 0.016, 0.021))
bill.roughness = 0.34
tongue = material("Mouth", (0.116, 0.028, 0.024))
copper = front.copy()
copper.name = "Hammered copper"
shader = copper.node_tree.nodes.get("Principled BSDF")
shader.inputs["Metallic"].default_value = 0.48
shader.inputs["Roughness"].default_value = 0.464
base = V((0, 0.012, 0.627))
head = V((0, -0.286, 1.044))
jaw = V((0, -0.389, 1.014))
tail = V((0, 0.256, 0.591))
crest = V((0, -0.254, 1.113))
legs = {}
wings = {}
eyes = {}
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
joint("Dorsal detail", crest, crest + Y * 0.164, "Head")
for s in (-1, 1):
    k = f".{s}"
    eyes[s] = V((s * 0.093, -0.388, 1.089))
    joint("Eye" + k, eyes[s], eyes[s] - Y * 0.037, "Head")
    joint(
        "Cheek" + k,
        eyes[s] - Z * 0.046,
        eyes[s] + V((s * 0.051, 0.111, -0.154)),
        "Head",
    )
    a = V((s * 0.147, -0.106, 0.821))
    e = V((s * 0.222, 0.167, 0.741))
    w = V((s * 0.241, -0.126, 0.776))
    d = V((-s * 0.104, 0.811, -0.572)).normalized()
    wings[s] = (a, e, w, d)
    joint("Wing" + k, a, e, "Root")
    joint("Ulna" + k, e, w, "Wing" + k)
    joint("Wrist" + k, w, w + d * 0.391, "Ulna" + k)
    joint("Fan" + k, w + d * 0.391, w + d * 0.803, "Wrist" + k)
    a = V((0.096 * s, 0.019, 0.574))
    knee = V((0.117 * s, -0.093, 0.421))
    hock = V((0.139 * s, 0.108 - 0.03 * s, 0.231))
    ankle = V((0.149 * s, 0.001 - 0.048 * s, 0.047))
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
        f = 0.004 + 0.984 * sin(pi * v**0.78) ** 0.68
        n = 0.162 * sin(v * 41 + phase) + 0.074 * cos(67 * v + phase)
        if 0.43 < v < 0.92 and cos(32 * v + phase) > 0.865:
            n -= 0.38
        h = x * f * (1 + n * x * x) * (1 + 0.198 * x)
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

    return vane, obj


b.bone = "Root"
bodyrows = [
    (-0.337, 0.717, 0.002, 0.002),
    (-0.293, 0.718, 0.113, 0.156),
    (-0.181, 0.712, 0.169, 0.228),
    (-0.061, 0.681, 0.211, 0.252),
    (0.034, 0.641, 0.218, 0.241),
    (0.162, 0.626, 0.181, 0.204),
    (0.277, 0.564, 0.129, 0.146),
    (0.392, 0.529, 0.024, 0.037),
]


def barrel(u, v):
    p = shaped(bodyrows, u, v)
    p.z += 0.009 * sin(9 * tau * u + 11 * v)
    return p


body = cloth(
    "Keel",
    barrel,
    49,
    38,
    back,
    lambda u, v: (276 + 84 * sin(u * tau), 188 + 161 * v - 39 * cos(u * tau)),
)
for i in range(242):
    u = i * 0.618033 % 1
    a = tau * u
    v = rng.uniform(0.062, 0.86)
    p = barrel(u, v)
    n = V((sin(a), 0, cos(a)))
    end = (
        p
        + n * rng.uniform(0.013, 0.054)
        + V((0, rng.uniform(0.071, 0.206), rng.uniform(-0.161, -0.058)))
    )
    feather(
        p,
        end,
        rng.uniform(0.023, 0.044),
        V((cos(a), 0, -sin(a))),
        n,
        back,
        (284 + 61 * sin(a), 168 + 110 * v, -21, 79),
    )
# The hackles have a ragged lower border and rise at the nape.
b.bone = "Neck"


def neck(u, t):
    a = tau * u
    w = 0.162 - 0.055 * t + 0.007 * cos(6 * a + t * 3)
    return V((0, -0.144, 0.739)).lerp(head, t) + w * V(
        (sin(a), -cos(a), -0.182 * cos(a))
    )


cloth(
    "Throat", neck, 47, 31, front, lambda u, v: (424 + 29 * sin(tau * u), 217 - 117 * v)
)
for i in range(158):
    u = i * 0.618033 % 1
    a = tau * u
    v = rng.uniform(0.084, 0.984)
    p = neck(u, v)
    n = V((sin(a), -cos(a), 0))
    end = p + n * 0.052 + Y * (0.091 - 0.048 * cos(a)) - Z * rng.uniform(0.047, 0.141)
    feather(
        p,
        end,
        rng.uniform(0.019, 0.038),
        V((cos(a), sin(a), 0)),
        n,
        back,
        (271 + 38 * sin(a), 101 + 65 * (1 - v), -31, 63),
        int(i % 5 == 0),
    )
# Pale, chipped mask over a rounded occiput, swept crown and dark throat.
b.bone = "Head"
skull = [
    (-0.497, 1.065, 0.012, 0.015),
    (-0.454, 1.063, 0.082, 0.076),
    (-0.389, 1.07, 0.113, 0.112),
    (-0.318, 1.067, 0.132, 0.136),
    (-0.242, 1.057, 0.122, 0.134),
    (-0.164, 1.045, 0.091, 0.096),
    (-0.099, 1.03, 0.002, 0.002),
]


def face(u, v):
    a = u * tau
    p = shaped(skull, u, v)
    p.x *= 1 - 0.162 * exp(
        -(((p.y + 0.39) / 0.037) ** 2) - ((p.z - 1.089) / 0.037) ** 2
    )
    return p


cloth(
    "Ash mask",
    face,
    69,
    44,
    front,
    lambda u, v: (483 - 56 * v + 9 * cos(tau * u), 52 - 14 * cos(tau * u) + 7 * v),
)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Head"
    for i in range(63):
        u = s * rng.uniform(0.112, 0.456)
        v = rng.uniform(0.366, 0.845)
        a = u * tau
        p = face(u, v)
        n = V((sin(a), 0, cos(a)))
        pale = abs(u) < 0.264 and v < 0.598
        feather(
            p,
            p
            + Y * rng.uniform(0.073, 0.151)
            - Z * rng.uniform(0.021, 0.084)
            + n * 0.032,
            rng.uniform(0.019, 0.031),
            V((cos(a), 0, -sin(a))),
            n,
            front if pale else back,
            (481, 48, -35, 11) if pale else (249, 69, -28, 72),
        )
    b.bone = "Cheek" + k
    for i in range(51):
        u = s * rng.uniform(0.243, 0.468)
        a = u * tau
        v = rng.uniform(0.189, 0.473)
        p = face(u, v)
        n = V((sin(a), -0.223, cos(a))).normalized()
        if p.z > 1.063:
            continue
        ashmark = i % 4 != 2 and abs(u) < 0.349
        feather(
            p,
            p + Y * 0.046 - Z * rng.uniform(0.061, 0.141) + n * 0.047,
            rng.uniform(0.017, 0.028),
            Y,
            n,
            front,
            (475, 48, -18, 11) if ashmark else (452, 111, -36, 75),
        )
    b.bone = "Head"
    c = eyes[s]
    n = V((s * 0.861, -0.483, 0.166)).normalized()
    x = Z.cross(n).normalized()
    z = n.cross(x)
    orb(c, (0.019, 0.041, 0.036), dark, 24, (n, x, z))
    for i in range(2):
        ring(
            c + n * (0.014 - 0.006 * i),
            x * (0.035 + 0.007 * i),
            z * (0.033 + 0.006 * i),
            0.0045,
            ash if i else smoke,
        )

    def brow(t):
        return (
            c
            + n * 0.012
            + x * 0.052 * cos(pi * t)
            + z * (0.039 * sin(pi * t) + 0.006 + s * 0.01 * cos(pi * t))
        )

    tube(brow, lambda t: 0.002 + 0.007 * sin(pi * t), ivory, 21)
    for i in range(19):
        a = pi * i / 18
        p = c + n * 0.017 + x * 0.044 * cos(a) + z * 0.043 * sin(a)
        feather(
            p, p + V((s * 0.006, 0.046, 0.012)), 0.007, z, n, front, (481, 46, -24, 6)
        )
    b.bone = "Eye" + k
    orb(c + n * 0.016, (0.012, 0.031, 0.028), ink, 27, (n, x, z))
    orb(c + n * 0.024, (0.011, 0.023, 0.021), amber, 22, (n, x, z))
    orb(c + n * 0.029, (0.01, 0.019, 0.019), ink, 24, (n, x, z))
    orb(
        c + n * 0.038 + x * 0.007 + z * 0.006,
        (0.002, 0.004, 0.004),
        glint,
        8,
        (n, x, z),
    )
    orb(c + n * 0.038 + x * 0.001 + z * 0.01, (0.001, 0.0015, 0.0015), glint, 7)
# Layer the occiput across the changing curvature under the short crest.
b.bone = "Head"
for i in range(94):
    u = i * 0.618033 % 1
    v = rng.uniform(0.616, 0.943)
    p = face(u, v)
    x = V((cos(tau * u), 0, -sin(tau * u)))
    n = V((sin(tau * u), 0.468, cos(tau * u))).normalized()
    feather(
        p,
        p + n * 0.043 + Y * rng.uniform(0.053, 0.116) - Z * rng.uniform(0.056, 0.143),
        rng.uniform(0.023, 0.038),
        x,
        n,
        back,
        (226 + 11 * cos(tau * u), 98, -21, 69),
    )
b.bone = "Dorsal detail"
for i in range(77):
    u = rng.uniform(-0.151, 0.151)
    v = rng.uniform(0.247, 0.783)
    p = face(u, v)
    a = u * tau
    n = V((sin(a), 0, cos(a)))
    end = (
        p
        + n * rng.uniform(0.012, 0.031)
        + V(
            (
                rng.uniform(-0.037, 0.037),
                rng.uniform(0.092, 0.204),
                rng.uniform(-0.033, 0.025),
            )
        )
    )
    feather(
        p,
        end,
        rng.uniform(0.016, 0.029),
        V((cos(a), 0, -sin(a))),
        n,
        front,
        (482, 45, -34, 5) if v < 0.519 else (436, 101, -45, 26),
    )
# The bill has a shallow groove running from the nares to the hooked tip,
# and a separate dark rhamphotheca lining above a mobile lower mandible.
b.bone = "Head"


def ridge(t):
    return 1.045 + 0.038 * sin(pi * t) + 0.027 * t - 0.025 * t**9


def bill_top(u, t):
    a = pi * u
    w = 0.086 * (1 - t) ** 0.686 + 0.0009
    return V((w * cos(a), -0.411 - 0.254 * t, ridge(t) + w * 0.899 * sin(a)))


def bill_lining(u, t):
    return bill_top(0, t).lerp(bill_top(1, t), u) + Z * 0.006 * sin(u * pi)


cloth(
    "Maxilla",
    bill_top,
    29,
    39,
    front,
    lambda u, t: (512 + 67 * t, 49 - 9 * sin(u * pi) + 3 * cos(5 * t)),
)
b.grid("Roof", bill_lining, 18, 29, tongue)
for s in (-1, 1):
    u = 0 if s > 0 else 1
    tube(
        lambda t: bill_top(u, min(1, t)), lambda t: 0.0051 * (1 - t) + 0.0007, bill, 31
    )
    tube(
        lambda t: bill_top(u + s * 0.21, min(1, t)),
        lambda t: 0.0037 * (1 - t) + 0.0004,
        smoke,
        31,
    )
    p = bill_top(0.158 if s > 0 else 0.842, 0.298)
    n = V((s * 0.839, -0.337, 0.471)).normalized()
    x = n.cross(X * s).normalized()
    z = n.cross(x)
    orb(p + n * 0.001, (0.004, 0.019, 0.008), ink, 17, (n, x, z))
    ring(p + n * 0.004, x * 0.019, z * 0.008, 0.0019, ash, 20)
b.bone = "Jaw"


def lower(u, t):
    a = pi * u
    w = 0.076 * (1 - t) ** 0.73 + 0.001
    return V(
        (
            w * cos(a),
            -0.391 - 0.257 * t,
            1.035 + 0.013 * t + 0.014 * sin(pi * t) - w * 0.733 * sin(a),
        )
    )


cloth(
    "Mandible",
    lower,
    24,
    37,
    front,
    lambda u, t: (513 + 56 * t, 81 + 11 * t + 6 * sin(pi * u)),
)
b.grid("Tongue shelf", lambda u, t: lower(0, t).lerp(lower(1, t), u), 13, 31, tongue)
for i in (0, 1):
    tube(lambda t: lower(i, min(t, 1)), lambda t: 0.005 * (1 - t) + 0.001, smoke, 27)
tube(
    lambda t: V((0, -0.424 - 0.193 * t, 1.035 + 0.031 * sin(t * pi))),
    lambda t: 0.031 * (1 - t) + 0.003,
    russet,
    23,
)
# The tail splays beneath two independently twisting primary fans.
b.bone = "Tail"
for i in range(15):
    f = (i - 7) / 7
    p = tail + X * 0.064 * f
    end = p + V((f * 0.061, 0.511 - 0.141 * f * f, -0.492 + 0.136 * f * f))
    feather(p, end, 0.057, X, Z, back, (269 + 38 * f, 249, -41, 114), 2)
# Copper accumulates along the outer half of the primaries. Staggering the
# tips and feather mottling gives the flight fan an asymmetric trailing edge.
for i in range(68):
    f = rng.uniform(-1, 1)
    p = tail + X * 0.127 * f + Z * rng.uniform(0.039, 0.139)
    end = p + V((f * 0.021, rng.uniform(0.166, 0.321), rng.uniform(-0.181, -0.042)))
    feather(
        p, end, rng.uniform(0.034, 0.062), X, Z, back, (259 + 42 * f, 193, -13, 116)
    )
for s, (a, e, w, d) in wings.items():
    k = f".{s}"
    n = s * X
    b.bone = "Wing" + k
    rod(a, e, lambda t: 0.045 + 0.018 * sin(t * pi), night)

    for i in range(31):
        t = i / 30
        p = a.lerp(e, t) + n * 0.037
        end = p + V((s * 0.067, 0.112, -0.287 + 0.063 * t))
        feather(p, end, 0.052, Y, n, back, (247 + 26 * t, 181, -37, 119))
    for i in range(58):
        t = rng.uniform(0, 1)
        p = a + V((0.053 * s * sin(t * tau), -0.036, 0.062 * cos(t * tau)))
        end = p + n * 0.067 + Y * 0.163 - Z * rng.uniform(0.061, 0.128)
        feather(p, end, 0.031, Z, n, back, (218 + 35 * t, 169, -32, 62))
    for i in range(78):
        v = rng.uniform(0.009, 0.971)
        p = (
            a.lerp(e, v)
            + Z * rng.uniform(-0.041, 0.051)
            + n * rng.uniform(-0.019, 0.039)
        )
        end = p + V(
            (
                s * rng.uniform(0.029, 0.071),
                rng.uniform(0.09, 0.218),
                rng.uniform(-0.139, -0.029),
            )
        )
        feather(
            p,
            end,
            rng.uniform(0.027, 0.054),
            V((0, 0.51, 0.86)),
            n,
            back,
            (273 + 61 * v, 136, -42, 65),
            int(i % 6 == 0),
        )
    b.bone = "Ulna" + k
    rod(e, w, 0.043, night)
    orb(e, (0.041, 0.047, 0.048), night)
    for j in range(3):
        for i in range(14):
            t = i / 13
            p = e.lerp(w, t) + n * (j * 0.011)
            length = 0.387 + 0.082 * sin(t * pi) - 0.096 * j
            end = p + V((s * 0.026, 0.331 * length + 0.036 * (1 - t), -0.891 * length))
            feather(
                p,
                end,
                0.053 - 0.005 * j,
                V((0, 0.916, 0.374)),
                n,
                back,
                (286 + 51 * t, 189 + 23 * t, -55, 121 - 19 * j),
                1,
            )
    b.bone = "Wrist" + k

    def joint_cap(u, v):
        return w + V(
            (
                0.041 * sin(v * pi) * cos(u * tau),
                0.054 * sin(v * pi) * sin(u * tau),
                0.062 * cos(v * pi),
            )
        )

    cloth(
        "Carpal cap",
        joint_cap,
        19,
        16,
        back,
        lambda u, v: (254 + 23 * sin(u * tau) * sin(v * pi), 167 + 21 * cos(v * pi)),
    )
    saved = rng.getstate()
    for i in range(33):
        u = rng.uniform(0.511, 0.993)
        v = rng.uniform(0.167, 0.764)
        p = joint_cap(u, v)
        out = (p - w).normalized()
        feather(
            p,
            p + V((s * 0.029, 0.043, -0.096)) + out * 0.029,
            0.021,
            out.cross(Z),
            out,
            back,
            (237, 159, -15, 57),
        )
    rng.setstate(saved)
    for i in range(58):
        t = rng.uniform(0, 1)
        p = w + V((0.042 * s * sin(t * tau), -0.041, 0.062 * cos(t * tau)))
        end = (
            p
            + n * 0.032
            + Y * rng.uniform(0.083, 0.151)
            - Z * rng.uniform(0.042, 0.116)
        )
        feather(p, end, 0.027, Z, n, back, (226 + 32 * t, 144, -22, 78))
    cross = V((0, 0.553, 0.833))
    for j in range(4):
        for i in range(12):
            f = i / 11
            p = w + cross * (0.081 - 0.139 * f) + n * (0.014 * j + 0.006 * f)
            length = 0.909 + 0.178 * sin(pi * f) - 0.279 * f - 0.178 * j
            spread = (0.092 - 0.323 * f) * (1 - 0.131 * j)
            end = p + d * length + cross * spread + n * (0.019 + 0.018 * sin(pi * f))
            # Source coordinates follow an individual painted quill rather
            # than projecting a flat copy of the wing onto moving feathers.
            tex = (362 - 42 * f, 147 + 19 * j, -223 + 28 * j, 166 - 27 * j)
            if j == 0:
                tex = (343 - 62 * f, 164 + 19 * f, -158 + 14 * f, 133 + 27 * f)
                if i % 3 == 1:
                    tex = (317, 157, -174, 208)
            vane, obj = feather(
                p,
                end,
                0.056 - 0.004 * j,
                cross,
                n,
                front,
                tex,
                2 if j == 0 else 1,
                "Fan" + k if j == 0 else None,
            )
            obj.data.materials.append(copper)
            count = 8 if j == 0 else 6
            rows = 27 if j == 0 else 15
            for poly in obj.data.polygons:
                t = (poly.index // count + 0.5) / rows
                if t > 0.56 + 0.091 * cos(i * 7 + j * 1.54) + 0.047 * sin(
                    poly.index * 8
                ):
                    poly.material_index = 1
            if j == 1 and i % 2 == 0:
                tube(
                    lambda t: vane(0.227, 0.693 + 0.281 * t),
                    lambda t: 0.0016 * (1 - t) + 0.0003,
                    gold,
                    12,
                )
    for i in range(37):
        v = i * 0.618033 % 1
        p = w + cross * (0.091 - 0.146 * v) + n * 0.05
        end = p + Y * rng.uniform(0.108, 0.179) - Z * rng.uniform(0.029, 0.147)
        feather(p, end, 0.026, cross, n, back, (253 + 25 * v, 141, -29, 46))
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
            lambda u, v: (351 + 7 * cos(tau * u), 288 + 27 * j + 38 * v),
        )
        orb(q, (r1 * 0.88, r1 * 0.88, r1 * 0.88), night if j < 2 else dark, 12)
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
        q = ankle + direction * [0.136, 0.173, 0.139, 0.099][i] - 0.032 * Z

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
body.name = "Copper mantle"


def frame(x, y):
    x = x.normalized()
    z = x.cross(y).normalized()
    return Matrix((x, z.cross(x), z)).transposed().to_quaternion()


counts = dict(Idle=82, Move=22, Attack=78, Hit=18, Victory=68, Yield=49)


def pose(name, t, p, key, beat):
    no = round(t * counts[name])

    def atk(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    idle = name == "Idle"
    walk = name == "Move"
    step = walk * sin(p)
    look = beat("Idle", 0.114, 0.258, 0.383, 0.687)
    rasp = beat("Idle", 0.452, 0.526, 0.557, 0.716)
    air = idle * sin(p)
    cover = atk(0, 9, 14, 22)
    coil = atk(7, 15, 16, 22)
    leap = atk(15, 19, 20, 25)
    fly = atk(18, 24, 48, 54)
    wingbeat = atk(20, 25, 26, 31)
    bank = atk(25, 32, 35, 42)
    dive = atk(31, 39, 40, 48)
    brake = atk(40, 46, 47, 54)
    perch = atk(51, 55, 55, 64)
    draw = atk(18, 39, 40, 54)
    strike = atk(35, 39, 39, 44)
    hit = beat("Hit", 0, 0.167, 0.208, 0.546)
    recoil = beat("Hit", 0.126, 0.457, 0.471, 0.973)
    crow = beat("Victory", 0.021, 0.336, 0.657, 0.917)
    answer = beat("Victory", 0.351, 0.544, 0.566, 0.887)
    croak = sin(11 * p) * crow
    bow = beat("Yield", 0, 0.633)
    rest = beat("Yield", 0.206, 0.923)
    # A guarded launch opens into a short banking drop before the bird
    # draws both feet under its centre and takes the landing on bent legs.
    height = (
        0.479 * fly + 0.124 * wingbeat + 0.108 * bank - 0.328 * dive + 0.095 * brake
    )
    shift = V(
        (
            0.034 * step
            + 0.021 * look
            - 0.034 * cover
            + 0.096 * wingbeat
            - 0.091 * bank
            - 0.148 * dive
            + 0.027 * hit
            - 0.044 * rest,
            0.018 * air
            + 0.034 * cover
            - 0.929 * draw
            - 0.176 * strike
            + 0.047 * hit
            + 0.061 * recoil
            - 0.018 * crow
            + 0.051 * bow,
            0.009 * air
            + 0.023 * step**2
            - 0.074 * coil
            + height
            - 0.089 * perch
            - 0.076 * hit
            - 0.059 * recoil
            + 0.041 * crow
            - 0.121 * bow
            - 0.059 * rest,
        )
    )
    root = (
        Q(
            Z,
            0.037 * step
            + 0.031 * look
            - 0.091 * cover
            - 0.072 * bank
            + 0.116 * dive
            + 0.068 * hit
            - 0.054 * rest,
        )
        @ Q(
            X,
            0.021 * air
            + 0.031 * step
            + 0.087 * coil
            + 0.194 * bank
            + 0.417 * dive
            - 0.123 * brake
            + 0.096 * perch
            - 0.136 * hit
            + 0.132 * recoil
            - 0.094 * crow
            + 0.149 * bow,
        )
        @ Q(
            Y,
            0.052 * step
            + 0.097 * cover
            - 0.231 * bank
            + 0.079 * dive
            + 0.081 * hit
            - 0.141 * rest,
        )
    )
    key("Root", root, shift)
    key(
        "Neck",
        Q(
            X,
            0.036 * air
            + 0.088 * step
            - 0.066 * look
            + 0.062 * cover
            + 0.091 * coil
            + 0.098 * wingbeat
            + 0.287 * dive
            - 0.084 * brake
            + 0.131 * perch
            - 0.194 * hit
            + 0.291 * recoil
            - 0.147 * crow
            + 0.328 * bow,
        )
        @ Q(
            Z,
            0.349 * look
            - 0.131 * rasp
            + 0.134 * cover
            - 0.148 * bank
            - 0.115 * dive
            + 0.169 * hit
            - 0.154 * rest,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.036 * air
            + 0.048 * step
            + 0.097 * look
            - 0.073 * rasp
            + 0.034 * cover
            - 0.081 * leap
            + 0.112 * dive
            + 0.052 * strike
            - 0.037 * brake
            - 0.108 * hit
            + 0.116 * recoil
            - 0.084 * crow
            + 0.033 * croak
            + 0.214 * rest,
        )
        @ Q(
            Z,
            0.291 * look
            - 0.211 * rasp
            - 0.112 * cover
            - 0.094 * bank
            - 0.109 * dive
            + 0.131 * hit
            - 0.293 * recoil
            + 0.146 * answer
            - 0.247 * rest,
        )
        @ Q(
            Y, 0.129 * look - 0.096 * cover + 0.186 * bank - 0.178 * hit + 0.191 * rest
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.096
            + 0.032 * air
            + 0.036 * step**2
            + 0.318 * rasp
            + 0.094 * cover
            + 0.183 * wingbeat
            + 0.317 * dive
            - 0.343 * strike
            + 0.127 * brake
            + 0.217 * hit
            + 0.382 * crow
            + 0.105 * croak
            - 0.078 * rest,
        ),
    )
    key(
        "Dorsal detail",
        Q(
            X,
            0.067 * air
            + 0.092 * step
            - 0.061 * look
            + 0.131 * cover
            + 0.17 * leap
            - 0.164 * wingbeat
            + 0.146 * bank
            + 0.151 * dive
            - 0.146 * brake
            + 0.193 * hit
            + 0.211 * crow
            - 0.154 * rest,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.029 * air
            + 0.051 * step
            + 0.112 * coil
            - 0.136 * leap
            + 0.068 * wingbeat
            + 0.221 * bank
            - 0.166 * dive
            + 0.261 * brake
            + 0.186 * perch
            + 0.192 * hit
            + 0.096 * recoil
            + 0.131 * crow
            + 0.232 * bow
            + 0.158 * rest,
        )
        @ Q(
            Z,
            0.064 * air
            + 0.136 * step
            - 0.063 * look
            + 0.128 * cover
            + 0.211 * bank
            - 0.14 * dive
            + 0.193 * hit
            + 0.146 * rest,
        ),
    )
    for s, (a, e, w, d) in wings.items():
        k = f".{s}"
        pulse = sin(p + s * 0.816) * (idle or walk)
        key(
            "Eye" + k,
            Q(
                Z,
                0.187 * look
                - 0.136 * rasp
                + 0.086 * cover
                - 0.116 * dive
                + 0.107 * hit
                - 0.154 * rest,
            ),
        )
        key(
            "Cheek" + k,
            Q(
                X,
                0.086 * pulse
                + 0.11 * look
                + 0.14 * cover
                + 0.081 * leap
                + 0.156 * bank
                - 0.193 * dive
                + 0.161 * brake
                + 0.194 * hit
                + 0.093 * croak
                - 0.148 * rest,
            ),
        )
        opening = atk(12, 21, 48, 58)
        spread = opening + 0.294 * hit + 0.571 * crow + 0.181 * bow
        flap = (
            0.714 * leap
            - 0.314 * wingbeat
            + 0.641 * bank
            + (0.248 if s > 0 else -0.137) * dive
            + 0.623 * brake
            + 0.313 * perch
            + 0.224 * hit
            + 0.241 * crow
            + 0.238 * answer
            + 0.286 * bow
            + 0.226 * rest
        )
        shoulder = frame(V((s * 0.816, 0.451, 0.219)), Y) @ frame(e - a, Z).inverted()
        ulna = frame(V((s * 0.892, -0.391, 0.121)), Y) @ frame(w - e, -Z).inverted()
        wrist = frame(V((s, 0.152, 0.063)), Y) @ frame(d, Z).inverted()
        roll = Q(Y, -s * (0.034 * pulse + flap))
        upper = roll @ Q().slerp(shoulder, spread)
        lower = roll @ Q().slerp(ulna, spread)
        hand = roll @ Q().slerp(wrist, spread)
        if s == 1:
            # Bring the carpus forward, screen the eyes with the primaries,
            # then peel that wing back before opening the opposite fan.
            guard = frame(V((0.147, -0.196, 0.164)), Z) @ frame(e - a, Z).inverted()
            shield = frame(V((-0.093, -0.229, 0.153)), Z) @ frame(w - e, -Z).inverted()
            hood = frame(V((-0.919, -0.359, 0.144)), Z) @ frame(d, Z).inverted()
            upper = upper.slerp(guard, cover)
            lower = lower.slerp(shield, cover)
            hand = hand.slerp(hood, cover)
        key("Wing" + k, upper)
        key("Ulna" + k, upper.inverted() @ lower)
        key("Wrist" + k, lower.inverted() @ hand)
        key(
            "Fan" + k,
            Q(
                Z,
                -s
                * (
                    0.037 * pulse
                    + 0.198 * leap
                    - 0.151 * wingbeat
                    + 0.152 * bank
                    + 0.122 * dive
                    - 0.128 * brake
                    + 0.127 * crow
                    - 0.084 * rest
                ),
            ),
        )
        a, knee, hock, ankle = legs[s]
        phase = max(0, step * s) ** 2
        gait = 0.081 * phase
        target = ankle + V(
            (
                s * 0.043 * fly,
                0.113 * s * cos(p) * walk - 0.929 * draw + 0.246 * fly - 0.138 * dive,
                gait + height + 0.249 * fly + 0.071 * brake * fly,
            )
        )
        ankleq = Q(X, 0.477 * fly - 0.213 * dive)
        footq = Q(X, 0.764 * fly - 0.426 * dive)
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


bake(rig, tuple(counts.values()), pose)
