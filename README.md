# Roman Thinkers' Island: package
- game_Roma.dc.html: the merged game (Design Component board).
- game_source/: roma.js, markup.html, build scripts and data (codex, debates, wars).
- engine3d/engine3d.js: WebGL2 clay engine with the tiny-planet bend, sky and weather.
- renderer/: clay SDF renderer (C), scene/model/building scripts, city and planet renders.
- assets/: asset pack (sprites, contact sheets) from earlier drops.
Build: python3 game_source/build_hortus.py then build_roma.py. Compile renderer: gcc -O3 -march=native -fopenmp clay.c -o clay -lm

## _blob/ (baked assets, required)
The game loads pictures, sprites, world data and the 3D engine from `/_blob/<id>` URLs.
Files in `_blob/` are those exact files (JS ones also saved with a `.js` suffix). To run outside claude.ai,
serve this folder so that `/_blob/<id>` resolves to `_blob/<id>` (use `<id>.js` for script tags), and serve game_Roma.dc.html with the Design Component runtime.
Inside claude.ai the live board already has them: https://claude.ai/artifact/41w6itXqbKXWKGX2Kos5ps

## What changed on 17 December
- Figures: every person redrawn at grown-up proportions (about six heads tall). The sheet is in assets/figures-adult/ (sprites.webp, sprites.json, a PNG preview); the model code is renderer/models.py (_Fig, BODY_KN, HEAD_S).
- Title: tiny planet, ROMA, one BEGIN button.
- 3D camera: low and close behind Lucius, beside the two speakers in a conversation, and it moves in when a wall is behind him.
- Question engine: nine questions answered by eight schools and by ordinary Romans, with "Why do you think so?" and "Who would disagree?". Data: QE in game_source/roma.js.
- Walk with me, climbing hills, jumping gaps: fixed. Walk map helper: renderer/nav_fix.py.
- _blob/ now holds exactly the files this build of the game loads.
- The older asset pack is in assets/Roman-Clay-Assets/ (the second, zipped copy of it was removed to halve the download).
