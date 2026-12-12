"""Eris Holt, boundary walker. Run on the restored factionless studio blend."""

import bpy, bmesh, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/eris_holt"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Eris Holt" and len(body.data.vertices) == 28974
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0, 0.89))
face = V((0.023, -0.047, 1.688))
grip = V((0.424, -0.281, 1.318))
a = V((0.193, -0.007, 1.433))
e = V((0.344, -0.012, 1.169))
w = grip + V((0.037, 0.056, -0.024))
m = bmesh.new()
m.from_mesh(body.data)
# Keep the asymmetrical apron and the worn cross-body bag. Separate the
# measuring wrist from the cape and recover the hidden fall of the cloth.
remove = []
for v in m.verts:
    x, y, z = v.co
    if z > 1.593 or z < 0.292:
        remove.append(v)
        continue
    x -= 0.035
    x -= (
        0.115
        * ease((x - 0.198) / 0.19)
        * ease((z - 1.094) / 0.2)
        * ease((0.172 - y) / 0.113)
    )
    v.co = V((x, (y - 0.047) * 0.805, z))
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
    ankle = V((side * 0.141, side * 0.049, 0.125))
    start = hip + X * 0.108 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.141
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
joint("Arm.1", a, e, "Spine")
joint("Forearm.1", e, w, "Arm.1")
joint("Hand.1", w, grip, "Forearm.1")
joint("Implement", grip, grip + Z * 0.392, "Hand.1")
r = V((-0.154, -0.011, 1.45))
elbow = V((-0.291, -0.166, 1.169))
wrist = V((-0.131, -0.261, 1.173))
joint("Arm.-1", r, elbow, "Spine")
joint("Forearm.-1", elbow, wrist, "Arm.-1")
joint("Hand.-1", wrist, wrist + X * 0.092, "Forearm.-1")
for i in range(5):
    pos = V(((i - 2) * 0.115, 0.221, 0.98))
    joint("Rear drape." + str(i), pos, pos - Z * 0.422, "Root")
joint("Bearing", V((-0.09, -0.285, 1.069)), V((-0.09, -0.285, 0.867)), "Spine")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(341)
front = paint("Boundary walker", folder / "march-concepts/eris_holt.webp")
back = paint("North face", folder / "march-back-paintings/eris_holt-rear.webp")
night = material("Dark umber", (0.041, 0.019, 0.012))
iron = material("Iron", (0.065, 0.043, 0.031))
iron.metallic = 0.64
brass = material("Bright graduations", (0.384, 0.214, 0.091))
brass.metallic = 0.47
hemp = material("Thread", (0.211, 0.133, 0.076))
knot = material("Calfskin", (0.089, 0.042, 0.026))
wood = material("Oak", (0.226, 0.108, 0.047))
pale = material("Worn edge", (0.323, 0.188, 0.091))
flesh = material("Windburn", (0.337, 0.158, 0.096))
pink = material("Nails", (0.399, 0.215, 0.156))
ivy = material("Lichen", (0.14, 0.117, 0.031))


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
    # Normalize after pruning the negligible overlap at both cape seams.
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
    d = (v - mid) * 2.18
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x += 0.0092 * ease((0.047 - abs(x)) / 0.042) * ease(-z / 0.041) - 0.012 * ease(
        (abs(x) - 0.041) / 0.029
    )
    y -= 0.009 * ease((y - 0.023) / 0.023)
    fitted.append([0.5 + x, 0.5 - z, -y / 0.83])
eye_sculpt = b.eyes


def windward(mesh, **options):
    corners = [33, 133, 362, 263]
    for i in corners:
        mesh.vertices[i].co.y -= 0.00415
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00415


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "erisholt.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "eris_holt",
        rig,
        b,
        front,
        face,
        -0.154,
        -0.094,
        1,
        False,
        0.466,
        0.00375,
        landmarks=coords,
    )
