"""Noll Brace, burial cart repairer. Run on the restored factionless studio blend."""

import bpy, bmesh, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/noll_brace"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Noll Brace" and len(body.data.vertices) == 20487
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0, 0.963))
face = V((0.002, -0.067, 1.721))
grip = V((0.027, -0.412, 1.231))
# Keep the two old frayed trouser legs. The studio's contiguous sheet
# across the back joins the soles and the cart hub and can't step cleanly.
m = bmesh.new()
m.from_mesh(body.data)
remove = []
for v in m.verts:
    x, y, z = v.co
    if z > 0.744 or z < 0.189 or x > 0.217 or y > 0.211:
        remove.append(v)
        continue
    side = -1 if x < -0.096 else 1
    x += 0.096
    y = (y + 0.091) * 0.72 + side * 0.044
    v.co = V((x, y, z))
bmesh.ops.delete(m, geom=remove, context="VERTS")
m.to_mesh(body.data)
m.free()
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
    ankle = V((side * 0.162, side * 0.048, 0.125))
    start = hip + X * 0.128 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.153
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}
for side in (-1, 1):
    s = "." + str(side)
    shoulder = V((0.228 * side, 0.009, 1.476))
    elbow = V((0.338 * side, -0.171, 1.227 - 0.048 * side))
    contact = grip - Z * 0.124 * (side == 1)
    wrist = contact + V((0.066 * side, 0.054, 0.004))
    arms[side] = shoulder, elbow, wrist, contact
    joint("Arm" + s, shoulder, elbow, "Spine")
    joint("Forearm" + s, elbow, wrist, "Arm" + s)
    joint("Hand" + s, wrist, contact, "Forearm" + s)
