"""Clara Tuff, milestone washer. Fitted on her studio skeleton."""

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
body.data = bpy.data.meshes.new("Milestone washer")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(1701)
front = paint("Road", folder / "march-concepts/clara_tuff.webp")
rear = paint("Turnpike", folder / "march-back-paintings/clara_tuff-rear.webp")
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


rust = material("Madder", (0.117, 0.037, 0.021))
mustard = material("Marigold", (0.319, 0.137, 0.019))
lichen = material("Lichen", (0.101, 0.133, 0.047))
arms = {
    "-1": (
        pt(-0.191, 0.004, 1.463),
        pt(-0.302, 0.014, 1.213),
        pt(-0.376, 0.199, 0.991),
        pt(-0.369, 0.224, 0.924),
    ),
    "1": (
        pt(0.189, 0.008, 1.461),
        pt(0.306, -0.018, 1.22),
        pt(0.369, 0.186, 1.014),
        pt(0.376, 0.219, 0.956),
    ),
}
handles = {"-1": toward, "1": X}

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
stone = hand + pt(0.066, -0.013, 0.078)
rag = arms["1"][3]
place("Implement", hand, stone + toward * 0.153, "Hand.-1")
place("Wring", rag, rag - Z * 0.044, "Hand.1")
for j in range(4):
    p = rag - Z * (0.044 + 0.171 * j)
    place(f"Towel.{j}", p, p - Z * 0.171, "Wring" if j == 0 else f"Towel.{j-1}")
place("Head tie", pt(0.006, -0.139, 1.683), pt(-0.047, -0.112, 1.532), "Head")
place("Shawl", pt(0.002, -0.113, 1.573), pt(0.006, -0.198, 1.277), "Spine")
place("Bow", pt(0.003, -0.189, 1.123), pt(0.052, -0.271, 0.718), "Root")
place("Apron", pt(0.031, 0.199, 1.12), pt(0.042, 0.288, 0.516), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.211 * sin(a), -0.199 * cos(a), 1.088)
    place(f"Rear drape.{j}", p, p - Z * 0.74, "Root")

bpy.ops.object.mode_set(mode="OBJECT")
# Unroll the deep three-quarter turn using the two sockets and the
# midline of the face before reposing the jaw around the upper spine.
view = Q(Z, 0.342) @ Q(Y, 0.064) @ Q(X, -0.166)
origin = pivot + pt(0.016, 0.08, 0.019)


