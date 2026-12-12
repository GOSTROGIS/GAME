"""Reimport the published creature GLB, then sample each action in Blender 4.3."""

import bpy
from pathlib import Path
import sys
from math import isfinite

asset = Path(sys.argv[-1]).resolve()
expected = {
    "shutter_gnawer": (60, 16, 26, 12, 36, 30),
    "cairn_rack": (72, 24, 42, 15, 36, 30),
    "bread_mite_swarm": (72, 18, 30, 14, 36, 30),
}
actor = asset.parent.name if asset.name == "model.glb" else asset.stem.replace("-", "_")
timings = dict(
    zip(["Idle", "Move", "Attack", "Hit", "Victory", "Yield"], expected[actor])
)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
bpy.ops.import_scene.gltf(filepath=str(asset))
(rig,) = [obj for obj in scene.objects if obj.type == "ARMATURE"]
clips = {a.name.split("_")[0]: a for a in bpy.data.actions}
assert len(bpy.data.actions) == len(timings) and clips.keys() == timings.keys(), clips
# Mute stashed takes to isolate each decoded clip.
for track in rig.animation_data.nla_tracks:
    track.mute = True


def sample(frame):
    scene.frame_set(frame)
    evaluated = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return {
        b.name: tuple(x for row in b.matrix for x in row) for b in evaluated.pose.bones
    }


def distance(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


for name, count in timings.items():
    clip = clips[name]
    assert abs(clip.frame_range.x) < 1e-4 and abs(clip.frame_range.y - count) < 1e-4, (
        name,
        clip.frame_range[:],
    )
    rig.animation_data.action = clip
    frames = [sample(i) for i in range(count + 1)]
    assert all(isfinite(x) for f in frames for row in f.values() for x in row), name
    first, last = frames[0], frames[-1]
    moving = {
        bone
        for bone in first
        if max(distance(f[bone], first[bone]) for f in frames) > 0.001
    }
    assert "Head" in moving, (name, moving)
    if actor == "bread_mite_swarm":
        assert all("Nymph_" + str(i) in moving for i in range(11)), (name, moving)
    if name in ("Idle", "Move", "Attack", "Hit"):
        error = max(distance(first[b], last[b]) for b in first)
        assert error < 1e-4, (name, error)
    print(actor, name, count, "frames,", len(moving), "moving bones")