portrait_mesh = bpy.data.objects["Measured portrait"].data
for l in portrait_mesh.loops:
    u, v, d = lm[l.vertex_index]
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
sphere(loc(0, -0.016, 0.004), (0.078, 0.076, 0.105), night, 31)
sphere(loc(0.035, -0.089, -0.016), (0.061, 0.062, 0.063), night, 25)
hair = [
    material("Chestnut", rgb)
    for rgb in [
        (0.028, 0.014, 0.009),
        (0.043, 0.022, 0.015),
        (0.063, 0.032, 0.018),
        (0.102, 0.055, 0.031),
        (0.175, 0.089, 0.047),
    ]
]
for side in (-1, 1):
    sphere(loc(0.074 * side, -0.004, -0.007), (0.013, 0.019, 0.032), flesh, 17)
    loop(loc(0.081 * side, -0.005, -0.006), forward * 0.012, up * 0.024, 0.0031, knot)
    loop(loc(0.081 * side, 0.001, -0.04), forward * 0.006, up * 0.011, 0.0015, brass)
    for j in range(35):
        h = j / 34
        depth = rng.uniform(-0.003, 0.004)

        def curl(t):
            a = h * 1.32 + 0.011 * (1 - t)
            sweep = t * 2.17 - 0.507
            r = 0.105 - depth + 0.0026 * sin(4 * pi * t + 19 * h)
            return loc(
                side
                * (
                    0.079 * sin(a) * cos(sweep * 0.48)
                    + 0.024 * sin(t * pi)
                    + 0.003 * sin(15 * t + 53 * h)
                ),
                0.045
                - 0.142 * t
                + 0.031 * (1 - h) * (1 - t)
                + 0.006 * sin(8 * t + 26 * h),
                r * cos(a) * cos(sweep) + 0.007 + 0.004 * sin(12 * t + 33 * h),
            )

        tube(
            curl,
            lambda t: (0.009 + 0.006 * sin(pi * t))
            * ease(t / 0.103)
            * ease((1 - t) / 0.115),
            hair[rng.choice([0, 0, 1, 2])],
            19,
        )
        for q in range(2):
            tube(
                lambda t: curl(t)
                + 0.012
                * ease(t / 0.125)
                * (right * side * sin(h * pi * 0.5) + up * cos(h * pi * 0.5))
                + 0.003 * forward * sin(29 * t + q),
                0.0012,
                hair[rng.choice([1, 2, 2, 3, 4])],
                24,
            )
    for j in range(9):
        phase = rng.uniform(0, tau)
        freq = rng.uniform(8, 18)
        drop = rng.uniform(0.095, 0.186)
        tube(
            lambda t: loc(
                side * (0.066 + 0.024 * t + 0.008 * cos(t * freq + phase)),
                0.051 - 0.038 * t + 0.012 * sin(phase + t * freq),
                0.081 - t * drop,
            ),
            lambda t: 0.003 * (1 - t) + 0.0002,
            hair[j % 4],
            24,
        )
for j in range(30):
    a0 = j * tau / 30

    def bun(t):
        a = a0 + 2.45 * t
        return loc(
            0.035 + 0.061 * sin(a) * sin(t * pi),
            -0.09 - 0.059 * cos(t * pi),
            -0.016 + 0.06 * cos(a) * sin(t * pi),
        )

    tube(bun, 0.009, hair[j % 3], 17)
    tube(
        lambda t: bun(t)
        + 0.008 * up * cos(a0 + 2.45 * t)
        + 0.008 * right * sin(a0 + 2.45 * t),
        0.0012,
        hair[3 + j % 2],
        21,
    )
b.bone = "Spine"
sphere(V((0.022, -0.024, 1.568)), (0.069, 0.071, 0.123), skin, 19)
for j in range(4):

    def scarf(t, v):
        a = tau * t
        offset = 0.021 * cos(tau * v) + 0.003 * cos(7 * a + j)
        return V(
            (
                0.015 + (0.114 + offset) * sin(a),
                -0.014 - (0.122 + offset) * cos(a),
                1.521
                + 0.019 * j
                - 0.029 * cos(a)
                - 0.024 * sin(j + a)
                + 0.023 * sin(tau * v),
            )
        )

    cloth(
        scarf,
        44,
        9,
        front,
        lambda t, v: (
            0.501 + 0.029 * sin(t * tau),
            0.785 + 0.008 * j + 0.009 * sin(v * tau),
        ),
    )
    tube(lambda t: scarf(t, 0.054), 0.0025, knot, 39)
