from pathlib import Path
import sys,json,numpy as np
from PIL import Image
w=Path('work').resolve();sys.path.insert(0,str(w/'march-facemesh-env'))
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
model=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(w/'march-reconstruction-tools/face_landmarker.task')),min_face_detection_confidence=.12,min_face_presence_confidence=.20))
for id,x,y in [('dorra_clack',.757,.372),('harl_tench',.60,.078)]:
 im=Image.open(w/'march-concepts'/(id+'.webp')).convert('RGB')
 for size in (.23,.31,.415,.20):
  side=round(im.width*size);xx=round(x*im.width-.5*side);yy=round(y*im.height-.45*side)
  crop=im.crop((xx,yy,xx+side,yy+side)).resize((512,512),Image.Resampling.LANCZOS)
  for a in (0,15,-15,30,-30):
   C=np.array(crop.rotate(a,resample=Image.Resampling.BICUBIC));ans=model.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=C))
   if ans.face_landmarks:
    verts=[]
    for p in ans.face_landmarks[0]:
     q=np.array([p.x-.5,p.y-.5]);ang=np.deg2rad(a);xy=np.array([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]])@q+.5;verts.append([(xx+xy[0]*side)/im.width,(yy+xy[1]*side)/im.height,p.z*side/im.width])
    (w/'afterward-studio'/id/'face-points.json').write_text(json.dumps(verts));print(id,len(verts),flush=True);break
  if (w/'afterward-studio'/id/'face-points.json').exists():break
