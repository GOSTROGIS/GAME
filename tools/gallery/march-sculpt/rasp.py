"""Owey Rasp, the queue marshal. Run on his restored Afterward blend."""

import bpy, sys, json, bmesh
from pathlib import Path
from math import pi, sin, cos, exp, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import material, portrait, finish
from measured import paint, uv

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Owey Rasp"]
body = bpy.data.objects["owey_rasp · fitted organs, hands and dress"]
bpy.data.objects.remove(bpy.data.objects["geometry_0"], do_unlink=True)
# Preserve the individual fingers, nail beds and creases. The old scan includes
# a queue post fused to the wrist and the mouth rings run across his cheek.
hands = {-1: V((-0.427, -0.264, 1.015)), 1: V((0.414, -0.184, 0.737))}
m = bmesh.new()
m.from_mesh(body.data)
layer = m.verts.layers.deform.active
discard = []
for v in m.verts:
    name = body.vertex_groups[max(v[layer].keys(), key=v[layer].get)].name
    if name.startswith("Hand"):
        s = int(name.split(".")[1])
        v.co = (
            hands[s]
            + (
                v.co
                - (V((-0.41, -0.253, 0.871)) if s == -1 else V((0.397, -0.024, 0.689)))
            )
            * 1.12
        )
    else:
        discard.append(v)
bmesh.ops.delete(m, geom=discard, context="VERTS")
flesh = material("Ashen knuckles", (0.22, 0.115, 0.084))
body.data.materials.append(flesh)
for f in m.faces:
    if f.material_index != 5:
        f.material_index = 8
m.to_mesh(body.data)
m.free()

pivot = V((0, -0.091, 1.397))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, parent):
    b = bones.get(name) or bones.new(name)
    b.head = V(p)
    b.tail = b.head + 0.072 * Z
    b.parent = bones[parent]


joint("Spine", (0, 0, 0.727), "Root")
joint("Head", pivot - 0.117 * Z, "Spine")
joint("Nested jaws", (0, -0.16, 1.06), "Spine")
for i in range(4):
    joint(f"Vertical jaw {i}", (0, -0.211, 1.294 - 0.081 * i), "Nested jaws")
joint("Handbell", (-0.134, -0.245, 0.733), "Spine")
arms = {}
for s in (-1, 1):
    k = f".{s}"
    arms[s] = [
        V((s * 0.217, 0, 1.101)),
        V((s * 0.362, -0.058, 0.887 if s < 0 else 0.881)),
        hands[s],
    ]
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, hands[s], "Forearm" + k)
    joint("Foot" + k, (s * 0.156, s * 0.042, 0.13), "Root")
    joint("Train" + k, (s * 0.16, 0.035, 0.724), "Spine")
joint("Marshal lantern", hands[-1], "Hand.-1")
joint("Wick ribbon", (-0.464, -0.264, 1.318), "Marshal lantern")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
front = paint("Marshal's regalia", folder / "march-concepts/owey_rasp.webp")
back = paint("Ashfall on wool", folder / "march-back-paintings/owey_rasp-rear.webp")
brass = material("Worn brass", (0.37, 0.185, 0.065))
brass.metallic = 0.63
iron = material("Soot-blackened bronze", (0.06, 0.027, 0.011))
iron.metallic = 0.42
gilt = material("Old braid", (0.236, 0.122, 0.049))
hemp = material("Ragged edge", (0.134, 0.073, 0.045))
leather = material("Oiled hide", (0.046, 0.024, 0.018))
red = material("Ox blood", (0.129, 0.024, 0.021))
ink = material("Deep umber", (0.021, 0.006, 0.005))


