"""Nett Ower, sleepless watch. Restore afterward-studio/nett_ower/model.glb."""

import sys, random, bpy, bmesh, json
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["nett_ower · fitted organs, hands and dress"]
rig = body.find_armature()
assert rig.name == "Nett Ower" and len(body.data.vertices) == 32088
bpy.data.objects.remove(bpy.data.objects["geometry_0"], do_unlink=True)
# Retain the fitted hand, brass frame and iron hoop. Replace projected
# shoulder organs and folded screens with independently moving structures.
m = bmesh.new()
m.from_mesh(body.data)
weights = m.verts.layers.deform.active
remove = []
for v in m.verts:
    group = body.vertex_groups[max(v[weights].keys(), key=v[weights].get)].name
    if group == "Lamp hoop":
        v.co.y = -0.501 + (v.co.y + 0.501) * 1.22
    elif group.startswith(("Hand.", "Thumb.", "Index.", "Middle.", "Ring.", "Little.")):
        pass
    else:
        remove.append(v)
bmesh.ops.delete(m, geom=remove, context="VERTS")
m.to_mesh(body.data)
m.free()
active = bpy.context.view_layer.objects
active.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
hip = V((0, 0, 0.889))
head = V((0.025, -0.189, 1.676))
hoop = V((-0.205, -0.521, 1.26))
flame = V((-0.203, -0.509, 0.909))
arms = [
    (V((-0.269, -0.034, 1.383)), V((-0.488, -0.247, 1.318)), V((-0.257, -0.475, 1.52))),
    (V((0.271, -0.027, 1.399)), V((0.369, -0.122, 1.081)), V((0.426, -0.244, 0.773))),
]
legs = {}
eyes = []


def joint(name, start, end, parent):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = start
    bone.tail = end
    bone.parent = bones[parent] if parent else None


joint("Root", hip - Z * 0.161, hip, None)
joint("Spine", hip, head - Z * 0.123, "Root")
joint("Head", head - Z * 0.093, head + Z * 0.104, "Spine")
for i, (a, e, h) in enumerate(arms):
    side = 2 * i - 1
    s = "." + str(side)
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, h, "Arm" + s)
    joint("Hand" + s, h, h + X * 0.057 if not i else h - Z * 0.128, "Forearm" + s)
    ankle = V((side * 0.135, side * 0.048, 0.125))
    start = hip + X * 0.107 * side
    knee = start.lerp(ankle, 0.55) - Y * 0.153
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
    joint(
        "Raised shoulder" + s,
        V((side * 0.118, 0, 1.316)),
        V((side * 0.323, 0, 1.573)),
        "Spine",
    )
    joint(
        "Elevated shoulder" + s,
        V((side * 0.323, 0, 1.573)),
        V((side * 0.325, 0, 1.939)),
        "Raised shoulder" + s,
    )
    joint(
        "Torn train" + s,
        V((side * 0.317, 0.066, 1.382)),
        V((side * 0.398, 0.13, 0.48)),
        "Raised shoulder" + s,
    )
    for j in range(3):
        # Every upper membrane revolves around its cornea's own transverse
        # axis. The far half closes on the same beat, rotating the other way.
        origin = V((side * (0.317 + 0.044 * j), 0.01, 1.888 - 0.146 * j + 0.018 * side))
        radius = 0.253 + 0.015 * j
        for reverse in [False, True]:
            normal = V(
                (side * (0.424 + 0.109 * j), 0.923 if reverse else -0.923, 0.0)
            ).normalized()
            axis = Z.cross(normal).normalized()
            name = ("Rear eyelid" if reverse else "Closing eyelid") + s + "." + str(j)
            joint(name, origin, origin + axis * 0.197, "Elevated shoulder" + s)
            eyes.append((name, side, j, reverse, origin, radius, normal, axis))
joint("Lamp hoop", hoop, flame, "Hand.-1")
joint("Wick", flame, flame + Z * 0.072, "Lamp hoop")
joint("Lamp flame", flame, flame + Z * 0.094, "Wick")
joint("Bell flask", V((-0.292, 0.284, 0.97)), V((-0.298, 0.303, 0.814)), "Spine")
bpy.ops.object.mode_set(mode="OBJECT")

b = portrait(rig)
rng = random.Random(447)
tau = 2 * pi
front = paint("Dunmire watch", folder / "march-concepts/nett_ower.webp")
back = paint("Watch from behind", folder / "march-back-paintings/nett_ower-rear.webp")
flesh = material("Cold palm", (0.213, 0.127, 0.102))
faint = material("Horn", (0.301, 0.208, 0.158))
night = material("Peat stain", (0.033, 0.019, 0.014))
hemp = material("Torn hemp", (0.194, 0.103, 0.055))
knot = material("Tarred yarn", (0.077, 0.04, 0.024))
wine = material("Wet madder", (0.11, 0.025, 0.02))
copper = material("Pitted copper", (0.304, 0.155, 0.060))
copper.metallic = 0.76
iron = material("Rust scale", (0.088, 0.048, 0.026))
iron.metallic = 0.69
wood = material("Oiled blackthorn", (0.076, 0.036, 0.018))
rim = material("Nacre rim", (0.246, 0.12, 0.073))
vein = material("Maroon vessels", (0.207, 0.051, 0.041))
nacre = material("Watch pearl", (0.254, 0.144, 0.093))
nacre.roughness = 0.24
moss = [
    material("Grey locks " + str(i), (0.081 * k, 0.053 * k, 0.041 * k))
    for i, k in enumerate((0.5, 0.8, 1.4, 2.2))
]


