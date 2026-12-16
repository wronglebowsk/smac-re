# ADOPT-VS-BUILD — decision P0 (operating model v2, s345)

**Question.** The goal is a reimplementation that plays solo against faction AI on modern hardware
with the menus and game UI recreated. There are two candidate bases:

- **A — `glsmac`**: unofficial open-source C++/SDL2/OpenGL reimplementation of SMAC(+SMAX), OSS,
  local clone `~/reverse/smac/glsmac` (gitignored; last upstream commit `75cb87e` 2026-10-16).
- **B — `sim/`**: this repo's Python executable-law model (decoded from `terran.exe`), plus a thin
  UI to be built from `Script.txt` panes and the decoded PCX/FLIC/CVR assets.

This is a **one-session timebox**: nobody builds UI or mechanics beyond this decision until it lands.

## Local facts already known (s345, read-only)

| fact | value | source |
|---|---|---|
| glsmac size | 749 files, 297 `.cpp`, **55,366 lines** of C++ (`src/game/backend` 14,549) | `find src -name '*.cpp' \| xargs wc -l` |
| glsmac backend modules | `base/` (Base, Pop, FacilityDef, production), `unit/` (Unit, Def, Morale, Manager), `turn/`, `faction/`, `map/`, `rules/`, `connection/`, `slot/`, `settings/`, `event/` | `ls src/game/backend` |
| glsmac **game logic + UI are scripts** | 123 `.gls.js` files, 668 KB, under `GLSMAC_data/default` (embedded in the binary; `game/{bases,facilities,pops,game,world,event}`, `ui/parts/...`, `units/{defs,turns,animations}`) | `find GLSMAC_data -name '*.gls*'`; README §Modding |
| glsmac frontend systems | multiplayer lobby, slots/factions, map download, in-game chat, intro, main menu, game bottom bar, base screen popup | `CHANGELOG.md` v0.3 (2023-11-08), `src/game/frontend`, `ui/parts/game/...` |
| glsmac gaps (name scan only — verify in the spike) | no `research`/`combat`/`ai` module name in `src/game/backend` nor in `GLSMAC_data/default/game/`; README: "Random maps generation, AI … will be recreated from scratch" (may differ) | `grep -rli 'research\|combat\|attack\|ai'` over both trees |
| glsmac run state on this host | prebuilt `build/bin/GLSMAC` (5.3 MB, 2026-10-20) was configured from **`/home/n100/reverse/smac/glsmac`** (stale cache path) and **fails to start here**: `libSDL2_image-2.0.so.0: cannot open shared object file` (candidate `libsdl2-image-2.0-0` installable) | `build/CMakeCache.txt`, `./build/bin/GLSMAC --help` |
| sim state | turn clock + idle energy (`sim.headless`); no new game, research, combat, AI, UI (`docs/OPERATING-MODEL.md` §Why) | s344 status |

The two bases are **complementary**: glsmac carries the presentation/network layer the goal needs;
`sim/` + `NAMED.md` carries the measured laws of the original (turn engine, economy, founder/pod
scan, queue/production, relations, save format). If glsmac is the base, `sim/` becomes the
executable law spec + parity oracle for the mechanics ported into glsmac scripts.

## The spike (one session; ~40 tool calls; record every command + output in `evidence/p0_adopt_vs_build.txt`)

1. **Does the existing binary run after deps?**
   `sudo apt-get install -y libsdl2-image-2.0-0` (+ whatever `ldd build/bin/GLSMAC | grep 'not found'`
   names: SDL2_ttf, SDL2_mixer, glew, freetype, yaml-cpp, ossp-uuid, libcurl…), then
   `DISPLAY=:99 ./build/bin/GLSMAC --windowed --skipintro` (Xvfb :99 or the desktop session).
2. **If the prebuilt binary is unusable, does it build from source here?** Fresh out-of-tree build:
   `cmake -S . -B build2 -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build2 -j$(nproc)`
   (or `cmake --preset ...` from `CMakePresets.json`; read `dependencies/` + README first).
   Record configure/build time, compilers, errors (do not fix upstream bugs here).
3. **Does it load SMAC data?** Point the first-launch path prompt at this repo's `programs/`
   (`~/reverse/smac/programs`, the `terran.exe` dir) or a copy; record whether images/fonts/map load
   and whether `planet.MP` (or its files) read.
4. **Can it start a local single-player game and play a turn?** Main menu → new game → pick faction
   → map → end turn. Record what works: base screen, production, unit move, turn advance, save?
5. **Inventory the game-logic scripts** (`GLSMAC_data/default/game/*.gls.js`, `ui/parts/game/...`):
   which of the six slice capabilities exist as scripts (new game/scenario setup, base production,
   unit move, research, combat, AI turn, save/load)? Map them against `SLICE_QUEUE.md` P1–P6.
6. **Map glsmac's script API vs our laws**: does `game.gls.js` / `rules.gls.js` expose the same
   concepts (factions, bases, pops, facilities, units, turn events) that our B-rungs modelled? Is
   `alpha.txt` read by glsmac (`rules.gls.js`)? Does it read `.SAV` or its own save format?

## Decision rule (write the verdict here and in one line in `SLICE_QUEUE.md` P0)

- **ADOPT glsmac** if steps 1–4 succeed (runs, loads data, starts a local game, ends a turn) and the
  gaps are the slice list (step 5): then the reimplementation track = glsmac scripts/C++ on top of
  the decoded laws; `sim/` stays as the parity oracle (P5's `sim.play` still gets built — it is the
  oracle either way); the queue is re-cut as glsmac slices.
- **BUILD on sim** if glsmac cannot run/build here within the session or its data/format coupling
  blocks a solo game: then P1–P6 proceed as written in `SLICE_QUEUE.md`, UI from `Script.txt` panes.
- Either way record the exact commands + outputs; "it probably works" is not a verdict.

## Verdict

_(pending — filled by the P0 session; include the commands and the observed outputs, then set the
P0 line in `SLICE_QUEUE.md` to DONE and, if ADOPT, rewrite the queue as glsmac slices)_
