# Actor production checkpoint

This branch stores local production snapshots for The Hollow March. The current playable game and Pages deployment use main. Drafts are organized under `work/actor-drafts/<group>/<canonical-id>/`. The roster and the production sequence, including the subsequent expansion to 50 families, are under `assets/3d/actors/`.

The files named `mesh.glb` are initial reconstructions. Textured, articulated and posed-review variants represent separate iterations. `outputs/` contains the selected review exports and reports. The Gloamfarer sleeve-separation experiment exposed gaps and has not replaced the selected rig. The Hush Monk's automatic solid-torso reconstruction was superseded by the open, authored design. No actor has passed full visual and combat acceptance.

## Resume from a checkpoint

Check out the actor-production branch and hydrate `actor-production/**` using Git LFS. The manifest records SHA-256 and size for each captured artifact. To recover the original folder layout, place the snapshot's work and outputs folders under a common parent and put the game checkout at work/GAME. Portable Blender, the Python environments and downloadable inference weights live outside version control. The PC retains those tools in its existing work folder.

Check live worker processes before restarting reconstruction or rendering. The reconstruction script skips finished mesh files. The render worker stores its selected source filename and timestamp with each set of views. Use the mobility JSON and side-by-side renders to decide whether a draft needs repair. File counts indicate production coverage, not acceptance.
