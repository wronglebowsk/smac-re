# ADOPT-VS-BUILD — decision P0 (operating model v2, s345)

**Question.** The goal is a reimplementation that plays solo against faction AI on modern hardware
with the menus and game UI recreated. There are two candidate bases:

- **A — `glsmac`**: unofficial open-source C++/SDL2/OpenGL reimplementation of SMAC(+SMAX), OSS,
  local clone `~/reverse/smac/glsmac` (gitignored; last upstream commit `75cb87e` 2026-10-16).
- **B — `sim/`**: this repo's Python executable-law model (decoded from `terran.exe`), plus a thin
  UI to be built from `Script.txt` panes and the decoded PCX/FLIC/CVR assets.

This is a **one-session timebox**: nobody builds UI or mechanics beyond this decision until it lands.

## Local facts already known (s345 pre-scan, read-only; recorded in `evidence/p0_prescan_s345.txt`)

`scripts/p0_prescan.py` measured the local clone; `:N` = line of `evidence/p0_prescan_s345.txt`.
This is an INVENTORY, not the spike — the spike runs/builds/probes it.

| fact | value | cite |
|---|---|---|
| glsmac clone + last upstream commit | present; `75cb87e` 2026-10-16 | `:2-3` |
| glsmac source size | 749 files under `src/`, 297 `.cpp`, **55,366 lines** (`src/game/backend` 67 cpp / 14,549) | `:5-6` |
| glsmac backend modules | `animation, base, connection, event, faction, map, resource, rules, settings, slot, turn, unit` | `:7` |
| glsmac **game logic + UI are scripts** (embedded, `GLSMAC_data/`) | 123 `.gls.js` files, 226,492 B; game scripts include `attack_unit`, `production`, `economy`, `energy`, `psych`, `support`, `nutrients`, `queue`, `facilities`, `pops`, `spawn_base`, `spawn_unit`, `work_base_tile`, `advance_turn`, `complete_turn`, `move_unit`, `define_unit`, `define_base_facility`, `define_moraleset` … (README §Modding: "All UI and game logic is now written in scripts") | `:8-9` |
| glsmac name-scan gaps | word-scan over cpp+h+gls.js: `research` **0**, `combat` 1, `ai` word 1 — i.e. **no research/AI code by name**; the base/unit/production/turn scripts exist. (names only — the spike reads `game/*.gls.js` to inventory what actually works) | `:13` |
| glsmac frontend systems (CHANGELOG v0.3, 2023-11-08) | multiplayer lobby, slots/factions, map download/loading, in-game chat, intro, main menu, game bottom bar, base screen popup | `CHANGELOG.md` |
| glsmac run state on this host | prebuilt `build/bin/GLSMAC` 5,305,264 B was configured from **`/home/n100/reverse/smac/glsmac`** (stale cache path); `ldd` reports 4 missing libs, first `libSDL2_image-2.0.so.0` (candidate installable) | `:10-12` |
| sim state | turn clock + idle energy (`sim.headless`); `sim/play.py` absent; C4/C5/C6/U1/U2/R2 todo | `evidence/opmodel_s345.txt:9-16` |

The two bases are **complementary**: glsmac carries the presentation/network layer and a scripted
UI/game layer (units, bases, production, economy/energy scripts, attack_unit); `sim/` + `NAMED.md`
carries the measured laws of the original (turn engine, economy, founder/pod scan, queue/production,
relations, save format). If glsmac is the base, `sim/` becomes the executable law spec + parity
oracle for the mechanics ported into glsmac scripts.

## The spike (one session; ~40 tool calls; record every command + output in `evidence/p0_adopt_vs_build.txt`)

1. **Does the existing binary run after deps?**
   `ldd build/bin/GLSMAC | grep 'not found'` names 4 missing libs (first `libSDL2_image-2.0.so.0`,
   `evidence/p0_prescan_s345.txt:12`); install them (`sudo apt-get install -y libsdl2-image-2.0-0 …`),
   then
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
5. **Inventory the game-logic scripts** (`GLSMAC_data/default/game/*.gls.js`, `ui/parts/game/...`,
   `GLSMAC_data/default/game/world/...`): the pre-scan already lists `attack_unit`, `production`,
   `economy`, `energy`, `queue`, `facilities`, `spawn_base/unit`, `work_base_tile`, `move_unit`,
   `advance_turn/complete_turn` — for each of the six slice capabilities (new game from scratch, base
   production, unit orders/combat, research, AI turn, save/load) decide whether it exists, is a stub,
   or is missing; map against `SLICE_QUEUE.md` P1–P6.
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