# Full boots, soles and puttees beneath the torn central gown.
for side in (-1, 1):
    suffix = "." + str(side)
    base = legs[suffix][2] - Z * 0.125
    b.bone = "Foot" + suffix

    def boot(t, v):
        z, w, l, off = [
            (0.0, 0.067, 0.141, -0.067),
            (0.025, 0.072, 0.147, -0.067),
            (0.061, 0.075, 0.149, -0.067),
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
            0.456 + 0.091 * side + 0.017 * sin(t * tau),
            (0.049 if side < 0 else 0.1) + 0.063 * v,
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
                    0.069 * sin(tau * t),
                    0.075 * cos(tau * t),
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
                    0.072 * sin(k * tau * 2 * t),
                    -0.076 * cos(k * tau * 2 * t),
                    0.143 + 0.206 * t,
                )
            ),
            0.005,
            hemp,
            44,
        )
# Register the reverse painting in her frame. The torn hem gathers
# into the rear panels, whose hinge heights are below the hood.
mesh = body.data
for i in range(1, 4):
    mesh.materials[i] = back


def reverse(x, z):
    return 0.511 - max(-0.131, min(0.127, x * 0.434)), 0.065 + 0.492 * z


for f in mesh.polygons:
    if not f.material_index:
        continue
    for li in f.loop_indices:
        x, y, z = mesh.vertices[mesh.loops[li].vertex_index].co
        mesh.uv_layers.active.data[li].uv = reverse(x, z)
for v in mesh.vertices:
    x, y, z = v.co
    v.co.z += ease((0.403 - z) / 0.107) * (
        0.053 + 0.021 * cos(x * 65 + y * 14) + 0.016 * sin(x * 188 - y * 11)
    )
b.bone = "Root"


def mantle(u, t):
    a = (u - 0.5) * 3.84
    r = (
        0.242
        + 0.121 * t
        + 0.058 * sin(pi * t)
        + 0.013 * cos(61 * u + 3 * t)
        + 0.012 * cos(73 * u - 2 * t)
    )
    return V(
        (
            -0.031 + r * sin(a),
            0.089
            + (0.128 + 0.168 * t + 0.059 * sin(t * pi) + 0.012 * cos(89 * u + 3 * t))
            * cos(a),
            1.497
            - 1.084 * t
            - 0.069 * abs(sin(a))
            + 0.066 * sin(u * 16) * t**3
            - 0.026 * sin(u * 152) ** 7 * t**6,
        )
    )


cloth(mantle, 126, 32, back, lambda u, v: (0.644 - 0.259 * u, 0.805 - 0.576 * v))
tube(lambda u: mantle(u, 1), 0.003, knot, 141)
for edge in (0, 1):

    def lining(u, v):
        return mantle(edge, v).lerp(
            V((0.175 * (2 * edge - 1), -0.054, 1.402 - 1.04 * v)), u
        )

    cloth(lining, 9, 28, back, lambda u, v: (0.465 + 0.057 * u, 0.748 - 0.49 * v))
for i in range(50):
    u = rng.uniform(0.02, 0.98)
    d = rng.uniform(0.008, 0.048)
    tube(
        lambda t: mantle(u, 1) - Z * d * t + X * 0.003 * sin(7 * t),
        lambda t: 0.0024 * (1 - t),
        hemp,
        5,
    )
b.bone = "Spine"


def hood(u, t):
    a = (u - 0.5) * pi
    return V(
        (
            0.019 + (0.175 + 0.116 * t) * sin(a),
            0.07 + (0.167 + 0.073 * t + 0.022 * sin(16 * t + 4 * cos(a))) * cos(a),
            1.542 - 0.355 * t + 0.148 * t * abs(sin(a)) - 0.036 * cos(a),
        )
    )


cloth(hood, 49, 22, back, lambda u, v: (0.602 - 0.182 * u, 0.848 - 0.136 * v))
for t in (0.052, 0.098, 0.995):
    tube(lambda u: hood(u, t), 0.009 if t < 0.1 else 0.005, knot, 34)


