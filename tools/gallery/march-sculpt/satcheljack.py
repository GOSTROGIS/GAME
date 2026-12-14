"""Satchel Jack • Furlough Hares. Blender 4.3 -- model.glb."""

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
    "Satchel Jack", bpy.data.armatures.new("The last dispatch")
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
rng = random.Random(8472)
rand = rng.uniform
origin = V((0, 0, 0.772))
nape = V((0, -0.321, 0.83))
poll = V((0, -0.476, 1.136))
bones["Root"].head = origin
bones["Root"].tail = origin + 0.411 * F
joint("Neck", nape, poll, "Root")
joint("Head", poll, poll + 0.201 * F, "Neck")
joint("Jaw", poll - 0.02 * Z, poll + 0.139 * F - 0.076 * Z, "Head")
joint("Tail", origin + 0.378 * Y, origin + 0.583 * Y + 0.056 * Z, "Root")
dispatch = poll + 0.401 * Z + 0.079 * Y
joint("Cord", dispatch, dispatch - 0.182 * Z, "Head")
legs = {}
for s in sides:
    a = V((s * 0.117, -0.243, 0.763))
    k = V((s * 0.163, -0.12, 0.519))
    h = V((s * 0.181, -0.377 + s * 0.098, 0.067))
    legs[f"Fore.{s}"] = a, k, h, h
    a = V((s * 0.107, 0.274, 0.806))
    k = V((s * 0.151, 0.103, 0.551))
    m = V((s * 0.163, 0.554, 0.361))
    h = V((s * 0.184, 0.487 - s * 0.143, 0.067))
    legs[f"Hind.{s}"] = a, k, m, h
    p = V((s * 0.168, 0.113, 0.863))
    joint(f"Satchel.{s}", p, p - 0.182 * Z, "Root")
for n, (a, k, m, h) in legs.items():
    joint(n + ".Thigh", a, k, "Root")
    joint(n + ".Shin", k, m, n + ".Thigh")
    if n.startswith("Hind"):
        joint(n + ".Hock", m, h, n + ".Shin")
    joint(
        n + ".Foot",
        h,
        h + 0.131 * F,
        n + (".Hock" if n.startswith("Hind") else ".Shin"),
    )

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