joint("Implement", grip, grip - Z * 0.457, "Hand.1")
joint("Pack", V((-0.236, 0.072, 1.142)), V((-0.314, 0.082, 0.895)), "Root")
for i in range(5):
    p = V(((i - 2) * 0.09, 0.139, 1.111))
    joint("Rear drape." + str(i), p, p - Z * 0.426, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(602)
front = paint("Wheelwright", folder / "march-concepts/noll_brace.webp")
back = paint("The mourning road", folder / "march-back-paintings/noll_brace-rear.webp")
night = material("Dark umber", (0.041, 0.019, 0.012))
iron = material("Iron", (0.065, 0.043, 0.031))
iron.metallic = 0.64
brass = material("Bright graduations", (0.384, 0.214, 0.091))
brass.metallic = 0.47
hemp = material("Thread", (0.211, 0.133, 0.076))
knot = material("Calfskin", (0.089, 0.042, 0.026))
wood = material("Oak", (0.226, 0.108, 0.047))
pale = material("Worn edge", (0.323, 0.188, 0.091))
flesh = material("Windburn", (0.227, 0.097, 0.057))
pink = material("Nails", (0.301, 0.158, 0.101))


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
    d = (v - mid) * 2.302
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x += -0.0106 * ease((0.044 - abs(x)) / 0.039) * (
        1 - ease((-z - 0.043) / 0.064)
    ) + 0.017 * ease((abs(x) - 0.033) / 0.032)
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
                fitted[m][k] = 0.78 * avg + 0.22 * fitted[m][k]
eye_sculpt = b.eyes


def windward(mesh, **options):
    corners = [33, 133, 362, 263]
    for i in corners:
        mesh.vertices[i].co.y -= 0.00385
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00385


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "nollbrace.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "noll_brace",
        rig,
        b,
        front,
        face,
        0.083,
        -0.025,
        1,
        False,
        0.538,
        0.00305,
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
sphere(loc(0, -0.016, 0.004), (0.084, 0.095, 0.113), skin, 35)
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
grey = material("Iron grey", (0.169, 0.129, 0.102))
salt = material("Chalk ends", (0.295, 0.259, 0.224))
for side in (-1, 1):
    sphere(loc(side * 0.079, 0.002, -0.018), (0.015, 0.02, 0.031), flesh, 18)
    loop(loc(side * 0.089, 0.003, -0.015), forward * 0.016, up * 0.028, 0.004, skin, 20)
    tube(
        lambda t: loc(side * 0.094, 0.008 + 0.006 * sin(t * pi), -0.029 + 0.031 * t),
        0.0028,
        flesh,
        11,
    )
# Damp curls mixed with coarse grey strands, leaving a bare patch above
# the crown as shown on the reverse painting.
cloth(
    lambda t, v: loc(
        0.076 * cos(tau * t) * sin(v * pi),
        -0.014 + 0.084 * sin(tau * t) * sin(v * pi),
        0.013 + 0.106 * cos(v * pi),
    ),
    26,
    17,
    back,
    lambda t, v: (0.5 - 0.033 * cos(tau * t), 0.988 - 0.079 * v),
)
for i in range(66):
    a = tau * i / 66
    phase = rng.uniform(0, tau)
    d = rng.uniform(0.073, 0.115)

    def hairline(t):
        p = a + 0.18 * cos(8 * t + phase)
        polar = (
            0.279 + t * (1.12 - 0.511 * cos(a) + d * 4.4) - 0.664 * max(0, cos(a)) * t
        )
        spiral = 0.009 * cos(18 * t + phase)
        return loc(
            (0.089 + spiral) * sin(p) * sin(polar),
            -0.013 + (0.108 + spiral) * cos(p) * sin(polar),
            0.015 + 0.116 * cos(polar) + 0.008 * sin(16 * t + phase),
        )

    tube(hairline, lambda t: 0.001 + 0.0064 * sin(t * pi), hair[i % 3], 23)
    for k in (-1, 1):
        tube(
            lambda t: hairline(t)
            + right * 0.008 * k * cos(15 * t)
            + up * 0.006 * sin(17 * t)
            + forward * 0.007 * sin(8 * t + phase),
            lambda t: 0.002 * (1 - 0.77 * t),
            hair[i % 4] if i % 8 else grey,
            23,
        )
# Moustache follows the philtrum. Whiskers descend from cheekbone and
# jaw into a tapered salt-and-pepper beard under the chin.
for side in (-1, 1):
    for j in range(17):
        h = j / 16
        tube(
            lambda t: loc(
                side * (0.001 + t * (0.032 + 0.009 * h)),
                0.11 - 0.024 * t * t + 0.002 * sin(pi * t),
                -0.027 - h * 0.011 - 0.003 * t - 0.023 * t * t,
            ),
            lambda t: 0.0026 * (1 - 0.84 * t),
            grey if j % 5 == 0 else hair[j % 3],
            11,
        )
    for j in range(43):
        h = j / 42
        angle = 1.525 * h
        spread = rng.uniform(0.024, 0.046)

        def beard(t):
            return loc(
                side * (0.072 - 0.012 * t) * sin(angle),
                0.011 + (0.089 + 0.008 * t) * cos(angle) + 0.004 * sin(12 * t + j),
                -0.062
                + 0.034 * h * h
                - 0.015 * sin(pi * h)
                - t * spread
                - 0.009 * t * (1 - h),
            )

        tube(
            beard,
            lambda t: 0.0047 * (1 - 0.879 * t),
            hair[j % 3] if j % 5 else grey,
            12,
        )
        tube(
            lambda t: beard(t) + 0.0035 * forward + 0.002 * right * sin(15 * t + j),
            lambda t: 0.0014 * (1 - 0.65 * t),
            salt if j % 7 == 0 else (grey if j % 4 == 0 else hair[1]),
            13,
        )
    for k in range(25):
        h = k / 24
        tube(
            lambda t: loc(
                side * (0.066 + 0.009 * h - 0.007 * t + 0.003 * sin(k + 9 * t)),
                0.005 + 0.033 * h + 0.018 * t,
                -0.008 - 0.019 * h - 0.084 * t,
            ),
            lambda t: 0.0032 * (1 - 0.922 * t),
            hair[k % 3] if k % 4 else grey,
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
            + forward * 0.003
            - up * (0.004 + 0.004 * t * t + 0.002 * side)
        )

    tube(brow, lambda t: 0.001 + 0.0027 * sin(t * 2.78), hair[0], 22)
    tube(lambda t: brow(t) + up * 0.003, 0.0007, grey, 22)
# When he looks away, the darker undercut and the cheek side of the
# ear turn into the light. Allow for both profiles in the silhouette.
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.254, 0.203, 0.148, 1)
for s in (-1, 1):
    ear = loc(0.091 * s, 0.003, -0.014)
    sphere(ear, (0.005, 0.012, 0.019), material("Concha", (0.125, 0.043, 0.023)), 17)
    tube(
        lambda t: ear
        + right * (0.004 * s)
        + forward * (0.006 * cos(1.18 * t * pi))
        + up * (0.014 * sin(1.89 * t * pi)),
        lambda t: 0.0022 * sin(pi * t),
        skin,
        12,
    )
    for j in range(52):
        h = j / 51

        def curl(t):
            a = 0.892 + h * 2.213 + 0.161 * t + 0.071 * sin(13 * t + j)
            r = 0.089 - 0.015 * t * t + 0.008 * cos(14 * t + j * 0.771)
            return loc(
                s * r * sin(a),
                -0.018 + r * 1.217 * cos(a),
                0.031
                - (0.082 + 0.059 * h + 0.021 * abs(cos(j))) * t
                + 0.007 * sin(17 * t - j),
            )

        tube(curl, lambda t: 0.0058 * (1 - 0.962 * t**1.37), hair[j % 3], 21)
        tube(
            lambda t: curl(t)
            + right * 0.005 * s * sin(j + 8 * t)
            + forward * 0.005 * cos(14 * t + j),
            lambda t: 0.00123 * (1 - 0.89 * t),
            hair[j % 4] if j % 5 else grey,
            21,
        )
    for j in range(27):
        h = j / 26
        tube(
            lambda t: loc(
                s * (0.003 + 0.042 * t),
                0.111 - 0.026 * t * t + 0.002 * sin(7 * t + j),
                -0.027 - 0.014 * h - (0.017 + 0.012 * h) * max(0,t)**1.76 + 0.0018 * cos(j),
            ),
            lambda t: 0.0012 * (1 - 0.922 * t),
            grey if j % 4 else hair[j % 3],
            14,
        )
    for j in range(13):
        v = j / 12
        tube(
            lambda t: loc(
                s * (0.019 + 0.049 * t + 0.008 * sin(12 * t + j * 0.29)),
                0.062 + 0.011 * cos(t * 11 + j * 0.122),
                0.101 + 0.022 * sin(7 * t + j * 0.136) - t * (0.053 + 0.043 * v),
            ),
            lambda t: 0.0025 * (1 - 0.922 * t),
            hair[j % 4],
            21,
        )

