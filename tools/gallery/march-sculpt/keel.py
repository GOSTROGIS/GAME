"""Davo Keel, the salt warden. Run after restoring his Afterward submission."""

import sys, bpy, bmesh
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt, atan2
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Afterward skeletal rig"]
body = bpy.data.objects["Davo Keel"]
m = bmesh.new()
m.from_mesh(body.data)
layer = m.verts.layers.deform.active
discard = []
# Preserve both sleeves, the free hand, shoulders and the harness under
# the cape. The former single-valve face and rigid skirt are replaced.
for v in m.verts:
    name = body.vertex_groups[max(v[layer].keys(), key=v[layer].get)].name
    v.co *= 0.5
    if name == "Body":
        if any(f.material_index in (0, 1, 13, 14, 15) for f in v.link_faces):
            discard.append(v)
    elif name in ("Shutter scallop", "Salt hand-1.distal", "Salt hand1.distal"):
        discard.append(v)
    elif name.startswith("Salt hand"):
        v.co.y -= (
            max(0, 1.12 - v.co.z) * 0.44
            if name.startswith("Salt hand1.")
            else max(0, v.co.z - 1.258) * 0.55
        )
        if name.startswith("Salt hand1."):
            t = min(1, max(0, (1.171 - v.co.z) / 0.142))
            v.co += V((0.013, -0.074, 0)) * t
bmesh.ops.delete(m, geom=discard, context="VERTS")
m.to_mesh(body.data)
m.free()

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["Shutter scallop"].name = "Head"


def joint(name, p, parent=None):
    obj = bones.get(name) or bones.new(name)
    obj.head = V(p)
    obj.tail = obj.head + Z * 0.07
    obj.parent = bones[parent] if parent else None


root = V((0, 0, 1.034))
hinge = V((0.012, -0.123, 1.604))
grip = V((-0.427, -0.182, 1.44))
joint("Root", (0, 0, 0.5))
joint("Body", root, "Root")
joint("Salt shutter neck", (0.015, 0, 1.46), "Body")
joint("Head", (0.012, -0.027, 1.541), "Salt shutter neck")
joint("Lamp", (-0.088, -0.232, 1.103), "Body")
for s in (-1, 1):
    joint(f"Shutter.{s}", hinge + X * s * 0.031, "Head")
    joint(f"Palp.{s}", hinge + X * s * 0.064, "Head")
    joint(f"Cloak.{s}", (s * 0.19, 0.026, 1.454), "Body")
    arm = f"Saltwork sleeve{s}"
    hand = f"Salt hand{s}"
    joint(arm + ".proximal", (s * 0.201, 0.02, 1.454), "Body")
    joint(arm + ".distal", (s * 0.317, 0.02, 1.337), arm + ".proximal")
    joint(
        hand + ".proximal",
        (-0.372, 0, 1.271) if s < 0 else (0.356, 0.016, 1.157),
        arm + ".distal",
    )
    joint(
        hand + ".distal", grip if s < 0 else (0.394, -0.112, 1.034), hand + ".proximal"
    )
joint("Tide crook", grip, "Salt hand-1.distal")
joint("Wrack", grip + V((-0.093, 0, 0.348)), "Tide crook")
sectors = 14
chips = 19
for i in range(sectors):
    a = tau * i / sectors
    joint(f"Mantle.{i}", (0.371 * sin(a), -0.312 * cos(a), 0.276), "Root")
for i in range(chips):
    joint(f"Salt.{i}", (0, 0, 1.629), "Root")
bpy.ops.object.mode_set(mode="OBJECT")

b = portrait(rig)
rng = Random(251)
front = paint("Salt wharf", folder / "march-concepts/davo_keel.webp")
back = paint("Shawl and mantle", folder / "march-back-paintings/davo_keel-rear.webp")
leather = material("Tarred leather", (0.054, 0.025, 0.018))
hemp = material("Salted hemp", (0.242, 0.143, 0.079))
wine = material("Plum selvedge", (0.139, 0.03, 0.025))
brass = material("Tarnish", (0.274, 0.146, 0.058))
brass.metallic = 0.67
iron = material("Weathered iron", (0.056, 0.038, 0.029))
iron.metallic = 0.54
ink = material("Mouth of the deep", (0.013, 0.006, 0.009))
flesh = material("Dockside clay", (0.193, 0.092, 0.077))


