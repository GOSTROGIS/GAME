"""Reliquary • Lacquer Centipede. Blender -- original.glb model.glb."""

import sys, bpy
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

src, out = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
old = bpy.data.objects["Lacquer Centipede"]
rig = old.find_armature()
assert "Ring21" in rig.data.bones
bpy.data.objects.remove(old, do_unlink=True)
rig.animation_data_clear()
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
import harbor_mesh as shell
from harbor_mesh import (
    P,
    grid,
    oval,
    tube,
    bead,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    solve,
    ink,
    umber,
    bronze,
    gold,
    jet,
    shine,
)

art = Path(__file__).resolve().parents[3]
front = shell.front = paint(
    "Reliquary", art / "site/infirmary/procession/lacquer_centipede.webp"
)
enamel = paint(
    "Enamel", art / "tools/gallery/saint-beast-studio/surface/lacquer_centipede.png"
)
for m, r, g in [(enamel, 0.416, 0.283), (front, 0.385, 0.185)]:
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = r
    bs.inputs["Metallic"].default_value = g
shell.rig = rig
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = shell.bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Body":
        bones.remove(b)
bones["Body"].name = "Root"
turn = Q(Z, -38 * pi / 180)
R = shell.R = turn @ X
F = shell.F = turn @ -Y
sides = (-1, 1)
amber = material("Lac", (0.149, 0.046, 0.023))
brass = material("Hammered thimbles", (0.586, 0.308, 0.094))
pearl = material("Opal", (0.635, 0.491, 0.442))
for m in [amber, brass, pearl]:
    m.metallic = 0.56
    m.roughness = 0.288


# Each ring follows its own tangent. Keep the front centered on the bite path.
def spine(i):
    t = i / 15
    x = 0.37 * sin(tau * t) * sin(pi * t)
    return P(x, 1.625 - 0.218 * i, 0.265 + 0.014 * sin(0.87 * i) - 0.052 * t**4)


def plate(i):
    return f"Ring{i:02}"


def size(i):
    return 0.96 + 0.082 * sin(0.37 * i) - 0.284 * (i / 15) ** 6


head = spine(0) + F * 0.172
shell.root_at(P(0, 0, 0.24), head)
limbs = {}
centers = []
for i in range(16):
    c = spine(i)
    a = (spine(i - 0.1) - spine(i + 0.1)).normalized()
    a.z = 0
    a.normalize()
    r = Z.cross(a)
    centers.append((c, r, a))
    joint(plate(i), c, c + a * 0.114, "Root")
    for s in sides:
        # Let the inside feet run a shorter arc than the outer feet.
        k = size(i)
        p = c + r * (s * 0.151 * k)
        knee = p + r * s * 0.168 * k + Z * 0.044 * k + a * 0.016
        h = (
            R * ((0.423 + 0.048 * k) * s)
            + c
            + 0.38 * (r - R) * (0.459 * s)
            + F * (0.048 * cos(i * pi / 15))
        )
        h.z = 0.071
        n = f"Step.{i:02}.{s}"
        joint(n, p, knee, plate(i))
        joint(n + ".Shin", knee, h, n)
        joint(n + ".Foot", h, h + Z * 0.063, n + ".Shin")
        limbs[i, s] = (n, p, knee, h)
skull = group("Head")


def side(s):
    return "L" if s < 0 else "R"


for s in sides:
    p = head + P(0.096 * s, 0.106, -0.021)
    joint("Jaw." + side(s), p, p + F * 0.148, "Head")
    b = head + P(0.13 * s, 0.098, 0.032)
    joint("Whisker." + side(s), b, b + P(0.192 * s, 0.22, 0.016), "Head")
    joint(
        "Curl." + side(s),
        b + P(0.192 * s, 0.22, 0.016),
        b + P(0.26 * s, 0.488, -0.108),
        "Whisker." + side(s),
    )
