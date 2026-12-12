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
from reverse_paint import repaint

repaint(o, "hearth_draft")
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
anchor = Vector((-0.245, -0.25, 0.926))
bone = bones.new("Grate")
bone.head = anchor
bone.tail = Vector((-0.484, -0.37, 0.24))
bone.parent = bones["Root"]
head = bones.new("Head")
head.head = (0.22, -0.17, 1.20)
head.tail = (0.39, -0.35, 1.29)
head.parent = bones["Root"]
for i in range(16):
    grain = bones.new(f"Ash.{i}")
    grain.head = (0, 0, 0.86)
    grain.tail = (0, 0.03, 0.86)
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
# Uneven handfuls of tinder rotate as a unit, independently of the grate.
from performance import bake, X, Y, Z, Q, V

center = V((0, 0, 0.86))
for i in range(16):
    brush.bone = f"Ash.{i}"
    for j in range(9):
        r = rng.uniform(0.004, 0.013)
        offset = V(
            (
                rng.uniform(-0.08, 0.08),
                rng.uniform(-0.05, 0.05),
                rng.uniform(-0.07, 0.07),
            )
        )
        orb(
            center + offset,
            (r * 1.45, r * 0.48, r),
            fire if j == 0 else rng.choice(ash),
        )
finish(o, rig, None)
root = o.vertex_groups["Root"]
skull = o.vertex_groups.new(name="Head")
for v in o.data.vertices:
    x, y, z = v.co
    w = next((g.weight for g in v.groups if g.group == root.index), 0)
    f = max(0, min(1, (z - 1.039) / 0.207))
    if f and w:
        part = w * f * f * (3 - 2 * f)
        skull.add([v.index], part, "REPLACE")
        root.add([v.index], w - part, "REPLACE")

counts = dict(Idle=84, Move=32, Attack=52, Hit=16, Victory=48, Yield=40)
forward = V((0.8, -0.6, 0))
across = V((0.6, 0.8, 0))


def pose(name, t, p, key, beat):
    drift = sin(p) if name == "Idle" else 0
    sail = 1 if name == "Move" else 0
    draw = beat("Attack", 0, 0.32, 0.38, 0.53)
    gust = beat("Attack", 0.38, 0.52, 0.59, 0.91)
    trail = beat("Attack", 0.53, 0.7, 0.72, 1)
    flinch = beat("Hit", 0, 0.24, 0.26, 0.83)
    lash = beat("Hit", 0.21, 0.43, 0.46, 1)
    rise = beat("Victory", 0, 0.51)
    crown = beat("Victory", 0.4, 0.83)
    collapse = beat("Yield", 0.06, 0.92)
    bow = (
        0.025 * drift
        + 0.15 * sail
        - 0.19 * draw
        + 0.25 * gust
        - 0.21 * flinch
        - 0.2 * rise
        + 0.29 * collapse
    )
    height = (
        0.107
        + 0.046 * drift
        + sail * (0.054 + 0.05 * sin(p))
        + 0.11 * draw
        + 0.085 * gust
        + 0.137 * flinch
        + 0.17 * rise
        - 0.031 * collapse
    )
    shift = (
        Z * height
        + forward
        * (
            0.029 * drift
            - 0.148 * draw
            + 0.241 * gust
            - 0.19 * flinch
            - 0.07 * collapse
        )
        + across * (0.044 * sail * sin(p) + 0.067 * lash)
    )
    key(
        "Root",
        Q(across, bow)
        @ Q(Z, 0.08 * drift - 0.11 * draw + 0.15 * trail + 0.32 * crown - 0.25 * lash),
        shift,
    )
    key(
        "Head",
        Q(
            across,
            0.09 * drift
            - 0.12 * sail
            - 0.19 * draw
            + 0.31 * gust
            - 0.24 * flinch
            + 0.25 * lash
            - 0.29 * crown
            + 0.41 * collapse,
        )
        @ Q(Z, 0.17 * drift + 0.09 * sail * cos(p) + 0.37 * flinch - 0.4 * crown),
    )
    key(
        "Grate",
        Q(
            across,
            0.11 * drift
            + 0.43 * draw
            - 0.11 * gust
            - 0.62 * trail
            + 0.37 * flinch
            - 0.39 * lash
            + 0.4 * rise
            - 0.47 * crown
            + 0.1 * collapse
            + sail * (0.22 + 0.14 * sin(p - 0.8)),
        )
        @ Q(X, 0.11 * draw - 0.32 * trail + 0.11 * lash),
    )
    for i in range(8):
        wave = sin(p + 0.78 * i) * (name in ("Idle", "Move"))
        key(
            f"Tendril.{i}",
            Q(Z, 0.13 * wave - 0.25 * draw + 0.31 * trail + 0.22 * lash + 0.34 * crown)
            @ Q(
                across,
                0.105 * wave
                + 0.18 * sail
                - 0.24 * draw
                + 0.25 * gust
                - 0.19 * flinch
                - 0.27 * collapse,
            ),
        )
    for i in range(16):
        # Spiral off the ground, converge at the mouth, then fan outward.
        phase = i * 2.4
        delay = (i % 5) * 0.019
        inhale = beat("Attack", 0.018 + delay, 0.345 + delay)
        blow = beat("Attack", 0.366 + delay, 0.81 + delay)
        visible = beat("Attack", delay, 0.09 + delay, 0.69 + delay, 0.815 + delay)
        theta = phase + inhale * 3.6 + blow * 1.8
        radius = (0.55 + 0.23 * cos(phase)) * (1 - inhale) + 0.065 + 0.31 * blow
        point = (
            forward
            * (
                1.03
                - 0.61 * inhale
                + 1.47 * blow
                + 0.23 * cos(phase) * (1 - inhale + blow)
            )
            + across * (radius * cos(theta))
            + Z
            * (0.16 + 1.44 * inhale - 0.58 * blow + (0.055 + 0.32 * blow) * sin(theta))
        )
        bone = f"Ash.{i}"
        key(
            bone,
            Q(across, (theta - phase) * visible),
            (point - center) if visible else V((0, 0, 0)),
        )
        control = rig.pose.bones[bone]
        control.scale = V((1, 1, 1)) * max(0.0001, visible)
        control.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
