# DM Dashboard shell

`patch.py` takes the base page from `src/dm` and puts this shell around it. Every replacement checks that the code it attaches to is still there, and stops with "hook changed" if not. Build with `tools/build_dm.py`.

## Files
| File | What it is |
|---|---|
| `patch.py` | All changes to the base page |
| `ws/shell.js` | `WK`: windows, desktop, taskbar, Start menu, startup, styles, Settings |
| `ws/combat.js` | Combat Control (Fight tab), distance per player, and `WK.start()` |
| `ws/live.js`, `ws/live.css` | Live trader editor `LE`; goes inside the trader page, not the main page |
| `ws/shell.css`, `styles.css`, `cursors.css` | Shell look, extra styles, pointers |
| `ws/theme*.css` | Colours for old screens per style. `-fr` = framed soundboard and map, `-trd` = trader page |
| `ws/icons.js` | App icons, made by `icons.py` |
| `tests/` | `run.sh` runs them all; `webkit_mac.py` checks the page in WebKit, which Macs use |

## How it works
- `render()` now calls `WK.render()`, and `dmPaint(view, host)` paints one old screen into its own window. `V.view === 'x'` became `dmIs('x')`, "is that window open".
- `modal(html)` opens a window through `WK.dialog`.
- `SCR` lists screens, `GRP` the desktop apps and their tabs, `SETS` the window setups. A new screen needs an entry in `SCR` and a place in `GRP`.
- The mission map stays alive between repaints (`WK.mref`). Do not rebuild it on each render: that caused the drag hiccups.
- Styles: `ws`, `aero`, `modern`, `div`, `crt`, set with `WK.setStyle`. Frames cannot see the parent's CSS, so the look goes in by `WK.frameLook()` and a `wkLook` message.
- Shell preferences are in `localStorage` `tirium_dm_wk1`; the own background is in IndexedDB `tirium_dm_wk`. Neither touches campaign data.

## Live trader editor
- Works on the players' own screen. `LEon` is true while editing: requirements count as met, spoken lines are quiet, and shortcuts are off.
- Modes: `edit`, `try` (a snapshot is put back afterwards, and nothing is saved) and `all` (the old toolkit page).
- The side panel is the old toolkit's own `#ed` element, moved and filtered by `filter()`. A setting added to `renderDM0()` shows up under All settings by itself; give it a panel in `filter()`.
- Undo keeps snapshots of traders and flags. Map position, live state and real players' purchases are kept out of it on purpose.
- Player sheets carry their own copy of the trader page. Changing what players see also needs a sheet update.

## Mac
WebKit draws its own dropdowns unless `appearance:none` is set. Check visual changes with `webkit_mac.py`.