# Over the right shoulder, diagonally across the moss panel.
def strap(u, t):
    x = 0.161 - 0.396 * t + 0.044 * (u - 0.5)
    return V(
        (
            x,
            0.113 + 0.203 * t + 0.096 * sin(pi * t) + 0.016 * cos(47 * u) * 0.2,
            1.519 - 0.556 * t,
        )
    )


cloth(strap, 7, 42, back, lambda u, v: (0.601 + 0.014 * u, 0.581 + 0.026 * v))
for u in (0.05, 0.95):
    tube(lambda t: strap(u, t), 0.003, wood, 35)
bag = V((-0.239, 0.327, 0.943))


def pack(t, v):
    a = tau * t

    def curve(x):
        return x / (abs(x) + 0.013) ** 0.53

    return bag + V(
        (
            0.126 * curve(sin(a)) - 0.024 * v,
            0.075 * curve(cos(a)) - 0.016 * v,
            0.203 * (v - 0.5) + 0.014 * sin(a),
        )
    )


cloth(
    pack, 41, 13, back, lambda u, v: (0.627 - 0.051 * sin(u * tau), 0.482 + 0.119 * v)
)
for v in (0, 1):
    b.grid(
        "Satchel seam",
        lambda t, r: pack(t, v).lerp(bag + Z * (v - 0.5) * 0.207, r),
        41,
        4,
        knot,
    )
    tube(lambda t: pack(t, v), 0.004, wood, 41)


def flap(t, v):
    return pack(0.268 * (t - 0.5), 0.99 - 0.431 * v + 0.072 * abs(t - 0.5)) + Y * 0.009


cloth(flap, 28, 11, back, lambda u, v: (0.683 - 0.105 * u, 0.604 - 0.048 * v))
tube(lambda t: flap(t, 1), 0.004, knot, 30)
for t in (0.21, 0.76):
    tube(lambda u: flap(t, 0.66 + 0.972 * u) + Y * 0.006, 0.011, knot, 9)
    loop(flap(t, 1) + Y * 0.019, X * 0.016, Z * 0.011, 0.0028, brass, 13)
# Dried moss and hanging threads on both aprons.
for rear in (False, True):
    b.bone = "Root"
    for i in range(48):
        t = rng.random()
        ang = rng.uniform(0, tau)
        if rear:
            pos = mantle(0.484 + 0.062 * cos(ang) + 0.071 * t, 0.326 + 0.483 * t)
        else:
            pos = V((0.038 + 0.073 * sin(ang), -0.277 - 0.027 * t, 1.02 - 0.391 * t))
        length = rng.uniform(0.025, 0.112)
        tube(
            lambda u: pos
            + V((0.008 * sin(14 * u + i), 0.009 * sin(10 * u + i), -length * u)),
            lambda u: 0.0042 * (1 - u),
            ivy if i % 3 else hemp,
            9,
        )
b.bone = "Head"
# A few windblown curls break up the part and cross the forehead.
for j in range(21):
    side = -1 if j % 3 else 1
    lift = rng.uniform(0.003, 0.023)
    tangle = rng.uniform(0.03, 0.068)
    tube(
        lambda t: loc(
            -side * 0.018 + 0.105 * t * side,
            0.043 + 0.018 * sin(pi * t) - 0.033 * t**3,
            0.084 + lift * sin(5 * t) + 0.015 * (1 - t) - tangle * t**3,
        ),
        lambda t: (0.002 + j % 4 * 0.00075) * (1 - 0.88 * t),
        hair[j % 4],
        24,
    )
for i, lip in enumerate(
    (
        [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291],
        [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291],
    )
):
    row = [points[idx] for idx in lip]
    shade = material(
        "Rosewood", (0.165, 0.052, 0.037) if not i else (0.246, 0.094, 0.064)
    )

    def lipline(t):
        idx = min(9, max(0, int(t * 10)))
        return row[idx].lerp(row[idx + 1], 10 * t - idx) - forward * 0.00035

    tube(lipline, lambda t: 0.00015 + (0.0006 + 0.00015 * i) * sin(pi * t), shade, 30)
