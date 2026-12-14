"""Chimney Ram • Drawing flue. Blender 4.3 -- model.glb."""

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
    "Chimney Ram", bpy.data.armatures.new("breathing_brick")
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
rng = random.Random(66288)
rand = rng.uniform
origin = V((0, 0, 1.037))
nape = V((0, -0.407, 1.236))
poll = V((0, -0.799, 1.497))
bones["Root"].head = origin
bones["Root"].tail = origin + 0.271 * F
joint("Neck", nape, poll, "Root")
joint("Head", poll, poll + 0.213 * F - 0.137 * Z, "Neck")
joint("Jaw", poll - 0.101 * Z, poll + 0.213 * F - 0.239 * Z, "Head")
joint("Tail", origin + 0.643 * Y, origin + 0.844 * Y - 0.231 * Z, "Root")
legs = {}
stacks = {}
for s in sides:
    a = V((s * 0.184, -0.391, 1.067))
    k = V((s * 0.231, -0.283, 0.611))
    h = V((s * 0.273, -0.491 + s * 0.121, 0.099))
    legs[f"Fore.{s}"] = a, k, h, h
    a = V((s * 0.212, 0.459, 1.114))
    k = V((s * 0.241, 0.221, 0.719))
    m = V((s * 0.258, 0.609, 0.379))
    h = V((s * 0.294, 0.551 - s * 0.127, 0.099))
    legs[f"Hind.{s}"] = a, k, m, h
    p = poll + V((0.143 * s, 0.047, 0.053))
    joint(f"Ear.{s}", p, p + 0.143 * s * X + 0.093 * Y, "Head")
    c = V((s * 0.341, -0.064, 1.109))
    top = c + V((s * 0.093, 0.089, 0.876 + s * 0.073))
    stacks[s] = c, top
    joint(f"Stack.{s}", c, top, "Root")
    for j in range(4):
        p = top + V((0.031 * s * j, 0.037 * j, 0.067 * j))
        joint(f"Cloud.{s}.{j}", p, p + 0.094 * Z, f"Stack.{s}")
