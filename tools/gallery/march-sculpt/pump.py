"""Bess Arn, restored pump keeper. Run against the factionless studio candidate."""

import bpy, bmesh, sys, random
from pathlib import Path
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from measured import fit_face, paint, uv
from portrait import material, portrait, finish
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 18655
rig = body.find_armature()
brush = portrait(rig)
rng = random.Random(118)
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(
    bm,
    geom=[
        v
        for v in bm.verts
        if (v.co.z < 0.22 and v.co.x > 0)
        or v.co.z > 1.563
        or (v.co.x > 0.238 and 1.137 < v.co.z < 1.47)
    ],
    context="VERTS",
)
for v in bm.verts:
    if v.co.y > 0:
        v.co.y *= 0.73
bm.to_mesh(body.data)
bm.free()
concept = paint("Bess", folder / "march-concepts/bess_arn.webp")
rear = paint("Crossed leather", folder / "march-back-paintings/bess_arn-rear.webp")
pivot = V((0.055, 0.008, 1.652))
local, right, front, up, verts, skin = fit_face(
    folder, "bess_arn", rig, brush, concept, pivot, 0.32, 0.19, 2.1, False, 0.57, 0.0036
)
hair = [
    material("Twist " + str(i), (0.023 * k, 0.012 * k, 0.008 * k))
    for i, k in enumerate((0.36, 0.72, 1, 1.7))
]
leather = material("Oak bark", (0.057, 0.026, 0.014))
brass = material("Dull brass", (0.32, 0.177, 0.066))
copper = material("Raised copper", (0.314, 0.094, 0.037))
iron = material("Iron scale", (0.064, 0.054, 0.046))
flax = material("Sleeve fold", (0.225, 0.152, 0.095))
hand = material("Weathered palm", (0.19, 0.088, 0.048))
for metal in [brass, copper, iron]:
    metal.metallic = 0.73
    metal.roughness = 0.42


def bulb(p, x, y, z, mat):
    brush.grid(
        "Volume",
        lambda t, v: p
        + (x * cos(2 * pi * t) + y * sin(2 * pi * t)) * sin(pi * v)
        + z * cos(pi * v),
        22,
        14,
        mat,
    )


def ring(p, x, y, r, mat):
    brush.tube(
        "Binding",
        lambda t: p + x * cos(t * 2 * pi) + y * sin(t * 2 * pi),
        lambda t: r,
        mat,
        36,
    )


def bar(a, b, r, mat):
    brush.tube("Shaft", lambda t: a.lerp(b, t), lambda t: r, mat, 10)


brush.bone = "Spine"
bulb(pivot - Z * 0.135, X * 0.07, Y * 0.066, Z * 0.137, skin)
brush.bone = "Head"
bulb(local(0, -0.012, 0.015), right * 0.093, front * 0.088, Z * 0.119, hair[0])
bun = local(-0.036, -0.114, 0.027)
bulb(bun, right * 0.079, front * 0.058, Z * 0.074, hair[1])
# Irregular part sweeping from the temples to a pinned knot.
# Short waves comb back from an off-centre part.
for i in range(114):
    s = -1 if i % 2 else 1
    a = rng.uniform(-1.22, 0.93)
    phase = rng.random() * 6.28
    spread = rng.uniform(0.076, 0.10)

    def strand(t):
        b = a - 1.46 * t
        w = sin(15 * t + phase)
        return local(
            s * (0.018 + spread * sin(t * 2.88) + 0.006 * w),
            0.076 * sin(b) + 0.006 * w - 0.042 * t,
            0.026 + (0.091 + 0.009 * sin(18 * t + phase)) * cos(b) - 0.02 * t,
        )

    brush.tube(
        "Swept lock", strand, lambda t: 0.0068 * (1 - 0.75 * t), rng.choice(hair), 24
    )
for i in range(54):
    a = i * 2.4
    phase = rng.random() * 6.28

    def knot(t):
        k = a + 5 * t
        return (
            bun
            + (right * cos(k) + Z * sin(k))
            * (0.073 + 0.009 * cos(t * 22 + phase))
            * sin(pi * t)
            + front * (0.063 * cos(pi * t) + 0.009 * sin(22 * t + a))
        )

    brush.tube(
        "Knot", knot, lambda t: 0.004 + rng.random() * 0.003, rng.choice(hair), 25
    )
for s in (-1, 1):
    bulb(local(s * 0.09, 0.012, -0.018), right * 0.014, front * 0.017, Z * 0.029, hand)
    for j in range(12):
        h = rng.uniform(0.07, 0.185)
        f = rng.uniform(0.015, 0.068)
        brush.tube(
            "Flyaway",
            lambda t: local(
                s * (0.081 + 0.014 * sin(14 * t + j) + 0.017 * sin(t * pi)),
                f + 0.012 * sin(t * 13 + j),
                0.063 - t * h,
            ),
            lambda t: 0.0043 * (1 - 0.94 * t),
            rng.choice(hair),
            25,
        )
