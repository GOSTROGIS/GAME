"""Amos Bracken, dry-wall builder. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/amos_bracken"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Amos Bracken" and len(body.data.vertices) == 12598
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0, 0.933))
face = V((0.006, -0.047, 1.686))
grip = V((-0.042, -0.291, 1.246))
# The scan's legs end in open sheets. Keep the studio skin, pose tree
# and actor measurements, and rebuild the garment layers from the paintings.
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
joint("Spine", hip, V((0, 0, 1.507)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.155, -side * 0.066, 0.125))
    start = hip + X * 0.108 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.105
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}
for side in (-1, 1):
    s = "." + str(side)
    shoulder = V((0.197 * side, 0.009, 1.435))
    if side < 0:
        elbow = V((-0.307, -0.121, 1.145))
        wrist = grip + V((-0.081, 0.024, -0.028))
        contact = grip
    else:
        elbow = V((0.305, -0.065, 1.125))
        wrist = V((0.308, -0.167, 0.853))
        contact = wrist - Z * 0.079
    arms[side] = shoulder, elbow, wrist, contact
    joint("Arm" + s, shoulder, elbow, "Spine")
    joint("Forearm" + s, elbow, wrist, "Arm" + s)
    joint("Hand" + s, wrist, contact, "Forearm" + s)
blade = V((cos(0.341), 0, sin(0.341)))
ruler = Y.cross(blade)
origin = grip - ruler * 0.078
hinge = origin + blade * 0.177
joint("Implement", grip, origin, "Hand.-1")
joint("Square hinge", hinge, hinge + ruler * 0.227, "Implement")
joint("Plumb", V((0.133, -0.143, 1.084)), V((0.177, -0.169, 0.932)), "Root")
joint("Mason's belt", V((-0.168, 0.105, 1.044)), V((-0.184, 0.178, 0.762)), "Root")
for i in range(5):
    p = V(((i - 2) * 0.09, 0.139, 1.111))
    joint("Rear drape." + str(i), p, p - Z * 0.426, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(718)
front = paint("Layer of slate", folder / "march-concepts/amos_bracken.webp")
back = paint("The loose stone", folder / "march-back-paintings/amos_bracken-rear.webp")
night = material("Dark umber", (0.041, 0.019, 0.012))
iron = material("Iron", (0.065, 0.043, 0.031))
iron.metallic = 0.64
brass = material("Bright graduations", (0.384, 0.214, 0.091))
brass.metallic = 0.47
hemp = material("Thread", (0.211, 0.133, 0.076))
knot = material("Calfskin", (0.089, 0.042, 0.026))
wood = material("Oak", (0.226, 0.108, 0.047))
pale = material("Worn edge", (0.323, 0.188, 0.091))
flesh = material("Windburn", (0.301, 0.144, 0.09))
pink = material("Nails", (0.354, 0.218, 0.149))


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
    d = (v - mid) * 2.241
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x += -0.0058 * ease((0.044 - abs(x)) / 0.039) * (
        1 - ease((-z - 0.043) / 0.064)
    ) + 0.0067 * ease((abs(x) - 0.033) / 0.032)
    y -= 0.006 * ease((y - 0.023) / 0.023)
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
                fitted[m][k] = 0.58 * avg + 0.42 * fitted[m][k]
eye_sculpt = b.eyes


def windward(mesh, **options):
    corners = [33, 133, 362, 263]
    for i in corners:
        mesh.vertices[i].co.y -= 0.0045
    eye_sculpt(mesh, **options)
    for mat in bpy.data.materials:
        if mat.name.startswith("Warm sclera"):
            mat.diffuse_color = (0.25, 0.197, 0.151, 1)
        if mat.name.startswith("Lid rose"):
            mat.diffuse_color = (0.216, 0.103, 0.062, 1)
    for i in corners:
        mesh.vertices[i].co.y += 0.0045


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "amosbracken.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "amos_bracken",
        rig,
        b,
        front,
        face,
        0.128,
        -0.102,
        1,
        False,
        0.553,
        0.00313,
        landmarks=coords,
    )
portrait_mesh = bpy.data.objects["Measured portrait"].data
for l in portrait_mesh.loops:
    u, v, d = lm[
        mirror[l.vertex_index] if fitted[l.vertex_index][0] > 0.5 else l.vertex_index
    ]
    portrait_mesh.uv_layers.active.data[l.index].uv = (u, 1 - v)
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def crown(t, v):
    a = (t - 0.5) * pi
    return points[rim[round(t * 14)]].lerp(
        loc(0.076 * sin(a), -0.032, 0.032 + 0.071 * cos(a)), v
    ) + up * (0.006 * sin(pi * v))


cloth(
    crown,
    14,
    9,
    front,
    lambda t, v: (lm[rim[round(t * 14)]][0], 1 - lm[rim[round(t * 14)]][1] + 0.006 * v),
)
sphere(loc(0, -0.016, 0.004), (0.083, 0.091, 0.114), skin, 37)
hair = [
    material("Soot", rgb)
    for rgb in [
        (0.028, 0.014, 0.009),
        (0.043, 0.022, 0.015),
        (0.063, 0.032, 0.018),
        (0.102, 0.055, 0.031),
        (0.175, 0.089, 0.047),
    ]
]
grey = material("Iron grey", (0.146, 0.132, 0.122))
salt = material("Chalk ends", (0.245, 0.221, 0.199))
for side in (-1, 1):
    sphere(loc(side * 0.079, 0.002, -0.018), (0.015, 0.02, 0.031), flesh, 18)
    loop(loc(side * 0.089, 0.003, -0.015), forward * 0.016, up * 0.028, 0.004, skin, 20)
    tube(
        lambda t: loc(side * 0.094, 0.008 + 0.006 * sin(t * pi), -0.029 + 0.031 * t),
        0.0028,
        flesh,
        11,
    )
# A high widow's peak, wind moving the silvered ends off the ears.
cloth(
    lambda u, v: loc(
        0.088 * sin(u * tau) * sin(v * pi) * (1 - 0.22 * ease((v - 0.53) / 0.24)),
        -0.026 + 0.096 * cos(tau * u) * sin(v * pi),
        0.014 + 0.111 * cos(v * pi) + 0.033 * ease((v - 0.58) / 0.31),
    ),
    32,
    23,
    back,
    lambda u, v: (0.504 - 0.047 * sin(tau * u), 0.981 - 0.082 * v),
)
# The wall runs along an exposed ridge. Sweep the hair away from one
# temple, breaking around the ears and hooking round into the nape.
wind = random.Random(48)
ash = material("Wood ash", (0.113, 0.096, 0.078))


def gather(roots, phase, amplitude, width, mat, layers=1):
    def tuft(t):
        n = len(roots) - 1
        i = max(0, min(n - 1, int(t * n)))
        x = t * n - i
        a, b, c, d = roots[max(0, i - 1)], roots[i], roots[i + 1], roots[min(n, i + 2)]
        p = 0.5 * (
            2 * b
            + (c - a) * x
            + (2 * a - 5 * b + 4 * c - d) * x * x
            + (3 * b - a - 3 * c + d) * x**3
        )
        k = phase + 15 * t
        return p + amplitude * (0.3 + 0.7 * sin(pi * t * 0.79)) * (
            right * cos(k) + forward * sin(k) + up * 0.67 * cos(1.41 * k)
        )

    tube(
        tuft,
        lambda t: width * (0.661 + 0.339 * sin(5 * t)) * (1 - 0.94 * t**2),
        mat,
        23,
    )
    for layer in range(layers):

        def strand(t):
            k = phase + layer * 3 + 8 * t
            return tuft(t) + width * (1 - 0.67 * t) * (
                0.85 * right * cos(k) + forward * sin(k) + up * 0.858 * cos(1.21 * k)
            )

        tube(
            strand,
            lambda t: 0.00119 * (1 - 0.938 * t),
            wind.choice([ash, hair[1], grey]),
            23,
        )


for side in (-1, 1):
    for i in range(40):
        h = i / 39
        phase = rng.uniform(0, tau)
        depth = rng.uniform(0.002, 0.018)
        a = h * 1.47 + 0.056

        def pt(r, y, z):
            return loc(side * r, y, z)

        roots = [
            pt(0.071 * sin(a), 0.065 - 0.035 * h, 0.024 + 0.062 * cos(a)),
            pt(0.091 * sin(a), 0.058 - 0.047 * h, 0.028 + 0.087 * cos(a) + depth),
            pt(0.095 * sin(a), -0.011, 0.019 + 0.096 * cos(a) + depth),
            pt(0.104 * sin(a), -0.071 + 0.024 * h, 0.006 + 0.087 * cos(a) + depth),
            pt(0.088 * sin(a), -0.117 + 0.047 * h, -0.009 + 0.062 * cos(a) + depth),
            pt(0.11 * sin(a), -0.124 + 0.044 * h, -0.05 + 0.064 * cos(a) + depth),
            pt(0.056 * sin(a), -0.087 + 0.046 * h, -0.096 + 0.028 * cos(a) + depth),
        ]
        gather(
            roots,
            phase,
            0.008 + depth * 0.36,
            0.0087 + depth * 0.183,
            wind.choice([hair[0], hair[1], hair[2], ash]),
            1,
        )
    for j in range(11):
        h = rng.random()
        gather(
            [
                pt(0.069, 0.039, 0.048),
                pt(0.091, 0.034, 0.047),
                pt(0.111, 0.004, 0.036),
                pt(0.107, -0.041, 0.018),
                pt(0.11, -0.092, -0.051 * h),
                pt(0.078 + 0.028 * h, -0.11, -0.031 - 0.074 * h),
            ],
            tau * h,
            0.015,
            0.0033,
            ash if j % 2 else grey,
        )
    for j in range(20):
        h = j / 19
        gather(
            [
                pt(0.052, 0.028, 0.07),
                pt(0.074, 0.047, 0.056 + h * 0.015),
                pt(0.093, 0.037, 0.027),
                pt(0.081, 0.033, -0.014),
                pt(0.087, 0.042, -0.023 - 0.056 * h),
            ],
            wind.random() * tau,
            0.006,
            0.0029,
            grey if j % 4 == 0 else hair[j % 3],
        )
    for j in range(14):
        h = j / 13
        gather(
            [
                pt(0.006, 0.065, 0.068),
                pt(0.023, 0.062, 0.123),
                pt(0.061, 0.039, 0.118 + 0.018 * h),
                pt(0.11, 0.053, 0.094),
                pt(0.096 + 0.04 * h, 0.048, 0.039 + 0.018 * h),
            ],
            wind.random() * tau,
            0.013,
            0.0017,
            grey if j % 3 else ash,
            0,
        )

    # Silvered nape curls kick back over the upper collar. Shorter
    # locks overlap the scalp behind the ear and soften its transition.
    for j in range(21):
        h = j / 20
        gather(
            [
                pt(0.076, 0.002, 0.012),
                pt(0.085, -0.018, 0.005),
                pt(0.082 - 0.011 * h, -0.031, -0.018),
                pt(0.076, -0.024 - 0.067 * h, -0.063),
                pt(0.062, -0.028 - 0.068 * h, -0.079 - 0.013 * sin(13 * h)),
            ],
            0.74 * j,
            0.005,
            0.0037,
            ash if j % 3 == 0 else hair[j % 3],
            0,
        )
    for i in range(27):
        u = i / 26
        h = wind.uniform(-0.012, 0.012)
        gather(
            [
                pt(0.061, 0.018, 0.046),
                pt(0.089, -0.009, 0.034),
                pt(0.094, -0.037, 0.019 - u * 0.033),
                pt(0.091, -0.054 - u * 0.035, -0.032 + h),
                pt(0.076, -0.062 - u * 0.051, -0.063 + h),
                pt(0.062 + 0.034 * u, -0.063 - u * 0.071, -0.114 + 0.019 * u + h),
            ],
            wind.random() * tau,
            0.011,
            0.0036 + 0.0016 * sin(u * pi),
            wind.choice([ash, hair[0], hair[1]]),
        )
    for i in range(23):
        u = i / 22
        gather(
            [
                pt(0.031, 0.039, 0.094),
                pt(0.069, 0.048, 0.081),
                pt(0.081, 0.036, 0.031),
                pt(0.089, 0.023, 0.005),
                pt(0.085, 0.023 + 0.027 * u, -0.013 - 0.046 * u),
            ],
            wind.random() * tau,
            0.006,
            0.0023,
            wind.choice([grey, ash, hair[1]]),
            0,
        )
    for i in range(17):
        u = i / 16
        gather(
            [
                pt(0.048, 0.039, 0.081),
                pt(0.068, 0.066, 0.083),
                pt(0.079, 0.059, 0.038),
                pt(0.074, 0.053, 0.019),
                pt(0.073, 0.047, 0.003 - 0.038 * u),
            ],
            wind.random() * tau,
            0.007,
            0.0013,
            wind.choice([hair[1], ash]),
            0,
        )
    ear = loc(0.091 * side, 0.001, -0.014)
    sphere(ear, (0.006, 0.012, 0.018), material("Concha", (0.148, 0.058, 0.028)), 17)
    tube(
        lambda t: ear
        + right * (side * 0.005)
        + forward * (0.005 * sin(t * 4.3))
        + up * (0.015 * cos(t * pi)),
        lambda t: 0.0026 * sin(pi * t),
        skin,
        12,
    )

    # Salt-flecked sideburns merge into a short, square-cut beard.
    for j in range(29):
        h = j / 28
        tube(
            lambda t: loc(
                side * (0.074 - 0.007 * t + 0.004 * cos(13 * t + j)),
                0.003 + 0.036 * h + 0.017 * t,
                -0.011 - 0.021 * h - 0.057 * t + 0.003 * sin(8 * t),
            ),
            lambda t: 0.0023 * (1 - 0.88 * t),
            grey if j % 3 else hair[j % 3],
            11,
        )
    for j in range(24):
        h = j / 23
        tube(
            lambda t: loc(
                side * (0.001 + 0.033 * t + 0.005 * h),
                0.105 - 0.016 * t * t + 0.004 * sin(t * pi * 1.5 + j) + 0.003 * h,
                -0.026 - 0.012 * h - 0.012 * t - 0.012 * t * t,
            ),
            lambda t: 0.00142 * (1 - 0.9 * t),
            ash if j % 3 else grey,
            12,
        )
    for j in range(18):
        h = j / 17
        tube(
            lambda t: loc(
                side * (0.001 + 0.041 * t + 0.004 * h),
                0.11 - 0.021 * t * t + 0.001 * sin(8 * t + j),
                -0.031 - 0.003 * cos(j) - 0.023 * max(0,t)**1.6 - 0.015 * h * t,
            ),
            lambda t: 0.00121 * (1 - 0.944 * t),
            grey if j % 3 else salt,
            13,
        )
    row = [
        points[idx]
        for idx in ([70, 63, 105, 66, 107] if side < 0 else [300, 293, 334, 296, 336])
    ]

    def brow(t):
        idx = min(3, max(0, int(t * 4)))
        return (
            row[idx].lerp(row[idx + 1], 4 * t - idx)
            + forward * 0.0001
            - up * (0.003 + 0.005 * t * t - 0.0028 * side)
        )

    tube(brow, lambda t: 0.0005 + 0.0026 * sin(t * 2.63), hair[0], 20)
    tube(lambda t: brow(t) + up * 0.002, 0.00056, grey, 20)
for j in range(234):
    angle = rng.uniform(-1.51, 1.51)
    depth = rng.uniform(0.002, 0.015)
    length = rng.uniform(0.021, 0.037)

    def bristle(t):
        return loc(
            (0.077 - 0.008 * t) * sin(angle) + 0.003 * sin(t * 8 + j),
            0.013 + (0.078 + depth + 0.009 * t) * cos(angle),
            -0.056
            + 0.017 * abs(angle)
            + 0.005 * cos(35 * angle)
            - length * t
            + 0.001 * sin(12 * t),
        )

    tube(
        bristle,
        lambda t: 0.00292 * (1 - 0.958 * t),
        [grey, hair[1], grey, hair[3], grey, salt][j % 6],
        9,
    )
for side, ids in [
    (-1, [234, 93, 132, 58, 172, 136, 150, 149]),
    (1, [454, 323, 361, 288, 397, 365, 379, 378]),
]:
    for i in range(65):
        x = rng.random() * 6.99
        idx = int(x)
        cheek = points[ids[idx]].lerp(points[ids[idx + 1]], x - idx)
        root = cheek + right * 0.003 * side + forward * 0.003 + up * 0.006
        depth = rng.uniform(0.016, 0.029)
        tube(
            lambda t: root
            + right * side * (0.002 * cos(8 * t + i) - 0.004 * t)
            + forward * 0.005 * t
            - up * depth * t,
            lambda t: 0.00251 * (1 - 0.943 * t),
            salt if i % 6 == 0 else grey if i % 2 else hair[3],
            9,
        )
for j in range(24):
    phase = rng.random() * tau
    side = -1 if j % 3 else 1
    tube(
        lambda t: loc(
            side * (-0.017 + 0.109 * t),
            0.042 + 0.022 * sin(4 * t) + 0.008 * cos(11 * t + phase),
            0.106 + 0.018 * sin(7 * t + phase) - 0.057 * t * t,
        ),
        lambda t: 0.0038 * (1 - 0.91 * t),
        hair[j % 4] if j % 5 else grey,
        21,
    )
for j in range(7):
    h = j / 6
    gather(
        [
            loc(-0.004, 0.029, 0.115),
            loc(-0.031, 0.076, 0.091),
            loc(-0.048, 0.091, 0.064),
            loc(-0.022, 0.108, 0.048 + 0.012 * h),
            loc(-0.04 - 0.021 * h, 0.088, 0.019 + 0.018 * h),
        ],
        h * 4,
        0.005,
        0.0024,
        ash,
    )
b.bone = "Spine"
sphere(V((0, -0.025, 1.562)), (0.065, 0.072, 0.124), skin, 36)


# A shallow, rolled linen collar bridges the upright neck and vest lapels.
def fold(t, v):
    a = 0.226 + (tau - 0.452) * t
    side = cos(a)
    radius = (
        0.084
        + 0.018 * (1 - v)
        + 0.006 * sin(11 * a + v * 4)
        + 0.005 * sin(16 * v + 3 * a)
    )
    top = 1.576 - 0.017 * side + 0.008 * sin(3 * a)
    return V((radius * sin(a), -0.017 - radius * side, 1.492 + (top - 1.492) * v))


linen = material("Dusted linen", (0.182, 0.127, 0.083))
b.grid("Linen stand", fold, 52, 14, linen)
for v in (0.907, 1):
    tube(lambda t: fold(t, v), 0.0028, hemp if v < 1 else linen, 58)
for t in (0, 1):
    tube(lambda v: fold(t, v), 0.0027, hemp, 17)

for side in (-1, 1):
    tube(
        lambda t: V(
            (side * (0.048 - 0.025 * t), -0.057 - 0.036 * t, 1.647 - 0.152 * t)
        ),
        lambda t: 0.009 * sin(t * pi),
        skin,
        14,
    )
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
        lambda t, v: (
            0.529 + 0.091 * side + 0.019 * sin(t * tau),
            (0.085 if side < 0 else 0.037) + 0.096 * v,
        ),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix

    def bootleg(t, v):
        a = tau * t
        radius = 0.062 + 0.011 * v + 0.005 * cos(24 * v + 2 * sin(a * 3))
        return base + V(
            (radius * sin(a), -radius * cos(a) - 0.089 * v, 0.151 + 0.337 * v)
        )

    cloth(
        bootleg,
        36,
        21,
        back,
        lambda t, v: (0.492 - 0.103 * side + 0.023 * sin(tau * t), 0.097 + 0.117 * v),
    )
    for v in (0.19, 0.26, 0.79, 0.92):
        tube(lambda t: bootleg(t, v), 0.006, knot, 29)
    for k in (-1, 1):
        for j in range(6):
            tube(
                lambda t: bootleg(k * (t - 0.5) * 0.159, j * 0.119 + 0.14 * t)
                - Y * 0.004,
                0.0028,
                hemp,
                9,
            )
    # The two legs follow separate knee paths. Rebind the cuff-to-hip
    # pattern continuously after joining, so there is no sliding knee seam.
    sphere(legs[suffix][1] - Z * 0.055, (0.079, 0.086, 0.129), night, 17)
    b.bone = "Thigh" + suffix
    start, knee, ankle = legs[suffix]

    def trouser(u, v):
        a = tau * u
        target = knee.lerp(start, v * 1.191 - 0.178)
        r = (
            0.096
            + 0.013 * v
            + 0.007 * sin(9 * a + 0.36 * sin(11 * v))
            + 0.008 * sin(9 * pi * v + 2 * sin(a * 2))
        )
        r -= 0.015 * ease((0.149 - v) / 0.148)
        return target + V((r * sin(a), -r * cos(a), 0.016 * sin(a * 6 + 2 * v)))

    cloth(
        trouser,
        39,
        33,
        back,
        lambda u, v: (0.498 - 0.081 * side + 0.048 * sin(u * tau), 0.232 + 0.219 * v),
    )
    tube(lambda t: trouser(t, 0), 0.007, knot, 39)
    for j in range(6):
        u0 = rng.uniform(0.08, 0.92)
        tube(
            lambda t: trouser(u0 + 0.006 * sin(22 * t + j), 0.181 * t)
            - Z * 0.035 * (1 - t),
            lambda t: 0.0025 * t,
            hemp,
            9,
        )
    b.grid(
        "Gathered trouser cuff",
        lambda u, v: trouser(u, 0).lerp(knee - Z * 0.09, v),
        39,
        5,
        night,
    )
# A slate-coloured wool vest under folded lapels. Use the clean shoulder
# of the back painting so no image of the folding square is left behind.
b.bone = "Spine"
wool = material("Blue black wool", (0.032, 0.024, 0.023))


def vest(t, v):
    a = t * tau
    x, y, z = [
        (0.152, 0.139, 0.921),
        (0.177, 0.138, 1.019),
        (0.164, 0.121, 1.141),
        (0.175, 0.128, 1.219),
        (0.193, 0.144, 1.317),
        (0.204, 0.146, 1.391),
        (0.202, 0.128, 1.463),
        (0.156, 0.104, 1.506),
        (0.071, 0.068, 1.538),
    ][round(v * 8)]
    crease = 0.005 * cos(15 * a + 2 * sin(4 * pi * v)) + 0.004 * sin(a * 9 + 2 * v)
    return V(
        ((x + crease) * sin(a), -(y + crease) * cos(a), z + 0.007 * cos(a * 8 + v * 11))
    )


cloth(vest, 75, 8, back, lambda t, v: (0.502 + 0.063 * sin(t * tau), 0.64 + 0.195 * v))
for side in (-1, 1):

    def lapel(t, v):
        x = (0.087 - 0.095 * v) + t * 0.057 * (1 - 0.68 * v)
        return V(
            (
                side * x,
                -0.087 - 0.075 * v - 0.015 * sin(pi * t),
                1.537 - 0.249 * v - 0.019 * t,
            )
        )

    cloth(lapel, 12, 28, front, lambda t, v: (0.551 + 0.028 * t, 0.848 - 0.051 * v))
    tube(lambda v: lapel(0.89, v), 0.0028, knot, 19)


def neckcloth(t, v):
    return V(
        (
            (t - 0.5) * 0.176 * (1 - v),
            -0.098 - 0.052 * v + 0.004 * sin(19 * t),
            1.529 - 0.184 * v,
        )
    )


cloth(neckcloth, 26, 13, back, lambda t, v: (0.402 + 0.024 * t, 0.766 + 0.049 * v))
for i in range(5):
    p = V((-0.013, -0.139 - 0.013 * (i > 1), 1.143 + 0.043 * i))
    sphere(p, (0.009, 0.006, 0.009), knot, 11)
    sphere(p - Y * 0.005, (0.005, 0.004, 0.005), brass, 10)
# Back lacing, crossing shoulder strap and adjustment holes.
for side in (-1, 1):
    for i in range(11):
        tube(
            lambda t: V(
                (
                    side * 0.009 * (2 * t - 1),
                    0.146 - 0.042 * abs(0.5 - (t + i) / 11) ** 2,
                    1.129 + 0.033 * (t + i),
                )
            ),
            0.0027,
            knot,
            5,
        )


def diagonal(u, v):
    x = -0.111 + 0.257 * v + 0.052 * (u - 0.5)
    return V((x, 0.091 + 0.067 * sin(pi * v) - 0.031 * v * v, 1.497 - 0.385 * v))


cloth(diagonal, 8, 28, back, lambda t, v: (0.523 + 0.013 * t, 0.591 + 0.034 * v))
for u in (0, 1):
    tube(lambda t: diagonal(u, t), 0.003, knot, 27)
for i in range(9):
    sphere(
        diagonal(0.5, 0.101 + 0.089 * i) + Y * 0.004,
        (0.005, 0.006, 0.005),
        brass if i in (0, 6) else night,
        9,
    )
# Patched apron, two belt courses with offset buckles and hanging keys.
b.bone = "Root"


def waist(t, v):
    a = tau * t
    r = 0.181 + 0.017 * v + 0.005 * sin(a * 7)
    return V(
        (
            r * sin(a),
            -(r - 0.023) * cos(a),
            1.116 - 0.119 * v - 0.011 * cos(a) + 0.022 * v * sin(a),
        )
    )


cloth(
    waist, 62, 12, back, lambda t, v: (0.504 + 0.079 * sin(t * tau), 0.635 - 0.039 * v)
)
for h in (0.019, 0.39, 0.59, 0.995):
    tube(lambda t: waist(t, h), 0.005, knot, 50)
for t, v in ((0.963, 0.197), (0.058, 0.794), (0.673, 0.363)):
    p = waist(t, v)
    loop(
        p + V((sin(t * tau), -cos(t * tau), 0)) * 0.008,
        X * 0.038 * cos(tau * t) + Y * 0.038 * sin(tau * t),
        Z * 0.021,
        0.005,
        brass,
    )
for j in range(26):
    sphere(waist(j / 26, 0.78), (0.005, 0.005, 0.005), brass, 9)


def skirt(t, v):
    a = t * tau
    r = 0.183 + 0.064 * v + 0.013 * sin(9 * a + 2 * v) + 0.007 * cos(15 * a)
    return V(
        (
            r * sin(a),
            -(r - 0.023) * cos(a),
            1.039 - 0.356 * v - 0.054 * v**3 * sin(3 * a) - 0.015 * v**4 * sin(24 * a),
        )
    )


cloth(
    skirt, 94, 26, back, lambda t, v: (0.492 + 0.113 * sin(tau * t), 0.591 - 0.184 * v)
)
tube(lambda t: skirt(t, 1), 0.004, knot, 109)
for j in range(5):
    b.bone = "Rear drape." + str(j)

    def rear(u, v):
        return (
            skirt(0.631 - 0.055 * (j + u), v)
            + Y * (0.012 + 0.022 * v)
            + X * 0.008 * cos(pi * u)
            - Z * (0.017 + 0.047 * sin(j * 2) ** 2) * v
        )

    cloth(rear, 9, 23, back, lambda u, v: (0.389 + 0.044 * (j + u), 0.576 - 0.203 * v))
    tube(lambda t: rear(t, 1), 0.004, hemp, 14)
b.bone = "Root"


def bib(u, v):
    return V(
        (
            -0.082 + 0.236 * u - 0.023 * v,
            -0.143 - 0.082 * v + 0.014 * sin(19 * u + v * 3) + 0.046 * (u - 0.5) ** 2,
            1.018 - 0.308 * v + 0.038 * u + 0.009 * sin(25 * u) * v**4,
        )
    )


cloth(bib, 37, 18, front, lambda u, v: (0.473 + 0.121 * u, 0.577 - 0.143 * v))
for i in range(21):
    u = i / 21
    tube(
        lambda t: bib(u, 1)
        + X * 0.004 * sin(13 * t + i)
        - Z * t * (0.015 + 0.019 * sin(i) ** 2),
        lambda t: 0.0024 * (1 - t),
        hemp,
        7,
    )
for j in range(2):
    p = waist(0.569 + 0.071 * j, 0.851) + Y * 0.032
    loop(p, X * 0.024, Z * 0.031, 0.005, brass)
    tube(lambda t: p - Z * 0.192 * t + Y * 0.063 * t, 0.014, knot, 11)
    for i in range(4):
        sphere(
            p + (Y * 0.053 - Z * 0.19) * (0.204 + i * 0.189) + Y * 0.012,
            (0.006, 0.005, 0.006),
            brass,
            9,
        )
b.bone = "Plumb"
sleeve = V((0.125, -0.177, 1.063))
tube(lambda t: sleeve + V((0.038, -0.053, -0.17)) * t, 0.012, hemp, 8)
for t in (0, 0.89):
    loop(sleeve + V((0.038, -0.053, -0.17)) * t, X * 0.014, Y * 0.014, 0.004, brass)
sphere(sleeve + V((0.038, -0.053, -0.17)), (0.018, 0.019, 0.029), iron, 11)
b.bone = "Mason's belt"
h = V((-0.158, 0.182, 0.966))
tube(lambda t: h + V((-0.045, 0.039, -0.253)) * t, 0.017, wood, 9)
tube(lambda t: h + X * 0.179 * (t - 0.5), 0.034, iron, 8)
for k in (-1, 1):
    sphere(h + X * 0.09 * k, (0.011, 0.034, 0.034), iron, 11)
linen = material("Flax", (0.312, 0.223, 0.152))
for side in (-1, 1):
    s = "." + str(side)
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder
        + V(
            (
                0.075 * sin(pi * v) * sin(t * tau),
                0.073 * sin(pi * v) * cos(t * tau),
                0.071 * cos(pi * v),
            )
        ),
        31,
        17,
        back,
        lambda t, v: (0.389 + 0.019 * sin(t * tau), 0.791 - 0.043 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.061
            + 0.023 * sin(v * pi)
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
        back,
        lambda t, v: (0.389 - 0.031 * v + 0.018 * sin(t * tau), 0.798 - 0.092 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        back,
        lambda t, v: (0.392 + 0.016 * sin(t * tau), 0.798 + 0.01 * v),
    )
    for v in (0.69, 0.8, 0.911, 0.987):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            linen if v < 0.93 else hemp,
            42,
        )
    b.grid("Fold lining", lambda t, v: puff(t, 1).lerp(elbow, v), 44, 6, skin)
    sphere(elbow, (0.051, 0.051, 0.053), flesh, 19)
    b.bone = "Forearm" + s
    axis = (wrist - elbow).normalized()
    cross = axis.cross(Z).normalized()
    lateral = cross.cross(axis)

    def arm(t, v):
        angle = t * tau
        radius = (
            0.047
            - 0.018 * v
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
        lambda t, v: (0.667 - 0.011 * v + 0.014 * sin(t * tau), 0.663 - 0.097 * v),
    )
    for i in range(5):
        tube(
            lambda t: arm(i * 0.153 + 0.04 * sin(5 * t + i), 0.126 + 0.754 * t),
            lambda t: 0.0015 * sin(t * pi),
            skin,
            13,
        )
    tube(lambda t: arm(t, 0.916), 0.005, knot, 27)
    b.bone = "Hand" + s
# Register four separate bare fingers and the opposed thumb from the
# source's 21 hand points. The little finger curls toward the vest.
lmhand = json.loads((source / "hand-landmarks.json").read_text())["1"]
root = arms[1][2]
knuckles = []
for u, v, d in lmhand:
    a = (u - lmhand[0][0]) * 2.118
    knuckles.append(
        root + V((a + (0.66 - u) * 0.053, 1.87 * d, -(v - lmhand[0][1]) * 2.118))
    )
sphere(root + V((-0.009, -0.017, -0.046)), (0.044, 0.033, 0.065), flesh, 17)
for i in range(5):
    row = knuckles[1 + 4 * i : 5 + 4 * i]
    r = [0.014, 0.012, 0.011, 0.01, 0.009][i]
    for j, p in enumerate(row):
        rad = r * (1 - 0.082 * j)
        sphere(p, (rad, rad, rad), flesh, 11)
        if j < 3:
            tube(
                lambda t: p.lerp(row[j + 1], t),
                lambda t: rad * (1 - 0.076 * t),
                flesh,
                5,
            )
        else:
            sphere(p - Y * 0.006 + Z * 0.003, (0.005, 0.003, 0.006), pink, 10)
b.bone = "Hand.-1"
slate = material("Split slate", (0.052, 0.055, 0.079))
stitch = material("Grey seam", (0.115, 0.116, 0.139))
wrist = arms[-1][2]
sphere(wrist, (0.042, 0.044, 0.041), slate, 17)
sphere(grip + V((-0.031, 0.009, 0.001)), (0.057, 0.04, 0.051), slate, 21)
loop(wrist - X * 0.011, Y * 0.043, Z * 0.04, 0.007, stitch)
for i in range(4):

    def finger(t):
        ang = -0.234 - 2.877 * t
        return grip + V(
            (
                -0.003 + 0.043 * cos(ang + 2.061),
                0.038 * sin(ang + 0.369),
                0.036 - 0.023 * i - 0.011 * t + 0.004 * sin(pi * t),
            )
        )

    tube(finger, lambda t: 0.014 - 0.003 * t, slate, 16)
    sphere(finger(0.995), (0.011, 0.011, 0.011), slate, 11)
    sphere(finger(0.651), (0.015, 0.013, 0.013), slate, 11)
    tube(lambda t: finger(t) + V((0, -0.009, 0.009)), 0.0012, stitch, 13)
    tube(
        lambda t: finger(0.719) + V((0.013, -0.008, 0.015 * (t - 0.5))),
        0.0014,
        night,
        4,
    )
tube(
    lambda t: grip + V((-0.046 + 0.072 * t, 0.036 - 0.034 * t * t, 0.013 + 0.038 * t)),
    lambda t: 0.019 - 0.006 * t,
    slate,
    12,
)
sphere(grip + V((0.027, 0.003, 0.052)), (0.015, 0.016, 0.014), slate, 12)


# Separate leaves of the folding square rotate about one brass pin.
def rail(start, d, width, depth, length):
    n = d.cross(Y)

    def shape(t, v):
        a = t * tau
        return (
            start
            + d * (length * v)
            + n * (width * max(-1, min(1, 2.62 * cos(a))))
            + Y * (depth * max(-1, min(1, 2.62 * sin(a))))
        )

    cloth(
        shape,
        16,
        12,
        front,
        lambda t, v: (
            0.513 + 0.047 * v + 0.003 * sin(tau * t),
            0.738 + 0.019 * v + 0.004 * cos(tau * t),
        ),
    )
    for j in (0, 1):
        end = start + d * (length * j)
        b.grid("Oak end", lambda t, v: shape(t, j).lerp(end, v), 16, 3, pale)
    for k in (-1, 1):
        tube(
            lambda t: start + d * length * t + n * width * k - Y * depth,
            0.0017,
            brass,
            7,
        )
    for j in range(16):
        p = (
            start
            + length * d * (0.092 + 0.054 * j)
            + width * n * 0.89
            - Y * (depth + 0.0009)
        )
        tube(lambda t: p - n * t * (0.013 if j % 4 == 0 else 0.006), 0.00084, iron, 2)
    for t in (0.076, 0.943):
        sphere(
            start + length * d * t - Y * (depth + 0.001), (0.006, 0.004, 0.006), iron, 9
        )
        sphere(
            start + length * d * t - Y * (depth + 0.004),
            (0.003, 0.002, 0.003),
            brass,
            9,
        )


b.bone = "Implement"
rail(origin - ruler * 0.016, ruler, 0.02, 0.012, 0.162)
rail(origin - blade * 0.019, blade, 0.019, 0.009, 0.212)
for j in range(6):
    tube(
        lambda t: origin
        + ruler * (0.044 + 0.011 * j)
        + 0.023 * (blade * cos(tau * t) + Y * sin(tau * t)),
        0.005,
        knot,
        12,
    )
b.bone = "Square hinge"
rail(hinge - ruler * 0.018 - Y * 0.018, ruler, 0.018, 0.008, 0.252)
tube(lambda t: hinge + Y * (0.014 - 0.047 * t), 0.012, brass, 6)
sphere(hinge - Y * 0.033, (0.014, 0.006, 0.014), iron, 13)
sphere(hinge - Y * 0.039, (0.008, 0.003, 0.008), brass, 11)
tube(
    lambda t: hinge + ruler * 0.225 + blade * (t - 0.5) * 0.039 - Y * 0.028,
    0.003,
    brass,
    4,
)
finish(body, rig, None)
# Reweight creases to the knee bend. The belt and the upper vest flex
# with the waist while the apron follows the advancing thigh.
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        s = name[5:]
        start, knee, ankle = legs[s]
        low = ease((knee.z + 0.108 - z) / 0.163)
        high = ease((z - 0.764) / 0.162)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    if name == "Spine" and z < 1.164:
        bend = ease((z - 0.95) / 0.214)
        bind(v, {"Root": 1 - bend, "Spine": bend})
    if name == "Root":
        prop = ease((1.024 - z) / 0.339) * 0.82
        right = ease((x + 0.092) / 0.184)
        bind(
            v,
            {"Root": 1 - prop, "Thigh.-1": prop * (1 - right), "Thigh.1": prop * right},
        )
counts = dict(Idle=92, Move=30, Attack=52, Hit=16, Victory=74, Yield=50)


def solve(a, k, h, d):
    upper = k - a
    lower = h - k
    unit = d.normalized()
    extension = unit * max(0, d.length - upper.length - lower.length + 0.0001)
    d = d - extension
    plane = (upper - unit * upper.dot(unit)).normalized()
    along = (upper.length_squared - lower.length_squared + d.length_squared) / (
        2 * d.length
    )
    p = unit * along + plane * sqrt(max(0, upper.length_squared - along * along))
    return upper.rotation_difference(p), lower.rotation_difference(d - p), extension


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    breath = sin(p) * (name == "Idle")
    sight = beat("Idle", 0.11, 0.332, 0.547, 0.902)
    consider = beat("Attack", 0.022, 0.203, 0.233, 0.411)
    gather = beat("Attack", 0.114, 0.346, 0.377, 0.537)
    place = beat("Attack", 0.379, 28 / 52, 0.611, 0.898)
    click = beat("Attack", 0.381, 27 / 52, 0.629, 0.822)
    release = beat("Attack", 0.601, 0.719, 0.793, 0.979)
    hurt = beat("Hit", 0.017, 0.177, 0.242, 0.733)
    slump = beat("Hit", 0.208, 0.381, 0.433, 0.987)
    read = beat("Victory", 0.018, 0.267, 0.407, 0.701)
    lower = beat("Victory", 0.421, 0.929)
    wave = beat("Victory", 0.519, 0.746, 0.794, 0.962)
    rest = beat("Yield", 0.076, 0.817)
    concede = beat("Yield", 0.229, 0.881)
    shift = V(
        (
            -0.038 * stride
            + 0.038 * consider
            - 0.046 * place
            + 0.062 * hurt
            + 0.023 * lower,
            -0.033 * read
            + 0.047 * gather
            - 0.166 * place
            + 0.056 * hurt
            - 0.085 * rest,
            0.008 * breath
            - 0.024 * stride**2
            - 0.042 * consider
            + 0.016 * gather
            - 0.115 * place
            - 0.078 * hurt
            - 0.039 * read
            - 0.076 * wave
            - 0.203 * rest,
        )
    )
    yaw = (
        -0.092 * stride
        + 0.045 * breath
        - 0.093 * consider
        - 0.388 * gather
        + 0.443 * place
        - 0.118 * release
        - 0.242 * hurt
        + 0.152 * read
        - 0.109 * lower
        - 0.187 * rest
    )
    lean = (
        0.046 * stride**2
        + 0.097 * consider
        - 0.081 * gather
        + 0.219 * place
        - 0.043 * release
        - 0.195 * hurt
        + 0.207 * slump
        + 0.082 * read
        + 0.139 * wave
        + 0.427 * concede
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, lean)
        @ Q(
            Y,
            -0.049 * stride
            + 0.093 * gather
            - 0.061 * place
            - 0.117 * hurt
            + 0.061 * wave
            + 0.093 * rest,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -yaw * 0.704
            + 0.331 * sight
            - 0.261 * consider
            + 0.172 * release
            - 0.184 * hurt
            - 0.242 * read
            + 0.309 * wave,
        )
        @ Q(
            X,
            -0.104 * sight
            + 0.179 * consider
            - 0.117 * gather
            + 0.079 * click
            - 0.118 * hurt
            + 0.124 * slump
            + 0.232 * read
            + 0.171 * wave
            - 0.072 * lower
            + 0.177 * concede,
        )
        @ Q(
            Y,
            0.054 * breath
            - 0.145 * sight
            + 0.144 * consider
            - 0.058 * click
            - 0.088 * wave
            + 0.128 * rest,
        ),
    )
    for i in range(5):
        key(
            "Rear drape." + str(i),
            Q(
                X,
                0.134 * sin(p + i * 0.372) * walk
                - 0.059 * gather
                + 0.146 * place
                + 0.146 * release
                + 0.039 * breath
                + 0.138 * rest
                + 0.098 * wave,
            )
            @ Q(Y, 0.084 * gather - 0.11 * place + 0.051 * hurt),
        )
    key(
        "Plumb",
        Q(
            X,
            0.111 * stride
            + 0.057 * breath
            - 0.174 * gather
            - 0.167 * place
            + 0.176 * release
            - 0.094 * wave
            - 0.113 * rest,
        )
        @ Q(Y, 0.163 * stride + 0.184 * gather - 0.194 * place + 0.118 * hurt),
    )
    key(
        "Mason's belt",
        Q(
            X,
            -0.145 * stride
            + 0.027 * breath
            + 0.152 * gather
            + 0.37 * place
            - 0.113 * release
            + 0.159 * slump
            + 0.144 * rest,
        )
        @ Q(Y, -0.074 * stride - 0.117 * gather + 0.115 * place + 0.121 * hurt),
    )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        step = beat("Attack", 0.193, 0.474, 0.69, 0.978) if side > 0 else 0
        foot = (
            ankle
            + Y * (0.132 * side * cos(p) * walk - 0.213 * step)
            + Z * (0.083 * max(0, side * stride) ** 2 + 0.301 * step * (1 - step))
        )
        thigh, shin, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, thigh, ext)
        key("Shin" + s, thigh.inverted() @ shin)
        key("Foot" + s, shin.inverted())
    # One hand counterbalances the step. In Victory it gestures low to
    # the gap Amos always leaves in the bottom course for a hedgehog.
    key(
        "Arm.1",
        Q(
            X,
            0.303 * stride
            - 0.232 * consider
            + 0.452 * place
            - 0.338 * hurt
            + 0.336 * read
            - 0.818 * wave
            + 0.178 * rest,
        )
        @ Q(
            Y,
            -0.071 * sight
            - 0.147 * gather
            - 0.398 * place
            - 0.247 * hurt
            - 0.191 * wave
            - 0.18 * rest,
        ),
    )
    key(
        "Forearm.1",
        Q(
            X,
            -0.103 * stride
            - 0.051 * breath
            - 0.291 * consider
            - 0.094 * place
            - 0.539 * hurt
            - 0.421 * read
            - 0.183 * wave
            - 0.21 * rest,
        ),
    )
    key(
        "Hand.1",
        Q(
            X,
            0.143 * stride
            + 0.075 * breath
            + 0.133 * place
            - 0.253 * hurt
            - 0.542 * wave
            + 0.265 * rest,
        )
        @ Q(Y, 0.096 * sight + 0.129 * wave),
    )
    # Lock the stock to the slate glove, open the long leaf and linger
    # briefly at the far corner before easing it closed.
    pitch = (
        0.058 * breath
        - 0.118 * sight
        + 0.135 * gather
        - 0.097 * place
        + 0.135 * hurt
        - 0.221 * read
        + 0.324 * lower
        + 0.218 * rest
    )
    turn = (
        -0.039 * stride
        - 0.23 * sight
        + 0.188 * gather
        - 1.327 * place
        - 0.437 * release
        - 0.362 * hurt
        - 0.591 * read
        - 0.306 * lower
        - 0.214 * rest
    )
    roll = (
        0.093 * stride
        + 0.17 * sight
        - 0.44 * gather
        + 0.272 * place
        - 0.129 * release
        + 0.407 * hurt
        + 0.284 * read
        + 0.918 * lower
        + 1.024 * rest
    )
    orient = Q(Z, turn) @ Q(Y, roll) @ Q(X, pitch)
    hand = grip + V(
        (
            0.032 * breath
            - 0.062 * sight
            - 0.148 * gather
            - 0.055 * place
            - 0.082 * release
            + 0.073 * hurt
            - 0.083 * read
            - 0.201 * lower
            - 0.176 * rest,
            -0.074 * stride
            - 0.062 * sight
            + 0.039 * gather
            - 0.525 * place
            - 0.051 * release
            + 0.046 * hurt
            - 0.186 * read
            + 0.021 * lower
            - 0.226 * rest,
            0.051 * stride
            + 0.016 * breath
            + 0.081 * sight
            - 0.047 * consider
            + 0.169 * gather
            - 0.073 * place
            + 0.071 * release
            + 0.038 * hurt
            - 0.126 * slump
            + 0.179 * read
            - 0.302 * lower
            - 0.469 * rest,
        )
    )
    a, e, w, c = arms[-1]
    target = hand + orient @ (w - grip)
    shoulder = hip + shift + spine @ (a - hip)
    arm, lowerarm, ext = solve(a, e, w, target - shoulder)
    key("Arm.-1", spine.inverted() @ arm, spine.inverted() @ ext)
    key("Forearm.-1", arm.inverted() @ lowerarm)
    key("Hand.-1", lowerarm.inverted() @ orient)
    key("Implement")
    key(
        "Square hinge",
        Q(
            Y,
            0.136 * stride
            - 0.211 * sight
            + 0.742 * gather
            - 1.224 * click
            + 0.418 * release
            + 0.397 * hurt
            - 0.188 * read
            + 1.447 * lower
            + 1.351 * rest,
        ),
    )


bake(rig, tuple(counts.values()), pose)
