"""Gwena Moss. Restore the herbalist's face, shawl and willow basket from her Abbey studies."""

import bpy, bmesh, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 24593
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Courtyard herbalist")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(17849)
front = paint("Abbey", folder / "march-concepts/gwena_moss.webp")
rear = paint("Cloister garden", folder / "march-back-paintings/gwena_moss-rear.webp")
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
    material("Wisps " + str(i), (0.111 * k, 0.084 * k, 0.065 * k))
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
moss = material("Loden", (0.058, 0.057, 0.029))
hip = pt(0, 0, 0.978)
pivot = pt(0.002, 0.032, 1.722)
tin = material("Pewter", (0.29, 0.247, 0.216))
tin.metallic = 0.683

silver = [
    material("Winter " + str(i), (0.352 * r, 0.322 * r, 0.311 * r))
    for i, r in enumerate([0.391, 0.69, 1, 1.48])
]
olive = material("Fen", (0.131, 0.133, 0.046))
madder = material("Faded maroon", (0.102, 0.025, 0.017))
cream = material("Feverfew", (0.66, 0.528, 0.36))
lavender = [
    material("Thyme " + str(i), (0.137 * r, 0.081 * r, 0.198 * r))
    for i, r in enumerate([0.421, 1, 1.486, 2.167])
]
arms = {
    "-1": (
        pt(-0.185, 0.013, 1.453),
        pt(-0.304, 0.147, 1.193),
        pt(-0.089, 0.308, 1.207),
        pt(-0.015, 0.336, 1.246),
    ),
    "1": (
        pt(0.19, 0.018, 1.445),
        pt(0.395, 0.068, 1.174),
        pt(0.471, 0.226, 0.937),
        pt(0.496, 0.249, 0.861),
    ),
}
handles = {"-1": pt(0.517, 0, 0.856).normalized(), "1": toward}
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
    foot = pt(sign * 0.138, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)


basket_grip = arms["1"][3]
right_fist = arms["-1"][3]
place("Implement", right_fist, right_fist + handles["-1"] * 0.159, "Hand.-1")
place("Basket", basket_grip, basket_grip + toward * 0.15, "Hand.1")
place(
    "Lavender",
    basket_grip + pt(0, 0.116, -0.147),
    basket_grip + pt(-0.129, 0.211, -0.367),
    "Basket",
)
place("Satchel", pt(-0.091, 0.176, 1.03), pt(-0.126, 0.224, 0.792), "Root")
place("Feverfew", pt(-0.214, 0.15, 1.067), pt(-0.255, 0.164, 0.844), "Root")
place("Apron", pt(0, 0.174, 1.074), pt(0, 0.244, 0.451), "Root")
for i in range(9):
    a = (i - 4) * 0.384
    p = pt(0.211 * sin(a), -0.115 * cos(a), 1.447)
    place(f"Rear drape.{i}", p, p - Z * 0.877, "Spine")
for i in range(10):
    a = tau * i / 10
    p = pt(0.181 * sin(a), -0.139 * cos(a), 1.082)
    place(f"Hem.{i}", p, p - Z * 0.813, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
local, R, F, up, face, shade = fit_face(
    folder,
    "gwena_moss",
    rig,
    brush,
    front,
    pivot + pt(0.051, 0.004, 0),
    -0.623,
    0.217,
    2.281,
    False,
    0.516,
    0.00452,
)
# Starting from the midline, match triangles across her face. Use
# the near cheek and visible corner of her mouth to supply the far
# side occluded by the nose in this particular painting.
measured = bpy.data.objects["Measured portrait"].data
sides = {}
for f in measured.polygons:
    a, b, c = f.vertices
    for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
        sides.setdefault(tuple(sorted((i, j))), set()).add(k)
pairs = {
    i: i for i in (0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 152)
}
for (i, j), edge in sides.items():
    if i in pairs and j in pairs and len(edge) == 2 and not edge.intersection(pairs):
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
tex = measured.uv_layers.active.data
source = {loop.vertex_index: tex[loop.index].uv.copy() for loop in measured.loops}
for loop in measured.loops:
    i = loop.vertex_index
    j = pairs.get(i, i)
    if face[i].x > face[j].x:
        tex[loop.index].uv = source[j]
# Her chin is lifted and turned. Round off the underside at the nape
# and turn it inside the neck instead of stretching the hidden cheek.
for v in bpy.data.objects["Mandible return"].data.vertices:
    t = (v.index % 23) / 22
    p = pt(
        0.002 + 0.041 * sin(pi * (t - 0.5)),
        -0.009 + 0.042 * cos(pi * (t - 0.5)),
        1.672 + 0.029 * abs(2 * t - 1),
    )
    u = (v.index // 23) / 9
    cheek = abs(t - 0.5) * 2
    v.co = bpy.data.objects["Mandible return"].data.vertices[v.index % 23].co.lerp(p, u)
    v.co += pt(0.023 * (2 * t - 1), -0.014 * cheek, -0.019 + 0.013 * cheek) * sin(
        u * pi
    )
jawmesh = bpy.data.objects["Mandible return"]
jawmesh.data.materials[0] = front
# Extend the measured cheek's UVs around the jaw. A short return
# into the shadow under her chin avoids painting the lips on the neck.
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
skin_uv = {
    loop.vertex_index: tex[loop.index].uv.copy() * 660 for loop in measured.loops
}


def jaw_paint(col, row):
    q = 1 - abs(col / 11 - 1)
    target = V((317 + 16 * q, 660 - 61 - 14 * q))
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
            1.841 - 0.049 * abs(u - 0.5),
        ),
        v,
    )


def brow_paint(u, v):
    return skin_uv[rim[round(u * 14)]].lerp(V((324 + 12 * u, 621)), v)


def painted(co):
    return co.x, 660 - co.y


