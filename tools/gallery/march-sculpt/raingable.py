"""Rain Gable • Roof Weather. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Rain Gable", bpy.data.armatures.new("The leaking ridge")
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
rng = random.Random(25421)
rand = rng.uniform
origin = V((0, 0, 0.702))
nape = V((0, -0.247, 0.844))
poll = V((0, -0.528, 0.901))
bones["Root"].head = origin
bones["Root"].tail = nape
joint("Neck", nape, poll, "Root")
joint("Head", poll, poll + 0.178 * F, "Neck")
joint("Jaw", poll - 0.054 * Z, poll + 0.222 * F - 0.086 * Z, "Head")
joint("Tail", origin + 0.183 * Y, origin + 0.688 * Y - 0.381 * Z, "Root")
joint("Ridge", origin + 0.162 * Z, origin + 0.531 * Z, "Root")
legs = {}
for s in sides:
    a = V((s * 0.197, 0.039, 0.621))
    k = V((s * 0.245, 0.284, 0.296))
    h = V((s * 0.272, 0.006 + 0.137 * s, 0.078))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.189 * F, f"Shin.{s}")
    a = V((s * 0.226, -0.173, 0.772))
    h = V((s * 0.381, -0.539, 0.558))
    joint(f"Wing.{s}", a, h, "Root")
    joint(f"Hand.{s}", h, h + 0.121 * F - 0.091 * Z, f"Wing.{s}")
    for j in range(9):
        p = V((s * 0.902, (j - 4) * 0.172, 0.787))
        joint(f"Rain.{s}.{j}", p, p - 0.121 * Z, "Ridge")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
def pigment(name, pixels, rough=0.76):
    image = bpy.data.images.new(
        name, width=pixels.shape[1], height=pixels.shape[0], alpha=False
    )
    image.colorspace_settings.name = "sRGB"
    rgba = np.ones((*pixels.shape[:2], 4), dtype="float32")
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = finish(name, (0.18, 0.1, 0.07), rough=rough)
    mat.use_nodes = True
    bs = mat.node_tree
    tex = bs.nodes.new("ShaderNodeTexImage")
    tex.image = image
    bs.links.new(tex.outputs["Color"], bs.nodes["Principled BSDF"].inputs["Base Color"])
    bs.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.197
    return mat


noise = np.random.default_rng(3289)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


slate = mesh.front = finish("Rain slate", (0.085, 0.117, 0.149), 0.174, 0.574)
dusk = finish("Cloud shadow", (0.051, 0.078, 0.103), 0.137, 0.537)
storm = finish("Slate glint", (0.163, 0.187, 0.212), 0.291, 0.419)
quill = finish("Pin feathers", (0.031, 0.042, 0.057), 0.157, 0.484)
down = weave("Fledgling", (0.234, 0.278, 0.327))
sill = finish("Bargeboard", (0.131, 0.071, 0.036), 0.247, 0.637)
edge = finish("Long oak", (0.243, 0.153, 0.087), 0.362, 0.463)
moss = finish("Roof moss", (0.112, 0.123, 0.047), 0.088, 0.714)
ochre = finish("Powder lichen", (0.338, 0.182, 0.042), 0.067, 0.73)
amber = finish("Gold iris", (0.629, 0.286, 0.049), 0.376, 0.286, 0.244)
pupil = finish("Pupil", (0.014, 0.009, 0.007), 0.176, 0.117)
glint = finish("Dawn glint", (0.717, 0.836, 0.94), 0.323, 0.233, 0.724)
glass = finish("Hanging drop", (0.25, 0.529, 0.694), 0.311, 0.236, 0.224)
glass.use_nodes = True
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.647
glass.blend_method = "BLEND"
horn = finish("Weathered horn", (0.167, 0.113, 0.081), 0.199, 0.419)
claw = finish("Slate talon", (0.041, 0.024, 0.014), 0.264, 0.328)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def sheet(fn, w, m, n=18, k=17, rev=False):
    grid(n, k, lambda t, v: (fn(t, v), w, (v, t)), m, rev)


def trim(fn, w, r=0.005, m=edge, n=31):
    tube(fn, r, w, m, n, 6)


def feather(q, d, axis, r, w, m):
    # A folded vane, short of its shaft on the windward edge.
    side = axis.normalized()
    normal = d.cross(side).normalized()

    def at(t, v):
        u = 2 * v - 1
        broad = (sin(t * pi) ** 0.571) * r
        return (
            q
            + t * d
            + side * u * broad * (0.954 + 0.046 * cos(t * 45))
            + normal * (0.386 * broad * (1 - abs(u)) + 0.079 * t * t)
        )

    sheet(at, w, m, 11, 4)
    trim(lambda t: at(t, 0.5), w, 0.0021, storm, 11)


root = group("Root")
oval(origin, 0.277 * X, 0.439 * Y, 0.278 * Z, down, root, 29, 21)
for j in range(6):
    for i in range(16):
        a = tau * i / 16
        c = V((0.251 * sin(a), -0.314 + 0.094 * j, 0.734 - 0.216 * cos(a)))
        feather(
            c,
            V((0.048 * sin(a), 0.222, -0.071 * cos(a) - 0.073)),
            X * cos(a) + Z * sin(a),
            0.071,
            root,
            rng.choice([dusk, quill, storm]),
        )
tail = group("Tail")
for i in range(29):
    u = i / 14 - 1
    c = origin + Y * 0.249 + X * u * 0.196 + Z * rand(-0.071, 0.091)
    feather(
        c,
        V((0.371 * u, 0.686 - 0.204 * u * u, -0.409 + 0.041 * u * u)),
        X,
        0.086,
        tail,
        dusk if i % 3 else slate,
    )
for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")
    oval(a, 0.124 * X, 0.169 * Y, 0.157 * Z, down, w, 19, 17)
    tube(lambda t: a.lerp(k, t), lambda t: 0.129 - 0.086 * t, w, down, 23, 17)
    for i in range(11):
        d = V((sin(tau * i / 11), cos(tau * i / 11), 0))
        feather(
            a + 0.093 * d,
            k - a + Z * 0.029,
            X if i % 2 else Y,
            0.05,
            w,
            dusk if i % 3 else quill,
        )
    w = group(f"Shin.{s}")
    arc([k, k.lerp(h, 0.379), h], 0.034, w, horn, 19, 11)
    for i in range(11):
        c = k.lerp(h, i / 11)
        axis = (k - h).normalized()
        ring(
            c,
            0.035 * X,
            0.035 * X.cross(axis).normalized(),
            0.005,
            w,
            claw if i == 10 else horn,
            13,
            5,
        )
    w = group(f"Foot.{s}")
    oval(h - 0.039 * Z, 0.064 * X, 0.097 * Y, 0.0386 * Z, horn, w, 17, 9)
    for j in [-1, 0, 1, 2]:
        d = (F + 0.766 * X * j).normalized() if j != 2 else Y
        p = h - 0.013 * Z
        q = h + d * (0.163 if not j else 0.131) - 0.051 * Z
        arc(
            [p, p.lerp(q, 0.647) - 0.01 * Z, q],
            lambda t: 0.027 - 0.009 * t,
            w,
            horn,
            13,
            7,
        )
        arc(
            [q, q + d * 0.033 + 0.004 * Z, q + d * 0.072 - 0.021 * Z],
            lambda t: 0.014 * (1 - 0.946 * t),
            w,
            claw,
            11,
            6,
        )
    w = group(f"Wing.{s}")
    a = V((s * 0.226, -0.173, 0.772))
    k = V((s * 0.331, -0.141, 0.617))
    h = V((s * 0.381, -0.539, 0.558))
    arc(
        [a, k, k.lerp(h, 0.372), h],
        lambda t: 0.036 + 0.069 * (1 - t) ** 2,
        w,
        horn,
        33,
        13,
    )
    for i in range(7):
        t = i / 6
        feather(
            a + Z * t * 0.113,
            (k - a) + Y * (0.137 + 0.082 * t) + Z * 0.027,
            (X + s * Z),
            0.061,
            w,
            dusk if i % 2 else slate,
        )
    for i in range(7):
        p = k.lerp(h, 0.168 + 0.109 * i)
        ring(p, 0.038 * X, 0.037 * Z, 0.005, w, horn, 13)
    w = group(f"Hand.{s}")
    bead(h, 0.041, w, horn)
    for j in [-1, 0, 1]:
        q = h + V((0.055 * j, -0.108 + 0.021 * j * j, -0.112 + 0.016 * j))
        arc(
            [h, h.lerp(q, 0.513) + 0.019 * Z, q],
            lambda t: 0.021 - 0.008 * t,
            w,
            horn,
            16,
            8,
        )
        bead(q, 0.016, w, edge)
        arc(
            [q, q + V((0, -0.014, -0.033)), q + V((0, 0.029, -0.061))],
            lambda t: 0.014 * (1 - 0.931 * t),
            w,
            claw,
            11,
            6,
        )

neck = group("Neck")
face = group("Head")
oval(nape + V((0, -0.089, -0.011)), 0.196 * X, 0.219 * Y, 0.182 * Z, down, neck, 29, 21)
oval(poll + V((0, 0.038, 0.008)), 0.189 * X, 0.188 * Y, 0.166 * Z, down, face, 33, 23)
for s in sides:
    for j in range(15):
        p = poll + V((s * 0.142, 0.019 * j, 0.041 - 0.006 * j))
        feather(
            p,
            V((s * 0.041, 0.119, -0.154)),
            X + s * 0.521 * Y,
            0.048,
            face,
            dusk if j % 3 else storm,
        )
    c = poll + V((s * 0.099, -0.125, 0.016))
    d = (s * 0.618 * X - 0.773 * Y).normalized()
    u = (0.773 * X + s * 0.618 * Y).normalized()
    oval(c, u * 0.061, 0.031 * d, Z * 0.066, claw, face, 23, 17)
    oval(c + 0.014 * d, u * 0.043, 0.026 * d, Z * 0.046, amber, face, 23, 17)
    oval(c + 0.025 * d, u * 0.029, 0.019 * d, Z * 0.031, pupil, face, 19, 15)
    bead(c + 0.043 * d + Z * 0.014 + u * 0.009, 0.006, face, glint)
    bead(c + 0.044 * d + Z * 0.009 - u * 0.007, 0.002, face, glint)
    for j in [-1, 1]:

        def lid(t):
            a = t * pi
            return (
                c
                + u * 0.052 * cos(a)
                + d * (0.017 + 0.014 * sin(a))
                + Z * (j * 0.044 * sin(a) + s * 0.011 * cos(a))
            )

        trim(lid, face, 0.006, horn, 19)
        if j == 1:
            trim(lambda t: lid(t) + 0.011 * Z, face, 0.019, dusk, 21)
            for i in range(7):
                feather(
                    lid(i / 7) + Z * 0.026,
                    V((s * 0.109, 0.091, 0.031)),
                    Z,
                    0.021,
                    face,
                    slate,
                )
    for j in range(5):
        q = poll + V((s * (0.018 + 0.027 * j), -0.121 + 0.006 * j, -0.056))
        feather(q, V((s * 0.091, 0.029, -0.105)), X, 0.028, face, storm)


def bill(t, v):
    a = pi * v
    return poll + V(
        (
            cos(a) * 0.106 * (1 - 0.946 * t),
            -0.118 - 0.184 * t,
            -0.066 + 0.086 * sin(a) * (1 - t * t) - 0.093 * t**4,
        )
    )


sheet(bill, face, horn, 32, 27)
for v in (0, 1):
    trim(lambda t: bill(t, v), face, 0.007, claw)
for s in sides:
    c = bill(0.404, 0.5 + 0.291 * s)
    oval(c, 0.009 * X, 0.017 * Y, 0.011 * Z, claw, face, 15, 9)
jaw = group("Jaw")
sheet(
    lambda t, v: bill(0.874 * t, v) - Z * (0.012 + 0.107 * sin(pi * v) * (1 - t * t)),
    jaw,
    claw,
    28,
    17,
    True,
)

roof = group("Ridge")


# The edges are raised away from the folded wings. No part of the living
# head is mortared into the gable. The oaken rib stays above the brow.
def tile(s, u, v, high=0):
    return V(
        (s * 0.903 * u, v, 1.476 - 0.669 * u - 0.113 * v + 0.024 * sin(pi * u) + high)
    )


for s in sides:

    def fascia(t, v):
        return tile(s, t, -0.691 + 1.384 * v)

    sheet(fascia, roof, sill, 14, 39, s > 0)
    for i in range(6):
        for j in range(7):
            start = -0.69 + (1.38 / 7) * j

            def shingle(t, v):
                u = 0.156 * i + t * 0.197
                x = start + 0.191 * v + 0.005 * sin(j * 11 + t * 7)
                return tile(
                    s,
                    u,
                    x,
                    0.067
                    - 0.006 * i
                    + 0.012 * t
                    - 0.006 * v * v
                    + 0.003 * cos(7 * v + 4 * j),
                )

            sheet(
                shingle,
                roof,
                [slate, dusk, slate, storm][(7 * i + 3 * j) % 4],
                8,
                11,
                s > 0,
            )
            trim(lambda v: shingle(1, v), roof, 0.006, dusk, 11)
            for t in [0.73, 0.951]:
                bead(shingle(t, 0.177), 0.006, roof, edge)
            for k in range(6):
                t, v = rand(0.011, 0.927), rand(0.04, 0.97)
                q = shingle(t, v)
                r = rand(0.003, 0.021)
                oval(
                    q,
                    V((r * s, 0, -0.751 * r)),
                    Y * r,
                    Z * 0.002,
                    ochre if k == 0 else moss,
                    roof,
                    7,
                    4,
                )
    for y in [-0.689, 0.687]:
        for j in range(3):
            u = j / 3

            def arch(t):
                return tile(s, u + t / 3, y, -0.086 + 0.094 * sin(pi * t))

            trim(arch, roof, 0.017, sill)
            trim(lambda t: arch(t) + F * 0.011, roof, 0.006, edge)
            p = arch(1)
            arc(
                [p + Z * 0.08, p, p - 0.067 * Z],
                lambda t: 0.027 * (1 - 0.918 * t),
                roof,
                sill,
                13,
                8,
            )
        arc([tile(s, 0, y), tile(s, 0.414, y), tile(s, 1, y)], 0.032, roof, sill, 21, 9)
        trim(lambda t: tile(s, t, y, 0.043), roof, 0.011, edge)
    for i in range(8):
        y = -0.688 + i * 0.172
        trim(
            lambda t: tile(s, 1, y + 0.172 * t, -0.042 + 0.051 * sin(t * pi)),
            roof,
            0.012,
            sill,
        )
        p = tile(s, 1, y)
        arc([p, p - 0.09 * Z], lambda t: 0.017 * (1 - 0.861 * t), roof, edge)
        if i % 3 == 1:
            for j in range(9):
                d = rand(0.007, 0.053)
                p = tile(s, rand(0.211, 0.963), y + rand(0.024, 0.15), 0.07)
                arc(
                    [p, p + 0.041 * s * X, p + 0.056 * s * X - Z * d * 2],
                    lambda t: 0.009 * (1 - 0.947 * t),
                    roof,
                    moss,
                )
    for j in range(9):
        w = group(f"Rain.{s}.{j}")
        p = tile(s, 1, (j - 4) * 0.172, -0.091)
        r = 0.017 + 0.008 * cos(4 * j + 1)

        def drop(t, v):
            a = tau * v
            q = r * sin(pi * t) ** 0.613 * (1 - 0.766 * t)
            return p + V((q * sin(a), q * cos(a), -0.117 * (1 - t)))

        sheet(drop, w, glass, 14, 11, True)
        bead(drop(0.236, 0.459), 0.004, w, glint)
        bead(drop(0.353, 0.401), 0.003, w, glint)
for y in [-0.69, 0.692]:
    p = V((0, y, 1.476 - 0.113 * y))
    arc(
        [p - 0.263 * Z, p, p + 0.167 * Z],
        lambda t: 0.044 * (1 - abs(t * 2 - 1) ** 3),
        roof,
        sill,
        17,
        11,
    )
    for z in [0.037, 0.098, -0.211]:
        ring(p + Z * z, 0.041 * X, 0.041 * Y, 0.008, roof, edge)
    for s in sides:
        arc(
            [p - Z * 0.242, p + s * 0.073 * X - 0.103 * Z, p + X * s * 0.031],
            0.014,
            roof,
            sill,
            13,
        )
        ring(p + 0.042 * s * X - 0.119 * Z, 0.038 * X, 0.042 * Z, 0.008, roof, edge)
arc([tile(1, 0, -0.691, 0.074), tile(1, 0, 0.692, 0.074)], 0.044, roof, dusk)
for j in range(8):
    y = j * 0.181 - 0.641
    ring(tile(1, 0, y, 0.074), X * 0.046, Z * 0.046, 0.005, roof, storm)
# The roof grows from a high, flexible fan of quills between the shoulders.
# Bury each arch at the pivot so that the bird can tilt the ridge to spill.
for s in sides:
    for j in range(5):
        y = -0.197 + 0.095 * j
        c = origin + V((s * 0.106, y, 0.116))
        peak = tile(s, 0.199, y)
        arc([c, c + 0.169 * Z, peak], lambda t: 0.061 - 0.033 * t, roof, sill, 16, 11)
        arc(
            [c + Z * 0.083, c + 0.148 * Z, peak + X * s * 0.139 - Z * 0.094],
            0.023,
            roof,
            edge,
            19,
            8,
        )
        for i in range(6):
            a = peak.lerp(c, 0.082 + 0.104 * i)
            feather(
                a,
                V((s * (0.144 - 0.012 * i), 0.082, -0.291)),
                X,
                0.073,
                roof,
                dusk if i % 2 else slate,
            )
            feather(
                a,
                V((s * (0.079 - 0.009 * i), -0.066, -0.256)),
                Y,
                0.071,
                roof,
                quill if i % 2 else storm,
            )
oval(origin + Z * 0.338, X * 0.129, Y * 0.257, Z * 0.293, down, roof, 24, 18)

mesh.finish("The leaking ridge")

counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    billow = cue(3, 23, 29, 46)
    cock = cue(17, 34, 37, 49)
    cast = cue(36, 50, 50.01, 71)
    shower = cue(52, 64, 72, 91)
    crash = beat("Hit", 0.016, 0.217, 0.318, 0.711)
    right = beat("Hit", 0.241, 0.486, 0.619, 0.967)
    preen = beat("Victory", 0.037, 0.284, 0.718, 0.901)
    flap = beat("Victory", 0.311, 0.503, 0.634, 0.944)
    crouch = beat("Yield", 0.038, 0.871)
    shelter = beat("Yield", 0.332, 0.953)
    breath = sin(p)
    shift = V(
        (
            0.009 * breath
            + 0.049 * step * sin(p)
            + 0.061 * billow
            - 0.061 * cast
            + 0.049 * crash,
            0.031 * step * cos(2 * p) + 0.052 * billow - 0.148 * cast + 0.093 * crash,
            -0.031
            + 0.016 * breath
            - 0.041 * step
            + 0.029 * step * sin(2 * p)
            - 0.053 * billow
            - 0.071 * cast
            - 0.061 * crash
            - 0.117 * crouch,
        )
    )
    rootQ = Q(
        Z,
        0.019 * cos(p)
        + 0.129 * step * cos(p)
        + 0.151 * billow
        - 0.114 * cast
        + 0.169 * crash
        - 0.174 * preen,
    ) @ Q(
        X,
        0.019 * sin(2 * p)
        - 0.053 * billow
        + 0.079 * cast
        - 0.113 * crash
        + 0.057 * right
        - 0.067 * preen
        + 0.126 * crouch,
    )
    key("Root", rootQ, shift)
    ridgeQ = Q(
        Y,
        0.026 * breath
        + 0.041 * step * cos(p)
        - 0.166 * billow
        + 0.192 * cast
        - 0.071 * shower
        - 0.153 * crash
        + 0.103 * right
        + 0.116 * flap
        - 0.101 * crouch,
    ) @ Q(
        X,
        0.014 * cos(p)
        - 0.074 * billow
        + 0.069 * cast
        + 0.057 * shower
        + 0.038 * crash
        + 0.042 * shelter,
    )
    key("Ridge", ridgeQ)
    key(
        "Neck",
        Q(
            Z,
            0.081 * cos(p)
            + 0.131 * step * sin(p)
            - 0.324 * billow
            + 0.297 * cast
            - 0.273 * crash
            + 0.543 * preen
            - 0.49 * flap,
        )
        @ Q(
            X,
            0.076
            + 0.041 * breath
            + 0.066 * step
            + 0.099 * billow
            + 0.118 * cast
            - 0.034 * crash
            + 0.251 * shelter,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.049 * sin(p)
            + 0.169 * billow
            - 0.121 * cast
            + 0.229 * crash
            - 0.316 * preen
            + 0.117 * flap,
        )
        @ Q(
            X,
            0.036 * cos(2 * p)
            + 0.15 * billow
            + 0.163 * cock
            - 0.166 * cast
            + 0.087 * shower
            - 0.176 * crash
            + 0.11 * right
            + 0.206 * preen
            + 0.172 * shelter,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.043
            + 0.019 * breath
            + 0.029 * step
            + 0.382 * cock
            + 0.224 * cast
            + 0.317 * crash
            + 0.359 * flap
            + 0.07 * shelter,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.089
            + 0.066 * breath
            + 0.134 * step * cos(p)
            + 0.077 * billow
            + 0.196 * cast
            + 0.072 * crash
            + 0.189 * flap
            + 0.166 * crouch,
        )
        @ Q(
            Z,
            0.019 * cos(p)
            + 0.082 * step * sin(p)
            - 0.197 * cast
            + 0.099 * crash
            + 0.184 * preen,
        ),
    )
    for s, (a, k, h) in legs.items():
        phase = p + (pi if s < 0 else 0)
        dest = (
            h
            + 0.154 * step * cos(phase) * F
            + 0.119 * step * max(0, sin(phase)) ** 2 * Z
        )
        start = origin + shift + rootQ @ (a - origin)
        upper, lower, slide = solve(a, k, h, start, dest, Y + 0.129 * s * X)
        key(f"Thigh.{s}", rootQ.inverted() @ upper, rootQ.inverted() @ slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.036 * sin(phase)
                    + 0.091 * step
                    + 0.227 * billow
                    + 0.177 * cast
                    + 0.169 * crash
                    + 0.394 * flap
                    - 0.161 * shelter
                ),
            )
            @ Q(
                X,
                0.056 * cos(p)
                + 0.273 * step * sin(phase)
                + 0.264 * billow
                - 0.166 * cast
                + 0.104 * crash
                - 0.136 * preen
                + 0.164 * shelter,
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                X,
                0.087 * sin(phase)
                + 0.136 * step
                + 0.266 * billow
                - 0.178 * cast
                - 0.377 * crash
                + 0.154 * preen
                - 0.413 * flap
                + 0.159 * shelter,
            ),
        )
        for j in range(9):
            # The guide bead lands first. The following drops spread in its wake.
            a = 27 + j * 1.93
            fall = cue(a, 50 + j * 1.57, 51 + j * 1.57, 73 + j * 1.7) if s > 0 else 0
            name_drop = f"Rain.{s}.{j}"
            mount = V((s * 0.902, (j - 4) * 0.172, 0.787))
            hinge = origin + 0.162 * Z
            world = origin + shift + rootQ @ (hinge - origin + ridgeQ @ (mount - hinge))
            target = V((0.055 * j, -1.407 + 0.136 * j, 0.311 + 0.029 * j))
            delta = (rootQ @ ridgeQ).inverted() @ (target - world) * fall
            key(
                name_drop,
                Q(
                    X,
                    0.058 * sin(phase + j)
                    + 0.193 * step
                    + 0.239 * fall
                    + 0.229 * crash
                    - 0.269 * flap,
                ),
                delta,
            )


bake(rig, tuple(counts.values()), pose)
