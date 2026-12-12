"""Tarin Foss, a brine sampler in the salt marsh. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 23863
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Brine sampler")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(7841)
front = paint("Salt", folder / "march-concepts/tarin_foss.webp")
rear = paint("Marsh", folder / "march-back-paintings/tarin_foss-rear.webp")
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
    material("Wisps " + str(i), (0.023 * k, 0.016 * k, 0.012 * k))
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

arms = {
    "-1": (
        pt(-0.178, 0.002, 1.452),
        pt(-0.306, 0.057, 1.175),
        pt(-0.363, 0.141, 0.945),
        pt(-0.381, 0.183, 0.866),
    ),
    "1": (
        pt(0.176, 0.016, 1.457),
        pt(0.419, 0.169, 1.449),
        pt(0.394, 0.254, 1.713),
        pt(0.398, 0.276, 1.784),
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


hand = arms["-1"][3]
sample = arms["1"][3] + pt(-0.063, 0.016, 0.002)
pin = hand - Z * 0.099
place("Implement", hand, pin, "Hand.-1")
place("Lantern", pin, pin - Z * 0.242, "Implement")
place("Sample", sample, sample - Z * 0.138, "Hand.1")
place("Vials", pt(0.048, 0.213, 1.118), pt(0.044, 0.237, 0.90), "Root")
place("Satchel", pt(-0.179, 0.119, 1.086), pt(-0.201, 0.144, 0.849), "Root")
place("Shawl", pt(-0.168, -0.059, 1.504), pt(-0.349, -0.224, 1.013), "Spine")
place("Tabard", pt(0.044, 0.201, 1.093), pt(0.074, 0.267, 0.388), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.191 * sin(a), -0.174 * cos(a), 1.082)
    place(f"Rear drape.{j}", p, p - Z * 0.611, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw towards the sample.
view = Q(Z, 0.318) @ Q(Y, 0.041) @ Q(X, -0.137)
origin = pivot + pt(0.018, 0.076, 0.019)


# Tarin looks up toward the amber vial through slightly hooded lids.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    white = bpy.data.materials["Warm sclera"]
    white.diffuse_color = (0.388, 0.291, 0.222, 1)
    for s, (i, j) in [(-1, (33, 133)), (1, (362, 263))]:
        a, b = [measured.vertices[k].co.copy() + view @ toward * 0.0021 for k in (i, j)]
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
            (0.0061, 0.00016, lash),
            (0.00526, 0.00029, iris),
            (0.00317, 0.00045, lash),
            (0.00084, 0.00067, light),
        ]:

            def disk(u, v):
                x = gaze + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                z = r * v * sin(tau * u) + (0.00233 if mat == light else 0.00077)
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
        # Preserve his long nose but compress the false chin depth.
        q.z *= 0.914
        q.y *= 0.964
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "tarin_foss",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.579,
    False,
    0.569,
    0.00421,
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
        1.632 + 0.048 * abs(2 * t - 1),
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
    target = V((318 + 17 * q, 660 - 68 - 8 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((323 + 9 * u, 616)), v)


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
        return painted(src.lerp(V((317 + 5 * v, 596 - 6 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.089 * s, 0.012 + -0.021 * s, -0.011)
    for j in range(15):
        p = ear + pt(0.001 * s, 0.058 - 0.061 * j / 14, 0.064)
        q = ear + pt(
            -0.005 * s, 0.044 - 0.028 * j / 14, -0.013 - 0.012 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.007 * sin(t * pi) + 0.004 * cos(12 * t + j)),
                0.009 * sin(t * 8 + j * 0.42),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0019 - 0.0014 * t,
            rng.choice(wisps + silver[:2]),
            14,
        )

    # Rim and concha are visible edge-on over the cheek in profile.
    ring(ear + X * s * 0.012, Y * 0.016, Z * 0.024, 0.0038, skin)
    oval(ear + X * s * 0.013, 0.002 * X, 0.011 * Y, 0.019 * Z, shadow)
    ring(ear + X * s * 0.015, Y * 0.009, Z * 0.014, 0.0028, skin)
    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)
    ring(ear + toward * 0.011, 0.011 * X, 0.022 * Z, 0.0033, skin)
    oval(ear + toward * 0.017, 0.009 * X, 0.004 * Y, 0.014 * Z, shadow)
for indices in [(107, 66, 105, 63, 70), (336, 296, 334, 293, 300)]:
    for j in range(8):

        def brow(t):
            return V(at(t, [face[i] for i in indices])) + pt(
                0.0015 * j * t,
                0.004 + 0.001 * sin(6 * t + j),
                0.00062 * j - 0.002 + 0.003 * sin(4 * t + j * 0.17),
            )

        tube(brow, lambda t: 0.00135 * sin(pi * t) ** 2 + 0.00031, wisps[j % 3], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00135, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00111, shadow),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.0009,
        lambda t: 0.00024 + r * sin(pi * t),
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
# Small springs of dark hair well forward of the rolled edge.
brush.bone = "Head"
Rx, Fw, Uz = view @ X, view @ toward, view @ Z
oval(skull + pt(0, -0.013, 0.006), 0.094 * X, 0.093 * Y, 0.113 * Z, wisps[0], 37)
for s in (-1, 1):
    for i in range(43):
        u = i / 42
        offset = rng.random() * tau
        length = rng.uniform(0.085, 0.236)

        def lock(t):
            a = 14 * t + offset
            return (
                origin
                + Rx
                * s
                * (
                    0.023
                    + 0.068 * sin(t * 1.56 + u * 0.431)
                    + 0.013 * cos(a)
                    + 0.004 * sin(22 * t)
                )
                + Fw * (0.002 - 0.056 * u + 0.012 * sin(a) + 0.023 * sin(pi * t))
                + Uz * (0.075 - length * t + 0.01 * sin(a))
            )

        tube(
            lock,
            lambda t: (0.0047 if i % 3 else 0.0017) * (1 - 0.814 * t),
            rng.choice(wisps),
            28,
        )
    for i in range(8):

        def fringe(t):
            a = i * 0.59 + t * 8
            return (
                origin
                + Rx * s * (0.06 * t + 0.021 * cos(a) + 0.009 * s + 0.013)
                + Fw * (0.006 + 0.013 * sin(a))
                + Uz * (0.088 - 0.041 * t + 0.018 * cos(a + 0.5))
            )

        tube(fringe, lambda t: 0.0035 - 0.003 * t, rng.choice(wisps), 18)
    cheek = face[50 if s < 0 else pairs[50]]
    for j in range(7):
        # Pinpoint flecks across the nose.
        p = (
            cheek
            + Rx * rng.uniform(-0.011, 0.012)
            + Fw * 0.001
            + Uz * rng.uniform(-0.008, 0.005)
        )
        bead(p, 0.0012, shadow)
    ear = skull + pt(0.084 * s, 0.015 - 0.019 * s, -0.028)
    ring(ear, 0.013 * Rx, 0.021 * Uz, 0.0019, brass)
    bead(ear - Uz * 0.025, 0.006, gilt)


# The oval aperture turns with the jaw. Crown gussets converge behind
# the nape. Offset the warp to avoid a geometrically regular rim.
def hood(u, v):
    a = u * tau
    r = (
        0.008 * cos(7 * a + 6 * v)
        + 0.007 * sin(11 * a - 13 * v)
        + 0.003 * sin(18 * a + 16 * v)
    )
    w, z, d, h = at(
        v,
        [
            (0.117, 0.146, 0.106, -0.009),
            (0.119, 0.148, 0.092, -0.009),
            (0.129, 0.153, 0.024, -0.01),
            (0.143, 0.149, -0.071, -0.019),
            (0.138, 0.127, -0.129, -0.049),
            (0.118, 0.083, -0.166, -0.064),
            (0.061, 0.042, -0.178, -0.073),
            (0, 0, -0.173, -0.076),
        ],
    )
    return (
        skull
        + Rx * ((w + r * (1 - v)) * sin(a) - 0.033 * v)
        + Fw * (d + 0.018 * cos(a) * (1 - v) + 0.014 * sin(4 * a) * (1 - v))
        + Uz * (h + (z + r * (1 - v)) * cos(a))
    )


patch(
    "Salt linen",
    hood,
    88,
    45,
    rear,
    lambda u, v: (353 + 28 * sin(tau * u), 32 + 49 * v + 6 * cos(8 * pi * u)),
)
for v in (0.001, 0.049, 0.198):
    tube(lambda t: hood(t, v), 0.0038 if v < 0.1 else 0.0021, straw, 93)
for i in range(61):
    tube(lambda t: hood((i + 0.61 * t) / 61, 0.025) + Fw * 0.0011, 0.0011, cream, 5)
for u in (0.073, 0.921):
    tube(lambda t: hood(u, 0.016 + 0.923 * t), 0.0028, oak, 39)
# A hood drawstring worn away on the near side.
for s in (-1, 1):
    start = hood(0.245 * s, 0.028)
    tube(
        lambda t: start
        + pt(0.011 * s * sin(6 * t), 0.041 * t, -0.221 * t if s == -1 else -0.146 * t),
        0.0024,
        straw,
        27,
    )
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.005, 0.024, 1.703),
        lambda t, v: 0.062 + 0.004 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (320 + 5 * sin(tau * v), 101 - 17 * t),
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
    return pt((0.881 * w + r) * cos(a), (0.843 * d + r) * sin(a), z)


patch(
    "Waxed linen",
    bodice,
    67,
    34,
    rear,
    lambda u, v: (334 + 34 * cos(tau * u), 212 - 72 * v),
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


for s in (-1, 1):
    for k in (-1, 1):

        def web(u, v):
            a = (0.25 if s == 1 else 0.75) + k * (0.253 * (u - 0.5) + 0.031 * (v - 0.5))
            return bodice(a, 0.893 - 0.801 * u) + pt(0, s * (0.015 + 0.005 * k), 0)

        patch(
            "Cross harness", web, 41, 9, rear, lambda u, v: (402 + 6 * v, 267 + 38 * u)
        )
        for v in (0.019, 0.983):
            tube(lambda u: web(u, v), 0.0027, reed[2], 41)
        for i in range(10):
            bead(web(0.067 + i * 0.095, 0.502) + toward * 0.002 * s, 0.0038, brass)
    ring(web(0.5, 0.5) + toward * 0.003 * s, 0.032 * X, 0.029 * Z, 0.005, brass)
    tube(
        lambda t: web(0.5, 0.44) + pt(0.018 * sin(pi * t), 0.008 * s, 0.023 * t),
        0.0024,
        brass,
    )


def shawl(u, v):
    a = u * tau
    r = (
        0.112
        + 0.157 * v
        + 0.019 * sin(a + 7 * v)
        + 0.012 * sin(17 * v - 3 * a)
        + 0.009 * sin(13 * a)
    )
    return pt(
        r * sin(a) - 0.018 * v,
        r * cos(a) * (0.922 - 0.253 * v),
        1.615
        - 0.104 * v
        - 0.059 * cos(a - 0.418)
        - 0.049 * cos(a * 2) * v
        + 0.027 * sin(a * 5 + 8 * v),
    )


patch("Fichu", shawl, 94, 36, rear, lambda u, v: (333 + 57 * sin(tau * u), 99 + 32 * v))
for v in (0.026, 0.367, 0.79, 0.979):
    tube(lambda u: shawl(u, v), 0.0032, straw, 82)
tufts(lambda u: shawl(u, 0.995), 73, 0.0016, [oak, straw, cream])
brush.bone = "Shawl"


def train(u, v):
    return pt(
        -0.154 - 0.163 * u - 0.079 * v - 0.028 * sin(5 * v + 3 * u),
        -0.013 - 0.14 * v - 0.045 * sin(tau * u * 2 + 6 * v),
        1.522
        - 0.076 * u
        - v * (0.424 + 0.122 * u + 0.061 * sin(8 * u) + 0.013 * cos(59 * u)),
    )


patch("Split cape", train, 47, 27, rear, lambda u, v: (381 + 36 * u, 126 + 106 * v))
tufts(lambda u: train(u, 1), 34, 0.0019, [straw, oak, cream])
brush.bone = "Root"
oval(hip, 0.184 * X, 0.167 * Y, 0.146 * Z, reed[2], 23)
# Offset three cut layers so an opening never runs through to daylight.
for i in range(8):
    brush.bone = f"Rear drape.{i}"
    for j in range(3):

        def linen(u, v):
            a = tau * (i + 1.183 * (u - 0.5) - 0.21 * j - 0.168 * v) / 8
            r = (
                0.173
                + 0.011 * j
                + 0.132 * v
                + 0.014 * cos(13 * a + 3 * v)
                + 0.009 * cos(27 * a - 6 * v)
            )
            drop = (
                0.771
                - 0.081 * j
                + 0.043 * sin(5 * a + j)
                + 0.031 * cos(8 * a)
                + 0.013 * sin(71 * a)
                + 0.007 * cos(119 * a)
            )
            return pt(
                r * sin(a), -0.948 * r * cos(a), 1.112 - v * drop - 0.017 * cos(a * 2)
            )

        x, z = [(262, 431), (344, 352), (385, 267)][j]
        patch("Bias cloth", linen, 37, 22, rear, lambda u, v: (x + 24 * u, z + 68 * v))
        tufts(lambda u: linen(u, 1), 14, 0.0017, [straw, reed[2], reed[3]])
        if j == 2:
            tube(lambda t: linen(0.041, t), 0.0021, oak, 31)
            repair(lambda t: linen(0.432 + 0.17 * t, 0.617 + 0.164 * t), 6, X, straw)
brush.bone = "Tabard"


def apron(u, v):
    return pt(
        0.027 - 0.092 * v + (u - 0.5) * (0.147 + 0.105 * v) + 0.061 * sin(pi * v),
        0.205 + 0.146 * v + 0.024 * sin(tau * (1.741 * u + v)),
        1.116 - v * (0.603 - 0.119 * u + 0.031 * cos(14 * u) + 0.013 * cos(61 * u)),
    )


patch("Salt apron", apron, 53, 31, front, lambda u, v: (326 + 21 * u, 316 + 66 * v))
tufts(lambda u: apron(u, 1), 32, 0.0021, [cream, straw, oak])
for i in range(42):
    bead(
        apron(rng.random(), 0.189 + 0.773 * rng.random()) + toward * 0.003,
        rng.uniform(0.001, 0.004),
        cream,
    )
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(0.201 * cos(a), 0.199 * sin(a), 1.057 + 0.086 * v + 0.011 * cos(3 * a))


patch(
    "Double hide",
    belt,
    69,
    11,
    rear,
    lambda u, v: (325 + 36 * cos(tau * u), 215 + 14 * v),
)
for v in (0.021, 0.973):
    tube(lambda u: belt(u, v), 0.0046, oak, 65)
for i in range(35):
    bead(belt(i / 35, 0.5), 0.0041, brass)
for s in (-1, 1):
    buckle = pt(0.013, 0.201 * s, 1.104 - 0.013 * s)
    corners = [
        buckle + pt(x, 0, z)
        for x, z in [
            (-0.029, -0.026),
            (-0.029, 0.026),
            (0.029, 0.026),
            (0.029, -0.026),
            (-0.029, -0.026),
        ]
    ]
    tube(lambda t: V(at(t, corners)), 0.0052, brass, 28)
    tube(lambda t: buckle + pt(0.036 * t, s * 0.006 * t, 0), 0.0032, gilt)
brush.bone = "Satchel"


def bag(u, v):
    a = tau * u
    r = 0.91 + 0.061 * sin(7 * a + 4 * v) + 0.076 * sin(6 * v)
    return pt(
        -0.194 + 0.081 * r * cos(a) - 0.042 * v,
        0.155 + 0.075 * r * sin(a),
        1.058 - 0.191 * v,
    )


patch(
    "Salt bag", bag, 42, 21, front, lambda u, v: (285 + 12 * sin(tau * u), 267 + 61 * v)
)
for v in (0.024, 0.968):
    tube(lambda u: bag(u, v), 0.0045, oak, 42)
    patch(
        "Turn",
        lambda u, t: bag(u, v).lerp(
            pt(-0.194 - 0.042 * v, 0.155, 1.058 - 0.191 * v), t
        ),
        36,
        7,
        front,
        lambda u, t: (279 + 8 * cos(u * tau), 307 + 6 * t),
    )
for u in (0.101, 0.421):
    tube(lambda t: bag(u, t), 0.008, reed[2], 19)
patch(
    "Flap",
    lambda u, v: bag(0.022 + 0.468 * u, 0.489 * v + 0.071 * sin(pi * u))
    + toward * 0.011,
    33,
    16,
    front,
    lambda u, v: (258 + 38 * u, 268 + 20 * v),
)
tube(lambda t: bag(0.276, 0.391 + 0.51 * t) + toward * 0.013, 0.009, reed[2])
ring(bag(0.276, 0.517) + toward * 0.019, X * 0.013, Z * 0.017, 0.0033, brass)
tube(lambda t: bag(0.613, 0.011).lerp(pt(-0.161, 0.107, 1.132), t), 0.017, oak)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.092 * X, 0.096 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.103 + 0.009 * v + 0.012 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
        return k.lerp(a, v) + pt(r * cos(q), r * sin(q), -0.046)

    patch(
        "Leather breeks",
        trousers,
        38,
        26,
        rear,
        lambda u, v: (268 + 19 * sin(tau * u), 519 - 58 * v),
    )

    # Close the gathered cloth under each kneecap. The cut is visible
    # when she drops to take a sample.
    def tucked(u, v):
        a = tau * u
        return trousers(u, 0).lerp(k - Z * 0.129, v) + pt(
            0.028 * cos(a), 0.028 * sin(a), -0.024
        ) * sin(pi * v)

    patch(
        "Roll",
        tucked,
        38,
        12,
        rear,
        lambda u, v: (276 + 18 * sin(tau * u), 514 - 28 * v),
    )
    for i in (0.057, 0.224):
        tube(lambda u: tucked(u, i), 0.0041, reed[2], 35)
    patch(
        "Seat",
        lambda u, v: trousers(u, 1).lerp(a + Z * 0.055, v),
        38,
        9,
        rear,
        lambda u, v: (273 + 23 * sin(tau * u), 433 - 33 * v),
    )
    brush.bone = "Shin." + s
    patch(
        "Gaiters",
        arc(h, k, lambda u, v: 0.055 + 0.017 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (246 + 11 * cos(v * tau), 562 - 36 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.058 + 0.009 * t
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
        lambda u, v: (235 + 14 * sin(tau * u), 622 - 66 * v),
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
    sign = int(s)
    brush.bone = "Arm." + s

    def linen(u, v):
        return (
            0.061
            + 0.019 * sin(pi * u)
            + 0.009 * sin(7 * v * tau + 13 * u)
            + 0.006 * cos(v * tau * 11 + 8 * u)
        )

    sleeve = arc(a + Z * 0.029, e - Z * 0.011, linen, Y)
    patch(
        "Blouse",
        sleeve,
        32,
        46,
        front,
        lambda u, v: (401 + 9 * sin(v * tau), 143 + 18 * u),
    )
    oval(a, 0.073 * X, 0.073 * Y, 0.061 * Z, reed[1])
    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (391 + 7 * sin(tau * v), 160 + 19 * t),
    )
    for j in range(2):

        def cuff(u, v):
            return (
                sleeve(0.689 + 0.112 * j + 0.14 * u + 0.054 * cos(tau * v * 3 + j), v)
                + 0.011 * sin(pi * u) * (sleeve(0.952, v) - e).normalized()
            )

        patch(
            "Gathered cuff",
            cuff,
            11,
            49,
            front,
            lambda u, v: (257 + 9 * cos(v * tau), 228 + 21 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.043 * X, 0.043 * Y, 0.052 * Z, skin, 16)
    patch(
        "Knotted wrist",
        arc(
            e,
            w,
            lambda t, v: 0.046
            + 0.006 * sin(t * 5)
            - 0.01 * t
            + 0.002 * sin(4 * tau * v + 5 * t),
            Y,
        ),
        24,
        31,
        front,
        lambda t, v: (246 - 6 * t + 5 * sin(v * tau), 256 + 29 * t),
    )
    # Rolled leather gauntlet and narrow wrap at the wrist.
    glove = arc(e, w, lambda t, v: 0.042 + 0.004 * sin(19 * t + tau * v) - 0.006 * t, Y)
    patch(
        "Half glove",
        lambda u, v: glove(0.681 + 0.346 * u, v),
        16,
        24,
        front,
        lambda u, v: (228 + 7 * sin(tau * v), 300 + 38 * u),
    )
    for j in range(3):
        tube(
            lambda t: glove(0.772 + 0.091 * j + 0.04 * cos(tau * t), t),
            0.004,
            reed[2],
            24,
        )
    brush.bone = "Hand." + s
    oval(w, 0.036 * X, 0.034 * Y, 0.031 * Z, reed[1])
    if sign < 0:
        oval(w.lerp(h, 0.632), X * 0.053, Y * 0.033, Z * 0.056, reed[2], 18)
        for j, d in enumerate(digits):
            brush.bone = d + ".-1"

            def finger(t):
                a = t * 4.219 - 0.51
                return h + pt(
                    0.036 - 0.022 * j - 0.009 * t,
                    0.026 * sin(a) + 0.008,
                    0.032 * cos(a) + 0.004,
                )

            tube(finger, lambda t: 0.013 - 0.003 * t, reed[1], 18)
            bead(finger(0.998), 0.01, reed[2])
            tube(
                lambda t: w.lerp(finger(0.233), t) + toward * 0.021 * sin(t * pi),
                0.0031,
                reed[3],
                11,
            )
        brush.bone = "Thumb.-1"

        def thumb(t):
            return h + pt(
                0.039 + 0.013 * sin(t * pi), -0.027 + 0.053 * t, 0.034 - 0.05 * t
            )

    else:
        # The gauntlet flares over four rising knuckles. The index hooks
        # the lip while the little finger trails underneath the liquid.
        oval(w.lerp(h, 0.676), X * 0.034, Y * 0.034, Z * 0.062, reed[2], 21)
        for j, d in enumerate(digits):
            brush.bone = d + ".1"
            spread = [0.033, 0.012, -0.009, -0.027][j]
            end = [0.026, 0.003, -0.022, -0.061][j]
            sweep = [2.956, 3.211, 2.832, 2.187][j]
            size = [0.011, 0.01147, 0.0105, 0.0089][j]

            def bend(a, z, r):
                return pt(r * cos(a), r * sin(a), z)

            joints = [
                pt(0.062, -0.011, spread - 0.013),
                pt(0.056 + 0.004 * sin(j), 0.013, spread),
                bend(0.921, spread + 0.006 - 0.002 * j, 0.041),
                bend(0.544 * sweep, 0.51 * spread + 0.49 * end + 0.005, 0.037),
                bend(0.805 * sweep, end + 0.004, 0.037),
                bend(sweep, end, 0.034),
            ]

            def finger(t):
                i = min(int(t * 5), 4)
                u = t * 5 - i
                a, b, c, d = [joints[min(5, max(0, k))] for k in range(i - 1, i + 3)]
                return (
                    sample
                    + b.lerp(c, smooth(u))
                    + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)
                )

            def width(t):
                return size * (
                    1.167
                    - 0.439 * t
                    + 0.081 * cos(10 * pi * t)
                    - 0.091 * smooth((t - 0.87) / 0.13)
                )

            # Suede outer leather, welts, padded knuckles and end caps.
            tube(finger, width, reed[2], 31)
            bead(finger(1), width(1), reed[2])
            for t in (0.213, 0.406, 0.803):
                p = finger(t)
                n = p - sample
                n.z = 0
                n.normalize()
                tangent = (finger(t + 0.003) - finger(t - 0.003)).normalized()
                oval(
                    p + n * 0.005,
                    tangent * width(t) * 0.897,
                    n * width(t) * 0.721,
                    Z * width(t) * 0.901,
                    reed[3],
                )
                tube(
                    lambda u: p
                    + n * (0.009 + 0.003 * sin(pi * u))
                    + Z * (0.012 * u - 0.006),
                    0.00081,
                    reed[1],
                    6,
                )
            tube(
                lambda u: finger(0.081 + 0.812 * u)
                + Z * width(0.081 + 0.812 * u) * 0.932,
                0.00099,
                reed[3],
                21,
            )
            tube(
                lambda t: w.lerp(finger(0.171), t) + pt(0.025, 0.009, 0) * sin(pi * t),
                0.0038,
                reed[3],
                13,
            )
        brush.bone = "Thumb.1"

        def thumb(t):
            a = -t * 2.634
            return sample + pt(
                0.041 * cos(a) + 0.04 * (1 - t),
                0.039 * sin(a) - 0.009,
                -0.038 + 0.066 * t,
            )

    tube(thumb, lambda t: 0.017 - 0.006 * t, reed[2], 16)
    bead(thumb(1), 0.011, reed[1])
# The caravan carries one colour reading for each of seven pools.
liquids = [
    material("Pool " + str(i), rgb)
    for i, rgb in enumerate(
        [
            (0.473, 0.174, 0.016),
            (0.032, 0.186, 0.171),
            (0.178, 0.078, 0.151),
            (0.33, 0.018, 0.021),
            (0.392, 0.211, 0.066),
            (0.133, 0.202, 0.064),
            (0.061, 0.089, 0.201),
            (0.757, 0.326, 0.066),
        ]
    )
]
for m in liquids:
    m.roughness = 0.176
glass = material("Cloudy glass", (0.236, 0.247, 0.262))
glass.roughness = 0.126
glass.metallic = 0.569
glint = material("Refraction", (0.772, 0.761, 0.659))
glint.roughness = 0.14


def vial(p, r, j):
    def bottle(u, v):
        a = u * tau
        w, h = at(
            v,
            [
                (0.021, -4.66),
                (0.661, -4.477),
                (0.946, -4.157),
                (0.992, -3.963),
                (1, 1.089),
                (0.786, 1.273),
                (0.763, 1.621),
            ],
        )
        return p + pt(w * r * cos(a), w * r * sin(a), r * h)

    level = 0.668 + 0.031 * cos(j * 4)
    brush.grid("Brine", lambda u, v: bottle(u, v * level), 23, 16, liquids[j])
    brush.grid("Glass", lambda u, v: bottle(u, level + (1 - level) * v), 23, 8, glass)
    for v in (level, 0.711, 0.805, 0.961):
        tube(
            lambda u: bottle(u, v),
            r * (0.052 if v == level else 0.119),
            glint if v == level else brass,
            25,
        )
    for u in (0.128, 0.213, 0.64, 0.701):
        tube(
            lambda t: bottle(u, 0.214 + 0.417 * t),
            lambda t: r * 0.067 * sin(t * pi) + 0.00026,
            glint,
            11,
        )
    tube(lambda t: p + Z * r * (1.395 + 0.773 * t), r * 0.693, oak, 7)
    oval(p + Z * r * 2.163, X * r * 0.696, Y * r * 0.696, Z * 0.002, straw, 17)
    if j != 7:
        tube(lambda t: bottle(t, 0.742), 0.0051, brass, 23)
        tube(lambda t: p + pt(0, -0.057 * t, 0.007 + 0.069 * t), 0.006, reed[1])
        ring(p + Z * 0.054, Y * 0.01, Z * 0.014, 0.0031, iron)


brush.bone = "Vials"
for j in range(7):
    a = -0.409 + j * 0.247
    vial(pt(0.246 * sin(a), 0.249 * cos(a), 1.037 + 0.012 * sin(j)), 0.023, j)
tube(
    lambda t: pt(
        0.205 * sin(-0.411 + 1.506 * t), 0.211 * cos(-0.411 + 1.506 * t), 1.094
    ),
    0.008,
    reed[1],
    42,
)
brush.bone = "Sample"
vial(sample, 0.027, 7)
# The bail remains rigid inside the glove. The burner below can rotate
# about its own two trunnions.
brush.bone = "Implement"
tube(lambda t: pin + pt(-0.093 * cos(pi * t), 0, 0.099 * sin(pi * t)), 0.0092, iron, 34)
tube(
    lambda t: pin + pt(-0.093 * cos(pi * t), 0, 0.099 * sin(pi * t)), 0.013, reed[2], 33
)
for s in (-1, 1):
    p = pin + X * 0.093 * s
    ring(p, 0.021 * Y, 0.019 * Z, 0.0042, brass)
    tube(lambda t: p + X * s * (0.025 - 0.051 * t), 0.009, iron)
    bead(p + X * 0.023 * s, 0.011, gilt)
brush.bone = "Lantern"


# Tapered oil reservoir with riveted lid, four cage ribs and a loose
# brass finial. Vary the glass with the keep's painted reflection.
def lamp(u, v):
    a = tau * u
    r, h = at(
        v,
        [
            (0.009, 0.052),
            (0.034, 0.049),
            (0.039, 0.026),
            (0.057, 0.022),
            (0.093, 0.007),
            (0.09, -0.008),
            (0.079, -0.018),
            (0.081, -0.189),
            (0.094, -0.198),
            (0.095, -0.213),
            (0.069, -0.223),
            (0.038, -0.248),
            (0.02, -0.253),
            (0.004, -0.26),
        ],
    )
    return pin + pt(r * cos(a), r * sin(a), h)


patch(
    "Bronze burner",
    lamp,
    42,
    39,
    front,
    lambda u, v: (226 + 17 * sin(tau * u), 375 + 86 * v),
)
for i in (1, 3, 4, 5, 6, 7, 8, 9, 11):
    tube(lambda u: lamp(u, i / 13), 0.0047, brass if i % 3 else iron, 42)
for k in range(6):
    u = k / 6
    tube(lambda t: lamp(u, (4 + 5 * t) / 13), 0.006, iron, 22)
    for v in (4, 9):
        bead(lamp(u, v / 13), 0.008, brass)
    tube(
        lambda t: lamp(u + 0.034, (6.089 + 0.776 * t) / 13),
        lambda t: 0.0017 * sin(pi * t) ** 2 + 0.00031,
        glint,
        8,
    )
    for j in range(4):
        bead(lamp(u + 0.041 * j, 8.619 / 13), 0.0025, gilt)
for j in range(4):
    ring(
        pin - Z * (0.264 + 0.016 * j),
        0.008 * (X if j % 2 else Y),
        0.012 * Z,
        0.0027,
        iron,
    )
bead(pin - Z * 0.329, 0.009, brass)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    stepdown = walk * sin(p) ** 2
    breath = float(name == "Idle") * sin(p * 2)
    # Let the suspended salt settle, swirl, then hold to the sunlight.
    dip = beat("Idle", 0.027, 0.294, 0.409, 0.712)
    swirl = beat("Idle", 0.158, 0.317, 0.537, 0.684) * sin(3 * p)
    lift = beat("Idle", 0.542, 0.768, 0.847, 1)
    # Cock the handle before the step. The weighted lamp lags,
    # catches up with the bail and rings back below her wrist.
    open_out = beat("Attack", 0, 0.194, 0.241, 0.396)
    coil = beat("Attack", 0.089, 0.284, 0.332, 0.497)
    plant = beat("Attack", 0.194, 0.478, 0.613, 0.951)
    step = beat("Attack", 0.194, 0.301, 0.362, 0.478) + beat(
        "Attack", 0.613, 0.737, 0.815, 0.951
    )
    swing = beat("Attack", 0.301, 0.488, 0.502, 0.738)
    impact = beat("Attack", 0.347, 30 / 58, 30 / 58, 0.714)
    carry = beat("Attack", 0.522, 0.659, 0.688, 0.882)
    settle = beat("Attack", 0.703, 0.838, 0.859, 0.981)
    recoil = beat("Hit", 0, 0.198, 0.239, 0.636)
    brace = beat("Hit", 0.109, 0.435, 0.499, 0.824)
    turn = beat("Hit", 0.307, 0.646, 0.709, 1)
    # Raise the lamp behind the glass, compare the two colours,
    # present the sample and nod.
    check = beat("Victory", 0, 0.294, 0.448, 0.751)
    compare = beat("Victory", 0.126, 0.365, 0.554, 0.866)
    show = beat("Victory", 0.436, 0.747)
    nod = beat("Victory", 0.61, 0.823, 0.882, 0.977)
    descend = beat("Yield", 0.021, 0.371)
    reach = beat("Yield", 0.139, 0.417, 0.489, 0.757)
    sink = beat("Yield", 0.233, 0.779)
    bow = beat("Yield", 0.588, 0.969)
    shift = pt(
        0.031 * stride
        - 0.022 * dip
        + 0.026 * lift
        - 0.048 * open_out
        - 0.031 * coil
        + 0.039 * swing
        + 0.018 * plant
        + 0.046 * carry
        - 0.036 * settle
        + 0.081 * recoil
        + 0.049 * turn
        - 0.057 * check
        + 0.057 * show
        + 0.04 * reach
        - 0.047 * sink,
        0.011 * stepdown
        + 0.033 * dip
        - 0.029 * lift
        - 0.056 * coil
        + 0.164 * impact
        + 0.096 * plant
        + 0.041 * carry
        - 0.066 * recoil
        + 0.027 * brace
        - 0.037 * show
        + 0.043 * reach
        - 0.069 * sink,
        0.007 * breath
        - 0.028 * stepdown
        - 0.043 * dip
        + 0.015 * lift
        - 0.039 * open_out
        - 0.082 * coil
        - 0.046 * plant
        - 0.039 * impact
        - 0.084 * carry
        - 0.031 * settle
        - 0.058 * brace
        - 0.03 * check
        - 0.048 * nod
        - 0.08 * reach
        - 0.184 * sink
        - 0.017 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.144 * stride
        + 0.171 * dip
        - 0.074 * lift
        - 0.182 * open_out
        - 0.336 * coil
        + 0.184 * impact
        + 0.371 * carry
        - 0.132 * settle
        - 0.317 * recoil
        + 0.147 * turn
        + 0.246 * check
        - 0.292 * show
        + 0.129 * reach
        + 0.233 * sink
    )
    pitch = (
        0.027 * breath
        + 0.067 * stepdown
        + 0.128 * dip
        - 0.089 * lift
        - 0.078 * open_out
        + 0.169 * coil
        + 0.258 * impact
        + 0.296 * carry
        + 0.073 * settle
        - 0.277 * recoil
        + 0.211 * brace
        + 0.057 * compare
        - 0.137 * show
        + 0.137 * nod
        + 0.119 * descend
        + 0.201 * reach
        + 0.148 * sink
        + 0.214 * bow
    )
    lean = (
        0.077 * stride
        + 0.079 * dip
        - 0.038 * lift
        - 0.181 * open_out
        - 0.086 * coil
        - 0.061 * swing
        + 0.191 * carry
        + 0.236 * recoil
        - 0.153 * turn
        - 0.112 * check
        + 0.133 * show
        - 0.109 * nod
        - 0.171 * reach
        + 0.096 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.744 * yaw
            - 0.248 * dip
            + 0.099 * swirl
            + 0.111 * lift
            - 0.386 * coil
            - 0.211 * impact
            - 0.076 * carry
            - 0.147 * recoil
            + 0.144 * turn
            - 0.57 * compare
            - 0.133 * show
            - 0.241 * reach
            - 0.233 * bow,
        )
        @ Q(
            X,
            -0.714 * pitch
            + 0.012 * breath
            + 0.43 * dip
            - 0.098 * lift
            + 0.105 * coil
            + 0.145 * carry
            + 0.097 * brace
            + 0.237 * compare
            - 0.161 * show
            + 0.293 * nod
            + 0.387 * reach
            + 0.294 * bow,
        )
        @ Q(
            Y,
            -0.671 * lean
            + 0.139 * dip
            - 0.142 * lift
            + 0.139 * recoil
            - 0.121 * compare
            + 0.127 * bow,
        ),
    )
    drift = (
        0.029 * breath
        + 0.157 * stride
        - 0.112 * dip
        + 0.105 * lift
        - 0.179 * coil
        + 0.274 * impact
        - 0.287 * carry
        + 0.146 * settle
        + 0.17 * recoil
        - 0.198 * turn
        + 0.136 * check
        - 0.141 * show
        + 0.089 * nod
        + 0.139 * reach
        - 0.132 * bow
    )
    for j in range(8):
        a = tau * j / 8
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.14 * stride * sin(a)
                + 0.359 * drift
                - 0.147 * plant
                - 0.177 * impact
                - 0.077 * carry
                - 0.119 * turn
                - 0.229 * sink
                + 0.218 * cos(a) * sink,
            )
            @ Q(
                Y,
                -0.059 * stride
                - sin(a)
                * (
                    0.083 * stepdown
                    + 0.131 * coil
                    + 0.148 * plant
                    + 0.139 * brace
                    + 0.118 * show
                    + 0.191 * sink
                ),
            ),
        )
    key(
        "Tabard",
        Q(
            X,
            0.304 * drift
            - 0.178 * stepdown
            - 0.21 * plant
            - 0.171 * impact
            - 0.141 * carry
            - 0.117 * turn
            - 0.36 * sink,
        )
        @ Q(
            Y,
            0.064 * stride
            + 0.113 * coil
            + 0.078 * impact
            - 0.148 * carry
            + 0.084 * check
            - 0.149 * reach,
        ),
    )
    key(
        "Vials",
        Q(
            X,
            0.711 * drift
            - 0.184 * stepdown
            - 0.151 * plant
            - 0.147 * impact
            - 0.131 * turn
            - 0.416 * sink,
        )
        @ Q(
            Y,
            -0.076 * stride
            + 0.092 * impact
            - 0.087 * carry
            - 0.116 * recoil
            - 0.136 * reach,
        ),
    )
    key(
        "Satchel",
        Q(X, 0.759 * drift - 0.191 * plant - 0.119 * impact - 0.167 * sink)
        @ Q(Y, 0.061 * stride + 0.109 * coil + 0.157 * brace + 0.166 * sink),
    )
    key(
        "Shawl",
        Q(
            X,
            -pitch
            + 0.471 * drift
            + 0.151 * stepdown
            + 0.301 * impact
            + 0.174 * turn
            + 0.089 * sink,
        )
        @ Q(
            Y,
            -0.067 * stride
            - 0.122 * impact
            - 0.178 * recoil
            - 0.121 * nod
            + 0.191 * bow,
        ),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.344 * plant, 0.069 * step) if s == "-1" else V())
            - shift
        )
        # Keep both links at their cut length as she inspects the brine.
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
            target = w + pt(
                0.071 * stride
                - 0.151 * dip
                + 0.036 * swirl
                + 0.079 * lift
                + 0.076 * open_out
                - 0.119 * coil
                + 0.132 * swing
                + 0.114 * carry
                - 0.107 * settle
                + 0.166 * recoil
                - 0.134 * brace
                + 0.142 * turn
                - 0.231 * compare
                + 0.079 * show
                - 0.061 * nod
                + 0.077 * descend
                - 0.156 * reach
                - 0.121 * sink,
                -0.102 * stride
                + 0.012 * breath
                + 0.105 * dip
                - 0.071 * lift
                + 0.122 * open_out
                + 0.151 * coil
                - 0.112 * swing
                - 0.088 * carry
                + 0.164 * settle
                - 0.077 * recoil
                + 0.104 * brace
                + 0.156 * compare
                + 0.148 * show
                + 0.103 * descend
                + 0.148 * reach
                + 0.113 * sink,
                0.046 * stepdown
                + 0.012 * breath
                - 0.314 * dip
                + 0.034 * swirl
                + 0.115 * lift
                + 0.127 * open_out
                - 0.147 * coil
                - 0.271 * swing
                - 0.391 * carry
                - 0.183 * settle
                - 0.216 * recoil
                - 0.32 * brace
                - 0.108 * turn
                - 0.17 * compare
                + 0.116 * show
                - 0.026 * nod
                - 0.51 * descend
                - 0.114 * reach
                - 0.055 * sink,
            )
            wrist = (
                Q(
                    Z,
                    0.162 * stride
                    - 0.289 * dip
                    + 0.321 * swirl
                    + 0.103 * lift
                    + 0.178 * coil
                    + 0.218 * carry
                    - 0.219 * brace
                    - 0.214 * compare
                    + 0.143 * show
                    - 0.211 * reach,
                )
                @ Q(
                    X,
                    0.154 * dip
                    + 0.334 * swirl
                    - 0.098 * lift
                    + 0.113 * coil
                    - 0.265 * impact
                    - 0.174 * carry
                    + 0.194 * recoil
                    - 0.152 * brace
                    + 0.141 * compare
                    + 0.126 * show
                    + 0.212 * reach,
                )
                @ Q(
                    Y,
                    0.124 * stride
                    + 0.281 * dip
                    - 0.117 * lift
                    + 0.146 * coil
                    - 0.148 * impact
                    + 0.328 * turn
                    - 0.071 * compare
                    + 0.173 * show
                    - 0.441 * descend,
                )
            )
            guide = pt(0.71, -0.177, -0.57)
        else:
            target = w + pt(
                -0.112 * walk
                - 0.009 * stride
                - 0.071 * dip
                - 0.04 * lift
                - 0.185 * open_out
                - 0.088 * coil
                + 0.189 * swing
                + 0.237 * carry
                - 0.141 * settle
                - 0.146 * recoil
                - 0.189 * brace
                - 0.064 * turn
                + 0.184 * check
                - 0.118 * show
                - 0.097 * reach
                - 0.131 * sink,
                0.093 * stride
                + 0.043 * dip
                - 0.038 * lift
                - 0.053 * open_out
                - 0.316 * coil
                + 0.464 * swing
                + 0.448 * carry
                + 0.136 * settle
                + 0.113 * recoil
                + 0.153 * brace
                + 0.088 * turn
                + 0.354 * check
                - 0.016 * show
                + 0.143 * reach
                + 0.046 * sink,
                0.033 * stride
                + 0.043 * breath
                + 0.118 * dip
                + 0.19 * open_out
                + 0.167 * coil
                + 0.472 * swing
                + 0.416 * carry
                + 0.167 * settle
                + 0.076 * recoil
                + 0.328 * brace
                + 0.103 * turn
                + 0.751 * check
                + 0.139 * show
                + 0.081 * reach
                + 0.025 * sink,
            )
            wrist = (
                Q(
                    Z,
                    0.107 * stride
                    - 0.126 * dip
                    - 0.19 * coil
                    + 0.113 * impact
                    - 0.194 * carry
                    + 0.115 * recoil
                    - 0.239 * check
                    + 0.194 * reach,
                )
                @ Q(
                    X,
                    -pitch
                    - 0.269 * stride
                    - 0.152 * dip
                    + 0.157 * open_out
                    + 0.588 * coil
                    - 1.229 * swing
                    - 0.628 * carry
                    + 0.237 * settle
                    + 0.341 * recoil
                    - 0.442 * brace
                    + 0.224 * turn
                    - 0.198 * check
                    + 0.093 * show
                    - 0.164 * reach,
                )
                @ Q(
                    Y,
                    -lean
                    + 0.21 * walk
                    + 0.239 * sink
                    + 0.19 * open_out
                    + 0.311 * coil
                    - 0.066 * impact
                    - 0.22 * carry
                    + 0.139 * brace
                    - 0.094 * show
                    + 0.156 * reach,
                )
            )
            guide = pt(-0.746, -0.217, -0.184 - 0.371 * check)
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        normal = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + normal * sqrt(max(0.00009, (e - a).length_squared - length**2))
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
            0.026 * breath
            + 0.041 * stride
            + 0.086 * dip
            - 0.071 * swirl
            + 0.081 * coil
            + 0.091 * impact
            + 0.132 * recoil
            + 0.057 * turn
            - 0.086 * check
            + 0.104 * nod
            - 0.084 * bow
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(handles[s], curl * (0.419 + 0.061 * j)))
        key("Thumb." + s, Q(X, -0.49 * curl))
    key("Sample")
    key("Implement")
    key(
        "Lantern",
        Q(
            X,
            0.18 * stride
            - 0.136 * walk * cos(p)
            + 0.071 * breath
            + 0.134 * dip
            - 0.179 * lift
            - 0.427 * open_out
            + 0.16 * coil
            + 0.477 * swing
            - 0.719 * impact
            - 0.546 * carry
            + 0.331 * settle
            - 0.348 * recoil
            + 0.277 * brace
            - 0.311 * turn
            + 0.192 * check
            - 0.171 * show
            + 0.174 * nod
            - 0.207 * reach
            + 0.087 * bow,
        ),
    )


bake(rig, (100, 34, 58, 17, 72, 54), pose)
