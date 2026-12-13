"""Mist Hare, a blank impression of the Veil Coast.
blender -t 1 -b -P misthare.py -- mist-hare-authored.glb /tmp/mist_hare/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
source, dest = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert source.resolve() != dest.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
import harbor_mesh as h
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    paint,
    material,
    path,
    profile,
    ease,
    solve,
    joint,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
rig = h.rig = bpy.data.objects["Mist Hare"]
assert len(bpy.data.objects["Continuous articulated leg.0.0"].data.vertices) == 9026
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(70381)
rf = rng.uniform
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for b in list(bones):
    if b.name not in ("body", "shadow"):
        bones.remove(b)
root = V((0, 0.104, 0.697))
neck = V((0, -0.269, 0.746))
head = V((0, -0.499, 0.987))
tail = V((0, 0.537, 0.753))
shadow = V((0.368, 0.652, 0.047))
for name, fresh, p in [("body", "Root", root), ("shadow", "Outline", shadow)]:
    b = bones[name]
    b.parent = None
    b.name = fresh
    b.head = p
    b.tail = p + Z * 0.14
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.244 - Z * 0.06, "Neck")
joint("Jaw", head + F * 0.069 - Z * 0.08, head + F * 0.231 - Z * 0.117, "Head")
joint("Tail", tail, tail + Y * 0.214 + Z * 0.102, "Root")
sides = (-1, 1)
eyes = {}
ears = {}
legs = {}
for side in sides:
    k = f".{side}"
    eyes[side] = head + V((side * 0.128, -0.108, 0.012))
    joint("Blink" + k, eyes[side], eyes[side] + Z * 0.039, "Head")
    # One leaf stands high. The other is bent down across the spine.
    a = head + V((side * 0.083, 0.038, 0.098))
    b = a + V((side * 0.114, 0.146, 0.241 if side > 0 else 0.126))
    c = b + V((side * 0.093, 0.176, 0.154 if side > 0 else 0.092))
    d = c + V((side * 0.117, 0.206, 0.056 if side > 0 else -0.067))
    ears[side] = (a, b, c, d)
    joint("Ear" + k, a, b, "Head")
    joint("Fold" + k, b, c, "Ear" + k)
    joint("Leaf" + k, c, d, "Fold" + k)
    for front in (True, False):
        if front:
            a = V((side * 0.146, -0.245, 0.719))
            b = V((side * 0.179, -0.112, 0.433))
            c = V((side * 0.178, -0.352 - side * 0.042, 0.096))
        else:
            a = V((side * 0.152, 0.345, 0.755))
            b = V((side * 0.186, 0.192, 0.498))
            c = V((side * 0.198, 0.556 - side * 0.042, 0.314))
        label = ("Fore" if front else "Hind") + k
        d = c if front else V((side * 0.207, 0.328 - side * 0.072, 0.092))
        legs[label] = (a, b, c, d, side, front)
        joint(label, a, b, "Root")
        joint(label + ".Lower", b, c, label)
        if not front:
            joint(label + ".Hock", c, d, label + ".Lower")
        joint(
            label + ".Foot",
            d,
            d + F * 0.174 - Z * 0.059,
            label + (".Lower" if front else ".Hock"),
        )
bpy.ops.object.mode_set(mode="OBJECT")
art = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/fog_imprinters/mist-hare-v1.png"
)
coat = h.front = paint("Veil haunch", art)


def tex(x, y):
    return (x / 845, 1 - y / 563.33)


def veil(m, alpha, light=None, power=0.09, rough=0.612):
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    if alpha < 1:
        m.surface_render_method = "BLENDED"
        b.inputs["Alpha"].default_value = alpha
    if light:
        b.inputs["Emission Color"].default_value = (*light, 1)
        b.inputs["Emission Strength"].default_value = power
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.151
    return m


def tint(name, rgb, alpha=1, power=0, rough=0.603):
    m = material(name, rgb)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    return veil(m, alpha, rgb if power else None, power, rough)


def wash(name, alpha, light=None, power=0.11):
    m = coat.copy()
    m.name = name
    return veil(m, alpha, light, power)


mist = wash("Marbled veil", 0.49, (0.039, 0.151, 0.246), 0.14)
cheek = wash("Moonlit face", 0.828, (0.045, 0.136, 0.217), 0.098)
pad = wash("Guard hairs", 0.686, (0.029, 0.103, 0.208), 0.143)
folded = wash("Salt paper", 0.956)
turn = wash("Fold reverse", 0.871)
veil(coat, 0.617, (0.032, 0.117, 0.196), 0.151)
midnight = tint("Ink blue", (0.017, 0.038, 0.064), 0.561)
slate = tint("Soft slate", (0.071, 0.126, 0.164), 0.616)
blue = tint("Tidal blue", (0.042, 0.158, 0.299), 0.371, 0.098)
fog = tint("Gossamer", (0.236, 0.439, 0.568), 0.328, 0.191)
halo = tint("Cold thread", (0.436, 0.674, 0.827), 0.57, 0.42)
white = tint("Luminous tips", (0.64, 0.787, 0.919), 0.826, 0.61)
cream = tint("Faded size", (0.539, 0.477, 0.381), 0.827, 0.103)
straw = tint("Tarnished edge", (0.227, 0.158, 0.106), 0.931)
smoke = tint("Evening paper", (0.061, 0.082, 0.097), 0.846)
claw = tint("Moonstone", (0.341, 0.337, 0.286), 0.791)
nosecolor = tint("Leather", (0.054, 0.033, 0.034), 0.934, 0, 0.33)
onyx = tint("Eye socket", (0.011, 0.017, 0.027))
iris = tint("Milky iris", (0.112, 0.312, 0.479), 1, 0.397, 0.252)
eye = tint("Clear pupil", (0.35, 0.617, 0.731), 1, 0.651, 0.119)
black = tint("Second shadow", (0.002, 0.004, 0.011), 1, 0, 0.991)
black.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
edge = tint("Silver lining", (0.181, 0.432, 0.568), 1, 0.471)
dew = tint("Outline eye", (0.709, 0.898, 0.977), 1, 1.625)
body = group("Root")
face = group("Head")


def bead(p, r, w, m, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(points, r, w, m, n=9, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(tau * t) + y * sin(tau * t), r, w, m, n, k)


def facet(points, mat, flat=True):
    i = len(h.verts)
    if mat not in h.materials:
        h.materials.append(mat)
    for p, w, uv in points:
        h.verts.append(p)
        h.weights.append(w)
        h.uvs.append(uv)
    if flat:
        h.flat.add(len(h.faces))
    h.faces.append(tuple(i + j for j in range(len(points))))
    h.indices.append(h.materials.index(mat))


def curl(p, d, n, w, width, m, light=False):
    a = d.cross(n).normalized()
    n = a.cross(d).normalized()
    s = rf(-0.151, 0.149)

    def curve(t):
        return (
            p
            + d * t
            + n * width * (0.653 * sin(t * pi) + 0.152 * sin(3 * t * pi))
            + a * d.length * s * sin(t * pi * 1.6)
        )

    def sample(t, v):
        q = width * (1 - t) ** 0.72
        return (
            curve(t) + a * (v - 0.5) * q + n * q * 0.142 * sin(v * pi),
            w,
            tex(459 + 12 * v - 25 * t, 231 + 26 * t),
        )

    grid(7 if light else 4, 2, sample, m)
    if light:
        tube(
            curve,
            lambda t: 0.00143 * (1 - t) + 0.00009,
            w,
            rng.choice([halo, white, cream]),
            8,
            3,
        )


# Shoulders merge into the rising nape. Through the loose outer skin,
# a blue ribbon flows from the flank through the chest and up the throat.
trunk = [
    (-0.552, 0.801, 0.011, 0.016, 546, 272),
    (-0.48, 0.783, 0.177, 0.191, 513, 263),
    (-0.331, 0.826, 0.222, 0.239, 463, 228),
    (-0.184, 0.81, 0.192, 0.205, 417, 235),
    (-0.023, 0.733, 0.169, 0.172, 362, 264),
    (0.119, 0.72, 0.187, 0.205, 311, 276),
    (0.247, 0.748, 0.219, 0.231, 249, 282),
    (0.331, 0.814, 0.176, 0.217, 232, 241),
    (0.389, 0.93, 0.126, 0.162, 215, 205),
    (0.446, 1.021, 0.117, 0.115, 201, 175),
]


def axis(t, a):
    d, z, x, r, _, _ = profile(trunk, t)
    z -= 0.074
    return V((x * sin(a), -d, z + r * cos(a)))


def torso(t, v):
    p = axis(t, v * tau)
    d, z, x, r, u, y = profile(trunk, t)
    if t < 0.751:
        w = mix("Root", "Neck", ease((t - 0.617) / 0.193))
    else:
        w = (
            ("Root", 1 - ease((t - 0.617) / 0.193)),
            ("Neck", ease((t - 0.617) / 0.193) * (1 - ease((t - 0.829) / 0.191))),
            ("Head", ease((t - 0.829) / 0.191)),
        )
    return p, w, tex(u + 12 * sin(2 * tau * v), y - 186 * r * cos(tau * v))


grid(74, 46, torso, coat, True)
for i in range(467):
    t = rf(0.038, 0.961)
    v = rf(0, 1)
    p, w, _ = torso(t, v)
    a = tau * v
    n = X * sin(a) + Z * cos(a)
    d = Y + X * rf(-0.213, 0.168) - Z * rf(0.016, 0.931)
    d = (d - n * d.dot(n)).normalized() + n * rf(0.062, 0.246)
    if t > 0.646 and cos(a) < -0.55:
        d = F * 0.456 - Z + X * rf(-0.351, 0.327)
    curl(
        p,
        d * rf(0.043, 0.117),
        n,
        w,
        rf(0.005, 0.033),
        rng.choice([mist, mist, slate, blue, fog]),
        i % 8 == 0,
    )
for s in sides:
    for j in range(11):

        def river(t):
            p, w, _ = torso(
                0.123 + t * 0.651,
                s * (0.265 + 0.091 * sin(5 * t + j * 0.157) + 0.004 * j),
            )
            p += X * s * (0.019 * sin(13 * t + j * 0.41) + 0.008)
            return p, w

        tube(
            lambda t: river(t)[0],
            lambda t: (0.003 + 0.002 * sin(9 * t + j * 0.513))
            * (sin(pi * t) ** 0.364 + 0.01),
            lambda t: river(t)[1],
            blue if j % 3 else halo,
            39,
            4,
        )
for j in range(139):
    n = Q(Y, rf(0, tau)) @ X
    curve = (Y + n * rf(0.193, 0.548) + Z * rf(0.058, 0.416)).normalized()
    p = tail + n * rf(0.003, 0.092)
    d = curve * rf(0.091, 0.224)
    curl(
        p,
        d,
        n,
        group("Tail"),
        rf(0.011, 0.044),
        rng.choice([fog, mist, slate, blue, halo]),
        j % 9 == 0,
    )
oval(
    tail + Y * 0.046,
    X * 0.093,
    Y * 0.127,
    Z * 0.096,
    pad,
    group("Tail"),
    18,
    11,
    tex(540, 237),
)
# The eye sits below a separate bony shelf. The upper lid closes
# forward over a cloudy iris. Fine muzzle hairs catch the coastal light.
planes = [
    (-0.157, -0.006, 0.027, 0.051),
    (-0.096, 0.004, 0.128, 0.118),
    (0.001, 0, 0.167, 0.148),
    (0.089, -0.011, 0.149, 0.149),
    (0.136, -0.016, 0.124, 0.121),
    (0.174, -0.041, 0.091, 0.091),
    (0.217, -0.064, 0.078, 0.069),
    (0.252, -0.073, 0.056, 0.045),
    (0.267, -0.069, 0.027, 0.026),
]


def skull(t, v):
    d, z, r, x = profile(planes, t)
    a = v * tau
    return (
        head + V((r * sin(a), -d, z + x * cos(a))),
        face,
        tex(227 - 69 * t + 9 * sin(a), 167 - 206 * x * cos(a) + 31 * t),
    )


grid(39, 41, skull, cheek, True)
chin = head + F * 0.181 - Z * 0.119
oval(chin, X * 0.073, Y * 0.081, Z * 0.041, cheek, group("Jaw"), 19, 10, tex(179, 202))
nose = head + F * 0.263 - Z * 0.061
oval(nose, X * 0.038, Y * 0.014, Z * 0.021, nosecolor, face, 20, 12)
for s in sides:
    p = head + X * 0.044 * s + F * 0.216 - Z * 0.084
    oval(p, X * 0.047, Y * 0.051, Z * 0.042, pad, face, 18, 11, tex(167, 196))
    line(
        [
            nose + F * 0.012,
            nose + F * 0.013 + X * 0.013 * s + Z * 0.007,
            nose + X * 0.029 * s + Z * 0.004,
        ],
        0.0031,
        face,
        onyx,
    )
    line(
        [
            nose + F * 0.012,
            nose + F * 0.007 - Z * 0.024,
            nose - Z * 0.05 - X * s * 0.004,
            nose - Z * 0.056 + X * s * 0.023 + Y * 0.008,
            nose - Z * 0.042 + X * s * 0.064 + Y * 0.047,
        ],
        0.0024,
        face,
        nosecolor,
    )
    for j in range(16):
        q = p + V((s * rf(0.024, 0.039), rf(-0.027, 0.004), rf(-0.02, 0.021)))
        n = V((s * rf(0.067, 0.169), rf(-0.24, 0.087), rf(-0.161, 0.035)))
        bead(q, 0.0028, face, slate, 6)
        line(
            [q, q + n * 0.527 + Z * 0.039, q + n],
            lambda t: 0.00138 * (1 - t) ** 1.2 + 0.00011,
            face,
            fog if rf(0, 1) > 0.44 else cream,
            9,
            4,
        )
    p = eyes[s]
    n = V((s * 0.916, -0.428, 0.146)).normalized()
    d = Z.cross(n).normalized()
    l = n.cross(d).normalized()
    oval(p, n * 0.029, d * 0.045, l * 0.042, onyx, face, 21, 13)
    oval(p + n * 0.012, n * 0.022, d * 0.032, l * 0.033, iris, face, 21, 14)
    oval(p + n * 0.019, n * 0.017, d * 0.021, l * 0.026, eye, face, 21, 14)
    ring(p + n * 0.022, d * 0.029, l * 0.027, 0.0022, face, cream, 23)
    bead(p + n * 0.035 + d * 0.005 + l * 0.013, 0.005, face, dew, 9)
    for sign in sides:

        def rim(t):
            return (
                p
                + d * 0.057 * cos(pi * t)
                + l * (sign * 0.042 * sin(pi * t) - 0.013 * cos(pi * t) * s)
                + n * 0.014 * sin(pi * t)
            )

        tube(rim, lambda t: 0.001 + 0.006 * sin(t * pi) ** 0.617, face, midnight, 22)
        tube(
            lambda t: rim(t) + l * 0.007 * sign,
            0.0022,
            face,
            cream if sign < 0 else slate,
            21,
            5,
        )

    def lid(t, v):
        a = v * pi
        b = 0.719 + t * 1.152
        q = p + d * 0.049 * cos(a) + (n * cos(b) + l * sin(b)) * 0.046 * sin(a)
        return q, group("Blink." + str(s)), tex(209 + 14 * cos(a), 145 + 12 * t)

    grid(8, 19, lid, cheek, True)
    for j in range(36):
        q = p + l * rf(0.034, 0.057) + n * 0.013 + d * rf(-0.041, 0.039)
        curl(
            q,
            Y * rf(0.059, 0.114) + Z * rf(0.003, 0.035) + n * 0.011,
            n,
            face,
            rf(0.003, 0.009),
            rng.choice([pad, slate, fog]),
            j % 8 == 0,
        )
for j in range(453):
    t = rf(0.084, 0.868)
    v = rf(0, 1)
    p, w, _ = skull(t, v)
    if min((p - q).length for q in eyes.values()) < 0.057:
        continue
    n = V((sin(v * tau), 0, cos(v * tau)))
    d = (
        Y + n * rf(0.027, 0.157) + X * rf(-0.154, 0.154) + Z * rf(-0.226, 0.147)
    ).normalized()
    curl(
        p,
        d * rf(0.029, 0.059),
        n,
        w,
        rf(0.005, 0.013),
        rng.choice([mist, slate, fog, blue, cheek]),
        j % 7 == 0,
    )
line(
    [
        head + V(p)
        for p in [
            (0, 0.041, 0.138),
            (0.006, -0.018, 0.15),
            (-0.002, -0.106, 0.132),
            (0.003, -0.165, 0.069),
            (0, -0.247, -0.016),
        ]
    ],
    lambda t: 0.002 + 0.002 * sin(21 * t),
    face,
    halo,
    36,
)
# Folded papers have a reverse face and a rolled leading edge.
# The longitudinal mountain fold breaks into the two offset valleys.
for s in sides:
    k = f".{s}"
    a, b, c, d = ears[s]
    e0 = group("Ear" + k)
    e1 = group("Fold" + k)
    e2 = group("Leaf" + k)
    centers = [a, a.lerp(b, 0.56), b, b.lerp(c, 0.566), c, c.lerp(d, 0.477), d]
    broad = [0.018, 0.087, 0.127, 0.147, 0.137, 0.084, 0.0015]
    ridge = [0.005, 0.026, 0.048, 0.061, -0.048, -0.021, 0.001]
    wts = [
        e0,
        e0,
        mix("Ear" + k, "Fold" + k, 0.5),
        e1,
        mix("Fold" + k, "Leaf" + k, 0.5),
        e2,
        e2,
    ]
    n = V((s * 0.869, -0.526, 0.214)).normalized()
    u = V((-s * 0.178, -0.382, 0.823)).normalized()

    def leaf(i, j):
        side = j - 1
        zero = side == 0
        q = (
            centers[i]
            + u * (side * broad[i] * (1 + 0.097 * sin(i * 3.122)))
            + n * (ridge[i] if zero else -0.008)
        )
        uv = tex(
            241 + 27 * i + side * 9,
            (86 if s > 0 else 125)
            - i * (11 if s > 0 else 4)
            - 29 * side * sin(i * pi / 6),
        )
        return q, wts[i], uv

    for i in range(6):
        for j in range(2):
            l = [leaf(i, j), leaf(i + 1, j), leaf(i + 1, j + 1), leaf(i, j + 1)]
            if (i + j) % 2:
                l = l[1:] + l[:1]
            for val, t in enumerate(((0, 1, 2), (0, 2, 3))):
                facet([l[p] for p in t], folded if (i + val + j) % 3 else turn)
            p, q = l[0], l[2]
            line(
                [p[0], q[0]],
                0.00132,
                lambda t: p[1] if t < 0.5 else q[1],
                straw if j else cream,
                1,
                4,
            )
        for j in range(3):
            p, q = leaf(i, j), leaf(i + 1, j)
            line(
                [p[0], q[0]],
                0.00244 if j != 1 else 0.0016,
                lambda t: p[1] if t < 0.5 else q[1],
                cream if j else smoke,
                1,
                4,
            )
        p, q = leaf(i, 0), leaf(i, 1)
        line([p[0], q[0]], 0.00147, p[1], straw, 3, 4)
    for j in range(47):
        t = rf(0, 1)
        v = Z * cos(tau * t) + X * sin(tau * t)
        curl(
            a + v * 0.029,
            (b - a) * rf(0.213, 0.541) + v * 0.023,
            v,
            e0,
            0.009,
            rng.choice([slate, halo, fog, mist]),
        )
# Long folded hind hocks and close-set forepaws tuck independently.
for label, (a, b, c, d, s, front) in legs.items():
    w = group(label)
    lower = group(label + ".Lower")
    foot = group(label + ".Foot")
    if front:
        oval(
            a - Z * 0.026,
            X * 0.106,
            Y * 0.136,
            Z * 0.152,
            pad,
            w,
            20,
            14,
            tex(274, 267),
        )
    else:
        oval(
            a + Y * 0.033 - Z * 0.055,
            X * 0.144,
            Y * 0.202,
            Z * 0.216,
            coat,
            w,
            28,
            16,
            tex(489, 255),
        )
    for j, (p, q, weight) in enumerate(
        [(a, b, w), (b, c, lower)] + ([] if front else [(c, d, group(label + ".Hock"))])
    ):
        chord = q - p
        axis = chord.normalized()
        up = axis.cross(X).normalized()
        start, width, end = (
            [(0.107, 0.091, 0.063), (0.053, 0.036, 0.031)]
            if front
            else [(0.156, 0.139, 0.08), (0.086, 0.065, 0.052), (0.049, 0.036, 0.043)]
        )[j]

        def radius(t):
            return profile([(start,), (width,), (end,)], t)[0] + 0.004 * cos(5 * t)

        def limb(t, v):
            n = X * cos(v * tau) + up * sin(v * tau)
            u = radius(t)
            return (
                p.lerp(q, t) + n * u,
                weight,
                tex(
                    (278 if front else 498) + 18 * cos(tau * v) + 21 * j,
                    (273 if front else 246) + 60 * t + j * 41,
                ),
            )

        grid(15, 21, limb, coat)
        oval(q, X * end, Y * end, Z * end, pad, weight, 12, 8, tex(278, 304))
        for i in range([95, 45, 25][j]):
            v = rf(0, 1)
            t = rf(0.011, 0.946)
            pt = limb(t, v)[0]
            n = X * cos(v * tau) + up * sin(v * tau)
            curl(
                pt,
                axis * rf(0.048, 0.109) + n * rf(0.004, 0.016) + Y * 0.023,
                n,
                weight,
                rf(0.006, 0.017),
                rng.choice([mist, slate, blue, fog, pad]),
                i % 10 == 0,
            )
        for i in range(3):
            v = 0.5 - 0.49 * s + rf(-0.138, 0.151)
            tube(
                lambda t: limb(t, v + 0.092 * sin(2 * pi * t + i))[0],
                lambda t: 0.0003 + 0.00167 * sin(pi * t),
                weight,
                halo if i else cream,
                19,
                4,
            )
    length = 0.181 if front else 0.203
    p = d - Z * 0.047 + F * length * 0.347
    oval(p, X * 0.068, Y * length * 0.604, Z * 0.047, pad, foot, 21, 12, tex(242, 482))
    for j in range(4):
        i = j - 1.5
        n = (F + X * 0.133 * i).normalized()
        c0 = d + F * (length * 0.799 - 0.011 * i * i) + X * 0.031 * i
        c0.z = 0.026
        oval(c0, X * 0.022, n * 0.053, Z * 0.0256, cheek, foot, 11, 8, tex(254, 488))
        q = c0 + n * 0.041
        line(
            [
                q,
                q + n * 0.023 + Z * 0.001,
                q + n * 0.036 - Z * 0.006,
                q + n * 0.051 - Z * 0.024,
            ],
            lambda t: 0.0099 * (1 - t**1.934) + 0.0003,
            foot,
            claw,
            12,
        )
        line(
            [q + Z * 0.01, q + n * 0.024 + Z * 0.009, q + n * 0.036 - Z * 0.001],
            0.0016,
            foot,
            cream,
            8,
            4,
        )
    for j in range(43):
        t = rf(-1.42, 1.42)
        n = X * sin(t) + F * cos(t)
        curl(
            p + n * 0.041 + Z * 0.032,
            n * 0.057 + F * 0.028 - Z * rf(0.002, 0.02),
            Z,
            foot,
            0.009,
            rng.choice([pad, slate, fog]),
            j % 11 == 0,
        )
for v in h.verts:
    v.z = max(0.0004, v.z)
# The second outline is a separate cast impression, not the projected
# lighting shadow. Its silver edge sits just above the courtyard lane.
outline = group("Outline")
points = [
    (0.813, 0.029),
    (0.788, 0.052),
    (0.674, 0.069),
    (0.522, 0.242),
    (0.473, 0.313),
    (0.513, 0.396),
    (0.592, 0.428),
    (0.673, 0.441),
    (0.739, 0.486),
    (0.714, 0.553),
    (0.661, 0.597),
    (0.617, 0.643),
    (0.537, 0.661),
    (0.462, 0.659),
    (0.331, 0.775),
    (0.194, 0.839),
    (0.062, 0.862),
    (-0.119, 0.841),
    (0.077, 0.778),
    (0.178, 0.742),
    (0.378, 0.633),
    (0.238, 0.689),
    (0.107, 0.7),
    (-0.016, 0.674),
    (-0.168, 0.586),
    (-0.009, 0.596),
    (0.108, 0.584),
    (0.213, 0.609),
    (0.39, 0.583),
    (0.357, 0.483),
    (0.282, 0.451),
    (0.159, 0.418),
    (0.043, 0.433),
    (-0.086, 0.499),
    (-0.196, 0.573),
    (-0.338, 0.596),
    (-0.45, 0.572),
    (-0.547, 0.509),
    (-0.61, 0.427),
    (-0.699, 0.438),
    (-0.768, 0.486),
    (-0.755, 0.398),
    (-0.696, 0.331),
    (-0.613, 0.321),
    (-0.595, 0.249),
    (-0.663, 0.137),
    (-0.607, 0.076),
    (-0.491, 0.04),
    (-0.402, 0.013),
    (-0.278, 0.015),
    (-0.253, 0.04),
    (-0.306, 0.065),
    (-0.411, 0.076),
    (-0.536, 0.144),
    (-0.423, 0.199),
    (-0.315, 0.196),
    (-0.378, 0.131),
    (-0.213, 0.074),
    (-0.156, 0.041),
    (-0.026, 0.038),
    (0.011, 0.074),
    (-0.086, 0.091),
    (-0.194, 0.14),
    (-0.115, 0.244),
    (-0.043, 0.311),
    (0.073, 0.289),
    (0.164, 0.235),
    (0.246, 0.19),
    (0.264, 0.127),
    (0.131, 0.018),
    (0.142, -0.006),
    (0.286, 0.003),
    (0.391, 0.141),
    (0.379, 0.202),
    (0.439, 0.196),
    (0.547, 0.119),
    (0.615, 0.031),
    (0.697, 0.007),
    (0.777, 0.004),
]
from mathutils.geometry import tessellate_polygon

poly = [shadow + F * d + X * (x - 0.317) for d, x in points]
for f in tessellate_polygon([poly]):
    facet([(poly[i], outline, (0, 0)) for i in f], black)
for i, p in enumerate(poly):
    q = poly[(i + 1) % len(poly)]
    line([p, q], 0.006, outline, edge, 1, 5)
    bead(q, 0.0062, outline, edge, 5)
oval(
    shadow + F * 0.593 + X * 0.237 + Z * 0.002,
    X * 0.021,
    F * 0.027,
    Z * 0.004,
    dew,
    outline,
    14,
    8,
)
for j in range(5):
    t = j / 5
    line(
        [
            shadow + F * 0.448 + X * (0.303 + 0.012 * t) + Z * 0.002,
            shadow + F * (0.317 - 0.014 * t) + X * (0.358 + 0.034 * t) + Z * 0.002,
            shadow + F * 0.18 + X * (0.432 + 0.061 * t) + Z * 0.002,
        ],
        0.0013,
        outline,
        edge,
        8,
        4,
    )
h.finish("A borrowed silhouette")
counts = {"Idle": 96, "Move": 28, "Attack": 82, "Hit": 18, "Victory": 70, "Yield": 56}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    atk = lambda a, b, c, d: beat("Attack", a / 82, b / 82, c / 82, d / 82)

    def arcFlight(start, end, height):
        u = max(0, min(1, (frame - start) / (end - start)))
        return 4 * height * u * (1 - u)

    move = name == "Move"
    attack = name == "Attack"
    travel = move * cos(p)
    breath = (name == "Idle") * sin(p)
    look = beat("Idle", 0.084, 0.21, 0.266, 0.397) - 0.516 * beat(
        "Idle", 0.531, 0.689, 0.781, 0.918
    )
    sniff = beat("Idle", 0.286, 0.33, 0.347, 0.438) + beat(
        "Idle", 0.629, 0.688, 0.719, 0.802
    )
    step = lambda a, b, c, d: beat("Move", a / 28, b / 28, c / 28, d / 28)
    load = step(0, 3, 4, 7)
    hop = move * arcFlight(5, 18, 0.181)
    run = step(4, 8, 9, 14)
    reach = step(8, 15, 17, 21)
    land = step(16, 19, 21, 27)
    crouch = atk(1, 15, 17, 21)
    ear = atk(3, 12, 13, 21)
    bound = attack * arcFlight(20, 43, 0.497)
    lift = atk(14, 21, 24, 32)
    fold = atk(18, 27, 30, 37)
    dive = atk(30, 38, 41, 47)
    absorb = atk(41, 46, 49, 57)
    drive = atk(17, 43, 49, 73)
    returnStep = atk(50, 58, 61, 69)
    after = atk(64, 69, 73, 82)
    hit = beat("Hit", 0, 0.214, 0.24, 0.726)
    recoil = beat("Hit", 0.185, 0.419, 0.55, 1)
    rise = beat("Victory", 0.091, 0.341, 0.623, 0.914)
    stamp = beat("Victory", 0.276, 0.368, 0.406, 0.514) + beat(
        "Victory", 0.541, 0.59, 0.617, 0.75
    )
    kneel = beat("Yield", 0.082, 0.55)
    curlUp = beat("Yield", 0.369, 0.877)
    shift = V(
        (
            0.014 * breath
            + 0.027 * look
            + 0.016 * move * sin(p)
            + 0.037 * crouch
            - 0.041 * dive
            + 0.069 * hit
            - 0.037 * recoil
            + 0.051 * curlUp,
            -0.017 * sniff
            - 0.03 * reach
            + 0.025 * land
            + 0.062 * crouch
            - 0.986 * drive
            + 0.023 * absorb
            + 0.059 * hit
            + 0.132 * rise
            + 0.072 * kneel,
            0.013 * breath
            - 0.034 * sniff
            - 0.093 * load
            + hop
            - 0.098 * land
            - 0.126 * crouch
            + bound
            - 0.123 * absorb
            - 0.05 * returnStep
            - 0.028 * after
            + 0.026 * hit
            - 0.139 * recoil
            + 0.114 * rise
            - 0.042 * stamp
            - 0.178 * kneel
            - 0.033 * curlUp,
        )
    )
    pitch = (
        0.017 * breath
        + 0.071 * sniff
        + 0.064 * load
        - 0.194 * run
        + 0.161 * reach
        + 0.046 * land
        + 0.107 * crouch
        - 0.349 * lift
        + 0.283 * dive
        + 0.088 * absorb
        - 0.046 * returnStep
        + 0.051 * after
        - 0.156 * hit
        + 0.196 * recoil
        - 0.622 * rise
        + 0.091 * stamp
        + 0.117 * kneel
        + 0.048 * curlUp
    )
    body = (
        Q(
            Z,
            0.058 * look
            + 0.041 * move * sin(p)
            - 0.137 * crouch
            + 0.114 * fold
            - 0.058 * dive
            + 0.103 * returnStep
            - 0.23 * hit
            + 0.119 * recoil
            + 0.092 * rise * sin(2 * p)
            - 0.188 * curlUp,
        )
        @ Q(X, pitch)
        @ Q(
            Y,
            0.037 * look
            + 0.048 * run
            - 0.084 * fold
            + 0.052 * dive
            - 0.168 * hit
            + 0.076 * stamp
            + 0.261 * curlUp,
        )
    )
    key("Root", body, shift)
    key(
        "Neck",
        Q(
            Z,
            0.237 * look
            - 0.034 * travel
            + 0.23 * crouch
            - 0.12 * fold
            + 0.071 * absorb
            + 0.173 * hit
            - 0.133 * recoil
            + 0.224 * rise
            + 0.152 * curlUp,
        )
        @ Q(
            X,
            -0.022 * breath
            + 0.062 * sniff
            + 0.055 * load
            + 0.106 * run
            - 0.123 * reach
            + 0.086 * land
            + 0.026 * ear
            + 0.124 * lift
            - 0.161 * dive
            + 0.102 * absorb
            - 0.141 * recoil
            + 0.281 * rise
            + 0.052 * stamp
            + 0.344 * kneel
            + 0.211 * curlUp,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.327 * look
            + 0.06 * travel
            - 0.122 * crouch
            + 0.091 * absorb
            - 0.31 * hit
            + 0.24 * recoil
            + 0.262 * rise * sin(2 * p)
            + 0.554 * curlUp,
        )
        @ Q(
            X,
            0.051 * breath
            + 0.166 * sniff
            - 0.16 * load
            + 0.12 * run
            - 0.016 * reach
            - 0.134 * land
            - 0.344 * crouch
            + 0.197 * ear
            + 0.154 * lift
            + 0.128 * dive
            - 0.163 * absorb
            - 0.112 * returnStep
            + 0.144 * after
            + 0.27 * hit
            + 0.18 * rise
            + 0.179 * stamp
            - 0.236 * kneel
            - 0.184 * curlUp,
        )
        @ Q(
            Y,
            -0.193 * look
            + 0.127 * land
            + 0.141 * ear
            - 0.271 * hit
            + 0.212 * recoil
            - 0.153 * rise
            + 0.117 * curlUp,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.063 * breath
            + 0.11 * sniff
            + 0.103 * reach
            + 0.146 * ear
            + 0.133 * fold
            + 0.126 * hit
            + 0.148 * stamp
            + 0.069 * kneel,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.138 * breath
            + 0.382 * sniff
            - 0.223 * run
            + 0.214 * reach
            - 0.369 * land
            + 0.233 * ear
            - 0.417 * lift
            + 0.119 * dive
            - 0.288 * absorb
            + 0.252 * hit
            - 0.296 * rise
            + 0.667 * stamp
            - 0.278 * kneel,
        )
        @ Q(
            Z,
            0.172 * look
            - 0.195 * run
            + 0.23 * reach
            + 0.249 * fold
            - 0.271 * dive
            + 0.41 * hit
            - 0.292 * rise
            - 0.522 * curlUp,
        ),
    )
    # The warning is produced by a second, independent root. It unfolds
    # ahead of the leap and holds its landing through the follow-through.
    rush = atk(7, 31, 47, 73)
    stretch = atk(8, 17, 21, 31)
    dip = atk(13, 22, 23, 31)
    shadowMove = step(1, 9, 13, 27)
    key(
        "Outline",
        Q(
            Z,
            0.117 * look
            + 0.069 * shadowMove
            - 0.181 * stretch
            + 0.278 * dip
            + 0.203 * returnStep
            + 0.21 * hit
            - 0.103 * rise
            + 0.212 * curlUp,
        ),
        V(
            (
                -0.038 * look
                + 0.062 * shadowMove
                - 0.08 * rush
                + 0.107 * stretch
                + 0.173 * hit
                + 0.062 * stamp
                - 0.126 * kneel,
                -0.04 * breath
                - 0.271 * shadowMove
                - 1.919 * rush
                - 0.067 * dip
                + 0.096 * hit
                - 0.088 * rise
                + 0.034 * kneel,
                0,
            )
        ),
    )
    sh = rig.pose.bones["Outline"]
    sh.scale = V(
        (
            1
            - 0.27 * stretch
            - 0.137 * shadowMove
            + 0.18 * hit
            + 0.117 * rise
            - 0.231 * curlUp,
            1,
            1
            + 0.188 * stretch
            + 0.158 * shadowMove
            - 0.112 * hit
            + 0.056 * stamp
            - 0.119 * curlUp,
        )
    )
    sh.keyframe_insert("scale", frame=frame)
    close = (
        beat("Idle", 0.433, 0.459, 0.472, 0.514)
        + beat("Idle", 0.736, 0.77, 0.783, 0.826)
        + step(16, 18, 19, 22)
        + atk(14, 16, 17, 20)
        + atk(42, 45, 46, 49)
        + hit
        + beat("Victory", 0.714, 0.746, 0.758, 0.802)
        + curlUp
    )
    for s in sides:
        k = f".{s}"
        n = V((s * 0.916, -0.428, 0.146)).normalized()
        key("Blink" + k, Q(Z.cross(n).normalized(), 1.42 * close))
        alert = look * (0.59 + 0.41 * s) + 0.63 * ear + 0.18 * rise
        key(
            "Ear" + k,
            Q(
                X,
                0.081 * breath
                + 0.492 * alert
                - 0.134 * load
                - 0.283 * run
                + 0.177 * reach
                + 0.268 * land
                + 0.245 * crouch
                - 0.387 * lift
                - 0.191 * fold
                + 0.176 * dive
                + 0.216 * absorb
                - 0.189 * returnStep
                - 0.271 * hit
                + 0.192 * recoil
                + 0.268 * rise
                + 0.173 * stamp
                - 0.446 * kneel,
            )
            @ Q(
                Z,
                0.253 * look
                + 0.162 * s * land
                - 0.221 * s * ear
                + 0.138 * s * dive
                + 0.273 * hit
                - 0.156 * stamp
                + 0.559 * s * curlUp,
            ),
        )
        key(
            "Fold" + k,
            Q(
                X,
                0.076 * breath
                + 0.182 * look
                - 0.23 * run
                - 0.129 * reach
                + 0.22 * land
                + 0.188 * ear
                - 0.14 * lift
                - 0.223 * fold
                + 0.233 * absorb
                + 0.131 * after
                - 0.231 * hit
                + 0.318 * recoil
                + 0.127 * rise
                - 0.417 * stamp
                - 0.314 * curlUp,
            )
            @ Q(
                Y,
                s
                * (
                    0.14 * look
                    + 0.119 * sniff
                    + 0.119 * reach
                    - 0.312 * ear
                    + 0.123 * dive
                    + 0.243 * hit
                    + 0.199 * rise
                    + 0.292 * kneel
                ),
            ),
        )
        key(
            "Leaf" + k,
            Q(
                X,
                0.099 * sniff
                + 0.197 * load
                - 0.229 * reach
                + 0.18 * land
                + 0.147 * crouch
                + 0.286 * ear
                - 0.221 * fold
                + 0.167 * dive
                - 0.093 * absorb
                + 0.211 * after
                + 0.149 * hit
                - 0.276 * recoil
                + 0.214 * rise
                - 0.294 * stamp
                - 0.331 * kneel,
            )
            @ Q(
                Z,
                s
                * (
                    0.126 * breath
                    + 0.11 * run
                    + 0.128 * crouch
                    - 0.217 * lift
                    + 0.128 * absorb
                    + 0.176 * recoil
                    + 0.121 * rise
                    - 0.081 * curlUp
                ),
            ),
        )
    for label, (a, b, c, d, s, front) in legs.items():
        # Leading feet rise first and meet the ground before the hind
        # feet. Solve in the leg's sagittal plane, keeping hocks folded.
        if front:
            slide = step(2, 16, 17, 28)
            arc = move * arcFlight(3, 18, 0.089)
            tucked = step(3, 6, 8, 14)
            press = atk(15, 19, 22, 29)
            toe = atk(16, 42, 51, 63)
            withdraw = attack * arcFlight(51, 63, 0.115)
            delay = attack * arcFlight(15, 43, 0.127)
            x = (
                slide * 0.151
                - 0.071 * step(0, 3, 4, 8)
                - tucked * 0.091
                - 0.137 * move * ease((frame - 17) / 6) * (1 - ease((frame - 23) / 5))
                + 0.046 * s * run
                + 1.024 * toe
                - 0.141 * press
                - 0.062 * s * fold
                + 0.151 * atk(30, 38, 40, 43)
                - 0.114 * rise
                - 0.109 * curlUp
            )
            z = (
                arc
                + hop
                + tucked * 0.083
                + delay
                + bound
                + 0.137 * press
                + 0.151 * fold
                + 0.066 * s * fold
                + withdraw
                + 0.46 * rise
                - 0.107 * stamp
            )
            q = Q(
                X,
                0.362 * tucked
                + 0.171 * press
                + 0.563 * fold
                - 0.156 * dive
                - 0.299 * withdraw
                + 0.371 * rise
                - 0.413 * stamp,
            )
        else:
            slide = step(8, 16, 21, 28)
            arc = move * arcFlight(5, 21, 0.096)
            kick = atk(20, 24, 26, 31)
            pull = atk(26, 33, 35, 41)
            toe = atk(20, 44, 62, 76)
            withdraw = attack * arcFlight(62, 76, 0.137)
            delay = attack * arcFlight(20, 47, 0.137)
            x = (
                slide * 0.119
                - 0.174 * run
                - 0.038 * load
                + 0.892 * toe
                - 0.146 * kick
                + 0.129 * pull
                + 0.127 * dive
            )
            z = hop + arc + bound + delay + 0.139 * pull + withdraw
            q = Q(
                X,
                0.53 * run
                - 0.416 * reach
                + 0.531 * kick
                - 0.298 * pull
                - 0.238 * dive
                - 0.219 * withdraw,
            )
        # Toe roll must complete before the contact frame. The paw
        # then holds a rigid world transform throughout the plant.
        q = Q().slerp(q, ease(z / 0.146))
        target = (
            d
            + F * x
            + Z * z
            + X * s * (0.031 * kneel + 0.017 * run + 0.027 * atk(20, 27, 32, 39))
        )
        hip = root + shift + body @ (a - root)
        if front:
            top, lower, extra = solve(a, b, c, hip, target, Y + X * s * 0.128)
            key(label, body.inverted() @ top, body.inverted() @ extra)
            key(label + ".Lower", top.inverted() @ lower)
            key(label + ".Foot", lower.inverted() @ q)
        else:
            # Choose a feasible knee angle for the long rear metatarsal.
            v = target - hip
            axis = v.normalized()
            u = (b - a).length
            shin = (c - b).length
            hock = (d - c).length
            dist = min(v.length, u + shin + hock - 0.003)
            extra = v - axis * dist
            hip += extra
            pole = F + X * s * 0.112
            pole = (pole - axis * axis.dot(pole)).normalized()
            kneeX = max(
                u
                * (
                    0.805
                    + 0.12 * run
                    + 0.11 * kick
                    - 0.217 * crouch
                    - 0.18 * pull
                    - 0.254 * kneel
                ),
                (dist**2 + u**2 - (shin + hock - 0.002) ** 2) / (2 * dist),
            )
            knee = hip + axis * kneeX + pole * sqrt(max(0, u**2 - kneeX**2))
            top = (b - a).rotation_difference(knee - hip)
            lower, heel, offset = solve(b, c, d, knee, target, Y + X * s * 0.083)
            key(label, body.inverted() @ top, body.inverted() @ extra)
            key(label + ".Lower", top.inverted() @ lower, top.inverted() @ offset)
            key(label + ".Hock", lower.inverted() @ heel)
            key(label + ".Foot", heel.inverted() @ q)


bake(rig, tuple(counts.values()), pose)
