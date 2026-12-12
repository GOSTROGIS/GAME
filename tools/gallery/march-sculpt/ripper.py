"""Rutted Ripper, measured from the Graven March relief and both paintings."""

import sys, bpy, random
from math import pi, tau, cos, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from stride import plant
from performance import bake, Q, V, X, Y, Z
from portrait import portrait, material, finish
from measured import paint, uv
from reverse_paint import repaint

body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert len(body.data.vertices) == 44190
repaint(body, "rutted_ripper")
# The reference is a right-facing three-quarter pose. Find load-bearing joints
# separately on all four limbs rather than mirroring the near paw.
legs = {
    "Fore.-1": (
        (0.166, -0.27, 0.824),
        (0.047, -0.317, 0.45),
        (0.381, -0.431, 0.08),
        (0.49, -0.437, 0.015),
    ),
    "Fore.1": (
        (0.17, 0.211, 0.812),
        (0.149, 0.267, 0.455),
        (0.038, 0.162, 0.082),
        (-0.05, 0.165, 0.015),
    ),
    "Hind.-1": (
        (-0.428, -0.21, 0.78),
        (-0.537, -0.263, 0.351),
        (-0.568, -0.31, 0.082),
        (-0.498, -0.31, 0.015),
    ),
    "Hind.1": (
        (-0.356, 0.208, 0.727),
        (-0.427, 0.251, 0.274),
        (-0.312, 0.243, 0.088),
        (-0.214, 0.19, 0.012),
    ),
}
# Add bend reserve at each knee for the push and landing.
legs = {
    n: (V(a), V(k) + X * (-0.108 if n.startswith("Fore") else -0.092), V(h), V(t))
    for n, (a, k, h, t) in legs.items()
}


def limb(p):
    return ("Fore" if p.x > -0.157 else "Hind") + (".1" if p.y > 0 else ".-1")


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


soles = {n: min(v.co.z for v in body.data.vertices if limb(v.co) == n) for n in legs}
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, h, t, parent):
    j = bones.get(n) or bones.new(n)
    j.use_connect = False
    j.head = h
    j.tail = t
    j.parent = bones[parent]


for n, (a, k, h, t) in legs.items():
    joint(n, a, k, "Root")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, t, n + ".Lower")
joint("Neck", (0.156, 0, 0.864), (0.492, 0.025, 0.86), "Root")
joint("Head", (0.48, 0.025, 0.86), (0.875, 0.012, 0.644), "Neck")
joint("Jaw", (0.59, 0.015, 0.658), (0.898, 0, 0.528), "Head")
joint("Tail", (-0.452, -0.06, 0.791), (-0.785, -0.191, 0.239), "Root")
for s in [-1, 1]:
    joint(f"Ear.{s}", (0.551, s * 0.114, 0.927), (0.555, s * 0.157, 1.116), "Head")
bpy.ops.object.mode_set(mode="OBJECT")
for o in list(bpy.context.scene.objects):
    if o.type != "MESH" or o.find_armature() != rig:
        continue
    if o.name.startswith("Clumped guard hair"):
        for tip in o.data.vertices:
            tip.co.z += 0.058 * ease((0.386 - tip.co.z) / 0.096)
    o.vertex_groups.clear()
    groups = {j.name: o.vertex_groups.new(name=j.name) for j in rig.data.bones}
    for v in o.data.vertices:
        p = v.co
        n = limb(p)
        x, y, z = p
        tail = ease((-0.584 - x) / 0.123)
        face = ease((x - 0.267) / 0.384) * ease((z - 0.31) / 0.17)
        if x > 0.27:
            # Seat the old scan inside the new cheek and occiput.
            p.x -= face * 0.193
            p.y += (0.018 - y) * face * 0.44
            p.z += (0.78 - z) * face * 0.691
        p.z -= soles[n] * ease((0.32 - z) / 0.155) * (1 - tail)
        z = p.z
        foot = ease((0.20 - z) / 0.105)
        lower = ease((0.50 - z) / 0.213)
        leg = ease((0.737 - z) / 0.346) * (1 - tail) * (1 - face)
        neck = ease((x - 0.139) / 0.28) * (1 - face)
        weights = {
            n: leg * (1 - lower),
            n + ".Lower": leg * lower * (1 - foot),
            n + ".Foot": leg * lower * foot,
            "Tail": tail,
            "Head": face,
            "Neck": neck * (1 - leg),
            "Root": (1 - leg - tail) * (1 - neck - face),
        }
        pairs = sorted(weights.items(), key=lambda it: -it[1])[:4]
        total = sum(max(0, w) for _, w in pairs)
        for k, w in pairs:
            if w > 0:
                groups[k].add([v.index], w / total, "REPLACE")
