"""Dune Flask Beetle. Paired glass elytra over a ribbed salt-crusted abdomen."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 26949
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(5936)
tau = 2 * pi


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def smooth(line, t):
    n = len(line) - 1
    i = max(0, min(n - 1, int(t)))
    a, b, c, d = [line[min(n, max(j, 0))] for j in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


verts = []
weights = []
uvs = []
faces = []
indices = []
materials = []


def group(n):
    return ((n, 1),)


def mix(n, m, t):
    return ((n, 1 - t), (m, t))


def grid(rows, cols, sample, mat, reverse=False):
    base = len(verts)
    if mat not in materials:
        materials.append(mat)
    index = materials.index(mat)
    for i in range(rows + 1):
        for j in range(cols + 1):
            p, w, uv = sample(i / rows, j / cols)
            assert isinstance(w, tuple), (sample, w, mat)
            verts.append(p)
            weights.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


def oval(p, x, y, z, mat, w, n=14, m=9, patch=(0.453, 0.357)):
    def at(u, v):
        a = tau * v
        point = p + sin(u * pi) * (x * cos(a) + y * sin(a)) - z * cos(u * pi)
        return (
            point,
            w,
            (patch[0] + 0.023 * cos(a), patch[1] + 0.019 * sin(a) + 0.043 * (u - 0.5)),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def tube(curve, radius, w, mat, n=10, k=6, texture=None):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (curve(min(1, u + 0.0001)) - curve(max(0, u - 0.0001))).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def at(u, v):
        a, b = frames[round(u * n)]
        r = radius(u) if callable(radius) else radius
        weight = w(u) if callable(w) else w
        coords = texture(u, v) if texture else (u, v)
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, coords

    grid(n, k, at, mat)


F, R = -Y, X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 600, 1 - y / 600


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)

front = paint("Brass carapace", folder / "march-concepts/dune_flask_beetle.webp")
rear = paint(
    "Salted cobalt", folder / "march-back-paintings/dune_flask_beetle-rear.webp"
)
glass = paint("Flask", folder / "march-concepts/dune_flask_beetle.webp")
for m in (glass, rear):
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.313
    bs.inputs["Metallic"].default_value = 0.28
dark = material("Seams", (0.022, 0.012, 0.01))
copper = material("Scutes", (0.132, 0.059, 0.022))
lip = material("Rolled gold", (0.374, 0.206, 0.084))
salt = material("Salt", (0.581, 0.485, 0.38))
jet = material("Compound eye", (0.009, 0.006, 0.011))
sea = material("Meniscus", (0.17, 0.57, 0.75))
foam = material("Glint", (0.69, 0.81, 0.95))
jet.roughness = 0.106
light = material("Amber", (0.28, 0.115, 0.048))
lip.metallic = 0.56
lip.roughness = 0.357
root = P(0, 0, 0.51)
head = P(0, 0.715, 0.492)
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.11


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Head", head, P(0, 1.085, 0.261), "Root")
for s in sides:
    joint(
        f"Mandible.{s}", P(0.068 * s, 1.033, 0.276), P(0.064 * s, 1.205, 0.085), "Head"
    )
    joint(f"Feeler.{s}", P(0.105 * s, 1.031, 0.355), P(0.468 * s, 1.36, 0.565), "Head")
    joint(f"Glass.{s}", P(0.007 * s, -0.035, 1.09), P(0.61 * s, -0.035, 0.493), "Root")
    joint(
        f"Tide.{s}", P(0.55 * s, -0.035, 0.795), P(0.55 * s, 0.221, 0.795), f"Glass.{s}"
    )
    for j in range(3):
        n = f"Leg.{j}.{s}"
        d = 0.458 - 0.426 * j
        k = 1 - j
        a, b, c, e = legs[n] = [
            P(x * s, y, z)
            for x, y, z in [
                (0.283, d, 0.398),
                (0.737 - 0.055 * k * k, d + 0.138 * k, 0.605),
                (0.986 - 0.049 * k * k, d + 0.352 * k, 0.054),
                (1.113 - 0.05 * k * k, d + 0.524 * k, 0.008),
            ]
        ]
        joint(n, a, b, "Root")
        joint(n + ".Lower", b, c, n)
        joint(n + ".Foot", c, e, n + ".Lower")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
skull = group("Head")


def bead(p, r, w, m, n=7):
    oval(p, X * r, Y * r, Z * r, m, w, n, 5)


def stem(a, b, r, w, m, k=7):
    tube(lambda u: a.lerp(b, u), r, w, m, 5, k)


def spine(p, q, r, w, m):
    stem(p, q, lambda u: r * (1 - u) ** 0.75, w, m, 5)


# Underlapping abdominal rings and the narrow articulated collar.
oval(P(0, -0.139, 0.472), X * 0.553, Y * 0.869, Z * 0.318, dark, body, 32, 19)
for j in range(8):
    d = 0.249 - 0.163 * j
    a = (1 - ((d + 0.152) / 0.941) ** 2) ** 0.5
    oval(
        P(0, d, 0.464),
        X * (0.56 * a),
        Y * 0.209,
        Z * (0.319 * a),
        front,
        body,
        28,
        14,
        (0.317, 0.519),
    )
    tube(
        lambda u: P(
            0.535 * a * cos(pi * u), d - 0.094, 0.467 - 0.306 * a * sin(pi * u)
        ),
        0.009,
        body,
        copper,
        24,
    )
for i in range(2):
    center = P(0, 0.495 + 0.195 * i, 0.535 - 0.088 * i)
    oval(
        center,
        X * (0.386 - 0.107 * i),
        -F * 0.308,
        Z * 0.219,
        front,
        body,
        32,
        18,
        (0.392, 0.516),
    )
    tube(
        lambda u: center
        + P((0.339 - 0.098 * i) * cos(pi * u), 0.139, 0.19 * sin(pi * u)),
        0.014,
        body,
        lip,
        28,
    )
# Longitudinal split, beaded gasket, salt islands and a moving brine boundary.
for s in sides:
    shell = group(f"Glass.{s}")
    tide = group(f"Tide.{s}")

    def dome(t, v):
        a = pi * t
        b = v * pi / 2
        h = sin(a) ** 0.73
        return P(
            s * (0.007 + 0.641 * h * cos(b)),
            0.917 * cos(a) - 0.184,
            0.465
            + 0.109 * cos(a)
            + 0.678 * h * sin(b)
            + 0.014 * sin(a * 9) * cos(b) ** 5,
        )

    def skins(t, v):
        x, y, z = dome(t, v)
        # Reproject both paintings onto the curved cobalt halves.
        if t < 0.70:
            coords = uv(281 + 223 * t + 52 * abs(x), 245 - 66 * v + 16 * cos(5 * t))
        else:
            coords = (
                (251 + s * abs(x) * 174) / 500,
                (500 - (275 - (z - 0.384) * 180)) / 500,
            )
        wt = min(1, max(0, 1 - abs(v - 0.324) * 4.6)) * sin(pi * t) ** 2
        return V((x, y, z)), mix(f"Glass.{s}", f"Tide.{s}", wt), coords

    for section in (0, 1):
        grid(
            30,
            26,
            lambda u, v: skins(0.7 + 0.3 * u if section else 0.69999 * u, v),
            glass if not section else rear,
            s > 0,
        )
    tube(lambda v: dome(0.7, v), 0.013, shell, copper, 32)
    tube(lambda v: dome(0.704, v), 0.007, shell, lip, 32)
    tube(lambda u: dome(u, 0), 0.023, shell, copper, 66)
    tube(lambda u: dome(u, 0.017), 0.011, shell, lip, 66)
    tube(lambda u: dome(u, 1), 0.009, shell, lip, 64)
    for j in range(19):
        bead(
            dome(0.08 + 0.046 * j, 0.018) + X * s * 0.017,
            0.012,
            shell,
            salt if j % 4 == 0 else lip,
        )

    def wave(u):
        t = 0.239 + u * 0.457
        v = (
            0.31
            - 0.041 * cos(t * pi)
            + 0.057 * cos(2 * pi * u)
            + 0.004 * sin(6 * pi * u)
        )
        return dome(t, v) + P(s * 0.004, 0, 0.003)

    def water(u):
        t = 0.239 + u * 0.457
        return mix(f"Glass.{s}", f"Tide.{s}", sin(pi * t) ** 2)

    tube(wave, lambda u: 0.007 * sin(pi * u) ** 0.52, water, sea, 52)
    for j in range(32):
        u = r(0.052, 0.96)
        bead(
            wave(u) + P(0.003 * s, 0, r(0.001, 0.009)), r(0.002, 0.007), water(u), foam
        )
    for j in range(63):
        a = r(0.089, 0.883)
        b = r(0.013, 0.092) if j < 43 else r(0.77, 0.996)
        p = dome(a, b)
        for k in range(3):
            bead(
                p + P(s * 0.001, r(-0.013, 0.013), r(-0.01, 0.01)),
                r(0.004, 0.014),
                shell,
                rng.choice((salt, copper, lip)),
                5,
            )
# Broad facial shield, protruding eyes and a forked lower jaw.
oval(P(0, 0.93, 0.361), X * 0.214, Y * 0.228, Z * 0.159, dark, skull, 26, 16)


def shield(u, v):
    a = pi * v
    width, height, base = profile(
        [
            (0.209, 0.162, 0.39),
            (0.243, 0.157, 0.355),
            (0.196, 0.135, 0.316),
            (0.086, 0.071, 0.287),
        ],
        u,
    )
    return (
        P(-width * cos(a), 0.748 + 0.417 * u + 0.031 * sin(a), base + height * sin(a)),
        skull,
        uv(190 + 22 * cos(a), 307 + 53 * u - 9 * sin(a)),
    )


grid(18, 24, shield, front, True)
tube(lambda t: shield(0.994, t)[0], 0.009, skull, lip, 20)
for s in sides:
    eye = P(0.169 * s, 1.023, 0.356)
    bead(eye, 0.078, skull, copper, 16)
    bead(eye + P(0.014 * s, 0.012, 0.005), 0.068, skull, jet, 22)
    bead(eye + P(0.047 * s, 0.056, 0.035), 0.011, skull, foam)
    tube(lambda u: shield(u, 0 if s < 0 else 1)[0], 0.012, skull, copper, 22)
    jaw = group(f"Mandible.{s}")
    claw = [
        P(s * x, d, h)
        for x, d, h in [
            (0.057, 1.033, 0.274),
            (0.105, 1.118, 0.212),
            (0.111, 1.2, 0.126),
            (0.038, 1.242, 0.066),
        ]
    ]
    tube(
        lambda t: path(claw, t), lambda t: 0.059 * (1 - t) ** 0.72, jaw, copper, 22, 12
    )
    for j in range(3):
        q = path(claw, 0.28 + 0.177 * j)
        spine(q, q + P(-s * 0.063, 0.035, -0.021), 0.025, jaw, lip)
    feeler = group(f"Feeler.{s}")

    def palp(u):
        return P(
            s * (0.107 + 0.456 * u), 1.028 + 0.296 * u, 0.341 + 0.29 * sin(1.928 * u)
        )

    tube(palp, 0.009, feeler, dark, 25)
    for j in range(11):
        a = j / 11
        tube(
            lambda u: palp(a + u / 11),
            lambda u: (0.013 + 0.022 * a * a) * sin(pi * u) ** 0.5,
            feeler,
            copper if j < 10 else dark,
            7,
            7,
        )
        bead(palp(a), 0.012, feeler, lip)
for n, (a, b, c, e) in legs.items():
    s = 1 if a.x > 0 else -1
    for i, (p, q, w) in enumerate(
        [(a, b, group(n)), (b, c, group(n + ".Lower")), (c, e, group(n + ".Foot"))]
    ):
        axis = q - p
        scale = (0.086, 0.054, 0.022)[i]
        bead(p, scale * 0.84, w, dark, 11)

        def radius(t):
            return (
                scale
                * (0.77 + 0.256 * sin(t * pi * 1.2) + 0.119 * sin(11 * pi * t))
                * (1 - 0.31 * t)
            )

        tube(lambda t: p + t * axis, radius, w, front, 24, 9, patch(301, 355, 9, 21))
        for u in (0.164, 0.835):
            stem(p + axis * u, p + axis * (u + 0.035), radius(u) * 1.046, w, lip, 9)
        if i < 2:
            for j in range(4):
                t = 0.24 + 0.163 * j
                v = p + t * axis
                spine(
                    v,
                    v + axis * 0.143 + P(0.086 * s, 0.031 * (-1) ** j, 0.024),
                    0.026,
                    w,
                    copper,
                )
        else:
            for k in sides:
                toe = e + P(0.068 * s, 0.031 * k, -0.008)
                tube(
                    lambda t: e.lerp(toe, t) + Z * 0.018 * sin(pi * t),
                    lambda t: 0.012 * (1 - t),
                    w,
                    dark,
                    7,
                )
mesh = bpy.data.meshes.new("Cobalt flask and salt")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Dune Flask Beetle · Salt Waste Frontier", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = True
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Brine", "ARMATURE").object = rig

import numpy as np
from mathutils import Matrix

# At each sampled pose solve the roll height against the deformed surface.
# The support moves from feet to folded jaw to shell and back onto feet.
coords = np.array(verts)
by_joint = {n: [] for n in vg}
for i, ws in enumerate(weights):
    for n, w in ws:
        if w > 0:
            by_joint[n].append((i, w))
parts = []
for n, ws in by_joint.items():
    if not ws:
        continue
    ids, w = zip(*ws)
    parts.append((n, list(ids), np.array(w), coords[list(ids)]))
counts = dict(Idle=92, Move=28, Attack=84, Hit=18, Victory=72, Yield=58)


def pose(name, t, p, key, beat):
    f = t * counts[name]
    transforms = {}

    def put(n, q=Q(), offset=V((0, 0, 0))):
        bone = rig.data.bones[n]
        h = bone.head_local
        m = (
            Matrix.Translation(h + offset)
            @ q.to_matrix().to_4x4()
            @ Matrix.Translation(-h)
        )
        if bone.parent:
            m = transforms[bone.parent.name] @ m
            key(n, q, offset)
        transforms[n] = m

    def attack(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    run = float(name == "Move")
    tip = attack(4, 19, 23, 30)
    tuck = attack(19, 28, 36, 42)
    roll = ease((f - 23) / 19) if name == "Attack" else 0
    impact = attack(38, 42, 43, 54)
    surge = attack(24, 42, 46, 73)
    stun = beat("Hit", 0, 0.21, 0.27, 1)
    fall = beat("Yield", 0.06, 0.872)
    cheer = beat("Victory", 0.02, 0.31, 0.68, 0.98)
    tilt = 0.32 * tip + 0.18 * stun + 0.026 * sin(p) * run
    rotation = Q(X, tau * roll - 0.193 * cheer + 0.094 * impact) @ Q(
        Y, tilt + 2.712 * fall
    )
    shift = P(
        0.073 * tip,
        1.07 * surge - 0.062 * tip - 0.088 * stun,
        0.008 * sin(2 * p) - 0.055 * impact,
    )
    put("Root", rotation, shift)
    put(
        "Head",
        Q(
            X,
            0.056 * sin(2 * p)
            + 1.09 * tuck
            - 0.139 * stun
            - 0.265 * cheer
            - 0.119 * impact,
        )
        @ Q(Z, 0.088 * sin(p) + 0.17 * stun),
        P(0, -0.242 * tuck, 0.094 * tuck),
    )
    for s in sides:
        put(
            f"Feeler.{s}",
            Q(X, -0.156 * sin(3 * p + s) + 0.45 * stun - 1.47 * tuck - 0.42 * tip)
            @ Q(Z, s * (0.173 * sin(p) + 0.315 * cheer - 1.05 * tuck)),
        )
        put(
            f"Mandible.{s}",
            Q(Z, s * (0.203 * (1 - cos(3 * p)) + 0.501 * impact + 0.258 * tip)),
        )
        put(
            f"Glass.{s}",
            Q(
                Y,
                -s
                * (0.035 * (1 - cos(p)) + 0.708 * cheer + 0.168 * stun + 0.12 * fall),
            ),
        )
        wave = (
            0.019 * sin(p)
            + 0.114 * attack(8, 21, 24, 32)
            - 0.043 * attack(27, 34, 36, 42)
            + 0.067 * impact
            + 0.054 * stun
        )
        put(f"Tide.{s}", Q(X, wave * 0.376), P(-0.42 * wave, 0, s * wave))
    for n, (a, b, c, e) in legs.items():
        s = 1 if a.x > 0 else -1
        j = int(n.split(".")[1])
        k = s * (-1) ** j
        phase = p if run else (f - 46) * tau / 14
        back = attack(43, 49, 70, 78)
        stride = run + back
        step = max(0, k * sin(phase)) ** 2 * stride
        pull = tuck + 0.61 * fall
        target = c + P(
            -s * 0.654 * pull,
            0.113 * k * cos(phase) * stride - 0.172 * (1 - j) * pull,
            0.138 * step + 0.239 * pull + 0.173 * cheer * (j == 0),
        )
        # Keep the tripod steady under the tipping body until it folds.
        correction = (
            Q(Y, -tilt) @ (target - root - P(shift.x, -0.062 * tip, shift.z)) + root
        )
        # Swing the knee aft and fold the shin back along the shell rim.
        # A direct ankle solve alone would drive the shins through the belly.
        fold = {}
        plant(legs, lambda label, q: fold.update({label: q}), n, correction - c)
        upper = (b - a).rotation_difference(P(0.398 * s, -0.266, -0.068))
        lower = (c - b).rotation_difference(P(-0.126 * s, 0.545, -0.161))
        top = fold[n].slerp(upper, tuck)
        shin = (fold[n] @ fold[n + ".Lower"]).slerp(lower, tuck)
        put(n, top)
        put(n + ".Lower", top.inverted() @ shin)
        put(n + ".Foot", shin.inverted() @ Q(Z, s * 0.51 * tuck))
    z = np.zeros(len(verts))
    for n, ids, w, xyz in parts:
        a, b, c, d = transforms[n][2]
        z[ids] += w * (a * xyz[:, 0] + b * xyz[:, 1] + c * xyz[:, 2] + d)
    key("Root", rotation, shift - Z * float(z.min()))


bake(rig, tuple(counts.values()), pose)
