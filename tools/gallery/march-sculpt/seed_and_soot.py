"""Mira Croft and Fenn Kiver. Run on the restored trades studio scene."""

import sys, bpy
from math import sin, cos, pi
from pathlib import Path
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import restore, bake, Q, V, X, Y, Z
from portrait import finish, material
from measured import uv

stage = restore("trades.py")
mira = stage["mira"]
rig = stage["rig"]
body = stage["o"]
brush = stage["brush"]
wrist = stage["wrist"]
grip = stage["p"]
counts = (86, 28, 54, 16, 52, 42) if mira else (72, 24, 40, 14, 48, 38)
shoulder = V((-0.221, -0.119, 1.359) if mira else (-0.172, 0.044, 1.414))
elbow = V((-0.325, -0.252, 1.057) if mira else (-0.312, -0.032, 1.138))
pelvis = V((-0.015, -0.071, 0.895) if mira else (-0.046, -0.009, 0.994))
ankles = (
    [V((-0.16, -0.196, 0.11)), V((0.062, 0.055, 0.11))]
    if mira
    else [V((-0.198, -0.162, 0.159)), V((0.055, 0.173, 0.151))]
)
# Only select the rebuilt fingers and props, excluding remnants of the original
# scanned sleeve. The last run of hand vertices comes from trades.py.
vertices = body.data.vertices
hand = body.vertex_groups["Hand.-1"]
end = max(v.index for v in vertices if any(g.group == hand.index for g in v.groups)) + 1
start = end - (16209 if mira else 21727)
assert all(
    any(g.group == hand.index for g in vertices[i].groups) for i in range(start, end)
)


def bind(v, weights):
    for i in [g.group for g in v.groups]:
        body.vertex_groups[i].remove([v.index])
    for name, w in weights.items():
        if w > 0:
            group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            group.add([v.index], w, "REPLACE")


def ease(t):
    f = max(0, min(1, t))
    return f * f * (3 - 2 * f)


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, a, b, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


joint("Root", pelvis - Z * 0.15, pelvis)
joint("Spine", pelvis, stage["pivot"] - 0.1 * Z)
joint("Arm.-1", shoulder, elbow)
joint("Forearm.-1", elbow, wrist)
legs = {}
for side, ankle in zip((-1, 1), ankles):
    s = str(side)
    hip = pelvis + X * side * 0.103
    knee = hip.lerp(ankle, 0.53) - 0.151 * Y
    legs[side] = (hip, knee, ankle)
    joint("Thigh." + s, hip, knee)
    joint("Shin." + s, knee, ankle)
    joint("Foot." + s, ankle, ankle - 0.14 * Y - 0.066 * Z)

props = []
if mira:
    # Each kernel is a 36 × 22 ellipsoid with seam vertices.
    for i in range(17):
        ids = range(end - (17 - i) * 851, end - (16 - i) * 851)
        center = sum((vertices[j].co for j in ids), V()) / len(ids)
        name = f"Seed.{i}"
        joint(name, center, center + 0.019 * Y)
        props.append((name, ids, center))
else:
    joint("Sweep brush", grip, stage["hub"], "Hand.-1")
    for i in range(3):
        # Thong, brass cap and ferrule base.
        ids = range(end - (3 - i) * 1449, end - (2 - i) * 1449)
        name = f"Sling.{i}"
        joint(
            name,
            grip,
            grip + V((-0.073 - 0.059 * i, -0.029, -0.279 - 0.083 * i)),
            "Hand.-1",
        )
        props.append((name, ids, grip))
bpy.ops.object.mode_set(mode="OBJECT")

if not mira:
    # Flatten the grip through the lower palm, giving the curled fingertips
    # clearance from the fleshy pad beneath the thumb.
    for i in range(start, start + 851):
        v = vertices[i]
        d = v.co - wrist
        v.co = wrist + V((d.x * 0.76, d.y * 0.64, d.z * 0.87)) + Y * 0.009
for name, ids, center in props:
    for i in ids:
        v = vertices[i]
        bind(v, {name: 1})
        if mira:
            v.co = center + (v.co - center) * 1.55
