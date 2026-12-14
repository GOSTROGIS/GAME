"""Resonance Beadle • The seventh harmonic. Blender 4.3 -- model.glb."""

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
    "Resonance Beadle", bpy.data.armatures.new("Echo Choir")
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
rng = random.Random(91961)
rand = rng.uniform
origin = V((0, 0, 1.171))
hub = origin + 0.161 * F
bones["Root"].head = origin
bones["Root"].tail = origin + Z * 0.361
joint("Head", hub, hub + 0.217 * Z, "Root")
joint("Halo", origin, origin + 0.344 * Y, "Root")
joint("Note", hub, hub + F * 0.251, "Head")


def radial(a):
    return V((sin(a), 0, cos(a)))


def cross(a):
    return V((cos(a), 0, -sin(a)))


keys = []
for i, (a, r, y) in enumerate(
    [
        (0, 0.609, -0.227),
        (1.206, 0.741, -0.137),
        (2.24, 0.607, -0.21),
        (3.13, 0.446, -0.219),
        (3.836, 0.637, -0.169),
        (4.612, 0.549, -0.111),
        (5.21, 0.461, -0.162),
    ]
):
    p = origin + 0.229 * radial(a) + Y * y
    keys.append((p, a, r - 0.229))
    joint(f"Key.{i}", p, p + 0.189 * radial(a), "Root")
sockets = []
for i, (a, r, y, size) in enumerate(
    [
        (0.482, 0.433, 0.093, 0.134),
        (2.481, 0.331, 0.064, 0.118),
        (3.968, 0.421, 0.143, 0.141),
        (5.725, 0.367, 0.086, 0.093),
    ]
):
    p = origin + r * radial(a) + y * Y
    sockets.append((p, a, size))
    joint(f"Bore.{i}", p, p - 0.143 * Y, "Halo")
horns = []
for i, (a, r, y, size) in enumerate(
    [
        (0.923, 0.773, 0.089, 0.201),
        (5.079, 0.681, 0.107, 0.257),
        (0.061, 0.834, 0.024, 0.217),
        (1.761, 0.643, 0.191, 0.203),
        (2.376, 0.679, 0.107, 0.179),
        (2.864, 0.652, -0.153, 0.152),
        (3.231, 0.811, 0.161, 0.177),
        (3.867, 0.703, 0.151, 0.219),
        (4.445, 0.681, -0.081, 0.198),
        (5.731, 0.639, -0.193, 0.166),
        (0.636, 0.391, 0.228, 0.167),
        (3.512, 0.313, 0.194, 0.136),
    ]
):
    p = origin + r * radial(a) + Y * y
    n = "Crescent.1" if i == 0 else "Crescent.-1" if i == 1 else f"Shard.{i}"
    horns.append((p, a, size, n))
    joint(n, p, p + size * radial(a), "Halo")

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


noise = np.random.default_rng(34126)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.024
chip = (
    0.031 * np.sin(0.283 * x) * np.cos(0.167 * y)
    + 0.031 * np.cos(0.061 * x + 0.048 * y)
    + 0.019 * np.sin(0.337 * y + 0.517 * x)
)
tile = mesh.front = pigment(
    "Violet tesserae",
    np.array((0.162, 0.136, 0.189)) + (grain + chip)[:, :, None],
    0.391,
)
pitch = finish("Pitch", (0.007, 0.004, 0.013), 0.317, 0.373)
brim = finish("Bronze bore", (0.219, 0.127, 0.071), 0.641, 0.443)
golden = finish("Votive gold", (0.432, 0.304, 0.166), 0.772, 0.312)
note = finish("Waking note", (0.529, 0.311, 0.754), 0.267, 0.331, 0.594)
shine = finish("Sung silver", (0.482, 0.501, 0.574), 0.713, 0.263)
rind = finish("Oxide", (0.061, 0.054, 0.077), 0.472, 0.343)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# The lock is hollow from the front face through to the back.
# Cast each jamb with a wide outer bevel and a clean inner bore.
outline = [
    (0, 0.138),
    (0.091, 0.101),
    (0.128, 0.033),
    (0.111, -0.047),
    (0.072, -0.081),
    (0.124, -0.196),
    (0.067, -0.216),
    (0, -0.219),
    (-0.067, -0.216),
    (-0.124, -0.196),
    (-0.072, -0.081),
    (-0.111, -0.047),
    (-0.128, 0.033),
    (-0.091, 0.101),
    (0, 0.138),
]
inside = [X * x + Z * z for x, z in outline]
w = group("Head")


