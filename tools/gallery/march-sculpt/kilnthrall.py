"""Kiln Thrall. Riveted cooling suit. Blender -- model.glb, 24 fps."""

import bpy, sys, random
from math import sin, cos, pi, tau, copysign, atan2, asin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as forge
from harbor_mesh import (
    P,
    grid,
    oval,
    tube,
    bead,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    solve,
    ink,
    umber,
    bronze,
    oxide,
    iron,
    charcoal,
    seal,
    ease,
    smooth,
)

source = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/kilnforged/kiln-thrall-v5.png"
)
metal = forge.front = paint("Kilnforged", source)


def finish(m, r, g, e=0):
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = r
    bs.inputs["Metallic"].default_value = g
    if e:
        node = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")
        m.node_tree.links.new(node.outputs[0], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = e
    return m


finish(metal, 0.521, 0.37)
coke = finish(metal.copy(), 0.58, 0.171, 0.768)
slag = finish(metal.copy(), 0.372, 0.206, 1.219)
rig = forge.rig = bpy.data.objects.new(
    "Cooling suit", bpy.data.armatures.new("Cinderward")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = forge.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -22 * pi / 180)
R = forge.R = turn @ X
F = forge.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(132)
steel = material("Scaled iron", (0.066, 0.043, 0.029))
rim = material("Hammered seam", (0.182, 0.133, 0.092))
pewter = material("Ash", (0.223, 0.208, 0.195))
for m in [steel, rim, pewter, iron]:
    m.metallic = 0.577
    m.roughness = 0.473


def heat(name, rgb, k):
    m = material(name, rgb)
    m.use_nodes = True
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = (*rgb, 1)
    node.inputs["Emission Strength"].default_value = k
    return m


hot = heat("Molten", (0.907, 0.099, 0.003), 2.02)
red = heat("Heat bloom", (0.446, 0.029, 0.002), 1.09)
glint = heat("Firelight", (0.96, 0.368, 0.017), 2.52)


def tex(x, y):
    return x / 780, 1 - y / 1170


def patch(x, y, w, h):
    return lambda t, v: tex(x + w * v, y - h * t)


plate = patch(591, 326, 47, 41)
cuff = patch(446, 891, 53, 38)
chamber = patch(370, 338, 73, 66)
coal = patch(112, 473, 29, 78)


def sp(x, p):
    return copysign(abs(x) ** p, x)


# Closed, beveled sections for hard plates, curved fingers and rough casting.
def ring(c, u, v, w, r, b, m=steel, n=18, k=5):
    tube(lambda t: c + u * cos(t * tau) * r + v * sin(t * tau) * r, b, w, m, n, k)


def panel(a, b, u, v, x, y, w, m=metal, uv=plate, taper=1, p=1, n=14, lip=0.071):
    def field(t, s):
        l, f = profile(
            [
                (0, 0.001),
                (0.001, 0.931),
                (lip, 1),
                (1 - lip, 1),
                (0.999, 0.931),
                (1, 0.001),
            ],
            t,
        )
        d = f * (1 + l * (taper - 1))
        return (
            a.lerp(b, l)
            + (u * x * sp(cos(s * tau), p) + v * y * sp(sin(s * tau), p)) * d,
            w,
            uv(t, s),
        )

    grid(5, n, field, m, u.cross(v).dot(b - a) < 0)


def axes(a, b):
    d = (b - a).normalized()
    x = F.cross(d).normalized()
    if x.length < 0.1:
        x = Z.cross(d).normalized()
    return x, d.cross(x)


def band(a, b, r, w, m=steel, taper=1, n=12, uv=cuff):
    u, v = axes(a, b)
    panel(a, b, u, v, r, r, w, m, uv, taper, n=n)


def bolts(c, u, v, w, r, n, size=0.011):
    for j in range(n):
        d = u * cos(tau * j / n) + v * sin(tau * j / n)
        bead(c + d * r, size, w, pewter if j % 4 == 0 else rim)


def hoop(c, d, r, h, w, n=12):
    a = c - d * h / 2
    b = c + d * h / 2
    u, v = axes(a, b)
    panel(a, b, u, v, r, r, w, metal, cuff, n=20)
    for p in (a, b):
        ring(p, u, v, w, 0.973 * r, 0.0046, rim, 20, 4)
    if n:
        bolts(c, u, v, w, r, n, 0.009)


def cable(a, b, w, n, r=0.012):
    d = (b - a).normalized()
    u = R.cross(d).normalized()
    v = u.cross(d)
    size = (b - a).length / n
    for j in range(n):
        mid = a.lerp(b, (j + 0.5) / n)
        plane = u if j % 2 else v
        tube(
            lambda t: mid
            + plane * r * sin(tau * t)
            + d * (0.778 * size * cos(tau * t)),
            0.005,
            w,
            steel,
            9,
            4,
        )


hip = P(0, 0, 1.004)
top = P(0, 0.012, 1.854)
eye = P(0, 0.056, 2.182)
forge.root_at(hip, eye)
for n, c in [("Boiler", top), ("Chamber", P(0, 0, 1.414)), ("Pelvis", hip)]:
    joint(n, c, c + Z * 0.117, "Root")
for s in sides:
    shoulder = top + P(s * 0.372, 0, 0.041)
    elbow = P(s * 0.635, -0.055, 1.498)
    joint(f"Arm.{s}", shoulder, elbow, "Root")
    joint(f"Arm.{s}.Lower", elbow, elbow + F * 0.417, "Root")
    joint(f"Leg.{s}", hip + R * s * 0.154, P(s * 0.223, 0.067, 0.571), "Root")
    joint(f"Shin.{s}", P(s * 0.223, 0.067, 0.571), P(s * 0.243, 0, 0.223), "Root")
    joint(f"Foot.{s}", P(s * 0.243, 0, 0.223), P(s * 0.243, 0.226, 0.223), "Root")
# Both palms, all ten fingers and the prop share the same local frame.
center = P(-0.005, 0.521, 1.327)
U = P(-0.913, 0.103, 0.395).normalized()
Vup = (Z - U * U.z).normalized()
front = Vup.cross(U).normalized()
joint("Hammer", center, center + U * 0.44, "Root")
for s in sides:
    p = center - s * U * 0.389
    joint(f"Hand.{s}", p, p + Vup * 0.055, "Hammer")
cap = center + U * 0.623
joint("Slag", cap, cap + U * 0.096, "Hammer")
for i in range(4):
    p = cap + U * 0.044 - Vup * 0.173 + front * ((i - 1.5) * 0.039)
    joint(f"Drop.{i}", p, p - Vup * 0.036, "Hammer")
forge.sculpt()


# Open sections of the torso show daylight. Each chain follows both drums.
def furnace(c, r, h, n):
    w = group(n)
    panel(
        c - Z * h,
        c + Z * h,
        R,
        -F,
        r * 0.942,
        r * 0.933,
        w,
        coke,
        lambda t, v: chamber(t, 0.5 - 0.48 * cos(tau * 4 * v)),
        n=44,
    )
    for s in sides:
        hoop(c + s * Z * h, Z, r * 1.027, 0.041, w, 13)
    for j in range(10):
        a = tau * (j + 0.5) / 10
        d = R * sin(a) + F * cos(a)
        v = Z.cross(d)
        p = c + d * r * 0.973
        panel(p - Z * h, p + Z * h, d, v, 0.014, 0.013, w, metal, cuff, p=0.32, n=8)
        for s in sides:
            bead(p + d * 0.013 + s * Z * h * 0.752, 0.008, w, rim)
    for j in range(28):
        a = rng.uniform(-pi, pi)
        d = R * sin(a) + F * cos(a)
        p = c + d * r * 0.936 + Z * rng.uniform(-h * 0.84, h * 0.84)
        tube(
            lambda t: p
            + Z * (t - 0.5) * 0.032
            + Z.cross(d) * (0.029 * t + 0.004 * cos(t * 7)),
            lambda t: 0.0039 * sin(t * pi),
            w,
            hot if j % 4 == 0 else red,
            5,
            4,
        )


for c, r, h, n in [
    (top, 0.228, 0.114, "Boiler"),
    (P(0, 0, 1.414), 0.219, 0.113, "Chamber"),
    (hip, 0.204, 0.097, "Pelvis"),
]:
    furnace(c, r, h, n)
for j in range(8):
    d = R * sin(j * tau / 8) + F * cos(j * tau / 8)
    for low, high, a, b in [
        ("Pelvis", "Chamber", hip + Z * 0.096, P(0, 0, 1.303)),
        ("Chamber", "Boiler", P(0, 0, 1.524), top - Z * 0.114),
    ]:
        start = a + d * 0.177
        end = b + d * 0.181
        # Each iron link receives one blend so that its section stays rigid.
        for i in range(5):
            m = start.lerp(end, (i + 0.5) / 5)
            v = d if i % 2 else Z.cross(d)
            tube(
                lambda t: m + Z * 0.031 * cos(tau * t) + v * 0.013 * sin(tau * t),
                0.0048,
                mix(low, high, (i + 0.5) / 5),
                steel,
                9,
                4,
            )
w = group("Boiler")
band(top + Z * 0.088, top + Z * 0.229, 0.223, w, metal, 0.589, n=24)
hoop(top + Z * 0.213, Z, 0.177, 0.047, w)
ring(top + Z * 0.213, R, F, w, 0.134, 0.011, red)
for s in sides:
    band(
        top + R * s * 0.148 + Z * 0.064,
        top + R * s * 0.412 + Z * 0.046,
        0.113,
        w,
        metal,
    )
    for j in range(2):
        c = top + P(s * (0.248 + 0.054 * j), -0.071, 0.153)
        ring(c, R, Z, w, 0.046, 0.011, iron, 13, 5)
    cable(top + P(s * 0.24, -0.121, 0.129), top + P(s * 0.17, -0.179, -0.078), w, 6)
# Cooling vents and clasped seams on the reverse.
for i in range(3):
    c = [hip, P(0, 0, 1.414), top][i]
    w = group(["Pelvis", "Chamber", "Boiler"][i])
    panel(
        c - F * 0.183, c - F * 0.232, R, Z, 0.096, 0.077, w, metal, plate, p=0.36, n=12
    )
    for j in range(4):
        p = c - F * 0.238 + Z * ((j - 1.5) * 0.032)
        band(p - R * 0.071, p + R * 0.071, 0.009, w, steel, n=6)
        band(p - Z * 0.014 - R * 0.068, p - Z * 0.014 + R * 0.068, 0.005, w, red, n=6)
# Stacked split-toe sabatons, hinged knee drums and thick clinker pads.
joints = {}
for s in sides:
    a = hip + R * s * 0.154
    k = P(s * 0.223, 0.067, 0.571)
    h = P(s * 0.243, 0, 0.223)
    leg = group(f"Leg.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    joints[s] = a, k, h
    for p, q, r, w in [(a, k, 0.117, leg), (k, h, 0.134, shin)]:
        d = (q - p).normalized()
        band(p, q, r, w, metal, 0.887, n=16)
        hoop(p.lerp(q, 0.201), d, r * 1.07, 0.042, w, 8)
        hoop(p.lerp(q, 0.862), d, r * 0.994, 0.037, w, 7)
        for j in range(3):
            v = P(0.084 * s, 0.071 * (j - 1), 0)
            cable(p + v, q + v, w, 6, 0.009)
    oval(k, R * 0.143, F * 0.127, Z * 0.118, metal, shin, 14, 9, tex(483, 847))
    band(k + R * s * 0.092, k + R * s * 0.156, 0.071, shin, iron)
    band(k + R * s * 0.144, k + R * s * 0.173, 0.038, shin, steel)
    hoop(k - Z * 0.026, Z, 0.135, 0.035, shin, 9)
    panel(
        h - Z * 0.219,
        h + Z * 0.058,
        R,
        F,
        0.136,
        0.134,
        foot,
        metal,
        cuff,
        0.926,
        0.334,
        14,
    )
    panel(
        h + P(0, 0.082, -0.214),
        h + P(0, 0.082, -0.039),
        R,
        F,
        0.137,
        0.196,
        foot,
        metal,
        plate,
        0.948,
        0.402,
        16,
    )
    for i in sides:
        p = h + P(0.071 * i, 0.133, -0.153)
        panel(
            p,
            p + F * 0.219,
            R,
            Z,
            0.067,
            0.07,
            foot,
            metal,
            patch(171 + 51 * (i + 1) / 2, 1088, 41, 37),
            1,
            0.329,
            14,
        )
        for j in [0.106, 0.168]:
            a0 = p + F * j
            panel(
                a0, a0 + F * 0.011, R, Z, 0.069, 0.07, foot, steel, plate, 1, 0.329, 12
            )
    for i in range(3):
        p = h + P(0, 0.181 - 0.047 * i, -0.044 + 0.032 * i)
        panel(
            p - F * 0.039,
            p + F * 0.046,
            R,
            Z,
            0.142,
            0.065,
            foot,
            metal,
            plate,
            1,
            0.41,
            14,
        )
        for ss in sides:
            bead(p + R * ss * 0.138, 0.014, foot, rim)
    cable(h + P(s * 0.13, -0.079, 0.087), h + P(s * 0.137, -0.104, -0.172), foot, 6)
# Segmented shoulders and long forearm cuffs.
arms = {}
for s in sides:
    a = top + P(s * 0.372, 0, 0.041)
    k = P(s * 0.635, -0.055, 1.498)
    h = center - s * U * 0.389
    arms[s] = a, k, h
    upper = group(f"Arm.{s}")
    fore = group(f"Arm.{s}.Lower")
    for p, q, w, r in [(a, k, upper, 0.117), (k, h, fore, 0.108)]:
        d = (q - p).normalized()
        band(p, q, r, w, metal, 0.871, 16, plate)
        hoop(p.lerp(q, 0.182), d, r * 1.047, 0.036, w, 7)
        hoop(p.lerp(q, 0.766), d, r, 0.033, w, 8)
        x, y = axes(p, q)
        for i in range(7):
            offset = (x * cos(tau * i / 7) + y * sin(tau * i / 7)) * r
            tube(
                lambda t: p.lerp(q, t) + offset * (0.98 - 0.124 * t),
                0.005,
                w,
                steel,
                6,
                4,
            )
    oval(k, R * 0.126, -F * 0.109, Z * 0.115, metal, upper, 14, 7, tex(628, 418))
    band(k + R * s * 0.094, k + R * s * 0.143, 0.049, upper, steel)
    band(k + R * s * 0.124, k + R * s * 0.15, 0.029, upper, rim)
    for j in range(3):
        p = a + (k - a) * (0.092 * j)
        d = (k - a).normalized()
        r = 0.168 - 0.012 * j
        band(p - d * 0.061, p + d * 0.065, r, upper, metal, 0.954, 18)
        hoop(p + d * 0.064, d, r, 0.023, upper, 9 if j == 2 else 0)
    oval(
        a - d * 0.032,
        R * 0.173,
        -F * 0.174,
        Z * 0.151,
        metal,
        upper,
        19,
        10,
        tex(584, 239),
    )
    for j in range(3):
        i = (j - 1) * 0.073
        tube(
            lambda t: a + P(s * 0.153 * cos(t * pi), i, 0.146 * sin(t * pi) + 0.032),
            0.009,
            upper,
            steel,
            13,
            5,
        )
# A hollow riveted mask around an inset, split ember visor.
w = group("Head")
band(eye - Z * 0.144, eye + Z * 0.275, 0.099, w, metal, 0.904, 22)
band(eye - Z * 0.026, eye + Z * 0.251, 0.101, w, coke, 1.047, 22, chamber)
for z, r, h in [
    (0, 0.122, 0.032),
    (0.069, 0.116, 0.012),
    (0.155, 0.119, 0.018),
    (0.222, 0.118, 0.027),
    (0.245, 0.113, 0.019),
]:
    hoop(eye + Z * z, Z, r, h, w, 11 if h > 0.016 else 0)
for i in range(14):
    a = (i + 0.5) * tau / 14
    d = F * cos(a) + R * sin(a)
    for z1, z2 in [(0.005, 0.061), (0.156, 0.223)]:
        band(eye + d * 0.109 + Z * z1, eye + d * 0.111 + Z * z2, 0.012, w, steel, n=6)
    if abs(cos(a)) < 0.672 or cos(a) < 0:
        band(
            eye + d * 0.109 + Z * 0.055,
            eye + d * 0.111 + Z * 0.154,
            0.013,
            w,
            steel,
            n=6,
        )
        bead(eye + d * 0.124 + Z * 0.104, 0.008, w, rim)
panel(eye + Z * 0.248, eye + Z * 0.26, R, F, 0.108, 0.108, w, metal, plate, n=22)
ring(eye + Z * 0.26, R, F, w, 0.078, 0.004, rim, 21)
for s in sides:

    def glare(t):
        a = s * (0.091 + 0.736 * t)
        return eye + P(0.112 * sin(a), 0.112 * cos(a), 0.094 + 0.033 * t)

    tube(glare, lambda t: 0.012 + 0.004 * sin(pi * t), w, hot, 13, 7)
    tube(lambda t: glare(t) + Z * 0.023 + F * 0.004, 0.014, w, steel, 13, 7)
    tube(lambda t: glare(t) - Z * 0.022 + F * 0.003, 0.009, w, iron, 13, 6)
    for j in range(4):
        p = glare((j + 0.5) / 4) + F * 0.012
        band(p - Z * 0.017, p + Z * 0.016, 0.0046, w, steel, n=6)
    bead(glare(0.391) + F * 0.013, 0.007, w, glint)
    cable(eye + P(s * 0.106, -0.039, 0.15), eye + P(s * 0.122, -0.064, -0.067), w, 6)
panel(
    eye + P(0, 0.114, -0.011),
    eye + P(0, 0.124, 0.119),
    R,
    F,
    0.027,
    0.023,
    w,
    metal,
    cuff,
    0.496,
    0.353,
    9,
)
bead(eye + P(0, 0.135, 0.029), 0.011, w, rim)
# A single continuous silhouette from the slag lip to the exposed butt.
w = group("Hammer")
panel(
    center - U * 0.708, cap + U * 0.09, front, Vup, 0.039, 0.039, w, metal, cuff, n=16
)
for i in range(28):
    p = center + U * (-0.682 + 0.045 * i)
    ring(p, front, Vup, w, 0.039, 0.0047, steel, 11, 4)
panel(
    center - U * 0.737,
    center - U * 0.664,
    front,
    Vup,
    0.062,
    0.061,
    w,
    metal,
    cuff,
    0.91,
    0.421,
    n=13,
)
panel(
    cap - U * 0.129,
    cap + U * 0.119,
    front,
    Vup,
    0.107,
    0.206,
    w,
    metal,
    patch(81, 441, 32, 104),
    1,
    0.257,
    n=20,
)
panel(cap - U * 0.161, cap - U * 0.109, front, Vup, 0.069, 0.073, w, metal, plate, n=12)
panel(
    cap - U * 0.043,
    cap + U * 0.046,
    front,
    Vup,
    0.117,
    0.217,
    w,
    slag,
    coal,
    1,
    0.251,
    n=20,
)
panel(
    cap + U * 0.039,
    cap + U * 0.126,
    front,
    Vup,
    0.112,
    0.211,
    w,
    metal,
    patch(75, 409, 27, 59),
    1,
    0.236,
    n=20,
)
panel(
    cap - U * 0.092,
    cap + U * 0.044,
    front,
    Vup,
    0.118,
    0.218,
    group("Slag"),
    slag,
    coal,
    1,
    0.241,
    n=20,
)
for s in sides:
    for i in range(9):
        t = i / 8
        tube(
            lambda a: cap
            + front * 0.111 * s
            + Vup * ((t - 0.5) * 0.36 + 0.006 * cos(a * 24 + i))
            + U * (0.032 + 0.088 * a),
            lambda a: 0.0039 * (1 - 0.8 * a),
            w,
            red,
            7,
            4,
        )
for i in range(4):
    p = cap + U * 0.044 - Vup * 0.173 + front * ((i - 1.5) * 0.039)
    drip = group(f"Drop.{i}")
    d = 0.083 + 0.024 * sin(i * 4.38)
    tube(lambda t: p - Vup * d * t, 0.006, drip, hot, 8, 5)
    oval(p - Vup * d, R * 0.009, F * 0.009, Vup * 0.017, glint, drip, 8, 4)
# Curled fingers have three armored knuckles, separate grooves and nail plates.
for s in sides:
    p = center - s * U * 0.389
    hand = group(f"Hand.{s}")
    oval(
        p - front * 0.049 + Vup * 0.026,
        U * 0.111,
        front * 0.063,
        Vup * 0.085,
        metal,
        hand,
        14,
        9,
        tex(193, 446),
    )
    for j in range(4):
        o = p + U * ((j - 1.5) * 0.045)
        d = 0.081 - 0.006 * abs(j - 1.38)
        line = [
            o - front * 0.066 + Vup * 0.031,
            o - front * 0.024 + Vup * d,
            o + front * 0.05 + Vup * 0.054,
            o + front * 0.061 - Vup * 0.018,
            o + front * 0.027 - Vup * 0.055,
            o - front * 0.016 - Vup * 0.048,
        ]
        tube(lambda t: path(line, t), lambda t: 0.021 - 0.004 * t, hand, steel, 16, 7)
        for i in range(4):
            a, b = line[i], line[i + 1]
            band(a.lerp(b, 0.09), a.lerp(b, 0.887), 0.024, hand, metal, 0.926, 8)
            oval(b, U * 0.021, front * 0.021, Vup * 0.021, iron, hand, 8, 4)
            bead(b + U * 0.018 * s, 0.006, hand, bronze)
        band(line[3], line[4], 0.021, hand, steel, 0.778, 7)
    thumb = [
        p - front * 0.084 + U * s * 0.034,
        p - front * 0.073 + U * s * 0.095 - Vup * 0.028,
        p - front * 0.028 + U * s * 0.111 - Vup * 0.067,
        p + front * 0.012 + U * s * 0.069 - Vup * 0.07,
    ]
    tube(
        lambda t: path(thumb, t), lambda t: 0.036 - 0.014 * t, hand, metal, 12, 9, plate
    )
    for b in thumb[1:3]:
        oval(b, U * 0.029, front * 0.029, Vup * 0.031, iron, hand, 8, 5)
forge.finish("Kiln Thrall")
# A packed-slag strip grows during the tell. When the block reaches the
# ground its casting takes the weight for eleven frames before the pull.
az = atan2(U.dot(R), U.dot(F))
pitch = asin(U.z)


def basis(y, a):
    return Q(Z, y) @ Q(R, -a)


bind = basis(az, pitch).inverted()
landing = basis(0, -0.587) @ bind
support = min(
    (landing @ (p - center)).z
    for p, w in zip(forge.verts, forge.weights)
    if w == group("Hammer")
)
counts = dict(Idle=102, Move=42, Attack=78, Hit=22, Victory=80, Yield=70)


def pose(name, t, phase, key, beat):
    f = round(counts[name] * t)
    walk = name == "Move"
    wait = name == "Idle"
    raise_up = beat("Attack", 2 / 78, 32 / 78, 35 / 78, 49 / 78)
    land = beat("Attack", 35 / 78, 49 / 78, 60 / 78, 1)
    stick = beat("Attack", 49 / 78, 53 / 78, 56 / 78, 64 / 78)
    sag = beat("Attack", 0, 0.144, 0.175, 0.33)
    heatup = beat("Attack", 0.213, 0.431, 0.543, 0.615)
    pain = beat("Hit", 0, 0.187, 0.278, 0.697)
    shake = beat("Hit", 0.326, 0.616, 0.678, 1)
    triumph = beat("Victory", 0, 0.324, 0.776, 0.972)
    shout = beat("Victory", 0.22, 0.344, 0.427, 0.539) + beat(
        "Victory", 0.483, 0.606, 0.649, 0.798
    )
    kneel = beat("Yield", 0.039, 0.719)
    sink = beat("Yield", 0.562, 0.948)
    breathe = sin(phase) * wait
    shift = P(
        0.041 * walk * sin(phase) + 0.076 * kneel,
        0.326 * land
        - 0.041 * raise_up
        + 0.045 * walk * cos(phase * 2)
        - 0.066 * pain
        + 0.031 * shake
        - 0.086 * kneel,
        -0.036
        - 0.037 * walk * cos(phase * 2)
        - 0.326 * land
        - 0.043 * stick
        - 0.087 * sag
        - 0.039 * pain
        - 0.511 * kneel,
    )
    waist = Q(Z, 0.125 * walk * sin(phase) - 0.215 * raise_up + 0.11 * pain) @ Q(
        R, 0.124 * land + 0.143 * kneel
    )
    chest = Q(
        Z,
        0.26 * land
        - 0.163 * walk * sin(phase)
        - 0.131 * raise_up
        - 0.342 * pain
        + 0.182 * shake
        + 0.191 * kneel
        + 0.035 * breathe,
    ) @ Q(
        R,
        0.893 * land
        + 0.094 * stick
        - 0.136 * raise_up
        + 0.123 * sag
        - 0.171 * pain
        + 0.171 * shake
        - 0.068 * triumph
        + 0.322 * kneel
        + 0.175 * sink
        + 0.027 * breathe
        + 0.046 * walk * cos(phase * 2),
    )
    mid = waist.slerp(chest, 0.534)
    key("Root")
    key("Pelvis", waist, shift)
    middle = P(0, 0, 1.414)
    hinge = hip + shift + mid @ (middle - hip)
    upper = hinge + chest @ (top - middle)
    upper += Z * (0.013 * breathe + 0.034 * triumph + 0.026 * raise_up - 0.035 * sink)
    key("Chamber", mid, hinge - middle)
    key("Boiler", chest, upper - top)
    neck = upper + chest @ (eye - top)
    key(
        "Head",
        chest
        @ Q(
            Z,
            0.124 * sin(phase) * wait
            + 0.137 * raise_up
            + 0.296 * pain
            - 0.131 * walk * sin(phase),
        )
        @ Q(
            R,
            0.067
            - 0.262 * land
            + 0.11 * raise_up
            - 0.172 * shout
            + 0.432 * sink
            + 0.028 * wait * sin(2 * phase),
        ),
        neck - eye,
    )
    # On a heavy step the opposite boot slides backwards at constant speed.
    for s in sides:
        a, k, h = joints[s]
        p = hip + shift + waist @ (a - hip)
        goal = h.copy()
        if walk:
            u = (t + 0.5 * (s > 0)) % 1
            swing = max(0, (u - 0.628) / 0.372)
            goal += P(
                0.043 * s * sin(swing * pi),
                0.195 - 0.39 * min(1, u / 0.628) + 0.39 * ease(swing),
                0.123 * sin(swing * pi) ** 2,
            )
        q, v, extra = solve(a, k, h, p, goal, F + 0.284 * s * R)
        key(f"Leg.{s}", q, p - a + extra)
        key(f"Shin.{s}", v, p + extra + q @ (k - a) - k)
        key(f"Foot.{s}", Q(), goal - h)
    # Hold the world transform through contact even as the chains sag.
    pivot = center + P(
        -0.118 * walk * sin(phase) + 0.058 * breathe + 0.14 * pain - 0.122 * shake,
        0.061 * walk * cos(phase * 2)
        + 0.013 * breathe
        + 0.124 * pain
        + 0.026 * shake
        + 0.051 * triumph
        + 0.237 * kneel,
        0.046 * walk * cos(phase * 2)
        + 0.037 * breathe
        - 0.094 * sag
        + 0.164 * pain
        - 0.167 * shake
        + 0.388 * triumph
        + 0.243 * shout
        - 0.822 * kneel
        - 0.122 * sink,
    )
    if name == "Attack":
        # Interpolate across three absolute poses with a single acceleration arc.
        pivot = center + P(0, 0.028 * sag, -0.094 * sag)
        pivot += raise_up * (P(0, 0.526, 2.381) - center) + land * (
            P(0, 1.201, -support + 0.00016) - center
        )
        pivot += P(0, 0.062 * sin(pi * land), 0.143 * sin(pi * land))
    angle = (
        az
        + (0.067 - az) * raise_up
        - az * land
        - 0.184 * pain
        + 0.342 * walk * sin(phase)
        + 0.417 * triumph
    )
    tilt = (
        pitch
        + (1.761 - pitch) * raise_up
        + (-0.587 - pitch) * land
        - 0.056 * sag
        - 0.211 * pain
        + 0.141 * shake
        + 0.746 * triumph
        + 0.123 * shout
        - 0.28 * sink
        + 0.044 * breathe
        + 0.048 * walk * sin(phase)
    )
    prop = basis(angle, tilt) @ bind
    key("Hammer", prop, pivot - center)
    for i in range(4):
        n = f"Drop.{i}"
        b = rig.pose.bones[n]
        length = (0.862 + 0.271 * sin(phase * 2 + i * 1.72) + 0.781 * heatup) * (
            1 - 0.982 * land
        )
        b.scale = (min(1, length * 2), length, min(1, length * 2))
        b.keyframe_insert("scale", frame=f)
        key(n, Q(front, 0.163 * sin(phase * 2 + i) - 0.913 * raise_up))
    b = rig.pose.bones["Slag"]
    factor = 0.737 + 0.417 * heatup + 0.238 * shout + 0.031 * breathe
    b.scale = (factor, 1, factor)
    b.keyframe_insert("scale", frame=f)
    key("Slag")
    for s in sides:
        a, k, h = arms[s]
        target = pivot + prop @ (h - center)
        p = upper + chest @ (a - top)
        # Swing the elbows outside the opening between the furnaces.
        pole = P(s * 0.621, -0.423, -0.178 - 0.153 * raise_up)
        q, v, extra = solve(a, k, h, p, target, pole)
        assert extra.length < 0.00001, (name, f, s, extra.length)
        key(f"Arm.{s}", q, p - a + extra)
        key(f"Arm.{s}.Lower", v, p + extra + q @ (k - a) - k)
        key(f"Hand.{s}")


bake(rig, tuple(counts.values()), pose)
