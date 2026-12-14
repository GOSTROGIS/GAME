"""Knotjaw. The three mouths of Dunmire.
Blender 4.3.2 -- knotjaw.py -- knotjaw/model.glb
"""

import bpy, sys
from math import atan2, sin, cos, pi, tau, sqrt
from pathlib import Path
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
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

F = -Y
rng = random.Random(188974)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Knotjaw", bpy.data.armatures.new("Crookwater"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.091, 0.496))
chest = V((0, -0.443, 0.498))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, chest + Z * 0.327, "Root")


def spine(t):
    x, y, z = profile(
        [
            (0, -0.476, 0.511),
            (0.022, -0.117, 0.469),
            (0.041, 0.379, 0.47),
            (-0.039, 0.852, 0.444),
            (-0.157, 1.244, 0.416),
            (-0.038, 1.563, 0.533),
            (0.173, 1.715, 0.747),
            (0.203, 1.656, 0.961),
            (0.041, 1.492, 1.165),
        ],
        t,
    )
    return V((x, y, z))


for i in range(6):
    joint(
        f"Tail.{i}",
        spine((i + 2) / 8),
        spine((i + 3) / 8),
        "Root" if not i else f"Tail.{i-1}",
    )


def braid(t, i):
    q = i * tau / 3 + 1.662 * tau * t
    r = 0.155 * (1 - 0.817 * t**2)
    a = spine(t)
    d = (spine(min(t + 0.001, 1)) - spine(max(0, t - 0.001))).normalized()
    u = X - d.dot(X) * d
    u.normalize()
    v = u.cross(d)
    return a + r * (u * sin(q) + v * cos(q))


necks = {}
for i in (-1, 0, 1):
    a = braid(0, i)
    if i == 0:
        pts = [
            a,
            V((0.043, -0.518, 0.903)),
            V((-0.058, -0.569, 1.19)),
            V((0.013, -0.697, 1.461)),
        ]
    else:
        pts = [
            a,
            V((i * 0.27, -0.679 + 0.046 * i, 0.731)),
            V((i * 0.419, -0.806 + 0.124 * i, 0.988)),
            V((i * 0.532, -0.981 + 0.164 * i, 1.122 + 0.014 * i)),
        ]
    necks[i] = pts
    for j in range(3):
        joint(
            f"Neck.{i}.{j}", pts[j], pts[j + 1], "Chest" if not j else f"Neck.{i}.{j-1}"
        )
    n = "Head" if not i else f"Head.{i}"
    c = pts[-1]
    joint(n, c, c + 0.249 * F, f"Neck.{i}.2")
    joint(f"Jaw.{i}", c - Z * 0.039, c + F * 0.179 - 0.046 * Z, n)
    if not i:
        for j in range(12):
            u = V((sin(tau * j / 12), 0, cos(tau * j / 12)))
            p = c + F * 0.226 + u * 0.091
            joint(f"Petal.{j}", p, p + F * 0.042, n)
    else:
        joint(f"Fin.{i}", c, c + Y * 0.213, n)
legs = []
for i in range(4):
    s = (-1) ** i
    f = 1 if i < 2 else -1
    a = V((0.164 * s, 0.07 - 0.359 * f, 0.419))
    k = a + V((0.319 * s, -0.124 * f, -0.136))
    h = k + V((0.067 * s, 0.109 * f, -0.201))
    legs.append((a, k, h))
    joint(f"Leg.{i}", a, k, "Root")
    joint(f"Shank.{i}", k, h, f"Leg.{i}")
    joint(f"Foot.{i}", h, h + F * 0.147, f"Shank.{i}")
mesh.sculpt()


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
            if cloth == "mantle":
                fleck = octave(12) + 0.42 * octave(47) + 0.238 * octave(171)
                d += np.where(
                    fleck > 0.682, 0.507, np.where(fleck < -0.5, -0.312, -0.061)
                ) + 0.088 * octave(171)
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


