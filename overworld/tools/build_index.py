import json, base64, struct, math, pathlib
REG=[('howe-sound','data/proof-howe-sound.json','data/proof-heightmap.json')]
for p in sorted(pathlib.Path('data/regions').glob('*-skeleton.json')):
    slug=p.name[:-len('-skeleton.json')]
    REG.append((slug,str(p),f'data/regions/{slug}-heightmap.json'))
out=[]
for slug,sp,hp in REG:
    sk=json.load(open(sp)); hm=json.load(open(hp))
    raw=base64.b64decode(hm['data']); G=hm['grid']
    grid=struct.unpack('<%dh'%(len(raw)//2),raw)
    S,W,N,E=sk['bbox']
    # median building centroid snap, same as renderer
    cents=[(sum(q[0] for q in b['p'])/len(b['p']),sum(q[1] for q in b['p'])/len(b['p'])) for b in sk['buildings']]
    sett=[]
    for s in sk['settlements']:
        near=[c for c in cents if math.hypot(c[0]-s['x'],c[1]-s['y'])<1300]
        x,y=s['x'],s['y']
        if len(near)>8:
            xs=sorted(c[0] for c in near); ys=sorted(c[1] for c in near)
            x,y=xs[len(xs)//2],ys[len(ys)//2]
        col=min(G-1,max(0,round((s['lon']-W)/(E-W)*(G-1))))
        row=min(G-1,max(0,round((N-s['lat'])/(N-S)*(G-1))))
        sett.append({**s,'x':round(x),'y':round(y),'h':max(grid[row*G+col],0)})
    out.append({'slug':slug,'skeleton':sp,'heightmap':hp,'bbox':sk['bbox'],'origin':sk['origin'],
                'counts':sk['counts'],'settlements':sett})
    print(slug,sk['counts']['buildings'])
json.dump(out,open('data/index.json','w'))
print(len(out),'regions',sum(len(r['settlements']) for r in out),'settlements',
      sum(r['counts']['buildings'] for r in out),'buildings')
