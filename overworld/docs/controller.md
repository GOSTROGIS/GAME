# Controller-first input — queued after consolidation

Gabriel, 2026-12-14: Claude and Codex can easily add console controller
integration. Implement full controller-first support for the Sill Yard and
the shared input layer / overworld where the same code path applies,
immediately after consolidation/path/stability work.

- Xbox and PlayStation detection, correct glyphs/prompts
- Left stick move, right stick camera, triggers/bumpers, D-pad + stick
  menu navigation, confirm/back, pause
- Character/roster/gear/expedition menus fully usable with no mouse/keyboard
- Deadzones/sensitivity, remapping, rumble where supported
- Disconnect handling/pause, dynamic prompt switching on device change
- No regression to keyboard/mouse/touch
- Portable input abstraction for Steam/Xbox/PlayStation native builds,
  no browser-only assumptions baked in
- Verify in the live build; report tested vs needs-physical-controller
