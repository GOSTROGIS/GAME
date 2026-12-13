"""Elior Thimble, grate pin maker. Fitted on his studio skeleton."""

from types import SimpleNamespace

import bpy, bmesh, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) > 10000
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Grate pin maker")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1671)
front = paint("Drain workshop", folder / "march-concepts/elior_thimble.webp")
rear = paint("Leather apron", folder / "march-back-paintings/elior_thimble-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.212, 0.102, 0.066))
rose = material("Nail beds", (0.284, 0.152, 0.106))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.049 * k, 0.028 * k, 0.019 * k))
    for i, k in enumerate((0.21, 0.51, 1, 1.91))
]
reed = [
    material("Raw umber " + str(i), (0.064 * k, 0.034 * k, 0.019 * k))
    for i, k in enumerate((0.24, 0.47, 0.69, 1, 1.66))
]
for cloth in (front, rear):
    shader = cloth.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.94
    shader.inputs["Specular IOR Level"].default_value = 0.135
toward = V((0, -1, 0))
right = Z.cross(toward)


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 660,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 660,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    brush.tube("Binding", fn, r if callable(r) else lambda t: r, mat, n)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


red = material("Sienna", (0.219, 0.033, 0.019))
brass = material("Buckle", (0.345, 0.21, 0.113))
brass.metallic = 0.61
indigo = material("Indigo", (0.018, 0.024, 0.048))
hip = pt(0, 0, 0.978)
pivot = pt(0.002, 0.019, 1.705)
tin = material("Pewter", (0.29, 0.247, 0.216))
tin.metallic = 0.683

cream = material("Parchment", (0.472, 0.327, 0.185))
ink = material("India ink", (0.009, 0.013, 0.021))
gilt = material("Star gold", (0.644, 0.391, 0.131))
gilt.metallic = 0.586
gilt.roughness = 0.321
sable = material("Agate", (0.029, 0.048, 0.087))
silver = [
    material("Pewter" + str(i), (0.117 * k, 0.091 * k, 0.071 * k))
    for i, k in enumerate([0.5, 1, 1.47, 2])
]


midnight = material("Tar", (0.009, 0.013, 0.024))
pearl = material("Nacre", (0.593, 0.438, 0.346))
pearl.metallic = 0.31
pearl.roughness = 0.236
sea = material("Oilskin", (0.032, 0.046, 0.077))
hemp = material("Hemp", (0.31, 0.213, 0.141))


steel = material("Turned steel", (0.216, 0.22, 0.203))
steel.metallic = 0.831
steel.roughness = 0.358
charcoal = material("Blackened iron", (0.034, 0.027, 0.022))
charcoal.metallic = 0.476
brassy = material("Yellow brass", (0.254, 0.133, 0.056))
brassy.metallic = 0.64
buck = material("Harness", (0.063, 0.032, 0.018))
buck.roughness = 0.478
greys = [
    material("Grey hair " + str(i), (0.148 * k, 0.105 * k, 0.081 * k))
    for i, k in enumerate((0.273, 0.469, 0.81, 1.234, 1.823))
]
arms = {
    "-1": (
        pt(-0.186, 0.004, 1.463),
        pt(-0.329, 0.092, 1.233),
        pt(-0.366, 0.231, 0.988),
        pt(-0.358, 0.243, 0.913),
    ),
    "1": (
        pt(0.192, 0.016, 1.462),
        pt(0.416, 0.178, 1.353),
        pt(0.314, 0.278, 1.568),
        pt(0.284, 0.266, 1.647),
    ),
}
handles = {"-1": X, "1": Z}

digits = ("Index", "Middle", "Ring", "Little")
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


place("Root", hip - Z * 0.162, hip)
place("Spine", hip, pt(0, 0, 1.57), "Root")
place("Head", pivot - pt(0, 0.022, 0.106), pivot + Z * 0.101, "Spine")
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)

    axis = handles[s]
    for j, d in enumerate(digits):
        p = h + axis * (0.031 - 0.021 * j)
        place(d + "." + s, p, p + X * sign * 0.043, "Hand." + s)
    place(
        "Thumb." + s,
        h + pt(0.009 * sign, 0, 0.016),
        h + pt(-0.026 * sign, 0.026, 0.029),
        "Hand." + s,
    )
    top = hip + X * 0.096 * sign
    foot = pt(sign * 0.149, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)


hand = arms["1"][3]
rag = arms["-1"][3]
pin = hand + Z * 0.157
place("Implement", hand, pin, "Hand.1")
place("Rag", rag, rag - Z * 0.114, "Hand.-1")
place("Selvedge", rag - Z * 0.114, rag - Z * 0.309, "Rag")
place("Breastplate", pt(0, 0.174, 1.388), pt(0, 0.214, 1.071), "Spine")
place("Apron", pt(0, 0.223, 1.084), pt(0, 0.257, 0.657), "Root")
for i in (-1, 1):
    p = pt(0.217 * i, 0.031, 1.091)
    place(f"Pouch.{i}", p, p - Z * 0.277, "Root")
for j in range(9):
    p = pt((j - 4) * 0.047, 0.207 - 0.057 * ((j - 4) / 4) ** 2, 1.362 - j * 0.021)
    place(f"Spare.{j}", p, p - Z * 0.146, "Breastplate")

bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before reposing the jaw around the upper spine.
view = Q(Z, 0.487) @ Q(Y, -0.091) @ Q(X, -0.234)
origin = pivot + pt(0.016, 0.08, 0.019)


# Elior Thimble has deep-set eyes under heavy brows.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    white = bpy.data.materials["Warm sclera"]
    iris.diffuse_color = (0.023, 0.011, 0.006, 1)
    lash.diffuse_color = (0.007, 0.004, 0.003, 1)
    light.diffuse_color = (0.716, 0.621, 0.462, 1)
    for mat in (iris, lash, white):
        mat.roughness = 0.881
    white.diffuse_color = (0.225, 0.172, 0.142, 1)
    for s, (i, j) in [(-1, (33, 133)), (1, (362, 263))]:
        a, b = [measured.vertices[k].co.copy() + view @ toward * 0.0026 for k in (i, j)]
        dx = (b - a).normalized()
        n = dx.cross(view @ Z).normalized()
        dz = n.cross(dx)
        w = (b - a).length

        def cornea(u, v):
            arc = sin(pi * u)
            return (
                a.lerp(b, u)
                + n * (0.00031 + 0.004 * arc * (1 - 0.279 * v * v))
                + dz * arc * (0.00023 + 0.001 * s * (u - 0.5) + v * opening)
            )

        brush.grid("Cornea", lambda t, v: cornea(t, 2 * v - 1), 36, 12, white)
        for r, d, mat in [
            (0.00637, 0.00022, lash),
            (0.00547, 0.00035, iris),
            (0.00384, 0.00061, lash),
            (0.00054, 0.00086, light),
        ]:

            def disk(u, v):
                x = (
                    gaze
                    - 0.019 * s
                    + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                )
                z = r * v * sin(tau * u) + (0.00197 if mat == light else 0.00043)
                return cornea(x, min(1, max(-1, z / (opening * sin(pi * x))))) + n * d

            brush.grid("Amber iris", disk, 34, 11, mat)
        for h in (-1, 1):
            tube(
                lambda t: cornea(t, h) + dz * h * 0.00085,
                lambda t: 0.00041 + 0.00114 * sin(pi * t),
                skin,
                31,
            )
        tube(
            lambda t: cornea(t, 1) + n * 0.0011,
            lambda t: 0.00029 + 0.00068 * sin(pi * t),
            lash,
            31,
        )
        tube(
            lambda t: cornea(t, 1) + dz * 0.003 + n * 0.0003,
            lambda t: 0.00017 + 0.00024 * sin(pi * t),
            shadow,
            27,
        )


