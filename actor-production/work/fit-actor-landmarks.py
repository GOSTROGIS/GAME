"""Measure humanoid joints on the same reference used for reconstruction."""
from pathlib import Path
import json
import sys
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work/'pose-packages'))
import mediapipe as mp
import numpy as np
from PIL import Image, ImageDraw

repo=work/'GAME'
rows=json.loads((repo/'assets/3d/actors/roster.json').read_text())
options=mp.tasks.vision.PoseLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=str(work/'pose_landmarker_full.task')),
    min_pose_detection_confidence=.5,num_poses=1)
edges=[(11,12),(11,13),(13,15),(12,14),(14,16),(11,23),(12,24),(23,24),
       (23,25),(25,27),(27,31),(24,26),(26,28),(28,32)]
with mp.tasks.vision.PoseLandmarker.create_from_options(options) as detector:
    for row in rows:
        if row['family'] and row['key'] not in sys.argv[1:]: continue
        if len(sys.argv)>1 and row['key'] not in sys.argv[1:]: continue
        directory=work/'actor-drafts'/row['key']
        path=repo/row['cutout'] if row['cutout'] else directory/'mask-draft.png'
        if not path.exists(): continue
        with Image.open(path) as img: rgba=img.convert('RGBA')
        rgba.thumbnail((850,850))
        mask=np.array(rgba.getchannel('A'))
        ys,xs=np.where(mask>127)
        if not len(xs): continue
        rgb=Image.new('RGB',rgba.size,(160,160,160))
        rgb.paste(rgba,mask=rgba.getchannel('A'))
        result=detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(rgb)))
        if not result.pose_landmarks: continue
        pose=result.pose_landmarks[0]
        pts=[((p.x*rgb.width-xs.min())/np.ptp(xs),(p.y*rgb.height-ys.min())/np.ptp(ys),p.visibility) for p in pose]
        directory.mkdir(exist_ok=True,parents=True)
        (directory/'landmarks.json').write_text(json.dumps(pts))
        draw=ImageDraw.Draw(rgb)
        for a,b in edges:
            draw.line([(pose[k].x*rgb.width,pose[k].y*rgb.height) for k in (a,b)],
                      fill='lime' if min(pose[k].visibility for k in (a,b))>.7 else 'orange',width=2)
        rgb.thumbnail((260,320))
        rgb.save(directory/'landmarks-review.png')
        print(row['key'],round(min(pose[i].visibility for i in [11,12,13,14,15,16,23,24,25,26,27,28]),2),flush=True)

