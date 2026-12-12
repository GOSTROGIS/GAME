"""Solve a planted two-link limb and bake rotations in the rest frame."""

from mathutils import Vector as V


def record(pose, frame, name, q, shift=V((0, 0, 0))):
    b = pose[name]
    r = b.bone.matrix_local.to_quaternion()
    b.rotation_mode = "QUATERNION"
    b.rotation_quaternion = r.inverted() @ q @ r
    b.location = r.inverted() @ shift
    b.keyframe_insert("rotation_quaternion", frame=frame)
    b.keyframe_insert("location", frame=frame)


def plant(legs, key, name, offset):
    a, k, h, _ = map(V, legs[name])
    arm = k - a
    shin = h - k
    axis = h + offset - a
    unit = axis.normalized()
    normal = arm - arm.dot(unit) * unit
    if normal.length < 0.001:
        normal = unit.orthogonal()
    d = (arm.length_squared - shin.length_squared + axis.length_squared) / (
        2 * axis.length
    )
    elbow = unit * d + normal.normalized() * max(0, arm.length_squared - d * d) ** 0.5
    top = arm.rotation_difference(elbow)
    lower = shin.rotation_difference(axis - elbow)
    key(name, top)
    key(name + ".Lower", top.inverted() @ lower)
    key(name + ".Foot", lower.inverted())
