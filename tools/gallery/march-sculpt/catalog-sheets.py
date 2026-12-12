"""Compare each gallery painting with all four views after pnpm build:gallery."""

import argparse
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument(
    "--blockouts", action="store_true", help="Only unchanged March first studies"
)
args = parser.parse_args()
root = Path(__file__).resolve().parents[3]
gallery = root / "dist/gallery"
page = (gallery / "models/index.html").read_text(encoding="utf8")
art = dict(
    re.findall(
        r'data-key="([^"]+)"[^>]*>\s*<div class="actor-comparison">.*?<img src="/GAME/([^"]+)"',
        page,
    )
)
catalog = json.loads((root / "site/model-catalog/catalog.json").read_bytes())["actors"]
first = json.loads((root / "site/march-roster/first-study-hashes.json").read_bytes())
if art.keys() != catalog.keys():
    raise ValueError("Check the gallery build and card markup")
keys = [
    k for k, m in catalog.items() if not args.blockouts or m["sha256"] == first.get(k)
]
args.output.mkdir(parents=True, exist_ok=True)
try:
    font = ImageFont.truetype("DejaVuSans.ttf", 19)
except OSError:
    font = ImageFont.load_default()
for start in range(0, len(keys), 5):
    rows = keys[start : start + 5]
    sheet = Image.new("RGB", (1320, len(rows) * 300), "#181d21")
    draw = ImageDraw.Draw(sheet)
    for i, key in enumerate(rows):
        top = i * 300
        draw.text((12, top + 4), key, font=font, fill="#dbc9a0")

        def paste(im, column):
            im.thumbnail((260, 260), Image.Resampling.LANCZOS)
            sheet.paste(
                im,
                (
                    column * 264 + (264 - im.width) // 2,
                    top + 33 + (260 - im.height) // 2,
                ),
            )

        with Image.open(gallery / art[key]) as painting:
            paste(painting, 0)
        with Image.open(
            gallery / "models/views" / (key.replace("/", "-") + ".webp")
        ) as views:
            if views.size != (960, 1048):
                raise ValueError(key)
            for j, (x, y) in enumerate([(0, 0), (480, 0), (0, 524), (480, 524)]):
                paste(views.crop((x, y, x + 480, y + 480)), j + 1)
    sheet.save(args.output / f"sheet-{start//5+1:03}.jpg", quality=93)
print(f"Wrote {len(keys)} comparisons to {args.output}")