shell.sculpt()
# Gilt scallops overlap the membrane across the full length of each ring.
for i, (c, r, a) in enumerate(centers):
    k = size(i)
    w = group(plate(i))
    oval(c - Z * 0.025, r * 0.178 * k, -a * 0.178, Z * 0.124 * k, umber, w, 14, 7)

    def platepoint(t, v):
        b = 4.63 * (v - 0.5)
        m = k * (0.97 + 0.102 * sin(t * pi) - 0.076 * t * t)
        return (
            c
            + r * (0.203 * m * sin(b))
            + a * ((t - 0.5) * 0.285 + 0.034 * cos(3 * b) - 0.03 * cos(b))
            + Z * (0.187 * m * cos(b) + 0.013 * t)
        )

    def cut(t, v):
        return platepoint(t, v), w, (v, t)

    grid(9, 22, cut, enamel, True)
    for edge in (0.012, 0.974):
        tube(
            lambda v: platepoint(edge, v),
            0.006,
            w,
            brass if edge < 0.5 else bronze,
            28,
            5,
        )
    for s in sides:
        # Pale opal flank inset, sampled from the vaulted stripe on the painting.
        def inset(t, v):
            q = 0.272 + 0.112 * (2 * v - 1) * sin(pi * t) ** 0.62
            return (
                platepoint(t, 0.5 + s * q) + r * s * 0.009,
                w,
                ((314 + 26 * v) / 640, 1 - (260 + 27 * t) / 640),
            )

        grid(6, 8, inset, front, s == 1)
        for u in sides:
            tube(lambda t: inset(t, 0.5 + 0.5 * u)[0], 0.004, w, gold, 9, 4)
        tube(
            lambda t: platepoint(
                t, 0.5 + s * (0.048 + 0.11 * abs(t - 0.5) + 0.009 * sin(10 * t))
            ),
            0.003,
            w,
            brass,
            10,
            4,
        )
        bead(platepoint(0.53, 0.5 + s * 0.053), 0.009, w, brass)
for s in sides:
    p = spine(15) + P(s * 0.089, -0.055, 0.001)
    tube(
        lambda t: p + P(s * 0.143 * t, -0.314 * t, 0.064 * t * t - 0.036 * sin(t * pi)),
        lambda t: 0.057 * (1 - t) + 0.002,
        group(plate(15)),
        enamel,
        14,
        8,
    )
# Edda Key's corridor. Shape each foot as a flared, punched thimble.
for (i, s), (n, p, k, h) in limbs.items():
    thigh, shin, shoe = [group(n + suffix) for suffix in ("", ".Shin", ".Foot")]
    r = centers[i][1] * s
    oval(p + r * 0.029, r * 0.069, F * 0.059, Z * 0.066, enamel, thigh, 9, 5)
    tube(
        lambda t: p.lerp(k, t) + Z * 0.018 * sin(pi * t),
        lambda t: 0.034 - 0.011 * t + 0.003 * sin(5 * pi * t),
        thigh,
        front,
        7,
        7,
        lambda t, v: ((374 + 33 * t) / 640, 1 - (419 + 9 * v) / 640),
    )
    oval(k, R * 0.034, -F * 0.03, Z * 0.031, bronze, shin, 8, 4)
    tube(
        lambda t: k.lerp(h, t) + Z * 0.042 * sin(pi * t),
        lambda t: 0.017 + 0.006 * abs(cos(t * 2.5 * pi)),
        shin,
        enamel,
        9,
        6,
    )
    for j in [0.16, 0.68]:
        bead(k.lerp(h, j) + Z * 0.042 * sin(pi * j), 0.023, shin, brass)

    def bell(t, v):
        z, d = profile(
            [
                (0, 0.044),
                (0.004, 0.049),
                (0.01, 0.044),
                (0.069, 0.032),
                (0.082, 0.027),
                (0.086, 0.001),
            ],
            t,
        )
        return h + Z * (z - 0.071) + (R * cos(tau * v) - F * sin(tau * v)) * d

    grid(9, 10, lambda t, v: (bell(t, v), shoe, (v, t)), brass)
    for j in range(8):
        for t in (0.47, 0.595):
            v = (j + (0.5 if t > 0.5 else 0)) / 8
            o = bell(t, v)
            u = R * cos(tau * v) - F * sin(tau * v)
            oval(o, u * 0.002, Z.cross(u) * 0.005, Z * 0.006, bronze, shoe, 4, 2)
    tube(lambda v: bell(0.28, v), 0.0035, shoe, gold, 12, 4)