for n, (a, k, m, h) in legs.items():
    joint(n + ".Thigh", a, k, "Root")
    joint(n + ".Shin", k, m, n + ".Thigh")
    if n.startswith("Hind"):
        joint(n + ".Hock", m, h, n + ".Shin")
    joint(
        n + ".Foot",
        h,
        h + 0.151 * F,
        n + ".Shin" if n.startswith("Fore") else n + ".Hock",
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


noise = np.random.default_rng(66768)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.036
fleck = (
    np.sin(0.471 * x + 0.911 * np.cos(0.067 * y)) * 0.033
    + np.cos(0.093 * y + 0.171 * x) * 0.029
)
coat = mesh.front = pigment(
    "Soot fleece", np.array((0.124, 0.103, 0.091)) + (grain + fleck)[:, :, None]
)
curl = finish("Burned fleece", (0.043, 0.033, 0.029))
coal = finish("Coal eye", (0.693, 0.074, 0.016), 0.211, 0.213, 0.773)
hoof = finish("Split hoof", (0.077, 0.047, 0.041), 0.246, 0.387)
horn = finish("Twisted horn", (0.183, 0.129, 0.083), 0.115, 0.416)
brick = pigment(
    "Firebrick",
    np.array((0.373, 0.193, 0.126)) + (grain * 1.44 + 0.611 * fleck)[:, :, None],
)
amber = finish("Coals", (0.619, 0.116, 0.019), 0.146, 0.391, 0.343)
smoke = finish("Smoke", (0.051, 0.044, 0.043))
mortar = finish("Black mortar", (0.021, 0.016, 0.014))
strip = finish("Ash iron", (0.189, 0.102, 0.047), 0.636, 0.431)
pearl = finish("Ivory", (0.477, 0.363, 0.221), 0.119, 0.379)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Root")
oval(origin, 0.391 * X, 0.763 * Y, 0.381 * Z, coat, w, 32, 20, (0.341, 0.191))


def tuft(p, d, r, w, m):
    tube(
        lambda t: p
        + d * t
        + V((0.016 * sin(6 * t), 0.026 * sin(4 * t), 0.023 * sin(5 * t))),
        lambda t: r * (1 - t**1.26),
        w,
        m,
        7,
        5,
    )


for i in range(521):
    a, b = rand(0, tau), rand(-1.31, 1.31)
    p = origin + V((0.371 * sin(a) * cos(b), 0.729 * cos(a) * cos(b), 0.376 * sin(b)))
    tuft(
        p,
        V((0.043 * sin(a), 0.119 * cos(a), rand(-0.261, -0.084))),
        rand(0.021, 0.063),
        w,
        amber if i % 41 == 0 else curl if i % 4 == 0 else coat,
    )
w = group("Tail")
oval(origin + V((0, 0.764, -0.111)), 0.071 * X, 0.121 * Y, 0.157 * Z, coat, w)
for i in range(26):
    tuft(
        origin + V((rand(-0.061, 0.061), 0.814, rand(-0.171, -0.036))),
        V((0, 0.081, -0.187)),
        0.024,
        w,
        curl,
    )
for n, (a, k, m, h) in legs.items():
    front = n.startswith("Fore")
    v = group(n + ".Thigh")
    u = group(n + ".Shin")
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.171 + 0.043 * sin(pi * t) - 0.069 * t,
        v,
        coat,
        21,
        16,
    )
    oval(k, 0.103 * X, 0.106 * Y, 0.131 * Z, coat, u)
    tube(
        lambda t: k.lerp(m, t),
        lambda t: 0.093 - 0.031 * t + 0.026 * sin(pi * t),
        u,
        coat,
        16,
        13,
    )
    if not front:
        u = group(n + ".Hock")
        oval(m, 0.083 * X, 0.086 * Y, 0.094 * Z, coat, u)
        tube(lambda t: m.lerp(h, t), 0.069, u, coat, 11, 13)
    for j in range(39):
        b = rand(0, tau)
        t = rand(0.267, 0.911)
        p = a.lerp(k, t) + (0.171 - 0.033 * t) * (X * sin(b) + Y * cos(b))
        tuft(
            p,
            V((0.036 * sin(b), 0.059 * cos(b), rand(-0.211, -0.069))),
            0.023,
            v,
            curl if j % 3 else coat,
        )
    w = group(n + ".Foot")
    oval(h + 0.033 * Z, 0.089 * X, 0.093 * Y, 0.089 * Z, coat, w)
    for s in sides:
        c = h + V((s * 0.046, -0.073, -0.02813))
        oval(c, 0.047 * X, 0.119 * Y, 0.07 * Z, hoof, w, 17, 10)
        arc(
            [
                c + V((s * 0.039, 0.049, 0.021)),
                c + V((s * 0.036, -0.074, 0.021)),
                c - 0.109 * Y,
            ],
            0.004,
            w,
            horn,
            11,
        )
    for j in range(12):
        a = tau * j / 12
        tuft(
            h + V((0.074 * sin(a), 0.079 * cos(a), 0.077)),
            V((0.014 * sin(a), 0.013 * cos(a), -0.121)),
            0.019,
            w,
            curl,
        )

w = group("Neck")
tube(lambda t: nape.lerp(poll, t), lambda t: 0.279 - 0.099 * t, w, coat, 23, 19)
for i in range(139):
    a = rand(0, tau)
    t = rand(0.111, 0.961)
    q = nape.lerp(poll, t) + (0.251 - 0.099 * t) * (
        X * sin(a) + V((0, 0.549, 0.814)) * cos(a)
    )
    tuft(q, V((0.039 * sin(a), 0.071, -0.211)), 0.039, w, curl if i % 3 else coat)