for side, ids in [(-1, [70, 63, 105, 66, 107]), (1, [300, 293, 334, 296, 336])]:
    row = [points[idx] for idx in ids]

    def brow(t):
        idx = min(3, max(0, int(t * 4)))
        return row[idx].lerp(row[idx + 1], 4 * t - idx) + forward * 0.0018 - up * 0.005

    tube(brow, lambda t: 0.0003 + 0.0025 * sin(pi * 0.85 * t), hair[0], 22)
# Puffed, gathered sleeve with diagonal binding over the forearm.
for bone, begin, end, r0, r1 in [
    ("Arm.1", a, e, 0.088, 0.069),
    ("Forearm.1", e, w, 0.082, 0.039),
]:
    b.bone = bone
    axis = (end - begin).normalized()
    cross = axis.cross(X).normalized()
    lateral = axis.cross(cross)

    def sleeve(u, t):
        angle = u * tau
        radius = (
            r0
            + (r1 - r0) * t
            + 0.008 * sin(t * 31 + 3 * sin(angle))
            + 0.003 * sin(13 * angle)
        )
        return begin.lerp(end, t) + radius * (cross * sin(angle) + lateral * cos(angle))

    cloth(
        sleeve,
        39,
        29,
        front,
        lambda u, v: (0.385 + 0.025 * cos(tau * u), 0.652 - 0.046 * v),
    )
    if bone == "Arm.1":
        sphere(e, (0.075, 0.077, 0.071), knot, 17)
    else:
        for v in (0.57, 0.61, 0.85, 0.93, 0.987):
            tube(lambda t: sleeve(t, v), 0.007, wood if v > 0.95 else knot, 29)
        for i in range(3):
            tube(lambda t: sleeve(t, 0.52 + 0.099 * i + 0.146 * t), 0.004, hemp, 29)
        b.grid("Wrist return", lambda t, v: sleeve(t, 1).lerp(w, v), 32, 4, knot)
# Thumb braces against the outside of the survey rod. The four fingers
# curl independently around the front with diminishing reach and knuckles.
b.bone = "Hand.1"
sphere(w, (0.038, 0.041, 0.037), flesh, 17)
sphere(grip + V((0.032, 0.013, 0)), (0.031, 0.035, 0.052), flesh, 21)
for i in range(4):
    z = 0.033 - 0.021 * i

    def finger(t):
        a = 0.12 - (2.58 - 0.132 * i) * t
        return grip + V(
            (
                0.034 * cos(a) + 0.006 * (1 - t),
                0.034 * sin(a),
                z + 0.006 * sin(pi * t) - 0.007 * t,
            )
        )

    tube(finger, lambda t: (0.0125 - 0.00057 * i) * (1 - 0.24 * t), flesh, 18)
    sphere(finger(0.97), (0.009, 0.009, 0.009), flesh, 11)
    sphere(finger(0.92) + V((-0.005, -0.006, 0)), (0.006, 0.005, 0.006), pink, 11)
    sphere(finger(0.258), (0.012, 0.012, 0.011), flesh, 12)
    for t in (0.51, 0.568):
        tube(
            lambda u: finger(t) + V((0.003, -0.011, 0.014 * (u - 0.5))),
            0.00068,
            knot,
            3,
        )
tube(
    lambda t: grip + V((0.031 - 0.067 * t, 0.032 - 0.041 * t * t, 0.007 + 0.041 * t)),
    lambda t: 0.017 - 0.006 * t,
    flesh,
    11,
)
sphere(grip + V((-0.036, -0.009, 0.048)), (0.011, 0.011, 0.012), flesh, 12)
# Her other hand settles on the leather crossing, immediately above
# the brass compass. Fit the knuckle spacing to the source landmarks.
hand = json.loads((source / "hand-landmarks.json").read_text())["-1"]
b.bone = "Hand.-1"
sphere(wrist + V((0.048, -0.016, 0.001)), (0.053, 0.027, 0.036), flesh, 19)
for j in range(4):
    u, v, d = hand[5 + 4 * j]
    jointpos = V(
        (
            -0.089 + 2.55 * (u - 0.453),
            -0.302 + 0.011 * abs(j - 1),
            1.212 - 2.43 * (v - 0.351),
        )
    )

    def fist(t):
        return jointpos + V(
            (0.042 * t, 0.033 * t * t - 0.008 * sin(t * pi), -0.024 * t)
        )

    tube(fist, lambda t: 0.011 - 0.002 * t, flesh, 12)
    sphere(fist(0.9), (0.01, 0.011, 0.009), flesh, 10)
    sphere(jointpos, (0.014, 0.012, 0.013), flesh, 11)
