"""Briar Ibex · The gap in the crown.
blender -b -t 1 -P briaribex.py -- /tmp/briar_ibex/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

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
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1637)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/briar_ibex.png"
h.front = scale = paint("Orchard coat", art)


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
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 510, 1 - v / 765


arm = bpy.data.armatures.new("An orchard of bells")
rig = h.rig = bpy.data.objects.new("Briar Ibex", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return X * x + F * d + Z * z


mane = layer("Tangled beard", 0.79, 0.034)
muzzle = layer("Ibex velvet", 0.529, 0.073)
leg = layer("Fetlock", 0.757, 0.054)
horn = layer("Horn ridge", 0.447, 0.161)
rootwood = layer("Root bark", 0.682, 0.061)
russet = ink("Dark thorn", (0.141, 0.012, 0.006), 0.454)
red = ink("Briar red", (0.399, 0.017, 0.009), 0.393, 0.038, 0.036)
bud = ink("Fresh shoot", (0.732, 0.038, 0.016), 0.496, 0.042, 0.237)
sable = ink("Black underfur", (0.029, 0.016, 0.011), 0.751)
light = ink("Chestnut hair", (0.119, 0.073, 0.053), 0.717)
ridge = ink("Crown wear", (0.218, 0.144, 0.079), 0.426, 0.183)
groove = ink("Horn growth", (0.056, 0.031, 0.016), 0.563)
hoof = ink("Cleft hoof", (0.129, 0.076, 0.046), 0.477)
bark = ink("Splintered wood", (0.326, 0.167, 0.067), 0.511)
ochre = ink("Goat iris", (0.509, 0.213, 0.04), 0.257, 0.199, 0.064)
lash = ink("Sable lids", (0.077, 0.041, 0.026), 0.538)
axis = P(0, -0.046, 1.072)
neck = P(0, 0.338, 1.167)
head = P(0, 0.749, 1.716)
root.head = axis
root.tail = axis + Z * 0.168
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.209, "Neck")
joint("Jaw", head + P(0, 0.033, -0.066), head + P(0, 0.192, -0.14), "Head")
chin = head + P(0, 0.168, -0.142)
joint("Beard", chin, chin - Z * 0.36, "Jaw")
joint("Tail", P(0, -0.764, 1.196), P(0, -0.979, 1.017), "Root")
legs = {}
bells = {}
roots = {}
runners = {}


def tine(s, t):
    return head + path(
        [
            P(s * x, y, z)
            for x, y, z in [
                (0.086, -0.026, 0.106),
                (0.243, -0.047, 0.349),
                (0.526, -0.114, 0.552),
                (0.78, -0.217, 0.554),
                (1.009, -0.307, 0.418),
                (1.101, -0.369, 0.169),
                (1.031, -0.411, -0.109),
                (0.881, -0.37, -0.227),
            ]
        ],
        t,
    )


def chute(s, u):
    return P(
        s * (0.253 + 0.527 * ease(u * 1.51) + 0.067 * sin(u * 19) * sin(pi * u)),
        0.514 + 1.406 * u,
        0.034 + 0.053 * sin(pi * u) ** 2 * (1 + 0.53 * sin(u * 23)),
    )


for s in sides:
    k = f".{s}"
    joint(
        "Ear" + k,
        head + P(0.127 * s, -0.047, 0.066),
        head + P(0.276 * s, -0.077, 0.112),
        "Head",
    )
    joint(
        "Lid" + k,
        head + P(0.124 * s, 0.111, 0.039),
        head + P(0.171 * s, 0.126, 0.016),
        "Head",
    )
    a = tine(s, 3 / 7)
    joint("Crown" + k, a, a + Z * 0.064, "Head")
    for j, u in enumerate((0.176, 0.394, 0.644, 0.876)):
        p = tine(s, u) - Z * (0.074 * (1 - u) + 0.023)
        name = f"Bell.{s}.{j}"
        bells[name] = p, s, j
        joint(name, p, p - Z * 0.148, "Head")
        joint(name + ".Tongue", p - Z * 0.077, p - Z * 0.204, name)
    for fore in (True, False):
        name = ("Fore" if fore else "Hind") + k
        if fore:
            a, b, c = (
                P(0.188 * s, 0.329, 1.078),
                P(0.211 * s, 0.113, 0.646),
                P(s * 0.25, 0.514, 0.102),
            )
        else:
            a, b, c = (
                P(0.161 * s, -0.514, 1.026),
                P(0.203 * s, -0.868, 0.502),
                P(s * 0.212, -0.627 - 0.109 * s, 0.102),
            )
        legs[name] = a, b, c, s, fore
        joint(name, a, b, "Root")
        joint(name + ".Shin", b, c, name)
        joint(name + ".Hoof", c, c + F * 0.108 - Z * 0.061, name + ".Shin")
        for j in range(4):
            p = c + P(s * 0.071 * cos(j * 1.77), 0.032 + 0.069 * sin(j * 1.77), 0.054)
            key = f"{name}.Root.{j}"
            roots[key] = p, s, j
            joint(key, p, p - Z * 0.096, name + ".Hoof")
    for j in range(11):
        key = f"Shoot.{s}.{j}"
        p = chute(s, 0).lerp(chute(s, j / 10), 1 / 16)
        runners[key] = p, s, j
        joint(key, p, p + Z * 0.061, "Root")
h.sculpt()
body = group("Root")
face = group("Head")


def curl(p, d, w, r, m, streak=False):
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    k = rf(0, tau)

    def line(t):
        return (
            p
            + t * d
            + r
            * (x * 0.679 * sin(k + 11 * t) + y * 0.41 * cos(7 * t + k))
            * sin(pi * t)
        )

    def point(t, v):
        a = tau * v + t * 0.671
        q = line(t) + r * (1 - 0.973 * t) * (x * cos(a) + y * 0.527 * sin(a))
        return q, w, uv(209 + 18 * cos(a), 343 + 96 * t)

    grid(9, 4, point, m)
    if streak:
        tube(
            lambda t: line(t) + x * r * (0.967 - 0.773 * t),
            lambda t: 0.0018 * (1 - 0.97 * t),
            w,
            light,
            14,
            3,
        )


def hair(q, d, w, r, i):
    curl(q, d, w, r, sable if i % 6 == 0 else scale, i % 4 == 0)


# Narrow back and a deep chest. Waves of hair sweep over the rump and
# break below the shoulder into longer locks.
back = [
    (-0.91, 1.028, 0.033, 0.077),
    (-0.766, 1.041, 0.208, 0.264),
    (-0.493, 1.021, 0.289, 0.322),
    (-0.219, 1.022, 0.281, 0.327),
    (0.014, 1.023, 0.267, 0.305),
    (0.246, 1.064, 0.293, 0.373),
    (0.439, 1.109, 0.251, 0.338),
    (0.541, 1.107, 0.106, 0.12),
]


def barrel(t, v):
    d, z, r, b = profile(back, t)
    return P(r * sin(v), d, z + b * cos(v))


grid(
    48,
    31,
    lambda t, u: (barrel(t, tau * u), body, uv(113 + 176 * t, 374 - 47 * cos(tau * u))),
    scale,
    True,
)
for i in range(642):
    t, v = rf(0.029, 0.946), rf(-2.723, 2.723)
    n = X * sin(v) + Z * cos(v)
    p = barrel(t, v) - n * 0.023
    d = P(
        0.058 * sin(v),
        -rf(0.083, 0.168),
        0.033 * cos(v) - rf(0.116, 0.272) * abs(sin(v)),
    )
    hair(p, d + n * 0.049, body, rf(0.023, 0.051), i)
for i in range(49):
    p = P(rf(-0.094, 0.094), rf(-0.887, -0.759), rf(1.012, 1.173))
    hair(p, P(0.017, -0.154, -0.202), group("Tail"), rf(0.022, 0.047), i)
w = group("Neck")
tube(
    lambda t: neck.lerp(head, t),
    lambda t: 0.299 - 0.164 * t,
    w,
    scale,
    31,
    23,
    lambda t, v: uv(326 + 29 * sin(v * tau), 363 - 147 * t),
)
for i in range(308):
    t, v = rf(0.051, 1.033), rf(0, tau)
    n = X * cos(v) + (head - neck).normalized().cross(X) * sin(v)
    p = neck.lerp(head, t) + n * (0.271 - 0.139 * t)
    hair(
        p,
        P(0.047 * cos(v), -0.083, -rf(0.153, 0.346)) + n * 0.059,
        w,
        rf(0.027, 0.054),
        i,
    )
for n, (a, b, c, s, fore) in legs.items():
    upper, shin, pad = map(group, (n, n + ".Shin", n + ".Hoof"))
    oval(a, X * 0.169, Y * 0.197, Z * 0.227, scale, upper, 19, 14, uv(212, 351))

    def thigh(t):
        return a.lerp(b, t) + F * (0.036 if fore else 0.123) * sin(pi * t)

    tube(
        thigh,
        lambda t: 0.158 - 0.096 * ease(t),
        upper,
        leg,
        24,
        16,
        lambda t, v: uv(299 + 17 * cos(tau * v), 419 + 111 * t),
    )
    for i in range(76):
        t, v = rf(-0.537, 0.952), rf(-1.167, 1.167)
        normal = P(s * cos(t) * cos(v), sin(v) * cos(t), sin(t))
        p = a + P(0.152 * normal.x, -0.182 * normal.y, 0.201 * normal.z)
        hair(
            p, P(s * 0.034, -0.079, -0.141) + normal * 0.027, upper, rf(0.021, 0.037), i
        )
    for i in range(86):
        v, t = rf(0, tau), rf(0.041, 0.817)
        nrm = X * cos(v) + Y * sin(v)
        p = thigh(t) + nrm * (0.147 - 0.092 * ease(t))
        hair(p, P(0.016 * s, -0.041, -0.131) + nrm * 0.033, upper, rf(0.013, 0.029), i)
    oval(b, X * 0.074, Y * 0.086, Z * 0.087, leg, shin, 15, 11, uv(282, 523))

    def shinbone(t):
        return b.lerp(c, t) - F * 0.029 * sin(t * pi)

    tube(
        shinbone,
        lambda t: 0.062 - 0.023 * sin(t * pi),
        shin,
        leg,
        21,
        12,
        lambda t, v: uv(281 + 14 * sin(tau * v), 526 + 93 * t),
    )
    oval(c + Z * 0.023, X * 0.076, Y * 0.076, Z * 0.084, leg, pad, 17, 13, uv(291, 622))
    for j in sides:
        q = c + P(0.041 * j, 0.041, -0.041)

        def shell(t, v):
            a = v * tau
            r = 0.407 + 0.589 * sin(pi * t) ** 0.43
            return (
                q
                + P(
                    0.041 * r * sin(a),
                    0.109 * r * cos(a) + 0.026 * t,
                    0.0614 - 0.122 * t,
                ),
                pad,
                uv(315 + 14 * sin(a), 663 + 29 * t),
            )

        grid(12, 19, shell, leg, True)
        oval(q, X * 0.04, Y * 0.101, Z * 0.059, hoof, pad, 17, 12)
    for i in range(3):

        def bind(t):
            v = t * 7 + i * tau / 3
            return shinbone(0.431 + 0.561 * t) + P(0.051 * sin(v), 0.053 * cos(v), 0)

        tube(
            bind,
            lambda t: 0.014 - 0.009 * t,
            shin,
            rootwood,
            25,
            6,
            lambda t, v: uv(291 + 12 * v, 574 + 44 * t),
        )
        for j in range(4):
            t = rf(0.126, 0.861)
            p = bind(t)
            arc(
                [p, p + P(0.037 * s, -0.027, 0.027), p + P(0.023 * s, 0.014, 0.069)],
                lambda u: 0.007 * (1 - 0.952 * u),
                shin,
                bark,
                8,
                4,
            )
for key, (p, s, j) in roots.items():
    w = group(key)

    def finger(t):
        a = j * 1.77 + sin(t * 5) * 0.39
        return p + P(0.059 * s * t * cos(a), 0.084 * t * sin(a), -0.135 * t)

    tube(
        finger,
        lambda t: 0.017 * (1 - 0.77 * t),
        w,
        rootwood,
        16,
        7,
        lambda t, v: uv(292 + 11 * v, 618 + 38 * t),
    )
    for t in (0.241, 0.543, 0.798):
        bead(finger(t), 0.017 * (1 - 0.662 * t), w, bark, 7)
# Long bridge of the nose, an angular lip and gold eyes with transverse
# pupils under ridged upper lids.
shape = [
    (-0.132, 0.044, 0.06, 0.076),
    (-0.047, 0.016, 0.139, 0.157),
    (0.067, -0.013, 0.148, 0.141),
    (0.142, -0.057, 0.121, 0.106),
    (0.217, -0.091, 0.09, 0.089),
    (0.272, -0.121, 0.082, 0.062),
    (0.297, -0.137, 0.041, 0.026),
]


def mask(t, v):
    d, z, r, b = profile(shape, t)
    a = tau * v
    return (
        head + P(r * sin(a), d, z + b * cos(a)),
        face,
        uv(313 + 69 * t, 167 + 45 * t - 13 * cos(a)),
    )


grid(41, 31, mask, muzzle, True)
for s in sides:
    k = f".{s}"
    w = group("Ear" + k)

    def pinna(t, v):
        a = 2 * v - 1
        r = 0.059 * sin(pi * (0.05 + 0.947 * t)) ** 0.64
        p = head + P(
            s * (0.111 + 0.227 * t),
            0.063 - 0.082 * t + r * 0.611 * a * a,
            -0.009 + 0.037 * t + a * r,
        )
        return p, w, uv(313 - 36 * t, 172 - 13 * t + 13 * v)

    grid(17, 11, pinna, muzzle, s > 0)
    for u in (0, 1):
        tube(lambda t: pinna(t, u)[0], lambda t: 0.013 - 0.011 * t, w, sable, 18, 6)
    q = head + P(0.102 * s, 0.093, 0.002)
    n = P(0.79 * s, 0.633, 0.026).normalized()
    e = Z.cross(n)
    oval(q, e * 0.061, n * 0.027, Z * 0.051, lash, face, 23, 14)
    oval(q + n * 0.021, e * 0.044, n * 0.022, Z * 0.032, black, face, 19, 13)
    oval(q + n * 0.035, e * 0.034, n * 0.016, Z * 0.022, ochre, face, 23, 16)
    for j in range(25):
        v = j * tau / 25
        m = e * cos(v) + Z * 0.691 * sin(v)
        tube(
            lambda t: q + n * (0.051 - 0.009 * t) + m * (0.022 + 0.013 * t),
            0.0015,
            face,
            brass,
            5,
            3,
        )
    oval(q + n * 0.049, e * 0.026, n * 0.005, Z * 0.008, black, face, 21, 9)
    bead(q + n * 0.052 + Z * 0.009 + e * 0.016, 0.005, face, sun)
    for j in sides:

        def edge(t):
            return (
                q
                + n * 0.039
                + e * 0.042 * cos(pi * t)
                + Z * (j * 0.026 * sin(pi * t) + 0.003 * s * cos(pi * t))
            )

        tube(edge, 0.004, group("Lid" + k) if j > 0 else face, tar, 18, 7)
        tube(
            lambda t: edge(t) + Z * 0.014 * j - n * 0.013,
            lambda t: 0.008 + 0.007 * sin(pi * t),
            face,
            lash,
            18,
            6,
        )
    for i in range(37):
        p = q + n * 0.026 + e * rf(-0.049, 0.051) + Z * rf(0.029, 0.046)
        curl(p, P(0.029 * s, -0.029, 0.019), face, rf(0.006, 0.014), mane)
    for i in range(87):
        p = head + P(s * rf(0.094, 0.144), rf(-0.078, 0.068), rf(-0.116, 0.034))
        hair(p, P(0.038 * s, -0.079, -rf(0.054, 0.134)), face, rf(0.011, 0.023), i)
    q = head + P(s * 0.028, 0.258, -0.117)
    oval(q, X * 0.054, Y * 0.052, Z * 0.042, muzzle, face, 17, 11, uv(389, 203))
    n = P(0.48 * s, 1, 0.342).normalized()
    oval(q + n * 0.044, X * 0.018, n * 0.009, Z * 0.012, black, face, 16, 9)
    tube(
        lambda t: q
        + n * 0.048
        + P(0.021 * cos(pi * t), -0.005 * s * cos(pi * t), 0.014 * sin(pi * t)),
        0.005,
        face,
        lash,
    )
    for i in range(11):
        p = q + P(0.034 * s, rf(0.011, 0.026), rf(-0.032, 0.011))
        tube(
            lambda t: p + P(0.068 * s * t, 0.037 * t, -0.057 * t * t),
            lambda t: 0.0012 * (1 - 0.91 * t),
            face,
            light,
            7,
            3,
        )
for i in range(82):
    t = rf(0.233, 0.754)
    v = rf(-0.098, 0.098)
    p = mask(t, v)[0]
    curl(p, P(0.011 * sin(tau * v), -0.042, 0.016), face, 0.009, muzzle)
oval(head + P(0, 0.183, -0.151), X * 0.088, Y * 0.097, Z * 0.037, black, face)
oval(
    head + P(0, 0.173, -0.163),
    X * 0.093,
    Y * 0.106,
    Z * 0.046,
    muzzle,
    group("Jaw"),
    23,
    13,
    uv(378, 218),
)
for i in range(107):
    p = chin + P(rf(-0.074, 0.074), rf(-0.046, 0.074), rf(-0.033, 0.017))
    curl(
        p,
        P(rf(-0.028, 0.032), rf(-0.051, 0.064), -rf(0.217, 0.482)),
        group("Beard"),
        rf(0.009, 0.019),
        mane,
        i % 3 == 0,
    )


# Horns formed from bands of keratin, with chipped annular ridges. A
# separate vine crosses them repeatedly and trails past the final ring.
def spur(p, n, length, w, m):
    q = p + n * length
    arc(
        [p, p.lerp(q, 0.509) + F * (0.138 * length), q],
        lambda u: length * 0.19 * (1 - 0.978 * u) ** 1.37,
        w,
        m,
        7,
        5,
    )


for s in sides:

    def radius(t):
        return (0.137 - 0.134 * t**1.471) * (
            1 + 0.128 * sin(121 * t) + 0.039 * sin(241 * t)
        )

    def hoop(t, a, k=1):
        p = tine(s, t)
        d = (tine(s, min(1, t + 0.001)) - tine(s, max(0, t - 0.001))).normalized()
        x = (F - F.dot(d) * d).normalized()
        y = d.cross(x)
        return p + (x * cos(a) + y * sin(a)) * radius(t) * k

    grid(
        138,
        16,
        lambda t, v: (
            hoop(t, tau * v),
            face,
            uv(189 - 104 * t + 26 * sin(tau * v), 57 + 93 * t),
        ),
        horn,
    )
    for j in range(19):
        t = (1.49 + tau * j) / 121
        tube(
            lambda u: hoop(t, tau * u, 1.008),
            lambda u: radius(t) * (0.03 + 0.022 * sin(u * pi)),
            face,
            ridge if j % 3 else groove,
            19,
            5,
        )
    for i in range(5):
        tube(
            lambda t: hoop(t, i * tau / 5 + 0.034 * sin(t * 21), 1.008),
            lambda t: 0.0019 * (1 - 0.876 * t),
            face,
            groove,
            96,
            3,
        )
    for j in range(2):

        def vine(t):
            v = t * (47 + 6 * j) + 0.562 * j
            p = tine(s, t)
            q = hoop(t, v)
            return q + (q - p).normalized() * (0.025 + 0.018 * sin(17 * t + j))

        tube(
            vine,
            lambda t: (0.013 - 0.009 * t) * (1 + 0.143 * sin(53 * t)),
            face,
            russet if j else red,
            126,
            7,
        )
        for i in range(41):
            t = (i + rf(0.144, 0.909)) / 41
            p = vine(t)
            n = (p - tine(s, t)).normalized()
            spur(
                p, n, rf(0.041, 0.094) * (1 - 0.371 * t), face, russet if i % 2 else red
            )
            if not j and i % 6 == 1:
                q = p + n * 0.093
                arc([p, q - F * 0.041, q, q + F * 0.069 + Z * 0.013], 0.005, face, red)
                spur(q, n, 0.043, face, red)
for j in range(4):

    def wreath(t):
        v = t * tau
        return head + P(
            0.154 * sin(v), 0.136 * cos(v), 0.121 + 0.028 * sin(v * 4 + 1.7 * j)
        )

    tube(wreath, 0.008, face, red if j % 2 else russet, 48, 6)
    for k in range(11):
        t = (k + 0.39 * j) / 11
        spur(wreath(t), P(sin(tau * t), cos(tau * t), 0.484), 0.057, face, red)
# Eight small hanging bells have independent clappers and hinge offsets.
for key, (p, s, j) in bells.items():
    w = group(key)
    arc([p, p - Z * 0.038, p - Z * 0.063], 0.004, w, bronze)
    ring(p - Z * 0.048, X * 0.012, Z * 0.016, 0.004, w, brass, 11, 5)

    def bell(t, v):
        z, r = profile(
            [
                (0.051, 0.006),
                (0.059, 0.027),
                (0.079, 0.032),
                (0.117, 0.036),
                (0.136, 0.052),
                (0.143, 0.053),
                (0.144, 0.048),
                (0.124, 0.035),
                (0.077, 0.024),
                (0.063, 0.003),
            ],
            t,
        )
        return p + P(r * sin(v * tau), r * cos(v * tau), -z), w, (t, v)

    grid(19, 14, bell, bronze, True)
    for z, r in ((0.076, 0.032), (0.129, 0.044), (0.142, 0.053)):
        ring(p - Z * z, X * r, Y * r, 0.003, w, brass, 17, 4)
    tube(
        lambda t: p - Z * (0.068 + 0.085 * t), 0.004, group(key + ".Tongue"), tar, 7, 4
    )
    bead(p - Z * 0.154, 0.009, group(key + ".Tongue"), brass)
# Each shoot grows from the front roots and stops on the line of its
# corresponding horn. The bare channel between them is the escape route.
for s in sides:
    start = len(h.verts)

    def shoot(t):
        i = min(9, int(10 * t))
        return h.mix(f"Shoot.{s}.{i}", f"Shoot.{s}.{i+1}", 10 * t - i)

    tube(lambda t: chute(s, t), lambda t: 0.022 - 0.012 * t, shoot, red, 66, 8)
    tube(
        lambda t: chute(s, t) + P(0.016 * cos(51 * t), 0, 0.014 * sin(51 * t)),
        0.007,
        shoot,
        bud,
        75,
        5,
    )
    for j in range(11):
        p = chute(s, j / 10)
        w = group(f"Shoot.{s}.{j}")
        spur(
            p,
            P(s * 0.412, 0.107, 1),
            0.093 + 0.146 * j / 10,
            w,
            bud if j % 3 == 1 else red,
        )
        spur(p, P(-s * 0.714, 0.364, 0.685), 0.134, w, red)
        bead(p, 0.021, w, bud, 7)
    # Keep the resting mesh inside the front roots. The animation
    # scales these segments around their own centers as the shoots grow.
    for i in range(start, len(h.verts)):
        h.verts[i] = chute(s, 0).lerp(h.verts[i], 1 / 16)
h.finish("Failed grafts")
counts = (108, 40, 88, 26, 82, 73)


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(v / 88 for v in args))

    breath = sin(p) * (name == "Idle")
    step = sin(p) * (name == "Move")
    bob = sin(2 * p) * (name == "Move")
    look = beat("Idle", 0.197, 0.402, 0.509, 0.834)
    blink = beat("Idle", 0.242, 0.269, 0.288, 0.324) + beat(
        "Idle", 0.635, 0.664, 0.693, 0.732
    )
    plant = at(2, 14, 28, 41)
    toss = at(17, 27, 29, 38)
    arc = at(27, 42, 43, 69)
    lunge = at(29, 42, 47, 73)
    shake = at(41, 49, 54, 64)
    up = at(58, 71, 73, 86)
    wound = beat("Hit", 0.01, 0.214, 0.246, 0.712)
    flinch = beat("Hit", 0.196, 0.462, 0.531, 0.974)
    rear = beat("Victory", 0.087, 0.358, 0.574, 0.816)
    cry = beat("Victory", 0.309, 0.471, 0.621, 0.783)
    land = beat("Victory", 0.649, 0.806, 0.836, 0.969)
    fold = beat("Yield", 0.058, 0.559)
    sleep = beat("Yield", 0.378, 0.922)
    shift = P(
        0.021 * breath + 0.038 * step + 0.051 * wound - 0.047 * sleep,
        0.036 * look
        - 0.068 * plant
        + 0.361 * lunge
        - 0.083 * wound
        - 0.148 * rear
        - 0.061 * fold,
        0.014 * breath
        - 0.061 * (name == "Move")
        + 0.033 * bob
        - 0.09 * plant
        - 0.217 * arc
        - 0.054 * shake
        - 0.079 * wound
        + 0.049 * rear
        - 0.076 * land
        - 0.222 * fold
        - 0.102 * sleep,
    )
    turn = (
        Q(
            Z,
            0.037 * step + 0.044 * look + 0.027 * shake - 0.061 * wound + 0.108 * sleep,
        )
        @ Q(
            X,
            0.016 * breath
            + 0.021 * bob
            + 0.141 * arc
            - 0.074 * wound
            + 0.052 * flinch
            - 0.303 * rear
            + 0.082 * land
            + 0.152 * fold
            - 0.05 * sleep,
        )
        @ Q(Y, 0.039 * step + 0.064 * wound - 0.142 * sleep)
    )
    key("Root", turn, shift)
    nq = Q(
        X,
        0.053 * breath
        + 0.063 * bob
        + 0.079 * look
        - 0.152 * toss
        + 0.566 * arc
        - 0.084 * up
        - 0.174 * wound
        + 0.224 * flinch
        + 0.123 * rear
        + 0.137 * land
        + 0.396 * fold
        + 0.186 * sleep,
    ) @ Q(Z, 0.104 * look + 0.041 * step - 0.129 * wound + 0.169 * sleep)
    hq = (
        Q(
            Z,
            0.196 * look
            + 0.073 * step
            - 0.149 * plant
            + 0.081 * shake
            - 0.186 * wound
            + 0.102 * cry
            + 0.294 * sleep,
        )
        @ Q(
            Y,
            0.111 * look
            + 0.14 * plant
            - 0.164 * toss
            + 0.063 * shake
            + 0.219 * wound
            - 0.171 * sleep,
        )
        @ Q(
            X,
            0.079 * breath
            - 0.053 * look
            + 0.091 * bob
            + 0.086 * plant
            - 0.201 * toss
            + 0.849 * arc
            - 0.114 * shake
            - 0.148 * up
            - 0.183 * wound
            + 0.19 * flinch
            - 0.296 * cry
            + 0.117 * land
            + 0.218 * fold
            + 0.196 * sleep,
        )
    )
    key("Neck", nq)
    key("Head", hq)
    key(
        "Jaw",
        Q(
            X,
            0.049 * breath
            + 0.043 * step
            + 0.081 * plant
            + 0.126 * toss
            + 0.094 * arc
            + 0.194 * wound
            + 0.421 * cry
            + 0.034 * fold,
        ),
    )
    key(
        "Beard",
        Q(
            X,
            -0.184 * breath
            - 0.197 * bob
            + 0.148 * toss
            - 0.816 * arc
            + 0.157 * shake
            - 0.211 * flinch
            - 0.169 * cry
            - 0.46 * fold,
        )
        @ Q(
            Y,
            0.173 * step + 0.083 * look + 0.317 * plant - 0.287 * wound + 0.243 * sleep,
        ),
    )
    key(
        "Tail",
        Q(
            Y,
            0.197 * breath
            + 0.233 * step
            - 0.299 * toss
            + 0.313 * lunge
            + 0.174 * wound
            + 0.291 * rear
            - 0.371 * sleep,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.129 * breath
                    + 0.178 * step
                    + 0.098 * plant
                    - 0.262 * toss
                    + 0.213 * arc
                    + 0.191 * wound
                    - 0.117 * cry
                    + 0.296 * fold
                ),
            ),
        )
        key(f"Lid.{s}", shift=-Z * 0.036 * (blink + wound + sleep))
    for n, (a, b, c, s, fore) in legs.items():
        g = (t + 0.5 * (s > 0) + 0.5 * fore) % 1
        v = min(1, g / 0.403)
        stride = (
            0.133
            * ((1 - 2 * ease(v)) if g < 0.403 else (2 * (g - 0.403) / 0.597 - 1))
            * (name == "Move")
        )
        lift = 0.159 * sin(pi * v) * (name == "Move") + 0.106 * wound * (s < 0 and fore)
        lift += fore * (
            0.424 * rear + 0.089 * up * (s < 0) + 0.136 * at(1, 6, 7, 13) * (s > 0)
        )
        foot = c + P(
            0.073 * s * fold,
            stride
            - 0.139 * rear * fore
            - 0.096 * fold * fore
            + 0.086 * lunge * (not fore),
            lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), foot, P(s * 0.134, -1, 0.114)
        )
        key(n, turn.inverted() @ u, turn.inverted() @ slide)
        key(n + ".Shin", u.inverted() @ v)
        key(n + ".Hoof", v.inverted() @ Q(X, 0.826 * lift))
    for n, (q, s, j) in roots.items():
        key(
            n,
            Q(
                Y,
                s
                * (
                    0.069 * breath
                    + 0.093 * step
                    + 0.411 * plant
                    + 0.117 * toss
                    + 0.086 * lunge
                    - 0.184 * wound
                    + 0.317 * rear
                    + 0.218 * fold
                ),
            )
            @ Q(
                Z,
                (j - 1.5)
                * (
                    0.093 * step
                    + 0.363 * plant
                    + 0.173 * arc
                    - 0.317 * rear
                    + 0.217 * sleep
                ),
            ),
        )
    for n, (q, s, j) in bells.items():
        pulse = sin(9 * p + j * 0.61)
        sway = (
            0.087 * breath
            + 0.139 * bob
            - 0.081 * look
            + 0.159 * plant
            - 0.24 * toss
            + 0.414 * arc
            - 0.648 * shake
            + 0.271 * up
            + 0.261 * wound
            - 0.239 * flinch
            + 0.272 * rear
            - 0.237 * land
            + 0.126 * fold
        )
        key(
            n,
            (turn @ nq @ hq).inverted()
            @ Q(X, sway * (1 + 0.239 * j) + 0.027 * breath * pulse)
            @ Q(
                Y,
                s
                * (
                    0.086 * step
                    + 0.142 * toss
                    + 0.093 * arc
                    - 0.251 * wound
                    + 0.176 * cry
                    + 0.191 * sleep
                ),
            ),
        )
        key(
            n + ".Tongue",
            Q(
                X,
                -sway * 0.471
                + pulse * (0.147 * step + 0.277 * arc + 0.228 * cry + 0.194 * wound),
            ),
        )
    for label, (q, s, j) in runners.items():
        size = at(10 + 2 * j, 16 + 2 * j, 63 - j, 75 - j)
        # Keep the hidden segments at the growing tip instead of
        # stretching an invisible strand all the way to the target.
        reach = (
            min(1, max(0, (88 * t - 10) / 26), max(0, (75 - 88 * t) / 22))
            if name == "Attack"
            else 0
        )
        point = chute(s, min(j / 10, reach))
        key(
            label,
            turn.inverted(),
            turn.inverted() @ (point - axis - shift) - (q - axis),
        )
        b = rig.pose.bones[label]
        b.scale = (max(0.0001, 16 * size),) * 3
        b.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )


bake(rig, counts, pose)
