"""Uma Serr, guide under the stars. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 30613
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Night guide")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(3321)
front = paint("Salt", folder / "march-concepts/uma_serr.webp")
rear = paint("Marsh", folder / "march-back-paintings/uma_serr-rear.webp")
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


violet = material("Orchid dye", (0.119, 0.044, 0.127))
midnight = material("Deep sky", (0.013, 0.009, 0.022))
lavender = material("Lilac", (0.234, 0.106, 0.194))
arms = {
    "-1": (
        pt(-0.183, 0.013, 1.456),
        pt(-0.333, 0.128, 1.233),
        pt(-0.344, 0.341, 1.193),
        pt(-0.412, 0.372, 1.211),
    ),
    "1": (
        pt(0.181, 0.006, 1.458),
        pt(0.349, 0.043, 1.205),
        pt(0.397, 0.167, 0.977),
        pt(0.418, 0.192, 0.914),
    ),
}
handles = {"-1": Z, "1": Z}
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
crook = hand + pt(-0.025, -0.011, 0)
fork = hand + pt(0.017, -0.022, 0)
pointer = hand + pt(0.016, 0.022, 0)
staffs = [
    (crook, pt(-0.164, 0.009, 0.985), 0.609),
    (fork, pt(0.066, -0.063, 0.995), 0.432),
    (pointer, pt(0.176, 0.12, 0.976), 0.366),
]
place("Implement", hand, crook + staffs[0][1] * 0.742, "Hand.-1")
knot = crook + staffs[0][1] * 0.482
place("Violet pennon", knot, knot + pt(-0.041, 0, -0.206), "Implement")
place(
    "Frayed end",
    knot + pt(-0.041, 0, -0.206),
    knot + pt(-0.131, 0.015, -0.412),
    "Violet pennon",
)
place("Bottle", pt(-0.114, 0.17, 1.092), pt(-0.181, 0.182, 0.871), "Root")
place("Satchel", pt(0.143, 0.131, 1.093), pt(0.197, 0.161, 0.828), "Root")
place("Scarf", pt(0.173, -0.053, 1.51), pt(0.284, -0.314, 0.939), "Spine")
place("Twilight", pt(0.284, -0.314, 0.939), pt(0.409, -0.373, 0.399), "Scarf")
place("Tabard", pt(0.051, 0.193, 1.112), pt(-0.181, 0.24, 0.492), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.191 * sin(a), -0.174 * cos(a), 1.082)
    place(f"Rear drape.{j}", p, p - Z * 0.611, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw towards Polaris.
view = Q(Z, 0.351) @ Q(Y, -0.031) @ Q(X, -0.178)
origin = pivot + pt(0.014, 0.076, 0.019)


# Uma locates a star through slightly hooded lids.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    white = bpy.data.materials["Warm sclera"]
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
            (0.00334, 0.00056, lash),
            (0.00089, 0.00076, light),
        ]:

            def disk(u, v):
                x = gaze + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                z = r * v * sin(tau * u) + (0.00218 if mat == light else 0.00058)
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
        q.z *= 0.948
        q.y *= 0.944
        v.co = origin + view @ q
    look(measured, **options)
    matches.update(pairs)


matches = {}
local, R, F, up, raw_face, shade = fit_face(
    folder,
    "uma_serr",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.653,
    False,
    0.539,
    0.00446,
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
    target = V((397 + 12 * q, 660 - 77 - 9 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((399 + 9 * u, 603)), v)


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
        return painted(src.lerp(V((393 + 7 * v, 583 - 8 * v + 4 * u)), v**0.67))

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
brush.bone = "Head"
R, F, H = view @ X, view @ toward, view @ Z
oval(skull - pt(0, 0.019, -0.004), X * 0.094, Y * 0.099, Z * 0.124, wisps[0], 32)
for s in (-1, 1):
    ear = skull + pt(0.093 * s, 0.013 - 0.023 * s, -0.023)
    bead(ear, 0.006, brass)
    ring(ear - 0.024 * H, 0.018 * R, 0.024 * H, 0.0028, gilt)
    ring(ear - 0.024 * H, 0.014 * R, 0.019 * H, 0.0016, brass)
    bead(ear - 0.05 * H, 0.0043, gilt)
    # Looped locks around the outside of the ears, a few trailing
    # to the jawline under the scarf. Preserve both brow ends.
    for i in range(43):
        a = rng.random() * tau
        length = rng.uniform(0.143, 0.241)

        def lock(t):
            b = t * 14 + a
            return (
                origin
                + R
                * s
                * (
                    0.023
                    + 0.068 * sin(min(t * 3.27, 1.625))
                    + 0.012 * sin(b)
                    + 0.006 * cos(b * 1.57)
                )
                + F * (0.017 - 0.0012 * i - 0.036 * t + 0.016 * cos(b))
                + H * (0.073 - length * t + 0.013 * sin(b * 1.34))
            )

        tube(
            lock,
            lambda t: (0.0041 if i % 4 else 0.0014) * (1 - 0.723 * t),
            rng.choice(wisps),
            23,
        )
    for i in range(9):
        tube(
            lambda t: origin
            + s * R * (0.054 * t + 0.016 * sin(9 * t + 0.32 * i))
            + F * (0.012 + 0.004 * cos(4 * t + i))
            + H * (0.081 - 0.04 * t + 0.007 * sin(11 * t + i * 0.436)),
            lambda t: 0.0034 - 0.0028 * t,
            rng.choice(wisps),
            15,
        )


# Black linen beneath the doubled violet headcloth. The sloped
# crown opening is finished with two rows of tiny gilt stitches.
def hood(u, v):
    a = u * tau
    r = 0.007 * cos(8 * a + 13 * v) + 0.009 * sin(5 * a - 8 * v) + 0.003 * sin(17 * a)
    x, y, z, h = at(
        v,
        [
            (0.106, 0.062, 0.119, 0.012),
            (0.111, 0.044, 0.122, 0.009),
            (0.128, -0.021, 0.139, 0),
            (0.132, -0.076, 0.131, -0.016),
            (0.127, -0.128, 0.124, -0.037),
            (0.096, -0.172, 0.092, -0.061),
            (0.048, -0.191, 0.056, -0.078),
            (0, -0.18, 0, -0.078),
        ],
    )
    return (
        skull
        + R * ((x + r * (1 - v)) * sin(a) - 0.013 * v)
        + F * (y + 0.056 * (cos(a) - 0.41) * (1 - v) + 0.033 * sin(a) * v)
        + H * (h + (z + r * (1 - v)) * cos(a))
    )


patch(
    "Starlit hood",
    hood,
    88,
    42,
    rear,
    lambda u, v: (366 + 14 * sin(tau * u), 65 + 26 * v),
)
for i in range(2):

    def silk(u, v):
        a = tau * u
        return hood(u, 0.109 * i + 0.127 * v + 0.048 * sin(a + 1)) + (
            R * sin(a) + H * cos(a)
        ) * (0.009 + 0.007 * sin(pi * v))

    patch(
        "Headcloth",
        silk,
        84,
        13,
        front,
        lambda u, v: (368 + 4 * v + 4 * sin(tau * u), 55 + 7 * i + 5 * cos(tau * u)),
    )
    tube(lambda t: silk(t, 0.026), 0.0036, midnight, 87)
    for j in range(31):
        tube(lambda t: silk((j + 0.68 * t) / 31, 0.107), 0.0011, lavender, 6)
# The loose black hair emerges behind the trailing turn.
for j in range(54):
    a = rng.uniform(0.633, 0.881)
    phase = rng.random() * tau
    tube(
        lambda t: hood(a + 0.028 * sin(17 * t + phase), 0.378 + 0.413 * t)
        + pt(0.007 * sin(7 * t + j), -0.024 + 0.014 * cos(16 * t + j), -0.076 * t),
        lambda t: 0.004 - 0.0026 * t,
        rng.choice(wisps),
        19,
    )
# Woven band under the hood, visible between the roots and the lining.
oval(skull + pt(0, 0.018, 0.066), R * 0.081, F * 0.064, H * 0.067, wisps[0], 36)
for i in range(14):
    tube(
        lambda t: origin
        + R * (0.137 * t - 0.069)
        + F * (-0.016 + 0.029 * sin(pi * t) + 0.002 * cos(i * 0.814 + t * 12))
        + H * (0.041 + 0.0021 * i + 0.029 * sin(pi * t) + 0.007 * cos(t * tau * 2)),
        0.0023,
        rng.choice(wisps),
        21,
    )


# Lambswool lining sits low against her hair. Loosen the centre part
# and pick out six twists in each side of the dark band.
def lining(u, v):
    a = (u - 0.5) * pi
    return (
        origin
        + R * 0.094 * sin(a)
        + F * (0.029 * cos(a) - 0.016 * sin(a) ** 2 + 0.005 * sin(pi * v))
        + H * (0.047 + 0.057 * v - 0.029 * sin(a) ** 2 + 0.014 * cos(4 * a + 3 * v))
    )


patch("Velvet lining", lining, 44, 21, front, lambda u, v: (359 + 8 * u, 67 - 12 * v))
for v in (0.163, 0.251, 0.784):
    tube(lambda t: lining(t, v), 0.002, violet, 44)
for u in range(23):
    tube(
        lambda t: lining((u + 0.733 * t) / 23, 0.517 + 0.169 * sin(pi * t)),
        0.0016,
        lavender,
        8,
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
    lambda t, v: (388 + 5 * sin(tau * v), 112 - 16 * t),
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
    "Night tunic",
    bodice,
    67,
    34,
    rear,
    lambda u, v: (362 + 29 * cos(tau * u), 216 - 71 * v),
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
            "Cross harness", web, 41, 9, rear, lambda u, v: (375 + 9 * v, 221 + 14 * u)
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
for j in range(4):

    def cowl(u, v):
        a = u * tau
        r = 0.108 + 0.034 * j + 0.008 * sin(6 * a + j) + 0.04 * v + 0.014 * sin(v * pi)
        return pt(
            r * sin(a),
            r * cos(a) * 0.903 + 0.013,
            1.623
            - 0.031 * j
            - 0.076 * v
            + 0.066 * sin(a + 0.137 * j)
            - 0.057 * cos(a)
            + 0.01 * sin(8 * a + 4 * v),
        )

    patch(
        "Crossed stole",
        cowl,
        83,
        17,
        rear,
        lambda u, v: (328 + 31 * sin(tau * u), 126 + 24 * v + 5 * j),
    )
    tube(lambda u: cowl(u, 0.92), 0.0035, midnight, 82)
    if j == 3:
        tufts(lambda u: cowl(u, 0.967), 33, 0.0015, [violet, midnight, oak])


def shawl(u, v):
    return pt(
        0.237 - 0.474 * v + 0.031 * cos(pi * u),
        0.056 + 0.139 * sin(pi * v) + 0.043 * u + 0.012 * sin(6 * v + 9 * u),
        1.587 - 0.263 * v - 0.117 * u + 0.016 * cos(15 * v + 4 * u),
    )


patch("Violet stole", shawl, 29, 39, rear, lambda u, v: (267 + 21 * u, 163 + 74 * v))
for u in (0.046, 0.219, 0.943):
    tube(lambda v: shawl(u, v), 0.0031, violet if u > 0.06 else lavender, 42)
for j in range(13):
    bead(shawl(0.119, 0.067 + 0.071 * j), 0.0034, brass)
brush.bone = "Scarf"


def scarf(u, v):
    a = pi * u
    return pt(
        0.197 + 0.221 * v + 0.143 * cos(a) + 0.017 * sin(21 * u + 9 * v),
        0.051 - 0.236 * v - 0.177 * sin(a) - 0.024 * cos(18 * u + 12 * v),
        1.596
        - 0.066 * cos(a)
        - v * (1.004 + 0.061 * cos(14 * u) + 0.019 * sin(57 * u))
        - 0.022 * v * cos(a),
    )


silk = patch(
    "Night train",
    scarf,
    52,
    43,
    rear,
    lambda u, v: (267 + 29 * u + 29 * v, 159 + 143 * v),
)
tail = silk.vertex_groups.new(name="Twilight")
for point in silk.data.vertices:
    weight = smooth((point.index // 53 / 43 - 0.313) / 0.45)
    tail.add([point.index], weight, "REPLACE")
    silk.vertex_groups["Scarf"].add([point.index], 1 - weight, "REPLACE")
bpy.ops.object.select_all(action="DESELECT")
silk.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
brush.bone = "Twilight"
for i in range(12):
    u = 0.058 + 0.081 * i
    p = scarf(u, 0.857) - toward * 0.005
    ring(p, X * 0.016, Z * 0.022, 0.002, brass)
    bead(p, 0.0045, lavender)
tufts(lambda u: scarf(u, 1), 63, 0.0021, [oak, midnight, violet])
for j in range(6):
    u = j / 6 + 0.07
    tube(lambda t: scarf(u, 0.78 + 0.19 * t), 0.0022, violet, 14)
    p = scarf(u, 0.864) - toward * 0.002
    ring(p, X * 0.017, Z * 0.022, 0.0019, straw)
brush.bone = "Root"
oval(hip, 0.184 * X, 0.167 * Y, 0.146 * Z, reed[2], 23)
# Offset three cut layers so an opening never runs through to daylight.
for i in range(8):
    brush.bone = f"Rear drape.{i}"
    for j in range(3):

        def linen(u, v):
            a = tau * (i + 1.183 * (u - 0.5) - 0.21 * j - 0.271 * v) / 8
            r = (
                0.173
                + 0.011 * j
                + 0.155 * v
                + 0.014 * cos(13 * a + 3 * v)
                + 0.009 * cos(27 * a - 6 * v)
            )
            drop = (
                0.783
                - 0.093 * j
                + 0.043 * sin(5 * a + j)
                + 0.039 * cos(7 * a)
                + 0.013 * sin(71 * a)
                + 0.007 * cos(119 * a)
            )
            return pt(
                r * sin(a), -0.948 * r * cos(a), 1.112 - v * drop - 0.017 * cos(a * 2)
            )

        x, z = [(305, 439), (354, 342), (326, 266)][j]
        patch("Bias cloth", linen, 37, 22, rear, lambda u, v: (x + 24 * u, z + 68 * v))
        tufts(lambda u: linen(u, 1), 21, 0.0017, [straw, midnight, violet])
        if j == 2:
            tube(lambda t: linen(0.041, t), 0.0021, oak, 31)
            repair(lambda t: linen(0.432 + 0.17 * t, 0.617 + 0.164 * t), 6, X, straw)
brush.bone = "Tabard"


def sash(u, v):
    a = 0.207 + 0.719 * (u - 0.5) - 0.789 * v + 0.164 * sin(3 * v)
    r = 0.222 + 0.197 * v + 0.011 * cos(16 * u - 4 * v)
    return pt(
        r * sin(a),
        r * cos(a),
        1.109 - v * (0.573 + 0.127 * cos(5 * u) + 0.024 * cos(u * 26)),
    )


patch("Orchid sash", sash, 46, 37, rear, lambda u, v: (284 + 33 * u, 296 + 83 * v))
tufts(lambda u: sash(u, 1), 43, 0.0021, [oak, violet, lavender])
for v in (0.89, 0.957):
    tube(lambda u: sash(u, v), 0.0026, straw, 51)
for j in range(8):
    u = 0.056 + 0.124 * j
    p = sash(u, 0.746) + toward * 0.002
    tube(
        lambda t: p + pt(0.012 * sin(9 * t) * t, 0.003, 0.009 * cos(9 * t) * t),
        0.0018,
        straw,
        19,
    )
    bead(p, 0.0042, gilt)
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
    lambda u, v: (355 + 24 * cos(tau * u), 217 + 14 * v),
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
brush.bone = "Bottle"
p = pt(-0.183, 0.181, 0.917)


def gourd(u, v):
    a = tau * u
    w, h = at(
        v,
        [
            (0.004, -0.078),
            (0.061, -0.053),
            (0.074, -0.009),
            (0.061, 0.031),
            (0.027, 0.057),
            (0.018, 0.096),
            (0.023, 0.109),
        ],
    )
    return p + pt(w * cos(a), w * sin(a), h)


patch(
    "Water gourd",
    gourd,
    36,
    27,
    rear,
    lambda u, v: (397 + 16 * cos(tau * u), 314 - 32 * v),
)
for s in (-1, 1):
    for j in range(9):
        tube(
            lambda t: gourd(j / 9 + s * 0.247 * t, 0.019 + 0.783 * t),
            0.0025,
            reed[1],
            18,
        )
for v in (0.713, 0.873, 0.957):
    tube(lambda u: gourd(u, v), 0.0038, brass, 34)
bead(p + Z * 0.106, 0.02, oak)
for j in range(7):
    ring(
        p + pt(0.008 * j, -0.006 * j, 0.108 + 0.012 * j),
        X * 0.013 if j % 2 else Y * 0.013,
        Z * 0.017,
        0.0031,
        brass,
    )
brush.bone = "Satchel"


def case(u, v):
    a = tau * u
    return pt(
        0.134 + 0.083 * v + 0.048 * cos(a), 0.183 + 0.048 * sin(a), 1.105 - 0.244 * v
    )


patch(
    "Map pouch",
    case,
    28,
    18,
    front,
    lambda u, v: (427 + 8 * cos(tau * u) + 22 * v, 267 + 47 * v),
)
for v in (0.041, 0.213, 0.931):
    tube(lambda u: case(u, v), 0.0051, reed[1], 34)
for v in (0, 1):
    oval(
        pt(0.134 + 0.083 * v, 0.183, 1.105 - 0.244 * v),
        X * 0.049,
        Y * 0.049,
        Z * 0.004,
        oak,
    )
tube(lambda t: case(0.25, t), 0.0061, oak, 31)
ring(case(0.25, 0.244), X * 0.022, Z * 0.017, 0.0034, brass)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.067 * X, 0.067 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.064 + 0.014 * v + 0.006 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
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
    # when she drops to take a sample.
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
        arc(h, k, lambda u, v: 0.051 + 0.008 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (382 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (382 + 11 * sin(tau * u), 623 - 43 * v),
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
        lambda u, v: (458 + 7 * sin(v * tau), 190 + 45 * u),
    )
    oval(a, 0.073 * X, 0.073 * Y, 0.061 * Z, reed[1])
    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (456 + 6 * sin(tau * v), 188 + 31 * t),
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
            lambda u, v: (307 + 5 * cos(v * tau), 229 + 19 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.043 * X, 0.043 * Y, 0.052 * Z, skin, 16)
    patch(
        "Knotted wrist",
        arc(
            e,
            w,
            lambda t, v: 0.039
            + 0.006 * sin(t * 5)
            - 0.01 * t
            + 0.002 * sin(4 * tau * v + 5 * t),
            Y,
        ),
        24,
        31,
        front,
        lambda t, v: (474 + 4 * sin(v * tau) + 5 * t, 278 + 17 * t),
    )

    def cuff(u, v):
        return arc(e, w, lambda t, v: 0.054 + 0.005 * sin(26 * t + tau * v * 5), Y)(
            0.416 * u, v
        )

    patch(
        "Woven sleeve",
        cuff,
        16,
        33,
        front,
        lambda u, v: (463 + 6 * cos(v * tau), 226 + 19 * u),
    )
    tufts(lambda v: cuff(1, v), 17, 0.0018, [midnight, oak, straw])
    bracer = arc(e, w, lambda t, v: 0.037 + 0.004 * cos(44 * t + tau * v * 2), Y)
    for j in range(7):
        tube(
            lambda t: bracer(0.593 + j * 0.058 + 0.037 * cos(t * tau + 3 * j), t),
            0.005,
            [brass, oak, tin, reed[1], gilt, iron, brass][j],
            31,
        )
    brush.bone = "Hand." + s
    oval(w, X * 0.035, Y * 0.033, Z * 0.037, skin, 17)
    if sign == -1:
        oval(w.lerp(h, 0.671), X * 0.046, Y * 0.034, Z * 0.056, skin, 23)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s
            # The two forward staves converge into her palm. Index rides
            # over the fork, little finger hooks back under the pointer.
            spread = [0.032, 0.011, -0.009, -0.029][j]
            end = [0.052, 0.016, -0.017, -0.056][j]
            sweep = [2.851, 3.209, 2.749, 2.306][j]
            r = [0.0101, 0.0107, 0.00987, 0.00867][j]

            def bend(a, z):
                return pt(0.048 * cos(a), 0.048 * sin(a), z)

            joints = [
                pt(0.064, 0.006, spread - 0.008),
                pt(0.048, 0.023, spread),
                pt(0.029, 0.047, spread + 0.007),
                bend(0.527 * sweep, 0.562 * spread + 0.438 * end + 0.008),
                bend(0.82 * sweep, end + 0.003),
                pt(0.049 * cos(sweep), 0.046 * sin(sweep), end),
            ]

            def finger(t):
                i = min(int(t * 5), 4)
                u = t * 5 - i
                p, q, r0, k = [joints[min(5, max(0, n))] for n in range(i - 1, i + 3)]
                return (
                    hand
                    + q.lerp(r0, smooth(u))
                    + 0.5 * u * (1 - u) * ((r0 - p) * (1 - u) - (k - q) * u)
                )

            tube(
                finger,
                lambda t: r * (1.171 - 0.429 * t + 0.094 * cos(10 * pi * t)),
                skin,
                29,
            )
            for t in (0.181, 0.399, 0.608, 0.802, 1):
                bead(finger(t), r * (1.241 - 0.397 * t), skin)
            n = finger(0.943) - hand
            n.z = 0
            n.normalize()
            oval(
                finger(0.943) + n * 0.0083,
                n.cross(Z) * 0.006,
                n * 0.002,
                Z * 0.005,
                rose,
            )
        brush.bone = "Thumb.-1"

        def thumb(t):
            a = t * 2.583
            return hand + pt(0.056 * cos(a), -0.046 * sin(a), -0.017 + 0.069 * t)

    else:
        oval(w.lerp(h, 0.759), X * 0.031, Y * 0.046, Z * 0.061, skin, 19)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s

            def finger(t):
                return h + pt(
                    0.019 * sin(t * pi) - 0.019 * t + 0.006 * j,
                    0.027 - 0.019 * j + 0.012 * t - 0.005 * j * t,
                    0.004 - 0.107 * t + 0.006 * j * t + 0.01 * t * t,
                )

            tube(
                finger, lambda t: 0.0118 - 0.0041 * t + 0.00081 * cos(14 * t), skin, 18
            )
            for u in (0.341, 0.629, 1):
                bead(finger(u), 0.0118 - 0.0036 * u, skin)
            oval(finger(0.91) + X * 0.008, X * 0.002, Y * 0.006, Z * 0.006, rose)
            tube(
                lambda t: w.lerp(finger(0.161), t) + X * 0.017 * sin(t * pi),
                0.0038,
                skin,
                14,
            )
        brush.bone = "Thumb.1"

        def thumb(t):
            return h + pt(-0.023 * sin(t * pi), 0.018 + 0.032 * t, 0.027 - 0.067 * t)

    tube(thumb, lambda t: 0.016 - 0.005 * t, skin)
    bead(thumb(1), 0.011, skin)
# Bind three differently dressed lengths into one grip. Their ferrules
# define the support plane for the independent walking-stick plant.
brush.bone = "Implement"
feet = []
for i, (base, axis, length) in enumerate(staffs):
    foot = base - axis * ((base.z - 0.009 - 0.007 * i) / axis.z)
    feet.append(foot)
    tip = base + axis * length
    r0 = [0.018, 0.015, 0.013][i]

    def shaft(u, v):
        a = tau * v
        r = (
            r0
            + 0.002 * sin(9 * a + 26 * u)
            + 0.001 * cos(6 * a - 9 * u)
            + 0.003 * max(0, sin(47 * u)) ** 3
        )
        return foot.lerp(tip, u) + pt(
            0.007 * sin(16 * u + i) * sin(u * pi) + r * cos(a),
            0.003 * cos(17 * u) + r * sin(a),
            0,
        )

    patch(
        "Hazel",
        shaft,
        106,
        19,
        front,
        lambda u, v: (247 + 9 * u + 2 * cos(tau * v), 435 - 80 * u),
    )
    # Raised splinters and knots wind along the natural grain.
    for j in range(14):

        def grain(t):
            u = 0.025 + 0.954 * t
            a = j / 14 + 0.023 * sin(16 * t + j) + 0.014 * cos(38 * t - j)
            return shaft(u, a)

        tube(grain, lambda t: 0.00052 + 0.00082 * sin(t * pi) ** 2, reed[1 + j % 4], 58)
    for j in range(9):
        q = 0.08 + 0.096 * j + 0.024 * sin(j * 4 + i)
        a = j * 0.149
        tube(
            lambda t: shaft(q + 0.013 * sin(t * tau), a + 0.049 * cos(t * tau)),
            0.0014,
            reed[1],
            18,
        )
        bead(shaft(q, a), 0.0027, oak)
    oval(foot, X * r0, Y * r0, Z * 0.008, iron)
    for u in (0.014, 0.072, 0.219, 0.342, 0.507, 0.869, 0.96):
        for k in range(3):
            tube(
                lambda t: shaft(u + k * 0.004 + 0.001 * cos(t * tau), t),
                0.0036,
                reed[2] if k == 1 else brass,
                23,
            )
    if i == 0:

        def hook(t):
            a = t * pi * 1.182
            return tip + pt(
                0.073 - 0.073 * cos(a), 0.013 * sin(4 * t), 0.098 * sin(a) + 0.027 * t
            )

        for j in range(23):
            tube(
                lambda t: hook((j + t) / 23),
                lambda t: 0.024 - 0.009 * j / 23 + 0.0011 * cos(t * 6),
                reed[2 + j % 3],
                4,
            )
        bead(hook(1), 0.014, brass)
        for t in (0.071, 0.126, 0.526):
            bead(hook(t), 0.025, brass)
    elif i == 1:
        for s in (-1, 1):

            def twig(t):
                return tip + pt(0.054 * s * t, 0.008 * s * sin(7 * t), 0.102 * t)

            tube(twig, lambda t: 0.016 - 0.006 * t, oak)
            bead(twig(1), 0.0128, gilt)
        bead(tip, 0.021, brass)
    else:
        brush.grid(
            "Survey mark",
            lambda u, v: tip
            + pt(
                0.023 * (1 - v) * cos(tau * u),
                0.023 * (1 - v) * sin(tau * u),
                0.057 * v,
            ),
            13,
            7,
            tin,
        )
        ring(tip, X * 0.023, Y * 0.023, 0.0037, brass)
for j in range(7):
    ring(knot + pt(0.001 * j, 0, -0.009 * j), X * 0.027, Y * 0.027, 0.0053, reed[j % 3])
for j in range(2):
    brush.bone = "Violet pennon"

    def banner(u, v):
        return knot + pt(
            -0.057 * v
            - 0.119 * v * v
            + 0.031 * (u - 0.5)
            - 0.063 * j * v
            + 0.008 * sin(v * 18 + 4 * u),
            0.02 * v + 0.023 * sin(v * 10 + u) * v - 0.043 * j * v,
            -v * (0.423 - 0.079 * j + 0.028 * cos(u * 13)),
        )

    band = patch(
        "Way marker", banner, 14, 38, rear, lambda u, v: (262 + 6 * u, 143 + 63 * v)
    )
    base = band.vertex_groups.new(name="Frayed end")
    for v in band.data.vertices:
        weight = smooth((v.index // 15 / 38 - 0.329) / 0.404)
        base.add([v.index], weight, "REPLACE")
        band.vertex_groups["Violet pennon"].add([v.index], 1 - weight, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    band.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    brush.bone = "Frayed end"
    tufts(lambda u: banner(u, 1), 13, 0.0017, [violet, lavender, midnight])
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    stepdown = walk * sin(p) ** 2
    breath = float(name == "Idle") * sin(p * 2)
    # Find north, point up at a wandering star, look back to the caravan.
    scan = beat("Idle", 0.029, 0.211, 0.303, 0.514)
    lead = beat("Idle", 0.154, 0.422, 0.573, 0.872)
    turn = beat("Idle", 0.489, 0.736, 0.802, 0.973)
    # The crook rises in one arc. The guide takes a long step, lets the
    # crescent dip and catches the pennons before setting the foot down.
    warn = beat("Attack", 0, 0.177, 0.231, 0.378)
    hoist = beat("Attack", 0.107, 0.267, 0.364, 0.483)
    plant = beat("Attack", 0.224, 0.466, 0.709, 0.953)
    step = beat("Attack", 0.224, 0.338, 0.379, 0.466) + beat(
        "Attack", 0.709, 0.8, 0.834, 0.953
    )
    tip = beat("Attack", 0.244, 0.493, 0.573, 0.906)
    drive = beat("Attack", 0.34, 35 / 66, 35 / 66, 0.716)
    low = beat("Attack", 0.531, 0.642, 0.674, 0.857)
    catch = beat("Attack", 0.692, 0.801, 0.843, 0.977)
    recoil = beat("Hit", 0, 0.149, 0.207, 0.57)
    shield = beat("Hit", 0.116, 0.339, 0.482, 0.869)
    recover = beat("Hit", 0.41, 0.647, 0.73, 1)
    # Draw the constellation, hold the final point with an open palm.
    draw = beat("Victory", 0.037, 0.201, 0.687, 0.943)
    line = draw * sin(p * 2)
    raise_hand = beat("Victory", 0.281, 0.643)
    nod = beat("Victory", 0.621, 0.823, 0.9, 0.987)
    # Fold inward and take her weight through the planted sticks.
    grip = beat("Yield", 0.017, 0.368)
    settle = beat("Yield", 0.156, 0.433, 0.531, 0.837)
    sink = beat("Yield", 0.198, 0.751)
    bow = beat("Yield", 0.541, 0.977)
    shift = pt(
        0.036 * stride
        + 0.033 * scan
        + 0.04 * lead
        - 0.027 * turn
        + 0.039 * warn
        - 0.081 * hoist
        - 0.056 * tip
        + 0.046 * drive
        + 0.037 * low
        - 0.043 * catch
        + 0.102 * recoil
        - 0.069 * recover
        + 0.047 * line
        + 0.057 * raise_hand
        - 0.091 * grip
        + 0.036 * settle
        - 0.029 * sink,
        0.017 * stepdown
        - 0.031 * scan
        + 0.043 * lead
        - 0.031 * turn
        + 0.026 * warn
        - 0.079 * hoist
        + 0.156 * drive
        + 0.087 * plant
        + 0.046 * low
        - 0.079 * recoil
        + 0.046 * shield
        - 0.031 * draw
        + 0.041 * nod
        + 0.037 * grip
        - 0.038 * sink,
        0.008 * breath
        - 0.034 * stepdown
        + 0.012 * scan
        - 0.027 * lead
        - 0.043 * turn
        - 0.039 * warn
        - 0.091 * hoist
        - 0.054 * plant
        - 0.034 * drive
        - 0.079 * low
        - 0.044 * catch
        - 0.071 * shield
        - 0.028 * draw
        + 0.024 * raise_hand
        - 0.043 * nod
        - 0.067 * settle
        - 0.175 * sink
        - 0.027 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.167 * stride
        - 0.157 * scan
        - 0.211 * lead
        + 0.303 * turn
        - 0.199 * warn
        - 0.383 * hoist
        + 0.306 * drive
        + 0.219 * low
        - 0.143 * catch
        + 0.366 * recoil
        - 0.211 * recover
        - 0.17 * line
        - 0.202 * raise_hand
        + 0.206 * grip
        + 0.171 * sink
    )
    pitch = (
        0.024 * breath
        + 0.067 * stepdown
        - 0.089 * scan
        + 0.079 * lead
        + 0.137 * turn
        - 0.071 * warn
        + 0.138 * hoist
        + 0.232 * drive
        + 0.29 * low
        + 0.071 * catch
        - 0.237 * recoil
        + 0.274 * shield
        - 0.142 * draw
        - 0.073 * raise_hand
        + 0.186 * nod
        + 0.154 * grip
        + 0.149 * settle
        + 0.131 * sink
        + 0.231 * bow
    )
    lean = (
        0.068 * stride
        + 0.098 * scan
        + 0.121 * lead
        - 0.081 * turn
        + 0.12 * warn
        - 0.146 * hoist
        - 0.127 * tip
        + 0.071 * drive
        + 0.11 * low
        + 0.241 * recoil
        - 0.109 * recover
        + 0.164 * line
        + 0.117 * raise_hand
        - 0.094 * nod
        - 0.151 * grip
        - 0.066 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.671 * yaw
            + 0.196 * scan
            + 0.178 * lead
            - 0.949 * turn
            - 0.217 * warn
            - 0.537 * hoist
            - 0.357 * drive
            - 0.081 * low
            - 0.169 * recoil
            + 0.207 * recover
            + 0.312 * line
            + 0.203 * raise_hand
            - 0.571 * grip
            - 0.27 * bow,
        )
        @ Q(
            X,
            -0.731 * pitch
            + 0.023 * breath
            - 0.194 * scan
            - 0.161 * lead
            + 0.159 * turn
            + 0.079 * hoist
            + 0.168 * low
            + 0.176 * shield
            - 0.201 * draw
            - 0.117 * raise_hand
            + 0.244 * nod
            + 0.218 * grip
            + 0.311 * bow,
        )
        @ Q(
            Y,
            -0.619 * lean
            + 0.13 * scan
            - 0.191 * turn
            + 0.114 * warn
            - 0.112 * recoil
            + 0.091 * draw
            + 0.138 * bow,
        ),
    )
    drift = (
        0.034 * breath
        + 0.139 * stride
        - 0.071 * scan
        + 0.101 * lead
        - 0.146 * turn
        + 0.133 * warn
        - 0.241 * hoist
        + 0.276 * drive
        - 0.311 * low
        + 0.186 * catch
        + 0.221 * recoil
        - 0.256 * recover
        + 0.168 * line
        - 0.146 * raise_hand
        + 0.133 * nod
        + 0.116 * settle
        - 0.091 * bow
    )
    gather = (
        0.329 * hoist
        + 0.123 * drive
        + 0.098 * plant
        + 0.139 * low
        + 0.103 * stepdown
        + 0.141 * shield
        + 0.112 * settle
        + 0.09 * sink
    )
    for j in range(8):
        a = tau * j / 8
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.144 * stride * sin(a)
                + 0.251 * drift
                - 0.114 * plant
                - 0.114 * drive
                - 0.106 * low
                - 0.096 * recover
                - 0.193 * sink
                + 0.187 * cos(a) * sink
                - gather * (0.311 - 0.687 * cos(a)),
            )
            @ Q(
                Y,
                -0.049 * stride
                - sin(a)
                * (
                    0.083 * stepdown
                    + 0.168 * hoist
                    + 0.157 * plant
                    + 0.122 * shield
                    + 0.146 * draw
                    + 0.218 * sink
                ),
            ),
        )
    key(
        "Tabard",
        Q(
            X,
            0.32 * drift
            - gather
            - 0.139 * stepdown
            - 0.158 * plant
            - 0.193 * drive
            - 0.167 * low
            - 0.121 * recover
            - 0.29 * sink,
        )
        @ Q(
            Y,
            0.136 * stride
            + 0.086 * hoist
            + 0.152 * drive
            - 0.131 * low
            + 0.081 * draw
            - 0.147 * settle,
        ),
    )
    key(
        "Bottle",
        Q(
            X,
            0.768 * drift
            - 0.158 * stepdown
            - 0.161 * plant
            - 0.114 * drive
            - 0.128 * recover
            - 0.327 * sink,
        )
        @ Q(
            Y,
            -0.087 * stride
            + 0.138 * drive
            - 0.089 * low
            - 0.161 * recoil
            - 0.149 * settle,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.546 * drift
            - 0.142 * stepdown
            - 0.189 * plant
            - 0.13 * drive
            - 0.179 * recover
            - 0.36 * sink,
        )
        @ Q(Y, 0.044 * stride - 0.071 * drive + 0.113 * low + 0.111 * settle),
    )
    key(
        "Scarf",
        Q(
            X,
            -pitch
            + 0.261 * drift
            + 0.127 * stepdown
            + 0.129 * tip
            + 0.113 * recover
            + 0.128 * sink,
        )
        @ Q(Z, -0.469 * yaw - 0.111 * stride + 0.057 * bow),
    )
    key(
        "Twilight",
        Q(
            X,
            0.143 * walk * cos(p)
            - 0.094 * breath
            + 0.127 * hoist
            - 0.145 * drive
            + 0.273 * low
            - 0.113 * catch
            - 0.097 * shield
            + 0.169 * recover
            + 0.139 * line
            + 0.149 * nod
            + 0.218 * settle
            + 0.362 * sink,
        )
        @ Q(Y, -0.193 * drift - 0.163 * settle - 0.217 * sink),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.344 * plant, 0.069 * step) if s == "-1" else V())
            - shift
        )
        # Keep both links at their cut length as she rests on the staffs.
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
                0.091 * stride
                + 0.081 * scan
                + 0.241 * lead
                + 0.099 * turn
                + 0.144 * warn
                + 0.093 * hoist
                + 0.173 * tip
                - 0.047 * drive
                + 0.069 * low
                + 0.112 * catch
                + 0.117 * recoil
                - 0.212 * shield
                + 0.133 * recover
                + 0.193 * draw
                + 0.126 * line
                + 0.087 * raise_hand
                - 0.066 * nod
                - 0.231 * grip
                - 0.137 * settle
                - 0.048 * sink,
                -0.177 * stride
                + 0.067 * scan
                + 0.159 * lead
                + 0.137 * turn
                + 0.221 * warn
                + 0.219 * hoist
                - 0.097 * tip
                - 0.047 * drive
                + 0.148 * low
                + 0.122 * catch
                + 0.094 * recoil
                + 0.184 * shield
                + 0.144 * recover
                + 0.116 * draw
                + 0.097 * raise_hand
                + 0.199 * grip
                + 0.093 * settle
                + 0.017 * sink,
                0.034 * stride
                + 0.016 * breath
                + 0.174 * scan
                + 0.553 * lead
                + 0.139 * turn
                + 0.417 * warn
                + 0.187 * hoist
                + 0.117 * tip
                + 0.179 * drive
                + 0.107 * low
                + 0.149 * catch
                + 0.093 * recoil
                + 0.36 * shield
                + 0.116 * recover
                + 0.472 * draw
                + 0.096 * line
                + 0.341 * raise_hand
                + 0.421 * grip
                - 0.102 * settle
                - 0.061 * sink,
            )
            wrist = (
                Q(
                    Z,
                    -0.164 * stride
                    - 0.103 * scan
                    + 0.269 * lead
                    + 0.214 * turn
                    - 0.146 * warn
                    + 0.351 * hoist
                    - 0.148 * drive
                    + 0.279 * low
                    - 0.311 * shield
                    + 0.159 * draw
                    + 0.203 * line
                    + 0.262 * raise_hand
                    - 0.389 * grip,
                )
                @ Q(
                    X,
                    -0.213 * stride
                    - 0.347 * scan
                    - 1.602 * lead
                    - 0.351 * turn
                    - 1.212 * warn
                    - 0.605 * hoist
                    + 0.227 * drive
                    - 0.562 * low
                    - 0.236 * recoil
                    - 1.073 * shield
                    - 0.33 * recover
                    - 1.491 * draw
                    - 0.411 * line
                    - 0.984 * raise_hand
                    - 0.641 * grip,
                )
                @ Q(
                    Y,
                    -0.132 * stride
                    - 0.281 * scan
                    - 0.851 * lead
                    - 0.417 * warn
                    - 0.187 * tip
                    - 0.365 * drive
                    + 0.197 * shield
                    - 0.621 * draw
                    - 0.487 * raise_hand
                    + 1.22 * grip,
                )
            )
            guide = pt(0.688, -0.162, -0.671)
        else:
            # Solve the grip in world space. The lowest ferrule stays at
            # the salt surface until she raises all three. At the reach
            # limit reduce travel in the horizontal plane before height.
            orient = (
                Q(
                    Z,
                    0.097 * stride
                    - 0.119 * turn
                    - 0.083 * hoist
                    + 0.31 * tip
                    + 0.259 * drive
                    + 0.099 * low
                    + 0.199 * shield
                    - 0.129 * line
                    + 0.067 * sink,
                )
                @ Q(
                    X,
                    0.087 * stride
                    + 0.069 * scan
                    + 0.033 * lead
                    + 0.089 * turn
                    + 0.062 * warn
                    + 0.057 * hoist
                    + 1.141 * tip
                    + 0.194 * drive
                    + 0.114 * low
                    + 0.103 * catch
                    - 0.116 * recoil
                    + 0.189 * shield
                    + 0.16 * draw
                    + 0.117 * line
                    + 0.124 * grip
                    + 0.039 * sink,
                )
                @ Q(
                    Y,
                    0.013 * breath
                    - 0.019 * stride
                    + 0.021 * lead
                    + 0.041 * turn
                    + 0.023 * warn
                    + 0.114 * hoist
                    - 0.04 * tip
                    - 0.076 * drive
                    - 0.032 * low
                    - 0.018 * recoil
                    + 0.023 * shield
                    + 0.057 * draw
                    + 0.037 * line
                    + 0.026 * grip
                    + 0.234 * (1 - tip),
                )
            )
            carry = (
                0.095 * stepdown
                + 0.224 * hoist
                + 0.122 * warn
                + 0.121 * catch
                + 0.153 * shield
                + 0.096 * recover
                + 0.136 * draw
            )
            point = hand + pt(
                -0.031 * stride
                - 0.048 * lead
                - 0.118 * turn
                - 0.117 * warn
                - 0.182 * hoist
                - 0.144 * tip
                + 0.303 * drive
                + 0.085 * low
                - 0.096 * catch
                - 0.11 * recoil
                - 0.114 * shield
                - 0.04 * line
                - 0.123 * grip
                - 0.056 * (1 - tip),
                -0.096 * stride
                + 0.043 * lead
                - 0.076 * turn
                + 0.093 * warn
                + 0.057 * hoist
                + 0.21 * tip
                + 0.271 * drive
                + 0.116 * low
                + 0.093 * shield
                + 0.084 * draw
                + 0.081 * grip,
                0,
            )
            point.z = (
                max(
                    0.994 - 0.081 * low - 0.107 * sink,
                    0.011 - min((orient @ (p - hand)).z for p in feet),
                )
                + carry
            )
            wrist_world = point - orient @ (h - w)
            shoulder = hip + shift + spine @ (a - hip)
            delta = wrist_world - shoulder
            reach = (e - a).length + (w - e).length - 0.001
            delta.z = max(-reach + 0.001, min(reach - 0.001, delta.z))
            span = sqrt(reach**2 - delta.z**2)
            fac = min(1, span / max(0.001, sqrt(delta.x**2 + delta.y**2)))
            target = a + spine.inverted() @ V((fac * delta.x, fac * delta.y, delta.z))
            wrist = spine.inverted() @ orient
            guide = pt(-0.294, -0.429, -0.723)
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
            0.023 * breath
            + 0.036 * stride
            + 0.087 * scan
            + 0.122 * hoist
            + 0.131 * drive
            + 0.089 * recoil
            - 0.124 * recover
            + 0.091 * draw
            + 0.113 * grip
        )
        for j, d in enumerate(digits):
            spread = (
                (-0.291 + 0.148 * j) * (lead + warn + raise_hand) if s == "1" else 0
            )
            key(
                d + "." + s,
                Q(X, spread)
                @ Q(Y, curl * (0.517 + 0.19 * j) if s == "1" else 0)
                @ Q(Z, 0.312 * curl),
            )
        key("Thumb." + s, Q(X, -0.61 * curl))
    key("Implement")
    key(
        "Violet pennon",
        Q(
            X,
            0.31 * drift
            - 0.387 * tip
            - 0.309 * drive
            + 0.173 * low
            - 0.199 * shield
            - 0.169 * grip,
        )
        @ Q(
            Y,
            0.248 * stride
            + 0.148 * scan
            + 0.221 * turn
            + 0.277 * hoist
            + 0.197 * drive
            + 0.174 * recover
            + 0.129 * draw
            + 0.193 * settle,
        ),
    )
    key(
        "Frayed end",
        Q(
            X,
            0.162 * breath
            + 0.224 * walk * cos(p)
            - 0.184 * hoist
            + 0.234 * drive
            - 0.266 * low
            + 0.241 * catch
            - 0.147 * shield
            - 0.21 * draw
            + 0.139 * nod,
        )
        @ Q(Y, 0.446 * drift + 0.192 * tip + 0.147 * draw),
    )


bake(rig, (108, 38, 66, 18, 76, 58), pose)
