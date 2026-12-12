"""Bell Warden — redraw from bell-warden-v2 in the production gear frame.
blender -t 1 -b -P warden.py -- bell-warden-authored.glb /tmp/bell_warden/model.glb
"""

import bpy, sys, math
from math import pi, tau, sin, cos, exp, sqrt, radians
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, finish, material
from measured import uv
from performance import X, Y, Z, V, Q, record

src, out = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != out.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
rig = bpy.data.objects["Bell Warden skeleton"]
old = bpy.data.objects["geometry_0"]
iron, skin, cloth = [
    bpy.data.materials[n]
    for n in [
        "Blackened steel and bronze",
        "Aged face and silver hair",
        "Warden leather and linen",
    ]
]
# Keep the original independent held prop at its authored hand socket.
for ob in list(bpy.context.scene.objects):
    if ob != rig and ob.parent_bone != "hand.L":
        bpy.data.objects.remove(ob, do_unlink=True)
carried = {
    o: o.matrix_world.copy()
    for o in bpy.context.scene.objects
    if o.parent_bone == "hand.L"
}
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
points = {}


def joint(name, p, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = V(p) * 0.001
    bone.tail = bone.head + Z * 0.018
    bone.parent = bones[parent] if parent else None
    points[name] = V(p)


joint("pelvis", (-40, -68, 14))
joint("spine", (-40, -68, 108), "pelvis")
joint("chest", (-40, -73, 208), "spine")
joint("neck", (-38, -100, 349), "chest")
joint("head", (-31, -122, 415), "neck")
joint("lids", (-29, -173, 466), "head")
joint("Jaw", (-29, -145, 441), "head")
sides = [(-1, "R"), (1, "L")]
for s, k in sides:
    joint("clavicle." + k, (-40, -79, 325), "chest")
    joint("upper_arm." + k, (-34 + 114 * s, -85 - 20 * s, 326), "clavicle." + k)
    joint(
        "forearm." + k, (-193, -55, 155) if s < 0 else (99, -97, 162), "upper_arm." + k
    )
    joint("hand." + k, (-218, -101, 36) if s < 0 else (110, -127, 68), "forearm." + k)
    joint("thigh." + k, (-40 + 54 * s, -66 - 19 * s, 17), "pelvis")
    joint("shin." + k, (-40 + 87 * s, -114 - 33 * s, -228), "thigh." + k)
    joint("foot." + k, (-40 + 118 * s, -58 - 43 * s, -443), "shin." + k)
    joint("Mantle." + k, (-40 + 64 * s, 12, 82), "pelvis")
    joint("Skirt." + k, (-40 + 44 * s, -146, 94), "pelvis")
joint("Bell", (-225, -123, -13), "hand.R")
joint("Clapper", (-225, -123, -105), "Bell")
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()
for ob, mx in carried.items():
    ob.matrix_world = mx
b = portrait(rig)
iris = material("Mist iris", (0.14, 0.12, 0.091))


def metal(n, c, m=0.65, r=0.42):
    a = material(n, c)
    a.metallic = m
    a.roughness = r
    return a


gold = metal("Worn brass", (0.371, 0.217, 0.095))
dark = metal("Cast iron", (0.028, 0.024, 0.023))
bronze = metal("Tarnish", (0.136, 0.066, 0.024))
hide = metal("Harness", (0.067, 0.036, 0.021), 0.07)
wax = metal("Oxblood", (0.153, 0.025, 0.012), 0.2)
flesh = material("Ashen skin", (0.19, 0.139, 0.111))
lip = material("Cool lip", (0.122, 0.071, 0.058))
shadow = material("Eye socket", (0.025, 0.012, 0.009))
hair = material("Flax grey", (0.098, 0.078, 0.064))


def grid(n, fn, w, h, m, dye=None):
    o = b.grid(n, lambda u, v: fn(u, v) * 0.001, w, h, m)
    if dye:

        def tex(i):
            x, y = dye(i % (w + 1) / w, (i // (w + 1)) / h)
            return x / 1024, 1 - y / 1536

        uv(o, tex)
    return o


def tube(n, f, r, m, N=16):
    b.tube(
        n, lambda t: f(t) * 0.001, lambda t: 0.001 * (r(t) if callable(r) else r), m, N
    )


def bead(p, r, m, n=12, q=Q()):
    if isinstance(r, (int, float)):
        if r <= 3.2 and m in (gold, bronze):
            n = 6
        r = (r, r, r)
    return grid(
        "Relief",
        lambda u, v: p
        + q
        @ V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                -r[2] * cos(pi * v),
            )
        ),
        n,
        max(4, n // 2),
        m,
    )


def line(a, c, r, m, n=8):
    tube("Binding", lambda u: a.lerp(c, u), r, m, n)


def oval(a, x, y):
    return X * (x * sin(a)) - Y * (y * cos(a))


def arc(c, x, y, w, m, n=36):
    tube("Chased rim", lambda u: c + x * cos(tau * u) + y * sin(tau * u), w, m, n)


def interp(rows, t):
    i = max(0, min(len(rows) - 2, int(t * (len(rows) - 1))))
    f = t * (len(rows) - 1) - i
    return [a + (b - a) * f for a, b in zip(rows[i], rows[i + 1])]


# Bone structure under the painting. Rows keyed to hairline, lid, alar and
# jaw landmarks in the unscaled 1024px painting. Cheek planes hollow below z451.
b.bone = "head"
# z, temple half width, back depth, face depth, bridge, source y, center and temporal x
rows = [
    (405, 4, 1, 42, 0, 208, 535, 531),
    (408, 16, 6, 50, 0, 205, 537, 513),
    (416, 28, 14, 53, 0, 196, 539, 492),
    (424, 33, 24, 49, 0, 185, 538, 481),
    (430, 34, 30, 52, 0, 177, 540, 479),
    (435, 35, 34, 51, 0, 171, 542, 479),
    (442, 36, 38, 48, 6, 160, 545, 478),
    (446, 37, 41, 47, 15, 155, 548, 477),
    (451, 39, 44, 48, 14, 149, 547, 475),
    (457, 40, 46, 47, 11, 141, 546, 474),
    (465, 40, 49, 45, 9, 129, 545, 473),
    (471, 41, 51, 49, 6, 120, 544, 472),
    (477, 42, 53, 51, 2, 111, 543, 471),
    (489, 41, 51, 50, 0, 96, 541, 472),
    (501, 38, 48, 47, 0, 83, 536, 474),
    (511, 32, 40, 42, 0, 72, 530, 480),
    (518, 23, 31, 29, 0, 66, 521, 485),
    (523, 13, 17, 17, 0, 62, 515, 496),
    (525, 0.1, 0.1, 0.1, 0, 61, 508, 508),
]
center = V((-29, -139, 0))


def sculpt(a, v):
    z, w, d, f, n, *_ = interp(rows, v)
    z += 22 * max(0, -cos(a)) * max(0, 1 - 4 * v)
    x = sin(a) * w

    def g(x0, z0, w, h):
        return exp(-(((abs(x) - x0) / w) ** 2) - ((z - z0) / h) ** 2)

    face = (
        f
        + n * exp(-((x / 6.2) ** 2))
        + 3 * g(22, 451, 13, 7)
        - 4 * g(24, 434, 8, 12)
        - 4 * g(16, 465, 11, 5)
        + 2 * g(14, 474, 12, 5)
        + 1.5 * g(7, 444, 3, 3)
    )
    return center + V((x, -cos(a) * (face if cos(a) > 0 else d), z))


def pigment(a, v):
    z, w, d, f, n, y, c, e = interp(rows, v)
    t = min(1, abs(a) / 1.52)
    mix = min(1, max(0, (abs(a) - 1.07) / 0.49))
    x0 = c - (c - e) * (0.60 * sin(t * pi / 2) + 0.4 * t)
    strip = 482 + 4 * sin(9 * a) + 3 * sin(4 * a + v * 8)
    # Turn the combed highlight off center over the crown.
    blend = max(0, min(1, (v - 0.715) * 12)) * max(0, 1 - (a / 1.39) ** 4)
    x0 += (507 + 26 * a - x0) * blend
    return (
        x0 * (1 - mix) + strip * mix,
        y * (1 - mix) + (102 + 10 * cos(3 * a) + 26 * (1 - v)) * mix,
    )


head = grid(
    "Vigil portrait",
    lambda u, v: sculpt((2 * u - 1) * pi, v),
    104,
    90,
    skin,
    lambda u, v: pigment((2 * u - 1) * pi, v),
)
for s, k in sides:
    ear = center + V((40 * s, -2, 452))
    bead(ear, (6, 8, 13), flesh)
    bead(ear + V((4 * s, -2, 1)), (2.6, 5, 9), shadow)
    arc(ear + X * 4 * s, Y * 6 + X * 1 * s, Z * 10 + Y * 2.6, 1.13, flesh)
    tube(
        "Antihelix",
        lambda t: ear + V((6 * s, 3 * cos(4 * t), 6 * sin(4 * t) - 3)),
        1.3,
        flesh,
    )

    # Lower lids, irises and upper lid travel follow the receding temple.
    def eye(t, v):
        u = 9.8 * t
        return center + V(
            (
                s * (16 + u),
                -42.1 + 3.45 * t + 2.2 * t * t + 0.47 * v * v,
                465 + 0.95 * t + v * 2.43 * max(0, 1 - t * t),
            )
        )

    b.bone = "head"
    grid(
        "Cornea",
        lambda u, v: eye(s * (2 * u - 1), v * 2 - 1),
        24,
        8,
        bpy.data.materials["Warm sclera"],
    )
    for r, y, m in [
        (3.59, 0.08, shadow),
        (3.12, 0.15, iris),
        (1.65, 0.24, shadow),
        (0.69, 0.35, bpy.data.materials["Catchlight"]),
    ]:

        def disc(u, v):
            t = (r * sin(tau * u) * v + (-s * 1.35 if r < 1 else 0)) / 9.8
            h = min(
                1,
                max(
                    -1,
                    (r * cos(tau * u) * v + (0.92 if r < 1 else 0.12))
                    / (2.43 * (1 - t * t)),
                ),
            )
            return eye(t, h) - Y * y

        grid("Pale gaze", disc, 24, 5, m)
    for j in (-1, 1):
        b.bone = "lids" if j == 1 else "head"
        tube(
            "Lid",
            lambda t: eye(t * 2 - 1, j) - Y * 0.22 + Z * 0.6 * j,
            lambda t: 0.27 + 0.92 * sin(pi * t),
            flesh,
        )
        if j == 1:
            tube(
                "Lash",
                lambda t: eye(t * 2 - 1, j) - Y * 1.1,
                lambda t: 0.13 + 0.36 * sin(pi * t),
                shadow,
            )
    b.bone = "head"
    for i in range(4):
        tube(
            "Sparse brow",
            lambda t: center
            + V(
                (
                    s * (5 + 24 * t),
                    -51 + 15 * t * t + i * 0.31,
                    473 + 2 * sin(t * pi) + i * 0.6,
                )
            ),
            lambda t: 0.08 + 0.47 * sin(t * pi),
            hair,
        )
    bead(center + V((s * 5.55, -51, 444.3)), (3.8, 3.5, 3.1), flesh)
    bead(center + V((s * 5.34, -54.4, 442.9)), (2.17, 1.4, 1.15), shadow)
    for i in range(19):
        a = s * (0.94 + 0.114 * i + 0.089 * sin(i * 4.17 + s))

        def lock(t):
            u = a + 0.09 * sin(6 * t + i * 5.21) + s * 0.27 * t
            p = sculpt(u, 0.95 - 0.424 * t + 0.022 * sin(7 * i + s))
            return (
                p
                + oval(u, 0.55 + 0.81 * sin(i * 4 + 6 * t), 0.74)
                + V(
                    (
                        s * (0.8 + 2.5 * sin(i * 4 + t * 4)) * t * t,
                        (13 + 10 * sin(i * 6)) * t * t,
                        -(19 + 38 * (0.5 + 0.5 * cos(i * 4.1))) * t**5,
                    )
                )
            )

        tube(
            "Silver",
            lock,
            lambda t: 0.07 + (0.37 + 0.18 * sin(i * 5)) * sin(t * pi),
            hair,
            20,
        )
    for j in (1, -1):

        def fold(u, v):
            t = 2 * u - 1
            p = eye(t, j)
            border = sculpt(
                s * math.asin((p.x - center.x) * s / 40), (10 + j * 1.09) / 18
            )
            return (
                p.lerp(border, v)
                - Y * (0.25 * sin(v * pi))
                + Y * (max(0, abs(t) - 0.7) ** 2 * 35)
            )

        grid(
            "Orbital plane",
            lambda u, v: fold(u if j * s > 0 else 1 - u, v),
            21,
            6,
            skin,
            lambda u, v: (
                527 - (u if j * s > 0 else 1 - u) * 13,
                129 - j * (6 + 5 * v),
            ),
        )
b.bone = "Jaw"
for dz, r, m in [(0, 1, shadow), (-1.6, 1.25, lip), (0.94, 0.89, lip)]:
    tube(
        "Mouth",
        lambda t: center
        + V(
            (
                13 * (2 * t - 1),
                -51.62 + 5.25 * (2 * t - 1) ** 2,
                430 + dz - 3.05 * (2 * t - 1) ** 2 + 0.38 * sin(5 * pi * t),
            )
        ),
        lambda t: 0.06 + r * max(0, sin(pi * t)) ** 0.56,
        m,
        24,
    )


def band(name, p, q, r1, r2, m, rect=None, n=24, fold=0):
    turn = Z.rotation_difference(q - p)

    def f(u, v):
        a = tau * u
        r = r1 + (r2 - r1) * v + fold * sin(a * 5 + v * 2.2) * sin(pi * v)
        return p.lerp(q, v) + turn @ oval(a, r, r)

    dye = None
    if rect:
        x, y, w, h = rect
        dye = lambda u, v: (x + w * (0.5 + 0.49 * sin(tau * u)), y + h * (1 - v))
    return grid(name, f, n, 10, m, dye)


def rim(p, q, r, m=bronze, w=1.6):
    turn = Z.rotation_difference(q - p)
    arc(p, turn @ X * r, turn @ Y * r, w, m, 28)


b.bone = "neck"
band("Neck", V((-41, -92, 330)), V((-29, -134, 440)), 44, 31, skin, (468, 176, 54, 39))
for s, k in sides:
    line(V((-40 + 14 * s, -152, 362)), V((-29 + 30 * s, -135, 435)), 3.6, flesh)
b.bone = "chest"


# Raised gorget and shaped breastplate. Turn the hammered steel sample
# around the shoulders without projecting the hanging ribbons onto the back.
def plate(o, u, v):
    z, w, d, cy = interp(o, v)
    return V((-40, cy, z)) + oval(tau * u, w, d)


breast = [
    (106, 78, 73, -71),
    (159, 91, 84, -72),
    (222, 102, 97, -74),
    (266, 110, 99, -80),
    (298, 113, 96, -85),
    (325, 108, 86, -87),
    (353, 81, 65, -95),
    (363, 38, 38, -99),
]


def breastplate(u, v):
    p = plate(breast, u, v)
    p.y -= 5 * max(0, cos(tau * u)) ** 18
    return p


grid(
    "Repoussé",
    breastplate,
    64,
    28,
    iron,
    lambda u, v: (453 + 62 * sin(tau * u), 506 - 178 * v),
)
for j in [0.04, 0.17, 0.81]:
    tube("Chamfer", lambda u: breastplate(u, j), 2, dark, 48)
for s, k in sides:
    tube(
        "Chest rib", lambda t: breastplate(0.017 * t * s, 0.09 + 0.72 * t), 1.1, bronze
    )
    tube(
        "Oath collar",
        lambda t: breastplate((0.24 - 0.24 * t) * s, 0.81 - 0.365 * sin(t * pi / 2)),
        3.3,
        gold,
    )
for i in range(2):
    a = V((-38, -99 - 9 * i, 321 + 24 * i))
    c = V((-36, -113 - 5 * i, 363 + 23 * i))
    band("Gorget", a, c, 65 - 7 * i, 57 - 6 * i, iron, (457, 225, 75, 42))
    rim(c, a, 57 - 6 * i, gold, 1.35)


# Broad diagonal cuirass strap with metal chapes.
def baldric(t):
    return breastplate(0.113 - t * 0.275, 0.16 + t * 0.754)


grid("Strap", lambda u, v: baldric(v) + X * ((u - 0.5) * 15) - Y * 3, 4, 28, hide)
for j in [-1, 1]:
    tube("Piping", lambda t: baldric(t) + X * 6 * j - Y * 4, 0.9, bronze)
for j in range(6):
    bead(baldric(0.3 + j * 0.117) - Y * 4, 2.3, gold, 8)
b.bone = "spine"
band("Waist", V((-40, -68, 14)), V((-40, -71, 183)), 80, 87, iron, (401, 474, 76, 110))
b.bone = "pelvis"
bead(points["pelvis"] + Z * 12, (108, 83, 75), dark, 24)
for i in range(3):

    def belt(t):
        a = tau * t
        return V((-40, -68, 59 + i * 29 + (14 - 12 * i) * sin(a + 0.4))) + oval(
            a, 101, 90
        )

    tube("Belt", belt, 10, hide, 48)
    for j in (-1, 1):
        tube("Saddle stitch", lambda u: belt(u) + Z * 7 * j, 1.23, bronze, 56)
    for j in range(18):
        bead(belt(j / 18) + oval(j * tau / 18, 10, 10), 2.3, gold, 8)
# Corded waist and a worn ledger case.
for i in range(2):

    def cord(t):
        a = tau * t
        return V((-40, -68, 90 + 36 * sin(a) * (1 - 2 * i))) + oval(a, 109, 101)

    for j in range(3):
        tube(
            "Gold twist",
            lambda t: cord(t)
            + Z * 2 * cos(41 * tau * t + j * tau / 3)
            + oval(tau * t, 2, 2) * sin(41 * tau * t + j * tau / 3),
            2.5,
            bronze if not j else hide,
            196,
        )
bag = V((-121, -156, 35))


def purse(u, v):
    a = tau * u

    def flatten(x):
        return math.copysign(abs(x) ** 0.48, x)

    return bag + V(
        (
            26 * flatten(sin(a)) * (0.65 + v * 0.35),
            -18 * flatten(cos(a)),
            78 * (v - 0.5),
        )
    )


grid(
    "Tithe bag",
    purse,
    32,
    12,
    cloth,
    lambda u, v: (380 + 20 * sin(tau * u), 647 - v * 51),
)
grid(
    "Flap",
    lambda u, v: bag
    + V((46 * (u - 0.5), -19 - 5 * sin(pi * v), 12 + 26 * v + 28 * abs(u - 0.5) ** 2)),
    16,
    6,
    hide,
)
for h in [0, 1]:
    tube("Purse edging", lambda t: purse(t, h), 1.45, bronze, 32)
bead(bag - Y * 24 + Z * 16, 5, gold)
line(bag - Z * 37, bag - Z * 63, 3, hide)
arc(bag - Z * 64, X * 8, Z * 9, 2, gold)
for j in range(7):
    tube(
        "Fringe",
        lambda t: bag - Z * (72 + 43 * t) + oval(j * tau / 7, 4 + 4 * t, 4 + 4 * t),
        2.1,
        hide,
        7,
    )
for s, k in sides:
    shoulder, elbow, wrist = (
        points[x + "." + k] for x in ("upper_arm", "forearm", "hand")
    )
    b.bone = "upper_arm." + k
    band("Sleeve", elbow, shoulder, 36, 46, cloth, (626, 415, 62, 83), 25, 3)
    bead(elbow, (36, 35, 36), hide)
    for i in range(3):

        def shell(u, v):
            a = tau * u
            t = 0.096 + v * (1.25 if i == 0 else 0.68) + (0.58 if i else 0)
            r = (65 - i * 3) * sin(t) * (1 + 0.017 * cos(8 * a))
            return (
                shoulder
                + oval(a, r, r * 1.12)
                + V(
                    (
                        s * (7 * i + 6 * v),
                        0,
                        61 * cos(t) - i * 33 - 9 * s * sin(a) - 2 * cos(8 * a),
                    )
                )
            )

        grid(
            "Laminated shoulder",
            lambda u, v: shell(u, 1 - v),
            48,
            9,
            iron,
            lambda u, v: (595 + 31 * sin(tau * u), 280 + 27 * i + 48 * (1 - v)),
        )
        tube("Rolled plate", lambda t: shell(t, 1), 1.95, bronze, 48)
        for j in range(8):
            bead(shell(j / 8, 0.91), 2.25, gold, 8)
            tube("Plate join", lambda t: shell(j / 8, t), 0.87, dark, 10)
    b.bone = "forearm." + k
    arm = elbow - wrist
    band("Inner cuff", wrist, elbow, 23, 32, cloth, (260, 550, 30, 90))
    band(
        "Armguard",
        wrist + arm * 0.04,
        elbow - arm * 0.18,
        24,
        33,
        iron,
        (264, 591, 32, 99),
        26,
    )
    for t in (0.05, 0.14, 0.69, 0.82):
        p = wrist + arm * t
        rim(p, elbow, 24 + t * 11, gold if t in (0.05, 0.82) else bronze, 2)
    turn = Z.rotation_difference(arm)
    tube(
        "Lashing",
        lambda t: wrist
        + arm * (0.09 + 0.7 * t)
        + turn @ oval(t * 5 * pi, 27 + 7 * t, 27 + 7 * t),
        2.4,
        hide,
        42,
    )
    # The four folded fingers wrap around a shared palm axis. The thumb
    # crosses the proximal segments diagonally, leaving the lower loop exposed.
    b.bone = "hand." + k
    palm = V((-225, -123, -10)) if s < 0 else V((116, -130, 20))
    axis = V((0, 0, -1)) if s < 0 else V((0.196, -0.349, -0.916)).normalized()
    turn = Z.rotation_difference(-axis)
    # Dark rubbed leather with a stitched dorsal panel. Sample the folds of
    # the original brown cuff for each finger instead of flat skin pigment.
    glove = cloth
    thread = hide

    def leather(t, v):
        return (278 + 18 * sin(t * 2.3 + v * 3.3), 563 + 32 * t + 5 * sin(tau * v))

    def digit(name, path, r, N=21):
        frames = []
        for i in range(N + 1):
            u = i / N
            d = (path(u + 0.001) - path(u - 0.001)).normalized()
            x = (
                d.orthogonal().normalized()
                if not i
                else last.rotation_difference(d) @ x
            )
            frames.append((x, x.cross(d)))
            last = d

        def wall(u, v):
            x, y = frames[round(u * N)]
            return path(u) + r(u) * (x * cos(tau * v) + y * sin(tau * v))

        grid(name, wall, N, 10, glove, leather)
        for t in (0.39, 0.65):
            x, y = frames[round(t * N)]
            arc(path(t), x * r(t), y * r(t), 0.24, thread, 12)
        tube("Gusset", lambda t: wall(t, 0.36), 0.29, thread, N)

    def back(u, v):
        a = tau * u
        return (palm - axis * 3 + X * s * 6).lerp(wrist, v) + turn @ oval(
            a, 13 + 3 * v, 17 - 2 * v
        )

    grid("Hand", back, 28, 14, glove, leather)
    for j in range(4):

        def finger(t):
            a = -1.01 + t * (3.72 - 0.097 * j)
            return palm + turn @ V(
                (
                    s * ((13.1 + 0.55 * sin(3 * a)) * cos(a) + 2.05),
                    -13.45 * sin(a),
                    15.3 - 10.1 * j - 4 * t + 1.33 * sin(0.9 * j + 4 * t),
                )
            )

        def width(t):
            return (4.78 - 0.19 * j - 1.09 * t + 0.38 * cos(t * 6 * pi)) * max(
                0.02, min(1, (1 - t) * 8)
            ) ** 0.5

        digit("Curled finger", finger, width, 23)
        knuckle = finger(0.21)

        def tendon(t):
            return wrist.lerp(knuckle, t) + turn @ V(
                (s * (12 - 11 * t + 2 * sin(pi * t)), (8 - 5 * j) * (1 - t), 0)
            )

        digit("Knuckle", tendon, lambda t: 4.9 + 1.6 * sin(t * pi), 12)
        tube("Welt", lambda t: tendon(t) + X * s * 5.5, 0.43, thread, 10)

    def thumb(t):
        return palm + turn @ V(
            (
                s * (5 - 20 * sin(1.87 * t)),
                -10 - 10 * sin(pi * t),
                27 - 30 * t + 2 * sin(5 * t),
            )
        )

    digit(
        "Thumb",
        thumb,
        lambda t: (7.6 - 3.6 * t + 1.05 * cos(3 * t * pi))
        * max(0.02, min(1, (1 - t) * 8)) ** 0.5,
        24,
    )
    for t in (0.4, 0.51, 0.64, 0.72):
        line(
            thumb(t) - turn @ Y * 6,
            thumb(t) - turn @ (Y * 5 + X * s * 2),
            0.4,
            thread,
            3,
        )
# The three stamped seals hang from independently tapered strips of linen.
b.bone = "chest"
for i in range(3):
    p = V((9 + 30 * i, -187 + 4 * i, 230 + 26 * i))
    grid(
        "Votive",
        lambda u, v: p
        + V(
            (
                (u - 0.5) * (15 + 2 * i),
                2 * sin(pi * 2 * u) - 4 * v + 14 * v * v,
                (v - 1) * (108 + 6 * sin(18 * u) + 4 * sin(31 * u) - 13 * i),
            )
        ),
        12,
        12,
        cloth,
        lambda u, v: (529 + 15 * u, 554 - 119 * v),
    )
    line(p + Y * 26, p, 11, hide)
    bead(p, (16, 5, 16), wax, 20)
    arc(p - Y * 3, X * 15, Z * 15, 1.6, gold, 26)
    arc(p - Y * 4.5, X * 10, Z * 10, 0.76, bronze, 22)
    for j in range(6):
        a = j * pi / 3
        line(p - Y * 5, p - Y * 5 + X * 7 * cos(a) + Z * 7 * sin(a), 1, gold, 3)
# Hanging bell with continuous inner surface and separately pivoted tongue.
b.bone = "Bell"
p = points["Bell"]
for i in range(3):

    def strand(t):
        a = tau * t
        w = i * tau / 3 + 22 * a
        return p + V(((15 + 2 * cos(w)) * sin(a), 2 * sin(w), 30 * cos(a) - 26))

    tube("Plaited loop", strand, 2.4, bronze if i else gold, 150)
arc(p - Z * 62, Y * 10, Z * 13, 3.4, gold)
bead(p - Z * 73, (14, 14, 7), bronze)
shape = [
    (-82, 1),
    (-77, 21),
    (-80, 30),
    (-88, 31),
    (-96, 31),
    (-130, 36),
    (-150, 42),
    (-165, 50),
    (-178, 57),
    (-181, 57),
    (-182, 51),
    (-170, 45),
    (-147, 35),
    (-133, 31),
    (-97, 26),
    (-89, 23),
    (-87, 0.1),
]


def dome(u, v):
    z, r = interp(shape, 1 - v)
    return p + oval(tau * u, r, r) + Z * z


grid(
    "Vesper bell",
    dome,
    56,
    32,
    iron,
    lambda u, v: (
        229 + 38 * sin(tau * u),
        min(1062, 920 + (-interp(shape, 1 - v)[0] - 76) * 1.35),
    ),
)
for h, r in [(84, 31), (95, 31), (159, 47), (178, 57)]:
    arc(p - Z * h, X * r, Y * r, 1.75, gold)
for i in range(28):
    a = i * tau / 28
    bead(p + oval(a, 51, 51) - Z * 168, 1.45, gold, 8)
b.bone = "Clapper"
line(points["Clapper"], p - Z * 192, 3.7, bronze)
bead(p - Z * 194, (10, 10, 12), gold, 18)
# Planted boots and hinged tassets. Cloth falls on either side of each greave.
for s, k in sides:
    hip, knee, ankle = (points[x + "." + k] for x in ("thigh", "shin", "foot"))
    b.bone = "thigh." + k
    band("Breeches", knee, hip, 42, 61, cloth, (599, 715, 53, 203), 24, 3.5)
    bead(knee, (43, 48, 44), hide, 18)
    b.bone = "shin." + k
    band("Leather", ankle, knee, 28, 44, cloth, (622, 1104, 36, 169), 22, 2.8)
    band("Greave", ankle + Z * 19, knee - Z * 28, 30, 45, iron, (629, 1114, 42, 151))
    for i in range(4):
        t = 0.1 + 0.23 * i
        rim(ankle.lerp(knee, t), knee, 30 + 18 * t, bronze)
    for j in (-1, 1):
        tube(
            "Cross binding",
            lambda t: ankle.lerp(knee, 0.18 + t * 0.51)
            + oval((t - 0.5) * j * 3.4, 39, 41),
            1.4,
            bronze,
        )
    bead(knee - Y * 31, (45, 25, 44), dark, 18)
    for j in (-1, 1):
        line(knee - Y * 57 - Z * 27, knee - Y * 42 + X * j * 39 + Z * 11, 1.5, gold)
    b.bone = "foot." + k

    def boot(u, v):
        z, w, d, y = interp(
            [
                (-500, 1, 1, -32),
                (-500, 35, 85, -35),
                (-490, 36, 87, -34),
                (-472, 36, 82, -34),
                (-466, 35, 73, -28),
                (-454, 34, 50, -12),
                (-431, 32, 36, 0),
                (-411, 32, 33, 0),
            ],
            v,
        )
        return V((ankle.x, ankle.y, z)) + Q(Z, s * 0.22) @ (oval(tau * u, w, d) + Y * y)

    grid(
        "Sabaton",
        boot,
        32,
        14,
        iron,
        lambda u, v: (681 + 27 * sin(tau * u), 1451 - v * 119),
    )
    for v in (0.24, 0.59, 0.73, 0.89):
        tube("Welt", lambda u: boot(u, v), 1.7, bronze, 32)
    # Cloak lining and scallops, with a notched border and a second dark hem.
    b.bone = "Mantle." + k

    def cloak(u, v):
        a = u * 1.74 - 0.036
        w = 1 - v
        r = 8 * sin(23 * a + v * 0.53) + 4 * cos(13 * a - v * 2)
        return V(
            (
                -40 + s * (129 + 60 * w + r) * sin(a),
                -53 + (107 + 123 * w + r) * cos(a) + 5 * sin(19 * a) * w,
                348
                - 17 * sin(a) ** 2
                - w * (731 + 18 * cos(7 * a) + 6 * sin(37 * a) + 22 * cos(a)),
            )
        )

    grid(
        "Madder train",
        lambda u, v: cloak(u if s < 0 else 1 - u, v),
        54,
        30,
        cloth,
        lambda u, v: (365 + 49 * u, 1099 - 398 * v),
    )
    # The rear yoke is embroidered to the shape of the pleats.
    for j in range(3):
        tube(
            "Yoke",
            lambda t: cloak(t, 0.834 - 0.016 * j + 0.142 * t) + Y * 1.9,
            1.6,
            bronze if j != 1 else gold,
            42,
        )
    for j in range(17):
        t = 0.047 * j + 0.065
        bead(cloak(t, 0.82 + 0.142 * t) + Y * 2.7, 2.25, gold, 8)
    for j in range(2):
        tube(
            "Oath arch",
            lambda t: cloak(
                0.02 + (0.25 - 0.027 * j) * sin(pi * t),
                0.635 + (0.118 - 0.011 * j) * cos(pi * t),
            )
            + Y * 3,
            1.45,
            gold if not j else bronze,
            46,
        )
    tube(
        "Tower",
        lambda t: cloak(0.02 + 0.092 * (1 - t) ** 2, 0.57 + 0.123 * t) + Y * 3,
        1.54,
        gold,
        24,
    )
    tube(
        "Belfry",
        lambda t: cloak(0.022 + t * 0.128, 0.57 + 0.014 * t * t) + Y * 3,
        1.38,
        gold,
        16,
    )
    bead(cloak(0.025, 0.555) + Y * 4, 4, gold, 10)
    for u in (0.02, 0.96, 0.99):
        tube(
            "Train braid", lambda t: cloak(u, t), 2.3, bronze if u != 0.96 else gold, 28
        )
    for i in range(14):
        bead(cloak(0.966, 0.05 + i * 0.066), 2.05, gold, 8)
    b.bone = "Skirt." + k

    def skirt(u, v):
        w = 1 - v
        return V(
            (
                -40 + s * (4 + u * (77 + 18 * w)),
                -156 - 17 * u - 11 * w + 7 * sin(u * 14 + 2 * w),
                78
                - w
                * (
                    (445 if s < 0 else 278) + 36 * u + 6 * sin(37 * u) + 9 * cos(24 * u)
                ),
            )
        )

    grid(
        "Split livery",
        lambda u, v: skirt(u if s > 0 else 1 - u, v),
        32,
        21,
        cloth,
        lambda u, v: (
            (365 if s < 0 else 497) + 50 * u,
            (1095 if s < 0 else 925) - v * (450 if s < 0 else 282),
        ),
    )
    tube("Selvedge", lambda t: skirt(0.08, t), 1.4, bronze, 25)
# The mantle is clasped to the chest, blending down to independent tails.
for ob in list(rig.children):
    if ob.type != "MESH" or ob.parent_bone or not len(ob.vertex_groups):
        continue
    if not ob.vertex_groups[0].name.startswith("Mantle"):
        continue
    group = ob.vertex_groups.new(name="chest")
    for v in ob.data.vertices:
        w = max(0, min(1, (v.co.z + 0.045) / 0.325))
        group.add([v.index], w, "REPLACE")
        ob.vertex_groups[0].add([v.index], 1 - w, "REPLACE")
bpy.ops.object.select_all(action="DESELECT")
for ob in rig.children:
    if ob.type == "MESH" and ob.parent_bone == "":
        ob.select_set(True)
bpy.context.view_layer.objects.active = head
bpy.ops.object.join()
head.name = "geometry_0"
rig.location = V((0.04, 0.071, 0.5))


# MOTION
def rot(x=0, y=0, z=0):
    return Q(Z, radians(z)) @ Q(X, radians(x)) @ Q(Y, radians(y))


def stance(key, k, delta, ankleLift):
    # Fix the ankle in space while folding both joints around the starting knee plane.
    hip, knee, foot = (points[x + "." + k] for x in ("thigh", "shin", "foot"))
    thigh = knee - hip
    shin = foot - knee
    axis = foot - hip + ankleLift - delta
    normal = axis.normalized()
    pole = (thigh - normal * thigh.dot(normal)).normalized()
    d = (thigh.length_squared - shin.length_squared + axis.length_squared) / (
        2 * axis.length
    )
    bent = d * normal + pole * sqrt(max(0, thigh.length_squared - d * d))
    q = thigh.rotation_difference(bent)
    r = shin.rotation_difference(axis - bent)
    key("thigh." + k, q)
    key("shin." + k, q.inverted() @ r)
    key("foot." + k, r.inverted(), r.inverted() @ (axis - bent - r @ shin))


def action(clip, f, count, key):
    def ramp(a, b):
        t = min(1, max(0, (f - a) / (b - a)))
        return t * t * (3 - 2 * t)

    def wave(name, a, b, c=90, d=100):
        return (ramp(a, b) - ramp(c, d)) if clip == name else 0

    idle = sin(tau * f / count) if clip == "Idle" else 0
    run = sin(tau * f / count) if clip == "Move" else 0
    stride = cos(tau * f / count) if clip == "Move" else 0
    wind = wave("Attack", 0, 8, 10, 13)
    thrust = wave("Attack", 10, 13, 14, 24)
    follow = wave("Attack", 13, 16, 16, 23)
    recoil = wave("Hit", 0, 2, 3, 8) - 0.19 * wave("Hit", 5, 8, 8, 11)
    duck = wave("Dodge", 0, 2, 3, 6)
    slip = wave("Dodge", 1, 3, 4, 6)
    fall = wave("Yield", 1, 20)
    bow = wave("Yield", 10, 26)
    toll = wave("Victory", 1, 16, 21, 35)
    chime = wave("Victory", 13, 19, 20, 27)
    # Lower hips before extending the lead foot. The bell side stays grounded.
    delta = V(
        (
            13 * run + 29 * thrust - 42 * slip - 23 * fall,
            -63 * thrust - 42 * follow + 28 * wind + 27 * recoil + 37 * fall,
            -2 * idle
            - 22 * run**2
            - 24 * thrust
            - 24 * follow
            - 14 * wind
            - 16 * recoil
            - 96 * duck
            - 176 * fall
            - 8 * toll,
        )
    )
    key("pelvis", Q(), delta)
    for s, k in sides:
        step = V((0, -132 * s * run, 77 * max(0, s * stride) ** 2))
        if s > 0:
            step += V(
                (
                    0,
                    -83 * thrust - 52 * follow - 90 * slip - 90 * fall,
                    20 * wave("Attack", 8, 10, 10, 13) + 30 * wave("Dodge", 0, 2, 2, 3),
                )
            )
        else:
            step += V((0, 85 * slip + 154 * fall, 32 * wave("Dodge", 3, 4, 4, 6)))
        stance(key, k, delta, step)
        key(
            "Skirt." + k,
            rot(
                -23 * max(0, s * run)
                - 16 * max(0, s * stride)
                - 13 * thrust
                - 27 * duck
                - 41 * fall
                - 5 * follow,
                -4 * s * fall,
            ),
        )
        key(
            "Mantle." + k,
            rot(
                2 * idle
                + 7 * abs(run)
                + 7 * s * run
                + 4 * wind
                + 18 * follow
                + 11 * thrust
                + 21 * duck
                + 37 * fall
                + 3 * toll,
                -6 * s * (thrust + recoil + duck + fall),
                -4 * s * run,
            ),
            Z * 41 * fall,
        )
    bend = (
        2.3 * idle
        + 3 * abs(run)
        + 16 * thrust
        + 13 * follow
        - 8 * wind
        - 22 * recoil
        + 23 * duck
        + 29 * bow
        - 3 * toll
    )
    yaw = (
        3 * idle
        + 7 * run
        + 23 * wind
        - 19 * thrust
        - 20 * follow
        + 8 * recoil
        + 16 * duck
        + 19 * toll
        - 12 * bow
    )
    spine = rot(bend * 0.37, 4 * slip + 3 * recoil, yaw * 0.36)
    chest = rot(bend * 0.63, 3 * wind - 4 * thrust - 6 * toll, yaw * 0.64)
    key("spine", spine)
    key("chest", chest)
    key("neck", rot(-0.28 * bend + 3 * bow, 0, -0.33 * yaw))
    key(
        "head",
        rot(
            -0.4 * bend + 21 * bow - 7 * toll - 11 * recoil,
            2 * idle,
            -0.54 * yaw + 13 * toll + 7 * idle,
        ),
    )
    blink = wave("Idle", 28, 30, 30, 32) + wave("Hit", 0, 2, 3, 6) + bow
    key("lids", Q(), -Z * 3.7 * blink)
    key("Jaw", rot(1.5 * recoil), -Z * (recoil + 1.3 * thrust))
    # Sweep up and over the left shoulder. At frame 13 the hand passes
    # through the line of sight and the cuirass turns into the follow-through.
    top = rot(
        15 * run
        - 104 * wind
        - 65 * thrust
        + 9 * follow
        + 6 * recoil
        - 25 * duck
        - 18 * fall
        - 12 * toll,
        -13 * wind - 6 * run - 10 * recoil - 14 * fall - 7 * toll,
        6 * wind,
    )
    lower = rot(
        -36 * wind
        - 19 * thrust
        - 6 * follow
        - 28 * duck
        - 17 * fall
        - 9 * toll
        - 8 * max(0, -run)
    )
    key("upper_arm.L", top)
    key("forearm.L", lower)
    key(
        "hand.L",
        rot(
            -2 * idle
            + 7 * wind
            + 6 * thrust
            + 6 * follow
            - 14 * recoil
            - 26 * duck
            - 6 * abs(run)
            - 24 * fall,
            -2 * run - 5 * follow,
            -7 * thrust,
        ),
    )
    right = rot(
        -15 * run
        - 23 * wind
        + 17 * thrust
        + 11 * follow
        + 14 * recoil
        - 39 * duck
        - 15 * fall
        - 72 * toll,
        6 * wind + 11 * thrust + 17 * fall + 19 * toll,
    )
    fore = rot(
        -2 * idle
        - 26 * wind
        - 9 * thrust
        - 13 * fall
        - 26 * duck
        - 32 * toll
        + 21 * chime
    )
    hand = rot(4 * run + 9 * toll - 23 * chime, 0, -11 * toll)
    key("upper_arm.R", right)
    key("forearm.R", fore)
    key("hand.R", hand)
    swing = rot(
        4 * idle
        + 13 * stride
        - 16 * wind
        + 24 * thrust
        - 22 * follow
        - 20 * recoil
        + 36 * duck
        - 53 * fall
        + 36 * toll
        - 71 * chime,
        8 * toll + 8 * fall,
        0,
    )
    key("Bell", (spine @ chest @ right @ fore @ hand).inverted() @ swing)
    key(
        "Clapper",
        rot(
            8 * idle
            + 13 * run
            + 10 * wind
            - 14 * thrust
            + 17 * follow
            + 16 * recoil
            + 11 * fall
            - 14 * toll
            + 28 * chime
        ),
    )


scene = bpy.context.scene
scene.render.fps = 24
ad = rig.animation_data_create()
for clip, count in [
    ("Idle", 48),
    ("Move", 18),
    ("Attack", 24),
    ("Hit", 11),
    ("Dodge", 6),
    ("Yield", 30),
    ("Victory", 36),
]:
    act = bpy.data.actions.new(clip)
    act.use_fake_user = True
    ad.action = act
    for frame in range(count + 1):

        def key(name, q, shift=V((0, 0, 0))):
            record(rig.pose.bones, frame, name, q, shift * 0.001)

        action(clip, frame, count, key)
    ad.action = None
for bone in rig.pose.bones:
    bone.matrix_basis.identity()
out.parent.mkdir(exist_ok=True, parents=True)
bpy.ops.export_scene.gltf(
    filepath=str(out),
    export_animation_mode="ACTIONS",
    export_frame_range=False,
    export_force_sampling=True,
    export_optimize_animation_size=False,
)
