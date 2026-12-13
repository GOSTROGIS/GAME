"""Mound Knocker. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Mound Knocker"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 33628
rng = random.Random(86)
b = portrait(rig)
front = paint("Cairn hare", src.parent / "march-concepts/mound_knocker.webp")
back = paint("Graven pelt", src.parent / "march-back-paintings/mound_knocker-rear.webp")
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


def bind(o, fn, n, k):
    o.vertex_groups.clear()
    for i in range((n + 1) * (k + 1)):
        weights = fn((i % (n + 1)) / n, (i // (n + 1)) / k)
        for name, w in weights.items():
            if w > 1e-6:
                (o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add(
                    [i], w, "REPLACE"
                )


def cloth(name, fn, n, k, m, pixel, weights=None):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    if weights:
        bind(obj, weights, n, k)
    return obj


# The scan fuses the ears, forefeet, and guard hairs to the body. Keep
# the stage rig, resurface each moving part from the two paintings.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
dark = material("Peat", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))
amber = material("Amber", (0.498, 0.203, 0.038))
honey = material("Marigold", (0.807, 0.392, 0.055))
glint = material("Sky reflection", (0.95, 0.93, 0.873))
horn = material("Claw", (0.232, 0.164, 0.102))
russet = material("Old scar", (0.263, 0.113, 0.073))
blush = material("Thin cartilage", (0.248, 0.122, 0.102))
whisker = material("White whisker", (0.48, 0.39, 0.32))
ash = material("Chipped slate", (0.135, 0.108, 0.089))
shale = material("Grave moss", (0.107, 0.091, 0.043))
for m in (amber, ink, honey):
    m.roughness = 0.194
base = V((0, 0, 0.496))
head = V((0, -0.329, 0.593))
tail = V((0, 0.285, 0.439))
legs = {}


def earline(s, t):
    return head + V(
        (
            s * (0.044 + 0.07 * t + 0.033 * t * t + 0.013 * sin(pi * t)),
            0.012 + 0.045 * t + 0.046 * t * t - 0.023 * sin(pi * t) + 0.023 * s * t,
            0.061 + (0.315 + 0.016 * s) * t,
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


joint("Root", base, base - Y * 0.131)
joint("Neck", V((0, -0.146, 0.533)), head, "Root")
joint("Head", head, head - Y * 0.119, "Neck")
joint("Nose", head - Y * 0.133 - Z * 0.031, head - Y * 0.16 - Z * 0.04, "Head")
joint("Tail", tail, tail + Y * 0.103 - Z * 0.041, "Root")
for s in (-1, 1):
    k = "." + str(s)
    joint("Ear" + k, earline(s, 0), earline(s, 0.51), "Head")
    joint("Tip" + k, earline(s, 0.51), earline(s, 1), "Ear" + k)
    for fore in (True, False):
        label = ("Fore" if fore else "Hind") + k
        if fore:
            a = V((s * 0.105, -0.159, 0.534))
            e = V((s * 0.165, -0.078 - 0.034 * s, 0.386))
            h = V((s * 0.204, -0.212 - 0.046 * s, 0.243))
            q = V((s * 0.188, -0.227 - 0.063 * s, 0.087))
        else:
            a = V((s * 0.098, 0.165, 0.457))
            e = V((s * 0.177, 0.013 - 0.029 * s, 0.321))
            h = V((s * 0.204, 0.282 - 0.044 * s, 0.217))
            q = V((s * 0.215, 0.346 - 0.059 * s, 0.056))
        legs[label] = (a, e, h, q)
        joint(label, a, e, "Root")
        joint(label + ".Lower", e, h, label)
        joint(label + ".Heel", h, q, label + ".Lower")
        joint(label + ".Foot", q, q - Y * 0.111 - Z * 0.039, label + ".Heel")
bpy.ops.object.mode_set(mode="OBJECT")


# Narrow painted blades follow the grain in small locks. A displaced
# midline gives the tufts thickness when viewed at grazing angles.
def guard(label, fn, pixel, mat, count, flow, length, width, area=lambda u, v: True):
    points = []
    faces = []
    uvs = []
    for j in range(count):
        u, v = rng.random(), rng.uniform(0.043, 0.947)
        if not area(u, v):
            continue
        p = fn(u, v)
        x = fn(u + 0.0001, v) - fn(u - 0.0001, v)
        y = fn(u, v + 0.0001) - fn(u, v - 0.0001)
        normal = x.cross(y).normalized()
        along = flow(u, v)
        side = along.cross(normal).normalized()
        if side.length < 0.4:
            continue
        along = (
            along + normal * rng.uniform(0.136, 0.57) + side * rng.uniform(-0.23, 0.23)
        ).normalized()
        size = rng.uniform(0.49, 1.27) * length
        row = rng.uniform(0.33, 1.08) * width
        x0, y0 = pixel(u, v)
        for tuft in range(3):
            i = len(points)
            d = side * (tuft - 1)
            r = row * (1 if tuft == 1 else 0.39)
            l = size * (1 if tuft == 1 else rng.uniform(0.76, 1.19))
            q = p + d * 0.67 * row - normal * 0.002
            c = q + l * 0.544 * along + normal * 0.107 * l + d * 0.41 * row
            points.extend(
                [
                    q - side * r,
                    q + side * r,
                    c - side * r * 0.59,
                    c + side * r * 0.59,
                    c + normal * r * 0.52,
                    q + l * along + d * row - normal * l * 0.07,
                ]
            )
            faces.extend(
                [
                    (i, i + 1, i + 4),
                    (i, i + 4, i + 2),
                    (i + 4, i + 1, i + 3),
                    (i + 2, i + 4, i + 5),
                    (i + 4, i + 3, i + 5),
                ]
            )
            for du, dv in [
                (-0.9, 0),
                (0.9, 0),
                (-0.61, 0.5),
                (0.61, 0.5),
                (0, 0.5),
                (0, 1),
            ]:
                uvs.append(((x0 + du * r * 551) / 627, 1 - (y0 + dv * l * 258) / 627))
    if not points:
        return
    me = bpy.data.meshes.new(label)
    me.from_pydata(points, [], faces)
    me.materials.append(mat)
    o = bpy.data.objects.new(label, me)
    bpy.context.collection.objects.link(o)
    o.parent = rig
    o.vertex_groups.new(name=b.bone).add(list(range(len(points))), 1, "REPLACE")
    o.modifiers.new("Pelt", "ARMATURE").object = rig
    for f in me.polygons:
        f.use_smooth = True
    uv(o, lambda i: uvs[i])


# Sweep elliptical rings along the spine and the hare's long muzzle.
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


b.bone = "Root"
trunk = [
    (-0.258, 0.529, 0.022, 0.03),
    (-0.209, 0.529, 0.117, 0.109),
    (-0.121, 0.531, 0.162, 0.152),
    (-0.038, 0.55, 0.153, 0.157),
    (0.061, 0.534, 0.154, 0.152),
    (0.152, 0.498, 0.175, 0.165),
    (0.223, 0.479, 0.164, 0.145),
    (0.276, 0.468, 0.112, 0.112),
    (0.323, 0.468, 0.014, 0.022),
]


def torso(u, v):
    a = u * tau
    return shaped(trunk, u, v) + V((sin(a), 0, cos(a))) * (
        0.004 * sin(17 * a + 5 * v) + 0.003 * cos(33 * a - 8 * v)
    ) * sin(pi * v)


def bodymap(u, v):
    a = u * tau
    return (
        385 - 201 * v - 16 * abs(sin(a)),
        231 - 69 * cos(a) + 54 * v * v - 13 * sin(6 * v),
    )


def haunchmap(u, v):
    a = u * tau
    return (331 + 78 * sin(a) + 23 * v, 254 - 62 * cos(a) + 21 * v)


def nap(u, v):
    return V((0.17 * sin(u * tau), 0.877, 0.234 * cos(u * tau) - 0.167 - 0.64 * v))


for rear in (False, True):

    def part(u, v):
        return v * 0.608 if not rear else 0.608 + 0.392 * v

    paintmap = haunchmap if rear else bodymap
    cloth(
        "Saddle",
        lambda u, v: torso(u, part(u, v)),
        69,
        23,
        back if rear else front,
        lambda u, v: paintmap(u, part(u, v)),
    )
    guard(
        "Split guard coat",
        lambda u, v: torso(u, part(u, v)),
        lambda u, v: paintmap(u, part(u, v)),
        back if rear else front,
        765 if rear else 1234,
        nap,
        0.056,
        0.0079,
    )
for i in range(65):
    u = rng.uniform(-0.144, 0.144)
    v = rng.uniform(0.168, 0.803)
    p = torso(u, v)
    tube(
        lambda t: p
        + V((0.006 * sin(t * pi), 0.067 * t, 0.021 * t + 0.009 * sin(5 * t))),
        lambda t: 0.0015 * (1 - t) + 0.00019,
        ash if i % 5 else horn,
        8,
    )
b.bone = "Tail"


def scut(u, v):
    a = tau * u
    r = 0.067 * sin(pi * v) ** 0.59
    return tail + V((r * sin(a), 0.126 * v - 0.026, r * cos(a) - 0.061 * v))


def tuft(u, v):
    return 418 + 16 * sin(tau * u), 304 + 53 * v


cloth("Scut", scut, 26, 14, back, tuft)
guard(
    "Pale flag", scut, tuft, back, 148, lambda u, v: V((0, 0.7, -0.33)), 0.043, 0.0069
)
b.bone = "Neck"


def throat(u, v):
    r = 0.106 - 0.039 * v + 0.005 * cos(19 * u * tau + 4 * v)
    return V(
        (r * sin(tau * u), -0.137 - 0.207 * v, 0.529 + 0.047 * v + r * cos(tau * u))
    )


def collar(u, v):
    return (369 + 76 * v, 227 - 32 * cos(tau * u))


cloth("Throat", throat, 43, 20, front, collar)
guard("Ruff", throat, collar, front, 256, nap, 0.061, 0.007)
b.bone = "Head"
mask = [
    (-0.478, 0.557, 0.009, 0.014),
    (-0.461, 0.554, 0.041, 0.031),
    (-0.435, 0.558, 0.058, 0.043),
    (-0.409, 0.58, 0.06, 0.058),
    (-0.378, 0.593, 0.069, 0.073),
    (-0.342, 0.599, 0.085, 0.086),
    (-0.312, 0.603, 0.083, 0.078),
    (-0.273, 0.604, 0.052, 0.062),
    (-0.253, 0.601, 0.019, 0.013),
]


def face(u, v):
    p = shaped(mask, u, v)
    x, y, z = p

    def field(a, c, d, e):
        return exp(-(((y - a) / d) ** 2) - ((z - c) / e) ** 2)

    p.x += sin(u * tau) * (
        0.012 * field(-0.333, 0.566, 0.051, 0.025)
        - 0.009 * field(-0.377, 0.622, 0.023, 0.022)
        + 0.008 * field(-0.447, 0.556, 0.019, 0.013)
    )
    return p


def pigment(u, v):
    x, y, z = face(u, v)
    return min(524, 465 - (y + 0.312) * 348 - abs(x) * 142), 218 - (z - 0.583) * 423


headmesh = cloth("Nasal bridge and cheeks", face, 77, 53, front, pigment)
guard(
    "Chin fur",
    face,
    pigment,
    front,
    261,
    lambda u, v: V((0, 0.761, -0.216)),
    0.025,
    0.0031,
    lambda u, v: v > 0.65 or (v > 0.21 and cos(tau * u) < -0.41),
)
for s in (-1, 1):
    c = V((s * 0.055, -0.38, 0.616))
    outward = V((s * 0.85, -0.491, 0.183)).normalized()
    across = outward.cross(Z).normalized()
    axis = across.cross(outward).normalized()
    axes = (across, outward, axis)
    orb(c, (0.027, 0.016, 0.024), ink, 22, axes)
    orb(c + outward * 0.011, (0.019, 0.009, 0.017), amber, 24, axes)
    ring(c + outward * 0.018, across * 0.012, axis * 0.011, 0.0018, honey, 26)
    orb(c + outward * 0.019, (0.011, 0.0027, 0.009), ink, 21, axes)
    orb(
        c + outward * 0.022 + axis * 0.005 - across * 0.006,
        (0.003, 0.0018, 0.003),
        glint,
        12,
        axes,
    )
    orb(
        c + outward * 0.022 - axis * 0.003 + across * 0.006,
        (0.0016, 0.0011, 0.0014),
        glint,
        8,
        axes,
    )
    for i in range(19):
        a = tau * i / 19
        d = across * cos(a) + axis * sin(a)
        rod(
            c + outward * 0.017 + d * 0.012,
            c + outward * 0.015 + d * 0.017,
            0.00061,
            honey if i % 3 else dark,
            4,
        )
    for side in (-1, 1):

        def lid(t):
            return (
                c
                + across * (0.054 * t - 0.027)
                + axis * (side * 0.019 * sin(pi * t) + 0.004 * s * (t - 0.5))
                + outward * (0.005 + 0.007 * sin(t * pi))
            )

        tube(lid, lambda t: 0.0022 + 0.0023 * sin(pi * t), dark, 19)
        tube(
            lambda t: lid(t) + axis * side * 0.006,
            lambda t: 0.0038 + 0.0023 * sin(pi * t),
            horn if side < 0 else ash,
            19,
        )
    # Brow sweeps back onto the tuft below the root of the ear.
    for j in range(11):
        p = c + axis * (0.014 + 0.0009 * j) + outward * (0.002 + j * 0.00031)
        tube(
            lambda t: p
            + V((s * 0.022 * t, 0.061 * t, 0.019 * t + 0.004 * sin(t * 4 + j))),
            lambda t: 0.0031 * (1 - t) + 0.0002,
            ash if j % 3 else horn,
            11,
        )
    for j in range(11):
        p = V(
            (
                s * (0.037 + 0.007 * sin(j)),
                -0.449 + 0.013 * cos(j),
                0.553 + 0.009 * sin(j * 2.6),
            )
        )
        d = V(
            (
                s * rng.uniform(0.092, 0.151),
                rng.uniform(-0.062, 0.046),
                rng.uniform(-0.084, 0.051),
            )
        )
        orb(p, (0.0023, 0.0021, 0.002), dark, 8)
        tube(
            lambda t: p + d * t + Z * 0.014 * sin(pi * t),
            lambda t: 0.00071 - 0.00058 * t,
            whisker if j % 4 else dark,
            15,
        )
    for j in range(4):
        p = c + Z * 0.02
        tube(
            lambda t: p
            + V((s * 0.046 * t, 0.026 * t, 0.066 * t + 0.009 * sin(pi * t + j))),
            lambda t: 0.0006 - 0.00053 * t,
            whisker,
            11,
        )
    tube(
        lambda t: V(
            (s * 0.048 * t, -0.478 + 0.039 * t * t, 0.542 - 0.008 * sin(pi * t))
        ),
        0.0022,
        dark,
        19,
    )
b.bone = "Nose"


def nose(u, v):
    a = tau * u
    return V((sin(a) * (0.006 + 0.015 * v), -0.475 - cos(a) * 0.008, 0.547 + 0.021 * v))


b.grid("Cleft nose", nose, 24, 9, dark)
for s in (-1, 1):
    tube(
        lambda t: V(
            (s * (0.003 + 0.015 * t), -0.483 + 0.005 * t, 0.559 + 0.005 * sin(pi * t))
        ),
        0.0022,
        ink,
        10,
    )
rod(V((0, -0.479, 0.556)), V((0, -0.478, 0.541)), 0.0017, ink)

# The torn lip is folded around a recessed rose lining. Each ear has
# independent roots and a flexing tip, including the edge hairs.
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Ear" + k
    width = V((0.88, 0.461 * s, -0.245 * s)).normalized()
    normal = V((0.451 * s, -0.86, 0.079)).normalized()

    def auricle(u, v):
        x = 2 * u - 1
        r = 0.022 * (1 - v) + (0.048 + 0.004 * s) * sin(pi * v) ** 0.72 + 0.002
        r *= 1 - 0.46 * exp(-(((v - 0.302) / 0.201) ** 2))
        rip = 0.005 * cos(40 * v) + 0.002 * sin(91 * v + s)
        if s < 0:
            rip -= 0.016 * exp(-(((v - 0.766) / 0.022) ** 2)) + 0.011 * exp(
                -(((v - 0.576) / 0.017) ** 2)
            )
        return (
            earline(s, v)
            + width * x * (r + rip * abs(x) ** 4)
            + normal * (0.021 * x * x + 0.003 * cos(14 * v + 6 * u)) * sin(pi * v)
        )

    def earweights(u, v):
        f = smooth((v - 0.313) / 0.418)
        return {"Ear" + k: 1 - f, "Tip" + k: f}

    def cartilage(u, v):
        return (
            (455 - 67 * v if s < 0 else 479 + 10 * v)
            + (u - 0.5) * (18 + 22 * sin(pi * v)),
            170 - 139 * v,
        )

    cloth("Inner ear", auricle, 23, 54, front, cartilage, earweights)
    cloth(
        "Outer ear",
        lambda u, v: auricle(1 - u, v) - normal * (0.013 * sin(pi * u) * sin(pi * v)),
        23,
        54,
        back,
        lambda u, v: (
            (248 + 59 * v if s < 0 else 219 - 21 * v) + (u - 0.5) * 29,
            166 - 132 * v,
        ),
        earweights,
    )
    for j in range(6):
        edge = j % 2
        start = j // 2

        def vein(u, v):
            x = 0.022 + 0.072 * start * (1 - v) + 0.013 * (u - 0.5)
            t = 0.01 + 0.951 * v
            return auricle(x if edge else 1 - x, t) + normal * (
                0.0012 + 0.0021 * sin(pi * u)
            )

        cloth(
            "Helix",
            vein,
            5,
            41,
            front,
            lambda u, v: (398 + 11 * u + 31 * (1 - v), 143 - 93 * v),
            earweights,
        )

for label, (a, e, h, q) in legs.items():
    fore = label.startswith("Fore")
    s = -1 if label.endswith("-1") else 1
    for j, (start, end) in enumerate(((a, e), (e, h), (h, q))):
        b.bone = label + ("", ".Lower", ".Heel")[j]
        d = (end - start).normalized()
        x = d.cross(X).normalized()
        y = d.cross(x)

        def limb(u, v):
            t = tau * u
            r0, r1, arc = (
                [(0.073, 0.039, 0.013), (0.039, 0.027, -0.001), (0.029, 0.043, -0.004)]
                if fore
                else [
                    (0.103, 0.064, 0.035),
                    (0.069, 0.033, 0.009),
                    (0.033, 0.036, -0.006),
                ]
            )[j]
            r = r0 + (r1 - r0) * v + arc * sin(pi * v) + 0.0022 * sin(9 * t + v * 4)
            return start.lerp(end, v) + (x * cos(t) * 1.13 + y * sin(t)) * r

        def dye(u, v):
            if fore:
                return (
                    (354 - 42 * v, 307 + 34 * v, 345 + 4 * v)[j]
                    + (31, 13, 12)[j] * sin(tau * u),
                    (226 + 68 * v, 302 + 68 * v, 375 + 66 * v)[j],
                )
            return (
                (191 + 13 * v, 203 - 97 * v, 107 - 14 * v)[j]
                + (39, 16, 9)[j] * sin(tau * u),
                (252 + 76 * v, 338 + 57 * v, 401 + 77 * v)[j],
            )

        m = front
        cloth("Gathered haunch" if not fore else "Forelimb", limb, 31, 18, m, dye)
        guard(
            "Hock fringe",
            limb,
            dye,
            m,
            (182 if fore else 345) if j == 0 else 113,
            lambda u, v: d + 0.29 * Y,
            0.031 if j else 0.049,
            0.0049 if j else 0.0068,
        )
        for side in (-1, 1):
            tube(lambda t: limb(0.25 * side + 0.038 * t, t), 0.0028, horn, 13)
        r = (0.042, 0.031, 0.032)[j] if fore else (0.066, 0.034, 0.035)[j]

        def cap(u, v):
            return end + V(
                (
                    r * sin(pi * v) * cos(tau * u),
                    r * sin(pi * v) * sin(tau * u),
                    r * cos(pi * v),
                )
            )

        cloth("Joint", cap, 18, 9, m, lambda u, v: dye(u, 0.75 + 0.18 * v))
        if not fore and j == 0 and s == -1:
            # Pale healed slash along the near haunch in the rear study.
            def scar(t):
                return limb(0.235 - 0.063 * t, 0.243 + 0.486 * t) - X * 0.004

            tube(scar, 0.0055, russet, 17)
            tube(lambda t: scar(t) - X * 0.002 + Z * 0.003, 0.0016, blush, 17)
            for i in range(9):
                p = scar((i + 0.5) / 9)
                rod(p - Y * 0.006, p + Y * 0.007 - Z * 0.004, 0.0012, dark, 6)
    b.bone = label + ".Foot"
    if fore:
        # Chamfered blocks have real chipped corners, moss and mineral
        # streaks. The broad soles meet the ground together on the warning.
        def block(u, v):
            a = tau * u

            def square(t):
                return (1 if t > 0 else -1) * abs(t) ** 0.63

            t = (
                smooth(v / 0.151) * 0.109
                + 1
                - 0.103
                - 0.371 * smooth((v - 0.67) / 0.33)
            )
            r = 0.0041 * sin(5 * a + 3 * v) + 0.0028 * cos(17 * a - v)
            return V(
                (
                    q.x + square(sin(a)) * (0.082 * t + r),
                    q.y - 0.013 - square(cos(a)) * (0.063 * t + r),
                    0.098 * v + 0.006 * sin(pi * v) * sin(9 * a),
                )
            )

        def rock(u, v):
            return 331 + 33 * sin(tau * u), 507 - v * 51 + 4 * cos(u * tau)

        cloth("Hammer heel", block, 60, 18, front, rock)
        for top in (0, 1):
            cloth(
                "Chipped sole",
                lambda u, v: block(u, top).lerp(V((q.x, q.y - 0.012, 0.098 * top)), v),
                60,
                5,
                front,
                lambda u, v: (
                    331 + 31 * sin(tau * u) * (1 - v),
                    487 + 17 * cos(tau * u) * (1 - v),
                ),
            )
        for i in range(9):
            t = rng.random()
            length = rng.uniform(0.173, 0.7)

            def crack(u):
                return block(
                    t + 0.017 * sin(9 * u + 2 * t) + 0.006 * cos(18 * u),
                    0.961 - length * u,
                )

            tube(crack, 0.00166, dark, 14)
        for i in range(39):
            p = block(rng.random(), rng.uniform(0.246, 0.896))
            r = rng.uniform(0.0017, 0.0067)
            orb(p, (r, 0.91 * r, 0.68 * r), shale if i % 4 else ash, 7)

        # Tendons broaden into the dorsal side of the stone just above
        # its widest plane, then vanish underneath the fringe of the wrist.
        def palm(u, v):
            p = block(u, 0.715)
            return p.lerp(q + Z * 0.058, v) + V((sin(tau * u), -cos(tau * u), 0)) * (
                0.006 * cos(9 * tau * u) + 0.012 * v
            )

        cloth(
            "Stone root",
            palm,
            36,
            9,
            front,
            lambda u, v: (348 + 18 * sin(u * tau), 463 - 39 * v),
        )
        for i in range(8):
            tube(
                lambda t: palm(i / 8, t),
                lambda t: 0.004 * (1 - t) + 0.0007,
                ash if i % 3 else horn,
                11,
            )
        # Four short digits curl over the lip of each striker. Preserve
        # the mineral sole as the only point of contact on the stamp.
        for finger in range(4):
            spread = (finger - 1.5) * s
            length = 0.084 - 0.009 * abs(spread) + 0.004 * sin(finger + 2 * s)

            def knuckle(t):
                return V(
                    (
                        q.x + spread * (0.018 + 0.021 * t + 0.006 * sin(pi * t)),
                        q.y - 0.012 - length * t,
                        0.127 - 0.074 * t + 0.011 * sin(t * pi) - 0.007 * abs(spread),
                    )
                )

            def pad(u, v):
                a = u * tau
                radius = (0.017 + 0.006 * sin(pi * v) + 0.003 * cos(4 * pi * v)) * sin(
                    pi * v
                ) ** 0.36
                return knuckle(v) + radius * (X * sin(a) + V((0, -0.72, 0.83)) * cos(a))

            cloth(
                "Stone grip",
                pad,
                19,
                17,
                front,
                lambda u, v: (329 + 12 * finger + 9 * sin(tau * u), 452 + v * 29),
            )
            end = knuckle(0.89)

            def nail(t):
                return end + V(
                    (
                        0.004 * spread * t,
                        -0.016 * sin(t * 2.12),
                        -0.029 * t - 0.003 * cos(finger * 2 + s) * t,
                    )
                )

            tube(nail, lambda t: 0.0073 * (1 - t) ** 0.81 + 0.0006, horn, 12)
            for whisk in range(11):
                a = 0.28 + 0.041 * whisk
                u = (whisk - 5) * 0.037
                start = pad(u, a)
                tube(
                    lambda t: start
                    + V(
                        (
                            0.003 * (whisk - 5) * t,
                            -0.024 * t,
                            0.009 * sin(pi * t) - 0.024 * t * t,
                        )
                    ),
                    lambda t: 0.0016 * (1 - t) + 0.00011,
                    ash if whisk % 3 else dark,
                    5,
                )
    else:

        # A long sloped heel replaces the round plug behind the hock.
        # Fan the metatarsals outwards to meet the four toes.
        def heel(u, v):
            a = tau * u
            radius = sin(pi * v) ** 0.58
            width = (0.042 + 0.012 * sin(pi * v)) * radius
            return V(
                (
                    q.x + width * sin(a) + s * 0.023 * (1 - v),
                    q.y - 0.042 - 0.088 * cos(a) * radius + 0.044 * v,
                    0.082 * v + 0.014 * sin(pi * v) * (0.39 + cos(a)) + 0.003,
                )
            )

        def heel_uv(u, v):
            return (103 + 21 * sin(tau * u), 512 - 44 * v)

        cloth("Hare pad", heel, 34, 17, front, heel_uv)
        saved = rng.getstate()
        guard(
            "Heel feathering",
            heel,
            heel_uv,
            front,
            218,
            lambda u, v: V((0.35 * sin(tau * u), -0.34 * cos(tau * u) - 0.36, -0.36)),
            0.027,
            0.0047,
            lambda u, v: v > 0.46,
        )
        for j in range(4):
            p = V(
                (
                    q.x + 0.026 * (j - 1.5) + s * 0.031,
                    q.y - 0.116 + 0.011 * abs(j - 1.5),
                    0.021,
                )
            )

            def toe(u, v):
                return p + V(
                    (
                        (0.016 + 0.0013 * sin(tau * u * 4))
                        * sin(tau * u)
                        * sin(pi * v),
                        0.044 * cos(tau * u) * sin(pi * v),
                        0.021 * cos(pi * v)
                        + 0.003 * sin(tau * u * 4) * sin(pi * v) ** 2,
                    )
                )

            cloth(
                "Digit",
                toe,
                14,
                10,
                front,
                lambda u, v: (104 + j * 6 + 7 * sin(u * tau), 455 + 22 * v),
            )
            tube(
                lambda t: p
                + V((0.006 * s * t, -0.031 - 0.028 * t, 0.002 - 0.015 * t * t)),
                lambda t: 0.007 * (1 - t) + 0.001,
                horn,
                8,
            )
            guard(
                "Toe feathering",
                toe,
                lambda u, v: (91 + j * 9 + 7 * sin(u * tau), 493 + 12 * v),
                front,
                95,
                lambda u, v: V((s * 0.106, -0.92, -0.24)),
                0.021,
                0.0034,
                lambda u, v: v < 0.56,
            )
            tube(lambda t: p.lerp(q, t) + Z * 0.019 * sin(pi * t), 0.004, ash, 9)
        rng.setstate(saved)
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = headmesh
bpy.ops.object.join()
headmesh.name = "Torn ears and cairn pelt"


def pose(name, t, p, key, beat):
    attack = name == "Attack"
    walk = name == "Move"
    f = round(t * (72 if attack else 24))

    def arc(start, end):
        return 4.905 * max(0, (f - start) * (end - f)) / (24**2)

    air = arc(7, 17) if walk else arc(26, 43) if attack else 0

    def at(n, a, b, c, d):
        return beat("Attack", a / n, b / n, c / n, d / n)

    rise = at(72, 0, 7, 8, 13)
    stamp = at(72, 9, 13, 15, 19)
    spring = at(72, 13, 22, 23, 28)
    leap = at(72, 19, 29, 39, 47)
    arch = at(72, 25, 32, 39, 44)
    travel = at(72, 20, 40, 46, 71)
    land = at(72, 42, 46, 48, 62)
    weight = beat("Move", 0, 4 / 24, 4 / 24, 7 / 24)
    bound = beat("Move", 5 / 24, 10 / 24, 14 / 24, 17 / 24)
    settle = beat("Move", 16 / 24, 19 / 24, 19 / 24, 1)
    hit = beat("Hit", 0, 0.179, 0.213, 0.644)
    reel = beat("Hit", 0.183, 0.467, 0.523, 0.977)
    alert = beat("Victory", 0, 0.308, 0.361, 0.669)
    sit = beat("Victory", 0.208, 0.63)
    sniff = beat("Victory", 0.643, 0.763, 0.807, 0.958)
    low = beat("Yield", 0.047, 0.636)
    rest = beat("Yield", 0.383, 0.893)
    breath = sin(p) * (name == "Idle")
    twitch = beat("Idle", 0.143, 0.214, 0.245, 0.356) + beat(
        "Idle", 0.598, 0.691, 0.707, 0.793
    )
    shift = V(
        (
            0.012 * breath - 0.035 * hit + 0.021 * reel - 0.032 * rest,
            0.04 * rise
            - 0.023 * stamp
            + 0.079 * spring
            - 0.188 * travel
            + 0.061 * hit
            + 0.06 * sit,
            air
            + 0.009 * breath
            + 0.025 * rise
            - 0.062 * stamp
            - 0.114 * spring
            - 0.097 * land
            - 0.068 * weight
            - 0.081 * settle
            - 0.064 * hit
            - 0.041 * sit
            - 0.213 * low,
        )
    )
    pitch = (
        0.012 * breath
        - 0.116 * rise
        + 0.118 * stamp
        + 0.094 * spring
        - 0.553 * leap
        - 0.433 * arch
        + 0.167 * land
        + 0.034 * weight
        - 0.148 * bound
        + 0.073 * settle
        - 0.173 * hit
        + 0.117 * reel
        - 0.204 * alert
        - 0.551 * sit
        + 0.213 * low
    )
    root = Q(
        Z,
        0.042 * breath
        + 0.084 * rise
        + 0.103 * arch
        + 0.162 * hit
        - 0.217 * alert
        + 0.159 * rest,
    ) @ Q(X, pitch)
    key("Root", root, shift)
    key(
        "Neck",
        Q(
            X,
            -0.026 * breath
            - 0.112 * rise
            + 0.098 * stamp
            + 0.081 * spring
            + 0.284 * arch
            + 0.101 * land
            + 0.087 * bound
            + 0.181 * hit
            + 0.109 * sit
            + 0.184 * low,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.106 * breath
            + 0.131 * twitch
            - 0.129 * rise
            - 0.117 * arch
            - 0.162 * hit
            + 0.183 * reel
            + 0.426 * alert
            - 0.253 * sniff
            - 0.291 * rest,
        )
        @ Q(
            X,
            0.027 * breath
            - 0.123 * twitch
            - 0.111 * rise
            + 0.087 * stamp
            + 0.403 * leap
            + 0.09 * bound
            - 0.136 * land
            + 0.216 * reel
            + 0.281 * sit
            - 0.143 * sniff
            + 0.157 * rest,
        ),
    )
    key("Nose", Q(X, 0.059 * sin(p * 6)), Z * (0.002 * sin(p * 6)))
    key(
        "Tail",
        Q(
            X,
            0.117 * breath
            + 0.284 * rise
            - 0.163 * stamp
            + 0.391 * arch
            + 0.324 * bound
            - 0.367 * land
            + 0.349 * hit
            - 0.211 * reel
            - 0.183 * low,
        ),
    )
    for s in (-1, 1):
        k = "." + str(s)
        gust = at(72, 23, 28, 36, 41)
        lag = at(72, 29, 39, 42, 49)
        pulse = sin(p + 0.62 * s) * (walk or name == "Idle")
        key(
            "Ear" + k,
            Q(
                X,
                -0.096 * pulse
                - 0.33 * rise
                + 0.137 * stamp
                - 0.39 * spring
                - 0.681 * gust
                + 0.26 * lag
                - 0.52 * bound
                + 0.21 * settle
                - 0.781 * hit
                + 0.201 * reel
                + 0.197 * alert
                - 0.171 * sniff
                - 1.029 * low,
            )
            @ Q(
                Y,
                s
                * (
                    0.064 * pulse
                    + 0.27 * s * twitch
                    + 0.121 * land
                    + 0.149 * reel
                    + 0.143 * rest
                ),
            )
            @ Q(Z, 0.241 * twitch + 0.198 * alert),
        )
        key(
            "Tip" + k,
            Q(
                X,
                0.09 * pulse
                + 0.217 * twitch
                - 0.41 * rise
                + 0.338 * stamp
                - 0.511 * lag
                + 0.111 * land
                - 0.189 * bound
                - 0.417 * hit
                + 0.127 * reel
                + 0.223 * sniff
                - 0.243 * rest,
            ),
        )
    for label, (a, e, h, q) in legs.items():
        fore = label.startswith("Fore")
        s = -1 if label.endswith("-1") else 1
        kick = at(72, 27, 33, 33.1, 38) if s < 0 else at(72, 33, 39, 39.1, 43)
        gait = (
            beat("Move", 4 / 24, 8 / 24, 14 / 24, 17 / 24)
            if fore
            else beat("Move", 7 / 24, 11 / 24, 16 / 24, 20 / 24)
        )
        if fore:
            start = base + shift + root @ (a - base)
            tuck = at(72, 21, 27, 42, 47)
            lift = (
                0.126 * rise
                + 0.259 * tuck
                + 0.107 * alert
                + 0.277 * sit
                + 0.055 * gait
                + 0.062 * at(72, 51, 55, 55, 59)
            )
            offset = V(
                (
                    s * 0.051 * tuck,
                    -0.033 * rise
                    + 0.085 * tuck
                    - 0.132 * at(72, 21, 40, 51, 59)
                    + 0.084 * sin(p) * walk
                    + 0.044 * sit,
                    air + lift,
                )
            )
            heel = Q(
                X,
                0.246 * rise + 0.87 * tuck + 0.351 * sit - 0.153 * bound - 0.177 * low,
            )
            foot = Q(X, 0.111 * rise - 0.483 * tuck + 0.144 * bound - 0.223 * sit)
        else:
            start = base + shift + root @ (a - base)
            tuck = at(72, 26, 30, 40, 43)
            lift = (
                0.047 * gait
                + 0.13 * tuck
                + 0.213 * kick
                + 0.041 * at(72, 59, 64, 64, 70)
            )
            offset = V(
                (
                    s * (0.052 * tuck + 0.033 * kick),
                    -0.262 * tuck
                    - (0.536 - 0.059 * s) * kick
                    - 0.174 * at(72, 26, 40, 59, 70)
                    + 0.084 * sin(p) * walk,
                    air + lift,
                )
            )
            heel = Q(X, -0.42 * tuck - 1.311 * kick - 0.314 * bound + 0.076 * low)
            foot = Q(X, -0.782 * tuck - 0.284 * kick + 0.219 * gait)
        # Keep the paws flat on their planted beats. Solve proximal links
        # against the intended heel articulation, including takeoff and land.
        target = q + offset + heel @ (h - q) - start
        thigh = e - a
        lower = h - e
        axis = target.normalized()
        excess = axis * max(0, target.length - thigh.length - lower.length + 0.0001)
        target -= excess
        bend = V((s * 0.026, 0.96 if fore else -0.92, 0.131))
        d = (thigh.length_squared - lower.length_squared + target.length_squared) / (
            2 * target.length
        )
        side = (bend - axis * bend.dot(axis)).normalized()
        knee = axis * d + side * max(0, thigh.length_squared - d * d) ** 0.5
        upper = thigh.rotation_difference(knee)
        shin = lower.rotation_difference(target - knee)
        key(label, root.inverted() @ upper, root.inverted() @ excess)
        key(label + ".Lower", upper.inverted() @ shin)
        key(label + ".Heel", shin.inverted() @ heel)
        key(label + ".Foot", heel.inverted() @ foot)


bake(rig, (84, 24, 72, 16, 64, 46), pose)
