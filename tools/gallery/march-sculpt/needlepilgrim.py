"""Needle Pilgrim • Eastward fall. Blender 4.3 -- model.glb."""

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
    "Needle Pilgrim", bpy.data.armatures.new("Salt Waste")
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
rng = random.Random(71623)
rand = rng.uniform
hub = V((-0.143, 0.011, 1.674))
down = V((0.299, 0, -0.954)).normalized()
origin = hub + down * 0.534
bones["Root"].head = origin
bones["Root"].tail = hub
joint("Head", hub, hub + 0.217 * Z, "Root")
joint("Needle", hub, hub + down * 1.567, "Root")
vanes = []
# The fins do not share a plane, even on the lee side of the needle.
for i, (x, y, z, bend, width) in enumerate(
    [
        (1.086, -0.139, 0.112, -0.192, 0.077),
        (-0.111, -0.294, -1.273, 0.162, 0.089),
        (1.114, 0.186, -0.059, -0.089, 0.082),
        (0.927, 0.511, -0.397, 0.233, 0.097),
        (0.941, 0.036, -0.631, -0.174, 0.093),
        (0.747, -0.134, -0.849, 0.019, 0.106),
        (0.529, 0.281, -1.057, 0.181, 0.099),
        (0.311, 0.434, -1.211, -0.041, 0.117),
        (0.247, -0.262, -1.183, -0.236, 0.089),
        (-0.091, 0.217, -1.147, 0.179, 0.116),
        (-0.201, 0.063, -0.924, -0.079, 0.087),
        (0.978, -0.299, -0.433, 0.176, 0.093),
    ]
):
    n = "Vane.1" if i == 0 else "Vane.-1" if i == 1 else f"Vellum.{i}"
    d = V((x, y, z))
    q = hub + 0.111 * d.normalized()
    mid = q + 0.493 * d
    joint(n, q, mid, "Root")
    joint(f"Fringe.{i}", mid, q + d, n)
    vanes.append((n, q, d, bend, width))
for i in range(5):
    q = hub + V((0.281 + 0.139 * i, 0.131 * sin(i), 0.033 * i))
    joint(f"Drift.{i}", q, q + 0.111 * X, "Root")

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


noise = np.random.default_rng(17141)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.051
fibers = (
    np.sin(x * 2.344 + y * 0.123) * 0.031
    + 0.036 * np.sin(y * 2.114 + x * 0.261)
    + 0.034 * np.sin(x * 0.111 + 0.312 * np.cos(y * 0.167))
)
linen = mesh.front = pigment(
    "Frayed silt", np.array((0.419, 0.381, 0.323)) + (grain + fibers)[:, :, None]
)
bleach = pigment(
    "Leached linen",
    np.array((0.617, 0.589, 0.554)) + (grain + 0.71 * fibers)[:, :, None],
)
ash = finish("Shadowed pleat", (0.087, 0.067, 0.051))
steel = finish("Compass steel", (0.146, 0.246, 0.292), 0.621, 0.171)
edge = finish("Pale edge", (0.467, 0.791, 0.943), 0.413, 0.163, 0.254)
star = finish("Compass star", (0.931, 0.662, 0.304), 0.377, 0.281, 0.873)
salt = finish("Falling salt", (0.892, 0.834, 0.784), 0.229, 0.293, 0.161)
gold = finish("Twisted gold", (0.566, 0.281, 0.084), 0.794, 0.312)
pit = finish("Pupil", (0.003, 0.002, 0.002))


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# Finite thickness, raised rolled edges, parallel warp and ragged weft.
for i, (name, q, d, bend, width) in enumerate(vanes):
    edgewise = (d.cross(Y)).normalized()
    normal = edgewise.cross(d).normalized()

    def sampler(t, v, depth=0):
        a = 2 * v - 1
        u = t * (
            1
            - 0.189 * a * a
            - 0.099 * t**4 * (0.5 + 0.5 * cos(61 * v + i)) * sin(117 * v + i) ** 2
        )
        along = (
            q
            + d * u
            + bend * sin(pi * u) * edgewise
            + V((0.096, 0.087, 0.063)) * sin(tau * u + 0.614 * i) * u
        )
        r = width * (0.871 + 0.322 * sin(pi * u) - 0.626 * u**3)
        pleat = (
            0.043 * sin(4 * pi * v + 0.69 * i + u)
            + 0.017 * sin(7 * pi * v + 5 * u)
            + 0.043 * a * a
        )
        return (
            along
            + edgewise * (r * a + 0.022 * sin(6 * u + i))
            + (pleat * (1 - 0.671 * u**3) + depth) * normal
        )

    def weight(t):
        return mix(name, f"Fringe.{i}", min(1, max(0, (t - 0.294) / 0.457)))

    for s in sides:
        grid(
            32,
            25,
            lambda t, v: (
                sampler(t, v, s * 0.004),
                weight(t),
                (v, t * (1.26 + 0.043 * i)),
            ),
            linen if i % 4 != 2 else bleach,
        )
        for j in range(3):
            v = [0.054, 0.136, 0.901][j]
            tube(
                lambda t: sampler(t, v, s * 0.005),
                0.0025,
                weight,
                ash if j == 1 else bleach,
                39,
                5,
            )
        for j in range(11):
            r = 0.106 + 0.063 * j
            v = 0.057 if j % 2 else 0.898
            tube(
                lambda t: sampler(r + 0.021 * t, v + 0.061 * sin(pi * t), s * 0.006),
                0.0018,
                weight(r),
                gold if j % 3 == 1 else ash,
                5,
                4,
            )
    for v in [0, 1]:
        tube(lambda t: sampler(t, v), 0.0064, weight, bleach, 42, 6)
        for j in range(19):
            t = 0.181 + j * 0.041
            p1 = sampler(t, v)
            p2 = sampler(t + 0.011, v) + edgewise * (v - 0.5) * rand(0.013, 0.043)
            p3 = p2 + 0.027 * d
            arc([p1, p2, p3], lambda a: 0.0036 * (1 - a), weight(t), bleach, 4, 4)
    for j in range(15):
        v = (j + 0.5) / 15
        c = sampler(1, v)
        r = rand(0.029, 0.104)
        tube(
            lambda t: c + t * r * d + edgewise * 0.009 * sin(tau * t),
            lambda t: 0.004 * (1 - t),
            weight(1),
            linen if j % 2 else bleach,
            7,
            4,
        )

