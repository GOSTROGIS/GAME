"""Gutter Shuttle. Gossamer Basin.
blender -b -t 1 --python-exit-code 1 -P guttershuttle.py -- ORIGINAL.glb gutter_shuttle/model.glb
Original at actor-production revision 28bf54a041f7daa2223973e466582b076bcd4e12
actor-production/work/actor-drafts/bestiary/gutter_shuttle/gutter-shuttle-authored.glb
SHA-256 dc11a8b32e4387dd6d3944cb6c0b87e87da1cdaedfe5360d8229e804af189d3a
"""

import bpy, sys, hashlib
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, atan2
from mathutils import Matrix
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    tube,
    path,
    oval,
    joint,
    solve,
    profile,
    ease,
    material,
)

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "dc11a8b32e4387dd6d3944cb6c0b87e87da1cdaedfe5360d8229e804af189d3a"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic="BLENDER")
bpy.context.view_layer.update()
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
shells = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.vertex_groups]
origin = {b.name: old.matrix_world @ b.head_local for b in old.data.bones}
F = -Y
rng = random.Random(561812)
rand = rng.uniform
sides = (-1, 1)


def restore(adjust, alias):
    for o in shells:
        m = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.modifiers.clear()
        names = {v.index: v.name for v in o.vertex_groups}
        for p in o.data.vertices:
            n = names[max(p.groups, key=lambda g: g.weight).group]
            p.co = adjust(n, m @ p.co)
        for v in o.vertex_groups:
            v.name = alias.get(v.name, v.name)
        o.data.update()
    bpy.data.objects.remove(old, do_unlink=True)
    for o in list(bpy.context.scene.objects):
        if o.type == "EMPTY":
            bpy.data.objects.remove(o, do_unlink=True)


def begin():
    global rig, bones
    rig = mesh.rig = bpy.data.objects.new(
        "Gutter Shuttle", bpy.data.armatures.new("Gossamer Basin")
    )
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = mesh.bones = rig.data.edit_bones


def bind():
    mesh.sculpt()
    for o in shells:
        o.parent = rig
        o.modifiers.new("Rebind", "ARMATURE").object = rig


def surface(label, c, metal=0.0, rough=0.57, light=0, cloth=False):
    m = material(label, c)
    m.metallic = metal
    m.roughness = rough
    if light or cloth:
        m.use_nodes = True
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if light:
            bs.inputs["Base Color"].default_value = (*c, 1)
            bs.inputs["Emission Color"].default_value = (*c, 1)
            bs.inputs["Emission Strength"].default_value = light
        if cloth:
            n = 512
            y, x = np.mgrid[:n, :n]

            def octave(size):
                val = np.random.default_rng(751 + size).normal(size=(size, size))
                i = x * size / n
                j = y * size / n
                a = i.astype(int)
                b = j.astype(int)
                u = i - a
                v = j - b
                return (1 - u) * (
                    (1 - v) * val[a, b] + v * val[a, (b + 1) % size]
                ) + u * (
                    (1 - v) * val[(a + 1) % size, b]
                    + v * val[(a + 1) % size, (b + 1) % size]
                )

            d = (
                octave(6) * 0.101
                + octave(24) * 0.133
                + octave(91) * 0.109
                + octave(512) * 0.083
            )
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            if label == "Quayside bronze":
                d *= 0.276
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=None):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=None, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


for m in bpy.data.materials:
    if m.name == "Hand-worked plate and bone pigment":
        m.name = "Shuttle plate"
turn = Q(Z, 1.279)
chains = [f"leg.{j}." for j in range(8)]
walking = (2, 4, 5, 6, 7)
low = {chains[j]: 10 for j in walking}
for o in shells:
    names = {v.index: v.name for v in o.vertex_groups}
    for v in o.data.vertices:
        n = names[max(v.groups, key=lambda g: g.weight).group]
        if n.endswith(".3") and n[:-1] in low:
            low[n[:-1]] = min(low[n[:-1]], (o.matrix_world @ v.co).z)
assert max(low.values()) < 0.29


def adjust(n, p):
    q = turn @ p
    if n[:-1] in low:
        h = origin[n[:-1] + "0"].z
        q.z -= (low[n[:-1]] - 0.00031) * max(0, 1 - p.z / h) / (1 - low[n[:-1]] / h)
        # Open the gait toward the sides below the first bend.
        s = -1 if n.startswith("leg.2.") else 1
        q.x += s * 0.177 * max(0, 1 - q.z / h)
    return q


