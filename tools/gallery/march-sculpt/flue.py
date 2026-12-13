"""Flue Lynx · Avar’s square of air.
blender -b -t 1 -P flue.py -- /tmp/flue_lynx/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1237)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/flue_lynx.png"
h.front = scale = paint("Ash fur", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
eye = ink("Cardinal eye", (0.924, 0.086, 0.018), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 790, 1 - v / 1185


arm = bpy.data.armatures.new("A tile above the ward")
rig = h.rig = bpy.data.objects.new("Flue Lynx", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


# A narrow barrel under scorched shoulder and hip ruffs. The square of
# white hair follows the shoulder roll, distinct from the charcoal coat.
def P(x, d, z):
    return x * X + d * F + z * Z


center = P(0, -0.012, 0.858)
chest = P(0, 0.403, 0.899)
neck = P(0, 0.547, 1.031)
head = P(0, 0.75, 1.222)
tail = P(0, -0.853, 1.012)
square = P(0, 0.826, 0.872)
root.head = center
root.tail = center + Z * 0.142
joint("Chest", chest, chest + Z * 0.192, "Root")
joint("Bib", square, square + Z * 0.094, "Chest")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + F * 0.166, "Neck")
joint("Jaw", head + P(0, 0.033, -0.077), head + P(0, 0.186, -0.135), "Head")
joint("Bob", tail, tail + P(0, -0.144, 0.146), "Root")
legs = {}
ears = {}
for s in sides:
    k = f".{s}"
    ear = head + P(s * 0.101, -0.029, 0.101)
    tip = ear + P(s * 0.084, -0.043, 0.192)
    ears[s] = ear, tip
    joint("Ear" + k, ear, tip, "Head")
    joint("Plume" + k, tip, tip + Z * 0.164, "Ear" + k)
    joint("Curl" + k, tip + Z * 0.164, tip + Z * 0.312, "Plume" + k)
    joint(
        "Ruff" + k,
        head + P(s * 0.109, 0.047, -0.034),
        head + P(s * 0.139, 0.01, -0.184),
        "Head",
    )
    joint(
        "Blink" + k,
        head + P(s * 0.071, 0.159, 0.025),
        head + P(s * 0.071, 0.159, 0.073),
        "Head",
    )
    for f in sides:
        label = ("Fore" if f < 0 else "Hind") + k
        if f < 0:
            a, b, c = (
                P(s * 0.194, 0.474, 0.854),
                P(s * 0.224, 0.303, 0.471),
                P(s * 0.238, 0.602 - 0.061 * s, 0.108),
            )
        else:
            a, b, c = (
                P(s * 0.189, -0.583, 0.866),
                P(s * 0.206, -0.953, 0.487),
                P(s * 0.226, -0.641 + 0.118 * s, 0.108),
            )
        joint(label, a, b, "Root")
        joint(label + ".Lower", b, c, label)
        joint(label + ".Foot", c, c + F * 0.116 - Z * 0.075, label + ".Lower")
        legs[label] = a, b, c, s, f
h.sculpt()
base = group("Root")
shoulder = group("Chest")
face = group("Head")
fur = layer("Charcoal ruff", 0.788, 0.016)
mink = layer("Pewter fur", 0.73, 0.018)
light = layer("Moon fur", 0.69, 0.054)
lip = layer("Muzzle", 0.423, 0.103)
hollow = ink("Hollow", (0.013, 0.008, 0.006), 0.649)
coals = ink("Coals", (0.389, 0.021, 0.003), 0.534, 0.068, 0.687)
rib = ink("Burnt ribs", (0.054, 0.031, 0.021), 0.429, 0.246)
grey = ink("Ash tips", (0.197, 0.146, 0.096), 0.778)
soot = ink("Soot", (0.034, 0.023, 0.017), 0.764)
beige = ink("Whisker", (0.631, 0.423, 0.244), 0.511)
air = ink("Clean air", (0.962, 0.918, 0.816), 0.79, 0.017, 0.216)
tile = ink("White tile", (0.694, 0.612, 0.504), 0.711, 0.056, 0.203)
nose = ink("Nose", (0.078, 0.029, 0.017), 0.341)
iris = ink("Blind blue", (0.236, 0.419, 0.58), 0.216, 0.163, 0.391)
flash = ink("Moonlit eye", (0.647, 0.786, 0.891), 0.187, 0.154, 0.601)
tusk = ink("Dogtooth", (0.543, 0.368, 0.191), 0.471, 0.113)
claw = ink("Horn claw", (0.113, 0.069, 0.034), 0.46)
pad = ink("Paw pad", (0.029, 0.016, 0.011), 0.581)
mist = ink("Smoke", (0.046, 0.034, 0.029), 0.889, 0.01, 0.031, 0.374)
haze = ink("Smoke edge", (0.136, 0.116, 0.098), 0.786, 0, 0.094, 0.197)
blacksmoke = ink("Black smoke", (0.017, 0.012, 0.01), 0.83, 0.02, 0.018, 0.599)


def lock(q, d, r, w, m=fur, bright=False):
    # Flattened clumps with a curled guard hair on the lit edge.
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    phase = rf(-pi, pi)
    sx, sy = rng.choice(
        [(541, 426), (461, 416), (597, 286), (451, 548), (301, 421), (368, 469)]
    )
    if m == light:
        sx, sy = 605, 533
    elif m == mink:
        sx, sy = 548, 394

    def curl(t):
        return (
            q
            + d * t
            + r * t * (x * 0.516 * sin(8 * t + phase) + y * 0.672 * cos(7 * t + phase))
        )

    def strand(t, v):
        a = tau * v + t * 0.628
        width = r * (1 - 0.968 * t) ** 0.774 * (1 + 0.164 * sin(8 * t + phase))
        return (
            curl(t) + width * (x * cos(a) + y * 0.607 * sin(a)),
            w,
            uv(sx + 17 * cos(a), sy + 39 * t),
        )

    grid(6, 5, strand, m)
    if bright or rng.random() < 0.23:
        tube(
            lambda t: curl(t) + x * (r * (0.761 - 0.694 * t)),
            lambda t: 0.00137 * (1 - t * 0.947),
            w,
            beige if bright else grey,
            6,
            3,
        )


def pelt(q, r, w, count, down, dull=False):
    oval(q, X * r.x, Y * r.y, Z * r.z, fur, w, 21, 12, uv(422, 501))
    for j in range(count):
        a = rf(0, tau)
        b = rf(-1, 1)
        n = V((cos(a) * sqrt(1 - b * b), sin(a) * sqrt(1 - b * b), b))
        p = q + V((n.x * r.x, n.y * r.y, n.z * r.z)) * 0.891
        lock(
            p,
            down * rf(0.483, 1.221) + n * rf(0.018, 0.061),
            rf(0.013, 0.033),
            w,
            mink if not dull and j % 5 == 0 else fur,
        )


# A continuous hollow rib cage with a subtle ember between each spar.
stations = [
    (-0.712, 0.911, 0.041, 0.066),
    (-0.543, 0.932, 0.256, 0.279),
    (-0.337, 0.897, 0.231, 0.266),
    (-0.096, 0.847, 0.183, 0.231),
    (0.211, 0.856, 0.171, 0.179),
    (0.473, 0.874, 0.221, 0.212),
    (0.691, 0.858, 0.256, 0.236),
    (0.859, 0.861, 0.123, 0.147),
    (0.932, 0.844, 0.013, 0.03),
]


def core(t, v):
    y, z, r, d = profile(stations, t)
    w = mix("Chest", "Root", ease((t - 0.132) * 4.01))
    return (
        V((r * sin(v * tau), y, z + d * cos(v * tau))),
        w,
        uv(239 + 73 * t, 494 - 54 * cos(v * tau)),
    )


grid(42, 32, core, hollow)
for s in sides:
    for i in range(7):
        y = -0.319 + 0.119 * i

        def slat(t):
            x = 0.032 + (0.225 + 0.035 * cos(i * 0.857)) * sin(t * pi) ** 0.592
            return V(
                (
                    s * x,
                    y + 0.047 * sin(t * pi) - 0.029 * t,
                    0.591 + 0.023 * sin(i) + 0.492 * t,
                )
            )

        tube(slat, lambda t: 0.023 + 0.007 * sin(pi * t), base, rib, 16, 10)
        tube(lambda t: slat(t) + X * s * 0.014 + Y * 0.015, 0.009, base, soot, 14, 6)
        # Warm fissures between the ribs. End each inside the hollow.
        if i < 6:
            tube(
                lambda t: slat(t) - X * s * 0.016 + Y * 0.062,
                lambda t: 0.002
                + 0.0085 * sin(pi * t) ** 2 * (0.69 + 0.45 * sin(45 * t + i * 7)),
                base,
                coals,
                16,
                5,
            )
        for j in range(8):
            t = rf(0.072, 0.918)
            p = slat(t) + X * s * 0.011 + Y * 0.029
            bead(p, rf(0.002, 0.007), base, coals, 6)
    for i in range(47):
        y = rf(-0.47, 0.667)
        q = V((rf(0.038, 0.157) * s, y, 1.077 + 0.077 * abs(y)))
        lock(
            q,
            P(s * 0.079, -0.156, -0.095) * rf(0.519, 1.108),
            rf(0.018, 0.046),
            base,
            mink if i % 4 == 0 else fur,
        )
pelt(chest, P(0.284, -0.337, 0.321), shoulder, 118, P(0, -0.094, -0.129))
pelt(neck, P(0.217, -0.209, 0.209), group("Neck"), 89, P(0, -0.078, -0.176))
pelt(P(0, -0.651, 0.898), P(0.248, -0.266, 0.241), base, 98, P(0, -0.137, -0.097))
pelt(
    tail + P(0, -0.101, 0.074),
    P(0.096, -0.126, 0.119),
    group("Bob"),
    51,
    P(0, -0.083, 0.044),
    True,
)
# Dense chest ruff funnels the sight line to a raised tile of pale fur.
for s in sides:
    for j in range(57):
        p = chest + P(s * rf(0.074, 0.239), rf(0.164, 0.292), rf(-0.079, 0.246))
        lock(
            p,
            P(s * 0.039, rf(0.006, 0.091), -rf(0.117, 0.241)),
            rf(0.014, 0.054),
            shoulder,
        )
oval(
    square - F * 0.104,
    X * 0.201,
    Y * 0.138,
    Z * 0.219,
    fur,
    shoulder,
    21,
    13,
    uv(461, 513),
)
bib = group("Bib")


def mark(t, v):
    x, z = (t - 0.5) * 0.174, (v - 0.5) * 0.174
    return square + P(x, 0.049 - 1.05 * (x * x + z * z), z), bib, (0, 0)


grid(11, 11, mark, tile, True)
for j in range(11):
    for i in range(10):
        p = mark((j + 0.44) / 11, (i + 0.73) / 10)[0]
        lock(
            p - F * 0.004,
            P(rf(-0.011, 0.011), 0.017, rf(-0.042, -0.023)),
            rf(0.009, 0.017),
            bib,
            air if i % 3 else tile,
        )
# Cheek ruffs and mask, with almond eyes under heavy angled brows.
oval(head, X * 0.179, Y * 0.171, Z * 0.181, fur, face, 28, 16, uv(591, 302))
for s in sides:
    k = f".{s}"
    rw = group("Ruff" + k)
    q = head + P(s * 0.123, 0.012, -0.032)
    oval(q, X * 0.077, Y * 0.124, Z * 0.116, mink, rw, 18, 10, uv(508, 392))
    for j in range(74):
        n = P(s * rf(0.026, 0.088), rf(-0.079, 0.11), rf(-0.083, 0.079))
        lock(
            q + n,
            P(s * rf(0.014, 0.079), -0.048, -rf(0.067, 0.179)),
            rf(0.009, 0.028),
            rw,
            mink if j % 4 == 0 else fur,
            j % 11 == 0,
        )
    q = head + P(s * 0.071, 0.159, 0.025)
    n = (X * 0.416 * s + F * 0.909).normalized()
    x = Z.cross(n)
    oval(q, x * 0.061, n * 0.019, Z * 0.036, black, face, 21, 9)
    oval(q + n * 0.009, x * 0.028, n * 0.018, Z * 0.023, iris, face, 19, 10)
    ring(q + n * 0.019, x * 0.022, Z * 0.017, 0.003, face, grey, 18, 5)
    oval(q + n * 0.025, x * 0.009, n * 0.005, Z * 0.015, flash, face, 12, 8)
    bead(q + n * 0.029 - X * 0.009 + Z * 0.006, 0.004, face, sun)
    for d in sides:

        def brow(t):
            return (
                q
                + x * (t - 0.5) * 0.092
                + n * (0.011 + 0.015 * sin(pi * t))
                + Z * (0.017 * d * sin(pi * t) + 0.018 * (t - 0.5) * s)
            )

        tube(
            brow,
            lambda t: 0.003 + 0.005 * sin(t * pi),
            group("Blink" + k) if d > 0 else face,
            soot,
            11,
            6,
        )
        for j in range(13):
            t = (j + 0.5) / 13
            p = brow(t) + Z * d * 0.011
            lock(
                p,
                P(s * 0.051, -0.024, 0.027 if d > 0 else -0.031),
                0.012,
                face,
                mink if j % 3 == 0 else fur,
            )
    for i in range(4):
        p = q + X * s * 0.027 + Z * (0.037 * i - 0.073)
        arc(
            [
                p,
                p + X * s * 0.046 - F * 0.051,
                p + X * s * 0.061 - F * 0.123 - Z * 0.023,
            ],
            lambda t: 0.012 * (1 - t),
            face,
            soot,
        )
    # Rounded whisker pads, individual follicle dots, and long swept whiskers.
    q = head + P(s * 0.052, 0.177, -0.067)
    oval(q, X * 0.058, Y * 0.057, Z * 0.041, mink, face, 21, 13, uv(568, 377))
    for i in range(12):
        j = i // 4
        x = 0.006 + 0.012 * (i % 4)
        p = q + P(x * s, 0.054 - 6 * x * x, 0.017 - j * 0.012)
        bead(p, 0.0034, face, black, 7)
        pts = [
            p,
            p + P(0.039 * s, 0.024, 0.005),
            p + P(0.092 * s, 0.049, -0.008),
            p + P(s * rf(0.123, 0.174), rf(0.04, 0.093), rf(-0.092, -0.039)),
        ]
        arc(
            pts,
            lambda t: 0.00124 * (1 - 0.913 * t),
            face,
            beige if i % 2 else grey,
            12,
            3,
        )
    arc(
        [
            q + P(0.01 * s, 0.016, -0.025),
            q + P(0.008 * s, 0.021, -0.043),
            q + P(0.005 * s, 0.018, -0.076),
        ],
        lambda t: 0.01 * (1 - t),
        face,
        tusk,
    )
    # Ear bowls, black tip locks and three interwoven smoke ribbons.
    p, tip = ears[s]
    ew = group("Ear" + k)

    def shell(t, v):
        r = 0.089 * (1 - 0.967 * t) ** 0.78
        return (
            p.lerp(tip, t) + X * r * cos(v * tau) + F * r * 0.62 * sin(v * tau),
            ew,
            uv(516 + 19 * cos(v * tau), 278 - 73 * t),
        )

    grid(17, 17, shell, fur, True)
    tube(
        lambda t: p.lerp(tip, t) + F * (0.044 - 0.034 * t),
        lambda t: 0.049 * (1 - t),
        ew,
        soot,
        13,
        8,
    )
    for j in range(21):
        a = rf(0, tau)
        lock(
            p + P(s * 0.063, 0.013, 0.074) + P(0.027 * cos(a), 0.017 * sin(a), 0.024),
            P(s * 0.034, -0.024, 0.116),
            rf(0.008, 0.016),
            ew,
        )
    for j in range(14):
        p0 = tip + P(rf(-0.013, 0.013), rf(-0.016, 0.013), -0.041)
        arc(
            [
                p0,
                tip + X * s * 0.011,
                tip + P(s * 0.022, -0.008, 0.049),
                tip + P(rf(-0.033, 0.043), -0.044, rf(0.067, 0.123)),
            ],
            lambda t: 0.007 * (1 - t),
            ew,
            soot,
        )

    def plume(t):
        return mix("Plume" + k, "Curl" + k, ease((t - 0.29) * 2.289))

    for j in range(6):
        a = j * tau / 6

        def smoke(t):
            return tip + P(
                (0.066 * sin(8 * t + a * 0.337) - 0.071 * t) * s - 0.109 * t * t,
                -0.177 * t * t + 0.039 * cos(a + 9 * t) * t,
                0.347 * t + 0.042 * sin(6 * t + a) * t,
            )

        tube(
            smoke,
            lambda t: (0.012 + 0.063 * t)
            * (0.84 + 0.219 * cos(t * 11 + a))
            * (1 - ease((t - 0.71) * 3.49)),
            plume,
            [haze, mist, blacksmoke, mist, haze, mist][j],
            23,
            7,
        )
for i in range(46):
    p = head + P(rf(-0.103, 0.103), rf(0.048, 0.119), rf(0.077, 0.123))
    lock(p, P(rf(-0.021, 0.021), -0.049, 0.061), rf(0.009, 0.021), face)
oval(
    head + P(0, 0.162, -0.011),
    X * 0.044,
    Y * 0.042,
    Z * 0.081,
    mink,
    face,
    16,
    11,
    uv(602, 335),
)
nosecenter = head + P(0, 0.223, -0.048)


def nosepad(t, v):
    r = 0.039 * (0.176 + 0.824 * sin(pi * t) ** 0.616) * (0.591 + t * 0.617)
    return (
        nosecenter
        + P(r * cos(tau * v), 0.023 * sin(v * tau) * sin(t * pi), 0.042 * t - 0.026),
        face,
        (0, 0),
    )


grid(13, 17, nosepad, nose, True)
for s in sides:
    p = nosecenter + P(0.019 * s, 0.018, -0.003)
    oval(p, X * 0.011, Y * 0.007, Z * 0.006, black, face, 12, 7)
    arc(
        [p + X * s * 0.009, p - Z * 0.006, p - X * s * 0.006 - Z * 0.013],
        0.002,
        face,
        soot,
    )
jaw = group("Jaw")
oval(head + P(0, 0.144, -0.105), X * 0.084, Y * 0.066, Z * 0.024, black, face, 19)
oval(head + P(0, 0.146, -0.116), X * 0.073, Y * 0.058, Z * 0.021, pink, jaw, 16)
oval(
    head + P(0, 0.125, -0.134),
    X * 0.076,
    Y * 0.069,
    Z * 0.039,
    mink,
    jaw,
    18,
    9,
    uv(597, 411),
)
for j in range(22):
    p = head + P(rf(-0.052, 0.052), 0.172, -0.141)
    lock(p, P(0, -0.016, -0.053), rf(0.006, 0.012), jaw, mink)
# Paired pads and separated toes make contact on a common sole plane.
for n, (a, b, c, s, f) in legs.items():
    top = group(n)
    lower = group(n + ".Lower")
    foot = group(n + ".Foot")
    pelt(
        a,
        P(0.148, -0.173, 0.211),
        mix("Root", n, 0.487),
        19,
        P(0.026 * s, -0.071, -0.137),
    )
    for j, (q, r, w) in enumerate([(a, b, top), (b, c, lower)]):
        y = (r - q).normalized()
        x = y.cross(X).normalized()
        z = y.cross(x)

        def thigh(t):
            return q.lerp(r, t) + F * (0.169 if f > 0 and not j else 0.043) * sin(
                t * pi
            )

        def wide(t):
            return 0.147 - 0.061 * t if j == 0 else 0.086 - 0.033 * t

        tube(
            thigh,
            wide,
            w,
            fur,
            17,
            13,
            lambda t, v: uv(446 + 22 * sin(tau * v), 694 + 164 * t),
        )
        for i in range(38 if j == 0 else 21):
            t = rf(0.035, 0.901 if j == 0 else 0.797)
            v = rf(0, tau)
            d = x * cos(v) + z * sin(v)
            q0 = thigh(t) + d * wide(t) * 0.837
            lock(
                q0,
                y * rf(0.043, 0.139 if not j else 0.087) + d * rf(0.021, 0.045),
                rf(0.012, 0.032),
                w,
                mink if i % 5 == 0 else fur,
            )
    oval(b, X * 0.093, Y * 0.091, Z * 0.107, fur, lower, 17, 11, uv(329, 680))
    oval(c, X * 0.077, Y * 0.069, Z * 0.073, fur, foot, 16, 10, uv(433, 911))
    oval(
        c + P(0, 0.049, -0.036),
        X * 0.096,
        Y * 0.108,
        Z * 0.068,
        fur,
        foot,
        18,
        12,
        uv(452, 932),
    )
    oval(c + P(0, 0.017, -0.081), X * 0.078, Y * 0.081, Z * 0.0265, pad, foot, 18, 10)
    for j in range(4):
        u = j - 1.5
        q = c + P(0.048 * u, 0.132 - 0.012 * u * u, -0.054)
        oval(q, X * 0.031, Y * 0.067, Z * 0.047, fur, foot, 13, 8, uv(472, 962))
        oval(q - Z * 0.035, X * 0.026, Y * 0.041, Z * 0.0185, pad, foot, 10, 6)
        arc(
            [q + F * 0.053, q + F * 0.075 - Z * 0.011, q + F * 0.083 - Z * 0.043],
            lambda t: 0.012 * (1 - t),
            foot,
            claw,
        )
        for i in range(3):
            lock(
                q + Z * 0.039 + X * 0.013 * (i - 1), F * 0.053 - Z * 0.021, 0.011, foot
            )
# The mantle covers the raised spine, with longer locks down each side.
for i in range(370):
    u = rf(0.24, 0.72)
    a = rf(-1.13, 1.13)
    p, w, _ = core(u, a / tau)
    outward = X * sin(a) + Z * cos(a)
    lock(
        p - 0.009 * outward,
        P(0.103 * sin(a), -rf(0.087, 0.170), -0.134 * abs(sin(a))) + 0.038 * outward,
        rf(0.016, 0.039),
        w,
        fur if i % 4 else mink,
    )
for side in sides:
    # Blend the ear bases into the crown and frame the ear bowl.
    root, tip = ears[side]
    for j in range(48):
        t = rf(0.06, 0.93)
        for edge in (-1, 1):
            pt = root.lerp(tip, t) + P(edge * 0.072 * (1 - t) ** 0.73, 0.012, 0.0)
            lock(
                pt,
                P(edge * 0.022, rf(0.004, 0.031), rf(0.028, 0.074)),
                rf(0.008, 0.016),
                group(f"Ear.{side}"),
                mink if j % 5 else fur,
            )
    for j in range(65):
        a = rf(-1.4, 1.4)
        p = head + P(side * 0.14 * sin(a), 0.091 * cos(a), 0.103)
        lock(p, P(side * 0.045, -0.091, rf(0.029, 0.077)), rf(0.013, 0.023), face)
# A denser coat along both shoulder seams and the outside of each hip.
for n, (a, b, c, s, f) in legs.items():
    joint_weight = mix("Chest" if f < 0 else "Root", n, 0.356)
    for i in range(128):
        v = rf(-1.32, 1.32)
        t = rf(-0.89, 1)
        p = a + P(
            s * 0.139 * cos(v) * sqrt(1 - t * t),
            0.173 * sin(v) * sqrt(1 - t * t),
            0.199 * t,
        )
        lock(
            p,
            P(s * rf(0.016, 0.058), -0.074, -rf(0.093, 0.182)),
            rf(0.012, 0.036),
            joint_weight,
            mink if i % 5 == 0 else fur,
        )
for side in sides:
    for i in range(64):
        t = rf(0, 1)
        a = rf(0.29, 1.49)
        p = head + P(
            side * 0.174 * sin(a) * sin(t), 0.165 * cos(t) * sin(a), 0.176 * cos(a)
        )
        if p.z > head.z + 0.051:
            lock(
                p,
                P(side * rf(0.016, 0.056), -0.036, rf(0.013, 0.037)),
                rf(0.007, 0.016),
                face,
                fur,
            )
h.finish("A white square in the smoke")
counts = (100, 32, 84, 22, 96, 74)


def pose(name, t, p, key, beat):
    def at(*f):
        return beat("Attack", *(v / 84 for v in f))

    rest = name == "Idle"
    walk = name == "Move"
    air = sin(p) * rest
    sniff = beat("Idle", 0.118, 0.284, 0.319, 0.571)
    sway = sin(p) * walk
    bob = sin(2 * p) * walk
    bank = at(4, 16, 19, 26)
    crouch = at(0, 16, 18, 24)
    turn = at(19, 29, 34, 42)
    load = at(33, 42, 44, 54)
    land = at(38, 42, 43, 51)
    back = at(43, 52, 54, 71)
    f0 = t * 84
    u = min(1, max(0, (f0 - 24) / 15)) if name == "Attack" else 0
    # Tail to nose takeoff, then a gravity arc over fifteen frame intervals.
    lift = 4.905 * (15 / 24) ** 2 * u * (1 - u)
    x = 0.066 * u
    distance = 1.253 * u * at(0, 23, 46, 81)
    hurt = beat("Hit", 0, 0.154, 0.239, 0.489)
    shaken = beat("Hit", 0.17, 0.482, 0.561, 1)
    call = beat("Victory", 0.054, 0.279, 0.489, 0.654)
    roar = beat("Victory", 0.294, 0.414, 0.554, 0.732)
    lick = beat("Victory", 0.557, 0.728, 0.816, 0.998)
    fold = beat("Yield", 0.031, 0.427)
    sag = beat("Yield", 0.227, 0.672)
    sleep = beat("Yield", 0.592, 0.976)
    blink = (
        beat("Idle", 0.331, 0.368, 0.399, 0.432)
        + beat("Idle", 0.879, 0.932, 0.94, 0.987)
        + hurt
        + sleep
    )
    offset = P(
        0.021 * air
        + 0.034 * sway
        - 0.046 * bank
        + x * at(0, 23, 45, 76)
        + 0.074 * hurt
        - 0.044 * shaken
        + 0.053 * call
        - 0.11 * sag,
        distance
        + 0.034 * sniff
        - 0.074 * crouch
        + 0.073 * at(18, 24, 24, 29)
        - 0.112 * hurt
        - 0.054 * shaken
        - 0.041 * call
        + 0.084 * lick
        - 0.046 * fold,
        0.015 * air
        - 0.046 * walk
        + 0.036 * bob
        - 0.123 * crouch
        + lift
        - 0.063 * load
        - 0.031 * land
        - 0.058 * hurt
        - 0.076 * shaken
        + 0.043 * call
        - 0.094 * lick
        - 0.213 * fold
        - 0.182 * sag,
    )
    bq = (
        Q(
            Z,
            0.026 * air
            + 0.043 * sway
            - 0.056 * bank
            + 0.067 * turn
            + 0.157 * hurt
            - 0.089 * shaken
            - 0.108 * call
            + 0.079 * lick
            + 0.127 * sag,
        )
        @ Q(
            Y,
            0.033 * sway
            - 0.043 * bank
            + 0.063 * turn
            - 0.091 * hurt
            - 0.06 * call
            - 0.241 * sag,
        )
        @ Q(
            X,
            0.034 * bob
            + 0.147 * crouch
            - 0.113 * turn
            + 0.157 * load
            - 0.133 * hurt
            + 0.117 * shaken
            - 0.121 * call
            + 0.144 * lick
            + 0.116 * fold,
        )
    )
    key("Root", bq, offset)
    chestQ = Q(
        Y, -0.832 * bank + 0.254 * turn + 0.179 * hurt + 0.133 * call - 0.331 * sleep
    ) @ Q(Z, -0.219 * bank + 0.111 * turn + 0.136 * hurt + 0.093 * call)
    key("Chest", chestQ)
    key(
        "Bib",
        Q(Y, -0.194 * bank + 0.146 * turn + 0.136 * hurt + 0.191 * call),
        P(
            -0.133 * bank,
            0.013 * air + 0.033 * bank + 0.014 * turn,
            0.016 * air + 0.032 * bank,
        ),
    )
    key(
        "Neck",
        Q(
            X,
            0.034 * air
            + 0.133 * sniff
            + 0.073 * bob
            + 0.086 * crouch
            - 0.106 * turn
            + 0.056 * load
            - 0.136 * hurt
            + 0.117 * shaken
            - 0.144 * call
            + 0.164 * lick
            + 0.241 * fold,
        )
        @ Q(
            Z, 0.149 * sniff + 0.163 * bank - 0.136 * hurt + 0.163 * roar + 0.261 * sag
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.127 * sniff
            + 0.476 * bank
            - 0.262 * turn
            - 0.14 * hurt
            + 0.091 * shaken
            - 0.157 * call
            - 0.22 * sleep,
        )
        @ Q(
            X,
            0.027 * air
            + 0.11 * sniff
            + 0.031 * bob
            - 0.101 * bank
            + 0.153 * turn
            - 0.17 * load
            + 0.167 * hurt
            + 0.12 * shaken
            - 0.169 * roar
            + 0.211 * lick
            + 0.197 * sag,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.06 * sniff
            + 0.127 * walk
            + 0.11 * bank
            + 0.392 * turn
            + 0.146 * load
            + 0.32 * hurt
            + 0.108 * shaken
            + 0.46 * roar
            + 0.151 * lick
            + 0.126 * sleep,
        ),
    )
    key(
        "Bob",
        Q(
            Y,
            0.319 * air
            + 0.424 * sniff
            + 0.464 * sway
            + 0.327 * bank
            - 0.721 * turn
            + 0.409 * back
            - 0.583 * hurt
            + 0.49 * call
            + 0.529 * lick
            - 0.673 * fold,
        )
        @ Q(
            X,
            0.144 * bob
            - 0.63 * crouch
            + 0.314 * turn
            + 0.431 * load
            - 0.197 * shaken
            - 0.459 * roar
            + 0.246 * sag,
        ),
    )
    for s in sides:
        k = f".{s}"
        lag = sin(p + s)
        key(
            "Blink" + k,
            Q(
                (X * 0.909 + Y * 0.416 * s).normalized(),
                0.933 * blink + 0.154 * crouch + 0.116 * walk + 0.162 * roar,
            ),
        )
        key(
            "Ruff" + k,
            Q(
                X,
                0.076 * air
                + 0.111 * bob
                - 0.13 * crouch
                + 0.271 * turn
                - 0.156 * load
                - 0.109 * hurt
                + 0.129 * shaken
                + 0.187 * roar
                + 0.128 * fold,
            )
            @ Q(
                Y,
                s
                * (
                    -0.047 * air
                    - 0.064 * walk
                    - 0.184 * turn
                    - 0.16 * roar
                    - 0.218 * sag
                ),
            ),
        )
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.091 * air
                    + 0.198 * sniff
                    + 0.147 * bob
                    + 0.276 * bank
                    + 0.094 * turn
                    - 0.163 * load
                    + 0.317 * hurt
                    + 0.193 * shaken
                    - 0.13 * roar
                    + 0.291 * sleep
                ),
            )
            @ Q(
                X,
                -0.084 * air
                - 0.127 * walk
                - 0.176 * crouch
                - 0.513 * turn
                + 0.131 * load
                - 0.268 * hurt
                - 0.293 * roar
                - 0.317 * fold,
            ),
        )
        key(
            "Plume" + k,
            Q(
                Y,
                0.28 * air
                + 0.317 * sway
                - 0.187 * sniff
                - 0.591 * bank
                + 0.344 * turn
                + 0.436 * hurt
                + 0.226 * shaken
                - 0.174 * call
                + 0.463 * sleep,
            )
            @ Q(
                X,
                -0.088 * air
                - 0.218 * walk
                - 0.254 * bank
                - 0.577 * turn
                + 0.132 * load
                + 0.317 * hurt
                + 0.114 * lick
                - 0.211 * fold,
            ),
        )
        key(
            "Curl" + k,
            Q(
                X,
                0.146 * lag * rest
                + 0.247 * bob
                - 0.127 * sniff
                + 0.276 * bank
                - 0.274 * turn
                + 0.157 * back
                - 0.311 * hurt
                + 0.216 * roar
                + 0.237 * sag,
            )
            @ Q(
                Y,
                s
                * (
                    0.316 * air
                    - 0.216 * walk
                    + 0.156 * bank
                    - 0.421 * load
                    + 0.216 * shaken
                    - 0.167 * call
                    + 0.391 * sleep
                ),
            ),
        )
    for label, (a, b, c, s, f) in legs.items():
        j = 0 if s * f > 0 else 1
        g = (t + j * 0.5) % 1
        v = min(1, g / 0.468)
        stride = 0.182 * (
            (1 - 2 * ease(v)) if g < 0.468 else (2 * (g - 0.468) / 0.532 - 1)
        )
        high = 0.136 * sin(pi * v) * walk
        move = 0
        plant = 0
        if name == "Attack":
            # Only the leading paw breaks the smoke on the first landing frame.
            leading = s > 0 and f < 0
            early = at(18, 24, 38, 39 if leading else (41 if f < 0 else 44))
            plant = at(29, 39, 46 + (1 - j) * 6, 52 + (1 - j) * 6)
            high += (
                lift
                + 0.134 * early * (f < 0)
                + (0.114 * at(31, 38, 39, 44) if f > 0 else 0)
                + (0.086 * at(34, 39, 39, 42) if not leading and f < 0 else 0)
            )
            high += 0.101 * at(20, 24, 24, 31) * (f < 0)
            extra = 0.461 if leading else 0.14 if f < 0 else -0.121
            move = u * 1.253 + plant * extra
            for r in range(3):
                k = 46 + r * 12 + (1 - j) * 6
                move -= (1.253 / 3) * at(k, k + 6, 84, 85)
                high += 0.136 * at(k, k + 3, k + 3, k + 6)
        high += 0.144 * hurt * (f < 0 and s < 0) + 0.227 * call * (f < 0 and s > 0)
        goal = c + P(
            s * (0.103 * fold + 0.101 * sag)
            + 0.079 * turn * (1 - at(31, 39, 44, 53))
            + 0.079 * plant,
            move + stride * walk - 0.134 * fold * f,
            high,
        )
        top, bottom, slide = solve(
            a,
            b,
            c,
            center + offset + bq @ (a - center),
            goal,
            Y + X * s * (0.19 + 0.367 * sag),
        )
        key(label, bq.inverted() @ top, bq.inverted() @ slide)
        key(label + ".Lower", top.inverted() @ bottom)
        key(label + ".Foot", bottom.inverted() @ Q(X, 0.517 * high))


bake(rig, counts, pose)