# Restore the nape underneath the chin.
b.bone = "Spine"
sphere(V((0, -0.035, 1.586)), (0.076, 0.083, 0.136), skin, 42)
for side in (-1, 1):
    suffix = "." + str(side)
    base = legs[suffix][2] - Z * 0.125
    b.bone = "Foot" + suffix

    def boot(t, v):
        z, w, l, off = [
            (0.0, 0.074, 0.143, -0.067),
            (0.025, 0.078, 0.149, -0.067),
            (0.061, 0.081, 0.151, -0.067),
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
            0.414 + 0.085 * side + 0.019 * sin(t * tau),
            (0.038 if side < 0 else 0.068) + 0.096 * v,
        ),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix
    sphere(base + Z * 0.265, (0.064, 0.063, 0.159), night)
    for j in range(8):
        tube(
            lambda t: base
            + V(
                (
                    0.073 * sin(tau * t),
                    0.078 * cos(tau * t),
                    0.162 + 0.023 * j + 0.012 * sin(tau * t + j),
                )
            ),
            0.009,
            knot if j % 2 else wood,
            27,
        )
    for k in (-1, 1):
        tube(
            lambda t: base
            + V(
                (
                    0.077 * sin(k * tau * 2 * t),
                    -0.081 * cos(k * tau * 2 * t),
                    0.143 + 0.206 * t,
                )
            ),
            0.005,
            hemp,
            44,
        )
# Full front and back of the shirt from the clean areas of the back
# painting. The rib bands are discrete and can bend with the spine.
b.bone = "Spine"
linen = material("Aged flax", (0.295, 0.206, 0.143))


def torso(t, v):
    angle = tau * t
    x, y, z = [
        (0.162, 0.131, 0.986),
        (0.193, 0.153, 1.072),
        (0.183, 0.147, 1.145),
        (0.196, 0.149, 1.226),
        (0.22, 0.16, 1.318),
        (0.249, 0.161, 1.414),
        (0.234, 0.125, 1.484),
        (0.187, 0.109, 1.535),
        (0.091, 0.091, 1.574),
        (0.06, 0.056, 1.578),
    ][round(v * 9)]
    wrinkle = 0.009 * cos(angle * 17 + sin(v * 12)) + 0.004 * sin(angle * 29 + v * 16)
    return V(
        (
            (x + wrinkle) * sin(angle),
            -(y + wrinkle) * cos(angle),
            z + 0.008 * sin(6 * angle + 8 * v),
        )
    )


cloth(
    torso, 74, 9, back, lambda t, v: (0.496 + 0.023 * sin(tau * t), 0.791 + 0.053 * v)
)
for v in (7 / 9, 8 / 9):
    tube(lambda t: torso(t, v), 0.006, hemp, 64)
for j in range(4):

    def band(t, v):
        a = tau * t
        z = 1.165 + 0.052 * j + 0.051 * v + 0.011 * sin(3 * a + j * 0.41)
        r = 0.202 + 0.015 * j + 0.011 * v + 0.003 * sin(9 * a)
        return V((r * sin(a), -(0.166 + 0.006 * j + 0.001 * sin(14 * a)) * cos(a), z))

    cloth(
        band,
        68,
        6,
        back,
        lambda u, v: (0.505 + 0.092 * sin(tau * u), 0.66 + 0.025 * j + 0.022 * v),
    )
    for edge in (0, 1):
        tube(lambda t: band(t, edge), 0.0037, knot, 48)
    for t in (0.053, 0.097, 0.442, 0.58, 0.89, 0.943):
        sphere(band(t, 0.5), (0.008, 0.009, 0.008), iron, 10)
        sphere(band(t, 0.5) - Y * 0.008 * cos(t * tau), (0.004, 0.003, 0.004), brass, 9)
