# countryside.py: the farmland around Rome, for the planet view (flat coordinates, bent onto the sphere by planet.c)
import math, numpy as np
from rome import CX, CZ, R
import arch as A
import models as Mo

GROUND, MEADOW = '#93ad5c', '#a3bb6a'
CROPS = ['#d9b65c', '#e2c46e', '#c9a64f', '#8fae5a', '#a8c46a', '#7f9e4e', '#a07a52', '#b48a5c', '#c2b06a']
def polar(r, a): return (CX + math.cos(a) * r, CZ + math.sin(a) * r)
# roads leaving the city: angle of each road out of the island (radians, from +x toward +z)
ROADS = {'Appia': 0.95, 'Latina': 0.55, 'Praenestina': 0.05, 'Salaria': -0.95, 'Flaminia': -1.75, 'Aurelia': 3.05}
OSTIA = 2.2      # the river goes down to the sea this way
RMAX = 30.0

def road_near(x, z, w=0.9):
    for a in ROADS.values():
        dx, dz = x - CX, z - CZ; t = dx * math.cos(a) + dz * math.sin(a)
        if t > 0 and abs(-dx * math.sin(a) + dz * math.cos(a)) < w: return True
    return False

def river_pts():
    a = OSTIA; return [(-16.6, 24.0), (-18.5, 27.5), (-21.5, 30.0)]

def river_near(x, z, w=1.4):
    P = river_pts() 
    for (a, b) in list(zip(river_pts()[:-1], river_pts()[1:])) + [((-9.0, -24.0), (-7.5, -28.5))]:
        ax, az, bx, bz = a[0], a[1], b[0], b[1]; L2 = (bx - ax) ** 2 + (bz - az) ** 2; t = max(0, min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / L2))
        if math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)) < w: return True
    return False

