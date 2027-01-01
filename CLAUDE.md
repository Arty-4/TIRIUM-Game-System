# TIRIUM: notes for Claude

Read this before changing anything. The user is the GM and designer; these are his tools for running sessions.

## The DM Dashboard changed in 2.0.0 (28 Dec 2026)
It is now a desktop of apps in windows, with a live trader editor. The old look is gone, but **every old screen still runs its original code** inside those windows.

The page is built from two sources:
1. `src/dm/` : the **base page** (the 1.38.36 Dashboard, split into parts). All game logic, screens, hub messages, soundboard and trader page live here.
2. `src/dm-workstation/` : the **shell** laid over it: windows, desktop, styles, Combat Control, live trader editor. See its README.

**Never ship the base page by itself.** If you have a copy of the Dashboard html from before 2.0.0, or take `dm.html` out of an old build, publishing it would undo the whole redesign. Never patch an already built page either.

### Change and release the DM Dashboard
1. Edit `src/dm` (join the parts, edit, split again at 20 MB) or `src/dm-workstation`.
2. `python3 tools/build_dm.py /tmp/rel` builds the page, the Windows exe and the Mac zip. If it stops with "hook changed", the base code that the shell attaches to was edited: update that line in `src/dm-workstation/patch.py`.
3. `src/dm-workstation/tests/run.sh /tmp/rel/page` runs the tests. `upgrade.py` proves saved data survives. `tests/upgrade_release.py` does the same from the version that is published now; run it before every release.
4. `python3 tools/pack.py /tmp/rel --dm-version X --dm-log "..." --mac-dm-version X --mac-dm-log "..."`, then commit and push `dist/`, `manifest.json`, `changelog.json` and the source. Launchers offer the update at once, so push only when the user says so.

### Legacy and updated in one page
The built page holds both: legacy is the base page exactly as it is, updated is the desktop (`src/dm-workstation/dual.py` explains how). `localStorage` key `tirium_dm_ui` decides at load. So **a change in `src/dm` shows up in both**, and a change in `src/dm-workstation` only in the updated one. Test both: `tests/legacy_switch.py`.
Never use `confirm()`, `alert()` or `prompt()`: the Mac app has no such boxes and `confirm()` always answers no. Ask in the page (`sure()` in `src/board/dash.js`).
Never call `location.reload()` in the Dashboard: the Mac app puts back the data it read at start-up on every page load. Use `__keepReload()`, which carries the current data across.

### The Character Sheet style (released with 2.3.0)
Style `sheet` in Settings, in the sheet's seven colors. `src/dm-workstation/ws/make_sheet_style.py` writes `theme-sheet*.css` and `style-sheet.css`: edit that file, not the CSS. Pointers are drawn in `shell.js` (`pointers()`) and follow the color. Test: `tests/sheet_style.py`.  Do not put attributes on `<html>` that the click handler also looks for (`data-tone` did that once and every click repainted the windows).

### Change and release the Character Sheet
Edit `src/sheet` (up to date since Halvorsen Logistics was added), then `python3 tools/build_sheet.py /tmp/rel [launcher-ui version]`. Read that file's notes first: the page holds bytes that are not valid UTF-8, and the handbook lives in three places.

### Adding a faction
It goes in all of these: the sheet's `DEF_UNITS`, `DEF_REL` and `DEF_VIS`; the Dashboard's squad factions (`F.push`) and `window.__ORGS`; `FACS` in **both** copies of the trader page (base64 `UI_B64` in the sheet and in the Dashboard); and the handbooks. A new default trader goes in `D.traders`, and its scene in `LAYSETS`, in the Dashboard's trader page only: players receive both when they visit.

Trader option `cam: false` turns off the camera lines over a scene (missing means on). The desktop's own "Screen lines" effect must stay behind windows, or the trader preview stops matching what players see.

A trader can also have no faction: leave `facId` empty and give it its own `fac` label and `accent` color (Boris does this).

