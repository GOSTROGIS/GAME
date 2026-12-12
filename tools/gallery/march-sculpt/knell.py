"""Bodil Knell. Animate the restored bell keeper stage in Blender 4.3."""

import sys, bpy
from pathlib import Path
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from knellfit import refit

rig = bpy.data.objects["Bodil Knell"]
body = bpy.data.objects["Bodil Knell · bell keeper"]
assert len(body.data.vertices) == 73686
# Rotate the long panels from the arch bindings instead of splitting the cuffs.
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for s in ("-1", "1"):
    rig.data.edit_bones["Stride." + s].head = rig.data.edit_bones["Sleeve." + s].head
bpy.ops.object.mode_set(mode="OBJECT")
bones = rig.data.bones
# Bind the cuff to the wrist through the formerly empty forearm controls.
for s in ("-1", "1"):
    sleeve = body.vertex_groups["Sleeve." + s]
    forearm = body.vertex_groups.get("Forearm." + s) or body.vertex_groups.new(
        name="Forearm." + s
    )
    for v in body.data.vertices:
        f = max(0, min(1, (1.18 - v.co.z) / 0.16))
        if f and any(g.group == sleeve.index for g in v.groups):
            sleeve.add([v.index], 1 - f, "REPLACE")
            forearm.add([v.index], f, "REPLACE")
floor = {}
for s in ("-1", "1"):
    group = body.vertex_groups["Foot." + s]
    floor[s] = min(
        v.co.z
        for v in body.data.vertices
        if any(g.group == group.index and g.weight > 0.99 for g in v.groups)
    )


refit(body, rig)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    pendulum = sin(p) if name == "Idle" else 0
    wind = beat("Attack", 0, 0.28, 0.33, 0.49)
    toll = beat("Attack", 0.35, 0.51, 0.54, 0.79)
    echo = beat("Attack", 0.59, 0.75, 0.76, 1)
    hurt = beat("Hit", 0, 0.19, 0.23, 0.93)
    ring = beat("Victory", 0.02, 0.21, 0.23, 0.4) - beat(
        "Victory", 0.25, 0.44, 0.46, 0.62
    )
    hush = beat("Victory", 0.57, 0.7)
    fold = beat("Yield", 0.08, 0.89)
    sway = (
        0.036 * sin(p)
        if walk
        else 0.012 * pendulum + 0.042 * wind - 0.033 * toll - 0.046 * hurt
    )
    bob = (
        0.034 * sin(p) ** 2
        if walk
        else 0.009 * pendulum
        + 0.036 * wind
        - 0.044 * toll
        - 0.048 * hurt
        - 0.036 * fold
    )
    lean = 0.054 * wind - 0.134 * toll + 0.065 * hurt - 0.185 * fold
    # An upright bridge spans the two moving pillars.
    tilt = Q(X, lean) @ Q(Y, 0.026 * ring - 0.025 * hurt)
    move = X * sway + Z * (bob - min(floor.values()))
    key("Root", tilt, move)
    swing = (
        0.19 * pendulum
        + 0.41 * wind
        - 0.43 * toll
        + 0.16 * echo
        - 0.31 * hurt
        + 0.35 * ring
        + 0.12 * hush
        - 0.11 * fold
    )
    if walk:
        swing = 0.16 * sin(p - 0.38)
    key(
        "Head",
        Q(Y, swing)
        @ Q(X, 0.32 * wind - 0.61 * toll + 0.19 * echo + 0.34 * hurt + 0.32 * fold)
        @ Q(Z, -0.34 * hush - 0.17 * pendulum),
    )
    # The cartilage trails the inverted face and crosses it on the return.
    lag = (
        beat("Attack", 0.12, 0.36, 0.39, 0.57)
        - beat("Attack", 0.43, 0.58, 0.61, 0.78)
        + 0.39 * beat("Attack", 0.68, 0.8, 0.82, 1)
    )
    recoil = beat("Hit", 0.11, 0.32, 0.36, 0.68) - 0.45 * beat(
        "Hit", 0.42, 0.64, 0.67, 1
    )
    chime = beat("Victory", 0.12, 0.27, 0.28, 0.46) - beat(
        "Victory", 0.33, 0.5, 0.52, 0.66
    )
    key(
        "Clapper",
        Q(X, 0.74 * lag + 0.57 * recoil - 0.42 * fold)
        @ Q(
            Y,
            0.27 * sin(p - 0.72) * (walk or name == "Idle")
            + 0.47 * lag
            + 0.48 * chime
            - 0.12 * hush,
        ),
    )
    origin = bones["Root"].head_local
    for side in (-1, 1):
        s = str(side)
        upper = bones["Stride." + s].head_local
        ankle = bones["Foot." + s].head_local
        step = side * sin(p) if walk else 0
        goal = (
            ankle
            - Z * floor[s]
            + Y * (0.151 * side * cos(p) if walk else 0)
            + Z * (0.114 * max(0, step) ** 2)
        )
        offset = tilt.inverted() @ (goal - origin - move) + origin - upper
        panel = (ankle - upper).rotation_difference(offset)
        key("Stride." + s, panel)
        key(
            "Foot." + s,
            panel.inverted() @ tilt.inverted(),
            panel.inverted() @ offset - (ankle - upper),
        )
        lift = (
            0.28 * wind
            - 0.74 * toll
            - 0.19 * hurt
            - 0.34 * abs(ring)
            + 0.15 * fold
            + 0.13 * step
        )
        key(
            "Sleeve." + s,
            Q(X, lift) @ Q(Y, -side * (0.22 * wind + 0.12 * hush + 0.09 * hurt)),
        )
        key(
            "Forearm." + s, Q(X, -0.38 * wind - 0.59 * toll - 0.28 * hush - 0.41 * hurt)
        )
        key("Hand." + s, Q(Y, side * (0.32 * toll + 0.29 * ring - 0.27 * fold)))
        for i in range(3):
            delay = 0.023 * i + 0.014 * side
            strike = beat(
                "Attack", 0.34 + delay, 0.52 + delay, 0.53 + delay, 0.69 + delay
            )
            rattle = sin(5 * p - i * 0.52 + side * 0.3) * (
                hurt + 0.7 * echo + 0.55 * ring
            )
            drift = 0.16 * sin(2 * p - i * 0.5) if walk else 0.11 * pendulum
            key(
                f"Bell.{s}.{i}",
                Q(X, drift + 0.42 * wind - 0.82 * strike + 0.25 * rattle - 0.23 * fold)
                @ Q(Y, side * (0.31 * ring + 0.21 * rattle + 0.12 * step)),
            )


bake(rig, (96, 38, 56, 20, 72, 52), pose)
