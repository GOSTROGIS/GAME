import trimesh,numpy as np
from pathlib import Path
w=Path(__file__).resolve().parent
m=trimesh.load(w/'actor-drafts/bestiary/stonejaw_vixen/textured.glb',force='mesh')
p=m.vertices;q=(p-p.min(0))/np.ptp(p,axis=0)
for x,y in [(48,376),(169,343),(256,322),(326,341),(60,246),(267,135),(173,164),(330,183),(407,251)]:
    u=(x-33)/414;v=(389-y)/299;ds=(q[:,0]-u)**2+(q[:,1]-v)**2;print(x,y,np.round(np.percentile(q[np.argsort(ds)[:48],2],[5,50,95]),2))