def cloth(name, fn, n, m, mat, dye):
    obj = b.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 627, 1 - y / 627))(
            *dye((i % (n + 1)) / n, (i // (n + 1)) / m)
        ),
    )
    return obj


def profile(name, pos, rows, mat, dye=None, n=30, turn=Q()):
    def surf(u, v):
        z, w, d, y = rows[round(v * (len(rows) - 1))]
        return pos + turn @ V((w * sin(tau * u), y - d * cos(tau * u), z))

    if dye:
        return cloth(name, surf, n, len(rows) - 1, mat, dye)
    return b.grid(name, surf, n, len(rows) - 1, mat)


def globe(name, p, r, mat, n=16, turn=Q()):
    def point(u, v):
        t = pi * (v - 0.5)
        return p + turn @ V(
            (r[0] * sin(tau * u) * cos(t), -r[1] * cos(tau * u) * cos(t), r[2] * sin(t))
        )

    b.grid(name, point, n, n // 2, mat)


def spin(name, p, pairs, mat, n=24, turn=Q()):
    profile(name, p, [(z, r, r, 0) for z, r in pairs], mat, None, n, turn)


def band(name, p, w, d, r, mat, turn=Q()):
    b.tube(
        name,
        lambda u: p + turn @ V((w * sin(tau * u), -d * cos(tau * u), 0)),
        lambda u: r,
        mat,
        40,
    )


def line(a, c, r, mat):
    b.tube("Binding", lambda u: a.lerp(c, u), lambda u: r, mat, 5)


# Boots, wraps, gathered breeches and layered skirt have separate silhouettes.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    foot = V((s * 0.156, 0.042 * s, 0))
    toe = Q(Z, 0.18 * s)
    profile(
        "Hobnail",
        foot,
        [
            (0, 0, 0, -0.058),
            (0, 0.073, 0.149, -0.058),
            (0.023, 0.078, 0.155, -0.058),
            (0.05, 0.08, 0.156, -0.058),
            (0.077, 0.074, 0.149, -0.056),
            (0.092, 0.07, 0.124, -0.036),
            (0.133, 0.063, 0.081, 0),
            (0.196, 0.061, 0.073, 0),
            (0.242, 0.076, 0.079, 0),
            (0.32, 0.066, 0.062, 0),
        ],
        back,
        lambda u, v: (296 + s * 73 + 21 * sin(tau * u), 605 - 78 * v),
        turn=toe,
    )
    band(
        "Sole", foot - 0.058 * (toe @ Y) + 0.023 * Z, 0.075, 0.155, 0.005, leather, toe
    )
    for j in range(5):
        band(
            "Crossed wrap",
            foot + (0.11 + 0.026 * j) * Z,
            0.067,
            0.08,
            0.009,
            hemp if j % 2 else leather,
            Q(X, 0.26 * (-1) ** j) @ Q(Y, 0.13 * s),
        )
    profile(
        "Gathered knee",
        foot,
        [
            (0.187, 0.067, 0.068, 0),
            (0.217, 0.09, 0.09, 0),
            (0.24, 0.08, 0.083, -0.005),
            (0.254, 0.106, 0.105, -0.012),
            (0.28, 0.089, 0.111, -0.021),
            (0.327, 0.12, 0.135, -0.023),
            (0.431, 0.125, 0.144, 0),
            (0.68, 0.119, 0.12, 0),
        ],
        front,
        lambda u, v: (251 + 115 * (s > 0) + 26 * sin(tau * u), 541 - 81 * v),
    )
    b.bone = "Train" + k
    for j in range(3):
        # Panels turn under at the slit. The reverse uses the separate back painting.
        def skirt(u, v):
            a = s * (pi * u + 0.17 * j * (1 - u) + 0.045 * sin(v * 7 + u * 6) * j)
            w = 0.24 + 0.123 * (1 - v) ** 0.7 + 0.021 * j
            fold = (
                0.015 * cos(57 * u + 2 * v)
                + 0.008 * sin(113 * u - 2 * v)
                + 0.006 * sin(38 * u + 3 * v)
            ) * (1.2 - 0.92 * v)
            hem = (
                0.211
                + 0.14 * (1 - u)
                + 0.05 * j
                + 0.023 * sin(13 * u + 3 * j)
                + 0.009 * sin(61 * u)
                + 0.006 * sin(215 * u)
            )
            z = hem + (0.906 - hem) * v
            return V(((w + fold) * sin(a), -(w * 0.79 + fold) * cos(a) + 0.058 * u, z))

        if j == 2:
            # Split wine cloak swept back at the shoulders.
            def skirt(u, v):
                a = s * (
                    0.994
                    + u * 2.17
                    - 0.585 * v**4 * (1 - u)
                    + 0.087 * sin(6 * v + u * 8) * (1 - u)
                )
                fold = 0.018 * sin(49 * u + v * 5) + 0.008 * sin(109 * u + v * 3)
                hem = (
                    0.164
                    + 0.181 * (1 - u) ** 3
                    + 0.04 * sin(7 * u)
                    + 0.012 * sin(98 * u)
                    + 0.007 * sin(237 * u)
                )
                return V(
                    (
                        (0.452 - 0.245 * v**2.2 + fold) * sin(a),
                        -(0.323 - 0.204 * v + fold) * cos(a) + 0.057 * u,
                        hem + (1.109 - hem) * v,
                    )
                )

        def panel(u, v):
            return skirt(u if s > 0 else 1 - u, v)

        def dye(u, v):
            x, y, z = panel(u, v)
            if j == 2:
                return (425 + 10 * sin(5 * u + v), 466 - 254 * v)
            if y > 0.04:
                return (310 - x * 260, 478 - 167 * v)
            return (345 + x * 237, 454 - 160 * v)

        obj = cloth(
            "Mantle" if j == 2 else "Kilt",
            panel,
            80,
            33,
            back if j == 2 else front,
            dye,
        )
        group = obj.vertex_groups.new(name="Spine")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.48) * 4.1))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups["Train" + k].add([vert.index], 1 - w, "REPLACE")
        b.tube(
            "Frayed selvedge",
            lambda u: panel(u, 0),
            lambda u: 0.0025,
            red if j == 2 else hemp,
            80,
        )
        for i in range(19):
            pt = panel((i + 0.3) / 19, 0)
            line(
                pt,
                pt - Z * (0.008 + 0.016 * sin(13 * i) ** 2) + X * 0.006 * sin(11 * i),
                0.0017,
                hemp,
            )