for s in (-1, 1):
    for i in range(42):
        f = i / 41
        phase = rng.random() * pi * 2

        def temple(t):
            a = 0.21 + t * 1.46
            return local(
                s
                * ((0.088 + 0.01 * sin(pi * f)) * cos(a) + 0.006 * sin(t * 17 + phase)),
                0.051 - 0.091 * f - 0.114 * t + 0.007 * sin(t * 13 + phase),
                0.048 - 0.083 * f + 0.025 * sin(t * 4) + 0.014 * sin(15 * t + phase),
            )

        brush.tube(
            "Temple waves",
            temple,
            lambda t: 0.0075 * (1 - 0.77 * t),
            rng.choice(hair),
            21,
        )
# Restore the painted rear to curved cloth, with harness and a gathered skirt.
brush.bone = "Spine"


def shape(z, rows):
    for (za, ra), (zb, rb) in zip(rows, rows[1:]):
        if z <= zb:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return rows[-1][1]


def drape(u, v):
    a = (u - 0.5) * (3.33 + 0.57 * v)
    z = 1.525 - v * 1.274 + 0.021 * v * sin(12 * a)
    r = shape(
        z,
        [
            (0.17, 0.341),
            (0.7, 0.314),
            (0.975, 0.291),
            (1.148, 0.207),
            (1.35, 0.211),
            (1.49, 0.204),
            (1.525, 0.126),
        ],
    )
    r += 0.014 * (sin(14 * a + v * 6) + 0.43 * cos(24 * a)) * v
    return V((0.04 + r * sin(a), 0.019 + (0.81 * r + 0.009 * cos(17 * a)) * cos(a), z))


