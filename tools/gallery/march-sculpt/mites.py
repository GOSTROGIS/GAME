"""Refit the painted carapace and articulate a colony of Bread Mites in Blender."""

import bpy, sys, random
from pathlib import Path
from mathutils import Vector as V, Quaternion
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

o = bpy.data.objects["geometry_0"]
assert len(o.data.vertices) == 20919
rig = o.find_armature()
rng = random.Random(98)
# Floor positions, heading and adult fraction. Leave a path for the queen.
brood = [
    (-0.83, -0.44, -0.26, 0.28),
    (-0.63, -0.758, 0.3, 0.17),
    (-0.21, -0.927, 0.79, 0.21),
    (0.15, -0.796, 0.41, 0.12),
    (0.61, -0.924, 0.72, 0.25),
    (0.982, -0.412, 1.7, 0.15),
    (0.976, 0.308, -1.66, 0.24),
    (0.29, 0.84, -0.55, 0.22),
    (-0.29, 0.825, -0.32, 0.18),
    (-0.83, 0.533, -0.58, 0.25),
    (-1, 0.055, 0, 0.18),
]
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
joints = {}
for s in [-1, 1]:
    for i, (x, reach, y) in enumerate(
        [(0.23, 0.312, 0.546), (-0.028, 0.02, 0.672), (-0.306, -0.245, 0.555)]
    ):
        name = f"Leg.{i}.{s}"
        a = V((x, 0.154 * s, 0.318))
        k = V((x + reach * 0.62, y * 0.71 * s, 0.429 - i * 0.018))
        h = V((x + reach, y * s, 0.041))
        joints[name] = (a, k, h)
        bones[name].head = a
        bones[name].tail = k
        bones[name + ".Tarsus"].head = k
        bones[name + ".Tarsus"].tail = h
    b = bones[f"Palp.{s}"]
    b.parent = bones["Head"]
    b.head = (0.395, 0.082 * s, 0.298)
    b.tail = (0.585, 0.137 * s, 0.147)
for i, (x, y, angle, scale) in enumerate(brood):
    b = bones.new(f"Nymph_{i}")
    b.head = (x, y, 0.24 * scale)
    b.tail = (x + scale * 0.4 * cos(angle), y + scale * 0.4 * sin(angle), 0.24 * scale)
    # Front and rear ipsilateral feet move with the opposing middle foot.
    # Group each tripod at the juvenile pivot, inheriting the full body turn.
    for j in (0, 1):
        ankle = bones.new(f"Tripod_{i}.{j}")
        ankle.head = b.head
        ankle.tail = b.tail
        ankle.parent = b
bpy.ops.object.mode_set(mode="OBJECT")
for g in o.vertex_groups:
    g.remove(list(range(len(o.data.vertices))))
for v in o.data.vertices:
    x, y, z = v.co
    r = (((x + 0.146) / 0.466) ** 2 + (y / 0.411) ** 2) ** 0.5
    # Fold the baked limbs and horns into the scalloped underside.
    if r > 1:
        v.co.x = -0.146 + (x + 0.146) / r
        v.co.y = y / r
    v.co.z = 0.377 + max(-0.058, z - 0.36) * (
        1 if r < 1 else max(0.03, 1 - (r - 1) * 6)
    )
    # Roll the side wall over the belly. Slightly vary the outer lip
    # so the shell breaks into chipped scales along the lower edge.
    rim = min(1, r**4)
    v.co.y *= 1 - rim * (0.42 * max(0, v.co.z - 0.389) + 0.026 * sin(x * 41 + z * 8))
    v.co.z += 0.016 * rim * sin(x * 37 + 3 * y)
    group = (
        "Root"
        if z < 0.43
        else ("Dorsal detail" if abs(y) < 0.033 else f"Elytron.{1 if y>0 else -1}")
    )
    o.vertex_groups[group].add([v.index], 1, "REPLACE")
# Reproject the reverse using the intact flour crust on the near side.
# Sample a smooth, irregular patch from the atlas for the damaged faces.
from math import atan2