b.bone = "Spine"
profile(
    "Doublet",
    V(),
    [
        (0.712, 0.238, 0.196, 0),
        (0.817, 0.277, 0.222, 0),
        (0.896, 0.27, 0.217, 0),
        (1.02, 0.25, 0.201, 0.002),
        (1.107, 0.261, 0.155, 0.008),
        (1.165, 0.176, 0.135, 0),
        (1.184, 0.104, 0.119, 0),
    ],
    front,
    lambda u, v: (318 + 81 * sin(tau * u), 306 - v * 131),
)
for i in range(4):
    pt = V((-0.116, -0.194 + 0.013 * i, 0.829 + 0.073 * i))
    line(pt, pt + X * 0.137 - Y * 0.022, 0.008, leather)
    globe("Livery button", pt - Y * 0.012, (0.016, 0.01, 0.016), brass)
    globe("Recess", pt - Y * 0.02, (0.006, 0.004, 0.006), iron)
# Belt, double-bowed brass buckle and a swinging handbell.
for i in (0, 1):
    p = V((0, 0, 0.767 + 0.076 * i))
    q = Q(Y, -0.148 if not i else 0.067)
    profile(
        "Bridle leather",
        p,
        [(-0.036, 0.282, 0.225, 0), (0.036, 0.282, 0.225, 0)],
        back,
        lambda u, v: (307 + 54 * sin(tau * u), 282 - v * 17),
        turn=q,
    )
    for c in (-1, 1):
        band("Piping", p + q @ (Z * c * 0.035), 0.283, 0.225, 0.003, leather, q)
for x in (-0.056, 0.056):
    line(V((x, -0.236, 0.723)), V((x, -0.236, 0.811)), 0.008, brass)
for z in (0.723, 0.811):
    line(V((-0.056, -0.236, z)), V((0.056, -0.236, z)), 0.008, brass)
line(V((-0.056, -0.241, 0.77)), V((0.012, -0.245, 0.77)), 0.005, brass)
p = V((-0.281, -0.19, 0.591))
profile(
    "Battered satchel",
    p,
    [
        (-0.098, 0.047, 0.012, 0),
        (-0.081, 0.098, 0.038, 0),
        (0.049, 0.089, 0.052, 0),
        (0.113, 0.071, 0.012, 0),
    ],
    back,
    lambda u, v: (232 + 28 * sin(tau * u), 384 - 64 * v),
    turn=Q(Z, -0.49),
)
globe("Clasp", p + V((-0.025, -0.046, 0.01)), (0.011, 0.009, 0.012), brass)
line(p + 0.082 * Z, p + 0.17 * Z + 0.062 * X, 0.018, leather)
b.bone = "Handbell"
p = V((-0.134, -0.245, 0.733))
band("Ring", p, 0.023, 0.023, 0.005, brass, Q(X, pi / 2))
spin(
    "Bell",
    p,
    [
        (-0.201, 0.048),
        (-0.208, 0.057),
        (-0.199, 0.058),
        (-0.19, 0.049),
        (-0.161, 0.034),
        (-0.12, 0.027),
        (-0.09, 0.021),
        (-0.084, 0.014),
        (-0.078, 0.018),
        (-0.066, 0.012),
        (-0.026, 0.008),
        (-0.018, 0.014),
    ],
    brass,
)
band("Founder's line", p - 0.179 * Z, 0.043, 0.043, 0.004, iron)
globe("Clapper", p - 0.2 * Z, (0.014, 0.014, 0.017), iron)
# Loose sleeves over articulated elbows, with a separate shoulder cape.
for s in (-1, 1):
    a, e, w = arms[s]
    for j, (start, end, r) in enumerate(((a, e, 0.11), (e, w, 0.082))):
        b.bone = ("Arm" if not j else "Forearm") + f".{s}"
        axis = end - start
        q = Z.rotation_difference(axis)

        def sleeve(u, v):
            radius = r * (
                1.07
                - 0.27 * v
                + 0.057 * sin(24 * v + 7 * u)
                + 0.055 * cos(tau * 8 * u - 5 * v)
            )
            return (
                start
                + axis * (1.16 * v - 0.18)
                + q @ V((radius * sin(tau * u), -radius * cos(tau * u), 0))
            )

        cloth(
            "Wool",
            sleeve,
            32,
            23,
            back,
            lambda u, v: (189 + 14 * sin(tau * u), 214 + 62 * v + 28 * j),
        )
        band("Turned cuff", end - 0.21 * axis, 0.84 * r, 0.84 * r, 0.012, gilt, q)
        globe("Gusset", start, (r, r, r), leather)
        if j:
            globe("Wrist", end - axis * 0.11, (0.051, 0.051, 0.052), flesh)
    b.bone = "Spine"

    def cape(u, v):
        a = (u if s == 1 else 1 - u) * pi
        h = 1.03 + 0.03 * cos(6 * a) + 0.01 * sin(59 * a) - 0.16 * max(0, -cos(a)) ** 3
        r = 0.396 - 0.236 * v**1.45 + 0.015 * cos(16 * a + 2 * v)
        return V((s * r * sin(a), -0.69 * r * cos(a), h + (1.219 - h) * v))

    cloth(
        "Shoulder fall",
        cape,
        80,
        22,
        back,
        lambda u, v: (407 - 67 * abs(cape(u, v).x), 208 - 69 * v),
    )
    b.tube("Braid", lambda u: cape(u, 0.043), lambda u: 0.005, gilt, 80)