def face_ring(t, v):
    p = path(inside, v)
    d = p.normalized()
    return (
        hub
        + p * (0.831 + 0.694 * t)
        + F * (0.123 + 0.014 * sin(pi * t))
        + 0.003 * d * sin(v * tau * 17)
    )


for sign in sides:

    def flange(t, v):
        p = face_ring(t, v)
        p.y = hub.y + sign * (hub.y - p.y)
        return p

    grid(23, 87, lambda t, v: (flange(t, v), w, (v, t)), tile, sign > 0)
    for i in [0, 0.17, 0.864, 1]:
        tube(lambda v: flange(i, v), 0.008, w, brim if i in [0, 1] else pitch, 89, 7)
    for i in range(36):
        p = flange(0.569, (i + 0.5) / 36)
        bead(p, 0.006, w, golden if i % 4 == 0 else rind)
for k in [0, 1]:

    def wall(t, v):
        return face_ring(k, v) + Y * 0.246 * t

    grid(14, 84, lambda t, v: (wall(t, v), w, (v, t)), pitch if k == 0 else tile, k > 0)
    for i in [1, 2, 3]:
        tube(lambda v: wall(0.25 * i, v), 0.006, w, brim, 79)
for s in sides:
    p = hub + X * s * 0.176 + Y * 0.069
    ring(p, X * 0.074, Z * 0.107, 0.014, w, brim, 37)
    arc(
        [p - 0.11 * Z, p + s * 0.109 * X - 0.066 * Z, p + 0.112 * Z], 0.009, w, brim, 27
    )
# A stationary broken ring behind the four moving sockets leaves
# the ebon aperture free. The sockets are staggered along depth.
w = group("Halo")
for j in range(8):

    def arcpoint(t):
        a = (j + 0.057 + 0.876 * t) * tau / 8
        return origin + 0.114 * Y + radial(a) * (0.317 + 0.044 * sin(a * 3))

    tube(arcpoint, lambda t: 0.029 + 0.011 * sin(t * pi), w, tile, 31, 9)
    for i in [0.091, 0.836]:
        p = arcpoint(i)
        u = (arcpoint(i + 0.011) - arcpoint(i - 0.011)).normalized()
        ring(p, Y * 0.042, u.cross(Y) * 0.042, 0.006, w, brim)
for i, (p, a, r) in enumerate(sockets):
    w = group(f"Bore.{i}")
    for k in [0, 1]:

        def well(t, v):
            return (
                p
                + radial(v * tau) * (r + 0.041 * k + 0.011 * sin(t * pi))
                + Y * (0.114 - 0.247 * t)
            )

        grid(17, 39, lambda t, v: (well(t, v), w, (v, t)), tile if k else pitch, k == 0)
        for u in [0, 0.109, 0.843, 1]:
            tube(lambda v: well(u, v), 0.012, w, rind if k else brim, 41, 7)
    for s in sides:
        grid(
            7,
            36,
            lambda t, v: (
                p + radial(v * tau) * (r + 0.041 * t) + Y * (0.1235 * s - 0.0095),
                w,
                (v, t),
            ),
            tile,
            s < 0,
        )
        ring(
            p + Y * (0.131 * s - 0.0095),
            X * (r + 0.021),
            Z * (r + 0.021),
            0.008,
            w,
            rind,
            35,
        )
    for j in range(13):
        b = radial(j * tau / 13)
        bead(p + F * 0.139 + b * (r + 0.019), 0.009, w, brim)

# Key handles describe an eccentric circle around the opening.
# Each one rotates on its own axis, with a pin and tooth silhouette.
for i, (p, a, h) in enumerate(keys):
    w = group(f"Key.{i}")
    d = radial(a)
    u = cross(a)
    q = p + d * h
    ring(p, d * 0.073, u * 0.081, 0.012, w, brim, 29, 7)
    arc(
        [p - 0.044 * d, p + d * (h - 0.054)],
        lambda t: 0.019 + 0.008 * sin(3 * t * pi) ** 2,
        w,
        brim,
        27,
        11,
    )
    for v in [0.019, 0.059, h - 0.103, h - 0.077]:
        ring(p + d * v, u * 0.029, Y * 0.029, 0.006, w, golden, 19, 6)
    for j in range(2):
        b = p + d * (0.023 * j - 0.012)
        arc(
            [b, b - 0.054 * u, b - 0.054 * u - 0.017 * d],
            0.012,
            w,
            rind if j == 1 else golden,
            9,
            6,
        )
    r = 0.131 if i in [0, 1] else 0.096 if i != 3 else 0.063
    for t in [0, 1]:
        ring(
            q,
            d * (r * 0.653 + t * 0.021),
            u * (r + t * 0.021),
            0.016 if t else 0.011,
            w,
            brim if t else golden,
            33,
            7,
        )
    for j in range(16):
        v = tau * j / 16
        c = q + u * (r + 0.019) * cos(v) + d * (r * 0.653 + 0.019) * sin(v)
        bead(c, 0.009, w, note if i == 0 and j % 2 else shine if j % 4 == 1 else brim)
    if i == 0:
        for j in range(3):
            ring(p + d * (0.146 + 0.023 * j), u * 0.028, Y * 0.028, 0.004, w, note)