# Coarse, agouti-banded guard hairs on warm underfur. Strand direction follows
# each body panel's UVs, with broken tips and a pale ventral countershade.
warp = x + np.sin(x * 0.039 + y * 0.073) * 1.45 + np.sin(y * 0.161) * 0.71
coarse = (
    np.sin(warp * 0.094 + y * 0.011) * 0.036 + np.sin(0.027 * x + y * 0.041) * 0.043
)
fleck = noise.normal(size=(57, 512))
shade = (
    fleck[(y // 9) % 57, warp.astype(int) % 512] * 0.087
    + coarse
    + noise.normal(size=x.shape) * 0.029
)
light = np.array((0.371, 0.28, 0.194)) + shade[:, :, None]
under = np.array((0.642, 0.527, 0.423)) + shade[:, :, None] * 0.722
value = np.minimum(1, np.maximum(0, (np.cos(x * tau / 512) + 0.023 + coarse) * 1.31))[
    :, :, None
]
fur = mesh.front = pigment("Furlough fur", light * (1 - value) + under * value)
velvet = weave("Ear lining", (0.463, 0.271, 0.206))
cream = weave("Down", (0.717, 0.644, 0.527))
paper = weave("Dispatch paper", (0.662, 0.531, 0.388))
hide = weave("Postal hide", (0.258, 0.157, 0.108))
wool = weave("Binding wool", (0.462, 0.386, 0.302))
tar = finish("Waxed leather", (0.039, 0.019, 0.011), 0.123, 0.627)
wire = finish("Brass rivet", (0.319, 0.177, 0.068), 0.621, 0.391)
cord = finish("Red cord", (0.21, 0.029, 0.017), 0.169, 0.661)
under = finish("Hearth dust", (0.072, 0.041, 0.021))
tawny = finish("Honey guard hair", (0.223, 0.121, 0.058))
soot = finish("Burnt hair", (0.041, 0.022, 0.013))
toe = finish("Claw", (0.153, 0.099, 0.061), 0.206, 0.477)
nose = finish("Soft muzzle", (0.072, 0.038, 0.022), 0.017, 0.41)
amber = finish("Amber iris", (0.318, 0.117, 0.043), 0.188, 0.241)
pupil = finish("Pupil", (0.009, 0.004, 0.002), 0.277, 0.117)
glint = finish("Wet glint", (0.818, 0.802, 0.736), 0.304, 0.209, 0.216)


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
    r = (b - d * b.dot(d)).normalized() * size * 0.112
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


def beadline(fn, w, n=11, m=wire, r=0.004):
    for j in range(n):
        bead(fn((j + 0.5) / n), r, w, m)


def cordage(fn, w, m=tar, r=0.006):
    tube(fn, r, w, m, 34, 6)


def torso(t, v):
    x = mesh.smooth([0.051, 0.143, 0.177, 0.136, 0.142, 0.192, 0.164, 0.041], t * 7)
    z = mesh.smooth([0.084, 0.163, 0.182, 0.151, 0.168, 0.215, 0.173, 0.051], t * 7)
    y = -0.438 + 0.907 * t
    a = v * tau
    return V(
        (
            -x * sin(a),
            y,
            0.768 - 0.033 * sin(t * tau) + 0.016 * cos(t * 17) - z * cos(a),
        )
    )


root = group("Root")
skin(torso, root, fur, 51, 49)
scatter(torso, root, 2146, Y, 0.044)
neck = group("Neck")


def throat(t, v):
    r = 0.151 - 0.068 * t + 0.016 * cos(t * tau)
    d = 0.167 - 0.063 * t
    a = v * tau
    return path([nape, nape.lerp(poll, 0.487) - Y * 0.032, poll - 0.039 * Z], t) + V(
        (r * sin(a), -d * cos(a), -0.036 * cos(a))
    )


skin(throat, neck, fur, 34, 46)
scatter(throat, neck, 1293, -Z, 0.028, (soot, tawny, under, tawny, under, cream))
c = origin + Y * 0.471
tail = pelt(c, 0.098 * X, 0.134 * Y + 0.057 * Z, 0.091 * Z, group("Tail"), cream)
scatter(tail, group("Tail"), 417, Y * 0.67 + Z * 0.41, 0.057, (cream, cream, tawny))
for n, (a, k, m, h) in legs.items():
    fore = n.startswith("Fore")
    w = group(n + ".Thigh")
    q = a.lerp(k, 0.344)
    haunch = pelt(
        q,
        X * (0.093 if fore else 0.119),
        Y * (0.129 if fore else 0.19),
        Z * (0.171 if fore else 0.198),
        w,
    )
    scatter(haunch, w, 337, Y * 0.78 - Z * 0.32, 0.032)

    def weighted(t):
        return mix(n + ".Thigh", n + ".Shin", ease((t - 0.407) / 0.18))

    pts = [a, a.lerp(k, 0.461), k, k.lerp(m, 0.286), m]

    def leg(t, v):
        a = v * tau
        r = mesh.smooth(
            (
                [0.089, 0.081, 0.054, 0.049, 0.032]
                if fore
                else [0.121, 0.116, 0.081, 0.064, 0.042]
            ),
            t * 4,
        )
        u = path(pts, t)
        d = (path(pts, t + 0.001) - path(pts, t - 0.001)).normalized()
        return u + r * (X * sin(a) + X.cross(d) * cos(a))

    skin(leg, weighted, fur, 36, 21)
    scatter(leg, weighted, 243, -Z, 0.022)
    if not fore:
        tube(
            lambda t: m.lerp(h, t),
            lambda t: 0.039 - 0.011 * t,
            group(n + ".Hock"),
            fur,
            19,
            13,
        )
        # Distinct, bound strips either side of the hock. Leave the joint free.
        for start, end, w, r in [
            (k.lerp(m, 0.416), m, group(n + ".Shin"), 0.077),
            (m, m.lerp(h, 0.671), group(n + ".Hock"), 0.054),
        ]:
            axis = (end - start).normalized()
            B = X.cross(axis).normalized()
            for j in range(5):

                def wrap(t, v):
                    a = v * tau
                    u = 0.182 * j + 0.244 * t + 0.018 * sin(7 * a + j)
                    return start.lerp(end, u) + (
                        r - 0.016 * u + 0.003 * sin(t * 7) + 0.002 * cos(v * 28)
                    ) * (X * sin(a) + B * cos(a))

                skin(wrap, w, cord if j == 2 else wool, 9, 24)
                cordage(lambda v: wrap(0.913, v), w, under, 0.0023)
                for i in range(12):
                    v = i / 12
                    strand(wrap, w, 0.821, v, 0.016, -Z, under)
    foot = group(n + ".Foot")
    pelt(h + F * 0.041 - 0.025 * Z, 0.049 * X, 0.096 * Y, 0.04111 * Z, foot)
    for j in range(4):
        q = h + F * (0.109 - 0.006 * abs(j - 1.5)) + X * (j - 1.5) * 0.024 - Z * 0.045
        oval(q, 0.015 * X, 0.036 * Y, 0.02112 * Z, fur, foot, 12, 9)
        arc(
            [q + 0.012 * F, q + 0.033 * F + 0.009 * Z, q + 0.054 * F - 0.016 * Z],
            lambda t: 0.008 * (1 - 0.95 * t),
            foot,
            toe,
            9,
            6,
        )
# Close the neck through to the bib, even when the hare listens over its shoulder.
bib = pelt(nape + F * 0.027 - Z * 0.012, X * 0.155, Y * 0.163, Z * 0.18, neck, fur)
scatter(bib, neck, 344, -Z, 0.033, (tawny, under, cream))
for n, (a, k, m, h) in legs.items():
    if n.startswith("Hind"):
        oval(m, X * 0.062, Y * 0.069, Z * 0.057, wool, group(n + ".Hock"), 16, 11)
    oval(
        h + 0.009 * Z, 0.035 * X, 0.041 * Y, 0.043 * Z, fur, group(n + ".Foot"), 19, 11
    )

face = group("Head")
jaw = group("Jaw")


# Taper from a split muzzle up to the brow and down behind the ears.
def skull(t, v):
    a = tau * v
    r = mesh.smooth([0.018, 0.053, 0.073, 0.096, 0.103, 0.091, 0.066, 0.01], t * 7)
    d = mesh.smooth([0.011, 0.053, 0.069, 0.093, 0.112, 0.097, 0.084, 0.008], t * 7)
    z = mesh.smooth(
        [-0.059, -0.052, -0.015, 0.004, 0.003, -0.003, -0.016, -0.021], t * 7
    )
    return poll + V((-r * sin(a), -0.217 + 0.307 * t, z - d * cos(a)))


skin(skull, face, fur, 41, 53)
scatter(skull, face, 791, Y, 0.014)
for s in sides:
    q = poll + V((s * 0.074, -0.093, 0.018))
    oval(
        q - 0.009 * s * X + 0.019 * Y,
        0.034 * X,
        0.043 * Y,
        0.041 * Z,
        fur,
        face,
        21,
        19,
    )
    d = (s * 0.666 * X - 0.746 * Y).normalized()
    u = V((0.746, 0.666 * s, 0))
    # The brow and lower lid meet just outside the cornea.
    oval(q, u * 0.039, d * 0.025, Z * 0.035, under, face, 23, 15)
    oval(q + d * 0.011, u * 0.031, d * 0.019, Z * 0.027, pupil, face, 23, 16)
    oval(q + d * 0.022, u * 0.023, d * 0.011, Z * 0.023, amber, face, 21, 17)
    oval(q + d * 0.027, u * 0.014, d * 0.007, Z * 0.016, pupil, face, 17, 13)
    bead(q + d * 0.034 + Z * 0.009 - 0.006 * u, 0.004, face, glint)
    bead(q + d * 0.034 + Z * 0.004 - 0.012 * u, 0.002, face, glint)
    for j in [-1, 1]:

        def lid(t):
            a = pi * t
            return (
                q
                + 0.032 * cos(a) * u
                + j * 0.024 * sin(a) * Z
                + d * (0.012 + 0.009 * sin(a))
                + 0.004 * s * cos(a) * Z
            )

        tube(lid, 0.004, face, soot, 19)
        tube(lambda t: lid(t) + 0.006 * j * Z, 0.0041, face, cream, 23)
        if j == 1:
            tube(lambda t: lid(t) + 0.012 * Z, 0.0069, face, tawny, 23)
    p = poll + V((s * 0.028, -0.184, -0.069))
    cheek = pelt(p, 0.036 * X, 0.042 * Y, 0.034 * Z, face, cream)
    scatter(cheek, face, 58, Y, 0.013, (cream,))
    for j in range(12):
        a = 0.48 + (j % 4) * 0.13
        q = p + V((s * 0.024 * sin(a), -0.039 * cos(a), 0.009 - 0.008 * (j // 4)))
        bead(q, 0.0017, face, tar)
        if j % 2:
            r = rand(0.088, 0.181)
            arc(
                [
                    q,
                    q + V((s * 0.052, -0.021, 0.024 - 0.003 * j)),
                    q + V((s * r, -0.043, 0.082 - 0.014 * j)),
                ],
                lambda t: 0.0011 * (1 - t * 0.922),
                face,
                cream,
                19,
                5,
            )
    p = poll + V((s * 0.009, -0.221, -0.043))
    oval(p, 0.014 * X, 0.009 * Y, 0.011 * Z, nose, face, 16, 9)
    arc(
        [
            p + s * X * 0.008,
            p + F * 0.009 - s * X * 0.003,
            p + 0.012 * F - s * X * 0.008 - Z * 0.011,
        ],
        0.0023,
        face,
        pupil,
    )
    p = poll + V((0, -0.216, -0.088))
    arc(
        [p, p + s * 0.019 * X + 0.003 * Y, p + s * 0.042 * X + 0.017 * Y - 0.002 * Z],
        0.0027,
        face,
        tar,
    )
arc(
    [
        poll - 0.218 * Y - 0.044 * Z,
        poll - 0.227 * Y - 0.067 * Z,
        poll - 0.216 * Y - 0.088 * Z,
    ],
    0.003,
    face,
    nose,
)
oval(poll - 0.155 * Y - 0.086 * Z, 0.042 * X, 0.063 * Y, 0.021 * Z, cream, jaw, 19, 13)
# Open concave pinnae curl over the edges of the scroll. Both apertures
# belong to the same rigid head as the tube, without a separate ear prop.
for s in sides:

    def ear(t, v):
        x = mesh.smooth([0.032, 0.077, 0.141, 0.212, 0.244, 0.223, 0.179], t * 6)
        width = mesh.smooth([0.019, 0.032, 0.052, 0.069, 0.061, 0.033, 0.002], t * 6)
        a = (v - 0.5) * 3.93
        return poll + V(
            (
                s * (x + 0.86 * width * sin(a) + 0.029 * t * t),
                0.016
                + 0.091 * t
                + 0.447 * width * sin(a)
                + 0.813 * width * (cos(a) - 0.648),
                0.067 + 0.469 * t + 0.013 * cos(a),
            )
        )

    skin(ear, face, velvet, 45, 26, s < 0)
    skin(lambda t, v: ear(t, v) + 0.008 * Y + 0.009 * s * X, face, fur, 45, 25, s > 0)
    for v in (0, 1):
        tube(
            lambda t: ear(t, v) + 0.003 * Y,
            lambda t: 0.012 * (1 - 0.921 * t * t),
            face,
            fur,
            41,
            9,
        )
        for i in range(41):
            t = (i + 0.36) / 42
            q = ear(t, v)
            arc(
                [
                    q,
                    q + Z * 0.009 + 0.003 * s * X,
                    q + Y * 0.013 + Z * rand(0.014, 0.029),
                ],
                lambda t: 0.0017 * (1 - 0.941 * t),
                face,
                tawny if i % 3 else cream,
                7,
                4,
            )
    for j in range(11):
        v = 0.164 + j * 0.066
        tube(
            lambda t: ear(t * 0.77 + 0.119, v) - 0.001 * Y,
            0.0016,
            face,
            under if j % 3 else tawny,
            22,
            5,
        )


# Four layers of rolled vellum and a loop of red silk over a real knot.
def letter(t, v):
    a = tau * v
    r = 0.041 + 0.001 * sin(3 * a + t * 8) + 0.0008 * sin(17 * t)
    return dispatch + V(((t - 0.5) * 0.603, -cos(a) * r, sin(a) * r))


skin(letter, face, paper, 39, 33)
for u in [0, 0.06, 0.919, 1]:
    cordage(lambda v: letter(u, v), face, wire if u in [0, 1] else tar, 0.002)
for s in sides:
    c = dispatch + s * 0.301 * X
    oval(c, 0.002 * X, 0.042 * Y, 0.041 * Z, tar, face, 23, 14)
    tube(
        lambda t: c
        + s * 0.003 * X
        + (0.038 - 0.032 * t) * V((0, cos(t * tau * 3.41), sin(t * tau * 3.41))),
        0.0025,
        face,
        paper,
        81,
        6,
    )
for j in [-1, 0, 1]:
    tube(
        lambda t: letter(0.498 + 0.019 * j + 0.017 * sin(t * tau + j), t)
        + 0.002 * V((0, -cos(t * tau), sin(t * tau))),
        0.004,
        face,
        cord,
        34,
        7,
    )
tie = group("Cord")
bead(dispatch - 0.047 * Z, 0.014, tie, cord)
for s in sides:

    def ribbon(t, v):
        return dispatch + V(
            (
                0.009 * sin(9 * t) + s * (0.019 + 0.016 * t) + 0.014 * (2 * v - 1),
                -0.013 * sin(t * 13 + v * 0.4),
                -0.039 - (0.193 + 0.023 * s) * t + 0.021 * t**9 * sin(pi * v),
            )
        )

    skin(ribbon, tie, cord, 19, 7)

# Paired panniers are lashed to the ends of the crossing chest band.
for s in sides:

    def strap(t, v):
        return (
            torso(
                0.057 + 0.561 * t,
                s * (-0.228 + 0.071 * sin(t * pi) + 0.019 * (v - 0.5)),
            )
            + X * s * 0.014
        )

    skin(strap, root, hide, 37, 8)
    for v in (0, 1):
        cordage(lambda t: strap(t, v), root, tar, 0.002)
    beadline(lambda v: strap(v, 0.53), root, 14, wire, 0.003)

    def girth(t, v):
        return (
            torso(0.302 + 0.062 * v, s * (-0.151 - 0.349 * t))
            + s * 0.014 * X * (1 - t)
            + Z * 0.012
        )

    skin(girth, root, hide, 23, 7)
    for v in (0, 1):
        cordage(lambda t: girth(t, v), root, tar, 0.003)
    arc(
        [strap(0.026, 0.5), V((s * 0.091, -0.431, 0.714)), V((0, -0.461, 0.721))],
        0.014,
        root,
        hide,
        19,
    )
    ring(V((0, -0.46, 0.721)), X * 0.038, Z * 0.034, 0.006, root, wire)
    w = group(f"Satchel.{s}")
    c = V((s * 0.201, 0.131, 0.773))

    def pouch(t, v):
        a = tau * v
        edge = lambda d: (1 if d >= 0 else -1) * abs(d) ** 0.43
        return c + V(
            (s * 0.062 * edge(cos(a)), 0.129 * edge(sin(a)), 0.102 * edge(2 * t - 1))
        )

    skin(pouch, w, hide, 31, 32, s < 0)
    for d in (-1, 1):
        oval(c + Z * 0.099 * d, 0.061 * X, 0.131 * Y, 0.012 * Z, hide, w, 23, 9)
        cordage(lambda v: pouch(0.021 if d < 0 else 0.979, v), w, tar, 0.0041)

    def flap(t, v):
        a = t * pi
        return c + V(
            (
                s * (0.076 + 0.026 * sin(a) - 0.079 * t**3),
                0.121 * (2 * v - 1),
                0.017 - 0.082 * cos(a) + 0.043 * (2 * v - 1) ** 2 * (1 - t) ** 3,
            )
        )

    skin(flap, w, hide, 23, 27, s < 0)
    for v in (0.011, 0.989):
        cordage(lambda t: flap(t, v), w, tar, 0.004)
    cordage(lambda v: flap(0.033, v), w, tar, 0.005)
    beadline(lambda v: flap(0.067, v), w, 27, wire, 0.0027)
    # Retaining strap and tongue sit proud of the flap.
    q = c + 0.084 * s * X - 0.018 * Z
    arc([q + 0.089 * Z, q, q - 0.081 * Z - 0.008 * s * X], 0.017, w, tar, 12)
    ring(q + 0.017 * s * X, Y * 0.027, Z * 0.024, 0.004, w, wire)
    arc([q + 0.021 * s * X - 0.027 * Z, q + 0.021 * s * X + 0.009 * Z], 0.003, w, wire)
    for j in range(4):
        bead(q + s * 0.017 * X + Z * (0.026 + j * 0.016), 0.0032, w, wire)
for t in (0.607, 0.626):
    tube(lambda v: torso(t, 0.241 + 0.518 * v) + Z * 0.016, 0.014, root, hide, 29)
ring(torso(0.616, 0.421) + 0.019 * Z, 0.034 * X, 0.026 * Y, 0.004, root, wire)

mesh.finish("A last delivery")

counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(1, 19, 24, 41)
    sight = cue(12, 25, 33, 49)
    rise = cue(26, 37, 40, 49)
    bound = cue(39, 50, 50.01, 69)
    recover = cue(51, 62, 69, 92)
    hit = beat("Hit", 0.014, 0.211, 0.29, 0.724)
    right = beat("Hit", 0.248, 0.482, 0.58, 1)
    rear = beat("Victory", 0.038, 0.331, 0.674, 0.901)
    listen = beat("Victory", 0.292, 0.516, 0.632, 1)
    lower = beat("Yield", 0.03, 0.75)
    rest = beat("Yield", 0.336, 0.913)
    breath = sin(p)
    shift = V(
        (
            0.009 * breath + 0.019 * step * cos(p) - 0.033 * gather + 0.061 * hit,
            0.011 * cos(p)
            + 0.074 * gather
            + 0.059 * rise
            - 0.249 * bound
            + 0.037 * hit
            + 0.118 * rear,
            -0.024
            + 0.011 * breath
            - 0.063 * step * cos(2 * p)
            - 0.114 * gather
            + 0.116 * rise
            - 0.037 * bound
            - 0.106 * recover
            - 0.121 * hit
            + 0.116 * rear
            - 0.201 * lower,
        )
    )
    body = Q(
        X,
        0.013 * breath
        + 0.076 * step * cos(p)
        + 0.098 * gather
        - 0.419 * rise
        + 0.066 * bound
        + 0.13 * recover
        - 0.211 * hit
        - 0.432 * rear
        + 0.19 * lower,
    ) @ Q(
        Z,
        0.018 * cos(p)
        + 0.061 * step * sin(p)
        + 0.138 * gather
        - 0.069 * bound
        + 0.187 * hit
        - 0.097 * right
        + 0.17 * listen,
    )
    key("Root", body, shift)
    # The leading ear swings its end of the scroll forward before the forefeet lift.
    key(
        "Neck",
        Q(
            X,
            0.026 * sin(p)
            + 0.076 * step * cos(2 * p)
            + 0.143 * gather
            - 0.167 * rise
            + 0.186 * bound
            - 0.249 * hit
            - 0.137 * rear
            + 0.313 * lower,
        )
        @ Q(
            Z,
            0.034 * breath
            - 0.367 * sight
            + 0.129 * bound
            + 0.173 * hit
            - 0.194 * listen,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.037 * sin(2 * p)
            - 0.064 * step
            - 0.742 * sight
            + 0.186 * rise
            - 0.244 * bound
            - 0.303 * hit
            + 0.497 * rear
            - 0.867 * listen
            + 0.089 * rest,
        )
        @ Q(
            X,
            -0.031 * breath
            - 0.193 * gather
            + 0.196 * rise
            + 0.046 * bound
            - 0.091 * recover
            + 0.189 * hit
            + 0.329 * rear
            - 0.157 * listen
            + 0.216 * rest,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.051
            + 0.031 * cos(p * 2)
            + 0.126 * step
            + 0.184 * bound
            + 0.121 * hit
            + 0.132 * rear
            - 0.019 * lower,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.056 * sin(2 * p)
            + 0.149 * step * sin(p)
            + 0.121 * gather
            - 0.227 * rise
            + 0.347 * bound
            + 0.216 * hit
            + 0.153 * rear
            - 0.163 * lower,
        )
        @ Q(Z, 0.067 * cos(p) - 0.134 * gather + 0.219 * hit + 0.197 * listen),
    )
    key(
        "Cord",
        Q(
            X,
            0.121 * sin(p)
            + 0.361 * step
            + 0.384 * sight
            + 0.292 * rise
            + 0.531 * bound
            - 0.117 * recover
            + 0.418 * hit
            - 0.234 * rear
            - 0.337 * rest,
        )
        @ Q(
            Y,
            0.151 * sin(2 * p)
            - 0.317 * sight
            + 0.298 * bound
            + 0.284 * hit
            - 0.331 * listen,
        ),
    )
    for s in sides:
        key(
            f"Satchel.{s}",
            Q(
                Y,
                -s
                * (
                    0.069
                    + 0.021 * cos(p + s)
                    + 0.097 * step
                    + 0.128 * rise
                    + 0.232 * bound
                    + 0.159 * hit
                    + 0.137 * rear
                    + 0.094 * lower
                ),
            )
            @ Q(
                X,
                0.033 * sin(p + s)
                + 0.129 * step * cos(p)
                + 0.071 * gather
                - 0.209 * bound
                + 0.147 * hit
                - 0.213 * rear,
            ),
        )
    for i, (n, (a, k, m, h)) in enumerate(legs.items()):
        fore = n.startswith("Fore")
        phase = (t + [0.063, 0.481, 0.271, 0.741][i]) % 1
        swing = max(0, (phase - 0.472) / 0.528)
        stride = 1 - 2 * phase / 0.472 if phase < 0.472 else -1 + 2 * ease(swing)
        lift = step * sin(pi * swing) ** 2
        dest = h + step * F * 0.174 * stride + Z * 0.137 * lift
        if fore:
            lead = i == 0
            dest += Z * (
                (0.371 if lead else 0.252) * rise
                + (0.409 if lead else 0.248) * bound
                + (0.31 if lead else 0.471) * rear
                + 0.047 * hit
            )
            dest += V(
                (0.133 if lead else -0.123, -0.637 if lead else -0.497, 0)
            ) * bound + F * (0.139 * rise + 0.114 * rear)
        wrist = Q(
            X,
            0.344 * lift + (0.391 * rise - 0.424 * bound + 0.231 * rear if fore else 0),
        )
        hock = Q(
            X,
            0.413 * lift
            + 0.321 * gather
            - 0.32 * bound
            + 0.161 * hit
            + 0.061 * rear
            + 0.423 * lower,
        )
        joint = dest - hock @ (h - m)
        start = origin + shift + body @ (a - origin)
        upper, lower_q, slide = solve(a, k, m, start, joint, Y if fore else F)
        key(n + ".Thigh", body.inverted() @ upper, body.inverted() @ slide)
        key(n + ".Shin", upper.inverted() @ lower_q)
        if not fore:
            key(n + ".Hock", lower_q.inverted() @ hock)
        key(n + ".Foot", (lower_q if fore else hock).inverted() @ wrist)


bake(rig, tuple(counts.values()), pose)
