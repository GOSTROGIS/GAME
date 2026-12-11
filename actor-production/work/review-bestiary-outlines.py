"""Prioritize front outline reviews using the actual GLB and source illustration."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw

work = Path(__file__).resolve().parent
size = 192


def normalize(image):
    box = image.getbbox()
    if not box:
        return None
    image = image.crop(box)
    scale = (size - 4) / max(image.size)
    width, height = [max(1, round(value * scale)) for value in image.size]
    image = image.resize((width, height), Image.Resampling.NEAREST)
    result = Image.new('L', (size, size))
    result.paste(image, ((size - width) // 2, (size - height) // 2))
    return np.asarray(result) > 0


def concept_outline(path):
    with Image.open(path) as source:
        source.thumbnail((768, 768))
        rgba = np.array(source.convert('RGBA'))
    if np.mean(rgba[:, :, 3] < 30) > .05:
        mask = rgba[:, :, 3] > 80
        method = 'source alpha'
    else:
        light = rgba[:, :, :3].max(axis=2)
        border = np.concatenate([light[0], light[-1], light[:, 0], light[:, -1]])
        if np.quantile(border, .95) > 16:
            return None, 'manual background review'
        mask = light > 20
        method = 'dark background estimate'
    return normalize(Image.fromarray(mask.astype(np.uint8) * 255)), method


def model_outline(path):
    scene = trimesh.load(path, force='scene', process=False)
    triangles = []
    for node in scene.graph.nodes_geometry:
        transform, geometry = scene.graph[node]
        mesh = scene.geometry[geometry]
        vertices = trimesh.transform_points(mesh.vertices, transform)
        triangles.append(vertices[mesh.faces, :2])
    xy = np.concatenate(triangles) * [1, -1]
    xy -= xy.min(axis=(0, 1))
    xy *= (size - 4) / xy.max()
    image = Image.new('L', (size, size))
    draw = ImageDraw.Draw(image)
    for points in np.rint(xy).astype(int).reshape(-1, 6).tolist():
        draw.polygon(points, fill=255)
    return normalize(image)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cast', action='store_true', help='Review origins and cast members together.')
    cast = parser.parse_args().cast
    roster = json.loads((work / 'GAME/assets/3d/actors/roster.json').read_text())
    results = []
    for actor in roster:
        if actor['key'].startswith('bestiary/') == cast:
            continue
        folder = work / 'actor-drafts' / actor['key']
        review = json.loads((folder / 'individual-design-views/studio-review.json').read_text())
        art = actor['cutout'] or actor['concept']
        source = work / 'GAME' / art if art else folder / 'concept-candidate.png'
        reference, method = concept_outline(source)
        if not art:
            method = 'candidate portrait, ' + method
        overlap = ''
        if reference is not None:
            model = model_outline(folder / review['model'])
            overlap = round((model & reference).sum() / (model | reference).sum(), 3)
        results.append((actor['key'], actor['family'], method, overlap, review['sha256']))
    results.sort(key=lambda row: (-1 if row[3] == '' else row[3], row[0]))
    assert len(results) == len({row[0] for row in results}) == (120 if cast else 178)
    filename = 'cast-outline-review.csv' if cast else 'bestiary-outline-review.csv'
    with (work.parent / 'outputs' / filename).open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('actor', 'family', 'reference mask', 'front outline overlap', 'model SHA-256'))
        writer.writerows(results)
    print(len(results), 'entries;', sum(row[3] != '' for row in results), 'measured front outlines')


if __name__ == '__main__':
    main()
