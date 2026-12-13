"""Publish a reviewed action set for an older catalog actor without a March studio.

Run stage, commit and push actor-production, then run integrate with the same
submission folder. Preserve the original, editable static study beside the
animated file. Run index-yard.mjs after integrating the full release.
"""

from io import BytesIO
from pathlib import Path
import hashlib, json, argparse, subprocess
from PIL import Image, ImageFont, ImageDraw

game = Path(__file__).resolve().parents[3]
catalog_dir = game / "site/model-catalog"


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def read(file):
    return json.loads(file.read_text())


def encode(doc):
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode()


def publish(mode, prod, folder):
    root = prod / "actor-production"
    notes = read(folder / "review.json")
    key = notes["key"]
    cat = read(catalog_dir / "catalog.json")
    register = key.startswith("register/")
    # Ward portraits predate the model catalog. Only canonical ward members
    # can enter directly with their first animated study.
    actor = key.removeprefix("cast/")
    ward = False
    if key.startswith("cast/") and actor.isidentifier():
        portrait_path = f"site/infirmary/{actor}.webp"
        if notes["portrait"] == portrait_path:
            members = json.loads(subprocess.check_output([
                "node", "--input-type=module", "-e",
                "import {INFIRMARY_CAST} from './packages/content/src/last-infirmary.data.js';"
                "console.log(JSON.stringify(INFIRMARY_CAST.map(x=>x.id)));",
            ], cwd=game))
            if actor not in members:
                raise ValueError(key)
            ward = True
    if register:
        actor = key.removeprefix("register/")
        houses = read(game / "packages/content/src/faction-registers.json")
        (house,) = (
            h["id"]
            for h in houses
            for member in h["members"]
            if actor in (member["id"], member.get("beast", {}).get("id"))
        )
        if not actor.isidentifier() or not house.isidentifier():
            raise ValueError(key)
    if register or ward:
        # First publication has no static study in the old model archive.
        row = cat["actors"].setdefault(
            key, {"model": f"work/actor-drafts/{key}/courtyard/model.glb"}
        )
    else:
        row = cat["actors"][key]
    if key in read(game / "site/march-roster/first-study-hashes.json") or key in read(
        game / "site/march-roster/model-reviews.json"
    ):
        raise ValueError("Use the actor's March studio for " + key)
    if not notes["silhouette"].strip() or not notes["rear"].strip():
        raise ValueError("Review all four angles")
    portrait = notes["portrait"]
    source = (game / portrait).resolve()
    # Some saint and bestiary studies first appeared in the Infirmary procession.
    procession = game / "site/infirmary/procession" / (key.split("/")[-1] + ".webp")
    # Some of the late cast only have a catalog portrait, keyed by actor.
    catalog_portrait = catalog_dir / "portraits" / (key.replace("/", "-") + ".webp")
    if register:
        if source != game / f"site/factions/{house}/{actor}.png":
            raise ValueError(portrait)
    elif not source.is_relative_to(game / "assets") and not (
        (key.startswith(("bestiary/", "cast/")) and source == procession)
        or (key.startswith("cast/") and source == catalog_portrait)
        or (ward and source == game / portrait_path)
    ):
        raise ValueError(portrait)
    raw = (folder / "model.glb").read_bytes()
    sha = digest(raw)
    pose, clips = [read(folder / (name + ".json")) for name in ("webgl", "clips")]
    for receipt in (pose, clips):
        if (
            receipt["sha256"] != sha
            or not (0 < receipt["movedVertices"] < receipt["sampledVertices"])
            or receipt["changedPixels"] <= 0
        ):
            raise ValueError("Missing matching game loader receipt")
    required = {
        "Idle",
        "Move",
        "Attack",
        "Hit",
        "Victory",
        "Yield",
    }
    if key == "origins/bell_warden":
        required.add("Dodge")
    if pose["joint"] == clips["joint"] or set(clips["stats"]) != required:
        raise ValueError("Check two distinct joints and all clips")
    base = Path(row["model"]).parent
    if base.name == "courtyard":
        base = base.parent
    target = base / "courtyard"
    model = target / "model.glb"
    files = {model: raw}
    for name in ("review.json", "webgl.json", "clips.json"):
        files[target / name] = encode(read(folder / name))
    angles = ("front", "side", "rear", "combat")
    views = {}
    for angle in angles:
        path = target / (angle + ".webp")
        files[path] = (folder / path.name).read_bytes()
        # Check the exact bytes being archived, including during stage.
        with Image.open(BytesIO(files[path])) as image:
            if image.width != image.height or image.width < 480:
                raise ValueError(
                    f"{key}/{path.name}: expected a square render at least 480 px, "
                    f"got {image.width}×{image.height}"
                )
            image.load()
        views["study" if angle == "front" else angle] = digest(files[path])
    if len(set(views.values())) != 4:
        raise ValueError("Duplicate render")
    review = dict(
        sha256=sha,
        portrait=portrait,
        portraitSha256=digest((game / portrait).read_bytes()),
        silhouette=notes["silhouette"],
        rear=notes["rear"],
        views=views,
    )
    files[target / "submission.json"] = encode(review)
    manifest = read(root / "manifest.json")
    if mode == "stage":
        for path, data in files.items():
            dest = root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            manifest["files"][path.as_posix()] = {
                "bytes": len(data),
                "sha256": digest(data),
            }
        (root / "manifest.json").write_bytes(encode(manifest))
        return

    def git(*args):
        return subprocess.check_output(["git", "-C", str(prod), *args])

    rev = git("rev-parse", "HEAD").decode().strip()
    if (
        git("ls-remote", "origin", "refs/heads/actor-production").decode().split()[0]
        != rev
    ):
        raise ValueError("Push the production archive before integrating")
    pinned = json.loads(git("show", rev + ":actor-production/manifest.json"))
    for path, data in files.items():
        stored = git("show", rev + ":actor-production/" + path.as_posix())
        if pinned["files"][path.as_posix()] != {
            "bytes": len(data),
            "sha256": digest(data),
        }:
            raise ValueError(path)
        if stored != data and not (
            stored.startswith(b"version https://git-lfs.github.com/spec/v1")
            and ("oid sha256:" + digest(data)).encode() in stored.splitlines()
        ):
            raise ValueError(path)
    sheet = Image.new("RGB", (960, 1048), "#202427")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("DejaVuSerif.ttf", 19)
    filename = key.replace("/", "-") + ".webp"
    for i, angle in enumerate(angles):
        image = Image.open(BytesIO(files[target / (angle + ".webp")])).convert("RGB")
        tile = image.resize((480, 480), Image.Resampling.LANCZOS)
        x, y = i % 2 * 480, i // 2 * 524
        sheet.paste(tile, (x, y))
        draw.text(
            (x + 12, y + 488),
            ("Front study", "Profile", "Rear", "Arena angle")[i],
            font=font,
            fill="#ece6d8",
        )
        if not i:
            tile.resize((360, 360), Image.Resampling.LANCZOS).save(
                catalog_dir / "thumbs" / filename, quality=88
            )
    path = catalog_dir / "views" / filename
    sheet.save(path, quality=90)
    review["sheetSha256"] = digest(path.read_bytes())
    ledger = catalog_dir / "action-reviews.json"
    reviews = read(ledger) if ledger.exists() else {}
    reviews[key] = review
    ledger.write_bytes(encode(reviews))
    row.update(
        model=model.as_posix(),
        sha256=sha,
        bytes=len(raw),
        webgl=True,
        view="render",
        studio=dict(commit=rev, timestamp=int(git("show", "-s", "--format=%ct", rev))),
    )
    cat["revision"] = rev
    (catalog_dir / "catalog.json").write_bytes(encode(cat))
    local = {
        "origins/bell_warden": "bell-warden",
        "cast/vesper_cant": "vesper-cant",
        "bestiary/knucklelatch": "knucklelatch",
    }.get(key)
    if local:
        (game / "site/fight/assets" / f"{local}.glb").write_bytes(raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["stage", "integrate"])
    parser.add_argument("production", type=Path)
    parser.add_argument("submission", type=Path)
    args = parser.parse_args()
    publish(args.mode, args.production.resolve(), args.submission.resolve())