for side in (-1, 1):
    # Broad, cracked harness over the linen. The shoulder seam is
    # wrapped around the trapezius and fastened to the fourth band.
    def harness(u, t):
        a = t * pi
        return V(
            (
                side * (0.127 + 0.032 * sin(a)) + 0.057 * (u - 0.5),
                -0.163 * cos(a),
                1.328 + 0.221 * sin(a),
            )
        )

    cloth(harness, 7, 36, back, lambda u, v: (0.47 + 0.022 * u, 0.522 + 0.073 * v))
    for edge in (0, 1):
        tube(lambda t: harness(edge, t), 0.003, wood, 33)
    for t in (0.136, 0.791):
        p = harness(0.5, t)
        across = (harness(0.5, t + 0.01) - p).normalized()
        loop(p, X * 0.034, across * 0.02, 0.004, iron)
        tube(lambda u: p + X * (u - 0.5) * 0.075, 0.003, brass, 5)
        for k in (-1, 1):
            sphere(p + across * 0.036 + X * k * 0.018, (0.005, 0.006, 0.006), brass, 10)


def collar(t, v):
    a = t * tau
    r = 0.128 - 0.026 * v + 0.007 * cos(a * 5)
    return V(
        (
            r * sin(a),
            -0.021 - r * cos(a),
            1.534 + 0.071 * v - 0.031 * cos(a) ** 3 + 0.005 * sin(10 * a),
        )
    )


cloth(
    collar, 52, 10, back, lambda t, v: (0.494 + 0.034 * sin(t * tau), 0.812 + 0.036 * v)
)
tube(lambda t: collar(t, 1), 0.004, hemp, 46)
for i in range(3):
    sphere(V((0.016, -0.164, 1.407 + 0.035 * i)), (0.007, 0.005, 0.007), wood, 11)
for side in (-1, 1):
    for j in range(7):
        start = 0.073 + 0.037 * j
        tube(
            lambda t: harness(0.14 if side < 0 else 0.86, start + 0.018 * t)
            + V((0, -0.002, 0.002)),
            0.0017,
            pale,
            4,
        )
# Curved waist and asymmetric leather tails with wear at the corners.
b.bone = "Root"


def apron(t, v):
    a = tau * t
    w = 0.199 + 0.056 * v + 0.017 * sin(a * 9 + v) - 0.009 * sin(a * 17 - v * 3)
    z = 1.14 - 0.531 * v - 0.031 * cos(a * 3) * v - 0.018 * sin(a * 14) * v**4
    return V((w * sin(a), -(0.189 + 0.065 * v + 0.013 * cos(16 * a)) * cos(a), z))


cloth(
    apron, 102, 25, back, lambda t, v: (0.465 + 0.093 * sin(t * tau), 0.566 - 0.21 * v)
)
for j in range(3):

    def slack(t):
        return (
            apron(0.519 + 0.228 * t, 0.088 + 0.129 * t + 0.041 * j)
            + 0.011 * Y
            + 0.019 * X * sin(pi * t)
            - 0.032 * Z * sin(pi * t)
        )

    tube(slack, 0.005, hemp, 31)
for t in (0.076, 0.204, 0.39, 0.537, 0.65, 0.797, 0.903):
    tube(lambda v: apron(t, v), 0.0032, knot, 23)
tube(lambda t: apron(t, 1), 0.005, wood, 100)
for k in range(3):
    tube(lambda t: apron(t, 0.028 + 0.036 * k), 0.017, knot if k != 1 else wood, 58)
for j in range(3):
    tube(
        lambda t: apron(t, 0.154 + 0.015 * j + 0.049 * sin(tau * t + 0.459 * j)),
        0.006,
        hemp,
        55,
    )
loop(apron(0.05, 0.102) - Y * 0.016, X * 0.046, Z * 0.024, 0.006, brass)
for side in (-1, 1):
    for j in range(4):
        t = 0.045 * j + 0.34 + 0.055 * (side > 0)
        b.bone = "Rear drape." + str(j + (side > 0))

        def tail(u, v):
            return apron(t + 0.051 * u, 0.194 + 0.847 * v) + V(
                (0, 0.017 + 0.028 * v, 0.015 * sin(7 * u + j) * v**3)
            )

        cloth(
            tail,
            12,
            14,
            back,
            lambda u, v: (0.413 + 0.046 * j + 0.029 * u, 0.55 - 0.211 * v),
        )
        tube(lambda t: tail(t, 1), 0.004, wood, 15)