brush = portrait(rig)
fur = material("Slate guard hairs", (0.074, 0.062, 0.053))
bone = material("Aged enamel", (0.61, 0.473, 0.296))
ink = material("Tar", (0.008, 0.004, 0.003))
nose = material("Wet iron", (0.023, 0.018, 0.015))
nose.roughness = 0.24
mud = material("Silt", (0.123, 0.076, 0.044))
rust = material("Dried umber", (0.089, 0.028, 0.017))
iron = material("Iron ribs", (0.223, 0.178, 0.151))
glint = material("Ivory eye", (0.94, 0.756, 0.325))
glint.use_nodes = True
shader = glint.node_tree.nodes["Principled BSDF"]
shader.inputs["Emission Color"].default_value = (0.92, 0.694, 0.3, 1)
shader.inputs["Emission Strength"].default_value = 1.07
coat = paint(
    "Ruff pigment", Path(bpy.data.filepath).parent / "march-concepts/rutted_ripper.webp"
)


def oval(n, c, r, mat, k=20):
    return brush.grid(
        n,
        lambda u, v: V(c)
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                -r[2] * cos(pi * v),
            )
        ),
        k,
        12,
        mat,
    )


def hair(n, c, end, width, mat):
    c = V(c)
    end = V(end)
    brush.tube(
        n,
        lambda t: c.lerp(end, t) + Z * (0.118 * (end - c).length * sin(t * pi)),
        lambda t: width * (1 - t) ** 1.57 + 0.00026,
        mat,
        7,
    )


def painted(n, sections):
    def loft(u, v):
        x, z, w, h = sections[round(u * (len(sections) - 1))]
        return V((x, 0.018 + w * cos(tau * v), z - h * sin(tau * v)))

    o = brush.grid(n, loft, len(sections) - 1, 36, coat)
    uv(
        o,
        lambda i: (
            0.662 + 0.45 * (o.data.vertices[i].co.x - 0.44),
            0.50 + 0.42 * (o.data.vertices[i].co.z - 0.61),
        ),
    )


painted(
    "Zygoma",
    [
        (0.429, 0.835, 0.126, 0.139),
        (0.493, 0.83, 0.181, 0.179),
        (0.568, 0.815, 0.194, 0.199),
        (0.655, 0.797, 0.169, 0.176),
        (0.732, 0.762, 0.141, 0.128),
        (0.773, 0.723, 0.106, 0.088),
        (0.841, 0.688, 0.084, 0.072),
        (0.919, 0.65, 0.075, 0.058),
        (0.944, 0.652, 0.048, 0.038),
    ],
)
oval("Nasal pad", (0.947, 0.018, 0.652), (0.047, 0.079, 0.047), nose)
oval("Palate", (0.801, 0.018, 0.616), (0.142, 0.066, 0.023), ink)
rng = random.Random(824)
for s in (-1, 1):
    brush.bone = "Head"
    oval("Naris", (0.982, 0.018 + s * 0.042, 0.664), (0.009, 0.021, 0.013), ink)
    oval("Socket", (0.734, 0.018 + s * 0.121, 0.793), (0.051, 0.027, 0.031), ink)
    oval("Amber", (0.755, 0.018 + s * 0.131, 0.792), (0.019, 0.02, 0.015), glint)
    oval("Pupil", (0.767, 0.018 + s * 0.144, 0.792), (0.007, 0.007, 0.011), ink)
    brush.tube(
        "Brow",
        lambda t: V(
            (0.647 + 0.142 * t, 0.018 + s * (0.167 - 0.062 * t), 0.847 - 0.053 * t)
        ),
        lambda t: 0.024 * (1 - 0.72 * t),
        fur,
        18,
    )
    for i in range(6):
        x = 0.764 + i * 0.03
        brush.tube(
            "Upper tooth",
            lambda t: V(
                (
                    x - 0.013 * t,
                    0.018 + s * (0.075 - 0.003 * i),
                    0.644 - (0.088 if i == 4 else 0.051) * t,
                )
            ),
            lambda t: 0.013 * (1 - t) + 0.0005,
            bone,
            10,
        )
    for _ in range(115):
        a = rng.uniform(0.523, 0.717)
        h = rng.uniform(0.667, 0.961)
        w = 0.16 - 0.98 * (h - 0.81) ** 2 - 0.155 * (a - 0.594)
        c = V((a, 0.018 + s * w, h))
        hair(
            "Cheek",
            c,
            c
            + V(
                (
                    -0.079 - rng.random() * 0.08,
                    s * rng.uniform(0.032, 0.09),
                    rng.uniform(-0.137, 0.019),
                )
            ),
            rng.uniform(0.004, 0.018),
            rng.choice([mud, fur, fur, nose]),
        )
    brush.bone = f"Ear.{s}"
    brush.grid(
        "Ear cup",
        lambda u, v: V(
            (
                0.577 - 0.048 * v + 0.049 * (1 - v) * cos(tau * u),
                0.018 + s * (0.126 + 0.066 * v) + 0.065 * (1 - v) * sin(tau * u),
                0.892 + 0.253 * v,
            )
        ),
        22,
        16,
        fur,
    )
    brush.grid(
        "Ear lining",
        lambda u, v: V(
            (
                0.627 - 0.086 * v - 0.015 * cos(u * pi),
                0.018 + s * (0.126 + 0.066 * v) + 0.041 * (1 - v) * cos(pi * u),
                0.948 + 0.163 * v,
            )
        ),
        10,
        12,
        nose,
    )
    brush.bone = "Jaw"
    for i in range(5):
        x = 0.763 + i * 0.035
        brush.tube(
            "Lower tooth",
            lambda t: V((x - 0.012 * t, 0.018 + s * 0.046, 0.518 + 0.048 * t)),
            lambda t: 0.01 * (1 - t) + 0.0005,
            bone,
            10,
        )