if not mira:
    # The grip remains with the fingers while the shaft, hub and all 180
    # bristles move as one rigid assembly parented to that grip.
    for i in list(range(start + 851, start + 851 + 279)) + list(
        range(end - 4347 - 180 * 81 - 851, end - 4347)
    ):
        bind(vertices[i], {"Sweep brush": 1})


# Both original meshes interleave coat and leg weights. Blend up the calves
# before the fabric spreads into the hem, keeping the soles together.
def left(v):
    return (
        v.co.x < -0.047 and v.co.y < -0.069 if mira else v.co.x < -0.083 and v.co.y < 0
    )


low = {sign: min(v.co.z for v in vertices if left(v) == (sign < 0)) for sign in (-1, 1)}
for v in vertices:
    if start <= v.index < end:
        continue
    if mira and v.index < start:
        # Fold the old scan of the fingers underneath the recovered sleeve.
        x, y, z = v.co
        inset = (
            ease((-0.183 - x) / 0.074)
            * ease((-0.306 - y) / 0.095)
            * ease((z - 0.862) / 0.093)
            * ease((1.177 - z) / 0.082)
        )
        if inset:
            target = elbow.lerp(wrist, min(0.91, max(0.27, (-0.19 - y) / 0.346)))
            v.co = v.co.lerp(target, inset * 0.87)
    if any(g.group == body.vertex_groups["Head"].index for g in v.groups):
        continue
    x, y, z = v.co
    if v.index >= end and z < 1.39:
        # Continue the original five rear control points across the new hem.
        # Edge piping and cloth share the same weights at every seam.
        across = max(0, min(4, (x + 0.012) * 5 + 2))
        j = min(3, int(across))
        blend = across - j
        trailing = ease((1.38 - z) / 0.87)
        mantle = ease((z - 0.81) / 0.21)
        bind(
            v,
            {
                "Root": (1 - trailing) * (1 - mantle),
                "Spine": (1 - trailing) * mantle,
                f"Rear drape.{j}": trailing * (1 - blend),
                f"Rear drape.{j+1}": trailing * blend,
            },
        )
    elif z < 0.81:
        side = -1 if left(v) else 1
        s = str(side)
        ankle = ankles[0 if side < 0 else 1]
        f = (
            ease((0.213 - z) / 0.061)
            if mira
            else ease((0.432 - z) / 0.161) * ease((0.253 - abs(x - ankle.x)) / 0.105)
        )
        v.co.z -= low[side] * f
        boot = ease(((0.166 if mira else 0.239) - z) / 0.063)
        bind(v, {"Foot." + s: f * boot, "Shin." + s: f * (1 - boot), "Root": 1 - f})
    elif z < 1.53:
        # Transfer the bent sleeve onto the measured arm, retaining the
        # torso and its seed box, pocket and rear panels as a continuous shell.
        k = ease((z - 0.81) / 0.21)
        if mira:
            sleeve = (
                ease((-0.185 - x) / 0.099)
                * ease((-0.20 - y) / 0.153)
                * ease((z - 0.88) / 0.099)
                * ease((1.254 - z) / 0.157)
            )
            bend = ease((-0.207 - y) / 0.188)
        else:
            sleeve = (
                ease((-0.205 - x) / 0.078)
                * ease((0.119 - y) / 0.115)
                * ease((z - 1.033) / 0.108)
                * ease((1.382 - z) / 0.153)
            )
            bend = ease((0.006 - y) / 0.107)
        if v.index >= end:
            sleeve = 0
        bind(
            v,
            {
                "Spine": k * (1 - sleeve),
                "Root": (1 - k) * (1 - sleeve),
                "Arm.-1": sleeve * (1 - bend),
                "Forearm.-1": sleeve * bend,
            },
        )
