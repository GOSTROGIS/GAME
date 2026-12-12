"""Zera Wicklow, soot ink mixer. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/zera_wicklow"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Zera Wicklow" and len(body.data.vertices) == 26521
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.005, 0.948))
face = V((0.013, -0.059, 1.684))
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


joint("Root", hip - Z * 0.169, hip, None)
joint("Spine", hip, V((0, 0.001, 1.505)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.157, -side * 0.109, 0.125))
    start = hip + X * 0.096 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


# The left forearm crosses under the three stoppered vessels. Right
# fingers have independent hinges for the signature gesture.
arms = {}
for side in (-1, 1):
    s = "." + str(side)
    a = V((0.004 + 0.202 * side, -0.014 - 0.018 * side, 1.409 - 0.009 * side))
    if side < 0:
        e = V((-0.246, -0.185, 1.151))
        w = V((-0.022, -0.342, 1.196))
        c = V((0.046, -0.343, 1.203))
    else:
        e = V((0.289, -0.103, 1.093))
        w = V((0.294, -0.246, 0.886))
        c = V((0.286, -0.271, 0.813))
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    joint("Hem" + s, hip + X * 0.124 * side, hip + X * 0.157 * side - Z * 0.405, "Root")
vessel = V((-0.016, -0.244, 1.271))
joint("Implement", vessel, vessel + Z * 0.138, "Spine")
joint("Ties", hip + Y * 0.191 + Z * 0.139, hip + Y * 0.247 - Z * 0.214, "Root")
joint("Shawl", V((0.012, 0.101, 1.462)), V((0.012, 0.223, 1.229)), "Spine")
joint("Etui", V((-0.113, -0.186, 1.031)), V((-0.194, -0.261, 0.759)), "Root")
joint("Locks", face, face - Z * 0.131, "Head")
for i in range(5):
    root = arms[1][3] + V((0.018 * (i - 2), 0.004 * (i - 2), -0.003 * abs(i - 2)))
    joint("Write." + str(i), root, root - Z * 0.071, "Hand.1")
for i in range(15):
    joint("Script." + str(i), hip, hip - Y * 0.064, "Root")
joint("Seal", hip, hip + Z * 0.091, "Root")
for old in list(bones):
    if old.name.startswith(
        ("Rear drape.", "Thumb.", "Index.", "Middle.", "Little.", "Ring.")
    ):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(597)
front = paint("Cinderward", folder / "march-concepts/zera_wicklow.webp")
back = paint("Soot", folder / "march-back-paintings/zera_wicklow-rear.webp")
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
flesh = material("Windburn", (0.176, 0.089, 0.051))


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
    radius = r if callable(r) else lambda t: r
    if radius(0.5) > 0.007:
        b.tube("Cord", fn, radius, mat, n)
        return
    # A separate, lighter cross section for individual stitches and
    # flyaway hair. Transport each section to avoid twisting the seam.
    sides = 4 if radius(0.5) < 0.003 else 5
    n = max(3, round(0.76 * n))
    axes = []
    for i in range(n + 1):
        t = i / n
        direction = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        if direction.length < 0.001:
            direction = Z
        x = (
            previous.rotation_difference(direction) @ x
            if i
            else direction.orthogonal().normalized()
        )
        axes.append((x, x.cross(direction)))
        previous = direction

    def fibre(t, v):
        x, y = axes[round(n * t)]
        return fn(t) + radius(t) * (x * cos(v * tau) + y * sin(v * tau))

    b.grid("Fibre", fibre, n, sides, mat)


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
    d = (v - mid) * 2.36
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.981 - 0.097 * ease((-z - 0.038) / 0.041)
    z *= 1.077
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
        mesh.vertices[i].co.y -= 0.00418
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00418


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "zerawicklow.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "zera_wicklow",
        rig,
        b,
        front,
        face,
        0.26,
        -0.079,
        1,
        False,
        0.532,
        0.00398,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.156, 0.114, 0.096), 0.72),
    ("Hazel", (0.014, 0.009, 0.005), 0.47),
    ("Lid rose", (0.207, 0.097, 0.071), 0.804),
    ("Shadowed sienna", (0.193, 0.096, 0.072), 0.879),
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


curls = [
    material("Charcoal and silver", rgb)
    for rgb in [
        (0.039, 0.032, 0.028),
        (0.053, 0.046, 0.041),
        (0.085, 0.073, 0.065),
        (0.161, 0.143, 0.126),
        (0.245, 0.223, 0.201),
    ]
]
rose = material("Burnt sienna", (0.142, 0.054, 0.036))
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
            - up * (0.006 + 0.001 * side - 0.004 * sin(t * pi))
        )

    tube(brow, lambda t: 0.0005 + 0.0029 * sin(2.92 * t), curls[0], 22)
for ids, mat in [
    ([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291], skin),
    ([61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291], rose),
]:

    def lip(t):
        i = min(9, max(0, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    tube(lip, lambda t: 0.0015 * sin(t * pi), mat, 28)
# Close the turn under the ear with a blended mandible and nape.
jaw_obj = bpy.data.objects["Mandible return"]
for vertex in jaw_obj.data.vertices:
    u = vertex.index % 23
    v = vertex.index // 23
    if u < 7 or u > 15:
        blend = ease(v / 9) * ease((abs(11 - u) - 4) / 6)
        vertex.co = vertex.co.lerp(
            loc(0.042 * (1 if u > 11 else -1), -0.021, -0.041), blend
        )
sphere(loc(0, -0.011, -0.034), (0.059, 0.06, 0.059), skin, 29)
# The portrait is a profile. Roll the open temples back onto the
# head before laying in the fine sideburns under the ear.
for side, seq in [
    (-1, [54, 21, 162, 127, 234, 93, 132, 58]),
    (1, [284, 251, 389, 356, 454, 323, 361, 288]),
]:

    def temple(t, v):
        p = points[seq[round(7 * t)]]
        return p.lerp(
            loc(side * (0.062 - 0.018 * t), -0.029, 0.057 - 0.098 * t), v
        ) + right * side * 0.005 * sin(v * pi)

    b.grid("Temple", temple, 7, 9, skin)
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


def px(x, y):
    return x / 627, 1 - y / 627


# Accentuate the hooked corners of the mouth and slack lower lids.
wilt = material("Madder", (0.097, 0.041, 0.026))
for side, ids in [(-1, [48, 205, 61, 146]), (1, [278, 425, 291, 375])]:
    p, q, r, s = [points[j] for j in ids]
    tube(
        lambda t: p.lerp(r, t)
        + right * side * (0.006 * sin(pi * t) + 0.001)
        + forward * 0.001,
        lambda t: 0.0013 * sin(pi * t),
        wilt,
        14,
    )
    tube(
        lambda t: r + right * side * 0.004 * t - up * 0.008 * t,
        lambda t: 0.0015 * (1 - t),
        night,
        8,
    )
    end = points[33 if side < 0 else 263]
    for j in range(3):
        tube(
            lambda t: end
            + right * side * 0.013 * t
            - up * (0.003 + 0.004 * j) * t
            + forward * (0.001 - 0.004 * t),
            lambda t: 0.0009 * sin(t * pi),
            wilt,
            9,
        )
    for i in range(14):
        a = rng.random()
        p = points[116 if side < 0 else 345].lerp(points[50 if side < 0 else 280], a)
        sphere(
            p + forward * 0.001 + up * (0.003 * sin(5 * i)),
            (0.0012, 0.001, 0.0012),
            wilt,
            6,
        )


# A cloud of flyaway silver curls around walnut-dark roots.
def scalp(t, v):
    a = t * tau
    q = (1.972 - 0.947 * cos(a) + 0.093 * sin(a * 5)) * v
    return loc(
        0.091 * sin(a) * sin(q),
        -0.015 + 0.115 * cos(a) * sin(q),
        0.011 + 0.111 * cos(q),
    )


b.grid("Loose crown", scalp, 59, 32, curls[1])
bun = loc(-0.003, -0.113, 0.051)
sphere(bun, (0.066, 0.066, 0.072), curls[0], 27)
for j in range(113):
    a = j * tau / 113
    p = scalp(j / 113, 0.939)
    q = bun + right * 0.038 * sin(4 * a) + up * 0.038 * cos(7 * a)
    base = right * sin(a) + forward * cos(a)
    radius = 0.004 + 0.009 * rng.random()

    def curl(t):
        k = (10 + 3 * sin(j)) * t + j
        return (
            p.lerp(q, t)
            + base * (0.028 * sin(pi * t) + radius * cos(k))
            + right * (0.034 * sin(a) * sin(pi * t))
            + up * ((0.031 + 0.025 * cos(a)) * sin(pi * t) + radius * sin(k))
        )

    tube(curl, lambda t: 0.0003 + 0.0058 * sin(pi * t), curls[j % 3], 23)
    if j % 3:
        tube(
            lambda t: curl(t) + 0.005 * base + 0.003 * up,
            lambda t: 0.0019 * sin(pi * t),
            curls[2 + j % 3],
            24,
        )
for j in range(47):
    a = j * tau / 47

    def knotlock(t):
        u = a + 3.83 * t
        r = (0.055 + 0.017 * cos(t * 9 + j)) * (1 - 0.391 * t**5)
        return (
            bun
            + (right * sin(u) + up * cos(u)) * r
            + forward * (0.064 + 0.012 * cos(6 * a)) * cos(pi * t)
        )

    tube(knotlock, lambda t: 0.002 + 0.0046 * sin(pi * t), curls[j % 3], 22)
    tube(
        lambda t: knotlock(t) + up * 0.006,
        lambda t: 0.0016 * sin(pi * t),
        curls[2 + j % 3],
        21,
    )
for side in (-1, 1):
    for j in range(45):
        f = j / 45
        p = loc(side * (0.004 + 0.029 * f), 0.063 - 0.081 * f, 0.081 + 0.039 * f)
        q = loc(side * (0.081 + 0.008 * f), -0.026 - 0.06 * f, 0.007 - 0.053 * f)

        def crest(t):
            a = (12 + 3 * cos(j * 0.617)) * t + 4 * f + j * 0.836
            return (
                p.lerp(q, t)
                + right * side * (0.029 * sin(pi * t) + 0.012 * sin(a))
                + up * (0.027 * sin(pi * t) + 0.009 * cos(a))
                + forward * 0.009 * cos(a)
            )

        tube(crest, lambda t: 0.0002 + 0.0043 * sin(pi * t), curls[j % 4], 23)
        tube(
            lambda t: crest(t) + up * 0.005 + forward * 0.002,
            lambda t: 0.0011 * sin(pi * t),
            curls[1 + j % 3],
            19,
        )
    b.bone = "Locks" if side < 0 else "Head"
    for j in range(17):
        r = rng.uniform(0.096, 0.177)
        p = loc(
            side * (0.042 + 0.031 * sin(0.23 * j)), 0.055 - 0.004 * j, 0.069 - 0.002 * j
        )

        def ringlet(t):
            k = 19 * t + 0.64 * j
            return p.lerp(
                loc(side * (0.104 + 0.01 * sin(4 * j)), 0.044 - 0.004 * j, 0.063 - r), t
            ) + V((side * 0.015 * sin(k), 0.013 * cos(k), 0.012 * sin(k + 0.44)))

        tube(ringlet, lambda t: 0.0029 * (1 - 0.978 * t), curls[1 + j % 4], 31)
    b.bone = "Head"
    sphere(loc(0.078 * side, 0.009, -0.045), (0.005, 0.005, 0.006), brass, 9)
    loop(
        loc(0.081 * side, 0.005, -0.056), forward * 0.011, Z * 0.013, 0.0019, brass, 16
    )
# Break up the hard centre part with finer ripples and sunlit hairs.
for j in range(39):
    f = j / 39
    sign = 1 if j % 2 else -1
    p = loc(0.006 - 0.012 * f, 0.041 - 0.11 * f, 0.113 + 0.006 * sin(f * pi))

    def lock(t):
        return (
            p.lerp(loc(sign * 0.086, 0.017 - 0.079 * f, 0.026), t)
            + up * (0.024 * sin(5 * t) + 0.012 * sin(11 * t + 5 * f))
            + right * sign * 0.016 * sin(6 * t)
            + forward * 0.016 * sin(7 * t + f)
        )

    tube(lock, lambda t: 0.0016 + 0.004 * sin(pi * t), curls[1 + j % 3], 21)
    tube(
        lambda t: lock(t) + up * 0.006,
        lambda t: 0.0015 * sin(t * pi),
        curls[2 + j % 3],
        22,
    )

# Bring the root mass behind the hairline and turn the front waves
# over the temple. The locks narrow to fine ends along the cheek.
for side in (-1, 1):

    def temple_mass(t, v):
        a = t * pi
        h = v * pi
        return loc(
            side * (0.034 + 0.052 * t + 0.008 * sin(h)),
            0.061 - 0.076 * v + 0.018 * sin(a) - 0.039 * t,
            0.082 - 0.072 * t + 0.037 * sin(h) + 0.021 * sin(a),
        )

    b.grid("Temple root", temple_mass, 23, 24, curls[1])
    for j in range(36):
        f = j / 36
        start = loc(
            side * (0.014 + 0.044 * f), 0.053 - 0.013 * f, 0.077 + 0.011 * cos(j * 0.34)
        )
        end = loc(
            side * (0.072 + 0.012 * cos(j * 0.82)), 0.037 - 0.071 * f, 0.01 - 0.047 * f
        )

        def wave(t):
            a = pi * t
            v = 12 * t + 4 * f + 1.57 * sin(j)
            return (
                start.lerp(end, t)
                + right * side * (0.012 * sin(a) + 0.009 * sin(v))
                + up * (0.043 * sin(a) + 0.007 * cos(v * 1.2))
                + forward * (0.022 * sin(a) + 0.012 * cos(v))
            )

        tube(
            wave,
            lambda t: 0.00012 + 0.0057 * max(0, sin(t * pi)) ** 1.08,
            curls[j % 3],
            26,
        )
        tube(
            lambda t: wave(t) + right * 0.004 * side + up * 0.002,
            lambda t: 0.0011 * sin(t * pi),
            curls[1 + j % 3],
            19,
        )
    for j in range(21):
        f = j / 21
        p = loc(
            side * (0.002 + 0.038 * f), 0.043 + 0.012 * f, 0.081 + 0.023 * sin(f * pi)
        )
        q = loc(side * (0.067 + 0.015 * f), 0.049 - 0.011 * f, 0.019 - 0.039 * f)

        def tendril(t):
            a = 12 * t + f * 6 + 1.16 * sin(j)
            return (
                p.lerp(q, t)
                + up * (0.018 * sin(pi * t) + 0.01 * cos(a))
                + right * side * 0.012 * sin(a)
                + forward * (0.023 * sin(pi * t) + 0.005 * cos(a))
            )

        tube(tendril, lambda t: 0.00022 + 0.0039 * sin(pi * t), curls[1 + j % 3], 25)
        if j % 2:
            tube(
                lambda t: tendril(t) + forward * 0.004,
                lambda t: 0.001 * sin(pi * t),
                curls[3],
                21,
            )
    for j in range(15):
        a = j * 1.872
        p = loc(side * (0.044 + 0.014 * sin(a)), 0.029, 0.094 + 0.005 * sin(a))

        def stray(t):
            k = (17 + 2 * cos(j)) * t + a
            return (
                p.lerp(loc(side * 0.098, 0.042 - 0.005 * j, -0.046), t)
                + right * side * (0.021 * sin(pi * t) + 0.011 * sin(k))
                + forward * 0.018 * cos(k)
                + Z * 0.01 * cos(k)
            )

        tube(stray, lambda t: 0.0015 * sin(pi * t), curls[1 + j % 3], 27)
    # Cross the comb direction and feather into the gathered hair.
    for j in range(63):
        f = rng.random()
        p = loc(
            side * (0.039 + 0.044 * f), 0.041 + 0.024 * sin(3 * f), 0.085 - 0.042 * f
        )
        q = loc(side * (0.051 + 0.021 * f), -0.105, 0.017 - 0.05 * f)
        a = rng.uniform(0.18, 6.18)
        d = rng.uniform(0.023, 0.046)

        def wisp(t):
            k = (10 + 3 * sin(a)) * t + a
            return (
                p.lerp(q, t)
                + right * side * (d * sin(pi * t) + 0.011 * sin(k))
                + up * (0.036 * sin(5 * t + 1.2 * f) * sin(pi * t) + 0.011 * cos(k))
                + forward * 0.007 * cos(7 * t + a)
            )

        tube(wisp, lambda t: 0.00024 + 0.0042 * sin(t * pi), curls[j % 3], 26)
        tube(
            lambda t: wisp(t) + right * 0.004 * side,
            lambda t: 0.00134 * sin(t * pi),
            curls[1 + j % 4],
            23,
        )
    for j in range(16):
        a = rng.uniform(0, 6)
        p = loc(side * 0.016, 0.043, 0.079)
        q = loc(side * 0.081, 0.031, 0.012 + 0.018 * sin(a))

        def browlock(t):
            w = 9 * t + a
            return (
                p.lerp(q, t)
                + right * side * 0.008 * sin(w)
                + up * (0.03 * sin(pi * t) + 0.008 * cos(w))
                + forward * (0.02 * sin(pi * t) + 0.009 * sin(w))
            )

        tube(browlock, lambda t: 0.0031 * sin(pi * t), curls[1 + j % 3], 23)
b.bone = "Spine"


def neck(t, v):
    a = t * tau
    r = 0.053 + 0.054 * (1 - v) ** 2 + 0.005 * sin(5 * a + v * 3)
    return V(
        (0.012 * v + r * sin(a), -0.051 * v - (r + 0.005) * cos(a), 1.395 + 0.237 * v)
    )


cloth(
    neck, 39, 24, front, lambda t, v: px(319 + 8 * sin(t * tau + v * 0.9), 117 - 22 * v)
)
for side in (-1, 1):
    s = "." + str(side)
    a, k, h = legs[s]
    base = h - Z * 0.125
    b.bone = "Foot" + s
    thread = hemp

    def shoe(t, v):
        z, w, d, y = [
            (0, 0.076, 0.16, -0.067),
            (0.018, 0.079, 0.161, -0.067),
            (0.038, 0.079, 0.16, -0.067),
            (0.071, 0.076, 0.156, -0.063),
            (0.091, 0.073, 0.132, -0.05),
            (0.124, 0.066, 0.091, -0.021),
            (0.164, 0.063, 0.08, 0),
            (0.187, 0.062, 0.074, 0),
        ][round(v * 7)]
        return base + V(
            (
                w * sin(t * tau) + 0.194 * side * d * cos(t * tau),
                y - d * cos(t * tau),
                z,
            )
        )

    cloth(
        shoe,
        43,
        7,
        front,
        lambda t, v: px(
            (370 if side > 0 else 273) + 14 * sin(t * tau),
            (593 if side > 0 else 580) - 31 * v,
        ),
    )
    b.grid("Tread", lambda t, v: shoe(t, 0).lerp(base, v), 43, 5, night)
    for j in (1, 2):
        tube(lambda t: shoe(t, j / 7), 0.006, knot if j == 2 else night, 41)
    for j in range(34):
        tube(lambda t: shoe((j + 0.65 * t) / 34, 2 / 7), 0.0023, thread, 5)
    b.bone = "Shin" + s

    def boot(t, v):
        p = h.lerp(k, -0.047 + 1.176 * v)
        a = t * tau
        r = (
            0.068
            - 0.013 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        41,
        29,
        front,
        lambda t, v: px(
            (367 if side > 0 else 275) + 13 * sin(t * tau),
            (563 - 48 * v if side > 0 else 544 - 33 * v),
        ),
    )

    for i in range(5):
        v = 0.071 + 0.047 * i
        for sign in (-1, 1):
            sphere(boot(sign * 0.083, v), (0.006, 0.007, 0.006), brass, 8)
            tube(
                lambda t: boot(sign * 0.083 * (1 - 2 * t), v + 0.047 * t) - Y * 0.004,
                0.0036,
                hemp,
                13,
            )
    for j in range(4):
        tube(
            lambda t: boot(t, 0.317 + 0.052 * j + 0.045 * cos(t * tau + j)),
            0.007,
            knot,
            32,
        )
    tube(
        lambda t: boot(0.011 * t, 0.319)
        - Y * (0.034 * sin(2 * pi * t))
        - X * (0.061 * sin(t * tau))
        - Z * (0.077 * sin(pi * t)),
        0.0032,
        hemp,
        23,
    )
    b.bone = "Thigh" + s
    tube(lambda t: k.lerp(a, t), 0.053, knot, 13)
    sphere(k, (0.058, 0.058, 0.059), knot, 14)
linen = material("Grubby linen", (0.236, 0.159, 0.104))
oxblood = material("Old wine", (0.087, 0.026, 0.021))
ink = material("Lampblack", (0.007, 0.004, 0.003))
green = material("Copper salts", (0.049, 0.373, 0.143))
jade = material("Verdigris", (0.261, 0.716, 0.345))
copper = material("Hammered copper", (0.461, 0.157, 0.057))
copper.metallic = 0.77
copper.roughness = 0.31
b.bone = "Root"


def skirt(t, v, layer):
    angle = t * tau
    hem = (
        0.021 * sin(3 * angle)
        + 0.011 * cos(11 * angle)
        + 0.014 * cos(19 * angle)
        + 0.007 * sin(angle * 37)
    )
    depth = (0.817, 0.744 + 0.073 * sin(3 * angle), 0.648 + 0.019 * sin(2 * angle))[
        layer
    ]
    h = depth * v
    r = (
        0.166
        + 0.172 * h
        + 0.018 * layer
        + 0.016 * sin(13 * angle + 3 * h)
        + 0.011 * cos(19 * angle - 6 * h)
        + 0.009 * sin(29 * angle + 4 * h)
    )
    return hip + V(
        (
            (r + 0.039 * h) * sin(angle),
            -(r + 0.018 + 0.055 * ease(h / 0.36)) * cos(angle),
            0.153 - h + v**3 * hem,
        )
    )


for layer in range(3):

    def panel(t, v):
        if layer == 0:
            u = t
        if layer == 1:
            u = 0.201 + 1.032 * t + 0.137 * v
        if layer == 2:
            u = (t - 0.5) * 0.442 + 0.034 * v
        return skirt(u, v, layer)

    if layer == 0:
        cloth(
            panel,
            119,
            41,
            back,
            lambda t, v: px(
                374 + 18 * sin(t * 14 + 3 * v), 381 + 107 * v + 13 * cos(14 * t)
            ),
        )
        b.grid(
            "Hem turn", lambda t, v: panel(t, 1).lerp(hip - Z * 0.563, v), 119, 6, night
        )
    if layer == 1:
        cloth(
            panel,
            123,
            41,
            back,
            lambda t, v: px(
                281 + 25 * sin(24 * t + 3 * v), 261 + 192 * v + 13 * cos(22 * t)
            ),
        )
    if layer == 2:
        cloth(
            panel,
            79,
            49,
            front,
            lambda t, v: px(
                298 + 63 * (t - 0.34) + 11 * v, 245 + 183 * v + 9 * (t - 0.5)
            ),
        )
        # Drag lines and round spots of spilt ink follow the apron pleats.
        for j in range(24):
            u = 0.723 + 0.152 * sin(j * 4)
            start = 0.417 + 0.049 * (j % 8)
            span = rng.uniform(0.045, 0.23)
            tube(
                lambda t: panel(u + 0.006 * sin(8 * t + j), start + span * t),
                lambda t: 0.001 + 0.004 * (1 - t),
                ink,
                15,
            )
            sphere(
                panel(u + 0.006 * sin(8 + j), start + span),
                (0.004, 0.004, 0.007),
                ink,
                7,
            )
    if layer:
        for edge in (0, 1):
            tube(lambda t: panel(edge, t), 0.0036, linen, 36)
    for i in range(56):
        p = panel(i / 56, 1)
        tube(
            lambda t: p
            - Z * (0.007 + 0.019 * cos(7 * i) ** 2) * t
            + X * 0.004 * sin(5 * t + i),
            lambda t: 0.003 * (1 - 0.97 * t),
            linen if layer else knot,
            6,
        )
for j in range(3):

    def binding(t, v):
        a = tau * t
        return V(
            (
                0.211 * sin(a),
                -0.233 * cos(a),
                1.028 + 0.051 * v + 0.025 * j + 0.022 * sin(2 * a + j),
            )
        )

    cloth(binding, 62, 8, back, lambda t, v: px(288 + 9 * sin(t * tau), 224 + 11 * v))
    tube(lambda t: binding(t, 0), 0.0048, knot, 57)
b.bone = "Ties"
tie = V((0.019, 0.225, 1.059))
sphere(tie, (0.039, 0.036, 0.047), knot, 14)
for side in (-1, 1):

    def bow(t, v):
        return (
            tie
            + X * side * (0.112 * sin(v * pi) + 0.027 * t)
            + Y * (0.042 * sin(t * pi) + 0.022 * sin(v * pi))
            + Z * (-0.046 * sin(v * tau) - 0.021 * t)
        )

    cloth(bow, 9, 28, back, lambda t, v: px(315 + 8 * t, 256 + 46 * v))

    def tail(t, v):
        return tie + V(
            (
                0.059 * side * v + (0.057 - 0.013 * v) * (t - 0.5) + 0.016 * sin(7 * v),
                0.183 * v + 0.016 * sin(12 * v) + 0.016 * cos(8 * t),
                -(0.354 + 0.049 * side) * v + 0.021 * t,
            )
        )

    cloth(tail, 12, 29, back, lambda t, v: px(340 + 13 * t, 275 + 91 * v))
    tube(lambda t: tail(0.017, t), 0.0036, hemp, 22)
b.bone = "Etui"


def pocket(t, v):
    a = tau * t
    return V(
        (
            -0.131 - 0.047 * v + (0.092 + 0.01 * sin(5 * a)) * sin(a),
            -0.254 - 0.116 * v - (0.069 + 0.013 * cos(6 * a + v)) * cos(a),
            0.964 - 0.227 * v + 0.016 * sin(a * 3),
        )
    )


cloth(pocket, 42, 23, front, lambda t, v: px(274 + 15 * sin(t * tau), 317 + 57 * v))
b.grid(
    "Pouch bottom",
    lambda t, v: pocket(t, 1).lerp(V((-0.176, -0.363, 0.733)), v),
    42,
    6,
    knot,
)
for v in (0, 0.039, 0.969):
    tube(lambda t: pocket(t, v), 0.0049, wood if v else hemp, 41)
for i in range(6):
    p = V((-0.187 + 0.021 * i, -0.256 - 0.014 * sin(i), 0.887))
    d = V((0.024 * (i - 2), -0.039, 0.174 + 0.019 * (i % 4)))
    tube(lambda t: p + d * t, 0.007, wood if i % 2 else night, 8)
    tube(lambda t: p + d * (0.88 + 0.096 * t), 0.0085, brass, 7)
    tube(lambda t: p + d * (0.958 + 0.19 * t), lambda t: 0.01 * (1 - t * t), ink, 10)
b.bone = "Spine"


def shirt(t, v):
    a = t * tau
    z, w, d = [
        (1.041, 0.163, 0.126),
        (1.127, 0.133, 0.118),
        (1.21, 0.132, 0.126),
        (1.25, 0.151, 0.14),
        (1.293, 0.162, 0.144),
        (1.366, 0.17, 0.161),
        (1.432, 0.172, 0.14),
        (1.484, 0.177, 0.103),
        (1.506, 0.125, 0.087),
        (1.533, 0.067, 0.061),
    ][round(9 * v)]
    fold = (
        0.008 * sin(12 * a + v * 7)
        + 0.008 * cos(a * 9 + v * 4)
        + 0.007 * sin(35 * v + 2 * sin(4 * a))
    )
    return V(
        (
            0.004 * v + (w + 0.018 + fold) * sin(a),
            -(d + 0.009 + fold) * cos(a) - 0.029 * v,
            z - 0.036 + 0.013 * sin(3 * a + v * 4),
        )
    )


for i in range(2):
    cloth(
        lambda t, v: shirt(0.5 * t - 0.25 + 0.5 * i, v),
        49,
        9,
        front,
        lambda t, v: px(333 + 14 * sin((t - 0.5) * pi), 312 - 66 * v),
    )
b.grid("Blouse return", lambda t, v: shirt(t, 1).lerp(neck(t, 0.39), v), 37, 6, knot)


# Gather the blouse into the rear cord and turn it in along the top
# of the belt, covering the hollow of the back through a deep bow.
def gathers(t, v):
    a = t * tau
    p = V((0.214 * sin(a), -0.233 * cos(a), 1.092 + 0.012 * cos(3 * a)))
    return p.lerp(shirt(t, 4 / 9), v) + V((sin(a), -cos(a), 0.283)) * (
        0.011 * sin(17 * a + 3 * v) + 0.005 * sin(9 * v)
    ) * sin(pi * v)


cloth(gathers, 78, 23, back, lambda t, v: px(291 + 18 * sin(t * tau + v), 261 + 53 * v))
b.grid("Waist facing", lambda t, v: gathers(t, 0).lerp(hip, v), 77, 6, knot)


# The shawl wraps into a deep folded triangle, dark in the valleys,
# with a frayed point nearly touching the apron ties.
def mantle(t, v):
    a = t * tau
    depth = 0.104 + 0.209 * max(0, -cos(a)) ** 4 + 0.03 * sin(4 * a + 0.4)
    radius = (
        0.084
        + 0.138 * v
        + 0.009 * sin(34 * v + 2 * cos(3 * a))
        + 0.007 * cos(9 * a + 7 * v)
    )
    return V(
        (
            0.009 + (radius + 0.052 * v) * sin(a),
            -0.035
            + 0.029 * v
            - (radius + 0.008 - 0.027 * v * max(0, -cos(a)) ** 2) * cos(a),
            1.537 - depth * v + 0.017 * sin(5 * a + 2 * v) + 0.011 * cos(15 * a) * v**5,
        )
    )


# The inner return of the hood keeps the neck covered when she bows.
def inner(t, v):
    p = mantle(t, 0)
    return p.lerp(neck(t, 0.565), v) + Z * 0.008 * sin(pi * v)


cloth(inner, 68, 6, back, lambda t, v: px(316 + 21 * sin(t * tau), 115 + 13 * v))
b.bone = "Shawl"
cloth(mantle, 103, 37, back, lambda t, v: px(323 + 32 * sin(t * tau), 114 + 59 * v))
for v in (0.129, 0.223, 0.477, 0.814, 0.994):
    tube(lambda t: mantle(t, v), 0.0051, oxblood if v > 0.2 else knot, 99)
for i in range(37):
    p = mantle(0.298 + 0.011 * i, 1)
    tube(
        lambda t: p + Z * (-0.009 - 0.035 * (sin(i) ** 2)) * t + X * 0.003 * sin(t * 6),
        lambda t: 0.0042 * (1 - t * t),
        oxblood,
        7,
    )
# Three closed flasks held in a linked leather cradle.
# Darts of ticking close the rear of the high sash.
b.bone = "Root"
for j in range(3):
    loop(
        hip + Z * (0.116 + 0.019 * j),
        X * 0.214,
        Y * 0.236,
        0.014,
        knot if j < 2 else hemp,
        53,
    )
b.bone = "Implement"
for i in range(3):
    c = vessel + V(((i - 1) * 0.113, 0.013 * (i - 1) ** 2, 0.012 * (i % 2)))

    def flask(t, v):
        z, r = [
            (-0.104, 0.037),
            (-0.102, 0.048),
            (-0.087, 0.054),
            (0.038, 0.054),
            (0.051, 0.052),
            (0.071, 0.041),
            (0.078, 0.023),
            (0.102, 0.022),
            (0.113, 0.023),
        ][round(8 * v)]
        a = tau * t
        return c + V((sin(a), -cos(a), 0)) * (r + 0.0017 * sin(13 * a + 3 * v)) + Z * z

    b.grid("Beaten copper", flask, 41, 8, copper)
    for z, r in [
        (-0.09, 0.054),
        (-0.061, 0.054),
        (0.048, 0.053),
        (0.093, 0.023),
        (0.112, 0.024),
    ]:
        loop(c + Z * z, X * r, Y * r, 0.0037, brass if z > 0.03 else iron, 32)
    b.grid("Base", lambda t, v: flask(t, 0).lerp(c - Z * 0.104, v), 41, 4, knot)
    tube(lambda t: c + Z * (0.107 + 0.022 * t), 0.021, knot, 11)
    sphere(c + Z * 0.131, (0.021, 0.021, 0.006), green if i == 1 else night, 16)
    for j in range(11):
        u = (j + 1) / 12
        tube(
            lambda t: flask(u + 0.015 * t, 0.38) - Z * 0.023 * t,
            lambda t: 0.0023 * sin(pi * t),
            iron,
            6,
        )

    def cradle(t):
        return (
            c
            + X * 0.021 * sin(i * 3)
            + Y * 0.059 * cos(pi * t)
            + Z * (0.003 - 0.111 * sin(pi * t))
        )

    tube(cradle, 0.009, knot, 17)
    sphere(cradle(1), (0.008, 0.006, 0.007), brass, 9)
    for j in range(12):
        p = flask(0.017 * sin(i) + 0.166 * sin(13 * j), 0.26 + 0.005 * j)
        sphere(p, (0.002, 0.002, 0.004), iron, 6)
for side in (-1, 1):
    p = vessel + V((0.124 * side, 0.039, 0.057))
    q = V((side * 0.136, -0.115, 1.472))
    tube(lambda t: p.lerp(q, t) - Y * 0.019 * sin(pi * t), 0.013, knot, 16)
    loop(q - Y * 0.019 - Z * 0.02, X * 0.018, Z * 0.023, 0.004, brass, 19)
    for j in range(6):
        tube(
            lambda t: p.lerp(q, 0.109 * j + 0.043 * t)
            - Y * (0.013 + 0.019 * sin(0.109 * j * pi)),
            0.0018,
            hemp,
            5,
        )
    loop(
        vessel + V((side * 0.056, -0.038, 0.051)),
        X * 0.021,
        Z * 0.013,
        0.004,
        brass,
        15,
    )
for side in (-1, 1):
    s = "." + str(side)
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder
        + V(
            (
                0.077 * sin(pi * v) * sin(t * tau),
                0.074 * sin(pi * v) * cos(t * tau),
                0.068 * cos(pi * v),
            )
        ),
        31,
        17,
        front,
        lambda t, v: px(372 + 9 * sin(t * tau), 152 + 29 * v),
    )
    b.bone = "Arm" + s
    axis_arm = (elbow - shoulder).normalized()
    cross = axis_arm.cross(X).normalized()
    lateral = cross.cross(axis_arm)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.067
            + 0.012 * v
            + 0.006 * sin(v * pi)
            + 0.009 * sin(7 * angle + v * 4)
            + 0.009 * cos(25 * v + 2 * sin(angle * 3))
        )
        return shoulder.lerp(elbow, -0.096 + 0.997 * v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        puff,
        44,
        31,
        front,
        lambda t, v: px(
            369 + 8 * v + 9 * sin(t * tau + 2 * v), 146 + 57 * v + 5 * sin(3 * tau * t)
        ),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis_arm * 0.079, v)
        - axis_arm * (0.012 * sin(v * pi)),
        44,
        14,
        front,
        lambda t, v: px(373 + 7 * sin(t * tau), 145 + 14 * v),
    )
    for v in (0.823, 0.892, 0.966):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            knot if v < 0.9 else linen,
            43,
        )
    b.grid("Fold lining", lambda t, v: puff(t, 1).lerp(elbow, v), 44, 6, skin)
    sphere(elbow, (0.046, 0.045, 0.049), flesh, 17)
    b.bone = "Forearm" + s
    axis_arm = (wrist - elbow).normalized()
    cross = axis_arm.cross(Z).normalized()
    lateral = cross.cross(axis_arm)

    def arm(t, v):
        angle = t * tau
        radius = (
            0.044 - 0.017 * v + 0.008 * sin(pi * v) + 0.002 * cos(4 * angle + v * 2)
        )
        return elbow.lerp(wrist, v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        arm,
        38,
        21,
        front,
        lambda t, v: px(380 - 15 * v + 6 * sin(t * tau + v * 3), 219 + 64 * v),
    )
    for j in range(21):
        a = rng.random()
        v = rng.uniform(0.112, 0.976)
        r = 0.002 + 0.0047 * rng.random()
        sphere(arm(a, v), (r, r, 0.008), night if j % 2 else ink, 7)
    for j in range(4):
        tube(
            lambda t: arm(0.244 * (1 + j) + 0.029 * sin(t * 6 + j), 0.517 + 0.425 * t),
            lambda t: 0.0015 * sin(pi * t),
            skin,
            15,
        )
    b.bone = "Hand" + s
    sphere(wrist, (0.036, 0.031, 0.036), flesh, 16)
    tube(
        lambda t: wrist.lerp(contact, t),
        lambda t: 0.031 + 0.004 * sin(pi * t),
        flesh,
        13,
    )
# Preserve the splay of the five fingers measured across the vessels.
# The palm wraps toward the last flask at the little finger.
nail = material("Worn nail", (0.216, 0.107, 0.075))
b.bone = "Hand.-1"
hand = json.loads((source / "hand-landmarks.json").read_text())["-1"]
p = arms[-1][2]
sphere(p + X * 0.051, (0.055, 0.03, 0.044), flesh, 18)
for finger in range(5):
    path = []
    for x, y, d in hand[1 + finger * 4 : 5 + finger * 4]:
        delta = (x - hand[0][0]) * 627
        path.append(
            p
            + V(
                (
                    delta * 0.00382,
                    0.003 * delta * 0.167 + 0.000014 * delta**2,
                    (hand[0][1] - y) * 627 * 0.00324,
                )
            )
        )

    def curl(t):
        i = max(0, min(2, int(3 * t)))
        return path[i].lerp(path[i + 1], 3 * t - i) - Y * 0.006 * sin(pi * t)

    tube(
        curl,
        lambda t: (0.013 - 0.003 * t - 0.00037 * finger)
        * (1 + 0.061 * cos(4 * t * pi)),
        flesh,
        15,
    )
    sphere(curl(1), (0.009,) * 3, skin, 10)
    sphere(curl(0.846) - Y * 0.009, (0.009, 0.002, 0.005), nail, 9)
    for q in (0.327, 0.66):
        tube(lambda t: curl(q) - Y * 0.011 + Z * 0.014 * (t - 0.5), 0.0012, skin, 4)
b.bone = "Hand.1"
c = arms[1][3]
sphere(c + Z * 0.024, (0.045, 0.029, 0.046), flesh, 18)
for i in range(5):
    p = rig.data.bones["Write." + str(i)].head_local.copy()
    tube(
        lambda t: c.lerp(p, t) + Z * (0.051 - 0.047 * t),
        lambda t: 0.004 + 0.002 * sin(pi * t),
        skin,
        9,
    )
    b.bone = "Write." + str(i)

    def digit(t):
        if i == 0:
            return p + V((-0.026 * sin(pi * 0.76 * t), -0.026 * t, 0.024 - 0.077 * t))
        return p + V(
            (
                0.007 * (i - 2) * t,
                -0.013 * sin(t * pi) + 0.019 * t**2,
                -(0.087 - 0.008 * abs(2 - i)) * t,
            )
        )

    tube(
        digit,
        lambda t: (0.013 - 0.004 * t - 0.00038 * i) * (1 + 0.067 * cos(4 * pi * t)),
        flesh,
        15,
    )
    tube(lambda t: digit(0.556 + 0.444 * t), lambda t: 0.011 - 0.003 * t, ink, 11)
    sphere(digit(1), (0.008, 0.008, 0.008), ink, 9)
    sphere(digit(0.927) - Y * 0.008, (0.005, 0.002, 0.007), night, 7)
    b.bone = "Hand.1"
tip = rig.data.bones["Write.2"].head_local.copy() + V((0, 0.019, -0.087))
# A continuous stroke runs from the middle fingertip. Each segment is
# oriented and stretched between consecutive points of the same curve.
wet = material("Wet ink", (0.017, 0.011, 0.017))
wet.roughness = 0.183
for i in range(15):
    b.bone = "Script." + str(i)
    radius = 0.012 + 0.011 * sin(i * 0.707) ** 2
    tube(lambda t: hip - Y * 0.1 * t, lambda t: radius * (1 - 0.15 * t), wet, 9)
    sphere(hip, (radius,) * 3, wet, 9)
    tube(
        lambda t: hip - Y * 0.1 * t + Z * radius * 0.86,
        lambda t: 0.0024 * sin(t * pi),
        green,
        7,
    )
    if i % 2 == 0:
        sphere(hip + Z * 0.041, (0.004, 0.011, 0.004), green, 7)
# Her good-news ink dries green, leaving the impression of a folded
# letter with an intricate rounded knot of wet wax at the centre.
b.bone = "Seal"
for side in (-1, 1):
    tube(
        lambda t: hip + Z * 0.116 * side + X * (0.361 * t - 0.18),
        lambda t: 0.002 + 0.011 * sin(pi * t),
        green,
        15,
    )
    tube(lambda t: hip + X * 0.18 * side + Z * (0.232 * t - 0.116), 0.009, green, 14)
    tube(
        lambda t: hip + X * 0.18 * side * t + Z * (0.129 * t - 0.013),
        lambda t: 0.007 + 0.006 * t,
        jade,
        11,
    )
    tube(
        lambda t: hip + X * side * (0.052 + 0.128 * t) - Z * (0.036 + 0.08 * t),
        0.005,
        green,
        9,
    )
loop(hip, X * 0.045, Z * 0.043, 0.011, green, 25)
for j in range(6):
    a = j * tau / 6
    tube(
        lambda t: hip + X * 0.034 * t * sin(a) - Y * 0.009 + Z * 0.034 * t * cos(a),
        lambda t: 0.003 + 0.004 * sin(pi * t),
        jade,
        8,
    )
for i in range(13):
    a = tau * i / 13
    u = X * cos(a) + Z * sin(a)
    tube(
        lambda t: hip + u * (0.211 + 0.098 * t + 0.018 * cos(i)) + Y * 0.026 * t,
        lambda t: 0.009 * sin(t * pi),
        jade if i % 3 else green,
        10,
    )
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        s = name[5:]
        a, k, h = legs[s]
        low = ease((k.z + 0.094 - z) / 0.227)
        high = ease((z - 0.823) / 0.165)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    if name == "Root" and z < 1.102:
        flow = ease((1.062 - z) / 0.541)
        left = ease((0.092 - x) / 0.184)
        # The knee lifts the apron before the trailing hem catches up.
        # Carry the front panels with the thigh, tapering to the hips.
        knee = ease((-y - 0.056) / 0.132) * ease((0.979 - z) / 0.241)
        lift = ease((0.041 - x) / 0.12)
        bind(
            v,
            {
                "Root": (1 - flow) * (1 - knee),
                "Hem.1": flow * (1 - left) * (1 - knee),
                "Hem.-1": flow * left * (1 - knee),
                "Thigh.1": knee * (1 - lift),
                "Thigh.-1": knee * lift,
            },
        )
    if name == "Shawl":
        slide = ease((y - 0.081) / 0.114) * ease((1.458 - z) / 0.169)
        bind(v, {"Shawl": slide, "Spine": 1 - slide})
    elif name == "Spine" and z < 1.314:
        bend = ease((z - 1.127) / 0.194)
        bind(v, {"Root": 1 - bend, "Spine": bend})
counts = dict(Idle=112, Move=40, Attack=64, Hit=21, Victory=88, Yield=63)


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
    stride = name == "Move"
    pace = sin(p) * stride
    breath = sin(p) * (name == "Idle")
    mix = beat("Idle", 0.064, 0.259, 0.467, 0.689)
    catch = beat("Idle", 0.445, 0.594, 0.673, 0.859)
    glance = beat("Idle", 0.578, 0.782, 0.838, 0.986)
    gather = beat("Attack", 0.008, 0.167, 0.208, 0.341)
    lift = beat("Attack", 0.112, 0.327, 0.369, 0.494)
    sign = beat("Attack", 0.343, 0.497, 0.536, 0.678)
    seal = beat("Attack", 0.485, 0.594, 0.662, 0.851)
    return_hand = beat("Attack", 0.63, 0.785, 0.839, 0.967)
    recoil = beat("Hit", 0.014, 0.173, 0.257, 0.564)
    guard = beat("Hit", 0.167, 0.422, 0.638, 0.964)
    present = beat("Victory", 0.047, 0.326, 0.711, 0.929)
    wave = beat("Victory", 0.272, 0.412, 0.444, 0.602)
    again = beat("Victory", 0.454, 0.603, 0.654, 0.819)
    proud = beat("Victory", 0.603, 0.91)
    pause = beat("Yield", 0.026, 0.339, 0.477, 0.724)
    surrender = beat("Yield", 0.28, 0.842)
    shift = V(
        (
            0.041 * pace
            + 0.018 * mix
            - 0.022 * glance
            - 0.063 * gather
            + 0.043 * lift
            + 0.08 * sign
            + 0.049 * seal
            - 0.019 * return_hand
            - 0.057 * recoil
            + 0.021 * guard
            + 0.023 * present
            - 0.019 * proud
            - 0.042 * pause
            + 0.043 * surrender,
            0.009 * breath
            - 0.028 * mix
            + 0.041 * gather
            - 0.081 * lift
            - 0.189 * sign
            - 0.153 * seal
            - 0.055 * return_hand
            + 0.069 * recoil
            - 0.051 * guard
            - 0.056 * present
            + 0.026 * proud
            + 0.045 * pause
            - 0.116 * surrender,
            0.006 * breath
            - 0.021 * pace**2
            - 0.017 * mix
            - 0.049 * gather
            - 0.011 * lift
            - 0.056 * sign
            - 0.077 * seal
            - 0.027 * return_hand
            - 0.039 * recoil
            - 0.088 * guard
            - 0.018 * present
            + 0.007 * proud
            - 0.034 * pause
            - 0.132 * surrender,
        )
    )
    yaw = (
        0.161 * pace
        + 0.146 * mix
        - 0.178 * glance
        + 0.344 * gather
        + 0.298 * lift
        - 0.427 * sign
        - 0.351 * seal
        - 0.166 * return_hand
        + 0.367 * recoil
        - 0.139 * guard
        - 0.351 * present
        + 0.111 * wave
        - 0.088 * again
        + 0.179 * proud
        + 0.241 * pause
        - 0.165 * surrender
    )
    bend = (
        0.027 * pace**2
        + 0.021 * breath
        + 0.071 * mix
        - 0.053 * glance
        + 0.098 * gather
        - 0.116 * lift
        + 0.158 * sign
        + 0.172 * seal
        + 0.071 * return_hand
        - 0.203 * recoil
        + 0.229 * guard
        - 0.061 * present
        - 0.044 * proud
        + 0.116 * pause
        + 0.294 * surrender
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, bend)
        @ Q(
            Y,
            -0.038 * pace
            + 0.066 * gather
            - 0.101 * lift
            + 0.086 * sign
            + 0.132 * seal
            - 0.171 * recoil
            + 0.097 * guard
            - 0.117 * present
            - 0.076 * pause
            + 0.041 * surrender,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.657 * yaw
            - 0.117 * mix
            - 0.521 * glance
            - 0.229 * gather
            + 0.118 * lift
            - 0.216 * sign
            - 0.172 * seal
            + 0.092 * return_hand
            - 0.282 * recoil
            + 0.237 * guard
            + 0.166 * present
            - 0.193 * proud
            + 0.427 * pause
            - 0.24 * surrender,
        )
        @ Q(
            X,
            0.028 * breath
            + 0.323 * mix
            + 0.046 * pace
            - 0.203 * glance
            + 0.127 * gather
            - 0.089 * lift
            + 0.178 * sign
            + 0.21 * seal
            - 0.227 * recoil
            + 0.292 * guard
            - 0.071 * wave
            + 0.198 * again
            - 0.116 * proud
            + 0.221 * pause
            + 0.273 * surrender,
        )
        @ Q(
            Y,
            -0.149 * mix
            + 0.117 * catch
            + 0.162 * gather
            - 0.133 * sign
            + 0.227 * recoil
            + 0.161 * wave
            - 0.129 * again
            - 0.169 * surrender,
        ),
    )
    key(
        "Locks",
        Q(
            Y,
            0.11 * pace
            + 0.126 * mix
            - 0.18 * glance
            - 0.269 * gather
            + 0.267 * sign
            - 0.22 * seal
            + 0.31 * recoil
            - 0.087 * wave
            + 0.112 * again
            + 0.214 * surrender,
        ),
    )
    key(
        "Ties",
        Q(
            X,
            0.148 * pace
            + 0.262 * abs(pace)
            + 0.19 * gather
            + 0.319 * lift
            + 0.171 * sign
            + 0.236 * seal
            + 0.41 * recoil
            + 0.186 * present
            + 0.279 * surrender,
        )
        @ Q(
            Y,
            0.186 * pace
            + 0.133 * glance
            + 0.336 * gather
            - 0.279 * sign
            - 0.399 * seal
            + 0.192 * return_hand
            + 0.421 * recoil
            - 0.154 * guard
            - 0.206 * present
            + 0.217 * pause,
        ),
    )
    key(
        "Shawl",
        Q(
            X,
            0.079 * abs(pace)
            + 0.12 * mix
            + 0.069 * gather
            + 0.247 * sign
            + 0.12 * seal
            + 0.232 * recoil
            + 0.093 * wave
            + 0.214 * surrender,
        ),
    )
    key(
        "Etui",
        Q(
            X,
            -0.162 * abs(pace)
            + 0.103 * pace
            - 0.12 * mix
            - 0.121 * gather
            - 0.197 * lift
            - 0.164 * sign
            - 0.187 * seal
            - 0.192 * recoil
            - 0.154 * present
            - 0.261 * surrender,
        )
        @ Q(
            Y,
            0.133 * pace
            - 0.126 * gather
            + 0.086 * lift
            + 0.113 * sign
            - 0.116 * seal
            + 0.194 * recoil
            + 0.099 * surrender,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.184, 0.423, 0.693, 0.953) if side > 0 else 0
        foot = (
            h
            + Y * (side * 0.122 * stride * cos(p) - 0.23 * step)
            + Z * (0.072 * max(0, side * pace) ** 2 + 0.254 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, foot - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.142 * side * stride * cos(p)
                - 0.21 * step
                + 0.083 * lift
                - 0.136 * seal
                - 0.087 * guard
                - 0.123 * surrender,
            )
            @ Q(
                Y,
                -side
                * (0.061 * abs(pace) + 0.06 * lift + 0.087 * seal + 0.132 * surrender),
            )
            @ Q(
                Z,
                0.126 * gather
                - 0.131 * sign
                - 0.157 * seal
                + 0.124 * recoil
                - 0.085 * present,
            ),
        )
    # Hold the copper against the ribs. Arm and flasks move as a unit.
    key("Arm.-1")
    key("Forearm.-1")
    key("Hand.-1")
    key("Implement")
    arm = Q(
        Y,
        -0.138 * abs(pace)
        - 0.246 * mix
        - 0.118 * glance
        - 0.493 * gather
        - 0.864 * lift
        - 0.237 * sign
        - 0.186 * seal
        - 0.311 * return_hand
        - 0.319 * recoil
        - 0.307 * guard
        - 0.561 * present
        - 0.064 * wave
        + 0.112 * again
        - 0.233 * pause
        - 0.223 * surrender,
    ) @ Q(
        X,
        0.284 * pace
        - 0.34 * mix
        - 0.138 * catch
        + 0.207 * gather
        - 0.598 * lift
        - 0.973 * sign
        - 0.51 * seal
        - 0.236 * return_hand
        + 0.154 * recoil
        - 0.512 * guard
        - 0.637 * present
        - 0.136 * wave
        - 0.029 * again
        - 0.204 * pause
        + 0.148 * surrender,
    )
    fore = Q(
        Z,
        -0.246 * mix
        + 0.144 * catch
        - 0.219 * lift
        - 0.094 * sign
        - 0.112 * seal
        + 0.073 * return_hand
        - 0.282 * guard
        + 0.159 * present
        + 0.126 * wave
        - 0.163 * again,
    ) @ Q(
        X,
        -0.128 * pace
        - 0.626 * mix
        + 0.194 * catch
        - 0.086 * gather
        - 1.261 * lift
        - 0.171 * sign
        - 0.026 * seal
        - 0.193 * return_hand
        - 0.21 * recoil
        - 0.58 * guard
        - 0.924 * present
        - 0.151 * wave
        - 0.117 * again
        - 0.42 * pause
        + 0.137 * surrender,
    )
    palm = Q(
        Y,
        0.227 * mix
        - 0.196 * catch
        + 0.246 * lift
        + 0.277 * sign
        - 0.11 * seal
        + 0.318 * guard
        - 0.267 * wave
        + 0.289 * again
        + 0.181 * surrender,
    ) @ Q(
        X,
        -0.293 * mix
        + 0.326 * catch
        + 0.331 * gather
        - 0.442 * lift
        + 0.152 * sign
        + 0.318 * seal
        - 0.114 * return_hand
        + 0.169 * recoil
        - 0.459 * guard
        - 0.837 * present
        + 0.132 * wave
        - 0.141 * again
        + 0.292 * pause
        + 0.19 * surrender,
    )
    key("Arm.1", arm)
    key("Forearm.1", fore)
    key("Hand.1", palm)
    for j in range(5):
        flex = (
            0.11 * pace
            + 0.232 * mix * sin(4 * p + j * 0.68)
            + 0.257 * catch
            + 0.427 * gather
            - 0.302 * lift
            + 0.651 * seal
            + 0.418 * guard
            - 0.174 * present
            + 0.219 * wave
            - 0.176 * again
            + 0.561 * pause
            + 0.216 * surrender
        )
        bend_digit = Q(X, flex * (0.326 if j == 0 else 0.823 + 0.053 * j)) @ Q(
            Y, (j - 2) * (0.049 * lift + 0.046 * sign + 0.082 * present + 0.039 * mix)
        )
        key("Write." + str(j), bend_digit)
        if j == 2:
            start = rig.data.bones["Write.2"].head_local
            point = start + bend_digit @ (tip - start)
    a, e, w, c = arms[1]
    source = (
        hip
        + shift
        + spine @ (a - hip + arm @ (e - a + fore @ (w - e + palm @ (point - w))))
    )
    impact = V((0, -1.53, 1.089))
    frame = 64 * t
    flourish = beat("Attack", 19 / 64, 35 / 64, 43 / 64, 51 / 64)
    visibility = beat("Attack", 19 / 64, 24 / 64, 37 / 64, 44 / 64)
    stamp = beat("Attack", 32 / 64, 35 / 64, 43 / 64, 51 / 64)

    def stroke(u):
        r = u * flourish
        sweep = source.lerp(impact, r)
        return sweep + sin(pi * r) * (
            X * (0.203 * cos(tau * r) + 0.157 * sign)
            + Z * (0.246 * sin(tau * r) - 0.129 * sign)
            - Y * 0.137
        )

    def animate(label, pos, q, scale):
        key(label, q, pos - hip - shift)
        bone = rig.pose.bones[label]
        bone.scale = V([max(0.0001, v) for v in scale])
        bone.keyframe_insert("scale", frame=round(t * counts[name]))

    for i in range(15):
        start = stroke(i / 15)
        d = stroke((i + 1) / 15) - start
        q = (-Y).rotation_difference(d) if d.length > 1e-5 else Q()
        width = visibility * (1 + 0.211 * sin(26 * t + i))
        animate(
            "Script." + str(i),
            hip.lerp(start, ease(visibility * 64)),
            q,
            (width, d.length * 10 * ease(visibility * 64), width),
        )
    animate(
        "Seal",
        hip.lerp(impact, ease(stamp * 58)),
        Q(Y, (1 - stamp) * 2.13) @ Q(X, 0.181 * stamp),
        (stamp, stamp, stamp),
    )


bake(rig, tuple(counts.values()), pose)