# Pearly brow, scalloped eye shields and a dark serrated mouth.
oval(head, R * 0.171, -F * 0.193, Z * 0.145, enamel, skull, 24, 16)
oval(head + P(0, 0.126, -0.058), R * 0.111, -F * 0.107, Z * 0.083, ink, skull)


def brow(t, v):
    b = (v - 0.5) * 2
    width = 0.157 * (1 - 0.86 * t**3)
    return head + P(
        b * width,
        -0.101 + 0.349 * t - 0.053 * b * b,
        0.164 - 0.186 * t**4 - 0.068 * b * b + 0.012 * cos(pi * b),
    )


grid(
    14,
    18,
    lambda t, v: (brow(t, v), skull, ((196 + 43 * v) / 640, 1 - (423 + 90 * t) / 640)),
    front,
    True,
)
for s in sides:
    tube(
        lambda t: brow(t, (s + 1) * 0.5),
        lambda t: 0.006 + 0.002 * sin(t * 18),
        skull,
        brass,
        22,
        6,
    )
    tube(lambda t: brow(t, 0.5 + s * 0.386 * (1 - t)), 0.0035, skull, gold, 16, 4)
    for j in range(8):
        bead(brow(j / 9 + 0.088, 0.5 + s * 0.43), 0.005, skull, brass)
    p = head + P(0.126 * s, 0.111, 0.046)
    oval(p, R * 0.051, -F * 0.068, Z * 0.045, enamel, skull)
    tube(
        lambda t: p
        + P(s * (0.027 + 0.026 * t), 0.067 - 0.142 * t, 0.014 + 0.023 * sin(t * pi)),
        0.008,
        skull,
        brass,
        16,
        6,
    )
    for j in range(4):
        o = p + P(s * (0.021 + 0.032 * sin(0.68 * j)), 0.058 - 0.031 * j, 0.009)
        rad = 0.021 - 0.002 * j
        oval(o, R * rad, -F * rad, Z * rad, jet, skull, 11, 7)
        bead(o + P(s * 0.51, 0.68, 0.51) * rad, 0.0048, skull, shine)
    jaw = group("Jaw." + side(s))
    c = head + P(0.096 * s, 0.106, -0.021)

    def hook(t):
        return c + P(
            s * (0.064 * sin(pi * t) - 0.081 * t),
            0.225 * t,
            -0.061 * t - 0.03 * sin(pi * t),
        )

    tube(hook, lambda t: 0.047 * (1 - t**1.23) + 0.0015, jaw, enamel, 21, 11)
    for j in range(6):
        u = 0.36 + 0.09 * j
        shell.thorn(hook(u), P(-s * 0.044, 0.018, -0.003), 0.019 * (1 - u), jaw, brass)
    for j in range(2):
        tube(
            lambda t: head
            + P(
                s * (0.032 + j * 0.042 + 0.052 * sin(pi * t)),
                0.128 + t * (0.17 + j * 0.044),
                -0.088 - 0.092 * t - 0.02 * sin(pi * t),
            ),
            lambda t: 0.017 * (1 - t) + 0.002,
            jaw,
            bronze,
            14,
            6,
        )
    b = head + P(0.13 * s, 0.098, 0.032)

    def feeler(t):
        return b + path(
            [
                P(0, 0, 0),
                P(0.107 * s, 0.067, 0.013),
                P(0.192 * s, 0.22, 0.016),
                P(0.26 * s, 0.488, -0.108),
                P(0.177 * s, 0.65, -0.131),
            ],
            t,
        )

    def whisk(t):
        return mix(
            "Whisker." + side(s), "Curl." + side(s), shell.ease((t - 0.42) / 0.17)
        )

    tube(feeler, lambda t: 0.014 * (1 - t) + 0.0017, whisk, enamel, 40, 7)
    for j in range(24):
        u = (j + 1) / 25
        bead(
            feeler(u),
            (0.024 if j in (8, 12, 15) else 0.017) * (1 - u * 0.879),
            whisk(u),
            pearl if j in (8, 12, 15) else brass,
        )
    # Surround the ocelli with overlapping metalwork and serrate the lip.
    tube(
        lambda t: p
        + P(
            s * (0.021 + 0.034 * sin(pi * t)),
            0.067 - 0.143 * t,
            -0.012 - 0.017 * sin(t * pi),
        ),
        0.005,
        skull,
        gold,
        16,
        5,
    )
    for j in range(3):
        tube(
            lambda t: head
            + P(
                s * (0.048 + 0.013 * j + 0.074 * t),
                0.184 - 0.012 * j - 0.062 * t * t,
                0.004 + 0.022 * j + 0.062 * t,
            ),
            0.0038,
            skull,
            gold,
            12,
            4,
        )
    for j in range(4):
        d = head + P(s * (0.009 + 0.019 * j), 0.233 - 0.025 * j / 4, -0.038 + 0.009 * j)
        shell.thorn(
            d, P(s * 0.003, 0.02, -0.048 - 0.012 * cos(j)), 0.011, skull, bronze
        )
    tube(
        lambda t: head
        + P(s * (0.005 + 0.073 * t), 0.231 - 0.022 * t * t, -0.041 + 0.034 * t),
        0.008,
        skull,
        amber,
        12,
        5,
    )
