"""Sana Blot, signal flag washer. Fitted on her studio skeleton."""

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
assert len(body.data.vertices) == 27498
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Signal flag washer")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(2094)
front = paint("Quayside", folder / "march-concepts/sana_blot.webp")
rear = paint("Harbour", folder / "march-back-paintings/sana_blot-rear.webp")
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
    material("Wisps " + str(i), (0.023 * k, 0.012 * k, 0.009 * k))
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

cobalt = material("Cobalt", (0.018, 0.027, 0.071))
lac = material("Saltire red", (0.221, 0.039, 0.027))
flax = material("Ship canvas", (0.316, 0.219, 0.141))
maroon = material("Walnut", (0.097, 0.024, 0.016))
rope = pt(-0.101, 0.381, 1.041)
arms = {}
for s in (-1, 1):
    h = rope + 0.099 * X * s
    arms[str(s)] = (
        pt(0.178 * s, 0.01, 1.467),
        pt(0.242 * s - 0.018, 0.135, 1.238),
        h + pt(0.029 * s, -0.046, 0.043),
        h,
    )
handles = {"-1": X, "1": X}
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


place("Implement", rope - X * 0.099, rope + X * 0.099, "Hand.-1")
for j in range(4):
    p = rope - Z * 0.19 * j
    place(f"Flag.{j}", p, p - Z * 0.19, "Implement" if not j else f"Flag.{j-1}")
