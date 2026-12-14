"""Draft Taster. Reverse Draft.
blender -b -t 1 --python-exit-code 1 -P drafttaster.py -- ORIGINAL.glb draft_taster/model.glb
Original at actor-production revision 28bf54a041f7daa2223973e466582b076bcd4e12
actor-production/work/actor-drafts/bestiary/draft_taster/draft-taster-authored.glb
SHA-256 d0303ce6b04e7c567656f0be762bd2f2ac51c2331fd8e61e97e70eb8b4efec53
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
    == "d0303ce6b04e7c567656f0be762bd2f2ac51c2331fd8e61e97e70eb8b4efec53"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic="BLENDER")
bpy.context.view_layer.update()
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
shells = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.vertex_groups]
origin = {b.name: old.matrix_world @ b.head_local for b in old.data.bones}
F = -Y
rng = random.Random(548101)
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
        "Draft Taster", bpy.data.armatures.new("Reverse Draft")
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
        m.name = "Taster plate"
chains = [f"arm.{i}." for i in range(2)] + [
    f"walk.{j}.{i}." for j in range(3) for i in range(2)
]
low = {n: 10 for n in chains}
for o in shells:
    names = {v.index: v.name for v in o.vertex_groups}
    for v in o.data.vertices:
        n = names[max(v.groups, key=lambda g: g.weight).group]
        if n.endswith(".2") and n[:-1] in low:
            low[n[:-1]] = min(low[n[:-1]], (o.matrix_world @ v.co).z)
assert max(low.values()) < 0.6


def adjust(n, p):
    # Turn the profile toward the aisle. Level the four pairs of pads, keeping
    # their old flare at the ankle and adding surface only below the joint.
    x, y, z = p
    w = -(y - 0.137 * x + 0.017) * 1.3
    h = z - 0.207
    prefix = n[:-1]
    if prefix in low:
        a = origin[prefix + "0"]
        b = origin[prefix + "2"]
        if z < b.z:
            t = (z - low[prefix]) / (b.z - low[prefix])
            h = 0.0004 + 0.16 * t
            f = 1 - max(0, t)
            w -= (y - b.y) * f * (0.783 if prefix.startswith("arm") else 0.467)
        else:
            h = 0.1604 + (z - b.z) * (a.z - 0.3674) / (a.z - b.z)
    return V((w, x + 0.107, h))


restore(adjust, {"chassis": "Root", "head": "Head", "valve": "Valve"})
points = {n: adjust(n, p) for n, p in origin.items()}
begin()
root = points["chassis"]
b = bones.new("Root")
b.head = root
b.tail = root + Z * 0.229
joint("Head", points["head"], points["head"] + F * 0.223, "Root")
joint("Valve", points["valve"], points["valve"] + X * 0.099, "Root")
for n in chains:
    a, k, h = [points[n + str(i)] for i in range(3)]
    joint(n + "0", a, k, "Root")
    joint(n + "1", k, h, n + "0")
    joint(n + "2", h, h + F * 0.132, n + "1")
for j in range(3):
    n = f"vent.{j}"
    joint(n, points[n], points[n] + Z * 0.12, "Root")
for j in range(9):
    n = f"tongue.{j}"
    joint(n, points[n], points[n] + Y * 0.121, "Root")
c = points["tongue.0"] + F * 0.159
joint("Ignition", c, c + F * 0.118, "Root")
joint("Gape", c + Z * 0.039, c + Z * 0.123, "Head")
bind()
red = mesh.front = surface("Ignition", (0.89, 0.147, 0.021), 0.336, 0.309, 1.117)
brass = surface("Cinder brass", (0.237, 0.127, 0.058), 0.681, 0.364, cloth="iron")
iron = surface("Slag rim", (0.057, 0.049, 0.039), 0.644, 0.369, cloth="iron")
for j, n in enumerate(chains):
    a, k, h = [points[n + str(i)] for i in range(3)]
    w = group(n + "2")
    broad = 0.119 if j < 2 else 0.092
    toe = V((h.x, h.y - 0.089, 0.066))
    for s in sides:
        p = toe + X * s * broad * 0.582

        # Rounded flanges with raised return rails and copper studs.
        def pad(t, v):
            y, z, r, m = profile(
                [
                    (-0.131, 0, 0.001, 0.001),
                    (-0.121, 0.011, 0.036, 0.024),
                    (-0.094, 0.014, 0.051, 0.038),
                    (0.017, 0.021, 0.056, 0.044),
                    (0.083, 0.039, 0.048, 0.042),
                    (0.133, 0.066, 0.026, 0.023),
                    (0.14, 0.066, 0.001, 0.001),
                ],
                t,
            )
            return p + V((r * cos(v * tau), y, z + m * sin(v * tau)))

        grid(16, 10, lambda t, v: (pad(t, v), w, (t, v)), iron, True)
        line(lambda t: pad(t, 0.25), 0.006, w, brass, 14, 5)
        for u in (0.187, 0.459, 0.661):
            stud(pad(u, 0.25), 0.008, w, brass)
    for q, m in ((a, n + "0"), (k, n + "1")):
        ring(q, X, 0.066, group(m), brass, 0.008, 15)
w = group("Gape")
for j in range(11):
    p = c + X * (j - 5) * 0.021 + Z * (0.041 + 0.019 * cos(j * 0.71))
    line(lambda t: p + Z * 0.078 * t, 0.007, w, iron, 4, 5)
    stud(p + F * 0.004 + Z * 0.069, 0.006, w, red)
w = group("Ignition")
for s in sides:
    for j in range(3):
        line(
            lambda t: c
            + X * s * (0.018 + 0.013 * j) * sin(t * pi)
            + F * (0.231 * t)
            + Z * (0.031 * sin(t * 6 + j * 0.43)),
            lambda t: 0.009 - 0.007 * t,
            w,
            red if j == 0 else brass,
            19,
            7,
        )
mesh.finish("Pressure tongue")


def pose(name, t, p, key, beat):
    def valve(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    taste = valve(2, 14, 22, 32)
    load = valve(9, 29, 36, 47)
    draw = valve(29, 42, 55, 68)
    spark = valve(35, 48, 48, 62)
    hiss = valve(49, 63, 69, 86)
    hit = beat("Hit", 0.022, 0.146, 0.237, 0.539)
    right = beat("Hit", 0.199, 0.557, 0.709, 0.923)
    fire = beat("Victory", 0.028, 0.194, 0.329, 0.593)
    flare = beat("Victory", 0.307, 0.57, 0.683, 0.936)
    clog = beat("Yield", 0.013, 0.526)
    stop = beat("Yield", 0.266, 0.942)
    off = V(
        (
            0.009 * sin(p)
            + 0.061 * walk * cos(p)
            - 0.092 * taste
            + 0.079 * load
            - 0.052 * draw
            + 0.077 * hiss
            + 0.097 * hit
            - 0.06 * right
            + 0.082 * fire
            - 0.071 * flare
            + 0.081 * clog,
            0.012 * cos(p)
            - 0.036 * taste
            + 0.078 * load
            - 0.114 * draw
            + 0.073 * hiss
            + 0.098 * hit
            - 0.021 * right
            + 0.051 * fire
            - 0.049 * flare
            + 0.051 * stop,
            -0.053
            + 0.016 * sin(p)
            - 0.046 * walk * cos(2 * p) ** 2
            - 0.063 * taste
            + 0.021 * load
            - 0.084 * draw
            + 0.023 * hiss
            - 0.081 * hit
            + 0.017 * right
            - 0.071 * fire
            + 0.019 * flare
            - 0.079 * clog
            - 0.068 * stop,
        )
    )
    key("Root", Q(), off)
    key(
        "Head",
        Q(
            Z,
            0.042 * sin(p)
            + 0.077 * walk * cos(p)
            - 0.111 * taste
            + 0.093 * load
            - 0.089 * draw
            + 0.074 * hiss
            + 0.163 * hit
            - 0.113 * right
            + 0.136 * fire
            - 0.122 * flare
            + 0.173 * clog,
        )
        @ Q(
            X,
            0.032 * sin(p)
            + 0.063 * walk
            + 0.093 * taste
            - 0.083 * load
            + 0.134 * draw
            - 0.091 * hiss
            + 0.137 * hit
            - 0.116 * right
            - 0.133 * fire
            + 0.077 * flare
            + 0.149 * stop,
        ),
    )
    key(
        "Valve",
        Q(
            X,
            0.317 * cos(p)
            + 0.346 * walk
            + 0.627 * taste
            - 1.194 * load
            + 1.449 * draw
            - 0.836 * hiss
            + 0.614 * hit
            - 0.376 * right
            - 0.731 * fire
            + 1.596 * flare
            + 0.938 * clog,
        ),
    )
    key(
        "Gape",
        Q(
            X,
            0.089 * cos(p)
            + 0.224 * walk
            + 0.212 * taste
            - 0.158 * load
            + 0.59 * draw
            - 0.198 * hiss
            + 0.341 * hit
            - 0.166 * right
            - 0.273 * fire
            + 0.514 * flare
            + 0.231 * stop,
        ),
    )
    for j, n in enumerate(chains):
        phase = p + pi * (j % 2) + 0.97 * (j // 2)
        a, k, h = [points[n + str(i)] for i in range(3)]
        step = walk * (0.151 * X * cos(phase) + 0.104 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(
            a, k, h, a + off, h + step, (k - a).normalized() + Z * 0.539
        )
        key(n + "0", top, slide)
        key(n + "1", top.inverted() @ lo)
        key(n + "2", lo.inverted())
    for j in range(3):
        purge = valve(
            6 + (2 - j) * 9, 17 + (2 - j) * 9, 21 + (2 - j) * 9, 36 + (2 - j) * 9
        )
        key(
            f"vent.{j}",
            Q(
                Y,
                0.047 * sin(p + j)
                + 0.101 * walk
                + 0.262 * purge
                - 0.089 * draw
                + 0.096 * hiss
                + 0.119 * hit
                - 0.124 * right
                - 0.103 * fire
                + 0.147 * flare
                + 0.196 * stop,
            ),
            Z * (0.011 * cos(p + j) + 0.053 * purge),
        )
    for j in range(9):
        key(
            f"tongue.{j}",
            Q(
                Y,
                0.079 * cos(p + j)
                + 0.114 * walk
                - 0.126 * taste
                + 0.139 * load
                - 0.158 * draw
                + 0.12 * hiss
                + 0.223 * hit
                - 0.097 * right
                + 0.137 * fire
                - 0.217 * flare
                + 0.152 * clog,
            ),
        )
    key(
        "Ignition",
        Q(
            Y,
            0.173 * sin(p)
            + 0.227 * walk
            - 0.421 * taste
            + 0.454 * load
            - 0.393 * draw
            + 0.246 * hiss
            + 0.36 * hit
            - 0.283 * right
            + 0.297 * fire
            - 0.398 * flare
            + 0.216 * stop,
        ),
        (V((0, -2.164, 0.824)) - off - c) * spark,
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