w = group("Head")
oval(poll, 0.173 * X, 0.189 * Y, 0.176 * Z, coat, w, 34, 18)
tube(
    lambda t: poll + t * V((0, -0.241, -0.171)),
    lambda t: 0.137 - 0.059 * t,
    w,
    coat,
    23,
    21,
)
q = poll + V((0, -0.244, -0.166))
oval(q, 0.079 * X, 0.081 * Y, 0.051 * Z, hoof, w)
jaw = group("Jaw")
oval(q + V((0, 0.056, -0.067)), 0.073 * X, 0.123 * Y, 0.044 * Z, curl, jaw)
for j in range(38):
    tuft(
        q + V((rand(-0.053, 0.053), rand(0.011, 0.107), -0.074)),
        V((0.021, 0.071, rand(-0.173, -0.061))),
        0.014,
        jaw,
        curl if j % 4 else horn,
    )
for s in sides:
    oval(q + V((s * 0.041, -0.066, 0.011)), 0.021 * X, 0.009 * Y, 0.013 * Z, mortar, w)
    h = poll + V((0.136 * s, -0.111, 0.027))
    d = V((s * 0.731, -0.661, 0.119)).normalized()
    u = d.cross(Z).normalized()
    oval(h, 0.049 * u, 0.033 * Z, 0.034 * d, mortar, w)
    oval(h + 0.027 * d, 0.021 * u, 0.021 * Z, 0.014 * d, coal, w)
    oval(h + 0.042 * d, 0.016 * u, 0.004 * Z, 0.003 * d, mortar, w)
    bead(h + 0.044 * d + 0.009 * Z, 0.004, w, pearl)
    arc(
        [h - 0.061 * u, h + 0.037 * Z + 0.022 * d, h + 0.054 * u + 0.046 * Z],
        0.016,
        w,
        horn,
        12,
    )
    e = poll + V((0.143 * s, 0.047, 0.053))
    oval(
        e + V((0.094 * s, 0.077, 0.046)),
        0.141 * V((0.716 * s, 0.674, 0.331)),
        0.053 * Z,
        0.034 * Y,
        coat,
        group(f"Ear.{s}"),
    )

    # Each horn grows behind the eye. The turn lies in the cheek plane,
    # so that the spiral ends on the poll and clears the nostrils.
    def curlpath(t):
        a = 6.416 * t - 0.531
        r = 0.216 - 0.114 * t
        return poll + V(
            (
                s * (0.129 + 0.219 * t + 0.031 * sin(4 * t)),
                0.147 + r * sin(a),
                -0.036 + r * cos(a),
            )
        )

    tube(curlpath, lambda t: 0.096 * (1 - t) ** 0.631, w, horn, 53, 13)
    for i in range(31):
        t = (i + 0.317) / 32
        r = 0.097 * (1 - t) ** 0.631
        d = (curlpath(t + 0.005) - curlpath(t - 0.005)).normalized()
        u = d.cross(X).normalized()
        ring(
            curlpath(t),
            r * u,
            r * d.cross(u),
            0.007 * (1 - t * 0.7),
            w,
            hoof if i % 4 else pearl,
            14,
            5,
        )

