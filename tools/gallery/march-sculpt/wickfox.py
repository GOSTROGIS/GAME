"""Wick Fox • The last cart. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Wick Fox", bpy.data.armatures.new("Linn Spoke"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(1125)
rand = rng.uniform
origin = V((0, 0, 0.747))
nape = V((0, -0.362, 0.727))
poll = V((0, -0.609, 0.672))
bones["Root"].head = origin
bones["Root"].tail = origin + 0.271 * F
joint("Neck", nape, poll, "Root")
joint("Head", poll, poll + 0.251 * F - 0.099 * Z, "Neck")
joint("Jaw", poll - 0.071 * Z, poll + 0.211 * F - 0.141 * Z, "Head")
muzzle = poll + 0.268 * F - 0.112 * Z
joint("Wick", muzzle, muzzle - 0.176 * Z, "Jaw")
joint(
    "Lantern",
    muzzle - 0.159 * Z - 0.113 * X,
    muzzle - 0.159 * Z - 0.113 * X + 0.112 * Z,
    "Wick",
)
legs = {}
for s in sides:
    a = V((s * 0.122, -0.294, 0.692))
    k = V((s * 0.154, -0.184, 0.447))
    h = V((s * 0.196, -0.413 + s * 0.179, 0.058))
    legs[f"Fore.{s}"] = a, k, h, h
    a = V((s * 0.117, 0.314, 0.847))
    k = V((s * 0.154, 0.129, 0.501))
    m = V((s * 0.167, 0.548, 0.291))
    h = V((s * 0.192, 0.539 - s * 0.139, 0.058))
    legs[f"Hind.{s}"] = a, k, m, h
    p = poll + V((0.081 * s, 0.027, 0.089))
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
brushes = {}
for j in (0, 1, -1):
    c = V((j * 0.061, 0.409, 0.839))
    if j == 0:
        pts = [
            c,
            V((-0.062, 0.644, 0.913)),
            V((0.079, 0.812, 1.153)),
            V((0.047, 0.779, 1.309)),
            V((0, 0.699, 1.449)),
        ]
    elif j < 0:
        pts = [
            c,
            V((-0.272, 0.549, 0.883)),
            V((-0.324, 0.646, 1.067)),
            V((-0.356, 0.427, 1.196)),
            V((-0.458, 0.318, 1.242)),
        ]
    else:
        pts = [
            c,
            V((0.204, 0.622, 0.731)),
            V((0.348, 0.779, 0.842)),
            V((0.402, 0.803, 1.043)),
            V((0.419, 0.727, 1.199)),
        ]
    brushes[j] = pts
    n = f"Tail.{j}" if j else "Tail"
    joint(n, c, pts[2], "Root")
    joint(f"Brush.{j}", pts[2], pts[-1], n)
    joint(f"Fire.{j}", pts[-1], pts[-1] + Z * 0.17, f"Brush.{j}")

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
    fleck[(y // 9) % 57, warp.astype(int) % 512] * 0.069
    + coarse
    + noise.normal(size=x.shape) * 0.029
)
light = np.array((0.618, 0.437, 0.318)) + shade[:, :, None]
under = np.array((0.794, 0.658, 0.486)) + shade[:, :, None] * 0.722
value = np.minimum(1, np.maximum(0, (np.cos(x * tau / 512) + 0.023 + coarse) * 1.31))[
    :, :, None
]
fur = mesh.front = pigment("Bedside down", light * (1 - value) + under * value)
velvet = weave("Ear lining", (0.341, 0.157, 0.114))
cream = weave("Down", (0.717, 0.644, 0.527))
tar = finish("Waxed leather", (0.039, 0.019, 0.011), 0.123, 0.627)
wire = finish("Thread gold", (0.489, 0.268, 0.103), 0.621, 0.391)
under = finish("Hearth dust", (0.072, 0.041, 0.021))
tawny = finish("Red sable", (0.336, 0.163, 0.079))
soot = finish("Burnt hair", (0.041, 0.022, 0.013))
toe = finish("Claw", (0.153, 0.099, 0.061), 0.206, 0.477)
nose = finish("Soft muzzle", (0.072, 0.038, 0.022), 0.017, 0.41)
amber = finish("Amber eye", (0.41, 0.173, 0.034), 0.188, 0.241)
pupil = finish("Pupil", (0.009, 0.004, 0.002), 0.277, 0.117)
glint = finish("Wet glint", (0.818, 0.802, 0.736), 0.304, 0.209, 0.216)
flame = finish("Stolen flame", (0.949, 0.164, 0.011), 0.132, 0.417, 1.41)
core = finish("Hot core", (1, 0.534, 0.119), 0.074, 0.293, 3.147)
amberlight = finish("Candle halo", (0.997, 0.229, 0.019), 0.089, 0.411, 0.981)
amberlight.use_nodes = True
amberlight.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.351
amberlight.blend_method = "BLEND"
wick = weave("Oil wick", (0.534, 0.377, 0.219))
pearl = finish("Pearls", (0.638, 0.553, 0.46), 0.493, 0.281)
lilac = finish("Damask", (0.561, 0.372, 0.264), 0.337, 0.327)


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
    y = -0.487 + 1.017 * t
    z = mesh.smooth([0.648, 0.677, 0.716, 0.787, 0.833, 0.864, 0.838], 6 * t)
    a = v * tau
    d = mesh.smooth([0.05, 0.181, 0.173, 0.124, 0.142, 0.147, 0.033], 6 * t)
    return V((-d * sin(a), y, z - 1.232 * d * cos(a)))


root = group("Root")
skin(torso, root, fur, 39, 41)
scatter(torso, root, 1701, Y, 0.069, (cream, fur, tawny, cream, fur))
neck = group("Neck")
ruff = pelt(
    nape + V((0, -0.065, -0.034)), 0.192 * X, 0.213 * Y + 0.053 * Z, 0.183 * Z, neck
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

mask = group("Head")
jaw = group("Jaw")


def skull(t, v):
    a = tau * v
    r = mesh.smooth(
        [0.018, 0.041, 0.053, 0.083, 0.129, 0.136, 0.113, 0.092, 0.036], t * 8
    )
    z = mesh.smooth(
        [-0.094, -0.078, -0.063, -0.041, -0.012, 0.001, 0.006, 0.022, 0.01], t * 8
    )
    return poll + V((-r * sin(a), -0.267 + 0.389 * t, z - r * 0.935 * cos(a)))


skin(skull, mask, fur, 47, 43)
scatter(skull, mask, 1104, Y, 0.027, (cream, fur, fur, tawny))
for s in sides:
    # A petal collar closes round the mask and runs to Linn Spoke's wheel clasp.
    for j in range(7):
        c = poll + V((s * 0.122, -0.033 + 0.027 * j, -0.023 + 0.011 * j))

        def patch(t, v):
            u = 2 * v - 1
            return c + V(
                (
                    s * (0.108 * t + 0.019 * sin(pi * v) * sin(pi * t)),
                    0.108 * t + 0.03 * u * sin(pi * t),
                    (0.051 + j * 0.012) * t - 0.03 * u * sin(pi * t),
                )
            )

        skin(patch, mask, pearl if j % 3 else lilac, 15, 9)
        cordage(lambda t: patch(t, 0.511), mask, wire, 0.0027)
        bead(patch(0.754, 0.5), 0.009, mask, pearl)
    c = poll + V((s * 0.071, -0.132, 0.012))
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
                + Z * (0.018 * cos(a) * s + sign * 0.019 * sin(a))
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
    q = poll + V((0.081 * s, 0.027, 0.089))
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = (v - 0.5) * 3.36
        u = mesh.smooth([0.043, 0.063, 0.052, 0.031, 0.018, 0.001], 5 * t)
        return q + V(
            (
                s * (u * sin(a) + 0.151 * t),
                0.043 * t + 0.744 * u * (cos(a) - 0.64),
                t * 0.244,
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
# A six-spoked cart wheel worked into the clasp indicates its keeper.
c = nape + V((0, 0.066, 0.179))
ring(c, 0.036 * X, 0.036 * Y, 0.006, neck, wire)
for i in range(6):
    d = X * cos(i * tau / 6) + Y * sin(i * tau / 6)
    arc([c, c + 0.037 * d], 0.0026, neck, wire, 5)
bead(c, 0.009, neck, pearl)
for s in sides:
    for i in range(2):

        def chain(t):
            return c + V(
                (
                    s * (0.167 + 0.014 * i) * sin(pi * t * 0.817),
                    -0.092 * t + 0.062 * i * t,
                    0.036 * sin(t * pi) - 0.238 * t,
                )
            )

        tube(chain, 0.004, neck, wire, 27, 6)
        beadline(chain, neck, 9, pearl, 0.007)


def light(p, w, r):
    # Hollow sheets form a turning shell around a solid, teardrop-shaped core.
    for i in range(3):

        def flamefront(t, v):
            u = tau * v + 0.91 * i
            q = r * (0.331 + 0.047 * i) * sin(pi * t**0.694) ** 0.86 * (1 - 0.731 * t)
            a = 0.113 * r * sin(t * 9 + i * 0.219) + 0.197 * r * t * t
            return p + V(
                (
                    a + q * sin(u),
                    0.091 * r * sin(t * 11) + q * cos(u),
                    r * t * (0.781 + 0.142 * i),
                )
            )

        skin(flamefront, w, [core, flame, amberlight][i], 19, 13)
    for i in range(5):
        q = p + V((0.171 * r * cos(i * 1.29), 0.158 * r * sin(i * 1.29), 0.066 * r))
        arc(
            [
                q,
                q + V((r * 0.147, 0, 0.314 * r)),
                q + V((-0.064 * r, r * 0.161, 0.634 * r)),
                q + V((0.306 * r, 0.083 * r, rand(0.847, 1.204) * r)),
            ],
            lambda t: 0.057 * r * (1 - 0.968 * t),
            w,
            flame,
            19,
        )
        bead(q + V((0.311 * r, 0.122 * r, r * rand(1.178, 1.349))), r * 0.023, w, core)


for j, pts in brushes.items():
    n = f"Tail.{j}" if j else "Tail"

    def weight(t):
        return mix(n, f"Brush.{j}", ease((t - 0.353) / 0.323))

    def brush(t, v):
        p = path(pts, t)
        d = (path(pts, t + 0.001) - path(pts, t - 0.001)).normalized()
        x = V((1, 0, 0.017)).cross(d)
        u = x.normalized()
        h = d.cross(u)
        r = mesh.smooth(
            [0.092, 0.124, 0.143, 0.109, 0.084, 0.026], t * 5
        ) + 0.006 * sin(v * tau * 7 + 23 * t)
        return p + r * (u * cos(v * tau) + h * sin(v * tau))

    skin(brush, weight, fur, 43, 31)
    scatter(brush, weight, 561, pts[-1] - pts[0], 0.047, (cream, tawny, fur))

    def twine(t):
        u = 0.051 + 0.911 * t
        p = brush(u, t * 1.931 + 0.413)
        return p + 0.006 * (p - path(pts, u)).normalized()

    tube(twine, 0.005, lambda t: weight(0.051 + 0.911 * t), wire, 73)
    w = group(f"Brush.{j}")
    for i in range(8):
        q = brush(0.971, i / 8)
        bead(q, 0.011, w, wire)
        if i % 3 == 0:
            bead(q - 0.019 * Z, 0.016, w, pearl)
    p = pts[-1]
    ring(p, 0.037 * X, 0.037 * Y, 0.006, w, wire)
    light(p, group(f"Fire.{j}"), 0.179)
w = group("Wick")
p = muzzle - 0.159 * Z - 0.113 * X
arc(
    [muzzle, muzzle + V((-0.051, -0.019, -0.027)), p + 0.037 * Z, p],
    0.007,
    w,
    wick,
    25,
    8,
)
for j in range(5):
    q = muzzle + V((-0.047 + 0.003 * j, -0.011, -0.01))
    arc(
        [q, q - 0.071 * Z, q + V((rand(-0.013, 0.018), 0.013, -rand(0.151, 0.241)))],
        lambda t: 0.0047 * (1 - 0.79 * t),
        w,
        wick,
        14,
        6,
    )
light(p, group("Lantern"), 0.074)

mesh.finish("The cart driver's thief")

counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    mark = cue(3, 21, 28, 41)
    wind = cue(16, 30, 36, 46)
    leap = cue(27, 39, 42, 49)
    cast = cue(38, 50, 50.01, 68)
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
            0.017 * breath + 0.029 * step * sin(p) + 0.041 * mark - 0.072 * hit,
            0.012 * cos(p) + 0.116 * mark - 0.354 * cast + 0.08 * hit - 0.055 * proud,
            -0.031
            + 0.014 * sin(p)
            + 0.039 * step * cos(2 * p)
            - 0.078 * mark
            + 0.146 * leap
            + 0.031 * cast
            - 0.071 * skid
            - 0.074 * hit
            + 0.043 * proud
            - 0.109 * hush,
        )
    )
    body = Q(
        Z,
        0.019 * breath
        + 0.089 * step * sin(p)
        + 0.126 * mark
        - 0.118 * cast
        - 0.218 * hit
        + 0.154 * proud
        - 0.217 * scent,
    ) @ Q(
        X,
        0.017 * cos(p)
        + 0.062 * step * cos(p)
        + 0.074 * mark
        - 0.212 * leap
        + 0.029 * cast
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
            + 0.218 * wind
            + 0.076 * cast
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
            + 0.217 * cast
            + 0.048 * hit
            + 0.069 * proud
            + 0.021 * dim,
        ),
    )
    key(
        "Wick",
        Q(
            X,
            0.11 * sin(2 * p)
            + 0.47 * step
            + 0.21 * mark
            + 0.72 * cast
            + 0.368 * hit
            + 0.192 * proud
            - 0.077 * dim,
        )
        @ Q(
            Y,
            0.129 * breath + 0.211 * mark - 0.271 * cast - 0.142 * hit + 0.182 * scent,
        ),
    )
    key(
        "Lantern",
        Q(
            Y,
            0.131 * sin(3 * p)
            - 0.162 * wind
            + 0.24 * cast
            - 0.176 * hit
            + 0.196 * proud,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.06 * sin(2 * p + s)
                    + 0.193 * step
                    + 0.311 * wind
                    + 0.283 * leap
                    + 0.371 * hit
                    + 0.184 * scent
                    + 0.259 * hush
                ),
            )
            @ Q(
                X,
                -0.113 * sin(p + s)
                - 0.31 * step
                - 0.448 * cast
                - 0.292 * hit
                + 0.171 * proud,
            ),
        )
    for j in (0, -1, 1):
        phase = p + 0.847 * j
        key(
            f"Tail.{j}" if j else "Tail",
            Q(
                Z,
                0.121 * sin(phase)
                + 0.127 * step * sin(phase)
                - j
                * (
                    0.204 * mark
                    + 0.198 * cast
                    + 0.211 * hit
                    + 0.162 * proud
                    + 0.141 * dim
                ),
            )
            @ Q(
                X,
                0.058 * cos(phase)
                - 0.086 * step
                + 0.167 * wind
                - 0.144 * leap
                + 0.119 * cast
                - 0.121 * hit
                + 0.113 * proud
                - 0.143 * hush,
            ),
        )
        key(
            f"Brush.{j}",
            Q(
                Y,
                0.129 * cos(phase)
                + 0.211 * step * sin(p)
                + 0.163 * j * mark
                + 0.143 * cast
                - 0.243 * hit
                + 0.117 * j * proud,
            )
            @ Q(
                X,
                0.106 * sin(phase)
                + 0.144 * step
                + 0.206 * cast
                - 0.169 * hit
                - 0.161 * proud
                + 0.177 * dim,
            ),
        )
        key(
            f"Fire.{j}",
            Q(
                X,
                0.13 * sin(phase * 2)
                - 0.371 * wind
                - 0.389 * cast
                + 0.132 * hit
                + 0.139 * proud,
            )
            @ Q(
                Y,
                0.116 * cos(phase * 3) + 0.117 * step + 0.173 * j * cast + 0.142 * hit,
            ),
        )
        b = rig.pose.bones[f"Fire.{j}"]
        size = (
            1
            + 0.136 * sin(phase * 3)
            + 0.24 * wind
            + 0.521 * cast
            - 0.24 * hit
            + 0.43 * proud
            - 0.531 * dim
        )
        b.scale = (size, size, size)
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for i, (n, (a, k, m, h)) in enumerate(legs.items()):
        fore = n.startswith("Fore")
        phase = (t + [0.086, 0.451, 0.586, 0.951][i]) % 1
        swing = max(0, (phase - 0.507) / 0.493)
        stride = 1 - 2 * phase / 0.507 if phase < 0.507 else -1 + 2 * ease(swing)
        lift = step * sin(pi * swing) ** 2
        dest = h + step * F * 0.207 * stride + Z * 0.124 * lift
        if fore:
            lead = i == 0
            dest += Z * (
                (0.286 if lead else 0.378) * leap
                + (0.291 if lead else 0.118) * cast
                + (0.063 if lead else 0.132) * proud
                + 0.061 * hit
            )
            dest += V(
                (0.132 if lead else -0.09, -0.538 if lead else -0.517, 0)
            ) * cast + F * (0.182 * leap + 0.074 * proud)
        wrist = Q(
            X,
            0.232 * lift + (0.351 * leap - 0.313 * cast + 0.151 * proud if fore else 0),
        )
        hock = Q(
            X,
            0.217 * lift
            + 0.251 * mark
            - 0.291 * cast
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
