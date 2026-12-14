"""Graft Fox • Graft runner. Blender 4.3 -- model.glb."""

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
    "Graft Fox", bpy.data.armatures.new("orchard_witnesses")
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
rng = random.Random(69050)
rand = rng.uniform
origin = V((0, 0, 0.747))
nape = V((0, -0.362, 0.798))
poll = V((0, -0.607, 0.829))
bones["Root"].head = origin
bones["Root"].tail = origin + 0.271 * F
joint("Neck", nape, poll, "Root")
joint("Head", poll, poll + 0.251 * F - 0.099 * Z, "Neck")
joint("Jaw", poll - 0.071 * Z, poll + 0.211 * F - 0.141 * Z, "Head")
muzzle = poll + 0.268 * F - 0.112 * Z
legs = {}
for s in sides:
    a = V((s * 0.122, -0.294, 0.746))
    k = V((s * 0.154, -0.184, 0.447))
    h = V((s * 0.196, -0.413 + s * 0.179, 0.058))
    legs[f"Fore.{s}"] = a, k, h, h
    a = V((s * 0.117, 0.314, 0.771))
    k = V((s * 0.154, 0.103, 0.491))
    m = V((s * 0.167, 0.548, 0.291))
    h = V((s * 0.192, 0.524 - s * 0.071, 0.058))
    legs[f"Hind.{s}"] = a, k, m, h
    p = poll + V((0.083 * s, 0.029, 0.089))
    joint(f"Ear.{s}", p, p + 0.121 * s * X + 0.179 * Z, "Head")
for n, (a, k, m, h) in legs.items():
    joint(n + ".Thigh", a, k, "Root")
    joint(n + ".Shin", k, m, n + ".Thigh")
    if n.startswith("Hind"):
        joint(n + ".Hock", m, h, n + ".Shin")
    joint(
        n + ".Foot",
        h,
        h + 0.151 * F,
        n + (".Hock" if n.startswith("Hind") else ".Shin"),
    )
c = V((0, 0.419, 0.814))
joint("Tail", c, c + 0.334 * Y - 0.174 * Z, "Root")
joint("Brush", c + 0.334 * Y - 0.174 * Z, c + 0.636 * Y - 0.486 * Z, "Tail")
grip = muzzle + 0.048 * Y - 0.011 * Z
joint("Scion", grip, grip + 0.319 * X, "Jaw")
fruit = grip + V((0.337, -0.041, 0.083))
joint("Pear", fruit, fruit - 0.091 * Z, "Scion")
joint("Scar", nape - X * 0.179, nape - X * 0.179 + 0.174 * Z, "Neck")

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


noise = np.random.default_rng(69550)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.032
fleck = (
    np.sin(0.371 * x + 0.911 * np.cos(0.041 * y)) * 0.031
    + np.cos(0.129 * y + 0.471 * x) * 0.029
    + 0.051 * np.sin(0.199 * x + 0.043 * y)
)
fur = mesh.front = pigment(
    "Bark fur", np.array((0.557, 0.486, 0.411)) + (grain + fleck)[:, :, None]
)
cream = finish("Pearl bark", (0.531, 0.419, 0.301))
tawny = finish("Peeling bast", (0.217, 0.136, 0.071))
under = finish("Bole", (0.053, 0.037, 0.023))
soot = finish("Ash", (0.029, 0.023, 0.019))
velvet = finish("Down", (0.213, 0.137, 0.093))
amber = finish("Hazel", (0.414, 0.179, 0.026), 0.119, 0.277)
pupil = finish("Pupil", (0.003, 0.002, 0.002), 0.241, 0.151)
glint = finish("Spark", (0.811, 0.667, 0.511))
seam = finish("Bark seam", (0.649, 0.036, 0.011), 0.141, 0.314, 0.214)
bud = finish("Bud", (0.054, 0.109, 0.031))
petal = finish("Petal", (0.661, 0.451, 0.471))
pear = finish("Pear", (0.424, 0.213, 0.036), 0.071, 0.421)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def skin(fn, w, m, n=20, k=27, flip=False):
    grid(n, k, lambda t, v: (fn(t, v), w(t) if callable(w) else w, (v, t)), m, flip)