bridge = patch(
    "Brow to hairline", temple, 14, 8, front, lambda u, v: painted(brow_paint(u, v))
)
surfaces = [jawmesh, bridge]
skull = pt(0, 0.002, 1.74)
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
        return painted(src.lerp(V((317 + 4 * v, 597 - 4 * v + 4 * u)), v**0.67))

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
    ear = skull + pt(0.089 * s, 0.012 + 0.003 * s, -0.008)
    for j in range(21):
        p = ear + pt(0.001 * s, 0.058 - 0.061 * j / 20, 0.064)
        q = ear + pt(
            -0.005 * s, 0.044 - 0.028 * j / 20, -0.013 - 0.012 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.007 * sin(t * pi) + 0.004 * cos(12 * t + j)),
                0.009 * sin(t * 8 + j * 0.42),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0025 - 0.0016 * t,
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

        tube(brow, lambda t: 0.00097 * sin(pi * t) ** 2 + 0.00031, wisps[j % 3], 14)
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
# Follow the contours of the lower lid, smile folds and temple instead
# of embossing a fixed pattern across the portrait.
for row in (
    [33, 130, 226, 35],
    [33, 7, 163, 144, 145, 153, 154],
    [98, 203, 206, 216, 212],
    [58, 132, 93],
    [70, 63, 105, 66, 107],
):
    for ids in (row, [pairs[i] for i in row]):

        def furrow(t):
            return V(at(t, [face[i] for i in ids])) + toward * 0.0015

        tube(furrow, lambda u: 0.00016 + 0.00055 * sin(u * pi) ** 2, shadow, 18)
        tube(
            lambda t: furrow(t) - Z * 0.0017,
            lambda u: 0.00021 + 0.00044 * sin(u * pi) ** 2,
            rose,
            16,
        )
for i in (127, 356):
    oval(face[i] + pt(0, 0, 0.003), 0.003 * X, 0.003 * Y, 0.005 * Z, skin)


# Hair is parted over the brow, brushed around the ears then gathered
# into two alternating twists at the nape. Bleached tips break the edge.
def cap(u, v):
    a = tau * u
    b = (1.866 - 0.907 * cos(a) + 0.061 * cos(a * 4)) * v
    return skull + pt(
        0.102 * sin(b) * sin(a), 0.113 * sin(b) * cos(a) - 0.009, 0.119 * cos(b)
    )


brush.grid("Part", cap, 53, 22, wisps[1])
bun = skull + pt(-0.018, -0.112, -0.021)
oval(bun, 0.069 * X, 0.058 * Y, 0.067 * Z, wisps[1], 32)
for s in (-1, 1):

    for j in range(58):
        u = j / 57
        phase = rng.random() * tau

        def lock(t):
            b = 1.011 - 2.09 * u + 0.07 * cos(9 * t + phase)
            w = sin(pi * max(0, min(1, t)))
            normal = pt(
                s * (0.96 - 0.31 * u) * w + 0.032 * cos(15 * t + phase),
                sin(b) * (1 - t) - 1.221 * t,
                cos(b) * (1 - t) - 0.271 * t - 0.361 * w * (1 - u),
            )
            normal.normalize()
            base = skull + pt(
                0.107 * normal.x, -0.119 * normal.y - 0.009, 0.124 * normal.z
            )
            free = 0.007 * cos(t * 20 + phase) + 0.0029 * sin(t * 34 + phase)
            return (
                base
                + normal * free
                + pt(
                    0.004 * sin(13 * t + phase),
                    0.008 * sin(t * 18 + phase),
                    0.006 * cos(t * 14 + phase),
                )
            )

        tube(
            lock,
            lambda t: 0.0038 + 0.0011 * sin(t * 18 + phase),
            rng.choice(wisps[1:] + silver[:2]),
            25,
        )
        if j % 2 == 0:
            tube(
                lambda t: lock(t) + pt(0.003 * s, 0.001, 0.004),
                0.0012,
                rng.choice(silver),
                25,
            )
    for j in range(16):
        u = j / 16
        p = skull + pt(s * 0.018, 0.084, 0.076)
        q = skull + pt(s * 0.091, 0.034 + u * 0.024, -0.021 + 0.012 * sin(6 * u))

        def strand(t):
            return p.lerp(q, t) + pt(
                0.029 * s * sin(pi * t) + 0.007 * sin(11 * t + u * 3),
                0.018 * sin(6 * t + 2 * u) + 0.019 * sin(pi * t),
                0.007 * cos(13 * t + u * 5),
            )

        tube(strand, lambda t: 0.0021 - 0.0014 * t, rng.choice(wisps[2:] + silver), 19)
    for j in range(23):
        a = j / 22

        def wisp(t):
            p = cap(s * (0.08 + 0.159 * t), 0.692 + 0.497 * t)
            return p + pt(
                0.008 * sin(16 * t + 11 * a),
                0.012 + 0.011 * sin(15 * t + 9 * a),
                0.009 * sin(17 * t + 12 * a) - 0.032 * t * a,
            )

        tube(
            wisp,
            lambda t: 0.0021 - 0.0017 * t,
            rng.choice(silver if j % 3 else wisps),
            21,
        )
    for j in range(8):
        p = cap(0.217 * s, 0.661)
        q = skull + pt(0.081 * s, -0.008, -0.113 + 0.011 * j)
        tube(
            lambda t: p.lerp(q, t)
            + pt(
                0.015 * sin(17 * t + j),
                0.018 * cos(13 * t + j),
                0.004 * sin(13 * t + j),
            ),
            lambda t: 0.0024 - 0.0019 * t,
            rng.choice(silver + wisps),
            23,
        )
for j in range(59):
    phase = j * tau / 59

    def twist(t):
        a = 1.3 * pi * t + phase + 0.278 * sin(t * 7 + phase * 3)
        b = tau * t + 0.186 * sin(a * 3 + phase * 2)
        return bun + pt(
            0.069 * cos(a) * sin(b), 0.058 * cos(b), 0.067 * sin(a) * sin(b)
        ) * (1 + 0.186 * cos(3 * a + phase))

    tube(twist, 0.0036 if j % 4 else 0.0016, rng.choice(wisps + silver[:2]), 29)