# Rings of individual firebrick, two open stacks and two unequal broken crowns.
for s, (c, top) in stacks.items():
    w = group(f"Stack.{s}")

    def point(t, a, r=0):
        return c.lerp(top, t) + V((sin(a), cos(a), 0)) * (
            0.134 + 0.066 * (1 - t) ** 2 + r
        )

    grid(17, 32, lambda t, v: (point(0.934 * t, tau * v, -0.013), w, (v, t)), mortar)
    oval(c.lerp(top, 0.743), 0.127 * X, 0.127 * Y, 0.021 * Z, mortar, w)
    for j in range(9):
        for i in range(11):
            if j == 8 and (i + 3 * s) % 6 < 2:
                continue
            a = tau * (i + 0.5 * (j % 2)) / 11

            def block(t, v):
                x, y = [
                    (-0.011, -0.037),
                    (0.011, -0.037),
                    (0.011, 0.019),
                    (-0.011, 0.019),
                    (-0.011, -0.037),
                ][round(v * 4)]
                return point(
                    0.049 + 0.109 * j + 0.103 * t, a + 0.261 * (1 if x > 0 else -1), y
                )

            grid(3, 4, lambda t, v: (block(t, v), w, (v, t)), brick)
            for t in [0, 1]:
                grid(
                    2,
                    3,
                    lambda u, v: (
                        point(
                            0.049 + 0.109 * j + 0.103 * t,
                            a + 0.261 * (2 * v - 1),
                            -0.037 + 0.056 * u,
                        ),
                        w,
                        (v, u),
                    ),
                    brick if t else mortar,
                )
    for z in [0.111, 0.479, 0.714]:
        tube(lambda t: point(z, t * tau, 0.018), 0.023, w, strip, 27, 8)
        for j in range(9):
            bead(point(z, tau * j / 9, 0.041), 0.011, w, horn)
    for j in range(4):
        t = j / 4
        arc(
            [
                c + X * s * 0.186,
                c + X * s * 0.199 - 0.069 * Z,
                c + X * s * 0.146 - Z * (0.286 + t * 0.163),
            ],
            lambda u: 0.024 * (1 - u),
            w,
            amber if j % 2 else brick,
            11,
        )
    for j in range(4):
        g = group(f"Cloud.{s}.{j}")
        p = top + V((0.031 * s * j, 0.037 * j, 0.067 * j))
        for i in range(15):
            q = p + V((rand(-0.084, 0.084), rand(-0.089, 0.066), rand(0, 0.097)))
            r = rand(0.006, 0.026)
            oval(q, r * X, r * Y, r * Z, smoke if i % 6 else amber, g, 7, 4)
    for j in range(2):
        p = V((s * 0.281, -0.391 + 0.624 * j, 1.287))
        arc(
            [
                c + 0.159 * X * s,
                c + 0.193 * X * s + 0.157 * Z,
                p + 0.114 * X * s,
                p - 0.091 * Z,
            ],
            0.043,
            group("Root"),
            hoof,
            17,
            7,
        )

