"""Una Dorr and Halric Penn. Run from their restored studio blends alongside Alma."""

import bpy, bmesh, sys, random
from math import sin, cos, pi
from mathutils import Vector as V, Matrix
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import fit_face, paint, uv

src = Path(bpy.data.filepath)
actor = src.stem
una = actor == "una_dorr"
assert una or actor == "halric_penn"
folder = src.parent
rng = random.Random(239 if una else 628)
o = bpy.data.objects["geometry_0"]
assert len(o.data.vertices) == (24428 if una else 31805)
rig = o.find_armature()
brush = portrait(rig)
concept = paint("Original portrait", folder / "march-concepts" / f"{actor}.webp")
rear = paint("Reverse painting", folder / "march-back-paintings" / f"{actor}-rear.webp")
for part in list(bpy.context.scene.objects):
    if part.type == "MESH" and part != o:
        bpy.data.objects.remove(part, do_unlink=True)
bm = bmesh.new()
bm.from_mesh(o.data)


def remove(p):
    x, y, z = p
    if una:
        return (
            (x < -0.337 and z > 0.995 and y < 0.018)
            or (x < 0 and z < 0.169)
            or (x < -0.234 and y < -0.07 and z < 0.212)
        )
    return (
        z > 1.461
        or (x < -0.136 and z < 1.241)
        or (x > 0.482 and z > 1.192)
        or (x > 0.17 and y < -0.216 and 1 < z < 1.32)
    )


bmesh.ops.delete(bm, geom=[v for v in bm.verts if remove(v.co)], context="VERTS")
for v in bm.verts:
    x, y, z = v.co
    if y > 0:
        v.co.y *= 0.78 if una else 0.69
    if not una and z < 0.13 and x > 0.252:
        v.co.x = 0.413 + (x - 0.413) * 0.72
        v.co.y = 0.069 + (y - 0.069) * 0.7
        v.co.z += 0.028
    if una and x < -0.294 and y < -0.063 and z < 1.0:
        v.co.x = max(-0.337, x)
        v.co.y += min(1, (-x - 0.294) / 0.051) * 0.087
bm.to_mesh(o.data)
bm.free()
pivot = V((0.041, -0.022, 1.559) if una else (0.307, -0.157, 1.592))
local, right, forward, up, verts, skin = fit_face(
    folder,
    actor,
    rig,
    brush,
    concept,
    pivot,
    0.17 if una else 0.36,
    -0.053 if una else 0.027,
    1.92 if una else 1.87,
    False,
    0.52,
    0.0039 if una else 0.0057,
)
xaxis = V((1, 0, 0))
yaxis = V((0, 1, 0))