# Reinforce the inner sleeve under the scanned surface where it opens during
# a throw. Rolled cuffs overlap the palm without binding the fingers to cloth.
cloth = material(
    "Madder linen" if mira else "Charred wool",
    (0.14, 0.074, 0.05) if mira else (0.028, 0.018, 0.014),
)
edge = material("Waxed seam", (0.104, 0.048, 0.021) if mira else (0.053, 0.031, 0.017))
brush.bone = "Arm.-1"
stage["ellipsoid"](elbow, (0.077, 0.077, 0.077), cloth)
for a, b, r0, r1, bone in [
    (shoulder, elbow, 0.082, 0.074, "Arm.-1"),
    (elbow, wrist, 0.074, 0.047, "Forearm.-1"),
]:
    brush.bone = bone
    d = (b - a).normalized()
    r = d.cross(Z).normalized()
    s = r.cross(d)

    def tube(u, v):
        angle = u * 2 * pi
        radius = ((1 - v) * r0 + v * r1) * (
            1 + 0.068 * sin(26 * v + 1.2 * cos(angle * 4)) + 0.042 * sin(7 * angle)
        )
        return a.lerp(b, v) + radius * (r * cos(angle) + s * sin(angle))

    sleeve = brush.grid("Gathered cuff", tube, 44, 35, stage["concept"])
    # Map the upper mantle and cuff separately to their own painted cloth.
    if mira:
        u0, v0, du, dv = (
            (0.389, 0.718, 0.039, 0.021)
            if bone == "Arm.-1"
            else (0.373, 0.651, 0.028, 0.015)
        )
    else:
        u0, v0, du, dv = 0.608, 0.724, 0.021, 0.048
    uv(
        sleeve,
        lambda i: (
            u0 + du * cos(2 * pi * (i % 45) / 44),
            v0 + dv * (1 - 2 * (i // 45) / 35),
        ),
    )
    for v in (0.906, 0.962, 0.993):
        brush.tube("Bound sleeve", lambda u: tube(u, v), lambda t: 0.004, edge, 38)
    brush.grid("Folded edge", lambda u, v: tube(u, 1).lerp(b, v), 44, 6, cloth)
if not mira:
    # The three nested brush heads on the sling each retain a flared skirt
    # of dark horsehair under their brass ferrules.
    bronze = material("Oxidised brass", (0.188, 0.085, 0.031))
    bronze.metallic = 0.68
    brass = stage["brass"]
    brass.diffuse_color = (0.25, 0.113, 0.034, 1)
    rng = stage["rng"]
    for i, (bone, _, _) in enumerate(props):
        brush.bone = bone
        center = grip + V((-0.073 - 0.059 * i, -0.029, -0.279 - 0.083 * i))
        for z, r in [(0.012, 0.021), (0.073, 0.038), (0.086, 0.047)]:
            brush.tube(
                "Turned ring",
                lambda t: center + V((r * cos(t * 2 * pi), r * sin(t * 2 * pi), -z)),
                lambda t: 0.0032,
                bronze if z < 0.08 else brass,
                32,
            )
        for k in range(64):
            angle = k * 2 * pi / 64
            radial = X * cos(angle) + Y * sin(angle)
            length = rng.uniform(0.026, 0.047) + 0.007 * i
            width = rng.uniform(0.015, 0.037)
            brush.tube(
                "Flue brush",
                lambda t: center
                + radial * (0.035 + t * width)
                - Z * (0.079 + t * length),
                lambda t: 0.006 - 0.004 * t,
                stage["hair"][k % 5],
                6,
            )
finish(body, rig, None)


def turn(p, q):
    return Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p)


releases = {}


def pose(name, t, p, key, beat):
    walking = name == "Move"
    stride = sin(p) * walking
    rest = sin(p) * (name == "Idle")
    hit = beat("Hit", 0, 0.21, 0.29, 0.89)
    recoil = beat("Hit", 0.18, 0.42, 0.48, 1)
    fold = beat("Yield", 0.065, 0.89)
    breathe = beat("Yield", 0.04, 0.29, 0.32, 0.66)
    if mira:
        gather = beat("Attack", 0.025, 0.31, 0.32, 0.51)
        drive = beat("Attack", 0.293, 0.488, 0.51, 0.85)
        open_hand = beat("Attack", 0.35, 0.531, 0.62, 0.93)
        step = beat("Attack", 0.22, 0.45, 0.59, 0.96)
        lift = beat("Victory", 0.08, 0.465) - 0.36 * beat("Victory", 0.58, 0.86)
        inspect = beat("Victory", 0.45, 0.87)
        yaw = -0.244 * gather + 0.34 * drive - 0.19 * hit + 0.095 * lift
        bow = (
            -0.071 * gather + 0.136 * drive - 0.093 * hit + 0.181 * fold - 0.038 * lift
        )
        upper = Q(
            X,
            0.19 * gather
            - 0.501 * drive
            + 0.079 * stride
            - 0.086 * lift
            + 0.144 * hit
            - 0.146 * fold,
        ) @ Q(Y, 0.05 * gather + 0.1 * drive + 0.142 * lift)
        lower = Q(
            X,
            -0.61 * gather
            - 0.116 * drive
            + 0.347 * fold
            - 0.578 * lift
            - 0.22 * recoil,
        ) @ Q(Z, 0.375 * gather - 0.241 * drive + 0.27 * lift)
        palm = Q(
            X,
            0.186 * gather
            + 0.466 * open_hand
            + 0.21 * lift
            + 0.21 * hit
            - 0.31 * fold
            + 0.03 * rest,
        ) @ Q(Y, 0.21 * gather - 0.28 * open_hand - 0.174 * lift)
        glance = 0.176 * gather - 0.088 * open_hand + 0.108 * inspect + 0.29 * fold
        step_length = 0.148
    else:
        gather = beat("Attack", 0.015, 0.295, 0.326, 0.503)
        drive = beat("Attack", 0.27, 0.495, 0.552, 0.851)
        rake = beat("Attack", 0.278, 0.494, 0.601, 0.984)
        step = beat("Attack", 0.258, 0.466, 0.64, 0.926)
        lift = beat("Victory", 0.054, 0.487) - 0.62 * beat("Victory", 0.647, 0.913)
        salute = beat("Victory", 0.264, 0.74)
        yaw = -0.354 * gather + 0.435 * drive + 0.216 * hit - 0.14 * lift
        bow = (
            -0.071 * gather + 0.176 * drive - 0.141 * hit + 0.231 * fold - 0.066 * lift
        )
        upper = Q(
            X,
            0.153 * gather
            - 0.706 * drive
            - 0.071 * stride
            - 0.265 * lift
            + 0.21 * hit
            - 0.036 * fold,
        ) @ Q(Y, 0.28 * gather + 0.304 * drive + 0.242 * lift)
        lower = Q(
            X,
            0.013 * gather + 1.17 * drive + 0.366 * fold - 0.518 * lift - 0.29 * recoil,
        ) @ Q(Z, -0.53 * gather - 0.45 * drive + 0.16 * lift)
        palm = (
            Q(
                Y,
                -0.599 * beat("Attack", 0.233, 0.385, 0.428, 0.532)
                - 0.426 * beat("Attack", 0.578, 0.742, 0.801, 0.929),
            )
            @ Q(
                X,
                -0.332 * gather
                + 1.638 * rake
                + 0.432 * lift
                + 1.231 * fold
                + 0.19 * recoil
                - 0.057 * stride,
            )
            @ Q(Y, -0.18 * gather + 0.072 * rake - 0.54 * salute - 0.147 * fold)
        )
        glance = 0.043 * gather + 0.071 * rake - 0.15 * salute + 0.298 * fold
        step_length = 0.212
    bob = (
        0.008 * rest
        - 0.021 * stride**2
        - 0.041 * gather
        - 0.036 * hit
        - 0.072 * fold
        + 0.014 * lift
    )
    shift = (
        X * (0.026 * stride - 0.033 * step + 0.038 * recoil)
        + Z * bob
        + Y * (0.064 * gather - 0.144 * drive + 0.056 * hit)
    )
    spine = (
        Q(Z, yaw + 0.056 * stride + 0.019 * rest)
        @ Q(X, bow + 0.018 * rest - 0.037 * breathe)
        @ Q(Y, 0.059 * recoil - 0.058 * step)
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(Z, -0.64 * yaw + 0.135 * rest - 0.09 * stride - 0.157 * recoil)
        @ Q(X, glance + 0.023 * sin(2 * p) - 0.106 * hit - 0.072 * lift)
        @ Q(Y, 0.113 * fold - 0.116 * recoil),
    )
    key("Arm.-1", upper)
    key("Forearm.-1", lower)
    key("Hand.-1", palm)
    # Preserve a fixed support foot during the advance and return.
    for side in (-1, 1):
        lead = step if side == -1 else 0
        rise = 0.053 * max(0, side * stride) ** 2 + 0.184 * lead * (1 - lead)
        offset = (
            Y * (side * 0.105 * cos(p) * walking - step_length * lead)
            + Z * rise
            - shift
        )
        # Bend each knee forward in the rest plane. If the stance exceeds the
        # available leg length, absorb the excess under the hidden hip.
        hip, knee, ankle = legs[side]
        upper_leg = knee - hip
        calf = ankle - knee
        target = ankle + offset - hip
        unit = target.normalized()
        extension = (
            max(0, target.length - upper_leg.length - calf.length + 0.0001) * unit
        )
        target -= extension
        plane = (upper_leg - unit * upper_leg.dot(unit)).normalized()
        reach = (
            upper_leg.length_squared - calf.length_squared + target.length_squared
        ) / (2 * target.length)
        knee_new = (
            unit * reach
            + plane * max(0, upper_leg.length_squared - reach * reach) ** 0.5
        )
        thigh = upper_leg.rotation_difference(knee_new)
        shin = calf.rotation_difference(target - knee_new)
        key("Thigh." + str(side), thigh, extension)
        key("Shin." + str(side), thigh.inverted() @ shin)
        key("Foot." + str(side), shin.inverted())
    for j in range(5):
        flutter = 0.041 * sin(p + 0.47 * j) * walking + 0.016 * rest
        key(
            f"Rear drape.{j}",
            spine.inverted()
            @ Q(X, flutter + 0.039 * drive - 0.048 * hit + 0.021 * fold)
            @ Q(Z, 0.12 * yaw + 0.033 * stride),
        )
    orientation = spine @ upper @ lower @ palm
    if mira:
        # Follow the animated palm through release. Keep a ballistic path
        # independent of subsequent motion until the kernels hit the ground.
        hand_matrix = (
            Matrix.Translation(shift)
            @ turn(pelvis, spine)
            @ turn(shoulder, upper)
            @ turn(elbow, lower)
            @ turn(wrist, palm)
        )
        frame = round(t * counts[2])
        for i, (bone, _, center) in enumerate(props):
            q = orientation
            point = hand_matrix @ center
            scale = 1
            if name == "Attack":
                release = 22 + (7 * i) % 5
                if frame < release:
                    releases[i] = (point, None)
                else:
                    origin, velocity = releases[i]
                    if velocity is None:
                        velocity = (point - origin) * 24
                        velocity = V(
                            (
                                0.37 * velocity.x + 0.69 * sin(2.4 * i),
                                -0.91 - 0.54 * ((11 * i) % 17) / 16,
                                1.28 + 0.94 * ((7 * i) % 17) / 16,
                            )
                        )
                        origin = point
                        releases[i] = (origin, velocity)
                    dt = (frame - release) / 24
                    duration = (
                        velocity.z + (velocity.z**2 + 19.62 * (origin.z - 0.012)) ** 0.5
                    ) / 9.81
                    dt = min(dt, duration)
                    point = origin + velocity * dt - Z * (4.905 * dt**2)
                    q = Q(X, dt * (12 + i)) @ Q(Y, dt * 8)
                    scale = max(0.0001, 1 - ease((frame - release - 24 * duration) / 3))
                    if frame >= 49:
                        point = hand_matrix @ center
                        q = orientation
                        scale = max(0.0001, ease((frame - 49) / 5))
            key(bone, q, point - center)
            control = rig.pose.bones[bone]
            control.scale = V((scale,) * 3)
            control.keyframe_insert(
                "scale",
                frame=round(
                    t
                    * counts[
                        ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(
                            name
                        )
                    ]
                ),
            )
    else:
        # Compensate hand rotation at the attachment. Differing strap lengths
        # move through the lowest point at different times.
        for i, (bone, _, _) in enumerate(props):
            lag = 0.017 * i
            trail = beat("Attack", 0.256 + lag, 0.451 + lag, 0.47 + lag, 0.611 + lag)
            fling = beat("Attack", 0.461 + lag, 0.646 + lag, 0.658 + lag, 0.953 + lag)
            pendulum = Q(
                X,
                0.087 * rest
                + 0.207 * stride
                + 0.31 * gather
                + 0.324 * trail
                - 0.826 * fling
                + 0.24 * hit
                - 0.284 * recoil
                - 0.135 * fold
                - 0.194 * lift,
            ) @ Q(Y, -0.202 * drive - 0.181 * lift - 0.11 * hit)
            key(bone, orientation.inverted() @ pendulum)


bake(rig, counts, pose)
