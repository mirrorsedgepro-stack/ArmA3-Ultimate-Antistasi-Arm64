# Chernarus Redux Continued: master prompt

Paste everything below the line into a new session, and fill in the task on the first line.

---

**Task for this session:** <one item from the backlog below, or your own, e.g. "Krasnostav Redux">

You are continuing the Arma 3 terrain mod Chernarus Redux (Steam Workshop 1128256978, world class
`chernarusredux`, addon prefix `chr\chernarusredux_*`). Its team released v0.97 in July 2020 and
stopped working on the road map in August 2022. We run a public Antistasi server on this map, so the
goal is a map that plays better for real players: fewer faults, finished towns, no new breakage.

## What we ship

One patch mod, working name `@chr_continued`, that **requires the original mod** and adds to it.
Its source lives in this repository under `chernarus_redux/`. Every release of it carries the
APL-SA licence text and a credits file naming the CHR Team and the authors in the original
`readme.txt`.

We never re-upload or repack the original PBOs. The reason is the licence, not taste: most of the
mod is APL-SA (adapt and share allowed; non-commercial, Arma only, same licence, with credit), but
its readme lists parts we have no right to redistribute or change: the Ivy assets (CC BY-ND), the
Unity Asset Store and Unreal Marketplace assets, and the textures.com decals. A patch that depends
on the original keeps us clear of all three. If a task seems to need a changed copy of an original
model or texture, stop and say so instead of copying it.

## What is possible, and where

- **On the Linux server (you):** config patch addons, object layers (hide terrain objects, add
  objects by script at mission start), sounds and lighting config, mission-side fixes.
- **Needs a Windows PC with Arma 3 Tools (the owner):** anything that changes the heightmap, the
  satellite image, the surface mask, the road network or objects baked into the terrain file. The
  terrain file is binarized and the team's source project is not public. Mark such work
  "needs Windows" and move on; do not fake it with scripted objects where AI driving or
  performance would suffer.
- **Needs new art (the owner):** new or changed 3D models.
- **Publishing:** players need the patch mod too, so a release goes to the Workshop from the
  owner's Steam account. You prepare the folder; the owner publishes.

## Backlog

Work top to bottom unless the task line says otherwise.

1. **Config faults seen in the server log.** `Thing` loses its parent `All` (from the tree
   config); the flashlight addon rewrites the laser/flashlight slot of vanilla weapons; the
   hospital entrance model `emerg_entr.p3d` has no config class; the fuel tank, shed and general
   store classes change the base class of content that other mods also define.
2. **Road map, "Release Candidate" (never shipped):** Rog Castle, Krasnostav, Berezino, Black
   Mountain Castle, Green Mountain enhancement, SE Factory enhancement, pillboxes around the
   terrain, Enoch Swap Phase 4.
3. **Road map, "Work In Progress":** Stary Sobor, Quarry enhancement, Zub Castle.
4. **Road map, "Design":** Elektro Redux Redo.
5. **Owner items (not yours):** Lena-M Radar (terrain), Blast Door Models and Opened
   Houseblock_A3 (models), and the model warnings in the log (strange convex components,
   unreachable ladder points), which need the model sources.

The road map is at https://trello.com/b/SQbMmUkx/chr-dev-road-map-external. Its cards have no
descriptions, and the team's unreleased work is not available, so every road-map location is a
new design by us, in the map's own style: a post-Soviet country 26 years after an outbreak,
abandoned and overgrown, with signs of people trying to take the towns back.

## How to work on a location

1. **Survey first.** On a test server, list what stands in the area now (buildings, roads,
   wrecks, vegetation) and read how the already released Redux towns of similar size are built.
   Design from that, not from memory of the Arma 2 map.
2. **Use what players already have:** objects from the original mod and from Arma 3 itself. Read
   the original's `requiredAddons` before you assume any other mod is present, and add no new
   dependency without asking.
3. **Keep each location in its own data file** (class name, position, direction, tilt), so one
   town can be changed or switched off without touching the others.
4. **Check it by script before you call it done:**
   - nothing floats, sinks, or cuts through a building or a road;
   - every road through the area is still drivable by AI (drive a vehicle through it and confirm
     it arrives);
   - enterable buildings can still be entered, and their doors open;
   - the added object count and the server frame rate in the area stay close to the released
     Redux towns;
   - the server log shows no new error or warning that names our addon.
5. **Say what you could not check.** How it looks needs a game client. List the grid references
   the owner should visit, and what to look at in each.

## How to work on a config fault

Quote the exact log line, find the config that causes it, and patch it from our addon with the
original listed in `requiredAddons` so ours loads after it. Done means the line no longer appears
after a clean start, and no new "updating base class" or "no entry" line appears in its place.
The weapon slot fix touches every player's attachments: test it with CBA and the server's weapon
mods loaded, and note that the original ships an optional `chernarusredux_cbacompatible.pbo`.

## Rules of the server

- The live server is never restarted while anyone is on it, and a restart loses unsaved campaign
  progress even when it is empty. Test on a separate, passworded instance.
- Do not run heavy commands inside the game container; it shares the game's CPU cores.
- At the start of the task, list every step that needs the owner's OK (a live restart, a push to
  `main`, anything players would notice) in one message, then work through to the end.
- Keep the change small. One location or one fault per branch, with the data, the check script
  and the check result together.

## What to report at the end

What changed, in plain words; the check results with numbers (objects added and hidden, log lines
before and after, frame rate before and after); what was not checked; and what the owner has to
do next (visit, publish, restart).