def shine(name, rgb, energy):
    mat = material(name, rgb)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
    bsdf.inputs["Emission Strength"].default_value = energy
    return mat


coal = shine("Amber haze", (0.78, 0.184, 0.023), 3.6)
gold = shine("Tallow glow", (1, 0.492, 0.102), 5.1)
honey = shine("Deep iris", (0.42, 0.167, 0.049), 0.92)
core = shine("Candle glint", (0.74, 0.456, 0.206), 0.86)


def surface(name, fn, n, m, mat, uvfn):
    o = b.grid(name, fn, n, m, mat)
    uv(o, lambda i: uvfn((i % (n + 1)) / n, (i // (n + 1)) / m))
    return o


def tube(fn, r, mat, n=18):
    b.tube("Binding", fn, r if callable(r) else lambda t: r, mat, n)


def ring(p, x, y, r, mat, n=24):
    tube(lambda u: p + x * cos(u * tau) + y * sin(u * tau), r, mat, n)


def form(p, r, mat, n=14):
    return b.grid(
        "Form",
        lambda u, v: p
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                r[2] * cos(pi * v),
            )
        ),
        n,
        n // 2,
        mat,
    )


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


def bind(v, weights):
    for i in [g.group for g in v.groups]:
        body.vertex_groups[i].remove([v.index])
    for name, w in weights.items():
        if w > 0:
            group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            group.add([v.index], w, "REPLACE")


# Pitch the chin up in the hollow between the two shoulders. The mouth and
# brow use the original landmark asymmetry, including the upward gaze.
b.bone = "Head"
local, right, forward, up, pts, skin = fit_face(
    folder, "nett_ower", rig, b, front, head, 0.064, -0.094, 2.27, False, 0.54, 0.0036
)
form(local(0, -0.024, 0.013), (0.086, 0.087, 0.121), moss[1], 28)
form(local(0, 0.009, -0.021), (0.071, 0.052, 0.081), skin, 22)
border = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]
lm = json.loads(
    (folder / "march-source-final/nett_ower/face-landmarks.json").read_text()
)


def brow(t, v):
    a = (t - 0.5) * pi
    return pts[border[round(t * 14)]].lerp(
        local(0.087 * sin(a), 0.085 * cos(a) - 0.029, 0.102 - 0.031 * abs(sin(a))), v
    ) + 0.007 * forward * sin(pi * v)


surface(
    "Forehead",
    brow,
    14,
    10,
    front,
    lambda u, v: (
        lm[border[round(u * 14)]][0],
        1 - lm[border[round(u * 14)]][1] + 0.015 * v,
    ),
)
for i in range(76):
    a = (i / 76) * tau
    phase = rng.uniform(0, tau)
    length = 0.139 + 0.089 * (1 - cos(a)) + 0.026 * sin(i)

    def hair(t):
        theta = a + 0.072 * sin(11 * t + phase)
        r = 0.098 * sin(min(1, t * 2.8) * pi / 2) + 0.006 * cos(21 * t + phase)
        z = 0.131 - 0.111 * ease(t / 0.39) - length * max(0, t - 0.255)
        if cos(a) > 0.63:
            z += 0.141 * t + 0.012 * sin(7 * t + i)
        return local(
            r * sin(theta) + 0.017 * t * t * sin(i),
            r * cos(theta) - 0.027 + 0.012 * sin(14 * t + phase),
            z,
        )

    tube(hair, lambda t: 0.0063 * (1 - 0.923 * t**2), rng.choice(moss), 27)
for side in (-1, 1):
    form(local(side * 0.079, 0.005, 0.007), (0.014, 0.018, 0.029), skin)
b.bone = "Spine"
form(head - Z * 0.162 + Y * 0.028, (0.072, 0.086, 0.157), skin, 18)
for j in range(4):

    def cowl(u, v):
        a = tau * u
        r = 0.081 + 0.018 * j + 0.011 * sin(9 * a + 1.7 * j) + 0.013 * cos(tau * v)
        return head + V(
            (
                r * sin(a),
                0.023 - r * cos(a),
                -0.132
                - 0.028 * j
                + 0.023 * sin(tau * v)
                + 0.018 * cos(3 * a + 1.6 * j),
            )
        )

    surface(
        "Cowl",
        cowl,
        38,
        9,
        front,
        lambda u, v: (
            0.516 + 0.037 * sin(tau * u),
            0.767 - 0.024 * j + 0.011 * cos(tau * v),
        ),
    )
