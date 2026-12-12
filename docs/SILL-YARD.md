# The Sill Yard

[Enter the yard](https://gostrogis.github.io/GAME/fight/) with the Bell Warden. Choose an opponent before the bout. Changing opponents resets the fight. March fighters stream individually from the same production revision as their gallery models. The two original fights are bundled with the page and remain available if a March download fails.

A gold lane fixes its direction as soon as it appears. Move across it or evade at impact. Amber arcs show a sweep. A full circle warns that wax or sparks will spread in all directions. The Warden spends 20 stamina to strike and 25 to evade. The gold bar recovers while resting or moving. A heavy hit can interrupt a fighter whose poise is too low. Vesper finishes her wing warning unless defeated.

Win to earn marks. Open Growth between fights to compare both fighters, invest marks or refund ranks. Gear affects the Warden’s stats in the next bout. Choose a region to change a beast’s coat and a tier to change its markings and strength. For example, [fight a silver Cinder Snout from Cinderward](https://gostrogis.github.io/GAME/fight/?opponent=cinder_snout&region=Cinderward&tier=3).

## Bring a reviewed fighter into the yard

1. Promote the studio model and verify its four views and runtime pose in the gallery. Use the same production checkout for the next step.
2. Run `node tools/gallery/index-yard.mjs ../GAME-production/actor-production` from GAME. The index records clip lengths from each reviewed model at 24 fps. A missing action excludes that fighter. A different model hash invalidates its previous record.
3. Compare the attack render with `site/fight/march-opponents.mjs`. Enter the contact frame, reach, facing, height, warning and optional lane half-width. Blender forward is negative Y. Positive yaw turns toward positive X. A model without an authored move gets a short forward sweep at 55% of its attack duration.
4. Commit the updated `site/fight/march-clips.json` with the matching review and catalog changes. Verify the profile challenge link, the animation against its warning, and both outcomes.

```sh
pnpm build:gallery
pnpm test:gallery
pnpm preview:gallery
# In a second terminal, with Playwright Chromium installed
node tools/gallery/check-fight-browser.mjs http://127.0.0.1:4174/GAME/
node tools/gallery/check-march-fights.mjs http://127.0.0.1:4174/GAME/ --all
```

Set `CHROME_PATH` to use a system browser. On software renderers, `YARD_TEST_SCALE=0.5` lowers only the test browser’s pixel density. To test before deployment, set `ACTOR_PRODUCTION` to the local production checkout’s actor-production directory. Leave it unset to verify downloads from GitHub. The same SHA-256 and clip checks run in both cases.
