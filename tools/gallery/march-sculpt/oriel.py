"""Dell Oriel, Hollow Abbey. Pleated paper, ink and a press carried in both hands."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 21939
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Page dryer")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1006)
front = paint("Abbey", folder / "march-concepts/dell_oriel.webp")
rear = paint("Ink spattered", folder / "march-back-paintings/dell_oriel-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.264, 0.125, 0.069))
rose = material("Nail beds", (0.372, 0.211, 0.162))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.013 * k, 0.007 * k, 0.005 * k))
    for i, k in enumerate((0.21, 0.51, 1, 1.91))
]
reed = [
    material("Raw umber " + str(i), (0.064 * k, 0.034 * k, 0.019 * k))
    for i, k in enumerate((0.24, 0.47, 0.69, 1, 1.66))
]
for cloth in (front, rear):
    shader = cloth.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.94
    shader.inputs["Specular IOR Level"].default_value = 0.135
toward = V((0, -1, 0))
right = Z.cross(toward)


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 660,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 660,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    brush.tube("Binding", fn, r if callable(r) else lambda t: r, mat, n)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


red = material("Sienna", (0.219, 0.033, 0.019))
brass = material("Buckle", (0.345, 0.21, 0.113))
brass.metallic = 0.61
moss = reed[1]
hip = pt(0, 0, 0.978)
pivot = pt(0.006, 0.027, 1.722)
tin = material("Pewter", (0.29, 0.247, 0.216))
tin.metallic = 0.683

cream = material("Foolscap", (0.47, 0.323, 0.196))
vellum = material("Deckle", (0.635, 0.511, 0.36))
ink = material("Sepia", (0.024, 0.018, 0.022))
twine = material("Red cord", (0.311, 0.022, 0.012))
press = pt(0.017, 0.437, 1.134)
arms = {
    str(s): (
        pt(0.186 * s, 0.004, 1.441),
        pt(0.279 * s, 0.098, 1.129),
        press + pt(0.25 * s, -0.031, -0.117),
        press + pt(0.227 * s, 0.062, -0.112),
    )
    for s in (-1, 1)
}
digits = ("Index", "Middle", "Ring", "Little")
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


place("Root", hip - Z * 0.162, hip)
place("Spine", hip, pt(0, 0, 1.57), "Root")
place("Head", pivot - pt(0, 0.022, 0.106), pivot + Z * 0.101, "Spine")
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)

    for j, d in enumerate(digits):
        p = h + pt(-0.003 * sign, 0.029 - 0.017 * j, -0.011 - 0.013 * j)
        place(d + "." + s, p, p + pt(-0.069 * sign, 0.029, 0.006), "Hand." + s)
    place(
        "Thumb." + s,
        h + pt(-0.008 * sign, 0.007, 0.017),
        h + pt(-0.049 * sign, 0.042, 0.044),
        "Hand." + s,
    )
    top = hip + X * 0.096 * sign
    foot = pt(sign * 0.138, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)

place("Implement", press, press + toward * 0.139, "Spine")
place(
    "Bow",
    press + pt(0.013, 0.164, 0.014),
    press + pt(0.011, 0.179, -0.184),
    "Implement",
)
for j in range(9):
    a = tau * j / 9
    p = pt(0.19 * sin(a), -0.165 * cos(a), 1.108)
    place(f"Rear drape.{j}", p, p - Z * 0.721, "Root")
for s in (-1, 1):
    p = pt(0, 0.169 * s, 1.079)
    place(f"Apron.{s}", p, p - Z * 0.58, "Root")
place("Shears", pt(-0.194, 0.12, 1.066), pt(-0.232, 0.156, 0.752), "Root")
place("Wallet", pt(0.112, -0.159, 1.083), pt(0.137, -0.191, 0.911), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
local, R, F, up, face, shade = fit_face(
    folder,
    "dell_oriel",
    rig,
    brush,
    front,
    pivot + pt(0.056, 0.012, 0),
    -0.744,
    0.265,
    2.371,
    False,
    0.548,
    0.00521,
)
# Starting from the midline, match triangles across his face. Use
# the near cheek and visible corner of his mouth to supply the far
# side occluded by the nose in this particular painting.
measured = bpy.data.objects["Measured portrait"].data
sides = {}
for f in measured.polygons:
    a, b, c = f.vertices
    for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
        sides.setdefault(tuple(sorted((i, j))), set()).add(k)
pairs = {
    i: i for i in (0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 152)
}
for (i, j), edge in sides.items():
    if i in pairs and j in pairs and len(edge) == 2 and not edge.intersection(pairs):
        a, b = edge
        pairs[a], pairs[b] = b, a
for _ in range(42):
    count = len(pairs)
    for (i, j), ends in sides.items():
        if i not in pairs or j not in pairs:
            continue
        across = sides.get(tuple(sorted((pairs[i], pairs[j]))), set())
        left = ends - pairs.keys()
        partner = across - pairs.keys()
        if len(left) == len(partner) == 1:
            a, b = left.pop(), partner.pop()
            pairs[a], pairs[b] = b, a
    if len(pairs) == count:
        break
assert len(pairs) == 468 and all(pairs[b] == a for a, b in pairs.items())
tex = measured.uv_layers.active.data
source = {loop.vertex_index: tex[loop.index].uv.copy() for loop in measured.loops}
for loop in measured.loops:
    i = loop.vertex_index
    j = pairs.get(i, i)
    if face[i].x > face[j].x:
        tex[loop.index].uv = source[j]
# His chin is lifted and turned. Round off the underside at the nape
# and turn it inside the neck instead of stretching the hidden cheek.
for v in bpy.data.objects["Mandible return"].data.vertices:
    t = (v.index % 23) / 22
    p = pt(
        0.002 + 0.041 * sin(pi * (t - 0.5)),
        -0.009 + 0.042 * cos(pi * (t - 0.5)),
        1.672 + 0.029 * abs(2 * t - 1),
    )
    u = (v.index // 23) / 9
    cheek = abs(t - 0.5) * 2
    v.co = bpy.data.objects["Mandible return"].data.vertices[v.index % 23].co.lerp(p, u)
    v.co += pt(0.023 * (2 * t - 1), -0.014 * cheek, -0.019 + 0.013 * cheek) * sin(
        u * pi
    )
jawmesh = bpy.data.objects["Mandible return"]
jawmesh.data.materials[0] = front
uv(
    jawmesh,
    lambda i: (
        (302 + 7 * sin(pi * (i % 23) / 22)) / 660,
        1 - (51 + 6 * (i // 23) / 9) / 660,
    ),
)
# Extend the last measured brow row behind the hair part.
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    p = face[rim[round(u * (len(rim) - 1))]]
    return p.lerp(
        pt(
            0.058 * sin(pi * (u - 0.5)) + 0.005,
            0.061 * cos(pi * (u - 0.5)),
            1.841 - 0.049 * abs(u - 0.5),
        ),
        v,
    )


patch("Brow to hairline", temple, 14, 8, front, lambda u, v: (310 + 15 * u, 32 - 4 * v))
skull = pt(0, 0.002, 1.74)
shade.diffuse_color = (0.196, 0.091, 0.065, 1)
oval(skull - pt(0, 0.015, 0.004), X * 0.073, Y * 0.074, Z * 0.097, shade, 33)
for s in (-1, 1):
    # Join the exposed edge of the measured cheeks and jaw to the skull.
    # On the near side the plane between hair and earlobe is fully visible.
    jaw = bpy.data.objects["Mandible return"].data.vertices
    i = 0 if s < 0 else 22
    outline = [jaw[j * 23 + i].co.copy() for j in reversed(range(10))]
    outline.extend(temple(0 if s < 0 else 1, j / 8) for j in range(1, 9))

    def sidewall(u, v):
        p = outline[round(17 * u)]
        end = skull + pt(s * 0.068, -0.026, 0.134 * u - 0.061)
        return p.lerp(end, v) + pt(0.012 * s * sin(v * pi), -0.011 * sin(pi * v), 0)

    patch(
        "Temple return",
        sidewall,
        17,
        9,
        front,
        lambda u, v: (302 + 4 * v, 51 + 4 * v - 4 * u),
    )
    # The painted far ear is occluded. Continue the sideburn through
    # the temple recess to soften the turn into the inferred profile.
    ear = skull + pt(0.096 * s, 0.013 + 0.003 * s, -0.008)
    for j in range(31):
        p = ear + pt(0.001 * s, 0.058 - 0.061 * j / 30, 0.064)
        q = ear + pt(
            -0.005 * s, 0.052 - 0.029 * j / 30, -0.013 - 0.012 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.007 * sin(t * pi) + 0.004 * cos(12 * t + j)),
                0.009 * sin(t * 8 + j * 0.42),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0041 - 0.0025 * t,
            rng.choice(wisps),
            14,
        )

    # Rim and concha are visible edge-on over the cheek in profile.
    ring(ear + X * s * 0.012, Y * 0.016, Z * 0.024, 0.0038, skin)
    oval(ear + X * s * 0.013, 0.002 * X, 0.011 * Y, 0.019 * Z, shadow)
    ring(ear + X * s * 0.015, Y * 0.009, Z * 0.014, 0.0028, skin)
    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)
    ring(ear + toward * 0.011, 0.011 * X, 0.022 * Z, 0.0033, skin)
    oval(ear + toward * 0.017, 0.009 * X, 0.004 * Y, 0.014 * Z, shadow)
for indices in [(107, 66, 105, 63, 70), (336, 296, 334, 293, 300)]:
    for j in range(8):

        def brow(t):
            return V(at(t, [face[i] for i in indices])) + pt(
                0.0015 * j * t,
                0.004 + 0.001 * sin(6 * t + j),
                0.00062 * j - 0.002 + 0.003 * sin(4 * t + j * 0.17),
            )

        tube(brow, lambda t: 0.00142 * sin(pi * t) ** 2 + 0.00031, wisps[j % 2], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00135, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00146, shadow),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.0009,
        lambda t: 0.00024 + r * sin(pi * t),
        m,
        26,
    )
for i in (98, 327):
    oval(face[i] + pt(0, 0.001, 0.001), 0.004 * X, 0.002 * Y, 0.0018 * Z, shadow)

# The two planes of the upper lip and the small crease in the chin.
for line, hue, r in [
    ([61, 40, 37, 0, 267, 270, 291], red, 0.0014),
    ([91, 181, 17, 405, 321], rose, 0.0011),
    ([90, 180, 83, 18, 313, 404, 320], shadow, 0.0008),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.001,
        lambda t: r * sin(t * pi) ** 2 + 0.00019,
        hue,
    )


# Short black curls break the outline of a bent, loosely parted crown.
def crown(u, v):
    a = tau * u
    b = (1.782 - 0.947 * cos(a) + 0.026 * cos(a * 3)) * v
    return skull + pt(
        0.101 * sin(a + 0.016) * sin(b),
        0.098 * cos(a + 0.016) * sin(b) - 0.009,
        0.111 * cos(b),
    )


brush.grid("Coils", crown, 52, 26, wisps[0])
for s in (-1, 1):
    for j in range(27):
        u = j / 26
        p = crown(s * 0.226, 0.65)
        q = skull + pt(
            s * (0.091 + 0.008 * sin(16 * u)),
            -0.036 - 0.009 * s + 0.058 * (u - 0.5),
            -0.036 - 0.024 * cos(8 * u),
        )

        def curl(t):
            return p.lerp(q, t) + pt(
                0.014 * sin(17 * t + u * 7),
                0.013 * cos(19 * t + u * 7),
                0.007 * sin(12 * t + j),
            )

        tube(curl, lambda t: 0.0046 - 0.003 * t, wisps[j % 4], 18)

# A pair of small curling locks over each temple.
for side in (-1, 1):
    for i in range(19):
        u = (i + 0.5) / 19
        start = skull + pt(side * (0.024 + 0.036 * u), 0.067, 0.082)
        end = skull + pt(
            side * (0.077 + 0.009 * u),
            0.061 + 0.009 * sin(7 * u),
            0.018 + 0.019 * cos(4 * u),
        )

        def strand(t):
            a = t * 12 + 4 * u
            return start.lerp(end, t) + pt(
                side * 0.009 * cos(a),
                0.012 * sin(a) + 0.014 * sin(t * pi),
                0.007 * cos(a + u),
            )

        tube(strand, lambda t: 0.0039 * (1 - t) + 0.0014, wisps[i % 3], 23)
for j in range(128):
    u = rng.random()
    phase = tau * rng.random()
    height = rng.uniform(0.011, 0.024)

    def lock(t):
        a = t * 15 + phase
        p = crown(u + 0.029 * sin(7 * t + phase) + 0.026 * cos(a), 0.043 + 0.939 * t)
        n = (p - skull).normalized()
        return (
            p
            + n * (0.016 + 0.018 * sin(a) + 0.006 * cos(a * 2))
            + pt(
                0.006 * cos(3 * a), 0.006 * sin(2 * a), height * sin(6 * t + phase) * t
            )
        )

    tube(
        lock,
        lambda t: (0.00192 if j > 78 else 0.0047) * (0.61 + 0.58 * sin(pi * t)),
        rng.choice(wisps),
        28,
    )
# Thin unruly flyaways around the part.
for i in range(31):
    a = rng.uniform(-0.184, 0.206)

    def loose(t):
        q = i + 14 * t
        return crown(a + 0.016 * cos(q), 0.311 + 0.644 * t) + pt(
            0.006 * sin(2 * q), 0.017 + 0.009 * sin(q), 0.017 * cos(q * 0.44)
        )

    tube(loose, lambda t: 0.0023 - 0.0016 * t, wisps[i % 4], 23)
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.005, 0.024, 1.703),
        lambda t, v: 0.062 + 0.004 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (307 + 6 * sin(tau * v), 91 - 27 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.199, 0.167, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.004 * cos(14 * a + 12 * v) + 0.003 * sin(9 * a - 17 * v)
    return pt((0.827 * w + r) * cos(a), (0.776 * d + r) * sin(a), z)


patch(
    "Ink-stained waistcoat",
    bodice,
    67,
    34,
    rear,
    lambda u, v: (320 + 35 * cos(tau * u), 227 - 86 * v),
)


def tufts(fn, n, r, colors):
    for k in range(n):
        p = fn((k + rng.random()) / n)
        length = rng.uniform(0.013, 0.051)
        curl = rng.uniform(0.002, 0.009)
        tube(
            lambda t: p
            + pt(curl * sin(11 * t + k), curl * cos(9 * t + k), -t * length),
            lambda t: r * (1 - t) + 0.00033,
            rng.choice(colors),
            7,
        )


def repair(fn, n, side, mat):
    tube(fn, 0.0037, reed[1], 26)
    for j in range(n):
        p = fn((j + 0.43) / n)
        skew = side * 0.017 + 0.005 * pt(sin(j), 0, cos(j))
        tube(
            lambda t: p + skew * (2 * t - 1) + 0.004 * sin(pi * t) * pt(0.5, 1, 0.246),
            0.00194,
            mat,
            6,
        )


# Crossed leather braces and small brass fasteners on the back.
brush.bone = "Spine"
for s in (-1, 1):

    def brace(t, v):
        a = 0.75 + s * (t - 0.5) * 0.286 + 0.015 * (v - 0.5)
        return bodice(a, 0.899 - 0.819 * t) - toward * 0.006

    brush.grid("Strap", brace, 38, 5, reed[1])
    for v in (0, 1):
        tube(lambda t: brace(t, v), 0.0027, oak, 34)
    for i in range(9):
        bead(brace(0.067 + 0.104 * i, 0.5) - toward * 0.002, 0.0032, iron)
    for i in range(7):
        p = bodice(0.25 + s * 0.023, 0.153 + 0.089 * i) + toward * 0.004
        bead(p, 0.006, iron)
b = brace(0.5, 0.5) - toward * 0.009
for i in range(4):
    tube(
        lambda t: b
        + pt(0.031 * cos(pi * 0.5 * (i + t)), 0, 0.034 * sin(pi * 0.5 * (i + t))),
        0.004,
        brass,
        7,
    )


# Forty folded paper flutes. Two crease lines over the shoulder,
# a dark return behind the open roll, then a torn edge in the light.
def fold(u, v):
    a = tau * u
    q = 39 * a
    r = 0.071 + 0.135 * v + 0.009 * sin(5 * a) * v + 0.004 * cos(q) * v
    z = 1.582 - 0.087 * v + 0.044 * v * (-sin(a)) + 0.008 * cos(4 * a) * v
    z += (0.003 + 0.013 * v) * cos(q) + 0.004 * v * sin(a * 17)
    return pt(r * cos(a), r * sin(a) + 0.012, z)


patch(
    "Pleated page collar",
    fold,
    39 * 8,
    13,
    rear,
    lambda u, v: (302 + 14 * cos(39 * tau * u), 103 + 17 * v),
)
for v in (0.011, 0.146, 0.991):
    tube(lambda t: fold(t, v), 0.0027, cream if v > 0.2 else oak, 312)
for i in range(39):
    tube(lambda v: fold(i / 39, v), 0.0017, vellum, 10)
    tube(lambda v: fold((i + 0.5) / 39, v), 0.0013, straw, 10)
    a = (i + 0.5) * tau / 39
    p = fold((i + 0.5) / 39, 1) + Z * 0.009
    ring(p, pt(-0.012 * sin(a), 0.012 * cos(a), 0), Z * 0.017, 0.002, cream, 15)
for i in range(12):
    a = i / 12
    bead(fold(a, 0.108) + 0.002 * Z, 0.004, iron)
# Layered skirts, red side gores and a conspicuously stained bib on
# both sides. The back and front cast-off ends have different falls.
brush.bone = "Root"
oval(hip - Z * 0.011, X * 0.177, Y * 0.142, Z * 0.131, reed[1], 20)
for i in range(9):
    brush.bone = f"Rear drape.{i}"

    def skirt(u, v):
        a = tau * (i + (u - 0.5) * 1.152) / 9
        r = (
            0.19
            + 0.127 * v
            + 0.017 * v * cos(21 * a + v * 3)
            + 0.012 * sin(13 * a + 2 * v)
        )
        return pt(
            r * sin(a),
            -0.872 * r * cos(a),
            1.108 - (0.698 + 0.041 * sin(3 * a) + 0.011 * sin(41 * a)) * v,
        )

    patch("Threadbare", skirt, 19, 23, rear, lambda u, v: (243 + 22 * u, 367 + 142 * v))
    tube(lambda u: skirt(u, 0.961), 0.0038, reed[2], 21)
    tufts(lambda u: skirt(u, 1), 18, 0.003, reed)
    if i in (2, 7):

        def inset(u, v):
            a = tau * (i + (u - 0.44) * 0.845) / 9
            r = 0.221 + 0.144 * v + 0.016 * sin(21 * u + v * 5)
            return pt(
                r * sin(a),
                -0.908 * r * cos(a),
                1.092 - (0.467 + 0.057 * cos(4 * u) + 0.009 * sin(31 * u)) * v,
            )

        patch(
            "Slashed red linen",
            inset,
            27,
            18,
            rear,
            lambda u, v: (247 + 14 * u, 337 + 52 * v),
        )
        repair(lambda u: inset(u, 0.949), 8, Z, reed[2])
        tufts(lambda u: inset(u, 1), 16, 0.0025, [red, ash, oak])
for s in (-1, 1):
    brush.bone = f"Apron.{s}"

    def bib(u, v):
        a = 1.176 * (u - 0.5)
        r = 0.181 + 0.129 * v + 0.008 * sin(6 * tau * u + v * 4)
        return pt(
            r * sin(a),
            s * (r * cos(a) + 0.031),
            1.074 - v * (0.589 + 0.091 * (u - 0.5) * s + 0.008 * cos(5 * u * tau)),
        )

    patch(
        "Blotting linen",
        bib,
        42,
        32,
        rear if s == -1 else front,
        lambda u, v: (
            (293 + 64 * u, 309 + 132 * v)
            if s == -1
            else (324 + 77 * u + 12 * v, 318 + 140 * v)
        ),
    )
    for j in (0, 1):
        tube(lambda v: bib(j, v), 0.0029, oak, 21)
    tube(lambda u: bib(u, 0.981), 0.002, straw, 33)
    tufts(lambda u: bib(u, 1), 21, 0.0014, [straw, reed[3]])
    for j in range(42):
        u = 0.507 + rng.uniform(-0.321, 0.366)
        v = 0.62 + rng.uniform(-0.271, 0.331)
        r = 0.0009 + rng.random() ** 4 * 0.006
        oval(bib(u, v) + pt(0, s * 0.002, 0), X * r, Y * 0.001, Z * r * 1.4, ink, 8)
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(0.207 * cos(a), 0.182 * sin(a), 1.047 + 0.059 * v + 0.008 * sin(3 * a))


patch("Leather", belt, 55, 6, rear, lambda u, v: (304 + 22 * sin(tau * u), 243 - 8 * v))
for v in (0, 1):
    tube(lambda u: belt(u, v), 0.005, reed[2], 57)
for i in range(27):
    bead(belt(i / 27, 0.5), 0.005, iron)
# Rear purse, two corked ink flasks and the pair of trimming scissors.
brush.bone = "Wallet"
wallet = pt(0.114, -0.185, 1.012)
oval(wallet, X * 0.086, Y * 0.055, Z * 0.083, oak, 26)
oval(wallet + pt(0, -0.037, 0.024), X * 0.081, Y * 0.027, Z * 0.053, reed[1], 20)
repair(
    lambda t: wallet + pt(0.071 * (2 * t - 1), -0.057, -0.032 * sin(t * pi) + 0.018),
    11,
    Z,
    reed[3],
)
bead(wallet + pt(0, -0.064, 0.003), 0.012, brass)
for i in range(2):
    base = pt(-0.134 + 0.074 * i, -0.181, 0.935)

    def flask(u, v):
        r, h = at(
            v,
            [
                (0.002, 0),
                (0.029, 0.014),
                (0.033, 0.091),
                (0.029, 0.113),
                (0.014, 0.129),
                (0.014, 0.144),
            ],
        )
        return base + pt(r * cos(u * tau), r * sin(u * tau), h)

    brush.grid("Inkwell", flask, 24, 13, iron)
    for v in (0.26, 0.592, 0.92):
        tube(lambda u: flask(u, v), 0.004, oak, 23)
    oval(base + Z * 0.147, X * 0.013, Y * 0.013, Z * 0.014, straw)
brush.bone = "Shears"
for s in (-1, 1):
    p = pt(-0.194 + s * 0.022, 0.144, 1.003)
    ring(p, X * 0.018, Z * 0.024, 0.0039, tin)
    tube(
        lambda t: p + pt(-s * 0.031 * t, 0.019 * t, -0.022 - 0.201 * t),
        lambda t: 0.007 - 0.006 * t,
        iron,
        14,
    )
    tube(lambda t: p + pt(-0.006 * t, -0.034 * t, 0.088 * t), 0.004, oak)
bead(pt(-0.194, 0.156, 0.923), 0.009, brass)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    patch(
        "Breeches",
        arc(
            a,
            k - Z * 0.088,
            lambda u, v: 0.092 - 0.017 * u + 0.009 * sin(v * tau * 8 + u * 6),
        ),
        28,
        26,
        rear,
        lambda u, v: (261 + 15 * sin(v * tau), 316 + 128 * u),
    )

    oval(k - Z * 0.023, 0.079 * X, 0.079 * Y, 0.099 * Z, ink)
    brush.bone = "Shin." + s
    patch(
        "Gaiters",
        arc(h, k, lambda u, v: 0.055 + 0.017 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (278 + 9 * cos(v * tau), 582 - 52 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.058 + 0.009 * t
            return h.lerp(k, 0.047 + 0.78 * t) + pt(r * cos(b), r * sin(b), 0)

        tube(lace, 0.0043, reed[2], 60)
    brush.bone = "Foot." + s
    sole = h - Z * h.z

    def shoe(t, v):
        a = t * tau
        z, width, length, shift = at(
            v,
            [
                (0, 0.066, 0.131, 0.052),
                (0.025, 0.074, 0.146, 0.055),
                (0.065, 0.072, 0.142, 0.051),
                (0.089, 0.071, 0.107, 0.028),
                (0.119, 0.066, 0.071, 0),
                (0.175, 0.072, 0.071, 0),
            ],
        )
        return sole + pt(width * cos(a), shift + length * sin(a), z)

    patch(
        "Leather boot",
        shoe,
        46,
        25,
        front,
        lambda u, v: (275 + 13 * sin(tau * u), 624 - 37 * v),
    )
    oval(sole + pt(0, 0.052, 0.012), right * 0.066, toward * 0.132, Z * 0.012, ash, 18)
    for v in (0.15, 0.21, 0.72, 0.91):
        tube(lambda t: shoe(t, v), 0.006, oak if v > 0.31 else ash, 40)
    for j in range(3):
        p = h + pt(0, 0.063 - 0.015 * j, -0.034 + j * 0.021)
        tube(
            lambda t: p
            + pt(0.053 * (2 * t - 1), 0.037 * sin(pi * t), 0.01 * sin(pi * t)),
            0.006,
            reed[2],
            14,
        )

for s, (a, e, w, h) in arms.items():
    sign = int(s)
    brush.bone = "Arm." + s

    def linen(t, v):
        return (
            0.064
            + 0.023 * t
            + 0.014 * sin(5 * tau * v + 8 * t)
            + 0.006 * cos(11 * v * tau - 7 * t)
            + 0.016 * exp(-(((t - 0.836) / 0.101) ** 2))
        )

    sleeve = arc(a + Z * 0.021, e - Z * 0.021, linen, Y)
    patch(
        "Balloon sleeve",
        sleeve,
        33,
        40,
        rear,
        lambda u, v: (246 + 14 * sin(v * tau), 161 + 76 * u),
    )
    patch(
        "Set in",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.061, t) + Z * 0.018 * sin(t * pi),
        11,
        39,
        front,
        lambda t, v: (264 + 12 * sin(tau * v), 137 + 11 * t),
    )
    for j in (0, 1):

        def ribbon(t, v):
            return sleeve(0.214 + 0.033 * j + 0.024 * t, v) + pt(
                0.004 * sign, 0, 0.004 * sin(v * tau * 9)
            )

        brush.grid("Pinking", ribbon, 5, 34, red)
        tufts(lambda u: ribbon(0.017, u), 13, 0.0021, [red, straw, reed[1]])
    brush.bone = "Forearm." + s
    oval(e, 0.076 * X, 0.076 * Y, 0.078 * Z, reed[3], 19)
    rolled = arc(
        e - Z * 0.018,
        e.lerp(w, 0.357),
        lambda u, v: 0.081
        - 0.025 * u
        + 0.011 * sin(5 * tau * v + 7 * u)
        + 0.008 * cos(16 * u),
        Z,
    )
    patch(
        "Gathered cuff",
        rolled,
        24,
        37,
        front,
        lambda u, v: (269 + 16 * sin(tau * v), 227 - 22 * u),
    )
    for u in (0.26, 0.751, 0.968):
        tube(lambda t: rolled(u, t), 0.0051, straw, 32)
    bare = arc(
        e.lerp(w, 0.231),
        w,
        lambda u, v: 0.049 - 0.016 * u + 0.003 * cos(tau * v * 5 + 3 * u),
        Z,
    )
    patch(
        "Forearm",
        bare,
        23,
        27,
        front,
        lambda u, v: (289 + 24 * u + 4 * cos(v * tau), 242 + 14 * u + 3 * sin(tau * v)),
    )
    tube(lambda u: bare(u, 0.621), lambda u: 0.0018 * sin(u * pi) ** 2 + 0.00024, skin)
    brush.bone = "Hand." + s
    oval(w, 0.029 * X, 0.039 * Y, 0.034 * Z, skin)
    oval(
        w.lerp(h, 0.614), pt(0.019, -0.003 * sign, 0), h - w, pt(0, 0, 0.046), skin, 20
    )
    for j, d in enumerate(digits):
        brush.bone = d + "." + s

        # The first two fingers curl up the leading edge. The third
        # and fourth head under the plate, supporting it from below.
        def bend(t):
            x, y, z = at(
                t,
                [
                    (0.23, 0.029, -0.089 - 0.016 * j),
                    (0.233, 0.091, -0.093 - 0.018 * j),
                    (0.22, 0.136 - 0.003 * j, -0.097 - 0.016 * j),
                    (0.196, 0.153 - 0.001 * j, -0.104 - 0.013 * j),
                    (0.147 + 0.009 * j, 0.151 - 0.001 * j, -0.105 - 0.012 * j),
                ],
            )
            return press + pt(x * sign, y, z)

        tube(bend, lambda t: 0.0132 - 0.0026 * t - 0.0004 * j, skin, 18)
        for v in (0.25, 0.491, 0.77, 1):
            bead(bend(v), 0.013 - 0.003 * v - 0.0004 * j, skin)
        oval(bend(0.94) + pt(0, 0.009, -0.002), X * 0.009, Y * 0.003, Z * 0.006, rose)
        tube(
            lambda u: w.lerp(bend(0.34), u) + X * sign * 0.014 * sin(pi * u),
            0.0024,
            skin,
            12,
        )
    brush.bone = "Thumb." + s

    def thumb(t):
        x, y, z = at(
            t,
            [
                (0.229, 0.029, -0.089),
                (0.224, 0.079, -0.067),
                (0.208, 0.131, -0.066),
                (0.167, 0.145, -0.08),
            ],
        )
        return press + pt(sign * x, y, z)

    tube(thumb, lambda t: 0.019 - 0.007 * t, skin, 12)
    bead(thumb(1), 0.012, skin)
    oval(thumb(0.908) + toward * 0.012, 0.008 * X, 0.002 * Y, 0.006 * Z, rose)
# Chamfered planks with stained end grain and studded corner posts.
brush.bone = "Implement"


def plank(p, w, d, h):
    edge = [
        (-w + 0.009, d),
        (w - 0.009, d),
        (w, d - 0.009),
        (w, -d + 0.009),
        (w - 0.009, -d),
        (-w + 0.009, -d),
        (-w, -d + 0.009),
        (-w, d - 0.009),
        (-w + 0.009, d),
    ]

    def side(u, v):
        x, y = at(u, edge)
        z, r = at(v, [(-h, 0.966), (-h + 0.004, 1), (h - 0.004, 1), (h, 0.966)])
        return p + pt(x * r, y * r, z)

    patch(
        "Oak board",
        side,
        48,
        9,
        front,
        lambda u, v: (366 + 34 * sin(2 * tau * u), 265 - 9 * v),
    )
    for i in (0, 1):
        patch(
            "End grain",
            lambda u, v: side(u, i).lerp(p + Z * h * (2 * i - 1), v),
            48,
            7,
            front,
            lambda u, v: (
                369 + 23 * (side(u, i) - p).x * (1 - v) / w,
                206 - 5 * (side(u, i) - p).y * (1 - v) / d,
            ),
        )
        tube(lambda t: side(t, i), 0.0028, oak, 48)


for s in (-1, 1):
    plank(press + Z * 0.111 * s, 0.206, 0.138, 0.023)
    for j in (-1, 1):
        p = press + pt(0.188 * s, 0.114 * j, 0)
        plank(p, 0.014, 0.015, 0.127)
        for z in (-0.111, 0.111):
            bead(p + pt(0.013 * s, 0.021 * j, z), 0.007, iron)
            bead(p + Z * z * 1.215, 0.008, iron)
# Thin sheets dry at different rates. Make every cut edge its own
# shallow wavy loop and show the uneven corners between the stiles.
for i in range(19):
    angle = rng.uniform(-0.045, 0.045)
    dx, dy = rng.uniform(-0.005, 0.005), rng.uniform(-0.009, 0.009)

    def sheet(u, v):
        a = tau * u
        c, s = cos(a), sin(a)
        x = 0.163 * abs(c) ** 0.146 * (1 if c >= 0 else -1)
        y = 0.125 * abs(s) ** 0.146 * (1 if s >= 0 else -1)
        return press + pt(
            x * cos(angle) + y * sin(angle) + dx,
            y * cos(angle) - x * sin(angle) + dy,
            (i - 9) * 0.0092
            + 0.0034 * cos(14 * x + 8 * i)
            + 0.002 * sin(69 * x - 53 * y + i)
            + 0.0034 * (2 * v - 1),
        )

    brush.grid("Rag paper", sheet, 68, 2, [cream, vellum, straw, cream][i % 4])
    if i in (0, 18):
        patch(
            "Waste sheet",
            lambda u, v: sheet(u, 0.5).lerp(press + Z * (i - 9) * 0.0092, v),
            68,
            7,
            front,
            lambda u, v: (85 + 10 * cos(tau * u), 345 + 18 * v),
        )
plank(press, 0.151, 0.113, 0.083)
# The screw is a single continuous helix, with a transverse handle.
socket = press + Z * 0.134
tube(lambda t: socket + Z * 0.23 * t, 0.016, iron, 21)
tube(
    lambda t: socket
    + pt(0.018 * cos(13 * tau * t), 0.018 * sin(13 * tau * t), 0.219 * t),
    0.0039,
    oak,
    189,
)
for v in (0.019, 0.197, 0.224):
    ring(socket + Z * v, X * 0.021, Y * 0.021, 0.005, brass)
bar = socket + Z * 0.211
tube(lambda t: bar + X * 0.154 * (2 * t - 1), 0.011, oak, 19)
for s in (-1, 1):
    bead(bar + X * 0.154 * s, 0.016, iron)
    ring(bar + X * 0.126 * s, Y * 0.011, Z * 0.011, 0.0025, brass, 18)
for i in (-1, 1):
    # Two turns loop over the top board, around the back and underneath.
    for j in (-1, 1):
        path = [
            (-0.149, 0),
            (-0.145, 0.132),
            (-0.128, 0.141),
            (0.134, 0.141),
            (0.144, 0.126),
            (0.149, 0),
            (0.145, -0.129),
            (0.13, -0.141),
            (-0.131, -0.141),
            (-0.145, -0.132),
            (-0.149, 0),
        ]

        def tie(t):
            y, z = at(t, path)
            return press + pt(0.045 * i + 0.004 * j + 0.006 * sin(tau * t), y, z)

        tube(tie, 0.0038, twine, 50)
    path = [
        (-0.13 * i, 0.146, -0.117),
        (-0.13 * i, 0.146, -0.137),
        (-0.13 * i, -0.142, -0.137),
        (-0.13 * i, -0.146, -0.117),
        (0.13 * i, -0.146, 0.117),
        (0.13 * i, -0.141, 0.137),
        (0.13 * i, 0.141, 0.137),
        (0.13 * i, 0.146, 0.117),
        (-0.13 * i, 0.146, -0.117),
    ]
    tube(lambda t: press + pt(*at(t, path)), 0.0034, twine, 64)
knot = press + pt(0.001, 0.157, 0.004)
for i in range(4):
    ring(knot + Z * (i - 2) * 0.005, X * 0.015, Y * 0.009, 0.0046, twine, 14)
brush.bone = "Bow"
for s in (-1, 1):
    tube(
        lambda t: knot
        + pt(0.069 * s * sin(pi * t), 0.013 * t, 0.021 * sin(t * tau) + 0.024 * s * t),
        0.003,
        twine,
        22,
    )
    tube(
        lambda t: knot
        + pt(
            0.031 * s * sin(pi * t) + 0.013 * sin(8 * t),
            0.024 * t,
            -(0.174 + 0.036 * s) * t,
        ),
        0.0034,
        twine,
        18,
    )
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    stepdown = walk * sin(p) ** 2
    breath = float(name == "Idle") * sin(2 * p)
    listen = beat("Idle", 0.04, 0.282, 0.423, 0.671)
    check = beat("Idle", 0.49, 0.66, 0.806, 0.983)
    # He shifts his hold, hoists the press to one side then strikes
    # square with the broad edge. The wet paper stays under tension.
    dip = beat("Attack", 0.031, 0.146, 0.157, 0.324)
    lift = beat("Attack", 0.105, 0.334, 0.374, 0.508)
    plant = beat("Attack", 0.231, 0.456, 0.691, 0.938)
    step = beat("Attack", 0.231, 0.348, 0.356, 0.456) + beat(
        "Attack", 0.691, 0.783, 0.812, 0.938
    )
    drive = beat("Attack", 0.373, 32 / 62, 32 / 62, 0.734)
    follow = beat("Attack", 0.509, 0.594, 0.64, 0.836)
    pull = beat("Attack", 0.649, 0.801, 0.836, 0.994)
    hurt = beat("Hit", 0, 0.182, 0.239, 0.591)
    catch = beat("Hit", 0.128, 0.363, 0.452, 0.833)
    guard = beat("Hit", 0.391, 0.689, 0.738, 1)
    # Tip the pages up to the light, level the screw then bow.
    present = beat("Victory", 0.023, 0.394, 0.57, 0.828)
    roll = beat("Victory", 0.176, 0.319, 0.361, 0.534) - beat(
        "Victory", 0.433, 0.552, 0.588, 0.739
    )
    nod = beat("Victory", 0.637, 0.771, 0.799, 0.966)
    ease = beat("Victory", 0.754, 0.973)
    stagger = beat("Yield", 0.031, 0.217, 0.262, 0.527)
    sink = beat("Yield", 0.201, 0.736)
    bow = beat("Yield", 0.519, 0.97)
    shift = pt(
        0.037 * stride
        - 0.012 * listen
        + 0.041 * dip
        + 0.056 * lift
        - 0.047 * plant
        + 0.011 * drive
        - 0.026 * follow
        + 0.04 * pull
        - 0.076 * hurt
        + 0.041 * guard
        + 0.015 * roll
        - 0.059 * stagger
        + 0.038 * sink,
        0.012 * stepdown
        - 0.034 * dip
        - 0.065 * lift
        + 0.091 * plant
        + 0.222 * drive
        + 0.058 * follow
        - 0.035 * pull
        - 0.079 * hurt
        - 0.016 * present
        + 0.044 * nod
        - 0.084 * sink,
        0.006 * breath
        - 0.032 * stepdown
        - 0.011 * check
        - 0.074 * dip
        + 0.016 * lift
        - 0.043 * plant
        - 0.071 * drive
        - 0.081 * follow
        - 0.024 * pull
        - 0.056 * catch
        - 0.019 * present
        - 0.043 * nod
        - 0.087 * stagger
        - 0.222 * sink
        - 0.057 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.074 * stride
        + 0.249 * listen
        - 0.071 * check
        + 0.113 * dip
        + 0.553 * lift
        + 0.064 * drive
        - 0.198 * follow
        - 0.112 * pull
        - 0.313 * hurt
        + 0.198 * guard
        + 0.193 * roll
        + 0.144 * ease
        - 0.162 * stagger
        + 0.136 * sink
    )
    pitch = (
        0.018 * breath
        + 0.041 * stepdown
        - 0.064 * listen
        + 0.08 * check
        + 0.144 * dip
        - 0.108 * lift
        + 0.281 * drive
        + 0.158 * follow
        + 0.041 * pull
        - 0.242 * hurt
        + 0.177 * catch
        - 0.19 * present
        + 0.291 * nod
        - 0.078 * stagger
        + 0.166 * sink
        + 0.168 * bow
    )
    tilt = (
        0.053 * stride
        - 0.071 * listen
        + 0.097 * dip
        + 0.113 * lift
        - 0.102 * drive
        - 0.168 * follow
        + 0.067 * pull
        - 0.238 * hurt
        + 0.144 * guard
        + 0.044 * roll
        + 0.16 * stagger
        - 0.105 * sink
    )
    key("Spine", Q(Z, yaw) @ Q(X, pitch) @ Q(Y, tilt))
    key(
        "Head",
        Q(
            Z,
            -yaw * 0.783
            + 0.174 * listen
            + 0.079 * check
            - 0.128 * lift
            + 0.061 * pull
            - 0.163 * present
            + 0.092 * ease
            - 0.138 * bow,
        )
        @ Q(
            X,
            -0.743 * pitch
            + 0.019 * breath
            - 0.075 * listen
            + 0.234 * check
            + 0.176 * dip
            - 0.056 * drive
            + 0.129 * follow
            + 0.143 * catch
            - 0.167 * present
            + 0.282 * nod
            + 0.226 * bow,
        )
        @ Q(
            Y,
            -tilt * 0.631 - 0.071 * check + 0.058 * lift + 0.089 * catch + 0.094 * roll,
        ),
    )
    sway = (
        0.045 * breath
        + 0.059 * stride
        - 0.058 * check
        + 0.181 * dip
        - 0.226 * lift
        + 0.212 * drive
        - 0.311 * follow
        + 0.193 * pull
        + 0.231 * hurt
        - 0.205 * catch
        + 0.159 * guard
        + 0.138 * present
        - 0.235 * nod
        + 0.192 * stagger
        - 0.237 * sink
    )
    for j in range(9):
        a = tau * j / 9
        key(
            "Rear drape." + str(j),
            Q(
                X,
                0.124 * stride * sin(a)
                + 0.33 * sway
                - 0.101 * plant
                - 0.202 * drive
                - 0.172 * follow
                + 0.09 * lift
                - 0.09 * catch
                - 0.273 * sink
                + 0.189 * cos(a) * sink,
            )
            @ Q(
                Y,
                -0.041 * stride
                - sin(a)
                * (
                    0.073 * stepdown
                    + 0.079 * dip
                    + 0.064 * plant
                    + 0.122 * drive
                    + 0.047 * guard
                    + 0.14 * sink
                ),
            ),
        )
    for s in (-1, 1):
        key(
            "Apron." + str(s),
            Q(
                X,
                s * (-0.14 * stepdown - 0.169 * plant - 0.125 * drive - 0.223 * sink)
                + 0.231 * sway
                - 0.109 * drive
                - 0.289 * sink,
            )
            @ Q(
                Y,
                -0.095 * stride
                + 0.076 * dip
                + 0.083 * follow
                - 0.055 * roll
                - 0.061 * stagger,
            ),
        )
    key(
        "Shears",
        Q(X, sway - 0.122 * plant - 0.179 * sink)
        @ Q(Y, 0.147 * stepdown + 0.148 * drive + 0.122 * catch + 0.219 * sink),
    )
    key(
        "Wallet",
        Q(X, 0.416 * sway + 0.14 * plant + 0.211 * sink)
        @ Q(Y, -0.091 * stride - 0.057 * lift - 0.072 * guard),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(-0.024 * plant, 0.382 * plant, 0.069 * step) if s == "-1" else V())
            - shift
        )
        # Keep both links at their cut length as the dryer kneels.
        axis = (dest - a).normalized()
        pole = toward + X * int(s) * (0.124 + 0.31 * sink)
        plane = (pole - axis * axis.dot(pole)).normalized()
        half = (dest - a).length * 0.5
        knee = (dest + a) * 0.5 + plane * sqrt(
            max(0.000069, (k - a).length_squared - half**2)
        )
        upper = (k - a).rotation_difference(knee - a)
        lower = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, upper)
        key(
            "Shin." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (knee - a) - (k - a),
        )
        key("Foot." + s, lower.inverted(), lower.inverted() @ (dest - knee) - (h - k))
    # Both independent hands and the press share a single rigid pose
    # in chest space. Keep the furthest grip inside its reach sphere.
    swing = (
        Q(
            Z,
            -0.066 * stride
            + 0.158 * listen
            - 0.135 * check
            + 0.124 * lift
            - 0.073 * drive
            - 0.016 * follow
            + 0.114 * hurt
            - 0.144 * guard
            + 0.159 * roll
            + 0.091 * stagger
            - 0.117 * sink,
        )
        @ Q(
            X,
            0.019 * breath
            - 0.064 * stepdown
            + 0.127 * check
            - 0.162 * dip
            + 0.125 * lift
            - 0.179 * drive
            - 0.041 * follow
            + 0.214 * hurt
            - 0.233 * catch
            + 0.149 * present
            - 0.14 * nod
            - 0.114 * sink
            - 0.016 * bow,
        )
        @ Q(
            Y,
            0.054 * stride
            + 0.08 * listen
            + 0.061 * dip
            - 0.423 * lift
            + 0.104 * drive
            + 0.017 * follow
            + 0.323 * hurt
            + 0.195 * roll
            - 0.198 * stagger
            + 0.085 * sink,
        )
    )
    offset = pt(
        -0.021 * stride
        + 0.067 * listen
        - 0.047 * check
        + 0.163 * lift
        + 0.028 * drive
        - 0.028 * follow
        - 0.069 * pull
        - 0.081 * hurt
        + 0.078 * guard
        + 0.053 * roll
        - 0.059 * stagger
        - 0.031 * sink,
        0.006 * breath
        - 0.021 * stepdown
        + 0.044 * check
        - 0.06 * dip
        + 0.019 * lift
        + 0.297 * drive
        + 0.069 * follow
        - 0.066 * pull
        - 0.062 * hurt
        + 0.037 * catch
        - 0.054 * guard
        + 0.13 * present
        - 0.021 * nod
        + 0.057 * stagger
        + 0.116 * sink
        + 0.057 * bow,
        0.013 * breath
        - 0.028 * stepdown
        + 0.026 * listen
        + 0.093 * check
        - 0.061 * dip
        + 0.316 * lift
        + 0.223 * drive
        + 0.072 * follow
        + 0.069 * pull
        + 0.158 * hurt
        - 0.04 * catch
        + 0.071 * guard
        + 0.229 * present
        + 0.061 * roll
        - 0.027 * nod
        - 0.027 * ease
        + 0.093 * stagger
        + 0.081 * sink
        + 0.051 * bow,
    )
    # Preserve the height and lateral arc. Project only in depth,
    # so that a bent wrist cannot pull the whole press into his chest.
    for a, e, w, h in arms.values():
        reach = (w - e).length + (e - a).length - 0.001
        q = press + swing @ (w - press) - a
        proposed = q + offset
        allowed = sqrt(max(0, reach**2 - proposed.x**2 - proposed.z**2))
        offset.y = max(offset.y, -allowed - q.y)
    key("Implement", swing, offset)
    key(
        "Bow",
        Q(
            X,
            -0.253 * stepdown
            - 0.082 * breath
            - 0.09 * check
            - 0.286 * lift
            - 0.134 * drive
            - 0.317 * follow
            - 0.071 * pull
            - 0.416 * hurt
            - 0.163 * guard
            - 0.119 * roll
            - 0.234 * nod
            - 0.397 * stagger
            - 0.201 * bow,
        )
        @ Q(
            Y,
            -0.133 * stride
            + 0.245 * lift
            - 0.329 * follow
            + 0.161 * pull
            + 0.244 * guard
            - 0.146 * present
            + 0.224 * sink,
        ),
    )
    for s, (a, e, w, h) in arms.items():
        sign = int(s)
        target = press + offset + swing @ (w - press)
        assert (target - a).length < (w - e).length + (e - a).length - 0.0005, (
            name,
            t,
            s,
        )
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        guide = pt(sign * (0.224 + 0.163 * lift + 0.117 * drive), -0.064, -0.222)
        normal = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + normal * sqrt(max(0.00009, (e - a).length_squared - length**2))
        )
        upper = (e - a).rotation_difference(joint - a)
        lower = (w - e).rotation_difference(target - joint)
        key("Arm." + s, upper)
        key(
            "Forearm." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (joint - a) - (e - a),
        )
        key(
            "Hand." + s,
            lower.inverted() @ swing,
            lower.inverted() @ (target - joint) - (w - e),
        )
        curl = (
            0.017 * breath
            + 0.013 * stride
            + 0.051 * check
            + 0.093 * dip
            + 0.063 * lift
            + 0.082 * drive
            + 0.067 * follow
            + 0.093 * catch
            - 0.073 * present
            + 0.084 * stagger
            - 0.12 * bow
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(X, curl * (0.551 + j * 0.125)))
        key("Thumb." + s, Q(Y, sign * 0.601 * curl))


bake(rig, (106, 34, 62, 20, 82, 66), pose)
