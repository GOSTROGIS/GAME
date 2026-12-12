"""Evan Truss, beam inspector. Fitted on his studio skeleton."""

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
body.data = bpy.data.meshes.new("Beam inspector")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1673)
front = paint("Beam inspection", folder / "march-concepts/evan_truss.webp")
rear = paint("Tunic", folder / "march-back-paintings/evan_truss-rear.webp")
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


olive = material("Moss", (0.094, 0.076, 0.037))
cloak = material("Twill", (0.066, 0.054, 0.026))
hide = material("Leather", (0.068, 0.033, 0.016))
pewter = material("Pewter flask", (0.179, 0.151, 0.147))
pewter.metallic = 0.718
malt = material("Honey glass", (0.511, 0.152, 0.018))
malt.use_nodes = True
lamp = malt.node_tree.nodes["Principled BSDF"]
lamp.inputs["Emission Color"].default_value = (0.876, 0.296, 0.033, 1)
lamp.inputs["Emission Strength"].default_value = 0.53
wick = material("Wick", (0.95, 0.666, 0.343))
wick.use_nodes = True
lamp = wick.node_tree.nodes["Principled BSDF"]
lamp.inputs["Emission Color"].default_value = (1, 0.771, 0.316, 1)
lamp.inputs["Emission Strength"].default_value = 1.49
arms = {
    "-1": (
        pt(-0.186, 0.007, 1.463),
        pt(-0.272, 0.096, 1.214),
        pt(-0.317, 0.263, 0.989),
        pt(-0.347, 0.293, 0.916),
    ),
    "1": (
        pt(0.193, 0.01, 1.47),
        pt(0.436, 0.121, 1.356),
        pt(0.636, 0.269, 1.486),
        pt(0.681, 0.308, 1.532),
    ),
}
handles = {"-1": Z, "1": toward}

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


hand = arms["-1"][3]
head = hand - Z * 0.347
place("Implement", hand, head, "Hand.-1")
place("Light", pt(0.237, 0.158, 1.101), pt(0.263, 0.183, 0.857), "Root")
place("Flask", pt(0.114, 0.208, 1.066), pt(0.127, 0.251, 0.917), "Root")
place("Cloth", pt(0.207, 0.174, 1.037), pt(0.249, 0.217, 0.673), "Root")
place("Toolbag", pt(-0.191, 0.138, 1.097), pt(-0.241, 0.203, 0.886), "Root")
place("Collar", pt(0.012, 0.144, 1.533), pt(0.029, 0.217, 1.313), "Spine")
for j in range(8):
    a = tau * j / 8
    p = pt(0.209 * sin(a), -0.194 * cos(a), 1.097)
    place(f"Rear drape.{j}", p, p - Z * 0.721, "Root")

bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before reposing the jaw around the upper spine.
view = Q(Z, 0.427) @ Q(Y, -0.014) @ Q(X, -0.092)
origin = pivot + pt(0.016, 0.08, 0.019)


# Evan Truss has deep-set eyes under heavy brows.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    white = bpy.data.materials["Warm sclera"]
    iris.diffuse_color = (0.046, 0.021, 0.011, 1)
    lash.diffuse_color = (0.007, 0.004, 0.003, 1)
    light.diffuse_color = (0.716, 0.621, 0.462, 1)
    for mat in (iris, lash, white):
        mat.roughness = 0.881
    white.diffuse_color = (0.388, 0.291, 0.222, 1)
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
        q.z *= 1.017
        q.y *= 0.936
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "evan_truss",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.788,
    False,
    0.614,
    0.00431,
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
            0.058 * sin(pi * (u - 0.5)) + 0.005,
            0.061 * cos(pi * (u - 0.5)),
            1.821 - 0.049 * abs(u - 0.5),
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
    ear = skull + pt(0.081 * s, 0.012 - 0.031 * s, -0.011)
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
    ring(ear + X * s * 0.012, Y * 0.015, Z * 0.024, 0.0031, skin)
    oval(ear + X * s * 0.013, 0.002 * X, 0.011 * Y, 0.019 * Z, shadow)
    ring(ear + X * s * 0.015, Y * 0.008, Z * 0.014, 0.0022, skin)
    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)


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
    dab([0, -0.009], 0.079, 0.106, [0.264, 0.112, 0.072], 0.94)
    dab([0.006, 0.041], 0.039, 0.033, [0.278, 0.131, 0.09], 0.73)
    for a, b, c, d, cheek, brow, corner in [
        (33, 133, 98, 61, 117, 105, 234),
        (362, 263, 327, 291, 346, 334, 454),
    ]:
        eye = (point(a) + point(b)) * 0.5
        dab(eye, 0.028, 0.014, [0.083, 0.041, 0.034], 0.81)
        dab(eye + [0.001, 0.007], 0.021, 0.007, [0.05, 0.024, 0.017], 0.69)
        dab(point(brow), 0.021, 0.008, [0.124, 0.057, 0.036], 0.77)
        dab(eye - [0, 0.007], 0.016, 0.0027, [0.313, 0.166, 0.12], 0.54)
        dab(eye - [0, 0.012], 0.016, 0.0028, [0.137, 0.058, 0.043], 0.67)
        dab(point(cheek) - [0, 0.011], 0.028, 0.016, [0.317, 0.088, 0.062], 0.41)
        dab(point(cheek) + [0.001, 0.002], 0.016, 0.006, [0.346, 0.19, 0.097], 0.48)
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
    noise = np.random.default_rng(1673)
    for j in range(71):
        p = noise.normal(0, 0.028), noise.normal(-0.02, 0.006)
        dab(p, 0.00079, 0.00064, [0.071, 0.027, 0.017], noise.uniform(0.12, 0.44))
    for sign in (-1, 1):
        ridge = 0.013 + sign * x * 0.34
        weight = np.exp(
            -(((z - ridge) / 0.00331) ** 2) - ((x - sign * 0.024) / 0.024) ** 2
        )[:, :, None]
        color *= 1 - 0.51 * weight
    grain = noise.normal(0, 0.005, (n, n, 1))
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