w = group("Note")
for j in range(3):
    p = hub + 0.067 * F * j
    ring(p, X * (0.062 - 0.014 * j), Z * (0.066 - 0.017 * j), 0.005, w, note, 27)
    for i in range(6):
        bead(p + 0.059 * radial(tau * i / 6), 0.007, w, shine)

# Unequal fragments of the old choir form a second broken shell.
# Each is a tapered crescent with chipped facets, not a flat disc.
for i, (p, a, r, n) in enumerate(horns):
    w = group(n)

    def ridge(t, v):
        b = a + (t - 0.5) * (3.079 + 0.401 * sin(i * 4.28))
        h = (0.034 + 0.008 * sin(47 * t + i) + 0.006 * sin(17 * t)) * sin(
            t * pi
        ) ** 0.619
        return (
            p
            + radial(b) * (r + h * cos(v * tau))
            + Y * (h * sin(v * tau) + 0.067 * sin(pi * t * 2))
        )

    grid(39, 13, lambda t, v: (ridge(t, v), w, (v, t)), tile)
    for k in [0, 0.231, 0.689]:
        tube(
            lambda t: ridge(t, k),
            lambda t: 0.004 * sin(t * pi) ** 0.591,
            w,
            shine if k == 0.689 else rind if k else brim,
            43,
            5,
        )
    for j in range(17):
        t = (j + 0.5) / 17
        q = ridge(t, 0.417)
        b = a + (t - 0.5) * 3.096
        d = radial(b)
        s = rand(0.012, 0.067)
        arc(
            [q, q - d * s * 0.41 + cross(b) * 0.014, q - d * s + cross(b) * 0.036],
            lambda t: 0.013 * (1 - t),
            w,
            rind if j % 3 else tile,
            6,
            5,
        )
        bead(ridge(t, 0.819), rand(0.004, 0.011), w, shine if j % 7 == 2 else brim)