# Pad the shoulder opening beneath the cascade of folds.
profile(
    "Quilted collar",
    V(),
    [
        (1.063, 0.262, 0.199, 0.015),
        (1.183, 0.193, 0.164, 0.01),
        (1.231, 0.133, 0.121, 0),
        (1.244, 0.081, 0.088, 0),
    ],
    back,
    lambda u, v: (315 + 34 * sin(tau * u), 212 - 80 * v),
)
band("Collar roll", V((0, 0.012, 1.216)), 0.179, 0.126, 0.015, red)
for j in range(4):

    def hood(u, v):
        h = sin(u * pi)
        a = (u - 0.5) * pi
        r = 0.011 * sin(13 * a + v) + 0.031 * sin(pi * v) + 0.019 * j
        return V(
            (
                (0.19 + r) * sin(a),
                0.052 + (0.205 + r) * h,
                1.12 - 0.066 * j * h - 0.077 * h + (0.103 + 0.036 * j * h) * v,
            )
        )

    cloth(
        "Hood fold",
        hood,
        52,
        13,
        back,
        lambda u, v: (368 - 113 * u, 148 + j * 21 - 24 * v),
    )
    b.tube("Hood welt", lambda u: hood(u, 0), lambda u: 0.005, red, 50)

# Caged light, hooked gallery, punched cap and the faded queue marker.
b.bone = "Marshal lantern"


def pole(z):
    return hands[-1] + V((-0.113 * z, 0, z))


q = Q(Y, -0.113)
profile(
    "Ash haft",
    hands[-1],
    [
        (-0.891, 0.018, 0.018, 0),
        (-0.874, 0.019, 0.019, 0),
        (0.285, 0.017, 0.017, 0),
        (0.325, 0.024, 0.024, 0),
    ],
    front,
    lambda u, v: (194 - 45 * v + 3 * cos(tau * u), 573 - 474 * v),
    turn=q,
)
for z in (-0.882, 0.273, 0.309, 0.474):
    spin(
        "Collar",
        pole(z),
        [(-0.014, 0.022), (-0.009, 0.026), (0.009, 0.026), (0.016, 0.019)],
        iron,
        turn=q,
    )
lamp = material("Tallow light", (0.82, 0.302, 0.048))
lamp.use_nodes = True
shader = lamp.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.413, 0.059, 1)
shader.inputs["Emission Strength"].default_value = 1.42
spin(
    "Lantern",
    hands[-1],
    [
        (0.28, 0.014),
        (0.31, 0.03),
        (0.322, 0.054),
        (0.33, 0.061),
        (0.337, 0.05),
        (0.451, 0.066),
        (0.461, 0.071),
        (0.486, 0.027),
        (0.492, 0.03),
        (0.503, 0.009),
        (0.507, 0),
    ],
    iron,
    8,
    q,
)
spin("Horn panes", hands[-1], [(0.332, 0.051), (0.448, 0.068)], lamp, 8, q)
for i in range(8):
    v = q @ V((sin(i * pi / 4), cos(i * pi / 4), 0))
    line(pole(0.33) + v * 0.052, pole(0.452) + v * 0.07, 0.005, iron)
for z, r in ((0.328, 0.06), (0.396, 0.065), (0.453, 0.074), (0.478, 0.042)):
    band("Gallery", pole(z), r, r, 0.004, brass, q)
# The old marshal locks the stick between the thumb and first joint.
b.bone = "Hand.-1"
for i in range(4):

    def finger(t):
        a = -2.12 + t * 3.41
        return hands[-1] + V(
            (0.032 * sin(a), -0.034 * cos(a), 0.038 - 0.022 * i - 0.008 * t)
        )

    b.tube("Curl", finger, lambda t: 0.013 - 0.004 * t, flesh, 14)
    globe("Nail", finger(0.91) - Y * 0.008, (0.006, 0.003, 0.006), hemp)