def build(sc, seed=5, year=-90):
    rnd = np.random.default_rng(seed)
    # the land: a big low disc, a coast cut out toward Ostia, the river carved through it
    with sc.group(k=0.6):
        with sc.at((CX, 0, CZ)):
            sc.ccone((0, -1.6, 0), (0, 0.08, 0), RMAX - 1.5, RMAX, GROUND, rr=0.12)
        sc.ell((-28.0, 0.0, 33.0), (7.0, 3.0, 6.0), '#000', op=1, k=1.0)   # the sea bay at Ostia
        for (a, b) in list(zip(river_pts()[:-1], river_pts()[1:])) + [((-9.0, -24.0), (-7.5, -28.5))]:
            L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
            sc.box(((a[0] + b[0]) / 2, 0.1, (a[1] + b[1]) / 2), (0.75, 0.55, L / 2 + 0.4), '#7a6a50', rr=0.0, op=1, k=0.25, yaw=yaw)
        # roads painted on the land
        for nm, a in ROADS.items():
            p0, p1 = polar(R + 0.2, a), polar(RMAX - 1.0, a)
            sc.box(((p0[0] + p1[0]) / 2, 0.12, (p0[1] + p1[1]) / 2), (0.32, 0.3, (RMAX - R) / 2), '#d6c7a3', rr=0.0, op=2, k=0.05, yaw=math.atan2(p1[0] - p0[0], p1[1] - p0[1]))
        # fields: a patchwork in rings, each turned toward the city
        for ring in np.arange(R + 1.6, RMAX - 2.0, 2.9):
            n = int(2 * math.pi * ring / 3.6)
            for i in range(n):
                a = i / n * 2 * math.pi + ring * 0.37
                x, z = polar(ring + rnd.uniform(-0.4, 0.4), a)
                if road_near(x, z, 1.6) or river_near(x, z, 2.4) or math.hypot(x + 28.0, z - 33.0) < 8.5 or rnd.random() < 0.18: continue
                col = CROPS[int(rnd.integers(len(CROPS)))]; w, d = rnd.uniform(1.2, 1.6), rnd.uniform(0.9, 1.3)
                yaw = math.atan2(x - CX, z - CZ)
                sc.box((x, 0.12, z), (w, 0.3, d), col, rr=0.0, op=2, k=0.06, yaw=yaw)
                if col in ('#a07a52', '#b48a5c', '#d9b65c', '#e2c46e'):  # furrows
                    for f in range(-2, 3):
                        ox, oz = math.cos(yaw) * f * d * 0.38, -math.sin(yaw) * f * d * 0.38
                        sc.box((x + ox, 0.12, z + oz), (w * 0.95, 0.31, 0.05), '#8a6a44' if col[1] in 'ab' else '#c29a44', rr=0.0, op=2, k=0.01, yaw=yaw + math.pi / 2)
    # the Alban hills and their lake, south-east
    with sc.group(k=0.8):
        for (r, a, rx, h) in ((34.0, 0.75, 5.0, 1.1), (37.5, 0.45, 3.6, 0.8), (31.0, 1.15, 3.2, 0.6)):
            x, z = polar(r, a)
            with sc.at((x, 0, z)): sc.ccone((0, -0.5, 0), (0, h, 0), rx + 2.2, rx * 0.55, '#86a356', rr=0.9)
        x, z = polar(25.5, 0.75); sc.ell((x, 0.95, z), (1.0, 0.4, 0.8), '#000', op=1, k=0.25)
    with sc.group(): x, z = polar(25.5, 0.75); sc.ell((x, 0.68, z), (0.95, 0.05, 0.75), '#5f9ea6', kind=5)
    occ = []
    def free(x, z, r):
        if road_near(x, z, r + 0.4) or river_near(x, z, r + 1.2) or math.hypot(x - CX, z - CZ) < R + 0.8 + r or math.hypot(x - CX, z - CZ) > RMAX - 2.5: return False
        if math.hypot(x + 28.0, z - 33.0) < 7.5 + r: return False
        for (ox, oz, orr) in occ:
            if math.hypot(x - ox, z - oz) < r + orr: return False
        occ.append((x, z, r)); return True
    # farms: a house, a yard wall, haystacks
    for i in range(22):
        for _ in range(30):
            r, a = rnd.uniform(R + 2.5, RMAX - 2.5), rnd.uniform(0, 2 * math.pi); x, z = polar(r, a)
            if free(x, z, 1.6): break
        else: continue
        yaw = math.atan2(CX - x, CZ - z)
        with sc.at((x, 0.12, z), yaw=yaw, scale=0.85):
            Mo.house(sc, w=1.6, d=1.1, h=0.9, door_x=0.2)
            Mo.wall_run(sc, (-1.2, 0.8), (1.2, 0.8), h=0.4, t=0.12); Mo.wall_run(sc, (-1.2, 0.8), (-1.2, 1.9), h=0.4, t=0.12)
            for k in range(2):
                with sc.group(k=0.05): sc.ccone((0.3 + k * 0.6, 0, 1.4), (0.3 + k * 0.6, 0.5, 1.4), 0.32, 0.05, '#d9b65c', rr=0.04)
    # olive groves and vineyards
    for g in range(14):
        for _ in range(30):
            r, a = rnd.uniform(R + 2.5, RMAX - 2.5), rnd.uniform(0, 2 * math.pi); x, z = polar(r, a)
            if free(x, z, 2.0): break
        else: continue
        yaw = math.atan2(x - CX, z - CZ)
        with sc.at((x, 0.12, z), yaw=yaw):
            if g % 2 == 0:
                for ix in range(3):
                    for iz in range(3):
                        with sc.at(((ix - 1) * 1.1, 0, (iz - 1) * 1.1), scale=0.75): A.olive_tree(sc, seed=g * 9 + ix * 3 + iz)
            else:
                with sc.group(k=0.04):
                    for ix in range(5):
                        for iz in range(6): sc.sphere(((ix - 2) * 0.7, 0.28, (iz - 2.5) * 0.55), 0.17, '#6f9a4a', kind=3)
                with sc.group():
                    for ix in range(5): sc.box(((ix - 2) * 0.7, 0.14, 0), (0.03, 0.14, 1.6), '#7a6248', rr=0.01)
    # umbrella pines and tombs along the Appian Way; cypresses on the others
    for nm, a in ROADS.items():
        for k, r in enumerate(np.arange(R + 2.0, RMAX - 3.0, 2.6)):
            for side in (-1, 1):
                x, z = polar(r, a); x += -math.sin(a) * side * 1.0; z += math.cos(a) * side * 1.0
                if river_near(x, z, 1.6) or math.hypot(x + 28.0, z - 33.0) < 8: continue
                if nm == 'Appia':
                    if (k + (side > 0)) % 2: 
                        with sc.at((x, 0.12, z), scale=0.8): A.pine(sc, seed=k * 2 + side)
                    else:
                        with sc.group(k=0.02): sc.cyl((x, 0.4, z), 0.35, 0.3, '#e2d6bc', rr=0.04); sc.ccone((x, 0.7, z), (x, 1.0, z), 0.36, 0.05, '#9db463', rr=0.02)
                elif (k + (side > 0)) % 3 == 0:
                    with sc.at((x, 0.12, z), scale=0.6): Mo.cypress(sc, 1.6)
    # an aqueduct striding in from the hills
    p0, p1 = polar(R + 0.5, 0.3), polar(R + 6.0, 0.5); A.aqueduct(sc, p0, p1, h=1.2)
    # sheep and cattle grazing
    with sc.group(k=0.02):
        for f in range(7):
            for _ in range(30):
                r, a = rnd.uniform(R + 2.5, RMAX - 2.5), rnd.uniform(0, 2 * math.pi); x, z = polar(r, a)
                if free(x, z, 1.2): break
            else: continue
            for s in range(6): sc.ell((x + rnd.uniform(-0.8, 0.8), 0.3, z + rnd.uniform(-0.8, 0.8)), (0.2, 0.14, 0.13), '#f2eee4', kind=3)
    regions(sc, year)
    # Ostia at the river mouth: a few houses and boats
    ox, oz = -22.5, 28.5
    for i in range(5):
        with sc.at((ox + (i % 3) * 1.6 - 1.6, 0.12, oz - 2.0 - (i // 3) * 1.5), yaw=0.6, scale=0.7): A.insula(sc, w=1.2, d=0.9, floors=2, seed=i + 40)
    for i in range(4):
        with sc.at((ox - 3.5 + i * 1.6, 0.0, oz + 3.2 + (i % 2)), yaw=0.9 + i * 0.4, scale=1.0): A.boat(sc, seed=i) if 'seed' in A.boat.__code__.co_varnames else A.boat(sc)


# ---------------------------------------------------------------- the provinces: islands around the planet, Roman once conquered
REGIONS = [  # id, Latin name, English, angle, distance, year it became Roman (None = never in this story's range), year it starts
    ('carthago', 'CARTHAGO', 'Carthage', -0.93, 38.0, -146, -814),
    ('aegyptus', 'ALEXANDRIA', 'Alexandria and Egypt', -1.75, 39.0, -30, -331),
    ('athenae', 'ATHENAE', 'Athens and Greece', -2.45, 37.0, -146, -1000),
    ('byzantium', 'BYZANTIVM', 'Byzantium, later Constantinople', 2.95, 38.0, -129, -667),
    ('syria', 'ANTIOCHIA', 'Antioch and Syria', 2.45, 41.0, -64, -300),
    ('hispania', 'HISPANIA', 'Spain', -0.05, 38.0, -197, -1000),
    ('gallia', 'GALLIA', 'Gaul', 0.75, 38.0, -51, -1000),
    ('britannia', 'BRITANNIA', 'Britain', 1.55, 41.0, 43, -1000),
]
FLAG = '#b8322a'
def isle(sc, x, z, r, col='#a3bb6a'):
    with sc.group(k=0.5):
        with sc.at((x, 0, z)): sc.ccone((0, -1.2, 0), (0, 0.06, 0), r - 1.0, r, col, rr=0.1)
        sc.box((x, 0.08, z), (r * 0.5, 0.2, r * 0.5), '#cdb98c', rr=0.0, op=2, k=0.4)
def flag(sc, x, z, y=0.0):
    with sc.group(k=0.004): sc.cyl((x, y + 0.6, z), 0.03, 0.6, '#7a6248', rr=0.01)
    with sc.group(k=0.01): sc.box((x + 0.22, y + 1.02, z), (0.2, 0.15, 0.02), FLAG, rr=0.02); sc.box((x + 0.22, y + 1.02, z + 0.02), (0.08, 0.06, 0.004), '#d9a441', rr=0.004)
def palm(sc, x, z, h=1.2):
    with sc.group(k=0.02): sc.cone((x, 0.1, z), (x + 0.1, h, z), 0.07, 0.04, '#8a6a48')
    with sc.group(k=0.03):
        for i in range(6):
            a = i / 6 * 2 * math.pi; sc.ell((x + 0.1 + math.cos(a) * 0.32, h - 0.06, z + math.sin(a) * 0.32), (0.34, 0.05, 0.1), '#6f9a4a', kind=3, yaw=-a)
def hut(sc, x, z, s=1.0):
    with sc.group(k=0.02): sc.cyl((x, 0.25 * s, z), 0.4 * s, 0.25 * s, '#c9a878', rr=0.03); sc.ccone((x, 0.48 * s, z), (x, 1.0 * s, z), 0.55 * s, 0.04, '#b89a5a', rr=0.03)

def regions(sc, year):
    rnd = np.random.default_rng(11)
    for (rid, la, en, ang, dist, roman, born) in REGIONS:
        if year < born: continue
        x, z = polar(dist, ang); yaw = math.atan2(CX - x, CZ - z); isRoman = roman is not None and year >= roman
        def at(dx, dz):  # local offsets on the island, turned to face Rome
            return (x + math.cos(yaw) * dx + math.sin(yaw) * dz, z - math.sin(yaw) * dx + math.cos(yaw) * dz)
        if rid == 'carthago':
            isle(sc, x, z, 6.0, '#b9b46a')
            with sc.group(k=0.2): sc.cyl((x, 0.0, z), 2.2, 0.4, '#000', op=1)
            with sc.group(): sc.cyl((x, 0.0, z), 2.2, 0.02, '#5f9ea6', kind=5)
            with sc.group(k=0.05): sc.cyl((x, 0.1, z), 0.9, 0.12, '#e2d4b8', rr=0.04)
            if not (isRoman and year < -44):
                with sc.at((x, 0.2, z)): A.round_temple(sc, r=0.45, colh=0.5, ncol=10)
                for i in range(8):
                    a = i / 8 * 2 * math.pi
                    with sc.at((x + math.cos(a) * 3.3, 0.0, z + math.sin(a) * 3.3), yaw=-a, scale=0.6): A.insula(sc, w=1.0, d=0.8, floors=2, seed=i + 60)
            else:
                for i in range(5):
                    a = i / 5 * 2 * math.pi; sc.box((x + math.cos(a) * 3.2, 0.12, z + math.sin(a) * 3.2), (0.4, 0.12, 0.3), '#8f8374', rr=0.05)
            for i in range(3):
                with sc.at((x + math.cos(i * 2.1) * 1.4, 0.0, z + math.sin(i * 2.1) * 1.4), yaw=i * 2.1, scale=0.7): A.boat(sc)
        elif rid == 'aegyptus':
            isle(sc, x, z, 6.5, '#d8c48a')
            px, pz = at(1.5, 1.8)   # the Pharos lighthouse
            with sc.group(k=0.02):
                sc.box((px, 0.7, pz), (0.55, 0.7, 0.55), '#efe7d8', rr=0.04); sc.cyl((px, 1.9, pz), 0.36, 0.5, '#efe7d8', rr=0.03)
                sc.cyl((px, 2.65, pz), 0.24, 0.25, '#efe7d8', rr=0.03); sc.sphere((px, 3.05, pz), 0.16, '#ffc85a', kind=4)
            for (dx, dz, sz) in ((-2.2, -1.4, 1.4), (-0.6, -2.4, 1.0), (-3.0, 0.2, 0.7)):
                qx, qz = at(dx, dz)
                with sc.group(k=0.0): sc.ccone((qx, 0.0, qz), (qx, sz * 1.1, qz), sz, 0.02, '#e2c98c', rr=0.02)
            for i in range(5): qx, qz = at(1.0 + rnd.uniform(-2.5, 1.5), -1.0 + rnd.uniform(-1.5, 2.5)); palm(sc, qx, qz)
            qx, qz = at(-0.4, 1.0); sc.box((qx, 0.09, qz), (0.35, 0.04, 3.2), '#5f9ea6', kind=5, yaw=yaw + 0.3)
        elif rid == 'athenae':
            isle(sc, x, z, 6.0)
            with sc.group(k=0.4):
                with sc.at((x, 0, z)): sc.ccone((0, -0.4, 0), (0, 1.0, 0), 2.6, 1.6, '#c9b08a', rr=0.3)
            with sc.at((x, 1.25, z), yaw=yaw, scale=0.8): A.podium_temple(sc, w=1.5, d=2.4, pod=0.25, colh=0.9, peri=True, cap='doric')
            for i in range(7):
                a = i / 7 * 2 * math.pi + 0.3
                with sc.at((x + math.cos(a) * 3.8, 0.06, z + math.sin(a) * 3.8), scale=0.7): A.olive_tree(sc, seed=i + 5)
            qx, qz = at(-2.8, 2.0)
            with sc.at((qx, 0.06, qz), yaw=yaw, scale=0.5): A.theatre(sc)
        elif rid == 'byzantium':
            isle(sc, x, z, 5.5)
            if year >= 330:
                with sc.at((x, 0.06, z), yaw=yaw):
                    with sc.group(k=0.05): sc.box((0, 0.6, 0), (1.3, 0.6, 1.0), '#e7d6b6', rr=0.05)
                    with sc.group(k=0.05): sc.sphere((0, 1.2, 0), 0.95, '#c9a45a', kind=1, clip=((0, -1, 0), -1.2)); 
                for i in range(9):
                    a = -1.2 + i * 0.3; qx, qz = x + math.cos(yaw + a + math.pi / 2) * 4.1, z - math.sin(yaw + a + math.pi / 2) * 4.1
                    A.tower(sc, qx, qz, s=0.4, h=0.9)
            else:
                for i in range(4): qx, qz = at(-1.0 + i * 0.8, 0.5 * (i % 2)); hut(sc, qx, qz, 0.8)
        elif rid == 'syria':
            isle(sc, x, z, 5.5, '#c9bb7a')
            for i in range(10):
                qx, qz = at(-2.5 + i * 0.55, 0.0)
                with sc.group(k=0.01): sc.cyl((qx, 0.6, qz), 0.1, 0.55, '#e8d9b8', rr=0.02); sc.box((qx, 1.17, qz), (0.14, 0.05, 0.14), '#e8d9b8', rr=0.02)
            for i in range(4): qx, qz = at(rnd.uniform(-2, 2), rnd.uniform(1.0, 2.5)); palm(sc, qx, qz, 1.0)
        elif rid == 'hispania':
            isle(sc, x, z, 6.0, '#b7b46c')
            if isRoman:
                a0, b0 = at(-3.0, -0.5), at(3.0, -0.5); A.aqueduct(sc, a0, b0, h=1.5)
            for i in range(9):
                qx, qz = at(-2.4 + (i % 3) * 1.1, 1.0 + (i // 3) * 1.0)
                with sc.at((qx, 0.06, qz), scale=0.6): A.olive_tree(sc, seed=i + 20)
        elif rid == 'gallia':
            isle(sc, x, z, 6.0, '#8fae5a')
            for i in range(5): qx, qz = at(-2.0 + i * 0.9, 1.2 + (i % 2) * 0.6); hut(sc, qx, qz)
            for i in range(10):
                qx, qz = at(rnd.uniform(-3.5, 3.5), rnd.uniform(-3.2, -0.6))
                with sc.at((qx, 0.06, qz), scale=0.7): A.tree(sc, seed=i + 30, col='#6f9a4a')
            if isRoman:
                qx, qz = at(2.6, 2.3)
                with sc.group(k=0.02): sc.box((qx, 0.25, qz), (0.9, 0.25, 0.9), '#cbb38a', rr=0.04); sc.box((qx, 0.4, qz), (0.75, 0.3, 0.75), '#000', op=1, k=0.02)
        elif rid == 'britannia':
            isle(sc, x, z, 6.5, '#7f9e4e')
            if isRoman:
                for i in range(12):
                    qx, qz = at(-4.2 + i * 0.75, 0.3 * math.sin(i * 0.9))
                    with sc.group(k=0.01): sc.box((qx, 0.25, qz), (0.4, 0.25, 0.14), '#cbb38a', rr=0.03, yaw=yaw)
            for i in range(9):
                qx, qz = at(rnd.uniform(-3.5, 3.5), rnd.uniform(-3.5, -1.0))
                with sc.at((qx, 0.06, qz), scale=0.7): A.tree(sc, seed=i + 50, col='#5f8a44')
            with sc.group(k=0.02):
                for i in range(7): qx, qz = at(rnd.uniform(-2, 2), rnd.uniform(1.2, 3)); sc.ell((qx, 0.2, qz), (0.2, 0.14, 0.13), '#f2eee4', kind=3)
        if isRoman and rid != 'carthago' or (rid == 'carthago' and isRoman and year >= -44):
            qx, qz = at(0.0, 3.6 if rid != 'athenae' else 4.2); flag(sc, qx, qz, 0.06)
