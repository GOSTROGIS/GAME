"""Kell Oren, hay measurer. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/kell_oren"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Kell Oren" and len(body.data.vertices) == 16915
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((-0.021, 0, 0.985))
face = V((0.036, -0.038, 1.727))
grip = V((0.364, -0.29, 1.074))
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
joint("Spine", hip, V((0, 0, 1.531)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.138, side * 0.059, 0.125))
    start = hip + X * 0.108 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.117
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}
# The scan has a web between basket, elbow and fork. Keep the rig but
# give each arm its own continuous silhouette, with space between props.
for side in (-1, 1):
    s = "." + str(side)
    shoulder = V((0.017 + 0.186 * side, 0, 1.476 + 0.018 * side))
    if side > 0:
        elbow = V((0.358, 0.043, 1.205))
        wrist = grip + V((0.038, 0.063, 0.018))
        contact = grip
    else:
        elbow = V((-0.386, 0.001, 1.229))
        wrist = V((-0.207, -0.118, 1.048))
        contact = wrist + V((0.074, -0.037, 0.044))
    arms[side] = shoulder, elbow, wrist, contact
    joint("Arm" + s, shoulder, elbow, "Spine")
    joint("Forearm" + s, elbow, wrist, "Arm" + s)
    joint("Hand" + s, wrist, contact, "Forearm" + s)
joint("Implement", grip, grip + Z * 0.364, "Hand.1")
basket = V((-0.298, 0.04, 0.91))
joint("Willow", basket + Z * 0.171, basket - Z * 0.116, "Root")
joint("Hay", basket + Z * 0.036, basket + Z * 0.268, "Willow")
joint("Sash", V((-0.201, -0.067, 1.032)), V((-0.213, -0.063, 0.619)), "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(870)
front = paint("Sheaves", folder / "march-concepts/kell_oren.webp")
back = paint("Rick shadow", folder / "march-back-paintings/kell_oren-rear.webp")
# Rough flax and sun-worn skin retain the painted value range under
# the courtyard key. Avoid a second, glossy highlight on the nose.
for paintmat in (front, back):
    shader = paintmat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.899
    shader.inputs["Specular IOR Level"].default_value = 0.194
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
    d = (v - mid) * 2.212
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x += -0.0045 * ease((0.044 - abs(x)) / 0.039) * (
        1 - ease((-z - 0.043) / 0.064)
    ) + 0.0114 * ease((abs(x) - 0.033) / 0.032)
    y -= 0.008 * ease((y - 0.023) / 0.023)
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
    coords = Path(tmp) / "kelloren.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "kell_oren",
        rig,
        b,
        front,
        face,
        0.171,
        -0.055,
        1,
        False,
        0.542,
        0.00346,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.357, 0.287, 0.244), 0.72),
    ("Hazel", (0.058, 0.031, 0.014), 0.47),
    ("Lid rose", (0.207, 0.097, 0.071), 0.804),
    ("Shadowed sienna", (0.203, 0.121, 0.097), 0.879),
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
# Pale, clean-shaven, long-faced. The dishevelled ochre curls leave the
# visible ear uncovered and project beyond the nape on the reverse.
curls = [
    material("Wheat", rgb)
    for rgb in [
        (0.052, 0.026, 0.013),
        (0.083, 0.039, 0.019),
        (0.134, 0.063, 0.031),
        (0.232, 0.133, 0.066),
        (0.345, 0.216, 0.114),
    ]
]
rose = material("Cracked lip", (0.252, 0.111, 0.078))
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

    tube(brow, lambda t: 0.0005 + 0.0029 * sin(2.92 * t), curls[0], 22)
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

    b.grid("Temple", temple, 7, 9, skin)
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
for i in range(107):
    base = i * tau / 107
    phase = rng.uniform(0, tau)
    twist = rng.uniform(-0.62, 0.76)
    lift = rng.uniform(0.002, 0.019)

    def tendril(t):
        a = base + twist * t + 0.184 * cos(10 * t + phase)
        angle = 0.118 + t * (1.627 - 0.819 * cos(base) + 0.223 * sin(phase))
        r = (0.084 + 0.009 * cos(15 * t + phase) + lift * sin(pi * t)) * sin(angle)
        return loc(
            r * sin(a) - 0.012 * (1 - t),
            -0.021 + (r + 0.013) * cos(a) - 0.027 * t * t,
            0.011
            + 0.112 * cos(angle)
            + 0.01 * sin(13 * t + phase)
            + lift * sin(pi * t),
        )

    tube(tendril, lambda t: 0.0003 + 0.0068 * sin(t * pi), curls[i % 3], 20)
    for k in (-1, 1):
        tube(
            lambda t: tendril(t)
            + 0.006 * up * sin(13 * t + phase)
            + k * 0.005 * (right * cos(12 * t) + forward * sin(12 * t)),
            lambda t: 0.00014 + 0.00116 * sin(pi * t),
            curls[rng.choice([2, 2, 3, 4])],
            22,
        )
for i in range(20):
    phase = rng.uniform(0, tau)
    drift = rng.uniform(-0.039, 0.068)

    def fringe(t):
        return loc(
            -0.049 + drift + 0.06 * t + 0.008 * cos(9 * t + phase),
            0.061 + 0.029 * t + 0.011 * cos(14 * t + phase),
            0.095 - 0.042 * t + 0.014 * cos(8 * t + phase),
        )

    tube(fringe, lambda t: 0.0038 * (1 - 0.904 * t), curls[i % 4], 17)
b.bone = "Spine"


# A continuous nape, tapering below the jaw and broadening at the
# clavicles. Form the two sternomastoid ridges in the surface itself.
def throat(t, v):
    a = t * tau
    z, w, d = [
        (1.47, 0.138, 0.089),
        (1.506, 0.113, 0.082),
        (1.546, 0.084, 0.071),
        (1.58, 0.062, 0.061),
        (1.61, 0.054, 0.054),
        (1.637, 0.052, 0.057),
        (1.672, 0.063, 0.067),
        (1.712, 0.064, 0.064),
    ][round(v * 7)]
    cords = 0.004 * exp(-(((abs(sin(a)) - 0.188 - 0.48 * v) / 0.154) ** 2))
    return V(
        (
            0.022 + 0.012 * v + (w + cords) * sin(a),
            -0.009 - 0.022 * v - (d + cords) * cos(a),
            z,
        )
    )


cloth(
    throat, 44, 7, front, lambda t, v: (0.494 + 0.019 * sin(t * tau), 0.847 + 0.039 * v)
)
hay = [
    material("Straw", rgb)
    for rgb in [
        (0.118, 0.063, 0.028),
        (0.209, 0.117, 0.054),
        (0.302, 0.174, 0.077),
        (0.429, 0.296, 0.151),
    ]
]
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
            (0.158, 0.055, 0.057, -0.008),
            (0.191, 0.047, 0.049, -0.018),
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
            0.431 + 0.081 * side + 0.019 * sin(t * tau),
            (0.046 if side < 0 else 0.091) + 0.063 * v,
        ),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix
    # Thin hand-tied reeds fan to the outside both above and below the
    # two bindings, with the boot continuing up inside the gaiter.
    top = legs[suffix][1]

    def gaiter(t, v):
        a = tau * t
        r = 0.076 + 0.016 * cos(tau * v) - 0.006 * v
        # Keep the gaiter centred on the ankle pivot while walking.
        return (base + Z * 0.125).lerp(top, 0.995 * v) + V(
            (
                r * sin(a),
                -r * cos(a),
                0.0031 * sin(9 * a + 1.3 * side) + 0.002 * sin(14 * a - v),
            )
        )

    cloth(
        lambda t, v: gaiter(t, 0.092 + 0.838 * v),
        60,
        18,
        front,
        lambda t, v: (0.421 + 0.071 * side + 0.023 * sin(t * tau), 0.161 + 0.119 * v),
    )
    # The tied bundles have broken to different lengths. Let them spring
    # clear of the boot at the front, and turn in at the inside ankle.
    field = random.Random(951 + side)
    for j in range(64):
        u = (j + field.uniform(-0.34, 0.34)) / 64
        lo = rng.uniform(0.054, 0.139)
        hi = rng.uniform(0.019, 0.087)
        drift = rng.uniform(-0.049, 0.047)

        lo = lo * 1.37 - 0.065 + 0.031 * cos(5 * tau * u + side)
        hi = hi * 1.79 - 0.081 + 0.028 * sin(7 * tau * u - side)
        sweep = field.uniform(-0.088, 0.083)
        outer = 1 - 0.79 * max(0, -side * sin(tau * u))
        flex = field.uniform(0.006, 0.05) * outer
        kink = field.uniform(-0.01, 0.013)

        def straw(t):
            v = -lo + t * (1 + hi + lo)
            s = max(0, (0.25 - v) / 0.37)
            top = max(0, (v - 0.79) / 0.295)
            a = tau * (
                u + drift * t + sweep * s * s + 0.016 * sin(9 * t + j) * sin(pi * t)
            )
            normal = V((sin(a), -cos(a), 0))
            slip = V((cos(a), sin(a), 0))
            return (
                gaiter(a / tau, v)
                + normal
                * (0.005 + flex * s**1.54 + 0.016 * top**2 + 0.0031 * sin(9 * t + j))
                + slip * kink * max(0, s - 0.47)
            )

        shade = hay[rng.randrange(4)]
        width = field.uniform(0.0021, 0.0038)
        tube(
            straw,
            lambda t: width
            * (0.921 + 0.14 * sin(12 * t + j) - 0.375 * cos(pi * t) ** 10),
            shade,
            20,
        )
        if j % 4 == 0:
            tube(
                lambda t: straw(0.156 * t)
                + V((0.006 * cos(3 * t + j), 0.012 * sin(j + t), -0.017))
                * (1 - t) ** 2,
                lambda t: 0.00036 + 0.00089 * t,
                hay[j % 3],
                7,
            )
    # Fine chaff and bent splints emerge from beneath the lower tie.
    for j in range(39):
        a = tau * ((j + field.random()) / 39)
        sidewind = field.uniform(-0.341, 0.301)
        reach = field.uniform(0.089, 0.179)
        length = field.uniform(0.012, 0.053) * (1 - 0.742 * max(0, -side * sin(a)))

        def blade(t):
            phi = a + sidewind * t + 0.035 * sin(t * 5 + j)
            return (
                gaiter(phi / tau, 0.294 - reach * t / 0.393)
                + V((sin(phi), -cos(phi), 0)) * (0.0073 + length * t * t)
                + Z * (0.005 * sin(11 * t + j))
            )

        tube(blade, lambda t: 0.00199 * (1 - 0.936 * t * t), field.choice(hay), 13)
    for v in (0.262, 0.749):
        for j in range(3):
            tube(
                lambda t: gaiter(t, v + 0.027 * j)
                + V(
                    (
                        0.012 * sin(t * tau),
                        -0.012 * cos(t * tau),
                        0.006 * sin(j + t * tau),
                    )
                ),
                0.0054,
                knot if j != 1 else hemp,
                32,
            )
        sphere(
            gaiter(0.134 * side, v) + V((0.012 * side, -0.009, 0)),
            (0.013, 0.011, 0.016),
            wood,
            11,
        )
        # Loose ends of the twisted binding, knotted on the outside.
        anchor = gaiter(0.134 * side, v) + V((0.012 * side, -0.009, 0.002))
        tangent = V((0.667 * side, 0.745, 0))
        outward = V((0.745 * side, -0.667, 0))
        for j in range(2):

            def loop_end(t):
                p = tau * t
                return (
                    anchor
                    + tangent * (0.029 * sin(p) + 0.014 * j)
                    + Z * (0.014 * cos(p) - 0.002)
                    + outward * (0.008 + 0.011 * sin(2 * p + j))
                )

            tube(loop_end, 0.0037, hemp if j else knot, 24)
        for j in range(3):
            distance = (0.105 if v < 0.5 else 0.072) * field.uniform(0.61, 1.23)

            def tail(t):
                return (
                    anchor
                    + outward * (0.041 * t + 0.016 * sin(pi * t))
                    + tangent * (0.038 * (j - 1) * t + 0.009 * sin(7 * t + j) * t)
                    - Z * (distance * t)
                )

            for k in range(2):
                tube(
                    lambda t: tail(t)
                    + 0.0022
                    * (outward * sin(26 * t + pi * k) + tangent * cos(26 * t + pi * k)),
                    lambda t: 0.00247 * (1 - 0.42 * t),
                    hemp if k else knot,
                    24,
                )
            for k in range(5):
                tube(
                    lambda t: tail(1)
                    + outward * 0.014 * sin(k) * t
                    + tangent * 0.017 * cos(k * 3) * t
                    - Z * t * (0.014 + 0.009 * sin(k)),
                    lambda t: 0.0013 * (1 - 0.92 * t),
                    hay[k % 4],
                    6,
                )
    sphere(top - Z * 0.032, (0.068, 0.067, 0.079), knot, 17)
    b.bone = "Thigh" + suffix
    start, knee, ankle = legs[suffix]

    def trouser(u, v):
        a = tau * u
        p = knee.lerp(start, -0.086 + 1.183 * v)
        r = (
            0.078
            + 0.018 * v
            + 0.009 * sin(a * 7 + 4 * v)
            + 0.012 * sin(36 * v + 3 * cos(a)) * (1 - v)
            + 0.012 * sin(v * pi)
        )
        return p + V((r * sin(a), -r * cos(a), 0.013 * sin(4 * a + v * 7)))

    cloth(
        trouser,
        43,
        34,
        back,
        lambda t, v: (0.507 - 0.076 * side + 0.042 * sin(t * tau), 0.312 + 0.328 * v),
    )
    for h in (0.02, 0.058):
        tube(lambda t: trouser(t, h), 0.007, knot, 33)
    b.grid("Cuff", lambda t, v: trouser(t, 0).lerp(knee - Z * 0.036, v), 39, 5, night)
# Lean chest and a drawstring neck opening. The sleeveless waistcoat
# is tailored at the back with a centre seam and a diagonal carrying strap.
b.bone = "Spine"


def vest(t, v):
    a = t * tau
    x, y, z = [
        (0.143, 0.121, 0.91),
        (0.157, 0.125, 1.032),
        (0.149, 0.117, 1.115),
        (0.171, 0.122, 1.173),
        (0.151, 0.106, 1.229),
        (0.167, 0.120, 1.352),
        (0.185, 0.12, 1.435),
        (0.184, 0.086, 1.507),
        (0.102, 0.072, 1.554),
        (0.058, 0.052, 1.556),
    ][round(v * 9)]
    crease = 0.006 * sin(13 * a + sin(14 * v)) + 0.003 * cos(6 * pi * v + 3 * a)
    return V(
        (
            -0.017 + 0.043 * v + (x + crease) * sin(a),
            -(y + crease) * cos(a),
            z + 0.011 * cos(6 * a + v * 9),
        )
    )


cloth(vest, 66, 9, back, lambda t, v: (0.51 + 0.051 * sin(t * tau), 0.648 + 0.202 * v))


# Open collar, two uneven lapels and three folds of linen converging
# on a small loose knot. Nothing spans straight across the throat.
def shirt(t, v):
    return V(
        (
            0.015 + (t - 0.5) * 0.132 * (1 - v),
            -0.088 - 0.045 * v + 0.003 * sin(19 * t),
            1.524 - 0.153 * v + 0.017 * cos(t * pi) * (1 - v),
        )
    )


cloth(shirt, 24, 12, front, lambda t, v: (0.483 + 0.018 * t, 0.832 - 0.023 * v))
for side in (-1, 1):

    def lapel(t, v):
        return shirt(0.5 + 0.5 * side, v) + V(
            (0.035 * t * side, -0.009 * sin(t * pi) - 0.01, 0.012 * t)
        )

    cloth(lapel, 6, 19, back, lambda t, v: (0.468 + 0.026 * t, 0.842 - 0.085 * v))
    tube(lambda t: lapel(0.009, t), 0.0029, knot, 15)

    def tip(t, v):
        w = 0.052 + 0.022 * t - 0.014 * v
        return V(
            (
                0.021 + side * w,
                -0.065 - 0.053 * v - 0.012 * sin(t * pi),
                1.584 - 0.027 * t - v * (0.056 + 0.043 * t) + 0.009 * side,
            )
        )

    cloth(tip, 13, 15, front, lambda t, v: (0.38 + 0.019 * t, 0.807 - 0.023 * v))
    tube(lambda t: tip(t, 1), 0.0026, hemp, 15)
for j in range(3):

    def twist(t, v):
        a = tau * t
        depth = 0.065 - 0.003 * j + 0.013 * v + 0.004 * sin(7 * a + j)
        return V(
            (
                0.021 + (depth + 0.014) * sin(a),
                -0.017 - (depth + 0.033 * max(0, cos(a))) * cos(a),
                1.546
                + 0.012 * j
                - 0.031 * max(0, cos(a))
                - 0.028 * max(0, cos(a)) ** 5
                + 0.007 * sin(3 * a + j)
                + 0.022 * v,
            )
        )

    cloth(
        twist,
        57,
        6,
        front,
        lambda t, v: (0.369 + 0.021 * sin(tau * t), 0.789 + 0.017 * v + 0.006 * j),
    )
    tube(lambda t: twist(t, 0.067), 0.0023, hemp, 48)
sphere(V((0.018, -0.125, 1.497)), (0.018, 0.014, 0.017), hemp, 15)
for side in (-1, 1):

    def end(t, v):
        return V(
            (
                0.019 + 0.011 * (t - 0.5) + 0.016 * v * side,
                -0.124 - 0.019 * sin(v * pi),
                1.496 - 0.064 * v + 0.013 * side * v,
            )
        )

    cloth(end, 5, 11, front, lambda t, v: (0.365 + 0.01 * t, 0.814 - 0.028 * v))
for i in range(5):
    sphere(
        V((0.009, -0.123 - 0.005 * cos(i), 1.184 + 0.037 * i)),
        (0.008, 0.006, 0.008),
        brass,
        10,
    )
for i in range(2):
    tube(
        lambda t: V(
            (0.003 + 0.013 * t + 0.007 * i, 0.119 - 0.022 * t, 1.149 + 0.357 * t)
        ),
        0.0028,
        knot,
        19,
    )


def waist(t, v):
    return vest(t, 2 / 9) + V(
        (
            0.007 * sin(tau * t),
            -0.007 * cos(tau * t),
            0.052 * v - 0.024 + 0.011 * cos(t * tau),
        )
    )


cloth(
    waist, 62, 6, back, lambda t, v: (0.511 + 0.063 * sin(t * tau), 0.666 + 0.014 * v)
)
for j in range(3):
    tube(
        lambda t: waist(t, 0.2 + 0.266 * j + 0.093 * sin(12 * t + j)),
        0.0072,
        hay[2] if j % 2 else hemp,
        49,
    )
loop(V((0.037, -0.139, 1.113)), X * 0.022, Z * 0.019, 0.0047, wood)
b.bone = "Root"
for j in (-1, 1):
    tube(
        lambda t: V(
            (
                0.047 + 0.026 * j * sin(t * pi) + 0.018 * t,
                -0.139 - 0.047 * t - 0.016 * sin(7 * t),
                1.122 - 0.192 * t + 0.021 * j * t,
            )
        ),
        0.0057,
        hemp,
        18,
    )


def strap(t, v):
    angle = v * pi
    return V(
        (
            -0.212 + 0.339 * sin(angle) + 0.036 * (t - 0.5),
            -0.126 * cos(angle) * (0.91 + 0.34 * sin(angle)),
            1.058 + 0.484 * sin(angle),
        )
    )


cloth(strap, 6, 48, back, lambda t, v: (0.462 + 0.023 * t, 0.685 + 0.061 * v))
for edge in (0, 1):
    tube(lambda t: strap(edge, t), 0.0023, wood, 45)
for t in (0.178, 0.731):
    loop(
        strap(0.5, t),
        X * 0.027,
        (strap(0.5, t + 0.015) - strap(0.5, t)).normalized() * 0.021,
        0.0035,
        brass,
        17,
    )
# The kerchief hangs from its own pivot below the rim of the basket.
b.bone = "Sash"
for j in range(3):

    def kerchief(t, v):
        return V(
            (
                -0.151 - 0.087 * t - 0.048 * v + 0.003 * j,
                -0.086 - 0.068 * v - 0.027 * sin(12 * t + j),
                1.077 - (0.366 + 0.048 * j) * v + 0.015 * sin(19 * t) * v**3,
            )
        )

    cloth(kerchief, 18, 22, front, lambda t, v: (0.352 + 0.026 * t, 0.517 - 0.086 * v))
    tube(lambda t: kerchief(t, 1), 0.0024, knot, 19)
# Wicker bends under the weight of the loose sample. Warp and weft
# alternate on either side of the stays. The rim carries the strap.
b.bone = "Willow"


def willow(t, v, extra=0):
    a = t * tau
    return basket + V(
        (
            (0.092 + 0.033 * v + extra) * sin(a) - 0.036 * v,
            -(0.11 + 0.039 * v + extra) * cos(a),
            0.229 * (v - 0.5) + 0.021 * sin(a),
        )
    )


cloth(
    lambda t, v: willow(t, v, -0.005),
    36,
    18,
    back,
    lambda t, v: (0.636 + 0.04 * sin(t * tau), 0.491 + 0.064 * v),
)
b.grid(
    "Woven bottom", lambda t, u: willow(t, 0).lerp(basket - Z * 0.113, u), 36, 5, knot
)
for i in range(22):
    tube(lambda t: willow(i / 22, t), 0.0048, knot, 11)
for i in range(16):
    v = 0.017 + i * 0.063
    tube(
        lambda t: willow(t, v, 0.004 * cos(tau * 11 * t + pi * i)),
        0.006,
        hay[i % 3],
        66,
    )
for v in (0.01, 0.973, 1):
    tube(lambda t: willow(t, v), 0.008, hemp, 38)
for u in (0, 0.5):
    p = willow(u, 1)
    q = strap(0.5, u * 2)
    tube(lambda t: p.lerp(q, t) + Z * 0.038 * sin(t * pi), 0.012, knot, 10)
    loop(q, X * 0.018, Z * 0.021, 0.005, brass, 19)
b.bone = "Hay"
sphere(basket + V((-0.031, 0, 0.092)), (0.117, 0.138, 0.054), hay[0], 22)
for j in range(95):
    a = rng.uniform(0, tau)
    base = basket + V((-0.034 + 0.103 * sin(a), 0.118 * cos(a), 0.077))
    dx = V((sin(a), cos(a), 0))
    spread = rng.uniform(0.017, 0.106)
    height = rng.uniform(0.068, 0.184)

    def hayseed(t):
        return (
            base
            + dx * (spread * t * t + 0.006 * sin(12 * t + j))
            + Z * (height * t - 0.041 * t**4)
        )

    tube(hayseed, lambda t: 0.0036 * (1 - 0.78 * t), hay[j % 4], 9)
    if j % 3 == 0:
        tube(
            lambda t: hayseed(0.76 + 0.24 * t),
            lambda t: 0.0041 * sin(t * pi),
            hay[2],
            6,
        )
linen = material("Flax", (0.312, 0.223, 0.152))
for side in (-1, 1):
    s = "." + str(side)
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder
        + V(
            (
                0.064 * sin(pi * v) * sin(t * tau),
                0.062 * sin(pi * v) * cos(t * tau),
                0.063 * cos(pi * v),
            )
        ),
        31,
        17,
        back,
        lambda t, v: (0.619 + 0.018 * sin(t * tau), 0.786 - 0.018 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.056
            + 0.021 * sin(v * pi)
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
        lambda t, v: (0.612 + 0.049 * v + 0.013 * sin(t * tau), 0.792 - 0.053 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        back,
        lambda t, v: (0.622 + 0.016 * sin(t * tau), 0.782 + 0.009 * v),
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
        lambda t, v: (0.349 + 0.04 * v + 0.009 * sin(t * tau), 0.68 - 0.044 * v),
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
# Landmarked open hand at the waist and a wrapped version of the
# hanging hand on the painted fork. Preserve individual finger lengths.
hands = json.loads((source / "hand-landmarks.json").read_text())
b.bone = "Hand.-1"
wrist = arms[-1][2]
lm = hands["-1"]
knuckles = [
    wrist + V((2.305 * (u - lm[0][0]), d * 2.41, 2.305 * (lm[0][1] - v)))
    for u, v, d in lm
]
sphere(wrist + V((0.026, -0.014, 0.019)), (0.043, 0.029, 0.045), flesh, 17)
for j in range(5):
    row = knuckles[1 + 4 * j : 5 + 4 * j]
    for i, p in enumerate(row):
        rad = (0.013 - 0.0009 * j) * (1 - 0.068 * i)
        sphere(p, (rad, rad, rad), flesh, 11)
        if i < 3:
            tube(
                lambda t: p.lerp(row[i + 1], t),
                lambda t: rad * (1 - 0.071 * t),
                flesh,
                6,
            )
        else:
            sphere(p - Y * 0.007, (0.006, 0.003, 0.005), pink, 11)
b.bone = "Hand.1"
wrist = arms[1][2]
sphere(wrist, (0.033, 0.035, 0.034), flesh, 17)
sphere(grip + V((0.033, 0.023, 0.003)), (0.029, 0.043, 0.048), flesh, 19)
for i in range(4):
    row = hands["1"][5 + 4 * i : 9 + 4 * i]
    length = 2.45 * sum((V(q) - V(p)).length for p, q in zip(row, row[1:]))

    def finger(t):
        ang = 0.078 - t * length / 0.036
        return grip + V(
            (
                0.034 * cos(ang) + 0.009 * (1 - t),
                0.035 * sin(ang),
                0.031 - 0.021 * i + 0.004 * sin(pi * t) - 0.006 * t,
            )
        )

    tube(finger, lambda t: 0.012 - 0.001 * i - 0.002 * t, flesh, 15)
    sphere(finger(0.98), (0.009, 0.009, 0.009), flesh, 11)
    sphere(finger(0.964) - Y * 0.006, (0.006, 0.004, 0.005), pink, 10)
    sphere(finger(0.328), (0.012, 0.012, 0.011), flesh, 10)
tube(
    lambda t: grip + V((0.039 - 0.074 * t, 0.031 - 0.038 * t * t, 0.011 + 0.032 * t)),
    lambda t: 0.016 - 0.006 * t,
    flesh,
    11,
)
sphere(grip + V((-0.035, -0.007, 0.044)), (0.01, 0.011, 0.011), flesh, 11)
b.bone = "Implement"
# The painted measure has a broad U-shaped crown and a full column
# of dark counting cuts. Keep an oak rim above the last division.
origin = grip - Z * grip.z


def stave(t, v):
    a = t * tau
    r = 0.023 + 0.004 * v + 0.001 * sin(6 * a)
    return origin + Z * (1.221 * v) + r * (X * cos(a) + Y * sin(a))


cloth(
    stave, 20, 36, back, lambda t, v: (0.309 + 0.006 * sin(t * tau), 0.077 + 0.559 * v)
)
b.grid("Heel", lambda t, v: stave(t, 0).lerp(origin, v), 20, 3, knot)
for i in range(15):
    z = 0.433 + 0.048 * i
    tube(
        lambda t: origin
        + V(
            (
                0.026 * sin(pi * (t - 0.5)),
                -0.026 * cos(pi * (t - 0.5)),
                z + 0.002 * sin(i),
            )
        ),
        0.0042,
        night,
        12,
    )
    tube(
        lambda t: origin
        + V((0.026 * sin(pi * (t - 0.5)), 0.026 * cos(pi * (t - 0.5)), z)),
        0.003,
        night,
        12,
    )
for z in (0.099, 1.152):
    loop(origin + Z * z, X * 0.026, Y * 0.026, 0.0045, iron)
for side in (-1, 1):

    def tine(t):
        return origin + V(
            (
                side * (0.089 * ease(t / 0.343) + 0.023 * t),
                0.005 * sin(pi * t),
                1.183 + 0.318 * t,
            )
        )

    tube(tine, lambda t: 0.026 - 0.011 * t, wood, 19)
    sphere(tine(1), (0.015, 0.015, 0.009), hemp, 11)
    for i in range(4):
        a = tau * i / 4
        tube(
            lambda t: tine(t) + (X * cos(a) + Y * sin(a)) * (0.026 - 0.011 * t),
            0.00127,
            hemp if i % 3 else knot,
            15,
        )
sphere(origin + Z * 1.201, (0.042, 0.03, 0.035), wood, 16)
finish(body, rig, None)
# Reweight creases to the knee bend. The belt and the upper vest flex
# with the waist while the strap drapes from the moving shoulder.
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    # The frayed stalks brush the boot as the shin bows forward.
    # Ease the loose ends onto the planted boot below the ankle.
    if name.startswith("Shin.") and z < 0.181:
        weight = 0.47 * ease((0.181 - z) / 0.117)
        bind(v, {name: 1 - weight, "Foot" + name[4:]: weight})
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
counts = dict(Idle=102, Move=36, Attack=64, Hit=18, Victory=76, Yield=52)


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
    breath = sin(p) * (name == "Idle")
    pace = sin(p) * walk
    count = beat("Idle", 0.083, 0.278, 0.398, 0.638)
    look = beat("Idle", 0.388, 0.713, 0.739, 0.989)
    raise_fork = beat("Attack", 0.043, 0.181, 0.678, 0.958)
    first = beat("Attack", 0.179, 19 / 64, 0.321, 0.455)
    doubt = beat("Attack", 0.307, 0.429, 0.448, 0.574)
    reach = beat("Attack", 0.428, 37 / 64, 0.629, 0.829)
    recoil = beat("Attack", 0.619, 0.728, 0.749, 0.945)
    blow = beat("Hit", 0, 0.178, 0.27, 0.72)
    sag = beat("Hit", 0.192, 0.342, 0.438, 0.974)
    check = beat("Victory", 0.033, 0.238, 0.34, 0.573)
    check_again = beat("Victory", 0.339, 0.531, 0.61, 0.827)
    pride = beat("Victory", 0.546, 0.935)
    fold = beat("Yield", 0.048, 0.763)
    settle = beat("Yield", 0.343, 0.979)
    shift = V(
        (
            0.039 * pace
            + 0.015 * breath
            - 0.033 * raise_fork
            + 0.068 * reach
            + 0.041 * blow
            + 0.052 * fold,
            0.037 * raise_fork
            - 0.114 * first
            - 0.189 * reach
            + 0.071 * blow
            - 0.046 * fold,
            0.011 * breath
            - 0.023 * pace**2
            + 0.014 * raise_fork
            - 0.066 * first
            - 0.121 * reach
            - 0.078 * blow
            - 0.032 * check
            - 0.013 * check_again
            + 0.016 * pride
            - 0.173 * fold,
        )
    )
    turn = (
        0.127 * pace
        + 0.032 * breath
        + 0.196 * raise_fork
        - 0.443 * first
        + 0.104 * doubt
        - 0.589 * reach
        + 0.192 * recoil
        + 0.277 * blow
        + 0.129 * check
        - 0.128 * check_again
        + 0.109 * fold
    )
    lean = (
        0.033 * pace**2
        + 0.087 * count
        - 0.046 * look
        - 0.081 * raise_fork
        + 0.173 * first
        + 0.276 * reach
        - 0.197 * blow
        + 0.199 * sag
        + 0.152 * check
        + 0.127 * check_again
        - 0.077 * pride
        + 0.331 * settle
    )
    spine = (
        Q(Z, turn)
        @ Q(X, lean)
        @ Q(
            Y,
            0.057 * pace
            - 0.101 * raise_fork
            + 0.193 * reach
            + 0.138 * blow
            + 0.156 * fold,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.096
            - 0.628 * turn
            + 0.179 * count
            + 0.376 * look
            + 0.138 * first
            + 0.19 * doubt
            - 0.126 * reach
            - 0.172 * blow
            + 0.311 * check
            - 0.274 * check_again
            + 0.096 * pride,
        )
        @ Q(
            X,
            -0.117
            + 0.272 * count
            - 0.13 * look
            + 0.062 * first
            + 0.183 * doubt
            + 0.095 * reach
            - 0.173 * blow
            + 0.237 * sag
            + 0.201 * check
            + 0.182 * check_again
            - 0.092 * pride
            + 0.198 * settle,
        )
        @ Q(
            Y,
            -0.07 * breath
            - 0.131 * doubt
            + 0.071 * first
            - 0.153 * blow
            - 0.13 * check_again
            - 0.07 * fold,
        ),
    )
    key(
        "Willow",
        Q(
            X,
            0.218 * pace
            + 0.042 * breath
            + 0.116 * first
            - 0.116 * doubt
            + 0.251 * reach
            - 0.163 * recoil
            - 0.21 * blow
            + 0.11 * settle,
        )
        @ Q(
            Y,
            0.095 * abs(pace)
            + 0.116 * first
            + 0.159 * reach
            + 0.037 * check
            + 0.144 * fold,
        ),
    )
    key(
        "Hay",
        Q(
            X,
            -0.139 * pace
            - 0.134 * first
            + 0.096 * doubt
            - 0.209 * reach
            + 0.14 * recoil
            - 0.139 * sag
            + 0.047 * breath
            + 0.073 * check
            - 0.101 * fold,
        ),
    )
    key(
        "Sash",
        Q(
            X,
            0.251 * pace
            + 0.037 * breath
            - 0.118 * raise_fork
            + 0.176 * first
            + 0.271 * reach
            - 0.091 * blow
            + 0.172 * settle,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        toe = beat("Attack", 0.287, 0.494, 0.723, 0.975) if side < 0 else 0
        foot = (
            ankle
            + Y * (0.161 * side * cos(p) * walk - 0.223 * toe)
            + Z * (0.086 * max(0, side * pace) ** 2 + 0.337 * toe * (1 - toe))
        )
        upper, lower, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
    # The first measure stops short. He re-reads the graduations and
    # steps in for a second, longer check. The butt clears his outside hip.
    pitch = (
        0.091 * pace
        + 0.032 * count
        + 0.562 * raise_fork
        + 0.511 * first
        - 0.247 * doubt
        + 0.928 * reach
        - 0.189 * recoil
        - 0.176 * blow
        + 0.183 * check
        + 0.145 * check_again
        - 0.322 * settle
    )
    bank = (
        -0.017 * breath
        + 0.104 * pace
        - 0.317 * raise_fork
        + 0.063 * doubt
        - 0.072 * reach
        + 0.192 * blow
        - 0.117 * check
        + 0.138 * check_again
        + 0.092 * settle
    )
    orientation = (
        Q(X, pitch)
        @ Q(Y, bank)
        @ Q(Z, -0.057 * pace + 0.102 * first - 0.034 * reach + 0.094 * pride)
    )
    pos = grip + V(
        (
            0.022 * pace
            + 0.042 * raise_fork
            - 0.087 * first
            - 0.235 * reach
            + 0.077 * blow
            - 0.121 * check
            + 0.077 * check_again
            - 0.12 * settle,
            -0.112 * pace
            - 0.061 * raise_fork
            - 0.229 * first
            - 0.423 * reach
            + 0.043 * blow
            - 0.115 * check
            - 0.071 * check_again
            - 0.267 * settle,
            0.086 * walk
            + 0.272 * raise_fork
            - 0.102 * first
            + 0.059 * doubt
            - 0.142 * reach
            + 0.069 * recoil
            + 0.198 * blow
            + 0.119 * check
            + 0.137 * check_again
            + 0.142 * pride
            - 0.047 * settle,
        )
    )
    if name == "Idle":
        pos = origin + orientation @ (Z * grip.z) + Z * 0.001
    pos.z = max(
        pos.z,
        (orientation @ (Z * grip.z)).z
        + 0.001
        + 0.025 * sqrt(max(0, 1 - (orientation @ Z).z ** 2)),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, e, w, c = arms[side]
        if side > 0:
            orient = orientation
            target = pos + orient @ (w - grip)
        else:
            orient = Q(
                X,
                0.086 * pace
                + 0.111 * breath
                + 0.168 * reach
                + 0.137 * check
                - 0.143 * settle,
            )
            target = (
                w
                + shift
                + V(
                    (
                        -0.046 * reach - 0.042 * blow,
                        0.082 * pace
                        + 0.162 * reach
                        - 0.116 * blow
                        - 0.143 * check
                        + 0.071 * fold,
                        0.037 * pace
                        + 0.073 * reach
                        + 0.111 * blow
                        + 0.092 * check
                        - 0.122 * settle,
                    )
                )
            )
        shoulder = hip + shift + spine @ (a - hip)
        arm, forearm, ext = solve(a, e, w, target - shoulder)
        key("Arm" + s, spine.inverted() @ arm, spine.inverted() @ ext)
        key("Forearm" + s, arm.inverted() @ forearm)
        key("Hand" + s, forearm.inverted() @ orient)
    key("Implement")


bake(rig, tuple(counts.values()), pose)
