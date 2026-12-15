# Roman Clay Assets

Clay figures, buildings, garden pieces and whole scenes from the Roman Thinkers' Island project. They were rendered with the project's own clay renderer, and every model is original. Use them in any project of yours.

Open `contact-sheet.jpg` first to see everything at a glance.

## What's inside

| Folder | What | Count |
|---|---|---|
| `characters/featured` | The five figures from the close-up, plus Fidus the dog | 6 |
| `characters/lucius` | Lucius standing, plus a six-frame walk cycle | 7 |
| `characters/citizens` | 14 Romans (toga, tunic, palla, Vestal, water carrier...), each standing and mid-walk | 28 |
| `characters/philosophers` | 33 philosophers, from Socrates to Boethius, each standing and talking | 66 |
| `characters/soldiers` | Legionaries and centurions | 4 |
| `animals` | Dog (stand, sleep, walk), goose, owl, cat, horse, dolphin, bird and gull (4 wing frames each), pigeons | 21 |
| `garden` | The garden diorama kit: tiled-roof house, pergola, walls, gate, cypress, olive trees, vegetable beds, table with a meal, pool, amphorae, paved road, square island base | 19 |
| `buildings` | Temples, basilica, curia, rostra, arches, insulae, domus, villa, Colosseum, Pantheon, stoa, theatre, Circus, aqueduct, city wall, market stalls, statues, boat | 26 |
| `nature` | Umbrella pine, round trees, olive, cypress, bush, flower bed, lawn | 8 |
| `scenes` | Garden of Epicurus (poster and transparent), Lucius' home diorama, the whole Rome island, the farmland planet, and the empire planet for each of the six levels | 10 |
| `game-sprites` | The game's sprite atlas (`.webp`, `.png`, `.json`) and all 272 frames as separate PNGs: Lucius in five facings (walking, plus walking with a lamp), Fidus in five facings, townsfolk walk cycles, legionaries, birds | 273 |
| `source` | The renderer and the model scripts, so you can make more | |
| `palette.json` | Every colour used: Roman pigments, stone, the clay world, skin and hair, and the six level accents | |

## Format

- All models are transparent PNGs with a soft cast shadow, lit from the upper left.
- The camera is a fixed three-quarter view, about 28 degrees down, so everything matches when combined.
- People are about 440 px tall, garden pieces and trees are drawn at 300 px per unit, and buildings at 220 px per unit.
- Lay them out by their bottom-centre point and draw them back-to-front. Things further up the screen go first.
- Game sprite frames are named like `lucius.d2.w3`. The middle part is the facing: 0 front, 1 front-right, 2 right, 3 back-right, 4 back. Mirror the image for the left-hand facings. The last part is the walk frame (`w0`–`w5`); `l` / `lw` are the lamp versions and `s` is standing. `clay-people-atlas.json` gives `[x, y, w, h, anchorX, anchorY, pixelsPerUnit]` for each frame.

## Make more

You need gcc and Python 3 with numpy, opencv-python and Pillow.

```
gcc -O3 -march=native -fopenmp clay.c -o clay -lm
gcc -O3 -march=native -fopenmp planet.c -o clayp -lm
python3 pack_assets.py          # renders every model into the folders above
python3 sprites.py              # rebuilds the game sprite atlas
python3 garden.py               # the garden poster
```

- `models.py` holds the people, animals and the garden kit. A person is a dictionary: `dress`, colours, `hair`, `style`, `beard`, `pose`, and `attr` for what they hold (scroll, codex, jar, cup, lamp, staff...).
- `arch.py` holds the buildings.
- `shoot.py` renders any model on its own with automatic framing and a shadow layer.
- `planet.c` bends any flat scene onto a little planet. `orbis.py` adds the real Mediterranean coastline around Rome.

## Credits

Every model, figure and scene is original work made for this project. The planet coastlines and rivers come from Natural Earth (public domain).
