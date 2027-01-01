# Combat board: proof of concept (29 Dec 2026), not in any build
The complete, playable preview is the artifact "Combat board preview" (it also holds `data.js` and `voice/*.js`, about 14 MB, which are left out here: they are copies of the squad generator's factions, the sheet's `NV_MASKS`, four library portraits and the Dashboard's own sound clips). In the real build use the originals.
- `board.js` sight, cover against rounds, grass. `gen.js` 28 kinds of generated places. `state.js` turns a real generated squad (faction, rank, squad type) into tokens. `ai.js` one turn for anybody; rank sets judgment, faction sets behavior (`DOC`). `fight.js` targets, bursts, the DM's roll control, initiative. `fx.js` tracers, grenades, lasers. `nv.js` night vision by device. `snd.js` acoustics from the board, weapon samples, voices. `ui.js` the player's screen and the DM's window. `t2.py` runs whole fights without a screen, `t3.py` plays by hand, `t4.py` checks watching and voices.
## Rules the user gave
- Isometric is the main view. 1 square = 1 SP. Players pick their own squares. Cover counts only if it stops the round. Long distance = many squares.
- Players' tokens show the character's portrait; enemies keep the red markers. (Preview: pictures from the operator library.)
- Grass and tall grass give concealment.
- Night vision follows the equipped device: tube count, green or white phosphor, thermal. Lasers show a beam; IR only through night vision.
- Targets are picked on the board with the sheet's spread fire rules (`spreadCap`): one range band, -1 per extra target, 4 / 3 / 1. A machine gun's cone only picks targets; every round rolls against its own target's Evasion.
- Enemies play by themselves; the DM can privately change rolls so a squad wipe never happens against his will. Enemies never throw grenades unless he allows it (in the preview's watch mode they may).
- Initiative shows whose turn it is and never blocks a player.
- Before the real build: audit EVERY item and EVERY special action (515 in the library).
- **The board never works out an injury.** It sends raw damage, type and AP to whoever owns the person: the player's sheet, or the Dashboard's `dmApply` for enemies. Medical ticks too. Do not write a second copy of the injury code.
- Gunfights follow the Field Handbook (Your Turn, Gunfights, Attacking, Cover & Penetration, Running Combat).
- Weather with skylights that shatter; an Abandoned switch; walls, cover and doors that break; several floors with a railing to shoot over.
## Files added later on 29 Dec
- `link.js` is the only place the board and the sheets touch: `ask` (work it out, do not apply yet, so the DM can change it), `commit`, `tick`, `treat`. In the real build `ask`/`commit` become messages to the sheet (which must answer before it applies) and calls into the Dashboard. `rollRounds` in `fight.js` stands in for the sheet's Fire window and `solFire`.
- `engine.js` is NOT kept here: `make_engine.py` copies it untouched out of the Dashboard's source (join `src/dm` to `/tmp/dm.html` first). It exists for the preview only and must not reach a build.
- `wx.js` weather and skylights. `wreck.js` holes, wear, breached walls, doors, charges. `floors.js` stacked floors: floor n starts at row n * (height + 2); always use `lv(y)`, `ry(y)`, `BOARD.dist`, never raw y differences between two people. `BOARD.trace` is sight between floors.
- `marks.js` bullet marks per material. `behave.js` the faction row (`DOC`) with the DM's changes on top (`doc()` returns it), orders per enemy, and `HITFX`: pictures for hit, armor and critical. The user supplies the pictures, do not draw any. `dm.js` the DM's panel.
- Tests: `t5` weather and injuries, `t6` breaching, `t7` whole fights on 1 to 3 floors, `t8` floors by hand, `t9` DM panel and marks, `t10` every behavior setting changes something, `grenade.js` how deadly a frag is by the real rules.
## Chosen by Claude, not confirmed
- After each time round a gunfight, the next person outside it gets a normal turn. A gunfight ends when nobody in it can see the other side, or after one round without a shot.
- Everybody ticks when his turn starts (the sheet already does this); people who are down tick once a round.
- The moving die applies in the turn you dash. The dark costs a die without night vision.
- Grass: short hides you prone (+2 Evasion), tall hides you crouched, prone in it you cannot be seen until you fire or somebody is within 6 SP. Thermals see through it.
- Hit points per level of cover (`HP`, `BITE`, `POW` in `wreck.js`), stairs 3 SP, railing light cover, falling glass and weather have no effect on the rules.
- A machine gun cone is blocked while a friend is in it.
## Preview only
- `voiceOf` copies `ffqFac` with a short id list, because the preview does not have each faction's `names`. Use `ffqFac`.
- Rain, thunder and breaking glass are made in code; the soundboard has no samples for them.

## Added 29 Dec 2026 (his decisions)
- `player.js`, `ops.js`: the player's Combat tab. Click an enemy to open fire control, rig bottom left, weapon cards bottom right, stances in a ring. No medical, gear, throw or move buttons: the other tabs keep those jobs. Home and Vitals here are stand-ins. The four operators came out of the real creation wizard.
- `icons.js`: HIS icons, cut out of his pictures and colored when drawn, plus the sheet's injury icons over tokens. No picture for a critical yet: the hit icon, bigger, with the word.
- `blood.js`: blood by injury type and bleeding level. Bruises, breaks and internal bleeding leave none. Dragging leaves smears.
- Players never see health bars, damage numbers on others, or how hurt somebody is. They read the icons and blood, or stand next to a teammate and open his vitals. No place name or sound line for players either: round, weather and time only (exact time with a watch or phone, else the part of the day).
- `initiative.js`: the existing tracker's rules (players d20 + DEX, enemies d20, ties to players, acted first leads). Real build: use the messages inreq, inrl, inst, inend.
- `guard.js`: difficulty (what enemies do with their time, not aim, gear or behavior), Story as an adaptive director, protection against squad wipes, grace that wears off with careless turns.
- `react.js`: one reaction between your own turns. Corner within 8 SP, or somebody coming within 2 SP: a free short burst. Careful movement costs double and peeks first. Enemies plan around it by rank.
- Last seen markers: grey, gone when spotted again or when somebody checks the spot.
- `body.js`: the body drawing from the sheet's Vitals tab. `pointer.js`: pointers of the Character Sheet style.
- Gunfights end at once when a side is out, a side has no loaded gun, or they lose sight of each other; also after 2 times round (setting) or a time round without a shot. Whoever fought has had his turn for the round.
- `gen.js` lays rooms out by rule (`ARR`): shop shelves in rows, desks in a grid, racks in aisles, pews with an aisle. `glass.js`: windows you see and shoot through, that break and can then be climbed through.
- The ring on your own operator: stances, careful, dash, watch, both guns (hover or tap for laser, fire mode, reload) and night vision.
NEXT (he asked): a preview of the real thing, wired to the Dashboard's squad generator and the real character sheet. Push only after he likes it.

## Added 29 Dec 2026, evening (preview only)
- **Radial menu** in the UI's style: stance, weapon (switch, laser, mode, reload), move, NVG. Right click: fire control, watch, move, place a charge, break a door open, detonate, put out a fire.
- **Movement picks itself** (`moveKind` in `state.js`): within Move = normal, blind corner and enough Move = careful (double cost), further = Dash (one quick action, 2x, once a turn), further still = Sprint (4x, whole turn, standing). Colors: blue, green, yellow, orange. **New house rule by the user: the handbook must be changed to match (Dash, Sprint).**
- **Sounds**: bullet cracks at the operator you look through, impacts by material, bolt and pump cycling, 9 buckshot pellets, launchers. Heard from the selected operator.
- **Places** (`gen.js`, `place()`): any number of buildings (0 to 8, 13 kinds, 4 mixes), land around them, 7 kinds of ground, 1 to 3 floors. Buildings are made alone and stamped down. Rooms are furnished by rule (`ARR`), not at random.
- **Floors** (`decks.js`): floors above are solid until you, somebody you can see or a square you can reach is under them. Looking down shows only what he can see. List of floors with everybody on it, tags on tokens.
- **Tactics** (`tact.js`, table `STY` by faction doctrine): casualties, smoke, flash, launchers, flanking, breaching, kicking doors, stacking up, sidearm when dry.
- **Kits** are read from and counted down in the generator's own soldier (`sol.nades`, `sol.sec`, `sol.sling`, `sol.melee`, `sol.meds`). Only addition: breachers from Regular up get a Breaching Charge, which the generator does not hand out today. Add it there in the real build.
- **Friendly squads** (`S.ally`): same generator, side `p`, flag `npc`. `isPl(u)` = a real player. Protection and Story only ever cover players.
- **Lasting effects** (`effects.js`): fire, burning, gas, WP smoke, daze, slow.
- Casualties: incapacitated icon only at the moment it happens, then their own picture greyed out.
- Item pass so far: all 196 generator weapons and launchers, 17 throwables, 11 medical items (`t27.py`). Still to do: every item in the character sheet and the 515 special actions.
- **Route points** (`S.way`): shift+click, or the right click menu on phones. The way runs through them in order. Enemies pick a way around over a point in between when it keeps them out of sight (`TACT.route`).
- **Nobody on the players' side is ever dead** (`ours` in `link.js`): what kills an enemy leaves them in critical condition. Bringing them back is never a roll and needs no medic: items stabilize what is wrong, then he comes back. The sheet's badge said "UNRESPONSIVE / KIA"; changed in `src/sheet`, staged.
- **Story aims launchers** (`near`/`real` in `guard.js`): for real once a fight at most, only when the players are well ahead, never at somebody hurt; and in Story a launcher never puts a player down.
- Sound is heard from where the camera looks (`listener`, `ears` in `snd.js`). `medglass.js`: his glass recordings, and the sheet's own healing sequences with the sheet's own choice of which.
- **What each of them knows** (`mind.js`, his rule): everybody has his own memory (`u.mi`): seen, heard, told or guessed. `aw` 0 suspects nothing, 1 on guard, 2 knows there is a fight. Never use the true position of somebody he has not noticed: ask `MIND.known(u)`, `eyes(u)`, `spots(u,f)`, `recall(u)`.
  - Eyes (`chance`): distance, light, stance, careful or fast, cover, training, and which way he looks (`dir`). One roll per pair and round. A line of sight alone is not enough.
  - Ears (`noise`): shots, steps, doors. Walls swallow it. Only a rough place.
  - Mouths (`tell`): by voice up to 16 SP, by radio for trained forces. The radio message arrives on the other man's turn, and only if the sender is still up.
  - Thinking: line of a friend's fire, direction of rounds coming in, an empty last-seen spot (`moveOn`: the closest hiding place). He can keep that wall or that corner under fire for up to 3 rounds (`blindAt`).
  - Unaware enemies do rounds near their post (`patrol`). Behavior setting `alert`: suspect nothing, on guard, know the players are coming.
  - The DM points at an enemy to see what he believes. Test: `t67.py`. `stuck.py` looks for fights that never end.
  - Measured after this: 63 of 120 Normal fights won by the players (`bal.sh`).
- **Big maps** (`gfx.js`): only what changed is painted; what is off the screen never is. Automatic keeps FULL sharpness (his wish): detail goes first, and only the last step is a little softer while things move. The middle frame of 60 decides, three times in a row. The camera keeps its zoom when everybody still fits. Setting: Graphics. When a picture or font finishes loading call `GFX.redo()`. Tests: `t64.py`, `sharp.py`, `lag.py`, `perf2.py`.
- **Sight memory** (`look` in `board.js`): answers are kept until `B.ver` changes. Anything that changes walls, doors, glass or objects MUST raise `B.ver`. `t68.py` compares it with looking again.
- **Splinters** (`splinters` in `fx.js`, his wish): fragments of every explosive end with the impact sound of what they hit.
- **Night vision for NPCs** (`nvKit` in `state.js`): the generator does not say, so by doctrine and rank (`NVP`), IR lasers by `IRP`. Without it: a die less into the dark, notices people at 12 SP instead of 45 unless they are lit, fire, or use a laser. With night vision but no IR laser: -2, as for players. Behavior setting `nv`. Players with night vision see enemy IR beams, also the part of a beam in their view when the man is not (`beamSeen`). The real generator needs a night vision entry.
- **Shotgun shells** (`SHELL`, `shell`, `far` in `link.js`; numbers are Claude's proposal, waiting for his OK): ideal bands and the distance where it does nothing. Buckshot Contact-Close, 55 m. Flechette Contact-Close, 75 m. Slug Contact-Near, 140 m. Sabot Contact-Near, 200 m. Magnesium Contact, 25 m. 20 gauge x0.85, 23x75 x1.3. The released sheet has Contact - Close for every shell and has to change with it.
- **Deployed by itself** (`brace` in `link.js`, `rest` in `board.js`, his rule): prone, leaning round something, or something low right in front. No recoil; players +1d6 on a single round. In the real build the board sets the sheet's `fireModalState.deployed`, and a bipod's +2 counts then too. Test: `t69.py`.
- Measured after this: Normal by day 28 of 56 won by the players, by night 38 of 56 (they all have night vision).
- **Blind fire** (`spray`, `blindAt` in `fight.js`): a wall blocks sight, so nobody aims through it. Somebody who saw or heard an enemy there this round or last may spray at the spot, if his rounds can get through and none of his own people are behind it. Every round flies on its own and hits whoever is in the way. Players: right click a spot behind a wall.
- **Cover damage** (`chew`, `hitBy` in `wreck.js`): bullets never remove a wall or a pillar. They chew weak spots (`o.wk`, the share of rounds that treat it as light cover), up to a limit per level of cover and size of round (`CAP`). Rockets and charges remove a pillar or wall section; 40 mm and hand grenades only crack masonry; cars and containers lose a level but stay.
- **Echoes** (`room` in `snd.js`): each kind of place is its own chain of effects. When the camera moves, new sounds go to a new room and the old one rings out. Never change the settings of a room that is in use. Do the same in the real build.
- **No words over people.** Only his icons pop up. The rest is in the log.
- **Ammunition**: damage and piercing from the released sheet's own ammo list, per round. Magazines know what is in them; loading another one changes the ammo. No-AP stops at cover. Magnesium burns.
- **Lights** (`light.js`), **special actions** (`sa.js`, 16 from the library for the 4 test characters; level 1 has 1, plus 1 per level spent on it), night vision, weather and range follow the RELEASED sheet's behavior, not the handbook text.
- World colors never follow the terminal color (`EP` in `state.js`).
- Wounded people get out of fire before they treat themselves; nobody throws a grenade that catches his own side (`TACT.hurt`, `ownGoal`).
- **Coming round** (`conDC`, `conRoll`): a real player who is down gets his medical tick and an automatic Constitution roll at the start of his own turn, then the turn is skipped. No popup. DC 8 to 20 from his wounds right now: head and torso count most, arms and legs hardly, blood loss a little. Never for NPCs on either side.
- **Normal is a coin flip** (`readE`, `dynE` in `guard.js`, `evenN` in `state.js`): squad size suggested from rank, doctrine and the players' side, and a director that pushes the side that is ahead. Measured with `bal.sh`: 67 of 140 fights won by the players (after the critical rule). Measure again after any change to weapons, healing or enemy behavior.
- Fire rates: the sheet is right. The Dashboard's `CATALOG` was brought up to it (127 guns), with the sheet's recoil rule (`frRef`). Evasion is 8 + DEX.
- **Going down = the sheet's own two badges** (UNRESPONSIVE, INCAPACITATED), checked against the released sheet with `t51.py`.
- **The character sheet must change in the same release** (his decision): 1. Awake after a Constitution roll: the sheet needs its own "awake, wounds still open" state, or its badge keeps saying unresponsive or incapacitated. It ends when he is hit again. 2. One automatic medical tick at the start of each of his turns in combat, on top of the tick per hit. The tick button stays. Make sure the board and the sheet never both tick for the same turn.
- Night vision: soft picture, little grain, goggles housing at 50% so the board shows through (his wish).
- **Placing people before the fight** (`prep.js`, his wish): on the setup screen, and on the DM's screen until the first turn, anybody can be dragged. Shift+drag moves his whole side. Positions stay when a setting changes that leaves the map as it is. In the real build this happens in the Dashboard, before the fight is pushed to the players, and players only get the board once it is pushed.
- **Suppressed** (`suppress` in `fight.js`, his rule and icon): an enemy fired at in cover, hit or not, takes no free shots and loses his Watch until his own next turn. Enemies only, not creatures. Status icons sit left of the token: suppressed white, blinded red, burning orange. No drawn flames on people.
- **Burst size** (`burst.js`): by distance, training, weapon and difficulty. Close: everybody sprays. Far: trained riflemen semi, green ones hose, machine guns controlled bursts. Inside those limits the number with the best odds for its ammunition.
- **Line of fire** (`stray.js`): everybody between shooter and target, and behind him for misses, is checked against his own Evasion, friend or enemy. Shotgun pellets check everybody in the spread; damage goes by the pellets that reach him. AI does not fire through its own people. A human is warned once, the second press fires.
- **Criticals, players only** (his rule): a total of 20 or more is a critical, and it always hits the head (the helmet can still stop it). NPCs on both sides: natural 20 only, no headshot. The released sheet has to change with it.
- **Voices** (`snd.js`): `scream` for people on fire until it is out, `yell` for people under fire, a steady mix of pain, warnings and insults. Up to 5 at once.
- **Regions** (`REGM`, `BT`, `MIX`, `GROUND`, `PLACE` in `gen.js`): post-Soviet block and estate, Eastern European village, Middle Eastern village, African village, favela, slums, trailer park. Materials have their own color (`tint`).
- Normal speed is 75% of what it was (`rate` in `state.js`), 2x and 4x unchanged.

## Special actions, teamwork and the rest (29 Dec, late)
- **Effects** (`EF` in `sa.js`): one list per person for anything temporary (to hit, Evasion, dice, movement, armor, held, marked and so on), with how long it lasts. Special actions use it, Arts must use it too.
- **Medics** (`PL.isMedic`): 1 rank in Medicine, or 2 medical traits and special actions together. The title on the sheet does not count.
- **20 special actions made for this board** (from 'Limb Saver' on, also in the sheet's `SA_LIB`; keep both lists the same). Test: `combat_actions.py`.
- **All 515 special actions** (`salib.js`, copied from the released sheet): every one falls into a group (`SAX.kindOf`): 177 are pressed and work on the board (`SAX.T`), 40 are reactions that happen by themselves (can be switched off per person), 84 are always on and counted, 109 roll the sheet's check and the DM decides, 105 are always on outside gunfights. Turn order: Ambush Trigger, Quick Orders (`SAX.lend`: a teammate acts at once, then the turn goes back), Dead Man's Dose, Room Domination, Aggressive Initiative, Squad Leader, Immediate Action. Number traits use the sheet's own attack formula (`traitAtk`). Library button on the loadout panel gives any of them to a test character. Tests: `t72.py`, `t73.py`, `t76.py`.
- **Jams, heat, fouling, wear** (`gun.js`): the sheet's own numbers. Enemies clear a jam with their whole turn. Test: `t70.py`.
- **Lasers** (`LZ` in `fx.js`): sway, more when walking, sweep between targets. Test: `t71.py`.
- **Looking after each other** (`care.js`, players' side): nobody treats in sight of an enemy, bleeding first, the best placed man goes and the others cover, the unconscious are dragged to where both are safe. Test: `t74.py`.
- **Fireteams** (`team.js`), both sides, only factions trained for it (`TRAINED` in `state.js`, his rule).
- **Faction audit** (`BYF`, `FLOOR`, `FNAME`, `TWICE` in `state.js`): checked against the units in the character sheet. He has not reviewed it. The Dashboard's generator needs the same corrections, and UNDERTOW is missing from it.
- **Ground** (`paintAll` and `PATCH` in `view.js`): solid colors, no checkerboard, no full textures (both turned down). Natural ground varies in patches of a few solid shades (his wish), roads and indoor floors are one color. On top, sparse small details, also his wish: leaves, blades of grass, pebbles and low rock outdoors; dirt, rubble, paper and oil indoors, more in abandoned buildings. They are only for the eye: never cover, never concealment, so keep them flat and dim.
- **Places** are all generated now: `office`, `mall` and `garage` in `board.js` come out different every time (`until` checks that every square can be reached).
- **Skylights** only on malls, warehouses, factories, hangars, schools and plants.
- **Floors above** are not drawn at all unless an enemy up there can be seen.
- **Ambience** (`amb.js`): his soundboard's own recordings, very quiet, by place, time of day and roof.
- Camera: `glide` in `ui.js`, a spring without overshoot. Doors are at about a third of their old volume. Shotgun pattern: `STRAY.pat`.
- **Laser smoothness**: the sway runs on each laser's own clock (`q.w`), which stops during a hitch instead of jumping ahead, and is drawn once per screen refresh. `think` in `ai.js` is async and gives way every 7 ms. Tests: `t78.py` (gaps in a real fight), `t79.py`.

## 30 Dec: weather, smoke, models, melee, roster, living world
**Sound files are not in the repo.** `amb_*.js` (ambience) and `stepsfx.js` (footsteps) exist only in the private preview, because the recordings carry other people's names (Valve, Sound Ideas, Sounddogs, Escape from Tarkov). `tools/pack_ambience.py` makes them again from his zips. `step.js` needs `stepsfx.js` to load.
- **Models** (`mdl.js`): small 3D faces with rounded edges in the grey tones of the cover system, he approved this direction in words ("maintain the art style that works", more polygons). Look at all of them with `gal.py [zoom] [rotation] [filter]`. A new item in `gen.js` needs a line in `BLD`, found by its name. Front is +y; `side()` turns the back to the wall.
- **Bushes outdoors** (`bushes` in `state.js`): concealment you can stand in.
- **Smoke, gas, dust, fire** (`puff.js`): particles with wind, walls, people and blasts. Only the picture. Who is hidden is still `B.smoke` in `board.js`.
- **Weather** (`wx.js`): the sheet's list plus dense fog, thunderstorm and sandstorm. `sight` is how far people see outdoors (`haze` in `board.js`), `far` is the sheet's one die less at Far and Extreme, thermals ignore both. Snow: `B.snow.b` grows every round, prints in shallow snow, trenches from about .34, refilled by new snow. Pictures: `sw.py`.
- **Watch and opportunity shots follow the weapon's range bands** (his rule, `LINK.reach`, `inBand`). Rifles fire at a rush just before Contact. NPCs switch to the gun that fits (`TACT.fit`). Test `t82.py`.
- **Nobody shoots his own side**: `STRAY.safe`, `lanes`. Test `t80.py`.
- **Lasers** turn as fast as the shooter knows the weapon (`skill` in `fx.js`).
- **Melee** (`melee.js`): all 40 weapons, from the rig, traits do what they say, throwing, breaking walls, doors, cover and bushes by right click. Arts weapons come with the Arts. Test `t84.py`.
- **Sheet, staged in `src/sheet`, not released**: one MELEE window for everything on the rig, rolls against a target, damage on a hit, trait effects, sent to the GM like shots. Fixed: "breaching tool" showed as Reach, throwable weapons never showed their range, lying down gave a bonus in melee, two buttons that never compared anything. Test `tools/test_sheet_melee.py`.
- **Roster** (`ops.js`): 16 more operators, level 1 to 15, made in the sheet's own wizard and level-up window by `tools/make_roster.py`, turned into board people by `tools/roster_to_board.py`. `Roster test operators.json` can be imported in the sheet. Up to 8 play (`squadOf`).
- **Living world** (`life.js`): beds, chance sounds, things that hum, radios (`B.radios`). Radios always start on (his rule), right click turns them off or on, bullets and blasts kill them. Test `t85.py`.


## 30 Dec, afternoon
- `gfx.js`: the whole map is painted once, in pieces of 256 px kept in ordinary memory, without people. A small copy of the whole map lies underneath, so zooming never shows black. Nothing heavy is painted while the camera moves (`moving()`), pieces fill in afterwards (`fill1`). Changes on the map are found by `things()`; anything new that is drawn on the map has to be listed there.
- `boss.js`: the DM takes over a person in the middle of his AI turn, hands him back, and the "ask me first" list. It wraps walk, volley, spray, reload, aid, setZone, lob and mayThrow.
- `drill.js`: rooms, clearing, holding doors, going in together, no running back and forth, which way to point a gun.
- `care.js`: the medic goes first, one man guards, the others are not pulled away.
- `react.js`: opportunity shots at anybody who steps into view up to 25 m, up to 80 m only in the open. `fight.js`: Watch never fails to notice.
- The camera only moves by itself to a player on his own turn.
- Tests: t86 sounds and smoke, t87 taking control, t88 map pieces, t89 back and forth, t90 zoom, t91 Watch, t92 snow trails.

- **Sounds, 30 Dec:** the user has permission from the individual sound designers, Sounddogs is royalty free, and the footsteps are his own work. Those packs are here now. Stand-ins, to be replaced: `amb_standin_soundideas.js` (23, Sound Ideas, All Rights Reserved) and `amb_standin_valve.js` (16, Valve); he has permission to use them as stand-ins. Listed in `sounds-standins.json`. He confirmed on 30 Dec 2026 that his permission covers the public repo.
- `wtx.js` wall materials, `decor.js` things on walls and clocks, `sun.js` sunlight, shadows and wind, `siege.js` Fortified and the nooks for "A lot" of cover.
- `gfx.js` keeps two copies of the whole map (small, detailed) for zooming, also in the setup screen. Grass and litter are sprites (`tuft`, `heap`).
- Knee-deep snow costs 1 SP per move (`WX.deep`). `faceOff()`: both sides watch each other when they start in sight.
- **30 Dec, 14:00:** no tall grass and no wind (his decision). Grass is one picture per square (`turf`, `blades`), painted with the ground, standing up. Prone in it: unseen until you fire or somebody is close. No names under tokens, hover shows them.
- Smoke: nobody sees into it, out of it or through it (`smoked` in board.js), except the next square, a line that only brushes the edge, and thermals. Enemies spray into it from memory, like through walls. `TACT.smokeSpot` puts it between him and the enemy, never on a friend.
- `SIEGE.dig` drags and turns furniture to doors and windows. `DECOR.rooms()` splits a place into rooms and says what they are (bed, bath, kitchen, living).
- Zoom artifact: `put()` in gfx.js must always place the old picture by the current camera (weather draws its own frames in between).
- `kit.js`: medical kits as items, by the released sheet's rules (pool of HP, cost, medic roll). A player with a kit uses it first. For the real build: the sheet already has all of this; new is only the page that lists every wound with its next step.
- New rules for the sheet: `Light Bleeding` is a wound of its own (light, 40 HP, any kit). Down and a natural 20 or 10 over the DC: the worst heavy bleed becomes light and circulation goes down one stage.
- Grace for wounds (guard.js `hold`, `waits`, `soften`): `st.hold` stops medical ticks for up to 3 of his turns. The real sheet needs the same switch, sent by the Dashboard, invisible to the player.
- Backpacks (`pack: true` on a rig entry) stay closed behind the "Inventory" button, which shows the picture of his own backpack. In the real build: everything that is not on the body goes in there.
- **Buildings (30 Dec, 14:25):** `gen.js`, "FLOOR PLANS". Rooms have real sizes (1 square = 1.5 m), a bigger building gets more rooms. `house`, `flats`, `hallB` (offices, schools...), `sideRooms` (factory, warehouse). `PROG` lists the rooms per kind, `RW` their widths. "One room" places are small buildings now. Test: `t98.py`.
- **Smoke:** `BOARD.fill` spreads a cloud through half squares, walls and closed doors stop it. The picture (`puff.js`, `body`) and the sight rules use the same shape.
- **Special actions:** `saai.js` lets AI-played characters press them. Field Surgery treats a whole body part in one action (`KIT.surgery`).
- The water sound on reload was `mag_pouch_4`. Replaced in the sheet and Dashboard source, ships with the next release.
- Next on his list: vehicles by region, configurable rooms, city street, Arts, then the real build.
- **Craters:** `crater.js`. Every blast digs one (`CRATER.dig`, called in `WRECK.blast`); the big ones outdoors are a pit object, so they are cover. `S.batt` ("Battle damage" in the setup) runs blasts and bullet holes over the place before anybody arrives. Test: `t100.py`.
- Grass never tints the square under it (his decision): only blades, drawn over the ground.
- Grass by place: `GKIND` in view.js (forest, meadow, farm, scrub, savanna, alpine, steppe, weeds), tones change in patches (`grassTone`). Dry and bare ground has some too, 30% less (`sow` in board.js).
- Two pairs of ears: `hearFrom` takes the louder of camera (`listener`) and character (`meEar`). `crackBy` cracks/snaps for rounds at or passing within 2.2 squares of the character. `ringFrom` deafens from the character only. Test: t101.py.

## 30 Dec, 16:00: in the real apps (test version, NOT released)
- `net.js` runs one fight on several screens. The Dashboard is the host; a sheet shows the same page and sends orders. The host presses the same buttons for the player (`order`), so every action works without code of its own. State travels as a table of changed objects (`pack`, `apply`), effects and sounds as events. Hidden enemies are only an empty entry.
- `src/board/dash.js` (Dashboard window, saved fight in IndexedDB `tirium_board`, own squads in and out) and `src/board/sheet.js` (reads the character, shows the board, writes wounds, rounds and used items back). `tools/board.py` packs the page into both; `build_dm.py` and `build_sheet.py` call it. No change to the Go programs: messages are type `cbx` over the existing hub.
- The board's own copy of the injury code decides players' wounds too, and the sheet takes over the result field by field. His rule was that the sheet works them out: told him, waiting for his OK.
- Anything a player picks that only lives on his screen must be in `ustate` (net.js), or the host does not know it.
- Test: `src/dm-workstation/tests/combat_board.py <build> [place] [turns] [--drop] [--gear] [--own]`; screens only: `t102.py`, `t103.py`.
- Not done: the sheet's own fire window and the handbook do not have the new rules (total 20 = critical, Dash and Sprint, light bleeding); no old Mac or slow laptop tried; Combat Board shares the Combat icon.
- Enemy count for an even fight follows the number of players and their levels (`teamP` in state.js, 30 Dec). Measured: `python3 t104.py <fights> <roster numbers> <faction,rank,place ...>`. Players won, of 36: four Blackfox 17, two players 16, four players 23, six players 29 (the count stops at 40). He confirmed that the Dashboard works out the wounds. A half-finished version where the sheet does it is in `git stash`.
- **The DM's own NPCs (30 Dec, evening):** `src/board/char.js` turns a character file (the sheet's export, one or a library) into a board person. The bonus per range comes from `src/board/bands.json` (`tools/dump_bands.py`; run it again when the sheet's ATTACHMENTS change). Checked against the sheet itself: 32 of 32 guns the same. They are kept in the campaign (`S.boardNpcs`), wounds and used items too.
- `talent.js`: his rule is that nothing has to be set up. `role()` finds the role from guns, training, kit and special actions; skill comes from the level (`u.t` 2 to 4). `V`, `SHOT`, `HAND`, `CURE`, `AREA` say when each special action is worth it. `u.ai` marks them; `human(u)` is somebody a person plays. **His rule (30 Dec, 18:28):** friendly sheet NPCs get the player rules (critical at 20, Constitution roll, grace). Enemy sheet NPCs, enemies and generated squads never do.
- More than one trade (his wish): `jobs()` gives him up to three, `now1()` picks the one the moment calls for (sniper far away, breacher up close, medic when somebody is down). Test: `t106.py`.
- Measured with `t105.py` under NPC rules, players won: 16 of 48 with talent, 12 of 48 with the old AI. Specials that fire one round are only for guns without bursts; the ones that fire a full burst and do something on top come first.
- Questions a special action asks (Called Shot: where at?) are answered by the computer for people it plays (`PICK` in saai.js). Before, the fight waited for the DM.
- Enemy sheet NPCs (`op.foe`, `S.foes`, `foesOf`): bosses. Side e with a rig, so `isPl` is false. They fight to the end (no morale). `UNFAIR` in talent.js: they never use specials that take a player out in one press, because those would pass by the DM's protection. An even fight counts them as 1.5 + .3 per level soldiers. Players only get what they see (`foe` in net.js). Test: `t107.py`. One boss alone against four players falls in 2 to 9 rounds: a boss needs guards or a tough sheet.
- Boss token (his rule, 30 Dec): his portrait cut out as a diamond in a red frame (`bossTok` in view.js), grey when down or last seen. Players get the picture (`pt:` in net.js) only after somebody has seen him.

## The sheet and the handbook follow the board (30 Dec, evening, staged)
Sheet: a player's total of 20 or more that hits is a critical headshot (`tgtResolve`), deployed turns on by itself when prone or in partial or full cover (`fireDep`), light bleeding is one bandage, `state.cbAwake` = came round with open wounds (set from the board, cleared by new damage or when he is well again). Mounted weapons, drones and melee still need a natural 20. Handbook (all three places): critical, deployed, Dash, Sprint, down on the board. Still open: shotgun ranges per shell (his OK missing), the released enemy attack window is unchanged.

**31 Dec, his answers:** a player's total of 20 or more is a critical for mounted weapons, drones and melee too (sheet, and melee on the board). Sabot reaches 125 m, a little less than a slug (140 m). The sheet has the same shell table as the board (`shellReach`): keep the two in step.
Mac: never await the sound before a fight starts (`begin` in ui.js), WebKit may not answer. Test in the Mac engine: `tests/webkit_board.py`.

**31 Dec, after the first try with players:**
- The board is a real tab of the sheet ("Combat", next to Home Page), in the page flow under the sheet's own header, never an overlay: the Windows app has a 30 px title bar that pushes everything down (`--bar-h`). All other tabs stay open.
- Only the rig shows. The small backpack button opens `#invw` with rig, pockets and backpack.
- Clicking an item or weapon opens the sheet's own inspect window (`inspect` in sheet.js); what the item does in a fight sits in a strip under it (`does`/`use` in player.js). Firing, reloading and treating from other tabs sends the player to the Combat tab (`guard`).
- Panels are updated with `mset`/`morph`, not innerHTML: rebuilding killed sliders while dragging and reset scrolling.
- End of a fight (net.js `closeIt`, `restart`, `finish`, `cancel`; message `over`, w 1 won, 0 beaten, 2 ended by the DM). `FIRST` is the state right before initiative. Items used up go to `state.cbGone` on the sheet, so a restart can put them back.
- Portraits: the full width of the picture from the top, 256 px.
Test: `tests/combat_tab.py`.

**31 Dec, midday:**
- The rig panel shows only the vest's own grid. Pouches, pockets and backpack are in the inventory window.
- Right click (or click) on a teammate next to you opens `#medw`: his vitals, only the kits and items that can help him, and it stays open between treatments. "Treat wounds" and a kit's button open the same window.
- The sheet's Vitals tab may treat during a fight (`watch`, `med` in sheet.js; order `med`, `healed` in net.js): only in his own turn, one action each, used kit points go to the board. Firing, reloading and everything else goes back to the Combat tab. "Another player is healing me" is off in a fight.
- DM window: one bar (End combat, DM view, Player view, Options). Player view is a second copy of the page (`#cbspy`, `spy` in dash.js) that gets exactly the parcels that player's sheet gets and cannot act. The fight goes on underneath, so never hide the first frame with display:none.
Test: `tests/combat_care.py`.

**The two pages are sealed off from each other in the Windows app** (it opens the Dashboard as a file, so the board's blob page counts as another site): never use `contentDocument` or `contentWindow.x` between them, only messages (`press`, `set`, `look`, `ui`). Test the Dashboard from `file://`, not from the hub's address. This is how Options did nothing on 31 Dec.
The board takes the color of the Character Sheet style, the pointer size (`P.cs`, Settings > Mouse pointer > Size, 75% by default) and "My computer's own" pointer. Test: `tests/combat_look.py`.

DM leaves a fight with "Exit combat" (`finish` in net.js): sound off, new seed, set-up screen. "End combat" on the bar does the same at once.

Settings (31 Dec): `keep.js` replaces localStorage with what the Dashboard hands over (`KEPT`), and sends changes back; they live in the campaign as `S.boardSet`. Anything stored under a `cb_` key is kept by itself. The set-up screen is `cb_setup` (net.js).
Loot (31 Dec): the board sends the bodies (`spoils` in net.js), `src/board/loot.js` in the Dashboard rolls the items into the Loot Menu. `src/board/mags.json` maps guns to the sheet's magazines: make it again when magazines change. The sheet's `lootResolve` reads wear (`x.wr`), cash goes straight to the wallet.
Rooms (31 Dec): in homes `put()` asks `sits()` first: one of each big thing per room, free squares in front of cupboards, nothing against the bed.
Gore (31 Dec): `BLOOD.gore` in blood.js, for enemies put down by a blast or a caliber in `HEAVY`. Switch: Scene tab, `DM.gore`.
Subway tunnel (31 Dec): kind `tunnel`, made by `tube()` in gen.js; rails are drawn by `rails()` in view.js from `B.tracks`.
Voices (31 Dec): who speaks what is `VOWN`/`VLOOSE`/`VCRY` in state.js. They only talk when they see a player (once or twice), a grenade lands, a friend goes down in view, they are hit, and now and then an insult (snd.js). Missing languages scream but do not talk.
Suppression (31 Dec): `suppress`/`nerve`/`duck` in fight.js. `sup` = the condition, `supT` = own turns still to lose, `pnd` = this turn is lost. `apart()` in view.js keeps two tokens behind each other visible.
Down but alive (31 Dec): `fate` in link.js decides whether a killing hit really kills an enemy. If not he lies in critical condition for a few of his turns (`fading`) and friends come for him (`patient`, `casualty`, `haul`). A medic's first treatment each turn is free (`mf`, `canMed`), on both sides.
Cover (31 Dec): `adj` in ai.js only counts cover that stands between him and the people he knows about (`face0`).

## 40mm launchers, player watch, loadout panel (31 Dec)
- `PL.GL` in `player.js`: launchers in hand (`40x46mm`) or under the rifle (`g.ub`). Load = 1 action from loose rounds in the rig, fire = 1 action through `S.nade='gl:<gun>'` and `lob`. A 40mm round does not go off within 7.5 SP of the shooter.
- On the sheet the same thing is `UBGL`: attachments with `ubgl:1` in the grip slot, made from the weapon item. `priUb` keeps the loaded round; while the launcher is up, the rifle waits in `priUb.keep`.
- Players shoot once at **every** enemy who walks into their Watch lane or their sight, as long as they have rounds. NPCs still have one reaction.
- Loadout panel: one tab per weapon, melee in its own tab, special actions as buttons, reactions as switches, passives folded.

## Watch field (31 Dec)
`watchField(w)` in `view.js` works out what somebody on Watch really covers: lines stop at anything tall, closed doors, smoke and the weather limit, from the spot he leans to. Cached until something changes; `gfx.js` uses its box and signature to repaint.

## Stone walls (31 Dec)
`wtx.js`: field stone (`cobble`), its top (`cap`), wall ends (`end`) and the holes in mud walls (`chips`) are low-poly solids with flat facets, projected the way the camera sees them (`solid`, `stone`). His rule: same plain style as the boulders. He turned down a realistic version.

Fire (31 Dec): `effects.js` decides (`FIRES`: damage per turn, chance to catch fire, rounds; `cells` = the burning squares, `step` = somebody walks through, once per turn and fire), `fire.js` shows it and plays the soundboard's incendiary loops (`firesfx.js`, clips inc_*). `t` on a fire: fuel (Molotov), therm (incendiary), melt (AN-M14). `BOARD.reach` leads the computer around fire. Test: `tests/combat_fire.py`.
Inventory: the player's INVENTORY button opens inside the rig panel. Everything thrown, placed, loaded or used is done in that panel; only magazines and things without a use open the sheet's own window. The sheet's own throw window is blocked while a fight is on (`guard` in src/board/sheet.js). Test: `tests/combat_items.py`.

Clicks (31 Dec, his rule, players use trackpads): a left click only picks a spot. `ask.js` puts a button over it, and only that does it: moving, throwing, firing a cone, watching, charges, doors, and the DM placing somebody. Right click takes back whatever was being picked. Menu entries and the Enter key act at once. Test: `combat_ask.py`.
Watch (his rule): one quick action, the turn goes on. The field follows the pointer until he clicks (`zonePrev` in view.js).
Players decide (his rule): a player's character never fires by himself in somebody else's turn. `RX.decide` sends the question to that player's screen (`askPl` in net.js, 20 seconds, no answer = holds fire); without a connected player the DM is asked. Behavior tab, "Run everything automatically" (`DM.full`): the DM is never asked anything.
Other tabs: the sheet tells the board `hid` and nothing is drawn (`NET.hid`). Leaving a fight removes the whole board (`gone` in src/board/sheet.js). Test: `combat_control.py`.
Fire: `clear` in effects.js, only what a splash reaches in a straight line. Flames are cut off by the walls and furniture in front of them (`front`, `cut` in fire.js).

Speech (his rule): your own character is always "you", everybody else "they", never he or she. `speech.js` (`SP.fix`) rewrites every log line and hint on the way to the screen; "@ turns" in a text stands for the person named at the start. New texts for players: write "you".
The question whether to fire opens the normal fire control (`PL.react`), with the rounds slider and HOLD FIRE. The answer carries the number of rounds and the mode (`w._rn`).

Small screens (31 Dec): `fitUI` in ui.js sets `--uz`, the panels around the map use it as `zoom`. The canvas itself is never zoomed (mouse positions). While setting up, the DM panel hides on narrow windows. Check with a 1280x720 window.
Speed: high-density screens (Retina) start one detail level lower and draw 1.75/1.5/1.25/1 pixels per point instead of 2 (`dpr` in gfx.js), "Full detail" still draws all. `GFX.pace()` limits pictures per second while things move.
Sound: `route()` in snd.js is the only place that connects the board to the speakers; off means disconnected. On the Dashboard the sound stays off until the DM presses the button, in every new fight. Only one board on the Dashboard may be heard. The player-view board (`SPY`) never plays anything, and a closed Combat Board window is cut off (`cutSnd`).