restore(adjust, {"body": "Head", "sheet": "Sheet", "bobbin": "Bobbin", "drop": "Drop"})
points = {n: adjust(n, p) for n, p in origin.items()}
begin()
root = points["body"]
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.118
joint("Head", root, root + F * 0.121, "Root")
a = points["drop"]
center = turn @ V((0.247, 0.087, 0.863))
axis = turn @ V((0.814539, 0.433789, 0.385167)).normalized()
joint("Bobbin", center, center + axis * 0.17, "Root")
joint("Drop", a, a + F * 0.113, "Root")
joint("Sheet", a, a + Z * 0.223, "Root")
joint("Fall", a, a + F * 0.178, "Root")
for n in chains:
    for j in range(4):
        c = points[n + str(j)]
        d = points[n + str(j + 1)] if j < 3 else c + F * 0.047
        joint(n + str(j), c, d, n + str(j - 1) if j else "Root")
bind()
glow = mesh.front = surface("Dew", (0.193, 0.647, 0.811), 0.291, 0.23, 0.891)
ink = surface("Umbra", (0.009, 0.008, 0.006), 0.279, 0.19)
fur = surface("Silver nap", (0.137, 0.121, 0.098), 0.136, 0.771, cloth="linen")
steel = surface("Seam", (0.238, 0.162, 0.089), 0.517, 0.412, cloth="iron")
w = group("Head")
# High arched brows above three nested pairs of eyes.
for s in sides:
    for j in range(3):
        c = root + V((s * (0.023 + 0.037 * j), -0.158 + 0.021 * j, 0.027 + 0.023 * j))
        stud(c, 0.028 - 0.004 * j, w, ink, 14)
        stud(c + V((0.006, -0.022 + 0.004 * j, 0.012)), 0.006, w, glow)
        arc(
            [c + X * 0.029 * s, c + Z * 0.029, c - X * 0.016 * s + Z * 0.016],
            0.006,
            w,
            steel,
            9,
            5,
        )
    for j in range(13):
        p = root + V((s * (0.041 + 0.003 * j), -0.121, 0.018 - 0.003 * j))
        arc(
            [
                p,
                p + V((s * 0.043, -0.044, -0.041)),
                p + V((s * 0.038, -0.083, -0.124)),
                p + V((s * 0.004, -0.086, -0.138)),
            ],
            lambda t: 0.009 - 0.0088 * t,
            w,
            fur,
            11,
            5,
        )
w = group("Sheet")
for j in (0, 1):
    n = chains[j]
    q = points[n + "3"]
    for k in range(5):
        arc([a, q.lerp(a, 0.58) + Z * (0.047 * k - 0.064), q], 0.0021, w, fur, 17, 5)
    for k in range(9):
        p = a.lerp(q, (k + 0.51) / 9) - Z * 0.011
        oval(p, X * 0.006, Y * 0.006, Z * 0.013, glow, w, 9, 6)
w = group("Fall")
for j in range(7):
    d = Q(Y, j * tau / 7) @ X
    p = a + d * 0.079
    line(lambda t: a + d * 0.079 * t + Z * 0.06 * sin(t * pi), 0.004, w, glow, 13, 6)
    oval(p, X * 0.013, Y * 0.012, Z * 0.022, glow, w, 9, 6)
mesh.finish("Tension of rain")


