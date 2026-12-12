"""Cathedral Stag. Run in Blender with -- <authored.glb> <output.glb>."""

import sys, bpy, bmesh
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(sys.argv[-2]).resolve()))
rig = bpy.data.objects["Cathedral Stag"]
body = bpy.data.objects["forebody"]
assert len(body.data.vertices) == 91502
bpy.data.objects.remove(bpy.data.objects["Icosphere"], do_unlink=True)
b = portrait(rig)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def tube(fn, r, m, n=16):
    radius = r if callable(r) else lambda t: r
    # The narrow lead strips have a diamond section. Preserve round
    # sections on the sculpted branches that read against the sky.
    maximum = max(radius(t) for t in (0, 0.5, 1))
    if maximum > 0.012:
        b.tube("Branch", fn, radius, m, n)
        return
    count = max(4, round(n * 0.79))
    frames = []
    for i in range(count + 1):
        t = i / count
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = d.orthogonal().normalized() if i == 0 else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def rim(t, u):
        a, c = frames[round(t * count)]
        return fn(t) + radius(t) * (a * cos(u * tau) + c * sin(u * tau))

    b.grid("Forged edge", rim, count, 4 if maximum <= 0.0055 else 6, m)


def rod(a, c, r, m, n=6):
    tube(lambda t: a.lerp(c, t), r, m, n)


def ring(p, x, y, r, m, n=24):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, m, n)