# The hollow hub is lashed to the worn end of the belt. Its bore remains
# visible as it swings free on the follow-through.
b.bone = "Pack"
center = V((-0.322, 0.071, 0.889))
normal = V((-0.874, -0.48, 0.081)).normalized()
cross = normal.cross(Z).normalized()
rise = cross.cross(normal)


def spoke(t):
    return cross * sin(t * tau) + rise * cos(t * tau)


def hub(t, v):
    z, r = [
        (-0.072, 0.049),
        (-0.072, 0.099),
        (-0.054, 0.104),
        (-0.042, 0.095),
        (0.024, 0.093),
        (0.051, 0.114),
        (0.068, 0.114),
        (0.068, 0.049),
        (-0.072, 0.049),
    ][round(8 * v)]
    return center + normal * z + spoke(t) * r


cloth(hub, 48, 8, front, lambda t, v: (0.295 + 0.021 * sin(t * tau), 0.494 + 0.062 * v))
for z, r in [
    (-0.067, 0.102),
    (-0.051, 0.101),
    (0.03, 0.103),
    (0.059, 0.114),
    (0.068, 0.049),
]:
    loop(center + normal * z, rise * r, cross * r, 0.004, iron)
for i in range(12):
    pos = center + normal * 0.069 + spoke(i / 12) * 0.084
    sphere(pos, (0.008, 0.008, 0.008), iron, 10)
    sphere(pos + normal * 0.005, (0.005, 0.005, 0.005), hemp, 9)
for i in range(3):
    loop(
        center + normal * (0.007 * i - 0.029), rise * 0.098, cross * 0.098, 0.004, hemp
    )
    for k in (-1, 1):
        tube(
            lambda t: (center + cross * 0.085 * k + normal * (0.007 * i - 0.029)).lerp(
                V((-0.223, 0.062 + 0.054 * k, 1.112)), t
            ),
            0.004,
            hemp,
            12,
        )
b.bone = "Root"
# The hanging work cloth and the thick stitched pocket opposite the hub.
for j in range(3):

    def rag(u, v):
        return V(
            (
                -0.124 + 0.093 * u + 0.022 * j - 0.033 * v,
                -0.157 - 0.113 * v - 0.016 * sin(5 * pi * u + j),
                1.087 - (0.388 + 0.036 * j) * v - 0.031 * cos(16 * u) * v**4,
            )
        )

    cloth(rag, 26, 18, front, lambda u, v: (0.387 + 0.037 * u, 0.549 - 0.152 * v))


def pocket(t, v):
    return apron(0.071 + 0.094 * t, 0.268 + 0.418 * v) + V(
        (0.044 + 0.026 * sin(pi * t), -0.048, 0.013 * sin(pi * t))
    )


cloth(pocket, 21, 18, front, lambda t, v: (0.487 + 0.046 * t, 0.532 - 0.085 * v))
for t in (0, 1):
    tube(lambda v: pocket(t, v), 0.005, wood, 15)
    b.grid(
        "Pocket return",
        lambda u, v: pocket(t, v).lerp(apron(0.071 + 0.094 * t, 0.268 + 0.418 * v), u),
        7,
        18,
        knot,
    )
for v in (0, 1):
    tube(lambda t: pocket(t, v), 0.005, wood, 17)
for i in range(4):
    pos = pocket(0.167 + 0.207 * i, 0) + V((-0.019, 0.024, -0.008))
    tube(
        lambda t: pos + Z * t * (0.083 + 0.013 * cos(i * 2)) + X * 0.018 * t,
        0.011,
        iron,
        6,
    )
    sphere(
        pos + Z * (0.083 + 0.013 * cos(i * 2)) + X * 0.018,
        (0.016, 0.016, 0.007),
        hemp,
        10,
    )
b.bone = "Head"
for j in range(74):
    ang = rng.uniform(-1.42, 1.42)
    k = rng.uniform(0.001, 0.017)
    tube(
        lambda t: loc(
            (0.072 - 0.011 * t) * sin(ang) + 0.002 * cos(14 * t + j),
            0.012 + (0.085 + 0.013 * t) * cos(ang) + 0.003 * sin(16 * t + j),
            -0.055 + 0.021 * abs(ang) - (0.049 + k) * t,
        ),
        lambda t: 0.0039 * (1 - 0.896 * t),
        grey if j % 4 == 0 else hair[j % 3],
        13,
    )
for i in range(17):
    k = rng.uniform(0.008, 0.024)
    side = 1 if i % 3 else -1
    tube(
        lambda t: loc(
            side * (0.008 + 0.078 * t) + 0.004 * sin(17 * t + i),
            0.051 + 0.024 * t - 0.032 * t * t + 0.004 * sin(19 * t + i),
            0.107 - k * t - 0.053 * t**3 + 0.006 * cos(15 * t + i),
        ),
        lambda t: 0.0032 * (1 - 0.89 * t),
        hair[i % 4],
        19,
    )
