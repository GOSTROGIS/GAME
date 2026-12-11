"""Locate source/render correspondences and export a side-by-side landmark check per cast member."""
from pathlib import Path
import json,sys
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w/'pose-packages'))
import mediapipe as mp
import numpy as np
from PIL import Image, ImageDraw
import trimesh
roster={r['key']:r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())}
checks=[]
options=mp.tasks.vision.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(w/'pose_landmarker_full.task')),min_pose_detection_confidence=.45,num_poses=1)
edges=[(7,8),(11,12),(11,13),(13,15),(15,19),(12,14),(14,16),(16,20),(11,23),(12,24),(23,24),(23,25),(25,27),(27,31),(24,26),(26,28),(28,32)]
with mp.tasks.vision.PoseLandmarker.create_from_options(options) as det:
    for slug in sys.argv[1:]:
        key='cast/'+slug;d=w/'actor-drafts'/key;ref=w/'GAME'/roster[key]['cutout'] if roster[key]['cutout'] else d/'mask-draft.png'
        cut=Image.open(ref).convert('RGBA');cut.thumbnail((700,700));master=Image.new('RGB',cut.size,(107,107,107));master.paste(cut,mask=cut.getchannel('A'))
        front=Image.open(w/'studio-queue'/key/'front.png').convert('RGB')
        bound=np.ptp(trimesh.load(d/'mesh.glb',force='mesh').vertices,axis=0)[:2];span=bound/max(bound)*480/1.16
        poses=[];panels=[]
        for im in (front,master):
            result=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(im)))
            if not result.pose_landmarks:break
            pose=np.array([(p.x,p.y,p.visibility) for p in result.pose_landmarks[0]])
            poses.append(pose.copy());draw=ImageDraw.Draw(im)
            for i,j in edges:draw.line([tuple(pose[k,:2]*im.size) for k in [i,j]],fill='lime' if min(pose[i,2],pose[j,2])>.72 else 'orange',width=2)
            im.thumbnail((138,196));panels.append(im.copy())
        if len(poses)<2:print('unresolved',slug);continue
        pos=(poses[0][:,:2]*480-(240-span/2))/span
        (d/'cast-correspondences.json').write_text(json.dumps({'model':pos.tolist(),'source':poses[1][:,:2].tolist(),'confidence':np.minimum(poses[0][:,2],poses[1][:,2]).tolist()},indent=1))
        (d/'traced-joints.json').write_text(json.dumps({'source':'Landmarks measured on the selected Blender front','points':{str(i):v.tolist() for i,v in enumerate(pos)}}))
        tile=Image.new('RGB',(280,218),'#151719')
        for j,im in enumerate(panels):tile.paste(im,(j*140+(140-im.width)//2,0))
        ImageDraw.Draw(tile).text((2,199),slug,fill='white');checks.append(tile)
if checks:
    sheet=Image.new('RGB',(840,218*((len(checks)+2)//3)),'#151719')
    for i,im in enumerate(checks):sheet.paste(im,((i%3)*280,(i//3)*218))
    sheet.save(w/'cast-joint-overlay.jpg')
print('paired detections',len(checks))