hide = mesh.front = surface(
    "Braided hide", (0.163, 0.102, 0.048), 0.148, 0.412, cloth="mantle"
)
olive = surface("Bog olive", (0.141, 0.124, 0.067), 0.181, 0.374, cloth="mantle")
silt = surface("Silt vein", (0.224, 0.167, 0.084), 0.073, 0.416, cloth="mantle")
pale = surface("Underbelly", (0.389, 0.294, 0.164), 0.103, 0.443, cloth="iron")
web = surface("Fin web", (0.248, 0.072, 0.029), 0.143, 0.423, cloth="linen")
ridge = surface("Lacquer red", (0.371, 0.094, 0.029), 0.248, 0.447)
gold = surface("Copper flecks", (0.489, 0.243, 0.064), 0.328, 0.409)
gum = surface("Blood lip", (0.316, 0.062, 0.041), 0.126, 0.293)
black = surface("Throat", (0.022, 0.006, 0.005), 0.074, 0.579)
tooth = surface("Milk teeth", (0.703, 0.59, 0.413), 0.121, 0.318)
eye = surface("River pearl", (0.572, 0.64, 0.638), 0.379, 0.214, 0.18)
shine = surface("Spark", (0.791, 0.864, 0.812), 0.294, 0.183, 0.842)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=gold):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=gold, gauge=0.006, n=22):
    u, v = axes(d)


def stripe(fn, w, n, m=web):
    grid(n, 7, lambda t, v: (fn(t, v), w(t) if callable(w) else w, (t, v)), m)
    line(lambda t: fn(t, 1), 0.0034, w, ridge, n, 4)
    for j in range(1, n, 2):
        t = j / n
        line(
            lambda v: fn(t, v),
            lambda v: 0.0052 - 0.004 * v,
            w(t) if callable(w) else w,
            gold if j % 3 == 0 else ridge,
            7,
            4,
        )


def smoothbody(fn, radius, w, m, n, guide=X, glint=True):
    def at(t, v):
        d = (fn(min(1, t + 0.001)) - fn(max(0, t - 0.001))).normalized()
        x = d.cross(guide).normalized()
        y = d.cross(x)
        a = tau * v + 0.178 * sin(7 * t)
        r = radius(t) * (1 + 0.017 * sin(17 * a + 11 * t))
        return fn(t) + r * (x * cos(a) + y * sin(a))

    grid(n, 24, lambda t, v: (at(t, v), w(t) if callable(w) else w, (v, t)), m)
    for i in range(5):
        v = (i + 0.17) / 5
        line(
            lambda t: at(t, v + 0.017 * sin(9 * t + i)),
            lambda t: 0.029 * radius(t),
            w,
            pale if i % 3 else gold,
            n,
            4,
        )
    if glint:
        for j in range(n):
            a = rand(0.041, 0.916)
            v = rand(0.008, 0.998)
            stud(
                at(a, v),
                rand(0.002, 0.008),
                w(a) if callable(w) else w,
                gold if j % 3 else pale,
                6,
            )
    return at


# The three trunks wind together, sharing the same six-joint tail wave.
def weight(t):
    q = max(0, min(t * 8 - 0.52, 7))
    i = min(6, int(q))
    names = ["Chest", "Root"] + [f"Tail.{j}" for j in range(6)]
    return mix(names[i], names[i + 1], ease(q - i))


for i, m in zip((-1, 0, 1), (olive, hide, silt)):
    radius = lambda t: 0.142 * (1 - 0.969 * t**2.26)
    at = smoothbody(lambda t: braid(t, i), radius, weight, m, 107)
    stud(braid(1, i), 0.0053, group("Tail.5"), m, 7)
    for j in range(3):
        center = (j - i / 3) / 1.662
        if -0.036 < center < 0.931:

            def blade(t, v):
                q = max(0, min(1, center - 0.103 + 0.206 * t))
                return braid(q, i) + V(
                    (
                        0.017 * sin(5 * t) * v,
                        0.091 * v,
                        radius(q) * 0.823
                        + 0.123 * v * sin(t * pi) ** 0.712 * (1 + 0.103 * sin(41 * t)),
                    )
                )

            stripe(
                blade, lambda t: weight(min(1, max(0, center - 0.103 + 0.206 * t))), 19
            )


# A single swept fin unites the very end.
def sail(t, v):
    q = 0.732 + 0.268 * t
    return spine(q) + V(
        (
            0.019 * sin(14 * t) * v,
            -0.166 * v * sin(pi * t),
            0.081 + 0.236 * v * sin(pi * t) ** 0.724 + 0.014 * cos(49 * t) * v,
        )
    )


