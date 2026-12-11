"""Register the Scion's actual eyes, mouth, lapels, gauntlets and boots to the volumetric draft."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np,json
from scipy.interpolate import RBFInterpolator
w=Path(__file__).resolve().parent;d=w/'actor-drafts/origins/oathless_scion'
spec=spec_from_file_location('atlas',w/'bake-actor-concept.py');atlas=module_from_spec(spec);spec.loader.exec_module(atlas)
# Studio front pixel positions mapped to the 250x500 master concept.
anchors=[
 (224,33,126,12),(214,44,110,24),(237,46,138,25),(220,51,118,35),
 (231,51,132,35),(224,56,125,44),(225,63,126,52),(225,72,126,62),
 (207,70,106,64),(249,71,146,66),(211,89,105,85),(239,89,139,87),
 (190,110,83,104),(259,106,181,91),(207,140,100,134),(239,145,145,135),(268,142,182,147),
 (186,159,76,154),(212,171,102,168),(237,171,137,157),(254,183,160,179),
 (174,211,66,208),(177,246,66,228),(172,262,65,246),(165,279,59,251),
 (219,204,115,189),(230,208,130,203),(238,215,140,217),(243,232,144,244),
 (198,256,86,246),(205,306,84,286),(171,385,65,419),(189,359,79,388),
 (223,357,110,380),(217,417,105,451),(180,436,67,471),(209,435,104,470),
 (245,399,139,426),(239,432,131,482),(225,446,121,493),
 (270,275,167,275),(314,280,226,303),(289,311,200,329),(260,385,166,422),
 (241,287,142,308),(238,253,132,267)]
a=np.array(anchors);warp=RBFInterpolator(a[:,:2],a[:,2:],smoothing=1.4)
def project(xy,shape):
    uv=np.vstack([warp(chunk) for chunk in np.array_split(xy*[154,414]+[164,33],32)])
    return uv*np.array([shape[1]/250,shape[0]/500])
atlas.bake(d/'mesh.glb',w/'GAME/assets/characters/oathless-scion-v2.png',d/'registered.glb',project)
# Paired shoulders, elbows, wrists, palms, hips, knees, ankles, toes.
sides=[[(216,62),(197,104),(181,172),(174,238),(170,260),(214,235),(204,329),(210,413),(184,435)],
       [(237,63),(257,103),(266,163),(237,196),(221,204),(241,239),(242,326),(238,415),(230,441)]]
ids=[7,11,13,15,19,23,25,27,31]
landmarks={str(k+(i==0)):((np.array(v)-[164,33])/[154,414]).tolist() for i,side in enumerate(sides) for k,v in zip(ids,side)}
(d/'traced-joints.json').write_text(json.dumps({'source':'Hand traced from the studio front view','points':landmarks},indent=2))