### Traders reached online (Boris)
`remote: 1` on a trader: no map position, players open him from an app on phones, tablets and computers (`appsAdd`, `openRemote` in the sheet's `TRD`), and an EMP cuts the connection. A scene can carry an avatar (`scene.av`: picture, box, layer); the entrances and exits are the `TX` transitions in the trader page. Extra line groups: intro, arrive, deliver, drop, idle, cut.
Orders are never handed over on the spot. Delivery becomes an InterShip parcel in `state.gifts`. A dead drop is the same parcel with `dd` (place, hint). The player's sheet picks the spot (`ddFind`: quiet places from OpenStreetMap, 120 m to 1.2 km away, not near police, schools or busy roads, never twice in one place; without map data, a random spot on dry land). It can be collected within 75 m. The Dashboard shows them on its maps (`TRDM.T.drops`), and moves go back with the message `trdrop`.

### Kits are single things
`lootUnits` in the sheet turns trader, parcel, gift and loot menu entries into items: the quantity is how many, and kits (`kitFull`) always arrive full. `soloItem` keeps kits, bottles and repair items from stacking: use it wherever two supplies with the same name could be added together. Test: `tests/kits_full.py`.

### Traders that buy loot
A tab of type `buyback` (settings in `tab.buy`: percent per group, loyalty bonus, condition, carried only or storage too, currency). The sheet builds the list of what a player can sell (`sellRefs` in `TRD`), and takes the items out (`sellTake`, all or nothing); the trader page only prices it. New prices come from `window.__basePrices` in the sheet, a copy of the Dashboard's `CATALOG`: when `CATALOG` changes, copy it over again. Anything not on the list falls back to a guess by type.

When a default trader changes, saved campaigns keep their own copy: add a one-time step in `ensureDefaults()` like `up22`, and only touch what he has not edited.

### Do not break
- `ensureDefaults()` compares ids: default traders are t1 to t9. Never reuse or renumber them.
- Open Harbour keeps the internal ids `undertow` and `pu_undertow`, and the light sheet style keeps the id `rhodes`. Players must never see "Rhodes Island".
- Saved data: page address (Mac port 47312, Windows temp file `tirium_dm_dashboard.html`), exe name, `localStorage` key `tirium_dm_v1` and the IndexedDB names. Changing any of them makes his campaign look empty. An earlier update wiped his trader setup.
- Hub port 47300 and the message formats: player sheets depend on them.
- `ensureDefaults()` restores the default traders on load.

## The Combat Board (released with Dashboard 2.3.0 and sheet 1.43.0)
Source in `src/dm-workstation/ideas/combat-board` (read its README), glue in `src/board`, put into both pages by `tools/board.py`. HTML and CSS changes go into `index.src.html`. The board runs in a sealed frame: no storage of its own, only messages. Never write a literal closing script tag in `src/board/*.js`.
Background sounds: after changing an `amb_*.js` file run `tools/shrink_amb.py`; only the small copies in `amb/` go into the apps. `combat_ambience.py` proves they play. The Dashboard's board always uses the Dashboard's own color (`look2` in `src/board/dash.js`), never an operator's.
The GP-34 fires `VOG-25` rounds, every other 40mm launcher `40x46mm`.
**The Windows apps run their start-up scripts in every page AND every frame inside it**, so anything added with `w.Init` must begin with `if(window.top!==window)return`. Without it the board got a second title bar and its bottom was cut off. Browser tests do not show this; `combat_tab.py` adds the title bar the way the app does.
Burst fire: `parseMaxRoF` gives 9 for `Burst (3)` (three bursts) in the sheet, the Dashboard and the board's `engine.js`. On the board use `brst`, `splitN` and `shotAt` (`sfx.js`, `fight.js`), so a burst is never cut in half.
Fire at an area (`AREA`, `areaFire` in `fight.js`, preview `areaPrev` in `view.js`) is Watch's picking mode with `S.zoning='fire'`. `boss.js` wraps `volley`, `spray` and others: pass new parameters through there too.
Throws by players start at the hand (`handAt` in `fx.js`): up to 2 SP beside them when there is no way from the body, so round door frames and corners. Ask `canThrow`, not `open`, for a player's grenade. Enemies and launchers do not get it. Test: `combat_throw.py`.
A hit only ever reaches one body part, and only the head or chest kills: more damage alone never makes anything deadlier. So exploding grenades (frag, concussion, anti-tank, 40mm) hit many parts at once, each for the damage rolled (`partsHit`, `fragments` in `fx.js`): 1d6+1 within 1 SP, 1d4 in the full radius, 1d4-1 farther out at half damage. Armor protects what it covers. Fire, gas, rubber balls and rockets hit one part. Protection (`GUARD.rule`, `maimed`, `spare`) covers every blast that would drop a player or, with grace, take more than one part of the body, also from their own side: only a few pieces get through. Test: `combat_blast.py`.
Treating, waking and grabbing somebody asks `HANDS` (`ui.js`): right next to them, with no wall, door or pane between. This goes for the AI and the players.
Somebody steps into the open, or into a watched line (`decide` in `react.js`): first the question, and yes opens the full fire control, on the player's screen (`PL.react`) and on the DM's when he fires for them or nobody plays the character (`PL.duel`). Test: `combat_react.py`.
Drywall (`LINK.DRY`, by the word in `stuff`) never stops a shotgun, also two walls in a row, only the force is halved. `look()` says `dry` when nothing but drywall is in the way. Test: `combat_drywall.py`.
A player's Move comes from the sheet (`mvb`: base, attributes, load, clothes), never from a fixed 6. Wounds and skills are added on the board.
Free attacks (`u.fa`, `FREE` in `fight.js`) are kept apart from the actions and last until the end of that player's turn: `any`, and `on` for one enemy only. Breach & Clear Reflex gives them (`SA.reflex('flash', blinded)` and `SA.reflex('charge')`). Whatever costs an action to attack asks `FREE.go` and `FREE.spend`.
Well Oiled Machine: 3 rounds from bolt and pump guns (`OIL` in `fight.js`, `parseMaxRoF` in the sheet). `CYC` in `sfx.js` holds the whole cycle, and the next shot waits for its end, same times as on the sheet. Test for both: `combat_freeattack.py`.
Voices (`snd.js`): `hit` and the like are for enemies still up. Whoever goes down or lies there uses the role `downed` (`downLine`), which takes turns between death, pain and dying, and goes quiet after `DM.quiet` rounds. Test: `combat_voices.py`.
Movement is always shown as if standing (`getsUp`, `standUp`, `moveKind` in `state.js`): a move the current stance cannot make without a dash makes the character stand up, a shorter one keeps the stance.
Special actions must never only repeat a rule everybody has. When one gets a new text, add the old text to `SA_OLD` in the sheet so characters who own it get the new one; when one gets a new name, add it to `SA_REN` in the sheet and `SANAME` in `salib.js`.
The special action library is in two places that must match: `SA_LIB` in the sheet and `SALIB` in the board's `salib.js`. What each does on the board is in `sax.js` (pressed) and `sa.js` (always on, reactions).
One item treats one injury completely (action `treat`, in the sheet's `getProceduresForInjury` and the board's `aidPick`); health comes back with the HP of healing kits. Medical special actions are used inside the vitals menu only (`skills`, `may`, `drill` in `kit.js`), never by clicking somebody on the board.
Medical items: kits and surgical kits are in `kit.js` (`POOL`), bandages and the like in `MEDOF` (`player.js`), pills and injectors in `DRUG` (`kit.js`). A limb at 0 HP is "Destroyed" and nothing else (`Disabled` and `Limb Destroyed` are old words, `limbWords` in the sheet converts them). Surgery always comes first: a Surv12 (10 uses) brings it back at 10%, any other surgical kit (CMS, 4 uses) at 1 HP. Its wounds stay, then kits treat them and the HP. Single items (tourniquet, gauze) may stop a bleed before surgery. Everything on one limb costs one action, surgery its own (`paid`, `limbP`). When a kit's number of uses changes, give owned kits the difference once, like `surgRepair`.
Windows: anybody can go through intact glass and breaks it (`glass` in `reach`, `glassOn`, `GLASS.smash`); a clearly shorter way round is preferred, and the move preview says so.
Pages stay silent until somebody clicks in them: `PSND` in `net.js` wakes the players' sound and gives them their own button and slider. Test: `combat_sound.py`.
Tests: `combat_board.py`, `combat_ambience.py`, `combat_tab.py`, `combat_care.py`, `combat_look.py`, `combat_loot.py`, `combat_items.py`, `combat_fire.py`, `combat_ask.py`, `combat_control.py`, `combat_nvg.py`, `combat_keys.py`, `combat_surgery.py`, `combat_actions.py`, `combat_rework.py` (every special action with a new effect), `combat_live_sheet.py` (sheet changes during a fight), `combat_vitals_skills.py` (skills in the vitals menu, folding bar), `combat_zoom.py`, `combat_facing.py` (the aim arrow on tokens), `combat_reset.py` (healing on the sheet between fights), `combat_area.py` (fire at an area), `combat_burst_posture.py` (burst fire, and posture on the sheet and the board), `loot_players.py` (who the loot goes to), `combat_aim.py` (grenades land where the mouse is), `combat_limbs.py` (destroyed limbs, vitals in the wheel, windows), `combat_voices.py`, `combat_speed.py` (how fast the enemies play on a slow computer), one at a time. They use `Roster test operators.json`, which is not in the repo (it is public): ask him for it, or use Blackfox.

## Going back
Dashboard 2.3.23 with sheet 1.43.23 is commit `3417d80`.
Dashboard 2.3.22 with sheet 1.43.22 is commit `2e8722a`.
Dashboard 2.3.21 with sheet 1.43.21 is commit `906f009`.
Dashboard 2.3.20 with sheet 1.43.20 is commit `6898ce6`.
Dashboard 2.3.19 with sheet 1.43.19 is commit `a13cccf`.
Dashboard 2.3.18 with sheet 1.43.18 is commit `78598b7`.
Dashboard 2.3.17 with sheet 1.43.17 is commit `cac1766`.
Dashboard 2.3.16 with sheet 1.43.16 is commit `9dc4a13`.
Dashboard 2.3.15 with sheet 1.43.15 is commit `6f1d288`.
Dashboard 2.3.14 with sheet 1.43.14 is commit `3a44252`.
Dashboard 2.3.13 with sheet 1.43.13 is commit `2184922`.
Dashboard 2.3.12 with sheet 1.43.12 is commit `8317098`.
Dashboard 2.3.11 with sheet 1.43.11 is commit `c9b3d5e`.
Dashboard 2.3.10 with sheet 1.43.10 is commit `307b11e`.
Dashboard 2.3.9 with sheet 1.43.9 is commit `af3dcce`.
Dashboard 2.3.8 with sheet 1.43.8 is commit `d19acbc`.
Dashboard 2.3.7 with sheet 1.43.7 is commit `680b183`.
Dashboard 2.3.6 with sheet 1.43.6 is commit `6fa837c`.
Dashboard 2.3.5 with sheet 1.43.5 is commit `0d1b2cf`.
Dashboard 2.3.4 with sheet 1.43.4 is commit `82757dd`.
Dashboard 2.3.0 with sheet 1.43.0 is commit `116d146`; it opens data saved by 2.3.3 (tested).
Dashboard 2.2.0 with sheet 1.42.0 is commit `07a0b5e`; it opens data saved by 2.3.0 (tested).
Dashboard 2.1.0 with sheet 1.41.0 is commit `5e1fd9f`; it opens data saved by 2.2.0 (tested).
Dashboard 2.0.0 with sheet 1.40.28 is commit `02bb236`; it opens data saved by 2.1.0 (tested). Dashboard 1.38.36 is commit `3929e33`. It opens data saved by 2.0.0 (tested).

## How he likes to work
- New visual features: show a proof of concept first and build after he approves.
- Do not draw logos for his factions; ask for his images. (He asked for the 2.0 desktop app icons himself.)
- Texts players see: never he, she, his or her for a character. "You" for their own, "they" for others.
- Changelog lines: brief and general, written as if he wrote them.
- Anything exported must ask where to save.
- Check that a change leaves nothing old behind in other menus or item types.
- He tests on a Windows desktop and runs sessions on a MacBook.

More background is in the claude.ai project "TIRIUM GAME SYSTEM": `dm-dashboard-beta-notes.md`, `locations-ideas.md`.