# Windblown brown locks with plaster dust caught in the lower beard.
cap = pt(-0.013, -0.027, 1.734)
oval(cap, X * 0.096, Y * 0.102, Z * 0.102, wisps[2], 26)
for j in range(74):
    a = tau * j / 74
    phase = tau * rng.random()

    def curl(t):
        b = t * (1.917 + 0.717 * cos(a) + 0.137 * sin(4 * a))
        r = 0.107 + 0.011 * sin(21 * t + phase)
        return (
            cap
            + pt(r * sin(a) * sin(b), -r * cos(a) * sin(b), r * cos(b))
            + pt(
                0.012 * sin(16 * t + j),
                0.014 * cos(14 * t + phase),
                0.009 * cos(19 * t + j),
            )
        )

    tube(curl, lambda t: 0.0111 - 0.0097 * t * t, rng.choice(wisps + reed[:3]), 31)
    tube(
        lambda t: curl(t) + Z * 0.009,
        lambda t: 0.0023 - 0.00197 * t,
        rng.choice(wisps + silver[:3]),
        32,
    )
for j in range(37):
    a = tau * j / 37

    def loose(t):
        b = t * (1.831 + 0.69 * cos(a))
        r = 0.112 + 0.019 * sin(19 * t + j)
        return (
            cap
            + pt(r * sin(a) * sin(b) - 0.016 * t * t, -r * cos(a) * sin(b), r * cos(b))
            + pt(
                0.011 * cos(24 * t + j),
                0.013 * cos(14 * t + j),
                0.014 * sin(17 * t + j),
            )
        )

    tube(loose, lambda t: 0.0024 - 0.00196 * t, rng.choice(wisps + silver), 29)
for lip in ([61, 40, 37, 0], [291, 270, 267, 0]):
    for j in range(16):

        def whisker(t):
            return wave([face[k] for k in lip], t) + view @ pt(
                0.001 * sin(j),
                0.004 + 0.006 * sin(pi * t),
                0.001 + 0.008 * (j / 16) + 0.003 * sin(t * 7 + j),
            )

        tube(
            whisker,
            lambda t: 0.00047 + 0.0018 * sin(pi * t),
            rng.choice(wisps + reed[:2]),
            19,
        )
for j in range(141):
    u = j / 140
    a = wave([face[i] for i in (234, 205, 61, 84, 17, 314, 291, 425, 454)], u)
    b = wave([face[i] for i in (132, 172, 176, 148, 152, 377, 400, 397, 361)], u)
    d = 0.0012 + rng.uniform(0, 0.0037)
    phase = rng.uniform(-pi, pi)
    length = rng.uniform(0.004, 0.014)
    curl = rng.uniform(0.0006, 0.0041)

    def beard(t):
        return a.lerp(b, t) + view @ pt(
            0.001 * (u - 0.5) + 0.003 * sin(14 * t + phase),
            d + 0.006 * sin(pi * t) + curl * sin(16 * t + phase),
            -length * t - 0.008 * t * t + 0.002 * cos(16 * t + phase),
        )

    tube(
        beard,
        lambda t: 0.0037 + 0.0024 * sin(t * pi) - 0.0034 * t,
        rng.choice(wisps + reed[:2]),
        16,
    )
    tube(
        lambda t: beard(t)
        + view
        @ pt(0.001 * sin(17 * t + j), 0.004 + 0.001 * cos(14 * t + j), -0.003 * t),
        lambda t: 0.00136 - 0.00111 * t,
        rng.choice(silver[:2] + wisps),
        16,
    )
for s in (-1, 1):
    p = face[33 if s < 0 else 263]
    for j in range(4):
        tube(
            lambda t: p
            + view
            @ pt(s * (0.003 + 0.017 * t), 0.002 - 0.014 * t, (-0.014 + 0.007 * j) * t),
            lambda t: 0.00073 - 0.00063 * t,
            shadow,
            11,
        )
for pts in (
    [117, 118, 119, 120],
    [346, 347, 348, 349],
    [98, 165, 92, 186, 61],
    [327, 391, 322, 410, 291],
):
    tube(
        lambda t: wave([face[k] for k in pts], t) + view @ toward * 0.001,
        lambda t: 0.00012 + 0.00028 * sin(pi * t),
        shadow,
        13,
    )
for s in (-1, 1):
    points = [
        face[k]
        for k in (
            [127, 234, 93, 132, 58, 172] if s < 0 else [356, 454, 323, 361, 288, 397]
        )
    ]
    for j in range(19):
        u = j / 18

        def cheek(t):
            return wave(points, 0.227 + 0.686 * t) + view @ pt(
                s * (0.003 + 0.004 * sin(t * pi) + 0.004 * cos(16 * t + j)),
                0.003 + 0.027 * u + 0.003 * sin(12 * t + j),
                -0.006 * t + 0.004 * cos(13 * t + j),
            )

        tube(
            cheek,
            lambda t: 0.00261 + 0.00096 * sin(t * pi) - 0.00241 * t,
            rng.choice(wisps + reed[:2]),
            18,
        )
for k in range(31):
    u = k / 30

    def locks(t):
        return pt(
            -0.073 + 0.153 * u + 0.021 * sin(12 * t + u * 4),
            0.063 + 0.039 * t + 0.007 * cos(18 * t + k),
            1.818
            - 0.068 * t
            - 0.04 * t * sin(k * 0.42)
            + 0.009 * cos(13 * t * k * 0.03),
        )

    tube(locks, lambda t: 0.0043 - 0.0039 * t, rng.choice(wisps), 24)
