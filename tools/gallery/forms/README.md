# The forms

[Open the live gallery](https://gostrogis.github.io/HOLLOW-MARCH-WEB/models/). The left image opens the illustration. The right opens the orbitable model and its animation timeline beside the painting. Use a catalog key in the query string to share a specific entry, such as [Asta Splice](https://gostrogis.github.io/HOLLOW-MARCH-WEB/models/?entry=register/asta_splice).

## Refresh the web repository

Start at the root of HOLLOW-MARCH with the [gallery dependencies and art](../../../README.md) installed. Use a clean sibling checkout of HOLLOW-MARCH-WEB on main. Update its catalog, thumbnail and view files first when adding new actors. Use Playwright Chromium or set CHROMIUM_PATH to an installed Chromium executable.

```sh
pnpm build:gallery
node tools/gallery/forms/export.mjs
cp -R dist/forms/models/. ../HOLLOW-MARCH-WEB/models/
git -C ../HOLLOW-MARCH-WEB add models/
node tools/gallery/forms/check.mjs ../HOLLOW-MARCH-WEB
git -C ../HOLLOW-MARCH-WEB diff --cached --stat
```

The export takes names, art, roles, pinned models and Yard URLs from the gallery build. It reuses the March roster portraits and original cast paintings. Other illustrations become small WebP files under models/portraits alongside the existing thumbnails and four-view sheets. The check compares staged Git objects against the source artwork and generated files. Publish only the reviewed changes to the web repository. Its homepage, overworld, peoples and fight routes have separate owners.

After Pages succeeds, open a portrait and its model, play an attack and follow the Yard link. Check a mobile viewport as well as desktop.

## Publish a register expansion

For a batch of new register fighters, build and test the source gallery, then run the exporter above. From the source root, stage the batch in a clean, current WEB checkout with the following commands.

```sh
node tools/gallery/forms/stage-roster.mjs ../HOLLOW-MARCH-WEB
git -C ../HOLLOW-MARCH-WEB diff --cached --stat
```

This stages new portraits, thumbnails, view sheets, both catalog copies and the Yard’s opponent, clip and gear records. It preserves the web client’s local imports, navigation and world map. The script rejects replacements and removals so that a change to an existing model gets a separate review. Confirm the source archive pin, check the published site size and test a fight from the new batch before recording the release.
