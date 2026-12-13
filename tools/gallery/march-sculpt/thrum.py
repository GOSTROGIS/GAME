"""Mila Thrum. Restore the separate Afterward model with its working bobbin."""

import bpy, bmesh, sys
from math import cos, sin, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z
from portrait import portrait, material, finish
from measured import paint, fit_face, uv

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["Mila Thrum"]
rig = body.find_armature()
assert len(body.data.vertices) == 28544
rig.data.bones["Thread keeper"].name = "Head"
sc = 0.535


def unit(p):
    return V(p) * sc


# Restore the character to the common scale. Replace the flat skull, rigid warp
# and old wrist loops. Keep the sculpted double trunk, hands and wound drum.
m = bmesh.new()
m.from_mesh(body.data)
skin = m.verts.layers.deform.active
remove = []
for v in m.verts:
    group = body.vertex_groups[max(v[skin].keys(), key=v[skin].get)].name
    if group == "Head" or (
        group.startswith(("Split torso", "Loom wrist"))
        and any(f.material_index == 2 for f in v.link_faces)
    ):
        remove.append(v)
    else:
        v.co *= sc
bmesh.ops.delete(m, geom=remove, context="VERTS")
m.to_mesh(body.data)
m.free()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for j in bones:
    j.head *= sc
    j.tail *= sc


def joint(name, c, parent):
    j = bones.get(name) or bones.new(name)
    j.head = c
    j.tail = c + 0.037 * Z
    j.parent = bones[parent]


pivot = unit((0.14, -0.091, 3.557))
joint("Head", pivot, "Raised thread-throat")
joint("Central spindle", unit((0.038, 0, 2.51)), "Body")
joint("Crossed shears", unit((-0.20, -0.337, 1.826)), "Body")
hands = {}
for s in (-1, 1):
    k = str(s)
    hand = hands[s] = unit(
        (1.461 if s == 1 else -1.299, -0.211, 2.79 if s == 1 else 2.844)
    )
    joint("Silk" + k, hand, "Loom wrist" + k + ".distal")
    joint("Tassel" + k, hand - Z * 0.301, "Silk" + k)
    joint("Train" + k, unit((s * 0.302, 0, 1.52)), "Body")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
front = paint("Stair mill", folder / "march-concepts/mila_thrum.webp")
rear = paint("Loom in reverse", folder / "march-back-paintings/mila_thrum-rear.webp")
deep = material("Damp walnut", (0.036, 0.018, 0.015))
shine = material("Copper curl", (0.133, 0.064, 0.032))
silver = material("Worn silver", (0.343, 0.252, 0.178))
flax = material("Flax", (0.296, 0.213, 0.15))
earth = material("Spun umber", (0.098, 0.057, 0.033))
thread = material("Fine grey silk", (0.269, 0.235, 0.204))
brass = material("Spindle brass", (0.286, 0.139, 0.05))
for metal in [silver, brass]:
    metal.metallic = 0.58
    metal.roughness = 0.39


def cord(name, fn, r, mat, n=24):
    b.tube(name, fn, lambda t: r, mat, n)


def skinline(name, fn, r, mat, a, c, n=20):
    # A circular cross section follows the arc. Blend the endpoints into
    # separate bones so the silk stretches between the cheek and the elbow.
    b.bone = a

    def point(t, u):
        tangent = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        side = Y.cross(tangent).normalized()
        return fn(t) + (side * sin(tau * u) + tangent.cross(side) * cos(tau * u)) * r

    line = b.grid(name, point, n, 5, mat)
    end = line.vertex_groups.new(name=c)
    for v in line.data.vertices:
        f = (v.index % (n + 1)) / n
        line.vertex_groups[a].add([v.index], 1 - f, "REPLACE")
        end.add([v.index], f, "REPLACE")
    return line


b.bone = "Head"
local, right, fw, up, points, skin = fit_face(
    folder, "mila_thrum", rig, b, front, pivot, 0.15, 0.166, 2.015, False, 0.51, 0.0046
)


def skull(t, v):
    a = t * tau
    l = (2.71 - 1.28 * cos(a)) * (1 - v)
    return local(
        0.093 * sin(a) * sin(l), 0.098 * cos(a) * sin(l) - 0.017, 0.116 * cos(l) - 0.005
    )