# Overlapping locks fill the join between the measured neck and new skull.
brush.bone = "Neck"
for i in range(156):
    angle = tau * rng.random()
    y, z = 0.178 * cos(angle), 0.177 * sin(angle)
    c = V((0.54 + rng.uniform(-0.036, 0.068), 0.018 + y, 0.832 + z))
    tip = c + V(
        (
            rng.uniform(-0.194, -0.106),
            y * rng.uniform(0.23, 0.62),
            z * 0.296 + rng.uniform(-0.069, 0.015),
        )
    )
    hair(
        "Collar tuft",
        c,
        tip,
        rng.uniform(0.009, 0.023),
        rng.choice([mud, fur, fur, nose]),
    )
brush.bone = "Head"
for i in range(43):
    x = 0.724 + rng.random() * 0.158
    y = 0.018 + rng.uniform(-0.039, 0.039)
    c = V((x, y, 0.858 - (x - 0.724) * 0.76))
    hair(
        "Bridge",
        c,
        c + V((-0.041, rng.uniform(-0.026, 0.026), 0.037)),
        0.006,
        rng.choice([mud, fur, nose]),
    )
brush.bone = "Jaw"
painted(
    "Mandible",
    [
        (0.552, 0.667, 0.124, 0.07),
        (0.644, 0.61, 0.113, 0.066),
        (0.724, 0.553, 0.091, 0.047),
        (0.801, 0.518, 0.077, 0.042),
        (0.886, 0.495, 0.054, 0.036),
        (0.921, 0.498, 0.031, 0.024),
    ],
)
oval("Gum", (0.816, 0.018, 0.546), (0.102, 0.059, 0.018), rust)
# Crests split above the exposed iron ribs. Fit each end to the actual surface.
from mathutils.bvhtree import BVHTree

tree = BVHTree.FromPolygons(
    [v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons]
)


def outside(x, s, z):
    hit = tree.ray_cast(V((x, s, z)), -Y * s)[0]
    return hit if hit is not None else V((x, 0.179 * s, z))


brush.bone = "Root"
for s in [-1, 1]:
    for i in range(6):

        def rib(t):
            x = -0.227 + i * 0.052 + 0.047 * sin(pi * t)
            z = 1.032 - 0.345 * t - 0.023 * cos(i)
            return outside(x, s, z) + s * Y * (0.009 + 0.016 * sin(pi * t))

        # Smooth the sampled surface before drawing each arch.
        controls = [rib(j / 5) for j in range(6)]

        def arc(t):
            return sum(
                (
                    c * k * t**i * (1 - t) ** (5 - i)
                    for i, (c, k) in enumerate(zip(controls, (1, 5, 10, 10, 5, 1)))
                ),
                V(),
            )

        brush.tube(
            "Mud seam",
            lambda t: arc(t) - Y * s * 0.004,
            lambda t: 0.027 * sin(pi * t) ** 0.5,
            rust,
            22,
        )
        brush.tube(
            "Iron rib",
            lambda t: arc(t) + Y * s * 0.017,
            lambda t: 0.015 * sin(pi * t) ** 0.5 + 0.002,
            iron,
            26,
        )
    for i in range(64):
        x = rng.uniform(-0.446, 0.345)
        z = rng.uniform(0.972, 1.115)
        p = outside(x, s, z)
        if abs(p.y) < 0.19:
            continue
        d = V((-0.072 - rng.random() * 0.084, s * 0.031, -0.057 - rng.random() * 0.079))
        brush.grid(
            "Split silt",
            lambda u, v: p
            + d * u
            + X * (0.044 * (v - 0.5) * (1 - u**3))
            + Y * s * 0.024 * sin(u * pi)
            + Z * 0.008 * sin(tau * v + 5 * u),
            7,
            4,
            rng.choice([mud, fur, nose]),
        )
