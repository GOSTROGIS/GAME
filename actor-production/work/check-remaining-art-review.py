from pathlib import Path
import csv,json,collections
w=Path('work');out=Path('outputs/remaining-creature-art-review.csv');status=list(csv.DictReader(open('outputs/bestiary-production-status.csv',encoding='utf-8-sig')));roster={a['key']:a for a in json.load(open(w/'GAME/assets/3d/actors/roster.json'))}
expected={'bestiary/'+r['Public profile'].split('/')[-2]:r for r in status if r['Exported rig']=='Needs pose verification'}
entries=[]
for line in (w/'remaining-art-notes.txt').read_text(encoding='utf-8-sig').splitlines():
 if not line.strip():continue
 k,obs,act=line.split('|');key='bestiary/'+k;r=expected[key];assert roster[key]['family']==r['Family']
 assert (w/'GAME'/roster[key]['concept']).is_file()
 assert all((w/'studio-queue'/key/(view+'.png')).is_file() for view in ('front','side','combat'))
 entries.append((r['Family'],key,obs,act))
assert len(entries)==len(expected)==51 and len(set(r[1] for r in entries))==51 and {r[1] for r in entries}==set(expected)
with out.open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f);writer.writerow(['Family','Actor key','Visible mismatch or feature to preserve','Next model or pose check']);writer.writerows(entries)
with out.open(encoding='utf-8-sig',newline='') as f:read=list(csv.reader(f))
assert len(read)==52 and all(len(r)==4 and all(r) for r in read) and len({r[1] for r in read[1:]})==51
print('Verified 51 unique pending actor keys in six families against status and canonical roster. Reopened 51 complete CSV data rows.',dict(collections.Counter(r[0] for r in entries)))