def strand(fn, w, t, v, size, axis, mat):
    p = fn(t, v)
    a = (fn(t + 0.001, v) - p).normalized()
    b = (fn(t, v + 0.001) - p).normalized()
    h = b.cross(a).normalized()
    d = (h * 0.49 + axis).normalized()
    r = (b - d * b.dot(d)).normalized() * size * 0.081
    p = p - h * 0.002
    # A triangular fold has two normals so its tip catches light at oblique angles.
    grid(
        1,
        2,
        lambda u, x: (
            p
            + (x - 0.5) * r * 2 * (1 - u)
            + h * (1 - abs(2 * x - 1)) * size * 0.093 * (1 - u)
            + d * u * size,
            w,
            (u, x),
        ),
        mat,
    )


def scatter(fn, w, n, axis, size, mats=(soot, under, tawny)):
    for i in range(n):
        t = rand(0.046, 0.942)
        v = rand(0.016, 0.976)
        strand(
            fn,
            w(t) if callable(w) else w,
            t,
            v,
            rand(0.31, 1.16) * size,
            axis,
            rng.choice(mats),
        )


def pelt(c, x, y, z, w, m=fur):
    def at(t, v):
        u = pi * t
        a = tau * v
        return c - x * sin(a) * sin(u) - z * cos(a) * sin(u) - y * cos(u)

    skin(at, w, m, 19, 31)
    return at


def torso(t, v):
    y = -0.487 + 1.017 * t
    z = mesh.smooth([0.749, 0.789, 0.768, 0.721, 0.734, 0.774, 0.746], 6 * t)
    a = v * tau
    d = mesh.smooth([0.071, 0.168, 0.179, 0.126, 0.132, 0.162, 0.049], 6 * t)
    return V((-d * sin(a), y, z - 1.232 * d * cos(a)))


root = group("Root")
skin(torso, root, fur, 39, 41)
scatter(torso, root, 1701, Y, 0.084, (cream, fur, tawny, cream, fur))
neck = group("Neck")
ruff = pelt(
    nape + V((0, -0.066, 0.023)), 0.196 * X, 0.211 * Y + 0.053 * Z, 0.183 * Z, neck
)
scatter(ruff, neck, 839, Y - 0.37 * Z, 0.079, (cream, fur, tawny, cream))
for n, (a, k, m, h) in legs.items():
    fore = n.startswith("Fore")
    upper = group(n + ".Thigh")
    q = a.lerp(k, 0.357)
    leg = pelt(
        q,
        0.094 * X,
        Y * (0.107 if fore else 0.139),
        Z * (0.141 if fore else 0.211),
        upper,
    )
    scatter(leg, upper, 278, Y - Z, 0.059, (cream, tawny, fur))

    def weight(t):
        return mix(n + ".Thigh", n + ".Shin", ease((t - 0.411) / 0.177))

    pts = [a, a.lerp(k, 0.427), k, k.lerp(m, 0.451), m]

    def point(t, v):
        p = path(pts, t)
        d = (path(pts, t + 0.001) - path(pts, t - 0.001)).normalized()
        r = mesh.smooth(
            (
                [0.081, 0.084, 0.042, 0.036, 0.026]
                if fore
                else [0.111, 0.117, 0.067, 0.047, 0.041]
            ),
            t * 4,
        )
        return p + r * (X * sin(v * tau) + X.cross(d).normalized() * cos(v * tau))

    skin(point, weight, fur, 39, 21)
    scatter(point, weight, 236, -Z, 0.031, (fur, under, tawny))
    if not fore:
        w = group(n + ".Hock")
        oval(m, 0.049 * X, 0.041 * Y, 0.046 * Z, fur, w, 14, 11)
        arc([m, m.lerp(h, 0.343), h], lambda t: 0.036 - 0.011 * t, w, fur, 24, 13)
        arc(
            [m + 0.028 * Y, m.lerp(h, 0.44) + 0.023 * Y, h + 0.019 * Y],
            0.007,
            w,
            under,
            19,
        )
    foot = group(n + ".Foot")
    oval(h, 0.031 * X, 0.036 * Y, 0.037 * Z, fur, foot, 19, 11)
    pelt(h + F * 0.039 - 0.021 * Z, 0.047 * X, 0.083 * Y, 0.03612 * Z, foot)
    for i in range(4):
        q = h + V(((i - 1.5) * 0.024, -0.092 + 0.011 * abs(i - 1.5), -0.038))
        oval(q, 0.016 * X, 0.037 * Y, 0.0191 * Z, tawny, foot, 11, 9)
        arc(
            [q + F * 0.019, q + F * 0.036 + Z * 0.006, q + F * 0.051 - Z * 0.014],
            lambda t: 0.0087 * (1 - 0.946 * t),
            foot,
            soot,
        )