tube(
    lambda t: wrist + V((0.015 + 0.079 * t, -0.02, 0.014 + 0.033 * sin(pi * t))),
    0.014,
    flesh,
    13,
)
b.bone = "Bearing"
dial = V((-0.09, -0.302, 0.874))
for k in (-1, 1):
    tube(lambda t: dial + V((0.009 * k, 0.02 * t, 0.033 + 0.167 * t)), 0.005, knot, 8)
loop(dial + Z * 0.053, X * 0.011, Z * 0.013, 0.0035, brass)
sphere(dial, (0.044, 0.014, 0.044), wood, 21)
loop(dial - Y * 0.011, X * 0.039, Z * 0.039, 0.004, brass)
for i in range(16):
    direction = X * sin(i * pi / 8) + Z * cos(i * pi / 8)
    tube(lambda t: dial - Y * 0.016 + direction * (0.033 - 0.009 * t), 0.001, hemp, 3)
tube(lambda t: dial - Y * 0.017 + (X * 0.021 + Z * 0.054) * (t - 0.5), 0.003, night, 6)
sphere(dial - Y * 0.019, (0.005, 0.005, 0.005), brass, 9)
b.bone = "Implement"
origin = grip - Z * grip.z


def rod(p, d, radius, mat, n=6):
    tube(lambda t: p + d * t, radius, mat, n)
    for c in (p, p + d):
        sphere(c, (radius, radius, radius), mat, 8)


def band(z, h, r, mat):
    tube(lambda t: origin + Z * (z + h * (t - 0.5)), r, mat, 4)
    for k in (-1, 1):
        loop(
            origin + Z * (z + k * h * 0.5),
            X * (r - 0.002),
            Y * (r - 0.002),
            0.003,
            brass if z > 0.3 else iron,
            14,
        )


# Oak tally with an offset toe, riveted brass collars and a cross sight.
cloth(
    lambda u, t: origin
    + Z * (0.224 + 1.534 * t)
    + 0.022 * (X * cos(tau * u) + Y * sin(tau * u)),
    13,
    38,
    front,
    lambda u, t: (0.675 + 0.006 * sin(tau * u), 0.22 + 0.546 * t),
)
for z in (0.239, 0.317, 0.695, 1.074, 1.543, 1.666, 1.745):
    band(z, 0.06 if z == 0.317 else 0.022, 0.0265, iron)
    sphere(origin - Y * 0.027 + Z * z, (0.006, 0.004, 0.006), brass, 10)
for i in range(38):
    z = 0.363 + i * 0.03
    rod(
        origin - Y * 0.022 + Z * z - X * 0.008,
        X * (0.019 if i % 5 == 0 else 0.008),
        0.0017,
        iron,
        3,
    )
for i in range(13):
    sphere(origin + X * 0.022 + Z * (0.379 + 0.091 * i), (0.002, 0.004, 0.004), iron, 9)
rod(origin + Z * 1.677 - X * 0.089, X * 0.178, 0.012, iron)
for k in (-1, 1):
    rod(origin + Z * 1.677 + X * 0.079 * k, X * 0.013 * k, 0.017, brass)
    loop(origin + Z * 1.677 + X * 0.059 * k, Y * 0.015, Z * 0.015, 0.0028, wood, 14)
sphere(origin + Z * 1.763, (0.029, 0.029, 0.012), brass, 17)
rod(origin + Z * 0.221, X * 0.141, 0.015, wood)
for k in (0, 1):
    p0 = origin + X * (k * 0.141)
    low = 0.054 * k

    def toe(t, v):
        return (
            p0
            + (0.0015 + 0.011 * v) * (X * cos(t * tau) + Y * sin(t * tau))
            + Z * (low + (0.222 - low) * v)
        )

    b.grid("Unequal ground feet", toe, 12, 8, iron)
    rod(p0 + Z * 0.201, Z * 0.032, 0.018, iron)
    sphere(p0 + Z * 0.221 - Y * 0.017, (0.009, 0.005, 0.009), brass, 10)