for side in (-1, 1):
    s = "." + str(side)
    b.bone = "Shin" + s
    base = legs[s][2] - Z * 0.125

    def breeks(t, v):
        angle = t * tau
        radius = 0.071 + 0.027 * sin(pi * v) + 0.006 * sin(31 * v + 4 * angle)
        return base + V(
            (radius * sin(angle), -radius * cos(angle) - 0.059 * v, 0.255 + 0.345 * v)
        )

    cloth(
        breeks,
        35,
        23,
        back,
        lambda t, v: (0.503 - 0.091 * side + 0.044 * sin(t * tau), 0.213 + 0.101 * v),
    )
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder
        + V(
            (
                0.09 * sin(pi * v) * sin(t * tau),
                0.088 * sin(pi * v) * cos(t * tau),
                0.083 * cos(pi * v),
            )
        ),
        31,
        17,
        back,
        lambda t, v: (0.388 + 0.021 * sin(t * tau), 0.824 - 0.046 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.084
            + 0.028 * sin(v * pi)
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
        lambda t, v: (0.385 + 0.023 * sin(t * tau), 0.828 - 0.093 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        back,
        lambda t, v: (0.389 + 0.029 * sin(t * tau), 0.828 + 0.01 * v),
    )
    for v in (0.69, 0.8, 0.911, 0.987):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            linen if v < 0.93 else hemp,
            42,
        )
    b.grid("Fold lining", lambda t, v: puff(t, 1).lerp(elbow, v), 44, 6, skin)
    sphere(elbow, (0.066, 0.066, 0.067), flesh, 19)
    b.bone = "Forearm" + s
    axis = (wrist - elbow).normalized()
    cross = axis.cross(Z).normalized()
    lateral = cross.cross(axis)

    def arm(t, v):
        angle = t * tau
        radius = (
            0.059
            - 0.021 * v
            + 0.017 * sin(pi * v) ** 2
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
        lambda t, v: (0.596 + 0.062 * v, 0.731 - 0.026 * v + 0.017 * sin(t * tau)),
    )
    for i in range(5):
        tube(
            lambda t: arm(i * 0.153 + 0.04 * sin(5 * t + i), 0.126 + 0.754 * t),
            lambda t: 0.0023 * sin(t * pi),
            skin,
            13,
        )
    tube(lambda t: arm(t, 0.916), 0.006, knot, 27)
    b.bone = "Hand" + s
    sphere(wrist, (0.041, 0.041, 0.041), flesh, 17)
    sphere(contact + V((side * 0.041, 0.023, 0)), (0.036, 0.039, 0.062), flesh, 21)
    for i in range(4):
        z = 0.039 - 0.025 * i

        def finger(t):
            ang = 0.22 - (2.79 - 0.09 * i) * t
            return contact + V(
                (
                    side * (0.038 * cos(ang) + 0.013 * (1 - t)),
                    0.039 * sin(ang),
                    z + 0.004 * sin(t * pi) - 0.007 * t,
                )
            )

        tube(finger, lambda t: (0.015 - 0.0006 * i) * (1 - 0.21 * t), flesh, 17)
        sphere(finger(0.98), (0.011, 0.011, 0.011), flesh, 11)
        sphere(
            finger(0.933) + V((-0.007 * side, -0.007, 0)),
            (0.006, 0.006, 0.007),
            pink,
            10,
        )
        sphere(finger(0.348), (0.015, 0.015, 0.014), flesh, 11)
        for t in (0.56, 0.609):
            tube(
                lambda u: finger(t) + V((0.004 * side, -0.012, 0.014 * (u - 0.5))),
                0.00076,
                knot,
                4,
            )
    tube(
        lambda t: contact
        + V((side * (0.047 - 0.086 * t), 0.042 - 0.041 * t * t, 0.014 + 0.04 * t)),
        lambda t: 0.019 - 0.007 * t,
        flesh,
        12,
    )
    sphere(contact + V((-0.039 * side, 0.001, 0.054)), (0.013, 0.013, 0.013), flesh, 12)
b.bone = "Implement"
axis = V((grip.x, grip.y, 0))
# The painting's long brown handle and battered, octagonal cart mallet.
cloth(
    lambda t, v: axis
    + V((0.024 * sin(tau * t), 0.024 * cos(tau * t), 0.083 + 1.227 * v)),
    18,
    31,
    back,
    lambda t, v: (0.276 + 0.005 * cos(tau * t), 0.131 + 0.381 * v),
)
for h in (0.162, 0.274, 0.973, 1.301):
    loop(axis + Z * h, X * 0.026, Y * 0.026, 0.004, iron, 20)