for s in sides:
    for i in range(136):
        a = rand(0.091, 0.761)
        b = rand(0.143, 0.374) * s
        r = rand(0.074, 0.144)

        def peel(t, v):
            p = torso(a + t * r, b + 0.061 * t + (v - 0.5) * 0.019 * sin(pi * t))
            return p + V(
                (
                    -s * (0.013 + 0.011 * sin(pi * t) + 0.009 * sin(pi * v)),
                    0.027 * t,
                    -0.047 * t,
                )
            )

        skin(peel, root, cream if i % 4 == 0 else fur, 8, 4)


def brush(t, v):
    a = tau * v
    r = mesh.smooth(
        [0.057, 0.116, 0.139, 0.136, 0.106, 0.086, 0.067, 0.024, 0.001], t * 8
    )
    q = path(
        [
            c,
            c + 0.157 * Y - 0.021 * Z,
            c + 0.334 * Y - 0.174 * Z,
            c + 0.531 * Y - 0.329 * Z,
            c + 0.612 * Y - 0.549 * Z,
        ],
        t,
    )
    return q + r * (sin(a) * X + cos(a) * (0.731 * Y + 0.751 * Z))


def attach(t):
    return mix("Tail", "Brush", ease(min(1, max(0, (t - 0.391) / 0.271))))


skin(brush, attach, fur, 51, 28)
scatter(brush, attach, 1437, Y - 0.841 * Z, 0.107, (fur, cream, cream, tawny))

mask = group("Head")
jaw = group("Jaw")


def skull(t, v):
    a = tau * v
    r = mesh.smooth(
        [0.011, 0.039, 0.053, 0.081, 0.117, 0.132, 0.121, 0.087, 0.017], t * 8
    )
    z = mesh.smooth(
        [-0.093, -0.086, -0.073, -0.041, -0.013, 0.007, 0.011, 0.014, 0.006], t * 8
    )
    return poll + V((-r * sin(a), -0.267 + 0.389 * t, z - r * 0.935 * cos(a)))


skin(skull, mask, fur, 47, 43)
scatter(skull, mask, 619, Y - 0.137 * Z, 0.022, (cream, fur, fur, tawny))
for s in sides:
    c = poll + V((s * 0.073, -0.119, 0.013))
    d = V((s * 0.631, -0.776, 0))
    u = V((0.776, 0.631 * s, 0))
    oval(c, u * 0.042, 0.029 * d, Z * 0.031, under, mask, 21, 13)
    oval(c + 0.013 * d, u * 0.028, 0.02 * d, Z * 0.023, amber, mask, 21, 17)
    oval(c + 0.021 * d, u * 0.014, 0.016 * d, Z * 0.019, pupil, mask, 21, 13)
    bead(c + 0.037 * d + Z * 0.008, 0.0046, mask, glint)
    for sign in [-1, 1]:

        def lid(t):
            a = pi * t
            return (
                c
                + u * cos(a) * 0.039
                + Z * (0.013 * cos(a) * s + sign * 0.014 * sin(a))
                + d * (0.016 + 0.016 * sin(a))
            )

        tube(lid, 0.0047, mask, soot, 19, 7)
        tube(lambda t: lid(t) + sign * Z * 0.006, 0.004, mask, cream, 19, 7)
        if sign > 0:
            tube(lambda t: lid(t) + Z * 0.014, 0.008, mask, tawny, 21, 8)
    arc(
        [lid(0.5) + 0.018 * Z, lid(0.5) + 0.056 * Z, lid(0.5) + 0.073 * Z + 0.038 * Y],
        0.004,
        mask,
        cream,
        11,
    )
    cheek = pelt(
        poll + V((s * 0.029, -0.219, -0.089)),
        0.025 * X,
        0.049 * Y,
        0.029 * Z,
        mask,
        cream,
    )
    scatter(cheek, mask, 41, Y, 0.011, (cream,))
    for j in range(9):
        p = poll + V(
            (s * (0.036 + 0.002 * j), -0.257 + 0.004 * j, -0.097 + 0.009 * (j % 3))
        )
        bead(p, 0.002, mask, under)
        arc(
            [
                p,
                p + V((0.046 * s, -0.013, 0.011)),
                p + V((s * rand(0.091, 0.147), 0.024, 0.061 - 0.013 * j)),
            ],
            lambda t: 0.00087 * (1 - 0.951 * t),
            mask,
            cream,
            17,
            4,
        )
    q = poll + V((0.083 * s, 0.029, 0.089))
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = (v - 0.5) * 3.36
        u = mesh.smooth([0.043, 0.063, 0.052, 0.031, 0.018, 0.001], 5 * t)
        return q + V(
            (
                s * (u * sin(a) + 0.097 * t),
                0.043 * t + 0.744 * u * (cos(a) - 0.64),
                t * 0.196,
            )
        )

    skin(ear, w, velvet, 33, 19, s < 0)
    skin(lambda t, v: ear(t, v) + 0.012 * Y + 0.009 * s * X, w, fur, 33, 19, s > 0)
    for v in (0, 1):
        tube(
            lambda t: ear(t, v) + 0.005 * Y,
            lambda t: 0.009 * (1 - 0.917 * t),
            w,
            under,
            33,
            7,
        )
        for i in range(43):
            p = ear(i / 43, v)
            arc(
                [p, p + Z * 0.011, p + Z * rand(0.017, 0.037) + 0.015 * s * X],
                lambda t: 0.002 * (1 - 0.965 * t),
                w,
                cream,
                9,
                4,
            )