def orient(measured, **options):
    sides = {}
    for f in measured.polygons:
        a, b, c = f.vertices
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            sides.setdefault(tuple(sorted((i, j))), set()).add(k)
    pairs = {
        i: i
        for i in (0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 152)
    }
    for (i, j), edge in sides.items():
        if (
            i in pairs
            and j in pairs
            and len(edge) == 2
            and not edge.intersection(pairs)
        ):
            a, b = edge
            pairs[a], pairs[b] = b, a
    for _ in range(42):
        count = len(pairs)
        for (i, j), ends in sides.items():
            if i not in pairs or j not in pairs:
                continue
            across = sides.get(tuple(sorted((pairs[i], pairs[j]))), set())
            left = ends - pairs.keys()
            partner = across - pairs.keys()
            if len(left) == len(partner) == 1:
                a, b = left.pop(), partner.pop()
                pairs[a], pairs[b] = b, a
        if len(pairs) == count:
            break
    assert len(pairs) == 468 and all(pairs[b] == a for a, b in pairs.items())

    points = [v.co.copy() for v in measured.vertices]
    x = (points[263] - points[33]).normalized()
    z = points[10] - points[152]
    z = (z - x * x.dot(z)).normalized()
    front = x.cross(z)
    middle = (points[33] + points[263]) / 2

    def raw(i):
        d = points[i] - middle
        return pt(d.dot(x), d.dot(front), d.dot(z))

    for i, v in enumerate(measured.vertices):
        a = raw(i)
        b = raw(pairs[i])
        b.x *= -1
        q = a.lerp(b, 0.451)
        # Preserve the nose bridge but compress the false chin depth.
        q.z *= 1.039
        q.y *= 0.936
        # Draw the lower jaw in below the cheekbone and hollow the cheek
        # below the rim of each spectacle. Leave the measured eye line.
        q.x *= 1 - 0.134 * smooth((-q.z - 0.031) / 0.074)
        hollow = exp(
            -(((abs(q.x) - 0.052) / 0.019) ** 2) - ((q.z + 0.047) / 0.023) ** 2
        )
        q.y += (
            0.009 * hollow
            - 0.005 * exp(-(((q.z + 0.022) / 0.012) ** 2)) * abs(q.x) / 0.057
        )
        q.z += 0.006 * abs(q.x / 0.072) * smooth((-q.z - 0.043) / 0.047)
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "elior_thimble",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    1.978,
    False,
    0.569,
    0.00406,
)
pairs = matches
measured = bpy.data.objects["Measured portrait"].data
face = [v.co.copy() for v in measured.vertices]
tex = measured.uv_layers.active.data
source = {loop.vertex_index: tex[loop.index].uv.copy() for loop in measured.loops}
for loop in measured.loops:
    i = loop.vertex_index
    j = pairs.get(i, i)
    if face[i].x > face[j].x:
        tex[loop.index].uv = source[j]
boundary = [
    127,
    234,
    93,
    132,
    58,
    172,
    136,
    150,
    149,
    176,
    148,
    152,
    377,
    400,
    378,
    379,
    365,
    397,
    288,
    361,
    323,
    454,
    356,
]

# Refit the jaw and temples to the new landmark rows.
for v in bpy.data.objects["Mandible return"].data.vertices:
    col = v.index % 23
    t = col / 22
    edge = face[boundary[col]]
    end = pt(
        0.042 * sin(pi * (t - 0.5)),
        -0.021 + 0.041 * cos(pi * (t - 0.5)),
        1.628 + 0.048 * abs(2 * t - 1),
    )
    u = (v.index // 23) / 9
    v.co = edge.lerp(end, u) + pt(
        0.019 * (2 * t - 1), -0.008, -0.017 + 0.011 * abs(2 * t - 1)
    ) * sin(pi * u)
jawmesh = bpy.data.objects["Mandible return"]
jawmesh.data.materials[0] = front
skin_uv = {
    loop.vertex_index: tex[loop.index].uv.copy() * 660 for loop in measured.loops
}


def jaw_paint(col, row):
    q = 1 - abs(col / 11 - 1)
    target = V((367 + 9 * q, 660 - 57 - 6 * q))
    return skin_uv[boundary[col]].lerp(target, (row / 9) ** 0.73)


uv(jawmesh, lambda i: jaw_paint(i % 23, i // 23) / 660)
# Extend the last measured brow row behind the hair part.
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    p = face[rim[round(u * (len(rim) - 1))]]
    return p.lerp(
        pt(
            0.069 * sin(pi * (u - 0.5)) + 0.009,
            0.051 * cos(pi * (u - 0.5)),
            1.813 - 0.037 * abs(u - 0.5),
        ),
        v,
    )


def brow_paint(u, v):
    return skin_uv[rim[round(u * 14)]].lerp(V((366 + 8 * u, 660 - 24)), v)


def painted(co):
    return co.x, 660 - co.y


bridge = patch(
    "Brow to hairline", temple, 14, 8, front, lambda u, v: painted(brow_paint(u, v))
)
surfaces = [jawmesh, bridge]
skull = pt(0, 0.002, 1.718)
shade.diffuse_color = (0.196, 0.091, 0.065, 1)
oval(skull - pt(0, 0.015, 0.004), X * 0.073, Y * 0.074, Z * 0.097, shade, 33)
for s in (-1, 1):
    # Join the exposed edge of the measured cheeks and jaw to the skull.
    # On the near side the plane between hair and earlobe is fully visible.
    jaw = bpy.data.objects["Mandible return"].data.vertices
    i = 0 if s < 0 else 22
    outline = [jaw[j * 23 + i].co.copy() for j in reversed(range(10))]
    outline.extend(temple(0 if s < 0 else 1, j / 8) for j in range(1, 9))

    def sidewall(u, v):
        p = outline[round(17 * u)]
        end = skull + pt(s * 0.068, -0.026, 0.134 * u - 0.061)
        return p.lerp(end, v) + pt(0.012 * s * sin(v * pi), -0.011 * sin(pi * v), 0)

    def side_paint(u, v):
        j = round(u * 17)
        src = (
            jaw_paint(i, 9 - j)
            if j <= 9
            else brow_paint(0 if s < 0 else 1, (j - 9) / 8)
        )
        return painted(src.lerp(V((366 + 5 * v, 660 - 48 - 3 * v + 4 * u)), v**0.67))

    surfaces.append(
        patch(
            "Temple return",
            sidewall,
            17,
            9,
            front,
            side_paint,
        )
    )
    # The painted far ear is occluded. Continue the sideburn through
    # the temple recess to soften the turn into the inferred profile.
    ear = skull + pt(0.081 * s, 0.009 - 0.032 * s, -0.011)
    for j in range(15):
        p = ear + pt(0.001 * s, 0.058 - 0.061 * j / 14, 0.064)
        q = ear + pt(
            -0.005 * s, 0.044 - 0.028 * j / 14, -0.013 - 0.012 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.003 * sin(t * pi) + 0.006 * cos(12 * t + j) - 0.013 * t),
                0.009 * sin(t * 8 + j * 0.42) + 0.008 * cos(j * 8 + t),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0019 - 0.0014 * t,
            rng.choice(wisps + reed[:2]),
            14,
        )

    oval(ear - X * s * 0.011, X * 0.023, Y * 0.019, Z * 0.028, skin, 18)
    # Rim and concha are visible edge-on over the cheek in profile.
    oval(ear + X * s * 0.003, 0.013 * X, 0.018 * Y, 0.03 * Z, skin, 19)
    oval(ear + X * s * 0.014, 0.003 * X, 0.009 * Y, 0.015 * Z, shadow, 19)

    def helix(t):
        a = -1.83 + t * 5.066
        return ear + pt(
            s * (0.014 + 0.005 * sin(t * pi)),
            0.014 * cos(a) + 0.003 * sin(a),
            0.025 * sin(a) + 0.002,
        )

    tube(helix, lambda t: 0.0013 + 0.0038 * sin(t * pi), skin, 28)
    tube(
        lambda t: helix(0.13 + 0.738 * t).lerp(ear + X * s * 0.017, 0.48),
        lambda t: 0.0026 * sin(pi * t),
        shade,
        19,
    )
    oval(ear + pt(s * 0.014, 0.008, -0.019), X * 0.007, Y * 0.008, Z * 0.011, skin, 12)


for indices in [(107, 66, 105, 63, 70), (336, 296, 334, 293, 300)]:
    for j in range(8):

        def brow(t):
            return V(at(t, [face[i] for i in indices])) + pt(
                0.0015 * j * t,
                0.004 + 0.001 * sin(6 * t + j),
                0.00062 * j - 0.002 + 0.003 * sin(4 * t + j * 0.17),
            )

        tube(brow, lambda t: 0.00135 * sin(pi * t) ** 2 + 0.00036, wisps[j % 3], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00135, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00111, shadow),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.0009,
        lambda t: 0.00026 + r * sin(pi * t),
        m,
        26,
    )
for i in (98, 327):
    oval(face[i] + pt(0, 0.001, 0.001), 0.004 * X, 0.002 * Y, 0.0018 * Z, shadow)

# The two planes of the upper lip and the small crease in the chin.
for line, hue, r in [
    ([61, 40, 37, 0, 267, 270, 291], red, 0.0012),
    ([91, 181, 17, 405, 321], rose, 0.0011),
    ([90, 180, 83, 18, 313, 404, 320], shadow, 0.0008),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.001,
        lambda t: r * sin(t * pi) ** 2 + 0.00019,
        hue,
    )


# Weld only the five contiguous face surfaces before adding the hair.
# Shared edge normals remove the hard diagonal from cheek to ear.
portrait_object = bpy.data.objects["Measured portrait"]
bpy.ops.object.select_all(action="DESELECT")
for section in [portrait_object] + surfaces:
    section.select_set(True)
bpy.context.view_layer.objects.active = portrait_object
bpy.ops.object.join()
bm = bmesh.new()
bm.from_mesh(portrait_object.data)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000005)
bm.verts.ensure_lookup_table()
edgepoints = [face[k] for k in boundary + rim]
edge = [v for v in bm.verts if any((v.co - p).length < 0.00001 for p in edgepoints)]
bmesh.ops.smooth_vert(
    bm, verts=edge, factor=0.224, use_axis_x=True, use_axis_y=True, use_axis_z=True
)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.normal_update()
if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
bm.to_mesh(portrait_object.data)
bm.free()
bpy.context.view_layer.objects.active = rig