def cloth(name, fn, n, m, mat, dye):
    obj = b.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 627, 1 - y / 627))(
            *dye((i % (n + 1)) / n, (i // (n + 1)) / m)
        ),
    )
    return obj


def profile(name, pos, rows, mat, dye=None, n=30, turn=Q()):
    def surf(u, v):
        z, w, d, y = rows[round(v * (len(rows) - 1))]
        return pos + turn @ V((w * sin(tau * u), y - d * cos(tau * u), z))

    if dye:
        return cloth(name, surf, n, len(rows) - 1, mat, dye)
    return b.grid(name, surf, n, len(rows) - 1, mat)


def globe(name, p, r, mat, n=16, turn=Q()):
    def point(u, v):
        t = pi * (v - 0.5)
        return p + turn @ V(
            (r[0] * sin(tau * u) * cos(t), -r[1] * cos(tau * u) * cos(t), r[2] * sin(t))
        )

    b.grid(name, point, n, n // 2, mat)


def spin(name, p, pairs, mat, n=24, turn=Q()):
    profile(name, p, [(z, r, r, 0) for z, r in pairs], mat, None, n, turn)


def band(name, p, w, d, r, mat, turn=Q()):
    b.tube(
        name,
        lambda u: p + turn @ V((w * sin(tau * u), -d * cos(tau * u), 0)),
        lambda u: r,
        mat,
        40,
    )


def line(a, c, r, mat):
    b.tube("Binding", lambda u: a.lerp(c, u), lambda u: r, mat, 5)


# Oyster mantle. Three overlapping skirts of living shell with the rolled
# leading lip weighted between neighbouring radial muscles. The undersole
# stays on the floor while the flanks glide over it.
b.bone = "Root"
profile(
    "Sole",
    V(),
    [
        (0, 0.01, 0.01, 0),
        (0, 0.411, 0.312, 0),
        (0.057, 0.514, 0.381, 0),
        (0.246, 0.36, 0.288, 0),
        (0.682, 0.292, 0.213, 0),
    ],
    front,
    lambda u, v: (278 + 29 * sin(tau * u), 557 - 61 * v),
)
salt = material("Salt rim", (0.343, 0.248, 0.166))
for layer in range(3):

    def mantle(u, v):
        a = tau * u
        ripple = (
            0.024 * sin(13 * a + 1.3 * layer + 3 * v)
            + 0.012 * cos(21 * a - 4 * v)
            + 0.006 * sin(43 * a + 2 * v)
        )
        edge = 1 - v
        crest = (
            0.042 * sin(13 * a + layer * 1.3 - 0.48)
            + 0.016 * cos(27 * a)
            + 0.006 * sin(41 * a)
        ) * edge**3
        z = (
            0.079
            + 0.169 * layer
            + (0.982 - 0.163 * layer) * v
            + crest
            + 0.089 * layer * cos(3 * a + 1.53 * layer) * edge**2
            + 0.043 * layer * sin(a * 8 + layer) * edge**2
        )
        r = (
            0.244
            + 0.146 * edge
            + (0.352 - 0.114 * layer) * edge ** (3.3 + layer)
            + 0.041 * sin(4 * a + 3 * v) * edge
            + ripple * (1.1 + edge)
        )
        if layer == 0:
            z = max(0.028, z)
        return V((r * sin(a), -(r * 0.806 - 0.015 * cos(7 * a)) * cos(a), z))

    def muscle(obj):
        groups = [obj.vertex_groups.new(name=f"Mantle.{i}") for i in range(sectors)]
        spine = obj.vertex_groups.new(name="Body")
        for vert in obj.data.vertices:
            x, y, z = vert.co
            a = atan2(x, -y / 0.806) * sectors / tau % sectors
            i = int(a)
            f = a - i
            w = min(1, max(0, (0.988 - z) * 1.88))
            top = min(1, max(0, (z - 0.541) * 1.92))
            spine.add([vert.index], top, "REPLACE")
            obj.vertex_groups["Root"].add([vert.index], (1 - top) * (1 - w), "REPLACE")
            for j, mix in [(i, 1 - f), (i + 1, f)]:
                groups[j % sectors].add([vert.index], (1 - top) * w * mix, "REPLACE")

    def dye(u, v):
        x, y, z = mantle(u, v)
        return (
            310 + (0.86 if layer == 1 else -1) * x * 238,
            (549 if layer == 1 else 564) - z * 258 + 17 * sin(53 * u + 2 * v),
        )

    obj = cloth("Tidal folds", mantle, 168, 34, front if layer == 1 else back, dye)
    muscle(obj)

    def roll(u, v):
        p = mantle(u, 0)
        return p + V(
            (
                0.012 * sin(tau * u) * sin(tau * v),
                -0.012 * cos(tau * u) * sin(tau * v),
                0.012 * cos(tau * v),
            )
        )

    obj = cloth(
        "Rolled lip",
        roll,
        168,
        7,
        front,
        lambda u, v: (278 + 37 * sin(26 * u), 522 + 7 * cos(tau * v)),
    )
    muscle(obj)

    def underside(u, v):
        p = mantle(u, 0)
        return p + V((-0.202 * v * sin(tau * u), 0.169 * v * cos(tau * u), 0.098 * v))

    obj = cloth(
        "Underskirt",
        underside,
        168,
        5,
        front,
        lambda u, v: (284 + 42 * sin(53 * u), 544 - 33 * v),
    )
    muscle(obj)

# Coat and salt-scarred cloak, fitted over the Afterward doublet.
b.bone = "Body"
profile(
    "Jerkin",
    V(),
    [
        (0.963, 0.254, 0.205, 0),
        (1.101, 0.256, 0.207, 0),
        (1.216, 0.248, 0.183, 0),
        (1.361, 0.267, 0.188, 0),
        (1.468, 0.251, 0.153, 0),
        (1.507, 0.159, 0.117, 0),
    ],
    back,
    lambda u, v: (302 + 37 * sin(tau * u), 216 - 73 * v),
)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Cloak" + k
    for j in range(2):

        def cloak(u, v):
            a = u if s > 0 else 1 - u
            start = 1.293 - 0.117 * j + 0.16 * (1 - v)
            stop = 2.43 + 0.13 * j + 0.117 * s - 0.083 * sin(11 * v)
            angle = start + (stop - start) * a
            r = (
                0.492
                - 0.307 * v**1.56
                + 0.029 * sin(22 * a + 4 * v)
                + 0.011 * cos(69 * a - 6 * v)
                + 0.019 * j
            )
            hem = (
                0.305
                + 0.241 * j
                + 0.253 * (1 - a) ** 3
                + 0.102 * a
                + 0.023 * sin(5 * a + 2 * s)
                + 0.043 * sin(15 * a + j)
                + 0.016 * cos(67 * a)
                + 0.008 * cos(131 * a)
            )
            return V(
                (
                    s * r * sin(angle),
                    -0.767 * r * cos(angle) + 0.049 * a,
                    hem + (1.479 - hem) * v,
                )
            )

        cloth(
            "Wine cloak",
            cloak,
            55,
            32,
            back,
            lambda u, v: (214 + 12 * sin(13 * u) + 6 * j, 295 - 145 * v),
        )
        b.tube("Ravelling", lambda t: cloak(t, 0), lambda t: 0.0035, wine, 58)
    b.bone = "Body"
    for j in range(2):

        def cape(u, v):
            a = pi * (u if s > 0 else 1 - u)
            radius = 0.326 + 0.027 * j - 0.189 * v**1.3 + 0.012 * cos(19 * a + v * 4)
            return V(
                (
                    s * radius * sin(a),
                    -0.752 * radius * cos(a),
                    1.354
                    + 0.041 * j
                    + 0.153 * v
                    - 0.028 * sin(a)
                    - 0.048 * max(0, -cos(a)) ** 3 * (1 - v)
                    + 0.013 * sin(17 * a + 2 * v),
                )
            )

        cloth(
            "Short mantle",
            cape,
            64,
            19,
            back,
            lambda u, v: (224 + 13 * sin(11 * u), 177 - 43 * v),
        )
        b.tube("Braid", lambda t: cape(t, 0.04), lambda t: 0.0035, hemp, 62)
    for side in (-1, 1):

        def strap(t):
            return V(
                (
                    s * (0.434 * t - 0.212),
                    side * (0.142 + 0.084 * sin(pi * t) + 0.006 * s),
                    1.138 + 0.332 * t,
                )
            )

        cloth(
            "Cross belt",
            lambda u, v: strap(v) + X * (u - 0.5) * 0.052,
            4,
            28,
            back,
            lambda u, v: (269 + 10 * u + 63 * v, 212 - 59 * v),
        )
        for edge in (-1, 1):
            b.tube(
                "Stitched edge",
                lambda t: strap(t) + X * edge * 0.026,
                lambda t: 0.0037,
                leather,
            )
        for i in range(6):
            globe(
                "Rivet",
                strap(0.105 + 0.154 * i) + Y * 0.005 * side,
                (0.006, 0.006, 0.006),
                brass,
                10,
            )
    p = V((0.201 * s, 0.167 * s, 1.013))
    q = Q(Z, -0.61) @ Q(Y, 0.156 * s)
    profile(
        "Ration bag",
        p,
        [
            (-0.147, 0.01, 0.01, 0),
            (-0.139, 0.092, 0.048, 0),
            (-0.094, 0.102, 0.058, 0),
            (0.038, 0.087, 0.047, 0),
            (0.091, 0.079, 0.013, 0),
        ],
        back,
        lambda u, v: (372 + 23 * sin(tau * u), 302 - 48 * v),
        turn=q,
    )
    line(p + Z * 0.05, p + Z * 0.144, 0.019, leather)
    globe("Fastener", p + q @ (Y * s * 0.057), (0.011, 0.009, 0.011), brass)
    # A line of seaweed-faded patches below the belt.
    for j in range(3):

        def patch(u, v):
            a = s * (0.219 + 0.371 * j + 0.413 * u + 0.107 * sin(5 * v))
            r = 0.376 - 0.075 * v + 0.016 * cos(11 * u + 4 * v)
            return V(
                (
                    r * sin(a),
                    -0.83 * r * cos(a),
                    0.634
                    + 0.097 * j
                    + (0.433 - 0.074 * j) * v
                    + 0.033 * sin(17 * u)
                    + 0.011 * sin(43 * u),
                )
            )

        cloth(
            "Tabard",
            patch,
            24,
            16,
            back,
            lambda u, v: (337 + 23 * u + 14 * j, 326 - v * 62),
        )
# The tide hood bunches up under the hinge. Pull the reverse fabric
# between the shoulder blades without obscuring the salt straps.
for j in range(3):

    def hood(u, v):
        a = (u - 0.5) * pi
        r = 0.187 + 0.025 * j + 0.016 * sin(pi * v) + 0.009 * sin(11 * a)
        return V(
            (
                r * sin(a),
                0.022 + 0.857 * r * cos(a),
                1.48 - 0.061 * j * cos(a) + 0.083 * v + 0.007 * cos(a * 17 + v),
            )
        )

    cloth(
        "Hood", hood, 48, 13, back, lambda u, v: (359 - 103 * u, 119 + j * 9 - 14 * v)
    )
    b.tube("Knotted edge", lambda t: hood(t, 0.04), lambda t: 0.004, wine)
for j in range(2):
    p = V((0, 0, 1.076 + 0.069 * j))
    q = Q(Y, 0.144 * (-1) ** j)
    profile(
        "Salt strap",
        p,
        [(-0.033, 0.297, 0.239, 0), (0.035, 0.297, 0.239, 0)],
        back,
        lambda u, v: (310 + 51 * sin(tau * u), 236 - v * 16),
        turn=q,
    )
    for s in (-1, 1):
        band("Binding", p + q @ (s * 0.033 * Z), 0.297, 0.239, 0.004, leather, q)
band("Ring", V((0.085, -0.252, 1.104)), 0.037, 0.043, 0.007, brass, Q(X, pi / 2))
line(V((0.085, -0.25, 1.139)), V((0.085, -0.26, 1.093)), 0.005, brass)

# Caged oil lamp and double suspension.
b.bone = "Lamp"
p = V((-0.091, -0.33, 0.87))
line(p + Z * 0.13, V((-0.088, -0.232, 1.103)), 0.005, brass)
band("Loop", p + 0.129 * Z, 0.022, 0.034, 0.005, iron, Q(X, pi / 2))
spin(
    "Vent crown",
    p,
    [(0.081, 0.087), (0.091, 0.074), (0.115, 0.028), (0.122, 0.025), (0.122, 0)],
    iron,
)
spin(
    "Cup",
    p,
    [(-0.11, 0), (-0.108, 0.041), (-0.089, 0.073), (-0.083, 0.083), (-0.076, 0.072)],
    iron,
)
amber = material("Oil wick", (0.706, 0.266, 0.048))
amber.use_nodes = True
shader = amber.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.387, 0.075, 1)
shader.inputs["Emission Strength"].default_value = 1.34
spin(
    "Horn",
    p,
    [(-0.081, 0.054), (-0.021, 0.065), (0.03, 0.062), (0.083, 0.051)],
    amber,
    10,
)
for i in range(10):
    off = V((0.072 * sin(i * tau / 10), 0.072 * cos(i * tau / 10), 0))
    line(p + off - 0.092 * Z, p + off + 0.088 * Z, 0.004, iron)
for z in (-0.081, -0.019, 0.055, 0.086):
    band("Cage", p + Z * z, 0.076, 0.076, 0.0045, brass)
# Replace the foreshortened web of fingers clinging to the painted crook.
b.bone = "Salt hand-1.distal"
globe("Palm", grip + Y * 0.022, (0.046, 0.046, 0.073), flesh, 20)
for i in range(4):

    def finger(t):
        a = 3.58 * t - 1.918
        return grip + V(
            (0.034 * sin(a), -0.037 * cos(a), 0.043 - 0.023 * i - 0.009 * t)
        )

    b.tube("Curl", finger, lambda t: 0.014 - 0.004 * t, flesh, 17)
    globe("Nail", finger(0.896) - Y * 0.007, (0.006, 0.003, 0.008), hemp, 12)
line(
    grip + X * 0.033 + Y * 0.007, grip + X * 0.021 - Y * 0.027 + Z * 0.043, 0.016, flesh
)
b.bone = "Salt hand1.distal"
line(V((0.377, -0.083, 1.06)), V((0.385, -0.131, 1.013)), 0.041, flesh)
globe("Palm", V((0.389, -0.138, 0.998)), (0.048, 0.043, 0.066), flesh, 16)
for i in range(4):

    def digit(u):
        return V(
            (
                0.357 + 0.021 * i + 0.007 * sin(u * pi),
                -0.144 - 0.024 * u - 0.017 * u * u,
                0.987 - 0.106 * u + 0.009 * cos(i * 2),
            )
        )

    b.tube("Finger", digit, lambda u: 0.013 - 0.004 * u, flesh, 15)
line(V((0.354, -0.128, 1.017)), V((0.326, -0.168, 0.951)), 0.016, flesh)
b.bone = "Tide crook"


def wood(h):
    return grip + V((0.09 * h + 0.023 * sin(5 * h), 0.074 * h, h))


cloth(
    "Sea-worn crook",
    lambda u, v: wood(-1.192 + 1.543 * v)
    + V((0.022 * sin(tau * u), 0.022 * cos(tau * u), 0)),
    22,
    39,
    front,
    lambda u, v: (163 + 23 * v + 3 * cos(tau * u), 504 - v * 386),
)
for h in (-1.181, -0.21, -0.153, 0.119, 0.181, 0.308):
    spin(
        "Tide mark",
        wood(h),
        [(-0.017, 0.022), (-0.01, 0.031), (0.011, 0.031), (0.017, 0.022)],
        iron,
        20,
    )
    band("Braid", wood(h), 0.031, 0.031, 0.003, brass)
crown = wood(0.347)


def arc(t):
    return crown + V(
        (-0.251 * t, 0.007 * sin(t * 8), 0.053 * sin(t * pi) - 0.145 * t * t)
    )


def hook(u, v):
    a = tau * v
    return arc(u) + V(
        (-0.004 * u, 0.011 * cos(a), 0.023 * sin(a) * (1 + 0.31 * cos(u * 11)))
    ) * (1 - u**4)


b.grid("Tidal crescent", hook, 36, 10, iron)
b.tube("Fluting", lambda t: arc(t) - Y * 0.011, lambda t: 0.003 * (1 - t), brass, 27)
band("Toll hoop", arc(0.37) - Z * 0.014, 0.033, 0.044, 0.006, brass, Q(X, pi / 2))
b.bone = "Wrack"
for j in range(3):

    def strand(u, v):
        return arc(0.376) + V(
            (
                -0.056 * u * (j + 1) + 0.017 * sin(17 * u + j) + 0.021 * (v - 0.5),
                0.024 * sin(11 * u + v + j),
                -(0.265 + 0.057 * j) * u,
            )
        )

    cloth("Wrack", strand, 31, 4, front, lambda u, v: (247 + 8 * v, 311 + 82 * u))

# Recessed, nacre-lined face. This warden has a mantle instead of a mouth.
# Two long eyes high on the inner fold are visible as the shutters open.
b.bone = "Head"
gum = material("Abalone lip", (0.168, 0.066, 0.079))
pearl = material("Pearl", (0.541, 0.414, 0.326))
pearl.roughness = 0.342
iris = material("Deep sea glass", (0.039, 0.162, 0.175))
foam = material("Salt crystals", (0.726, 0.752, 0.692))


# A ridged grey hood curls up over the orbital surfaces.
def hoodskin(u, v):
    a = tau * u
    e = (v - 0.5) * pi
    r = cos(e) * (0.142 + 0.007 * sin(a * 16 + 2 * e) + 0.002 * sin(a * 41 - e))
    return hinge + V((r * sin(a), 0.078 - 0.761 * r * cos(a), 0.091 + 0.13 * sin(e)))


cloth(
    "Cowl",
    hoodskin,
    76,
    32,
    front,
    lambda u, v: (322 + 16 * sin(tau * u), 118 - 24 * v),
)
for i in range(19):
    a = (i - 9) * 0.149

    def radial(t):
        e = (t - 0.5) * 2.366
        return hinge + V(
            (
                0.145 * sin(a) * cos(e),
                0.073 - 0.107 * cos(a) * cos(e),
                0.094 + 0.127 * sin(e),
            )
        )

    b.tube(
        "Gill",
        radial,
        lambda t: 0.001 + 0.004 * sin(pi * t),
        leather if i % 3 else gum,
        20,
    )
for s in (-1, 1):
    eye = hinge + V((0.047 * s, -0.047, 0.109))
    globe("Socket", eye + Y * 0.014, (0.051, 0.028, 0.036), gum, 24)
    globe("Cornea", eye, (0.037, 0.02, 0.016), pearl, 22)
    globe("Turquoise", eye - Y * 0.019, (0.014, 0.005, 0.014), iris, 18)
    globe("Pupil", eye - Y * 0.024, (0.008, 0.004, 0.012), ink, 16)
    globe(
        "Catchlight",
        eye - Y * 0.029 - X * 0.004 + Z * 0.007,
        (0.003, 0.002, 0.003),
        foam,
        10,
    )
    for j in range(6):

        def lid(t):
            return eye + V(
                (
                    s * (0.104 * t - 0.044),
                    -0.014 + 0.019 * t + 0.007 * j,
                    0.008 * j + 0.014 * sin(pi * t) + 0.029 * t - 0.009,
                )
            )

        b.tube(
            "Lid",
            lid,
            lambda t: 0.004 + 0.006 * sin(pi * t),
            leather if j % 2 else gum,
            21,
        )
    b.tube(
        "Lower eyelid",
        lambda t: eye
        + V(
            (s * (0.091 * t - 0.044), -0.011 + 0.019 * t, -0.016 * sin(pi * t) - 0.004)
        ),
        lambda t: 0.003 + 0.005 * sin(pi * t),
        gum,
        20,
    )
    b.bone = f"Palp.{s}"
    for j in range(6):

        def feeler(t):
            return hinge + V(
                (
                    s
                    * (
                        0.017 + 0.016 * j + 0.021 * sin(t * pi) + 0.005 * cos(8 * t + j)
                    ),
                    0.006 * j - 0.096 * t + 0.011 * sin(5 * t),
                    0.088 * (1 - t) - 0.017 * t - 0.028 * sin(2 * t + j) * t,
                )
            )

        b.tube(
            "Palp",
            feeler,
            lambda t: 0.012 * (1 - t) + 0.0021,
            gum if j % 2 else leather,
            21,
        )
        globe("Tip", feeler(1), (0.004, 0.004, 0.004), pearl, 10)
    b.bone = "Head"

# The shell is four double-walled fans. Model the projecting flutes, the
# growth ridges crossing them, the rim and the shadowed inner nacre.
for backplate in (False, True):
    for s in (-1, 1):
        b.bone = "Head" if backplate else f"Shutter.{s}"

        def valve(u, v):
            a = u * 1.84
            flute = cos(7 * tau * u)
            h = 0.006 * sin(104 * v + 0.83 * sin(34 * u)) + 0.002 * cos(
                166 * v + u * 22
            )
            r = v * (1 + 0.038 * flute * v**4 + 0.008 * sin(u * 43))
            sign = 1 if backplate else -1
            y = (0.087 if backplate else -0.21) + sign * (
                0.014 * flute * max(v, 0) ** 0.53
                + 0.049 * sin(pi * v)
                + h * v
                - 0.108 * (sin(a * 0.905) * v) ** 2
            )
            return V(
                (
                    0.012 + s * (0.213 * sin(a) * r - 0.002),
                    y,
                    1.604 + 0.283 * cos(a) * r + 0.003 * flute * r,
                )
            )

        def dye(u, v):
            a = u * 1.84
            return (
                (305 if backplate else 319)
                + s * (49 if backplate else 55) * sin(a) * v,
                84 - (66 if backplate else 65) * cos(a) * v,
            )

        cloth("Fluted fan", valve, 77, 45, back if backplate else front, dye)
        interior = Y * (0.012 if not backplate else -0.012)
        b.grid("Lining", lambda u, v: valve(u, v) + interior, 52, 24, hemp)
        b.grid("Lip", lambda u, v: valve(u, 1) + v * interior, 77, 3, gum)
        b.grid("Seam", lambda u, v: valve(0, u) + v * interior, 45, 3, pearl)
        b.tube("Nacre edge", lambda t: valve(t, 1), lambda t: 0.0035, pearl, 78)
        for i in range(8):

            def rib(t):
                return valve(i / 7, 0.023 + 0.977 * t)

            b.tube(
                "Projected flute",
                rib,
                lambda t: 0.0017 + 0.0027 * sin(pi * t),
                hemp,
                32,
            )
            for j in range(3):
                p = rib(0.728 + 0.119 * j)
                globe("Salt stud", p, (0.004, 0.005, 0.004), pearl, 9)
        for r in (0.354, 0.589, 0.812, 0.941):
            b.tube(
                "Growth",
                lambda t: valve(t, r + 0.009 * cos(34 * t)),
                lambda t: 0.00165,
                hemp,
                69,
            )

# The expelled spray breaks into irregular cubic halite grains.
for i in range(chips):
    b.bone = f"Salt.{i}"
    for j in range(3):
        p = V(
            (
                rng.uniform(-0.028, 0.028),
                rng.uniform(-0.035, 0.035),
                1.629 + rng.uniform(-0.045, 0.045),
            )
        )
        q = Q(X, rng.uniform(0, pi)) @ Q(Y, rng.uniform(0, pi))
        r = rng.uniform(0.008, 0.019)
        profile(
            "Halite",
            p,
            [
                (-r, 0, 0, 0),
                (-r, 0.83 * r, r, 0),
                (0.68 * r, r, 0.92 * r, 0),
                (0.93 * r, 0.73 * r, 0.67 * r, 0),
                (0.93 * r, 0, 0, 0),
            ],
            foam if j else pearl,
            None,
            4,
            q,
        )
finish(body, rig, None)

counts = dict(Idle=94, Move=36, Attack=58, Hit=17, Victory=60, Yield=50)


def pose(name, t, p, key, beat):
    tide = sin(p) if name == "Idle" else 0
    surge = sin(p) if name == "Move" else 0
    load = beat("Attack", 0.026, 0.272, 0.336, 0.526)
    openwide = beat("Attack", 0.145, 0.362, 0.553, 0.652)
    lunge = beat("Attack", 0.353, 0.54, 0.586, 0.819)
    snap = beat("Attack", 0.541, 0.638, 0.672, 0.76)
    pull = beat("Attack", 0.63, 0.816, 0.867, 1)
    hit = beat("Hit", 0, 0.172, 0.258, 0.83)
    recoil = beat("Hit", 0.179, 0.41, 0.497, 1)
    reveal = beat("Victory", 0.032, 0.38, 0.724, 0.953)
    turn = beat("Victory", 0.223, 0.549)
    scatter = beat("Victory", 0.372, 0.563, 0.694, 0.957)
    curl = beat("Yield", 0.04, 0.348, 0.417, 0.682)
    sink = beat("Yield", 0.254, 0.833)
    shut = beat("Yield", 0.502, 0.877)
    lean = (
        0.019 * tide
        + 0.063 * surge
        - 0.211 * load
        + 0.432 * lunge
        + 0.082 * snap
        - 0.077 * pull
        - 0.232 * hit
        + 0.094 * recoil
        - 0.153 * reveal
        + 0.116 * turn
        + 0.322 * sink
    )
    tilt = (
        0.047 * surge
        + 0.082 * load
        - 0.094 * lunge
        + 0.12 * hit
        - 0.048 * scatter
        + 0.135 * sink
    )
    twist = (
        0.05 * tide
        + 0.083 * surge
        + 0.194 * load
        - 0.131 * lunge
        + 0.088 * recoil
        + 0.142 * reveal
        - 0.374 * turn
        - 0.147 * curl
    )
    bodyq = Q(X, lean) @ Q(Y, tilt) @ Q(Z, twist)
    shift = Z * (
        0.012 * tide
        - 0.024 * surge**2
        - 0.063 * load
        - 0.082 * lunge
        - 0.047 * hit
        - 0.162 * sink
    ) - Y * (0.13 * lunge - 0.021 * pull)
    key("Body", bodyq, shift)
    neckq = Q(
        X,
        -0.051 * tide
        - 0.182 * load
        + 0.248 * lunge
        - 0.224 * pull
        - 0.218 * hit
        + 0.156 * recoil
        - 0.212 * reveal
        + 0.224 * sink
        + 0.11 * surge,
    ) @ Q(Y, 0.077 * turn - 0.121 * snap)
    headq = Q(
        X,
        0.074 * tide
        + 0.193 * load
        - 0.349 * lunge
        + 0.304 * snap
        + 0.204 * hit
        - 0.15 * reveal
        + 0.306 * shut,
    ) @ Q(
        Z,
        0.117 * tide
        - 0.113 * surge
        - 0.23 * load
        + 0.15 * lunge
        - 0.308 * hit
        - 0.53 * reveal
        + 0.246 * turn
        - 0.159 * curl,
    )
    key("Salt shutter neck", neckq)
    key("Head", headq)
    key(
        "Lamp",
        Q(
            X,
            -lean
            + 0.132 * tide
            + 0.117 * surge
            - 0.371 * load
            - 0.486 * lunge
            - 0.31 * pull
            + 0.107 * hit
            - 0.292 * reveal
            + 0.197 * scatter
            - 0.392 * sink,
        )
        @ Q(
            Y,
            0.128 * surge - 0.187 * load + 0.35 * snap - 0.138 * recoil + 0.166 * turn,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        aperture = (
            0.097 * tide**2
            + 0.154 * surge**2
            + 0.944 * openwide
            + 0.129 * lunge
            + 0.201 * pull
            + 0.265 * recoil
            + 0.713 * reveal
            + 0.231 * curl
        )
        key(
            "Shutter" + k,
            Q(Y, s * aperture) @ Q(Z, 0.496 * s * aperture),
            X * s * 0.013 * aperture,
        )
        key(
            "Palp" + k,
            Q(
                X,
                0.118 * tide
                + 0.152 * surge
                + 0.254 * load
                - 0.463 * lunge
                + 0.213 * pull
                + 0.225 * recoil
                - 0.229 * turn
                + 0.481 * shut,
            )
            @ Q(Z, s * (0.581 * openwide + 0.119 * tide + 0.21 * hit + 0.473 * reveal)),
        )
        key(
            "Cloak" + k,
            Q(
                X,
                -lean * 0.69
                - 0.125 * s * surge
                + 0.31 * snap
                - 0.11 * pull
                + 0.135 * hit,
            )
            @ Q(Y, -s * (0.092 * load + 0.144 * lunge + 0.045 * reveal + 0.078 * sink)),
        )
    for i in range(sectors):
        a = i * tau / sectors
        foot = V((sin(a), -cos(a), 0))
        wave = sin(2 * p + 3 * a) if name == "Move" else 0
        crest = sin(2 * p + 2 * a) * tide
        front = max(0, cos(a))
        # The ripple travels on the mantle, with the inner pad planted.
        advance = (
            0.049 * crest
            + 0.129 * wave
            + 0.089 * load
            + front * 0.348 * lunge
            - 0.041 * snap
            + 0.104 * hit
            + 0.074 * scatter
            + 0.059 * curl
            + 0.116 * sink
        )
        lift = (
            0.007 * crest
            + 0.062 * max(0, wave)
            + 0.045 * load
            + 0.079 * front * lunge
            + 0.041 * hit
            + 0.055 * scatter
            + 0.053 * curl
        )
        key(f"Mantle.{i}", Q(), foot * advance + Z * lift)
    arm = Q(
        X,
        -0.158 * surge
        - 0.63 * load
        - 0.433 * lunge
        - 0.258 * hit
        - 0.81 * reveal
        - 0.412 * sink,
    ) @ Q(
        Y, 0.153 * load + 0.576 * lunge + 0.234 * recoil + 0.246 * reveal + 0.243 * sink
    )
    fore = Q(
        X,
        0.071 * tide
        + 0.154 * surge
        + 0.37 * load
        + 0.239 * lunge
        - 0.163 * hit
        + 0.49 * reveal
        + 0.219 * sink,
    )
    key("Saltwork sleeve-1.proximal", arm)
    key("Saltwork sleeve-1.distal")
    key("Salt hand-1.proximal", fore)
    key(
        "Salt hand-1.distal",
        (bodyq @ arm @ fore).inverted()
        @ Q(
            X,
            0.069 * tide
            + 0.204 * surge
            + 0.604 * load
            + 0.769 * lunge
            - 0.171 * pull
            + 0.229 * hit
            + 0.361 * reveal
            + 0.674 * sink,
        )
        @ Q(Y, 0.12 * load + 0.184 * lunge - 0.218 * hit + 0.343 * sink),
    )
    key("Tide crook")
    key(
        "Wrack",
        Q(
            X,
            0.213 * tide
            + 0.551 * surge
            + 0.88 * load
            - 0.583 * lunge
            + 0.424 * pull
            - 0.741 * hit
            + 0.936 * reveal
            - 0.364 * sink,
        ),
    )
    key(
        "Saltwork sleeve1.proximal",
        Q(
            X,
            0.227 * surge
            - 0.332 * load
            - 0.824 * lunge
            + 0.276 * pull
            - 0.357 * hit
            - 0.613 * reveal
            - 0.122 * sink,
        )
        @ Q(
            Y,
            -0.298 * load
            - 0.309 * lunge
            - 0.321 * recoil
            - 0.425 * reveal
            - 0.18 * curl,
        ),
    )
    key("Saltwork sleeve1.distal")
    key(
        "Salt hand1.proximal",
        Q(
            X,
            -0.217 * load
            - 0.394 * lunge
            - 0.271 * hit
            - 0.813 * reveal
            - 0.423 * scatter
            - 0.173 * curl,
        ),
    )
    key(
        "Salt hand1.distal",
        Q(
            Z,
            0.163 * tide
            - 0.331 * load
            + 0.583 * lunge
            - 0.374 * recoil
            + 0.739 * reveal
            - 0.361 * sink,
        )
        @ Q(Y, -0.175 * surge + 0.557 * scatter),
    )

    # Delayed salvos start in the moving aperture, then descend ballistically.
    # Once the last crystal fades the invisible controls return to their bind.
    neck = V((0.015, 0, 1.46))
    base = V((0.012, -0.027, 1.541))
    origin = (
        root
        + shift
        + bodyq
        @ (
            neck
            - root
            + neckq @ (base - neck + headq @ (V((0.012, -0.202, 1.661)) - base))
        )
    )
    for i in range(chips):
        bone = f"Salt.{i}"
        u = max(0, min(1, (t * 58 - 24 - (7 * i % 6)) / (17 + i % 4)))
        active = beat("Attack", 0.333, 0.412, 0.871, 0.969)
        spread = 0.44 * sin(i * 2.61)
        target = V((spread, -1.852 - 0.327 * cos(i * 1.56), 0.084))
        point = origin.lerp(target, u) + Z * (1.52 * u * (1 - u))
        size = min(1, u * 6, (1 - u) * 9) * active
        key(
            bone,
            Q(Y, active * (3 + i % 4) * u) @ Q(X, active * (11 - i % 6) * u),
            (point - V((0, 0, 1.629))) * active,
        )
        control = rig.pose.bones[bone]
        control.scale = V((1, 1, 1)) * max(0.0001, size)
        control.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
