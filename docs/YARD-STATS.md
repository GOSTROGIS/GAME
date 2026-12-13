# Growth in the Sill Yard

In **Earned** mode, a win starts at 120 marks, or 160 for Vesper Cant. Each tier above the first adds 30 marks. Opponent training pays another two per level above one, and bestiary bosses pay 90 extra. Open **Stats · Growth** between fights to spend marks on the selected fighter. Each rank advances one level. The first costs 100, then each costs five more. The minus button refunds the last rank price regardless of which attribute you reduce. This lets you try different builds against the same opponent.

The practice yard saves the earned total and six allocations separately for each fighter on this browser. The original Bell Warden save is preserved. Choose **Practice** for an independent build with six free sliders. Even trained fighters can range from 10 to 999 in Practice. **Copy earned ranks and skills** resets those sliders to the fighter’s current earned build. Practice gives no marks. Switch back to **Earned** to continue progression.

The player’s beast tier is independent of the opponent’s tier. A player boss begins with its first training preset in Earned mode. A beast’s anatomical modifiers apply in both modes. It validates the saved budget before use and lets you keep training in memory if browser storage is unavailable. Changing gear costs no marks. A loss leaves your marks intact.

## Three combat skills

Every humanoid can reach 999 in melee, ranged and magic. Beast skills follow the anatomy in [disciplines.mjs](../site/fight/disciplines.mjs). A spider can project silk, a bell can lay a resonant seal, and a burrowing mole relies on melee. Skills start at 1. Practice allows a separate build without affecting earned ranks, skill XP or discoveries.

| Action | Key | Cost and timing |
| --- | --- | --- |
| Strike | Space | 20 stamina. Uses the fighter’s own attack and its individual contact frames. |
| Crush | Q | 34 stamina. Heavy melee hit after 0.82 seconds. A counter takes only 0.24 seconds and costs nothing. |
| Dart | E | 16 stamina. Releases a travelling projectile after 0.35 seconds. |
| Sigil | R | 36 focus. Marks the enemy’s location after 0.45 seconds and bursts 0.65 seconds later. Moving out avoids it. |
| Guard | Hold F | Block four fifths of a hit while stamina holds. Guard within 0.2 seconds of impact to negate it and earn 1.3 seconds to counter. |
| Evade | Shift | 25 stamina. Use movement to steer the roll. |

The blue bar holds 100 casting focus. Land melee hits to restore eight, or move or rest to restore five per second. At two thirds health, bosses start marking the ground. Watch for paired flanks, a delayed echo, a circle around the boss or a mark underfoot. At one third, an extra seal cuts off an escape route. The shrinking inner ring counts down to impact.

A win splits a single XP pool by actual damage, excluding overkill. A first kill adds 50% of base XP and discovering a region adds 25%. Training, tier and bosses increase the base. For example, a first win over an untrained tier-one foe in an undiscovered region is worth 175 XP. Each skill multiplies its own damage by 1 + log₁₀(rank) / 6. Earning rank 2 costs 100 XP. The [mastery module](../site/fight/mastery.mjs) stores lifetime XP and can track first clears by dungeon and depth when supplied by a future dungeon. The Yard itself has no dungeon floors.

## Shared attributes

Every humanoid, including saints and the Afterward, uses the same starting budget, gains, prices and ceiling. A fresh build starts at level 1 with each rank at 10. Vesper enters at level 20 with nine ranks each in vigor and strength and one in resolve. Her starting ranks count against the same maximum. Every character can reach level 5,935 with all six attributes at 999.

| Attribute | Gain per rank through 20 |
| --- | --- |
| Vigor | 4 health |
| Endurance | 4 stamina and 2 load capacity |
| Strength | 1 damage and 1 load capacity |
| Dexterity | 0.03 speed and half a damage point |
| Resolve | 1 poise and 2 health |
| Focus | 2 stamina and half a damage point |