mesh.finish("The unturned lock")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    tune = cue(2, 19, 27, 41)
    twist = cue(18, 37, 43, 63)
    call = cue(33, 49, 52, 77)
    flight = cue(37, 50, 50.01, 71)
    echo = cue(54, 69, 72, 94)
    recoil = beat("Hit", 0.011, 0.219, 0.303, 0.721)
    lift = beat("Hit", 0.236, 0.562, 0.614, 0.954)
    peal = beat("Victory", 0.033, 0.311, 0.466, 0.807)
    fan = beat("Victory", 0.246, 0.537, 0.63, 0.966)
    stoop = beat("Yield", 0.023, 0.923)
    close = beat("Yield", 0.331, 0.942)
    shift = V(
        (
            0.031 * sin(p)
            + 0.081 * step * cos(p)
            + 0.076 * tune
            - 0.047 * call
            + 0.122 * recoil
            + 0.068 * peal,
            0.019 * cos(p)
            - 0.071 * step * sin(p)
            + 0.077 * tune
            - 0.181 * call
            + 0.147 * recoil
            - 0.071 * fan,
            0.052 * sin(p)
            + 0.067 * step * sin(2 * p)
            + 0.112 * tune
            - 0.084 * call
            + 0.067 * echo
            + 0.026 * recoil
            + 0.186 * peal
            - 0.217 * stoop,
        )
    )
    body = Q(
        Z,
        0.086 * cos(p)
        + 0.194 * step * sin(p)
        + 0.239 * tune
        - 0.296 * twist
        + 0.497 * recoil
        - 0.443 * lift
        + 0.439 * peal
        - 0.694 * fan
        + 0.521 * stoop,
    ) @ Q(
        X,
        0.039 * sin(p)
        + 0.119 * step
        - 0.174 * tune
        + 0.151 * call
        - 0.191 * recoil
        + 0.186 * fan
        + 0.387 * close,
    )
    key("Root", body, shift)
    neck = Q(
        Y,
        0.067 * sin(p)
        + 0.082 * step
        - 0.428 * tune
        + 0.387 * call
        - 0.151 * echo
        - 0.343 * recoil
        + 0.477 * peal
        - 0.736 * fan
        + 0.243 * close,
    ) @ Q(
        Z,
        0.067 * cos(p)
        - 0.119 * tune
        + 0.162 * twist
        + 0.181 * call
        - 0.229 * recoil
        + 0.168 * peal,
    )
    key("Head", neck)
    key(
        "Halo",
        Q(
            Y,
            0.196 * sin(p)
            + 0.314 * step * cos(p)
            - 0.417 * tune
            + 0.641 * twist
            + 1.341 * call
            + 0.257 * echo
            - 0.517 * recoil
            + 0.271 * lift
            + 1.089 * peal
            - 1.467 * fan
            - 0.744 * close,
        )
        @ Q(
            Z,
            0.081 * cos(p)
            - 0.159 * step
            + 0.276 * twist
            - 0.321 * call
            + 0.457 * recoil
            - 0.451 * peal
            + 0.241 * close,
        ),
    )
    for i, (pivot, a, h) in enumerate(keys):
        phase = p - 0.719 * i
        q = Q(
            radial(a),
            0.163 * sin(phase)
            + 0.151 * step
            + (0.146 if i else 1.531) * twist
            + 0.381 * call
            - 0.448 * echo
            + 0.516 * recoil
            - 0.429 * peal
            + 1.239 * fan
            + 0.132 * close,
        ) @ Q(
            Y,
            0.064 * cos(phase)
            - 0.167 * tune
            + 0.137 * call
            - 0.236 * recoil
            + 0.271 * peal
            - 0.131 * close,
        )
        key(
            f"Key.{i}",
            q,
            radial(a)
            * (
                0.016 * cos(phase)
                + 0.043 * tune
                - 0.057 * call
                + 0.054 * peal
                - 0.127 * close
            )
            + Y
            * (
                0.032 * sin(phase)
                - 0.048 * step
                - 0.087 * twist
                - 0.094 * call
                + 0.089 * recoil
            ),
        )
    for i, (pivot, a, r) in enumerate(sockets):
        phase = p - i * 0.91
        key(
            f"Bore.{i}",
            Q(
                Z,
                0.118 * sin(phase)
                + 0.161 * step
                - 0.511 * twist
                + 0.427 * call
                - 0.357 * recoil
                - 0.441 * peal
                + 0.871 * fan
                - 0.161 * close,
            ),
            Y * (0.069 * cos(phase) - 0.203 * twist + 0.136 * recoil + 0.091 * peal),
        )
    for i, (pivot, a, r, n) in enumerate(horns):
        phase = p - i * 0.914
        key(
            n,
            Q(
                Y,
                0.231 * cos(phase)
                + 0.314 * step
                - 0.616 * tune
                + 0.479 * twist
                + 1.141 * call
                - 0.391 * recoil
                + 0.816 * peal
                - 0.327 * fan
                - 0.167 * close,
            )
            @ Q(
                Z,
                0.117 * sin(phase)
                - 0.317 * twist
                + 0.121 * call
                - 0.291 * recoil
                + 0.486 * fan,
            ),
            radial(a)
            * (
                0.041 * sin(phase)
                + 0.024 * step
                + 0.036 * tune
                - 0.107 * call
                + 0.069 * recoil
                + 0.129 * peal
                - 0.251 * stoop
            )
            + Y
            * (
                0.067 * cos(phase)
                - 0.041 * step
                - 0.189 * twist
                + 0.137 * echo
                + 0.171 * recoil
                - 0.289 * fan
            ),
        )
    center = origin + shift + body @ (hub - origin)
    target = V((0, -1.541, 1.182))
    key(
        "Note",
        Q(Y, 0.139 * sin(p) + 1.471 * flight),
        (body @ neck).inverted() @ (target - center) * flight,
    )
    size = 0.034 + 0.683 * twist + 0.987 * flight
    size += (0.001 - size) * cue(50, 54, 71, 86)
    b = rig.pose.bones["Note"]
    b.scale = (size,) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