shell.finish("Lacquer Centipede")


# The first six rings can rear above the floor. Integrate the successive
# tangents from a planted middle ring so the enamel overlaps during the bow.
def pose(name, t, phase, key, beat):
    gait = name == "Move"
    wait = name == "Idle"
    parade = name == "Victory"
    draw = beat("Attack", 0, 0.455, 0.482, 43 / 68)
    snap = beat("Attack", 0.46, 43 / 68, 43 / 68, 0.918)
    pinch = beat("Attack", 0.524, 43 / 68, 0.71, 0.945)
    flinch = beat("Hit", 0, 0.17, 0.28, 0.86)
    recover = beat("Hit", 0.21, 0.61, 0.64, 1)
    display = beat("Victory", 0, 0.284, 0.693, 0.942)
    tap = beat("Victory", 0.256, 0.39, 0.395, 0.488) + beat(
        "Victory", 0.51, 0.592, 0.61, 0.707
    )
    sink = beat("Yield", 0.07, 0.666)
    curl = beat("Yield", 0.24, 0.96)
    breathe = sin(phase) * wait
    bow = (
        0.932 * draw
        + 1.04 * display
        - 0.343 * tap
        + 0.227 * flinch
        - 0.112 * recover
        + 0.036 * breathe
    )
    key("Root")
    shifts = {}
    rots = {}
    for i in range(15, -1, -1):
        c, r, a = centers[i]
        rise = max(0, 1 - i / 6)
        lean = sin(phase * 2 - i * 0.59) * gait
        sway = sin(phase - i * 0.428) * wait
        yaw = (
            0.27 * flinch
            - 0.178 * recover
            + 0.241 * display * sin(phase * 2)
            + 0.392 * curl
        )
        wave = 0.018 * lean + 0.006 * sway
        q = Q(Z, yaw * rise + 0.046 * lean + 0.016 * sway) @ Q(r, -bow * rise)
        rots[i] = q
        shift = P(wave, 0.0, 0.014 * lean + 0.005 * sway)
        if i < 6:
            d = c - centers[i + 1][0]
            # Avoid stretching the sixth socket when the forelegs sweep off the ground.
            shift += q.slerp(rots[i + 1], 0.5) @ d - d + shifts[i + 1] - prev
            shift += F * (0.041 * snap - 0.008 * flinch) + Z * (0.009 * snap)
        prev = P(wave, 0, 0.014 * lean + 0.005 * sway)
        shift -= Z * sink * (0.079 - 0.019 * (i / 15) ** 2) if i >= 6 else Z * 0
        shifts[i] = shift
        key(plate(i), q, shift)
        for s in sides:
            n, p, k, h = limbs[i, s]
            o = c + shift + q @ (p - c)
            foot = h.copy()
            if gait:
                # Offset the two rows by half a beat. Stance sweeps backwards at
                # constant speed. Swing lifts and advances the bell in an arch.
                u = (t * 2 - i * 0.146 + 0.5 * (s > 0)) % 1
                swing = max(0, (u - 0.593) / 0.407)
                foot += F * (
                    0.055 - 0.11 * min(1, u / 0.593) + 0.11 * shell.ease(swing)
                ) + Z * (0.058 * sin(swing * pi) ** 2)
            lift = shell.ease(rise * 1.88) * (draw + display - 0.324 * tap)
            if i < 6:
                foot += lift * (
                    c + shift + q @ (h - c) - h + P(s * 0.035, 0.067, 0.064)
                )
                foot += snap * (F * (0.245 * rise) + Z * (0.045 * rise))
            if name == "Hit" or name == "Yield":
                foot += (
                    R * s * 0.029 * sink
                    + (shift - Z * shift.z)
                    + (q @ (h - c) - (h - c)).xy.to_3d()
                    * (0.86 if name == "Yield" else 0.72)
                )
            # When a free bell reaches its limit, carry it with the lifted socket.
            if lift > 0 or name == "Hit":
                delta = foot - o
                reach = (p - k).length + (k - h).length - 0.00001
                if delta.length > reach:
                    foot = o + reach * delta.normalized()
            thigh, calf, extra = solve(p, k, h, o, foot, q @ (k - p))
            key(n, q.inverted() @ thigh, q.inverted() @ extra)
            key(n + ".Shin", thigh.inverted() @ calf)
            key(n + ".Foot", calf.inverted() @ Q(R, -lift * 0.41))
    neck = rots[0]
    tilt = (
        -0.025 * breathe
        + 0.042 * sin(phase * 2) * gait
        + 0.491 * draw
        + 0.59 * display
        - 0.21 * flinch
        - 0.015 * sink
        + 0.083 * snap
    )
    headrot = Q(Z, 0.112 * breathe + 0.141 * flinch - 0.184 * curl) @ Q(R, tilt)
    key(
        "Head", neck @ headrot, shifts[0] + neck @ (head - spine(0)) - (head - spine(0))
    )
    for s in sides:
        alert = sin(phase * 2 + 0.6 * s) * (wait + gait)
        gape = (
            0.736 * draw
            - 0.094 * pinch
            + 0.442 * flinch
            + 0.41 * display
            + 0.044 * alert
            + 0.105 * curl
        )
        key("Jaw." + side(s), Q(Z, s * gape))
        sweep = (
            0.321
            + 0.109 * alert
            + 0.23 * draw
            + 1.11 * snap
            + 0.42 * flinch
            + 0.66 * tap
            + 0.76 * curl
        )
        key(
            "Whisker." + side(s),
            Q(Z, s * sweep)
            @ Q(R, -0.093 * alert - 0.32 * draw - 0.152 * display - 0.21 * flinch),
        )
        key(
            "Curl." + side(s),
            Q(
                Z,
                s
                * (
                    0.5 * snap
                    + 0.22 * draw
                    + 0.28 * display
                    + 0.227 * curl
                    + 0.095 * alert
                ),
            )
            @ Q(R, 0.145 * alert + 0.135 * draw - 0.087 * curl),
        )


bake(rig, (96, 36, 68, 22, 80, 62), pose)
