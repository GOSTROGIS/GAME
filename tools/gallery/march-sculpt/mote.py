"""Lev Mote, ferry bailer. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/lev_mote"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Lev Mote" and len(body.data.vertices) == 23452
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.033, 1.014))
face = V((0.024, -0.326, 1.738))
sling = V((0.121, 0.141, 1.394))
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
joint("Spine", hip, V((0, -0.183, 1.516)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.165, side * 0.101, 0.125))
    start = hip + X * 0.108 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.117
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}

# The wrists hang a full forearm below the sash. Restore the separate
# shoulder masses and a splaying stance under the weight of the scoop.
for side in (-1, 1):
    s = "." + str(side)
    shoulder = V((0.203 * side, -0.179 + 0.027 * side, 1.49 - 0.019 * side))
    elbow = V((0.323 * side, -0.169 + 0.047 * side, 1.147 - 0.039 * side))
    wrist = V((0.301 * side, -0.294 - 0.036 * side, 0.786 - 0.036 * side))
    contact = wrist - Z * 0.103
    arms[side] = shoulder, elbow, wrist, contact
    joint("Arm" + s, shoulder, elbow, "Spine")
    joint("Forearm" + s, elbow, wrist, "Arm" + s)
    joint("Hand" + s, wrist, contact, "Forearm" + s)
    joint(
        "Rags" + s, hip + side * 0.146 * X, hip + side * 0.193 * X - 0.231 * Z, "Root"
    )
joint("Implement", sling, sling - Z * 0.363, "Spine")
joint("Kerchief", V((0, -0.32, 1.518)), V((0, -0.313, 1.307)), "Spine")
for i in range(15):
    joint("Water." + str(i), hip, hip + Z * 0.04, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(1533)
front = paint("Dunmire", folder / "march-concepts/lev_mote.webp")
back = paint("Mist", folder / "march-back-paintings/lev_mote-rear.webp")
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
    d = (v - mid) * 2.141
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.968
    z *= 1.137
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
eye_sculpt = b.eyes


def windward(mesh, **options):
    corners = [33, 133, 362, 263]
    for i in corners:
        mesh.vertices[i].co.y -= 0.00374
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00374


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "levmote.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "lev_mote",
        rig,
        b,
        front,
        face,
        0.156,
        -0.184,
        1,
        False,
        0.516,
        0.00393,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.357, 0.287, 0.244), 0.72),
    ("Hazel", (0.058, 0.031, 0.014), 0.47),
    ("Lid rose", (0.207, 0.097, 0.071), 0.804),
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
sphere(loc(0, -0.016, 0.004), (0.073, 0.083, 0.106), skin, 31)

# Jet black curls, the salt in the chin stubble and the long creases
# at the corners of the mouth are legible even from the shoulders up.
curls = [
    material("Wet curl", rgb)
    for rgb in [
        (0.012, 0.008, 0.006),
        (0.021, 0.014, 0.011),
        (0.039, 0.025, 0.019),
        (0.068, 0.049, 0.041),
        (0.111, 0.091, 0.082),
    ]
]
rose = material("Cracked lip", (0.181, 0.079, 0.057))
for side in (-1, 1):
    p = loc(0.074 * side, 0.001, -0.019)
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

    tube(brow, lambda t: 0.0005 + 0.0047 * sin(2.92 * t), curls[0], 22)
for ids, mat in [
    ([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291], skin),
    ([61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291], rose),
]:

    def lip(t):
        i = min(9, max(0, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    tube(lip, lambda t: 0.0015 * sin(t * pi), mat, 28)
# The portrait is a profile. Roll the open temples back onto the
# head before laying in the fine sideburns under the ear.
for side, seq in [
    (-1, [54, 21, 162, 127, 234, 93, 132, 58]),
    (1, [284, 251, 389, 356, 454, 323, 361, 288]),
]:

    def temple(t, v):
        p = points[seq[round(7 * t)]]
        return p.lerp(
            loc(side * (0.069 - 0.013 * t), -0.029, 0.054 - 0.127 * t), v
        ) + right * side * 0.008 * sin(v * pi)

    cloth(
        temple,
        7,
        9,
        front,
        lambda t, v: (0.65 + 0.003 * sin(t * 11) - 0.018 * v, 0.931 - 0.045 * t),
    )
    for i in range(26):
        p = temple(0.32 + 0.013 * i, 0.04 + 0.02 * i)
        tube(
            lambda t: p
            + up * (0.027 - 0.051 * t + 0.004 * sin(i))
            + forward * 0.007 * sin(t * 8 + i)
            + right * side * 0.005,
            lambda t: 0.0024 * (1 - t * t),
            curls[i % 4],
            12,
        )
    for i in range(17):
        z = rng.uniform(-0.037, -0.006)
        y = rng.uniform(0.016, 0.032)
        tube(
            lambda t: loc(
                side * (0.076 + 0.004 * cos(13 * t + i)),
                y + 0.014 * (1 - t),
                0.067 * (1 - t) + z * t,
            ),
            lambda t: 0.003 * (1 - 0.87 * t),
            curls[i % 4],
            16,
        )

# Fine, short hairs along the jaw shades where the trim beard grows out.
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
jaw_obj = bpy.data.objects["Mandible return"]
jaw_obj.data.materials.clear()
jaw_obj.data.materials.append(front)
uv(
    jaw_obj,
    lambda i: (
        0.651 + 0.007 * sin(pi * (i % 23) / 22),
        0.893 - 0.007 * sin(pi * (i % 23) / 22) - 0.006 * (i // 23) / 9,
    ),
)
for i in range(152):
    k = rng.randrange(2, 20)
    p = points[jaw[k]].lerp(points[jaw[k + 1]], rng.random())
    side = -1 if k < 11 else 1
    tube(
        lambda t: p + side * right * 0.002 + up * (0.006 - 0.012 * t) + forward * 0.002,
        lambda t: 0.00086 * (1 - 0.78 * t),
        rng.choice(curls),
        4,
    )
for i in range(149):
    a = tau * i / 131
    phi = rng.uniform(0, tau)
    swing = rng.uniform(-0.68, 0.54)
    length = rng.uniform(-0.18, 0.18)

    def curl(t):
        ang = a + swing * t + 0.223 * sin(10 * t + phi)
        h = 0.064 + t * (1.941 - 0.882 * cos(a) + length)
        r = (0.095 + 0.014 * cos(16 * t + phi)) * sin(h)
        return loc(
            (r + 0.009 * t) * sin(ang),
            -0.018 + (r + 0.014) * cos(ang) - 0.041 * t**2,
            0.019 + 0.118 * cos(h) + 0.011 * sin(16 * t + phi),
        )

    tube(curl, lambda t: 0.0005 + 0.0055 * sin(pi * t), rng.choice(curls[:3]), 23)
    for k in (-1, 1):
        tube(
            lambda t: curl(t) + 0.005 * (up * cos(14 * t) + right * k * sin(14 * t)),
            lambda t: 0.0009 * sin(pi * t),
            rng.choice(curls),
            31,
        )
for side in (-1, 1):
    for i in range(6):
        phase = rng.uniform(0, tau)

        def lock(t):
            return loc(
                side * (0.026 + 0.049 * t + 0.011 * sin(9 * t + phase)),
                0.065 + 0.025 * sin(t * pi) + 0.009 * cos(11 * t + phase),
                0.112 - 0.061 * t + 0.013 * sin(7 * t + phase),
            )

        tube(lock, lambda t: 0.0037 * (1 - 0.961 * t), curls[i % 4], 23)
    for j in range(52):
        z = rng.uniform(-0.006, 0.002)
        row = [
            points[k]
            for k in (
                [164, 37, 39, 40, 185, 61]
                if side < 0
                else [164, 267, 269, 270, 409, 291]
            )
        ]
        u = rng.uniform(0, 4.99)
        p = row[int(u)].lerp(row[int(u) + 1], u % 1) + forward * 0.0028 + up * 0.005
        tube(
            lambda t: p + up * (z - 0.004 * t) + right * (0.006 * t * side),
            lambda t: 0.001 * (1 - 0.81 * t),
            curls[j % 4],
            6,
        )
    for j in range(42):
        k = rng.choice([152, 148, 176, 149, 150, 136, 172, 58])
        p = points[k if side < 0 else mirror[k]].copy()
        p += (
            up * rng.uniform(-0.001, 0.009)
            + forward * 0.002
            + right * rng.uniform(-0.004, 0.004)
        )
        tube(
            lambda t: p + up * (-0.007 * t) + right * (0.004 * t * side),
            lambda t: 0.0013 * (1 - 0.87 * t),
            curls[j % 5],
            6,
        )
b.bone = "Spine"


def throat(t, v):
    a = t * tau
    r = (
        0.062
        + 0.038 * (1 - v) ** 3
        + 0.007 * exp(-(((abs(sin(a)) - 0.231 - 0.463 * v) / 0.155) ** 2))
    )
    return V(
        (
            0.024 * v + r * sin(a),
            -0.179 - 0.138 * v - (r + 0.008) * cos(a),
            1.463 + 0.263 * v,
        )
    )


cloth(
    throat,
    44,
    18,
    front,
    lambda t, v: (0.609 + 0.012 * sin(t * tau), 0.849 + 0.037 * v),
)


# Overlapping torn trouser cuffs and a backlit ridge on each sole.
def uvpx(x, y):
    return x / 520, 1 - y / 520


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
            (195 if side < 0 else 275) + 12 * sin(t * tau),
            (507 if side < 0 else 479) - 41 * v,
        ),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix
    start, knee, ankle = legs[suffix]

    def calf(t, v):
        a = t * tau
        p = ankle.lerp(knee, -0.053 + 1.126 * v)
        r = 0.058 + 0.021 * v + 0.004 * cos(a * 6 + v * 4)
        return p + V((r * sin(a), -r * cos(a), 0))

    cloth(
        calf,
        37,
        21,
        back,
        lambda t, v: uvpx((324 if side < 0 else 216) + 11 * sin(t * tau), 469 - 45 * v),
    )
    for i in range(2):
        tube(
            lambda t: calf(t * 2, 0.069 + 0.223 * t + 0.047 * cos(t * tau) + i * 0.071),
            0.005,
            knot if i else hemp,
            52,
        )

    def shins(t, v):
        a = t * tau
        r = (
            0.084
            + 0.009 * sin(7 * a - 3 * v)
            + 0.009 * sin(a * 4 + v * 8)
            + 0.011 * cos(24 * v + 2 * sin(a)) * (v**3)
        )
        p = ankle.lerp(knee, 0.231 + 0.856 * v)
        edge = 0.012 * cos(a * 4) + 0.012 * sin(11 * a) + 0.009 * sin(17 * a)
        return p + V(
            (r * sin(a), -r * cos(a), edge * (1 - v) ** 5 + 0.01 * sin(3 * a + v * 6))
        )

    cloth(
        shins,
        48,
        27,
        back,
        lambda t, v: uvpx(
            (313 - 2 * v if side < 0 else 227 + 14 * v) + 15 * sin(t * tau),
            430 - 106 * v,
        ),
    )
    b.grid("Lining", lambda t, v: shins(t, 0).lerp(calf(t, 0.294), v), 48, 3, knot)
    for i in range(23):
        t0 = rng.random()
        d = rng.uniform(0.011, 0.046)
        tube(
            lambda t: shins(t0, 0)
            + V((0.004 * cos(t * 8), 0.003 * sin(t * 6), -d * t)),
            lambda t: 0.0028 * (1 - t),
            hemp if i % 4 == 0 else knot,
            7,
        )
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
            (303 - 13 * v if side < 0 else 243 + 4 * v) + 16 * sin(t * tau),
            341 - 115 * v,
        ),
    )
    for fn, h in [(thigh, 0.19), (thigh, 0.653), (shins, 0.571)]:
        if fn == shins:
            b.bone = "Shin" + suffix
        tube(lambda t: fn(t, h), 0.0043, knot, 42)
        for i in range(18):
            tube(
                lambda t: fn((i + 0.19 * t) / 18, h - 0.018 + 0.039 * t),
                0.0019,
                hemp,
                4,
            )
    b.bone = "Rags" + suffix

    def rag(t, v):
        a = (t - 0.5) * 2.89
        r = 0.175 + 0.06 * v + 0.012 * sin(17 * a + v * 2)
        return hip + V(
            (
                side * r * cos(a),
                -r * sin(a) + 0.021,
                0.093 - 0.322 * v + 0.028 * v * cos(9 * a),
            )
        )

    cloth(rag, 43, 21, back, lambda t, v: uvpx(269 + 38 * (2 * t - 1), 175 + 59 * v))
    for i in range(14):
        a = rng.random()
        tube(
            lambda t: rag(a, 1) - Z * 0.022 * t + X * 0.006 * cos(4 * t),
            lambda t: 0.003 * (1 - t),
            knot,
            7,
        )
b.bone = "Spine"


def chest(t, v):
    a = t * tau
    z, w, d, y = [
        (0.942, 0.174, 0.14, 0.043),
        (1.051, 0.152, 0.124, 0.026),
        (1.113, 0.153, 0.132, 0.008),
        (1.185, 0.162, 0.151, -0.021),
        (1.27, 0.184, 0.164, -0.05),
        (1.373, 0.198, 0.169, -0.099),
        (1.452, 0.218, 0.163, -0.141),
        (1.519, 0.204, 0.134, -0.178),
        (1.559, 0.163, 0.11, -0.191),
        (1.581, 0.081, 0.072, -0.213),
    ][round(v * 9)]
    fold = 0.009 * sin(a * 13 + 7 * v) + 0.006 * cos(a * 7 - v * 11)
    return V(
        (
            (w + fold) * sin(a),
            y - (d + fold) * cos(a),
            z + 0.021 * sin(4 * a + 9 * v) * (1 - v),
        )
    )


for i in [0, 1]:
    cloth(
        lambda t, v: chest(t * 0.5 - 0.25 + 0.5 * i, v),
        42,
        9,
        back,
        lambda t, v: uvpx(256 - 22 * v + 31 * sin((t - 0.5) * pi), 174 - 108 * v),
    )
b.grid("Pelvis", lambda t, v: chest(t, 0).lerp(hip, v), 42, 5, knot)
b.grid("Neckline", lambda t, v: chest(t, 1).lerp(throat(t, 0.43), v), 42, 4, skin)
for j in range(4):
    tube(
        lambda t: chest(t, 2 / 9)
        + V(
            (
                0.011 * sin(t * tau),
                -0.011 * cos(t * tau),
                -0.039 + j * 0.016 + 0.014 * cos(13 * t + j),
            )
        ),
        0.011,
        hemp if j == 2 else knot,
        68,
    )
# Suspenders lap one another over the coarse weave. The red silk is
# caught under the rope and tied below his jaw.
for side in (-1, 1):

    def strap(t, v):
        a = 0.068 * side * (1 - v) + 0.128 * side * v + 0.036 * (t - 0.5)
        return chest(a, (2 + round(6 * v)) / 9) + V(
            (0.014 * sin(a * tau), -0.014 * cos(a * tau), 0)
        )

    cloth(strap, 7, 6, front, lambda t, v: uvpx(285 + 9 * t, 118 - 24 * v))
    for a in (0, 1):
        for i in range(6):
            tube(
                lambda t: strap(a, i / 6).lerp(strap(a, (i + 1) / 6), t), 0.003, wood, 6
            )
    for i in range(3):

        def wrap(t):
            a = side * pi * t
            return V(
                (
                    0.091 * sin(a),
                    -0.232 - 0.097 * cos(a),
                    1.505 + 0.076 * t + 0.015 * i + 0.008 * sin(a * 4 + i),
                )
            )

        tube(wrap, 0.019, rose if i == 1 else knot, 33)
b.bone = "Kerchief"
sphere(V((0, -0.346, 1.52)), (0.033, 0.03, 0.032), rose, 17)
for side in (-1, 1):

    def ends(t, v):
        return V(
            (
                0.051 * side * v + 0.034 * (t - 0.5) + 0.013 * sin(11 * v),
                -0.363 + 0.026 * v * v + 0.011 * cos(6 * t + 9 * v),
                1.518 - (0.21 + side * 0.038) * v + 0.025 * t,
            )
        )

    b.grid("Frayed scarf", ends, 9, 26, rose)
    tube(lambda t: ends(0.11, t), 0.0027, knot, 21)
# Suspended blue bailer. Knot centre sits on the prop's swing pivot.
b.bone = "Spine"


def carry(t):
    u = pi * t
    return V(
        (0.112 + 0.026 * sin(4 * t), -0.093 - 0.234 * cos(u), 1.401 + 0.169 * sin(u))
    )


for i in range(3):
    tube(
        lambda t: carry(t)
        + 0.011 * (X * sin(47 * t + i * tau / 3) + Z * cos(47 * t + i * tau / 3)),
        0.009,
        hemp if i == 2 else wood,
        91,
    )
b.bone = "Implement"
blue = material("Blue enamel", (0.061, 0.109, 0.151))
chip = material("Worn tin", (0.156, 0.211, 0.252))
rust = material("Rust", (0.236, 0.108, 0.043))


def shell(t, v):
    a = t * tau
    return sling + V(
        (
            0.017 + 0.082 * v + 0.124 * sin(a),
            0.089 + 0.032 * v - 0.088 * cos(a),
            -0.028 - 0.319 * v + 0.015 * sin(a * 3),
        )
    )


cloth(
    shell,
    54,
    23,
    back,
    lambda t, v: uvpx(335 + 23 * sin(t * tau) + 10 * v, 127 + 59 * v),
)
b.grid(
    "Deep enamel",
    lambda t, v: shell(t, 1 - v) + V((-0.008 * sin(t * tau), 0.008 * cos(t * tau), 0)),
    46,
    5,
    blue,
)
b.grid(
    "Bail bottom",
    lambda t, v: shell(t, 1).lerp(sling + V((0.099, 0.121, -0.347)), v),
    54,
    5,
    blue,
)
for v in (0, 0.942, 1):
    tube(lambda t: shell(t, v), 0.008 if not v else 0.005, rust, 51)
for i in range(10):
    tube(lambda t: shell(i / 10, t), 0.004, chip if i % 3 else rust, 28)
    for v in (0.041, 0.913):
        sphere(shell(i / 10, v), (0.007, 0.007, 0.007), brass, 9)
for i in range(9):
    tube(
        lambda t: shell(
            0.514 + (-1) ** i * 0.022 * (2 * t - 1), 0.49 + 0.056 * (i + t)
        ),
        0.005,
        night,
        6,
    )
for side in (-1, 1):
    tube(
        lambda t: sling.lerp(shell(0.25 * side, 0), t) + Z * 0.083 * sin(pi * t),
        0.008,
        iron,
        22,
    )
    loop(sling + side * X * 0.019, X * 0.028, Y * 0.012 + Z * 0.034, 0.008, hemp)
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
        lambda t, v: (0.394 + 0.023 * sin(t * tau), 0.786 - 0.067 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.071
            - 0.018 * v
            + 0.008 * sin(v * pi)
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
        lambda t, v: uvpx(217 - 14 * v + 9 * sin(t * tau), 83 + 123 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        back,
        lambda t, v: uvpx(214 + 11 * sin(t * tau), 91 + 11 * v),
    )
    for v in (0.69, 0.8, 0.911, 0.987):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            linen if v < 0.93 else hemp,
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
        lambda t, v: uvpx(232 + 18 * v + 6 * sin(t * tau), 220 + 84 * v),
    )
    for i in range(5):
        tube(
            lambda t: arm(i * 0.153 + 0.04 * sin(5 * t + i), 0.126 + 0.832 * t),
            lambda t: 0.0015 * sin(t * pi),
            skin,
            13,
        )
    tube(lambda t: arm(t, 0.916), 0.0016, knot, 27)
    b.bone = "Hand" + s
    lm = hands[str(side)]
    joints = [
        wrist + V((-1.924 * side * (u - lm[0][0]), 1.461 * d, 2.051 * (lm[0][1] - v)))
        for u, v, d in lm
    ]
    sphere(wrist, (0.032, 0.027, 0.038), flesh, 17)
    palm = wrist + V((-0.008 * side, -0.019, -0.053))
    sphere(palm, (0.044, 0.027, 0.061), flesh, 19)
    for i in range(5):
        row = joints[1 + i * 4 : 5 + i * 4]
        for j in range(4):
            p = row[j]
            r = (0.013 - 0.001 * i) * (1 - 0.074 * j)
            sphere(p, (r, r, r), flesh, 11)
            if j == 0:
                tube(lambda t: p.lerp(palm, t), r, flesh, 8)
                tube(
                    lambda t: p.lerp(wrist, t) - Y * (0.009 + 0.019 * sin(pi * t)),
                    lambda t: 0.0028 * sin(t * pi),
                    flesh,
                    12,
                )
            if j < 3:
                tube(
                    lambda t: p.lerp(row[j + 1], t),
                    lambda t: r * (1 - 0.062 * t),
                    flesh,
                    8,
                )
            else:
                sphere(p - Y * r * 0.82, (0.005, 0.002, 0.007), pink, 9)
water = material("River water", (0.177, 0.321, 0.417))
water.metallic = 0.34
water.roughness = 0.157
for i in range(15):
    b.bone = "Water." + str(i)
    sphere(hip, (0.008, 0.009, 0.022 - 0.003 * (i % 5)), water, 11)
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
counts = dict(Idle=100, Move=40, Attack=62, Hit=20, Victory=78, Yield=56)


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
    breath = sin(p) * (name == "Idle")
    pace = sin(p) * walk
    look = beat("Idle", 0.067, 0.316, 0.383, 0.792)
    dip = beat("Idle", 0.419, 0.612, 0.693, 0.964)
    gather = beat("Attack", 0.04, 0.27, 0.337, 0.472)
    scoop = beat("Attack", 0.274, 0.411, 0.429, 0.549)
    cast = beat("Attack", 0.389, 34 / 62, 0.57, 0.784)
    shake = beat("Attack", 0.563, 0.663, 0.715, 0.947)
    recoil = beat("Hit", 0, 0.173, 0.216, 0.671)
    recover = beat("Hit", 0.154, 0.421, 0.487, 0.981)
    wipe = beat("Victory", 0.07, 0.342, 0.471, 0.725)
    toss = beat("Victory", 0.383, 0.622, 0.705, 0.923)
    straighten = beat("Victory", 0.526, 0.879)
    sink = beat("Yield", 0.061, 0.809)
    kneel = beat("Yield", 0.331, 0.971)
    shift = V(
        (
            0.047 * pace
            + 0.018 * breath
            + 0.062 * gather
            - 0.046 * cast
            - 0.044 * recoil
            + 0.051 * sink,
            0.048 * gather
            - 0.078 * scoop
            - 0.176 * cast
            - 0.053 * shake
            + 0.083 * recoil
            - 0.086 * sink,
            0.009 * breath
            - 0.028 * pace**2
            - 0.092 * gather
            - 0.169 * scoop
            - 0.046 * cast
            - 0.079 * recoil
            - 0.035 * recover
            + 0.023 * straighten
            - 0.23 * sink,
        )
    )
    twist = (
        0.141 * pace
        - 0.064 * look
        + 0.437 * gather
        + 0.199 * scoop
        - 0.417 * cast
        - 0.106 * shake
        + 0.237 * recoil
        - 0.206 * recover
        + 0.139 * wipe
        - 0.289 * toss
        + 0.061 * sink
    )
    lean = (
        0.023 * pace**2
        + 0.04 * dip
        - 0.057 * gather
        + 0.292 * scoop
        + 0.132 * cast
        + 0.118 * shake
        - 0.328 * recoil
        + 0.186 * recover
        - 0.128 * wipe
        - 0.204 * straighten
        + 0.169 * sink
        + 0.191 * kneel
    )
    spine = (
        Q(Z, twist)
        @ Q(X, lean)
        @ Q(
            Y,
            -0.071 * pace
            + 0.088 * gather
            + 0.188 * scoop
            - 0.073 * cast
            - 0.127 * recoil
            - 0.158 * wipe
            + 0.087 * kneel,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.741 * twist
            + 0.329 * look
            - 0.077 * dip
            - 0.143 * cast
            + 0.184 * recoil
            - 0.136 * wipe
            + 0.167 * straighten,
        )
        @ Q(
            X,
            0.034 * breath
            + 0.109 * dip
            + 0.125 * gather
            - 0.108 * scoop
            - 0.129 * cast
            + 0.095 * shake
            - 0.184 * recoil
            + 0.133 * recover
            + 0.133 * wipe
            - 0.071 * straighten
            + 0.137 * kneel,
        )
        @ Q(Y, -0.116 * look + 0.132 * wipe + 0.108 * sink),
    )
    bailer = Q(
        X,
        0.159 * pace
        + 0.044 * breath
        + 0.216 * gather
        - 0.077 * scoop
        + 0.234 * cast
        - 0.091 * shake
        + 0.122 * recoil
        + 0.172 * recover
        + 0.137 * toss
        + 0.117 * kneel,
    ) @ Q(
        Y,
        -0.069 * abs(pace)
        - 0.141 * gather
        - 0.17 * cast
        + 0.126 * shake
        - 0.136 * recoil
        - 0.24 * toss
        - 0.11 * sink,
    )
    key("Implement", bailer)
    key(
        "Kerchief",
        Q(
            X,
            -0.118 * abs(pace)
            + 0.056 * breath
            - 0.277 * gather
            - 0.19 * cast
            - 0.323 * recover
            - 0.235 * wipe
            - 0.455 * kneel,
        )
        @ Q(Y, 0.121 * pace - 0.215 * gather + 0.243 * cast - 0.334 * toss),
    )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        toe = beat("Attack", 0.239, 0.465, 0.68, 0.969) if side < 0 else 0
        foot = (
            ankle
            + Y * (0.196 * side * cos(p) * walk - 0.207 * toe)
            + Z * (0.076 * max(0, side * pace) ** 2 + 0.353 * toe * (1 - toe))
        )
        upper, lower, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Rags" + s,
            Q(
                X,
                -0.186 * toe
                - 0.125 * side * pace
                + 0.186 * gather
                - 0.12 * cast
                - 0.173 * recover
                - 0.218 * sink,
            )
            @ Q(
                Y,
                -side
                * (
                    0.098 * breath
                    + 0.259 * scoop
                    + 0.138 * cast
                    + 0.115 * toss
                    + 0.236 * sink
                ),
            ),
        )
        a, e, w, c = arms[side]
        shoulder = hip + shift + spine @ (a - hip)
        axis = Q(
            X,
            -0.215 * pace * side
            - 0.086 * dip
            - 0.341 * recoil
            - 0.145 * recover
            - 0.192 * sink,
        ) @ Q(Y, -side * (0.045 * breath + 0.123 * recoil + 0.226 * sink))
        delta = axis @ (w - a)
        orient = axis
        if side > 0:
            # Sweep the long arm out from behind the hip, skim low and
            # accelerate in a rising arc. The fingertips release the spray.
            delta = delta.lerp(V((0.337, 0.393, -0.484)), gather)
            delta = delta.lerp(V((0.272, -0.187, -0.669)), scoop)
            delta = delta.lerp(V((0, -1.209, 1.165)) - shoulder, cast)
            delta = delta.lerp(V((-0.133, -0.503, -0.346)), shake)
            delta = delta.lerp(V((0.313, -0.16, -0.427)), toss)
            orient = (
                axis
                @ Q(
                    X,
                    0.406 * gather
                    - 0.416 * scoop
                    - 1.86 * cast
                    - 0.897 * shake
                    - 0.781 * toss,
                )
                @ Q(Z, -0.541 * gather + 0.237 * cast - 0.265 * shake)
            )
            release = shoulder + delta + orient @ V((0, -0.026, -0.153))
        else:
            delta = delta.lerp(V((-0.125, -0.484, -0.37)), gather)
            delta = delta.lerp(V((-0.296, 0.219, -0.461)), min(1, scoop + cast))
            delta = delta.lerp(V((0.118, -0.286, 0.129)), wipe)
            delta = delta.lerp(V((-0.301, -0.214, -0.412)), toss)
            orient = (
                axis
                @ Q(X, -0.414 * gather + 0.36 * cast - 2.724 * wipe - 0.874 * toss)
                @ Q(Y, -0.693 * wipe + 0.512 * toss)
            )
        upper, lower, ext = solve(a, e, w, delta)
        key("Arm" + s, spine.inverted() @ upper, spine.inverted() @ ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
    # Droplets leave the cracked base in sequence. On attack a separate
    # fan of spray leaves the palm and falls back into the marsh.
    for i in range(15):
        if i < 3:
            u = (2 * t + i / 3) % 1
            drop = sling + bailer @ (shell(0.514, 1) - sling)
            pos = (
                hip
                + shift
                + spine @ (drop - hip)
                - Z * (0.594 * u * u)
                + X * (0.079 * u)
            )
            life = 0.731 * sin(pi * u) ** 2
        else:
            u = (
                max(0, min(1, (t * 62 - 32 - i * 0.113) / 12))
                if name == "Attack"
                else 0
            )
            if u == 1:
                u = 0
            pos = release.lerp(V((0, -1.353, 1.235)), ease(u * 7)) + V(
                (
                    0.443 * cos(i * 7) * u,
                    -(0.322 + 0.152 * sin(i)) * u,
                    0.562 * u + 0.292 * sin(i * 5) * u - 1.21 * u * u,
                )
            )
            life = sin(u * pi) ** 0.6
        label = "Water." + str(i)
        key(label, Q(X, -0.32 + 0.941 * u), pos - shift - hip)
        ctrl = rig.pose.bones[label]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, life)
        ctrl.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
