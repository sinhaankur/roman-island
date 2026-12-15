# hortus.py: the Garden of Epicurus as a walkable clay diorama (no people: they are sprites in the game)
import math, numpy as np
from scene import Scene
from models import olive, cypress, potted, house, wall_run, pergola, bed, table_with_meal, amphora, pool

GX, GZ = 2.7, 2.2          # half size of the walled garden
TREES = ((-2.2, -1.85, 1.0, 1), (0.25, -1.75, 0.95, 2), (2.25, 1.6, 0.9, 3), (-0.9, 1.5, 0.8, 4))
CYPR = ((-2.5, 1.85, 2.1), (2.5, -2.0, 2.1), (-2.5, -0.4, 2.1), (-3.05, -2.6, 1.9), (3.05, 1.9, 1.9))
POTS = ((-0.75, 2.2), (0.75, 2.2), (0.9, 0.2))

def terrain(sc):
    with sc.group(k=0.0):
        sc.box((0, -0.55, 0), (3.45, 0.55, 3.05), '#a8794f', rr=0.3)
        for y, c in ((-0.2, '#96693f'), (-0.46, '#b88a5c'), (-0.74, '#8a5f3a'), (-0.95, '#7a5234')): sc.box((0, y, 0), (3.7, 0.06, 3.3), c, rr=0.0, op=2, k=0.03)
    with sc.group(): sc.box((0, -0.02, 0), (3.47, 0.04, 3.07), '#cdb98c', rr=0.05)
    with sc.group(): sc.box((0, 0.0, 2.62), (3.45, 0.03, 0.4), '#bfae8a', rr=0.03)
    with sc.group():
        for i in range(15):
            for j in (-1, 0, 1): sc.box((-3.25 + i * 0.47 + (0.12 if j == 0 else 0), 0.028, 2.62 + j * 0.26), (0.21, 0.012, 0.11), '#d2c3a0' if (i + j) % 2 else '#c4b28c', rr=0.03)
    with sc.group(): sc.box((0, 0.01, -0.2), (GX - 0.12, 0.03, GZ - 0.12), '#8fa660', rr=0.04)
    with sc.group(): sc.box((0.0, 0.03, 0.9), (0.38, 0.02, 1.1), '#d9c9a4', rr=0.03); sc.box((-0.3, 0.03, -0.45), (1.2, 0.02, 0.3), '#d9c9a4', rr=0.03)

def things(sc, nav=False):
    wall_run(sc, (-GX, -GZ - 0.2), (GX, -GZ - 0.2)); wall_run(sc, (-GX, -GZ - 0.2), (-GX, GZ - 0.2)); wall_run(sc, (GX, -GZ - 0.2), (GX, GZ - 0.2))
    wall_run(sc, (-GX, GZ - 0.2), (-0.55, GZ - 0.2)); wall_run(sc, (0.55, GZ - 0.2), (GX, GZ - 0.2))
    for x in (-0.55, 0.55):
        with sc.group(k=0.01): sc.box((x, 0.5, GZ - 0.2), (0.15, 0.5, 0.15), '#e9dcc0', rr=0.03); sc.box((x, 1.02, GZ - 0.2), (0.19, 0.04, 0.19), '#f5ecd8', rr=0.02)
    if not nav:
        with sc.group(): sc.box((0, 1.12, GZ - 0.2), (0.72, 0.06, 0.08), '#f5ecd8', rr=0.02)
        with sc.group(): sc.box((0, 1.12, GZ - 0.12), (0.5, 0.035, 0.02), '#5a4630', rr=0.01)
    with sc.at((1.35, 0, -1.35)): house(sc, w=2.2, d=1.4, h=1.2, door_x=-0.4)
    if nav:
        for x in (-0.75, 0.75):
            for z in (-0.45, 0.45):
                with sc.group(): sc.cyl((-1.55 + x, 0.3, -1.25 + z), 0.07, 0.3, '#000')
    else:
        with sc.at((-1.55, 0, -1.25)): pergola(sc, w=1.5, d=0.9)
    with sc.at((-1.7, 0, 0.55)): bed(sc, 1.1, 0.6, 'cabbage')
    with sc.at((-1.7, 0, 1.35)): bed(sc, 1.1, 0.6, 'leek')
    with sc.at((1.55, 0, 0.75)): pool(sc, 0.48)
    with sc.at((-0.25, 0, -0.35)): table_with_meal(sc)
    with sc.at((2.3, 0, -0.15)): amphora(sc)
    with sc.at((2.12, 0, -0.32), yaw=0.5): amphora(sc, '#b8693f')
    for (x, z, s, sd) in TREES + ((3.0, -0.5, 0.87, 7),):
        if nav:
            with sc.group(): sc.cyl((x, 0.3, z), 0.14, 0.3, '#000')
        else:
            with sc.at((x, 0, z), scale=s * 1.15): olive(sc, sd)
    for (x, z, h) in CYPR:
        if nav:
            with sc.group(): sc.cyl((x, 0.3, z), 0.2, 0.3, '#000')
        else:
            with sc.at((x, 0, z)): cypress(sc, h)
    for (x, z) in POTS:
        with sc.at((x, 0, z)): potted(sc)
    # a stone bench by the pool and a herm of the master by the gate
    with sc.group(k=0.01): sc.box((1.55, 0.18, 1.45), (0.42, 0.04, 0.14), '#e6dcc6', rr=0.03); sc.box((1.25, 0.08, 1.45), (0.06, 0.08, 0.1), '#d8ccb2', rr=0.02); sc.box((1.85, 0.08, 1.45), (0.06, 0.08, 0.1), '#d8ccb2', rr=0.02)
    if not nav:
        with sc.group(k=0.02): sc.box((-1.05, 0.38, 1.9), (0.09, 0.38, 0.09), '#e9e2d2', rr=0.02); sc.sphere((-1.05, 0.86, 1.9), 0.11, '#e9e2d2'); sc.ell((-1.05, 0.79, 1.96), (0.08, 0.07, 0.05), '#dcd4c2')
    else:
        with sc.group(): sc.cyl((-1.05, 0.3, 1.9), 0.12, 0.3, '#000')

def build(nav=False):
    sc = Scene(); terrain(sc); things(sc, nav); return sc