first = len(body.data.vertices)
finish(body, rig, None)
# Weight the central apron between the stepping thighs. Continue the
# cape pivots through the trailing hem and dried moss.
for v in body.data.vertices:
    if v.index >= first and body.vertex_groups[v.groups[0].group].name != "Root":
        continue
    x, y, z = v.co
    spine = ease((z - 0.802) / 0.463)
    rear = ease((y + 0.032) / 0.137)
    flap = rear * ease((1.051 - z) / 0.39)
    hem = (1 - rear) * ease((0.958 - z) / 0.548)
    left = ease((0.087 - x) / 0.171)
    hand = (
        ease((-0.212 - y) / 0.064)
        * ease((z - 1.068) / 0.071)
        * ease((1.29 - z) / 0.061)
        * ease((0.042 - x) / 0.066)
    )
    palm = hand * ease((x + 0.173) / 0.072)
    balance = (1 - hand) * (1 - hem - flap)
    panel = max(0, min(3.999, (x + 0.318) * 6.28))
    i = int(panel)
    bind(
        v,
        {
            "Spine": spine * balance,
            "Root": (1 - spine) * balance,
            "Rear drape." + str(i): flap * (1 - panel + i),
            "Rear drape." + str(i + 1): flap * (panel - i),
            "Thigh.-1": hem * left,
            "Thigh.1": hem * (1 - left),
            "Hand.-1": palm,
            "Forearm.-1": hand - palm,
        },
    )
