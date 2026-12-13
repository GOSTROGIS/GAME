"""Fenn Kiver. Restore the original brush actions before fitting the neck and lower face."""

import bpy, sys, json, bmesh
from mathutils import Matrix
from pathlib import Path
from math import pi, sin, cos, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import restore, Z
from portrait import finish, material

actions = restore("seed_and_soot.py")
stage = actions["stage"]
assert not stage["mira"]
rig = actions["rig"]
body = actions["body"]
brush = actions["brush"]
brush.bone = "Head"
verts = stage["verts"]
right, forward, up = stage["right"], stage["forward"], stage["up"]
local = stage["local"]
pivot = stage["pivot"]

mesh = body.data


def smooth(v):
    v = max(0, min(1, v))
    return v * v * (3 - 2 * v)


def point(p):
    x, y, z = [(p - pivot).dot(axis) for axis in (right, forward, up)]
    # Lift the gaze around the temples. Ease into the neck so the scarf can ride on the spine.
    t = smooth((z + 0.158) / 0.077)
    low = smooth((-z - 0.048) / 0.063)
    jaw = smooth((-z - 0.028) / 0.071)
    y -= 0.012 * low * smooth((y - 0.03) / 0.07)
    x *= 1 - 0.085 * jaw
    z += 0.005 * low
    return (
        pivot
        + Matrix.Rotation(-0.111 * t, 3, right) @ (right * x + forward * y + up * z)
        + up * 0.011 * t
    )


head = body.vertex_groups["Head"].index
# Old moustache ribbons were rigid straight across the upper lip.
# Keep lashes and sideburns separate and replace only these two fans.
hair = set()
for face in mesh.polygons:
    if mesh.materials[face.material_index].name.startswith("Curls"):
        p = face.center - pivot
        if (
            p.dot(forward) > 0.077
            and -0.065 < p.z < -0.023
            and abs(p.dot(right)) < 0.054
        ):
            hair.update(face.vertices)
assert len(hair) == 16 * 15 * 9
face_start = next(v.index for v in mesh.vertices if (v.co - verts[0]).length < 1e-6)
assert (mesh.vertices[face_start + 467].co - verts[-1]).length < 1e-6
# Register the visible cheek across a continuous centre strip. Keep the
# painted soot but remove the duplicated, dark vertical fold below the nose.

landmarks = json.loads(
    (
        stage["folder"] / "march-source-final" / "fenn_kiver" / "face-landmarks.json"
    ).read_text()
)
origin = 0.5 * (landmarks[33][0] + landmarks[263][0])
uv = mesh.uv_layers.active.data
for f in mesh.polygons:
    for li in f.loop_indices:
        j = mesh.loops[li].vertex_index - face_start
        if 0 <= j < 468:
            p = verts[j] - local(0, 0.076, 0.023)
            u = p.dot(right)
            smooth_u = (u * u + 0.000082) ** 0.5
            if abs(u) < 0.035:

                v = Matrix.Rotation(-0.215, 3, right) @ p
                factor = smooth((0.035 - abs(u)) / 0.021) * smooth(
                    (0.012 - p.z) / 0.049
                )
                target = (
                    origin + (forward.x * v.dot(forward) - right.x * smooth_u) / 2.62
                )
                uv[li].uv.x += factor * (target - uv[li].uv.x)
for v in mesh.vertices:
    if any(g.group == head for g in v.groups):
        v.co = point(v.co)
# Drop the front four scarf courses and the raised centre of the shawl.
done = set()
for f in mesh.polygons:
    mat = mesh.materials[f.material_index].name
    if not (mat.startswith("Coal dust") or mat == "Rear"):
        continue
    for i in f.vertices:
        if i in done:
            continue
        done.add(i)
        v = mesh.vertices[i]
        p = v.co - pivot
        if mat == "Rear" and (v.co.z > 1.54 or p.y > 0):
            continue
        blend = smooth((p.dot(forward) + 0.084) / 0.14) * smooth(
            (0.204 - abs(p.dot(right))) / 0.124
        )
        if mat == "Rear":
            blend *= smooth((v.co.z - 1.409) / 0.089)
        v.co -= Z * blend * (0.034 if mat.startswith("Coal dust") else 0.026)
bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in hair], context="VERTS")
bm.to_mesh(mesh)
bm.free()


def curve(index, t):
    u = max(0, min(1, t)) * (len(index) - 1)
    i = min(int(u), len(index) - 2)
    return point(verts[index[i]].lerp(verts[index[i + 1]], u - i))


top = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291]
lip = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
bottom = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]
base = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291]
rose = material("Weathered lip", (0.207, 0.082, 0.057))
shadow = material("Closed mouth", (0.037, 0.011, 0.01))
upper = material("Upper lip", (0.113, 0.034, 0.025))


def fold(t, v, a, b):
    return curve(a, t).lerp(curve(b, t), v) + forward * (
        0.00038 + 0.0019 * sin(v * pi) * sin(t * pi)
    )


