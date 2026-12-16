# Characters and Saves Design

Settled with Gabriel on 16 December 2026.

## What the game is

Hollow March is not a roguelike or a roguelite. The player builds a character and develops it over a long time, and everything it earns carries over: growth, gear, stash, tool belt, map progress and the companions it has recruited. The game grows through title updates that add easy achievements and new characters.

## The named characters

Nothing in the roster is generic. Every named character (the Bell Warden, the Oathless Scion and every character Codex adds) is all of these at once, in the way a fighting-game roster works:

- **A body to build from.** The character builder starts from a roster body.
- **Playable.** The player can pick a named character and play it.
- **Recruitable.** A character met in the March can be recruited, and then joins the party in the courtyard and on runs.
- **A hostile.** The same characters are met as enemies in the dungeons.
- **A duel opponent.** They stay available in the duel ring.

The roster is never hand-kept. It is read from `fighters` in `site/fight/encounter.mjs` and the fittings in `site/fight/gear.mjs`, so a character Codex adds appears in every one of these roles without edits.

## Building a character

The player picks a roster body, names the character, and shapes it from then on through gear, growth and play. A full creator with modular faces, hair and colours is not part of this. It would need new modular rigs.

## Saves

- **One character per save.** A save slot holds one built character and everything that belongs to it: its stash and tool belt, the stashes and belts of the companions it recruited, its pack and key slot, the gear it owns, its growth, its map progress and its starting kits.
- **As many saves as the player wants**, up to what the platform can hold safely. Each platform's limit is worked out from the largest possible save, the same way `saveBudget` is checked in `tools/gallery/test-save.mjs`:
  - Web: saves move from localStorage (5 MiB per origin, shared by every page on gostrogis.github.io) to IndexedDB, which Chromium lets an origin fill up to 60% of the disk. localStorage keeps only small settings.
  - Xbox: 256 MB per user per title (XGameSaveFiles), with each file at most 64 MB. The slot cap is that quota divided by the largest possible save, rounded down, with headroom kept for settings.
  - Steam: one file per slot under Steam Auto-Cloud. The cloud quota is set in the Steamworks app settings, sized to the same sum.
- When the player reaches a platform's cap, the game says so in plain words on the new-save screen instead of failing a write.

## Title screen

The game opens on a title screen. Starting play loads the courtyard.

- **Continue:** the last save played.
- **New character:** the builder, which makes a new save slot.
- **Load:** every save slot, with its character's name, body, playtime and last location.
- **Settings:** text size and the other screen settings in `site/fight/platform/shell.mjs`.
- **Quit:** desktop builds only.

## Title updates and achievements

Achievements go through `shell.achievement(id)` in `site/fight/platform/shell.mjs`, which reaches Steam achievements on the desktop build and Xbox achievements on the console. Achievements are easy and reached through normal play. A title update can add achievements and characters without changing the save format, and a save never loses progress when the game updates.