H = group("Head")
perp = V((-down.z, 0, down.x))
# Frayed nested linen collar around an empty socket.
for j in range(8):
    r = 0.073 + 0.011 * j

    def band(t):
        a = t * tau
        return (
            hub
            + down * (0.047 - 0.017 * j + 0.029 * sin(a + 0.311 * j))
            + (perp * sin(a) + Y * cos(a)) * r
        )

    tube(band, 0.021, H, bleach if j % 2 else linen, 52, 9)
    for s in sides:
        tube(
            lambda t: band(t)
            + 0.021
            * (
                down * cos(tau * t * 17)
                + s * sin(tau * t * 17) * (perp * sin(tau * t) + Y * cos(tau * t))
            ),
            0.0034,
            H,
            ash if s < 0 else bleach,
            177,
            5,
        )
oval(hub + 0.049 * down, perp * 0.091, Y * 0.091, down * 0.039, pit, H, 24, 9)
for i in range(13):
    a = tau * (i + 0.161) / 13
    along = perp * sin(a) + Y * cos(a)
    side = perp * cos(a) - Y * sin(a)
    c = hub + along * 0.159 + 0.079 * down
    ring(c, side * 0.029, down * 0.041, 0.009, H, gold, 16)
    ring(c + 0.009 * along, side * 0.021, down * 0.029, 0.004, H, ash, 16)
    bead(c, 0.011, H, star)
    for j in range(8):
        t = tau * j / 8
        bead(
            c + 0.009 * along + 0.029 * side * sin(t) + 0.041 * down * cos(t),
            0.007,
            H,
            gold,
        )
w = group("Needle")
tube(
    lambda t: hub + (-0.571 + 2.269 * t) * down,
    lambda t: 0.0003 + 0.015 * sin(pi * t) ** 0.67,
    w,
    steel,
    54,
    12,
)
for s in sides:
    tube(
        lambda t: hub
        + (-0.571 + 2.269 * t) * down
        + 0.014 * sin(pi * t) ** 0.67 * (0.71 * perp * s - 0.71 * Y),
        lambda t: 0.0038 * sin(pi * t) ** 0.64,
        w,
        edge,
        51,
        5,
    )

for i in range(5):
    w = group(f"Drift.{i}")
    q = hub + V((0.281 + 0.139 * i, 0.131 * sin(i), 0.033 * i))
    for j in range(37):
        c = q + V((rand(-0.061, 0.244), rand(-0.093, 0.254), rand(-0.117, 0.107)))
        r = rand(0.001, 0.011) * (1 if j % 5 else 1.311)
        oval(c, r * X, r * 0.67 * Y, Z * r * 0.911, salt if j % 4 else star, w, 5, 3)