for i in range(8):
    phase = i * 0.538
    tube(
        lambda t: head
        + V(
            (
                0.067 * sin(phase + 1.2 * t),
                -0.043 * cos(phase + 1.2 * t),
                -0.058 - 0.22 * t,
            )
        ),
        0.0045,
        knot,
        12,
    )

# Full boots, soles and puttees beneath the torn central gown.
for side in (-1, 1):
    suffix = "." + str(side)
    base = legs[suffix][2] - Z * 0.125
    b.bone = "Foot" + suffix

    def boot(t, v):
        z, w, l, off = [
            (0.0, 0.067, 0.141, -0.067),
            (0.025, 0.072, 0.147, -0.067),
            (0.061, 0.075, 0.149, -0.067),
            (0.089, 0.07, 0.133, -0.052),
            (0.124, 0.059, 0.089, -0.021),
            (0.158, 0.057, 0.07, 0),
            (0.208, 0.061, 0.069, 0),
        ][round(v * 6)]
        return base + V(
            (
                w * sin(t * tau) + 0.11 * side * (l * cos(t * tau) - off),
                off - l * cos(t * tau),
                z,
            )
        )

    surface(
        "Marsh boots",
        boot,
        37,
        6,
        front,
        lambda t, v: (0.497 + 0.076 * side + 0.021 * sin(t * tau), 0.051 + 0.092 * v),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix
    form(base + Z * 0.302, (0.068, 0.074, 0.208), night)
    for j in range(6):
        tube(
            lambda t: base
            + V(
                (
                    0.069 * sin(tau * t),
                    0.075 * cos(tau * t),
                    0.162 + 0.023 * j + 0.012 * sin(tau * t + j),
                )
            ),
            0.009,
            knot if j % 2 else wood,
            27,
        )
# Concentric layers have separate radii, irregular broken hems and their own
# horizontal registration to the two garments in the front and back art.
b.bone = "Spine"


def gown(a, v):
    w = 0.189 + 0.143 * v + 0.026 * cos(a * 11 + 3 * v) + 0.018 * sin(a * 17 + 2 * v)
    radius = 0.173 + 0.096 * v + 0.014 * sin(a * 13 - 2 * v)
    return V(
        (
            w * sin(a),
            0.02 - radius * cos(a),
            1.536 - 1.251 * v + 0.037 * v**3 * sin(19 * a),
        )
    )


for reverse, mat in [(False, front), (True, back)]:

    def skirt(u, v):
        return gown((u - 0.5) * pi + (pi if reverse else 0), v)

    surface(
        "Shroud",
        skirt,
        79,
        44,
        mat,
        lambda u, v: (0.5 + 0.333 * (u - 0.5), 0.741 - 0.612 * v),
    )
for side in (-1, 1):
    for i in range(5):
        a = side * (0.284 + i * 0.62)
        length = 0.77 + rng.random() * 0.203

        def flap(t, v):
            theta = a + (t - 0.5) * 0.776
            p = gown(theta, 0.043 + v * length)
            return (
                p
                + V((sin(theta), -cos(theta), 0))
                * (0.017 + 0.009 * i + 0.009 * sin(19 * t + v))
                + Z * (0.062 * sin(9 * t + i) * v**5 + 0.019 * cos(24 * t) * v**4)
            )

        mat = front if i < 3 else back
        u0 = (
            0.5 + side * (0.041 + i * 0.038)
            if i < 3
            else 0.5 - side * (0.036 + (4 - i) * 0.049)
        )
        surface(
            "Tattered leaf",
            flap,
            23,
            27,
            mat,
            lambda u, v: (u0 + 0.074 * (u - 0.5), 0.696 - 0.559 * v),
        )
        tube(lambda u: flap(u, 0.99), 0.003, hemp if i % 2 else knot, 29)
        for j in range(6):
            p = flap(rng.random(), 1)
            length2 = rng.uniform(0.016, 0.068)
            tube(
                lambda t: p - Z * t * length2 + X * 0.006 * sin(8 * t),
                lambda t: 0.003 * (1 - t * 0.86),
                rng.choice([hemp, night, knot]),
                6,
            )
for j in range(4):

    def collar(t, v):
        a = tau * t
        q = 0.145 + 0.016 * j + 0.017 * cos(tau * v)
        return V(
            (
                q * sin(a),
                -0.09 - q * cos(a),
                1.51
                - 0.038 * j
                + 0.023 * sin(v * tau)
                + 0.017 * cos(5 * a + j)
                - 0.071 * cos(a),
            )
        )

    surface(
        "Netted throat",
        collar,
        47,
        9,
        front,
        lambda u, v: (0.504 + 0.043 * sin(tau * u), 0.737 + 0.011 * cos(tau * v)),
    )
for rev in [False, True]:

    def sling(t, v):
        return gown(
            (0.946 - 1.829 * v + 0.147 * (t - 0.5)) * (-1 if rev else 1)
            + (pi if rev else 0),
            0.05 + 0.49 * v,
        ) + Y * (0.091 if rev else -0.092)

    surface(
        "Crossbelt",
        sling,
        7,
        34,
        back,
        lambda t, v: (0.565 - 0.173 * v + 0.017 * (t - 0.5), 0.839 - 0.284 * v),
    )
    for x in [0, 1]:
        tube(lambda u: sling(x, u), 0.0041, wood, 34)
    for j in range(10):
        form(
            sling(0.5, 0.067 + 0.086 * j) + Y * (0.005 if rev else -0.005),
            (0.005, 0.005, 0.005),
            copper,
            8,
        )
# Fine loops across the harness, including the chain carrying the rear flask.
for side in [-1, 1]:
    for i in range(6):
        a = V((side * (0.039 + 0.017 * i), -0.262, 1.45 - 0.041 * i))
        c = V((side * (0.208 + 0.013 * i), -0.174, 1.514 - 0.046 * i))
        tube(
            lambda u: a.lerp(c, u) - Z * 0.155 * sin(pi * u) - Y * 0.09 * sin(pi * u),
            0.0026,
            hemp if i % 2 else knot,
            25,
        )
b.bone = "Bell flask"
flask = V((-0.216, 0.306, 0.828))
tube(lambda u: V((-0.254, 0.269, 1.021)).lerp(flask, u), 0.009, knot)
form(flask, (0.057, 0.054, 0.066), iron, 20)
for h, w in [(0.053, 0.029), (0.006, 0.056), (-0.009, 0.055), (-0.057, 0.023)]:
    ring(flask + Z * h, X * w, Y * w, 0.0038, copper)

# Raised shoulders. Front and reverse have different fitted cloth patterns.
for side in [-1, 1]:
    s = "." + str(side)
    b.bone = "Raised shoulder" + s
    form(V((side * 0.242, 0, 1.493)), (0.213, 0.207, 0.206), knot, 24)
    b.bone = "Elevated shoulder" + s
    center = V((side * 0.355, 0.015, 1.703 + 0.018 * side))
    for rear, mat in [(False, front), (True, back)]:

        def hump(u, v):
            a = pi * (u - 0.5) + (pi if rear else 0)
            phi = pi * (v - 0.5)
            return center + V(
                (
                    0.276 * sin(a) * cos(phi),
                    -0.231 * cos(a) * cos(phi),
                    0.322 * sin(phi),
                )
            )

        surface(
            "Shrouded shoulder",
            hump,
            42,
            25,
            mat,
            lambda u, v: (
                0.5 + side * (-1 if rear else 1) * 0.198 + 0.173 * sin(pi * (u - 0.5)),
                0.653 + 0.329 * v,
            ),
        )
    for rib in range(5):

        def skinfold(u, v):
            a = side * (1.283 + 0.121 * rib + 0.145 * u + 0.056 * sin(v * 13 + rib))
            phi = 1.062 - 1.42 * v
            return center + V(
                (
                    0.283 * sin(a) * cos(phi),
                    -0.225 * cos(a) * cos(phi),
                    0.321 * sin(phi),
                )
            )

        surface(
            "Withers",
            skinfold,
            8,
            31,
            back,
            lambda u, v: (
                0.5 - side * (0.191 + 0.023 * rib + 0.023 * u),
                0.903 - 0.229 * v,
            ),
        )
        tube(lambda t: skinfold(0, t), 0.0037, rim if rib % 2 else knot, 31)
    # Broad irregular shoulder drapery hangs free of the central skirt.
    for j in range(8):
        theta = side * (0.016 + 0.421 * j)
        length = 0.694 + rng.uniform(0.32, 0.69)
        b.bone = "Torn train" + s

        def fall(u, v):
            a = theta + (u - 0.5) * 0.646
            r = 0.273 + 0.022 * sin(11 * u + j + 0.7 * v) + 0.053 * v
            x = side * 0.35 + r * sin(a)
            y = 0.014 - (r - 0.018) * cos(a)
            z = (
                1.596
                - length * v
                + 0.033 * cos(8 * u + j) * v
                + 0.05 * sin(17 * u + j) * v**4
            )
            return V((x, y, z))

        mat = front if j < 4 else back
        ux = (
            0.5 + side * (0.151 + 0.033 * j)
            if j < 4
            else 0.5 - side * (0.16 + 0.029 * (7 - j))
        )
        surface(
            "Shredded sleeve",
            fall,
            13,
            25,
            mat,
            lambda u, v: (ux + 0.043 * (u - 0.5), 0.724 - 0.599 * v),
        )
        tube(lambda t: fall(0, t), 0.0045, wine if j % 2 else knot, 24)
        for l in range(4):
            p = fall(rng.random(), 1)
            reach = min(p.z - 0.132, rng.uniform(0.018, 0.067))
            tube(
                lambda t: p - Z * (t * reach) + X * 0.005 * sin(9 * t + l),
                lambda t: 0.00275 * (1 - 0.8 * t),
                rng.choice([wine, night, hemp]),
                6,
            )
    # Eroded overlapping hood below the globes.
    b.bone = "Elevated shoulder" + s
    for k in [0, 1]:

        def veil(u, v):
            a = side * (3.78 * u - 0.39)
            r = 0.256 + 0.012 * k + 0.081 * v + 0.011 * cos(48 * u + 4 * v)
            return center + V(
                (
                    r * sin(a),
                    -r * cos(a),
                    -0.059
                    - 0.361 * v
                    + 0.099 * sin(7 * u + k) * v
                    + 0.022 * sin(39 * u + k),
                )
            )

        surface(
            "Fringed mantle",
            veil,
            61,
            15,
            back if k else front,
            lambda u, v: (
                0.5 + side * (0.169 + 0.104 * sin(pi * u) + 0.014 * u),
                0.788 - 0.218 * v,
            ),
        )
        tube(lambda t: veil(t, 1), 0.0041, knot, 58)
        for l in range(23):
            p = veil((l + 0.4) / 23, 1)
            reach = 0.042 + 0.032 * sin(1.46 * l)
            tube(
                lambda t: p - Z * t * reach + Y * 0.004 * sin(9 * t + l),
                lambda t: 0.0026 * (1 - 0.71 * t),
                [hemp, night, knot][l % 3],
                7,
            )
# A thin nacre membrane rides just over the recessed globe. Its fold moves
# through the aperture while the lower rim and the iris stay on the shoulder.
lids = []
for mat, nm in [(front, "Lid pigment"), (back, "Reverse lid pigment")]:
    lid = mat.copy()
    lid.name = nm
    node = lid.node_tree.nodes.get("Principled BSDF")
    node.inputs["Alpha"].default_value = 0.836
    node.inputs["Roughness"].default_value = 0.377
    lid.surface_render_method = "BLENDED"
    lids.append(lid)
for name, side, j, reverse, origin, radius, normal, axis in eyes:
    b.bone = "Elevated shoulder." + str(side)

    def shell(t, phi, height=0):
        a = (t - 0.5) * 1.847
        return origin + (
            axis * sin(a) + normal * (cos(phi) * cos(a)) + Z * (sin(phi) * cos(a))
        ) * (radius + height)

    def span(t):
        return 0.017 + 0.141 * max(0, sin(pi * t)) ** 0.62

    b.grid("Pearl lens", lambda u, v: shell(u, (2 * v - 1) * span(u)), 34, 12, nacre)
    for r, d, mat in [
        (0.031, 0.001, rim),
        (0.028, 0.002, honey),
        (0.017, 0.003, core),
        (0.007, 0.004, moss[1]),
    ]:
        b.grid(
            "Clouded glint",
            lambda u, v: shell(
                0.5 + v * r * cos(tau * u) / (radius * 1.847),
                v * r * sin(tau * u) / radius,
                d,
            ),
            19,
            6,
            mat,
        )
    pigment = back if reverse else front
    base_u = 0.5 + side * (-1 if reverse else 1) * (0.178 + j * 0.042)
    base_v = 0.921 - 0.057 * j
    surface(
        "Underfold",
        lambda t, v: shell(t, -span(t) - v * 0.293, 0.006),
        30,
        9,
        pigment,
        lambda t, v: (base_u + 0.119 * (t - 0.5), base_v - 0.032 - 0.034 * v),
    )
    tube(lambda t: shell(t, -span(t), 0.011), 0.0059, rim, 36)
    b.bone = name
    surface(
        "Translucent lid",
        lambda t, v: shell(t, span(t) + v * 0.343, 0.012),
        39,
        13,
        lids[int(reverse)],
        lambda t, v: (base_u + 0.124 * (t - 0.5), base_v + 0.011 + 0.04 * v),
    )
    tube(
        lambda t: shell(t, span(t), 0.015),
        lambda t: 0.005 + 0.004 * sin(pi * t),
        rim,
        37,
    )
    tube(lambda t: shell(t, span(t) + 0.069, 0.014), 0.0026, hemp, 35)
    for i in range(7):
        root = 0.07 + 0.137 * i
        drift = rng.uniform(-0.046, 0.046)
        tube(
            lambda t: shell(
                root + drift * t + 0.009 * sin(12 * t + i),
                span(root) + 0.047 + 0.249 * t,
                0.0145,
            ),
            lambda t: 0.0015 * (1 - 0.65 * t),
            vein,
            8,
        )

# The watch hand is backed by a bent forearm under two layers of torn wool.
for i, (a, e, h) in enumerate(arms):
    side = i * 2 - 1
    s = "." + str(side)
    b.bone = "Arm" + s
    form(e, (0.077, 0.079, 0.072), wine)
    for start, end, w0, w1, bone in [
        (a, e, 0.095, 0.079, "Arm"),
        (e, h, 0.082, 0.044, "Forearm"),
    ]:
        b.bone = bone + s
        d = (end - start).normalized()
        x = d.cross(Y).normalized()
        y = x.cross(d)

        def sleeve(u, v):
            angle = tau * u
            rad = (w0 * (1 - v) + w1 * v) * (
                1 + 0.079 * cos(25 * v + sin(angle * 3)) + 0.046 * sin(6 * angle)
            )
            return start.lerp(end, v) + (x * sin(angle) + y * cos(angle)) * rad

        surface(
            "Folded wool",
            sleeve,
            35,
            27,
            front,
            lambda u, v: (0.5 + side * 0.199 + 0.025 * sin(tau * u), 0.682 - 0.129 * v),
        )
        for v in (0.807, 0.877, 0.941, 0.987):
            tube(lambda t: sleeve(t, v), 0.005, knot if v < 0.9 else hemp, 27)
        b.grid("Cuff", lambda t, v: sleeve(t, 1).lerp(end, v), 32, 5, wine)
    b.bone = "Hand" + s
    if i:
        form(h - Z * 0.053, (0.044, 0.034, 0.074), flesh, 20)
        for j in range(4):
            p = h + V((0.023 * (j - 1.5), 0, -0.087))

            def digit(t):
                return p + V(
                    (
                        (j - 1.5) * 0.005 * sin(t * pi),
                        -0.016 * sin(t * pi) + 0.031 * t**2,
                        -(0.119 - 0.014 * abs(j - 1.3)) * t,
                    )
                )

            tube(digit, lambda t: 0.0118 * (1 - 0.42 * t), flesh, 18)
            form(digit(0.976), (0.007, 0.007, 0.008), flesh, 8)
            form(digit(0.925) - Y * 0.007, (0.004, 0.002, 0.007), faint, 8)
        tube(
            lambda u: h
            + V(
                (-0.025 - 0.047 * sin(1.9 * u), -0.014 - 0.027 * u, -0.027 - 0.092 * u)
            ),
            lambda u: 0.016 - 0.008 * u,
            flesh,
            16,
        )
    else:
        form(h + V((0.025, -0.008, -0.006)), (0.049, 0.039, 0.048), flesh, 20)
        for j in range(4):
            p = h + V((0.029, -0.015, 0.021 - 0.019 * j))

            def finger(t):
                return p + V((0.044 * t, -0.049 * sin(pi * t), -0.013 * t))

            tube(finger, lambda t: 0.011 - 0.0024 * t, flesh, 15)
            form(finger(0.913), (0.01, 0.009, 0.009), flesh, 9)
        tube(
            lambda t: h
            + V((0.019 + 0.044 * t, -0.014 * sin(pi * t), 0.029 - 0.027 * t)),
            lambda t: 0.012 - 0.003 * t,
            flesh,
            18,
        )
# Extend the original lamp hoop up to the fist and add the glass rails,
# stepped chimney and a separately animated flame.
b.bone = "Hand.-1"
tube(lambda t: hoop + V((0.001, 0.009, 0.333)) * t, 0.013, wood, 16)
for i in range(5):
    ring(hoop + Z * (0.078 * i) + Y * 0.008, X * 0.016, Y * 0.016, 0.0038, copper, 14)
form(hoop + V((0, 0.009, 0.347)), (0.024, 0.025, 0.031), iron)
b.bone = "Lamp hoop"
for h, r in [
    (0.848, 0.081),
    (0.874, 0.085),
    (0.9, 0.076),
    (1.023, 0.083),
    (1.057, 0.083),
    (1.116, 0.032),
]:
    ring(
        V((-0.203, -0.506, h)),
        X * r,
        Y * r,
        0.0052,
        copper if h in (0.874, 1.057) else iron,
        28,
    )
for i in range(8):
    t = tau * i / 8
    tube(
        lambda u: V(
            (-0.203 + 0.079 * cos(t), -0.506 + 0.079 * sin(t), 0.868 + 0.183 * u)
        ),
        0.0049,
        iron,
        8,
    )
b.grid(
    "Vent cap",
    lambda t, v: V((-0.203, -0.506, 1.052 + v * 0.071))
    + (X * cos(tau * t) + Y * sin(tau * t)) * (0.086 - 0.066 * v),
    28,
    7,
    iron,
)
form(flame - 0.022 * Z, (0.041, 0.04, 0.024), copper)


# Aged horn panes let the moving taper show between lead rails.
# Heat gathers above the burner. Thin broken seams pick up the light
# below the vent cap even at the lowest gallery exposure.
def pane(label, rgb, power, alpha):
    mat = shine(label, rgb, power)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Roughness"].default_value = 0.246
    mat.surface_render_method = "BLENDED"
    return mat


reflection = pane("Lit brass", (0.79, 0.287, 0.05), 1.28, 1)
horn = pane("Lantern horn", (0.98, 0.331, 0.037), 1.37, 0.21)
rose = pane("Burner", (0.98, 0.178, 0.014), 1.62, 0.46)
o = flame + Y * 0.003
for i in range(8):
    a = i * tau / 8
    n = X * cos(a) + Y * sin(a)
    left = X * cos(a + tau / 8) + Y * sin(a + tau / 8)
    for j in range(2):
        b.grid(
            "Horn window",
            lambda u, v: o
            + n.lerp(left, u) * 0.077
            + Z * (-0.008 + 0.122 * (0.22 * j + v * (0.22 if j == 0 else 0.78))),
            5,
            4,
            rose if j == 0 else horn,
        )
    tube(
        lambda t: o + n * 0.079 + Z * (-0.007 + t * 0.119) + (left - n) * 0.005,
        lambda t: 0.0016 * sin(pi * t) + 0.0003,
        reflection,
        10,
    )
    for j in range(3):
        t = (j + 1) * 0.25
        form(
            o + n.lerp(left, t) * 0.081 + Z * 0.13, (0.003, 0.003, 0.005), reflection, 8
        )
for z in (0.897, 1.029):
    ring(V((-0.203, -0.506, z)), X * 0.078, Y * 0.078, 0.002, reflection, 36)

b.bone = "Lamp flame"
form(flame + Z * 0.038, (0.028, 0.028, 0.055), coal, 16)
tube(
    lambda t: flame + Z * 0.119 * t + X * 0.009 * sin(8 * t) - Y * 0.017,
    lambda t: 0.016 * (1 - t**2) + 0.0008,
    gold,
    15,
)
first = len(body.data.vertices)
finish(body, rig, None)
# The heavy undergarment follows the waist, not the abrupt turn of the face.
for v in body.data.vertices:
    if v.index < first or not any(
        g.group == body.vertex_groups["Spine"].index for g in v.groups
    ):
        continue
    f = ease((v.co.z - 0.651) / 0.606)
    bind(v, {"Spine": f, "Root": 1 - f})

counts = dict(Idle=112, Move=36, Attack=64, Hit=19, Victory=72, Yield=54)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    drift = sin(p) * (name == "Idle")
    watch = beat("Idle", 0.09, 0.33, 0.41, 0.77)
    wind = beat("Attack", 0.015, 0.302, 0.37, 0.522)
    strike = beat("Attack", 0.337, 0.513, 0.563, 0.807)
    spill = beat("Attack", 0.476, 0.657, 0.69, 0.994)
    step = beat("Attack", 0.295, 0.48, 0.61, 0.932)
    bruise = beat("Hit", 0, 0.143, 0.231, 0.816)
    rattle = beat("Hit", 0.151, 0.416, 0.47, 0.96)
    search = beat("Victory", 0.02, 0.37, 0.45, 0.85)
    rise = beat("Victory", 0.19, 0.691)
    bow = beat("Yield", 0.04, 0.742)
    over = beat("Yield", 0.31, 0.942)
    lean = (
        0.015 * drift
        - 0.136 * wind
        + 0.183 * strike
        - 0.131 * bruise
        + 0.233 * bow
        - 0.08 * rise
    )
    yaw = (
        0.063 * stride
        + 0.051 * drift
        - 0.273 * wind
        + 0.288 * strike
        + 0.145 * bruise
        + 0.282 * search
        - 0.169 * rise
    )
    shift = (
        X * (0.041 * stride - 0.036 * step + 0.028 * bruise)
        + Y * (0.083 * wind - 0.168 * strike + 0.092 * bruise)
        + Z
        * (
            0.013 * drift
            - 0.019 * stride**2
            - 0.034 * wind
            - 0.058 * bruise
            - 0.108 * bow
            + 0.021 * rise
        )
    )
    spine = Q(X, lean) @ Q(Z, yaw) @ Q(Y, 0.077 * rattle + 0.032 * search)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.68 * yaw
            + 0.281 * watch
            + 0.158 * stride
            + 0.265 * search
            - 0.137 * rise,
        )
        @ Q(
            X,
            0.034 * drift
            - 0.17 * wind
            + 0.165 * strike
            + 0.148 * spill
            - 0.165 * bruise
            - 0.154 * rise
            + 0.299 * over,
        ),
    )
    arm = Q(
        X,
        -0.322 * strike
        + 0.189 * wind
        + 0.167 * bruise
        - 0.174 * search
        + 0.051 * stride,
    ) @ Q(Y, 0.148 * wind + 0.212 * strike + 0.13 * rise)
    elbow = Q(
        X,
        0.309 * strike
        - 0.275 * wind
        - 0.168 * rise
        + 0.249 * bow
        - 0.126 * rattle
        + 0.046 * drift,
    ) @ Q(Z, -0.125 * wind + 0.195 * strike - 0.119 * search)
    grip = Q(Z, 0.113 * drift - 0.256 * rise - 0.141 * wind) @ Q(
        X, 0.138 * bruise + 0.156 * bow - 0.147 * strike
    )
    key("Arm.-1", arm)
    key("Forearm.-1", elbow)
    key("Hand.-1", grip)
    key(
        "Arm.1",
        Q(
            X,
            0.178 * stride
            - 0.248 * wind
            - 0.29 * strike
            + 0.268 * bruise
            - 0.104 * rise
            - 0.085 * over,
        )
        @ Q(Y, -0.414 * wind - 0.281 * strike - 0.173 * rattle - 0.196 * search),
    )
    key(
        "Forearm.1",
        Q(
            X,
            -0.163 * stride
            - 0.181 * wind
            - 0.658 * strike
            - 0.155 * rattle
            - 0.281 * rise
            + 0.063 * bow,
        ),
    )
    key(
        "Hand.1",
        Q(
            Y,
            0.053 * drift
            + 0.25 * wind
            - 0.515 * strike
            + 0.278 * spill
            + 0.221 * rattle
            - 0.141 * bow,
        ),
    )
    # Swing the lamp about the iron grip and pulse the flame on the opening
    # of the six shoulder eyes.
    sway = (
        0.152 * drift
        + 0.239 * stride
        - 0.262 * wind
        + 0.424 * strike
        - 0.681 * spill
        + 0.349 * bruise
        - 0.398 * rattle
        - 0.12 * bow
        - 0.239 * search
    )
    key(
        "Lamp hoop",
        (spine @ arm @ elbow @ grip).inverted()
        @ Q(X, sway)
        @ Q(Y, 0.089 * watch + 0.13 * strike + 0.094 * stride),
    )
    pulse = (
        0.044 * sin(11 * p)
        + 0.076 * sin(7 * p)
        + 0.571 * strike
        + 0.291 * spill
        + 0.147 * search
        - 0.591 * over
    )
    key("Lamp flame", Q(X, 0.095 * sin(9 * p) - 0.188 * strike + 0.21 * spill))
    wick = rig.pose.bones["Lamp flame"]
    wick.scale = V((1 + pulse * 0.57, 1 + pulse, 1 + pulse * 0.57))
    wick.keyframe_insert("scale", frame=round(t * counts[name]))
    key(
        "Bell flask",
        spine.inverted()
        @ Q(
            X,
            0.107 * drift
            - 0.267 * stride
            - 0.162 * wind
            + 0.414 * strike
            - 0.264 * spill
            + 0.177 * rattle,
        ),
    )
    for s, (a, k, h) in legs.items():
        side = int(s[1:])
        elevated = Q(
            Y,
            side
            * (
                0.041 * drift
                - 0.103 * wind
                + 0.048 * strike
                + 0.081 * bruise
                - 0.114 * rise
                + 0.154 * over
            ),
        ) @ Q(X, 0.043 * stride * side + 0.077 * wind - 0.05 * strike)
        key("Raised shoulder" + s, elevated)
        key(
            "Elevated shoulder" + s,
            Q(
                X,
                0.065 * drift
                + 0.097 * strike
                + 0.086 * bruise
                - 0.116 * rise
                + 0.179 * bow,
            )
            @ Q(Z, side * (0.137 * wind - 0.129 * strike + 0.156 * search)),
        )
        key(
            "Torn train" + s,
            (spine @ elevated).inverted()
            @ Q(
                X,
                0.083 * stride * side
                + 0.046 * wind
                - 0.083 * strike
                + 0.035 * spill
                + 0.046 * bruise,
            )
            @ Q(Y, -side * (0.045 * wind + 0.046 * strike + 0.029 * bow))
            @ Q(Z, 0.246 * yaw),
        )
        lead = step if side < 0 else 0
        lift = 0.073 * max(0, side * stride) ** 2 + 0.216 * lead * (1 - lead)
        d = h + Y * (side * 0.127 * cos(p) * walk - 0.177 * lead) + Z * lift - shift - a
        unit = d.normalized()
        femur = k - a
        calf = h - k
        ext = unit * max(0, d.length - femur.length - calf.length + 0.0001)
        d -= ext
        plane = (femur - unit * femur.dot(unit)).normalized()
        along = (femur.length_squared - calf.length_squared + d.length_squared) / (
            2 * d.length
        )
        bend = (
            unit * along + plane * max(0, femur.length_squared - along * along) ** 0.5
        )
        top = femur.rotation_difference(bend)
        shin = calf.rotation_difference(d - bend)
        key("Thigh" + s, top, ext)
        key("Shin" + s, top.inverted() @ shin)
        key("Foot" + s, shin.inverted())
    for bone, side, j, reverse, origin, radius, normal, axis in eyes:
        order = 2 * j + (1 if side > 0 else 0)
        delay = 0.127 * order
        a = 0.045 + 0.048 * order
        closed = beat(
            "Idle", 0.066 + delay, 0.109 + delay, 0.128 + delay, 0.201 + delay
        )
        closed += beat(
            "Move", 0.035 + delay, 0.094 + delay, 0.133 + delay, 0.218 + delay
        )
        closed += beat(
            "Attack", a, a + 0.077, 0.363 + 0.019 * order, 0.441 + 0.021 * order
        )
        closed += beat(
            "Hit",
            0.031 * order,
            0.142 + 0.031 * order,
            0.319 + 0.05 * order,
            0.539 + 0.052 * order,
        )
        closed += beat(
            "Victory",
            0.37 + delay * 0.666,
            0.429 + delay * 0.666,
            0.444 + delay * 0.666,
            0.506 + delay * 0.666,
        )
        closed += beat(
            "Yield", 0.051 + delay, 0.106 + delay, 0.147 + delay, 0.211 + delay
        )
        key(bone, Q(axis, 0.331 * closed))


bake(rig, tuple(counts.values()), pose)
