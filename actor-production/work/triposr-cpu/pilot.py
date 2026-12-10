from pathlib import Path
import sys

import numpy as np
import torch
from PIL import Image
from tsr.system import TSR
from tsr.utils import resize_foreground
from tsr.models.tokenizers import image as tokenizer

here = Path(__file__).resolve().parent
tokenizer.hf_hub_download = lambda **kwargs: str(here / "dino.json")
torch.set_num_threads(int(sys.argv[4]) if len(sys.argv)>4 else 4)
model = TSR.from_pretrained(str(here.parent), "triposr-config.yaml", "triposr.ckpt").eval()
model.renderer.set_chunk_size(32768)
with Image.open(sys.argv[1]) as source:
    foreground = np.asarray(resize_foreground(source.convert("RGBA"), 0.88)) / 255
alpha = foreground[:, :, 3:]
composite = Image.fromarray(np.uint8(255 * (foreground[:, :, :3] * alpha + 0.5 * (1 - alpha))))
with torch.inference_mode():
    codes = model([composite], "cpu")
    mesh = model.extract_mesh(codes, True, resolution=int(sys.argv[3]) if len(sys.argv)>3 else 160)[0]
mesh.fix_normals()
mesh.apply_transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]])
mesh.export(sys.argv[2])
print(len(mesh.vertices), "vertices,", len(mesh.faces), "triangles")
