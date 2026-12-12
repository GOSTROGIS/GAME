"""Blender 4.3, restored hearth_draft.blend. Pass -- submissions/hearth_draft/model.glb."""

import bpy, sys, random
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

o = bpy.data.objects["geometry_0"]
rig = o.find_armature()
assert len(o.data.vertices) == 28390
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
anchor = Vector((-0.245, -0.25, 0.926))
bone = bones.new("Grate")
bone.head = anchor
bone.tail = Vector((-0.484, -0.37, 0.24))
bone.parent = bones["Root"]
bpy.ops.object.mode_set(mode="OBJECT")
brush = portrait(rig)
brush.bone = "Grate"
iron = material("Scaled iron", (0.042, 0.029, 0.025))
rust = material("Rust bloom", (0.138, 0.047, 0.018))
coal = material("Cinder", (0.016, 0.012, 0.011))
fire = material("Amber core", (0.98, 0.24, 0.016))
fire.use_nodes = True
shader = fire.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.128, 0.004, 1)
shader.inputs["Emission Strength"].default_value = 3
iron.metallic = 0.63
iron.roughness = 0.51
rng = random.Random(326)


def orb(p, r, mat):
    brush.grid(
        "Coal",
        lambda t, v: p
        + Vector(
            (
                r[0] * cos(t * 2 * pi) * sin(v * pi),
                r[1] * sin(t * 2 * pi) * sin(v * pi),
                r[2] * cos(v * pi),
            )
        ),
        10,
        6,
        mat,
    )


def link(center, x, y, r, mat):
    brush.tube(
        "Forged link",
        lambda t: center + x * cos(2 * pi * t) + y * sin(2 * pi * t),
        lambda t: r,
        mat,
        20,
    )


def beam(start, end, r, mat):
    brush.tube(
        "Forged bar",
        lambda t: start.lerp(end, t),
        lambda t: r * (1 + 0.075 * sin(19 * t)),
        mat,
        14,
    )


# Raked back from the ground, with two independently routed runs of links.
tilt = Matrix.Rotation(-0.53, 3, "X") @ Matrix.Rotation(0.26, 3, "Y")


def point(x, y, z):
    return Vector((-0.504, -0.448, 0.087)) + tilt @ Vector((x, y, z))


for x in [-0.164, 0.164]:
    beam(point(x, 0, 0), point(x, 0, 0.239), 0.018, iron)
    end = point(x, 0, 0.25)
    axis = (anchor - end).normalized()
    across = axis.cross(Vector((0, 1, 0))).normalized()
    length = (anchor - end).length
    count = round(length / 0.036)
    for j in range(count + 1):
        u = j / count
        p = end.lerp(anchor, u) + Vector((-0.021, -0.022, -0.018)) * sin(pi * u)
        angle = j * pi / 2 + 0.31 + 0.24 * sin(j)
        cross = across * cos(angle) + axis.cross(across) * sin(angle)
        link(p, cross * 0.013, axis * 0.024, 0.0044, rust if j % 7 == 2 else iron)
for z in [0, 0.222]:
    beam(point(-0.17, 0, z), point(0.17, 0, z), 0.019, iron)
for i in range(7):
    x = (i - 3) * 0.042
    beam(point(x, 0, 0), point(x, 0, 0.22), 0.011, iron)
    for z in [0, 0.222]:
        orb(point(x, -0.02, z), (0.009, 0.006, 0.009), rust)
    for j in range(4):
        orb(
            point(x, 0.024, 0.024 + 0.023 * j),
            (0.031, 0.025, 0.023),
            coal if rng.random() < 0.7 else fire,
        )
for i in range(49):
    x = rng.uniform(-0.16, 0.16)
    orb(
        point(x, -0.017, rng.uniform(0.022, 0.125)),
        (0.003, 0.004, 0.005),
        fire if i % 4 == 0 else rust,
    )
brush.bone = "Root"
# Hooked fingers curl through the collecting ring.
link(anchor, Vector((0.034, 0, 0)), Vector((0, 0, 0.039)), 0.008, iron)
for j in range(4):

    def digit(t):
        a = t * 3.72
        return Vector(
            (
                -0.218 - j * 0.015,
                -0.212 - 0.053 * sin(a),
                0.965 + 0.032 * cos(a) - 0.026 * t,
            )
        )

    brush.tube("Soot fingers", digit, lambda t: 0.012 * (1 - 0.85 * t), coal)
for j in range(4):
    brush.tube(
        "Trailing claw",
        lambda t: Vector(
            (
                0.389 + 0.031 * t + 0.019 * j * t - 0.061 * t * t,
                -0.118 - 0.014 * j * t,
                0.729 - (0.118 + 0.018 * sin(j)) * t,
            )
        ),
        lambda t: 0.013 * (1 - t) + 0.0007,
        coal,
    )
for x, y, z in [(0.418, -0.362, 1.302), (0.348, -0.377, 1.273)]:
    orb(Vector((x, y, z)), (0.019, 0.012, 0.012), coal)
    orb(Vector((x, y - 0.012, z)), (0.009, 0.005, 0.006), fire)
# Streaks of torn smoke break up the scan's solid outline.
ash = [
    material("Smoke " + str(i), (0.043 * k, 0.037 * k, 0.035 * k))
    for i, k in enumerate((0.55, 1, 1.8))
]
# Dissipate the heavy rear volume into ripples, keeping the leading
# silhouette and the thin hand attachment in place.
for v in o.data.vertices:
    x, y, z = v.co
    if y > 0:
        v.co.y = y * (0.66 + 0.13 * sin(26 * z + 11 * x) + 0.06 * cos(41 * x - 7 * z))
    if z > 1.426:
        v.co.z += ((z - 1.426) / 0.07) * (
            0.015 * sin(31 * x) + 0.013 * sin(48 * y + 12 * x)
        )
for i in range(65):
    h = rng.uniform(0.36, 1.415)
    x = 0.19 if h > 1.19 else -0.065
    y = -0.25 if h > 1.19 else rng.uniform(-0.21, 0.18)
    phase = rng.random() * pi * 2
    length = rng.uniform(0.29, 0.61)

    def wisp(t):
        return Vector(
            (
                x - length * t,
                y + 0.047 * sin(9 * t + phase),
                h + 0.04 * sin(12 * t + phase) + (0.085 if h > 1 else -0.17) * t,
            )
        )

    brush.tube(
        "Drift", wisp, lambda t: 0.026 * (1 - t) ** 1.4 + 0.0004, rng.choice(ash), 22
    )
for i in range(85):
    p = point(
        rng.uniform(-0.16, 0.15), rng.uniform(-0.025, 0.04), rng.uniform(0.09, 0.38)
    )
    radius = rng.uniform(0.001, 0.004)
    brush.bone = "Grate"
    orb(p, (radius, radius, radius * 1.5), fire)
finish(o, rig, Path(sys.argv[-1]).resolve() if "--" in sys.argv else None)