cap = b.grid("Knotted crown", skull, 46, 18, rear)
uv(
    cap,
    lambda i: (0.493 + 0.05 * sin(tau * (i % 47) / 46), 0.862 + 0.08 * (i // 47) / 18),
)
for s in (-1, 1):
    # Layer the forehead curls across the texture return into the hairline.
    for i in range(13):

        def sweep(t):
            angle = s * (0.018 * i + 1.143 * t)
            return local(
                0.104 * sin(angle),
                0.099 * cos(angle) - 0.012,
                0.071 + 0.002 * i + 0.009 * sin(5 * t + i * 0.18) - 0.04 * t * t,
            )

        b.tube(
            "Widow curl",
            sweep,
            lambda t: 0.0039 - 0.002 * t,
            shine if i % 4 == 0 else deep,
            22,
        )
    for i in range(44):

        def ringlet(t):
            a = s * (0.37 + 0.066 * i + 0.46 * t + 0.181 * sin(16 * t + i * 0.881) * t)
            r = 0.013 + 0.098 * sin(t * 2.31) + 0.008 * sin(t * 32 + i)
            return local(
                r * sin(a),
                r * cos(a) - 0.021,
                0.109 - 0.215 * t * t + 0.011 * sin(i * 7 + t * 22),
            )

        b.tube(
            "Ringlet",
            ringlet,
            lambda t: (0.003 if i % 4 else 0.007) * (1 - t**4),
            deep if i % 3 else shine,
            28,
        )
    for j in range(10):

        def wisp(t):
            a = s * (0.998 + j * 0.162 + 0.209 * sin(11 * t + j))
            r = 0.085 + 0.079 * t + 0.014 * sin(t * 20 + j)
            return local(
                r * sin(a),
                r * cos(a) - 0.014,
                0.061 - 0.183 * t + 0.027 * sin(14 * t + j),
            )

        b.tube(
            "Flyaway",
            wisp,
            lambda t: 0.0019 * (1 - 0.85 * t),
            shine if j % 3 else deep,
            26,
        )
for i in range(30):
    a = tau * i / 30

    def bun(t):
        r = 0.082 - 0.076 * t
        return local(
            r * sin(a + 2 * t),
            -0.086 - 0.068 * sin(pi * 0.59 * t),
            r * cos(a + 2 * t) - 0.016,
        )

    cord("Wound plait", bun, 0.006 if i % 3 else 0.004, deep if i % 3 else shine)
# Guide bands bridge the two narrow channels above and below the spool.
b.bone = "Body"
for i in range(2):

    def wrap(u, v):
        a = u * tau
        r = 0.197 + 0.007 * cos(a * 16 + 5 * v) - 0.011 * sin(v * pi)
        return V(
            (
                r * sin(a),
                -0.823 * r * cos(a),
                1.034 + 0.109 * v + (-1) ** i * 0.111 * sin(a) + 0.005 * sin(18 * a),
            )
        )

    panel = b.grid("Cross wrap", wrap, 78, 10, front)
    uv(
        panel,
        lambda n: (
            0.51 + 0.054 * sin(tau * (n % 79) / 78),
            0.518 + 0.027 * (n // 79) / 10 + 0.052 * sin(tau * (n % 79) / 78),
        ),
    )
    for j in (0, 1):
        cord("Fold", lambda u: wrap(u, j), 0.003, earth, 66)
b.bone = "Crossed shears"
for s in (-1, 1):
    c = unit((-0.20, -0.337, 1.826))
    cord(
        "Eye",
        lambda t: c + X * (s * 0.025 + 0.021 * cos(tau * t)) + Z * 0.028 * sin(tau * t),
        0.004,
        silver,
    )
    b.tube(
        "Blade",
        lambda t: c
        + X * (s * (0.025 - 0.044 * t))
        - Z * (0.022 + 0.151 * t)
        - Y * 0.007 * sin(pi * t),
        lambda t: 0.005 * (1 - t**3),
        silver,
        14,
    )
# Moving brass collars, thread guides and diagonal winding make rotation readable.
b.bone = "Central spindle"
hub = unit((0.038, 0, 2.51))
for sign in (-1, 1):
    for j in range(2):
        cord(
            "Hub collar",
            lambda t: hub
            + X * 0.068 * sin(tau * t)
            + Y * 0.055 * cos(tau * t)
            + Z * sign * (0.105 + 0.011 * j),
            0.0041,
            brass,
            36,
        )
for j in range(3):
    cord(
        "Running end",
        lambda t: hub
        + 0.056 * X * sin(8 * t + j * 2)
        + Y * 0.047 * cos(8 * t + j * 2)
        + Z * (t - 0.5) * 0.198,
        0.0018,
        flax,
        48,
    )

cord("Axle", lambda t: hub + Z * (t - 0.5) * 0.435, 0.012, brass, 18)
# Two worn lengths of selvage drape down from the ribs on either side
# of the winding drum. Keep the central gap open as the spindle turns.
b.bone = "Body"
for s in (-1, 1):
    for j in range(2):
        drop = (0.289 if s < 0 else 0.167) - 0.059 * j

        def ribbon(t, v):
            x = 0.161 + 0.036 * j + 0.045 * (t - 0.5) + 0.024 * sin(3.6 * v + 0.18 * j)
            end = drop + 0.027 * t * s + 0.006 * sin(14 * t + j) + 0.004 * sin(27 * t)
            return V(
                (
                    s * x,
                    -0.047
                    - 0.035 * v
                    - 0.013 * sin(t * 9 + v * 3 + j)
                    - 0.007 * sin(t * 18 + j),
                    1.47 - 0.029 * j - end * v,
                )
            )

        selvage = b.grid("Torn selvedge", ribbon, 22, 24, rear)
        uv(
            selvage,
            lambda n: (
                0.494 + s * (0.093 - 0.031 * (n % 23) / 22),
                0.55 - 0.163 * (n // 23) / 24,
            ),
        )
        for side in (0, 1):
            cord("Rolled hem", lambda v: ribbon(side, v), 0.0018, earth, 20)
        for end in range(16):
            t = end / 15
            tip = ribbon(t, 1)
            cord(
                "Loose end",
                lambda u: tip
                + V(
                    (
                        0.005 * sin(5 * u) * sin(end),
                        -0.004 * u,
                        -u * (0.014 + 0.011 * cos(18 * t + j)),
                    )
                ),
                0.00068,
                thread if end % 4 == 0 else earth,
                6,
            )
        for i in range(6):
            cord(
                "Running stitch",
                lambda u: ribbon(0.06 + 0.877 * (i + u * 0.6) / 6, 0.941) - Y * 0.0015,
                0.0011,
                flax,
                4,
            )

for s in [-1, 1]:
    # A split overskirt breaks the scan's horizontal bands around the side seams.
    b.bone = "Train" + str(s)
    for j in range(3):

        def panel(t, u):
            a = s * (
                1.034
                + 0.395 * j
                + 0.591 * (t if s > 0 else 1 - t)
                + 0.153 * sin(u * 3 + j)
            )
            hem = (
                0.202
                + 0.135 * j
                + (0.089 + 0.052 * t if s > 0 else 0.018 * sin(pi * t))
                + 0.025 * cos(t * 17)
                + 0.023 * sin(t * 29)
                + 0.01 * sin(73 * t)
            )
            z = hem + (1.034 - hem) * u
            r = (
                0.362
                - 0.173 * z
                + 0.013 * sin(t * 25 + 2 * u)
                + 0.006 * cos(17 * u + 9 * t)
            )
            return V((r * sin(a), 0.031 - 0.744 * r * cos(a), z))

        surface = b.grid("Falling selvage", panel, 28, 30, rear)
        uv(
            surface,
            lambda n: (
                0.494 + s * (0.087 - 0.048 * (n % 29) / 28),
                0.21 + 0.381 * (n // 29) / 30,
            ),
        )
        # The upper edge follows the belt and the lower edge brushes the calf.
        belt = surface.vertex_groups.new(name="Body")
        for v in surface.data.vertices:
            f = max(0, min(1, (v.co.z - 0.38) / 0.48))
            surface.vertex_groups[b.bone].add([v.index], 1 - f, "REPLACE")
            belt.add([v.index], f, "REPLACE")
for k in ("-1", "1"):
    b.bone = "Loom wrist" + k + ".distal"
    hand = hands[int(k)]
    for j in range(2):

        def cuff(t):
            return hand + V(
                (
                    -int(k) * (0.035 + j * 0.016),
                    0.008 - 0.026 * cos(tau * t),
                    0.028 * sin(tau * t),
                )
            )

        cord("Wrist thread", cuff, 0.0038, brass if j else deep)
floor = {}
for s in (-1, 1):
    k = str(s)
    wrist = "Loom wrist" + k + ".distal"
    limb = "Loom sleeve" + k + ".distal"
    # Hold the soft threads at the same finger tips during rotation.
    elbow = unit((s * 0.712, -0.112, 2.475 if s == 1 else 2.70))
    hand = hands[s]
    for j in range(11):
        start = local(s * 0.063, -0.032 + j * 0.008, -0.041 - j * 0.002)
        end = elbow.lerp(hand, 0.046 + j * 0.065)

        def warp(t):
            return (
                start.lerp(end, t)
                - Z * (0.077 + 0.012 * j) * sin(pi * t)
                + Y * (0.037 * cos(2 * j) * sin(pi * t))
            )

        skinline(
            "Warp",
            warp,
            0.00136 if j % 3 else 0.0021,
            thread if j % 3 else flax,
            "Head",
            wrist if j >= 3 else limb,
            24,
        )
    for j in range(5):
        start = elbow + X * (s * (j - 2) * 0.015)
        end = hand + X * s * (j * 0.008 - 0.018)
        skinline(
            "Selvage",
            lambda t: start.lerp(end, t) - Z * (0.05 + j * 0.043) * sin(pi * t),
            0.0016,
            earth if j % 2 else flax,
            limb,
            wrist,
        )
    for j in range(4):

        def free(t):
            return (
                hand
                + X * (s * (0.006 * j + 0.022 * sin(t * pi + j) * t))
                + Y * 0.043 * t * sin(5 * t + j)
                - Z * (0.36 + 0.075 * j) * t
            )

        skinline(
            "Loose end",
            free,
            0.0017,
            flax if j % 2 else earth,
            "Silk" + k,
            "Tassel" + k,
        )
    b.bone = limb
    for j in range(9):

        def fringe(t):
            a = tau * j / 9
            return (
                elbow
                + V((0.053 * cos(a), 0.045 * sin(a), -0.044))
                + 0.016 * sin(9 * t + j) * X
                - Z * (0.079 + 0.073 * cos(j) ** 2) * t
            )

        b.tube(
            "Lace", fringe, lambda t: 0.004 * (1 - t * t), earth if j % 2 else flax, 12
        )
    foot = "Spindle step " + ("left" if s == -1 else "right")
    g = body.vertex_groups[foot].index
    floor[foot] = min(
        v.co.z for v in body.data.vertices if any(t.group == g for t in v.groups)
    )
    hem = body.vertex_groups.new(name="Train" + k)
    root = body.vertex_groups["Body"]
    for v in body.data.vertices:
        if (
            s * v.co.x < 0
            or v.co.z > 0.825
            or not any(t.group == root.index for t in v.groups)
        ):
            continue
        f = min(1, (0.825 - v.co.z) * 1.95) * min(1, abs(v.co.x) * 12)
        hem.add([v.index], f, "REPLACE")
        root.add([v.index], 1 - f, "REPLACE")
finish(body, rig, None)
# Merge the multi-weight silk strips too, sharing materials across the loom.
for part in list(bpy.context.scene.objects):
    if part.type == "MESH" and part.find_armature() == rig:
        part.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()


def pose(name, t, p, key, beat):
    step = sin(p) if name == "Move" else 0
    sway = sin(p) if name == "Idle" else 0
    wind = beat("Attack", 0.01, 0.274, 0.33, 0.511)
    pull = beat("Attack", 0.316, 0.523, 0.561, 0.835)
    overshoot = beat("Attack", 0.628, 0.81, 0.845, 1)
    drag = beat("Attack", 0.437, 0.609, 0.692, 0.974)
    hurt = beat("Hit", 0, 0.206, 0.245, 0.83)
    tremor = beat("Hit", 0.159, 0.361, 0.408, 0.875)
    weave = beat("Victory", 0.015, 0.28, 0.29, 0.664) - beat(
        "Victory", 0.355, 0.661, 0.676, 0.955
    )
    rise = beat("Victory", 0.49, 0.864)
    fold = beat("Yield", 0, 0.783)
    slack = beat("Yield", 0.294, 0.924)
    sink = V(
        (
            0.023 * step,
            0.047 * wind - 0.079 * pull,
            0.009 * sway - 0.024 * step**2 - 0.039 * pull - 0.022 * hurt - 0.081 * fold,
        )
    )
    key("Body", Q(), sink - Z * min(floor.values()))
    swing = (
        0.15 * sway
        + 0.22 * step
        + 0.41 * wind
        - 0.23 * pull
        + 0.31 * hurt
        + 0.38 * weave
        - 0.28 * fold
    )
    key(
        "Central spindle",
        Q(
            Z,
            0.85 * sway
            + 1.23 * step
            + 2.67 * wind
            - 2.94 * pull
            + 0.63 * overshoot
            + 1.31 * hurt
            - 1.7 * weave
            + 2.15 * rise
            - 0.94 * fold,
        ),
    )
    key(
        "Raised thread-throat",
        Q(X, 0.066 * sway - 0.182 * wind + 0.41 * pull - 0.226 * hurt + 0.52 * fold)
        @ Q(Z, swing),
    )
    key(
        "Head",
        Q(
            Y,
            0.103 * sway
            + 0.16 * step
            - 0.27 * wind
            + 0.27 * hurt
            + 0.32 * weave
            + 0.24 * slack,
        )
        @ Q(X, 0.19 * pull + 0.12 * overshoot - 0.26 * rise + 0.25 * slack)
        @ Q(Z, 0.242 * wind - 0.14 * pull - 0.12 * tremor),
    )
    key(
        "Crossed shears",
        Q(X, 0.22 * step - 0.31 * pull + 0.18 * drag + 0.12 * hurt)
        @ Q(Y, 0.1 * sway + 0.08 * weave),
    )
    for s in [-1, 1]:
        k = str(s)
        foot = "Spindle step " + ("left" if s == -1 else "right")
        key(
            foot,
            Q(),
            -sink
            + Z * (min(floor.values()) - floor[foot])
            + Y * s * 0.116 * step
            + (Z * 0.069 * max(0, s * cos(p)) ** 2 if name == "Move" else V()),
        )
        key(
            "Train" + k,
            Q(X, -0.21 * s * step + 0.09 * pull - 0.051 * drag - 0.045 * wind)
            @ Q(Y, -s * (0.034 * hurt + 0.019 * weave + 0.012 * sway)),
        )
        key(
            "Split torso" + k + ".proximal",
            Q(Y, s * (0.018 * sway + 0.043 * wind - 0.046 * pull + 0.041 * hurt))
            @ Q(X, 0.013 * step + 0.046 * fold),
        )
        key(
            "Split torso" + k + ".distal",
            Q(Y, -s * (0.019 * sway + 0.045 * wind - 0.049 * pull + 0.04 * hurt)),
        )
        lift = (
            0.207 * sway
            + 0.176 * step
            + 0.45 * s * wind
            - 0.103 * pull
            + 0.176 * overshoot
            + 0.24 * s * hurt
            + 0.44 * weave
            + 0.65 * s * rise
            - 0.88 * s * fold
        )
        reach = (
            0.32 * wind
            - 1.108 * pull
            + 0.152 * overshoot
            + 0.234 * hurt
            + 0.22 * s * step
            + 0.211 * weave
            - 0.439 * fold
        )
        shoulder = Q(Z, s * reach) @ Q(Y, -lift)
        key("Loom sleeve" + k + ".proximal", shoulder)
        key(
            "Loom sleeve" + k + ".distal",
            Q(X, 0.143 * sway - 0.106 * pull - 0.23 * fold),
        )
        key(
            "Loom wrist" + k + ".proximal",
            Q(
                Z,
                -s
                * (
                    0.216 * wind
                    + 0.489 * pull
                    - 0.116 * drag
                    + 0.36 * tremor
                    + 0.31 * weave
                ),
            )
            @ Q(Y, s * (0.13 * step + 0.28 * pull - 0.31 * rise + 0.29 * slack)),
        )
        key(
            "Loom wrist" + k + ".distal",
            Q(Z, -s * (0.23 * drag - 0.21 * overshoot + 0.16 * tremor)),
        )
        key(
            "Silk" + k,
            shoulder.inverted()
            @ Q(
                X,
                0.21 * step
                + 0.084 * sway
                - 0.28 * pull
                + 0.274 * drag
                + 0.134 * tremor,
            )
            @ Q(Y, -s * 0.33 * fold),
        )
        key(
            "Tassel" + k,
            Q(X, 0.22 * step - 0.114 * sway - 0.29 * drag - 0.21 * tremor)
            @ Q(Y, s * (0.21 * wind + 0.27 * overshoot + 0.23 * weave)),
        )


bake(rig, (90, 30, 60, 17, 64, 46), pose)