finish(body, rig, None)

# Rotate the whole rest rig so the painted rush faces down the arena.
rig.rotation_mode = "XYZ"
rig.rotation_euler.z = -pi / 2


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    run = name == "Move"
    crouch = beat("Attack", 0.01, 0.289, 0.335, 0.468)
    thrust = beat("Attack", 0.334, 34 / 58, 0.61, 0.937)
    brace = beat("Attack", 0.565, 0.709, 0.764, 0.968)
    bark = beat("Attack", 0.165, 0.395, 0.516, 0.597)
    hit = beat("Hit", 0.008, 0.242, 0.32, 0.965)
    howl = beat("Victory", 0.063, 0.47, 0.73, 0.996)
    fold = beat("Yield", 0.04, 0.845)
    shift = X * (
        0.016 * idle - 0.124 * crouch + 0.394 * thrust - 0.103 * hit - 0.086 * fold
    ) + Z * (
        0.012 * idle
        - 0.093 * crouch
        - 0.075 * thrust
        - 0.062 * brace
        - 0.055 * hit
        + 0.022 * howl
        - 0.149 * fold
    )
    if run:
        shift += Y * 0.028 * sin(p) - Z * (0.032 + 0.031 * cos(2 * p))
    key("Root", Q(), shift)
    nod = (
        0.036 * idle
        + 0.055 * run * sin(2 * p)
        + 0.195 * crouch
        - 0.119 * thrust
        + 0.149 * brace
        - 0.191 * hit
        - 0.612 * howl
        + 0.309 * fold
    )
    key("Neck", Q(Y, nod) @ Q(Z, 0.06 * idle - 0.198 * hit))
    key(
        "Head",
        Q(Y, 0.509 * nod + 0.14 * thrust - 0.29 * howl)
        @ Q(X, 0.142 * hit + 0.17 * fold),
    )
    key(
        "Jaw",
        Q(
            Y,
            -0.115
            + 0.059 * idle
            + 0.139 * run * abs(sin(p))
            + 0.312 * bark
            - 0.144 * thrust
            + 0.238 * howl
            - 0.099 * fold,
        ),
    )
    key(
        "Tail",
        Q(Z, 0.214 * idle + 0.212 * run * sin(p) + 0.243 * thrust - 0.32 * hit)
        @ Q(Y, 0.469 * thrust + 0.224 * crouch + 0.84 * fold + 0.186 * brace),
    )
    for s in (-1, 1):
        key(
            f"Ear.{s}",
            Q(
                X,
                s
                * (
                    0.124 * idle
                    + 0.163 * run * sin(p)
                    + 0.384 * crouch
                    - 0.161 * howl
                    + 0.27 * fold
                ),
            )
            @ Q(Y, -0.32 * hit - 0.28 * thrust),
        )
    for n in legs:
        front = n.startswith("Fore")
        side = n.endswith(".1")
        travel = V()
        if run:
            phase = p + pi * (front == side)
            travel = X * (-0.132 * cos(phase)) + Z * (0.122 * max(0, sin(phase)) ** 2)
        if name == "Attack":
            start = 0.247 if front else 0.43
            end = 0.542 if front else 0.739
            swing = beat(
                "Attack", start, end, 0.712 if front else 0.771, 0.96 if front else 1
            )
            travel = X * ((0.494 if front else 0.318) * swing)
            if front:
                travel.z = 0.176 * beat(
                    "Attack", start, 0.383, 0.424, end
                ) + 0.096 * beat("Attack", 0.721, 0.839, 0.869, 0.958)
        if name == "Yield":
            travel = X * (0.134 if front else -0.117) * fold
        plant(legs, key, n, travel - shift)


bake(rig, (84, 26, 58, 16, 58, 46), pose)