oval(muzzle + 0.021 * Z, 0.031 * X, 0.019 * Y, 0.021 * Z, pupil, mask, 23, 13)
bead(muzzle + 0.031 * Z + 0.016 * F, 0.005, mask, glint)
arc(
    [muzzle - 0.041 * X + 0.049 * Y, muzzle, muzzle + 0.041 * X + 0.049 * Y],
    0.007,
    mask,
    under,
    15,
)
pelt(muzzle + 0.093 * Y - 0.007 * Z, 0.043 * X, 0.103 * Y, 0.019 * Z, jaw, cream)

# Inset shoulder graft and raised bark lips.
scar = group("Scar")
for j in range(3):

    def wound(t):
        a = -0.743 + t * 1.653
        return nape + V(
            (
                -0.197 * cos(a),
                -0.017 + 0.037 * t + 0.004 * sin(t * 41),
                -0.194 * sin(a) + 0.024,
            )
        )

    tube(
        lambda t: wound(t) + Y * (j - 1) * 0.014,
        0.009,
        scar,
        seam if j == 1 else tawny,
        33,
        7,
    )
for i in range(21):
    p = wound(i / 21)
    bead(p, 0.013, scar, seam)
    arc(
        [p, p + V((-0.006, 0.027, 0.017)), p + V((-0.003, 0.069, -0.041))],
        lambda t: 0.004 * (1 - t),
        scar,
        seam,
        8,
    )
w = group("Scion")
arc(
    [
        grip + V((-0.193, 0.041, -0.061)),
        grip - 0.097 * X,
        grip,
        grip + V((0.163, -0.033, 0.067)),
        fruit,
        fruit + 0.091 * X + 0.044 * Z,
    ],
    lambda t: 0.011 - 0.006 * t,
    w,
    tawny,
    29,
)
for j in range(11):
    a = j * 2.713
    q = grip + V((0.126 + j * 0.021, -0.031, j * 0.007 + 0.061))
    r = V((0.091, 0.073 * cos(a), 0.091 * sin(a)))
    u = r.cross(X).normalized()

    def leaf(t, v):
        return (
            q + t * r + 0.029 * sin(pi * t) * (2 * v - 1) * u + Z * 0.021 * sin(pi * t)
        )

    skin(leaf, w, bud if j % 2 else tawny, 10, 5)
    tube(lambda t: leaf(t, 0.511), 0.0016, w, cream, 8, 4)