# Colour in face coordinates, so a painted tendril or the edge of a
# distant flag can never wrap around the temple. Reference points for
# the soft strokes are the actual measured landmarks of this portrait.
def complexion(mesh):
    import numpy as np

    n = 384
    size = 0.31
    inv = view.inverted()
    x, z = np.meshgrid(*[np.linspace(-size / 2, size / 2, n)] * 2)

    def point(i):
        p = inv @ (face[i] - origin)
        return np.array([p.x, p.z])

    def soft(p, w, h):
        return np.exp(-(((x - p[0]) / w) ** 2 + ((z - p[1]) / h) ** 2))[:, :, None]

    def dab(p, w, h, rgb, strength):
        factor = soft(p, w, h) * strength
        color[:] = color * (1 - factor) + np.array(rgb) * factor

    color = np.zeros((n, n, 3)) + [0.186, 0.087, 0.062]
    dab([0, -0.009], 0.079, 0.106, [0.261, 0.122, 0.061], 0.94)
    dab([0.006, 0.041], 0.039, 0.033, [0.301, 0.157, 0.087], 0.73)
    for a, b, c, d, cheek, brow, corner in [
        (33, 133, 98, 61, 117, 105, 234),
        (362, 263, 327, 291, 346, 334, 454),
    ]:
        eye = (point(a) + point(b)) * 0.5
        dab(eye, 0.039, 0.024, [0.063, 0.029, 0.022], 0.86)
        dab(eye, 0.022, 0.019, [0.038, 0.019, 0.015], 0.83)
        dab(eye - [0, 0.015], 0.017, 0.003, [0.067, 0.021, 0.012], 0.86)
        dab(eye + [0.001, 0.007], 0.021, 0.007, [0.05, 0.024, 0.017], 0.69)
        dab(point(brow), 0.021, 0.008, [0.124, 0.057, 0.036], 0.77)
        dab(eye - [0, 0.007], 0.016, 0.0027, [0.212, 0.102, 0.061], 0.41)
        dab(eye - [0, 0.012], 0.016, 0.0028, [0.071, 0.029, 0.022], 0.75)
        dab(point(cheek) - [0, 0.011], 0.028, 0.016, [0.317, 0.088, 0.062], 0.41)
        dab(point(cheek) + [0.001, 0.002], 0.016, 0.006, [0.346, 0.19, 0.097], 0.48)
        dab(point(cheek) - [0, 0.031], 0.021, 0.016, [0.09, 0.032, 0.019], 0.45)
        dab(point(cheek) - [0.003, 0.004], 0.014, 0.007, [0.419, 0.209, 0.147], 0.42)
        dab(point(c), 0.007, 0.0041, [0.089, 0.039, 0.025], 0.64)
        dab(point(c) + [0, 0.011], 0.006, 0.014, [0.176, 0.073, 0.041], 0.47)
        dab(point(d), 0.009, 0.006, [0.089, 0.039, 0.022], 0.71)
    dab(point(5), 0.005, 0.014, [0.436, 0.216, 0.147], 0.58)
    dab(point(1), 0.009, 0.006, [0.407, 0.176, 0.116], 0.61)
    dab(point(2), 0.015, 0.005, [0.098, 0.043, 0.037], 0.69)
    dab(point(0), 0.021, 0.0047, [0.163, 0.044, 0.037], 0.97)
    dab(point(17), 0.017, 0.0048, [0.246, 0.071, 0.041], 0.88)
    dab(point(18), 0.014, 0.004, [0.099, 0.037, 0.028], 0.76)
    dab(point(152) + [0, 0.011], 0.019, 0.009, [0.361, 0.203, 0.137], 0.59)
    # Sparse freckles across the nose and upper cheeks.
    # Seamed forehead and worn skin under both spectacles.
    for i in range(5):
        ridge = (
            0.028
            + 0.0054 * i
            + 0.0028 * np.cos(65 * x)
            + 0.001 * np.cos(173 * x + i * 0.647)
        )
        weight = np.exp(-(((z - ridge) / 0.00117) ** 2) - (x / 0.047) ** 4)[:, :, None]
        color *= 1 - 0.487 * weight
    for side in (-1, 1):
        p = point(98 if side < 0 else 327)
        crease = p[0] + side * (0.004 + 0.014 * np.sin(66 * (p[1] - z)))
        weight = np.exp(
            -(((x - crease) / 0.00232) ** 2) - ((z - p[1] + 0.013) / 0.017) ** 4
        )[:, :, None]
        color *= 1 - 0.521 * weight
        dab(point(117 if side < 0 else 346), 0.019, 0.009, [0.159, 0.046, 0.019], 0.34)
    dab(point(1), 0.01, 0.009, [0.373, 0.078, 0.023], 0.57)
    noise = np.random.default_rng(1671)
    for j in range(71):
        p = noise.normal(0, 0.028), noise.normal(-0.02, 0.006)
        dab(p, 0.00079, 0.00064, [0.071, 0.027, 0.017], noise.uniform(0.12, 0.44))
    for j in range(157):
        p = noise.uniform(-0.077, 0.077), noise.uniform(-0.072, 0.052)
        dab(
            p,
            0.0005 + 0.0017 * noise.random(),
            0.0017,
            [0.068, 0.028, 0.012],
            noise.uniform(0.06, 0.28),
        )
    grain = noise.normal(0, 0.012, (n, n, 1))
    rgba = np.ones((n, n, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(color + grain, 0, 1) ** (1 / 2.2)
    img = bpy.data.images.new("Underpass light", width=n, height=n, alpha=False)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    mat = material("Sallow", (0.211, 0.109, 0.062))
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    tree.links.new(tex.outputs[0], bsdf.inputs["Base Color"])
    mesh.materials.clear()
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.material_index = 0
    for loop in mesh.loops:
        p = inv @ (mesh.vertices[loop.vertex_index].co - origin)
        mesh.uv_layers.active.data[loop.index].uv = (0.5 + p.x / size, 0.5 + p.z / size)


complexion(portrait_object.data)
brush.bone = "Head"


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


# A thin crown with frayed white locks sweeping out behind the ears.
cap = pt(-0.016, -0.022, 1.741)
oval(cap, 0.092 * X, 0.109 * Y, 0.091 * Z, skin, 37)
for k in range(3):

    def line(t):
        return origin + view @ pt(
            0.088 * (t - 0.5),
            -0.005 - 0.024 * (2 * t - 1) ** 2,
            0.032 + 0.007 * k + 0.002 * sin(t * 11 + k),
        )

    tube(line, lambda t: 0.00034 + 0.00056 * sin(t * pi), shadow, 28)
for j in range(119):
    a = (j / 118 - 0.5) * 4.976 + 0.371
    phase = rng.uniform(-pi, pi)
    length = rng.uniform(1.063, 1.733)

    def lock(t):
        q = 0.53 + length * t + 0.094 * sin(a * 4 + phase)
        side = 0.009 * sin(18 * t + phase) + 0.006 * cos(14 * t + phase)
        return cap + pt(
            (0.103 + side) * sin(q) * sin(a) + 0.024 * t * t * sin(a),
            -(0.11 + side) * sin(q) * cos(a) - 0.054 * t * t,
            0.086 * cos(q) - 0.024 * t + 0.009 * sin(21 * t + phase),
        )

    tube(
        lock,
        lambda t: 0.0041 + 0.0026 * sin(pi * t) - 0.0036 * t,
        rng.choice(greys[:4] + wisps),
        24,
    )
    tube(
        lambda t: lock(t) + Z * 0.0046,
        lambda t: 0.00168 - 0.0014 * t,
        rng.choice(greys),
        23,
    )
    # Follow each main lock outwards, with separate tips breaking the
    # outline. Do not consume the stream that places his existing curls.
    for strand in range(2):
        spread = 0.013 + 0.028 * abs(sin(3.1 * a + phase + 0.39 * strand))

        def wisp(t):
            f = t * 14 + phase + strand * 0.913
            reach = spread * abs(t) ** 1.43 + 0.012 * sin(pi * t)
            return lock(0.901 * t) + pt(
                reach * sin(a) + 0.013 * sin(f) * t,
                -reach * cos(a) + 0.013 * cos(f * 1.27) * t - 0.026 * t * t,
                0.017 * sin(t * pi)
                + 0.016 * cos(f + 0.72) * t
                + 0.031 * t * t * sin(j * 5.4),
            )

        tube(
            wisp,
            lambda t: 0.00023 + (0.00177 - 0.00055 * strand) * (1 - 0.99 * t * t),
            greys[(j + 2 * strand) % 5],
            25,
        )
for i in range(47):
    a = rng.uniform(-2.61, 2.17)

    def fly(t):
        q = t * 2.32 + 0.217 * sin(t * 11 + i)
        return cap + pt(
            0.119 * sin(a) * sin(q) + 0.01 * cos(21 * t + i),
            -0.122 * cos(a) * sin(q) - 0.049 * t,
            0.096 * cos(q) + 0.012 * cos(22 * t + i),
        )

    tube(fly, lambda t: 0.00144 - 0.00119 * t, rng.choice(greys), 27)
for s in (-1, 1):
    points = [
        face[k]
        for k in (
            [127, 234, 93, 132, 58, 172] if s < 0 else [356, 454, 323, 361, 288, 397]
        )
    ]
    for j in range(38):
        u = j / 37
        thrust = rng.uniform(0.004, 0.009)

        def sidewhisker(t):
            return wave(points, 0.127 + 0.701 * t + 0.123 * u) + view @ pt(
                s * (-0.003 + 0.005 * sin(t * pi) + 0.002 * cos(13 * t + j)),
                0.001 + thrust * u + 0.003 * sin(16 * t + j),
                -0.003 * t * t + 0.004 * cos(13 * t + j),
            )

        tube(
            sidewhisker,
            lambda t: 0.0029 + 0.0016 * sin(t * pi) - 0.00274 * t,
            rng.choice(greys),
            23,
        )
    for j in range(4):
        p = face[33 if s < 0 else 263]
        tube(
            lambda t: p
            + view @ pt(0.018 * t * s, 0.002 - 0.014 * t, (j - 2) * t * 0.006),
            lambda t: 0.00069 - 0.00057 * t,
            shadow,
            12,
        )

for lip in ([61, 40, 37, 0], [291, 270, 267, 0]):
    for j in range(12):
        tube(
            lambda t: wave([face[k] for k in lip], t)
            + view
            @ pt(
                0.003 * sin(t * 12 + j),
                0.003 + 0.003 * sin(t * pi),
                0.002 + 0.007 * (j / 12) + 0.002 * cos(t * 9 + j),
            ),
            lambda t: 0.00036 + 0.00161 * sin(t * pi),
            rng.choice(greys),
            19,
        )
# Fine sideburns follow the measured cheek back towards the hairline.
for side in (-1, 1):
    ear = skull + pt(0.081 * side, 0.009 - 0.032 * side, -0.011)
    ids = [127, 234, 93, 132, 58, 172] if side < 0 else [356, 454, 323, 361, 288, 397]
    for j in range(54):
        f = j / 53
        root = ear + pt(
            side * (0.012 + 0.009 * sin(8 * j)), 0.047 - 0.053 * f, 0.086 - 0.017 * f
        )
        mid = ear + pt(
            side * (0.033 + 0.012 * sin(4 * j)), 0.015 - 0.054 * f, 0.021 + 0.032 * f
        )
        end = (
            wave([face[i] for i in ids], 0.192 + 0.688 * (1 - f))
            if f < 0.42
            else ear + pt(side * 0.047, -0.036 - 0.062 * f, 0.021 - 0.013 * sin(j))
        )

        def side_wave(t):
            k = j * 2.43 + t * 12.67
            return root.lerp(mid, t).lerp(mid.lerp(end, t), t) + pt(
                side * 0.007 * cos(k), 0.012 * sin(k + 0.4), 0.011 * sin(k + 1.7)
            ) * sin(pi * t)

        tube(
            side_wave,
            lambda t: 0.00029 + (0.0021 + 0.0015 * sin(4 * j) ** 2) * sin(pi * t),
            greys[(j * 7 % 17) % 5],
            22,
        )
    # Curl fine strands across the join of the scalp and temples.
    for j in range(28):
        f = j / 27
        x = 0.019 + 0.059 * f
        root = cap + pt(side * x, 0.078 - 0.042 * f, 0.047 + 0.013 * sin(4 * f))
        tip = ear + pt(side * (0.018 + 0.035 * f), -0.062 + 0.036 * f, 0.05 - 0.055 * f)
        mid = cap + pt(side * x * 1.42, 0.001, 0.117 - 0.053 * f + 0.016 * sin(j * 2))

        def stray(t):
            q = 13 * t + j * 1.29
            return root.lerp(mid, t).lerp(mid.lerp(tip, t), t) + pt(
                side * 0.01 * sin(q), 0.011 * sin(q + 0.421), 0.012 * cos(q)
            ) * sin(pi * t)

        tube(
            stray,
            lambda t: 0.00039 + 0.00156 * (1 - t * t),
            greys[(j * 11 % 17) % 5],
            31,
        )
    for i in range(38):
        f = i / 37
        start = face[2] + view @ pt(side * 0.014 * f, 0.005, -0.007 * f)
        tip = face[61 if side < 0 else 291] + view @ pt(
            side * (0.005 + 0.009 * sin(3.77 * i)), 0.009, -0.018 * f
        )
        tube(
            lambda t: start.lerp(tip, t)
            + view
            @ pt(
                0.005 * sin(11 * t + i) * t,
                0.011 * sin(pi * t),
                0.003 * cos(t * 7 + i) + 0.007 * sin(pi * t) * (1 - f),
            ),
            lambda t: 0.00027 + 0.0017 * (1 - t * t),
            greys[(i * 3) % 5],
            17,
        )
# Open lenses, deep turned rims, adjustable side screws and a wire
# bridge. A fine reflected arc crosses the upper bevel of each glass.
across = view @ X
normal = view @ toward
upward = view @ Z
centers = []
for s, (a, b) in [(-1, (33, 133)), (1, (362, 263))]:
    center = (face[a] + face[b]) * 0.5 + normal * 0.024
    centers.append(center)
    for depth, radius, metal in [
        (-0.009, 0.0043, buck),
        (-0.004, 0.0037, brassy),
        (0.002, 0.0031, charcoal),
        (0.006, 0.0025, steel),
    ]:
        ring(center + normal * depth, 0.027 * across, 0.027 * upward, radius, metal, 47)
    tube(
        lambda t: center
        + normal * 0.006
        + 0.023 * across * cos(0.78 + t * 1.013)
        + 0.023 * upward * sin(0.78 + t * 1.013),
        lambda t: 0.00083 * sin(pi * t) + 0.00011,
        pearl,
        14,
    )
    p = center + s * across * 0.03
    end = pt(0.094 * s, 0.008 - 0.032 * s, 1.72)
    tube(lambda t: p.lerp(end, t) + Z * 0.011 * sin(pi * t), 0.0048, charcoal, 23)
    bead(p, 0.0078, brassy)
    tube(lambda t: p + normal * 0.007 + upward * 0.009 * (t - 0.5), 0.0014, steel, 6)
tube(
    lambda t: centers[0].lerp(centers[1], 0.341 + 0.318 * t)
    + upward * (0.016 + 0.008 * sin(t * pi))
    + normal * 0.007,
    0.0033,
    brassy,
)
# The short lower row behind the ears catches the rim light when he turns.
for j in range(39):
    a = (j / 38 - 0.5) * 3.48

    def nape(t):
        return cap + pt(
            0.092 * sin(a) + 0.009 * sin(t * 13 + j),
            -(0.104 + 0.016 * sin(pi * t)) * cos(a) + 0.011 * cos(t * 16 + j),
            0.019 - 0.112 * t + 0.016 * sin(t * 13 + j),
        )

    tube(nape, lambda t: 0.0066 - 0.0058 * t, rng.choice(greys + wisps), 18)
    tube(
        lambda t: nape(t) + Z * 0.005,
        lambda t: 0.0014 - 0.0012 * t,
        rng.choice(greys),
        21,
    )
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.003, 0.012, 1.683),
        lambda t, v: 0.059
        - 0.023 * t**4
        + 0.003 * sin(4 * tau * v + 3 * t)
        - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (295 + 5 * sin(tau * v), 128 - 15 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.21, 0.176, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.004 * cos(14 * a + 12 * v) + 0.003 * sin(9 * a - 17 * v)
    return pt((0.928 * w + r) * cos(a), (0.907 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (218 + 12 * cos(tau * u), 216 - 48 * v),
)


def tufts(fn, n, r, colors):
    for k in range(n):
        p = fn((k + rng.random()) / n)
        length = rng.uniform(0.013, 0.051)
        curl = rng.uniform(0.002, 0.009)
        tube(
            lambda t: p
            + pt(curl * sin(11 * t + k), curl * cos(9 * t + k), -t * length),
            lambda t: r * (1 - t) + 0.00033,
            rng.choice(colors),
            7,
        )


def repair(fn, n, side, mat):
    tube(fn, 0.0037, reed[1], 26)
    for j in range(n):
        p = fn((j + 0.43) / n)
        skew = side * 0.017 + 0.005 * pt(sin(j), 0, cos(j))
        tube(
            lambda t: p + skew * (2 * t - 1) + 0.004 * sin(pi * t) * pt(0.5, 1, 0.246),
            0.00194,
            mat,
            6,
        )


def collar(u, v):
    a = tau * u
    r = 0.068 + 0.048 * v + 0.007 * cos(11 * a - v)
    return pt(r * cos(a), 0.012 + r * sin(a), 1.581 - 0.057 * v - 0.055 * sin(a))


patch(
    "Collar", collar, 47, 11, front, lambda u, v: (216 + 7 * cos(u * tau), 207 + 22 * v)
)
tube(lambda t: collar(t, 0.956), 0.0041, reed[3], 43)
for s in (-1, 1):

    def facing(u, v):
        a = 0.25 + s * (0.043 + 0.041 * u - 0.033 * v)
        return bodice(a, 0.944 - 0.266 * v) + pt(
            0.021 * s * u, 0.038 * u + 0.021, 0.029 * (1 - v) - 0.051 * v * (1 - u)
        )

    patch(
        "Folded collar", facing, 14, 19, front, lambda u, v: (229 + 9 * u, 166 + 26 * v)
    )
    tube(lambda t: facing(0.989, t), 0.0033, reed[4])
    for side in (-1, 1):

        def leather(u, v, side=side):
            a = (0.25 if side == 1 else 0.75) + s * (
                0.123 + 0.041 * (u - 0.5) - (0.014 if side > 0 else 0.237) * v
            )
            return bodice(a, 0.929 - 0.888 * v) + pt(
                0.023 * s * (1 - v), side * (0.019 + 0.007 * s), 0.014 * (1 - v)
            )

        patch(
            "Cross braces",
            leather,
            12,
            32,
            rear,
            lambda u, v: (337 + 7 * u, 183 + 37 * v),
        )
        for u in (0.009, 0.988):
            tube(lambda t: leather(u, t), 0.0034, buck, 32)
        p = leather(0.524, 0.283)
        ring(p, X * 0.021, Z * 0.028, 0.0048, iron)
        for j in range(6):
            bead(leather(0.41, 0.117 * j + 0.092), 0.0037, brassy)

    # Lay a stitched saddle from the front strap to the crossing on
    # his back. Riveted ends overlap the straps as his arms rise.
    def shoulder(t, v):
        # The bodice's front and back use opposite winding along X.
        # Follow the actual strap borders to seat the saddle at either end.
        a = 0.25 - s * (0.123 + 0.041 * (v - 0.5) - 0.014 * 0.074)
        p = bodice(a, 0.929 - 0.888 * 0.074) + pt(
            -0.023 * s * 0.926, 0.019 - 0.007 * s, 0.013
        )
        q = pt(s * (0.124 + (v - 0.5) * 0.042), 0.008, 1.582)
        r = leather(v, 0.075, side=-1)
        bow = p.lerp(q, t).lerp(q.lerp(r, t), t)
        return bow + pt(
            0, 0.003 * cos(pi * t), 0.002 + 0.003 * sin(pi * v)
        )

    patch(
        "Shoulder leather",
        shoulder,
        31,
        8,
        rear,
        lambda t, v: (337 + 7 * v, 183 + 24 * t),
    )
    for edge in (0.016, 0.984):
        tube(lambda t: shoulder(t, edge), 0.0033, buck, 26)
        for j in range(15):
            tube(
                lambda t: shoulder((j + 0.55 * t) / 15, 0.12 + 0.75 * edge)
                + Z * 0.0021,
                0.00135,
                straw,
                5,
            )
    for end in (0.038, 0.941):
        bead(shoulder(end, 0.5), 0.0068, brassy)
brush.bone = "Breastplate"


def bib(u, v):
    return bodice(0.25 + 0.422 * (u - 0.5), 0.721 - 0.685 * v) + pt(
        0, 0.042 + 0.008 * cos(u * 27 + 11 * v), 0.011 * cos(13 * u) * v
    )


patch("Scored bib", bib, 46, 31, rear, lambda u, v: (291 + 59 * u, 277 + 91 * v))
tube(lambda t: bib(t, 0.011), 0.0044, oak, 42)
for s in (0, 1):
    tube(lambda t: bib(0.004 + 0.992 * s, t), 0.0043, reed[1], 29)


def baldric(t):
    q = 2 * t - 1
    return pt(0.197 * q, 0.227 - 0.056 * q * q, 1.372 - 0.194 * t)


for v in (-1, 0, 1):
    tube(lambda t: baldric(t) + Z * 0.016 * v, 0.013, buck, 29)


# Turn each spare eye separately and tip it away from the apron.
def grate_pin(p, axis, radius, length, mat):
    side = axis.cross(toward).normalized()
    ring(p, side * radius, axis * radius, 0.0046, mat)
    tube(lambda t: p - axis * (radius * (1 - t) + length * t), 0.0058, charcoal, 17)
    tube(
        lambda t: p + toward * 0.005 - axis * (radius * (1 - t) + length * t),
        0.0026,
        steel,
        17,
    )
    for j in range(3):
        ring(
            p - axis * (radius + 0.009 + j * 0.0047),
            side * 0.006,
            toward * 0.006,
            0.0021,
            steel,
            15,
        )
    bead(p - axis * length, 0.0063, iron)


for j in range(9):
    brush.bone = f"Spare.{j}"
    p = baldric(0.024 + 0.119 * j) + toward * 0.019
    grate_pin(p, pt(0.376 - 0.084 * j, -0.133, 1).normalized(), 0.017, 0.146, steel)
brush.bone = "Root"
oval(hip, 0.213 * X, 0.17 * Y, 0.162 * Z, buck, 23)


def waist(u, v):
    a = tau * u
    return pt(0.236 * cos(a), 0.207 * sin(a), 1.051 + 0.066 * v + 0.018 * sin(3 * a))


patch("Belt", waist, 64, 11, rear, lambda u, v: (321 + 13 * sin(u * tau), 246 + 11 * v))
for v in (0.018, 0.997):
    tube(lambda t: waist(t, v), 0.0041, buck, 57)
for u in (0.723, 0.298):
    p = waist(u, 0.432)
    ring(p, 0.043 * X, 0.032 * Z, 0.006, iron)
    tube(lambda t: p + 0.042 * X * t, 0.0032, steel)
brush.bone = "Apron"
for i in range(4):

    def panel(u, v):
        a = pi * i * 0.5 + 1.83 * (u - 0.5) + 0.133 * v
        r = (
            0.221
            + 0.132 * v
            + 0.013 * sin(17 * a - 6 * v)
            + 0.011 * sin(11 * a + 7 * v)
        )
        return pt(
            r * sin(a),
            0.944 * r * cos(a),
            1.071
            - (0.452 + 0.057 * (i % 2) + 0.024 * cos(5 * a) + 0.011 * sin(27 * a)) * v,
        )

    patch("Work apron", panel, 39, 29, rear, lambda u, v: (261 + 46 * u, 328 + 102 * v))
    tufts(lambda t: panel(t, 1), 28, 0.0011, [reed[2], hemp, oak])
    tube(lambda t: panel(t, 0.982), 0.0033, buck, 31)
    for j in (0, 1):
        u = 0.047 + 0.906 * j
        tube(lambda t: panel(u, t), 0.0034, buck, 29)
        bead(panel(u, 0.917), 0.0074, brassy)
for i in (-1, 1):
    brush.bone = f"Pouch.{i}"
    p = pt(0.251 * i, 0.093, 0.914)

    def bag(u, v):
        a = tau * u
        r = 0.086 + 0.006 * sin(9 * a + 13 * v)
        return p + pt(0.862 * r * sin(a), 1.238 * r * cos(a), 0.11 - 0.217 * v)

    patch(
        "Pouch",
        bag,
        38,
        17,
        front,
        lambda u, v: (399 + 11 * cos(u * tau), 331 + 47 * v),
    )
    tube(lambda t: bag(t, 0), 0.0052, oak, 32)
    oval(p - Z * 0.107, 0.079 * X, 0.111 * Y, 0.021 * Z, buck)
    ring(p + Z * 0.134, 0.024 * X, 0.051 * Z, 0.0071, iron)
    for j in (-1, 1):

        def strap(t):
            return p + pt(0.077 * i, 0.066 * j, -0.127 + 0.268 * t)

        tube(strap, 0.01, buck, 19)
        bead(strap(0.622) + X * 0.009 * i, 0.008, iron)
    if i < 0:
        grate_pin(
            p + Z * 0.146, pt(-0.198, 0.34, 0.982).normalized(), 0.024, 0.167, iron
        )
    else:

        def lid(u, v):
            return p + pt(0.079 * sin(2 * v), 0.183 * (u - 0.5), 0.113 * cos(2 * v))

        patch("Lid", lid, 23, 13, front, lambda u, v: (391 + 22 * u, 321 + 24 * v))
        bead(lid(0.51, 0.891), 0.01, brassy)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.067 * X, 0.067 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.097 + 0.016 * v + 0.006 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
        return k.lerp(a, v) + pt(r * cos(q), r * sin(q), -0.046)

    patch(
        "Leather breeks",
        trousers,
        38,
        26,
        rear,
        lambda u, v: (385 + 11 * sin(tau * u), 519 - 58 * v),
    )

    # Close the gathered cloth under each kneecap. The cut is visible
    # during the low turn.
    def tucked(u, v):
        a = tau * u
        return trousers(u, 0).lerp(k - Z * 0.129, v) + pt(
            0.012 * cos(a), 0.012 * sin(a), -0.024
        ) * sin(pi * v)

    patch(
        "Roll",
        tucked,
        38,
        12,
        rear,
        lambda u, v: (283 + 14 * sin(tau * u), 514 - 28 * v),
    )
    for i in (0.057, 0.224):
        tube(lambda u: tucked(u, i), 0.0041, reed[2], 35)
    patch(
        "Seat",
        lambda u, v: trousers(u, 1).lerp(a + Z * 0.055, v),
        38,
        9,
        rear,
        lambda u, v: (277 + 21 * sin(tau * u), 433 - 33 * v),
    )
    brush.bone = "Shin." + s
    patch(
        "Gaiters",
        arc(
            h,
            k,
            lambda u, v: 0.053
            + 0.043 * smooth(u * 2)
            + 0.007 * cos(24 * u + 3 * tau * v),
        ),
        33,
        32,
        front,
        lambda u, v: (237 + 7 * cos(v * tau), 580 - 67 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.056 + 0.042 * smooth(t * 2)
            return h.lerp(k, 0.047 + 0.523 * t) + pt(r * cos(b), r * sin(b), 0)

        tube(lace, 0.0043, reed[2], 60)
    brush.bone = "Foot." + s
    sole = h - Z * h.z

    def shoe(t, v):
        a = t * tau
        z, width, length, shift = at(
            v,
            [
                (0, 0.066, 0.126, 0.052),
                (0.025, 0.074, 0.146, 0.055),
                (0.065, 0.072, 0.142, 0.051),
                (0.089, 0.071, 0.107, 0.028),
                (0.119, 0.066, 0.071, 0),
                (0.175, 0.072, 0.071, 0),
            ],
        )
        return sole + pt(width * cos(a), shift + length * sin(a), z)

    patch(
        "Leather boot",
        shoe,
        46,
        25,
        front,
        lambda u, v: (226 + 11 * sin(tau * u), 613 - 37 * v),
    )
    oval(sole + pt(0, 0.052, 0.012), right * 0.066, toward * 0.132, Z * 0.012, ash, 18)
    for v in (0.15, 0.21, 0.72, 0.91):
        tube(lambda t: shoe(t, v), 0.006, oak if v > 0.31 else ash, 40)
    for j in range(3):
        p = h + pt(0, 0.063 - 0.015 * j, -0.034 + j * 0.021)
        tube(
            lambda t: p
            + pt(0.053 * (2 * t - 1), 0.037 * sin(pi * t), 0.01 * sin(pi * t)),
            0.006,
            reed[2],
            14,
        )

for s, (a, e, w, h) in arms.items():
    side = int(s)
    brush.bone = "Arm." + s
    sleeve = arc(
        a + Z * 0.023,
        e - Z * 0.011,
        lambda u, v: 0.074
        + 0.017 * sin(pi * u)
        + 0.009 * sin(tau * v * 8 + 14 * u)
        + 0.006 * cos(22 * u + 4 * tau * v),
        Y,
    )
    patch(
        "Russet linen",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (201 + 9 * cos(tau * v), 158 + 56 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (221 + 8 * cos(tau * v), 162 + 24 * t),
    )
    oval(a, 0.079 * X, 0.079 * Y, 0.067 * Z, hemp)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Creased sleeve",
            gather,
            12,
            42,
            rear,
            lambda u, v: (215 + 8 * sin(tau * v), 181 + 18 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, reed[1], 44)
    brush.bone = "Forearm." + s
    oval(e, 0.066 * X, 0.065 * Y, 0.07 * Z, oak, 17)
    arm = arc(
        e,
        w,
        lambda u, v: 0.047
        - 0.019 * u
        + 0.007 * sin(pi * u)
        + 0.002 * cos(13 * u + tau * v * 4),
        Y,
    )
    brush.grid("Forearm", arm, 29, 31, skin)
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.191 * u, v),
        11,
        39,
        front,
        lambda u, v: (196 + 7 * cos(tau * v), 243 + 18 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.032 + j * 0.114 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.173, v), 19, 0.001, [cream, hemp, reed[2]])
    brush.bone = "Hand." + s
    oval(w, 0.032 * X, 0.032 * Y, 0.032 * Z, skin, 16)
    end = h + (pt(0.004, -0.024, 0.029) if side < 0 else pt(0.018, -0.013, -0.017))
    tube(lambda t: w.lerp(end, t), lambda t: 0.029 + 0.004 * sin(pi * t), skin, 18)
    if side < 0:
        oval(
            h + pt(0.005 * side, -0.017, 0.022),
            0.048 * X,
            0.034 * Y,
            0.041 * Z,
            skin,
            21,
        )
        for j, d in enumerate(digits):
            brush.bone = d + "." + s
            x = side * (0.031 - j * 0.021)
            r = (0.0087, 0.0095, 0.0099, 0.0093)[j]
            points = [
                pt(x, -0.008, 0.038),
                pt(x + 0.004 * side, 0.018, 0.032),
                pt(x, 0.029, 0.012),
                pt(x + 0.001, 0.034, -0.007),
                pt(x + 0.004, 0.029, -0.024),
                pt(x + 0.009 - 0.003 * j, 0.013, -0.037 + 0.002 * j),
            ]

            def finger(t):
                return h + wave(points, t)

            tube(
                finger,
                lambda t: r * (1.19 - 0.41 * t + 0.063 * cos(8 * pi * t)),
                skin,
                25,
            )
            for t in (0.193, 0.418, 0.611, 0.786, 1):
                bead(finger(t), r * (1.196 - 0.377 * t), skin)
            oval(
                finger(0.871) + pt(0, 0.006, -0.004),
                X * 0.006,
                Y * 0.002,
                Z * 0.005,
                rose,
            )
        brush.bone = "Thumb." + s
        points = [
            pt(-0.017 * side, -0.034, 0.021),
            pt(-0.034 * side, -0.021, 0.017),
            pt(-0.044 * side, -0.011, 0.009),
            pt(-0.052 * side, 0.011, 0.002),
            pt(-0.052 * side, 0.024, -0.012),
        ]
        tube(lambda t: h + wave(points, t), lambda t: 0.018 - 0.008 * t, skin, 23)
        bead(h + points[-1], 0.01, skin)
        oval(h + points[-1] + toward * 0.009, 0.006 * X, 0.002 * Y, 0.006 * Z, rose)
    else:
        oval(end, 0.031 * X, 0.023 * Y, 0.044 * Z, skin, 18)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s
            z = 0.031 - 0.02 * j - 0.002 * cos(2 * j)
            r = (0.0091, 0.0094, 0.0088, 0.00792)[j]
            path = [
                pt(0.034, -0.007, z - 0.008),
                pt(0.029, 0.008, z + 0.004),
                pt(0.013, 0.017, z + 0.003),
                pt(-0.006, 0.014, z),
                pt(-0.014, 0.004, z - 0.003 - 0.001 * j),
                pt(-0.008, -0.008, z - 0.005 - 0.001 * j),
            ]

            def finger(t):
                return (
                    h
                    + wave(path, t)
                    + pt(0.001 * j, 0.00076 * j, -0.0017 * j * sin(pi * t))
                )

            tube(
                finger,
                lambda t: r * (1.19 - 0.373 * t + 0.064 * cos(t * tau * 4)),
                skin,
                23,
            )
            bead(finger(1), 0.824 * r, skin)
            oval(finger(0.79) - 0.008 * X, 0.002 * X, 0.006 * Y, 0.006 * Z, rose)
        brush.bone = "Thumb." + s
        path = [
            pt(0.014, -0.022, -0.027),
            pt(-0.012, -0.028, -0.009),
            pt(-0.017, -0.019, 0.008),
            pt(-0.01, -0.013, 0.029),
        ]
        tube(lambda t: h + wave(path, t), lambda t: 0.016 - 0.006 * t, skin, 19)
        bead(h + path[-1], 0.011, skin)
brush.bone = "Implement"
grate_pin(pin, Z, 0.028, 0.263, steel)
ring(hand + Z * 0.091, 0.009 * X, 0.009 * Y, 0.0027, brassy)
brush.bone = "Rag"
tube(lambda t: rag + 0.134 * (t - 0.5) * X, 0.023, hemp, 16)
for i in (-1, 1):

    def fold(u, v):
        w = 0.054 + 0.14 * v
        return rag + pt(
            i * (0.041 + 0.079 * v + 0.017 * sin(8 * u + v)),
            w * (u - 0.5) + 0.017 * sin(17 * u + v),
            0.018 - v * (0.331 + 0.045 * sin(11 * u) + 0.032 * i),
        )

    for j in (0, 1):
        brush.bone = "Rag" if not j else "Selvedge"
        patch(
            "Grease cloth",
            lambda u, v: fold(u, (0.38 * v if not j else 0.274 + 0.726 * v)),
            29,
            24,
            front,
            lambda u, v: (212 + 15 * u, 399 + 37 * v),
        )
    tufts(lambda t: fold(t, 1), 19, 0.0012, [reed[3], hemp, cream])
    tube(lambda t: fold(t, 0.971), 0.0029, straw, 27)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    heel = stride**2
    breath = float(name == "Idle") * sin(p * 2)
    # Hold the eye up to the light, then polish the rim with a dry rag.
    look = beat("Idle", 0.027, 0.193, 0.314, 0.54)
    twist = look * sin(4 * p)
    wipe = beat("Idle", 0.264, 0.479, 0.668, 0.914)
    buff = wipe * sin(5 * p)
    check = beat("Idle", 0.576, 0.771, 0.819, 0.979)
    # Rotate the ring end out of his sight line. Tuck the elbow,
    # extend on the planting heel, turn and inspect the eye once more.
    sight = beat("Attack", 0.013, 0.151, 0.214, 0.34)
    draw = beat("Attack", 0.088, 0.267, 0.321, 0.467)
    plant = beat("Attack", 0.232, 0.496, 0.656, 0.91)
    step = beat("Attack", 0.232, 0.314, 0.39, 0.493) + beat(
        "Attack", 0.656, 0.719, 0.801, 0.91
    )
    cast = beat("Attack", 0.29, 0.471, 0.563, 0.74)
    reach = beat("Attack", 0.371, 27 / 52, 27 / 52, 0.701)
    turn = beat("Attack", 0.533, 0.657, 0.681, 0.847)
    reset = beat("Attack", 0.676, 0.816, 0.852, 0.973)
    hit = beat("Hit", 0, 0.183, 0.24, 0.597)
    gasp = beat("Hit", 0.123, 0.329, 0.449, 0.78)
    catch = beat("Hit", 0.387, 0.677, 0.763, 0.979)
    # A spare tucked against the belt. A last raised salute.
    tuck = beat("Victory", 0.016, 0.23, 0.334, 0.582)
    offer = beat("Victory", 0.323, 0.691)
    salute = beat("Victory", 0.567, 0.816, 0.864, 0.98)
    # Cover the goggles with the rag and bow over the bandolier.
    cover = beat("Yield", 0.013, 0.387)
    sink = beat("Yield", 0.181, 0.668)
    bowed = beat("Yield", 0.459, 0.949)
    shift = pt(
        0.044 * stride
        + 0.06 * look
        - 0.027 * wipe
        + 0.014 * buff
        + 0.067 * check
        - 0.04 * sight
        + 0.139 * draw
        + 0.069 * plant
        - 0.086 * reach
        - 0.08 * turn
        + 0.098 * reset
        + 0.094 * hit
        - 0.043 * gasp
        + 0.074 * catch
        + 0.072 * tuck
        - 0.079 * offer
        + 0.032 * salute
        - 0.061 * cover
        + 0.08 * sink
        - 0.097 * bowed,
        0.018 * heel
        + 0.035 * look
        - 0.033 * wipe
        + 0.053 * check
        + 0.056 * sight
        - 0.107 * draw
        + 0.122 * plant
        + 0.089 * cast
        + 0.067 * reach
        - 0.071 * reset
        - 0.093 * hit
        + 0.026 * catch
        + 0.054 * tuck
        + 0.073 * offer
        + 0.028 * salute
        - 0.084 * cover
        + 0.043 * sink
        - 0.016 * bowed,
        0.007 * breath
        - 0.031 * heel
        - 0.012 * look
        - 0.046 * wipe
        + 0.013 * buff
        - 0.019 * check
        - 0.028 * sight
        - 0.084 * draw
        - 0.074 * plant
        - 0.036 * cast
        - 0.023 * reach
        - 0.073 * turn
        - 0.019 * reset
        - 0.041 * hit
        - 0.066 * gasp
        - 0.038 * catch
        - 0.076 * tuck
        - 0.023 * offer
        + 0.014 * salute
        - 0.034 * cover
        - 0.133 * sink
        - 0.056 * bowed,
    )
    key("Root", Q(), shift)
    yaw = (
        0.159 * stride
        + 0.211 * look
        - 0.164 * wipe
        + 0.074 * buff
        + 0.231 * check
        - 0.22 * sight
        + 0.442 * draw
        - 0.372 * cast
        - 0.104 * reach
        - 0.417 * turn
        + 0.243 * reset
        + 0.431 * hit
        - 0.266 * gasp
        + 0.243 * catch
        - 0.227 * tuck
        + 0.144 * offer
        + 0.172 * salute
        - 0.264 * cover
        + 0.129 * sink
        - 0.241 * bowed
    )
    pitch = (
        0.023 * breath
        + 0.056 * heel
        - 0.088 * look
        + 0.137 * wipe
        + 0.087 * check
        + 0.136 * sight
        - 0.141 * draw
        + 0.269 * cast
        + 0.069 * reach
        + 0.127 * turn
        - 0.083 * reset
        - 0.267 * hit
        + 0.131 * gasp
        + 0.121 * catch
        + 0.229 * tuck
        - 0.117 * offer
        + 0.169 * salute
        - 0.067 * cover
        + 0.196 * sink
        + 0.323 * bowed
    )
    lean = (
        0.057 * stride
        + 0.126 * look
        - 0.126 * wipe
        + 0.059 * buff
        + 0.117 * check
        - 0.127 * sight
        + 0.192 * draw
        - 0.119 * cast
        + 0.071 * reach
        - 0.156 * turn
        + 0.126 * reset
        + 0.239 * hit
        - 0.143 * gasp
        + 0.14 * catch
        + 0.111 * tuck
        - 0.109 * offer
        + 0.087 * salute
        - 0.136 * cover
        + 0.186 * sink
        - 0.134 * bowed
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.614 * yaw
            - 0.467 * walk
            + 0.126 * look
            - 0.339 * wipe
            + 0.066 * buff
            + 0.161 * check
            - 0.426 * sight
            - 0.467 * draw
            - 0.429 * cast
            - 0.164 * turn
            - 0.216 * reset
            + 0.124 * hit
            - 0.627 * gasp
            - 0.173 * catch
            - 0.373 * tuck
            - 0.114 * offer
            - 0.412 * salute
            - 0.511 * cover
            - 0.11 * sink
            - 0.214 * bowed,
        )
        @ Q(
            X,
            -0.436 * pitch
            + 0.19 * walk
            - 0.139 * look
            + 0.296 * wipe
            - 0.109 * check
            + 0.106 * sight
            + 0.169 * draw
            + 0.284 * cast
            + 0.319 * turn
            + 0.236 * reset
            - 0.221 * hit
            + 0.46 * gasp
            + 0.113 * catch
            + 0.529 * tuck
            - 0.084 * offer
            + 0.391 * salute
            + 0.196 * cover
            + 0.231 * sink
            + 0.17 * bowed,
        )
        @ Q(
            Y,
            -0.591 * lean
            + 0.159 * look
            + 0.116 * twist
            - 0.166 * wipe
            - 0.133 * sight
            + 0.173 * draw
            - 0.161 * turn
            + 0.179 * hit
            - 0.136 * offer
            + 0.174 * cover
            - 0.153 * bowed,
        ),
    )
    drift = (
        0.024 * breath
        + 0.139 * stride
        + 0.124 * look
        - 0.132 * wipe
        + 0.11 * buff
        - 0.131 * sight
        + 0.287 * draw
        - 0.211 * cast
        + 0.117 * reach
        - 0.213 * turn
        + 0.177 * reset
        + 0.265 * hit
        - 0.208 * gasp
        + 0.131 * catch
        + 0.173 * tuck
        - 0.137 * offer
        + 0.146 * salute
        - 0.21 * cover
        + 0.123 * sink
        - 0.117 * bowed
    )
    key("Breastplate", Q(X, 0.021 * drift))
    for j in range(9):
        key(
            f"Spare.{j}",
            Q(X, -0.152 + 0.321 * drift - 0.136 * heel - 0.221 * plant - 0.149 * sink)
            @ Q(Y, 0.21 * drift + 0.047 * sin(2 * p + j) * walk),
        )
    key(
        "Apron",
        Q(X, -0.171 * plant + 0.171 * drift - 0.069 * heel - 0.121 * sink)
        @ Q(Y, 0.063 * yaw),
    )
    for i in (-1, 1):
        key(
            f"Pouch.{i}",
            Q(X, 0.61 * drift + 0.181 * i * stride - 0.071 * plant)
            @ Q(Y, -0.127 * i + 0.19 * drift),
        )
    key("Rag", Q(X, 0.711 * drift + 0.23 * stride) @ Q(Y, 0.351 * yaw - 0.13 * reach))
    key(
        "Selvedge",
        Q(X, -0.541 * drift + 0.291 * heel - 0.183 * cast + 0.361 * turn)
        @ Q(Y, -0.21 * yaw + 0.341 * stride),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.417 * plant, 0.069 * step) if s == "1" else V())
            - shift
        )
        # Keep both links at their cut length through the crouch.
        axis = (dest - a).normalized()
        pole = toward + X * int(s) * (0.124 + 0.31 * sink)
        plane = (pole - axis * axis.dot(pole)).normalized()
        half = (dest - a).length * 0.5
        knee = (dest + a) * 0.5 + plane * sqrt(
            max(0.000069, (k - a).length_squared - half**2)
        )
        upper = (k - a).rotation_difference(knee - a)
        lower = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, upper)
        key(
            "Shin." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (knee - a) - (k - a),
        )
        key("Foot." + s, lower.inverted(), lower.inverted() @ (dest - knee) - (h - k))
    for s, (a, e, w, h) in arms.items():
        if s == "1":
            goal = h + pt(
                0.053 * stride
                + 0.061 * walk
                - 0.036 * look
                - 0.209 * wipe
                + 0.041 * buff
                + 0.071 * check
                - 0.161 * sight
                + 0.146 * draw
                - 0.171 * cast
                - 0.121 * reach
                - 0.28 * turn
                + 0.117 * reset
                + 0.179 * hit
                + 0.017 * gasp
                + 0.146 * catch
                - 0.162 * tuck
                + 0.072 * offer
                - 0.062 * salute
                + 0.143 * cover
                - 0.116 * sink
                - 0.12 * bowed,
                0.146 * stride
                + 0.093 * walk
                + 0.093 * look
                + 0.123 * wipe
                + 0.067 * check
                + 0.089 * sight
                - 0.183 * draw
                + 0.321 * cast
                + 0.119 * reach
                + 0.183 * turn
                + 0.064 * reset
                + 0.111 * hit
                + 0.162 * gasp
                + 0.091 * catch
                + 0.033 * tuck
                + 0.121 * offer
                + 0.087 * salute
                + 0.067 * cover
                + 0.12 * sink
                + 0.064 * bowed,
                -0.361 * walk
                + 0.081 * stride
                + 0.061 * look
                - 0.21 * wipe
                + 0.131 * check
                - 0.036 * sight
                - 0.281 * draw
                - 0.29 * cast
                - 0.089 * reach
                - 0.199 * turn
                - 0.273 * reset
                + 0.136 * hit
                - 0.248 * gasp
                - 0.314 * catch
                - 0.486 * tuck
                + 0.171 * offer
                - 0.086 * salute
                - 0.417 * cover
                - 0.083 * sink
                + 0.097 * bowed,
            )
            rot = (
                Q(
                    Z,
                    -0.231 * stride
                    + 0.161 * look
                    - 0.231 * wipe
                    + 0.171 * sight
                    - 0.113 * draw
                    + 0.163 * cast
                    - 0.347 * turn
                    + 0.231 * reset
                    + 0.412 * hit
                    - 0.171 * gasp
                    + 0.217 * tuck
                    + 0.137 * offer
                    - 0.144 * cover,
                )
                @ Q(
                    X,
                    0.326 * walk
                    - 0.143 * look
                    + 0.391 * wipe
                    + 0.134 * sight
                    + 0.736 * draw
                    + 1.111 * cast
                    + 0.463 * reach
                    + 0.741 * turn
                    + 0.343 * reset
                    - 0.631 * hit
                    + 0.437 * gasp
                    + 0.179 * catch
                    + 0.373 * tuck
                    - 0.046 * offer
                    + 0.367 * salute
                    + 0.721 * cover
                    + 0.426 * sink,
                )
                @ Q(
                    Y,
                    0.216 * stride
                    + 0.273 * twist
                    - 0.178 * wipe
                    + 0.176 * check
                    + 0.131 * sight
                    + 0.351 * draw
                    - 0.114 * cast
                    - 0.467 * turn
                    + 0.141 * reset
                    + 0.551 * hit
                    - 0.177 * gasp
                    - 0.412 * tuck
                    + 0.237 * offer
                    - 0.251 * cover,
                )
            )
            wrist = spine.inverted() @ rot
            target = hip + spine.inverted() @ (goal - rot @ (h - w) - hip)
            guide = pt(0.614, -0.311, -0.745)
        else:
            goal = h + pt(
                -0.037 * walk
                - 0.038 * stride
                + 0.063 * look
                + 0.334 * wipe
                + 0.034 * buff
                - 0.039 * check
                + 0.117 * sight
                + 0.251 * draw
                - 0.137 * cast
                - 0.063 * reach
                + 0.173 * turn
                - 0.047 * reset
                - 0.116 * hit
                + 0.278 * gasp
                - 0.071 * catch
                + 0.096 * tuck
                - 0.081 * offer
                + 0.293 * salute
                + 0.396 * cover
                - 0.079 * sink,
                -0.171 * stride
                + 0.048 * walk
                + 0.063 * look
                + 0.18 * wipe
                + 0.123 * check
                + 0.211 * sight
                + 0.174 * draw
                - 0.193 * cast
                - 0.127 * reach
                + 0.184 * turn
                + 0.141 * reset
                + 0.161 * hit
                + 0.168 * gasp
                + 0.107 * catch
                + 0.081 * tuck
                + 0.113 * offer
                + 0.164 * salute
                + 0.147 * cover
                - 0.041 * sink,
                0.084 * walk
                - 0.059 * stride
                + 0.063 * look
                + 0.527 * wipe
                + 0.057 * buff
                + 0.14 * check
                + 0.189 * sight
                + 0.243 * draw
                + 0.083 * cast
                + 0.116 * reach
                + 0.211 * turn
                + 0.171 * reset
                + 0.311 * hit
                + 0.469 * gasp
                + 0.206 * catch
                + 0.054 * tuck
                + 0.191 * offer
                + 0.284 * salute
                + 0.69 * cover
                - 0.167 * sink
                + 0.073 * bowed,
            )
            wrist = (
                Q(
                    Z,
                    0.213 * stride
                    - 0.361 * wipe
                    + 0.147 * buff
                    - 0.233 * draw
                    + 0.413 * cast
                    - 0.111 * turn
                    + 0.412 * hit
                    - 0.373 * gasp
                    + 0.216 * offer
                    - 0.177 * cover,
                )
                @ Q(
                    X,
                    -0.16 * heel
                    - 0.611 * wipe
                    - 0.173 * sight
                    - 0.318 * draw
                    - 0.214 * turn
                    - 0.477 * hit
                    - 0.631 * gasp
                    - 0.214 * offer
                    - 0.413 * salute
                    - 0.681 * cover,
                )
                @ Q(
                    Y,
                    0.156 * stride
                    - 0.413 * wipe
                    + 0.16 * buff
                    - 0.196 * draw
                    + 0.31 * cast
                    - 0.117 * turn
                    + 0.243 * hit
                    - 0.317 * gasp
                    - 0.213 * salute
                    - 0.467 * cover,
                )
            )
            target = goal - wrist @ (h - w)
            guide = pt(-0.691, -0.251, -0.729)
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        pole_axis = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + pole_axis * sqrt(max(0.00009, (e - a).length_squared - length**2))
        )
        upper = (e - a).rotation_difference(joint - a)
        lower = (w - e).rotation_difference(target - joint)
        key("Arm." + s, upper)
        key(
            "Forearm." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (joint - a) - (e - a),
        )
        key(
            "Hand." + s,
            lower.inverted() @ wrist,
            lower.inverted() @ (target - joint) - (w - e),
        )
        curl = (
            0.033 * breath
            + 0.061 * stride
            + 0.094 * look
            - 0.046 * wipe
            + 0.096 * buff
            + 0.084 * draw
            + 0.121 * cast
            + 0.119 * hit
            - 0.071 * gasp
            + 0.066 * offer
            + 0.109 * cover
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(Z, curl * 0.43) if s == "1" else Q(X, curl * 0.53))
        key("Thumb." + s, Q(Y, -0.507 * curl))
    key("Implement")


bake(rig, (104, 36, 52, 17, 74, 55), pose)