line(
    hands[-1] + V((0.039, 0, 0.009)),
    hands[-1] + V((0.012, -0.033, 0.044)),
    0.015,
    flesh,
)
b.bone = "Wick ribbon"
for j in range(2):

    def ribbon(u, v):
        return pole(0.285) + V(
            (
                -0.28 * u + 0.046 * sin(u * 5),
                0.093 * u + 0.022 * sin(10 * u + v + j),
                -0.197 * u
                - 0.082 * j * u
                + 0.018 * sin(22 * u + j)
                + (0.042 + 0.008 * cos(16 * u)) * (v - 0.5),
            )
        )

    cloth("Torn ribbon", ribbon, 47, 5, back, lambda u, v: (399 + 11 * v, 332 + 94 * u))

# The detector caught the lower lip on the first throat. Recover the closed
# human mouth using the landmark depth field, recentering the turned cheek
# and projecting from the visible side of the painted portrait.
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = json.loads(
    (folder / "march-source-final/owey_rasp/face-landmarks.json").read_text()
)
verts = []
coords = []
for u, v, d in lm[:468]:
    x, y, depth = 627 * u - 327, 627 * v - 65, 627 * d
    x += 0.385 * depth + 1
    depth -= 0.23 * x
    # Tilt up and press the lip seam closed.
    lip = exp(-(((y - 23.45) / 2.2) ** 2) - (x / 11) ** 4)
    y += (23.45 - y) * lip
    verts.append(
        pivot
        + V(
            (
                0.00271 * x,
                -0.108 + 0.00255 * depth - 0.00038 * y,
                0.015 - 0.00261 * y - 0.00053 * depth,
            )
        )
    )
    coords.append(
        (
            (332 - abs(x) * 1.06 - 0.274 * depth) / 627,
            1 - (54 + 0.815 * y + 0.32 * min(0, depth) + 0.017 * x) / 627,
        )
    )