for j in range(2):
    p = grip + V((0.203 + 0.066 * j, -0.054, 0.113 + 0.031 * j))
    arc([grip + 0.131 * X, grip + 0.164 * X + 0.081 * Z, p], 0.0036, w, tawny)
    bead(p, 0.011, w, amber)
    for i in range(5):
        a = tau * i / 5
        d = X * sin(a) + Z * cos(a)
        oval(p + d * 0.021, d * 0.017, d.cross(Y) * 0.011, Y * 0.006, petal, w, 11, 7)
w = group("Pear")


def scion(t, v):
    r = mesh.smooth(
        [0.004, 0.009, 0.016, 0.023, 0.041, 0.053, 0.051, 0.039, 0.001], t * 8
    )
    return fruit + V(
        (0.046 * t + r * cos(tau * v), -0.019 * t + r * sin(tau * v), -0.179 * t)
    )


skin(scion, w, pear, 26, 19)
arc([fruit, fruit - 0.026 * Z, fruit - 0.061 * Z + 0.021 * X], 0.005, w, tawny)
bead(scion(0.996, 0), 0.007, w, under)

mesh.finish("Orchard witness")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    mark = cue(3, 21, 25, 43)
    wind = cue(16, 30, 36, 46)
    leap = cue(27, 39, 42, 49)
    cast = cue(33, 50, 50.01, 74)
    skid = cue(51, 61, 68, 91)
    hit = beat("Hit", 0.019, 0.226, 0.318, 0.764)
    return_ = beat("Hit", 0.316, 0.581, 0.634, 0.984)
    proud = beat("Victory", 0.041, 0.339, 0.624, 0.946)
    scent = beat("Victory", 0.361, 0.581, 0.673, 1)
    hush = beat("Yield", 0.071, 0.891)
    dim = beat("Yield", 0.341, 0.961)
    breath = sin(p)
    shift = V(
        (
            0.017 * breath
            + 0.029 * step * sin(p)
            + 0.073 * mark
            - 0.047 * cast
            - 0.093 * hit,
            0.012 * cos(p) + 0.137 * mark - 0.319 * cast + 0.08 * hit - 0.055 * proud,
            -0.031
            + 0.014 * sin(p)
            + 0.039 * step * cos(2 * p)
            - 0.078 * mark
            + 0.041 * leap
            - 0.039 * cast
            - 0.071 * skid
            - 0.074 * hit
            + 0.043 * proud
            - 0.113 * hush,
        )
    )
    body = Q(
        Z,
        0.019 * breath
        + 0.089 * step * sin(p)
        + 0.289 * mark
        - 0.067 * cast
        - 0.218 * hit
        + 0.154 * proud
        - 0.217 * scent,
    ) @ Q(
        X,
        0.017 * cos(p)
        + 0.062 * step * cos(p)
        + 0.074 * mark
        - 0.212 * leap
        + 0.097 * cast
        + 0.07 * skid
        - 0.191 * hit
        - 0.114 * proud
        + 0.046 * hush,
    )
    key("Root", body, shift)
    key(
        "Neck",
        Q(
            X,
            -0.041
            + 0.036 * breath
            + 0.067 * step
            - 0.057 * mark
            + 0.177 * wind
            - 0.094 * cast
            - 0.118 * hit
            - 0.33 * proud
            + 0.104 * scent
            - 0.081 * hush,
        )
        @ Q(
            Z,
            0.031 * cos(p) - 0.231 * wind + 0.041 * cast + 0.184 * hit - 0.276 * scent,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.12 * sin(p)
            - 0.056 * step
            + -0.671 * wind
            + 0.079 * cast
            - 0.09 * hit
            + 0.401 * proud
            - 0.483 * scent
            + 0.174 * hush,
        )
        @ Q(
            X,
            -0.03
            + 0.071 * cos(p)
            - 0.103 * wind
            + 0.144 * cast
            + 0.131 * hit
            - 0.181 * proud
            + 0.108 * dim,
        )
        @ Q(Y, 0.037 * breath + 0.171 * mark + 0.123 * hit - 0.136 * scent),
    )
    key(
        "Jaw",
        Q(
            X,
            0.014
            + 0.029 * step
            + 0.039 * leap
            + 0.041 * cast
            + 0.048 * hit
            + 0.069 * proud
            + 0.021 * dim,
        ),
    )
    key(
        "Scion",
        Q(
            X,
            0.077 * sin(p)
            + 0.091 * step
            + 0.114 * mark
            - 0.096 * cast
            + 0.141 * hit
            - 0.153 * proud
            + 0.173 * dim,
        )
        @ Q(
            Y,
            0.093 * breath + 0.114 * wind - 0.141 * cast + 0.136 * hit - 0.151 * scent,
        ),
    )
    key(
        "Pear",
        Q(
            X,
            0.119 * sin(2 * p)
            + 0.213 * step
            - 0.214 * mark
            + 0.291 * cast
            - 0.281 * hit
            + 0.191 * proud
            - 0.089 * hush,
        ),
    )
    key(
        "Scar",
        Q(
            X,
            0.071 * sin(p)
            + 0.119 * step
            + 0.191 * wind
            - 0.081 * cast
            + 0.139 * hit
            - 0.141 * proud
            + 0.174 * hush,
        ),
    )
    b = rig.pose.bones["Scar"]
    size = (
        1
        + 0.031 * breath
        + 0.287 * mark
        - 0.063 * cast
        + 0.091 * hit
        + 0.116 * proud
        - 0.113 * hush
    )
    b.scale = (1, size, 1)
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    key(
        "Tail",
        Q(
            Z,
            0.109 * breath
            + 0.287 * step * sin(p)
            + 0.651 * mark
            - 0.529 * cast
            + 0.271 * hit
            - 0.421 * proud
            + 0.183 * dim,
        )
        @ Q(
            X,
            0.079 * cos(p)
            + 0.131 * step
            + 0.173 * wind
            + 0.143 * cast
            + 0.311 * hit
            + 0.239 * proud
            + 0.117 * dim,
        ),
    )
    key(
        "Brush",
        Q(
            Z,
            0.211 * cos(p)
            + 0.291 * step * cos(p)
            + 0.411 * wind
            - 0.389 * cast
            + 0.241 * hit
            - 0.311 * scent
            + 0.117 * hush,
        )
        @ Q(
            X,
            0.069 * breath
            + 0.113 * step
            + 0.143 * wind
            + 0.171 * cast
            + 0.146 * hit
            + 0.317 * proud
            + 0.312 * hush,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.041 * sin(p + s)
                    + 0.093 * step
                    + 0.191 * mark
                    + 0.137 * cast
                    + 0.143 * hit
                    - 0.091 * proud
                    + 0.316 * hush
                ),
            )
            @ Q(
                X,
                0.037 * cos(p)
                - 0.091 * wind
                + 0.131 * cast
                + 0.231 * hit
                - 0.171 * scent,
            ),
        )
    for i, (n, (a, k, m, h)) in enumerate(legs.items()):
        fore = n.startswith("Fore")
        phase = (t + [0.086, 0.451, 0.586, 0.951][i]) % 1
        swing = max(0, (phase - 0.507) / 0.493)
        stride = 1 - 2 * phase / 0.507 if phase < 0.507 else -1 + 2 * ease(swing)
        lift = step * sin(pi * swing) ** 2
        dest = h + step * F * 0.179 * stride + Z * 0.124 * lift
        if fore:
            lead = i == 0
            dest += Z * (
                (0.217 if lead else 0.293) * leap
                + (0.291 if lead else 0.118) * cast
                + (0.091 if lead else 0.113) * proud
                + 0.099 * mark
                + 0.061 * hit
            )
            dest += (
                V((0.132 if lead else -0.09, -0.538 if lead else -0.517, 0)) * cast
                + F * (0.182 * leap + 0.074 * proud)
                - F * 0.289 * mark
            )
        wrist = Q(
            X,
            0.232 * lift + (0.351 * leap - 0.313 * cast + 0.151 * proud if fore else 0),
        )
        hock = Q(
            X,
            0.217 * lift
            + 0.124 * mark
            - 0.318 * cast
            + 0.132 * hit
            + 0.083 * proud
            + 0.341 * hush,
        )
        joint = dest - hock @ (h - m)
        start = origin + shift + body @ (a - origin)
        upper, lower, slide = solve(a, k, m, start, joint, Y if fore else F)
        key(n + ".Thigh", body.inverted() @ upper, body.inverted() @ slide)
        key(n + ".Shin", upper.inverted() @ lower)
        if not fore:
            key(n + ".Hock", lower.inverted() @ hock)
        key(n + ".Foot", (lower if fore else hock).inverted() @ wrist)


bake(rig, tuple(counts.values()), pose)