# Clara Tuff has deep-set eyes under heavy brows.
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
    "clara_tuff",
    rig,
    SimpleNamespace(grid=brush.grid, eyes=orient),
    front,
    pivot,
    0,
    0,
    2.434,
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
    ear = skull + pt(0.081 * s, 0.016 - 0.032 * s, -0.011)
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
    dab([0, -0.009], 0.079, 0.106, [0.312, 0.151, 0.114], 0.94)
    dab([0.006, 0.041], 0.039, 0.033, [0.347, 0.194, 0.132], 0.73)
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
        dab(point(cheek) - [0, 0.011], 0.028, 0.016, [0.396, 0.117, 0.083], 0.41)
        dab(point(cheek) + [0.001, 0.002], 0.016, 0.006, [0.346, 0.19, 0.097], 0.48)
        dab(point(c), 0.007, 0.0041, [0.089, 0.039, 0.025], 0.64)
        dab(point(c) + [0, 0.011], 0.006, 0.014, [0.176, 0.073, 0.041], 0.47)
        dab(point(d), 0.009, 0.006, [0.089, 0.039, 0.022], 0.71)
    dab(point(5), 0.005, 0.014, [0.436, 0.216, 0.147], 0.58)
    dab(point(1), 0.009, 0.006, [0.407, 0.176, 0.116], 0.61)
    dab(point(2), 0.015, 0.005, [0.098, 0.043, 0.037], 0.69)
    dab(point(0), 0.021, 0.0047, [0.163, 0.044, 0.037], 0.97)
    dab(point(17), 0.017, 0.0048, [0.324, 0.077, 0.061], 0.88)
    dab(point(18), 0.014, 0.004, [0.099, 0.037, 0.028], 0.76)
    dab(point(152) + [0, 0.011], 0.019, 0.009, [0.361, 0.203, 0.137], 0.59)
    # Sparse freckles across the nose and upper cheeks.
    noise = np.random.default_rng(1701)
    for j in range(71):
        p = noise.normal(0, 0.028), noise.normal(-0.02, 0.006)
        dab(p, 0.00079, 0.00064, [0.071, 0.027, 0.017], noise.uniform(0.12, 0.44))
    grain = noise.normal(0, 0.005, (n, n, 1))
    rgba = np.ones((n, n, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(color + grain, 0, 1) ** (1 / 2.2)
    img = bpy.data.images.new("Wayside light", width=n, height=n, alpha=False)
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


# The crown cloth sits behind a windblown centre part.
cap = pt(-0.009, -0.017, 1.735)
oval(cap, 0.102 * X, 0.104 * Y, 0.101 * Z, wisps[1], 28)
bun = pt(-0.047, -0.108, 1.693)
oval(bun, 0.054 * X, 0.058 * Y, 0.063 * Z, wisps[1], 23)
for j in range(19):
    a = tau * j / 19

    def lock(t):
        return (
            bun
            + pt(
                0.053 * sin(t * tau) * cos(a),
                0.06 * cos(t * tau),
                0.062 * sin(t * tau) * sin(a),
            )
            + pt(
                0.009 * cos(19 * t + j),
                0.006 * sin(11 * t + j),
                0.006 * cos(16 * t + j),
            )
        )

    tube(lock, 0.0052, rng.choice(wisps), 29)
    tube(lambda t: lock(t) + Z * 0.006, 0.0014, rng.choice(wisps), 29)
for side in (-1, 1):
    for j in range(28):
        u = j / 27
        path = [
            pt(0.041, 0.039, 1.791),
            pt(0.026 + 0.036 * side, 0.078 - 0.062 * u, 1.81 + 0.02 * u),
            pt(0.018 + 0.083 * side, 0.071 - 0.068 * u, 1.77 + 0.042 * u),
            pt(0.11 * side, 0.046 - 0.072 * u, 1.744 + 0.031 * u),
            pt(0.091 * side, -0.067, 1.721),
            bun,
        ]

        def curl(t):
            return wave(path, t) + pt(
                0.009 * sin(t * 14 + j),
                0.007 * cos(t * 15 + j),
                0.007 * sin(t * 17 + j),
            )

        tube(
            curl,
            lambda t: 0.0039 + 0.0031 * sin(t * pi),
            rng.choice(wisps + reed[:2]),
            24,
        )
        tube(
            lambda t: curl(t) + pt(0.006 * side, 0.002, 0.004),
            0.0014,
            rng.choice(wisps),
            25,
        )
    for j in range(12):
        a = rng.random()

        def wisp(t):
            return pt(
                0.031
                + side * (0.08 + 0.031 * a) * sin(t * 2.254)
                + 0.011 * sin(t * 21 + j),
                0.078 - 0.114 * t + 0.01 * sin(t * 14 + j),
                1.822 - 0.188 * t + 0.013 * cos(t * 16 + j),
            )

        tube(wisp, lambda t: 0.0026 - 0.00226 * t, rng.choice(wisps), 28)
# The knot is pulled low over the back of the head. Spiral curls
# escaping on the windward side follow a looser line down to the jaw.
for side in (-1, 1):
    for j in range(13):
        u = j / 12
        line = [
            pt(0.023, 0.072, 1.813),
            pt(0.022 + side * 0.056, 0.087 - 0.021 * u, 1.78),
            pt(0.026 + side * 0.069, 0.07 - 0.017 * u, 1.746),
            pt(0.03 + side * 0.095, 0.063 - 0.021 * u, 1.695),
            pt(0.028 + side * 0.083, 0.046 - 0.019 * u, 1.671 - 0.012 * u),
            pt(
                0.031 + side * 0.096,
                0.077 - 0.038 * u,
                1.611 - 0.041 * u + 0.047 * (side < 0),
            ),
        ]

        def curl(t):
            w = 0.011 * t + 0.001
            return wave(line, t) + pt(
                w * cos(t * 23 + j * 0.24),
                w * sin(26 * t + j * 0.31),
                0.006 * sin(21 * t + j * 0.46),
            )

        tube(
            curl, lambda t: 0.0042 * (1 - t**1.38) + 0.00021, rng.choice(wisps[:3]), 42
        )
        tube(lambda t: curl(t) + toward * 0.004, 0.00078, rng.choice(wisps), 39)


def capcloth(u, v):
    a = tau * u
    r = 1 + 0.026 * cos(12 * a - v * 3) + 0.012 * cos(31 * a + v)
    w, d, z = at(
        v,
        [
            (0.134, 0.037, 1.727),
            (0.141, -0.006, 1.729),
            (0.133, -0.078, 1.717),
            (0.121, -0.135, 1.697),
            (0.091, -0.181, 1.683),
            (0.061, -0.201, 1.671),
            (0.007, -0.197, 1.662),
        ],
    )
    return pt(
        w * r * cos(a),
        d - 0.051 * (1 - v) * cos(a) ** 2 + 0.033 * (1 - v) * sin(a),
        z + w * r * 0.973 * sin(a),
    )


patch(
    "Kerchief",
    capcloth,
    84,
    36,
    front,
    lambda u, v: (309 + 4 * cos(u * tau), 32 + 19 * v),
)
for k in (0, 0.058, 0.117):
    tube(lambda t: capcloth(t, k), 0.0033, hemp, 81)
for j in range(2):
    tube(
        lambda t: capcloth(t, 0.688 + 0.056 * j + 0.034 * sin(17 * t)),
        0.0041,
        reed[3],
        71,
    )

oval(pt(0, -0.203, 1.66), X * 0.042, Y * 0.038, Z * 0.041, hemp)
brush.bone = "Head tie"
for i in (-1, 1):

    def tie(u, v):
        return pt(
            i * (0.037 * v + 0.034 * sin(4 * v)) + 0.057 * (u - 0.5),
            -0.196 - 0.009 * sin(8 * v) + 0.008 * cos(15 * u),
            1.671 - (0.124 + 0.027 * i) * v,
        )

    patch("Knotted linen", tie, 19, 21, front, lambda u, v: (303 + 5 * u, 43 + 19 * v))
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
    lambda t, v: (344 + 4 * sin(tau * v), 93 - 17 * t),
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
    return pt((0.963 * w + r) * cos(a), (0.946 * d + r) * sin(a), z)


patch(
    "Smock",
    bodice,
    67,
    34,
    front,
    lambda u, v: (355 + 11 * cos(tau * u), 164 - 18 * v),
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


for j in range(2):

    def neck(u, v):
        a = u * tau
        r = 0.058 + 0.02 * j + 0.023 * v + 0.007 * sin(9 * a + 3 * v)
        return pt(
            r * cos(a),
            r * sin(a) + 0.006,
            1.585 - 0.018 * j - 0.027 * v - 0.066 * sin(a) + 0.009 * cos(6 * a),
        )

    patch(
        "Collar",
        neck,
        61,
        11,
        front,
        lambda u, v: (293 + 5 * cos(tau * u), 109 + 8 * v),
    )
    tube(lambda t: neck(t, 0.932), 0.0033, hemp, 62)


def bib(u, v):
    return bodice(
        0.25 + 0.223 * (u - 0.5), 0.776 - 0.707 * v - 0.039 * sin(pi * u)
    ) + pt(0, 0.012 + 0.006 * cos(33 * u + 4 * v), 0.006)


patch("Canvas", bib, 42, 33, front, lambda u, v: (333 + 48 * u, 141 + 41 * v))
tube(lambda t: bib(t, 0.017), 0.0037, hemp, 39)
for i in (0, 1):
    tube(
        lambda t: bib(i, 1).lerp(bib(i, 0), t) + toward * 0.053 * sin(pi * t),
        0.007,
        reed[2],
    )
    ring(bib(i, 0), X * 0.015, Z * 0.018, 0.0034, iron)
    tube(
        lambda t: bib(i, 0).lerp(pt(0.171 * (1 - 2 * i), 0.037, 1.529), t)
        + Z * 0.024 * sin(pi * t),
        0.012,
        oak,
    )
brush.bone = "Shawl"


def shawl(u, v):
    a = (u - 0.5) * (6.38 - 1.816 * v)
    r = (
        0.092
        + 0.217 * v
        + 0.006 * cos(9 * a + 5 * v)
        + 0.006 * sin(16 * a + 7 * v)
        + 0.009 * cos(23 * v + 1.387 * a)
    )
    return pt(
        (r + 0.071 * v) * sin(a),
        -(r - 0.053 * v) * cos(a),
        1.623
        - 0.131 * v
        - 0.134 * v * cos(a) ** 2
        + 0.036 * sin(a) ** 2 * sin(pi * v)
        - 0.091 * (u - 0.5) ** 2,
    )


patch("Madder shawl", shawl, 112, 44, front, lambda u, v: (289 + 32 * u, 105 + 12 * v))
for j in range(5):
    tube(
        lambda t: shawl(t, 0.867 + 0.031 * j + 0.008 * cos(45 * t)),
        0.0029,
        reed[1] if j != 2 else rust,
        103,
    )
tufts(lambda t: shawl(t, 1), 142, 0.0021, [rust, reed[1], reed[2]])
for k in (0, 1):
    tube(lambda t: shawl(k, t), 0.0052, rust, 27)
brush.bone = "Root"
oval(hip, 0.21 * X, 0.182 * Y, 0.148 * Z, reed[1], 26)
for j in range(8):
    brush.bone = f"Rear drape.{j}"
    for k in range(2):

        def fold(u, v):
            a = tau * (j + 1.572 * (u - 0.5) + 0.061 * k + 0.047 * v) / 8
            r = (
                0.177
                + 0.03 * k
                + 0.149 * v
                + 0.012 * cos(18 * a + v)
                + 0.012 * cos(32 * a - 3 * v)
            )
            z = 1.13 - v * (
                0.909 - 0.076 * k + 0.012 * sin(4 * a + k) + 0.009 * cos(21 * a)
            )
            return pt(
                r * sin(a) * (1 - 0.113 * (1 - v) ** 6),
                -1.036 * r * cos(a) * (1 - 0.129 * (1 - v) ** 6),
                z,
            )

        if k:
            patch(
                "Waxed yellow skirt",
                fold,
                38,
                40,
                front,
                lambda u, v: (272 + 34 * u + 3 * sin(j), 364 + 138 * v),
            )
            tube(lambda t: fold(t, 0.989), 0.0041, mustard, 34)
            tube(lambda t: fold(t, 0.96), 0.0019, oak, 34)
        else:
            patch(
                "Petticoat",
                fold,
                35,
                39,
                front,
                lambda u, v: (278 + 42 * u, 538 + 14 * v),
            )
        tufts(
            lambda t: fold(t, 1), 22, 0.0013, [mustard, oak] if k else [reed[2], hemp]
        )
brush.bone = "Apron"


def apron(u, v):
    a = 1.36 * (u - 0.5) + 0.188 + 0.02 * cos(v * 7)
    r = (
        0.199
        + 0.141 * v
        + 0.013 * sin(28 * u - 2 * v)
        + 0.012 * cos(34 * u + v * 3)
        + 0.006 * cos(8 * u + 19 * v)
    )
    return pt(
        r * sin(a),
        r * cos(a),
        1.111 - v * (0.438 + 0.027 * cos(4 * a) - 0.083 * u + 0.011 * cos(39 * a)),
    )


patch("Stained linen", apron, 61, 37, front, lambda u, v: (366 + 38 * u, 224 + 138 * v))
tube(lambda t: apron(t, 0.966), 0.0031, hemp, 49)
tufts(lambda t: apron(t, 1), 61, 0.0011, [hemp, reed[3], cream])
for u in (0, 1):
    tube(lambda t: apron(u, t), 0.0037, straw, 39)
repair(lambda t: apron(0.517 + 0.231 * t, 0.756 + 0.063 * t), 7, Z, hemp)
brush.bone = "Root"
for j in range(2):

    def belt(u, v):
        a = tau * u
        return pt(
            0.236 * sin(a),
            0.231 * cos(a),
            1.081 + 0.046 * j + 0.057 * v + 0.012 * sin(a * 3 + j),
        )

    patch(
        "Waist leather",
        belt,
        69,
        9,
        front,
        lambda u, v: (352 + 12 * cos(u * tau), 192 + 11 * v),
    )
    tube(lambda t: belt(t, 0.041), 0.0034, reed[2], 57)
    ring(belt(0.969, 0.56), 0.032 * X, 0.021 * Z, 0.0041, iron)
    tube(lambda t: belt(0.968, 0.56) + X * 0.034 * t, 0.0027, tin)
brush.bone = "Bow"
for i in (-1, 1):

    def ribbon(u, v):
        a = i * (0.673 * v + 0.427 * u)
        r = 0.212 + 0.096 * v + 0.009 * cos(16 * u + 4 * v) + 0.018 * sin(8 * v)
        return pt(r * sin(a), -r * cos(a), 1.142 - v * (0.311 + 0.104 * i - 0.084 * u))

    patch(
        "Waist tie", ribbon, 27, 33, front, lambda u, v: (389 + 16 * u, 231 + 124 * v)
    )
    tube(lambda t: ribbon(t, 1), 0.004, hemp, 21)
    tufts(lambda t: ribbon(t, 1), 21, 0.0011, [hemp, reed[3]])
    ring(pt(i * 0.039, -0.234, 1.129), X * 0.043, Z * 0.031, 0.016, oak)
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
    # when Clara stoops to wring the rag.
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
        lambda u, v: (249 + 7 * cos(v * tau), 584 - 27 * u),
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
        lambda u, v: (246 + 11 * sin(tau * u), 613 - 37 * v),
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
        lambda u, v: 0.063
        + 0.026 * sin(pi * u)
        + 0.009 * sin(tau * v * 8 + 14 * u)
        + 0.006 * cos(22 * u + 4 * tau * v),
        Y,
    )
    patch(
        "Linen",
        sleeve,
        41,
        47,
        rear,
        lambda u, v: (405 + 6 * cos(tau * v), 157 + 39 * u),
    )
    patch(
        "Sleeve cap",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.043, t) + Z * 0.022 * sin(pi * t),
        17,
        42,
        rear,
        lambda t, v: (407 + 6 * cos(tau * v), 171 + 17 * t),
    )
    oval(a, 0.062 * X, 0.062 * Y, 0.051 * Z, hemp)
    for j in range(3):

        def gather(u, v):
            return (
                sleeve(0.611 + 0.092 * j + 0.146 * u + 0.024 * sin(tau * v * 4 + j), v)
                + 0.014 * sin(pi * u) * (sleeve(0.88, v) - e).normalized()
            )

        patch(
            "Linen roll",
            gather,
            12,
            42,
            rear,
            lambda u, v: (406 + 7 * sin(tau * v), 218 + 18 * u),
        )
        tube(lambda t: gather(0.929, t), 0.0041, hemp, 44)
    brush.bone = "Forearm." + s
    oval(e, 0.066 * X, 0.065 * Y, 0.07 * Z, hemp, 17)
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
        lambda u, v: (253 - 8 * u + 4 * cos(v * tau), 214 + 54 * u),
    )
    cuff = arc(e, w, lambda u, v: 0.065 + 0.006 * sin(15 * u + v * 9), Y)
    patch(
        "Rolled linen",
        lambda u, v: cuff(0.217 * u, v),
        11,
        39,
        front,
        lambda u, v: (251 + 8 * cos(tau * v), 192 + 10 * u),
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
    if side == -1:
        # Her palm braces the outer edge. The fingers take the weight
        # under the block while the thumb wraps its front corner.
        palm = h + pt(-0.006, -0.011, 0.029)
        tube(lambda t: w.lerp(palm, t), lambda t: 0.027 + 0.008 * sin(pi * t), skin, 14)
        oval(palm, 0.021 * X, 0.052 * Y, 0.047 * Z, skin, 21)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s
            y = 0.022 - 0.021 * j
            rows = [
                pt(-0.006, y, 0.035),
                pt(-0.012, y, 0.003),
                pt(-0.007, y - 0.001, -0.022),
                pt(0.012, y - 0.004, -0.036),
                pt(0.043, y - 0.004, -0.038),
                pt(0.062 - 0.004 * j, y + 0.002, -0.031),
            ]

            def digit(t):
                return h + wave(rows, t)

            r = [0.0102, 0.0104, 0.0099, 0.0091][j]
            tube(
                digit,
                lambda t: r * (1.151 - 0.379 * t + 0.061 * cos(8 * pi * t)),
                skin,
                24,
            )
            bead(digit(1), r * 0.813, skin)
            oval(digit(0.891) - Z * 0.008, 0.007 * X, 0.005 * Y, 0.002 * Z, rose)
            for f in (0.183, 0.398):
                tube(
                    lambda t: digit(f) - X * 0.01 + toward * 0.009 * (t - 0.5),
                    0.00062,
                    shadow,
                    6,
                )
        brush.bone = "Thumb." + s
        points = [
            pt(-0.009, 0.008, 0.05),
            pt(-0.011, 0.034, 0.052),
            pt(-0.005, 0.061, 0.036),
            pt(0.009, 0.081, 0.021),
            pt(0.027, 0.095, 0.016),
        ]
        tube(lambda t: h + wave(points, t), lambda t: 0.019 - 0.009 * t, skin, 24)
        bead(h + points[-1], 0.011, skin)
        oval(
            h + points[-1] + pt(-0.006, 0.007, 0.001),
            X * 0.006,
            Y * 0.002,
            Z * 0.005,
            rose,
        )
    else:
        end = h + pt(-0.003, -0.013, 0.023)
        tube(lambda t: w.lerp(end, t), lambda t: 0.029 + 0.005 * sin(pi * t), skin, 18)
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
brush.bone = "Implement"


# Coarse chipped limestone. Broad faces wear smooth, moss fills
# occluded pits around the upper corners.
def corner(x):
    return (-1 if x < 0 else 1) * abs(x) ** 0.236


def block(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0, 0, -0.107),
            (0.047, 0.113, -0.107),
            (0.053, 0.124, -0.093),
            (0.057, 0.124, -0.021),
            (0.058, 0.126, 0.091),
            (0.051, 0.117, 0.113),
            (0, 0, 0.117),
        ],
    )
    grit = (
        0.0024 * cos(16 * a + 34 * v)
        + 0.0013 * sin(27 * a - 49 * v)
        + 0.0016 * sin(63 * a + 41 * v)
    )
    return stone + pt(
        (w + grit) * corner(cos(a)), (d + grit) * corner(sin(a)), z + grit
    )


