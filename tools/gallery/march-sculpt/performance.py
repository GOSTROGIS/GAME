"""Bake local poses against the refreshed editable studio model."""

import sys, runpy, bpy
from pathlib import Path
from math import sin, pi
from mathutils import Vector as V, Quaternion as Q
from stride import record

X, Y, Z = [V(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]


def restore(script):
    args = sys.argv
    try:
        # Run the sculpt stage without its static GLB export.
        sys.argv = args[: args.index("--")] if "--" in args else args
        return runpy.run_path(str(Path(__file__).with_name(script)))
    finally:
        sys.argv = args


def bake(rig, counts, pose):
    bpy.context.scene.render.fps = 24
    rig.animation_data_create()
    for name, count in zip(
        ("Idle", "Move", "Attack", "Hit", "Victory", "Yield"), counts, strict=True
    ):
        clip = bpy.data.actions.new(name)
        clip.use_fake_user = True
        rig.animation_data.action = clip
        for frame in range(count + 1):
            t = frame / count

            def key(bone, q=Q(), shift=V((0, 0, 0))):
                record(rig.pose.bones, frame, bone, q, shift)

            def ease(start, end):
                u = max(0, min(1, (t - start) / (end - start)))
                return u * u * (3 - 2 * u)

            def beat(action, a, b, c=1, d=2):
                return (ease(a, b) - ease(c, d)) if name == action else 0

            pose(name, t, 2 * pi * t, key, beat)
        rig.animation_data.action = None
    for b in rig.pose.bones:
        b.matrix_basis.identity()
    if "--" in sys.argv:
        target = Path(sys.argv[-1]).resolve()
        assert target.suffix == ".glb"
        target.parent.mkdir(exist_ok=True, parents=True)
        bpy.ops.export_scene.gltf(
            filepath=str(target),
            export_animation_mode="ACTIONS",
            export_frame_range=False,
            export_force_sampling=True,
        )
