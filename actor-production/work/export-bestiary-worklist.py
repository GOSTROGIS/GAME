"""Export the canonical family-by-family production status for every individual creature."""
import csv,json,sys
from pathlib import Path
work=Path(__file__).resolve().parent
def export(catalog_path):
    catalog=json.loads(catalog_path.read_text())
    roster=json.loads((work/'GAME/assets/3d/actors/roster.json').read_text())
    result=[]
    for actor in roster:
        key=actor['key']
        if not key.startswith('bestiary/'):
            continue
        slug=key.split('/')[1];asset=catalog['actors'][key]
        folder=work/'actor-drafts'/key
        receipt=folder/'webgl-pose-review.json'
        pose=json.loads(receipt.read_text(encoding='utf-8-sig')) if receipt.is_file() else {}
        verified=(pose.get('sha256')==asset['sha256'] and pose.get('movedVertices',0)>0 and pose.get('changedPixels',0)>0)
        assert verified==asset['webgl'],key
        studio=json.loads((folder/'individual-design-views/studio-review.json').read_text())
        assert studio['sha256']==asset['sha256'] and len(studio['views'])==4,key
        result.append([actor['family'],actor['name'],'Pose tested' if verified else 'Needs pose verification',pose.get('bones','') if verified else '',
                       'https://gostrogis.github.io/GAME/bestiary/forms/'+slug+'/',asset['sha256'],catalog['revision']])
    assert len(result)==178 and len({row[4] for row in result})==178
    result.sort(key=lambda row:(row[0],row[2]=='Pose tested',row[1]))
    dest=work.parent/'outputs/bestiary-production-status.csv'
    with dest.open('w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f);wr.writerow(['Family','Creature','Exported rig','Bones in verified export','Public profile','Model SHA-256','Catalog revision']);wr.writerows(result)
    print(f'{len(result)} creature records, {sum(row[2]=="Needs pose verification" for row in result)} awaiting pose verification')
if __name__=='__main__':export(Path(sys.argv[1]))