mesh = bpy.data.meshes.new("The silent face")
mesh.from_pydata(verts, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Owey Rasp · measured", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Deform", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
uv(face, lambda i: coords[i])
# Correct the height of the occluded lid. Keep both eye rims proud of
# the surrounding malar plane now that the gaze faces out into the yard.
for idx in (33, 133):
    mesh.vertices[idx].co.y -= 0.0062
for idx in (362, 263):
    mesh.vertices[idx].co.y -= 0.001
b.eyes(mesh, gaze=0.51, opening=0.00405)
for i, j in ((33, 133), (362, 263)):
    a = mesh.vertices[i].co.copy()
    c = mesh.vertices[j].co.copy()

    def brow(t):
        return (
            a.lerp(c, t)
            + Z * (0.012 + 0.005 * sin(pi * t))
            - Y * (0.003 + 0.004 * sin(pi * t))
        )

    b.tube("Grey brow", brow, lambda t: 0.0005 + 0.0023 * sin(t * pi), leather, 20)
    b.tube(
        "Bag",
        lambda t: a.lerp(c, t) - Z * (0.003 + 0.006 * sin(pi * t)) - Y * 0.002,
        lambda t: 0.0003 + 0.0015 * sin(pi * t),
        flesh,
        20,
    )
lip = material("Parched lip", (0.19, 0.078, 0.057))


def seam(t):
    x = 2 * t - 1
    return pivot + V((0.033 * x, -0.142 + 0.022 * x * x, -0.041 - 0.012 * x * x))


for i in (-1, 0, 1):
    b.tube(
        "Pursed mouth",
        lambda u: seam(u) + i * 0.0031 * Z,
        lambda u: 0.0003 + (0.0012 if not i else 0.0024) * sin(pi * u),
        lip if i else ink,
    )
profile(
    "Temples",
    pivot,
    [
        (-0.111, 0.062, 0.071, -0.016),
        (-0.086, 0.085, 0.092, -0.013),
        (-0.047, 0.096, 0.087, -0.004),
        (0.009, 0.094, 0.088, 0),
        (0.056, 0.09, 0.095, -0.006),
        (0.092, 0.055, 0.068, 0),
    ],
    front,
    lambda u, v: (290 + 12 * sin(tau * u), 110 - 53 * v),
)
hair = material("Ash grey", (0.085, 0.05, 0.032))
for s in (-1, 1):
    p = pivot + V((s * 0.097, -0.033, -0.03))
    globe("Ear", p, (0.017, 0.025, 0.031), flesh)
    globe("Concha", p + X * (s * 0.014) - Y * 0.014, (0.007, 0.014, 0.018), lip)
    band(
        "Helix",
        p + X * (s * 0.012) - Y * 0.011,
        0.029,
        0.019,
        0.005,
        flesh,
        Q(Z, -s * 0.62) @ Q(Y, pi / 2),
    )
    for i in range(20):
        a = s * (1.25 + i * 0.096)

        def lock(t):
            r = (
                0.098
                + 0.014 * sin(pi * t)
                + 0.006 * sin(i * 7)
                + 0.006 * cos(11 * t + 4 * i)
            )
            return pivot + V(
                (
                    r * sin(a - 0.22 * t * s + 0.062 * sin(7 * t + i)),
                    -r * cos(a - 0.22 * t * s + 0.062 * sin(7 * t + i)) + t * 0.029,
                    0.047 - (0.15 + 0.055 * sin(i * 16) ** 2) * t,
                )
            )

        b.tube(
            "Wisp", lock, lambda t: 0.009 * (1 - t) + 0.001, hair if i % 3 else hemp, 13
        )
hat = pivot + Z * 0.065
q = Q(Y, -0.127) @ Q(X, -0.151)
profile(
    "Marshal cap",
    hat,
    [
        (-0.019, 0.099, 0.109, 0),
        (0.008, 0.11, 0.123, -0.006),
        (0.014, 0.126, 0.132, -0.004),
        (0.03, 0.132, 0.133, 0),
        (0.051, 0.114, 0.117, -0.006),
        (0.061, 0.098, 0.104, -0.013),
        (0.07, 0.008, 0.008, -0.013),
        (0.07, 0, 0, -0.013),
    ],
    back,
    lambda u, v: (311 + 34 * sin(tau * u), 65 - 40 * v),
    turn=q,
)
band("Cap braid", hat, 0.111, 0.127, 0.006, gilt, q)
band("Crown piping", hat + q @ (0.049 * Z), 0.117, 0.122, 0.004, red, q)
globe("Badge", hat + q @ (-0.13 * Y + 0.009 * Z), (0.012, 0.005, 0.014), brass)


def bill(u, v):
    a = pi * (u - 0.5)
    return hat + q @ V(
        (
            (0.107 + 0.019 * v) * sin(a),
            -(0.115 + 0.035 * v) * cos(a),
            -0.013 + 0.008 * cos(a) - 0.007 * v,
        )
    )


b.grid("Peak", bill, 48, 8, leather)
b.tube("Peak binding", lambda u: bill(u, 1), lambda u: 0.003, iron, 48)

# A single continuous gular pouch supports four independent dental arches.
# The lower part of each palate returns under the next arch when it opens.
b.bone = "Nested jaws"


def throat(u, v):
    a = tau * u
    r = (
        0.047
        + 0.061 * max(0, sin(v * 2.04)) ** 0.7
        + 0.002 * sin(29 * a + 4 * v)
        - 0.023 * v**8
    )
    return V(
        (
            r * sin(a),
            -0.19 + 0.107 * v - (0.117 + 0.012 * v) * cos(a),
            0.91 + 0.449 * v - 0.043 * v**6 * abs(sin(a)),
        )
    )


pouch = cloth(
    "Gular pouch",
    throat,
    76,
    38,
    front,
    lambda u, v: (301 + 7 * sin(tau * u), 131 - 52 * v),
)
group = pouch.vertex_groups.new(name="Head")
for vert in pouch.data.vertices:
    w = min(1, max(0, (vert.co.z - 1.252) * 10))
    group.add([vert.index], w, "REPLACE")
    pouch.vertex_groups["Nested jaws"].add([vert.index], 1 - w, "REPLACE")
for s in (-1, 1):
    for j in range(5):

        def tendon(u):
            return throat(s * (0.053 + j * 0.018 + 0.048 * u), u * 0.924) - 0.003 * Y

        b.tube(
            "Tendon",
            tendon,
            lambda u: 0.001 + 0.005 * sin(pi * u),
            flesh if j % 2 else lip,
            26,
        )
bone = material("Yellow enamel", (0.558, 0.377, 0.211))
gum = material("Gingiva", (0.182, 0.051, 0.034))
for i in range(4):
    b.bone = f"Vertical jaw {i}"
    p = V((0, -0.246 - 0.022 * i, 1.313 - 0.084 * i))
    w = 0.069 - 0.01 * i

    def arch(u):
        a = (u - 0.5) * pi
        return p + V((w * sin(a), 0.021 * sin(a) ** 2, 0.068 * (cos(a) - 1)))

    def vault(u, v):
        a = (u - 0.5) * pi
        return arch(u) + V(
            (
                -0.009 * v * sin(a),
                (0.021 if i < 3 else 0.004) * v * cos(a) + 0.005 * v,
                -0.084 * v,
            )
        )

    b.grid("Hollow", vault, 36, 12, ink)

    def fold(u, v):
        a = (u - 0.5) * pi
        return arch(u) + V(
            (
                0.023 * sin(a) * v,
                0.053 * v * v - 0.008 * sin(pi * v),
                0.028 * v * cos(a),
            )
        )

    cloth(
        "Labial fold",
        fold,
        34,
        9,
        front,
        lambda u, v: (310 + 5 * cos(12 * u), 111 - 24 * v),
    )
    b.tube(
        "Inner lip",
        lambda u: arch(u) - 0.004 * Y,
        lambda u: 0.005 + 0.002 * sin(pi * u),
        gum,
        38,
    )
    for s in (-1, 1):
        for j in range(2):

            def cords(t):
                return arch(0.5 + 0.5 * s) + V(
                    (s * (-0.011 * t + 0.011 * j), -0.022 * t + 0.011 * j, -0.092 * t)
                )

            b.tube(
                "Outer crease",
                cords,
                lambda t: 0.004 + 0.004 * sin(t * pi),
                flesh if j else lip,
                20,
            )
    count = 14 - i * 2
    for j in range(count):
        u = (j + 0.5) / count
        l = 0.012 + 0.007 * sin(13 * j + i) ** 2
        pt = arch(u) - 0.004 * Y
        q = Q(Y, 0.9 * (u - 0.5)) @ Q(Z, (u - 0.5) * 1.03)
        profile(
            "Incisor",
            pt,
            [
                (-l, 0, 0, 0),
                (-l + 0.001, 0.004, 0.003, 0),
                (-0.007, 0.0058, 0.0055, 0),
                (0.002, 0.005, 0.004, 0),
            ],
            bone,
            None,
            10,
            q,
        )
# The deepest mouth closes into a pleated base caught in the folded cravat.
b.bone = "Nested jaws"
p = V((0, -0.304, 0.901))
profile(
    "Padded stock",
    V((0, -0.181, 0.916)),
    [
        (-0.091, 0.085, 0.054, 0),
        (-0.065, 0.131, 0.128, 0),
        (0.019, 0.132, 0.146, 0),
        (0.083, 0.101, 0.101, 0),
    ],
    back,
    lambda u, v: (235 + 15 * sin(tau * u), 225 - 49 * v),
)
band("Braided stock", V((0, -0.182, 0.863)), 0.135, 0.125, 0.006, hemp)
globe("Throat lining", p, (0.044, 0.022, 0.056), gum)
for i in range(-2, 3):
    b.tube(
        "Plica",
        lambda t: p
        + V(
            (
                i * (0.004 + 0.008 * t),
                -0.02 + 0.004 * (i * i) - 0.005 * sin(pi * t),
                -0.02 + 0.068 * t,
            )
        ),
        lambda t: 0.002 + 0.004 * sin(pi * t),
        lip,
        15,
    )
for s in (-1, 1):

    def cravat(u, v):
        return p + V(
            (
                s * (0.202 * u - 0.002),
                -0.028 + 0.152 * max(u, 0) ** 1.7 + 0.023 * sin(9 * v),
                -0.068 + 0.187 * u + 0.079 * v,
            )
        )

    cloth(
        "Woven cravat", cravat, 36, 13, front, lambda u, v: (345 + 31 * u, 258 - 24 * v)
    )
    b.tube("Folded edge", lambda u: cravat(u, 0.92), lambda u: 0.004, gilt)
globe("Gorget stud", p - 0.043 * Y - 0.018 * Z, (0.023, 0.011, 0.023), brass)
globe("Enamel", p - 0.053 * Y - 0.018 * Z, (0.014, 0.006, 0.014), red)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    breathe = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0
    draw = beat("Attack", 0, 0.302, 0.344, 0.553)
    cry = beat("Attack", 0.337, 0.571, 0.606, 0.918)
    recoil = beat("Attack", 0.62, 0.779, 0.807, 1)
    hit = beat("Hit", 0, 0.193, 0.272, 0.84)
    daze = beat("Hit", 0.222, 0.475, 0.548, 1)
    toll = beat("Victory", 0.04, 0.423, 0.638, 0.852)
    look = beat("Victory", 0.32, 0.628)
    hush = beat("Yield", 0, 0.298, 0.39, 0.634)
    bow = beat("Yield", 0.22, 0.786)
    wave = sin(4 * p) * toll
    pitch = (
        0.034 * breathe
        + 0.041 * step**2
        - 0.18 * draw
        + 0.422 * cry
        - 0.095 * recoil
        - 0.19 * hit
        + 0.113 * daze
        - 0.12 * toll
        + 0.329 * bow
    )
    twist = 0.064 * step + 0.17 * draw - 0.091 * cry + 0.186 * hit - 0.115 * look
    key(
        "Spine",
        Q(X, pitch) @ Q(Z, twist) @ Q(Y, 0.048 * step - 0.137 * daze + 0.108 * hush),
        Z
        * (0.006 * breathe - 0.027 * step**2 - 0.061 * bow - 0.046 * cry - 0.025 * hit),
    )
    key(
        "Head",
        Q(
            X,
            -0.04 * breathe
            - 0.074 * draw
            - 0.309 * cry
            + 0.127 * recoil
            - 0.175 * hit
            + 0.24 * bow
            - 0.103 * toll
            + 0.063 * step,
        )
        @ Q(
            Z, 0.122 * breathe - 0.11 * step + 0.226 * daze + 0.433 * look - 0.21 * hush
        ),
        Z * (0.014 * draw + 0.014 * cry - 0.018 * bow),
    )
    key(
        "Nested jaws",
        Q(X, -0.174 * cry - 0.034 * draw + 0.06 * bow),
        -Y * (0.007 * breathe + 0.016 * draw + 0.01 * cry),
    )
    for i in range(4):
        delay = i * 0.053
        pull = beat(
            "Attack", 0.025 + delay, 0.234 + delay, 0.349 + delay, 0.432 + delay
        )
        sound = beat(
            "Attack",
            0.393 + delay * 0.5,
            0.531 + delay * 0.5,
            0.58 + delay * 0.5,
            0.763 + delay * 0.5,
        )
        flutter = (
            (sin(2 * p + 0.92 * i) - sin(0.92 * i)) if name in ("Idle", "Move") else 0
        )
        key(
            f"Vertical jaw {i}",
            Q(
                X,
                -0.204 * pull
                - 0.115 * sound
                + 0.046 * flutter
                - 0.163 * toll
                + 0.146 * daze
                + 0.09 * bow,
            ),
            -Y * (0.006 * pull + 0.011 * sound + 0.002 * flutter)
            + Z * (0.009 * pull + 0.003 * flutter + 0.008 * sound - 0.009 * bow),
        )
    key(
        "Handbell",
        Q(
            X,
            -pitch
            + 0.26 * draw
            - 0.58 * cry
            + 0.226 * recoil
            + 0.65 * wave
            + 0.092 * step,
        )
        @ Q(Y, 0.147 * step + 0.286 * hit - 0.31 * bow),
    )
    for s in (-1, 1):
        k = f".{s}"
        key(
            "Foot" + k,
            Q(),
            Y * (0.13 * step * s)
            + Z * (0.069 * max(0, s * cos(p)) ** 2 if name == "Move" else 0),
        )
        key(
            "Train" + k,
            Q(X, -pitch * 0.88 - 0.254 * step * s + 0.079 * recoil)
            @ Q(Y, -s * (0.078 * cry + 0.054 * hit + 0.024 * breathe + 0.073 * bow)),
        )
    # Counterturn at the wrist so the lantern's centre of mass follows the
    # lift. The queue ribbon continues moving after the shaft stops.
    arm = Q(
        X,
        -0.18 * step
        - 0.62 * draw
        - 0.367 * cry
        - 0.18 * hit
        - 0.901 * toll
        - 0.29 * bow,
    ) @ Q(Y, 0.247 * draw + 0.536 * cry + 0.226 * daze + 0.207 * toll)
    lower = Q(
        X,
        -0.42 * draw
        - 0.246 * cry
        - 0.183 * hit
        - 0.27 * toll
        - 0.182 * bow
        - 0.08 * breathe
        - 0.05 * step,
    )
    key("Arm.-1", arm)
    key("Forearm.-1", lower)
    key(
        "Hand.-1",
        (arm @ lower).inverted()
        @ Q(
            X,
            -pitch
            + 0.65 * draw
            + 0.753 * cry
            - 0.19 * recoil
            + 0.36 * hit
            + 0.232 * toll
            + 0.48 * bow
            + 0.19 * step,
        )
        @ Q(Y, -0.153 * draw + 0.34 * cry - 0.25 * hit - 0.16 * wave),
    )
    key(
        "Wick ribbon",
        Q(
            Z,
            0.275 * step
            + 0.372 * breathe
            - 0.646 * draw
            + 0.907 * cry
            - 0.32 * hit
            + 0.874 * wave
            + 0.213 * bow,
        )
        @ Q(Y, 0.37 * draw + 0.48 * recoil + 0.4 * hit),
    )
    key(
        "Arm.1",
        Q(
            X,
            0.219 * step
            + 0.268 * draw
            - 0.853 * cry
            + 0.208 * recoil
            - 0.422 * hit
            - 0.601 * toll
            + 0.188 * bow,
        )
        @ Q(
            Y, -0.145 * draw - 0.296 * cry - 0.322 * daze - 0.627 * toll - 0.281 * hush
        ),
    )
    key(
        "Forearm.1",
        Q(
            X,
            -0.52 * draw
            - 0.331 * cry
            - 0.433 * hit
            - 0.74 * toll
            - 0.413 * hush
            + 0.08 * step,
        ),
    )
    key(
        "Hand.1",
        Q(
            Z,
            0.23 * breathe
            - 0.326 * draw
            + 0.431 * cry
            - 0.27 * daze
            + 0.72 * look
            - 0.316 * bow,
        )
        @ Q(X, 0.106 * step - 0.448 * hit + 0.225 * recoil + 0.15 * wave),
    )


bake(rig, (92, 32, 56, 18, 64, 46), pose)
