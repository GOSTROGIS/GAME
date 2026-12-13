"""Bel Surn, Chandler of the Burnt Parish. Blender 4.3, -- model.glb.

Draw in coordinates of the registry panel. The iron glory and stumps are
separate castings with wicks, and the shoulder wax is pulled down by gravity.
The candle in Bel's hand opens a threshold into the lost cooper's house.
"""

from pathlib import Path
import bpy, sys, random
from math import pi, tau, cos, sin, sqrt, exp, atan2
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Surn", bpy.data.armatures.new("The burnt parish"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Tallow", bpy.data.meshes.new("Chandler"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(9137)
rand = rng.uniform
panel = paint(
    "Chandler's register",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/bel_surn.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.92
shader.inputs["Specular IOR Level"].default_value = 0.148


def enamel(name, color, metal=0, rough=0.58, light=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if light:
        m.use_nodes = True
        s = m.node_tree.nodes["Principled BSDF"]
        s.inputs["Base Color"].default_value = (*color, 1)
        s.inputs["Emission Color"].default_value = (*color, 1)
        s.inputs["Emission Strength"].default_value = light
    return m


soot = enamel("Wick", (0.014, 0.008, 0.006))
coal = enamel("Burnished black", (0.082, 0.057, 0.041), 0.68, 0.42)
iron = enamel("Pitted iron", (0.038, 0.031, 0.029), 0.63, 0.49)
gold = enamel("Bell metal", (0.427, 0.225, 0.087), 0.72, 0.4)
brass = enamel("Antique brass", (0.211, 0.096, 0.038), 0.62, 0.53)
wax = enamel("Beeswax", (0.462, 0.257, 0.108))
pale = enamel("Flake white", (0.685, 0.46, 0.23))
stump = enamel("Tallow", (0.576, 0.388, 0.218))
darkwax = enamel("Comb", (0.252, 0.117, 0.041))
skin = enamel("Carmine", (0.17, 0.041, 0.02))
scar = enamel("Dry carmine", (0.27, 0.078, 0.034))
clot = enamel("Scab", (0.079, 0.019, 0.011))
nail = enamel("Amber nail", (0.255, 0.114, 0.054))
cloth = enamel("Singe", (0.039, 0.025, 0.018))
lining = enamel("Velvet", (0.014, 0.011, 0.01))
leather = enamel("Leather", (0.084, 0.047, 0.027))
rope = enamel("Hemp", (0.163, 0.099, 0.058))
rush = enamel("Oakum", (0.269, 0.175, 0.104))
flame = enamel("Aureole", (1, 0.238, 0.019), light=2.5)
heart = enamel("Hot heart", (1, 0.776, 0.245), light=4)
blue = enamel("Blue hour", (0.014, 0.276, 0.946), light=2.2)
frost = enamel("Blue ice", (0.28, 0.895, 1), light=3.6)
ember = enamel("Cold ash", (0.032, 0.073, 0.157), light=1.1)
eye = enamel("Glass eye", (0.026, 0.012, 0.006), 0.15, 0.18)
milk = enamel("Ash bone", (0.628, 0.457, 0.257))
S = 780


def world(p):
    x, y, d = p
    return V(((x - 512) / S, -d / S, (1490 - y) / S))


def blend(a, b, t):
    return a * (1 - t) + b * t


def peak(t, mid, width):
    return exp(-(((t - mid) / width) ** 2))


def grid(name, fn, n, m, mat, uvfn=None):
    obj = b.grid(name, lambda u, v: world(fn(u, v)), n, m, mat)
    if uvfn:

        def texture(i):
            u = (i % (n + 1)) / n
            v = (i // (n + 1)) / m
            x, y = uvfn(u, v)
            return x / 1024, 1 - y / 1536

        uv(obj, texture)
    return obj


def orb(p, rx, ry, rd, mat, n=10):
    x, y, z = p
    grid(
        "Drop",
        lambda u, v: (
            x + rx * cos(tau * u) * sin(pi * v),
            y - ry * cos(pi * v),
            z - rd * sin(tau * u) * sin(pi * v),
        ),
        n,
        max(4, n // 2),
        mat,
    )


def curve(points):
    pts = list(map(V, points))

    def at(t):
        f = max(0, min(0.999999, t)) * (len(pts) - 1)
        i = int(f)
        u = f - i
        a, c, d, e = (
            pts[max(i - 1, 0)],
            pts[i],
            pts[i + 1],
            pts[min(i + 2, len(pts) - 1)],
        )
        return c + 0.5 * u * (
            (d - a) + u * (2 * a - 5 * c + 4 * d - e + u * (-a + 3 * c - 3 * d + e))
        )

    return at


def line(fn, r, mat, n=16, m=6):
    if not callable(fn):
        fn = curve(fn)
    if m <= 6:
        n = max(3, round(n * 0.86))
        m = max(4, m - 1)
    if not callable(r):
        start, end = r if isinstance(r, tuple) else (r, r)
        r = lambda t: blend(start, end, t)
    frame = []
    for i in range(n + 1):
        t = i / n
        d = (V(fn(min(1, t + 0.0001))) - V(fn(max(0, t - 0.0001)))).normalized()
        u = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ u
        frame.append((u, u.cross(d)))
        prev = d

    def section(t, v):
        u, w = frame[round(t * n)]
        return V(fn(t)) + r(t) * (u * cos(tau * v) + w * sin(tau * v))

    return grid("Thread", section, n, m, mat)


def hoop(fn, rad, mat, n=32, m=6):
    line(fn, rad, mat, n, m)


def rows(data, v):
    f = v * (len(data) - 1)
    i = min(int(f), len(data) - 2)
    return [blend(x, y, f - i) for x, y in zip(data[i], data[i + 1])]


def profile(name, data, mat, uvfn=None, n=36, modify=None):
    def fn(t, v):
        x, y, d, rx, rd = rows(data, v)
        a = tau * t
        if modify:
            return modify(a, v, x, y, d, rx, rd)
        return (x + rx * sin(a), y, d + rd * cos(a))

    return grid(name, fn, n, len(data) - 1, mat, uvfn)


def fire(p, size, tilt, lit=flame, core=heart):
    x, y, z = p
    for k, mat in enumerate([lit, core]):
        h = size * (1 - k * 0.34)

        def burn(u, v):
            rr = h * 0.156 * sin(pi * v) ** 0.78 * (1.53 - v)
            return (
                x
                + tilt * v * v
                + h * 0.051 * sin(v * tau + tilt * 0.24)
                + rr * cos(u * tau),
                y - h * v,
                z + rr * sin(u * tau) + k * 0.069 * size,
            )

        grid("Flame", burn, 8, 7, mat)


def drip(p, q, w, mat=wax):
    a = V(p)
    c = V(q)
    fn = curve([a, a.lerp(c, 0.397) + V((rand(-3, 3), 0, 2)), c])
    line(
        fn, lambda t: w * (0.33 + 0.75 * (1 - t) ** 3 + 0.091 * sin(13 * t)), mat, 8, 6
    )
    orb(c, w * 0.456, w * 0.834, w * 0.436, mat, 7)


def candle(p, h, w, lit=False, tilt=0):
    x, y, z = p
    line([p, (x + tilt, y - h, z)], (w, w * 0.896), stump, 3, 11)
    orb((x + tilt, y - h, z), w * 0.918, 0.23 * w, w * 0.918, pale, 10)
    line([(x + tilt, y - h, z), (x + tilt + 2, y - h - 6, z)], 1.4, soot, 2, 5)
    if lit:
        fire((x + tilt + 1, y - h - 4, z), rand(15, 24), rand(-6, 4))
    if w > 7:
        drip(
            (x + tilt, y - h + 2, z + w * 0.765),
            (x + tilt + 1, y - h + rand(0.4, 0.9) * h, z + w),
            w * 0.37,
            pale,
        )


# The taper, pan and hooks have independent transforms inherited from the
# gripping hands. The hem and bangles can trail the weight of a step.
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, parent=None, end=None):
    bone = bones.new(name)
    bone.head = world(p)
    bone.tail = world(end) if end is not None else bone.head + Z * 0.088
    if parent:
        bone.parent = bones[parent]


joint("Root", (512, 853, 0))
joint("Spine", (512, 691, 0), "Root")
joint("Head", (510, 272, 0), "Spine")
joint("Lid", (477, 155, 127), "Head")
joint("Jaw", (516, 177, 91), "Head")
joint("Veil", (559, 188, 176), "Head")
joint("Flames", (361, 49, 0), "Head")
arms = {
    -1: ((359, 360, 0), (250, 533, 18), (159, 343, 127)),
    1: ((645, 356, -5), (765, 584, 72), (762, 574, 187)),
}
for s in (-1, 1):
    t = "." + str(s)
    a, k, h = arms[s]
    joint("Arm" + t, a, "Spine", k)
    joint("Forearm" + t, k, "Arm" + t, h)
    joint("Hand" + t, h, "Forearm" + t)
    joint("Drape" + t, (k[0], k[1] - 10, k[2]), "Forearm" + t)
    joint("Foot" + t, (512 + s * 113, 1475, -s * 38), "Root")
for i in range(8):
    joint("Skirt." + str(i), (512, 666, 0), "Root")
joint("Apron", (557, 586, 212), "Root")
for i in range(3):
    joint("Bell." + str(i), (394 + i * 29, 564, 215), "Root")
joint("Pan", (694, 487, 242), "Hand.1")
joint("Taper", (234, 252, 193), "Hand.-1")
joint("Spark", (225, 199, 193), "Taper")
for n in ["Threshold", "Lintel", "Left post", "Right post", "Conflagration"]:
    joint(n, (512, 1490, 0))
bpy.ops.object.mode_set(mode="OBJECT")
# The skull flares into a long red pan of wax. Melted red drips hang
# from its underside, each meeting a candle rim on the upper arc.
b.bone = "Head"


def cranial(u, v):
    a = tau * u
    x = 253 + 254 * v
    w = sin(pi * v) ** 0.35
    return V(
        (
            x,
            88 + 38 * v + w * cos(a) * (47 + 21 * v + 1.9 * sin(a * 8 + v * 9)),
            -57 + 83 * v + sin(a) * 97 * w,
        )
    )


grid("Mara's altar", cranial, 52, 34, skin)
for j in range(20):
    v = 0.059 + 0.041 * j
    u = 0.18 + rand(-0.085, 0.044)
    p = cranial(u, v)
    fn = lambda t: cranial(u + 0.17 * t, v + 0.014 * sin(7 * t))
    line(fn, (rand(2.7, 5.8), 1.2), scar if j % 3 else clot, 10)
    if j % 3:
        drip(
            p,
            p + V((rand(-9, 8), rand(23, 56), 2)),
            rand(3, 8),
            scar if j % 4 == 0 else skin,
        )
for j in range(37):
    a = rand(0.46, 0.87)
    v = rand(0.13, 0.83)
    p = cranial(a, v)
    line(
        lambda t: cranial(a + 0.049 * sin(t * pi * 0.67), v - 0.069 * t),
        (rand(1.5, 4), 0.62),
        scar if j % 4 else clot,
        9,
        4,
    )
    if j % 4 == 0:
        drip(p, p + V((rand(-7, 5), rand(13, 51), -5)), 3.7, skin)
pos = [
    (0.40, 0.084),
    (0.58, 0.107),
    (0.37, 0.189),
    (0.49, 0.232),
    (0.616, 0.243),
    (0.347, 0.311),
    (0.53, 0.346),
    (0.404, 0.414),
    (0.596, 0.453),
    (0.338, 0.489),
    (0.507, 0.505),
    (0.371, 0.593),
    (0.571, 0.594),
    (0.451, 0.678),
    (0.62, 0.70),
    (0.52, 0.769),
]
for i, (u, v) in enumerate(pos):
    b.bone = "Head"
    x, y, d = cranial(u, v)
    y = max(44, y)
    h = rand(22, 31)
    w = rand(8.5, 11.5)
    tilt = rand(-8, 3)
    orb((x, y, d), w * 1.49, 8, w * 1.32, scar)
    candle((x, y + 2, d), h, w, False, tilt)
    b.bone = "Flames"
    fire((x + tilt + 2, y - h - 3, d), rand(13, 21), rand(-5, 3))
b.bone = "Head"
jaw = [
    (474, 64, -4, 11, 12),
    (472, 78, 26, 48, 58),
    (477, 99, 49, 64, 74),
    (483, 122, 63, 62, 70),
    (490, 137, 66, 61, 72),
    (493, 151, 68, 58, 68),
    (497, 166, 71, 61, 71),
    (503, 177, 79, 55, 70),
    (508, 186, 86, 53, 69),
    (511, 198, 88, 46, 64),
    (514, 214, 88, 39, 68),
    (517, 225, 91, 26, 60),
    (518, 232, 91, 7, 42),
]


def turning(a, v, x, y, z, rx, rd):
    xx = x + rx * sin(a)
    relief = (
        5 * peak(xx, 460, 17) * peak(y, 176, 16)
        - 14 * peak(xx, 475, 21) * peak(y, 153, 13)
        + 12 * peak(xx, 480, 24) * peak(y, 138, 11)
        + 16 * peak(xx, 509, 13) * peak(y, 169, 20)
    )
    return (xx, y + sin(a) * 5, z + rd * cos(a) + max(0, cos(a)) * relief)


def portrait_uv(t, v):
    x, y, z = turning(t * tau, v, *rows(jaw, v))
    # The cover of wax sweeps across the temple. Never wrap the eye around
    # the rear of the skull, or interpolate across the nearest flame.
    if cos(t * tau) < -0.02:
        return (470 + 19 * sin(t * tau), 112 + 18 * v)
    return (min(539, max(431, x)), y)


profile("Poured face", jaw, panel, portrait_uv, 64, turning)
# The molten reds resolve into the pale flows along the right ear.
for i in range(8):
    a = 0.504 + i * 0.19

    def run(t):
        v = 0.07 + t * (0.39 + 0.055 * sin(3 * i))
        p = V(turning(a + 0.089 * sin(4 * t + 0.6 * i), v, *rows(jaw, v)))
        return p + V((1, 0, 1))

    line(
        run, lambda t: 0.97 + 1.74 * sin(t * pi), [scar, skin, darkwax, skin][i % 4], 12
    )
for i in range(4):
    fn = curve(
        [
            (421, 71 + i * 2, 54 + i * 6),
            (453, 79 + 3 * i, 95),
            (494, 93 + 3 * i, 111),
            (513, 104 + 3 * i, 111),
            (532, 123 + 5 * i, 107),
        ]
    )
    line(fn, lambda t: 0.48 + 1.13 * sin(pi * t), [scar, clot, skin, scar][i], 16, 4)
orb((534, 139, 39), 17, 26, 19, skin, 18)
hoop(lambda t: (546, 139 + 19 * sin(t * tau), 38 + 11 * cos(t * tau)), 3.5, scar, 21)
for j in range(7):
    q = (544 + rand(-5, 4), 138 + rand(-7, 12), 5 + 13 * j)
    drip(q, (q[0] + rand(-5, 8), 196 + 26 * sin(j), q[2]), rand(4, 10), darkwax)

# A single visible glass eye, a pitted socket and a high folded eyebrow.
orb((475, 154, 135), 18.3, 11.8, 9, soot, 20)
orb((475, 154, 140), 10, 10, 9, eye, 22)
orb((478, 153, 148.8), 4.2, 4.3, 1.52, brass, 16)
orb((478, 153, 149.6), 3.45, 3.57, 1.5, soot, 16)
orb((480.3, 151.2, 151.2), 1.56, 1.56, 1.22, milk, 10)
orb((474.4, 156.7, 149.2), 0.75, 0.75, 0.78, gold, 8)


def eyelid(t, sign):
    return (
        456 + t * 37,
        155 + sin(pi * t) * sign * 8.6 - 1.8 * t,
        139 + 8 * sin(pi * t) + 3 * t,
    )


line(lambda t: eyelid(t, 1), lambda t: 1.3 + 2 * sin(pi * t), darkwax, 20, 7)
line(lambda t: V(eyelid(t, 1)) + V((0, 3, -2)), 2.2, wax, 20)
b.bone = "Lid"
line(lambda t: eyelid(t, -1), 3.5, darkwax, 20, 7)
line(lambda t: V(eyelid(t, -1)) + V((0, 1.9, 1.8)), 1.57, soot, 21)
b.bone = "Head"
for j in range(4):
    line(
        [
            (431 + j * 5, 121 - j * 5, 97 + j * 6),
            (450, 139 - 4 * j, 125),
            (465, 138 - 3 * j, 140),
            (478, 135 - j * 3, 151),
            (498, 143 - j * 3, 155),
        ],
        lambda t: (1.26 + 1.34 * sin(pi * t)) * (1 - 0.6 * j / 4),
        [darkwax, wax, pale, darkwax][j],
        22,
    )
for a in (-1, 1):
    line(
        [(443, 154 + a * 2, 107), (456, 157 + a * 7, 134), (465, 156 + a * 9, 142)],
        (2.6, 0.7),
        darkwax,
    )
line(
    [(460, 172, 129), (473, 178, 142), (482, 185, 152), (495, 184, 155)],
    (3.3, 1.3),
    darkwax,
)
line(
    [(451, 160, 123), (469, 170, 135), (474, 173, 142), (488, 178, 152)], (3, 1.5), wax
)
line(
    [(503, 143, 147), (507, 162, 160), (513, 172, 173), (520, 179, 171)],
    (7, 5),
    wax,
    14,
    10,
)
for x, y, d in [(502, 178, 161), (519, 177, 172)]:
    orb((x, y, d), 5, 2.7, 3, soot)
    line(
        [
            (x - 5, y + 2, d),
            (x - 4, y - 4, d + 1),
            (x, y - 6, d + 3),
            (x + 6, y + 1, d + 2),
        ],
        (2, 1),
        darkwax,
    )


# The cooper's smile is asymmetric. Length and pitch change tooth by tooth.
def grin(t):
    return V(
        (
            479 + 69 * t,
            182 + 13 * t + 7.8 * sin(pi * t),
            148 + 18 * sin(pi * 0.94 * t) + 6 * t,
        )
    )


grid(
    "Hollow grin",
    lambda t, v: grin(t) + Y * (v - 0.5) * (2 + 12 * sin(t * pi) ** 0.52),
    26,
    4,
    soot,
)
line(lambda t: grin(t) - Y * (3.4 + 3.7 * sin(t * pi)), (1.65, 2.61), clot, 21)
for j in range(11):
    p = grin(0.103 + 0.075 * j) + Z * 1.7
    h = rand(2.9, 6.3)
    line(
        [p - Y * 5, p + V((rand(-2, 1), h - 5, 0))],
        (2.51, 1.93),
        [darkwax, wax, stump, wax][j % 4],
        3,
    )
b.bone = "Jaw"
line(lambda t: grin(t) + Y * (1.5 + 6 * sin(t * pi)) + Z * 0.82, 3, clot, 25)
for j in range(8):
    p = grin(0.206 + 0.077 * j) + Z * 1.74
    line([p + Y * 6.5, p + V((1, rand(1, 4), 0))], (2.8, 2.1), wax, 3)
line(
    [(475, 189, 138), (490, 204, 158), (519, 213, 162), (541, 209, 150)],
    (4.8, 2.1),
    darkwax,
)
line(
    [(486, 205, 131), (499, 217, 148), (520, 222, 152), (538, 216, 146)],
    (6.2, 4.2),
    wax,
)
for x, y, z, h in [(494, 208, 146, 38), (518, 219, 144, 51), (530, 214, 142, 33)]:
    drip((x, y, z), (x + 4, y + h, z), 5, wax)
b.bone = "Head"
# A molten brow sweeps over the missing eye, then divides into ribbons
# with alternating glossy ridges and open holes against the neck.
for j in range(7):
    fn = curve(
        [
            (418 + j * 5, 87 + 5 * j, 56),
            (473 + j * 3, 100 + 4 * j, 125),
            (513 + j * 2, 123 + 4 * j, 152),
            (546 + j * 4, 161 + 3 * j, 169 - j * 4),
            (560 + 6 * j, 204, 170 - 5 * j),
            (566 + 7 * j, 247, 168 - 6 * j),
        ]
    )
    line(
        fn,
        lambda t: (3 + 4.5 * sin(pi * t)) * (1 if j % 2 == 0 else 0.72),
        [darkwax, wax, wax, pale, wax, darkwax, wax][j],
        22,
    )
b.bone = "Veil"


def veil(t, v):
    top = V((512 + 43 * t, 120 + 43 * t, 149 - 73 * t))
    mid = V((545 + 51 * t, 172 + 22 * t, 179 - 91 * t))
    hem = V(
        (
            567 + 51 * t,
            312 + 92 * peak(t, 0.25, 0.12) - 65 * peak(t, 0.5, 0.16) + 36 * sin(t * 17),
            184 - 51 * t,
        )
    )
    p = (
        blend(top, mid, min(1, v * 3))
        if v < 1 / 3
        else blend(mid, hem, ((v - 1 / 3) * 1.5))
    )
    p.x += 5 * sin(12 * v + t * 8) * v
    p.z += 8 * sin(24 * t - 5 * v) + 2.9 * sin(51 * t + 3 * v)
    return p


grid("Fallen cheek", veil, 42, 23, panel, lambda u, v: (530 + 38 * u, 151 + 48 * v))
for j in range(11):
    t = (j + 0.32) / 11
    fn = lambda v: veil(t, v) + V((2 * sin(v * 15) * v, 0, 3))
    line(
        fn,
        lambda v: 1.2 + (5.5 + 1.7 * sin(15 * v + j)) * (1 - v) ** 1.22,
        wax if j % 3 else darkwax,
        23,
    )
    line(
        lambda v: fn(v) + Z * (1.52 + 4 * (1 - v) ** 1.3),
        lambda v: 0.6 + 1.36 * (1 - v),
        pale if j % 3 else wax,
        18,
        4,
    )
    p = fn(1)
    drip(p, p + V((rand(-4, 6), rand(9, 51), rand(1, 4))), 4.5, wax)
# Pinched seams and flaking wax on a broad, high iron collar.
b.bone = "Spine"
torso = [
    (500, 190, 16, 53, 62),
    (502, 243, 14, 65, 69),
    (505, 268, 11, 128, 92),
    (501, 302, 10, 167, 111),
    (499, 362, 4, 197, 145),
    (502, 417, 9, 192, 162),
    (509, 476, 11, 161, 153),
    (510, 515, 10, 150, 143),
    (512, 576, 5, 158, 149),
    (515, 682, 0, 177, 152),
]


def chest(a, v, x, y, d, rx, rd):
    dr = 1 + (0.043 * sin(a * 31 + v * 4) + 0.034 * cos(a * 23 - v * 2)) * (v > 0.26)
    return x + rx * sin(a) * dr, y + 7 * cos(3 * a) * v, d + rd * cos(a) * dr


def breast(t, v):
    x, y, d = chest(t * tau, v, *rows(torso, v))
    if cos(t * tau) < 0:
        return (363 + sin(t * tau) * 34, 375 + 139 * v)
    return (max(352, min(x, 614)), min(y, 538))


profile("Funeral damask", torso, panel, breast, 88, chest)


# Thin alternating tallow filaments over the open collarbone.
def sheet(t, v):
    a = t * tau
    v0 = peak(v, 0.29, 0.188)
    x = 494 + 12 * v
    y = 151 + v * 158 + v**4 * (31 * cos(11 * a) + 17 * sin(19 * a) + 12 * sin(6 * a))
    r = 65 - 9 * v0 + 90 * v**2.48 - 25 * peak(v, 0, 0.098)
    ripple = (
        4 * cos(17 * a - v * 2.41) + 5 * cos(11 * a + v * 1.7) + 3 * sin(7 * a + v * 2)
    )
    return V((x + sin(a) * (r + ripple), y, 16 + cos(a) * (r * 0.81 + ripple)))


orb((497, 168, 16), 57, 75, 52, darkwax, 27)
grid(
    "Collar of pooled wax",
    sheet,
    96,
    25,
    panel,
    lambda t, v: (480 + 21 * sin(t * tau) + 7 * cos(3 * t * tau), 225 + 46 * v),
)
for j in range(24):
    a = j / 24
    fn = lambda t: sheet(a + 0.008 * cos(7 * t + j), t)
    line(
        fn,
        lambda t: 1.25 + 3.89 * sin(t * pi) ** 0.81,
        [darkwax, wax, wax, pale][j % 4],
        21,
        5,
    )
    q = fn(1)
    end = q + V((rand(-14, 14), rand(12, 50), 4))
    drip(q, end, rand(2.5, 6), darkwax if j % 2 else wax)


def glory(t):
    a = t * tau
    return V((503 + 169 * sin(a), 284 + 73 * cos(a), 4 + 173 * cos(a)))


hoop(glory, 9, iron, 80, 10)
hoop(lambda t: glory(t) + Y * 7, 3, coal, 76)
for i in range(18):
    t = (i + 0.37) / 18
    p = glory(t)
    direction = V((sin(t * tau), 0.61 + 0.86 * cos(t * tau), cos(t * tau))).normalized()
    axis = direction.orthogonal().normalized()
    other = direction.cross(axis)
    line([p, p + direction * (64 if i % 2 == 0 else 49)], (11.6, 1), coal, 4, 9)
    line([p - direction * 7, p + direction * 11], 12.4, iron, 3, 9)
    for d in (-4, 10):
        hoop(
            lambda u: p
            + d * direction
            + 12.1 * (axis * sin(tau * u) + other * cos(tau * u)),
            1.5,
            brass if i % 3 == 0 else coal,
            13,
            5,
        )


# Rope, metal keeper and rectangular buckle.
def cable(fn, r, twists, n, mat=rope):
    for j in range(3):
        phase = j * tau / 3

        def braid(t):
            c = V(fn(t))
            axis = (V(fn(min(1, t + 0.0001))) - V(fn(max(0, t - 0.0001)))).normalized()
            u = (Z if abs(axis.z) < 0.89 else Y).cross(axis).normalized()
            v = axis.cross(u)
            a = phase + tau * t * twists
            return c + (u * cos(a) + v * sin(a)) * r * 0.54

        line(braid, r * 0.56, rush if j == 2 else mat, n, 4)


for j in range(2):
    cable(
        lambda t: (
            510 + (162 + j * 4) * sin(tau * t),
            491 + j * 15 + 8 * sin(t * tau + j * 3),
            9 + (157 + j * 4) * cos(tau * t),
        ),
        10,
        25,
        154,
    )
b.bone = "Root"


def band(t, v):
    return (
        513 + (172 + v * 8) * sin(t * tau),
        524 + 42 * v + 8 * cos(tau * t),
        2 + (158 + v * 7) * cos(tau * t),
    )


grid("Girth", band, 62, 5, panel, lambda t, v: (447 + sin(t * tau) * 39, 529 + 34 * v))
for v in (0, 1):
    line(lambda t: band(t, v), 3, leather, 70)
line(
    [
        (486, 531, 169),
        (545, 533, 170),
        (548, 570, 170),
        (486, 571, 169),
        (486, 531, 169),
    ],
    3.8,
    brass,
    32,
)
line([(517, 531, 168), (517, 554, 176)], 3.5, gold, 4)
for x in range(388, 639, 22):
    z = 163 * sqrt(max(0, 1 - ((x - 513) / 176) ** 2))
    orb((x, 552, z + 5), 3.1, 3.4, 4.4, brass)
# Wide sleeves are weighted in three lengths. Cloth hangs from below the
# moving cuff, so each edge can settle separately after a lift.
for s in (-1, 1):
    t = "." + str(s)
    a, k, h = map(V, arms[s])
    b.bone = "Arm" + t

    def upper(u, v):
        center = a.lerp(k, v)
        rad = 73 + 11 * sin(8 * u * tau + 3 * v) + 18 * sin(pi * v)
        return center + V(
            (cos(tau * u) * rad, -s * cos(tau * u) * rad * 0.59, sin(tau * u) * rad)
        )

    grid(
        "Shoulder",
        upper,
        48,
        12,
        panel,
        lambda u, v: (308 + 46 * cos(tau * u), 364 + 128 * v),
    )
    orb(a, 66, 76, 61, cloth)
    for j in range(12):
        angle = j * tau / 12
        x = a.x + 75 * cos(angle)
        z = a.z + 74 * sin(angle)
        p = (a.x + 36 * cos(angle), a.y - 64, a.z + 39 * sin(angle))
        line(
            [
                p,
                (x, a.y - 34, z * 0.83),
                (x, a.y + 6, z),
                (x - 9 * s, a.y + 42, z * 0.88),
            ],
            (8, 2.3),
            wax if j % 4 == 0 else rope,
            10,
            5,
        )
        if j % 4 == 0:
            drip((x, a.y - 27, z * 0.92), (x, a.y + rand(31, 74), z * 0.94), 4.7, wax)
    b.bone = "Forearm" + t
    line(
        [k, k.lerp(h, 0.42) + Z * 9, h],
        (46 if s < 0 else 49, 19 if s < 0 else 25),
        skin,
        9,
        15,
    )
    for j in range(6):
        fn = lambda u: k.lerp(h, u) + V(
            ((33 - 18 * u) * cos(j * tau / 6), 0, (31 - 15 * u) * sin(j * tau / 6))
        )
        line(fn, (4, 2.2), scar if j % 2 else clot, 11, 4)
    end = k.lerp(h, 0.627 if s < 0 else 0.88)

    def sleeve(u, v):
        center = k.lerp(end, v)
        rad = 62 + 14 * sin(7 * tau * u + v) + 8 * v
        if s < 0:
            return center + V(
                (
                    cos(tau * u) * rad,
                    -cos(tau * u) * rad * 0.29,
                    sin(tau * u) * rad * 0.97,
                )
            )
        return center + V((sin(tau * u) * rad, -cos(tau * u) * rad, 0))

    grid(
        "Turned cuff",
        sleeve,
        54,
        11,
        panel,
        lambda u, v: (205 + 27 * cos(tau * u), 416 + v * 166),
    )
    for d in (0.87, 0.96):
        line(lambda u: sleeve(u, d), 4, rope if d > 0.9 else rush, 64, 5)
    line(lambda u: sleeve(u, 1), 7, lining, 54)
    grid("Sleeve lining", lambda u, v: sleeve(u, 1).lerp(end, v), 54, 2, lining)
    for j in range(26):
        p = sleeve(j / 26, 0.866)
        orb(p, 2.2, 3, 2, brass, 6)
    for j in range(6):
        p = V(sleeve(j / 6, 0.94))
        line([p, p + V((9 * s, 44, 7)), p + V((16 * s, 53, 7))], (3, 0.8), rope, 9, 4)
    b.bone = "Drape" + t

    def hanging(u, v):
        a = tau * u
        y0 = k.y - 112 if s < 0 else k.y - 26
        length = 523 if s < 0 else 395
        y = y0 + v * (length + 41 * sin(5 * a) + 46 * cos(9 * a) + 17 * sin(15 * a))
        width = (
            48
            + 49 * sin(pi * v)
            + 12 * cos(9 * a + 1.9 * v)
            + 19 * sin(7 * a - v * 0.9)
        )
        x = k.x + s * ((53 if s < 0 else 10) + 30 * v) + width * sin(a)
        z = k.z + 21 + width * cos(a) * (1 + v * 0.28)
        return V((x, y, z))

    grid(
        "Riven sleeve",
        hanging,
        86,
        32,
        panel,
        lambda u, v: (
            332 + 81 * sin(tau * u) + 17 * sin(13 * v),
            1062 + 228 * v + 29 * cos(2 * tau * u),
        ),
    )
    line(lambda u: hanging(u, 1), 3.7, leather, 140)
    for j in range(11):
        q = j / 11
        line(
            lambda v: hanging(q, v),
            lambda v: 1.4 + 1.2 * sin(v * 23) ** 2,
            rush if j % 4 == 1 else leather,
            33,
            4,
        )
        p = hanging(q, 1)
        line(
            [p, p + Y * 18 + X * 6, p + Y * 37 - X * 4, p + Y * 42 + Z * 4],
            (2.4, 0.5),
            rope,
            9,
            4,
        )
        if j % 5 == 0:
            cable(lambda v: hanging(q + 0.03 * v, v), 4.3, 18, 85)


# Raised left hand. Tendons, knuckles, nails and a thumb behind the wick.
def finger(points, radius, tip=True):
    fn = curve(points)

    def width(t):
        return radius * (
            1 - 0.47 * t + 0.16 * peak(t, 0.34, 0.08) + 0.11 * peak(t, 0.683, 0.059)
        )

    line(fn, width, skin, 15, 9)
    line(lambda t: fn(t) + Z * (0.95 * width(t)), (radius * 0.18, 0.63), scar, 13, 4)
    for j in (0.34, 0.68):
        c = fn(j)
        line(
            lambda t: fn(j + 0.019 * sin(t * pi))
            + V((0, width(j) * cos(t * pi), width(j) * sin(t * pi))),
            1.04,
            clot,
            8,
            4,
        )
    if tip:
        end = fn(1)
        direction = (end - fn(0.945)).normalized()
        line(
            [
                fn(0.834) + Z * width(0.836) * 0.74,
                end + Z * width(1) * 0.73,
                end + direction * 4,
            ],
            (radius * 0.404, 0.61),
            nail,
            7,
            6,
        )


b.bone = "Hand.-1"
line(
    [(159, 343, 127), (158, 314, 144), (166, 292, 154), (186, 268, 166)],
    (20, 26),
    skin,
    9,
    13,
)
for i in range(4):
    p = (151 + 5 * i, 348, 141)
    q = (159 + 9 * i, 289, 173)
    line([p, (154 + 8 * i, 317, 164), q], (2.6, 3.5), scar, 9)
finger(
    [
        (174, 296, 137),
        (182, 267, 150),
        (199, 244, 172),
        (225, 244, 183),
        (236, 242, 182),
    ],
    11.5,
)
finger(
    [
        (164, 290, 169),
        (164, 264, 178),
        (180, 242, 191),
        (211, 232, 199),
        (233, 230, 204),
    ],
    9.6,
)
finger(
    [
        (171, 296, 175),
        (181, 275, 181),
        (199, 260, 204),
        (218, 259, 211),
        (247, 258, 201),
    ],
    9.7,
)
finger([(171, 303, 175), (195, 276, 178), (207, 277, 193), (216, 291, 194)], 9.1)
finger([(163, 306, 168), (169, 291, 184), (186, 281, 196), (198, 293, 199)], 8.5)
b.bone = "Taper"
line([(240, 271, 193), (226, 201, 193)], (11, 9.6), stump, 3, 15)
orb((226, 201, 193), 10, 2, 10, pale)
line([(227, 202, 193), (225, 193, 193)], 1.8, soot, 2)
for i in range(3):
    drip((222 + i * 5, 206, 201), (226 + i * 6, rand(212, 225), 203), 3.6, pale)
b.bone = "Spark"
fire((225, 197, 193), 45, 11, blue, frost)
# Hammered pan. The underside rests on the palm, with the three longest
# fingers following the curve up its outer wall.
b.bone = "Pan"
bowl = [
    (683, 448, 258, 122, 107),
    (683, 476, 257, 121, 106),
    (683, 519, 256, 112, 99),
    (683, 549, 255, 94, 83),
    (683, 571, 254, 66, 58),
    (683, 579, 254, 41, 40),
    (683, 576, 254, 1, 1),
]
profile(
    "Cooper's pan",
    bowl,
    panel,
    lambda u, v: (681 + 71 * sin(tau * u), 451 + 71 * v + 6 * cos(4 * u * tau)),
    56,
)
orb((683, 450, 258), 121, 15, 107, darkwax, 36)
for j in range(36):
    a = j * tau / 36
    p = V((683 + 117 * sin(a), 442 + rand(-5, 5), 258 + 104 * cos(a)))
    orb(p, rand(8, 17), rand(5, 14), 12, stump if j % 3 else wax, 8)
    if j % 2:
        drip(
            p + V((9 * sin(a), -3, 9 * cos(a))),
            p + V((8 * sin(a), rand(16, 58), 8 * cos(a))),
            rand(4.5, 8.6),
            stump,
        )
for y, r, w, m in [
    (446, 123, 5, gold),
    (454, 122, 2, brass),
    (477, 121, 2.4, iron),
    (481, 120, 1.7, gold),
    (554, 90, 2.6, brass),
]:
    hoop(lambda t: (683 + r * sin(t * tau), y, 258 + 0.88 * r * cos(t * tau)), w, m, 58)
for j in range(23):
    angle = tau * j / 23
    orb((683 + 120 * cos(angle), 467, 257 + 107 * sin(angle)), 3.1, 3.1, 3.1, brass)
for j in (-1, 1):
    x = 683 + j * 84
    line([(x, 451, 334), (x, 447, 357), (x, 461, 357)], 6, brass, 7)
    hoop(lambda t: (x + 17 * cos(t * tau), 475 + 21 * sin(t * tau), 359), 3, gold, 24)
for j in range(39):
    a = tau * j / 39
    p = V((683 + rand(35, 99) * sin(a), 451, 258 + rand(41, 93) * cos(a)))
    q = p + V((rand(-34, 31), rand(-55, -12), rand(-21, 21)))
    r = rand(6, 12)
    line([p, q], (r * 1.13, r), stump if j % 3 else wax, 3, 10)
    orb(q, r, 3, r, pale)
    line([q, q + V((1, -5, 1))], 1.5, soot, 3)
    if j % 3 == 1:
        p = V((683 + 124 * sin(a), 444, 258 + 109 * cos(a)))
        drip(p, p + Y * rand(24, 57), 6, pale)
b.bone = "Hand.1"
line(
    [(762, 574, 187), (749, 568, 274), (733, 566, 311), (718, 563, 331)],
    (23, 29),
    skin,
    11,
    12,
)
finger([(761, 558, 295), (747, 541, 323), (730, 524, 348), (709, 509, 358)], 12)
finger(
    [
        (746, 561, 314),
        (716, 555, 350),
        (685, 553, 360),
        (656, 539, 361),
        (633, 531, 350),
    ],
    11,
)
finger(
    [
        (738, 573, 320),
        (707, 571, 342),
        (675, 570, 351),
        (646, 564, 348),
        (622, 556, 334),
    ],
    11.3,
)
finger([(735, 582, 307), (696, 582, 317), (668, 580, 312), (646, 576, 303)], 9.8)
finger([(729, 589, 292), (698, 592, 309), (676, 588, 305), (662, 586, 299)], 8.4)
# The robe hem opens at the toes. Each of the eight panels swings on
# the adjacent leg and shares weights at the side seams.
b.bone = "Skirt.0"


def habit(t, v):
    a = tau * t
    y = 554 + v * (
        894 + 27 * sin(a * 11) + 13 * sin(a * 22) - 127 * max(0, cos(a)) ** 4
    )
    y = min(y, 1460 + 8 * sin(a * 13))
    f = (
        (9 + v * 15) * sin(a * 23 + 1.56 * v + sin(a * 7) * 1.5)
        + (4 + v * 6) * sin(a * 37 - 2 * v)
        + 7 * sin(a * 6 - v * 4)
    )
    f *= 0.45 + 0.52 * sin(pi * 0.78 * v)
    r = 157 + 116 * v + 63 * v**5 + f
    d = 143 + 81 * v + 53 * v**5 + f
    return V((512 + r * sin(a), y, d * cos(a) - 32 * v))


def habit_uv(u, v):
    a = tau * u
    x, y, d = habit(u, v)
    if cos(a) > 0:
        return max(223, min(734, 510 + (x - 510) * 0.84)), min(1375, y)
    return 332 + 78 * sin(a * 4) + 17 * sin(9 * v), 1035 + 245 * v + 21 * cos(a * 5)


grid("Processional robe", habit, 148, 35, panel, habit_uv)
grid(
    "Soot edge",
    lambda u, v: V((512, 1460, 0)).lerp(habit(u, 1), 1 - 0.16 * v),
    167,
    2,
    cloth,
)
line(lambda t: habit(t, 0.988), 3.5, leather, 215)
line(lambda t: habit(t, 0.962), 3.3, rope, 208)
for j in range(24):
    a = j / 24
    line(
        lambda t: habit(a + 0.011 * sin(t * 5 + j), 0.86 + t * 0.14),
        lambda t: (1 + 2 * sin(5 * t) ** 2),
        rush if j % 5 == 1 else leather,
        16,
        4,
    )
    if j % 3 == 2:
        line(
            lambda t: habit(a + 0.002 * sin(t * 11), 0.29 + 0.71 * t),
            2.2,
            leather,
            28,
            4,
        )
# Rear rope sling, weather-facing pleat and the long altar cloth.
for sign in (-1, 1):
    fn = lambda t: habit(
        0.5 + sign * (0.027 + 0.165 * t), 0.036 + 0.174 * sin(t * 2.36) + 0.096 * t
    ) - Z * (8 + 31 * sin(t * pi))
    cable(fn, 7, 19, 107)
b.bone = "Root"
for j in range(3):
    p = V((490 + 23 * j, 565, -164))
    hoop(lambda t: p + V((13 * sin(t * tau), 20 * cos(t * tau), 0)), 3.5, brass, 18)
    fn = curve([p, p + V((12, 88, -17)), p + V((31 - 21 * j, 161 + 45 * j, -44))])
    cable(fn, 6.4, 9, 48)
    q = fn(1)
    line([q, q + Y * 54], (12, 10), wax, 4, 9)
    line([q + Y * 54, q + Y * 62 + X * 4], 2.1, soot, 4)
    for k in [3, 13]:
        hoop(lambda t: q + V((13 * cos(tau * t), k, 13 * sin(tau * t))), 2.8, brass, 16)
b.bone = "Apron"


def clothface(u, v):
    return V(
        (
            549 + (u - 0.5) * (123 + 65 * v) - 17 * v,
            555 + 718 * v + 16 * sin(pi * u),
            188 + 44 * v + 6 * sin(13 * u + 4 * v) + 6 * cos(24 * v),
        )
    )


grid(
    "Wick cloth",
    lambda u, v: clothface(1 - u, v),
    32,
    43,
    panel,
    lambda u, v: (608 - u * 120, 561 + v * 701),
)
for i in (0, 1):
    cable(lambda t: clothface(i, t) + Z * 2, 6.7, 25, 143)
    line(lambda t: clothface(0.072 + i * 0.855, t), 3.15, rush, 49, 5)
for i in (0.15, 0.5, 0.85):
    cable(lambda t: clothface(i, 0.02 + t * 0.283) + Z * 5, 6.5, 9, 48)
    ring = clothface(i, 0.326) + Z * 6
    hoop(lambda t: ring + V((10 * cos(t * tau), 17 * sin(t * tau), 0)), 3.7, gold, 28)
    p = ring + Y * 20
    line([p, p + Y * 49], (6, 7), rope, 6)
    line([p, p - Y * 12], (2, 1), brass, 3)
    firepoint = V(p) - Y * 4
    line(
        [firepoint, firepoint - Y * 14 + X * 4, firepoint - Y * 19], (4, 0.54), gold, 6
    )
for side in (-1, 1):

    def loop(t):
        u = 0.5 + side * 0.361 * cos(5 * pi * t)
        return clothface(u, 0.388 + 0.582 * t) + Z * (12 + 7 * side * sin(5 * pi * t))

    cable(loop, 9.2, 27, 144)
cable(lambda t: clothface(t, 0.966) + Z * 16, 7, 6, 33)
# Bell mouths and clappers, flared skirts and worn rope tassels.
for j in range(3):
    b.bone = "Bell." + str(j)
    x = 393 + j * 29
    y = 557
    z = 167 + 11 * j
    hoop(lambda t: (x + 12 * cos(t * tau), y + 20 * sin(t * tau), z - 6), 4.1, gold, 22)
    c = V((x - 39 + j * 11, y + [124, 187, 106][j], z + 38))
    cable(curve([(x, 571, z), (x - 16, 596, z + 18), c]), 5.3, 7, 35)
    x, y, z = c
    rowsbell = [
        (x, y - 13, z, 4, 4),
        (x, y, z, 11, 11),
        (x, y + 51, z, 18, 18),
        (x, y + 83, z, 24, 24),
        (x, y + 97, z, 32, 32),
        (x, y + 102, z, 31, 31),
        (x, y + 98, z, 27, 27),
        (x, y + 61, z, 14, 14),
    ]
    profile("Parish bell", rowsbell, brass, n=22)
    for h, r in [(4, 11), (56, 19), (86, 26), (98, 32)]:
        hoop(
            lambda t: (x + r * cos(t * tau), y + h, z + r * sin(t * tau)),
            2,
            gold,
            22,
            4,
        )
    line([c, c + Y * 99], 3.4, iron, 4)
    orb(c + Y * 99, 6.8, 8, 6.8, coal)
for j in (0, 1):
    b.bone = "Bell." + str(j)
    x = 397 + 35 * j
    end = V((321 + 56 * j, 913 + 41 * j, 221 + j * 18))
    fn = curve([(x, 563, 169), (x - 14, 673, 160 + j * 58), (x - 47, 810, 217), end])
    cable(fn, 10.5, 19, 99)
    orb(end, 15, 21, 15, rope)
    for i in range(14):
        a = i * tau / 14
        line(
            [
                end,
                end + V((11 * sin(a), 32, 11 * cos(a))),
                end + V((26 * sin(a), rand(63, 86), 26 * cos(a))),
            ],
            (4, 2.6),
            rope if i % 2 else rush,
            8,
            4,
        )
for s in (-1, 1):
    b.bone = "Foot." + str(s)
    x = 512 + s * 113
    z = -38 * s
    # Level soles, broad stitched toes and a double seam at the turned cuff.
    boots = [
        (x, 1174, z, 48, 57),
        (x, 1335, z, 60, 69),
        (x, 1379, z, 69, 84),
        (x, 1412, z + 41, 74, 135),
        (x, 1444, z + 69, 73, 153),
        (x, 1477, z + 69, 78, 159),
        (x, 1489.9, z + 68, 79, 158),
        (x, 1489.9, z + 68, 2, 3),
    ]
    profile(
        "Shoemaker's last",
        boots,
        panel,
        lambda u, v: (386 + 48 * sin(tau * u), 1375 + 105 * v),
        38,
    )
    for h in (1458, 1479):
        hoop(
            lambda t: (x + 77 * cos(t * tau), h, z + 69 + 158 * sin(t * tau)),
            4,
            leather,
            42,
        )
    for j in range(3):
        line(
            lambda t: (
                x + 68 * sin(t * pi - pi / 2),
                1419 - j * 13 - 34 * sin(pi * t),
                z + 49 + 32 * j + 25 * sin(pi * t),
            ),
            6,
            leather,
            16,
        )
    for j in range(13):
        a = j * pi / 13
        line(
            [
                (x + 77 * cos(a), 1454, z + 70 + 155 * sin(a)),
                (x + 78 * cos(a), 1466, z + 72 + 159 * sin(a)),
            ],
            2,
            rush,
            3,
            4,
        )
# Only the cold flame burns a door. The other flames remember the names
# held in the wax, remaining warm as the lintel catches.
b.bone = "Threshold"
line([(52, 1478, 0), (972, 1478, 0)], 9, blue, 4, 8)
line([(52, 1474, 5), (972, 1474, 5)], 4, frost, 4, 6)
for side in (-1, 1):
    b.bone = "Left post" if side < 0 else "Right post"
    x = 512 + side * 434
    for j in (-1, 1):
        line(
            lambda t: (x + 17 * j + 4 * sin(27 * t), 1470 - 1110 * t, 5 * j),
            lambda t: 9 + 4 * sin(42 * t) ** 2,
            ember if j == 1 else blue,
            32,
        )
    for k in range(11):
        y = 1450 - k * 99
        a = V((x, y, 0))
        q = a + V((-side * rand(28, 81), -rand(76, 164), rand(0, 27)))
        fn = curve(
            [
                a,
                a.lerp(q, 0.28) + V((side * 23, -2, 0)),
                a.lerp(q, 0.61) - X * side * 15,
                q,
            ]
        )
        line(fn, (rand(10, 25), 1.4), blue, 9, 5)
        line(lambda t: fn(t * 0.65) + Z * 9, (7, 0.4), frost, 6, 4)
b.bone = "Lintel"
for side in (-1, 1):
    line(
        [(512, 320, 0), (512 + side * 434, 320, 0), (512 + side * 434, 381, 0)],
        12,
        blue,
        12,
        7,
    )
    line([(512, 346, 5), (512 + side * 412, 346, 5)], 4, frost, 5, 5)
    for j in range(6):
        x = 512 + side * (56 + 69 * j)
        h = 74 + 47 * cos(3 * j)
        fire((x, 319, 0), h, rand(-44, 44), blue, frost)
b.bone = "Conflagration"
for j in range(17):
    x = 512 + (j - 8) * 48
    h = 341 + 345 * peak(j, 8, 4) + rand(-125, 150)

    def tongue(t):
        return V(
            (x + 36 * sin(11 * t + j * 1.3) * t, 1472 - h * t, 19 + 12 * sin(8 * t + j))
        )

    line(tongue, lambda t: 4 + 29 * (1 - t) ** 1.42, blue, 15, 6)
    line(lambda t: tongue(t * 0.82) + Z * 18, (15, 1), frost, 13, 5)
for j in range(22):
    x = rand(165, 843)
    y = rand(493, 1026)
    line(
        [(x, y, 12), (x + rand(-20, 20), y - rand(15, 82), 29)], (4.2, 0.6), frost, 4, 4
    )
finish(body, rig, None)
from math import floor

for v in body.data.vertices:
    if body.vertex_groups[v.groups[0].group].name != "Skirt.0":
        continue
    angle = (atan2(v.co.x, -v.co.y - 0.04) % tau) * 8 / tau
    i = int(angle)
    body.vertex_groups["Skirt.0"].remove([v.index])
    for k, w in ((i, 1 - angle + i), (i + 1, angle - i)):
        if w > 1e-5:
            name = "Skirt." + str(k % 8)
            group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            group.add([v.index], w, "REPLACE")
counts = dict(Idle=96, Move=40, Attack=84, Hit=22, Victory=88, Yield=68)


def pose(name, t, p, key, beat):
    f = counts[name] * t
    idle = float(name == "Idle")
    moving = float(name == "Move")
    breathe = sin(p) * idle
    stride = sin(p) * moving
    twist = cos(p) * moving
    load = beat("Attack", 0.026, 0.259, 0.361, 0.583)
    cast = beat("Attack", 0.31, 0.594, 0.68, 0.952)
    recoil = beat("Attack", 0.56, 0.68, 0.738, 0.935)
    duck = beat("Hit", 0.012, 0.236, 0.336, 0.993)
    gasp = beat("Hit", 0.181, 0.421, 0.49, 0.977)
    win = beat("Victory", 0.035, 0.42, 0.733, 0.982)
    bow = beat("Victory", 0.534, 0.726, 0.823, 0.997)
    lose = beat("Yield", 0.04, 0.934)
    slump = beat("Yield", 0.43, 0.996)
    blink = max(
        beat("Idle", 0.351, 0.379, 0.387, 0.418),
        beat("Attack", 0.522, 0.567, 0.634, 0.69),
        duck,
        lose,
    )
    shift = V(
        (
            0.009 * breathe
            + 0.036 * twist
            - 0.052 * load
            + 0.035 * cast
            + 0.036 * lose,
            -0.008 * breathe
            - 0.058 * cast
            + 0.042 * load
            + 0.056 * duck
            - 0.042 * lose,
            -0.012 * sin(p) ** 2 * moving
            - 0.012 * load
            - 0.011 * cast
            - 0.009 * duck
            - 0.018 * lose,
        )
    )
    key("Root", Q(), shift)
    tilt = (
        0.027 * breathe
        + 0.055 * moving
        + 0.122 * load
        + 0.32 * cast
        - 0.145 * recoil
        - 0.244 * duck
        + 0.102 * gasp
        - 0.118 * win
        + 0.28 * bow
        + 0.557 * lose
    )
    lean = (
        -0.024 * breathe
        - 0.074 * twist
        - 0.171 * load
        + 0.126 * cast
        + 0.242 * duck
        - 0.084 * win
        + 0.117 * slump
    )
    turn = (
        0.069 * breathe
        + 0.151 * stride
        + 0.193 * load
        + 0.281 * cast
        + 0.176 * recoil
        - 0.263 * duck
        + 0.27 * win
        - 0.174 * bow
        - 0.254 * lose
    )
    spine = Q(Z, turn) @ Q(Y, lean) @ Q(X, tilt)
    key("Spine", spine)
    head = (
        Q(Z, -0.67 * turn + 0.095 * idle * sin(2 * p) + 0.147 * load - 0.21 * win)
        @ Q(
            X,
            0.049 * breathe
            + 0.046 * stride
            - 0.376 * load
            - 0.228 * cast
            + 0.127 * recoil
            + 0.28 * duck
            - 0.293 * win
            + 0.177 * bow
            + 0.118 * slump,
        )
        @ Q(Y, -0.06 * idle * sin(p + 0.36) + 0.152 * gasp - 0.105 * win - 0.113 * lose)
    )
    key("Head", head)
    key("Lid", Q(), -Z * (blink * 0.018))
    key(
        "Jaw",
        Q(
            X,
            0.072 * idle * sin(p)
            + 0.145 * load
            + 0.163 * duck
            + 0.112 * win
            + 0.24 * slump,
        ),
    )
    key(
        "Veil",
        Q(X, -0.62 * tilt - 0.4 * load - 0.191 * bow + 0.122 * stride - 0.39 * duck)
        @ Q(Y, -0.45 * lean + 0.024 * breathe),
    )
    key(
        "Flames",
        Q(X, 0.018 * sin(p * 8) + 0.086 * duck - 0.153 * cast)
        @ Q(Y, 0.014 * sin(p * 11)),
    )
    for s in (-1, 1):
        suffix = "." + str(s)
        rise = moving * max(0, s * cos(p)) ** 2
        advance = 0.197 * s * stride + (0.105 * cast if s < 0 else -0.058 * load)
        key(
            "Foot" + suffix,
            Q(X, 0.18 * rise * sin(p)) @ Q(Z, -0.056 * s * rise),
            V((0.023 * s * rise, -advance, 0.085 * rise)) - shift,
        )
        if s < 0:
            # Sweep the wick inward, take its light through the air, then pull
            # the fingers back before the blue threshold implodes.
            up = (
                Q(
                    X,
                    -0.064 * breathe
                    - 0.213 * stride
                    + 0.516 * load
                    - 0.122 * cast
                    + 0.29 * duck
                    + 0.265 * win
                    - 0.257 * lose,
                )
                @ Q(
                    Y,
                    0.039 * breathe
                    - 0.435 * load
                    + 0.117 * cast
                    + 0.196 * duck
                    + 0.481 * win
                    - 0.26 * lose,
                )
                @ Q(Z, 0.162 * stride - 0.37 * load + 0.368 * cast)
            )
            low = Q(
                Y,
                0.046 * breathe
                + 0.163 * stride
                + 0.49 * load
                + 0.086 * cast
                - 0.14 * duck
                + 0.097 * win
                - 0.413 * lose,
            ) @ Q(
                X,
                -0.086 * stride
                - 0.389 * load
                + 0.063 * cast
                - 0.416 * duck
                + 0.157 * win
                + 0.36 * slump,
            )
            hand = Q(
                Y,
                0.068 * breathe
                - 0.14 * stride
                - 0.36 * load
                + 0.31 * cast
                + 0.174 * duck
                - 0.293 * win
                - 0.556 * slump,
            ) @ Q(X, 0.131 * stride - 0.22 * load + 0.39 * cast + 0.193 * lose)
            # While drawing the jamb, the wick must pass in front of the molten
            # cheek. Rotate from the two joint spans, keeping the shaft in the hand.
            shoulder, elbow, palm = map(world, arms[s])
            reach = (elbow - shoulder).rotation_difference(V((-0.128, -0.225, 0.036)))
            point = (palm - elbow).rotation_difference(V((0.057, -0.274, -0.109)))
            lift = cast**0.72
            up = up.slerp(spine.inverted() @ reach, lift)
            low = low.slerp((spine @ up).inverted() @ point, lift)
            hand = hand.slerp((spine @ up @ low).inverted() @ Q(X, 0.611), lift)
            key("Taper", Q())
            key(
                "Spark",
                Q(Y, 0.123 * sin(p * 9) - 0.164 * cast) @ Q(X, 0.199 * cos(p * 5)),
            )
        else:
            up = Q(
                X,
                -0.034 * breathe
                + 0.158 * stride
                - 0.164 * load
                - 0.06 * cast
                + 0.196 * duck
                - 0.548 * win
                + 0.435 * bow
                - 0.43 * lose,
            ) @ Q(
                Y,
                0.042 * twist
                + 0.043 * load
                - 0.081 * cast
                - 0.163 * duck
                - 0.261 * win
                + 0.124 * bow
                - 0.186 * lose,
            )
            low = Q(
                X,
                0.092 * breathe
                - 0.076 * stride
                + 0.081 * load
                + 0.244 * cast
                + 0.073 * duck
                - 0.261 * win
                + 0.22 * lose,
            )
            # Keep palm and bucket locked. Counter-rotate the wrist to retain
            # the candle ends through the bow, stagger and recovery.
            hand = (spine @ up @ low).inverted().slerp(Q(), 0.32)
            key("Pan", Q())
        key("Arm" + suffix, up)
        key("Forearm" + suffix, low)
        key("Hand" + suffix, hand)
        key(
            "Drape" + suffix,
            (spine @ up @ low).inverted().slerp(Q(), 0.29)
            @ Q(
                X,
                0.109 * sin(p - 0.46) * moving
                + 0.127 * load
                - 0.159 * cast
                + 0.184 * recoil
                + 0.174 * gasp,
            ),
        )
    for j in range(8):
        a = j * pi / 4
        trail = moving * sin(p - 0.413) * sin(a)
        sweep = (
            -0.103 * trail
            - 0.043 * twist
            + 0.061 * load
            - 0.063 * cast
            + 0.073 * duck
            + 0.052 * lose
        )
        key(
            "Skirt." + str(j),
            Q(X, sweep) @ Q(Y, 0.017 * breathe - 0.023 * stride - 0.029 * lose),
            -shift * 0.82
            + Z
            * (
                0.032 * abs(trail)
                + 0.018 * abs(sweep) / 0.12
                + 0.036 * cast
                + 0.026 * lose
            ),
        )
    key(
        "Apron",
        Q(
            X,
            -0.033 * breathe
            - 0.091 * stride
            - 0.117 * load
            - 0.154 * cast
            + 0.068 * duck
            - 0.098 * win
            - 0.151 * lose,
        )
        @ Q(Y, 0.028 * twist + 0.044 * cast + 0.035 * slump),
    )
    for j in range(3):
        phase = p - 0.3 * j
        key(
            "Bell." + str(j),
            Q(
                X,
                0.059 * idle * sin(phase)
                - 0.216 * moving * sin(phase)
                + 0.264 * load
                - 0.392 * cast
                + 0.196 * recoil
                - 0.106 * gasp
                - 0.127 * slump,
            )
            @ Q(
                Y,
                0.053 * idle * sin(phase) + 0.097 * twist + 0.103 * duck - 0.086 * win,
            ),
        )

    def ramp(start, stop):
        q = max(0, min(1, (f - start) / (stop - start)))
        return q * q * (3 - 2 * q) if name == "Attack" else 0

    def effect(n, scale, d, offset=V()):
        key(n, Q(), V((0, -d, 0.023)) + offset)
        bone = rig.pose.bones[n]
        bone.scale = tuple(max(0.0001, v) for v in scale)
        bone.keyframe_insert("scale", frame=round(f))

    travel = 0.518 + (1.178 * ramp(26, 51) + 0.213 * ramp(51, 67)) * (1 - ramp(69, 78))
    glow = ramp(26, 43) - ramp(54, 69)
    effect("Threshold", (glow, glow, glow), travel)
    for i, post in enumerate(("Left post", "Right post")):
        h = ramp(32 + 2 * i, 46 + i) - ramp(55 + 2 * i, 67 + i)
        effect(post, (h, glow, h), travel, X * ((2 * i - 1) * 0.556 * (1 - h)))
    crest = ramp(43, 49) - ramp(55, 63)
    effect("Lintel", (crest, crest, crest), travel, Z * 1.49 * (1 - crest))
    surge = ramp(46, 51) - ramp(54, 62)
    effect("Conflagration", (surge, surge, surge), travel)


bake(rig, counts.values(), pose)