mesh.finish("Bearing")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    catch = beat("Move", 0.017, 0.529, 0.561, 0.754)
    dry = cue(2, 21, 26, 37)
    rise = cue(11, 29, 37, 49)
    fall = cue(29, 46, 48, 65)
    thrust = cue(37, 50, 50.01, 69)
    ring = cue(53, 64, 67, 94)
    hit = beat("Hit", 0.011, 0.283, 0.327, 0.854)
    lift = beat("Hit", 0.261, 0.514, 0.633, 0.989)
    turn = beat("Victory", 0.024, 0.326, 0.438, 0.931)
    fan = beat("Victory", 0.263, 0.577, 0.634, 0.976)
    sink = beat("Yield", 0.013, 0.927)
    furl = beat("Yield", 0.076, 0.917)
    shift = V(
        (
            0.021 * sin(p)
            + 0.163 * catch
            - 0.057 * dry
            + 0.187 * fall
            - 0.066 * hit
            + 0.063 * fan,
            -0.013 * cos(p)
            - 0.094 * step * sin(p)
            + 0.081 * rise
            - 0.173 * thrust
            + 0.166 * hit
            + 0.074 * sink,
            0.021 * cos(p)
            + 0.053 * step
            - 0.066 * catch
            + 0.167 * rise
            + 0.054 * hit
            + 0.146 * turn
            - 0.029 * sink,
        )
    )
    body = Q(
        Y,
        0.034 * sin(p)
        + 0.426 * catch
        - 0.117 * dry
        + 0.121 * rise
        + 0.389 * fall
        - 0.412 * hit
        + 0.471 * turn
        - 0.243 * fan
        + 0.986 * sink,
    ) @ Q(
        X,
        0.024 * cos(p)
        - 0.116 * step
        + 0.073 * rise
        - 0.239 * thrust
        + 0.138 * hit
        + 0.216 * turn
        - 0.354 * sink,
    )
    # Solve the root height against the actual needle point.
    tip = hub + 1.698 * down
    goal = V((0.049, -1.756, 1.021))
    joint = origin + shift + body @ (hub - origin)
    direction = down.rotation_difference((goal - joint).normalized())
    needle = body.slerp(direction, thrust)
    tip_world = joint + needle @ (tip - hub)
    shift.z += max(0, 0.027 - tip_world.z)
    key("Root", body, shift)
    key(
        "Needle",
        body.inverted()
        @ needle
        @ Q(
            down,
            0.071 * sin(p)
            + 0.563 * catch
            - 0.231 * rise
            + 0.417 * thrust
            - 0.419 * hit
            + 0.973 * fan
            + 0.931 * sink,
        ),
    )
    key(
        "Head",
        Q(
            down,
            0.079 * cos(p)
            - 0.183 * step
            - 0.327 * catch
            + 0.383 * dry
            - 0.419 * fall
            + 0.441 * hit
            + 0.713 * fan
            - 0.477 * sink,
        )
        @ Q(
            X,
            0.067 * sin(p)
            + 0.214 * rise
            - 0.384 * thrust
            - 0.213 * hit
            + 0.353 * fan
            + 0.211 * furl,
        ),
    )
    for i, (n, q, d, bend, width) in enumerate(vanes):
        phase = p + i * 0.971
        east = max(0, d.x)
        west = max(0, -d.z)
        rustle = sin(phase)
        yaw = (
            0.131 * sin(phase)
            - 0.167 * step
            - 0.267 * catch
            + 0.178 * dry
            - 0.131 * rise
            + 0.317 * fall
            - 0.631 * hit
            + 0.539 * turn
            + 0.349 * fan
            - 0.613 * furl
        )
        angle = (
            0.073 * rustle
            + 0.064 * step
            - 0.251 * catch
            - 0.183 * dry
            - 0.471 * rise * east
            + 0.214 * thrust * east
            - 0.126 * ring * west
            + 0.234 * hit
            - 0.117 * lift
            - 0.346 * turn * east
            + 0.294 * fan * west
            - 0.951 * sink * west
        )
        key(
            n,
            Q(Y, angle)
            @ Q(Z, yaw)
            @ Q(
                X,
                0.069 * cos(phase)
                + 0.311 * step
                + 0.267 * rise
                - 0.139 * fall
                + 0.181 * lift
                + 0.241 * turn
                + 0.171 * furl,
            ),
        )
        key(
            f"Fringe.{i}",
            Q(
                Y,
                0.099 * sin(phase - 0.743)
                + 0.077 * step
                - 0.213 * catch
                - 0.123 * rise
                + 0.317 * fall
                - 0.214 * ring
                - 0.171 * hit
                + 0.176 * turn
                + 0.181 * fan
                - 0.363 * furl,
            )
            @ Q(
                X,
                0.071 * cos(phase)
                + 0.211 * dry
                - 0.081 * fall
                + 0.173 * lift
                + 0.211 * turn
                + 0.204 * sink,
            ),
        )
    for i in range(5):
        phase = p - 0.481 * i
        key(
            f"Drift.{i}",
            Q(
                Y,
                0.091 * sin(phase)
                + 0.321 * step
                - 0.416 * dry
                + 0.349 * thrust
                - 0.531 * hit
                + 0.417 * turn
                - 0.207 * sink,
            ),
            V(
                (
                    0.107 * sin(phase)
                    + 0.127 * catch
                    - 0.104 * rise
                    + 0.236 * fall
                    + 0.142 * hit
                    + 0.284 * fan
                    - 0.124 * sink,
                    0.041 * cos(phase)
                    + 0.091 * step
                    + 0.146 * rise
                    - 0.221 * thrust
                    + 0.176 * hit
                    - 0.122 * turn,
                    0.034 * cos(phase)
                    + 0.123 * rise
                    - 0.076 * fall
                    + 0.184 * fan
                    - 0.217 * furl,
                )
            ),
        )


bake(rig, tuple(counts.values()), pose)
