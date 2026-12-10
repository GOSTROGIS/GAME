"""Record projected joint centers from each actor's reviewed 240px Blender front view."""
import json,numpy as np
from pathlib import Path
from PIL import Image
w=Path(__file__).resolve().parent
# For each side: ear/neck edge, shoulder, elbow, wrist, palm, hip, knee, ankle, toe.
poses={
'kiln_thrall':[
[(128,30),(109,52),(95,81),(88,96),(84,101),(120,139),(109,170),(105,206),(86,217)],
[(139,31),(159,52),(174,83),(164,117),(158,128),(144,140),(148,173),(153,204),(164,216)]],
'slag_foreman':[
[(113,29),(82,40),(58,80),(68,114),(73,124),(101,129),(90,165),(89,205),(65,218)],
[(130,29),(154,40),(179,79),(172,112),(165,121),(132,131),(141,162),(149,205),(160,217)]],
'chain_stoker':[
[(123,29),(91,48),(69,88),(57,137),(50,155),(102,132),(81,170),(69,201),(49,216)],
[(136,29),(143,49),(156,87),(177,119),(190,137),(132,132),(141,171),(143,204),(158,216)]],
'clinker_page':[
[(116,29),(99,48),(87,91),(77,137),(69,159),(115,145),(106,176),(103,210),(78,222)],
[(127,30),(153,49),(173,86),(171,132),(164,152),(139,146),(149,179),(153,212),(163,220)]],
'coral_knuckle':[
[(106,34),(94,62),(81,100),(70,133),(67,147),(110,145),(106,176),(105,206),(76,220)],
[(130,37),(149,67),(167,101),(171,132),(173,148),(139,146),(149,177),(156,209),(167,221)]],
'memory_carillonneur':[
[(118,28),(98,52),(78,89),(80,118),(75,139),(109,116),(98,159),(91,202),(88,216)],
[(126,28),(140,52),(157,83),(162,105),(158,117),(126,119),(138,159),(140,204),(150,216)]],
'trench_waif':[
[(106,32),(80,53),(61,91),(53,124),(49,137),(88,141),(84,170),(81,198),(58,212)],
[(128,31),(152,51),(171,87),(180,109),(179,124),(137,141),(143,171),(148,200),(156,214)]]}
for n,sides in poses.items():
 d=w/'actor-drafts/bestiary'/n
 a=np.array(Image.open(d/'individual-design-views/front.png').convert('RGB').resize((240,240))).astype(float)
 yy,xx=np.where(np.max(abs(a-a[0,0]),axis=2)>11);lo=np.array([xx.min(),yy.min()]);span=np.array([np.ptp(xx),np.ptp(yy)])
 indices=[7,11,13,15,19,23,25,27,31];coords={}
 for k,side in enumerate(sides):
    # Image-left is the creature's right in frontal view.
    for i,p in zip(indices,side):coords[str(i+(1 if k==0 else 0))]=((np.array(p)-lo)/span).tolist()
 (d/'traced-joints.json').write_text(json.dumps(dict(source='Blender front pose trace',points=coords),indent=2))
print(len(poses),'creatures with individual humanoid joint layouts')