def orb(p, r, m, n=14, axes=(X, Y, Z)):
    x, y, z = axes
    if max(r) < 0.016:
        n = min(n, 8)
    return b.grid(
        "Knuckle",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def metal(name, rgb, shine=0.73):
    m = material(name, rgb)
    m.metallic = shine
    m.roughness = 0.346
    return m


bronze = metal("Pitted bronze", (0.236, 0.114, 0.04))
gold = metal("Gilded margin", (0.466, 0.246, 0.074), 0.79)
black = metal("Recess", (0.011, 0.009, 0.011), 0.27)
slate = metal("Glasswood enamel", (0.047, 0.048, 0.057), 0.641)
lead = metal("Worn tracery", (0.18, 0.159, 0.126))
bark = body.data.materials.get("Ironwood bark")
edge = body.data.materials.get("Worn shell edge")


def fire(mat, c, strength):
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Emission Color"].default_value = (*c, 1)
    shader.inputs["Emission Strength"].default_value = strength
    shader.inputs["Base Color"].default_value = (*c, 1)


ember = material("Votive eye", (0.87, 0.38, 0.093))
fire(ember, (1, 0.362, 0.051), 1.81)
for name, c in (
    ("honey", (0.61, 0.219, 0.026)),
    ("dark", (0.042, 0.053, 0.087)),
    ("pearl", (0.563, 0.549, 0.431)),
    ("rose", (0.43, 0.062, 0.133)),
    ("violet", (0.129, 0.057, 0.33)),
):
    fire(body.data.materials["Leadlight " + name], c, 0.52)
# The artist's open third frame and fractured second light remain separate.
# Preserve every stained-glass insert, its leading and its painted texture.
lights = [
    (-0.368, -0.01, 1.15, 1.568),
    (-0.209, -0.014, 1.159, 1.568),
    (-0.055, -0.019, 1.15, 1.568),
    (0.114, -0.026, 1.154, 1.532),
    (0.277, -0.025, 1.15, 1.495),
    (0.436, -0.016, 1.157, 1.459),
]
mesh = bmesh.new()
mesh.from_mesh(body.data)
g = mesh.verts.layers.deform.active
remove = []
for v in mesh.verts:
    idx = max(v[g].keys(), key=v[g].get)
    name = body.vertex_groups[idx].name
    x, y, z = v.co
    if name.startswith(("leg.", "hoof.")):
        remove.append(v)
    elif name.startswith("pane."):
        v.co.y -= lights[int(name[-1])][1]
    elif name.startswith("vault."):
        # The paired glasswood rails flare out of the skull rather than
        # lying along the same thin plane as the hanging medallions.
        spread = ease((z - 0.993) / 0.507)
        front = ease((-0.421 - x) / 0.369)
        v.co.y = y * (1.48 + spread * (1.09 + 2.06 * front)) + 0.012 * (
            1 if name.endswith("far") else -1
        )
    else:
        # Ease the reverse surface into the expanded thorax and croup.
        breadth = (
            2.148
            + 1.217 * ease((x + 0.793) / 0.344)
            - 1.456 * ease((x - 0.681) / 0.285)
        )
        v.co.y = (y - 0.011) * (breadth if name != "trunk" else 1.649)
    # Draw the captured eye ridges into the new socket. The old facing
    # normal otherwise cuts through the pupil when seen head-on.
    if x < -0.71 and 0.627 < z < 1.02:
        mask = ease((-0.71 - x) / 0.061) * ease((1.02 - z) / 0.072)
        v.co.y *= 1 - 0.58 * mask
        v.co.x += mask * max(0, -0.837 - v.co.x)
bmesh.ops.delete(mesh, geom=remove, context="VERTS")
mesh.to_mesh(body.data)
mesh.free()

# Set the pastern heights from one shared floor. The fore knee bends back
# from the hoof while the hind hock articulates in the other direction.
legs = []
for i in range(4):
    s = 1 if i % 2 == 0 else -1
    rear = i >= 2
    a = V(((0.562 if rear else -0.265) - s * 0.061, 0.147 * s, 0.732))
    k = V(((0.742 if rear else -0.214) - s * 0.088, 0.187 * s, 0.467))
    h = V(((0.664 if rear else -0.366) - s * 0.112, 0.19 * s, 0.191))
    q = V(((0.615 if rear else -0.424) - s * 0.126, 0.204 * s, 0.093))
    legs.append((a, k, h, q))

bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["skull"].name = "Head"


def joint(name, a, c, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = c
    if parent:
        bone.parent = bones[parent]


base = V((0.092, 0, 0.761))
joint("trunk", base, base + Z * 0.173)
joint("chest", V((-0.109, 0, 0.798)), V((-0.326, 0, 0.809)), "trunk")
joint("croup", V((0.279, 0, 0.794)), V((0.567, 0, 0.795)), "trunk")
joint("neck", V((-0.315, 0, 0.813)), V((-0.705, 0, 1.021)), "chest")
joint("Head", V((-0.705, 0, 1.021)), V((-0.837, 0, 0.728)), "neck")
# Shoulder arch and antlers meet by the ears. The long vaulted span stays
# with the ribs as the head bows and the two outer racks move past it.
for side in ("vault.near", "vault.far"):
    joint(side, V((0.006, 0, 0.803)), V((0.012, 0, 1.63)), "trunk")
for i, (x, y, z, top) in enumerate(lights):
    joint("pane." + str(i), V((x, 0, top)), V((x, 0, z)), "vault.near")
for i, (a, k, h, q) in enumerate(legs):
    joint(f"leg.{i}.0", a, k, "croup" if i >= 2 else "chest")
    joint(f"leg.{i}.1", k, h, f"leg.{i}.0")
    joint(f"leg.{i}.2", h, q, f"leg.{i}.1")
    joint(f"hoof.{i}", q, q - X * 0.074 - Z * 0.084, f"leg.{i}.2")
joint("Brush", V((0.748, 0, 0.82)), V((1.087, 0, 0.671)), "croup")
for s in (-1, 1):
    p = V((-0.735, s * 0.095, 0.979))
    joint("Ear." + str(s), p, p + V((0.146, s * 0.114, 0.104)), "Head")
bpy.ops.object.mode_set(mode="OBJECT")

# Flex the anterior branches with the brow, tapering into the arch. The
# shell stays whole along the shoulders and root of the short tail.
for v in body.data.vertices:
    i = max(v.groups, key=lambda a: a.weight).group
    name = body.vertex_groups[i].name
    x, y, z = v.co
    if name.startswith("vault."):
        t = ease((-0.332 - x) / 0.369)
        if t:
            body.vertex_groups[i].add([v.index], 1 - t, "REPLACE")
            body.vertex_groups["Head"].add([v.index], t, "REPLACE")
    elif name == "croup" and x > 0.736 and z < 0.979:
        t = ease((x - 0.736) / 0.206)
        body.vertex_groups[i].add([v.index], 1 - t, "REPLACE")
        (body.vertex_groups.get("Brush") or body.vertex_groups.new(name="Brush")).add(
            [v.index], t, "REPLACE"
        )


def spur(start, delta, r=0.017, mat=bark):
    def thorn(t):
        return start + delta * t - Z * (0.17 * delta.length * sin(pi * t))

    tube(thorn, lambda t: r * (1 - t) ** 1.31 + 0.0006, mat, 10)
    tube(
        lambda t: thorn(t) + Y * r * 0.801 * (1 - t),
        lambda t: 0.00245 * (1 - t) + 0.0002,
        bronze,
        8,
    )


# A run of ribbed sections describes the barrel, withers and hindquarters.
def shell(label, sections, m, plate):
    def skin(u, v):
        x, rz, ry, z = sections[round(v * (len(sections) - 1))]
        a = u * tau
        cog = 1 + 0.061 * sin(10 * a + 3 * v) + 0.033 * cos(17 * a - 4 * v)
        return V((x, ry * cog * sin(a), z + rz * cog * cos(a)))

    b.grid(label, skin, 52, len(sections) - 1, m)
    for j in range(1, len(sections) - 1):
        v = j / (len(sections) - 1)
        tube(lambda u: skin(u, v), 0.0084, plate if j % 2 else edge, 52)
        if j % 2:
            for t in (0.136, 0.27, 0.73, 0.864):
                orb(skin(t, v), (0.014, 0.014, 0.014), bronze, 9)


b.bone = "chest"
shell(
    "Breast",
    [
        (-0.485, 0.035, 0.054, 0.846),
        (-0.412, 0.112, 0.146, 0.79),
        (-0.363, 0.147, 0.19, 0.774),
        (-0.284, 0.153, 0.212, 0.764),
        (-0.211, 0.15, 0.206, 0.749),
        (-0.147, 0.108, 0.159, 0.765),
        (-0.077, 0.047, 0.087, 0.791),
    ],
    slate,
    bronze,
)
b.bone = "croup"
shell(
    "Flanks",
    [
        (0.322, 0.037, 0.079, 0.791),
        (0.392, 0.114, 0.147, 0.759),
        (0.474, 0.158, 0.194, 0.761),
        (0.564, 0.172, 0.221, 0.763),
        (0.633, 0.135, 0.217, 0.754),
        (0.717, 0.091, 0.167, 0.783),
        (0.781, 0.034, 0.081, 0.811),
    ],
    slate,
    bronze,
)
b.bone = "trunk"
for s in (-1, 1):
    for j in range(2):

        def rib(t):
            return V(
                (
                    -0.185 + 0.62 * t,
                    s * (0.129 + 0.024 * j + 0.021 * sin(t * pi)),
                    0.834 - 0.037 * j - 0.042 * sin(pi * t) + 0.021 * cos(t * 5 * pi),
                )
            )

        tube(rib, 0.019, bark, 41)
        tube(lambda t: rib(t) + Y * 0.015 * s, 0.005, bronze, 41)
    for i in range(5):
        x = -0.15 + 0.127 * i
        c = V((x, s * 0.163, 0.775 - 0.051 * sin(i * 0.86)))
        ring(c, X * 0.063, Z * 0.045, 0.0097, bark, 19)
        ring(c, X * 0.049, Z * 0.036, 0.0031, lead, 17)
        orb(c + X * 0.063, (0.012, 0.014, 0.011), gold, 9)
        if i in (1, 3):
            spur(c - Z * 0.044, V((0.029, 0.023 * s, -0.096)))
    for x in (-0.285, 0.555):
        b.bone = "chest" if x < 0 else "croup"
        c = V((x, s * 0.183, 0.759))
        # Forged overlapping leaves on the shoulder shields.
        for j in range(7):
            a = j * tau / 7
            d = X * cos(a) + Z * sin(a)
            f = d.cross(Y)

            def leaf(u, v):
                return (
                    c
                    + d * (0.023 + 0.134 * v)
                    + f * (0.032 * sin(pi * v) * cos(tau * u))
                    + Y * s * (0.068 * sin(pi * v) + 0.013 * sin(pi * v) * sin(tau * u))
                )

            b.grid("Pauldron", leaf, 10, 10, edge if j % 2 else slate)
            tube(lambda v: leaf(0.25, v), 0.0035, bronze, 10)
            spur(leaf(0.25, 0.79), d * 0.093 + Y * s * 0.068, 0.013)
        orb(c + Y * s * 0.036, (0.05, 0.035, 0.05), bark, 21)
        ring(c + Y * s * 0.059, X * 0.035, Z * 0.035, 0.006, bronze)
        orb(c + Y * s * 0.07, (0.017, 0.011, 0.017), gold, 13)
    b.bone = "trunk"

# Paired knee crescents, slim cannon bones, and two individually flared
# horn capsules for each cloven hoof.
for i, (a, k, h, q) in enumerate(legs):
    s = 1 if i % 2 == 0 else -1
    for j, (p, end, r0, r1) in enumerate(
        ((a, k, 0.093, 0.038), (k, h, 0.036, 0.027), (h, q, 0.028, 0.034))
    ):
        b.bone = f"leg.{i}.{j}"
        d = (end - p).normalized()
        x = d.cross(Y).normalized()
        y = x.cross(d).normalized()

        def segment(u, t):
            a = tau * u
            r = (
                r0 * (1 - t)
                + r1 * t
                + (0.009 if j == 0 else -0.006) * sin(pi * t)
                + 0.004 * cos(7 * a + 2 * t)
            )
            return p.lerp(end, t) + r * (x * cos(a) + y * sin(a))

        b.grid("Fluted shank", segment, 26, 17, slate)
        for n in range(6):
            tube(
                lambda t: segment(n / 6 + 0.026 * t, t),
                0.0038 if j else 0.0063,
                edge if n % 2 else bronze,
                14,
            )
        orb(end, (r1 * 1.14, r1 * 1.16, r1 * 1.26), bark)
        for t in (0.092, 0.861):
            tube(lambda u: segment(u, t), 0.0051, lead, 26)
        if j < 2:
            ring(end + Y * r1 * s, X * r1 * 0.747, Z * r1 * 0.744, 0.005, bronze, 18)
            orb(end + Y * s * r1, (0.01, 0.014, 0.01), gold, 10)
            spur(end, V((0.054, s * 0.03, 0.047)), 0.014)
    b.bone = f"hoof.{i}"
    for half in (-1, 1):

        def toe(u, v):
            a = tau * u
            width = 0.024 - 0.01 * v
            return V(
                (
                    q.x - 0.039 * (1 - v) + (0.074 - 0.047 * v) * cos(a),
                    q.y + half * (0.029 - 0.014 * v) + width * sin(a),
                    0.097 * v,
                )
            )

        b.grid("Cleft horn", toe, 26, 7, bark)
        for t in (0.11, 0.61):
            tube(lambda u: toe(u, t), 0.0037, lead if t < 0.5 else bronze, 22)
        for n in range(4):
            tube(lambda t: toe(0.335 + n * 0.113, 0.09 + 0.866 * t), 0.0029, bronze, 8)
        b.grid(
            "Sole",
            lambda u, t: toe(u, 0).lerp(V((q.x - 0.039, q.y + half * 0.029, 0)), t),
            26,
            2,
            black,
        )


def curve(points, t):
    n = len(points) - 1
    i = max(0, min(n - 1, int(t * n)))
    u = t * n - i
    a, p, q, d = (points[max(0, min(n, j))] for j in (i - 1, i, i + 1, i + 2))
    return p + 0.5 * u * (
        q - a + u * (2 * a - 5 * p + 4 * q - d + u * (3 * p - a - 3 * q + d))
    )


# Bunched neck plates follow the original stag's deep reverse arch.
b.bone = "neck"
path = [
    V(p)
    for p in [
        (-0.31, 0, 0.792),
        (-0.444, 0, 0.858),
        (-0.535, 0, 1.012),
        (-0.637, 0, 1.058),
        (-0.748, 0, 0.978),
    ]
]


def crest(u, t):
    p = curve(path, t)
    d = (curve(path, t + 0.0001) - curve(path, t - 0.0001)).normalized()
    r = 0.117 - 0.057 * t + 0.008 * cos(u * tau * 9 + 5 * t)
    return p + r * (Y * cos(tau * u) + d.cross(Y) * sin(tau * u))


b.grid("Gorget", crest, 39, 28, slate)
for j in range(10):
    t = (j + 0.45) / 10
    tube(lambda u: crest(u, t), 0.0081, bronze if j % 3 == 0 else edge, 37)
    for s in (-1, 1):
        p = crest(0.5 if s < 0 else 0, t)
        spur(p, V((0.048, 0.051 * s, 0.057)), 0.011)
        orb(p, (0.014, 0.014, 0.014), gold, 9)

b.bone = "Head"
orb(V((-0.867, 0, 0.669)), (0.029, 0.035, 0.035), bark, 18)


def muzzle(u, v):
    a = tau * u
    p = V((-0.769 - 0.094 * v - 0.019 * sin(pi * v), 0, 1.015 - 0.371 * v))
    r = 0.078 + 0.044 * sin(1.276 * pi * v) - 0.041 * v + 0.016 * v**5
    return p + V((cos(a) * r * 0.747, sin(a) * r, 0.022 * cos(a) * sin(pi * v)))


b.grid("Long skull", muzzle, 51, 35, slate)
for j in range(8):
    t = (j + 0.51) / 8
    tube(
        lambda v: muzzle(t + 0.038 * sin(pi * v), v),
        lambda v: 0.0067 - 0.004 * v,
        bronze if j % 2 else edge,
        25,
    )
for s in (-1, 1):
    # Heavy angular brow and raised tear line frame a tiny votive pupil.
    c = V((-0.861, 0.079 * s, 0.901))
    side = (Y * s - X * 0.81).normalized()
    tangent = Z.cross(side).normalized()
    orb(c, (0.048, 0.023, 0.038), black, 21, (tangent, side, Z))
    ring(c + side * 0.013, tangent * 0.043, Z * 0.03, 0.007, bronze, 27)
    orb(c + side * 0.024, (0.022, 0.013, 0.016), ember, 19, (tangent, side, Z))
    orb(c + side * 0.037, (0.015, 0.0027, 0.0031), black, 11, (tangent, side, Z))
    tube(
        lambda t: c
        + V(
            (
                -0.059 + 0.146 * t,
                s * (0.017 + 0.014 * sin(pi * t)),
                0.022 + 0.047 * t + 0.006 * sin(2 * t * pi),
            )
        ),
        lambda t: 0.014 + 0.008 * sin(pi * t),
        edge,
    )
    for j in range(3):
        tube(
            lambda t: (c + X * 0.017 * j).lerp(V((-0.874, s * 0.021, 0.683)), t)
            + V((-0.025 * sin(pi * t), s * (0.033 - 0.004 * j) * sin(pi * t), 0)),
            0.0046,
            bronze if j else gold,
        )
    # Inset cheek shield with a shallow tear channel below the orbital rim.
    orb(c - side * 0.034, (0.053, 0.029, 0.054), slate, 18, (tangent, side, Z))
    p = V((-0.889, 0.021 * s, 0.678))
    orb(p, (0.017, 0.013, 0.024), black, 14)
    ring(p + Y * s * 0.009, X * 0.014, Z * 0.023, 0.0034, bronze, 17)
    b.bone = "Ear." + str(s)
    base_ear = V((-0.735, s * 0.095, 0.979))

    def ear(u, t):
        a = tau * u
        return (
            base_ear
            + t * V((0.153, 0.149 * s, 0.138))
            + sin(pi * t) * V((0.019 * cos(a), 0.018 * sin(a), 0.044 * sin(a)))
        )

    b.grid("Leaf ear", ear, 19, 16, bark)
    for t in (0.23, 0.69):
        tube(lambda v: ear(t, v), 0.004, lead)
    b.bone = "Head"
    # The forward rack forks away from the skull and the nave. Its
    # smaller tips are whiskered, like the source's thorn silhouettes.
    for j in range(2):
        antler = [
            V((-0.779, 0.081 * s, 0.971)),
            V((-0.809, 0.159 * s, 1.126)),
            V((-0.866 + 0.146 * j, 0.211 * s, 1.312)),
            V((-1.009 + 0.422 * j, 0.321 * s, 1.506)),
            V((-1.188 + 0.733 * j, 0.394 * s, 1.596 + 0.107 * j)),
        ]

        def spine(t):
            return curve(antler, t)

        tube(spine, lambda t: 0.046 * (1 - t) ** 0.76 + 0.0011, slate, 34)
        for n in range(4):
            a = n * pi / 2
            tube(
                lambda t: spine(t) + (Y * cos(a) + X * sin(a)) * 0.041 * (1 - t),
                lambda t: 0.006 * (1 - t) + 0.0004,
                bronze if n % 2 else lead,
                31,
            )
        for n in range(11):
            t = 0.17 + 0.069 * n
            tip = V(
                (
                    (0.079 if n % 2 else -0.062) * (0.8 - t * 0.44),
                    s * (0.083 + 0.043 * sin(n)),
                    0.107 + 0.041 * cos(3 * n),
                )
            )
            spur(
                spine(t),
                tip * (1.21 if n in (3, 7) else 0.595),
                0.019 * (1 - t) + 0.003,
            )
        t = 0.376 + 0.081 * j
        stem = spine(t)
        end = stem + V((0.203 + 0.059 * j, s * 0.204, 0.347))
        tube(
            lambda u: stem.lerp(end, u) + X * 0.029 * sin(pi * u),
            lambda u: 0.023 * (1 - u) + 0.00073,
            bark,
            22,
        )
        for i in range(3):
            spur(stem.lerp(end, 0.26 + 0.21 * i), V((-0.058, 0.074 * s, 0.098)), 0.011)

# A pair of cusped ironwood vaults curve over the six stations. Their
# cross-braces leave daylight above each empty or glazed lancet.
for s in (-1, 1):
    b.bone = "vault.near" if s < 0 else "vault.far"
    spinepath = [
        V((-0.598, 0.092 * s, 1.048)),
        V((-0.485, 0.171 * s, 1.425)),
        V((-0.205, 0.186 * s, 1.665)),
        V((0.091, 0.189 * s, 1.632)),
        V((0.429, 0.166 * s, 1.512)),
        V((0.714, 0.147 * s, 1.243)),
        V((0.759, 0.095 * s, 0.889)),
    ]

    def span(t):
        return curve(spinepath, t)

    tube(span, lambda t: 0.023 + 0.006 * cos(t * 36), slate, 78)
    for n in range(3):
        tube(
            lambda t: span(t)
            + V(
                (
                    0,
                    0.024 * s * cos(26 * t + n * tau / 3),
                    0.024 * sin(26 * t + n * tau / 3),
                )
            ),
            0.0051,
            bronze if n else edge,
            70,
        )
    for i in range(12):
        t = (i + 0.54) / 12
        p = span(t)
        spur(p, V((0.039, 0.078 * s, 0.089 + 0.036 * cos(19 * t))), 0.013)
        if i % 2 == 0:
            tube(
                lambda u: p.lerp(V((p.x, 0, p.z)), u) + Z * 0.041 * sin(u * pi * 0.5),
                0.009,
                edge,
            )
for i, (x, y, z, top) in enumerate(lights):
    c = V((x, 0, top))
    b.bone = "vault.near"
    tube(
        lambda t: c
        + Y * ((2 * t - 1) * 0.195)
        + Z * (0.073 * sin(pi * t) + 0.012 * cos(i)),
        0.0095,
        bronze,
    )
    ring(c, X * 0.017, Z * 0.027, 0.004, lead, 17)
    b.bone = f"pane.{i}"
    for j in range(4):
        ring(
            c - Z * (0.013 + 0.039 * j),
            (0.011 * X if j % 2 == 0 else 0.011 * Y),
            Z * 0.022,
            0.0028,
            bronze,
            14,
        )
    for side in (-1, 1):
        half = [0.051, 0.061, 0.069, 0.054, 0.056, 0.055][i]
        mid = V((x, side * 0.016, z))
        ring(mid, X * half, Z * 0.123, 0.0036, gold if i != 1 else lead, 37)
        for j in range(8):
            a = j * tau / 8
            orb(
                mid + X * (half * cos(a)) + Z * (0.123 * sin(a)),
                (0.005, 0.007, 0.006),
                bronze,
                8,
            )
        if i != 2:
            for sign in (-1, 1):
                for k in (-1, 0, 1):
                    tube(
                        lambda t: mid
                        + X
                        * (
                            half
                            * 0.77
                            * sin(pi * t)
                            * sin(2 * pi * t * sign + 0.914 * k)
                        )
                        + Z * ((t - 0.5) * 0.221)
                        + Y * side * 0.004,
                        0.00192,
                        black,
                        15,
                    )

bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    if o.type == "MESH" and o.find_armature() == rig:
        o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
# Convert the original's -X heading to the game's +Z (Blender -Y)
# without an extra turn on the scene root.
turn = Q(Z, pi / 2)
m = turn.to_matrix().to_4x4()
rig.data.transform(m)
body.data.transform(m)


def pose(name, t, p, record, beat):
    def key(n, q=Q(), shift=V((0, 0, 0))):
        record(n, turn @ q @ turn.inverted(), turn @ shift)

    walk = name == "Move"
    step = sin(p) * walk
    breath = sin(p) * (name == "Idle")
    brace = beat("Attack", 0, 0.272, 0.32, 0.468)
    thrust = beat("Attack", 0.28, 0.499, 0.537, 0.811)
    lead = beat("Attack", 0.236, 0.461, 0.597, 0.99)
    clang = beat("Attack", 0.503, 0.631, 0.661, 0.867)
    recover = beat("Attack", 0.636, 0.813, 0.829, 1)
    wound = beat("Hit", 0, 0.203, 0.237, 0.68)
    recoil = beat("Hit", 0.181, 0.417, 0.516, 1)
    listen = beat("Victory", 0, 0.31, 0.399, 0.706)
    glory = beat("Victory", 0.242, 0.731)
    chime = beat("Victory", 0.627, 0.783, 0.841, 1)
    bow = beat("Yield", 0.04, 0.697)
    fall = beat("Yield", 0.272, 0.902)
    shift = V(
        (
            0.087 * brace - 0.262 * thrust + 0.113 * wound + 0.047 * fall,
            0.028 * step - 0.044 * brace + 0.028 * recoil,
            0.009 * breath
            - 0.024 * step**2
            - 0.056 * brace
            - 0.074 * thrust
            - 0.052 * wound
            + 0.016 * glory
            - 0.192 * bow,
        )
    )
    pitch = (
        0.018 * breath
        - 0.033 * step
        + 0.059 * brace
        - 0.107 * thrust
        + 0.068 * wound
        - 0.051 * listen
        + 0.083 * glory
        - 0.149 * bow
    )
    root = Q(
        Z,
        0.041 * step
        - 0.077 * brace
        + 0.076 * thrust
        + 0.124 * wound
        - 0.065 * listen
        + 0.079 * fall,
    ) @ Q(Y, pitch)
    chest = Q(
        Y,
        0.021 * breath
        + 0.043 * step
        + 0.07 * brace
        - 0.094 * thrust
        + 0.092 * wound
        - 0.081 * bow,
    )
    rump = Q(X, 0.055 * step + 0.042 * brace + 0.067 * recoil - 0.086 * bow)
    key("trunk", root, shift)
    key("chest", chest)
    key("croup", rump)
    key(
        "Brush",
        Q(
            Z,
            0.147 * breath
            + 0.269 * step
            - 0.363 * brace
            + 0.454 * thrust
            - 0.246 * recover
            + 0.273 * wound
            - 0.383 * recoil
            + 0.224 * glory
            - 0.163 * fall,
        ),
    )
    key(
        "neck",
        Q(
            Y,
            0.033 * breath
            + 0.027 * step
            + 0.157 * brace
            - 0.117 * thrust
            + 0.194 * wound
            - 0.162 * listen
            + 0.238 * glory
            - 0.20 * bow,
        )
        @ Q(
            Z,
            0.076 * breath
            - 0.124 * brace
            + 0.094 * thrust
            + 0.168 * recoil
            + 0.223 * listen,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.042 * breath
            - 0.086 * step
            + 0.211 * brace
            - 0.559 * thrust
            + 0.264 * clang
            - 0.108 * recover
            + 0.237 * wound
            - 0.144 * recoil
            - 0.221 * listen
            + 0.321 * glory
            - 0.156 * fall,
        )
        @ Q(
            X,
            0.046 * breath
            + 0.114 * brace
            - 0.109 * thrust
            + 0.192 * wound
            + 0.166 * listen
            - 0.084 * glory
            + 0.193 * fall,
        ),
    )
    for s in (-1, 1):
        pulse = sin(p + 0.811 * s) * (walk or name == "Idle")
        key(
            "Ear." + str(s),
            Q(
                Z,
                s
                * (
                    0.093 * pulse
                    + 0.384 * brace
                    + 0.592 * thrust
                    - 0.237 * recover
                    + 0.441 * wound
                    + 0.293 * listen
                    - 0.161 * glory
                    + 0.461 * fall
                ),
            ),
        )
        key(
            "vault.near" if s < 0 else "vault.far",
            Q(
                X,
                s
                * (
                    0.012 * pulse
                    - 0.026 * brace
                    + 0.043 * thrust
                    - 0.029 * clang
                    + 0.039 * wound
                    + 0.024 * glory
                    - 0.021 * bow
                ),
            ),
        )
    for i in range(6):
        d = 0.019 * i
        sway = sin(p - 0.534 * i) * (walk or name == "Idle")
        surge = beat("Attack", 0.258 + d, 0.418 + d, 0.439 + d, 0.544 + d)
        strike = beat("Attack", 0.423 + d, 0.555 + d, 0.59 + d, 0.714 + d)
        echo = beat("Attack", 0.588 + d, 0.736 + d, 0.753 + d, 0.886 + d)
        tilt = (
            0.086 * sway
            + 0.118 * step
            + 0.428 * surge
            - 0.541 * strike
            + 0.241 * echo
            - 0.392 * wound
            + 0.297 * recoil
            - 0.187 * listen
            + 0.22 * glory
            - 0.213 * chime
            + 0.18 * bow
        )
        key(
            f"pane.{i}",
            Q(Y, -pitch + tilt * 0.47) @ Q(X, tilt * (-1 if i % 2 else 1) * 0.672),
        )
    # Solve in world space after chest and haunch rotation. Diagonally
    # opposite hooves leave the floor together in a two-beat trot.
    for i, (a, k, h, q) in enumerate(legs):
        forward = i < 2
        parent = chest if forward else rump
        origin = V((-0.109, 0, 0.798)) if forward else V((0.279, 0, 0.794))
        attach = base + shift + root @ (origin - base + parent @ (a - origin))
        phase = 1 if i in (0, 3) else -1
        reach = lead if forward else 0
        stepup = max(0, step * phase) ** 2
        lift = 0.102 * stepup + 0.313 * reach * (1 - reach)
        offset = V(
            (-0.136 * cos(p) * phase * walk - 0.302 * reach, 0.017 * phase * step, lift)
        )
        pastern = Q(Y, -0.209 * stepup + 0.384 * reach * (1 - reach) + 0.127 * bow)
        target = q + offset + pastern @ (h - q) - attach
        upper = k - a
        lower = h - k
        axis = target.normalized()
        excess = axis * max(0, target.length - upper.length - lower.length + 0.0001)
        target -= excess
        d = (upper.length_squared - lower.length_squared + target.length_squared) / (
            2 * target.length
        )
        side = (upper - axis * upper.dot(axis)).normalized()
        bend = axis * d + side * max(0, upper.length_squared - d * d) ** 0.5
        thigh = upper.rotation_difference(bend)
        shin = lower.rotation_difference(target - bend)
        ref = (root @ parent).inverted()
        key(f"leg.{i}.0", ref @ thigh, ref @ excess)
        key(f"leg.{i}.1", thigh.inverted() @ shin)
        key(f"leg.{i}.2", shin.inverted() @ pastern)
        key(f"hoof.{i}", pastern.inverted())


bake(rig, (108, 32, 56, 19, 70, 56), pose)
