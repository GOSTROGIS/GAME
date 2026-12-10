"""Smooth skin weights across connected cloth and skin in units of body height."""
import sys
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import factorized

data=np.load(sys.argv[1])
p=data['positions']
p=(p-p.min(0))/np.ptp(p[:,2])
_,mapping=np.unique(np.rint(p*5000).astype(int),axis=0,return_inverse=True)
count=np.bincount(mapping)
def average(array):
    result=np.zeros((len(count),array.shape[1]))
    np.add.at(result,mapping,array)
    return result/count[:,None]
vertices=average(p)
weights=average(data['weights'])
tri=mapping[data['triangles']]
a,b,c=vertices[tri].transpose(1,0,2)
area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
mass=np.bincount(tri.ravel(),np.repeat(area/3,3),minlength=len(vertices))
edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
opp=np.concatenate([c,a,b])
u=vertices[edges[:,0]]-opp
v=vertices[edges[:,1]]-opp
cot=np.einsum('ij,ij->i',u,v)/np.maximum(np.tile(4*area,3),1e-12)
adj=coo_matrix((np.clip(cot,0,25),edges.T),shape=(len(count),len(count))).tocsr()
adj=adj+adj.T
lap=diags(np.asarray(adj.sum(1)).ravel())-adj
mass=np.maximum(mass,1e-9)
radius=float(sys.argv[3])
solve=factorized((diags(mass)+radius**2*lap).tocsc())
field=np.maximum(solve(mass[:,None]*weights),0)
# glTF retains four influences. Fade the weakest at transitions between groups.
rank=np.argsort(-field,axis=1)[:,:5]
sorted_weights=np.take_along_axis(field,rank,axis=1)
kept=np.maximum(sorted_weights[:,:4]-sorted_weights[:,4:],1e-12)
kept/=kept.sum(1,keepdims=True)
np.savez(sys.argv[2],indices=rank[mapping,:4],weights=kept[mapping])
