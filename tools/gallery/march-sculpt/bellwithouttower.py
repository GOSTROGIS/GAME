"""The Bell Without a Tower. Falling Tower.
blender -b -t 1 --python-exit-code 1 -P bellwithouttower.py -- ORIGINAL.glb bell_without_tower/model.glb
Original at actor-production revision 28bf54a041f7daa2223973e466582b076bcd4e12
actor-production/work/actor-drafts/bestiary/bell_without_tower/bell-without-tower-authored.glb
SHA-256 c398bbe7838e200af68fd56aa653ea4ee1bcf7a1f0946255821907beecf9e0e5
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
    == "c398bbe7838e200af68fd56aa653ea4ee1bcf7a1f0946255821907beecf9e0e5"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic="BLENDER")
bpy.context.view_layer.update()
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
shells = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.vertex_groups]
origin = {b.name: old.matrix_world @ b.head_local for b in old.data.bones}
F = -Y
rng = random.Random(536712)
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
        "The Bell Without a Tower", bpy.data.armatures.new("Falling Tower")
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


# Preserve the cast aperture and every separate hand from the authored bell.
# The reference rested on a sloped plane. Set the hanging wrists to one datum.
chains = [f"{row}.{s}." for row in ("front", "mid", "far", "inner") for s in ("R", "L")]
soles = {n: 10 for n in chains}
for o in shells:
    names = {v.index: v.name for v in o.vertex_groups}
    for v in o.data.vertices:
        n = names[max(v.groups, key=lambda g: g.weight).group]
        if n[:-1] in soles and n.endswith("3"):
            soles[n[:-1]] = min(soles[n[:-1]], (o.matrix_world @ v.co).z)
assert max(soles.values()) < 0.31


def adjust(n, p):
    q = p + X * 0.43
    if n[:-1] in soles:
        h = origin[n[:-1] + "0"].z
        q.z -= (soles[n[:-1]] - 0.00033) * max(0, 1 - p.z / h) / (1 - soles[n[:-1]] / h)
    return q


restore(adjust, {"bell": "Head", "finial": "Crown"})
points = {n: adjust(n, p) for n, p in origin.items()}
begin()
root = points["bell"]
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.136
joint("Head", root, root + Z * 0.395, "Root")
joint("Crown", points["finial"], points["finial"] + Z * 0.131, "Head")
for i in range(8):
    n = f"ringer.{i}"
    joint(n, points[n], points[n] - Z * 0.059, "Head")
for n in chains:
    a, k, u, h = [points[n + str(j)] for j in range(4)]
    for j, (p, q) in enumerate(((a, k), (k, u), (u, h), (h, h - Z * 0.113))):
        joint(n + str(j), p, q, n + str(j - 1) if j else "Root")
center = root + F * 0.302 + Z * 0.087
joint("Dawn", center, center + F * 0.161, "Root")
bind()
gold = mesh.front = surface("Dawn", (0.894, 0.543, 0.21), 0.278, 0.306, 1.079)
iron = surface("Smoked brass", (0.21, 0.131, 0.059), 0.676, 0.347, cloth="iron")
coal = surface("Portico", (0.036, 0.022, 0.017), 0.482, 0.498, cloth="iron")
w = group("Crown")
c = points["finial"] + Z * 0.122
for j in range(9):
    n = Q(Z, tau * j / 9) @ X
    arc(
        [
            c - Z * 0.041,
            c + n * 0.052 - Z * 0.021,
            c + n * 0.038 + Z * 0.063,
            c + Z * 0.124,
        ],
        lambda t: 0.008 - 0.006 * t,
        w,
        iron,
        19,
        5,
    )
    stud(c + n * 0.041 + Z * 0.041, 0.007, w, gold)
for r, h in ((0.054, -0.003), (0.039, 0.047), (0.013, 0.113)):
    ring(c + Z * h, Z, r, w, iron, 0.006, 23)
w = group("Dawn")
# The two ambulatory arch stones never meet across the opening.
for s in sides:
    for j in range(3):
        arc(
            [
                center + V((s * (0.059 + j * 0.013), 0.014 * j, -0.107)),
                center + V((s * (0.059 + j * 0.013), 0.014 * j, 0.034)),
                center + V((s * 0.047, 0.014 * j, 0.083 + j * 0.01)),
                center + V((s * 0.009, 0.014 * j, 0.112 + j * 0.011)),
            ],
            0.007,
            w,
            iron if j == 1 else gold,
            23,
            6,
        )
    for j in range(5):
        stud(center + V((s * 0.084, 0.01, -0.091 + 0.032 * j)), 0.011, w, coal)
for i in range(8):
    n = f"ringer.{i}"
    c = points[n]
    ring(c - Z * 0.057, Z, 0.025, group(n), iron, 0.004, 16)
    stud(c - Z * 0.067, 0.011, group(n), gold)
mesh.finish("Ambulatory arch")


def pose(name, t, p, key, beat):
    def chime(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    peal = chime(2, 17, 22, 35)
    tower = chime(11, 32, 37, 47)
    drop = chime(32, 47, 52, 65)
    blow = chime(36, 48, 48, 67)
    fade = chime(52, 65, 72, 84)
    hit = beat("Hit", 0.019, 0.151, 0.24, 0.573)
    ricochet = beat("Hit", 0.239, 0.543, 0.682, 0.911)
    call = beat("Victory", 0.033, 0.223, 0.317, 0.521)
    answer = beat("Victory", 0.292, 0.578, 0.704, 0.942)
    wilt = beat("Yield", 0.028, 0.483)
    kneel = beat("Yield", 0.363, 0.937)
    off = V(
        (
            0.012 * sin(p)
            + 0.029 * walk * cos(p)
            - 0.051 * peal
            + 0.023 * tower
            - 0.028 * drop
            + 0.044 * fade
            + 0.058 * hit
            - 0.035 * ricochet
            + 0.052 * call
            - 0.047 * answer
            + 0.067 * wilt,
            0.009 * cos(p)
            - 0.022 * peal
            + 0.031 * tower
            - 0.079 * drop
            + 0.03 * fade
            + 0.073 * hit
            - 0.029 * ricochet
            + 0.033 * call
            - 0.022 * answer
            + 0.044 * kneel,
            -0.082
            + 0.018 * sin(p)
            - 0.047 * walk * cos(p * 2) ** 2
            - 0.094 * peal
            + 0.039 * tower
            - 0.176 * drop
            + 0.021 * fade
            - 0.094 * hit
            + 0.021 * ricochet
            - 0.104 * call
            + 0.032 * answer
            - 0.133 * wilt
            - 0.122 * kneel,
        )
    )
    key("Root", Q(), off)
    key(
        "Head",
        Q(
            Z,
            0.037 * sin(p)
            + 0.051 * walk * cos(p)
            - 0.097 * peal
            + 0.083 * tower
            - 0.091 * drop
            + 0.079 * fade
            + 0.104 * hit
            - 0.067 * ricochet
            + 0.113 * call
            - 0.101 * answer
            + 0.137 * wilt,
        )
        @ Q(
            X,
            0.022 * sin(p)
            + 0.043 * walk
            - 0.062 * peal
            - 0.091 * tower
            + 0.114 * drop
            - 0.081 * fade
            + 0.093 * hit
            - 0.071 * ricochet
            - 0.068 * call
            + 0.098 * answer
            + 0.183 * kneel,
        ),
    )
    key(
        "Crown",
        Q(
            Z,
            0.176 * cos(p)
            + 0.274 * walk * sin(p)
            + 0.539 * peal
            - 0.621 * tower
            + 0.831 * drop
            - 0.479 * fade
            - 0.519 * hit
            + 0.386 * ricochet
            + 0.614 * call
            - 0.819 * answer
            + 0.483 * wilt,
        ),
    )
    key(
        "Dawn",
        Q(
            Y,
            0.039 * sin(p)
            + 0.077 * walk
            + 0.18 * peal
            - 0.163 * tower
            + 0.062 * drop
            - 0.136 * fade
            + 0.237 * hit
            - 0.119 * ricochet
            + 0.211 * call
            - 0.144 * answer
            + 0.419 * wilt,
        ),
        (V((0, -2.082, 0.832)) - off - center) * blow + Z * 0.683 * tower,
    )
    for i, n in enumerate(chains):
        phase = p + pi * (i % 2 ^ (i // 2) % 2) + 0.196 * (i // 2)
        a, k, u, h = [points[n + str(j)] for j in range(4)]
        step = walk * (F * 0.143 * cos(phase) + Z * 0.127 * max(0, sin(phase)) ** 2)
        bend = X * (-1 if i % 2 == 0 else 1) + Y * (-0.43 if i < 4 else 0.43)
        top, lo, slide = solve(a, k, h, a + off, h + step, bend)
        key(n + "0", top, slide)
        key(n + "1", top.inverted() @ lo)
        key(n + "2", Q())
        key(n + "3", lo.inverted())
        key(
            f"ringer.{i}",
            Q(
                X,
                0.217 * sin(2 * p - 0.72 * i)
                + 0.291 * walk * cos(phase)
                + 0.513 * peal
                - 0.744 * tower
                + 0.91 * drop
                - 0.582 * fade
                + 0.633 * hit
                - 0.412 * ricochet
                + 0.713 * call
                - 0.823 * answer
                + 0.27 * wilt,
            ),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