sphere(axis + Z * 1.309, (0.029, 0.03, 0.009), wood, 17)
for i in range(9):
    tube(
        lambda t: axis
        + V(
            (0.026 * sin(t * tau), 0.026 * cos(t * tau), 1.009 + 0.033 * i + 0.028 * t)
        ),
        0.003,
        knot,
        20,
    )


def block(t, v):
    a = t * tau + pi / 8
    x, r = [
        (-0.119, 0.062),
        (-0.104, 0.076),
        (-0.076, 0.076),
        (-0.064, 0.071),
        (0.072, 0.071),
        (0.079, 0.076),
        (0.108, 0.076),
        (0.12, 0.062),
    ][round(v * 7)]
    return axis + X * x + Y * r * sin(a) + Z * (0.071 + r * cos(a))


cloth(
    block, 8, 7, front, lambda t, v: (0.578 + 0.061 * v, 0.054 + 0.024 * cos(t * tau))
)
for v in (0, 1):
    b.grid(
        "Blunt facet",
        lambda t, u: block(t, v).lerp(axis + X * (v - 0.5) * 0.238 + Z * 0.071, u),
        8,
        4,
        iron,
    )
    for i in range(8):
        tube(lambda t: block(i / 8, v).lerp(block((i + 1) / 8, v), t), 0.002, knot, 2)
for t in (0, 0.5):
    sphere(axis + Y * (t - 0.25) * 0.266 + Z * 0.071, (0.016, 0.006, 0.016), iron, 11)
# Refit the loose pant legs, apron creases and linen to new pivots.
first = len(body.data.vertices)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    if v.index < first:
        side = ".-1" if x < 0 else ".1"
        shin = ease((0.603 - z) / 0.277)
        bind(v, {"Shin" + side: shin, "Thigh" + side: 1 - shin})
        continue
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Spine" and z < 1.154:
        flex = ease((z - 0.986) / 0.168)
        bind(v, {"Spine": flex, "Root": 1 - flex})
    if name == "Root":
        weight = ease((1.062 - z) / 0.429) * 0.76
        side = ease((x + 0.092) / 0.184)
        bind(
            v,
            {
                "Root": 1 - weight,
                "Thigh.1": weight * side,
                "Thigh.-1": weight * (1 - side),
            },
        )