place("Sponge", pt(0.179, 0.139, 1.058), pt(0.239, 0.228, 0.781), "Root")
place("Ties", pt(-0.012, -0.195, 1.121), pt(-0.039, -0.287, 0.68), "Root")
place("Bandana", pt(-0.076, -0.093, 1.734), pt(-0.132, -0.161, 1.546), "Head")
place("Front apron", pt(-0.019, 0.202, 1.096), pt(0.028, 0.322, 0.477), "Root")
place("Back apron", pt(0.033, -0.203, 1.083), pt(0.041, -0.274, 0.519), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.197 * sin(a), -0.172 * cos(a), 1.102)
    place(f"Rear drape.{j}", p, p - Z * 0.739, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before angling her jaw towards the cliffs.
view = Q(Z, 0.428) @ Q(Y, 0.037) @ Q(X, -0.207)
origin = pivot + pt(0.016, 0.08, 0.019)


# Sana Blot watches the harbour through slightly hooded lids.
# Reproject the iris and catchlight onto the curved corneal surface
# before cropping each to the almond-shaped aperture.
def look(measured, gaze, opening):
    lash = bpy.data.materials["Lash charcoal"]
    iris = bpy.data.materials["Hazel"]
    light = bpy.data.materials["Catchlight"]
    white = bpy.data.materials["Warm sclera"]
    iris.diffuse_color = (0.043, 0.022, 0.01, 1)
    lash.diffuse_color = (0.005, 0.003, 0.002, 1)
    light.diffuse_color = (0.653, 0.531, 0.408, 1)
    for mat in (iris, lash, white):
        mat.roughness = 0.91
    white.diffuse_color = (0.281, 0.214, 0.16, 1)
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
            (0.00386, 0.00061, lash),
            (0.00048, 0.00086, light),
        ]:

            def disk(u, v):
                x = (
                    gaze
                    - 0.019 * s
                    + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
                )
                z = r * v * sin(tau * u) + (0.00179 if mat == light else 0.00046)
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
    "sana_blot",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.41,
    False,
    0.59,
    0.00424,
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
    target = V((296 + 3 * q, 660 - 71 - 7 * q))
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
    return skin_uv[rim[round(u * 14)]].lerp(V((301 + 8 * u, 660 - 45)), v)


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
        return painted(src.lerp(V((295 + 1.5 * v, 660 - 66 + 2 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.087 * s, 0.01 - 0.017 * s, -0.011)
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
            rng.choice(wisps + reed[:2]),
            14,
        )

    # Rim and concha are visible edge-on over the cheek in profile.
    ring(ear + X * s * 0.012, Y * 0.015, Z * 0.024, 0.0031, skin)
    oval(ear + X * s * 0.013, 0.002 * X, 0.011 * Y, 0.019 * Z, shadow)
    ring(ear + X * s * 0.015, Y * 0.008, Z * 0.014, 0.0022, skin)
    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)
    ring(ear + toward * 0.008 - Z * 0.024, 0.008 * X, 0.012 * Z, 0.0013, brass)
    bead(ear + pt(0, 0.008, -0.037), 0.0047, pearl)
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
    dab([0, -0.009], 0.079, 0.106, [0.318, 0.166, 0.121], 0.94)
    dab([0.006, 0.041], 0.039, 0.033, [0.349, 0.208, 0.161], 0.73)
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
        dab(point(cheek) - [0, 0.011], 0.028, 0.016, [0.389, 0.112, 0.095], 0.41)
        dab(point(cheek) + [0.001, 0.002], 0.016, 0.006, [0.389, 0.229, 0.151], 0.48)
        dab(point(c), 0.007, 0.0041, [0.089, 0.039, 0.025], 0.64)
        dab(point(c) + [0, 0.011], 0.006, 0.014, [0.176, 0.073, 0.041], 0.47)
        dab(point(d), 0.009, 0.006, [0.089, 0.039, 0.022], 0.71)
    dab(point(5), 0.005, 0.014, [0.436, 0.216, 0.147], 0.58)
    dab(point(1), 0.009, 0.006, [0.407, 0.176, 0.116], 0.61)
    dab(point(2), 0.015, 0.005, [0.098, 0.043, 0.037], 0.69)
    dab(point(0), 0.021, 0.0047, [0.163, 0.044, 0.037], 0.97)
    dab(point(17), 0.017, 0.0048, [0.339, 0.084, 0.067], 0.88)
    dab(point(18), 0.014, 0.004, [0.099, 0.037, 0.028], 0.76)
    dab(point(152) + [0, 0.011], 0.019, 0.009, [0.361, 0.203, 0.137], 0.59)
    # Sparse freckles across the nose and upper cheeks.
    noise = np.random.default_rng(868)
    for j in range(71):
        p = noise.normal(0, 0.028), noise.normal(-0.02, 0.006)
        dab(p, 0.00079, 0.00064, [0.071, 0.027, 0.017], noise.uniform(0.12, 0.44))
    grain = noise.normal(0, 0.005, (n, n, 1))
    rgba = np.ones((n, n, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(color + grain, 0, 1) ** (1 / 2.2)
    img = bpy.data.images.new("Quay light", width=n, height=n, alpha=False)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    mat = material("Sea air", (0.216, 0.113, 0.082))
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


cap = pt(0.001, -0.017, 1.732)
oval(cap, X * 0.096, Y * 0.108, Z * 0.109, wisps[1], 31)
bun = pt(-0.078, -0.099, 1.794)
oval(bun, X * 0.083, Y * 0.069, Z * 0.078, wisps[1], 22)
for j in range(55):
    a = tau * j / 55
    phase = rng.uniform(0, tau)

    def knot(t):
        b = t * tau
        return (
            bun
            + pt(0.081 * cos(b) * sin(a), 0.07 * cos(b) * cos(a), 0.077 * sin(b))
            + pt(
                0.015 * sin(21 * t + j),
                0.013 * cos(19 * t + j),
                0.017 * cos(13 * t + phase),
            )
        )

    tube(knot, 0.0056, rng.choice(wisps[:3]), 26)
    tube(lambda t: knot(t) + Z * 0.005, 0.0015, rng.choice(wisps + reed[:2]), 27)
for j in range(56):
    a = tau * j / 56

    def lock(t):
        b = t * (1.737 + 0.621 * cos(a) + 0.147 * sin(9 * a))
        return (
            cap
            + pt(0.106 * sin(b) * sin(a), -0.116 * sin(b) * cos(a), 0.115 * cos(b))
            + pt(
                0.012 * sin(17 * t + j),
                0.011 * sin(14 * t + j),
                0.011 * cos(21 * t + j),
            )
        )

    tube(lock, lambda t: 0.011 - 0.0106 * t**3, rng.choice(wisps[:3]), 31)
    tube(
        lambda t: lock(t) + pt(0.003, 0.003, 0.009),
        lambda t: 0.0022 - 0.00194 * t,
        rng.choice(wisps + reed[:2]),
        27,
    )
for j in range(19):

    def ringlet(t):
        return pt(
            -0.041 - 0.046 * sin(2.13 * t) + 0.012 * sin(t * 14 + j * 0.113),
            0.081 - 0.078 * t + 0.009 * cos(13 * t + j * 0.219),
            1.805 - 0.159 * t + 0.014 * sin(14 * t + j * 0.117),
        )

    tube(ringlet, lambda t: 0.0021 - 0.0019 * t, rng.choice(wisps), 28)
for s in (-1, 1):
    for j in range(18):
        a = rng.random()

        def fly(t):
            return pt(
                0.019
                + s * (0.084 + 0.022 * a) * sin(t * 2.26)
                + 0.012 * sin(18 * t + j),
                0.078 - 0.103 * t + 0.017 * sin(t * 15 + j),
                1.82 - 0.174 * t + 0.019 * cos(18 * t + j),
            )

        tube(fly, lambda t: 0.0037 - 0.0033 * t, rng.choice(wisps), 34)


# The diagonal head wrap sits behind the curl line. Double back the
# selvedge into the tuck at the nape.
def band(u, v):
    a = tau * u
    r = 0.133 + 0.005 * sin(8 * a + 8 * v) + 0.006 * sin(pi * v)
    return cap + Q(Y, -0.234) @ Q(X, -0.736) @ pt(
        r * sin(a), r * cos(a), 0.012 + 0.059 * (v - 0.5) + 0.011 * sin(a * 3)
    )


patch(
    "Head wrap",
    band,
    79,
    16,
    front,
    lambda u, v: (258 + 4 * sin(tau * u) + 5 * v, 49 + 5 * cos(tau * u)),
)
for v in (0.081, 0.262, 0.913):
    tube(lambda u: band(u, v), 0.003, flax, 79)
brush.bone = "Bandana"
for s in (-1, 1):

    def end(u, v):
        return pt(
            -0.069 - 0.063 * v + 0.057 * (u - 0.5) - 0.027 * s * v,
            -0.093 - 0.069 * v + 0.015 * cos(u * 8 + v * 5),
            1.733 - v * (0.214 + 0.037 * s + 0.014 * cos(7 * u)),
        )

    patch("Scarf knot", end, 16, 24, front, lambda u, v: (251 + 6 * u, 51 + 6 * v))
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
    lambda t, v: (294 + 6 * sin(tau * v), 118 - 27 * t),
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
    return pt((0.923 * w + r) * cos(a), (0.898 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (287 + 11 * cos(tau * u), 195 - 46 * v),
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

        def strap(u, v):
            a = (0.25 if s == 1 else 0.75) + k * (
                0.117 - (0.113 if s == 1 else 0.229) * v + 0.044 * (u - 0.5)
            )
            return bodice(a, 0.967 - 0.894 * v) + pt(
                0, s * (0.007 + 0.017 * v + 0.004 * k), 0.006 * (1 - v)
            )

        patch(
            "Sailcloth braces",
            strap,
            13,
            38,
            rear,
            lambda u, v: (309 + 7 * u, 163 + 11 * v),
        )
        for u in (0.011, 0.984):
            tube(lambda t: strap(u, t), 0.0037, hemp, 37)
        for j in range(8):
            bead(strap(0.137, 0.123 + 0.089 * j), 0.0032, brass)
    p = strap(0.5, 0.479)
    if s == 1:
        ring(p, 0.021 * X, 0.022 * Z, 0.0032, brass)
        bead(p, 0.0062, gilt)
for j in range(2):

    def tie(u, v):
        a = tau * u
        r = 0.073 + 0.018 * j + 0.037 * v + 0.008 * sin(11 * a + v)
        return pt(
            r * sin(a),
            r * cos(a) + 0.016,
            1.566 - 0.023 * j - 0.037 * v - 0.058 * cos(a) + 0.005 * cos(14 * a),
        )

    patch(
        "Gathered neck",
        tie,
        68,
        12,
        rear,
        lambda u, v: (302 + 6 * cos(tau * u), 135 + 7 * v),
    )
    tube(lambda t: tie(t, 0.911), 0.003, reed[1], 67)
brush.bone = "Root"
oval(hip, 0.201 * X, 0.169 * Y, 0.137 * Z, reed[1], 24)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(3):

        def layer(u, v):
            a = tau * (j + 1.203 * (u - 0.5) - 0.146 * k - 0.187 * v) / 8
            r = (
                0.18
                + 0.024 * k
                + 0.195 * v
                + 0.018 * cos(19 * a - 4 * v)
                + 0.009 * cos(31 * a + 8 * v)
            )
            height = (
                0.814
                - 0.091 * k
                + 0.042 * sin(3 * a + k)
                + 0.021 * cos(9 * a)
                + 0.013 * cos(61 * a)
            )
            return pt(r * sin(a), -0.891 * r * cos(a), 1.119 - v * height)

        x, y, l = [(317, 473, 61), (355, 421, 68), (291, 397, 77)][k]
        patch("Salt wrung", layer, 30, 25, rear, lambda u, v: (x + 28 * u, y + l * v))
        tufts(lambda t: layer(t, 1), 14, 0.0013, [reed[1], hemp, oak])
        tube(lambda t: layer(t, 0.984), 0.0027, reed[2], 32)
for s in (-1, 1):
    brush.bone = "Front apron" if s > 0 else "Back apron"

    def apron(u, v):
        a = 2.723 * (u - 0.5) + 0.191 * sin(5 * v)
        r = (
            0.262
            + 0.139 * v
            + 0.011 * sin(23 * u - 5 * v)
            + 0.019 * sin(16 * u + 7 * v)
        )
        return pt(
            0.989 * r * sin(a),
            s * 0.947 * r * cos(a),
            1.083
            - v
            * (0.518 + 0.067 * cos(a * 2) + 0.039 * sin(7 * u) + 0.018 * sin(31 * u)),
        )

    patch(
        "Stained apron",
        apron,
        58,
        34,
        front,
        lambda u, v: (266 + 73 * u, 292 + 179 * v),
    )
    tufts(lambda t: apron(t, 1), 44, 0.0017, [hemp, reed[1], cream])
    repair(lambda t: apron(0.183 + 0.121 * t, 0.653 + 0.134 * t), 8, X, reed[3])
    for j in range(3):
        tube(
            lambda t: apron(t, 0.101 + j * 0.061 + 0.193 * cos(3 * t - 1.5)),
            0.0033,
            hemp,
            53,
        )
brush.bone = "Root"
for j in range(3):

    def belt(u, v):
        a = tau * u
        return pt(
            0.232 * sin(a),
            0.216 * cos(a),
            1.061 + 0.032 * j + 0.046 * v + 0.021 * sin(3 * a + j),
        )

    patch(
        "Braided waist",
        belt,
        61,
        9,
        rear,
        lambda u, v: (309 + 23 * sin(tau * u), 221 + 11 * v),
    )
    tube(lambda t: belt(t, 0.013), 0.0041, reed[2], 59)
brush.bone = "Ties"
for j in (-1, 1):

    def sash(u, v):
        return pt(
            0.069 * (u - 0.5) + 0.077 * j * v,
            -0.237 - 0.129 * v + 0.025 * cos(u * 7 + v * 4),
            1.119 - v * (0.463 + 0.067 * j + 0.018 * cos(9 * u)),
        )

    patch("Rust sash", sash, 18, 29, rear, lambda u, v: (321 + 16 * u, 258 + 94 * v))
    tufts(lambda u: sash(u, 1), 24, 0.0016, [maroon, oak, lac])
for j in range(3):
    ring(pt(0.001, -0.248, 1.111 - 0.023 * j), X * 0.056, Y * 0.03, 0.016, maroon)
brush.bone = "Sponge"
for i in range(3):
    ring(
        pt(0.181 + i * 0.011, 0.148 + 0.033 * i, 1.054 - 0.05 * i),
        X * 0.029,
        Z * 0.043,
        0.0045,
        tin,
    )
tube(lambda t: pt(0.204 + 0.03 * t, 0.217 + 0.021 * t, 0.932 - 0.14 * t), 0.0042, oak)
p = pt(0.239, 0.247, 0.796)
oval(p, X * 0.061, Y * 0.052, Z * 0.067, straw, 19)
for j in range(86):
    a = rng.random() * tau
    b = rng.random() * pi
    d = pt(0.057 * cos(a) * sin(b), 0.051 * sin(a) * sin(b), 0.062 * cos(b))
    bead(p + d, rng.uniform(0.005, 0.012), rng.choice([hemp, straw, reed[4]]))
    bead(p + d * 1.108, 0.0041, reed[1])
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
    # when she kneels to rinse the flag.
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
        lambda u, v: (399 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (409 + 11 * sin(tau * u), 613 - 37 * v),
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
        "Flag blue",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (398 + 9 * cos(tau * v), 158 + 56 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.065, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (394 + 9 * cos(tau * v), 162 + 24 * t),
    )
    oval(a, 0.079 * X, 0.079 * Y, 0.067 * Z, hemp)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Cobalt roll",
            gather,
            12,
            42,
            rear,
            lambda u, v: (415 + 8 * sin(tau * v), 181 + 18 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, cobalt, 44)
    brush.bone = "Forearm." + s
    oval(e, 0.066 * X, 0.065 * Y, 0.07 * Z, cobalt, 17)
    arm = arc(
        e,
        w,
        lambda u, v: 0.047
        - 0.019 * u
        + 0.007 * sin(pi * u)
        + 0.002 * cos(13 * u + tau * v * 4),
        Y,
    )
    patch(
        "Forearm",
        arm,
        29,
        31,
        front,
        lambda u, v: (269 - 39 * u + 3 * cos(v * tau), 239 + 44 * u),
    )
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.217 * u, v),
        11,
        39,
        front,
        lambda u, v: (286 + 8 * cos(tau * v), 215 + 14 * u),
    )
    for j in range(2):
        tube(
            lambda t: cuff(0.076 + j * 0.113 + 0.04 * sin(18 * t + j), t),
            0.009,
            hemp,
            38,
        )
    tufts(lambda v: cuff(0.188, v), 19, 0.001, [cream, hemp, reed[2]])
    brush.bone = "Hand." + s
    oval(w, X * 0.033, Y * 0.033, Z * 0.033, skin)
    oval(h + pt(0.005 * side, -0.017, 0.022), 0.047 * X, 0.032 * Y, 0.039 * Z, skin, 21)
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
            finger, lambda t: r * (1.19 - 0.41 * t + 0.063 * cos(8 * pi * t)), skin, 25
        )
        for t in (0.193, 0.418, 0.611, 0.786, 1):
            bead(finger(t), r * (1.196 - 0.377 * t), skin)
        oval(
            finger(0.871) + pt(0, 0.006, -0.004), X * 0.006, Y * 0.002, Z * 0.005, rose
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
brush.bone = "Implement"
tube(
    lambda t: rope + pt(0.287 * (t - 0.5), 0.002 * sin(t * 37), 0.006 * sin(9 * t)),
    0.021,
    maroon,
    25,
)
tube(
    lambda t: rope + pt(0.287 * (t - 0.5), 0.019 * cos(t * 17), 0.019 * sin(t * 17)),
    0.005,
    hemp,
    39,
)


# Cloth is gathered at the washing line. The four joints overlap
# through the bends, so the stitched diagonal retains an unbroken edge.
def flex(obj, n, m):
    groups = [obj.vertex_groups["Flag.0"]] + [
        obj.vertex_groups.new(name=f"Flag.{i}") for i in range(1, 4)
    ]
    for v in obj.data.vertices:
        f = min(3, max(0, 4 * (v.index // (n + 1)) / m - 0.5))
        i = min(2, int(f))
        groups[0].add([v.index], 0, "REPLACE")
        groups[i].add([v.index], 1 - (f - i), "REPLACE")
        groups[i + 1].add([v.index], f - i, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()


brush.bone = "Flag.0"


def flag(u, v):
    w = 0.257 + 0.278 * smooth(1.413 * v) + 0.029 * sin(7 * v)
    return rope + pt(
        w * (u - 0.5) + 0.019 * sin(7 * v) * v,
        0.014 * sin(11 * pi * u - 4 * v) + 0.029 * sin(6 * pi * u + 8 * v) * v,
        -0.011 - v * (0.738 + 0.014 * sin(19 * u) + 0.014 * cos(49 * u)),
    )


flex(
    patch("Storm flag", flag, 62, 62, front, lambda u, v: (531 + 81 * u, 73 + 106 * v)),
    62,
    62,
)
for i in (-1, 1):

    def seam(u, v):
        t = (0.067 if i == 1 else 0.933) + i * v * 0.866 + 0.137 * (u - 0.5)
        return flag(t, v) + toward * (0.0031 + 0.001 * i)

    flex(
        patch(
            "Hand pieced saltire",
            seam,
            13,
            48,
            front,
            lambda u, v: (169 + 8 * u, 386 + 26 * v),
        ),
        13,
        48,
    )

    def edge(u, v):
        return flag(0.012 + 0.979 * (i == 1) + 0.019 * (u - 0.5), v) + toward * 0.003

    flex(brush.grid("Faded edge", edge, 6, 46, maroon), 6, 46)
brush.bone = "Flag.3"
tufts(lambda t: flag(t, 1), 57, 0.0016, [maroon, lac, hemp, flax])
tube(lambda t: flag(t, 0.983), 0.003, maroon, 63)
finish(body, rig, None)
# Gather the heavy skirt as the knees bend. Sample only its hem vertices
# so the lowest thread stays above the floor during the recovery.
hem = {f"Rear drape.{j}": [] for j in range(8)}
for v in body.data.vertices:
    if v.co.z > 0.353 or not v.groups:
        continue
    group = body.vertex_groups[v.groups[0].group].name
    if group in hem:
        hem[group].append(v.co.copy() - rig.data.bones[group].head_local)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    heel = stride**2
    breath = float(name == "Idle") * sin(2 * p)
    # Wring the heading in both fists, then check the faded stripe.
    wash = beat("Idle", 0.039, 0.176, 0.398, 0.613)
    twist = wash * sin(p * 3)
    read = beat("Idle", 0.338, 0.592, 0.67, 0.851)
    search = beat("Idle", 0.619, 0.797, 0.863, 0.985)
    # A low sweep winds up into a full forward cast. The wet corners
    # follow the heading at four distinct phases.
    dip = beat("Attack", 0, 0.139, 0.219, 0.397)
    wind = beat("Attack", 0.082, 0.267, 0.314, 0.486)
    plant = beat("Attack", 0.219, 0.496, 0.7, 0.961)
    step = beat("Attack", 0.219, 0.318, 0.386, 0.496) + beat(
        "Attack", 0.7, 0.766, 0.846, 0.961
    )
    pull = beat("Attack", 0.217, 0.376, 0.417, 0.597)
    cast = beat("Attack", 0.318, 0.491, 0.556, 0.717)
    drive = beat("Attack", 0.396, 34 / 64, 34 / 64, 0.684)
    trail = beat("Attack", 0.523, 0.632, 0.693, 0.813)
    catch = beat("Attack", 0.684, 0.787, 0.837, 0.966)
    recoil = beat("Hit", 0, 0.143, 0.212, 0.584)
    shield = beat("Hit", 0.074, 0.317, 0.477, 0.864)
    restore = beat("Hit", 0.419, 0.651, 0.702, 0.978)
    # Send two short signals to the quay, hold the last at chest height.
    hoist = beat("Victory", 0.031, 0.273, 0.699, 0.931)
    port = beat("Victory", 0.142, 0.322, 0.342, 0.508)
    starboard = beat("Victory", 0.383, 0.534, 0.572, 0.715)
    last = beat("Victory", 0.659, 0.921)
    # Sink and gather the hem beside one knee.
    gather = beat("Yield", 0.026, 0.317)
    stagger = beat("Yield", 0.107, 0.303, 0.436, 0.701)
    sink = beat("Yield", 0.201, 0.763)
    bow = beat("Yield", 0.563, 0.977)
    shift = pt(
        0.041 * stride
        - 0.039 * wash
        + 0.029 * twist
        + 0.044 * read
        - 0.053 * search
        + 0.053 * dip
        - 0.074 * wind
        + 0.082 * pull
        - 0.032 * plant
        + 0.038 * drive
        + 0.109 * trail
        - 0.069 * catch
        + 0.117 * recoil
        - 0.066 * restore
        + 0.038 * hoist
        - 0.142 * port
        + 0.063 * starboard
        - 0.043 * last
        - 0.081 * gather
        + 0.067 * stagger
        - 0.04 * sink,
        0.019 * heel
        + 0.026 * wash
        - 0.021 * read
        - 0.038 * search
        + 0.046 * dip
        - 0.085 * wind
        + 0.169 * plant
        + 0.144 * drive
        + 0.081 * trail
        - 0.058 * recoil
        + 0.033 * shield
        + 0.041 * restore
        - 0.052 * hoist
        + 0.039 * port
        + 0.046 * starboard
        - 0.023 * last
        + 0.036 * gather
        - 0.048 * sink
        + 0.039 * bow,
        0.009 * breath
        - 0.033 * heel
        - 0.037 * wash
        + 0.017 * twist
        - 0.031 * read
        + 0.008 * search
        - 0.034 * dip
        - 0.069 * wind
        - 0.044 * plant
        - 0.054 * drive
        - 0.056 * trail
        - 0.043 * catch
        - 0.04 * recoil
        - 0.081 * shield
        + 0.014 * hoist
        - 0.035 * port
        - 0.046 * starboard
        - 0.017 * last
        - 0.037 * gather
        - 0.049 * stagger
        - 0.143 * sink
        - 0.029 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        -0.079
        + 0.174 * stride
        - 0.131 * wash
        + 0.098 * twist
        + 0.239 * read
        - 0.316 * search
        + 0.229 * dip
        - 0.437 * wind
        + 0.138 * pull
        + 0.166 * drive
        + 0.419 * trail
        - 0.263 * catch
        + 0.481 * recoil
        - 0.231 * shield
        - 0.097 * restore
        + 0.161 * hoist
        - 0.493 * port
        + 0.388 * starboard
        - 0.298 * last
        - 0.317 * gather
        + 0.193 * stagger
        - 0.098 * bow
    )
    pitch = (
        0.021 * breath
        + 0.067 * heel
        + 0.126 * wash
        + 0.093 * read
        - 0.113 * search
        + 0.207 * dip
        - 0.161 * wind
        - 0.079 * pull
        + 0.284 * drive
        + 0.283 * trail
        + 0.043 * catch
        - 0.184 * recoil
        + 0.244 * shield
        - 0.137 * hoist
        + 0.141 * port
        + 0.087 * starboard
        - 0.06 * last
        + 0.123 * gather
        + 0.172 * stagger
        + 0.224 * sink
        + 0.241 * bow
    )
    lean = (
        0.046 * stride
        - 0.092 * wash
        + 0.058 * twist
        + 0.137 * read
        - 0.117 * search
        + 0.141 * dip
        - 0.181 * wind
        + 0.159 * pull
        - 0.098 * drive
        + 0.17 * trail
        - 0.168 * catch
        + 0.184 * recoil
        - 0.113 * restore
        + 0.063 * hoist
        - 0.183 * port
        + 0.186 * starboard
        - 0.117 * last
        - 0.123 * gather
        + 0.123 * stagger
        + 0.067 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.763 * yaw
            - 0.341 * walk
            - 0.616 * wash
            + 0.143 * twist
            - 0.387 * read
            - 0.968 * search
            - 0.351 * dip
            - 0.462 * wind
            - 0.246 * cast
            - 0.336 * drive
            - 0.144 * trail
            + 0.129 * recoil
            - 0.481 * shield
            - 0.313 * hoist
            - 0.211 * port
            + 0.289 * starboard
            + 0.124 * last
            - 0.649 * gather
            + 0.171 * stagger
            + 0.195 * bow,
        )
        @ Q(
            X,
            -0.66 * pitch
            + 0.016 * breath
            + 0.114 * walk
            + 0.514 * wash
            + 0.376 * read
            - 0.139 * search
            + 0.223 * dip
            + 0.137 * wind
            + 0.289 * drive
            + 0.316 * trail
            - 0.189 * recoil
            + 0.482 * shield
            - 0.213 * hoist
            + 0.091 * port
            + 0.133 * starboard
            + 0.247 * last
            + 0.261 * gather
            - 0.122 * stagger
            + 0.326 * bow,
        )
        @ Q(
            Y,
            -0.619 * lean
            + 0.118 * read
            - 0.161 * search
            + 0.147 * pull
            + 0.17 * shield
            - 0.111 * port
            + 0.112 * starboard
            + 0.144 * bow,
        ),
    )
    drift = (
        0.042 * breath
        + 0.143 * stride
        - 0.14 * twist
        + 0.119 * read
        - 0.133 * search
        + 0.141 * dip
        - 0.176 * wind
        + 0.259 * pull
        - 0.228 * drive
        + 0.249 * trail
        - 0.169 * catch
        + 0.189 * recoil
        - 0.243 * shield
        + 0.137 * restore
        + 0.197 * port
        - 0.216 * starboard
        + 0.151 * last
        + 0.131 * stagger
        - 0.109 * bow
    )
    for j in range(8):
        a = tau * j / 8
        q = Q(
            X,
            0.159 * stride * sin(a)
            + 0.241 * drift
            - 0.103 * plant
            - 0.131 * drive
            - 0.123 * trail
            - 0.148 * sink
            + 0.136 * cos(a) * sink,
        ) @ Q(
            Y,
            -0.041 * stride
            - sin(a)
            * (
                0.088 * heel
                + 0.132 * wind
                + 0.193 * plant
                + 0.121 * shield
                + 0.217 * sink
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.014 - height))
    key(
        "Sponge",
        Q(
            X,
            0.672 * drift
            - 0.134 * heel
            - 0.164 * plant
            - 0.128 * drive
            - 0.237 * trail
            - 0.239 * sink,
        )
        @ Q(Y, -0.169 * stride - 0.168 * drive - 0.17 * stagger),
    )
    key(
        "Ties",
        Q(
            X,
            0.472 * drift + 0.123 * heel + 0.143 * plant + 0.177 * drive + 0.271 * sink,
        )
        @ Q(Y, 0.071 * stride + 0.167 * drive + 0.19 * sink),
    )
    key(
        "Bandana",
        Q(
            X,
            0.27 * drift
            + 0.103 * stride
            + 0.171 * trail
            + 0.166 * shield
            + 0.182 * sink,
        )
        @ Q(Y, -0.36 * yaw + 0.142 * stagger),
    )
    for i, n in enumerate(("Front apron", "Back apron")):
        key(
            n,
            Q(
                X,
                0.347 * drift
                + (1 - 2 * i)
                * (
                    -0.156 * heel
                    - 0.198 * plant
                    - 0.174 * drive
                    - 0.149 * trail
                    - 0.173 * shield
                    - 0.309 * sink
                ),
            )
            @ Q(
                Y,
                0.111 * stride
                - 0.121 * wind
                + 0.114 * cast
                - 0.164 * catch
                + 0.142 * last,
            ),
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
    orient = (
        Q(
            Z,
            0.131 * stride
            + 0.067 * twist
            + 0.172 * read
            - 0.167 * search
            + 0.123 * dip
            - 0.532 * wind
            + 0.184 * pull
            + 0.164 * drive
            + 0.449 * trail
            - 0.271 * catch
            + 0.29 * recoil
            - 0.291 * shield
            - 0.409 * port
            + 0.41 * starboard
            - 0.217 * last
            - 0.381 * gather
            + 0.189 * stagger,
        )
        @ Q(
            X,
            -0.043 * stride
            + 0.367 * twist
            - 0.195 * read
            + 0.228 * dip
            - 0.149 * wind
            - 0.445 * pull
            - 0.291 * drive
            + 0.381 * trail
            - 0.436 * catch
            + 0.347 * recoil
            - 0.431 * shield
            - 0.213 * hoist
            + 0.19 * port
            + 0.144 * starboard
            + 0.143 * last
            - 0.348 * gather
            + 0.241 * stagger,
        )
        @ Q(
            Y,
            0.143
            + 0.089 * stride
            + 0.169 * wash
            + 0.297 * twist
            - 0.171 * read
            + 0.206 * dip
            + 0.317 * wind
            - 0.244 * pull
            - 0.19 * drive
            - 0.354 * trail
            + 0.117 * catch
            + 0.263 * recoil
            - 0.215 * shield
            + 0.249 * port
            - 0.439 * starboard
            - 0.33 * last
            + 0.171 * gather
            - 0.313 * stagger
            + 0.171 * bow,
        )
    )
    goal = rope + pt(
        -0.051 * stride
        + 0.036 * wash
        + 0.048 * twist
        + 0.138 * read
        - 0.096 * search
        + 0.071 * dip
        - 0.239 * wind
        + 0.034 * pull
        + 0.069 * cast
        + 0.041 * drive
        + 0.349 * trail
        - 0.135 * catch
        + 0.263 * recoil
        + 0.133 * shield
        - 0.096 * restore
        + 0.119 * hoist
        - 0.389 * port
        + 0.314 * starboard
        - 0.061 * last
        - 0.173 * gather
        + 0.098 * stagger
        - 0.067 * bow,
        0.028 * heel
        + 0.037 * wash
        + 0.033 * read
        - 0.021 * search
        + 0.071 * dip
        - 0.094 * wind
        + 0.109 * pull
        + 0.187 * cast
        + 0.331 * drive
        + 0.142 * trail
        + 0.073 * catch
        + 0.079 * recoil
        + 0.082 * shield
        + 0.091 * restore
        + 0.097 * hoist
        + 0.069 * port
        + 0.037 * starboard
        + 0.084 * last
        + 0.123 * gather
        + 0.071 * sink
        + 0.16 * bow,
        0.013 * breath
        + 0.039 * heel
        + 0.083 * wash
        + 0.08 * twist
        + 0.287 * read
        + 0.074 * search
        - 0.053 * dip
        + 0.127 * wind
        + 0.377 * pull
        + 0.174 * cast
        + 0.157 * drive
        + 0.087 * trail
        + 0.211 * catch
        + 0.236 * recoil
        + 0.349 * shield
        + 0.121 * restore
        + 0.498 * hoist
        + 0.121 * port
        + 0.133 * starboard
        + 0.329 * last
        + 0.286 * gather
        + 0.123 * stagger
        + 0.104 * sink
        - 0.057 * bow,
    )
    for _ in range(9):
        for s, (a, e, w, h) in arms.items():
            delta = goal + orient @ (w - rope) - (hip + spine @ (a - hip))
            excess = delta.length - (e - a).length - (w - e).length + 0.001
            if excess > 0:
                goal -= delta.normalized() * excess
    for s, (a, e, w, h) in arms.items():
        target = hip + spine.inverted() @ (goal + orient @ (w - rope) - hip)
        wrist = spine.inverted() @ orient
        guide = pt(0.647 * int(s), -0.193, -0.719)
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
            + 0.034 * stride
            + 0.123 * wash
            + 0.127 * twist
            + 0.079 * pull
            + 0.097 * drive
            + 0.091 * recoil
            - 0.067 * restore
            + 0.052 * hoist
            + 0.093 * gather
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(X, curl * (0.407 + 0.061 * j)))
        key("Thumb." + s, Q(Z, int(s) * curl * 0.591))
    key("Implement")
    previous = orient
    for j in range(4):
        u = j / 3
        billow = beat(
            "Attack",
            0.254 + 0.091 * u,
            0.479 + 0.052 * u,
            0.553 + 0.023 * u,
            0.744 + 0.095 * u,
        )
        curl = beat(
            "Attack",
            0.548 + 0.063 * u,
            0.659 + 0.064 * u,
            0.718 + 0.029 * u,
            0.866 + 0.041 * u,
        )
        yaw = (
            0.127 * stride
            + 0.127 * wash
            + 0.377 * twist
            - 0.134 * read
            - 0.411 * wind
            + 0.092 * pull
            + 0.077 * drive
            + 0.479 * trail
            - 0.154 * catch
            + 0.17 * recoil
            - 0.39 * shield
            - 0.419 * port
            + 0.391 * starboard
            - 0.264 * last
            - 0.372 * gather
        )
        pitch = (
            -0.218
            - 0.138 * u
            - 0.157 * heel
            - 0.139 * walk * sin(p - u)
            - 0.244 * wash
            - 0.124 * twist
            - 0.067 * read
            - 0.141 * dip
            + 0.042 * wind
            + 0.197 * pull
            - (1.367 - 0.061 * u) * billow
            + 0.249 * curl
            - 0.159 * catch
            - 0.123 * recoil
            - 0.173 * shield
            - 0.112 * restore
            - 0.184 * hoist
            - 0.218 * port
            - 0.137 * starboard
            - 0.216 * last
            - 0.479 * gather
            - 0.093 * stagger
            - 0.274 * sink
        )
        lean = (
            0.119
            + 0.143 * stride
            + 0.128 * wash
            - 0.319 * twist
            - 0.156 * read
            + 0.273 * wind
            - 0.073 * pull
            - 0.107 * cast
            - 0.057 * drive
            - 0.617 * curl
            + 0.239 * catch
            - 0.287 * recoil
            - 0.176 * shield
            + 0.56 * port
            - 0.759 * starboard
            + 0.133 * last
            + 0.413 * gather
            - 0.284 * stagger
            + 0.19 * bow
        )
        cloth = (
            Q(Z, yaw + 0.114 * u * drift) @ Q(X, pitch) @ Q(Y, lean + 0.219 * u * drift)
        )
        key(f"Flag.{j}", previous.inverted() @ cloth)
        previous = cloth


bake(rig, (106, 36, 64, 17, 78, 58), pose)
