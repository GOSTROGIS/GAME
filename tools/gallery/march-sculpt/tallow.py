"""Split Tallow Flutter's wax wings and rebuild the feelers in Blender 4.3."""

import bpy, sys, random
from math import pi, sin, cos
from mathutils import Vector
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

o = bpy.data.objects["geometry_0"]
assert len(o.data.vertices) == 59046
rig = o.find_armature()
# Register the wing hinges at the shoulders. Each hindwing has its own
# child control for delayed folding and movement independent of the tips.
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for i in range(8):
    drop = bones.new("Wax." + str(i))
    drop.head = (0, 0, 0)
    drop.tail = (0, 0.025, 0)
for side in [-1, 1]:
    hinge = bones["Wing." + str(side)]
    hinge.head = Vector((0.087 + 0.031 * side, -0.018, 0.53))
    hinge.tail = Vector((0.087 + 0.31 * side, 0.105, 0.422))
    lower = bones.new("Hindwing." + str(side))
    lower.head = hinge.head + Vector((0, 0, -0.035))
    lower.tail = Vector((0.071 + 0.21 * side, 0.173, 0.244))
    lower.parent = hinge
bones["Head"].head = Vector((0.103, -0.053, 0.526))
bones["Head"].tail = Vector((0.131, -0.101, 0.594))
bpy.ops.object.mode_set(mode="OBJECT")
# Keep the textured thorax, claws and head. Draw the baked outer lobes
# inward to form the fuzzy abdominal mantle beneath the new leaves.
for v in o.data.vertices:
    x, y, z = v.co
    center = 0.352 * z - 0.088
    if z > 0.105:
        f = min(1, (z - 0.105) / 0.079)
        width = 0.048 + 0.042 * sin(5 * z) ** 2
        d = x - center
        if abs(d) > width:
            v.co.x -= f * (
                d - (1 if d > 0 else -1) * (width + 0.064 * (abs(d) - width))
            )
        if y > 0:
            v.co.y *= 1 - 0.66 * f
        for group, weight in [(g.group, g.weight) for g in v.groups]:
            if o.vertex_groups[group].name.startswith("Wing."):
                o.vertex_groups["Root"].add([v.index], weight, "ADD")
                o.vertex_groups[group].remove([v.index])
    elif z < 0.034 and x < -0.075:
        v.co.x += 0.07 * (1 - z / 0.034)