brush.grid("Upper bow", lambda t, v: fold(t, v, top, lip), 40, 8, upper)
brush.grid("Lower lip", lambda t, v: fold(t, v, bottom, base), 40, 8, rose)
brush.grid("Mouth", lambda t, v: curve(lip, t).lerp(curve(bottom, t), v), 40, 6, shadow)
# Sweeping arcs rise at the cheek then taper below the mouth corners.
for side in (-1, 1):
    for j in range(11):

        def whisker(t):
            u = 0.5 + side * (0.019 + 0.481 * t)
            here = curve(top, u)
            return (
                here
                + forward * (0.0022 + 0.0022 * sin(t * pi) + 0.0003 * cos(j * 2.3))
                + up * (0.001 + 0.00052 * j - 0.009 * t**3)
                + right * side * (0.015 * t**2 + 0.00029 * j)
            )

        brush.tube(
            "Whisker",
            whisker,
            lambda t: 0.00118 * (1 - t**1.46) + 0.00013,
            stage["hair"][j % 5],
            19,
        )
# Keep the uncovered neck in the shade of the jaw and carry the scarf
# through the central notch on the shoulder shawl.
stage["skin"].diffuse_color = (0.068, 0.032, 0.022, 1)
wool = material("Smoked wool", (0.047, 0.032, 0.029))
edge = material("Purl thread", (0.086, 0.058, 0.037))

brush.bone = "Spine"


def stock(u, v):
    a = tau * u
    r = 0.074 + 0.034 * v + 0.004 * sin(3 * a) + 0.003 * sin(23 * a + 2 * v)
    return local(
        r * sin(a),
        r * cos(a) - 0.016,
        -0.077 - 0.068 * v - 0.019 * cos(a) - 0.005 * sin(2 * a + 1.76 * v),
    )


# A bias-cut return folds down from the neck to overlap the shoulder cape
# when the spine leads the head into the sweep.
def tuck(u, v):
    a = tau * u
    k = sin(pi * v)
    p = stock(u, 0.19)
    q = local(0.185 * sin(a), 0.181 * cos(a) - 0.032, -0.178 + 0.008 * cos(3 * a))
    return p.lerp(q, v) + up * k * (
        0.019 + 0.007 * sin(7 * a + 2 * v) + 0.003 * sin(19 * a - v)
    )


brush.grid("Fichu", tuck, 112, 17, wool)
for t in (0.349, 0.763):
    brush.tube("Corded return", lambda u: tuck(u, t), lambda u: 0.0031, edge, 108)


# Inner roll joins the stiffer outer courses instead of exposing the
# underside of the open scanned coat during the turn.
def lining(u, v):
    a = tau * u
    return tuck(u, 0.665).lerp(local(0.195 * sin(a), 0.162 * cos(a) - 0.041, -0.237), v)


brush.grid("Underlap", lining, 76, 6, wool)
brush.grid("Neck cloth", stock, 112, 21, wool)
for h in (0, 0.62, 1):
    brush.tube(
        "Rolled welts",
        lambda t: stock(t, h),
        lambda t: 0.0039,
        edge if h == 0 else wool,
        111,
    )
for j in range(50):
    brush.tube(
        "Running stitch",
        lambda t: stock((j + 0.63 * t) / 50, 0.093 + 0.023 * t),
        lambda t: 0.00084,
        edge,
        3,
    )
brush.bone = "Head"
# Fine temple wisps break down the hard silhouettes of the thicker locks.
from random import Random

rng = Random(881)
for sign in (-1, 1):
    for j in range(43):
        a = sign * rng.uniform(0.77, 2.54)
        phase = rng.uniform(0, tau)
        length = rng.uniform(0.091, 0.146)
        radius = rng.uniform(0.084, 0.093)

        def wisps(t):
            k = a + 0.062 * sin(14 * t + phase) + 0.041 * sin(23 * t + phase)
            r = radius - 0.011 * t * t + 0.006 * sin(11 * t + phase)
            return point(
                local(
                    r * sin(k),
                    r * cos(k) - 0.009,
                    0.074 - length * t + 0.004 * sin(13 * t + phase),
                )
            )

        brush.tube(
            "Swept curls",
            wisps,
            lambda t: 0.0026 * (1 - t * t) + 0.00019,
            rng.choice(stage["hair"]),
            18,
        )
# Beard shadow on the lower edge of the chin. Draw the strokes along
# the measured jaw line, cutting the central tufts a little longer.
for j in range(78):
    t = rng.uniform(0.061, 0.938)
    top = curve([176, 148, 152, 377, 400], t)
    h = rng.uniform(0.002, 0.009)
    a = rng.uniform(-0.0019, 0.0019)
    brush.tube(
        "Stubble",
        lambda u: top
        + right * a * u
        + forward * (0.002 - 0.004 * u)
        + up * h * (0.731 - u),
        lambda u: 0.00062 * (1 - 0.79 * u),
        rng.choice(stage["hair"]),
        4,
    )
finish(body, rig, None)
target = Path(sys.argv[-1]).resolve()
bpy.ops.export_scene.gltf(
    filepath=str(target),
    export_animation_mode="ACTIONS",
    export_frame_range=False,
    export_force_sampling=True,
)