stripe(sail, lambda t: weight(0.732 + 0.268 * t), 34)
for i, (a, k, h) in enumerate(legs):
    s = (-1) ** i
    f = 1 if i < 2 else -0.43
    pts = [a, a.lerp(k, 0.517) + Z * 0.061, k, k.lerp(h, 0.412) + X * s * 0.022, h]

    def elbow(t):
        if t < 0.741:
            return mix(f"Leg.{i}", f"Shank.{i}", ease((t - 0.377) / 0.261))
        return mix(f"Shank.{i}", f"Foot.{i}", ease((t - 0.751) * 4.01))

    smoothbody(
        lambda t: path(pts, t),
        lambda t: 0.106 - 0.048 * t + 0.012 * sin(t * tau),
        elbow,
        hide,
        25,
        Y,
    )
    foot = group(f"Foot.{i}")
    oval(h, X * 0.079, Y * 0.073, Z * 0.073, olive, foot, 17, 10)
    oval(h - Z * 0.026, X * 0.076, Y * 0.074, Z * 0.05583, olive, foot, 13, 10)
    ahead = (X * s * 0.839 + F * f).normalized()
    across = Z.cross(ahead)

    # Webbing rises along the shank, then fans in five pleats over the toes.
    def toe(t, j):
        q = (j - 2.5) / 2.5
        tip = across * (0.197 * q) + ahead * (0.256 - 0.049 * q * q)
        return h + t * tip + Z * (-0.053 * t + 0.015 * sin(t * pi) - 0.016)

    for j in range(6):
        line(lambda t: toe(t, j), lambda t: 0.0131 - 0.0097 * t, foot, pale, 13, 7)
        for t in (0.34, 0.663, 0.921):
            stud(toe(t, j) + Z * (0.012 - 0.008 * t), 0.004, foot, gold)
        if j < 5:

            def wing(t, v):
                q = t * (0.971 - 0.123 * sin(pi * v))
                return toe(q, j).lerp(toe(q, j + 1), v) - Z * 0.006 * sin(v * pi)

            grid(13, 8, lambda t, v: (wing(t, v), foot, (t, v)), web)
            line(lambda v: wing(1, v), 0.0034, foot, ridge, 12, 4)
    for j in (0, 5):

        def side(t, v):
            c = k.lerp(h, t)
            return c.lerp(toe(t, j), v) + Z * 0.017 * sin(pi * v) * sin(pi * t)

        grid(
            11,
            9,
            lambda t, v: (side(t, v), mix(f"Shank.{i}", f"Foot.{i}", ease(v)), (v, t)),
            web,
        )
        line(
            lambda v: side(1, v),
            0.0033,
            lambda v: mix(f"Shank.{i}", f"Foot.{i}", ease(v)),
            ridge,
            14,
        )


def fang(p, d, r, w):
    line(
        lambda t: p + d * t + Y * 0.009 * sin(pi * t),
        lambda t: r * (1 - 0.972 * t),
        w,
        tooth,
        7,
        6,
    )


