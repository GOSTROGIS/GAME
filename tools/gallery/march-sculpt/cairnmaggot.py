"""Cairn Maggot. Blender -- original.glb model.glb. A living spiral of fractured rock."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import Q, V, X, Y, Z, bake
import harbor_mesh as h
from harbor_mesh import grid, oval, tube, group, joint, path, ease, mix, material, paint

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
old = next(o for o in parts if o.find_armature())
rig = h.rig = old.find_armature()
assert "shell" in rig.data.bones
for obj in parts:
    bpy.data.objects.remove(obj, do_unlink=True)
rig.animation_data_clear()
for act in list(bpy.data.actions):
    bpy.data.actions.remove(act)
rig.matrix_world.identity()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for b in list(bones):
    bones.remove(b)
bones.new("Root")
h.R = X
F = h.F = -Y
rng = random.Random(374)
r = rng.uniform
art = Path(__file__).resolve().parents[3]
rock = h.front = paint(
    "Cairn shale", art / "assets/bestiary/forms/cairn-beasts/cairn-maggot-v1.png"
)
pitch = material("Crevice", (0.019, 0.014, 0.011))
basalt = material("Broken basalt", (0.061, 0.058, 0.052))
lichen = material("Lichen scale", (0.167, 0.146, 0.056))
ash = material("Quartz", (0.247, 0.224, 0.203))
down = material("Rime", (0.134, 0.123, 0.101))
amber = material("Coal vein", (0.63, 0.141, 0.016))
horn = material("Beak", (0.083, 0.069, 0.054))
# The terminal coils pass in front of the flank, allowing the head to unfold.
N = 19


def spiral(u):
    t = u / N
    angle = -pi / 2 - t * tau * 1.077
    radius = 0.691 - 0.462 * t
    return (
        X * (0.035 + radius * cos(angle))
        + F * (0.011 + 0.372 * t**3)
        + Z * (1.131 + radius * sin(angle))
    )


centers = [spiral(i) for i in range(N + 1)]
head = centers[-1] + F * 0.147
h.root_at(Z * 0.43, head)
for i, c in enumerate(centers):
    joint(f"Plate.{i}", c, c + Z * 0.081, "Root")
for s in [-1, 1]:
    joint(f"Fang.{s}", head + X * s * 0.086, head + F * 0.151, "Head")
legs = {}
for j in range(4):
    for s in (-1, 1):
        a = V((-0.451 + j * 0.276, s * 0.139, 0.431 + 0.044 * cos(2 * j)))
        k = a + V((-0.051 + 0.036 * j, s * 0.199, -0.119))
        b = V((a.x + 0.131 * (j - 1.48), s * (0.449 + 0.041 * sin(j * 2)), 0.091))
        tag = f"Crag.{j}.{s}"
        legs[tag] = (a, k, b, j, s)
        joint(tag, a, k, "Root")
        joint(tag + ".Lower", k, b, tag)
        joint(tag + ".Foot", b, b + Y * s * 0.151, tag + ".Lower")
tail = [
    V((0.19, 0.032, 0.446)),
    V((0.523, 0.193, 0.477)),
    V((0.819, 0.382, 0.398)),
    V((1.059, 0.657, 0.327)),
    V((1.175, 0.931, 0.226)),
]
for i, c in enumerate(tail):
    joint(f"Barb.{i}", c, c + X * 0.069, "Root")
h.sculpt()


def thorn(p, d, w, width, color):
    tube(
        lambda t: p + d * t + Z * width * 1.36 * t * (1 - t),
        lambda t: width * (1 - 0.972 * t),
        w,
        color,
        4,
        4,
    )


def shell(c, T, S, width, span, w, spines=True):
    # Broken radial plates, dark seams and a contrasting pale inner lip.
    U = T.cross(S).normalized()
    S = U.cross(T).normalized()
    phase = r(0, tau)
    uv = (r(0.168, 0.31), r(0.435, 0.597))
    oval(c, S * width * 0.93, U * width * 0.91, T * span * 1.23, pitch, w, 22, 14)

    def surface(u, a):
        noise = 0.037 * sin(13 * a + phase + 3 * u) + 0.016 * sin(27 * a + 7 * u)
        ridge = 0.91 + 0.147 * sin(pi * u) + noise - 0.081 * abs(2 * u - 1) ** 6
        D = S * cos(a) + U * sin(a)
        z = span * (
            (2 * u - 1) * 0.967
            + 0.067 * sin(11 * a + phase)
            + 0.06 * cos(7 * a - 3 * u)
        )
        return c + T * z + D * width * ridge, D

    for j in range(9):
        v0 = tau * j / 9

        def facet(u, v):
            a = v0 + tau / 9 * (0.017 + v * 0.963 + 0.052 * sin(7 * u + j))
            p, d = surface(u, a)
            chip = 0.092 * (abs(2 * v - 1) ** 5 + abs(2 * u - 1) ** 6)
            return (
                p - d * chip * width,
                w,
                (uv[0] + 0.029 * (v - 0.5), uv[1] + 0.044 * (u - 0.5)),
            )

        base = len(h.faces)
        grid(8, 9, facet, rock)
        h.flat.update(range(base, len(h.faces)))
        start = r(0.21, 0.64)

        def fault(u):
            return facet(start + 0.3 * u, 0.02 + 0.534 * u + 0.083 * sin(17 * u))[0]

        tube(fault, lambda t: 0.004 * (1 - 0.91 * t), w, pitch, 7, 4)
        for k in range(7):
            u, v = r(0.121, 0.883), r(0.116, 0.9)
            p = facet(u, v)[0]
            a = v0 + v * tau / 9
            D = S * cos(a) + U * sin(a)
            e = D.cross(T)
            size = r(0.006, 0.023)
            if k < 3:
                oval(
                    p,
                    T * size,
                    e * size * 0.72,
                    D * size * 0.41,
                    rng.choice([basalt, lichen, down]),
                    w,
                    6,
                    4,
                )
            elif spines:
                thorn(
                    p - D * 0.003,
                    D * r(0.021, 0.076) - T * r(0.006, 0.065),
                    w,
                    r(0.0016, 0.0038),
                    rng.choice([pitch, down, ash]),
                )
        if j in (0, 3, 6):
            oval(facet(0.24, 0.13)[0], X * 0.008, Y * 0.007, Z * 0.008, amber, w, 6, 4)


for i, c in enumerate(centers):
    T = (spiral(i + 0.1) - spiral(i - 0.1)).normalized()
    shell(
        c,
        T,
        F,
        0.239 - 0.085 * (i / N) ** 1.6,
        (spiral(i + 0.5) - spiral(i - 0.5)).length * 0.537,
        group(f"Plate.{i}"),
    )
# Continuous folded membrane under the plates opens as the curl unwinds.
for i in range(8, N):
    tube(lambda t: spiral(i+t), lambda t: (0.139-0.003*(i-8))*(1+0.063*cos(tau*5*t)),
         lambda t: mix(f"Plate.{i}",f"Plate.{i+1}",t),pitch,20,18)
for i, c in enumerate(tail):
    T = (tail[min(i + 1, 4)] - tail[max(0, i - 1)]).normalized()
    w = group(f"Barb.{i}")
    shell(c, T, Z, 0.219 - 0.119 * (i / 4) ** 2, 0.187 if i < 4 else 0.123, w)
    if i == 4:
        thorn(c, V((0.075, 0.185, -0.101)), w, 0.09, horn)
# A low pad joins the columns of feet beneath the load.
oval(
    Z * 0.443,
    X * 0.602,
    Y * 0.257,
    Z * 0.191,
    rock,
    group("Root"),
    35,
    16,
    (0.219, 0.493),
)
for tag, (a, k, b, j, s) in legs.items():
    w = group(tag + ".Foot")
    for p, q, part, size in [(a, k, tag, 0.121), (k, b, tag + ".Lower", 0.096)]:
        d = (q - p).normalized()
        u = d.cross(X).normalized()
        for i in range(3):
            center = p.lerp(q, (i + 0.31) / 3)
            rad = size * (1.05 - 0.079 * i)
            oval(
                center,
                X * rad,
                u * rad,
                d * (0.119 if part.endswith(".Lower") and i == 2 else 0.146),
                rock,
                group(part),
                14,
                10,
                (0.25, 0.504),
            )
            for _ in range(13):
                angle = r(0, tau)
                e = X * cos(angle) + u * sin(angle)
                thorn(
                    center + e * rad * 0.91,
                    e * 0.032 + d * 0.043,
                    group(part),
                    0.004,
                    down,
                )
    oval(b, X * 0.114, Y * 0.134, Z * 0.091, rock, w, 18, 10, (0.229, 0.517))
    for l in (-1, 0, 1):
        p = b + X * l * 0.061 + Y * s * 0.055
        tube(
            lambda t: p
            + V((l * 0.037 * t, s * (0.126 - 0.017 * abs(l)) * t, -0.081 * t**2)),
            lambda t: 0.039 * (1 - 0.924 * t),
            w,
            horn,
            9,
            7,
        )
oval(head, X * 0.167, Y * 0.218, Z * 0.157, rock, group("Head"), 26, 16, (0.353, 0.494))
for j in range(7):
    p = head + F * (0.072 + 0.023 * j) + Z * (0.128 - 0.012 * j)
    tube(
        lambda t: p
        + X * (0.123 * (1 - j * 0.058) * (2 * t - 1))
        - Z * 0.076 * (2 * t - 1) ** 2,
        0.009,
        group("Head"),
        horn,
        12,
        5,
    )
for s in (-1, 1):
    p = head + X * 0.115 * s + F * 0.126 + Z * 0.029
    for j in range(3):
        eye = p + V((s * 0.013 * j, 0.029 * j, 0.016 * j))
        oval(eye, X * 0.026, Y * 0.029, Z * 0.025, pitch, group("Head"), 10, 7)
        oval(
            eye + V((s * 0.013, -0.017, 0.005)),
            X * 0.011,
            Y * 0.013,
            Z * 0.012,
            amber,
            group("Head"),
            9,
            6,
        )
    tube(
        lambda t: head
        + V(
            (
                s * (0.086 + 0.079 * sin(pi * t) - 0.056 * t**3),
                -0.312 * t,
                -0.063 + 0.052 * t**3,
            )
        ),
        lambda t: 0.059 * (1 - 0.946 * t),
        group(f"Fang.{s}"),
        horn,
        23,
        10,
    )
h.finish("Cairn Maggot")


def pose(name, t, p, key, beat):
    lunge = beat("Attack", 0.30, 44 / 86, 0.54, 0.83)
    wind = beat("Attack", 0, 0.29, 0.3, 0.48)
    hit = beat("Hit", 0, 0.26, 0.27, 1)
    win = beat("Victory", 0.14, 0.47, 0.67, 1)
    lose = beat("Yield", 0.1, 0.79)
    walk = float(name == "Move")
    pulse = sin(p) * (0.019 if name == "Idle" else 0.012)
    shift = Z * (0.008 * sin(2 * p) - 0.036 * wind - 0.051 * hit - 0.097 * lose) + F * (
        0.046 * lunge - 0.046 * wind
    )
    key("Root", Q(), shift)
    for tag, (a, k, b, j, s) in legs.items():
        ph = p + j * pi + (0.0 if s > 0 else pi)
        target = (
            b
            + walk * (F * 0.097 * sin(ph) + Z * 0.094 * max(0, cos(ph)) ** 2)
            + X * (j - 1.5) * 0.037 * lose
        )
        q, v, e = h.solve(a, k, b, a + shift, target, k - a)
        key(tag, q, e)
        key(tag + ".Lower", q.inverted() @ v)
        key(tag + ".Foot", v.inverted())
    # Travel down the coil is delayed at the mandibles. Ring centers remain on
    # the same arc except for the elastic give of the recessed throat.
    points = []
    for i, c in enumerate(centers):
        u = i / N
        q = Q(Y, u * (pulse + 0.074 * wind - 0.16 * hit + 0.172 * lose))
        rest = Z * 0.55 + q @ (c - Z * 0.55)
        rest += Z * (0.028 * sin(2 * p - 4 * u) * u**2 - 0.234 * lose * u)
        rest += F * (0.043 * sin(p - 6 * u) * u - 0.183 * wind * u**2 + 0.09 * win * u)
        f = max(0, (i - 9) / 10)
        # The inner whorl springs from the high point toward the lane.
        extended = centers[9].lerp(V((0, -1.643, 0.685)), f) + Z * 0.107 * sin(pi * f)
        reach = beat(
            "Attack",
            0.262 + 0.062 * f,
            0.471 + 0.04 * f,
            0.53 + 0.051 * f,
            0.796 + 0.091 * f,
        ) * ease(f * 4)
        points.append(rest.lerp(extended, reach) + Z * (0.36 * win * f**2))
    for i, c in enumerate(centers):
        a, b = max(i - 1, 0), min(i + 1, N)
        rot = (centers[b] - centers[a]).rotation_difference(points[b] - points[a])
        key(f"Plate.{i}", rot, points[i] - c)
    q = Q(
        Z, 0.089 * sin(p) + 0.126 * wind - 0.244 * hit + 0.046 * walk * sin(2 * p)
    ) @ Q(X, -0.203 * win + 0.13 * lose)
    key("Head", q, points[-1] - centers[-1] + F * 0.011 * lunge)
    for s in (-1, 1):
        key(
            f"Fang.{s}",
            Q(
                Z,
                s
                * (
                    0.054 * sin(p)
                    + 0.396 * beat("Attack", 0.12, 0.39, 0.41, 44 / 86)
                    + 0.32 * win
                    + 0.138 * hit
                ),
            ),
        )
    for i, c in enumerate(tail):
        f = i / 4
        q = Q(Z, f * (0.096 * sin(p - 1.8 * f) + 0.153 * hit + 0.127 * win)) @ Q(
            X, 0.051 * sin(p - 2 * f) * f
        )
        key(
            f"Barb.{i}",
            q,
            X * 0.081 * f * sin(p - 1.5 * f)
            + Z
            * f
            * (0.014 * sin(p) + 0.21 * wind + 0.194 * win + 0.078 * hit + 0.112 * lose),
        )


bake(rig, (108, 40, 86, 24, 88, 70), pose)