def pose(name, t, p, key, beat):
    def draw(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    feel = draw(2, 13, 17, 33)
    taut = draw(10, 28, 36, 47)
    pour = draw(29, 42, 52, 67)
    fall = draw(34, 48, 48, 65)
    loose = draw(51, 63, 71, 86)
    hit = beat("Hit", 0.023, 0.171, 0.248, 0.576)
    right = beat("Hit", 0.232, 0.548, 0.689, 0.927)
    spin = beat("Victory", 0.023, 0.211, 0.373, 0.55)
    bind = beat("Victory", 0.279, 0.531, 0.733, 0.937)
    snag = beat("Yield", 0.024, 0.442)
    settle = beat("Yield", 0.281, 0.949)
    off = V(
        (
            0.013 * sin(p)
            + 0.041 * walk * cos(p)
            - 0.056 * feel
            + 0.071 * taut
            - 0.061 * pour
            + 0.078 * loose
            + 0.084 * hit
            - 0.054 * right
            + 0.077 * spin
            - 0.066 * bind
            + 0.092 * snag,
            0.012 * cos(p)
            + 0.064 * feel
            + 0.053 * taut
            - 0.114 * pour
            + 0.065 * loose
            + 0.097 * hit
            - 0.042 * right
            + 0.059 * spin
            - 0.061 * bind
            + 0.079 * settle,
            -0.051
            + 0.019 * sin(p)
            - 0.036 * walk * cos(p * 2) ** 2
            - 0.052 * feel
            + 0.027 * taut
            - 0.086 * pour
            + 0.024 * loose
            - 0.073 * hit
            + 0.024 * right
            - 0.058 * spin
            + 0.021 * bind
            - 0.079 * snag
            - 0.074 * settle,
        )
    )
    key("Root", Q(), off)
    key(
        "Head",
        Q(
            Z,
            0.064 * cos(p)
            + 0.111 * walk * sin(p)
            - 0.112 * feel
            + 0.153 * taut
            - 0.157 * pour
            + 0.094 * loose
            + 0.18 * hit
            - 0.11 * right
            + 0.149 * spin
            - 0.127 * bind
            + 0.221 * snag,
        ),
    )
    key(
        "Bobbin",
        Q(
            axis,
            0.196 * sin(2 * p)
            + walk * p
            + 0.412 * feel
            - 1.137 * taut
            + 1.391 * pour
            - 0.663 * loose
            + 0.517 * hit
            - 0.33 * right
            - 0.83 * spin
            + 1.137 * bind
            + 0.751 * snag,
        ),
    )
    key(
        "Drop",
        Q(
            X,
            0.167 * sin(p)
            + 0.264 * walk
            + 0.334 * feel
            - 0.327 * taut
            + 0.494 * pour
            - 0.218 * loose
            + 0.427 * hit
            - 0.199 * right
            - 0.312 * spin
            + 0.43 * bind
            + 0.377 * settle,
        ),
    )
    sheet = Q(
        X,
        0.021 * cos(p)
        + 0.033 * walk
        + 0.047 * feel
        - 0.097 * taut
        + 0.011 * pour
        - 0.043 * loose
        + 0.051 * hit
        - 0.036 * right
        + 0.063 * spin
        - 0.051 * bind
        + 0.076 * snag,
    ) @ Q(
        Z,
        0.042 * sin(p)
        + 0.074 * walk
        - 0.092 * feel
        + 0.087 * taut
        - 0.089 * pour
        + 0.105 * loose
        + 0.109 * hit
        - 0.071 * right
        + 0.128 * spin
        - 0.153 * bind
        + 0.163 * settle,
    )
    key("Sheet", sheet)
    for i, n in enumerate(chains):
        phase = p + i * 2.516
        start, k, u, h = [points[n + str(j)] for j in range(4)]
        if i == 3:
            flex = (
                0.064 * sin(phase)
                + 0.123 * walk
                + 0.17 * feel
                - 0.297 * taut
                + 0.219 * pour
                - 0.124 * loose
                + 0.247 * hit
                - 0.113 * right
                + 0.221 * spin
                - 0.191 * bind
                + 0.241 * settle
            )
            for j in range(4):
                key(n + str(j), Q(X, flex * (0.59 if j % 2 == 0 else -0.77)))
            continue
        if i in walking:
            target = h + walk * (
                0.123 * F * cos(phase) + 0.114 * Z * max(0, sin(phase)) ** 2
            )
            end = Q()
        else:
            target = a + off + sheet @ (h - a)
            end = sheet
        pole = (k - start).normalized() + Z * 0.433
        top, lo, slide = solve(start, k, h, start + off, target, pole)
        key(n + "0", top, slide)
        key(n + "1", top.inverted() @ lo)
        key(n + "2", Q())
        key(n + "3", lo.inverted() @ end)
    key(
        "Fall",
        Q(
            Y,
            0.297 * sin(p)
            + 0.319 * walk
            + 0.42 * feel
            - 0.537 * taut
            + 0.891 * pour
            - 0.481 * loose
            + 0.431 * hit
            - 0.29 * right
            - 0.543 * spin
            + 0.778 * bind
            + 0.419 * snag,
        ),
        (V((0, -2.117, 0.682)) - a - off) * fall + Z * (0.471 * taut + 0.181 * spin),
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