uv = o.data.uv_layers.active.data
for poly in o.data.polygons:
    x, y, z = poly.center
    if y < 0.045 or z < 0.34 or z > 0.705:
        continue
    for li in poly.loop_indices:
        v = o.data.vertices[o.data.loops[li].vertex_index].co
        u = atan2(v.y, v.x + 0.146) / pi
        uv[li].uv = (
            0.121 + 0.46 * u + 0.005 * sin(37 * v.z),
            0.061 + 0.158 * (v.z - 0.329) / 0.39 + 0.008 * sin(33 * u),
        )
brush = portrait(rig)
chitin = material("Chestnut chitin", (0.08, 0.028, 0.009))
crust = material("Baked ochre", (0.376, 0.164, 0.052))
gold = material("Inner crust", (0.61, 0.375, 0.145))
ink = material("Glazed eyes", (0.009, 0.004, 0.003))
flour = material("White flour", (0.806, 0.677, 0.523))
dark = material("Underwing", (0.042, 0.018, 0.008))


def bead(c, r, mat, n=12):
    def point(u, v):
        a = 2 * pi * u
        b = pi * (v - 0.5)
        return V(c) + V((r[0] * cos(a) * cos(b), r[1] * sin(a) * cos(b), r[2] * sin(b)))

    brush.grid("Cuticle", point, n, n // 2, mat)


def bar(a, b, r, mat, n=8):
    brush.tube("Spur", lambda t: a.lerp(b, t), lambda t: r * (1 - 0.956 * t), mat, n)


brush.bone = "Root"
bead((-0.136, 0, 0.34), (0.431, 0.35, 0.16), dark, 26)
for i in range(6):
    bead(
        (-0.415 + 0.106 * i, 0, 0.286),
        (0.084, 0.354 - 0.012 * (3 - i) ** 2, 0.118),
        chitin,
        18,
    )
for i in range(136):
    angle = rng.random() * pi * 2
    x, y = -0.146 + 0.453 * cos(angle), 0.407 * sin(angle)
    p = V((x, y, 0.374 + 0.016 * sin(x * 37 + 3 * y)))
    bar(
        p,
        p + V((0.013 * cos(angle), 0.022 * sin(angle), -rng.uniform(0.025, 0.091))),
        0.009,
        rng.choice([dark, crust, chitin]),
        4,
    )
for name, (a, k, h) in joints.items():
    s = 1 if k.y > 0 else -1
    brush.bone = name
    brush.tube(
        "Thigh",
        lambda t: a.lerp(k, t),
        lambda t: 0.031 + 0.028 * sin(pi * t),
        chitin,
        16,
    )
    bead(k, (0.049, 0.049, 0.047), dark)
    for j in range(16):
        p = a.lerp(k, rng.uniform(0.27, 1))
        bar(
            p,
            p
            + V(
                (
                    rng.uniform(-0.054, 0.054),
                    s * rng.uniform(0.044, 0.104),
                    rng.uniform(0.019, 0.072),
                )
            ),
            0.008,
            rng.choice([chitin, crust, dark]),
            4,
        )
    brush.bone = name + ".Tarsus"

    def shin(t):
        return k.lerp(h, t) + V((0, s * 0.037 * sin(pi * t), 0))

    brush.tube(
        "Shin",
        shin,
        lambda t: 0.036 * (1 - 0.58 * t) + 0.007 * sin(5 * pi * t) ** 2,
        chitin,
        22,
    )
    for i in range(7):
        p = shin(0.087 + i * 0.118)
        bar(p, p + V((0.041 * (-1) ** i, s * 0.057, 0.014)), 0.012, crust)
        bead(p + V((0, s * 0.025, 0.013)), (0.011, 0.013, 0.007), flour, 8)
    for i in [-1, 1]:
        bar(h, h + V((0.048 * i, s * 0.044, -0.04)), 0.015, dark)
brush.bone = "Head"
bead((0.326, 0, 0.363), (0.212, 0.231, 0.179), chitin, 32)
for s in [-1, 1]:
    bead((0.461, 0.145 * s, 0.387), (0.056, 0.053, 0.078), dark, 16)
    bead((0.477, 0.158 * s, 0.396), (0.051, 0.048, 0.067), ink, 16)
    bead((0.504, 0.186 * s, 0.43), (0.011, 0.009, 0.012), flour)

    for j in range(27):
        p = V((rng.uniform(0.42, 0.487), s * rng.uniform(0.067, 0.127), 0.355))
        bar(
            p,
            p
            + V(
                (
                    rng.uniform(0.045, 0.126),
                    s * rng.uniform(-0.048, 0.036),
                    rng.uniform(-0.164, -0.046),
                )
            ),
            0.008,
            rng.choice([dark, chitin, crust]),
            5,
        )

    def tusk(t):
        return V(
            (
                0.357 + 0.382 * t - 0.275 * t * t,
                0.121 * s + s * 0.133 * sin(pi * 1.04 * t),
                0.45 + 0.402 * t,
            )
        )

    brush.tube(
        "Serrated horn",
        tusk,
        lambda t: 0.081 * (1 - t) ** 0.81 * (1 + 0.16 * sin(34 * t)),
        crust,
        28,
    )
    for j in range(6):
        p = tusk(0.175 + 0.134 * j)
        bar(
            p,
            p + V((0.017, -s * (0.123 - 0.015 * j), 0.071 - 0.006 * j)),
            0.033 - 0.003 * j,
            gold,
        )
        bead(p + V((0.053 - 0.007 * j, s * 0.028, 0.024)), (0.016, 0.011, 0.021), dark)
    for j in range(32):
        t = rng.uniform(0.065, 0.92)
        p = tusk(t)
        a = rng.uniform(0, pi * 2)
        bead(
            p + V((cos(a), sin(a), 0)) * 0.078 * (1 - t) ** 0.81,
            (0.009, 0.009, 0.007),
            flour,
            6,
        )
    brush.bone = f"Palp.{s}"
    brush.tube(
        "Palp",
        lambda t: V(
            (0.414 + 0.19 * t, 0.073 * s + s * 0.072 * sin(t * pi), 0.313 - 0.159 * t)
        ),
        lambda t: 0.042 * (1 - t**2),
        dark,
        18,
    )
    for j in range(5):
        p = V((0.459, 0.054 * s + j * 0.01 * s, 0.265))
        bar(p, p + V((0.108, 0.053 * s, 0.012 * j - 0.147)), 0.009, chitin)
    brush.bone = "Head"
for i in range(108):
    a = rng.uniform(-pi, pi)
    b = rng.uniform(0.13, 1.24)
    p = V(
        (
            0.326 + 0.211 * cos(a) * cos(b),
            0.228 * sin(a) * cos(b),
            0.363 + 0.177 * sin(b),
        )
    )
    r = rng.uniform(0.004, 0.016)
    bead(p, (r, r, r * 0.68), flour, 6)
# Keep the painted shell on the smaller animals with a reduced mesh.
shell = o.copy()
shell.data = o.data.copy()
bpy.context.collection.objects.link(shell)
shell.modifiers.clear()
bpy.context.view_layer.objects.active = shell
dec = shell.modifiers.new("Brood shell", "DECIMATE")
dec.ratio = 0.053
bpy.ops.object.modifier_apply(modifier=dec.name)
shell.vertex_groups.clear()
for i, (x, y, angle, scale) in enumerate(brood):
    brush.bone = f"Nymph_{i}"
    q = Quaternion((0, 0, 1), angle)

    def place(v):
        return V((x, y, 0)) + q @ V(v) * scale

    child = shell.copy()
    child.data = shell.data.copy()
    bpy.context.collection.objects.link(child)
    for v in child.data.vertices:
        v.co = place(v.co)
    child.vertex_groups.new(name=brush.bone).add(
        list(range(len(child.data.vertices))), 1, "REPLACE"
    )
    child.modifiers.new("Brood", "ARMATURE").object = rig
    bead(place((0.308, 0, 0.335)), (0.192 * scale,) * 3, chitin)
    for s in [-1, 1]:
        bead(place((0.425, s * 0.123, 0.37)), (0.066 * scale,) * 3, ink, 8)
        bar(
            place((0.32, s * 0.1, 0.421)),
            place((0.573, 0.233 * s, 0.66)),
            0.059 * scale,
            crust,
        )
    for leg, (a, k, h) in joints.items():
        _, pair, side = leg.split(".")
        brush.bone = f"Nymph_{i}"
        a, k, h = map(place, (a, k, h))
        brush.tube(
            "Juvenile leg", lambda t: a.lerp(k, t), lambda t: scale * 0.053, chitin, 3
        )
        brush.bone = f"Tripod_{i}.{(int(pair)+(int(side)>0))%2}"
        h.z = 0.021 * scale
        brush.tube(
            "Tarsus",
            lambda t: k.lerp(h, t),
            lambda t: scale * (0.054 - 0.037 * t),
            dark,
            5,
        )
        # Terminal pad below each spur. Its lowest pole is the planted point.
        bead(h, (0.028 * scale, 0.024 * scale, 0.021 * scale), dark, 6)
bpy.data.objects.remove(shell, do_unlink=True)
finish(o, rig, None)
# Blend the shin from the unshifted femur into the lifting foot.
for v in o.data.vertices:
    if not v.groups:
        continue
    group = o.vertex_groups[v.groups[0].group]
    if not group.name.startswith("Tripod_"):
        continue
    i = int(group.name.split("_")[1].split(".")[0])
    z = v.co.z / brood[i][3]
    w = max(0, min(1, (z - 0.048) / 0.32))
    if w:
        group.add([v.index], 1 - w, "REPLACE")
        o.vertex_groups[f"Nymph_{i}"].add([v.index], w, "REPLACE")


# Stagger the ring so the brood leads the lunge and scatters on a hit.
scene = bpy.context.scene
scene.render.fps = 24
rig.animation_data_create()


def key(name, shift=(0, 0, 0), pitch=0, yaw=0, roll=0):
    b = rig.pose.bones[name]
    basis = b.bone.matrix_local.to_quaternion()
    b.rotation_mode = "QUATERNION"
    b.location = basis.inverted() @ V(shift)
    delta = (
        Quaternion((0, 0, 1), yaw)
        @ Quaternion((0, 1, 0), pitch)
        @ Quaternion((1, 0, 0), roll)
    )
    b.rotation_quaternion = basis.inverted() @ delta @ basis
    for attr in ["location", "rotation_quaternion"]:
        b.keyframe_insert(attr, frame=f)


# Fit the adult to the floor using the last few millimetres of each claw
# rather than the centre of its ankle. The parent yaw has no effect on Z.
tips = {limb: [] for limb in joints}
for v in o.data.vertices:
    if v.co.z > 0.13 or not v.groups:
        continue
    group = o.vertex_groups[v.groups[0].group].name
    if group.endswith(".Tarsus"):
        limb = group.removesuffix(".Tarsus")
        tips[limb].append(v.co - joints[limb][1])
assert all(tips.values())


def plant(limb, side, upper, pitch, shift):
    a, knee, _ = joints[limb]
    up = Quaternion((1, 0, 0), upper)
    base = a.z + (up @ (knee - a)).z + shift
    target = min(pt.z for pt in tips[limb]) + knee.z
    # Bend away from the body, staying on the outward-facing solution.
    lo, hi = -0.19, 1.26
    for _ in range(19):
        q = (lo + hi) / 2
        turn = up @ Quaternion((0, 1, 0), pitch) @ Quaternion((1, 0, 0), side * q)
        if base + min((turn @ pt).z for pt in tips[limb]) < target:
            lo = q
        else:
            hi = q
    return side * hi


def ramp(a, b):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


for name, length in [
    ("Idle", 72),
    ("Move", 18),
    ("Attack", 30),
    ("Hit", 14),
    ("Victory", 36),
    ("Yield", 30),
]:
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data.action = action
    for f in range(length + 1):
        t = f / length
        p = t * 2 * pi
        move = name == "Move"
        wind = ramp(0, 0.35) - ramp(0.36, 0.53) if name == "Attack" else 0
        bite = ramp(0.33, 0.53) - ramp(0.62, 0.96) if name == "Attack" else 0
        hit = ramp(0, 0.18) - ramp(0.2, 0.9) if name == "Hit" else 0
        win = ramp(0.06, 0.46) if name == "Victory" else 0
        fall = ramp(0.06, 0.85) if name == "Yield" else 0
        rest = 1 - fall
        key(
            "Root",
            (
                0.169 * bite - 0.045 * wind - 0.076 * hit,
                0,
                -0.142 * fall + 0.013 * sin(2 * p) ** 2 * move,
            ),
        )
        key(
            "Head",
            pitch=0.041 * sin(p) * rest
            + 0.48 * bite
            - 0.26 * wind
            - 0.28 * hit
            - 0.184 * win
            + 0.148 * fall,
            yaw=0.067 * sin(p * 2) * rest + 0.252 * hit,
        )
        for s in [-1, 1]:
            key(
                f"Palp.{s}",
                # Fold the feeding brushes up as the chin approaches the floor.
                pitch=-0.18 * bite - 0.44 * fall,
                yaw=s
                * (0.112 * sin(p * 5) * rest + 0.24 * wind - 0.31 * bite + 0.18 * win),
            )
            for i in range(3):
                # Alternate the front and rear legs against the middle on each side.
                phase = p + (pi if s * (-1) ** i < 0 else 0)
                lift = max(0, sin(phase)) * move
                free = (wind * 0.51 + win * (0.7 + 0.2 * sin(2 * p))) if i == 0 else 0
                sweep = (
                    0.24 * move * cos(phase) + 0.18 * wind - 0.224 * bite + 0.14 * hit
                )
                limb = f"Leg.{i}.{s}"
                upper = s * (0.41 * lift + free - 0.21 * fall)
                pitch = 0.12 * sin(phase) * move
                roll = s * (0.56 * fall - 0.224 * lift + 0.12 * free)
                if fall or (move and lift < 0.00001):
                    roll = plant(
                        limb,
                        s,
                        upper,
                        pitch,
                        -0.142 * fall + 0.013 * sin(2 * p) ** 2 * move,
                    )
                key(limb, roll=upper, yaw=-s * sweep)
                key(limb + ".Tarsus", roll=roll, pitch=pitch)
        for i, (x, y, angle, scale) in enumerate(brood):
            wave = (i % 4) * 0.034
            phase = p * (4 + i % 3) + i
            gather = (
                ramp(wave, 0.33 + wave) - ramp(0.36 + wave, 0.55 + wave)
                if name == "Attack"
                else 0
            )
            dart = (
                ramp(0.29 + wave, 0.52 + wave) - ramp(0.58 + wave, 0.86 + wave)
                if name == "Attack"
                else 0
            )
            flee = ramp(0.04 + wave, 0.76 + wave) if name == "Yield" else 0
            radial = 0.071 * hit - 0.116 * gather - 0.109 * win + 0.25 * flee
            step = (0.014 + 0.017 * move) * sin(phase) * rest
            key(
                f"Nymph_{i}",
                (
                    radial * x + 0.265 * dart + step,
                    radial * y + 0.018 * cos(phase) * rest,
                    0.009 * abs(sin(phase)) * rest,
                ),
                yaw=0.122 * sin(phase) * rest
                + 0.37 * hit * sin(i)
                + flee * (1.4 if y > 0 else -1.4),
            )
            # Body bounce must not translate the supporting tripod. Two gaits per
            # Move loop allow several samples for each transfer of weight.
            beat = p * (2 if move else 1) + i
            for j in (0, 1):
                theta = beat + j * pi
                stride = (0.116 if move else 0.043) * scale * rest
                lift = (
                    (0.109 if move else 0.048)
                    * scale
                    * rest
                    * (max(0, sin(theta) - 0.35) / 0.65) ** 2
                )
                sweep = -stride * cos(theta)
                key(
                    f"Tripod_{i}.{j}",
                    (
                        sweep * cos(angle),
                        sweep * sin(angle),
                        lift - 0.009 * abs(sin(phase)) * rest,
                    ),
                )
rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
target = Path(sys.argv[-1])
if target.suffix == ".glb":
    target.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_animation_mode="ACTIONS",
        export_frame_range=False,
        export_force_sampling=True,
    )
