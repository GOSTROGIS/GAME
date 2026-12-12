"""Cinder Snout. Fit the actual diagonal stance before animating the rush."""

import bpy, sys
from pathlib import Path
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from stride import plant

body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert len(body.data.vertices) == 59420
from reverse_paint import repaint

repaint(body, "cinder_snout")
forward = V((0.68, -0.7332, 0)).normalized()
across = Z.cross(forward)
feet = {
    "Fore.-1": V((-0.127, -0.39, 0.099)),
    "Fore.1": V((0.24, 0.062, 0.099)),
    "Hind.-1": V((-0.493, -0.062, 0.099)),
    "Hind.1": V((-0.16, 0.214, 0.099)),
}
legs = {}
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for name, h in feet.items():
    direction = 1 if name.startswith("Fore") else -1
    a = h + Z * 0.484 + forward * 0.029 * direction
    k = h + Z * 0.195 - forward * 0.142 * direction
    tip = h + forward * 0.105 - Z * 0.082
    legs[name] = (a, k, h, tip)
    for suffix, u, v in [("", a, k), (".Lower", k, h), (".Foot", h, tip)]:
        b = bones[name + suffix]
        b.use_connect = False
        b.head = u
        b.tail = v
for n, a, b in [
    ("Neck", (0.047, -0.082, 0.683), (0.188, -0.21, 0.606)),
    ("Head", (0.188, -0.21, 0.606), (0.45, -0.405, 0.393)),
    ("Tail", (-0.24, 0.26, 0.59), (-0.43, 0.42, 0.49)),
]:
    bones[n].use_connect = False
    bones[n].head = a
    bones[n].tail = b
bpy.ops.object.mode_set(mode="OBJECT")


def ease(t):
    u = min(1, max(0, t))
    return u * u * (3 - 2 * u)


def nearest(p):
    return min(feet, key=lambda n: (p.x - feet[n].x) ** 2 + (p.y - feet[n].y) ** 2)


# Retract the scan spur between the two hind hooves into the belly.
for v in body.data.vertices:
    x, y, z = v.co
    if z < 0.24:
        mask = ease((0.113 - ((x + 0.34) ** 2 + (y - 0.071) ** 2) ** 0.5) / 0.047)
        v.co.z += mask * max(0, 0.219 - z) * 0.93
sole = {
    n: min(v.co.z for v in body.data.vertices if v.co.z < 0.16 and nearest(v.co) == n)
    for n in legs
}