for i, pts in necks.items():
    oval(
        pts[0],
        X * 0.163,
        Y * 0.163,
        Z * 0.163,
        (olive, hide, silt)[i + 1],
        group("Chest"),
        21,
        14,
    )

    def weights(t):
        names = (
            ["Chest"]
            + [f"Neck.{i}.{j}" for j in range(3)]
            + ["Head" if not i else f"Head.{i}"]
        )
        q = t * 3 + 0.5
        j = min(3, int(q))
        return mix(names[j], names[j + 1], ease(q - j))

    def trunk(t):
        return path(pts, t)

    def thick(t):
        return 0.146 - 0.063 * t + 0.013 * cos(t * 11)

    at = smoothbody(trunk, thick, weights, (olive, hide, silt)[i + 1], 46, X)

    def sail(t, v):
        c = trunk(t)
        return c + V(
            (
                0.01 * sin(t * 13) * v,
                thick(t) * 0.81
                + v * 0.109 * sin(pi * t) ** 0.69 * (1 + 0.17 * sin(41 * t)),
                -0.093 * v * t,
            )
        )

    stripe(sail, weights, 33)
    c = pts[-1]
    w = group("Head" if not i else f"Head.{i}")
    lower = group(f"Jaw.{i}")
    oval(c + F * 0.029, X * 0.117, Y * 0.156, Z * 0.117, hide, w, 24, 15)
    # Flanking jaws differ in profile, dentition, nostrils and fanned barbels.
    if i:
        length = 0.319 if i < 0 else 0.279

        def form(t, v, under):
            width, height, z = profile(
                [
                    (0.087, 0.039, 0.042),
                    (0.112, 0.058, 0.043),
                    (0.092, 0.039, 0.037),
                    (0.071, 0.033, 0.029),
                    (0.05, 0.028, 0.014),
                    (0.021, 0.017, 0.012),
                    (0.001, 0.001, 0.009),
                ],
                t,
            )
            a = tau * v
            if under:
                width *= 0.94
                height *= 0.606
                z = -0.017 - z * 0.633
            return c + V(
                (
                    width * cos(a),
                    -length * t * (0.961 if under else 1),
                    z + height * sin(a),
                )
            )

        for under, bone, m in [(0, w, hide), (1, lower, pale)]:
            sign = 1 if under else -1
            grid(27, 24, lambda t, v: (form(t, v, under), bone, (v, t)), m)
            oval(
                c + F * length * 0.393 + Z * (0.018 if not under else -0.021),
                X * 0.087,
                F * length * 0.418,
                Z * 0.012,
                black,
                bone,
                20,
                9,
            )
            for s in (-1, 1):

                def lip(t):
                    a = 0.031 + 0.14 * under if s > 0 else 0.469 - 0.14 * under
                    a += -0.124 * s if not under else -0.091 * s
                    return form(t, a, under)

                line(lip, 0.0083, bone, gum, 21)
                for j in range(12 if i < 0 else 10):
                    t = 0.178 + j * (0.061 if i < 0 else 0.074)
                    p = lip(t)
                    fang(
                        p,
                        V(
                            (
                                -s * 0.004,
                                0.009,
                                0.035 * sign * (1 + 0.293 * cos(j * 4.41)),
                            )
                        ),
                        0.0085,
                        bone,
                    )
                line(
                    lambda t: form(t, (0.001 if s > 0 else 0.499), under),
                    lambda t: 0.004 + 0.005 * sin(t * pi),
                    bone,
                    pale,
                    17,
                )
            for j in range(4):
                p = lip(0.8 + j * 0.049)
                fang(p, V((-s * 0.005, 0.003, 0.038 * sign)), 0.006, bone)
        fin = group(f"Fin.{i}")

        def fan(t, v):
            return c + V(
                (
                    i * (0.083 - 0.042 * t),
                    0.056 + 0.08 * t + 0.131 * v * sin(t * pi) ** 0.591,
                    0.09 - 0.272 * t - 0.064 * v + 0.012 * cos(t * 41) * v,
                )
            )

        stripe(fan, fin, 24)
    else:
        # Concentric tooth rows in a fleshy ring form the third sucking mouth.
        def lamprey(t, v):
            r, d = profile(
                [
                    (0.089, 0.022),
                    (0.127, 0.121),
                    (0.121, 0.191),
                    (0.096, 0.237),
                    (0.073, 0.231),
                    (0.051, 0.167),
                    (0.001, 0.141),
                ],
                t,
            )
            return c + V(
                (r * cos(tau * v), -d + 0.006 * sin(v * 12 * tau), r * sin(v * tau))
            )

        grid(18, 47, lambda t, v: (lamprey(t * 0.453, v), w, (t, v)), silt)
        grid(15, 47, lambda t, v: (lamprey(0.453 + t * 0.547, v), w, (t, v)), black)
        oval(c + F * 0.123 - Z * 0.084, X * 0.081, F * 0.081, Z * 0.048, pale, lower)
        for j in range(12):
            u = V((sin(tau * j / 12), 0, cos(tau * j / 12)))
            p0 = c + 0.226 * F + u * 0.091
            petal = group(f"Petal.{j}")
            stud(p0, 0.027, petal, gum, 10)
            fang(p0 + F * 0.011, F * 0.056 - u * 0.077, 0.019, petal)
            fang(p0 - Y * 0.005 - u * 0.029, F * 0.024 - u * 0.037, 0.009, petal)
        loop(c + F * 0.23, X * 0.112, Z * 0.112, 0.008, w, pale, 39)
    for s in (-1, 1):
        p = c + V((s * 0.084, -0.086, 0.076))
        oval(p, X * 0.043, F * 0.048, Z * 0.043, olive, w, 14, 9)
        p += V((s * 0.016, -0.014, 0.014))
        oval(p, X * 0.034, F * 0.032, Z * 0.031, eye, w, 16, 11)
        stud(p + F * 0.027 + X * s * 0.011, 0.009, w, shine)
        arc(
            [
                p - X * 0.019 + F * 0.049,
                p + Z * 0.029 + X * 0.009 * s,
                p + Y * 0.117 - Z * 0.039,
            ],
            0.011,
            w,
            hide,
        )
        for j in range(3):
            p0 = c + V((0.102 * s, -0.122 + 0.022 * j, 0.018 * j))
            arc(
                [
                    p0,
                    p0 + X * 0.029 * s + Y * 0.133 + Z * 0.041,
                    p0 + Y * 0.248 - Z * (0.019 + 0.024 * j),
                ],
                lambda t: 0.009 - 0.0088 * t,
                w,
                ridge,
                18,
                5,
            )
        for j in range(2):
            p = c + V((s * (0.091 - 0.019 * j), -0.127 - 0.081 * j, -0.019))
            arc(
                [
                    p,
                    p + X * s * 0.032 + F * 0.078 - Z * 0.061,
                    p + X * s * 0.071 + F * 0.048 - Z * 0.127,
                    p + X * s * 0.057 + F * 0.105 - Z * (0.194 + 0.079 * j),
                ],
                lambda t: 0.0054 - 0.005 * t,
                w,
                gold,
                21,
                4,
            )
