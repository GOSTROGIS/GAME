"""Wheel Porter. Camber Roll.
blender -b -t 1 --python-exit-code 1 -P wheelporter.py -- ORIGINAL.glb wheel_porter/model.glb
Original at actor-production revision 28bf54a041f7daa2223973e466582b076bcd4e12
actor-production/work/actor-drafts/bestiary/wheel_porter/wheel-porter-authored.glb
SHA-256 9628f947a8eb7d8b631325598405309d8e0b987f184782dd2bb3bd3476e9849d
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
    == "9628f947a8eb7d8b631325598405309d8e0b987f184782dd2bb3bd3476e9849d"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic="BLENDER")
bpy.context.view_layer.update()
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
shells = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.vertex_groups]
origin = {b.name: old.matrix_world @ b.head_local for b in old.data.bones}
F = -Y
rng = random.Random(556283)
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
        "Wheel Porter", bpy.data.armatures.new("Camber Roll")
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
            if label == "Case shadow":
                u = x / n * 3
                v = y / n * 3
                diagonal = np.minimum(
                    np.abs((u + v) % 1 - 0.5), np.abs((u - v) % 1 - 0.5)
                )
                emboss = np.exp(-((diagonal / 0.044) ** 2))
                d += (
                    0.117 * np.sin(tau * 23 * u)
                    + 0.297 * emboss
                    - 0.319 * np.exp(-(((diagonal - 0.071) / 0.023) ** 2))
                )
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


axis = V((0.60971694, 0.50609809, 0.61000817)).normalized()
# Keep the original oblique wheel axis. Recenter at the axle and collect
# its actual tread, including the proud ends of the illustrated spokes.
hub = origin["wheel"].copy()
rim = []


def adjust(n, p):
    q = p + V((0.36, -0.019, -0.107))
    if n == "wheel":
        rim.append(tuple(p - hub))
    return q


restore(
    adjust,
    {
        "case": "Root",
        "vault": "Head",
        "camber": "Camber",
        "wheel": "Wheel",
        "toll": "Toll",
    },
)
points = {n: adjust(n, p) for n, p in origin.items()}
rim = np.asarray(rim[:-1], dtype=float)
assert len(rim) > 2000
# The painting was projected through the crown of the vault. Replace the
# stretched rear portion with fitted, oil-darkened leather. Measure height
# round the vault so that the tooled lattice stays square over the bend.
for o in shells:
    slots = o.data.materials
    for idx, m in list(enumerate(slots)):
        if m.name != "Weathered illustrated leather":
            continue
        dark = surface("Case shadow", (0.091, 0.046, 0.024), 0.163, 0.533, cloth="iron")
        slots.append(dark)
        panel = o.data.uv_layers.active.data
        for poly in o.data.polygons:
            if poly.material_index != idx or poly.center.y < -0.008:
                continue
            if "Head" not in {
                o.vertex_groups[g.group].name
                for g in o.data.vertices[poly.vertices[0]].groups
            }:
                continue
            poly.material_index = len(slots) - 1
            for index in poly.loop_indices:
                x, y, z = o.data.vertices[o.data.loops[index].vertex_index].co
                u = x + 0.032
                v = z + 0.181 * u - 1.398
                panel[index].uv = (u * 2.86 + 0.5, 0.5 + 0.681 * atan2(v, y))
begin()
root = points["case"]
hub = points["wheel"]
b = bones.new("Root")
b.head = root
b.tail = root + Z * 0.187
joint("Head", points["vault"], points["vault"] + Z * 0.271, "Root")
joint("Camber", hub, hub + Z * 0.171, "Root")
joint("Wheel", hub, hub + axis * 0.169, "Camber")
joint("Toll", points["toll"], points["toll"] - Z * 0.137, "Camber")
for s in ("L", "R"):
    for row in (("arm", "forearm", "claw"), ("thigh", "shin", "shoe")):
        prev = "Root"
        for j, name in enumerate(row):
            n = f"{name}.{s}"
            c = points[n]
            joint(n, c, points[f"{row[j+1]}.{s}"] if j < 2 else c - Z * 0.139, prev)
            prev = n
anchor = points["toll"] - Z * 0.273
joint("Wake", anchor, anchor + F * 0.098, "Root")
for j in range(3):
    c = V((-0.214 + j * 0.171, -0.283, 1.367))
    joint(f"Buckle.{j}", c, c - Z * 0.091, "Root")
bind()
red = mesh.front = surface("Wake", (0.784, 0.436, 0.109), 0.214, 0.316, 1.117)
brass = surface("Fare clasp", (0.223, 0.151, 0.076), 0.681, 0.373, cloth="iron")
iron = surface("Iron band", (0.037, 0.032, 0.026), 0.639, 0.377, cloth="iron")
for j in range(3):
    c = V((-0.214 + j * 0.171, -0.283, 1.367))
    w = group(f"Buckle.{j}")
    line(lambda t: c + X * (t - 0.5) * 0.081, 0.016, w, iron, 2, 8)
    for s in sides:
        line(lambda t: c - Z * 0.114 * t + X * s * 0.023, 0.009, w, brass, 4, 6)
        stud(c + X * s * 0.044, 0.011, w, brass)
    line(lambda t: c - Z * 0.112 + X * (t - 0.5) * 0.059, 0.009, w, brass, 3, 6)
    loop(c - Z * 0.086, X * 0.017, Z * 0.023, 0.008, w, iron, 13)
    p = c + Y * 0.532
    w = group("Root")
    line(lambda t: p + Z * (0.079 - 0.346 * t), 0.019, w, iron, 6, 8)
    for k in range(5):
        stud(p + Y * 0.016 + Z * (0.051 - 0.073 * k), 0.009, w, brass)
    c = p + Z * 0.051
    w = group("Head")
    arc(
        [
            c,
            c + Z * 0.137,
            c + Z * 0.218 - Y * 0.073,
            c + Z * 0.264 - Y * 0.196,
            c + Z * 0.24 - Y * 0.361,
            c + Z * 0.159 - Y * 0.478,
            c + Z * 0.031 - Y * 0.535,
        ],
        0.014,
        w,
        iron,
        29,
        6,
    )
w = group("Wake")
for j in range(9):
    n = Q(Y, j * tau / 9) @ X
    line(
        lambda t: anchor + n * (0.023 + 0.096 * t),
        lambda t: 0.009 - 0.007 * t,
        w,
        red if j % 2 else brass,
        5,
        6,
    )
loop(anchor, X * 0.089, Z * 0.089, 0.009, w, red)
loop(anchor, X * 0.053, Z * 0.053, 0.012, w, brass)
mesh.finish("Camber Roll")


def pose(name, t, p, key, beat):
    def toll(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    rattle = toll(2, 13, 19, 35)
    bank = toll(11, 29, 36, 49)
    slide = toll(28, 43, 52, 67)
    toll_ = toll(36, 48, 48, 64)
    bind_ = toll(52, 65, 74, 87)
    hit = beat("Hit", 0.027, 0.197, 0.298, 0.543)
    lurch = beat("Hit", 0.237, 0.551, 0.71, 0.951)
    count = beat("Victory", 0.023, 0.221, 0.352, 0.589)
    paid = beat("Victory", 0.261, 0.588, 0.742, 0.918)
    stall = beat("Yield", 0.041, 0.518)
    sink = beat("Yield", 0.351, 0.971)
    bankq = Q(
        Y,
        0.062 * sin(p)
        + 0.091 * walk * cos(p)
        - 0.147 * rattle
        + 0.313 * bank
        - 0.174 * slide
        + 0.104 * bind_
        + 0.211 * hit
        - 0.138 * lurch
        + 0.114 * count
        - 0.172 * paid
        + 0.299 * stall
        + 0.113 * sink,
    )
    spin = Q(
        axis,
        0.167 * sin(p)
        + walk * p
        + 0.479 * rattle
        - 0.966 * bank
        + 1.619 * slide
        - 0.41 * bind_
        - 0.661 * hit
        + 0.463 * lurch
        + 0.613 * count
        - 0.799 * paid
        + 0.713 * stall,
    )
    orientation = bankq @ spin
    up = np.asarray(orientation.inverted() @ Z)
    lift = 0.00042 - hub.z - float((rim @ up).min())
    off = V(
        (
            0.022 * sin(p)
            + 0.059 * walk * cos(p)
            + 0.089 * rattle
            - 0.108 * bank
            + 0.162 * slide
            - 0.096 * bind_
            - 0.104 * hit
            + 0.058 * lurch
            + 0.137 * count
            - 0.121 * paid
            + 0.119 * sink,
            0.043 * sin(p)
            + 0.114 * rattle
            + 0.13 * bank
            - 0.337 * slide
            + 0.146 * bind_
            + 0.19 * hit
            - 0.115 * lurch
            + 0.093 * count
            - 0.056 * paid
            + 0.127 * stall,
            lift,
        )
    )
    key("Root", Q(), off)
    key("Camber", bankq)
    key("Wheel", spin)
    key(
        "Head",
        Q(
            X,
            0.036 * sin(p)
            + 0.061 * walk
            - 0.121 * rattle
            + 0.103 * bank
            - 0.077 * slide
            + 0.089 * bind_
            + 0.141 * hit
            - 0.109 * lurch
            + 0.116 * count
            - 0.154 * paid
            + 0.278 * sink,
        )
        @ Q(
            Y,
            0.053 * cos(p)
            + 0.073 * walk
            + 0.118 * rattle
            - 0.161 * bank
            + 0.101 * slide
            - 0.078 * bind_
            - 0.137 * hit
            + 0.09 * lurch
            - 0.114 * count
            + 0.181 * paid
            + 0.316 * stall,
        ),
    )
    key(
        "Toll",
        Q(
            X,
            0.197 * sin(2 * p)
            + 0.279 * walk * cos(p)
            + 0.416 * rattle
            - 0.608 * bank
            + 0.767 * slide
            - 0.567 * bind_
            + 0.726 * hit
            - 0.373 * lurch
            + 0.412 * count
            - 0.547 * paid
            + 0.741 * sink,
        ),
    )
    for j in range(3):
        key(
            f"Buckle.{j}",
            Q(
                X,
                0.151 * cos(2 * p + j)
                + 0.24 * walk
                + 0.338 * rattle
                - 0.181 * bank
                + 0.463 * slide
                - 0.118 * bind_
                + 0.431 * hit
                - 0.178 * lurch
                - 0.237 * count
                + 0.414 * paid
                + 0.516 * stall,
            ),
        )
    for i, s in enumerate(("L", "R")):
        q = p + i * pi
        coil = (
            0.127 * sin(q)
            + 0.313 * walk * cos(q)
            + 0.284 * rattle
            - 0.387 * bank
            + 0.494 * slide
            - 0.249 * bind_
            + 0.571 * hit
            - 0.381 * lurch
            + 0.427 * count
            - 0.461 * paid
            + 0.348 * sink
        )
        key(
            f"arm.{s}",
            Q(X, coil)
            @ Q(
                Y,
                (1 - 2 * i)
                * (
                    0.093
                    + 0.091 * cos(q)
                    + 0.167 * walk
                    + 0.19 * rattle
                    + 0.284 * bank
                    + 0.318 * slide
                    + 0.271 * hit
                    + 0.193 * paid
                    + 0.289 * stall
                ),
            ),
        )
        key(
            f"forearm.{s}",
            Q(X, -0.184 - 0.83 * coil - 0.221 * bank - 0.913 * slide - 0.471 * paid),
        )
        key(f"claw.{s}", Q(Z, 1.296 * coil))
        key(f"thigh.{s}", Q(X, 0.627 * coil))
        key(f"shin.{s}", Q(X, -0.718 * coil - 0.124 * walk))
        key(f"shoe.{s}", Q(Y, 0.719 * coil))
    key(
        "Wake",
        Q(
            Y,
            0.227 * sin(p)
            + 0.266 * walk
            + 0.471 * rattle
            - 0.453 * bank
            + 1.311 * slide
            - 0.52 * bind_
            - 0.571 * hit
            + 0.236 * lurch
            + 0.731 * count
            - 0.514 * paid
            + 0.419 * stall,
        ),
        (V((0, -2.061, 0.591)) - anchor - off) * toll_,
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