def bind(obj):
    obj.vertex_groups.clear()
    groups = {b.name: obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
    for v in obj.data.vertices:
        p = v.co
        x, y, z = p
        n = nearest(p)
        dist = ((x - feet[n].x) ** 2 + (y - feet[n].y) ** 2) ** 0.5
        if z < 0.27:
            p.z -= sole[n] * ease((0.265 - z) / 0.137) * ease((0.208 - dist) / 0.069)
        z = p.z
        # Spread the load through the shoulder or rump, leaving the belly still.
        limb = ease((0.54 - z) / 0.34) * ease((0.23 - dist) / 0.103)
        hoof = ease((0.201 - z) / 0.082)
        lower = ease((0.38 - z) / 0.171)
        snout = ease((p.dot(forward) - 0.159) / 0.216) * ease((z - 0.209) / 0.10)
        neck = ease((p.dot(forward) - 0.084) / 0.173) * (1 - snout)
        tail = ease((-p.dot(forward) - 0.35) / 0.18) * ease((z - 0.34) / 0.18)
        weights = {
            n: limb * (1 - lower),
            n + ".Lower": limb * lower * (1 - hoof),
            n + ".Foot": limb * hoof,
            "Head": snout * (1 - limb),
            "Neck": neck * (1 - limb),
            "Tail": tail * (1 - limb),
            "Root": (1 - limb) * (1 - snout - neck - tail),
        }
        if obj.name.startswith("Scorched"):
            weights = {"Head": 1}
        best = sorted(weights.items(), key=lambda it: -it[1])[:4]
        total = sum(w for _, w in best)
        for group, w in best:
            if w > 0:
                groups[group].add([v.index], w / total, "REPLACE")


for o in list(bpy.context.scene.objects):
    if (
        o.type == "MESH"
        and o.find_armature() == rig
        and not o.name.startswith("Chipped")
    ):
        bind(o)

from portrait import portrait, material, finish

brush = portrait(rig)
brush.bone = "Head"
soot = material("Charcoal socket", (0.016, 0.008, 0.006))
hide = material("Burnished brow", (0.056, 0.026, 0.016))
ember = material("Furnace", (0.87, 0.14, 0.008))
ember.use_nodes = True
node = ember.node_tree.nodes.get("Principled BSDF")
node.inputs["Emission Color"].default_value = (1, 0.075, 0.003, 1)
node.inputs["Emission Strength"].default_value = 2.1


def oval(pos, x, y, z, mat):
    brush.grid(
        "Eye",
        lambda t, u: pos
        + (x * cos(2 * pi * t) + y * sin(2 * pi * t)) * sin(pi * u)
        + z * cos(pi * u),
        20,
        10,
        mat,
    )


for side, p, normal in [
    (-1, V((0.24, -0.375, 0.66)), V((0.24, -0.97, 0))),
    (1, V((0.444, -0.197, 0.655)), V((0.84, -0.54, 0))),
]:
    tangent = Z.cross(normal)
    x = tangent + Z * (side * 0.28)
    oval(p, x * 0.041, normal * 0.019, Z * 0.022, soot)
    q = p + normal * 0.018
    oval(q, x * 0.017, normal * 0.006, Z * 0.009, ember)
    oval(q + normal * 0.006, x * 0.005, normal * 0.002, Z * 0.008, soot)
    for sign in (-1, 1):
        brush.tube(
            "Soot rim",
            lambda u: p
            + x * (u - 0.5) * 0.087
            + Z * (sign * 0.015 * sin(pi * u))
            + normal * (0.016 * sin(pi * u)),
            lambda u: 0.002 + (0.011 if sign == 1 else 0.005) * sin(pi * u),
            hide,
        )
    for j in range(7):
        brush.tube(
            "Bristle",
            lambda u: p
            + x * side * (0.016 + 0.06 * u - 0.006 * j)
            + Z * (0.018 + 0.021 * u + 0.003 * j)
            + normal * (0.014 - 0.019 * u),
            lambda u: 0.005 * (1 - u) + 0.0002,
            soot if j % 2 else hide,
            9,
        )
for p in [V((0.405, -0.431, 0.384)), V((0.495, -0.395, 0.395))]:
    oval(p, X * 0.009, Y * 0.006, Z * 0.014, ember)
# Consolidate the new details while preserving the coat's blended weights.
# Follow the painted arcs with irregular enamel fluting and dark roots.
ivory = material("Worn enamel", (0.36, 0.244, 0.155))
stain = material("Smoke stain", (0.131, 0.069, 0.036))
ash = material("Tusk fissure", (0.046, 0.019, 0.009))
for side, points in [
    (
        -1,
        [
            (0.29, -0.449, 0.404),
            (0.174, -0.575, 0.365),
            (0.116, -0.555, 0.538),
            (0.189, -0.441, 0.613),
        ],
    ),
    (
        1,
        [
            (0.468, -0.356, 0.391),
            (0.609, -0.371, 0.382),
            (0.65, -0.301, 0.523),
            (0.578, -0.212, 0.606),
        ],
    ),
]:
    brush.bone = f"Tusk.{side}"
    a, b, c, d = map(V, points)

    def spine(t):
        return (
            a * (1 - t) ** 3
            + 3 * b * t * (1 - t) ** 2
            + 3 * c * t * t * (1 - t)
            + d * t**3
        )

    def surface(t, u):
        direction = (spine(t + 0.001) - spine(t - 0.001)).normalized()
        x = direction.cross(V((0.31, -0.95, 0))).normalized()
        y = x.cross(direction)
        angle = u * 2 * pi + 0.46 * t
        r = (
            (0.053 - 0.012 * t)
            * (1 - t) ** 0.78
            * (1 + 0.036 * cos(11 * angle) + 0.019 * sin(119 * t + angle))
        )
        return spine(t) + r * (x * cos(angle) + 0.86 * y * sin(angle))

    tooth = brush.grid("Ridged ivory", surface, 52, 36, ivory)
    tooth.data.materials.append(stain)
    tooth.data.materials.append(ash)
    for face in tooth.data.polygons:
        t = (face.index % 52) / 52
        i = face.index // 52
        wear = t + 0.07 * cos(5 * i) + 0.042 * sin(2 * i + 29 * t)
        if wear < 0.115 or (i % 13 == 4 and t < 0.43):
            face.material_index = 2
        elif wear < 0.32 or (i % 8 == 3 and t < 0.61):
            face.material_index = 1
for obj in list(bpy.context.scene.objects):
    if obj.name.startswith("Chipped upcurving tusk"):
        bpy.data.objects.remove(obj, do_unlink=True)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    idle = sin(p) if name == "Idle" else 0
    dig1 = beat("Attack", 0, 0.125, 0.153, 0.244)
    dig2 = beat("Attack", 0.242, 0.36, 0.39, 0.478)
    rush = beat("Attack", 0.452, 0.593, 0.689, 0.968)
    brake = beat("Attack", 0.656, 0.755, 0.769, 1)
    hit = beat("Hit", 0, 0.183, 0.233, 0.817)
    recoil = beat("Hit", 0.184, 0.44, 0.56, 1)
    snort = beat("Victory", 0, 0.18, 0.23, 0.41) + beat(
        "Victory", 0.42, 0.55, 0.57, 0.694
    )
    proud = beat("Victory", 0.51, 0.82)
    kneel = beat("Yield", 0.07, 0.87)
    dig = dig1 + dig2
    shift = forward * (
        0.016 * idle
        - 0.064 * dig
        + 0.263 * rush
        - 0.092 * hit
        + 0.051 * snort
        - 0.037 * kneel
    ) + Z * (
        0.009 * idle
        - 0.042 * dig
        - 0.04 * brake
        - 0.03 * hit
        + 0.019 * proud
        - 0.060 * kneel
    )
    if walk:
        shift += Z * (0.025 * sin(p) ** 2 - 0.016) + across * (0.023 * sin(p))
    shift += Z * 0.028 * beat("Attack", 0.48, 0.524, 0.525, 0.565)
    key("Root", Q(), shift)
    nod = (
        0.052 * idle
        + 0.055 * sin(2 * p) * walk
        + 0.29 * dig
        + 0.134 * rush
        - 0.19 * brake
        - 0.19 * hit
        + 0.18 * recoil
        - 0.16 * snort
        - 0.19 * proud
        + 0.32 * kneel
    )
    key(
        "Neck", Q(across, nod) @ Q(Z, 0.125 * (dig1 - dig2) + 0.17 * hit - 0.09 * snort)
    )
    key(
        "Head",
        Q(across, 0.74 * nod - 0.15 * rush + 0.096 * brake)
        @ Q(
            forward,
            0.052 * idle
            + 0.12 * (dig2 - dig1)
            - 0.26 * hit
            + 0.12 * proud
            - 0.27 * kneel,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.106 * idle
            + 0.13 * sin(p) * walk
            + 0.13 * dig
            - 0.22 * rush
            + 0.19 * hit
            + 0.18 * snort,
        ),
    )
    for i, n in enumerate(legs):
        diagonal = 1 if i in (0, 3) else -1
        scrape = dig1 if i == 0 else dig2 if i == 1 else 0
        reach = 0.078 * scrape
        lift = 0.04 * scrape
        if walk:
            reach = 0.122 * cos(p) * diagonal
            lift = 0.078 * max(0, diagonal * sin(p)) ** 2
        if name == "Attack":
            # Push from the rear pair, catch on the forefeet, then step back.
            lead = 0.024 * i
            back = 0.68 if diagonal == 1 else 0.833
            stride = beat("Attack", 0.418 + lead, 0.555 + lead, back, back + 0.146)
            reach += 0.275 * stride
            lift += 0.084 * sin(pi * stride)
        plant(legs, key, n, forward * reach + Z * lift - shift)


bake(rig, (74, 20, 64, 15, 50, 38), pose)
