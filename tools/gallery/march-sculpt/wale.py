"""Jori Wale, river comb maker. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/jori_wale"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Jori Wale" and len(body.data.vertices) == 12858
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0.038, 0.005, 1.012))
face = V((-0.034, -0.015, 1.765))
grip = V((0.368, -0.271, 1.529))
rag = V((-0.113, -0.171, 1.136))
body.data.clear_geometry()
body.data.materials.clear()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, start, end, parent):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = start
    bone.tail = end
    bone.parent = bones[parent] if parent else None


joint("Root", hip - Z * 0.181, hip, None)
joint("Spine", hip, V((0, 0.006, 1.501)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.159, side * 0.087, 0.125))
    start = hip + X * 0.093 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.117
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}


for side in (-1, 1):
    s = "." + str(side)
    a = V((-0.017 + 0.202 * side, 0.014 + 0.026 * side, 1.491 - 0.025 * side))
    if side < 0:
        e = V((-0.393, -0.065, 1.223))
        w = V((-0.228, -0.123, 1.06))
        c = V((-0.141, -0.17, 1.064))
    else:
        e = V((0.347, -0.049, 1.207))
        w = V((0.331, -0.267, 1.419))
        c = grip
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    joint(
        "Apron" + s, hip + X * 0.122 * side, hip + X * 0.166 * side - Z * 0.38, "Root"
    )
    ear = face + X * 0.081 * side + Y * 0.009 * side - Z * 0.046
    joint("Hoop" + s, ear, ear - Z * 0.048, "Head")
joint("Implement", grip, grip + Z * 0.127, "Hand.1")
joint("Rag", rag, rag - Z * 0.321, "Root")
for i in range(6):
    joint("Comb." + str(i), grip, grip + Z * 0.221, "Implement")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(804)
front = paint("Dunmire", folder / "march-concepts/jori_wale.webp")
back = paint("Mist", folder / "march-back-paintings/jori_wale-rear.webp")
# Rough flax and sun-worn skin retain the painted value range under
# the courtyard key. Avoid a second, glossy highlight on the nose.
for paintmat in (front, back):
    shader = paintmat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.899
    shader.inputs["Specular IOR Level"].default_value = 0.194
night = material("Dark umber", (0.041, 0.019, 0.012))
iron = material("Iron", (0.065, 0.043, 0.031))
iron.metallic = 0.64
brass = material("Hook", (0.384, 0.214, 0.091))
brass.metallic = 0.47
hemp = material("Thread", (0.211, 0.133, 0.076))
knot = material("Calfskin", (0.089, 0.042, 0.026))
wood = material("Oak", (0.226, 0.108, 0.047))
pale = material("Worn edge", (0.323, 0.188, 0.091))
flesh = material("Windburn", (0.196, 0.094, 0.059))
pink = material("Nails", (0.269, 0.157, 0.122))


def sphere(p, r, mat, n=14):
    return b.grid(
        "Form",
        lambda u, v: p
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                r[2] * cos(pi * v),
            )
        ),
        n,
        n // 2,
        mat,
    )


def tube(fn, r, mat, n=22):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, mat, n)


def loop(p, x, z, r, mat, n=28):
    tube(lambda u: p + x * cos(u * tau) + z * sin(u * tau), r, mat, n)


def cloth(fn, n, m, mat, texture):
    obj = b.grid("Woven panel", fn, n, m, mat)
    uv(obj, lambda i: texture((i % (n + 1)) / n, (i // (n + 1)) / m))
    return obj


def bind(v, weights):
    for i in [g.group for g in v.groups]:
        body.vertex_groups[i].remove([v.index])
    # Normalize after pruning the negligible overlap at the hips.
    ranked = sorted(weights.items(), key=lambda pair: -pair[1])[:4]
    total = sum(w for name, w in ranked)
    for name, w in ranked:
        if w > 0:
            group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            group.add([v.index], w / total, "REPLACE")


# Correct the artist's lifted chin and three-quarter view in landmark
# space first. Preserve the natural eye cant and irregular cheek shapes.
lm = json.loads((source / "face-landmarks.json").read_text())[:468]
ps = [V((u, 0.9 * d, -v)) for u, v, d in lm]
mid = (ps[33] + ps[263]) * 0.5
xaxis = (ps[263] - ps[33]).normalized()
out = (ps[152] - ps[10]).cross(xaxis).normalized()
vertical = out.cross(xaxis)
fitted = []
for v in ps:
    d = (v - mid) * 2.196
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.968
    z *= 1.092
    y -= 0.003 * ease((y - 0.023) / 0.023)
    fitted.append([0.5 + x, 0.5 - z, -y / 0.83])
# Extend the visible cheek onto the far side. Reconstruct landmark
# pairs by walking the symmetric triangles from the eye corners.
from collections import defaultdict

edges = defaultdict(set)
template = bpy.data.objects.get("Measured portrait facial musculature")
if not template:
    with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (_, dst):
        dst.objects = ["Measured portrait facial musculature"]
    template = dst.objects[0]
for f in template.data.polygons:
    if max(f.vertices) >= 468:
        continue
    x, y, z = f.vertices
    for a, b0, c in [(x, y, z), (y, z, x), (z, x, y)]:
        edges[a, b0].add(c)
        edges[b0, a].add(c)
bpy.data.objects.remove(template, do_unlink=True)
mirror = {
    i: i
    for i in [
        10,
        151,
        9,
        8,
        168,
        6,
        197,
        195,
        5,
        4,
        1,
        19,
        94,
        2,
        164,
        0,
        13,
        14,
        17,
        152,
        199,
        200,
        11,
        12,
        15,
        16,
        18,
        175,
    ]
}
for a, c in [
    (33, 263),
    (133, 362),
    (159, 386),
    (145, 374),
    (61, 291),
    (234, 454),
    (127, 356),
    (109, 338),
]:
    mirror[a] = c
    mirror[c] = a
while len(mirror) < 468:
    n = len(mirror)
    for (a, b0), cs in list(edges.items()):
        if a not in mirror or b0 not in mirror:
            continue
        ds = edges[mirror[a], mirror[b0]]
        l = cs - mirror.keys()
        r = ds - mirror.keys()
        if len(l) == len(r) == 1 and l != r:
            i, j = l.pop(), r.pop()
            mirror[i] = j
            mirror[j] = i
    assert n < len(mirror)
for i, j in mirror.items():
    if i == j:
        fitted[i][0] = 0.5
    elif fitted[i][0] < fitted[j][0]:
        x = (1 - fitted[i][0] + fitted[j][0]) * 0.5
        fitted[i][0] = 1 - x
        fitted[j][0] = x
        for k in (1, 2):
            avg = (fitted[i][k] + fitted[j][k]) / 2
            for m in (i, j):
                fitted[m][k] = 0.88 * avg + 0.12 * fitted[m][k]


# Tip the gaze under the lifted brows. Project both irises onto the
# almond-shaped surface so neither crosses a lid from below.
def windward(mesh, gaze, opening):
    charcoal = bpy.data.materials["Lash charcoal"]
    charcoal.roughness = 0.844
    charcoal.diffuse_color = (0.006, 0.0024, 0.0015, 1)
    glint = bpy.data.materials["Catchlight"]
    shadow = material("Crease at brow", (0.046, 0.019, 0.012))
    for side, (i, j) in ((-1, (33, 133)), (1, (362, 263))):
        left = mesh.vertices[i].co - V((0, 0.00329, 0))
        right = mesh.vertices[j].co - V((0, 0.00329, 0))
        width = (right - left).length
        axis = (right - left).normalized()
        normal = axis.cross(Z).normalized()
        rise = normal.cross(axis)

        def cornea(t, y):
            span = sin(pi * t)
            return (
                left.lerp(right, t)
                + normal * (0.00045 + 0.0043 * span * (1 - 0.31 * y * y))
                + rise
                * ((0.0006 + 0.00038 * side * (t - 0.5)) * span + opening * y * span)
            )

        b.grid(
            "Globe",
            lambda u, v: cornea(u, 2 * v - 1),
            37,
            15,
            bpy.data.materials["Warm sclera"],
        )
        for radius, depth, mat in (
            (0.0062, 0.00014, charcoal),
            (0.00548, 0.00026, bpy.data.materials["Hazel"]),
            (0.0032, 0.00041, charcoal),
            (0.00071, 0.00053, glint),
        ):

            def iris(t, v):
                r = radius * v
                u = (
                    gaze
                    + (
                        0.00095 * -side
                        + r * cos(t * tau)
                        - (0.00145 if mat == glint else 0)
                    )
                    / width
                )
                y = r * sin(t * tau) + (0.00105 if mat == glint else -0.00072)
                return (
                    cornea(u, max(-1, min(1, y / (opening * sin(pi * u)))))
                    + normal * depth
                )

            b.grid(mat.name, iris, 37, 11, mat)
        for sign in (-1, 1):

            def lid(t, v):
                span = sin(pi * t)
                return (
                    cornea(t, sign)
                    + rise * sign * v * (0.0005 + 0.00345 * span)
                    + normal * (0.00062 + 0.00083 * sin(v * pi) - 0.0045 * v * v) * span
                )

            b.grid(
                "Fold",
                lambda t, v: lid(t, v if sign > 0 else 1 - v),
                37,
                7,
                bpy.data.materials["Lid rose"],
            )
        b.tube(
            "Lash line",
            lambda u: cornea(u, 1) + normal * 0.00095,
            lambda u: 0.00016 + 0.00075 * sin(pi * u),
            charcoal,
        )
        b.tube(
            "Ciliary crease",
            lambda u: cornea(u, 1) + rise * 0.0031 * sin(pi * u) - normal * 0.00073,
            lambda u: 0.00032 * sin(pi * u),
            shadow,
        )


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "joriwale.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "jori_wale",
        rig,
        b,
        front,
        face,
        0.137,
        -0.123,
        1,
        False,
        0.522,
        0.00334,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.155, 0.102, 0.077), 0.84),
    ("Hazel", (0.022, 0.010, 0.005), 0.74),
    ("Lid rose", (0.129, 0.056, 0.039), 0.85),
    ("Shadowed sienna", (0.148, 0.082, 0.064), 0.879),
]:
    mat = bpy.data.materials[name]
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = rough
portrait_mesh = bpy.data.objects["Measured portrait"].data
for l in portrait_mesh.loops:
    u, v, d = lm[
        mirror[l.vertex_index] if fitted[l.vertex_index][0] > 0.5 else l.vertex_index
    ]
    portrait_mesh.uv_layers.active.data[l.index].uv = (u, 1 - v)
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def uvpx(x, y):
    return x / 520, 1 - y / 520


# Use the entire measured perimeter for the shaven head. One continuous
# crown blends from his receding temples to the shaved nape. No hair cap.
jaw = [
    127,
    234,
    93,
    132,
    58,
    172,
    136,
    150,
    149,
    176,
    148,
    152,
    377,
    400,
    378,
    379,
    365,
    397,
    288,
    361,
    323,
    454,
    356,
]
bpy.data.objects.remove(bpy.data.objects["Mandible return"], do_unlink=True)
perimeter = rim[:-1] + list(reversed(jaw))
nape = loc(0, -0.114, 0.012)


def skull(t, v):
    j = round(36 * t)
    p = points[perimeter[j]]
    if j <= 14:
        a = (j / 14 - 0.5) * pi
        edge = loc(0.082 * sin(a), -0.021, 0.036 + 0.092 * cos(a))
    else:
        a = (j - 14) * pi / 22
        edge = loc(0.074 * cos(a), -0.021, 0.036 - 0.129 * sin(a) ** 0.614)
    if v < 0.46:
        u = v / 0.46
        return p.lerp(edge, u) + (
            0.014 * up * max(0, 1 - abs(7 - j) / 8)
            + right * 0.006 * sin((j - 7) * tau / 36)
        ) * sin(pi * u)
    a = (v - 0.46) * pi / 0.54 / 2
    return (
        loc(0, -0.021, 0.012)
        + (edge - loc(0, -0.021, 0.012)) * cos(a)
        - forward * 0.093 * sin(a)
    )


# Fair the loft in both directions, keeping the measured facial ring fixed.
loft = [[skull(i / 36, j / 26) for i in range(36)] for j in range(27)]
for _ in range(12):
    loft = (
        [loft[0]]
        + [
            [
                loft[j][i] * 0.5
                + 0.125
                * (
                    loft[j - 1][i]
                    + loft[j + 1][i]
                    + loft[j][i - 1]
                    + loft[j][(i + 1) % 36]
                )
                for i in range(36)
            ]
            for j in range(1, 26)
        ]
        + [loft[-1]]
    )


def shaven(t, v):
    j = 36 * t
    i = int(j)
    r = loft[round(v * 26)]
    return r[i % 36].lerp(r[(i + 1) % 36], j - i)


def crown_uv(t, v):
    p = shaven(t, v) - face
    return uvpx(
        274 - 166 * p.dot(right) + 2.4 * sin(v * 5 + t * 4),
        33 - 143 * p.z + 5 * cos(8 * v),
    )


cloth(shaven, 72, 26, back, crown_uv)
for i in range(84):
    u = rng.uniform(0.018, 0.37)
    t = rng.uniform(0.164, 0.331)
    tube(
        lambda v: shaven(u, 0.231).lerp(shaven(u + 0.001, 0.308), v),
        lambda v: 0.00055 * sin(v * pi),
        knot,
        4,
    )
curls = [material("Black brow", (0.033, 0.016, 0.011))]
rose = material("Cracked lip", (0.181, 0.079, 0.057))
for side in (-1, 1):
    p = loc(0.074 * side, 0.001, -0.023)
    sphere(p, (0.014, 0.023, 0.032), flesh, 17)
    loop(p + right * side * 0.008, forward * 0.016, up * 0.025, 0.0035, rose, 18)
    tube(
        lambda t: p
        + right * 0.012 * side
        + forward * (0.005 + 0.007 * sin(pi * t))
        + up * (0.025 * t - 0.012),
        0.0026,
        skin,
        10,
    )
    row = [
        points[idx]
        for idx in ([70, 63, 105, 66, 107] if side < 0 else [300, 293, 334, 296, 336])
    ]

    def brow(t):
        idx = min(3, max(0, int(t * 4)))
        return (
            row[idx].lerp(row[idx + 1], 4 * t - idx)
            + forward * 0.0033
            - up * (0.007 - 0.002 * side - 0.004 * sin(t * pi))
        )

    tube(brow, lambda t: 0.0005 + 0.0034 * sin(2.92 * t), curls[0], 22)

    b.bone = "Hoop." + str(side)
    pivot = face + X * 0.081 * side + Y * 0.009 * side - Z * 0.046
    sphere(pivot, (0.006, 0.006, 0.007), brass, 11)
    loop(pivot - 0.021 * Z, 0.011 * X + 0.006 * Y, 0.02 * Z, 0.0032, iron)
    b.bone = "Head"
for ids, mat in [
    ([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291], skin),
    ([61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291], rose),
]:

    def lip(t):
        i = min(9, max(0, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    tube(lip, lambda t: 0.0015 * sin(t * pi), mat, 28)

b.bone = "Spine"


def neck(t, v):
    a = t * tau
    r = (
        0.054
        + 0.014 * (2 * v - 1) ** 2
        + 0.043 * (1 - v) ** 5
        + 0.005 * exp(-(((abs(sin(a)) - 0.248 - 0.411 * v) / 0.176) ** 2))
    )
    return V(
        (-0.016 - 0.018 * v + r * sin(a), -0.012 * v - r * cos(a), 1.451 + 0.289 * v)
    )


cloth(neck, 51, 24, front, lambda t, v: uvpx(255 + 6 * sin(t * tau), 74 - 17 * v))
for side in (-1, 1):
    suffix = "." + str(side)
    base = legs[suffix][2] - Z * 0.125
    b.bone = "Foot" + suffix

    def boot(t, v):
        z, w, l, off = [
            (0.0, 0.068, 0.143, -0.067),
            (0.025, 0.072, 0.149, -0.067),
            (0.061, 0.074, 0.151, -0.067),
            (0.089, 0.07, 0.133, -0.052),
            (0.124, 0.059, 0.089, -0.021),
            (0.158, 0.057, 0.07, 0),
            (0.208, 0.061, 0.069, 0),
        ][round(v * 6)]
        return base + V(
            (
                w * sin(t * tau) + 0.11 * side * (l * cos(t * tau) - off),
                off - l * cos(t * tau),
                z,
            )
        )

    cloth(
        boot,
        37,
        6,
        front,
        lambda t, v: uvpx(
            (212 if side < 0 else 282) + 12 * sin(t * tau),
            (501 if side < 0 else 466) - 41 * v,
        ),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix
    start, knee, ankle = legs[suffix]

    def calf(t, v):
        a = t * tau
        p = ankle.lerp(knee, -0.053 + 1.126 * v)
        r = 0.051 + 0.014 * v + 0.004 * cos(a * 6 + v * 4)
        return p + V((r * sin(a), -r * cos(a), 0))

    cloth(
        calf,
        37,
        21,
        back,
        lambda t, v: uvpx((324 if side < 0 else 221) + 11 * sin(t * tau), 469 - 45 * v),
    )
    for i in range(2):
        tube(
            lambda t: calf(t * 2, 0.069 + 0.223 * t + 0.047 * cos(t * tau) + i * 0.071),
            0.005,
            knot if i else hemp,
            52,
        )

    for j in range(6):
        tube(
            lambda t: calf(t, 0.161 + j * 0.032 + 0.024 * cos(t * tau + j)),
            0.009,
            hemp if side < 0 else knot,
            32,
        )

    def trousers(t, v):
        a = t * tau
        r = (
            0.082
            + 0.018 * sin(v * pi)
            + 0.015 * sin(6 * a + v * 5)
            + 0.011 * cos(v * 42 + 2 * sin(a * 5)) * (1 - v)
        )
        p = ankle.lerp(knee, 0.351 + 0.768 * v)
        return p + V((r * sin(a), -r * cos(a), 0.018 * sin(5 * a + v * 3)))

    cloth(
        trousers,
        39,
        28,
        front,
        lambda t, v: uvpx((212 if side < 0 else 291) + 12 * sin(t * tau), 398 - 53 * v),
    )
    b.grid("Cuff", lambda t, v: trousers(t, 0).lerp(calf(t, 0.403), v), 39, 4, night)
    tube(lambda t: trousers(t, 0.028), 0.009, knot, 41)
    b.bone = "Thigh" + suffix

    def thigh(t, v):
        a = t * tau
        p = knee.lerp(start, -0.081 + 1.214 * v)
        r = (
            0.084
            + 0.017 * v
            + 0.007 * sin(7 * a + 3 * v)
            + 0.011 * sin(31 * v + 3 * cos(a)) * (1 - v)
            + 0.013 * sin(v * pi)
        )
        return p + V((r * sin(a), -r * cos(a), 0.012 * sin(4 * a + v * 7)))

    cloth(
        thigh,
        41,
        33,
        back,
        lambda t, v: uvpx(
            (318 - 13 * v if side < 0 else 234 + 4 * v) + 16 * sin(t * tau),
            361 - 88 * v,
        ),
    )
    b.bone = "Apron" + suffix

    def apron(t, v):
        a = (t - 0.115) * 2.713
        width = 0.174 + 0.079 * v + 0.013 * sin(7 * a + v * 3)
        return hip + V(
            (
                side * width * sin(a),
                -width * cos(a),
                0.125
                - (0.519 + 0.097 * side) * v
                + 0.038 * v * cos(4 * a)
                + 0.014 * sin(3 * a - v),
            )
        )

    cloth(
        apron, 46, 24, front, lambda t, v: uvpx(295 + 16 * sin(t * tau), 249 + 78 * v)
    )
    for k in (0, 0.965, 1):
        tube(lambda t: apron(t, k), 0.004, knot, 45)
    for k in (0.23, 0.53):
        tube(lambda t: apron(k, 0.151 + 0.345 * t), 0.009, knot, 18)
        sphere(apron(k, 0.149), (0.013, 0.013, 0.013), brass, 10)
    tube(
        lambda t: apron(0.23 + 0.301 * t, 0.462 + 0.045 * sin(t * pi)), 0.006, wood, 18
    )
b.bone = "Root"


def band(t, v):
    a = t * tau
    return hip + V(
        (0.189 * sin(a), -0.184 * cos(a), -0.053 + 0.139 * v + 0.026 * sin(a * 2))
    )


cloth(band, 48, 9, back, lambda t, v: uvpx(278 + 29 * sin(t * tau), 214 - 18 * v))
for v in (0, 0.58, 0.941):
    tube(lambda t: band(t, v), 0.007, knot, 47)
sphere(hip + Z * 0.024, (0.175, 0.163, 0.119), knot, 26)
b.bone = "Rag"


def towel(t, v):
    return rag + V(
        (
            0.108 * (t - 0.5) + 0.02 * sin(17 * t + 3 * v) + 0.025 * v,
            -0.042 - 0.057 * v + 0.018 * sin(18 * t + v * 7),
            -0.414 * v - 0.039 * t + 0.021 * sin(t * 7 + v),
        )
    )


cloth(towel, 37, 27, front, lambda t, v: uvpx(255 + 6 * sin(t * tau), 231 + 53 * v))
# Double-breasted bone buttons follow the cutaway front. Each lapel
# returns into the open V of the silk tie. The back has its own painting.
b.bone = "Spine"
ivory = material("Bone", (0.644, 0.467, 0.305))
edge = material("Ivory edge", (0.431, 0.308, 0.197))


def vest(t, v):
    a = t * tau
    z, w, d = [
        (1.104, 0.174, 0.139),
        (1.162, 0.165, 0.132),
        (1.201, 0.148, 0.124),
        (1.269, 0.15, 0.135),
        (1.326, 0.169, 0.143),
        (1.394, 0.192, 0.166),
        (1.476, 0.212, 0.15),
        (1.531, 0.211, 0.123),
        (1.57, 0.139, 0.084),
        (1.586, 0.075, 0.064),
    ][round(9 * v)]
    crease = 0.005 * sin(44 * v + 3 * cos(a * 4)) + 0.004 * cos(11 * a + 4 * v)
    hem = (
        0.082 * exp(-(((min(a % tau, tau - a % tau)) / 0.246) ** 2))
        - 0.031 * cos(4 * a)
    ) * (1 - v) ** 11
    return V(
        (
            0.034 - 0.057 * v + (w + crease) * sin(a),
            0.005 - (d + crease) * cos(a),
            z + hem,
        )
    )


for side in (-1, 1):
    cloth(
        lambda t, v: vest(0.25 + t * 0.5 if side < 0 else t * 0.5 - 0.25, v),
        41,
        9,
        back,
        lambda t, v: uvpx(273 + 28 * sin((t - 0.5) * pi), 181 - 106 * v),
    )

    def lapel(t, v):
        return vest(side * (0.014 + 0.058 * t + 0.057 * v), (5 + round(3 * v)) / 9) + V(
            (side * 0.008, -0.016, 0.015 * t)
        )

    cloth(lapel, 12, 3, back, lambda t, v: uvpx(279 + 12 * t, 131 - 29 * v))
    for i in range(3):
        tube(lambda t: lapel(1, i / 3).lerp(lapel(1, (i + 1) / 3), t), 0.003, edge, 7)
    for i in range(1, 6):
        p = vest(side * (0.033 + 0.004 * i), i / 9) - Y * 0.004
        sphere(p, (0.011, 0.007, 0.011), iron, 12)
        sphere(p - Y * 0.006, (0.006, 0.002, 0.006), brass, 9)
b.grid("Tail lining", lambda t, v: vest(t, 0).lerp(hip + Z * 0.035, v), 44, 4, knot)
tube(lambda t: vest(t, 0), 0.0037, hemp, 56)


def seam(t):
    idx = max(0, min(8, int(t * 9)))
    return vest(0.5, idx / 9).lerp(vest(0.5, (idx + 1) / 9), t * 9 - idx)


tube(seam, 0.0028, hemp, 41)
for i in range(3):
    for sign in (-1, 1):
        tube(
            lambda t: seam(0.071 + i * 0.054 + t * 0.053)
            + X * sign * (0.034 - 0.068 * t)
            + Y * 0.005,
            0.0047,
            knot,
            11,
        )
        sphere(
            seam(0.071 + i * 0.054) + X * 0.034 * sign, (0.006, 0.006, 0.006), brass, 10
        )


def necktie(t, v):
    return V(
        (
            -0.008 + (t - 0.5) * (0.014 + 0.142 * v),
            -0.178 + 0.076 * v + 0.008 * cos(t * 13),
            1.374 + 0.229 * v - 0.026 * t,
        )
    )


cloth(necktie, 18, 14, front, lambda t, v: uvpx(267 + 7 * t, 112 - 26 * v))
for j in range(3):
    tube(
        lambda t: V(
            (
                -0.027 + 0.078 * sin(t * tau),
                -0.01 - 0.086 * cos(t * tau),
                1.579 + 0.017 * j + 0.011 * sin(8 * t + j),
            )
        ),
        0.016,
        knot if j != 1 else night,
        34,
    )
sphere(V((-0.017, -0.109, 1.578)), (0.032, 0.031, 0.026), knot)
hands = json.loads((source / "hand-landmarks.json").read_text())
linen = material("Salt-stained roll", (0.207, 0.139, 0.093))
for side in (-1, 1):
    s = "." + str(side)
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder
        + V(
            (
                0.083 * sin(pi * v) * sin(t * tau),
                0.081 * sin(pi * v) * cos(t * tau),
                0.079 * cos(pi * v),
            )
        ),
        31,
        17,
        back,
        lambda t, v: (0.528 + 0.024 * sin(t * tau), 0.821 - 0.037 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.068
            - 0.003 * v
            + 0.018 * sin(v * pi)
            + 0.008 * sin(7 * angle + v * 5)
            + 0.008 * cos(29 * v + 2 * sin(angle * 3))
        )
        return shoulder.lerp(elbow, -0.063 + 0.997 * v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        puff,
        44,
        26,
        front,
        lambda t, v: uvpx(211 - 42 * v + 7 * sin(t * tau), 93 + 61 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        front,
        lambda t, v: uvpx(210 + 6 * sin(t * tau), 91 + 11 * v),
    )
    for v in (0.69, 0.8, 0.911, 0.987):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            ivory if v < 0.93 else linen,
            42,
        )
    b.grid("Fold lining", lambda t, v: puff(t, 1).lerp(elbow, v), 44, 6, skin)
    sphere(elbow, (0.045, 0.045, 0.046), flesh, 19)
    b.bone = "Forearm" + s
    axis = (wrist - elbow).normalized()
    cross = axis.cross(Z).normalized()
    lateral = cross.cross(axis)

    def arm(t, v):
        angle = t * tau
        radius = (
            0.041
            - 0.015 * v
            + 0.011 * sin(pi * v) ** 2
            + 0.004 * cos(4 * angle + v * 2)
        )
        return elbow.lerp(wrist, v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        arm,
        38,
        21,
        front,
        lambda t, v: uvpx(173 + 32 * v + 3 * sin(t * tau), 168 + 31 * v),
    )
    for i in range(5):
        tube(
            lambda t: arm(i * 0.153 + 0.04 * sin(5 * t + i), 0.126 + 0.832 * t),
            lambda t: 0.0015 * sin(t * pi),
            skin,
            13,
        )
    tube(lambda t: arm(t, 0.916), 0.0027, wood, 27)
    b.bone = "Hand" + s
    sphere(wrist, (0.033, 0.03, 0.032), flesh, 14)
    lm = hands[str(side)]
    if side < 0:
        palm = wrist + V((0.052, -0.023, 0.009))
        sphere(palm, (0.058, 0.028, 0.042), flesh, 18)
        joints = [
            wrist + V(((u - lm[0][0]) * 2.01, 2.111 * d, (lm[0][1] - v) * 2.064))
            for u, v, d in lm
        ]
        for i in range(5):
            row = joints[1 + 4 * i : 5 + 4 * i]
            for j, pt in enumerate(row):
                r = (0.013 - 0.001 * i) * (1 - 0.068 * j)
                sphere(pt, (r, r, r), flesh, 11)
                if j == 0:
                    tube(lambda t: pt.lerp(palm, t), r, flesh, 7)
                if j < 3:
                    tube(
                        lambda t: pt.lerp(row[j + 1], t),
                        lambda t: r * (1 - 0.05 * t),
                        flesh,
                        9,
                    )
                else:
                    sphere(pt - Y * 0.007, (0.008, 0.002, 0.004), pink, 9)
    else:
        palm = grip + V((0.011, 0.022, -0.042))
        sphere(palm, (0.044, 0.028, 0.061), flesh, 17)
        tube(lambda t: wrist.lerp(palm, t), 0.031, flesh, 14)
        for i in range(4):

            def finger(t):
                a = 4.201 * t - 0.989
                return grip + V(
                    (
                        0.034 * cos(a),
                        -0.034 * sin(a),
                        0.012 - 0.021 * i + 0.029 * t * (0.483 - 0.21 * i),
                    )
                )

            tube(finger, lambda t: 0.012 - 0.003 * t, flesh, 18)
            sphere(finger(1), (0.008, 0.009, 0.008), pink, 10)
        tube(
            lambda t: palm.lerp(grip, t)
            + V((-0.048 * sin(t * 3), -0.034 * t, 0.022 * t)),
            0.014,
            flesh,
            15,
        )
b.bone = "Implement"
tube(lambda t: grip + Y * (0.065 * t - 0.032), 0.014, brass, 11)
sphere(grip - Y * 0.032, (0.014, 0.01, 0.014), brass, 15)
# Six pierced combs fold separately about their common brass pin. The
# long pearl-white tines leave real spaces between them on silhouette.
for i in range(6):
    b.bone = "Comb." + str(i)
    turn = Q(Y, 0.356 * (i - 2.5))
    axis = turn @ Z
    across = turn @ X
    p = grip + Y * 0.009 * (i - 2.5)
    tube(lambda t: p + axis * (0.136 * t - 0.054), 0.009, edge, 9)
    for j in range(9):
        x = (j - 4) * 0.0066
        tube(
            lambda t: p + axis * (0.073 + 0.103 * t) + across * x * (0.48 + 0.52 * t),
            lambda t: 0.0014 + 0.0011 * t,
            ivory,
            11,
        )
    for side in (-1, 1):
        tube(
            lambda t: p
            + axis * (0.068 + 0.127 * t)
            + side * across * (0.016 + 0.018 * t),
            0.0031,
            ivory,
            14,
        )
        loop(
            p + axis * 0.197 + side * across * 0.016,
            across * 0.015,
            axis * 0.021,
            0.003,
            ivory,
            19,
        )
    for z in (0.169, 0.179, 0.197):
        tube(
            lambda t: p + axis * z + across * (0.061 * t - 0.0305),
            0.0034,
            edge if z == 0.179 else ivory,
            8,
        )
    tube(
        lambda t: p
        + axis * (0.202 + 0.018 * sin(t * pi))
        + across * (0.065 * t - 0.0325),
        0.0039,
        ivory,
        16,
    )
    sphere(p + axis * 0.196, (0.006, 0.006, 0.006), brass, 10)
finish(body, rig, None)
# Reweight creases to the knee bend. The belt and the upper vest flex
# with the waist while the strap drapes from the moving shoulder.
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        s = name[5:]
        start, knee, ankle = legs[s]
        low = ease((knee.z + 0.108 - z) / 0.163)
        high = ease((z - 0.821) / 0.162)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    if name == "Spine" and z < 1.168:
        bend = ease((z - 0.95) / 0.214)
        bind(v, {"Root": 1 - bend, "Spine": bend})
    if name == "Root" and z > 1.081:
        weight = ease((z - 1.066) / 0.258)
        bind(v, {"Root": 1 - weight, "Spine": weight})
counts = dict(Idle=96, Move=34, Attack=58, Hit=18, Victory=74, Yield=50)


def solve(a, k, h, d):
    upper = k - a
    lower = h - k
    unit = d.normalized()
    extension = unit * max(0, d.length - upper.length - lower.length + 0.0001)
    d = d - extension
    pole = (h - a).rotation_difference(unit) @ upper
    plane = (pole - unit * pole.dot(unit)).normalized()
    along = (upper.length_squared - lower.length_squared + d.length_squared) / (
        2 * d.length
    )
    p = unit * along + plane * sqrt(max(0, upper.length_squared - along * along))
    return upper.rotation_difference(p), lower.rotation_difference(d - p), extension


def pose(name, t, p, key, beat):
    walk = name == "Move"
    pace = sin(p) * walk
    breath = sin(p) * (name == "Idle")
    polish = beat("Idle", 0.068, 0.319, 0.428, 0.766)
    study = beat("Idle", 0.36, 0.667, 0.72, 0.972)
    fold = beat("Attack", 0.046, 0.27, 0.421, 0.534)
    draw = beat("Attack", 0.157, 0.369, 0.381, 0.512)
    snap = beat("Attack", 0.378, 32 / 58, 0.587, 0.741)
    sweep = beat("Attack", 0.559, 0.681, 0.729, 0.944)
    hit = beat("Hit", 0.016, 0.154, 0.213, 0.657)
    stagger = beat("Hit", 0.206, 0.402, 0.441, 0.961)
    show = beat("Victory", 0.061, 0.284, 0.376, 0.568)
    bow = beat("Victory", 0.336, 0.585, 0.663, 0.884)
    boast = beat("Victory", 0.628, 0.914)
    shut = beat("Yield", 0.033, 0.513)
    crouch = beat("Yield", 0.32, 0.919)
    shift = V(
        (
            0.042 * pace
            + 0.016 * breath
            + 0.055 * draw
            - 0.061 * snap
            - 0.032 * sweep
            + 0.041 * hit
            - 0.052 * bow
            + 0.042 * crouch,
            0.057 * draw
            - 0.206 * snap
            - 0.1 * sweep
            + 0.073 * hit
            - 0.057 * bow
            - 0.082 * crouch,
            0.008 * breath
            - 0.018 * pace**2
            - 0.032 * draw
            - 0.123 * snap
            - 0.058 * sweep
            - 0.067 * hit
            + 0.019 * show
            - 0.098 * bow
            + 0.023 * boast
            - 0.181 * crouch,
        )
    )
    twist = (
        0.116 * pace
        + 0.046 * breath
        + 0.14 * study
        + 0.347 * draw
        - 0.574 * snap
        - 0.623 * sweep
        + 0.249 * hit
        - 0.281 * stagger
        + 0.137 * show
        - 0.211 * bow
        + 0.179 * boast
        - 0.127 * crouch
    )
    lean = (
        0.027 * pace**2
        + 0.06 * polish
        - 0.04 * study
        - 0.114 * draw
        + 0.234 * snap
        + 0.091 * sweep
        - 0.242 * hit
        + 0.219 * stagger
        - 0.123 * show
        + 0.386 * bow
        - 0.088 * boast
        + 0.337 * crouch
    )
    spine = (
        Q(Z, twist)
        @ Q(X, lean)
        @ Q(
            Y,
            0.06 * pace
            - 0.075 * draw
            + 0.139 * snap
            - 0.1 * sweep
            + 0.172 * hit
            + 0.092 * bow
            - 0.096 * crouch,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.753 * twist
            + 0.364 * study
            - 0.139 * draw
            + 0.128 * snap
            - 0.155 * hit
            + 0.155 * show
            - 0.177 * boast
            + 0.104 * shut,
        )
        @ Q(
            X,
            0.028 * breath
            + 0.076 * polish
            + 0.219 * study
            - 0.064 * draw
            + 0.071 * snap
            - 0.082 * sweep
            - 0.111 * hit
            + 0.163 * stagger
            - 0.072 * show
            + 0.179 * bow
            - 0.063 * boast
            + 0.159 * crouch,
        )
        @ Q(Y, -0.127 * study + 0.134 * draw - 0.14 * show + 0.115 * bow),
    )
    key(
        "Rag",
        Q(
            X,
            -0.115 * pace
            - 0.039 * breath
            + 0.083 * draw
            - 0.395 * snap
            - 0.148 * sweep
            - 0.21 * hit
            - 0.331 * bow
            - 0.352 * crouch,
        )
        @ Q(
            Y, 0.136 * pace - 0.177 * draw + 0.241 * snap + 0.218 * sweep - 0.093 * bow
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        toe = beat("Attack", 0.236, 0.516, 0.674, 0.96) if side < 0 else 0
        foot = (
            ankle
            + Y * (0.157 * side * cos(p) * walk - 0.235 * toe)
            + Z * (0.078 * max(0, side * pace) ** 2 + 0.372 * toe * (1 - toe))
        )
        upper, lower, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Apron" + s,
            Q(
                X,
                -0.238 * toe
                - 0.103 * side * pace
                + 0.081 * draw
                - 0.163 * snap
                + 0.12 * sweep
                - 0.124 * hit
                - 0.136 * bow
                - 0.232 * crouch,
            )
            @ Q(
                Y,
                -side
                * (
                    0.041 * breath
                    + 0.114 * draw
                    + 0.169 * snap
                    + 0.079 * bow
                    + 0.273 * crouch
                ),
            ),
        )
        key(
            "Hoop" + s,
            Q(
                X,
                -0.06 * breath
                - 0.232 * pace
                - 0.269 * study
                + 0.216 * draw
                - 0.248 * snap
                + 0.228 * hit
                - 0.244 * bow
                - 0.349 * crouch,
            )
            @ Q(Y, -0.161 * pace + 0.231 * draw - 0.162 * sweep + 0.178 * boast),
        )
        a, e, w, c = arms[side]
        shoulder = hip + shift + spine @ (a - hip)
        if side < 0:
            delta = (
                w
                + shift
                - shoulder
                + V(
                    (
                        -0.023 * pace
                        - 0.106 * draw
                        - 0.147 * snap
                        - 0.016 * hit
                        - 0.071 * bow,
                        0.049 * pace
                        + 0.131 * snap
                        + 0.096 * sweep
                        - 0.046 * hit
                        - 0.088 * bow
                        - 0.141 * crouch,
                        0.126 * draw
                        + 0.271 * snap
                        + 0.162 * sweep
                        + 0.071 * hit
                        + 0.124 * bow
                        + 0.028 * crouch,
                    )
                )
            )
            turn = Q(
                Z,
                0.219 * pace
                + 0.083 * draw
                + 0.633 * snap
                + 0.316 * sweep
                - 0.136 * bow
                - 0.41 * crouch,
            ) @ Q(
                Y,
                0.083 * breath
                + 0.613 * snap
                - 0.166 * hit
                + 0.258 * bow
                + 0.686 * crouch,
            )
        else:
            # Fold the sample fan to an ivory sliver, then unfurl the
            # teeth as the wrist rolls flat across the line of sight.
            delta = (
                w
                - a
                + V(
                    (
                        0.041 * pace
                        - 0.136 * polish
                        - 0.084 * study
                        + 0.062 * draw
                        + 0.09 * hit
                        + 0.111 * show
                        - 0.104 * bow
                        - 0.13 * shut,
                        0.078 * pace
                        - 0.069 * polish
                        + 0.366 * draw
                        + 0.151 * hit
                        + 0.073 * show
                        - 0.093 * bow
                        + 0.071 * crouch,
                        0.034 * breath
                        - 0.105 * polish
                        + 0.102 * study
                        + 0.19 * draw
                        - 0.104 * hit
                        + 0.299 * show
                        + 0.103 * boast
                        - 0.306 * crouch,
                    )
                )
            )
            delta = delta.lerp(V((0.015, -1.012, 1.229)) - shoulder, snap)
            delta = delta.lerp(V((-0.31, -0.355, -0.128)), sweep)
            turn = (
                Q(
                    Z,
                    0.134 * pace
                    - 0.267 * study
                    + 0.611 * draw
                    - 0.157 * snap
                    - 0.701 * sweep
                    - 0.227 * hit
                    + 0.212 * show,
                )
                @ Q(
                    X,
                    0.131 * pace
                    + 0.099 * polish
                    - 0.152 * study
                    - 0.59 * draw
                    + 1.284 * snap
                    + 0.989 * sweep
                    + 0.361 * hit
                    - 0.317 * show
                    + 0.581 * bow
                    + 0.91 * crouch,
                )
                @ Q(
                    Y,
                    0.126 * breath
                    - 0.187 * polish
                    + 0.211 * draw
                    - 0.128 * snap
                    - 0.421 * sweep
                    + 0.146 * hit
                    + 0.34 * show
                    - 0.311 * boast
                    - 0.792 * shut,
                )
            )
        upper, lower_arm, ext = solve(a, e, w, delta)
        key("Arm" + s, spine.inverted() @ upper, spine.inverted() @ ext)
        key("Forearm" + s, upper.inverted() @ lower_arm)
        key("Hand" + s, lower_arm.inverted() @ turn)
    key("Implement")
    for i in range(6):
        opening = (
            0.133 * breath
            - 0.511 * polish
            - 0.952 * fold
            + 0.181 * snap
            - 0.243 * sweep
            - 0.352 * hit
            + 0.184 * show
            - 0.812 * bow
            + 0.102 * boast
            - 0.98 * shut
        )
        key("Comb." + str(i), Q(Y, 0.356 * (i - 2.5) * opening))


bake(rig, tuple(counts.values()), pose)