Ranks 21–40 pay half and ranks 41–60 pay a quarter. Ranks 61–999 add 15 × ln(1 + (rank − 60) / 60) effective points in total above the old ceiling. Fractions accumulate before rounding the result. A fresh character has 100 health, 100 stamina, 23 damage, 20 poise and 40 load capacity. Pursuit starts at 1.75 units per second. All players start from a movement speed of 3.45 before anatomy, attributes and equipment. Vesper tracks at 1.45 to preserve the original encounter timings. Dexterity adds the same amount to each.

**Gear** offers the original costume and four armour types on humanoid rigs. Armour shares the underlying costume’s skin weights. It can be combined with the existing head, shoulder and wrist pieces. Resistance reduces incoming damage before guard.

| Layer | Physical | Magic | Load | Other effects |
| --- | ---: | ---: | ---: | --- |
| Votive silk | 2% | 23% | 4 | −8 stamina |
| Courser leather | 7% | 6% | 10 | +14 stamina, −3 poise |
| Ferryman’s mail | 14% | 13% | 20 | +4 poise, −0.12 speed |
| Cathedral plate | 23% | 3% | 34 | +12 poise, −0.27 speed, −12 stamina |

Gear bonuses apply after growth. Weight above capacity multiplies speed by capacity divided by weight, down to a minimum of 60% of unloaded speed. This lets a player offset a heavy outfit with endurance or strength. Changing fighter stats leaves the animation and its impact frame intact.

## Beast bodies

[The runtime table](../site/fight/stats.mjs) uses each March and Order beast’s recorded form. Earlier creatures and frontier forms have individual assignments from their field notes. The Orderless Pikeman and the Warm Cairn Ram both appear in the bestiary. Only the ram receives a beast body. The profile uses signed ratings relative to an unarmoured baseline.

| Rating | Effect of one point | Design reason |
| --- | --- | --- |
| Mass | +5 health, +1 poise, −0.10 speed | A charging boar is harder to stop than a kite. |
| Plating | +5 health and +1 poise | A shell protects even a small creature. |
| Agility | +0.10 speed and +3 stamina | Winged and long-legged hunters can keep moving longer. |
| Impact | +1 damage | A ram or golem hits harder in one committed motion. |

In the earlier bestiary, the Moonless Netling’s field note identifies a small amphibian. The Undertow Harpooner belongs to the same family but keeps a humanoid frame. Check the art when the family label obscures anatomy. Draft Taster’s segmented back moves on paired legs, while the Crucible Centurion carries an armoured vessel on four legs. They get different profiles despite sharing the same armoured family tag. Animated buildings, colonies and free-floating spirits also receive body ratings, consistent with March golems and wraiths. The House That Cares has mass +6 and plating +4, but loses speed to carry that weight.

The Armistice Giant’s two envoys share one coat and a spine knotted around a flagpole. Their combined weight gives the paired body +4 mass, +2 plating and +5 impact. Their opposing strides cost one agility. The Razorwing Moth uses the light, agile moth profile. Ash Husk, Marshlight Midwife and Teth Varo each have a single humanoid frame and retain the common growth curve. The Unentered spends each set of ten training ranks on three vigor, two resolve, one endurance and four focus.

Each beast tier above one adds 12% of base health, 8% of base damage and two poise. Bonuses add linearly, so tier four has 36% extra health and 24% extra damage before rounding. Tier leaves speed and attack timing alone. A player who learns a tell in one region can use it in another. For example, Knucklelatch has mass +1, plating +2, agility 0 and impact +1. Its first tier preserves 115 health, 24 damage and 1.65 speed.

Run `node --test tools/gallery/test-yard-stats.mjs` for catalog coverage, equal growth, legacy tuning, ranks, equipment load and beast tiers. Run `node tools/gallery/test-fight.mjs` for the two original encounters.

To verify growth in the browser, point the test at a running gallery preview. It starts with a heavy outfit in a fresh browser context, defeats Knucklelatch through ordinary strike inputs, spends 100 of the 120 earned marks, reloads the saved build and switches the investment from vigor to strength.

```sh
CHROME_PATH=$(command -v chromium) node tools/gallery/check-growth-browser.mjs http://127.0.0.1:4186/GAME/
```