mesh.finish("Clinker ram")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    mark = cue(3, 16, 25, 43)
    wind = cue(14, 27, 34, 51)
    leap = cue(21, 36, 41, 49)
    cast = cue(37, 50, 50.01, 69)
    skid = cue(51, 62, 68, 93)
    hit = beat("Hit", 0.019, 0.224, 0.296, 0.711)
    return_ = beat("Hit", 0.241, 0.552, 0.611, 0.979)
    proud = beat("Victory", 0.031, 0.311, 0.446, 0.884)
    scent = beat("Victory", 0.311, 0.577, 0.673, 1)
    hush = beat("Yield", 0.021, 0.937)
    dim = beat("Yield", 0.317, 0.963)
    breath = sin(p)
    shift = V(
        (
            0.023 * breath + 0.057 * step * cos(p) + 0.046 * mark - 0.114 * hit,
            0.017 * cos(p) + 0.133 * mark - 0.431 * cast + 0.106 * hit - 0.063 * proud,
            -0.061
            + 0.021 * breath
            + 0.043 * step * cos(2 * p)
            - 0.104 * mark
            + 0.201 * leap
            - 0.099 * cast
            - 0.091 * skid
            - 0.136 * hit
            + 0.079 * proud
            - 0.271 * hush,
        )
    )
    body = Q(
        Z,
        0.026 * breath
        + 0.077 * step * sin(p)
        + 0.191 * mark
        - 0.116 * cast
        - 0.287 * hit
        + 0.163 * proud
        - 0.274 * scent,
    ) @ Q(
        X,
        0.023 * cos(p)
        + 0.069 * step * cos(p)
        + 0.074 * mark
        - 0.269 * leap
        + 0.139 * cast
        + 0.106 * skid
        - 0.173 * hit
        - 0.136 * proud
        + 0.184 * hush,
    )
    key("Root", body, shift)
    key(
        "Neck",
        Q(
            X,
            0.034
            + 0.049 * breath
            + 0.073 * step
            + 0.114 * mark
            - 0.229 * wind
            + 0.379 * cast
            - 0.146 * hit
            - 0.237 * proud
            + 0.141 * scent
            + 0.316 * hush,
        )
        @ Q(
            Z,
            0.049 * cos(p) - 0.247 * wind + 0.066 * cast + 0.221 * hit - 0.351 * scent,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.091 * sin(p)
            - 0.061 * step
            + 0.344 * wind
            - 0.077 * cast
            - 0.179 * hit
            + 0.471 * proud
            - 0.471 * scent
            + 0.171 * hush,
        )
        @ Q(
            X,
            0.041
            + 0.061 * cos(p)
            + 0.113 * mark
            - 0.164 * wind
            + 0.321 * cast
            + 0.113 * hit
            - 0.173 * proud
            + 0.211 * dim,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            -0.043
            - 0.045 * breath
            - 0.098 * step
            - 0.176 * mark
            - 0.034 * cast
            - 0.221 * hit
            - 0.296 * proud,
        ),
    )
    key(
        "Tail",
        Q(
            Y,
            0.144 * breath
            + 0.171 * step
            - 0.271 * mark
            + 0.411 * cast
            - 0.347 * hit
            + 0.431 * scent
            - 0.227 * hush,
        ),
    )
    for s in sides:
        phase = p + 0.531 * s
        key(
            f"Ear.{s}",
            Q(
                X,
                0.171 * sin(phase)
                + 0.148 * step
                + 0.233 * mark
                - 0.331 * cast
                + 0.419 * hit
                - 0.327 * proud
                + 0.137 * hush,
            ),
        )
        key(
            f"Stack.{s}",
            Q(
                Y,
                s
                * (
                    0.031 * sin(phase)
                    + 0.081 * step
                    - 0.074 * mark
                    + 0.116 * cast
                    + 0.091 * hit
                    - 0.047 * proud
                    + 0.063 * hush
                ),
            ),
        )
        for j in range(4):
            smoke = f"Cloud.{s}.{j}"
            pressure = (wind if s < 0 else mark) - (mark if s < 0 else wind)
            key(
                smoke,
                Q(
                    Y,
                    0.314 * sin(phase + j)
                    - 0.541 * pressure
                    + 0.417 * cast
                    - 0.381 * hit
                    + 0.194 * scent,
                ),
                V(
                    (
                        0.031 * sin(phase + j) + 0.064 * step + 0.081 * pressure,
                        0.073 * cos(phase + j)
                        + 0.091 * step
                        + 0.107 * cast
                        - 0.089 * hit
                        + 0.116 * proud,
                        0.041 * sin(phase + j)
                        + 0.123 * pressure
                        + 0.041 * cast
                        + 0.074 * hit
                        + 0.163 * proud
                        - 0.139 * dim,
                    )
                ),
            )
            b = rig.pose.bones[smoke]
            r = max(
                0.003,
                1
                + 0.131 * cos(phase + j)
                + 0.741 * pressure
                + 0.284 * cast
                + 0.117 * hit
                + 0.213 * proud
                - 0.951 * dim,
            )
            b.scale = (r,) * 3
            b.keyframe_insert("scale", frame=round(t * counts[name]))
    for i, (n, (a, k, m, h)) in enumerate(legs.items()):
        fore = n.startswith("Fore")
        phase = (t + [0.086, 0.451, 0.586, 0.951][i]) % 1
        swing = max(0, (phase - 0.507) / 0.493)
        stride = 1 - 2 * phase / 0.507 if phase < 0.507 else -1 + 2 * ease(swing)
        lift = step * sin(pi * swing) ** 2
        dest = h + step * F * 0.251 * stride + Z * 0.124 * lift
        if fore:
            lead = i == 0
            dest += Z * (
                (0.413 if lead else 0.371) * leap
                + (0.153 if lead else 0.107) * cast
                + (0.063 if lead else 0.132) * proud
                + 0.061 * hit
            )
            dest += V(
                (0.132 if lead else -0.09, -0.481 if lead else -0.438, 0)
            ) * cast + F * (0.182 * leap + 0.074 * proud)
        wrist = Q(
            X,
            0.232 * lift + (0.351 * leap - 0.173 * cast + 0.151 * proud if fore else 0),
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
