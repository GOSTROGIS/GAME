"""Crypt Assembler • Ossuary vermin. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Crypt Assembler", bpy.data.armatures.new("Build a Better Body")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(6092)
rand = rng.uniform
root = V((0, 0, 0.897))
bones["Root"].head = root
bones["Root"].tail = root + 0.12 * Z
head = root + 0.21 * F + 0.024 * Z
joint("Head", head, head + 0.221 * F, "Root")
jaw = head + 0.089 * F - 0.054 * Z
joint("Jaw", jaw, jaw + 0.097 * F, "Head")
crown = root + 0.742 * Z + 0.081 * Y
joint("Crown", root + 0.144 * Z, crown, "Root")
pivot = root + 0.108 * Z
trays = {}
for s in sides:
    top = pivot + 1.096 * s * X + 0.25 * Z
    pan = top - 0.362 * Z
    joint(f"Boom.{s}", pivot, top, "Root")
    joint(f"Tray.{s}", top, pan, f"Boom.{s}")
    trays[s] = pan
arm = root + 0.201 * F - 0.116 * Z
sieve = arm + 0.84 * F - 0.446 * Z
joint("Scoop", arm, sieve, "Root")
joint("Sieve", sieve, sieve + 0.132 * Z, "Scoop")
pads = {}
for i in range(6):
    a = ([36, 123, 157, 203, 237, 324][i]) * pi / 180
    out = sin(a) * X - cos(a) * Y
    start = root + 0.161 * out - 0.087 * Z
    bend = out * 0.832 + 0.663 * Z
    tip = out * 1.598 + 0.0503 * Z
    pads[i] = start, bend, tip
    joint(f"Leg.{i}", start, bend, "Root")
    joint(f"Shin.{i}", bend, tip, f"Leg.{i}")
    joint(f"Foot.{i}", tip, tip + 0.101 * out, f"Shin.{i}")
cargo = []
for i in range(7):
    p = (
        sieve
        + 0.173 * sin(i * 2.4) * X
        + 0.137 * cos(i * 2.4) * Y
        + (0.031 + i * 0.009) * Z
    )
    cargo.append(p)
    joint(f"Lot.{i}", p, p + 0.088 * Z, "Sieve")
for i in range(8):
    p = root + 0.329 * V((sin(tau * i / 8), cos(tau * i / 8), (-1) ** i * 0.287))
    joint(f"Carapace.{i}", p, p + 0.081 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Scalloped scales",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/ossuary-vermin/crypt-assembler-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.582
shader.inputs["Specular IOR Level"].default_value = 0.244


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


iron = finish("Gallery iron", (0.083, 0.067, 0.051), 0.736, 0.426)
brass = finish("Aged brass", (0.327, 0.208, 0.103), 0.768, 0.414)
silver = finish("Mortuary enamel", (0.249, 0.201, 0.149), 0.514, 0.367)
bone = finish("Ivory", (0.631, 0.465, 0.28), 0.038, 0.53)
angle = finish("Bone letter", (0.836, 0.683, 0.463), 0.101, 0.456)
black = finish("Socket", (0.007, 0.005, 0.002), 0.097, 0.481)
fire = finish("Ossuary fire", (0.966, 0.432, 0.122), 0.124, 0.411, 1.486)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.567,
    0.201,
    0.003,
    1,
)


def uv(x, y):
    return (x / 684, 1 - y / 456)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def joint_ball(c, r, w, m):
    oval(c, X * r, Y * r, Z * r, m, w, 10, 6)


def rail(a, b, r, w, m):
    tube(lambda t: a.lerp(b, t), r, w, m, 2, 7)


def rod(a, b, r, w):
    # A dark core runs between paired slender flanges. Turned ferrules mark the ends.
    d = b - a
    axis = d.normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    rail(a, b, r, w, iron)
    for s in sides:
        off = s * r * 0.91 * u
        rail(a + off, b + off, 0.412 * r, w, brass)
    for t in [0.089, 0.921]:
        ring(a + t * d, r * 1.346 * u, r * 1.346 * v, r * 0.334, w, silver, 11, 5)


def ossicle(c, d, r, w):
    u = d.normalized().orthogonal().normalized()
    tube(
        lambda t: c + d * (t - 0.5),
        lambda t: r * (0.61 + 0.411 * (2 * t - 1) ** 2),
        w,
        bone,
        5,
        5,
    )
    for s in sides:
        for k in sides:
            bead(c + d * 0.47 * s + u * r * 0.709 * k, r * 1.17, w, bone)


def mandible(c, r, w, q=Q()):
    x, y, z = q @ X * r, q @ F * r, q @ Z * r

    def curve(t):
        a = (t - 0.5) * pi * 1.087
        return c + x * sin(a) + y * (cos(a) - 0.381) + z * (0.302 - 0.303 * cos(a))

    tube(curve, lambda t: r * (0.163 + 0.052 * cos(t * tau)), w, bone, 22, 6)
    for i in range(11):
        p = curve(0.133 + 0.0734 * i)
        oval(
            p + 0.176 * z,
            0.091 * x,
            0.091 * y,
            (0.153 + 0.044 * cos(i * 4)) * z,
            angle,
            w,
            5,
            3,
        )
    for t in [0, 1]:
        p = curve(t)
        oval(p + 0.212 * z, 0.142 * x, 0.164 * y, 0.376 * z, bone, w, 7, 5)


def skull(c, r, w, q=Q(), alive=False):
    x, y, z = q @ X * r, q @ F * r, q @ Z * r
    # A tapered zygomatic arch carries paired socket lips. Crown tesserae
    # catch the light over the mottled painted bone.
    oval(c + 0.153 * z, 0.974 * x, 1.025 * y, 0.969 * z, panel, w, 19, 11, uv(344, 44))
    oval(c + 0.552 * y - 0.241 * z, 0.786 * x, 0.498 * y, 0.572 * z, bone, w, 14, 8)
    for s in sides:
        e = c + s * 0.405 * x + 0.933 * y - 0.068 * z
        oval(e, 0.308 * x, 0.147 * y, 0.314 * z, black, w, 13, 8)
        ring(
            e + 0.033 * y, 0.313 * x - s * 0.051 * z, 0.309 * z, 0.071 * r, w, bone, 14
        )
        if alive:
            joint_ball(e + 0.15 * y, 0.079 * r, w, fire)
        arc(
            [
                e - s * 0.333 * x + 0.244 * z,
                e + s * 0.08 * x + 0.376 * z,
                e + s * 0.33 * x + 0.219 * z,
            ],
            0.073 * r,
            w,
            silver,
            7,
            5,
        )
        p = c + s * 0.116 * x + 1.029 * y - 0.451 * z
        oval(p, 0.094 * x, 0.083 * y, 0.166 * z - s * 0.06 * x, black, w, 8, 5)
        for i in range(4):
            p = c + s * (0.079 + 0.163 * i) * x + (0.894 - 0.025 * i * i) * y
            oval(p - 0.746 * z, 0.094 * x, 0.139 * y, 0.197 * z, angle, w, 6, 4)
    for i in range(2):
        for j in range(8):
            a = (j + 0.5 * i) * tau / 8
            v = x * sin(a) + y * cos(a)
            u = x * cos(a) - y * sin(a)
            p = c + v * (0.797 - 0.367 * i) + z * (0.737 + 0.277 * i)
            oval(
                p,
                (0.348 - 0.127 * i) * u,
                0.266 * (v - 0.691 * z),
                0.083 * (z + v),
                brass if j % 3 == 0 else silver,
                w,
                7,
                4,
            )


R = group("Root")
H = group("Head")
oval(root, 0.328 * X, 0.351 * Y, 0.271 * Z, iron, R, 24, 12)
ring(root, 0.344 * X, 0.352 * Y, 0.039, R, brass)
for i in range(8):
    q = Q(Z, (4 - i) * tau / 8)
    p = root + 0.329 * V((sin(tau * i / 8), cos(tau * i / 8), (-1) ** i * 0.287))
    shell = group(f"Carapace.{i}")
    if i != 4:
        skull(p, 0.143, shell, q)
    ring(p, q @ X * 0.136, 0.157 * Z, 0.011, shell, brass)
skull(head + 0.115 * F, 0.173, H, Q(X, -0.128), True)
mandible(jaw + 0.12 * F - 0.139 * Z, 0.107, group("Jaw"))
for s in sides:
    rod(
        jaw + s * 0.084 * X,
        jaw + 0.072 * F - 0.112 * Z + 0.108 * s * X,
        0.015,
        group("Jaw"),
    )


def pan(c, r, w, mark):
    # Flared cage walls and an open lip expose the load in every tray.
    oval(c, r * 0.911 * X, r * 0.911 * Y, 0.042 * Z, iron, w, 33, 7)
    for z, f in [(0, 0.881), (0.068, 0.959), (0.135, 1)]:
        ring(
            c + z * Z, r * f * X, r * f * Y, 0.018, w, brass if z != 0.068 else iron, 36
        )
    for j in range(14):
        a = tau * j / 14
        u = X * sin(a) - Y * cos(a)
        v = X * cos(a) + Y * sin(a)
        p = c + r * 0.876 * u
        q = c + r * u + 0.144 * Z
        rail(p, q, 0.016, w, silver)
        bead(q, 0.024, w, brass)
        rail(p, q - 0.323 * r * v, 0.009, w, iron)
    # The round, triangular, square and tapered plaques are different
    # solid silhouettes, with their dark backs and raised borders.
    p = c + r * F + 0.069 * Z
    if mark == 0:
        poly = [
            (0.122 * sin(tau * j / 20), 0.122 * cos(tau * j / 20)) for j in range(20)
        ]
    elif mark == -1:
        poly = [(-0.115, -0.073), (0, 0.124), (0.115, -0.073)]
    elif mark == 1:
        poly = [(-0.083, -0.083), (-0.083, 0.083), (0.083, 0.083), (0.083, -0.083)]
    else:
        poly = [(-0.052, -0.112), (-0.104, 0.076), (0.104, 0.076), (0.052, -0.112)]
    for i, (a, b) in enumerate(poly):
        d, e = poly[(i + 1) % len(poly)]
        m = a * X + b * Z
        n = d * X + e * Z
        rail(p + m + 0.029 * F, p + n + 0.029 * F, 0.011, w, brass)
        for off, mat in [(0, iron), (0.028, angle)]:
            grid(
                1,
                1,
                lambda t, u: (p + off * F + t * m.lerp(n, u), w, uv(340, 117)),
                mat,
                off == 0,
            )
        grid(
            1,
            1,
            lambda t, u: (p + 0.028 * t * F + m.lerp(n, u), w, uv(340, 117)),
            brass,
            True,
        )


C = group("Crown")
rod(root + 0.151 * Z, crown, 0.061, C)
for i in range(4):
    radial = V((sin(i * pi / 2), cos(i * pi / 2), 0))
    rod(crown - 0.272 * Z, crown + radial * 0.413, 0.017, C)
pan(crown, 0.539, C, 0)
for i in range(11):
    a = i * tau / 11
    skull(
        crown + 0.387 * (sin(a) * X - cos(a) * Y) + 0.178 * Z,
        0.102,
        C,
        Q(Z, 0.502 * sin(a)) @ Q(X, -0.414),
    )
for i in range(5):
    a = i * tau / 5
    skull(
        crown + 0.185 * (sin(a) * X - cos(a) * Y) + 0.249 * Z,
        0.105,
        C,
        Q(Z, rand(-0.431, 0.431)) @ Q(X, -0.356),
    )
skull(crown + 0.312 * Z, 0.118, C, Q(X, -0.303))
for s in sides:
    c = trays[s]
    w = group(f"Tray.{s}")
    b = group(f"Boom.{s}")
    top = c + 0.362 * Z
    rod(pivot, top, 0.023, b)
    rod(pivot + 0.043 * Y, top + 0.043 * Y, 0.018, b)
    joint_ball(top, 0.051, b, brass)
    for i in range(3):
        a = tau * i / 3
        rod(top, c + 0.328 * (sin(a) * X + cos(a) * Y) + 0.141 * Z, 0.011, w)
    pan(c, 0.354, w, s)
    if s == -1:
        for i in range(8):
            a = i * tau / 8
            mandible(
                c
                + 0.211 * (sin(a) * X + cos(a) * Y)
                + (0.101 + 0.027 * sin(a * 4)) * Z,
                0.089,
                w,
                Q(Z, -a * 0.37) @ Q(X, 0.181),
            )
        mandible(c + 0.211 * Z, 0.121, w, Q(Z, 0.521))
    else:
        for i in range(42):
            a = 2.39996 * i
            p = (
                c
                + 0.211 * sqrt(i / 42) * (sin(a) * X + cos(a) * Y)
                + (0.181 - 0.105 * i / 42) * Z
            )
            ossicle(
                p, 0.164 * V((cos(3 * a), sin(3 * a), rand(-0.432, 0.321))), 0.014, w
            )
for s in sides:
    rod(arm + s * 0.083 * X, sieve + s * 0.083 * X, 0.024, group("Scoop"))
    joint_ball(arm + s * 0.083 * X, 0.048, R, brass)
    rod(sieve, sieve + 0.258 * s * X, 0.019, group("Sieve"))
pan(sieve, 0.452, group("Sieve"), 2)
for i in range(12):
    a = i * tau / 12
    ossicle(
        sieve + 0.314 * (sin(a) * X + cos(a) * Y) + 0.079 * Z,
        0.172 * V((cos(a), -sin(a), rand(-0.401, 0.364))),
        0.022,
        group("Sieve"),
    )
for i, c in enumerate(cargo):
    w = group(f"Lot.{i}")
    if i == 6:
        skull(c + 0.094 * Z, 0.112, w, Q(Z, 0.271) @ Q(X, -0.451))
    elif i == 5:
        mandible(c + 0.049 * Z, 0.117, w)
    else:
        ossicle(c, 0.246 * V((sin(i), cos(i), 0.261)), 0.024, w)

for i, (start, bend, tip) in pads.items():
    u = V((tip.x, tip.y, 0)).normalized()
    v = Z.cross(u)
    for part, a, b in [("Leg", start, bend), ("Shin", bend, tip)]:
        w = group(f"{part}.{i}")
        rod(a, b, 0.024, w)
        joint_ball(a, 0.048, w, brass)
        ring(a, 0.057 * u, 0.057 * Z, 0.01, w, silver, 14)
        for j in range(9):
            p = a.lerp(b, 0.087 + 0.103 * j)
            bead(p + 0.026 * Z, 0.012, w, bone)
    w = group(f"Foot.{i}")
    oval(tip, 0.076 * u, 0.038 * v, 0.05 * Z, iron, w, 11, 6)
    for s in sides:
        p = tip + s * 0.021 * v
        arc(
            [p, p + 0.076 * u + 0.011 * Z, p + 0.122 * u - 0.041 * Z],
            lambda t: 0.024 - 0.018 * t,
            w,
            brass,
            8,
        )
mesh.finish("Build a Better Body")
counts = dict(Idle=118, Move=52, Attack=116, Hit=34, Victory=124, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 116, b / 116, c / 116, d / 116)

    step = float(name == "Move")
    tilt = cue(2, 18, 21, 39)
    lift = cue(16, 39, 53, 83)
    strike = cue(41, 58, 60, 79)
    recoil = cue(58, 71, 81, 111)
    hit = beat("Hit", 0, 0.221, 0.28, 0.632)
    returner = beat("Hit", 0.207, 0.531, 0.589, 0.93)
    crownup = beat("Victory", 0.079, 0.287, 0.68, 0.942)
    dance = beat("Victory", 0.313, 0.512, 0.553, 0.791)
    slump = beat("Yield", 0.129, 0.792)
    fold = beat("Yield", 0.266, 0.917)
    sniff = beat("Idle", 0.19, 0.378, 0.539, 0.843)
    breath = sin(p)
    offset = V(
        (
            0.023 * breath + 0.031 * step * cos(p) - 0.117 * hit + 0.046 * returner,
            0.045 * sin(2 * p) + 0.109 * tilt - 0.103 * strike + 0.111 * hit,
            0.019 * breath
            + 0.062 * step * sin(2 * p)
            - 0.068 * tilt
            + 0.091 * lift
            - 0.14 * hit
            + 0.051 * returner
            + 0.114 * crownup
            - 0.201 * slump,
        )
    )
    key("Root", Q(), offset)
    key(
        "Head",
        Q(
            Z,
            0.071 * breath
            + 0.314 * sniff
            + 0.173 * step
            - 0.261 * tilt
            + 0.131 * strike
            + 0.33 * hit
            - 0.276 * dance,
        )
        @ Q(
            X,
            0.033 * cos(p)
            + 0.146 * sniff
            - 0.243 * lift
            + 0.216 * strike
            - 0.311 * crownup
            + 0.491 * fold,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.209
            + 0.151 * sin(p * 3)
            + 0.418 * strike
            + 0.341 * hit
            + 0.181 * dance
            - 0.021 * fold,
        ),
    )
    key(
        "Crown",
        Q(
            Z,
            0.08 * breath
            + 0.117 * sniff
            + 0.204 * lift
            - 0.224 * recoil
            - 0.173 * hit
            + 0.461 * dance,
        )
        @ Q(
            Y,
            0.041 * breath
            + 0.095 * step * cos(p)
            - 0.136 * tilt
            + 0.131 * hit
            - 0.224 * fold,
        )
        @ Q(
            X,
            0.029 * cos(p) - 0.104 * lift + 0.151 * strike - 0.171 * hit + 0.191 * fold,
        ),
    )
    for i, (a, b, c) in pads.items():
        phase = p + i * pi
        travel = V(
            (0, -0.139 * step * cos(phase), 0.114 * step * max(0, sin(phase)) ** 2)
        )
        top, bottom, slide = solve(a, b, c, a + offset, c + travel, Z)
        key(f"Leg.{i}", top, slide)
        key(f"Shin.{i}", top.inverted() @ bottom)
        key(f"Foot.{i}", bottom.inverted())
    for i in range(8):
        a = tau * i / 8
        key(
            f"Carapace.{i}",
            Q(
                Z,
                0.097 * sin(2 * p + a)
                + 0.106 * tilt
                + 0.234 * lift
                - 0.296 * hit
                - 0.108 * fold,
            ),
            V((sin(a), cos(a), 0))
            * (0.026 * sin(3 * p + a) + 0.095 * lift + 0.131 * dance + 0.034 * hit),
        )
    for s in sides:
        swing = Q(
            Y,
            0.092 * breath
            + 0.075 * step * sin(p * 2)
            + 0.231 * tilt
            - 0.285 * lift
            + 0.146 * recoil
            + 0.201 * hit
            - 0.121 * returner
            + 0.152 * dance
            - 0.212 * crownup * s
            + 0.279 * fold * s,
        )
        key(f"Boom.{s}", swing)
        key(
            f"Tray.{s}",
            swing.inverted()
            @ Q(
                X,
                0.041 * sin(2 * p + s)
                + 0.079 * step
                + 0.091 * strike
                - 0.148 * hit
                + 0.131 * crownup
                + 0.164 * fold,
            ),
        )
    armturn = Q(
        X,
        0.021 * cos(p)
        + 0.061 * step * cos(p * 2)
        + 0.079 * tilt
        - 0.44 * lift
        + 0.166 * strike
        - 0.172 * hit
        - 0.417 * crownup
        - 0.237 * fold,
    )
    level = Q(X, 0.041 * sin(p) + 0.114 * strike + 0.184 * hit - 0.131 * dance)
    key("Scoop", armturn)
    key("Sieve", armturn.inverted() @ level)
    for i, c in enumerate(cargo):
        # The loose pieces form a second skeleton in mid-air before
        # colliding as a unit, then returning to the lower scale.
        flight = cue(29 + 2 * i, 59, 59, 82 + 2 * i)
        start = offset + arm + armturn @ (sieve - arm) + level @ (c - sieve)
        shape = [
            (-0.08, 0.69),
            (0.08, 0.69),
            (-0.13, 1.05),
            (0.13, 1.05),
            (0, 0.891),
            (0, 1.176),
            (0, 1.223),
        ]
        x, z = shape[i]
        end = V((x, -2.411, z))
        point = start.lerp(end, flight) + (0.331 + 0.03 * i) * Z * sin(pi * flight)
        key(
            f"Lot.{i}",
            Q(Y, (i - 2) * 0.414 * flight) @ Q(X, (tau - 0.47) * flight),
            level.inverted() @ (point - start),
        )


bake(rig, tuple(counts.values()), pose)