mesh.finish("Three mouths, one name")


def pose(name, t, p, key, beat):
    def tide(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    prepare = tide(1, 24, 31, 46)
    bark = tide(11, 26, 38, 47)
    bite = tide(29, 47, 47, 63)
    pull = tide(48, 59, 64, 82)
    recoil = beat("Hit", 0.01, 0.257, 0.307, 0.677)
    shiver = beat("Hit", 0.356, 0.618, 0.673, 0.962)
    howl = beat("Victory", 0.054, 0.388, 0.607, 0.817)
    clash = beat("Victory", 0.516, 0.737, 0.821, 0.988)
    bow = beat("Yield", 0.037, 0.632)
    drop = beat("Yield", 0.417, 0.962)
    off = V(
        (
            0.018 * sin(p)
            + 0.043 * step * cos(p)
            + 0.081 * prepare
            - 0.037 * bite
            - 0.043 * pull
            + 0.064 * recoil
            - 0.055 * clash
            + 0.092 * drop,
            0.013 * cos(p)
            + 0.07 * prepare
            - 0.216 * bite
            + 0.094 * pull
            + 0.061 * recoil
            - 0.045 * howl
            + 0.037 * bow,
            -0.021
            + 0.013 * cos(p)
            - 0.036 * step
            - 0.019 * step * cos(p * 2)
            - 0.058 * prepare
            - 0.063 * bite
            - 0.104 * recoil
            - 0.058 * shiver
            + 0.005 * howl
            - 0.052 * clash
            - 0.075 * bow
            - 0.027 * drop,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i in (0, 3))
        rise = max(0, sin(phase))
        goal = h + step * (F * 0.144 * cos(phase) + Z * 0.127 * rise**2)
        top, low, slide = solve(
            a, k, h, a + off, goal, X * (-1) ** i + F * (0.44 if i < 2 else -0.44)
        )
        key(f"Leg.{i}", top, slide)
        key(f"Shank.{i}", top.inverted() @ low)
        key(f"Foot.{i}", low.inverted())
    for i in range(6):
        phase = p - i * 0.822
        key(
            f"Tail.{i}",
            Q(
                Z,
                0.146 * sin(phase)
                + 0.228 * step * sin(phase)
                + 0.114 * prepare
                - 0.167 * bite
                + 0.111 * pull
                + 0.141 * recoil
                - 0.067 * shiver
                + 0.103 * howl
                - 0.197 * clash
                + 0.117 * drop,
            )
            @ Q(
                X,
                0.012 * sin(phase)
                + 0.016 * step
                + 0.027 * prepare
                + 0.021 * bite
                + 0.037 * recoil
                + 0.064 * howl
                + 0.031 * drop,
            ),
        )
    trunk = Q(
        Z,
        0.069 * sin(p)
        + 0.167 * step * cos(p)
        - 0.286 * prepare
        + 0.039 * bite
        + 0.326 * pull
        + 0.419 * recoil
        - 0.31 * shiver
        + 0.343 * howl
        - 0.516 * clash
        + 0.219 * bow,
    ) @ Q(
        X,
        0.037 * cos(p)
        + 0.041 * step
        - 0.068 * prepare
        + 0.158 * bite
        - 0.124 * recoil
        - 0.087 * howl
        + 0.123 * clash
        + 0.109 * drop,
    )
    key("Chest", trunk)
    for i, row in necks.items():
        s = 1 if i > 0 else -1
        parent = trunk
        for j in range(3):
            phase = p + i * 1.313 - j * 0.479
            q = (
                Q(
                    Z,
                    0.087 * cos(phase)
                    + 0.069 * step * cos(phase)
                    - 0.193 * i * prepare
                    + 0.061 * pull
                    + 0.163 * recoil
                    - 0.18 * shiver
                    + 0.106 * i * howl
                    - 0.224 * i * clash
                    - 0.12 * i * drop,
                )
                @ Q(
                    X,
                    0.083 * sin(phase)
                    + 0.041 * step
                    - 0.121 * prepare
                    - 0.097 * bark
                    + 0.17 * bite
                    + 0.162 * pull
                    - 0.094 * recoil
                    + 0.163 * shiver
                    - 0.148 * howl
                    + 0.181 * clash
                    + 0.117 * bow
                    + 0.094 * drop,
                )
                @ Q(
                    Y,
                    0.051 * cos(phase)
                    + i
                    * (0.163 * prepare + 0.112 * bite + 0.118 * howl + 0.147 * drop),
                )
            )
            if i == 0:
                d = row[j + 1] - row[j]
                q = q.slerp(
                    parent.inverted()
                    @ d.rotation_difference(V((0.026, -1, 0.197 + 0.189 * (1 - j)))),
                    bite,
                )
            key(f"Neck.{i}.{j}", q)
            parent = parent @ q
        if i:
            angle = Q(
                Z,
                i
                * (
                    0.451
                    + 0.17 * sin(p + i)
                    + 0.279 * bark
                    + 0.067 * step
                    + 0.219 * bite
                    + 0.161 * recoil
                    + 0.399 * howl
                    - 0.309 * clash
                    + 0.239 * drop
                ),
            ) @ Q(
                X,
                -0.113
                + 0.142 * sin(p + i)
                + 0.112 * step
                - 0.177 * prepare
                + 0.129 * bite
                + 0.113 * pull
                - 0.147 * recoil
                - 0.301 * howl
                + 0.121 * drop,
            )
            key(f"Head.{i}", angle)
            key(
                f"Fin.{i}",
                Q(
                    Y,
                    i
                    * (
                        0.149 * sin(p + i)
                        + 0.271 * step
                        + 0.437 * prepare
                        - 0.357 * bite
                        - 0.267 * recoil
                        + 0.606 * howl
                        - 0.179 * drop
                    ),
                ),
            )
        else:
            q = Q(
                Z,
                -0.041
                + 0.166 * cos(p)
                + 0.113 * step
                + 0.234 * prepare
                - 0.413 * pull
                - 0.316 * recoil
                + 0.241 * clash
                - 0.361 * bow,
            ) @ Q(
                X,
                0.079 * sin(p)
                - 0.237 * bark
                + 0.398 * pull
                + 0.281 * recoil
                - 0.347 * howl
                + 0.316 * drop,
            )
            key("Head", q.slerp(parent.inverted() @ Q(X, 0.052), bite))
        gape = (
            (0.429 if i < 0 else 0.162 if i > 0 else 0.079)
            + 0.067 * sin(2 * p + i)
            + 0.096 * step
            + 0.297 * prepare
            + 0.144 * bark
            - 0.13 * bite
            + 0.21 * pull
            + 0.224 * recoil
            + 0.367 * howl
            - 0.106 * drop
        )
        key(f"Jaw.{i}", Q(X, gape * (1 if i else 0.368)))
    for j in range(12):
        a = tau * j / 12
        q = (
            0.119 * sin(p + j * 0.591)
            + 0.086 * step
            + 0.581 * prepare
            + 0.411 * bark
            + 0.539 * bite
            - 0.173 * pull
            + 0.279 * recoil
            + 0.638 * howl
            - 0.112 * drop
        )
        key(f"Petal.{j}", Q(V((cos(a), 0, -sin(a))), -q))


bake(rig, (119, 44, 94, 28, 106, 87), pose)