counts = dict(Idle=108, Move=32, Attack=60, Hit=18, Victory=78, Yield=54)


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
    # An abrupt glance beyond the right shoulder. The shoulders follow
    # late, checking the twist against the hands braced on the handle.
    listen = beat("Idle", 0.106, 0.287, 0.517, 0.729)
    follow = beat("Idle", 0.172, 0.387, 0.53, 0.817)
    settle = beat("Idle", 0.491, 0.561, 0.568, 0.672)
    check = beat("Attack", 0.024, 0.18, 0.242, 0.389)
    hoist = beat("Attack", 0.156, 0.388, 0.439, 34 / 60)
    blow = beat("Attack", 0.424, 34 / 60, 0.631, 0.956)
    recoil = beat("Attack", 0.581, 0.668, 0.69, 0.893)
    ring = beat("Attack", 0.642, 0.758, 0.826, 0.974)
    wound = beat("Hit", 0, 0.158, 0.209, 0.692)
    catch = beat("Hit", 0.19, 0.386, 0.538, 0.998)
    test = beat("Victory", 0.014, 0.273, 0.377, 0.596)
    nod = beat("Victory", 0.54, 0.612, 0.663, 0.739) + beat(
        "Victory", 0.684, 0.761, 0.792, 0.85
    )
    proud = beat("Victory", 0.326, 0.899)
    sink = beat("Yield", 0.041, 0.76)
    tired = beat("Yield", 0.32, 0.965)
    shift = V(
        (
            0.039 * stride
            - 0.048 * check
            + 0.063 * hoist
            - 0.049 * blow
            - 0.061 * wound
            + 0.055 * tired,
            0.041 * check
            + 0.049 * hoist
            - 0.151 * blow
            + 0.077 * wound
            - 0.043 * test
            - 0.071 * sink,
            0.011 * breath
            - 0.023 * stride**2
            - 0.041 * check
            + 0.019 * hoist
            - 0.148 * blow
            - 0.076 * wound
            - 0.046 * test
            - 0.188 * sink
            + 0.013 * proud,
        )
    )
    yaw = (
        0.099 * stride
        + 0.058 * breath
        + 0.177 * follow
        - 0.15 * check
        + 0.348 * hoist
        - 0.18 * blow
        + 0.089 * recoil
        - 0.251 * wound
        + 0.082 * test
        - 0.153 * proud
        + 0.185 * sink
    )
    lean = (
        0.048 * stride**2
        + 0.147 * check
        - 0.071 * hoist
        + 0.318 * blow
        - 0.091 * recoil
        - 0.234 * wound
        + 0.148 * catch
        + 0.125 * test
        - 0.051 * proud
        + 0.316 * tired
        + 0.042 * listen
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, lean)
        @ Q(
            Y,
            0.073 * stride
            + 0.118 * check
            - 0.142 * hoist
            + 0.104 * blow
            - 0.144 * wound
            + 0.088 * tired,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.68 * yaw
            + 1.057 * listen
            + 0.091 * follow
            - 0.048 * settle
            - 0.242 * check
            + 0.147 * ring
            - 0.168 * proud
            - 0.148 * catch,
        )
        @ Q(
            X,
            0.052 * listen
            - 0.113 * follow
            + 0.05 * settle
            - 0.117 * hoist
            + 0.111 * blow
            + 0.139 * ring
            - 0.221 * wound
            + 0.187 * catch
            + 0.171 * test
            + 0.191 * nod
            - 0.081 * proud
            + 0.235 * tired,
        )
        @ Q(
            Y,
            0.037 * breath
            + 0.076 * listen
            - 0.062 * follow
            + 0.172 * check
            - 0.087 * blow
            + 0.144 * catch
            + 0.092 * sink,
        ),
    )
    key(
        "Pack",
        Q(
            X,
            0.224 * stride
            + 0.059 * breath
            - 0.151 * hoist
            + 0.297 * blow
            - 0.193 * recoil
            + 0.158 * wound
            - 0.046 * nod
            + 0.133 * sink,
        )
        @ Q(Y, 0.096 * abs(stride) + 0.124 * hoist + 0.144 * ring + 0.053 * test),
    )
    for i in range(5):
        key(
            "Rear drape." + str(i),
            Q(
                X,
                0.143 * walk * sin(p - i * 0.55)
                + 0.202 * blow
                + 0.103 * recoil
                + 0.052 * breath
                + 0.114 * test
                + 0.147 * tired
                - 0.068 * wound,
            )
            @ Q(Y, -0.094 * hoist + 0.084 * blow),
        )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        toe = beat("Attack", 0.251, 0.49, 0.69, 0.985) if side < 0 else 0
        foot = (
            ankle
            + Y * (0.146 * side * cos(p) * walk - 0.226 * toe)
            + Z * (0.081 * max(0, side * stride) ** 2 + 0.319 * toe * (1 - toe))
        )
        top, lower, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, top, ext)
        key("Shin" + s, top.inverted() @ lower)
        key("Foot" + s, lower.inverted())
    # Trace the mallet centre first. Correct the height by the lowest
    # corner of the octagon, then solve each wrist against the same frame.
    tilt = (
        -0.224 * walk
        - 0.067 * stride
        - 0.014 * breath
        - 0.04 * listen
        - 0.401 * hoist
        - 0.395 * blow
        - 0.135 * recoil
        - 0.152 * wound
        - 0.096 * test
        - 0.483 * tired
    )
    bank = (
        -0.023 * breath
        - 0.11 * walk
        - 0.073 * stride
        - 0.784 * hoist
        + 0.063 * blow
        + 0.138 * wound
        - 0.113 * test
        - 0.073 * proud
        - 0.139 * tired
    )
    orient = Q(X, tilt) @ Q(Y, bank)
    bottom = min(
        (orient @ (block(i / 8, v / 7) - axis)).z for i in range(8) for v in (1, 6)
    )
    lift = (
        0.974 * hoist
        + 0.179 * recoil
        + 0.208 * wound
        + 0.089 * test
        + 0.083 * walk
        + 0.097 * proud
        + 0.111 * sink * (1 - sink)
    )
    hand = grip + V(
        (
            -0.037 * hoist
            - 0.076 * blow
            - 0.083 * wound
            + 0.053 * test
            - 0.024 * tired,
            0.092 * stride
            + 0.021 * hoist
            - 0.276 * blow
            - 0.109 * recoil
            + 0.053 * wound
            - 0.043 * test
            - 0.173 * tired,
            0,
        )
    )
    hand.z = (orient @ (Z * grip.z)).z - bottom + 0.001 + lift
    if name == "Idle":
        hand = axis + orient @ (Z * grip.z) + Z * (lift - bottom + 0.001)
    for side in (-1, 1):
        s = "." + str(side)
        a, e, w, c = arms[side]
        shoulder = hip + shift + spine @ (a - hip)
        target = hand + orient @ (w - grip)
        arm, lower, ext = solve(a, e, w, target - shoulder)
        key("Arm" + s, spine.inverted() @ arm, spine.inverted() @ ext)
        key("Forearm" + s, arm.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
    key("Implement")


bake(rig, tuple(counts.values()), pose)