brush = portrait(rig)
membrane = bpy.data.materials.new("Mottled tallow")
membrane.use_nodes = True
tree = membrane.node_tree
img = tree.nodes.new("ShaderNodeTexImage")
img.image = bpy.data.images.load(
    str(
        Path(bpy.data.filepath).parent / "march-back-paintings/tallow_flutter-rear.webp"
    )
)
img.image.pack()
tree.links.new(img.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"])
vein = material("Amber vein", (0.32, 0.145, 0.035))
wax = material("Wax bead", (0.62, 0.341, 0.103))
horn = material("Ochre comb", (0.25, 0.11, 0.045))
black = material("Eye lacquer", (0.012, 0.006, 0.004))
black.roughness = 0.19
rng = random.Random(825)


def oval(center, r, mat):
    brush.grid(
        "Bead",
        lambda t, v: center
        + Vector(
            (
                r[0] * cos(t * 2 * pi) * sin(pi * v),
                r[1] * sin(t * 2 * pi) * sin(pi * v),
                r[2] * cos(pi * v),
            )
        ),
        12,
        8,
        mat,
    )


drops = []
for s in (-1, 1):
    for hind in [True, False]:
        brush.bone = ("Hindwing." if hind else "Wing.") + str(s)

        def leaf(u, v):
            span = 0.242 if hind else 0.342
            bow = sin(pi * u)
            x = 0.066 + s * (0.028 + u * span * (1 - 0.16 * v) + 0.009 * sin(pi * v))
            y = (
                -0.016
                + u * (0.312 if hind else 0.128)
                + 0.034 * bow
                + 0.042 * v
                + 0.016 * s * u
            )
            z = (0.51 if hind else 0.548) - (0.213 if hind else 0.094) * u + 0.04 * bow
            z -= v * (
                0.04 + (0.127 if hind else 0.115) * max(0, sin(pi * u * 0.89)) ** 0.65
            )
            z += v**6 * (0.008 * sin(44 * u) + 0.005 * sin(97 * u)) - 0.028 * u**7
            return Vector((x, y, z))

        obj = brush.grid("Scalloped leaf", leaf, 80, 18, membrane)
        mesh = obj.data
        uv = mesh.uv_layers.new()
        for loop in mesh.loops:
            j, i = divmod(loop.vertex_index, 81)
            u, v = i / 80, j / 18
            if hind:
                px = 238 + 114 * u - 31 * v * u
                py = 138 + 102 * u + v * (30 + 59 * sin(pi * u))
            else:
                px = 240 + 151 * u - 19 * v * u
                py = 66 + 83 * u * u + v * (32 + 59 * sin(pi * u))
            uv.data[loop.index].uv = ((px if s == 1 else 420 - px) / 420, 1 - py / 420)
        brush.tube(
            "Costa", lambda t: leaf(t, 0), lambda t: 0.004 * (1 - 0.7 * t), horn, 54
        )
        for i in range(1, 11):
            tip = i / 10
            brush.tube(
                "Branching vein",
                lambda t: leaf(tip * (0.52 + 0.48 * t), t),
                lambda t: 0.0014 - 0.0009 * t,
                vein,
                22,
            )
        # Follow the actual surface on both sides. A broken lacquer ring
        # preserves the original vein pattern through the middle of the spot.
        for face in [-1, 1]:

            def ring(t, v):
                a = 2 * pi * t
                r = (
                    (0.31 if hind else 0.65)
                    + (0.69 if hind else 0.35) * v
                    + 0.046 * sin(11 * a)
                    + 0.052 * cos(7 * a)
                )
                u = (0.68 if hind else 0.56) + 0.111 * r * cos(a)
                w = (0.62 if hind else 0.45) + 0.192 * r * sin(a)
                return leaf(u, w) + Vector((0, 0.0023 * face, 0))

            brush.grid("Oil ring", ring, 54, 5, black)
        for i in range(18):
            u = 0.14 + 0.84 * (i + rng.random()) / 18
            p = leaf(u, 1)
            length = rng.uniform(0.007, 0.043)
            brush.tube(
                "Drip",
                lambda t: p + Vector((0.003 * s * t, 0, -length * t)),
                lambda t: 0.0018 + 0.0024 * (1 - t) ** 4,
                wax,
                8,
            )
            tip = p + Vector((0.003 * s, 0, -length))
            oval(tip, (0.0028, 0.0028, 0.005), wax)
            if i in (7, 14):
                drops.append((brush.bone, tip))
                brush.bone = "Wax." + str(len(drops) - 1)
                oval(tip, (0.011, 0.011, 0.011), wax)
                brush.bone = drops[-1][0]
    brush.bone = "Head"

    def feeler(t):
        return Vector(
            (
                0.124 + s * (0.01 + 0.139 * t),
                -0.098 - 0.042 * t,
                0.572 + 0.083 * sin(2.45 * t),
            )
        )

    brush.tube("Antenna", feeler, lambda t: 0.0032 - 0.0027 * t, horn)
    for i in range(26):
        u = 0.08 + 0.9 * i / 26
        p = feeler(u)
        brush.tube(
            "Comb",
            lambda t: p
            + Vector((s * 0.011 * t, -0.009 * t, -0.024 * t * t * (1 - u * 0.7))),
            lambda t: 0.0013 * (1 - 0.9 * t),
            wax,
            6,
        )
# The scan includes a fused patch of ground. Replace it with a pair of
# walking legs, two rear stabilizers and curled grasping forelimbs.
import bmesh

bm = bmesh.new()
bm.from_mesh(o.data)
bmesh.ops.delete(
    bm,
    geom=[
        v
        for v in bm.verts
        if v.co.z
        < 0.134 + 0.016 * sin(119 * v.co.x + 37 * v.co.y) + 0.011 * cos(81 * v.co.y)
        or (v.co.z < 0.22 and v.co.x > 0.105)
    ],
    context="VERTS",
)
bm.to_mesh(o.data)
bm.free()
chitin = material("Smoked chitin", (0.072, 0.034, 0.019))
gold = material("Golden down", (0.28, 0.162, 0.084))
for s in [-1, 1]:
    for j in [0, 1]:
        brush.bone = f"Leg.{s}.{j}"
        hip = Vector((-0.025 + s * 0.034, 0.007, 0.206))
        knee = Vector((-0.025 + s * (0.095 - j * 0.029), -0.065 + j * 0.144, 0.128))
        ankle = Vector((-0.046 + s * (0.142 - j * 0.069), -0.049 + j * 0.16, 0.023))
        brush.tube(
            "Femur", lambda t: hip.lerp(knee, t), lambda t: 0.019 - 0.009 * t, chitin
        )
        brush.tube(
            "Shin", lambda t: knee.lerp(ankle, t), lambda t: 0.011 - 0.005 * t, chitin
        )
        oval(knee, (0.012, 0.012, 0.014), horn)
        oval(ankle, (0.009, 0.01, 0.008), chitin)
        for k in [-1, 0, 1]:
            brush.tube(
                "Claw",
                lambda t: ankle
                + Vector((0.026 * k * t, -0.048 * t, 0.009 * sin(t * pi) - 0.022 * t)),
                lambda t: 0.005 - 0.0046 * t,
                chitin,
                12,
            )
        for k in range(9):
            p = hip.lerp(knee, k / 12)
            brush.tube(
                "Barb",
                lambda t: p + Vector((s * 0.015 * t, -0.014 * t, -0.021 * t * t)),
                lambda t: 0.004 * (1 - t) + 0.0002,
                gold,
                9,
            )
    brush.bone = f"Leg.{s}.2"
    base = Vector((0.076 + s * 0.046, -0.079, 0.443))
    wrist = Vector((0.125 + s * 0.082, -0.155, 0.42))
    brush.tube(
        "Foreleg",
        lambda t: base.lerp(wrist, t) + Vector((0, 0, 0.018 * sin(pi * t))),
        lambda t: 0.009 - 0.004 * t,
        chitin,
    )
    for k in range(3):
        brush.tube(
            "Hook",
            lambda t: wrist
            + Vector(
                (
                    s * (0.014 + 0.006 * k) * sin(pi * t),
                    -0.024 * t,
                    -(0.043 + 0.008 * k) * t,
                )
            ),
            lambda t: 0.004 * (1 - t) + 0.0003,
            chitin,
        )
    brush.bone = "Head"
    oval(Vector((0.13 + s * 0.024, -0.133, 0.565)), (0.011, 0.009, 0.014), black)
brush.bone = "Root"
for i in range(39):
    a = rng.uniform(0, 2 * pi)
    p = Vector(
        (-0.034 + 0.049 * sin(a), -0.006 + 0.04 * cos(a), rng.uniform(0.171, 0.215))
    )
    length = rng.uniform(0.062, 0.115)
    brush.tube(
        "Tapered fringe",
        lambda t: p
        + Vector(
            (-0.023 * t + 0.006 * sin(a + 6 * t), 0.014 * cos(a) * t, -length * t)
        ),
        lambda t: 0.011 * (1 - t) + 0.0003,
        rng.choice([gold, chitin, horn]),
        16,
    )

# Layered dorsal scales cover the scan's stretched rear texture.
brush.bone = "Root"
for row in range(8):
    for side in [-1, 1]:
        top = 0.567 - row * 0.047

        def plume(t, v):
            z = top - 0.094 * v - 0.019 * t
            center = 0.352 * z - 0.088
            w = (0.012 + 0.092 * t) * (0.92 + 0.12 * sin(pi * v))
            return Vector(
                (
                    center + side * (w - 0.015 + v * 0.015),
                    0.078
                    - 0.055 * t * t
                    + 0.017 * v
                    + 0.015 * sin(pi * v)
                    + 0.006 * cos(t * 10)
                    + 0.003 * side,
                    z - 0.019 * v**3 * sin(t * 18 + row),
                )
            )

        scale = brush.grid("Dorsal down", plume, 20, 12, membrane)
        mesh = scale.data
        tex = mesh.uv_layers.new()
        for loop in mesh.loops:
            j, i = divmod(loop.vertex_index, 21)
            tex.data[loop.index].uv = (
                0.51 + side * (i / 20) * 0.054,
                1 - (0.134 + 0.066 * row + 0.123 * j / 12),
            )

# Seat the drops on the rims in the unanimated bind pose too.
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for i, (_, tip) in enumerate(drops):
    rig.data.edit_bones["Wax." + str(i)].translate(tip)
bpy.ops.object.mode_set(mode="OBJECT")
finish(o, rig, None)
from performance import bake, X, Y, Z, Q, V

# The falling drops use world-space bones. Store the wing-tip path until
# release, then carry that velocity into free fall and flatten on contact.
released = {}


def pose(name, t, p, key, beat):
    flutter = name == "Move"
    rest = name == "Idle"
    heat = beat("Attack", 0, 0.33, 0.54, 0.79)
    lift = beat("Attack", 0.19, 0.42, 0.76, 1)
    shake = beat("Attack", 0.34, 0.44, 0.57, 0.69)
    flinch = beat("Hit", 0, 0.22, 0.34, 1)
    fan = beat("Victory", 0.05, 0.43) - 0.29 * beat("Victory", 0.54, 0.94)
    curl = beat("Yield", 0.11, 0.85)
    wave = (
        sin(3 * p) * flutter
        + 0.28 * sin(2 * p) * rest
        + 0.34 * sin(4 * p) * fan
        + 0.6 * sin(5 * p) * shake
    )
    high = (
        0.096 * flutter
        + 0.135 * lift
        + 0.029 * fan
        + 0.034 * flinch
        + 0.009 * (1 - cos(p)) * rest
    )
    shift = (
        Z * (high + 0.035 * sin(3 * p - 0.54) * flutter)
        + Y * (-0.075 * lift + 0.055 * flinch)
        + X * (0.032 * sin(p) * flutter)
    )
    root = Q(Z, 0.13 * flinch + 0.075 * sin(p) * flutter + 0.045 * rest * sin(p))
    key("Root", root, shift)
    key(
        "Head",
        Q(
            X,
            -0.19 * heat
            + 0.13 * lift
            - 0.14 * flinch
            - 0.13 * fan
            + 0.21 * curl
            + 0.037 * sin(p),
        )
        @ Q(Z, 0.098 * rest * sin(2 * p)),
    )
    key("Tail", Q(Y, 0.11 * wave - 0.08 * heat + 0.15 * curl))
    transforms = {}
    for s in (-1, 1):
        k = str(s)
        front = "Wing." + k
        hind = "Hindwing." + k
        a = Q(Z, s * (0.55 * wave + 0.27 * heat - 0.46 * flinch + 0.81 * curl)) @ Q(
            Y, s * (-0.49 * wave - 0.54 * lift + 0.28 * heat - 0.57 * fan + 0.32 * curl)
        )
        b = Q(
            Y,
            s
            * (
                0.22 * wave
                + 0.22 * heat
                - 0.17 * lift
                + 0.22 * curl
                - 0.18 * flutter * cos(3 * p)
            ),
        ) @ Q(Z, -s * 0.15 * wave)
        key(front, a)
        key(hind, b)
        transforms[front] = (a, Q())
        transforms[hind] = (a, b)
        for j in range(3):
            key(
                "Leg." + k + "." + str(j),
                Q(
                    X,
                    (0.22 * lift + 0.17 * flutter + 0.05 * wave) * (-1 if j == 2 else 1)
                    + 0.073 * flinch,
                ),
                Z * (0.008 * curl),
            )
    for i, (parent, tip) in enumerate(drops):
        a, b = transforms[parent]
        base = rig.data.bones[parent].head_local
        pivot = rig.data.bones["Wing." + parent.split(".")[1]].head_local
        origin = rig.data.bones["Root"].head_local
        attached = (
            shift
            + origin
            + root @ (pivot + a @ (base + b @ (tip - base) - pivot) - origin)
        )
        frame = round(t * 54)
        release = 21 + (3 * i) % 10
        scale = V((0.0001,) * 3)
        point = attached
        if name == "Attack":
            if frame < release:
                released[i] = (point, None)
                size = max(0.0001, min(1, (frame - release + 10) / 10))
                scale = V((size, size, 1.6 * size))
            else:
                prev, velocity = released[i]
                if velocity is None:
                    velocity = (attached - prev) * 24
                    prev = attached
                    released[i] = (prev, velocity)
                dt = (frame - release) / 24
                z = 0.003
                duration = (
                    velocity.z + (velocity.z**2 + 19.62 * (prev.z - z)) ** 0.5
                ) / 9.81
                u = min(dt, duration)
                point = prev + velocity * u - Z * 4.905 * u * u
                if dt < duration:
                    scale = V((1, 1, min(1.6, point.z / 0.011)))
                else:
                    size = max(0.0001, min(1, (dt - duration) * 24, (51 - frame) / 6))
                    scale = V((2.65 * size, 2.08 * size, 0.21 * size))
                if frame >= 51:
                    point = attached
                    scale = V((0.0001, 0.0001, 0.00016))
        bone = "Wax." + str(i)
        key(bone, Q(), point - tip)
        control = rig.pose.bones[bone]
        control.scale = scale
        control.keyframe_insert("scale", frame=round(t * counts[name]))


counts = dict(Idle=72, Move=21, Attack=54, Hit=14, Victory=46, Yield=36)
bake(rig, tuple(counts.values()), pose)
