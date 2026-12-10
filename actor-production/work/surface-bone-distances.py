"""Measure travel over the mesh surface from samples along each fitted bone."""
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

src = np.load(sys.argv[1])
points, index = np.unique(np.round(src['positions'], 6), axis=0, return_inverse=True)
edges = np.unique(np.sort(index[src['edges']], axis=1), axis=0)
length = np.linalg.norm(points[edges[:, 0]] - points[edges[:, 1]], axis=1)
graph = coo_matrix((length, edges.T), shape=(len(points), len(points))).tocsr()
graph = graph.maximum(graph.T)
tree = cKDTree(points)
height = np.ptp(points[:, 2])
distances = []
for a, b in src['bones']:
    samples = np.linspace(a, b, max(3, int(np.linalg.norm(b-a)/(.012*height))))
    radial, ids = tree.query(samples)
    seeds, first = np.unique(ids, return_inverse=True)
    offsets = np.full(len(seeds), np.inf)
    np.minimum.at(offsets, first, radial)
    routes = dijkstra(graph, indices=seeds) + offsets[:, None]
    distances.append(routes.min(axis=0)[index])
np.save(sys.argv[2], np.stack(distances, axis=1))