coat = brush.grid("Folded back", drape, 104, 75, rear)
uv(
    coat,
    lambda i: (
        0.532 - (i % 105 / 104 - 0.5) * (0.153 + 0.23 * (i // 105 / 75)),
        0.84 - 0.701 * (i // 105 / 75),
    ),
)
for side in (-1, 1):

    def strap(t, v):
        return (
            drape(
                0.5 + side * (0.223 - 0.438 * t) + 0.049 * (v - 0.5), 0.024 + 0.249 * t
            )
            + Y * 0.012
        )

    brush.grid("Harness", strap, 52, 6, leather)
    for i in range(7):
        bulb(
            strap(0.12 + 0.126 * i, 0.5) + Y * 0.004,
            X * 0.005,
            Y * 0.004,
            Z * 0.005,
            brass,
        )
    brush.tube(
        "Hem", lambda t: drape(0.5 + side * t * 0.5, 1), lambda t: 0.005, leather, 56
    )
# Riveted brace on the arm braced against the hip.
elbow = V((-0.295, -0.117, 1.318))
axis = V((0.64, -0.15, -0.75)).normalized()
cross = axis.cross(Y).normalized()
radial = axis.cross(cross)
for i in range(4):
    p = elbow + axis * (0.034 + i * 0.039)
    r = 0.074 - i * 0.006
    ring(p, cross * r, radial * r, 0.009, leather)
    ring(p, cross * r, radial * r, 0.004, copper)
for i in range(8):
    a = i * pi / 4
    n = cross * sin(a) + radial * cos(a)
    bar(elbow + n * 0.076, elbow + axis * 0.159 + n * 0.057, 0.005, copper)
p = elbow - Y * 0.076
bulb(p, X * 0.059, Y * 0.022, Z * 0.059, copper)
ring(p - Y * 0.018, X * 0.046, Z * 0.046, 0.006, brass)
for i in range(8):
    a = i * pi / 4
    bulb(
        p - Y * 0.024 + 0.044 * (X * sin(a) + Z * cos(a)),
        X * 0.006,
        Y * 0.005,
        Z * 0.006,
        iron,
    )
bulb(p - Y * 0.024, X * 0.019, Y * 0.007, Z * 0.019, brass)
# Remodel the sleeve down to the knuckles rather than retain the empty fist.
shoulder = V((0.201, 0.067, 1.423))
joint = V((0.266, 0.042, 1.164))
wrist = V((0.337, -0.112, 1.32))
grip = wrist + V((0.012, -0.048, 0.02))
bulb(V((0.172, 0.08, 1.346)), X * 0.091, Y * 0.13, Z * 0.18, leather)
brush.bone = "Arm.1"


def blouse(t, v):
    a = t * 2 * pi
    r = (0.086 + 0.016 * cos(a * 5 + v * 3) + 0.007 * sin(v * 27 + a * 2)) * (
        1 - 0.26 * v**3
    )
    return shoulder.lerp(joint, v * 0.83 - 0.22) + X * r * cos(a) + Y * r * sin(a)


sleeve = brush.grid("Gathered linen", blouse, 63, 32, concept)
uv(
    sleeve,
    lambda i: (0.447 + 0.028 * cos(i % 64 * pi / 31.5), 0.83 - 0.083 * (i // 64 / 32)),
)
for j in range(4):

    def rolled(t, v):
        a = 2 * pi * t
        return shoulder.lerp(joint, 0.49 + 0.061 * j + 0.06 * v) + V(
            (0.083 * cos(a), 0.087 * sin(a), 0.007 * sin(4 * a))
        ) * (1 + 0.071 * sin(pi * v) - 0.035 * j)

    fold = brush.grid("Rolled cuff", rolled, 42, 7, concept)
    uv(
        fold,
        lambda i: (
            0.434 + 0.022 * sin(i % 43 * pi / 21),
            0.752 + 0.022 * (i // 43 / 7),
        ),
    )


def cap(t, v):
    a = 2 * pi * t
    r = 0.096 + 0.008 * cos(a * 7 + 3 * v) + 0.004 * sin(28 * v + 3 * a)
    return shoulder + V(
        (r * cos(a) * sin(pi * v), r * sin(a) * sin(pi * v), 0.095 * cos(pi * v))
    )


peak = brush.grid("Shoulder", cap, 40, 24, concept)
uv(
    peak,
    lambda i: (0.453 + 0.034 * cos(i % 41 * pi / 20), 0.836 - 0.089 * (i // 41 / 24)),
)
# Close the inside of the cuff, including when the elbow straightens.
bulb(
    shoulder.lerp(joint, 0.714),
    X * 0.074,
    Y * 0.073,
    (joint - shoulder) * 0.156,
    leather,
)
brush.tube(
    "Exposed elbow",
    lambda t: shoulder.lerp(joint, 0.603 + t * 0.397),
    lambda t: 0.062 - 0.017 * t,
    hand,
)
brush.bone = "Forearm.1"
brush.tube(
    "Lower arm",
    lambda t: joint.lerp(wrist, t),
    lambda t: 0.043 + 0.011 * sin(pi * t) - 0.012 * t,
    hand,
)
bulb(joint, X * 0.049, Y * 0.049, Z * 0.051, hand)
brush.bone = "Hand.1"
bulb(wrist.lerp(grip, 0.5), X * 0.043, Y * 0.051, Z * 0.052, hand)
keyAxis = V((0.133, 0.027, 0.991)).normalized()
for i in range(4):

    def finger(t):
        a = -0.83 + 3.96 * t
        return (
            grip
            + keyAxis * (0.029 - 0.019 * i)
            + X * 0.028 * cos(a)
            + Y * 0.028 * sin(-a)
        )

    brush.tube("Finger", finger, lambda t: 0.0108 - 0.002 * t, hand)
brush.tube(
    "Thumb",
    lambda t: wrist.lerp(grip - X * 0.019 - Y * 0.016 + Z * 0.033, t)
    - X * 0.029 * sin(pi * t),
    lambda t: 0.015 - 0.004 * t,
    hand,
)
brush.bone = "Implement"
base = grip - keyAxis * 0.294
top = grip + keyAxis * 0.174
bar(base, top, 0.014, iron)
ring(base - keyAxis * 0.028, X * 0.028, keyAxis * 0.029, 0.008, brass)
for s in (-1, 1):

    def fork(t):
        a = pi * t * 0.87
        return (
            top
            + X * s * (0.077 * sin(a * 0.82) + 0.011 * sin(a))
            + keyAxis * (0.082 * (1 - cos(a)) * 0.6)
        )

    brush.tube("Key bow", fork, lambda t: 0.019 - 0.006 * t, iron)
    bulb(fork(1), X * 0.017, Y * 0.017, Z * 0.017, brass)
for d in (-0.266, -0.254, 0.123, 0.135, 0.166):
    ring(grip + keyAxis * d, X * 0.017, Y * 0.017, 0.004, brass)
bulb(top - Y * 0.015, X * 0.012, Y * 0.005, Z * 0.012, brass)

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for name, a, b in [
    ("Arm.1", shoulder, joint),
    ("Forearm.1", joint, wrist),
    ("Hand.1", wrist, grip),
    ("Implement", grip, top),
    ("Head", pivot - Z * 0.089, pivot + Z * 0.097),
]:
    bones[name].head = a
    bones[name].tail = b
bpy.ops.object.mode_set(mode="OBJECT")
# The hip hand, brace and apron remain together as Bess turns.
body.vertex_groups.clear()
groups = {
    n: body.vertex_groups.new(name=n) for n in ("Spine", "Root", "Foot.-1", "Foot.1")
}
for v in body.data.vertices:
    x, y, z = v.co
    if z < 0.208:
        n = "Foot.1" if x > 0 else "Foot.-1"
        if x < 0:
            v.co.z -= 0.02040949
        groups[n].add([v.index], 1, "REPLACE")
    else:
        w = min(1, max(0, (z - 0.7) / 0.34))
        groups["Root"].add([v.index], 1 - w, "REPLACE")
        groups["Spine"].add([v.index], w, "REPLACE")
# A single leather boot replaces the double toe on the trailing foot.
brush.bone = "Foot.1"
bootAnchor = V((0.163, 0.036, 0))
side = V((0.747, 0.665, 0))
toward = V((0.665, -0.747, 0))


def boot(t, v):
    z = 0.311 * v
    a = t * 2 * pi
    depth = shape(
        z, [(0, 0.133), (0.045, 0.134), (0.081, 0.11), (0.129, 0.064), (0.31, 0.076)]
    )
    width = shape(z, [(0, 0.068), (0.05, 0.073), (0.125, 0.059), (0.31, 0.081)])
    return (
        bootAnchor
        + Z * z
        + side * width * cos(a)
        + toward * (depth * sin(a) + depth - 0.069)
    )


shoe = brush.grid("Leather boot", boot, 46, 36, concept)
uv(
    shoe,
    lambda i: (0.66 + 0.047 * sin(i % 47 * pi / 23), 0.043 + 0.117 * (i // 47) / 36),
)
ring(
    bootAnchor + toward * 0.064 + Z * 0.015,
    side * 0.064,
    toward * 0.131,
    0.012,
    leather,
)
for j in range(4):
    ring(
        bootAnchor + Z * (0.114 + j * 0.035),
        side * 0.065,
        toward * 0.075,
        0.006,
        leather,
    )
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    idle = sin(p) if name == "Idle" else 0
    wind = beat("Attack", 0.02, 0.26, 0.31, 0.514)
    push = beat("Attack", 0.32, 0.52, 0.59, 0.856)
    tip = beat("Attack", 0.53, 0.674, 0.69, 1)
    hurt = beat("Hit", 0, 0.2, 0.29, 0.882)
    rally = beat("Victory", 0.03, 0.44)
    lower = beat("Yield", 0.085, 0.88)
    swing = 0.15 * sin(p) if walk else 0
    shift = X * (0.02 * sin(p) * walk) + Z * (
        0.006 * idle
        + 0.016 * sin(p) ** 2 * walk
        - 0.036 * push
        - 0.053 * lower
        - 0.02 * hurt
    )
    key("Root", Q(), shift)
    key(
        "Spine",
        Q(X, -0.052 * wind + 0.135 * push - 0.108 * hurt + 0.156 * lower)
        @ Q(Z, 0.22 * wind - 0.36 * push + 0.11 * rally - 0.06 * idle),
    )
    key(
        "Head",
        Q(
            X,
            -0.09 * wind
            + 0.064 * push
            - 0.133 * hurt
            + 0.285 * lower
            - 0.119 * rally
            + 0.046 * idle,
        )
        @ Q(
            Z,
            0.14 * idle
            - 0.18 * wind
            + 0.24 * push
            - 0.33 * hurt
            + 0.13 * rally
            + 0.45 * swing,
        ),
    )
    key(
        "Arm.1",
        Q(
            X,
            0.49 * wind
            - 1.11 * push
            - 0.11 * tip
            - 0.51 * rally
            + 0.28 * lower
            - 0.29 * hurt
            + swing,
        )
        @ Q(Y, -0.31 * wind - 0.19 * rally - 0.26 * hurt),
    )
    key(
        "Forearm.1",
        Q(
            X,
            -0.72 * wind
            + 0.89 * push
            + 0.26 * lower
            - 0.16 * rally
            + 0.18 * hurt
            - 0.066 * idle,
        ),
    )
    key(
        "Hand.1",
        Q(
            X,
            0.19 * wind
            - 0.63 * push
            + 0.27 * tip
            + 0.32 * lower
            - 0.09 * rally
            - 0.19 * hurt,
        )
        @ Q(Y, 0.31 * wind - 0.42 * push + 0.17 * idle),
    )
    for side in (-1, 1):
        step = max(0, side * sin(p)) if walk else 0
        key(
            "Foot." + str(side),
            Q(),
            Y * (side * 0.089 * cos(p) * walk) + Z * (0.057 * step**2) - shift,
        )


bake(rig, (80, 26, 42, 15, 46, 36), pose)
