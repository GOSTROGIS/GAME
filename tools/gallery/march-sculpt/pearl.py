"""Pearl Lamprey · Thin-Water Breach, Veil Coast.
blender -t 1 -b -P pearl.py -- original.glb /tmp/pearl_lamprey/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
src, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    joint,
    profile,
    material,
    paint,
    path,
    ease,
    solve,
)
from performance import bake, X, Y, Z, Q, V

old = bpy.data.objects["Hand-worked plate and bone pigment sculpture"]
assert old.find_armature().data.bones.get("water")
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Pearl Lamprey"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "swim.0":
        bones.remove(bone)
F = -Y
rng = random.Random(8618)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0, 0.788))
bones["swim.0"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.14
joint("Pane", root, root + Z * 0.127, "Root")
joint("Drain", root, root + Z * 0.216, "Pane")
throat = V((0, -1.086, 0.788))
joint("Mouth", throat, throat + F * 0.115, "Root")
joint("Pearl", throat + Y * 0.037, throat + F * 0.081, "Mouth")
joint("Tide", throat + F * 0.131, throat + F * 0.21, "Pearl")
for j in range(16):
    a = tau * j / 16
    p = throat + V((0.29 * sin(a), -0.009, 0.29 * cos(a)))
    joint(f"Teeth.{j}", p, p + F * 0.056, "Mouth")
centers = [throat + Y * (j + 0.5) * 0.209 for j in range(16)]


def segment(i):
    return "Head" if i == 0 else f"Swim.{i}"


for j, p in enumerate(centers):
    joint(segment(j), p, p + Y * 0.195, "Root")
h.sculpt()
source = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/veil-coast/pearl-lamprey-v1.png"
)
h.front = skin = paint("Coastal hide", source)


def shader(title, rough=0.612, metal=0.0):
    m = skin.copy()
    m.name = title
    sh = m.node_tree.nodes["Principled BSDF"]
    sh.inputs["Roughness"].default_value = rough
    sh.inputs["Metallic"].default_value = metal
    return m


def mat(title, rgb, rough=0.59, metal=0):
    m = material(title, rgb)
    m.metallic = metal
    m.roughness = rough
    return m


def tex(x, y):
    return x / 640, 1 - y / 426.6667


def sphere(c, r, w, m, n=11):
    oval(c, r * X, r * Y, r * Z, m, w, n, max(4, n // 2))


def ring(c, u, v, r, w, m, n=32, k=6):
    tube(lambda t: c + u * cos(t * tau) + v * sin(t * tau), r, w, m, n, k)


def arc(points, r, w, m, n=12, k=6, uv=None):
    tube(lambda t: path(points, t), r, w, m, n, k, uv)


def peak(x, c, r):
    return exp(-(((x - c) / r) ** 2))


skin.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.578


def jewel(name, rgb, light=0, opacity=1, metal=0.12):
    m = mat(name, rgb, 0.276, metal)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Emission Color"].default_value = (*rgb, 1)
    p.inputs["Emission Strength"].default_value = light
    p.inputs["Alpha"].default_value = opacity
    if opacity < 1:
        m.surface_render_method = "DITHERED"
    return m


barnacle = mat("Barnacles", (0.083, 0.074, 0.051), 0.633, 0.165)
rings = mat("Rings", (0.029, 0.026, 0.024), 0.419, 0.329)
pores = mat("Pores", (0.008, 0.012, 0.016), 0.513)
lateral = mat("Lateral line", (0.077, 0.059, 0.038), 0.49, 0.41)
amber = mat("Enamel points", (0.271, 0.119, 0.046), 0.341, 0.337)
red = mat("Oxide teeth", (0.132, 0.017, 0.008), 0.38, 0.185)
gum = mat("Socket", (0.014, 0.0061, 0.004), 0.382)
lash = mat("Gothic fret", (0.074, 0.061, 0.043), 0.329, 0.563)
nacre = jewel("Nacre", (0.238, 0.371, 0.383), 0.074, metal=0.36)
wave = jewel("Tide", (0.021, 0.051, 0.061), 0.114)
spray = jewel("Foam", (0.684, 0.824, 0.841), 0.573)
light = jewel("Receding water", (0.062, 0.28, 0.409), 0.717)
veil = jewel("Thin water", (0.082, 0.182, 0.218), 0.023, 0.113)
selvedge = jewel("Meniscus", (0.257, 0.366, 0.425), 0.051, 0.598)
drain = jewel("Drain", (0.179, 0.468, 0.673), 0.471, 0.551)
skin.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.158
nacre.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.206
# A pearl in a deep concentric sucker. The little crescent and three
# receding fronts are built on the nacre instead of drawn on the nose.
w = group("Mouth")


def radial(a):
    return X * sin(a) + Z * cos(a)


def disc(t, v):
    z, r = profile(
        [
            (-0.24, 0.001),
            (-0.22, 0.173),
            (-0.177, 0.234),
            (-0.098, 0.313),
            (-0.046, 0.345),
            (0.005, 0.373),
            (0.011, 0.387),
            (-0.008, 0.41),
            (-0.037, 0.412),
        ],
        t,
    )
    return throat + F * z + radial(tau * v) * r, w, (v, t)


grid(37, 99, disc, gum)
for i in range(8):
    z = 0.001 - 0.018 * i
    r = 0.362 - 0.013 * i
    ring(throat + F * z, X * r, Z * r, 0.009, w, rings if i % 2 == 0 else gum, 82)
for r, m in [(0.397, lateral), (0.418, rings), (0.36, rings)]:
    ring(throat, X * r, Z * r, 0.016, w, m, 99, 9)
for i in range(16):
    a = tau * i / 16
    w = group(f"Teeth.{i}")
    for j in range(3):
        for k in range(3):
            ang = a + tau * (k - 1 + 0.372 * j) / 48
            axis = radial(ang)
            side = radial(ang + 0.5 * pi)
            base = throat + axis * (0.383 - 0.043 * j) + F * (-0.019 - 0.039 * j)
            span = 0.088 - 0.004 * j + rf(-0.011, 0.016)
            mid = base + F * (span * 0.75) - axis * 0.005 + side * rf(-0.009, 0.012)
            tip = base + F * span - axis * (0.049 + 0.005 * j)
            arc(
                [base, mid, tip],
                lambda t: 0.019 * (1 - t) ** 0.891 + 0.00032,
                w,
                red,
                10,
                7,
            )
            arc(
                [mid + F * 0.006, mid.lerp(tip, 0.52) + F * 0.009, tip],
                (0.0076 if j == 0 else 0.006) * 0.526,
                w,
                amber,
                6,
                5,
            )
            sphere(base, 0.019, w, gum, 8)
        for k in (-1, 1):
            ang = a + tau * k / 78
            base = throat + radial(ang) * 0.411 + F * (-0.047 - 0.043 * j)
            arc(
                [
                    base,
                    base + radial(ang) * 0.025 + F * 0.025,
                    base + radial(ang) * 0.047 + F * 0.066,
                ],
                lambda t: 0.01 * (1 - t),
                w,
                red if j == 0 else lateral,
                7,
            )
w = group("Pearl")
center = throat + Y * 0.037
sphere(center, 0.162, w, nacre, 57)


def sea(u, v):
    r = 0.1641
    return center + X * u + Z * v + F * sqrt(max(0.0001, r * r - u * u - v * v))


for j in range(3):

    def line(t):
        return sea(
            0.206 * t - 0.103,
            -0.051 + 0.013 * j + 0.024 * cos(pi * 2 * t) + 0.003 * cos(16 * t + 3 * j),
        )

    tube(line, lambda t: 0.0022 * sin(pi * t), w, spray, 41, 6)
sphere(sea(0.072, 0.089), 0.008, w, spray)
sphere(sea(0.051, 0.091), 0.003, w, spray)


def moon(t, v):
    a = (t - 0.5) * pi
    return (
        sea(
            0.014 + 0.075 * cos(a) * (v * 0.394 - 1) + 0.041 * v * cos(a) ** 2,
            0.023 + 0.064 * sin(a),
        ),
        group("Tide"),
        (t, v),
    )


grid(34, 12, moon, wave)
# The long blue-black animal has no appendages. Barnacles fasten their
# valves between the ribbed hoops and a double rank of drainage holes.
length = 0.209 * 16


def weight(t):
    x = 16 * t - 0.5
    i = max(0, min(int(x), 14))
    if x < 0:
        return mix("Mouth", "Head", ease(1 + x * 2))
    return mix(segment(i), segment(i + 1), min(1, x - i))


def radius(t):
    return 0.405 * max(0.0003, 1 - t**2.42) ** 0.443 * (1 - 0.112 * t)


def surface(t, a, r=0):
    bend = sin(t * 92 + cos(a * 4)) * 0.005 + sin(t * 37 + a * 7) * 0.0034
    return throat + Y * (t * length) + radial(a) * (radius(t) + r + bend)


def body(t, v):
    a = tau * v
    point = surface(t, a)
    return (
        point,
        weight(t),
        tex(
            282 + 51 * sin(2 * tau * t) + 13 * cos(2 * a), 181 + 12 * sin(3 * a) + 4 * t
        ),
    )


grid(168, 89, body, skin)
for i in range(19):
    t = (i + 0.44) / 19
    w = weight(t)
    size = radius(t)
    for d, m in [(-0.004, rings), (0.003, lateral), (0.008, rings)]:
        tube(lambda u: surface(t + d, u * tau, 0.003), 0.006 if d else 0.009, w, m, 57)
    for j in range(16):
        a = tau * (j + 0.481 * (i % 2)) / 16
        p = surface(t, a, 0.009)
        sphere(p, rf(0.0061, 0.0131), w, barnacle, 7)
        if (j - i) % 4 == 1:
            arc(
                [p, p + radial(a) * 0.027, p + radial(a) * 0.043 + Y * 0.023],
                lambda t: 0.0081 * (1 - t),
                w,
                lateral,
                6,
                4,
            )
for j in range(13):
    a = j * tau / 13

    def scar(t):
        f = 0.021 + t * 0.917
        return surface(f, a + 0.11 * cos(f * 41 + j), 0.004)

    tube(
        scar,
        lambda t: 0.0031 + 0.0037 * sin(t * 94) ** 2,
        lambda t: weight(0.021 + 0.917 * t),
        rings,
        96,
        5,
    )
for i in range(146):
    t = rf(0.061, 0.934)
    a = rf(0, tau)
    w = weight(t)
    c = surface(t, a, 0.011)
    r = rf(0.018, 0.044)
    out = radial(a)
    side = Y.cross(out)
    oval(c, side * r, Y * r * 1.13, out * r * 0.51, barnacle, w, 9, 6)
    ring(
        c + out * r * 0.427, Y * r * 0.72, side * r * 0.53, r * 0.158, w, lateral, 13, 5
    )
    oval(
        c + out * r * 0.465,
        side * r * 0.41,
        Y * r * 0.526,
        out * r * 0.073,
        pores,
        w,
        9,
        5,
    )
    for j in range(6):
        v = tau * j / 6
        u = Y * cos(v) + side * sin(v)
        arc([c + u * r, c + u * r * 0.53 + out * r * 0.57], 0.0027, w, rings, 4, 4)
for s in sides:
    for j in range(5):
        t = [0.183, 0.296, 0.416, 0.567, 0.719][j]
        a = pi / 2 * s
        c = surface(t, a, 0.016)
        q = 0.094 - 0.0061 * j
        w = weight(t)
        oval(c, Y * q * 0.81, Z * q, X * 0.033, light, w, 23, 14)
        for i in range(3):
            ring(
                c + X * s * (0.009 - 0.014 * i),
                Y * (q * 0.727 + 0.014 * i),
                Z * (q + 0.012 * i),
                0.011,
                w,
                lash if i == 1 else rings,
            )
        for i in range(7):
            a = tau * i / 7
            u = Y * cos(a) * 0.815 + Z * sin(a)
            arc(
                [c + u * q, c + u * q * 0.713 + X * s * 0.031, c + X * s * 0.042],
                0.005,
                w,
                lash,
                11,
                5,
            )
        sphere(c + X * s * 0.041, 0.012, w, lateral)
# A torn rectangular film, tipped to the body axis. The last corner
# touches the ground while the lamprey swims freely through the hole.
slope = 0.408
u = V((cos(slope), sin(slope), 0))
normal = V((sin(slope), -cos(slope), 0))
w = group("Pane")


def edge(t):
    v = (t % 1) * 4
    j = int(v)
    h = v - j
    corners = [(-0.782, -0.784), (-0.765, 0.791), (0.786, 0.812), (0.798, -0.773)]
    x, z = [a * (1 - h) + b * h for a, b in zip(corners[j], corners[(j + 1) % 4])]
    if j in (1, 3):
        z += sin(pi * h) * (0.005 * sin(h * 112) + 0.012 * sin(h * 29) + 0.009)
    else:
        x += sin(pi * h) * (0.009 * cos(h * 116) + 0.014 * sin(h * 18))
    return root + u * x + Z * max(-0.782, z)


def pane(t, v):
    p = edge(t)
    x = (p - root).dot(u) * cos(slope)
    y = (p - root).z
    r = sqrt(x * x + y * y)
    start = root + (p - root) * (0.491 / r)
    return start.lerp(p, v) + normal * (0.004 * sin(v * 14 + t * 79) * sin(pi * v))


grid(168, 18, lambda t, v: (pane(t, v), w, (t, v)), veil)
tube(lambda t: pane(t, 0), 0.006, w, selvedge, 144)
tube(lambda t: edge(t), 0.002, w, selvedge, 203)
for j in range(41):
    t = (j + 0.39) / 41
    tube(
        lambda v: pane(t + 0.004 * sin(v * 9 + j), v) + normal * 0.001,
        lambda v: 0.0018 * sin(pi * v),
        w,
        selvedge,
        16,
        4,
    )
for i in range(4):
    for j in range(5):
        start = edge(i * 0.25)
        q = pane(i * 0.25 + rf(-0.03, 0.03), rf(0.667, 0.86))
        arc([start, start.lerp(q, 0.31) + normal * 0.006, q], 0.002, w, selvedge, 7, 5)
    for s in sides:
        arc(
            [
                edge(i * 0.25),
                edge(i * 0.25 + 0.008 * s) + normal * 0.013,
                edge(i * 0.25 + 0.024 * s),
            ],
            0.003,
            w,
            selvedge,
            8,
            5,
        )
# A single bead of water anchors the lower corner on the courtyard
# flags, where the reflection drain starts.
sphere(edge(0), 0.006, w, selvedge, 10)
for i in range(18):
    t = (i + 0.451) / 18
    q = pane(t, 0.791) + normal * 0.003
    r = pane(t, 0.996) + normal * 0.003
    arc([q, r], lambda v: 0.0037 * sin(pi * v), group("Drain"), drain, 9, 5)
h.finish("Tide caught in a pearl")
counts = dict(Idle=98, Move=38, Attack=63, Hit=17, Victory=82, Yield=58)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    idle = float(name == "Idle")
    pulse = idle * sin(p)
    search = beat("Idle", 0.097, 0.311, 0.438, 0.763)
    move = float(name == "Move")
    swim = move * sin(p)
    load = beat("Attack", 0.016, 0.259, 0.367, 0.51)
    leap = beat("Attack", 0.361, 0.529, 0.56, 0.794)
    recoil = beat("Attack", 0.561, 0.731, 0.801, 0.976)
    hurt = beat("Hit", 0, 0.22, 0.289, 0.727)
    flinch = beat("Hit", 0.22, 0.489, 0.61, 0.992)
    hunger = beat("Victory", 0.013, 0.307, 0.628, 0.986)
    sea = beat("Victory", 0.269, 0.392, 0.453, 0.593) + beat(
        "Victory", 0.477, 0.649, 0.707, 0.879
    )
    retreat = beat("Yield", 0.012, 0.274, 0.391, 0.839)
    sink = beat("Yield", 0.177, 0.936)
    key("Root", Q())
    key(
        "Pane",
        Q(
            Z,
            0.052 * pulse
            + 0.134 * swim
            + 0.074 * search
            - 0.116 * load
            + 0.047 * leap
            - 0.168 * hurt
            + 0.147 * hunger
            - 0.33 * sink,
        ),
    )
    # Bright threads flow inward on the film with the intake of water.
    key("Drain", Q())
    draw = (
        1
        - 0.138 * (1 + pulse) * idle
        - 0.18 * move
        - 0.307 * load
        - 0.43 * leap
        - 0.331 * hurt
        - 0.248 * sea
        - 0.386 * sink
    )
    pb = rig.pose.bones["Drain"]
    pb.scale = (draw, draw, draw)
    pb.keyframe_insert("scale", frame=f)
    # Increase head speed, retaining the passage of the spine through
    # the plane's aperture. The wave's envelope is zero at the centre.
    depth = (
        1.086
        + 0.047 * pulse
        + 0.139 * search
        + 0.154 * swim
        - 0.326 * load
        + 0.766 * leap
        - 0.291 * recoil
        - 0.337 * hurt
        + 0.136 * flinch
        + 0.257 * hunger
        + 0.149 * sea
        - 0.208 * retreat
        - 0.46 * sink
    )
    amplitude = 1 + 0.036 * move + 0.071 * retreat

    def position(y):
        delta = y - depth
        w = delta
        if delta < 0:
            weight = min(1.026, -delta / depth)
            x = weight**2 * (
                0.096 * pulse
                - 0.221 * search
                + 0.173 * swim
                - 0.21 * load
                + 0.104 * recoil
                + 0.257 * hurt
                - 0.19 * flinch
                + 0.23 * hunger
                - 0.29 * sea
                + 0.194 * retreat
                + 0.217 * sink
            )
            z = weight**2 * (
                0.056 * idle * sin(2 * p)
                - 0.111 * search
                + 0.084 * move * cos(p)
                + 0.122 * load
                - 0.275 * leap
                + 0.157 * recoil
                + 0.152 * hurt
                - 0.097 * flinch
                + 0.311 * hunger
                - 0.106 * sea
                + 0.161 * retreat
                - 0.24 * sink
            )
        else:
            weight = min(1.1, delta / 2.069)
            a = p - 2.73 * delta
            x = weight**1.35 * (
                0.279 * idle * sin(a)
                - 0.234 * search
                + 0.538 * move * sin(a)
                + 0.265 * load
                - 0.393 * leap
                + 0.241 * recoil
                - 0.48 * hurt
                + 0.315 * flinch
                + 0.28 * hunger
                + 0.32 * sea
                - 0.41 * retreat
                + 0.193 * sink
            )
            z = weight**1.4 * (
                0.16
                + 0.117 * idle * cos(a)
                + 0.149 * move * sin(2 * p - delta)
                + 0.161 * load
                + 0.078 * leap
                + 0.133 * hurt
                - 0.115 * flinch
                + 0.297 * hunger
                + 0.183 * retreat
                - 0.62 * sink
            )
        return V((x, w, 0.788 + z))

    def tangent(y):
        return Y.rotation_difference(position(y + 0.002) - position(y - 0.002))

    face = tangent(0) @ Q(
        Y,
        0.13 * pulse
        - 0.327 * search
        + 0.26 * swim
        - 0.45 * load
        + 0.657 * leap
        + 0.123 * recoil
        - 0.349 * hurt
        + 0.516 * hunger
        + 0.28 * sea
        - 0.617 * sink,
    )
    key("Mouth", face, position(0) - throat)
    key(
        "Pearl",
        Q(
            Y,
            0.099 * pulse
            + 0.047 * swim
            - 0.137 * load
            + 0.19 * leap
            - 0.144 * hurt
            + 0.32 * hunger,
        ),
        F
        * (
            0.014 * pulse
            - 0.027 * search
            - 0.055 * load
            + 0.052 * leap
            - 0.029 * hurt
            + 0.038 * sea
            - 0.068 * sink
        ),
    )
    key(
        "Tide",
        Q(
            Y,
            0.47 * pulse
            + 0.227 * swim
            - 0.671 * load
            + 1.852 * leap
            - 0.63 * recoil
            + 0.482 * hurt
            + 2.54 * hunger
            + 0.42 * sea
            + 2.78 * sink,
        ),
    )
    for j in range(16):
        a = tau * j / 16
        wave = idle * sin(2 * p + j * pi / 4) + move * sin(p + j * pi / 4)
        splay = (
            0.093 * wave
            + 0.174 * search
            + 0.242 * load
            - 0.274 * leap
            + 0.151 * recoil
            - 0.241 * hurt
            + 0.296 * hunger
            - 0.207 * sea
            - 0.379 * sink
        )
        key(
            f"Teeth.{j}",
            Q(radial(a).cross(F), splay),
            radial(a)
            * (
                0.016 * wave
                + 0.026 * load
                - 0.034 * leap
                - 0.021 * hurt
                + 0.033 * hunger
                - 0.025 * sink
            ),
        )
    for j, c in enumerate(centers):
        y = 0.209 * (j + 0.5)
        q = face.slerp(tangent(y), ease(y / 0.89))
        key(segment(j), q, position(y) - c)


bake(rig, counts.values(), pose)