counts = dict(Idle=96, Move=34, Attack=56, Hit=18, Victory=72, Yield=50)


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
    survey = beat("Idle", 0.11, 0.45, 0.54, 0.946)
    rock = beat("Attack", 0.01, 0.192, 0.271, 0.491)
    raise_rod = beat("Attack", 0.143, 0.381, 0.408, 31 / 56)
    plant = beat("Attack", 0.377, 31 / 56, 0.686, 0.948)
    roll = beat("Attack", 0.418, 33 / 56, 0.675, 0.863)
    recoil = beat("Attack", 0.605, 0.735, 0.752, 0.976)
    scan = beat("Victory", 0.071, 0.386, 0.428, 0.782)
    claim = beat("Victory", 0.377, 0.704)
    impact = beat("Hit", 0, 0.152, 0.19, 0.783)
    flinch = beat("Hit", 0.121, 0.293, 0.371, 0.99)
    tired = beat("Yield", 0.056, 0.584)
    bow = beat("Yield", 0.39, 0.95)
    shift = V(
        (
            0.037 * stride - 0.036 * rock + 0.042 * plant + 0.037 * impact,
            0.054 * rock - 0.126 * plant + 0.059 * impact - 0.052 * bow,
            0.009 * breath
            - 0.021 * stride**2
            - 0.049 * rock
            + 0.014 * raise_rod
            - 0.122 * plant
            - 0.074 * impact
            - 0.059 * tired
            - 0.132 * bow
            + 0.015 * claim,
        )
    )
    yaw = (
        0.083 * stride
        + 0.164 * rock
        + 0.219 * raise_rod
        - 0.298 * plant
        + 0.192 * impact
        - 0.269 * scan
        + 0.12 * claim
        + 0.044 * breath
    )
    lean = (
        0.091 * rock
        - 0.105 * raise_rod
        + 0.251 * plant
        - 0.201 * impact
        + 0.129 * flinch
        + 0.261 * bow
        - 0.062 * claim
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, lean)
        @ Q(
            Y,
            0.061 * stride
            - 0.119 * rock
            + 0.077 * plant
            - 0.146 * flinch
            + 0.106 * bow,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -yaw * 0.66
            - 0.385 * survey
            + 0.313 * rock
            + 0.302 * scan
            - 0.38 * claim
            + 0.164 * flinch,
        )
        @ Q(
            X,
            -0.171 * survey
            + 0.039 * stride
            + 0.176 * rock
            + 0.156 * plant
            - 0.132 * impact
            + 0.29 * bow
            - 0.136 * claim,
        )
        @ Q(Y, 0.074 * breath + 0.137 * impact - 0.093 * claim),
    )
    key(
        "Arm.-1",
        Q(
            X,
            0.067 * stride - 0.142 * rock + 0.11 * plant - 0.113 * bow + 0.094 * claim,
        ),
    )
    key(
        "Forearm.-1",
        Q(X, -0.078 * raise_rod - 0.097 * plant + 0.178 * flinch + 0.09 * scan),
    )
    key("Hand.-1", Q(Z, 0.084 * rock + 0.079 * breath - 0.049 * plant))
    key(
        "Bearing",
        Q(
            X,
            -lean
            - 0.137 * raise_rod
            + 0.191 * flinch
            - 0.164 * recoil
            - 0.095 * stride,
        )
        @ Q(Y, 0.162 * stride - 0.28 * plant + 0.117 * rock + 0.081 * survey),
    )
    for i in range(5):
        wave = sin(p - 0.33 * i) * walk
        key(
            "Rear drape." + str(i),
            Q(
                X,
                0.109 * wave
                + 0.138 * plant
                + 0.117 * recoil
                + 0.073 * bow
                - 0.074 * impact
                + 0.038 * breath
                + 0.096 * scan,
            )
            @ Q(Y, 0.062 * stride - 0.094 * plant + 0.049 * rock),
        )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        toe = beat("Attack", 0.22, 0.478, 0.699, 0.994) if side < 0 else 0
        foot = (
            ankle
            + Y * (0.145 * side * cos(p) * walk - 0.203 * toe)
            + Z * (0.076 * max(0, side * stride) ** 2 + 0.294 * toe * (1 - toe))
        )
        top, lower, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, top, ext)
        key("Shin" + s, top.inverted() @ lower)
        key("Foot" + s, lower.inverted())
    # Follow the planting sequence from the long ground contact to the
    # short one. Keep the hand rigid to the instrument through the turn.
    pitch = (
        0.071 * stride
        + 0.144 * raise_rod
        - 0.532 * plant
        - 0.206 * bow
        - 0.114 * impact
        - 0.121 * claim
    )
    bank = (
        0.034 * breath
        + 0.068 * stride
        - 0.071 * rock
        + 0.364 * roll
        - 0.16 * impact
        + 0.158 * scan
        + 0.216 * bow
    )
    orient = Q(X, pitch) @ Q(Y, bank)
    height = (
        0.111 * bow * (1 - bow)
        + 0.24 * claim * (1 - claim)
        + 0.328 * raise_rod
        + 0.124 * recoil
        + 0.186 * impact
        + 0.106 * scan
        + 0.083 * max(0, -stride) ** 2
    )
    pos = grip + V(
        (
            0.018 * breath
            + 0.056 * raise_rod
            + 0.028 * plant
            + 0.061 * impact
            - 0.066 * scan
            - 0.082 * bow,
            0.086 * stride
            + 0.071 * raise_rod
            - 0.316 * plant
            + 0.042 * impact
            - 0.13 * scan
            - 0.181 * bow,
            -grip.z + height + (orient @ (Z * grip.z)).z + 0.001,
        )
    )
    # Pivot around the planted long toe until the second toe touches.
    toe = pos - orient @ (Z * grip.z)
    lock = beat("Attack", 0.468, 31 / 56, 0.635, 0.735)
    pos += lock * (V((-0.012, -1.225, toe.z)) - toe)
    if name in ("Idle", "Attack"):
        settle = 1 if name == "Idle" else 1 - beat("Attack", 0.163, 0.276, 0.832, 0.981)
        pos += settle * (V((origin.x, origin.y, toe.z)) - toe)
    shoulder = hip + shift + spine @ (a - hip)
    target = pos + orient @ (w - grip)
    arm, lower, ext = solve(a, e, w, target - shoulder)
    key("Arm.1", spine.inverted() @ arm, spine.inverted() @ ext)
    key("Forearm.1", arm.inverted() @ lower)
    key("Hand.1", lower.inverted() @ orient)
    key("Implement")


bake(rig, tuple(counts.values()), pose)