ring(bun + Y * 0.041, X * 0.039, Z * 0.039, 0.0037, brass)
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
    lambda t, v: (316 + 6 * sin(tau * v), 106 - 27 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.199, 0.167, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.004 * cos(14 * a + 12 * v) + 0.003 * sin(9 * a - 17 * v)
    return pt((0.827 * w + r) * cos(a), (0.776 * d + r) * sin(a), z)


patch(
    "Linen tunic",
    bodice,
    67,
    34,
    rear,
    lambda u, v: (333 + 23 * cos(tau * u), 381 - 37 * v),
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


# Uneven tiers of russet and flax. The side seams have their own
# pivots to follow each knee as the basket changes direction.
brush.bone = "Root"
oval(hip, X * 0.201, Y * 0.164, Z * 0.159, reed[1], 22)
for j in range(10):
    brush.bone = f"Hem.{j}"

    def hem(u, v, layer=0):
        a = tau * (j + (u - 0.5) * 1.167) / 10
        r = (
            0.19
            + 0.142 * v
            + 0.026 * layer
            + 0.018 * sin(13 * a + 4 * v)
            + 0.011 * sin(31 * a + 2 * v)
        )
        return pt(
            r * sin(a),
            -0.872 * r * cos(a),
            1.111
            - (0.907 - 0.087 * layer + 0.022 * cos(7 * a) + 0.008 * sin(41 * a)) * v,
        )

    patch("Underskirt", hem, 21, 29, rear, lambda u, v: (248 + 31 * u, 449 + 103 * v))
    tube(lambda t: hem(t, 0.971), 0.0031, oak, 23)
    tufts(lambda t: hem(t, 1), 9, 0.0023, [madder, oak])
    patch(
        "Open overskirt",
        lambda u, v: hem(u, v, 1),
        24,
        18,
        rear,
        lambda u, v: (
            (326 + 26 * u, 428 + 69 * v) if j % 3 else (247 + 33 * u, 473 + 65 * v)
        ),
    )
    tufts(lambda t: hem(t, 1, 1), 13, 0.0021, reed[:3])
brush.bone = "Apron"


def skirt(u, v):
    a = (u - 0.5) * 2.635
    r = 0.218 + 0.157 * v + 0.014 * sin(21 * a + 3 * v) + 0.006 * sin(34 * a - 2 * v)
    return pt(
        r * sin(a),
        0.87 * r * cos(a) + 0.016,
        1.088 - (0.664 - 0.068 * a * a + 0.011 * sin(23 * a)) * v,
    )


patch("Flax apron", skirt, 63, 31, front, lambda u, v: (269 + 107 * u, 268 + 171 * v))
for i in (0.91, 0.961, 0.977):
    tube(lambda u: skirt(u, i), 0.0032, reed[3], 61)
tufts(lambda u: skirt(u, 1), 63, 0.0017, reed[2:])
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(0.217 * cos(a), 0.212 * sin(a), 1.091 + 0.031 * sin(a + 0.8) + 0.069 * v)


patch(
    "Cross belt",
    belt,
    67,
    9,
    front,
    lambda u, v: (339 + 18 * cos(u * tau), 239 + 15 * v),
)
for v in (0, 1):
    tube(lambda u: belt(u, v), 0.0052, oak, 53)
for j in range(13):
    bead(belt(j / 13, 0.5), 0.005, iron)
for s in (-1, 1):
    p = pt(s * 0.17, 0.131, 1.044)
    oval(p, X * 0.051, Y * 0.056, Z * 0.071, oak, 18)
    oval(p + pt(0, 0.025, 0.019), X * 0.059, Y * 0.046, Z * 0.042, reed[1], 19)
    bead(p + pt(0, 0.071, 0.015), 0.009, brass)


# Shoulder shawl. The same edge passes through the hand-stitched
# corner on each trailing panel, right down the back of the figure.
def fringe(fn, n):
    tube(fn, 0.0041, olive, 33)
    for j in range(n):
        u = (j + 0.21) / n
        p = fn(u)
        k = rng.uniform(0.039, 0.081)
        q = p - Z * k + pt(0.012 * sin(j), 0.003 * cos(j), 0)
        tube(
            lambda t: p.lerp(q, t) + X * 0.003 * sin(t * 13),
            lambda t: 0.0038 - 0.0022 * t,
            rng.choice([olive, moss, straw]),
            9,
        )
        bead(p.lerp(q, 0.694), 0.0047, olive)


def leaf(p, q, width, m):
    x = (q - p).normalized().cross(toward)
    if x.length < 0.1:
        x = X
    x = x.normalized()
    brush.grid(
        "Leaf",
        lambda u, v: p.lerp(q, u)
        + sin(pi * u) * (x * width * (v * 2 - 1) + toward * 0.003 * sin(pi * v)),
        6,
        3,
        m,
    )


def motif(fn, normal, n):
    tube(fn, 0.0025, olive, 49)
    for j in range(n):
        u = (j + 0.5) / n
        p = fn(u)
        tangent = (fn(u + 0.011) - fn(u - 0.011)).normalized()
        side = tangent.cross(normal).normalized()
        for s in (-1, 1):
            q = p + side * 0.021 * s + tangent * 0.019
            tube(
                lambda t: p.lerp(q, t)
                + sin(pi * t) * (0.004 * normal + 0.005 * side * s),
                lambda t: 0.001 + 0.002 * sin(pi * t),
                straw,
                7,
            )
        bead(p + normal * 0.003, 0.0038, straw)


brush.bone = "Spine"
for i in range(9):
    brush.bone = f"Rear drape.{i}"

    def mantle(u, v):
        a = (i - 4 + (u - 0.5) * 1.208) * 0.384
        r = (
            0.237
            + 0.156 * v
            + 0.017 * sin(13 * a - 6 * v)
            + 0.009 * sin(19 * a + 3 * v)
        )
        z = (
            1.513
            - (0.684 - 0.248 * sin(a) + 0.221 * abs(a / 1.7) + 0.021 * cos(11 * a)) * v
        )
        return pt(r * sin(a), -0.815 * r * cos(a) - 0.047 - 0.037 * v, z)

    patch(
        "Torn green worsted",
        mantle,
        19,
        25,
        rear,
        lambda u, v: (364 + 27 * u, 278 + 112 * v),
    )
    fringe(lambda u: mantle(u, 1), 8)
    motif(lambda u: mantle(u, 0.921), Y, 4)
brush.bone = "Spine"


def yoke(u, v):
    a = (u - 0.5) * pi
    r = 0.114 + 0.182 * v + 0.013 * cos(14 * a + 9 * v)
    return pt(
        r * sin(a),
        -0.758 * r * cos(a) - 0.017,
        1.552 - 0.204 * v - 0.127 * v * sin(a) - 0.024 * cos(4 * a + 7 * v),
    )


patch("Folded back", yoke, 57, 22, rear, lambda u, v: (266 + 117 * u, 122 + 96 * v))
fringe(lambda u: yoke(u, 1), 26)
motif(lambda u: yoke(u, 0.82), Y, 14)
for j in range(3):

    def cowl(u, v):
        a = u * tau
        r = 0.166 - 0.025 * j + 0.011 * sin(5 * v) + 0.008 * cos(8 * a + 5 * v)
        return pt(
            r * cos(a),
            0.876 * r * sin(a) + 0.009,
            1.442
            + 0.044 * j
            + 0.073 * v
            + 0.029 * cos(a + j)
            + 0.011 * sin(4 * a + 6 * v),
        )

    patch(
        "Rolled shawl",
        cowl,
        63,
        12,
        front,
        lambda u, v: (298 + 25 * cos(tau * u), 116 + 19 * v),
    )
    patch(
        "Roll return",
        lambda u, v: cowl(u, 1).lerp(
            pt(0.059 * cos(u * tau), 0.056 * sin(u * tau), 1.544), v
        )
        + 0.008 * Z * sin(pi * v),
        53,
        6,
        front,
        lambda u, v: (322 + 15 * cos(tau * u), 119 + 13 * v),
    )
    tube(lambda u: cowl(u, 0.884), 0.0041, moss, 64)
for s in (-1, 1):
    brush.bone = "Arm." + str(s)
    a, e, _, _ = arms[str(s)]
    shaft = (e - a).normalized()
    outside = (X * s - shaft * X.dot(shaft) * s).normalized()
    forward = outside.cross(shaft) * (-s)

    def flank(u, v):
        angle = (u - 0.5) * 3.898
        r = 0.102 + 0.015 * v + 0.006 * sin(9 * angle + 4 * v)
        top = a - shaft * 0.034
        length = 0.741 - 0.046 * s + 0.062 * sin(3 * angle)
        return top.lerp(e, length * v) + r * (
            outside * cos(angle) + forward * sin(angle)
        )

    patch(
        "Wrapped sleeve", flank, 38, 22, rear, lambda u, v: (371 + 24 * u, 271 + 83 * v)
    )
    patch(
        "Shoulder return",
        lambda u, v: flank(u, 0).lerp(a + pt(-0.088 * s, 0.005, 0.063), v)
        + Z * 0.031 * sin(v * pi),
        34,
        11,
        rear,
        lambda u, v: (367 + 22 * u, 302 + 21 * v),
    )
    fringe(lambda u: flank(u, 1), 14)
    motif(lambda u: flank(u, 0.868), X * s, 8)
    brush.bone = "Spine"

    def seam(u, v):
        angle = (u - 0.5) * pi
        r = 0.097 + 0.069 * v
        return pt(
            (0.15 + r * cos(angle)) * s,
            r * sin(angle),
            1.529 - 0.151 * v + 0.024 * sin(4 * angle + v),
        )

    patch("Shawl return", seam, 33, 18, rear, lambda u, v: (360 + 24 * u, 266 + 72 * v))
    tube(lambda t: seam(t, 0.963), 0.0041, olive, 34)

    def fold(u, v):
        a = (u - 0.5) * 3.794
        return pt(
            s * (0.27 - 0.061 * v) * sin(a),
            (0.212 - 0.076 * v) * cos(a)
            + 0.013
            + 0.026 * sin(v * pi)
            - 0.016 * s
            + 0.005 * cos(8 * u),
            1.379 - 0.073 * sin(a) + 0.093 * v + 0.009 * cos(6 * u + 7 * v),
        )

    patch("Cross fold", fold, 35, 9, front, lambda u, v: (306 + 36 * u, 135 + 22 * v))
    tube(lambda u: fold(u, 0.031), 0.005, olive, 34)
    motif(lambda u: fold(u, 0.221), toward, 11)
brush.bone = "Satchel"


def bag(u, v):
    a = tau * u
    r = 0.091 + 0.011 * sin(5 * a + v * 6)
    return pt(
        -0.083 + r * cos(a),
        0.265 + 0.065 * sin(a),
        1.019 - 0.211 * v + 0.031 * abs(cos(a)),
    )


patch(
    "Herb pocket",
    bag,
    33,
    16,
    front,
    lambda u, v: (297 + 24 * cos(tau * u), 315 + 34 * v),
)
for i in (0, 1):
    tube(lambda u: bag(u, i), 0.005, oak, 32)
    brush.grid(
        "Inside",
        lambda u, v: bag(u, i).lerp(pt(-0.082, 0.271, 0.988 - i * 0.174), v),
        31,
        8,
        reed[1],
    )
    tube(
        lambda t: bag(i * 0.5, 0).lerp(
            pt(-0.082 + 0.067 * (1 - 2 * i), 0.195, 1.144), t
        ),
        0.009,
        reed[2],
    )
brush.bone = "Feverfew"
for j in range(19):
    h = pt(-0.206, 0.183, 1.033)
    q = h + pt(
        -0.061 + 0.051 * sin(j * 9), 0.05 * cos(j * 4), -0.195 - 0.037 * sin(7 * j)
    )
    tube(lambda t: h.lerp(q, t) + pt(0.017 * sin(4 * t), 0, 0), 0.0023, olive, 8)
    leaf(q + Z * 0.043, q, 0.006, straw)
    for i in range(4):
        a = tau * i / 4
        oval(
            q + pt(0.007 * cos(a), 0, 0.007 * sin(a)),
            X * 0.005,
            Y * 0.003,
            Z * 0.005,
            cream,
            6,
        )
    bead(q + toward * 0.003, 0.0047, straw)
# A slim collecting strap crosses beneath the shawl to the dried herbs.
brush.bone = "Spine"


def strap(u, v):
    return pt(
        0.167 - 0.343 * u + 0.033 * (v - 0.5),
        0.096 + 0.103 * u + 0.031 * sin(pi * u),
        1.515 - 0.391 * u + 0.019 * v,
    )


brush.grid("Collecting strap", strap, 30, 6, reed[2])
for j in [0, 1]:
    tube(lambda t: strap(t, j), 0.0033, oak, 34)
for j in range(7):
    bead(strap(0.521 + 0.071 * j, 0.5), 0.004, iron)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    patch(
        "Breeches",
        arc(
            a,
            k - Z * 0.088,
            lambda u, v: 0.092 - 0.017 * u + 0.009 * sin(v * tau * 8 + u * 6),
        ),
        28,
        26,
        rear,
        lambda u, v: (279 + 15 * sin(v * tau), 487 + 52 * u),
    )

    oval(k - Z * 0.023, 0.079 * X, 0.079 * Y, 0.099 * Z, ash)
    brush.bone = "Shin." + s
    patch(
        "Gaiters",
        arc(h, k, lambda u, v: 0.055 + 0.017 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (271 + 9 * cos(v * tau), 579 - 31 * u),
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
                (0, 0.066, 0.131, 0.052),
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
        lambda u, v: (265 + 11 * sin(tau * u), 602 - 23 * v),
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
            0.074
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
        lambda u, v: (411 + 9 * sin(v * tau), 246 + 23 * u),
    )
    oval(a, 0.089 * X, 0.089 * Y, 0.074 * Z, moss)
    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (235 + 10 * sin(tau * v), 214 + 29 * t),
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
            lambda u, v: (248 + 11 * cos(v * tau), 217 + 18 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.051 * X, 0.051 * Y, 0.052 * Z, skin, 16)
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
        lambda t, v: (414 + 6 * sin(v * tau), 275 + 37 * t),
    )
    brush.bone = "Hand." + s
    axis = handles[s]
    spread = -X if sign == 1 else pt(0.856, 0, -0.517)
    bend = Z if sign == 1 else toward
    oval(w, X * 0.034, Y * 0.036, Z * 0.032, skin)
    oval(w.lerp(h, 0.637), axis * 0.049, spread * 0.034, bend * 0.035, skin, 18)
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        base = h + axis * (0.032 - 0.021 * j)

        def curl(t):
            a = t * 4.317 - 1.127
            return (
                base
                + spread * 0.026 * cos(a)
                + bend * (0.026 * sin(a) * (-1 if sign == 1 else 1))
                + axis * 0.004 * sin(6 * t)
            )

        tube(curl, lambda t: 0.0123 - 0.002 * t - 0.0004 * j, skin, 14)
        for t in (0.274, 0.62, 0.985):
            bead(curl(t), 0.011 - 0.001 * t - 0.00036 * j, skin)
        oval(
            curl(0.896) - spread * 0.009,
            axis * 0.006,
            bend * 0.007,
            spread * 0.002,
            rose,
        )
        tube(
            lambda t: w.lerp(curl(0.177), t) + spread * 0.019 * sin(t * pi),
            0.0024,
            skin,
            9,
        )
    brush.bone = "Thumb." + s

    def thumb(t):
        return (
            h
            + axis * (0.043 - 0.049 * t)
            - spread * (0.023 + 0.007 * sin(t * pi))
            + bend * (0.022 + 0.011 * sin(pi * t))
        )

    tube(thumb, lambda t: 0.0145 - 0.003 * t, skin)
    bead(thumb(1), 0.011, skin)
    oval(
        thumb(0.867) - spread * 0.011, axis * 0.007, bend * 0.007, spread * 0.002, rose
    )
# A small moon-shaped emblem in the crook of the closed right hand.
brush.bone = "Implement"
tube(lambda t: right_fist + handles["-1"] * (t - 0.435) * 0.176, 0.015, oak, 15)
for i in (-1, 1):
    ring(
        right_fist + handles["-1"] * 0.063 * i,
        toward * 0.015,
        pt(0.013, 0, -0.008),
        0.0024,
        brass,
        15,
    )
moon = right_fist + pt(0.042, 0.002, 0.156)


def crescent(u, v):
    a = (u - 0.5) * pi * 1.139
    r = 0.064 + 0.034 * v * abs(sin(pi * u)) ** 0.691
    return moon + pt(r * cos(a), 0.002 + 0.006 * sin(pi * v), r * sin(a))


brush.grid("Harvest moon", crescent, 37, 6, tin)
tube(lambda u: crescent(u, 1), 0.0028, silver[3], 36)
tube(lambda u: crescent(u, 0), 0.0031, iron, 36)
bead(crescent(0.123, 0.513), 0.006, brass)
# Willow wands over and under the ribs, open rim, tied ears and
# wrapped handle. Nothing solid behind the trailing flower heads.
brush.bone = "Basket"
origin = basket_grip - Z * 0.149


def willow(u, v, r=0):
    a = tau * u
    radius = 0.112 + 0.038 * v + 0.005 * sin(7 * a + v) + r
    return origin + pt(
        radius * cos(a), 0.902 * radius * sin(a), 0.198 * (v - 1) + 0.004 * sin(3 * a)
    )


brush.grid("Inside willow", lambda u, v: willow(u, v, -0.006), 46, 11, reed[1])
brush.grid(
    "Woven base", lambda u, v: willow(u, 0).lerp(origin - Z * 0.2, v), 47, 6, reed[2]
)
for j in range(24):
    tube(lambda t: willow(j / 24, t, 0.004), 0.0052, reed[2 + j % 3], 13)
for j in range(14):
    tube(
        lambda t: willow(t, (j + 0.5) / 14, 0.007 * sin(12 * tau * t + j * pi)),
        0.0069,
        reed[1 + j % 4],
        94,
    )
for v in (0, 1):
    for s in (-1, 1):
        tube(
            lambda t: willow(t, v, 0.005 * cos(26 * tau * t) * s)
            + Z * 0.005 * sin(26 * tau * t) * s,
            0.0056,
            straw if s == 1 else oak,
            161,
        )


def hoop(t):
    a = pi * (t - 0.5)
    return basket_grip + pt(0, 0.141 * sin(a), -0.156 * (1 - cos(a)))


tube(hoop, 0.013, oak, 32)
for j in range(2):
    tube(
        lambda t: hoop(t)
        + 0.011
        * pt(
            cos(tau * 23 * t + pi * j),
            sin(pi * (t - 0.5)) * sin(tau * 23 * t + pi * j),
            cos(pi * (t - 0.5)) * sin(tau * 23 * t + pi * j),
        ),
        0.0034,
        reed[3 + j],
        134,
    )
for u in (0.25, 0.75):
    p = willow(u, 0.964, 0.009)
    for i in range(3):
        ring(p - Z * 0.009 * i, X * 0.022, Y * 0.019, 0.0043, oak, 18)
for j in range(26):
    a = j * tau / 26
    p = origin + pt(0.097 * cos(a), 0.083 * sin(a), -0.092)
    q = p + pt(0.067 * cos(a), 0.068 * sin(a), rng.uniform(0.113, 0.218))
    tube(lambda t: p.lerp(q, t), 0.0022, olive, 7)
    leaf(p.lerp(q, 0.336), q, 0.017, rng.choice([moss, olive, reed[2]]))
# A tilted, tied sheaf with alternating buds and longer ochre seed stems.
brush.bone = "Lavender"
tie = origin + toward * 0.136
for j in range(17):
    phi = tau * j / 17
    p = tie + pt(0.074 * cos(phi), 0.024 * sin(phi), 0.025 * sin(9 * j))
    q = p + pt(
        -0.063 + 0.055 * sin(7 * j),
        0.068 + 0.016 * cos(13 * j),
        -0.182 + 0.041 * sin(11 * j),
    )

    def stem(t):
        return p.lerp(q, t) + pt(
            0.019 * sin(pi * t), 0.036 * sin(pi * t), 0.027 * sin(t * pi)
        )

    tube(lambda t: stem(t), 0.0027, olive, 12)
    tube(lambda t: p.lerp(hoop(0.619), t), 0.0019, straw, 11)
    leaf(stem(0.313), stem(0.581) + X * 0.02, 0.008, olive)
    for k in range(7):
        b = stem(0.612 + 0.059 * k) + pt(0.009 * cos(k * 3), 0.009 * sin(k * 2), 0)
        oval(
            b,
            X * 0.008,
            Y * 0.008,
            Z * 0.012,
            lavender[(k + j) % 4] if j % 4 else straw,
            7,
        )
ring(hoop(0.61), X * 0.019, Y * 0.017, 0.003, straw)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    walk = float(name == "Move")
    stride = sin(p) * walk
    bounce = walk * sin(p) ** 2
    breath = idle * sin(2 * p)
    # Notice a loose bundle, lift the handle to inspect it, then look up.
    glance = beat("Idle", 0.081, 0.296, 0.448, 0.626)
    gather = beat("Idle", 0.232, 0.391, 0.49, 0.731)
    look = beat("Idle", 0.588, 0.766, 0.837, 0.98)
    # Raise the basket, take one step and sweep the trailing lavender
    # across the path. Leaves follow the arm through the change of direction.
    open_out = beat("Attack", 0, 0.215, 0.386, 0.524)
    lift = beat("Attack", 0.127, 0.316, 0.37, 0.524)
    drive = beat("Attack", 0.321, 30 / 58, 0.52, 0.743)
    sweep = beat("Attack", 0.517, 0.644, 0.674, 0.874)
    plant = beat("Attack", 0.196, 0.46, 0.681, 0.944)
    step = beat("Attack", 0.196, 0.331, 0.349, 0.46) + beat(
        "Attack", 0.681, 0.819, 0.833, 0.944
    )
    draw = beat("Attack", 0.627, 0.77, 0.811, 0.981)
    # Catch the swaying load on the hip. Keep the closed hand tucked away.
    hurt = beat("Hit", 0, 0.181, 0.23, 0.584)
    catch = beat("Hit", 0.137, 0.372, 0.431, 0.771)
    recover = beat("Hit", 0.441, 0.677, 0.725, 1)
    # Lift a spray of flowers to the light, turn it and nod to the courtyard.
    bloom = beat("Victory", 0.014, 0.381, 0.583, 0.859)
    turn = beat("Victory", 0.219, 0.491, 0.602, 0.789)
    nod = beat("Victory", 0.536, 0.652, 0.677, 0.799)
    salute = beat("Victory", 0.653, 0.911)
    sway = beat("Yield", 0.02, 0.193, 0.236, 0.539)
    sink = beat("Yield", 0.174, 0.78)
    bow = beat("Yield", 0.514, 0.953)
    shift = pt(
        0.049 * stride
        + 0.012 * glance
        - 0.041 * open_out
        + 0.067 * lift
        - 0.018 * drive
        - 0.047 * sweep
        + 0.031 * draw
        - 0.079 * hurt
        + 0.052 * recover
        - 0.036 * bloom
        + 0.027 * salute
        - 0.059 * sway
        + 0.078 * sink,
        0.021 * bounce
        + 0.018 * glance
        - 0.023 * open_out
        - 0.05 * lift
        + 0.076 * plant
        + 0.177 * drive
        + 0.077 * sweep
        - 0.029 * draw
        - 0.07 * hurt
        - 0.049 * bloom
        + 0.037 * nod
        - 0.067 * sink,
        0.007 * breath
        - 0.034 * bounce
        - 0.017 * glance
        - 0.028 * open_out
        - 0.023 * lift
        - 0.047 * plant
        - 0.066 * drive
        - 0.038 * sweep
        - 0.042 * draw
        - 0.064 * catch
        - 0.021 * bloom
        - 0.023 * nod
        - 0.082 * sway
        - 0.103 * sink
        - 0.018 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.094 * stride
        + 0.223 * glance
        - 0.201 * look
        + 0.448 * open_out
        + 0.148 * lift
        - 0.312 * drive
        - 0.506 * sweep
        - 0.061 * draw
        + 0.264 * hurt
        - 0.149 * recover
        + 0.251 * bloom
        - 0.382 * turn
        + 0.146 * salute
        - 0.184 * sway
        + 0.186 * sink
    )
    pitch = (
        0.024 * breath
        + 0.059 * bounce
        + 0.11 * glance
        - 0.048 * look
        + 0.066 * open_out
        - 0.124 * lift
        + 0.212 * drive
        + 0.069 * sweep
        + 0.176 * draw
        - 0.211 * hurt
        + 0.122 * catch
        - 0.143 * bloom
        + 0.154 * nod
        + 0.037 * salute
        - 0.123 * sway
        + 0.309 * sink
        + 0.218 * bow
    )
    lean = (
        0.059 * stride
        + 0.071 * glance
        - 0.034 * look
        - 0.144 * open_out
        - 0.082 * lift
        + 0.077 * drive
        - 0.14 * sweep
        + 0.181 * draw
        - 0.201 * hurt
        + 0.107 * recover
        - 0.151 * bloom
        + 0.043 * turn
        + 0.081 * salute
        + 0.176 * sway
        + 0.181 * sink
    )
    key("Spine", Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean))
    key(
        "Head",
        Q(
            Z,
            -0.658 * yaw
            + 0.189 * glance
            - 0.288 * look
            - 0.121 * open_out
            - 0.089 * sweep
            + 0.176 * draw
            + 0.14 * hurt
            + 0.211 * bloom
            - 0.112 * salute
            + 0.117 * sink,
        )
        @ Q(
            X,
            -0.624 * pitch
            + 0.024 * breath
            + 0.301 * glance
            - 0.087 * look
            + 0.099 * open_out
            + 0.101 * sweep
            + 0.137 * catch
            - 0.13 * bloom
            + 0.268 * nod
            + 0.043 * salute
            + 0.236 * bow,
        )
        @ Q(
            Y,
            -0.531 * lean
            + 0.097 * glance
            + 0.062 * lift
            + 0.181 * catch
            - 0.119 * turn
            - 0.192 * bow,
        ),
    )
    drift = (
        0.024 * breath
        + 0.116 * stride
        - 0.069 * gather
        + 0.138 * open_out
        - 0.201 * lift
        + 0.186 * drive
        - 0.38 * sweep
        + 0.149 * draw
        + 0.206 * hurt
        - 0.313 * catch
        + 0.147 * recover
        + 0.214 * bloom
        - 0.146 * turn
        + 0.091 * salute
        + 0.144 * sway
        - 0.201 * bow
    )
    for j in range(9):
        a = (j - 4) * 0.384
        lag = beat(
            "Attack", 0.267 + 0.024 * j, 0.509 + 0.018 * j, 0.579 + 0.012 * j, 0.922
        )
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.052 * bounce
                + 0.099 * stride * sin(a)
                + 0.343 * drift
                + 0.137 * lag
                + 0.121 * draw
                + 0.281 * catch
                + 0.186 * sink
                - pitch * 0.411,
            )
            @ Q(
                Y,
                -0.068 * stride
                + 0.067 * glance
                - 0.204 * lift
                + 0.215 * lag
                + 0.223 * sweep
                - 0.142 * draw
                + 0.147 * hurt
                - 0.09 * recover
                - 0.117 * bloom
                + 0.106 * nod
                - 0.081 * sway
                + 0.061 * bow
                - sin(a)
                * (
                    0.035 * glance
                    + 0.159 * open_out
                    + 0.077 * drive
                    + 0.104 * hurt
                    + 0.117 * sink
                ),
            ),
        )
    for j in range(10):
        a = tau * j / 10
        key(
            f"Hem.{j}",
            Q(
                X,
                0.144 * stride * sin(a)
                + 0.243 * drift
                - 0.101 * plant
                - 0.159 * drive
                - 0.092 * sweep
                - 0.067 * catch
                - 0.039 * sink
                + 0.233 * cos(a) * sink,
            )
            @ Q(
                Y,
                -0.031 * stride
                - sin(a)
                * (
                    0.052 * bounce
                    + 0.081 * lift
                    + 0.079 * drive
                    + 0.107 * draw
                    + 0.139 * catch
                    + 0.076 * bloom
                    + 0.214 * sink
                ),
            ),
        )
    key(
        "Apron",
        Q(
            X,
            -0.183 * bounce
            - 0.167 * plant
            - 0.123 * drive
            - 0.137 * sweep
            + 0.091 * lift
            + 0.12 * drift
            - 0.234 * sink,
        )
        @ Q(
            Y,
            -0.119 * stride
            + 0.094 * lift
            - 0.119 * drive
            + 0.086 * sweep
            + 0.077 * catch
            + 0.094 * turn
            - 0.073 * bow,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.451 * drift
            - 0.204 * plant
            - 0.144 * drive
            - 0.109 * sweep
            - 0.286 * sink,
        )
        @ Q(Y, -0.081 * stride + 0.126 * drive + 0.148 * hurt + 0.06 * bloom),
    )
    key(
        "Feverfew",
        Q(
            X,
            0.69 * drift - 0.213 * plant - 0.181 * drive - 0.089 * catch - 0.286 * sink,
        )
        @ Q(
            Y,
            -0.063 * stride
            + 0.117 * open_out
            + 0.147 * drive
            + 0.167 * catch
            + 0.116 * sink,
        ),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.018 * plant, 0.377 * plant, 0.069 * step) if s == "1" else V())
            - shift
        )
        # Keep both links at their cut length as the herbalist kneels.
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
        sign = int(s)
        if sign > 0:
            target = w + pt(
                0.031 * walk
                + 0.018 * stride
                + 0.059 * bounce
                + 0.023 * glance
                + 0.019 * gather
                + 0.16 * open_out
                + 0.021 * lift
                - 0.244 * drive
                - 0.183 * sweep
                + 0.149 * draw
                + 0.085 * hurt
                + 0.11 * catch
                + 0.097 * recover
                - 0.196 * bloom
                - 0.049 * turn
                + 0.042 * salute
                + 0.087 * sway
                + 0.17 * sink,
                -0.079 * stride
                + 0.023 * breath
                + 0.07 * glance
                + 0.114 * gather
                - 0.052 * open_out
                + 0.161 * lift
                + 0.328 * drive
                + 0.274 * sweep
                + 0.136 * draw
                + 0.117 * hurt
                + 0.057 * catch
                + 0.219 * bloom
                + 0.113 * turn
                + 0.117 * salute
                - 0.076 * sway
                + 0.112 * sink,
                0.041 * bounce
                + 0.011 * breath
                + 0.074 * glance
                + 0.091 * gather
                + 0.188 * open_out
                + 0.307 * lift
                + 0.382 * drive
                + 0.196 * sweep
                + 0.146 * draw
                + 0.202 * hurt
                + 0.112 * catch
                + 0.03 * recover
                + 0.558 * bloom
                + 0.054 * turn
                + 0.119 * salute
                + 0.161 * sway
                + 0.146 * sink
                + 0.047 * bow,
            )
            swing = (
                Q(
                    Z,
                    -0.11 * stride
                    + 0.156 * glance
                    + 0.243 * lift
                    + 0.131 * drive
                    - 0.192 * sweep
                    + 0.227 * hurt
                    - 0.173 * turn
                    + 0.111 * salute,
                )
                @ Q(
                    X,
                    0.239 * stride
                    - 0.051 * breath
                    - 0.113 * gather
                    + 0.175 * open_out
                    - 0.187 * lift
                    - 0.841 * drive
                    - 0.17 * sweep
                    - 0.111 * draw
                    - 0.306 * hurt
                    + 0.221 * catch
                    - 0.171 * bloom
                    + 0.223 * turn
                    - 0.087 * salute
                    + 0.163 * sway
                    - 0.201 * sink,
                )
                @ Q(
                    Y,
                    0.067 * stride
                    - 0.121 * glance
                    - 0.287 * open_out
                    - 0.091 * lift
                    + 0.017 * drive
                    + 0.334 * sweep
                    - 0.219 * draw
                    - 0.064 * hurt
                    + 0.201 * catch
                    - 0.213 * bloom
                    + 0.137 * turn
                    - 0.197 * salute
                    - 0.126 * sway
                    + 0.096 * sink,
                )
            )
        else:
            target = w + pt(
                -0.031 * stride
                + 0.018 * glance
                + 0.037 * gather
                - 0.034 * look
                - 0.126 * open_out
                - 0.228 * lift
                - 0.374 * drive
                - 0.442 * sweep
                - 0.153 * draw
                - 0.111 * hurt
                - 0.068 * recover
                - 0.061 * bloom
                - 0.214 * salute
                - 0.266 * sway
                - 0.235 * sink,
                0.011 * breath
                + 0.026 * stride
                + 0.071 * gather
                + 0.043 * look
                - 0.011 * open_out
                - 0.068 * lift
                - 0.194 * drive
                - 0.103 * sweep
                - 0.07 * draw
                + 0.063 * hurt
                - 0.038 * catch
                + 0.031 * bloom
                + 0.092 * salute
                - 0.159 * sway
                - 0.167 * sink,
                0.012 * breath
                + 0.009 * stride
                - 0.031 * glance
                - 0.064 * gather
                + 0.059 * look
                + 0.042 * open_out
                + 0.113 * lift
                + 0.045 * drive
                + 0.132 * sweep
                - 0.107 * draw
                + 0.128 * hurt
                + 0.042 * catch
                + 0.067 * bloom
                + 0.039 * turn
                + 0.141 * salute
                - 0.146 * sway
                - 0.282 * sink,
            )
            swing = (
                Q(
                    Z,
                    0.044 * stride
                    + 0.094 * glance
                    - 0.091 * lift
                    - 0.192 * drive
                    + 0.094 * sweep
                    + 0.211 * hurt
                    - 0.157 * turn
                    - 0.317 * salute
                    + 0.193 * sink,
                )
                @ Q(
                    Y,
                    0.067 * stride
                    + 0.119 * gather
                    - 0.13 * look
                    - 0.494 * open_out
                    - 0.343 * lift
                    - 1.31 * drive
                    - 1.436 * sweep
                    - 0.653 * draw
                    - 0.122 * hurt
                    - 0.134 * bloom
                    - 0.956 * salute
                    - 1.236 * sway
                    - 1.674 * sink,
                )
                @ Q(
                    X,
                    0.032 * breath
                    - 0.11 * glance
                    + 0.117 * lift
                    + 0.302 * drive
                    + 0.223 * hurt
                    - 0.176 * turn
                    + 0.332 * sink,
                )
            )
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        guide = pt(sign * (0.172 + 0.111 * lift + 0.071 * drive), -0.064, -0.264)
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
            lower.inverted() @ swing,
            lower.inverted() @ (target - joint) - (w - e),
        )
        curl = (
            0.052 * breath
            + 0.059 * stride
            + 0.084 * gather
            + 0.117 * lift
            + 0.159 * drive
            + 0.15 * catch
            - 0.074 * bloom
            + 0.107 * salute
            - 0.089 * bow
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(handles[s], curl * sign * (0.551 + 0.043 * j)))
        key("Thumb." + s, Q(X, -0.46 * curl))
    key("Basket")
    key("Implement")
    key(
        "Lavender",
        Q(
            X,
            0.164 * stride
            + 0.083 * breath
            - 0.2 * glance
            + 0.101 * gather
            + 0.227 * open_out
            + 0.161 * lift
            + 0.187 * drive
            - 0.393 * sweep
            + 0.198 * draw
            + 0.271 * hurt
            - 0.311 * catch
            - 0.111 * bloom
            + 0.174 * turn
            - 0.269 * salute
            + 0.15 * sway
            - 0.166 * bow,
        )
        @ Q(
            Y,
            -0.126 * stride
            - 0.113 * lift
            - 0.382 * drive
            + 0.121 * sweep
            + 0.103 * draw
            + 0.221 * catch
            + 0.163 * turn
            + 0.114 * sink,
        ),
    )


bake(rig, (116, 37, 58, 21, 84, 63), pose)