def oval(p, size, mat, n=24):
    def point(t, v):
        a, b = t * 2 * pi, pi * v
        return (
            p
            + right * (cos(a) * sin(b) * size[0])
            + forward * (sin(a) * sin(b) * size[1])
            + up * (cos(b) * size[2])
        )

    return brush.grid("Volume", point, n, n // 2, mat)


def rod(a, b, r, m):
    brush.tube("Edge", lambda t: a.lerp(b, t), lambda t: r, m, 8)


oak = material("Smoked oak", (0.091, 0.042, 0.023))
iron = material("Black iron", (0.034, 0.026, 0.023))
brass = material("Dull brass", (0.324, 0.174, 0.052))
cloth = material("Apron linen", (0.399, 0.286, 0.175))
palm = material("Sun-browned", (0.258, 0.115, 0.073))
wool = material(
    "Garnet wool" if una else "Olive wool",
    (0.087, 0.024, 0.018) if una else (0.067, 0.059, 0.029),
)
locks = [
    material(
        "Hair",
        tuple(c * s for c in ((0.069, 0.038, 0.021) if una else (0.177, 0.12, 0.086))),
    )
    for s in [0.35, 0.54, 0.77, 1.1, 1.53]
]
oval(local(0, -0.025, 0.008), (0.09, 0.086, 0.112), locks[0])
oval(local(0, 0.002, -0.021), (0.074, 0.057, 0.077), skin)
for side in [-1, 1]:
    oval(local(0.075 * side, 0, 0), (0.019, 0.018, 0.033), palm)
    for j in range(56):
        phase = rng.uniform(0, 6.28)
        length = rng.uniform(0.137, 0.202) if una else rng.uniform(0.18, 0.248)

        def lock(t):
            a = side * (0.658 + j * 0.073 + 0.065 * sin(13 * t + phase))
            if not una:
                # A continuous arc from the part across the temples to the nape.
                a = side * (0.86 + j * 0.041 + 0.062 * sin(13 * t + phase))
                w = min(1, 0.18 + t * 2.26)
                return local(
                    (0.093 + 0.004 * sin(18 * t + phase)) * sin(a) * w,
                    (0.097 * cos(a) + 0.004 * sin(t * 24 + phase)) * w - 0.022,
                    0.114
                    + 0.004 * sin(j * 1.33)
                    - length * (0.37 * t + 0.63 * t * t)
                    + 0.006 * sin(15 * t + phase),
                )
            return local(
                (0.087 + 0.006 * sin(t * 18 + phase)) * sin(a),
                0.092 * cos(a) - 0.019 + 0.007 * sin(t * 24 + phase),
                0.097
                + 0.011 * sin(j * 1.33)
                - t * length
                + 0.008 * sin(t * 17 + phase),
            )

        brush.tube(
            "Tumbling curl",
            lock,
            lambda t: 0.0073 * (1 - t * t) * (0.3 + 0.7 * min(1, t * 5)) + 0.0006,
            rng.choice(locks),
            30,
        )
brush.bone = "Spine"
oval(local(0, -0.02, -0.131), (0.07, 0.079, 0.138), skin)
brush.bone = "Head"
if una:

    def cap(t, v):
        a = t * pi * 2
        b = v * (1.95 - 0.79 * cos(a))
        w = sin(b) * (0.137 + 0.011 * sin(13 * a + 4 * v) + 0.005 * cos(21 * a))
        return local(
            w * sin(a),
            w * cos(a) - 0.015,
            0.114 * cos(b) + 0.048 + 0.013 * sin(8 * a) * v - 0.022 * sin(a) * v,
        )

    bonnet = brush.grid("Gathered cap", cap, 112, 26, rear)
    uv(
        bonnet,
        lambda i: (
            0.49 + 0.059 * sin(2 * pi * (i % 113) / 112),
            0.968 - 0.048 * (i // 113) / 26,
        ),
    )
    brush.tube("Ruffled binding", lambda t: cap(t, 1), lambda t: 0.008, cloth, 114)
else:
    # Thin rims stand clear of the lids and follow the tilt between the eyes.
    centers = []
    for s, (i, j) in zip([-1, 1], [(33, 133), (263, 362)]):
        c = (verts[i] + verts[j]) / 2 + forward * 0.024
        centers.append(c)
        brush.tube(
            "Bronze spectacles",
            lambda t: c
            + right * (0.034 * cos(2 * pi * t))
            + up * (0.034 * sin(2 * pi * t)),
            lambda t: 0.0028,
            brass,
            48,
        )
        lens = material("Clouded glass", (0.113, 0.147, 0.157))
        lens.use_nodes = True
        lens.surface_render_method = "BLENDED"
        glass = lens.node_tree.nodes.get("Principled BSDF")
        glass.inputs["Base Color"].default_value = (0.24, 0.34, 0.31, 1)
        glass.inputs["Roughness"].default_value = 0.21
        glass.inputs["Alpha"].default_value = 0.072
        lens.roughness = 0.29
        oval(c, (0.033, 0.004, 0.033), lens, 36)
        brush.tube(
            "Lens reflection",
            lambda t: c
            + right * (0.027 * cos(1.68 + t * 0.84))
            + up * (0.026 * sin(1.68 + t * 0.84))
            + forward * 0.003,
            lambda t: 0.0014 * sin(t * pi),
            material("Milk glass", (0.328, 0.356, 0.373)),
            12,
        )
        rod(c + right * (0.034 * s), local(0.093 * s, -0.012, 0.013), 0.0026, iron)
    rod(centers[0] + right * 0.027, centers[1] - right * 0.027, 0.003, brass)
    # Follow the cheek line into a flecked beard with a soft curled end.
    for i in range(285):
        u = rng.uniform(-1, 1)
        p = (
            verts[152]
            + right * (u * 0.048)
            + up * (0.012 + 0.017 * rng.random() + 0.039 * abs(u))
            - forward * (0.022 + 0.036 * u * u)
        )
        length = rng.uniform(0.049, 0.071) - 0.009 * u * u
        brush.tube(
            "Beard",
            lambda t: p
            + forward * (0.025 * sin(2.65 * t) + 0.003 * sin(10 * t + i))
            + up * (-length * t + 0.002 * sin(i + 6 * t))
            + right * (0.003 * sin(i + 7 * t) + 0.005 * t),
            lambda t: 0.00184 * min(1, 0.12 + 6 * t) * (1 - t**2),
            rng.choice(locks),
            14,
        )
    for i in range(185):
        a = rng.uniform(0.25, 1.64) * rng.choice([-1, 1])
        length = rng.uniform(1.28, 1.48)
        brush.tube(
            "Fine swept locks",
            lambda t: local(
                0.096 * sin(a + 0.36 * t) * sin(length * t),
                0.103 * cos(a + 0.36 * t) * sin(length * t) - 0.025,
                0.112 * cos(length * t) + 0.006 + 0.004 * sin(13 * t + a),
            ),
            lambda t: 0.0017 * (1 - t * t),
            rng.choice(locks),
            23,
        )
    for i in range(143):
        a = rng.uniform(0, 6.28)
        brush.tube(
            "Crown waves",
            lambda t: local(
                0.092 * sin(a + 0.48 * t) * sin(t * 2.1),
                0.102 * cos(a + 0.48 * t) * sin(t * 2.1) - 0.02,
                0.104 * cos(2.1 * t) + 0.010 + 0.007 * sin(13 * t + a),
            ),
            lambda t: 0.0037 * (1 - t**3),
            rng.choice(locks),
            23,
        )
brush.bone = "Spine"


def coat(u, t):
    a = (u - 0.5) * pi * 1.045
    width = (0.372 + 0.089 * t if una else 0.258 + 0.062 * t) * min(1, 0.53 + t * 3.9)
    cx = 0.024 if una else 0.237 - 0.051 * t
    fold = 0.017 * sin(13 * a + 5 * t) + 0.008 * sin(21 * a - 4 * t)
    back = (
        (0.313 + 0.043 * sin(t * pi) if una else 0.292 + 0.027 * sin(t * pi))
        * min(1, 0.39 + 3 * t)
        * (1 - 0.135 * t**3)
    )
    return V(
        (
            cx + (width + fold) * sin(a),
            0.004 + (back + fold) * cos(a) - 0.021 * sin(7 * t) * sin(a) ** 2,
            (1.43 - 1.19 * t if una else 1.46 - 0.964 * t) + 0.024 * cos(11 * a) * t**5,
        )
    )


panel = brush.grid("Back folds", coat, 102, 60, rear)
uv(
    panel,
    lambda i: (
        0.48 - (0.181 if una else 0.138) * (2 * (i % 103) / 102 - 1),
        0.84 - (0.699 if una else 0.541) * (i // 103) / 60,
    ),
)
for s in [0, 1]:
    brush.tube("Bound side seam", lambda t: coat(s, t), lambda t: 0.008, wool, 52)


def shawl(u, v):
    a = u * 2 * pi
    width = (0.108 + (0.264 if una else 0.153) * sin(pi * v * 0.5)) + 0.009 * sin(
        12 * a + 3 * v
    )
    return V(
        (
            (0.048 if una else 0.267) + width * sin(a),
            (0.045 if una else 0.115 * v - 0.12 * (1 - v))
            - (width * 0.735 + 0.012 * sin(17 * a)) * cos(a),
            (1.511 if una else 1.532)
            - (0.252 if una else 0.172) * v
            + 0.077 * sin(a) * v
            + 0.037 * sin(3 * a) * v,
        )
    )


cape = brush.grid("Shoulder folds", shawl, 104, 24, rear)
uv(
    cape,
    lambda i: (
        (0.452 if una else 0.5) + 0.138 * sin(2 * pi * (i % 105) / 104),
        (0.825 if una else 0.814) - (0.142 if una else 0.091) * (i // 105) / 24,
    ),
)
for t in [0.025, 0.934, 0.992]:
    brush.tube("Raised braid", lambda u: shawl(u, t), lambda v: 0.005, wool, 104)


# Underside turns in to meet the jacket instead of ending at an open rim.
def facing(u, v):
    a = shawl(u, 1)
    join = V((0.053 if una else 0.261, 0.06, 1.226 if una else 1.287))
    return a.lerp(join, 0.62 * v) - up * 0.022 * sin(pi * v)


brush.grid("Wool facing", facing, 104, 7, wool)
# Fill the space under both shoulder seams.
oval(
    V((0.037, 0.051, 1.287) if una else (0.249, 0.001, 1.32)),
    (0.282, 0.161, 0.163) if una else (0.242, 0.182, 0.162),
    wool,
)
# Set the wrist pivots at the handles and keep the implements rigid.
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def pivot_bone(name, p, q):
    b = bones[name]
    b.use_connect = False
    b.head = p
    b.tail = q


pivot_bone("Head", pivot - up * 0.103, pivot + up * 0.105)
hand = V((-0.386, -0.143, 1.096) if una else (0.177, -0.372, 1.117))
pivot_bone("Hand.-1", hand - xaxis * 0.049, hand + xaxis * 0.058)
bones["Implement"].parent = bones["Hand.-1"]
pivot_bone("Implement", hand, hand + up * 0.192)
if not una:
    raised = V((0.429, -0.245, 1.592))
    pivot_bone("Hand.1", raised + V((0.048, 0.026, -0.072)), raised)
    pivot_bone("Forearm.1", (0.54, -0.018, 1.198), bones["Hand.1"].head)
    strapbone = bones.new("Mailbag")
    strapbone.parent = bones["Spine"]
    pivot_bone("Mailbag", (-0.113, -0.033, 1.095), (-0.218, -0.013, 0.536))
else:
    pivot_bone("Hand.1", (0.342, -0.166, 1.069), (0.268, -0.197, 1.019))
bpy.ops.object.mode_set(mode="OBJECT")


def box(name, center, size, mat, rot=Matrix.Identity(3), bevel=0.003):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = V(tuple(v.co[i] * size[i] for i in range(3)))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES")
    for v in bm.verts:
        v.co = V(center) + rot @ v.co
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    part = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(part)
    part.parent = rig
    part.vertex_groups.new(name=brush.bone).add(
        list(range(len(mesh.vertices))), 1, "REPLACE"
    )
    part.modifiers.new("Carry", "ARMATURE").object = rig
    return part


if una:
    brush.bone = "Implement"
    center = hand + V((-0.049, 0, 0.475))
    base = V((-0.304, -0.143, 0.013))
    rod(base, center - up * 0.139, 0.0195, oak)
    for j in range(6):
        p = center + V((0.019, 0, -0.244 + j * 0.009))
        rod(p, p + up * 0.007, 0.023, brass if j in [0, 5] else iron)

    # Two arcs share their tips. Return the front and back skins at the edges.
    def moon(u, v, side):
        a = (u - 0.5) * pi
        return center + V(
            (
                0.091 - 0.217 * cos(a) + v * (0.119 * cos(a) - 0.017 * sin(2 * a)),
                side * 0.014,
                0.193 * sin(a),
            )
        )

    for s in [-1, 1]:
        face = brush.grid("Crescent peel", lambda u, v: moon(u, v, s), 64, 14, concept)
        uv(
            face,
            lambda i: (
                0.252 + (face.data.vertices[i].co.x - center.x) * 0.537,
                0.865 + (face.data.vertices[i].co.z - center.z) * 0.55,
            ),
        )
    for v in [0, 1]:
        brush.grid("Peel rim", lambda u, t: moon(u, v, 2 * t - 1), 64, 3, oak)
    for j in range(3):
        oval(
            center + V((-0.045, -0.016, -0.073 + j * 0.045)),
            (0.006, 0.004, 0.006),
            brass,
            12,
        )
    brush.bone = "Hand.-1"
    oval(hand + V((0.023, 0.026, 0)), (0.057, 0.036, 0.062), palm)
    for j in range(4):
        brush.tube(
            "Grip",
            lambda t: hand
            + V(
                (
                    0.006 + 0.038 * cos(3.63 * t),
                    0.004 - 0.038 * sin(3.63 * t),
                    0.038 - 0.023 * j - 0.011 * t,
                )
            ),
            lambda t: 0.012 - 0.003 * t,
            palm,
            20,
        )
    brush.tube(
        "Thumb",
        lambda t: hand
        + V((0.04 - 0.053 * t, -0.021 - 0.021 * sin(pi * t), 0.002 + 0.044 * t)),
        lambda t: 0.015 - 0.004 * t,
        palm,
    )
    brush.bone = "Hand.1"
    for j in range(4):
        p = V((0.303, -0.188 - 0.006 * j, 1.054 - 0.012 * j))
        brush.tube(
            "Resting digit",
            lambda t: p + V((-0.067 * t, -0.022 * sin(pi * t), -0.017 * t)),
            lambda t: 0.008 - 0.003 * t,
            palm,
            14,
        )
    brush.bone = "Spine"
    for s in [-1, 1]:
        brush.tube(
            "Apron tie",
            lambda t: V(
                (
                    0.01 + s * 0.128 * sin(t * pi),
                    0.356 + 0.023 * sin(2 * pi * t),
                    1.027 + 0.045 * sin(t * 2 * pi),
                )
            ),
            lambda t: 0.014,
            cloth,
        )
        brush.grid(
            "Hanging ribbon",
            lambda t, v: V(
                (
                    0.013 + s * (0.083 * t + 0.024 * v + 0.017 * sin(t * 9)),
                    0.348 + 0.011 * sin(t * 11),
                    1.036 - 0.233 * t - 0.013 * v,
                )
            ),
            36,
            6,
            cloth,
        )
    oval(V((0.01, 0.359, 1.024)), (0.04, 0.024, 0.036), cloth)
else:
    brush.bone = "Spine"
    for j in range(3):
        brush.tube(
            "Madder cravat",
            lambda t: local(
                (0.106 + 0.012 * j) * sin(2 * pi * t),
                (0.112 + 0.016 * j) * cos(2 * pi * t) - 0.048,
                -0.096 - 0.031 * j - 0.043 * cos(2 * pi * t),
            ),
            lambda t: 0.024 + 0.004 * cos(7 * pi * t * 2),
            material("Red ochre", (0.058, 0.023, 0.012)),
            62,
        )

    # Wrap the jacket around the opening left by the case.
    def jacket(u, t):
        a = u * 2 * pi
        w = 0.254 + 0.064 * t + 0.015 * cos(13 * a + t * 5)
        return V(
            (
                0.223 + w * sin(a),
                0.02 - (0.241 + 0.048 * t + 0.009 * cos(a * 11)) * cos(a),
                1.374 - 0.831 * t + 0.045 * t * t * sin(a * 9),
            )
        )

    coatbody = brush.grid("Moss-green coat", jacket, 96, 39, rear)
    uv(
        coatbody,
        lambda i: (
            0.462 + 0.133 * sin(i % 97 * pi * 2 / 96),
            0.836 - 0.492 * (i // 97) / 39,
        ),
    )
    for s in [-1, 1]:
        brush.tube(
            "Lapels",
            lambda t: jacket(s * (0.088 - 0.079 * t), 0.52 * t) - yaxis * 0.014,
            lambda t: 0.023 * (1 - t * 0.43),
            wool,
            48,
        )
    for j in range(6):
        oval(
            jacket(0, 0.18 + 0.062 * j) - yaxis * 0.009,
            (0.011, 0.008, 0.011),
            brass,
            12,
        )
    brush.bone = "Forearm.1"
    elbow = V((0.517, -0.023, 1.205))
    end = raised + V((0.048, 0.026, -0.072))
    sleeve = brush.tube(
        "Raised sleeve",
        lambda t: elbow.lerp(end, t) + xaxis * (0.036 * sin(t * pi)),
        lambda t: 0.069 - 0.022 * t + 0.006 * cos(t * 32),
        wool,
        50,
    )
    oval(end - up * 0.017, (0.05, 0.05, 0.025), wool)
    brush.bone = "Hand.1"
    # Fingers curl across the temple. Only the index touches the upper rim.
    base = centers[1]

    def grip(x, y, z):
        return base + x * right + y * forward + z * up

    knuckle = material("Knuckles", (0.271, 0.108, 0.068))
    nail = material("Nail plates", (0.405, 0.224, 0.143))
    heel = raised + V((0.048, 0.026, -0.072))
    mid = grip(0.072, -0.015, -0.04)
    brush.tube(
        "Wrist",
        lambda t: heel.lerp(mid, t),
        lambda t: 0.025 - 0.004 * sin(pi * t),
        palm,
    )
    oval(heel, (0.026, 0.026, 0.028), palm)
    oval(mid, (0.026, 0.017, 0.036), palm)
    for j in range(3):
        ring = heel - up * (0.014 * j) + V((0.001 * j, 0.002 * j, 0))
        brush.tube(
            "Hem braid",
            lambda t: ring
            + 0.056 * (cos(t * 2 * pi) * right + sin(t * 2 * pi) * forward),
            lambda t: 0.0055,
            brass if j == 0 else wool,
            48,
        )
    for k in range(4):
        a = grip(0.069, 0.0, -0.019 - 0.012 * k)
        b = grip(0.059, 0.013, 0.014 - 0.016 * k)
        c = grip(0.041 + 0.004 * k, 0.021, 0.017 - 0.017 * k)
        d = grip(0.032 + 0.005 * k, 0.004 + 0.001 * k, 0.010 - 0.016 * k)

        def knuckle_path(t):
            v = 1 - t
            return v**3 * a + 3 * v * v * t * b + 3 * v * t * t * c + t**3 * d

        r = 0.0084 - 0.00055 * k
        brush.tube(
            "Spectacle grip",
            knuckle_path,
            lambda t: r * (1 - 0.29 * t + 0.065 * cos(4 * pi * t)),
            palm,
            26,
        )
        oval(a, (r, r * 0.93, r), knuckle, 16)
        oval(d, (r * 0.73, r * 0.74, r * 0.72), palm, 14)
        oval(
            knuckle_path(0.872) + forward * r * 0.66, (0.0044, 0.0019, 0.004), nail, 12
        )
    tip = grip(0.032, -0.006, -0.013)
    brush.tube(
        "Thumb",
        lambda t: mid.lerp(tip, t) - forward * 0.013 * sin(t * pi),
        lambda t: 0.012 - 0.003 * t,
        palm,
    )
    oval(tip, (0.008, 0.008, 0.009), palm, 14)
    # The high folds of the letter sit behind four fingers and the thumb.
    brush.bone = "Implement"

    def paper(u, t):
        return V(
            (
                0.16 + 0.206 * u + 0.047 * t,
                -0.393 + 0.073 * t + 0.027 * u + 0.011 * abs(u - 0.47),
                1.047 + 0.248 * t - 0.041 * u,
            )
        )

    sheet = brush.grid("Folded letter", paper, 28, 32, concept)
    uv(
        sheet,
        lambda i: (
            0.577 + 0.11 * (i % 29) / 28 + 0.037 * (i // 29) / 32,
            0.613 + 0.139 * (i // 29) / 32 - 0.031 * (i % 29) / 28,
        ),
    )
    for u in [0, 0.5, 1]:
        rod(paper(u, 0), paper(u, 1), 0.0018, cloth)
    rod(paper(0, 0.5), paper(1, 0.5), 0.0014, oak)
    brush.bone = "Hand.-1"
    oval(hand, (0.053, 0.028, 0.05), palm)
    for j in range(4):
        brush.tube(
            "Reading grip",
            lambda t: hand
            + V(
                (
                    0.083 * t,
                    -0.032 * sin(t * 2.6) - 0.009,
                    0.026 - 0.017 * j - 0.009 * t,
                )
            ),
            lambda t: 0.009 - 0.003 * t,
            palm,
            18,
        )
    rod(hand + up * 0.025, hand + V((0.052, 0.023, 0.051)), 0.012, palm)

    brush.bone = "Mailbag"
    tin = material("Oxidised tin", (0.124, 0.094, 0.071))
    tin.metallic = 0.63
    tin.roughness = 0.53
    at = V((-0.266, -0.047, 0.75))
    rot = Matrix.Rotation(0.269, 3, "Y") @ Matrix.Rotation(0.26, 3, "Z")

    def bag(x, y, z):
        return at + rot @ V((x, y, z))

    def plate(name, offset, size, mat, r=0.003):
        return box(name, bag(*offset), size, mat, rot, r)

    plate("Tin chest", (0, 0, 0), (0.543, 0.325, 0.584), tin, 0.023)
    plate("Lid", (0, 0, 0.29), (0.556, 0.338, 0.087), tin, 0.014)
    # Independently projected panels keep the painting off the corners.
    for side in [-1, 1]:
        panel = brush.grid(
            "Battered tin",
            lambda u, v: bag((u - 0.5) * 0.518, 0.164 * side, 0.562 * v - 0.284),
            48,
            43,
            concept if side == -1 else rear,
        )
        uv(
            panel,
            lambda i: (
                (
                    0.156 + 0.202 * (i % 49) / 48 + 0.066 * (i // 49) / 43
                    if side == -1
                    else 0.586 + 0.153 * (1 - (i % 49) / 48)
                ),
                (
                    0.246 + 0.292 * (i // 49) / 43 - 0.074 * (i % 49) / 48
                    if side == -1
                    else 0.329 + 0.256 * (i // 49) / 43
                ),
            ),
        )
        for s in [-1, 1]:
            plate(
                "Leather band",
                (0.141 * s, 0.174 * side, 0.012),
                (0.036, 0.015, 0.618),
                oak,
            )
            plate(
                "Corner", (0.257 * s, 0.159 * side, 0.006), (0.032, 0.023, 0.607), iron
            )
            plate(
                "Buckle", (0.141 * s, 0.186 * side, 0.182), (0.052, 0.013, 0.053), brass
            )
            plate(
                "Tongue", (0.141 * s, 0.194 * side, 0.181), (0.031, 0.007, 0.035), oak
            )
            for z in [-0.251, -0.093, 0.075, 0.243]:
                oval(bag(0.141 * s, 0.186 * side, z), (0.006, 0.006, 0.006), brass, 10)
        for z in [-0.271, 0.238, 0.312]:
            plate("Rib", (0, 0.168 * side, z), (0.532, 0.012, 0.014), iron)
        for j in range(3):
            x = -0.159 + j * 0.151
            z = 0.032 + 0.027 * sin(2 * j)
            plate("Envelope", (x, 0.186 * side, z), (0.129, 0.006, 0.081), cloth)
            for s in [-1, 1]:
                rod(
                    bag(x + s * 0.063, 0.191 * side, z + 0.038),
                    bag(x, 0.191 * side, z - 0.013),
                    0.0018,
                    oak,
                )
            oval(
                bag(x, 0.192 * side, z - 0.012),
                (0.012, 0.005, 0.011),
                material("Seal", (0.184, 0.028, 0.009)),
                10,
            )
    # Wide tensioned shoulder strap is weighted to the torso.
    brush.bone = "Spine"
    for s in [-1, 1]:
        anchor = bag(0.072, s * 0.14, 0.316)
        shoulder = V((0.094, -0.067, 1.454))

        def sling(t, v):
            return anchor.lerp(shoulder, t) + V(
                ((v - 0.5) * 0.064, s * 0.18 * sin(t * pi), 0.046 * sin(t * pi))
            )

        brush.grid("Carrying strap", sling, 32, 6, oak)
        for side in [0, 1]:
            brush.tube("Piping", lambda t: sling(t, side), lambda t: 0.003, iron, 30)
        for i in range(5):
            oval(
                sling(0.18 + 0.128 * i, 0.5) - yaxis * 0.002,
                (0.005, 0.006, 0.005),
                brass,
                10,
            )
    for s in [-1, 1]:
        endpanel = brush.grid(
            "Case end",
            lambda u, t: bag(s * 0.273, 0.302 * (u - 0.5), 0.499 * t - 0.265),
            18,
            28,
            rear,
        )
        uv(
            endpanel,
            lambda i: (0.538 + 0.049 * (i % 19) / 18, 0.368 + 0.187 * (i // 19) / 28),
        )
        for v in [-0.112, 0.112]:
            plate("End brace", (0.278 * s, v, -0.011), (0.012, 0.024, 0.537), iron)
            for z in [-0.208, 0.192]:
                oval(bag(s * 0.287, v, z), (0.005, 0.008, 0.008), brass, 10)
        plate("Lifting handle", (s * 0.304, 0, 0.155), (0.021, 0.174, 0.024), oak)
        for v in [-0.076, 0.076]:
            plate("Handle lug", (s * 0.289, v, 0.154), (0.042, 0.025, 0.036), brass)
    brush.bone = "Foot.-1"
    box(
        "Forward sole",
        (0.014, -0.167, 0.014),
        (0.157, 0.272, 0.028),
        iron,
        Matrix.Rotation(0.29, 3, "Z"),
        0.013,
    )
    # The recovered trailing boot had no paint below the gaiter.
    brush.bone = "Foot.1"
    boot = material("Greased leather", (0.042, 0.019, 0.012))
    oval(V((0.401, 0.081, 0.088)), (0.107, 0.135, 0.087), boot)
    oval(V((0.503, 0.02, 0.055)), (0.123, 0.092, 0.055), boot)
    # A worn welt follows the taper of the toe and heel.
    for x, y, w, d, h, angle in (
        (0.464, 0.052, 0.172, 0.098, 0.04, -0.42),
        (0.382, 0.093, 0.085, 0.082, 0.063, -0.31),
    ):
        turn = Matrix.Rotation(angle, 3, "Z")

        def tread(u, v):
            a = 2 * pi * u
            r = min(1, 8 * v, 8 * (1 - v)) ** 0.22
            lx = cos(a) * w
            ly = sin(a) * d * (1 + 0.18 * cos(2 * a))
            return V((x, y, h * v)) + turn @ V((lx * r, ly * r, 0))

        brush.grid("Cobbled sole", tread, 64, 24, iron)
        for v in (0.24, 0.74):
            brush.tube("Welt", lambda t: tread(t, v), lambda t: 0.003, boot, 64)

    # A continuous leather upper under the straps, with the cuff turning
    # inward under the gaiter even when the ankle flexes.
    def upper(t, v):
        a = 2 * pi * t
        r = 0.094 - 0.011 * sin(pi * v) + 0.005 * sin(19 * v + 0.8 * cos(a))
        return V(
            (
                0.401 - 0.025 * v + r * cos(a),
                0.085 + 0.005 * v + r * sin(a),
                0.061 + 0.235 * v + 0.013 * cos(a),
            )
        )

    top = brush.grid("Gaiter", upper, 64, 28, concept)
    uv(
        top,
        lambda i: (
            0.365 + 0.029 * sin((i % 65) * pi / 32),
            0.054 + 0.087 * (i // 65) / 28,
        ),
    )
    for z in (0.72, 0.91, 0.98):
        brush.tube("Cuff welt", lambda u: upper(u, z), lambda u: 0.006, boot, 56)
    brush.grid(
        "Returned leather",
        lambda u, v: upper(u, 1).lerp(V((0.367, 0.09, 0.256)), v),
        64,
        6,
        boot,
    )
    # Shape the vamp around the angled toe box and carry the stitching
    # round the outer edge above the sole.
    toe = V((0.503, 0.02, 0.055))
    for k in range(2):

        def seam(t):
            a = 2 * pi * t
            return (
                toe
                + right * (0.122 * cos(a))
                + forward * (0.092 * sin(a))
                + up * (0.004 + 0.008 * k)
            )

        brush.tube("Toe seam", seam, lambda t: 0.003, oak, 60)
    for j in range(18):
        brush.tube(
            "Waxed stitching",
            lambda u: seam((u * 0.57 + j) / 18) + up * 0.002,
            lambda u: 0.0014,
            cloth,
            5,
        )
    for j in range(4):
        brush.tube(
            "Boot strap",
            lambda t: V(
                (
                    0.389 + 0.092 * cos(2 * pi * t),
                    0.093 + 0.094 * sin(2 * pi * t),
                    0.118 + 0.022 * j + 0.021 * cos(2 * pi * t),
                )
            ),
            lambda t: 0.012,
            oak,
            36,
        )


if una:
    # The study joined the lower end of the peel to the left boot.
    # Rebuild the toe, sole and gaiter on the foot control.
    brush.bone = "Foot.-1"
    worn = material("Floured leather", (0.078, 0.04, 0.019))
    box(
        "Heel",
        (-0.154, 0.028, 0.028),
        (0.126, 0.127, 0.056),
        iron,
        Matrix.Rotation(-0.18, 3, "Z"),
        0.013,
    )
    box(
        "Outsole",
        (-0.174, -0.056, 0.017),
        (0.16, 0.29, 0.034),
        iron,
        Matrix.Rotation(-0.19, 3, "Z"),
        0.016,
    )
    toes = oval(V((-0.188, -0.106, 0.061)), (0.088, 0.119, 0.055), concept, 32)
    uv(
        toes,
        lambda i: (
            0.374 + (toes.data.vertices[i].co.x + 0.18) * 0.31,
            0.034 + (toes.data.vertices[i].co.z - 0.039) * 0.48,
        ),
    )
    oval(V((-0.142, 0.009, 0.131)), (0.078, 0.098, 0.123), worn)
    for j in range(4):
        brush.tube(
            "Boot lace",
            lambda t: V(
                (
                    -0.168 + 0.067 * cos(2 * pi * t),
                    -0.061 + j * 0.026 + 0.079 * sin(2 * pi * t),
                    0.094 + j * 0.017 + 0.02 * sin(t * 2 * pi),
                )
            ),
            lambda t: 0.009,
            oak,
            36,
        )
    brush.bone = "Shin.-1"
    oval(V((-0.139, 0.036, 0.244)), (0.068, 0.067, 0.142), iron)
    # Wrap the side below the wrist to bury the remnant of the fused shaft.
    brush.bone = "Root"

    def apron_edge(u, t):
        x = -0.367 + 0.158 * u + 0.021 * sin(t * 4) + 0.011 * sin(7 * pi * u + 4 * t)
        y = -0.025 - 0.258 * sin(pi * u * 0.5) - 0.014 * cos(7 * pi * u + 4 * t)
        tuck = (1 - t) ** 9
        return V(
            (
                x + 0.066 * tuck,
                y + 0.096 * tuck,
                1.038 - 0.695 * t + 0.037 * sin(7 * u) * t,
            )
        )

    piece = brush.grid("Apron return", apron_edge, 40, 40, concept)
    uv(piece, lambda i: (0.349 + 0.073 * (i % 41) / 40, 0.572 - 0.348 * (i // 41) / 40))


# Weight only the retained studio surface here, before the accessory join.
def smooth(v):
    v = max(0, min(v, 1))
    return v * v * (3 - 2 * v)


for group in o.vertex_groups:
    group.remove(list(range(len(o.data.vertices))))
for v in o.data.vertices:
    x, y, z = v.co
    side = "1" if x > (0.018 if una else 0.213) else "-1"
    if z < 0.88:
        leg = 1 - smooth((z - (0.119 if una else 0.289)) / 0.243)
        foot = 1 - smooth((z - 0.092) / 0.104)
        weights = {
            "Root": 1 - leg,
            "Shin." + side: leg * (1 - foot),
            "Foot." + side: leg * foot,
        }
    else:
        spine = smooth((z - 0.88) / 0.186)
        weight = (
            smooth((-x - 0.201) / 0.149) * smooth((z - 0.95) / 0.122)
            if una
            else smooth((0.13 - x) / 0.181) * smooth((-y - 0.048) / 0.109)
        ) * (1 - smooth((z - 1.14) / 0.186))
        weights = {
            "Spine": spine * (1 - weight),
            "Root": (1 - spine) * (1 - weight),
            "Forearm.-1": weight,
        }
    for name, w in weights.items():
        if w > 0:
            o.vertex_groups[name].add([v.index], w, "REPLACE")
finish(o, rig, None)

# The baker leans on the paddle, the reader keeps an eye on the letter.
# In each action the weight of the load arrives after the shoulder turn.
from mathutils import Quaternion
from math import radians

scene = bpy.context.scene
scene.render.fps = 24
rig.animation_data_create()


def key(joint, pitch=0, yaw=0, roll=0, shift=V((0, 0, 0))):
    b = rig.pose.bones[joint]
    basis = b.bone.matrix_local.to_quaternion()
    b.rotation_mode = "QUATERNION"
    q = (
        Quaternion(up, radians(yaw))
        @ Quaternion(xaxis, radians(pitch))
        @ Quaternion(yaxis, radians(roll))
    )
    b.rotation_quaternion = basis.inverted() @ q @ basis
    b.location = basis.inverted() @ shift
    b.keyframe_insert("rotation_quaternion", frame=frame)
    b.keyframe_insert("location", frame=frame)


for label, count in [
    ("Idle", 84),
    ("Move", 28 if una else 24),
    ("Hit", 16),
    ("Attack", 34 if una else 30),
    ("Victory", 42),
    ("Yield", 36),
]:
    clip = bpy.data.actions.new(label)
    clip.use_fake_user = True
    rig.animation_data.action = clip
    for frame in range(count + 1):
        t = frame / count
        phase = t * 2 * pi

        def ramp(a, b):
            return smooth((t - a) / (b - a))

        walk = label == "Move"
        breath = sin(phase) if label == "Idle" else 0
        coil = ramp(0, 0.36) - ramp(0.37, 0.58) if label == "Attack" else 0
        thrust = ramp(0.32, 0.58) - ramp(0.65, 1) if label == "Attack" else 0
        follow = ramp(0.43, 0.67) - ramp(0.7, 1) if label == "Attack" else 0
        hit = ramp(0, 0.2) - ramp(0.24, 1) if label == "Hit" else 0
        stagger = ramp(0.06, 0.32) - ramp(0.36, 0.94) if label == "Hit" else 0
        cheer = ramp(0.11, 0.52) - 0.36 * ramp(0.62, 1) if label == "Victory" else 0
        bow = ramp(0.1, 0.84) if label == "Yield" else 0
        swing = sin(phase) * walk
        lift = 0.024 * swing * swing
        key("Root", shift=V((0.024 * swing, 0.035 * hit - 0.033 * thrust, lift)))
        lean = 0.7 * breath - 6 * coil + 13 * thrust - 11 * hit - 6 * cheer + 21 * bow
        twist = 3 * swing + 16 * coil - 24 * thrust + 12 * stagger - 7 * cheer
        key("Spine", lean, twist, 2 * swing + 6 * hit - 3 * bow)
        key(
            "Head",
            (-3 if una else 5) * breath
            + 6 * stagger
            - 5 * follow
            - 7 * cheer
            + 11 * bow,
            (8 if una else 3) * breath - 8 * coil + 9 * thrust,
            3 * breath + 7 * stagger,
        )
        for s in [-1, 1]:
            p = phase + (pi if s < 0 else 0)
            rise = max(0, sin(p)) ** 2 * walk
            key(
                "Shin." + str(s),
                shift=V((-0.024 * swing, 0.122 * cos(p) * walk, 0.082 * rise - lift)),
            )
            key("Foot." + str(s), -8 * rise)
        if una:
            key(
                "Forearm.-1",
                -9 * coil + 14 * thrust - 8 * cheer,
                5 * follow,
                shift=up
                * (
                    0.075 * thrust
                    + 0.077 * cheer
                    + 0.076 * bow
                    + 0.073 * hit
                    + 0.057 * walk
                    + 0.094 * coil
                ),
            )
            key(
                "Hand.-1",
                -10 * coil + 22 * follow + 7 * cheer - 4 * swing,
                -7 * hit,
                -11 * cheer - 8 * coil,
            )
        else:
            key(
                "Hand.-1",
                4 * breath
                + 9 * coil
                - 17 * thrust
                - 6 * stagger
                + 14 * cheer
                - 18 * bow,
                12 * follow,
                shift=up * (0.036 * cheer + 0.017 * breath),
            )
            key(
                "Mailbag",
                -6 * swing + 9 * follow - 6 * coil,
                6 * stagger - 9 * follow,
                -4 * hit - 9 * thrust,
            )
            key(
                "Forearm.1",
                -3 * breath - 38 * bow - 19 * hit - 17 * cheer - 29 * thrust,
                7 * follow,
                5 * coil + 24 * thrust + 12 * cheer,
            )
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
target = Path(sys.argv[-1])
if target.suffix == ".glb":
    target.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_animation_mode="ACTIONS",
        export_frame_range=False,
        export_force_sampling=True,
    )