for k in range(38):
    a = (k / 37 - 0.5) * 3.61

    def nape(t):
        return cap + pt(
            0.099 * sin(a) + 0.008 * sin(t * 13 + k),
            -(0.106 + 0.023 * sin(pi * t)) * cos(a) + 0.016 * cos(t * 16 + k),
            0.007 - 0.141 * t + 0.017 * sin(t * 13 + k),
        )

    tube(nape, lambda t: 0.0081 - 0.0074 * t, rng.choice(reed[:2] + wisps), 24)
    tube(
        lambda t: nape(t) + Z * 0.005,
        lambda t: 0.0023 - 0.0019 * t,
        rng.choice(wisps + silver[:2]),
        22,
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
    lambda t, v: (314 + 5 * sin(tau * v), 117 - 22 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.178, 0.149, 1.193),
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
    lambda u, v: (362 + 13 * cos(tau * u), 193 - 69 * v),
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


for i in (-1, 1):

    def lapel(u, v):
        a = 0.25 + i * (0.062 - 0.057 * v + 0.047 * u)
        return bodice(a, 0.966 - 0.487 * v) + pt(
            0.031 * u * i, 0.034, 0.041 * (1 - v) * (1 - u) - 0.042 * u * (1 - v)
        )

    patch("Torn collar", lapel, 16, 23, front, lambda u, v: (287 + 8 * u, 143 + 28 * v))
    tube(lambda t: lapel(0.998, t), 0.0036, cloak, 22)
    tufts(lambda t: lapel(t, 0.622), 9, 0.0012, [olive, reed[4]])
    for j in range(4):
        bead(lapel(0.091, 0.133 + 0.236 * j), 0.0031, iron)

    def shoulder(u, v):
        a = (0.25 if i > 0 else 0.75) - i * (0.126 - 0.219 * v + 0.042 * (u - 0.5))
        return bodice(a, 0.962 - 0.918 * v) + pt(
            0.014 * (1 - v), i * (0.013 + 0.023 * v), 0.007 * (1 - v)
        )

    patch(
        "Shoulder strap",
        shoulder,
        11,
        36,
        rear,
        lambda u, v: (304 + 9 * u, 156 + 21 * v),
    )
    for u in (0.011, 0.971):
        tube(lambda t: shoulder(u, t), 0.0042, hide, 35)
    for j in range(9):
        bead(shoulder(0.47, 0.109 + j * 0.098), 0.0031, iron)
    ring(shoulder(0.51, 0.588), X * 0.032, Z * 0.019, 0.0037, iron)


def harness(u, v):
    return shoulder(1 - u, 0).lerp(
        bodice(0.75 + 0.126 + 0.042 * (u - 0.5), 0.962) + pt(0.014, -0.013, 0.007), v
    ) + pt(0.013 * sin(pi * v), 0, 0.009 * sin(pi * v))


patch(
    "Shoulder bridge", harness, 12, 15, rear, lambda u, v: (307 + 7 * u, 173 + 13 * v)
)


def neck(u, v):
    a = tau * u
    r = 0.081 + 0.048 * v + 0.004 * sin(12 * a + 3 * v)
    return pt(
        r * cos(a),
        r * sin(a) + 0.008,
        1.579 - 0.056 * v - 0.061 * sin(a) + 0.011 * cos(3 * a),
    )


patch(
    "Linen collar",
    neck,
    41,
    13,
    front,
    lambda u, v: (292 + 4 * sin(tau * u), 122 + 13 * v),
)
tube(lambda t: neck(t, 0.077), 0.0034, reed[3], 39)
brush.bone = "Collar"
for j in (-1, 1):
    tube(
        lambda t: pt(
            0.053 * j * (1 - t),
            0.116 + 0.078 * t,
            1.551 - 0.093 * t + 0.006 * cos(7 * t),
        ),
        0.0071,
        reed[2],
    )
for j in range(3):
    ring(
        pt(0.006, 0.192 + 0.014 * j, 1.449 - 0.013 * j),
        X * 0.013,
        Z * 0.011,
        0.006,
        reed[3],
    )
brush.bone = "Root"
oval(hip, 0.227 * X, 0.194 * Y, 0.166 * Z, cloak, 19)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(2):

        def tunic(u, v):
            a = tau * (j + 1.268 * (u - 0.5) + 0.081 * k - 0.063 * v) / 8
            r = (
                0.189
                + 0.027 * k
                + 0.167 * v
                + 0.019 * cos(16 * a + 3 * v)
                + 0.014 * sin(21 * a - v * 2)
            )
            h = (
                0.739
                + 0.042 * sin(3 * a + k)
                + 0.016 * cos(14 * a)
                + 0.009 * sin(31 * a)
                - 0.043 * k
            )
            return pt(r * sin(a), -0.963 * r * cos(a), 1.103 - h * v)

        patch(
            "Worn twill",
            tunic,
            33,
            37,
            rear,
            lambda u, v: (291 + 7 * j + 38 * u, 342 + 117 * v),
        )
        tube(lambda t: tunic(t, 0.972), 0.0029, cloak, 36)
        tufts(lambda t: tunic(t, 1), 23, 0.0016, [reed[2], olive, hemp, cloak])
        if k == 1:
            repair(lambda t: tunic(0.251 + 0.117 * t, 0.637 + 0.134 * t), 6, X, straw)
            for m in range(17):
                p = tunic(rng.uniform(0.06, 0.94), rng.uniform(0.673, 0.973))
                bead(p, rng.uniform(0.002, 0.0047), rng.choice([straw, reed[3]]))
brush.bone = "Root"
for j in range(3):

    def belt(u, v):
        a = tau * u
        return pt(
            0.218 * sin(a),
            0.206 * cos(a),
            1.041 + 0.033 * j + 0.045 * v + 0.029 * sin(a * 2 + 1.38 * j),
        )

    patch(
        "Leather waist",
        belt,
        61,
        11,
        front,
        lambda u, v: (319 + 19 * cos(tau * u), 219 + 16 * v),
    )
    tube(lambda t: belt(t, 0.998), 0.0037, hide, 52)
    if j > 0:
        ring(belt(0.963, 0.53), 0.034 * X, 0.022 * Z, 0.0046, iron)
        tube(lambda t: belt(0.963, 0.52) + X * 0.041 * t, 0.0038, pewter)
brush.bone = "Toolbag"
p = pt(-0.207, 0.189, 0.947)


def satchel(u, v):
    a = u * tau
    return p + pt(
        0.114 * cos(a), 0.068 * sin(a), 0.071 - 0.147 * v + 0.007 * cos(4 * a)
    )


patch(
    "Chalk pouch",
    satchel,
    41,
    23,
    rear,
    lambda u, v: (342 + 23 * sin(tau * u), 269 + 31 * v),
)
oval(p - Z * 0.074, X * 0.108, Y * 0.07, Z * 0.023, hide)


def flap(u, v):
    return p + pt(
        0.217 * (u - 0.5),
        0.081 * sin(1.793 * v),
        0.079 - 0.123 * v + 0.011 * cos(7 * u),
    )


patch("Lid", flap, 29, 18, rear, lambda u, v: (332 + 33 * u, 268 + 22 * v))
tube(lambda t: flap(t, 0.938), 0.0053, hide, 29)
tube(lambda t: flap(0.481, t), 0.013, oak, 23)
ring(flap(0.481, 0.791) + toward * 0.014, 0.017 * X, 0.014 * Z, 0.0034, iron)
for i in (-1, 1):
    tube(lambda t: p + pt(i * 0.064, -0.031 * t, 0.029 + 0.093 * t), 0.013, hide)
brush.bone = "Cloth"
for i in (-1, 1):

    def cloth(u, v):
        return pt(
            0.171 + 0.061 * v + 0.103 * (u - 0.5) + i * 0.029 * v,
            0.169 + 0.129 * v + 0.013 * cos(16 * u + 5 * v),
            1.088 - v * (0.427 + 0.037 * i + 0.014 * cos(12 * u)),
        )

    patch(
        "Dusting rag", cloth, 24, 33, front, lambda u, v: (357 + 16 * u, 326 + 45 * v)
    )
    tufts(lambda t: cloth(t, 1), 27, 0.0014, [hemp, straw, reed[3]])
brush.bone = "Flask"
for j in range(6):
    ring(
        pt(0.113 + 0.004 * j, 0.207 + 0.011 * j, 1.067 - 0.017 * j),
        0.009 * X if j % 2 else 0.009 * Y,
        0.013 * Z,
        0.0024,
        iron,
        14,
    )
p = pt(0.133, 0.261, 0.913)
oval(p, X * 0.051, Y * 0.036, Z * 0.058, pewter, 22)
ring(p, 0.051 * X, 0.058 * Z, 0.005, iron)
tube(lambda t: p + Z * (0.05 + 0.029 * t), 0.017, iron)
ring(p + 0.077 * Z, X * 0.019, Y * 0.019, 0.0037, pewter)
brush.bone = "Light"
for j in range(5):
    ring(
        pt(0.229 + 0.009 * j, 0.137 + 0.011 * j, 1.093 - 0.019 * j),
        0.014 * X if j % 2 else 0.013 * Y,
        0.016 * Z,
        0.0031,
        brass,
        18,
    )
p = pt(0.282, 0.204, 0.881)
ring(p + Z * 0.116, X * 0.026, Z * 0.033, 0.0046, iron)


def casing(u, v):
    a = tau * u
    r, h = at(
        v,
        [
            (0.012, -0.099),
            (0.072, -0.093),
            (0.074, -0.081),
            (0.056, -0.074),
            (0.056, 0.078),
            (0.076, 0.081),
            (0.061, 0.093),
            (0.024, 0.127),
            (0.014, 0.133),
        ],
    )
    return p + pt(r * cos(a), r * sin(a), h)


brush.grid("Hooded lamp", casing, 41, 32, iron)
for z in (-0.09, -0.068, 0.049, 0.084, 0.104):
    r = 0.071 if abs(z) > 0.076 and z < 0.09 else 0.062
    ring(p + Z * z, r * X, r * Y, 0.0053, brass, 37)
for j in range(8):
    a = tau * j / 8

    def pane(u, v):
        q = a + tau * u / 8
        return p + pt(0.059 * cos(q), 0.059 * sin(q), -0.074 + 0.151 * v)

    brush.grid("Amber window", pane, 6, 11, malt)
    tube(lambda t: pane(0.011, t), 0.0043, iron, 15)
    tube(
        lambda t: pane(0.542, t)
        + pt(0.0011 * cos(a + 0.39), 0.0011 * sin(a + 0.39), 0),
        lambda t: 0.0021 + 0.007 * sin(pi * t),
        wick,
        17,
    )
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.067 * X, 0.067 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.081 + 0.016 * v + 0.006 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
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
    # as the inspector bends.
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
        arc(h, k, lambda u, v: 0.051 + 0.008 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (252 + 7 * cos(v * tau), 558 - 32 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.058 + 0.003 * t
            return h.lerp(k, 0.047 + 0.78 * t) + pt(r * cos(b), r * sin(b), 0)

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
        lambda u, v: (237 + 11 * sin(tau * u), 613 - 37 * v),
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
        "Loose twill",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (246 + 9 * cos(tau * v), 172 + 48 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (257 + 8 * cos(tau * v), 162 + 24 * t),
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
            lambda u, v: (245 + 8 * sin(tau * v), 181 + 18 * u),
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
        lambda u, v: (233 + 7 * cos(tau * v), 228 + 13 * u),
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
    oval(w, 0.034 * X, 0.033 * Y, 0.032 * Z, skin, 16)
    end = h + (pt(-0.029, -0.011, 0.007) if side < 0 else pt(-0.017, -0.008, -0.019))
    tube(lambda t: w.lerp(end, t), lambda t: 0.031 + 0.005 * sin(pi * t), skin, 17)
    oval(w.lerp(end, 0.641), 0.035 * X, 0.034 * Y, 0.036 * Z, skin, 17)
    if side < 0:
        oval(end, 0.028 * X, 0.032 * Y, 0.049 * Z, skin, 19)
        for i, d in enumerate(digits):
            brush.bone = d + "." + s
            z = 0.031 - 0.021 * i
            path = [
                pt(-0.036, -0.009, z),
                pt(-0.033, 0.014, z + 0.004),
                pt(-0.016, 0.029, z + 0.003),
                pt(0.008, 0.034, z),
                pt(0.026, 0.017, z - 0.003),
                pt(0.024, -0.001, z - 0.007),
            ]

            def finger(t):
                return h + wave(path, t) + pt(0.001 * i, 0.002 * i * t, -0.002 * i * t)

            tube(
                finger,
                lambda t: 0.0114 - 0.0033 * t + 0.00074 * cos(8 * pi * t),
                skin,
                27,
            )
            bead(finger(1), 0.0082, skin)
            oval(finger(0.847) + X * 0.007, 0.002 * X, 0.006 * Y, 0.006 * Z, rose)
        brush.bone = "Thumb." + s
        path = [
            pt(-0.033, -0.018, 0.014),
            pt(-0.018, -0.029, 0.034),
            pt(0.004, -0.027, 0.043),
            pt(0.021, -0.016, 0.036),
        ]
        tube(lambda t: h + wave(path, t), lambda t: 0.0151 - 0.0054 * t, skin, 19)
        bead(h + path[-1], 0.0104, skin)
    else:
        # The spread fingers meet the surface in order, then curl
        # against the palm as the shoulder closes into the tap.
        down = pt(0.39, 0.17, -0.871).normalized()
        ahead = pt(0.71, 0.286, 0.683).normalized()
        outer = down.cross(ahead).normalized()
        oval(h, ahead * 0.056, down * 0.047, outer * 0.024, skin, 23)
        for i, d in enumerate(digits):
            brush.bone = d + "." + s
            k = i - 1.5
            start = h + down * (k * 0.0196) + ahead * 0.032

            def finger(t):
                length = [0.082, 0.091, 0.084, 0.066][i]
                return (
                    start
                    + ahead * length * t
                    + down * (0.006 * k * t - 0.009 * sin(pi * t))
                    + outer * (0.01 * sin(pi * t) - 0.012 * t)
                )

            tube(
                finger,
                lambda t: 0.0101 - 0.0034 * t + 0.00069 * cos(6 * pi * t),
                skin,
                23,
            )
            bead(finger(1), 0.007, skin)
            oval(
                finger(0.927) + outer * 0.006,
                ahead * 0.007,
                down * 0.005,
                outer * 0.0019,
                rose,
            )
            for t in (0.31, 0.62):
                tube(
                    lambda q: finger(t) + outer * 0.008 + down * 0.011 * (q - 0.5),
                    0.00071,
                    shadow,
                    6,
                )
        brush.bone = "Thumb." + s
        path = [
            end,
            h + pt(-0.019, 0.022, 0.016),
            h + pt(-0.016, 0.056, 0.018),
            h + pt(0.009, 0.077, 0.023),
        ]
        tube(lambda t: wave(path, t), lambda t: 0.017 - 0.008 * t, skin, 21)
        bead(path[-1], 0.0091, skin)
brush.bone = "Implement"


def ashwood(u, v):
    a = tau * u
    r = 0.017 + 0.002 * cos(7 * v) + 0.001 * sin(9 * a)
    return hand + pt(r * cos(a), r * sin(a), 0.211 - 0.556 * v)


patch(
    "Ash handle",
    ashwood,
    31,
    37,
    front,
    lambda u, v: (210 + 4 * cos(tau * u), 384 + 11 * v),
)
for v in (0.009, 0.193, 0.566, 0.811, 0.894, 0.942):
    tube(lambda t: ashwood(t, v), 0.0037, iron if v > 0.731 else hide, 32)
oval(hand + Z * 0.211, 0.018 * X, 0.018 * Y, 0.006 * Z, oak)


# Dented sounding block with shallow rings around the worn faces.
def roundedge(x):
    return (-1 if x < 0 else 1) * abs(x) ** 0.301


def block(u, v):
    q = tau * u
    w = 0.052 + 0.002 * sin(9 * q + 5 * v) - 0.008 * (2 * v - 1) ** 8
    return head + pt(0.227 * (v - 0.5), w * roundedge(cos(q)), w * roundedge(sin(q)))


patch(
    "Sounding mallet",
    block,
    43,
    23,
    front,
    lambda u, v: (187 + 23 * v, 409 + 9 * cos(tau * u)),
)
for v in (0, 1):
    brush.grid(
        "End grain",
        lambda t, u: block(t, v).lerp(head + pt(0.233 * (v - 0.5), 0, 0), u),
        43,
        11,
        iron,
    )
    tube(lambda t: block(t, v), 0.0048, pewter, 42)
    tube(lambda t: block(t, 0.062 + 0.876 * v), 0.0036, iron, 42)
for j in range(17):
    bead(
        block(rng.random(), rng.uniform(0.08, 0.92)),
        rng.uniform(0.0016, 0.0043),
        rng.choice([iron, oak, straw]),
    )
finish(body, rig, None)
# Gather the heavy skirt as the knees bend. Sample only its hem vertices
# so the lowest thread stays above the floor during the recovery.
hem = {f"Rear drape.{j}": [] for j in range(8)}
for v in body.data.vertices:
    if v.co.z > 0.492 or not v.groups:
        continue
    group = body.vertex_groups[v.groups[0].group].name
    if group in hem:
        hem[group].append(v.co.copy() - rig.data.bones[group].head_local)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    heel = stride**2
    breath = float(name == "Idle") * sin(p * 2)
    # Find the soft spot with a fan of four fingertips, then sound
    # both sides, listening to the return after each small knock.
    feel = beat("Idle", 0.017, 0.169, 0.243, 0.413)
    test = beat("Idle", 0.149, 0.32, 0.731, 0.873)
    tap = beat("Idle", 0.262, 0.353, 0.373, 0.451) + beat(
        "Idle", 0.487, 0.584, 0.61, 0.716
    )
    listen = beat("Idle", 0.369, 0.492, 0.698, 0.92)
    # Brace the empty palm against the beam. Trace a broad upward
    # line, strike down across centre, let the mallet swing past.
    set_hand = beat("Attack", 0.009, 0.13, 0.186, 0.279)
    load = beat("Attack", 0.056, 0.211, 0.269, 0.407)
    high = beat("Attack", 0.117, 0.284, 0.326, 0.486)
    plant = beat("Attack", 0.164, 0.462, 0.672, 0.919)
    step = beat("Attack", 0.164, 0.271, 0.343, 0.461) + beat(
        "Attack", 0.672, 0.742, 0.807, 0.919
    )
    cut = beat("Attack", 0.287, 0.48, 0.551, 0.739)
    sound = beat("Attack", 0.388, 29 / 56, 29 / 56, 0.669)
    through = beat("Attack", 0.527, 0.661, 0.706, 0.834)
    pendulum = beat("Attack", 0.686, 0.814, 0.838, 0.982)
    recoil = beat("Hit", 0, 0.172, 0.251, 0.537)
    stagger = beat("Hit", 0.117, 0.378, 0.426, 0.743)
    guard = beat("Hit", 0.36, 0.637, 0.769, 0.991)
    # Mark the inspection date, running his hand up the grain.
    chalk = beat("Victory", 0.023, 0.161, 0.257, 0.407)
    reach = beat("Victory", 0.194, 0.477, 0.787, 0.947)
    write = reach * sin(p * 4)
    last = beat("Victory", 0.644, 0.887)
    # Lower the head of the mallet to his knee and the open hand to
    # the next sound joist as the lantern settles.
    fold = beat("Yield", 0.023, 0.353)
    sink = beat("Yield", 0.194, 0.774)
    bend = beat("Yield", 0.517, 0.936)
    shift = pt(
        0.041 * stride
        + 0.083 * feel
        - 0.044 * test
        - 0.043 * tap
        + 0.071 * listen
        + 0.113 * set_hand
        - 0.144 * load
        - 0.041 * high
        - 0.037 * plant
        + 0.061 * cut
        + 0.112 * through
        - 0.094 * pendulum
        - 0.097 * recoil
        + 0.116 * stagger
        - 0.091 * guard
        - 0.062 * chalk
        + 0.086 * reach
        + 0.027 * write
        - 0.083 * last
        + 0.081 * fold
        - 0.131 * sink
        + 0.042 * bend,
        0.018 * heel
        + 0.046 * feel
        + 0.019 * test
        + 0.031 * tap
        - 0.033 * listen
        + 0.051 * set_hand
        - 0.078 * load
        - 0.033 * high
        + 0.121 * plant
        + 0.117 * cut
        + 0.037 * sound
        - 0.037 * through
        - 0.033 * pendulum
        - 0.097 * recoil
        + 0.036 * stagger
        - 0.034 * guard
        + 0.063 * chalk
        + 0.051 * reach
        + 0.017 * write
        - 0.043 * last
        + 0.042 * fold
        - 0.07 * sink
        + 0.097 * bend,
        0.008 * breath
        - 0.038 * heel
        - 0.026 * feel
        - 0.033 * test
        - 0.012 * tap
        - 0.013 * listen
        - 0.056 * set_hand
        - 0.087 * load
        + 0.022 * high
        - 0.064 * plant
        - 0.024 * cut
        - 0.023 * sound
        - 0.051 * through
        - 0.033 * pendulum
        - 0.039 * recoil
        - 0.067 * stagger
        - 0.024 * guard
        - 0.069 * chalk
        - 0.011 * reach
        + 0.017 * write
        - 0.017 * last
        - 0.063 * fold
        - 0.146 * sink
        - 0.041 * bend,
    )
    key("Root", Q(), shift)
    yaw = (
        0.166 * stride
        + 0.223 * feel
        - 0.267 * test
        + 0.194 * tap
        + 0.187 * listen
        + 0.314 * set_hand
        - 0.471 * load
        - 0.187 * high
        + 0.319 * cut
        + 0.069 * sound
        + 0.517 * through
        - 0.246 * pendulum
        - 0.441 * recoil
        + 0.307 * stagger
        - 0.211 * guard
        + 0.327 * chalk
        - 0.316 * reach
        + 0.079 * write
        + 0.241 * last
        - 0.117 * fold
        + 0.311 * sink
        - 0.193 * bend
    )
    pitch = (
        0.017 * breath
        + 0.053 * heel
        + 0.087 * feel
        - 0.093 * test
        + 0.136 * tap
        - 0.087 * listen
        + 0.169 * set_hand
        + 0.154 * load
        - 0.279 * high
        + 0.243 * cut
        + 0.131 * sound
        + 0.251 * through
        - 0.073 * pendulum
        - 0.261 * recoil
        + 0.253 * stagger
        + 0.111 * guard
        + 0.193 * chalk
        - 0.083 * reach
        + 0.049 * write
        - 0.126 * last
        + 0.107 * fold
        + 0.157 * sink
        + 0.338 * bend
    )
    lean = (
        0.051 * stride
        + 0.149 * feel
        - 0.157 * test
        - 0.054 * tap
        + 0.167 * listen
        + 0.191 * set_hand
        - 0.211 * load
        - 0.104 * high
        + 0.107 * cut
        - 0.061 * sound
        + 0.146 * through
        - 0.126 * pendulum
        - 0.261 * recoil
        + 0.181 * stagger
        - 0.086 * guard
        - 0.113 * chalk
        + 0.174 * reach
        - 0.071 * write
        - 0.117 * last
        + 0.131 * fold
        - 0.173 * sink
        + 0.101 * bend
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.613 * yaw
            - 0.413 * walk
            + 0.227 * feel
            - 0.437 * test
            - 0.147 * tap
            + 0.271 * listen
            + 0.123 * set_hand
            - 0.621 * load
            - 0.347 * high
            - 0.423 * cut
            - 0.159 * through
            - 0.217 * pendulum
            - 0.461 * recoil
            + 0.136 * stagger
            - 0.511 * guard
            - 0.537 * chalk
            + 0.131 * reach
            + 0.041 * write
            - 0.471 * last
            - 0.186 * fold
            - 0.183 * sink
            + 0.171 * bend,
        )
        @ Q(
            X,
            -0.426 * pitch
            + 0.113 * walk
            - 0.146 * feel
            - 0.218 * test
            + 0.136 * tap
            + 0.163 * listen
            + 0.237 * set_hand
            + 0.193 * load
            - 0.177 * high
            + 0.21 * cut
            + 0.327 * through
            + 0.281 * pendulum
            - 0.316 * recoil
            + 0.41 * stagger
            + 0.087 * guard
            + 0.469 * chalk
            - 0.263 * reach
            + 0.067 * write
            + 0.131 * last
            + 0.193 * fold
            + 0.261 * sink
            + 0.31 * bend,
        )
        @ Q(
            Y,
            -0.671 * lean
            + 0.16 * feel
            - 0.131 * test
            + 0.211 * listen
            + 0.19 * set_hand
            - 0.161 * load
            + 0.174 * high
            + 0.119 * through
            - 0.19 * recoil
            - 0.146 * chalk
            + 0.111 * reach
            - 0.217 * last
            + 0.141 * bend,
        ),
    )
    drift = (
        0.041 * breath
        + 0.194 * stride
        + 0.163 * feel
        - 0.134 * test
        + 0.17 * tap
        - 0.114 * listen
        + 0.131 * set_hand
        - 0.187 * load
        + 0.146 * high
        - 0.297 * cut
        + 0.141 * sound
        + 0.22 * through
        - 0.273 * pendulum
        + 0.239 * recoil
        - 0.171 * stagger
        + 0.153 * guard
        - 0.173 * chalk
        + 0.146 * reach
        + 0.071 * write
        - 0.143 * last
        + 0.116 * fold
        - 0.171 * sink
        + 0.113 * bend
    )
    for j in range(8):
        a = tau * j / 8
        q = Q(
            X,
            0.167 * stride * sin(a)
            + 0.316 * drift
            - 0.131 * plant
            - 0.146 * through
            - 0.141 * sink,
        ) @ Q(
            Y,
            -0.058 * stride
            - sin(a)
            * (
                0.083 * heel
                + 0.123 * load
                + 0.127 * plant
                + 0.163 * stagger
                + 0.161 * sink
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.014 - height))
    key("Collar", Q(X, -0.113 * pitch + 0.327 * drift) @ Q(Y, -0.111 * yaw))
    key(
        "Light",
        Q(
            X,
            -0.431
            + 0.781 * drift
            - 0.174 * heel
            - 0.281 * plant
            - 0.237 * through
            - 0.136 * sink,
        )
        @ Q(Y, -0.363 - 0.297 * stride - 0.131 * load + 0.073 * high - 0.144 * stagger)
        @ Q(Z, 0.214 * yaw),
    )
    key(
        "Flask",
        Q(X, -0.137 + 0.624 * drift - 0.184 * plant - 0.26 * sink)
        @ Q(Y, 0.183 * stride + 0.176 * yaw),
    )
    key(
        "Cloth",
        Q(X, -0.114 + 0.491 * drift - 0.121 * plant - 0.181 * through - 0.144 * sink)
        @ Q(Y, -0.147 + 0.271 * yaw),
    )
    key(
        "Toolbag",
        Q(X, 0.483 * drift - 0.211 * plant - 0.106 * heel - 0.143 * sink)
        @ Q(Y, 0.16 - 0.113 * stride + 0.147 * load + 0.083 * through),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.417 * plant, 0.069 * step) if s == "-1" else V())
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
        if s == "-1":
            goal = h + pt(
                -0.056
                - 0.047 * stride
                + 0.124 * feel
                + 0.153 * test
                + 0.051 * tap
                - 0.047 * listen
                + 0.116 * set_hand
                - 0.107 * load
                + 0.03 * high
                + 0.214 * cut
                + 0.181 * sound
                + 0.514 * through
                - 0.079 * pendulum
                - 0.121 * recoil
                + 0.221 * stagger
                + 0.127 * guard
                + 0.073 * chalk
                - 0.043 * reach
                + 0.142 * last
                + 0.163 * fold
                - 0.113 * sink
                + 0.071 * bend,
                0.13
                - 0.163 * stride
                + 0.061 * feel
                + 0.113 * test
                + 0.18 * tap
                + 0.036 * listen
                - 0.041 * set_hand
                - 0.274 * load
                + 0.146 * high
                + 0.247 * cut
                + 0.084 * sound
                + 0.09 * through
                + 0.126 * pendulum
                + 0.114 * recoil
                + 0.089 * stagger
                + 0.173 * guard
                - 0.051 * chalk
                + 0.093 * reach
                + 0.137 * last
                + 0.069 * fold
                - 0.051 * sink
                + 0.114 * bend,
                0.044
                + 0.074 * heel
                - 0.026 * feel
                + 0.437 * test
                + 0.079 * tap
                + 0.181 * listen
                + 0.037 * set_hand
                + 0.279 * load
                + 0.632 * high
                + 0.364 * cut
                + 0.031 * sound
                + 0.047 * through
                + 0.027 * pendulum
                + 0.281 * recoil
                + 0.133 * stagger
                + 0.286 * guard
                + 0.073 * chalk
                + 0.046 * reach
                + 0.357 * last
                + 0.186 * fold
                + 0.041 * sink
                + 0.046 * bend,
            )
            rot = (
                Q(
                    Z,
                    -0.231
                    + 0.111 * stride
                    + 0.116 * feel
                    + 0.436 * test
                    + 0.314 * tap
                    - 0.146 * listen
                    - 0.193 * load
                    + 0.117 * high
                    + 0.181 * cut
                    + 0.061 * sound
                    + 0.431 * through
                    - 0.134 * pendulum
                    + 0.217 * recoil
                    + 0.341 * stagger
                    + 0.147 * guard
                    - 0.181 * chalk
                    + 0.194 * reach
                    + 0.483 * last
                    + 0.147 * fold
                    - 0.213 * sink,
                )
                @ Q(
                    X,
                    -0.207
                    - 0.271 * stride
                    - 0.127 * feel
                    - 1.691 * test
                    - 0.593 * tap
                    - 0.336 * listen
                    + 0.031 * set_hand
                    - 1.144 * load
                    - 1.643 * high
                    - 1.017 * cut
                    - 0.119 * sound
                    - 0.337 * through
                    - 0.049 * pendulum
                    - 0.671 * recoil
                    - 0.126 * stagger
                    - 0.879 * guard
                    - 0.349 * chalk
                    - 0.167 * reach
                    - 1.083 * last
                    - 0.216 * fold
                    + 0.116 * sink
                    - 0.063 * bend,
                )
                @ Q(
                    Y,
                    0.311
                    + 0.114 * stride
                    + 0.179 * feel
                    - 0.263 * test
                    - 0.141 * tap
                    + 0.136 * listen
                    + 0.217 * set_hand
                    + 0.231 * load
                    - 0.041 * high
                    - 0.29 * cut
                    - 0.031 * sound
                    - 0.48 * through
                    + 0.133 * pendulum
                    + 0.104 * recoil
                    - 0.144 * stagger
                    - 0.226 * guard
                    + 0.141 * chalk
                    + 0.171 * reach
                    - 0.167 * last
                    - 0.143 * fold
                    + 0.113 * sink,
                )
            )
            wrist = spine.inverted() @ rot
            target = hip + spine.inverted() @ (goal - rot @ (h - w) - hip)
            guide = pt(-0.716, -0.351, -0.633)
        else:
            goal = h + pt(
                -0.317 * walk
                + 0.073 * stride
                - 0.091 * feel
                - 0.311 * test
                + 0.076 * tap
                + 0.191 * listen
                - 0.114 * set_hand
                - 0.323 * load
                - 0.097 * high
                - 0.119 * cut
                - 0.167 * sound
                - 0.213 * through
                - 0.033 * pendulum
                - 0.211 * recoil
                - 0.369 * stagger
                - 0.047 * guard
                - 0.71 * chalk
                - 0.281 * reach
                + 0.066 * write
                - 0.373 * last
                - 0.211 * fold
                - 0.223 * sink
                - 0.121 * bend,
                -0.113 * walk
                + 0.176 * stride
                + 0.155 * feel
                + 0.151 * test
                + 0.043 * tap
                - 0.107 * listen
                + 0.145 * set_hand
                + 0.162 * load
                + 0.087 * high
                - 0.176 * cut
                - 0.147 * sound
                + 0.137 * through
                + 0.107 * pendulum
                + 0.063 * recoil
                + 0.091 * stagger
                + 0.194 * guard
                + 0.057 * chalk
                + 0.194 * reach
                + 0.013 * write
                - 0.147 * last
                + 0.137 * fold
                - 0.017 * sink
                + 0.133 * bend,
                -0.451 * walk
                + 0.083 * stride
                + 0.111 * feel
                - 0.123 * test
                - 0.049 * tap
                - 0.184 * listen
                - 0.153 * set_hand
                - 0.199 * load
                + 0.144 * high
                - 0.316 * cut
                - 0.107 * sound
                - 0.096 * through
                + 0.046 * pendulum
                + 0.147 * recoil
                - 0.197 * stagger
                - 0.183 * guard
                - 0.336 * chalk
                + 0.163 * reach
                + 0.043 * write
                - 0.331 * last
                - 0.216 * fold
                - 0.171 * sink
                - 0.071 * bend,
            )
            wrist = (
                Q(
                    Z,
                    0.196 * stride
                    - 0.086 * feel
                    - 0.311 * test
                    + 0.131 * tap
                    + 0.271 * listen
                    - 0.316 * load
                    - 0.116 * high
                    + 0.931 * cut
                    + 0.141 * sound
                    - 0.173 * through
                    + 0.131 * pendulum
                    + 0.14 * recoil
                    - 0.713 * stagger
                    + 0.361 * guard
                    - 1.563 * chalk
                    - 0.631 * reach
                    + 0.121 * write
                    - 0.347 * last
                    - 0.337 * fold
                    - 0.164 * sink,
                )
                @ Q(
                    X,
                    0.313 * walk
                    + 0.167 * stride
                    - 0.23 * feel
                    + 0.176 * test
                    + 0.227 * listen
                    - 0.417 * load
                    + 0.236 * high
                    + 0.361 * cut
                    - 0.241 * through
                    + 0.111 * recoil
                    - 0.279 * stagger
                    + 0.214 * guard
                    + 0.771 * chalk
                    + 0.121 * reach
                    - 0.173 * last
                    + 0.481 * fold
                    + 0.331 * sink,
                )
                @ Q(
                    Y,
                    1.613 * walk
                    - 0.127 * stride
                    - 0.241 * feel
                    + 0.337 * test
                    + 0.093 * tap
                    + 0.511 * listen
                    + 0.17 * set_hand
                    + 0.493 * load
                    - 0.071 * high
                    + 1.316 * cut
                    + 0.371 * sound
                    + 0.776 * through
                    + 0.116 * pendulum
                    - 0.364 * recoil
                    + 0.784 * stagger
                    + 0.422 * guard
                    + 0.667 * chalk
                    - 0.234 * reach
                    + 0.141 * write
                    + 1.411 * last
                    + 0.417 * fold
                    + 0.696 * sink,
                )
            )
            target = goal - wrist @ (h - w)
            guide = pt(0.673, -0.521, -0.633)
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
            0.031 * breath
            + 0.067 * stride
            + 0.071 * feel
            + 0.119 * test
            - 0.076 * tap
            + 0.093 * high
            + 0.128 * cut
            - 0.071 * through
            + 0.077 * recoil
            - 0.036 * guard
            + 0.073 * chalk
            - 0.066 * reach
            + 0.081 * last
            + 0.116 * fold
        )
        for j, d in enumerate(digits):
            key(
                d + "." + s,
                (
                    Q(Z, 0.34 * curl)
                    if s == "-1"
                    else Q(
                        Y,
                        (j - 1.5) * (0.037 + 0.081 * feel + 0.097 * set_hand)
                        + 0.136 * curl,
                    )
                    @ Q(
                        Z,
                        0.113 * j * chalk + 0.173 * cut + 0.173 * walk + 0.063 * write,
                    )
                ),
            )
        key(
            "Thumb." + s,
            Q(Y, 0.371 * curl if s == "-1" else -0.651 * curl - 0.326 * chalk),
        )
    key("Implement")


bake(rig, (98, 34, 56, 18, 74, 54), pose)
