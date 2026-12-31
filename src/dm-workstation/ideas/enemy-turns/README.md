# Enemy turns: proof of concept (29 Dec 2026), not in any build
Combat is narrative. There is no battle map (the user dropped it on 27 Dec): the map is for travel, and gives the distance.
- `scene.js`: rolls what a fight has to work with, from the soundboard's Location preset and the distance. Named positions with a material, room for so many people, a side (left, middle, right) and a way forward that is open or covered. Presets have a longest distance (a kitchen is never 60 m).
- `brain.js`: what each enemy does. Uses the scene plus stance, exposure and cover. `DOC` = fighting styles, `BY` / `GRP` = which faction uses which. Rank (`skill`) sets judgment, teamwork and nerve.
- `sim.js`: test table with handbook rolls and simplified wounds. In the Dashboard use the real functions: `solFire`, `dmApply`, `aidAuto`, `reload`, `solStatus`, and set `stance`, `expo`, `cover` on the soldier.
- `stats.js`: measures behavior and checks that no position is over-full (`export.py` makes the `data.json` it needs). `build.py` makes the preview page.
- Rule from the user: enemies never use grenades, launchers or rockets on their own unless he allows it. The brain marks those `ask: true`.
- Proposed, not in the handbook: somebody on your left or right, level with you or one stretch away, makes your cover count one step less (full to partial, partial to none).

## Missing in the apps today
- `cbBody` (Dashboard) sends players only range, base Evasion and health of an enemy. His stance, exposure and cover are not sent, so players' attacks ignore them unless the player sets them by hand in the fire window. The sheet's `cbsync` handler has to fill `expo` and `cover` of the target.
- A player's own `posture`, `expo` and `cover` are never sent to the Dashboard.