patch(
    "Milestone pumice",
    block,
    89,
    41,
    front,
    lambda u, v: (296 + 19 * corner(sin(tau * u)), 303 - 36 * v),
)
for j in range(143):
    u = rng.random()
    v = rng.uniform(0.154, 0.868)
    p = block(u, v)
    r = rng.uniform(0.0012, 0.0048)
    oval(
        p,
        X * r,
        Y * r * 1.6,
        Z * r * 0.82,
        lichen if v > 0.682 else rng.choice([iron, hemp, reed[1], reed[3]]),
        7,
    )
brush.bone = "Wring"
oval(rag, 0.046 * X, 0.024 * Y, 0.027 * Z, hemp)


def flex(obj, n, m):
    groups = [obj.vertex_groups["Towel.0"]] + [
        obj.vertex_groups.new(name=f"Towel.{i}") for i in range(1, 4)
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


brush.bone = "Towel.0"


def towel(u, v):
    w = 0.103 + 0.164 * smooth(v * 2.37)
    return rag + pt(
        w * (u - 0.5) + 0.013 * sin(8 * v) * v,
        (0.014 + 0.023 * v) * sin(11 * pi * u + 2 * v)
        + 0.024 * sin(6 * pi * u + 5 * v) * v,
        0.008 - v * (0.688 + 0.031 * sin(19 * u) + 0.013 * cos(49 * u) + 0.058 * u),
    )


flex(
    patch(
        "Washer's cloth",
        towel,
        68,
        59,
        front,
        lambda u, v: (448 + 13 * u, 389 + 62 * v),
    ),
    68,
    59,
)
for side in (0, 1):

    def selvage(u, v):
        return towel(side * 0.928 + 0.041 * u, v) + toward * 0.002

    flex(
        patch(
            "Rust stripe",
            selvage,
            6,
            42,
            front,
            lambda u, v: (303 + 9 * u, 104 + 14 * v),
        ),
        6,
        42,
    )
brush.bone = "Towel.3"
tufts(lambda t: towel(t, 1), 79, 0.0014, [hemp, cream, reed[3]])
tube(lambda t: towel(t, 0.989), 0.0036, hemp, 71)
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
    # Follow the line of moss and shake water from the towel.
    trace = beat("Idle", 0.048, 0.312, 0.448, 0.763)
    shake = beat("Idle", 0.413, 0.517, 0.578, 0.711) + 0.69 * beat(
        "Idle", 0.616, 0.707, 0.743, 0.883
    )
    rise = beat("Idle", 0.688, 0.799, 0.867, 0.984)
    # Fling the cloth across her face to hide the block, then drive
    # its broad face into the target and scrape down and away.
    fling = beat("Attack", 0.012, 0.174, 0.214, 0.418)
    hide = beat("Attack", 0.076, 0.26, 0.333, 0.493)
    plant = beat("Attack", 0.213, 0.463, 0.694, 0.932)
    step = beat("Attack", 0.213, 0.297, 0.379, 0.463) + beat(
        "Attack", 0.694, 0.75, 0.826, 0.932
    )
    push = beat("Attack", 0.292, 28 / 54, 28 / 54, 0.763)
    edge = beat("Attack", 0.401, 28 / 54, 28 / 54, 0.619)
    rake = beat("Attack", 0.519, 0.641, 0.669, 0.821)
    recoil = beat("Attack", 0.712, 0.812, 0.843, 0.988)
    shock = beat("Hit", 0, 0.192, 0.237, 0.421)
    cover = beat("Hit", 0.129, 0.431, 0.517, 0.799)
    turn = beat("Hit", 0.423, 0.68, 0.723, 0.994)
    # Two deliberate circular passes over the stone. Hold it proud.
    raise_up = beat("Victory", 0.025, 0.334)
    wipe = beat("Victory", 0.17, 0.367, 0.674, 0.913)
    circle = wipe * sin(4 * pi * (t - 0.284) / 0.443)
    polish = wipe * cos(4 * pi * (t - 0.284) / 0.443)
    pride = beat("Victory", 0.639, 0.966)
    # Gather the towel as the knees give way.
    gather = beat("Yield", 0.028, 0.369)
    sink = beat("Yield", 0.253, 0.767)
    bow = beat("Yield", 0.514, 0.972)
    shift = pt(
        0.039 * stride
        - 0.071 * trace
        + 0.084 * shake
        + 0.037 * rise
        + 0.072 * fling
        - 0.114 * hide
        - 0.048 * plant
        + 0.024 * push
        + 0.086 * rake
        - 0.127 * recoil
        + 0.079 * shock
        - 0.103 * cover
        + 0.097 * turn
        - 0.067 * raise_up
        + 0.046 * wipe
        + 0.016 * circle
        + 0.087 * pride
        + 0.076 * gather
        - 0.128 * sink
        + 0.064 * bow,
        0.021 * heel
        + 0.041 * trace
        - 0.021 * shake
        + 0.062 * rise
        + 0.054 * fling
        - 0.117 * hide
        + 0.143 * plant
        + 0.216 * push
        + 0.057 * edge
        + 0.034 * rake
        - 0.063 * recoil
        - 0.083 * shock
        + 0.067 * cover
        - 0.027 * turn
        + 0.063 * raise_up
        + 0.023 * wipe
        - 0.038 * pride
        + 0.034 * gather
        - 0.093 * sink
        + 0.087 * bow,
        0.006 * breath
        - 0.031 * heel
        - 0.037 * trace
        - 0.021 * shake
        + 0.007 * rise
        - 0.032 * fling
        - 0.076 * hide
        - 0.057 * plant
        - 0.047 * push
        - 0.021 * edge
        - 0.078 * rake
        - 0.042 * recoil
        - 0.049 * shock
        - 0.073 * cover
        - 0.037 * turn
        - 0.037 * raise_up
        - 0.013 * wipe
        + 0.014 * polish
        + 0.019 * pride
        - 0.059 * gather
        - 0.122 * sink
        - 0.034 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        -0.14 * stride
        - 0.194 * trace
        + 0.147 * shake
        + 0.273 * rise
        - 0.347 * fling
        + 0.674 * hide
        + 0.227 * plant
        - 0.839 * push
        - 0.671 * rake
        + 0.291 * recoil
        - 0.492 * shock
        + 0.424 * cover
        - 0.31 * turn
        + 0.19 * raise_up
        - 0.261 * wipe
        + 0.077 * circle
        + 0.397 * pride
        - 0.361 * gather
        + 0.268 * sink
        - 0.146 * bow
    )
    pitch = (
        0.023 * breath
        + 0.056 * heel
        + 0.146 * trace
        + 0.049 * shake
        - 0.099 * rise
        - 0.124 * fling
        + 0.147 * hide
        + 0.266 * push
        + 0.181 * rake
        + 0.143 * recoil
        - 0.219 * shock
        + 0.196 * cover
        + 0.107 * turn
        + 0.112 * raise_up
        + 0.079 * wipe
        + 0.042 * polish
        - 0.231 * pride
        + 0.146 * gather
        + 0.19 * sink
        + 0.273 * bow
    )
    lean = (
        0.061 * stride
        - 0.11 * trace
        + 0.166 * shake
        + 0.061 * rise
        + 0.197 * fling
        - 0.169 * hide
        + 0.166 * push
        + 0.116 * edge
        - 0.195 * rake
        - 0.127 * recoil
        - 0.264 * shock
        + 0.271 * cover
        - 0.17 * turn
        - 0.093 * raise_up
        + 0.067 * wipe
        + 0.061 * circle
        + 0.131 * pride
        + 0.149 * gather
        - 0.269 * sink
        + 0.147 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.714 * yaw
            - 0.21 * walk
            - 0.454 * trace
            + 0.467 * shake
            + 0.136 * rise
            - 0.37 * fling
            - 0.256 * hide
            - 0.213 * push
            - 0.114 * rake
            - 0.374 * recoil
            - 0.341 * shock
            + 0.26 * cover
            - 0.412 * turn
            - 0.641 * raise_up
            + 0.197 * wipe
            + 0.119 * pride
            + 0.414 * gather
            - 0.561 * sink
            - 0.194 * bow,
        )
        @ Q(
            X,
            -0.419 * pitch
            + 0.172 * walk
            + 0.422 * trace
            + 0.174 * shake
            - 0.113 * rise
            + 0.086 * fling
            + 0.316 * hide
            + 0.097 * push
            + 0.336 * rake
            + 0.116 * recoil
            - 0.271 * shock
            + 0.416 * cover
            + 0.179 * turn
            + 0.437 * raise_up
            + 0.106 * wipe
            - 0.531 * pride
            + 0.311 * gather
            + 0.226 * sink
            + 0.217 * bow,
        )
        @ Q(
            Y,
            -0.483 * lean
            - 0.156 * trace
            + 0.148 * hide
            - 0.124 * rake
            + 0.141 * shock
            + 0.114 * wipe
            - 0.137 * pride
            + 0.161 * bow,
        ),
    )
    drift = (
        0.029 * breath
        + 0.194 * stride
        - 0.149 * trace
        + 0.314 * shake
        - 0.161 * rise
        + 0.239 * fling
        - 0.289 * hide
        + 0.329 * push
        - 0.214 * rake
        + 0.159 * recoil
        - 0.211 * shock
        + 0.221 * cover
        - 0.149 * turn
        + 0.141 * raise_up
        - 0.134 * wipe
        + 0.096 * circle
        + 0.179 * pride
        + 0.221 * gather
        - 0.237 * sink
        + 0.141 * bow
    )
    lift = trail = 0
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.483 * plant, 0.069 * step) if s == "-1" else V())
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
        # Fold the rain skirt over the solved kneecap and swing the
        # train clear of the trailing heel. All coordinates are relative
        # to the shifted root, including the reduction in skirt height.
        from math import atan2

        lift = max(lift, atan2(knee.dot(toward) - 0.119, 1.088 - knee.z) + 0.041)
        trail = max(
            trail,
            atan2(-knee.dot(toward) - 0.119, 1.088 - knee.z) + 0.039,
            atan2(-dest.dot(toward) - 0.238, 1.088 - dest.z),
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
    for j in range(8):
        a = tau * j / 8
        swing = (
            0.153 * stride * sin(a)
            + 0.21 * drift
            - 0.219 * plant
            - 0.167 * push
            - 0.178 * rake
            - 0.137 * sink
            + 0.15 * cos(a) * sink
        )
        if j in (3, 4, 5):
            swing = min(swing, -lift)
        elif j in (7, 0, 1):
            swing = max(swing, trail)
        else:
            swing = 0.41 * (trail - lift) + 0.076 * stride * sin(a)
        q = Q(X, swing) @ Q(
            Y,
            -0.041 * stride
            - sin(a)
            * (
                0.069 * heel
                + 0.122 * hide
                + 0.161 * plant
                + 0.117 * cover
                + 0.178 * sink
            ),
        )
        n = f"Rear drape.{j}"
        height = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in hem[n])
        )
        key(n, q, Z * max(0, 0.014 - height))
    key(
        "Head tie",
        Q(X, 0.37 * drift + 0.136 * heel + 0.221 * push + 0.137 * cover)
        @ Q(Z, -0.381 * yaw),
    )
    key(
        "Shawl",
        Q(X, 0.151 * drift + 0.078 * heel + 0.081 * plant) @ Q(Y, -0.082 * lean),
    )
    key(
        "Bow",
        Q(X, 0.119 + 0.384 * drift + 0.19 * heel + 0.173 * plant + 0.141 * sink)
        @ Q(Y, 0.221 * yaw),
    )
    key(
        "Apron",
        Q(
            X,
            min(
                -lift - 0.054,
                -0.091 + 0.128 * drift - 0.118 * heel - 0.363 * plant - 0.212 * sink,
            ),
        )
        @ Q(Y, 0.128 * yaw),
    )
    for s, (a, e, w, h) in arms.items():
        if s == "-1":
            goal = h + pt(
                -0.054 * walk
                + 0.032 * stride
                - 0.059 * trace
                + 0.084 * shake
                - 0.043 * rise
                + 0.093 * fling
                - 0.143 * hide
                + 0.239 * push
                + 0.034 * edge
                + 0.291 * rake
                - 0.139 * recoil
                - 0.091 * shock
                + 0.116 * cover
                - 0.061 * turn
                + 0.236 * raise_up
                + 0.057 * wipe
                + 0.021 * circle
                - 0.153 * pride
                + 0.143 * gather
                - 0.056 * sink
                + 0.076 * bow,
                0.049 * walk
                + 0.174 * stride
                + 0.161 * trace
                + 0.037 * shake
                - 0.037 * rise
                + 0.091 * fling
                - 0.34 * hide
                + 0.603 * push
                + 0.181 * edge
                + 0.296 * rake
                + 0.067 * recoil
                + 0.17 * shock
                + 0.207 * cover
                + 0.16 * turn
                + 0.251 * raise_up
                + 0.027 * wipe
                + 0.029 * pride
                + 0.28 * gather
                + 0.038 * sink
                + 0.093 * bow,
                0.046 * heel
                + 0.007 * breath
                + 0.154 * trace
                - 0.028 * shake
                + 0.033 * rise
                + 0.146 * fling
                + 0.299 * hide
                + 0.301 * push
                + 0.042 * edge
                + 0.126 * rake
                + 0.091 * recoil
                + 0.319 * shock
                + 0.293 * cover
                + 0.076 * turn
                + 0.294 * raise_up
                + 0.02 * polish
                + 0.221 * pride
                + 0.227 * gather
                - 0.183 * sink
                - 0.033 * bow,
            )
            rot = (
                Q(
                    Z,
                    0.206
                    + 0.131 * stride
                    - 0.176 * trace
                    - 0.334 * hide
                    + 0.084 * push
                    + 0.371 * rake
                    - 0.146 * shock
                    + 0.283 * cover
                    - 0.346 * raise_up
                    + 0.347 * pride
                    - 0.464 * gather,
                )
                @ Q(
                    X,
                    0.382
                    - 0.163 * stride
                    + 0.129 * trace
                    - 0.149 * fling
                    - 0.259 * hide
                    + 0.549 * push
                    + 0.38 * edge
                    + 0.791 * rake
                    - 0.217 * recoil
                    - 0.37 * shock
                    + 0.314 * cover
                    + 0.211 * raise_up
                    + 0.073 * circle
                    - 0.44 * pride
                    - 0.149 * gather
                    + 0.416 * sink
                    + 0.214 * bow,
                )
                @ Q(
                    Y,
                    0.163
                    + 0.117 * trace
                    - 0.123 * hide
                    + 0.331 * push
                    + 0.443 * rake
                    - 0.316 * shock
                    + 0.184 * turn
                    - 0.198 * raise_up
                    + 0.117 * pride
                    - 0.327 * gather,
                )
            )
            guide = pt(-0.761, -0.28, -0.47)
        else:
            goal = h + pt(
                0.041 * walk
                - 0.041 * stride
                + 0.036 * trace
                + 0.117 * shake
                - 0.074 * rise
                + 0.037 * fling
                - 0.284 * hide
                + 0.266 * push
                + 0.154 * rake
                - 0.097 * recoil
                + 0.11 * shock
                - 0.214 * cover
                + 0.17 * turn
                - 0.071 * raise_up
                - 0.412 * wipe
                + 0.077 * circle
                + 0.166 * pride
                - 0.134 * gather
                - 0.219 * sink
                + 0.177 * bow,
                0.017 * walk
                - 0.17 * stride
                + 0.077 * trace
                + 0.211 * shake
                - 0.003 * rise
                + 0.264 * fling
                + 0.296 * hide
                - 0.294 * push
                + 0.036 * rake
                + 0.19 * recoil
                + 0.114 * shock
                + 0.254 * cover
                + 0.046 * turn
                + 0.117 * raise_up
                + 0.252 * wipe
                - 0.143 * pride
                + 0.149 * gather
                + 0.146 * sink
                + 0.011 * bow,
                0.025 * heel
                + 0.011 * breath
                + 0.073 * trace
                + 0.211 * shake
                + 0.081 * rise
                + 0.484 * fling
                + 0.274 * hide
                + 0.121 * push
                + 0.066 * rake
                + 0.117 * recoil
                + 0.146 * shock
                + 0.423 * cover
                + 0.083 * turn
                + 0.243 * raise_up
                + 0.199 * wipe
                + 0.081 * polish
                - 0.137 * pride
                + 0.261 * gather
                + 0.134 * sink
                - 0.047 * bow,
            )
            rot = (
                Q(
                    Z,
                    -0.191
                    - 0.17 * stride
                    + 0.217 * shake
                    - 0.294 * fling
                    - 0.411 * hide
                    + 0.826 * push
                    - 0.443 * cover
                    - 0.344 * wipe
                    + 0.146 * pride
                    - 0.361 * gather
                    - 0.317 * sink,
                )
                @ Q(
                    X,
                    0.084
                    + 0.2 * stride
                    + 0.314 * trace
                    - 0.249 * shake
                    - 0.426 * fling
                    - 0.213 * hide
                    + 0.423 * push
                    + 0.124 * rake
                    - 0.346 * shock
                    + 0.267 * cover
                    - 0.253 * raise_up
                    - 0.117 * wipe
                    + 0.117 * pride
                    - 0.217 * gather
                    + 0.196 * sink,
                )
                @ Q(
                    Y,
                    -0.206
                    - 0.144 * stride
                    - 0.318 * shake
                    + 0.233 * fling
                    + 0.212 * hide
                    - 0.291 * push
                    + 0.283 * cover
                    + 0.246 * wipe
                    + 0.094 * circle
                    - 0.224 * pride
                    + 0.376 * gather,
                )
            )
            guide = pt(0.714, -0.231, -0.736)
            # A wet towel drags and then overtakes its fist. Compensate
            # for the wrist's twisting grip before solving the first link.
            swing = (
                -0.177 * stride
                - 0.311 * trace
                + 0.437 * shake
                + 0.173 * rise
                + 0.347 * fling
                - 0.816 * hide
                + 0.524 * push
                - 0.241 * rake
                + 0.119 * recoil
                - 0.191 * shock
                - 0.462 * cover
                + 0.137 * turn
                - 0.211 * raise_up
                - 0.287 * wipe
                - 0.041 * polish
                + 0.339 * pride
                - 0.363 * gather
                - 0.087 * sink
            )
            sway = (
                -0.231
                - 0.113 * stride
                - 0.236 * trace
                + 0.262 * shake
                + 0.281 * fling
                + 0.561 * hide
                - 0.671 * push
                - 0.341 * rake
                + 0.149 * recoil
                - 0.241 * shock
                + 0.179 * cover
                - 0.114 * turn
                - 0.096 * raise_up
                + 0.311 * wipe
                + 0.081 * circle
                - 0.316 * pride
                + 0.169 * gather
                - 0.436 * sink
            )
            for j in range(4):
                q = Q(Z, 0.141 * drift) @ Q(X, swing) @ Q(Y, sway)
                key(
                    f"Towel.{j}",
                    (
                        rot.inverted() @ q
                        if j == 0
                        else Q(Z, 0.174 * drift)
                        @ Q(
                            X,
                            0.108 * drift
                            + 0.092 * shake
                            - 0.066 * hide
                            + 0.16 * push
                            - 0.139 * rake
                            + 0.058 * wipe,
                        )
                        @ Q(Y, 0.097 * drift + 0.083 * hide - 0.107 * push)
                    ),
                )
        wrist = spine.inverted() @ rot
        target = hip + spine.inverted() @ (goal - rot @ (h - w) - hip)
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
        for j, d in enumerate(digits):
            key(d + "." + s, Q(Y, 0.106 * drift) if s == "-1" else Q(X, -0.11 * drift))
        key("Thumb." + s, Q(Z, 0.091 * drift))
    key("Implement")
    key("Wring")


bake(rig, (102, 36, 54, 18, 76, 58), pose)
