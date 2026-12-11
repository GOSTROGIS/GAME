from pathlib import Path
import sys
w=Path(__file__).resolve().parent;sys.path.insert(0,str(w/'pose-packages'))
import mediapipe as mp,numpy as np,cv2
from PIL import Image,ImageDraw
src=next((w/'GAME/assets/characters/npcs/charnel-households').glob('ilyen-doorborn-outer*.png'));im=Image.open(src).convert('RGB');sw,sh=im.size
crop=(int(105*sw/320),0,int(185*sw/320),int(86*sh/480));p=im.crop(crop).resize((440,470));base=np.array(p);face=None
with mp.solutions.face_mesh.FaceMesh(static_image_mode=True,max_num_faces=1,refine_landmarks=True,min_detection_confidence=.12) as fm:
 for arr in (base,np.uint8(np.sqrt(base/255)*255),cv2.cvtColor(cv2.equalizeHist(cv2.cvtColor(base,cv2.COLOR_RGB2GRAY)),cv2.COLOR_GRAY2RGB)):
  result=fm.process(arr)
  if result.multi_face_landmarks:
   face=result.multi_face_landmarks[0];break
if face is None:raise ValueError('Portrait face detection failed')
q=np.asarray([(f.x*440,f.y*470,f.z*440) for f in face.landmark]);xy=np.column_stack(((crop[0]+q[:,0]*(crop[2]-crop[0])/440)*320/sw,(crop[1]+q[:,1]*(crop[3]-crop[1])/470)*480/sh));depth=q[:,2]*(crop[2]-crop[0])*320/440/sw
from mediapipe.python.solutions.face_mesh_connections import FACEMESH_TESSELATION as es
adj={}
for a,b in es:adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
tris=sorted({tuple(sorted((a,b,c))) for a,neighbors in adj.items() for b in neighbors for c in neighbors.intersection(adj[b])})
np.savez(w/'ilyen-likeness.npz',xy=xy,z=depth,tri=tris);print('Landmarks',len(xy),'face triangles',len(tris),'x y z',[(i,xy[i].round(2),round(depth[i],2)) for i in [1,10,33,133,263,362,152,61,291,234,454,468,473]])
d=ImageDraw.Draw(p)
for i in (1,10,33,133,263,362,152,61,291,234,454,468,473):x,y=q[i,:2];d.ellipse((x-1,y-1,x+1,y+1),fill=(255,0,0))
p.save(w/'ilyen-landmarks.jpg')
