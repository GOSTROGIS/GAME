"""Manual source and studio landmarks for the six-window Subcanon portrait."""
from pathlib import Path
import json,numpy as np,trimesh
from PIL import Image
w=Path(__file__).resolve().parent;d=w/'actor-drafts/cast/subcanon_liora_seventh_apology'
# Camera-facing left is the right side of the actor. Image coordinates use the 480px comparison.
pairs={0:((247,60),(248,36)),2:((249,55),(252,28)),5:((236,54),(241,28)),7:((257,62),(264,39)),8:((226,64),(229,38)),9:((249,68),(254,45)),10:((241,68),(246,45)),
11:((275,103),(278,86)),12:((207,104),(207,87)),13:((297,157),(305,157)),14:((186,163),(186,164)),15:((313,218),(329,218)),16:((177,221),(167,221)),19:((320,240),(339,243)),20:((170,242),(160,246)),23:((265,231),(270,226)),24:((222,230),(219,227)),25:((275,327),(276,343)),26:((209,331),(206,350)),27:((278,411),(282,439)),28:((194,410),(186,438)),31:((286,437),(298,469)),32:((190,436),(183,468))}
ref=Image.open(d/'mask-draft.png');W,H=ref.size;sc=480/max(ref.size);off=(480-np.array(ref.size)*sc)/2
q=np.ptp(trimesh.load(d/'mesh.glb',force='mesh').vertices,axis=0)[:2];span=q/q.max()*480/1.16
M=np.full((33,2),.5);S=M.copy();conf=np.zeros(33)
for i,(a,b) in pairs.items():
    M[i]=(a-(240-span/2))/span;S[i]=(b-off)/(np.array(ref.size)*sc);conf[i]=1
(d/'cast-correspondences.json').write_text(json.dumps({'model':M.tolist(),'source':S.tolist(),'confidence':conf.tolist()}))
(d/'traced-joints.json').write_text(json.dumps({'source':'Manually aligned studio and concept landmarks','points':{str(i):M[i].tolist() for i in pairs}}))
