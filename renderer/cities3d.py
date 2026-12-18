# cities3d.py: the other cities of the empire as small clay groups at their places on the 3D planet
import math
import orbis, countryside
import arch as A
def setup():
    orbis.IRP = 20.0; orbis.A_ = 0.0235; orbis.P_ = 0.978
def add(sc, S=0.6):
    setup()
    def place(nm):
        lo, la = [(a, b) for (q, a, b) in orbis.CITIES if q == nm][0]; return orbis.ll_to_flat(lo, la)
    def at(nm, dx=0, dz=0, scale=1.0, yaw=0.0):
        x, z = place(nm); return sc.at((x + dx * S, 0.14, z + dz * S), yaw=yaw, scale=S * scale)
    with at('Athenae'):
        with sc.group(k=0.4): sc.ccone((0, -0.4, 0), (0, 1.0, 0), 2.6, 1.6, '#c9b08a', rr=0.3)
        with sc.at((0, 1.25, 0), scale=0.8): A.podium_temple(sc, w=1.5, d=2.4, pod=0.25, colh=0.9, peri=True, cap='doric')
        for i in range(5):
            with sc.at((math.cos(i * 1.3) * 3.6, 0, math.sin(i * 1.3) * 3.6), scale=0.8): A.olive_tree(sc, seed=i + 3)
    with at('Alexandria'):
        with sc.group(k=0.02):
            sc.box((0, 0.7, 0), (0.55, 0.7, 0.55), '#efe7d8', rr=0.04); sc.cyl((0, 1.9, 0), 0.36, 0.5, '#efe7d8', rr=0.03); sc.cyl((0, 2.65, 0), 0.24, 0.25, '#efe7d8', rr=0.03); sc.sphere((0, 3.05, 0), 0.16, '#ffc85a', kind=4)
        for i in range(4):
            with sc.at((2.5 + (i % 2) * 1.6, 0, -1.5 + i * 1.1), scale=0.7): A.insula(sc, w=1.2, d=1.0, floors=2, seed=70 + i)
    x, z = orbis.ll_to_flat(31.13, 29.98)
    with sc.at((x, 0.14, z), scale=S):
        for (dx, dz, sz) in ((0, 0, 1.6), (1.8, 1.2, 1.2), (-1.4, 1.6, 0.8)):
            with sc.group(): sc.ccone((dx, 0.0, dz), (dx, sz * 1.1, dz), sz, 0.02, '#e2c98c', rr=0.02)
    with at('Carthago'):
        with sc.group(k=0.05): sc.torus((0, 0.05, 0), 1.6, 0.35, '#e2d4b8')
        with sc.at((0, 0.1, 0)): A.round_temple(sc, r=0.45, colh=0.5, ncol=10)
        for i in range(6):
            with sc.at((math.cos(i) * 3.2, 0, math.sin(i) * 3.2), yaw=-i, scale=0.6): A.insula(sc, w=1.0, d=0.8, floors=2, seed=i + 60)
    with at('Byzantium', scale=1.1):
        with sc.group(k=0.05): sc.box((0, 0.6, 0), (1.3, 0.6, 1.0), '#e7d6b6', rr=0.05)
        with sc.group(k=0.05): sc.sphere((0, 1.2, 0), 0.95, '#c9a45a', kind=1)
    with at('Antiochia'):
        for i in range(8):
            with sc.group(k=0.01): sc.cyl((-2.0 + i * 0.55, 0.6, 0), 0.1, 0.55, '#e8d9b8', rr=0.02); sc.box((-2.0 + i * 0.55, 1.17, 0), (0.14, 0.05, 0.14), '#e8d9b8', rr=0.02)
    with at('Ierusalem', scale=0.9): A.podium_temple(sc, w=1.4, d=2.0, pod=0.6, colh=0.8)
    with at('Massilia', scale=0.8): A.insula(sc, w=1.2, d=1.0, floors=2, seed=8)
    with at('Londinium', scale=0.8):
        for i in range(3): countryside.hut(sc, i * 1.1 - 1.1, 0.0, 0.9)
    with at('Lutetia', scale=0.8):
        for i in range(3): countryside.hut(sc, i * 1.1 - 1.1, 0.4 * (i % 2), 0.9)
    with at('Gades', scale=0.8): A.boat(sc)
    with at('Ephesus', scale=0.9): A.theatre(sc, R=1.6)
    with at('Lugdunum', scale=0.8): A.theatre(sc, R=1.4)
    with at('Syracusae', scale=0.8): A.theatre(sc, R=1.4)
    with at('Neapolis', scale=0.8): A.insula(sc, w=1.2, d=1.0, floors=3, seed=4)
    with at('Mediolanum', scale=0.8): A.domus(sc, seed=5)
    with at('Ravenna', scale=0.8): A.domus(sc, seed=6)
    with at('Treveri', scale=0.8): A.arch(sc)
    with at('Ostia', scale=0.8):
        A.insula(sc, w=1.2, d=0.9, floors=2, seed=40)
        with sc.at((-1.6, -0.14, 1.4), yaw=0.6): A.boat(sc)

def add_land(sc):
    # forests: small clay trees where the world map has woods (pines and round oaks)
    import json, random
    rnd = random.Random(5)
    for (x, y, z) in json.load(open('/home/claude/roman/assets/web3d/world-trees.json')):
        s = 0.8 + rnd.random() * 0.5
        with sc.at((x, y - 0.02, z), scale=s):
            with sc.group(): sc.cone((0, 0, 0), (0, 0.32, 0), 0.05, 0.035, '#6a5040')
            if rnd.random() < 0.45:
                with sc.group(k=0.04): sc.ccone((0, 0.22, 0), (0, 0.95, 0), 0.24, 0.02, '#4f6c47', kind=3)
            else:
                with sc.group(k=0.08): sc.sphere((0, 0.52, 0), 0.24, '#5f7f4e', kind=3); sc.sphere((0.1, 0.66, 0.05), 0.17, '#6f8f56', kind=3)
    # the sea lanes of the grain, oil and wine trade: dotted lines on the water, a merchant ship on each, ships in the ports
    L = json.load(open('/home/claude/roman/assets/web3d/world-lanes.json'))
    for ln in L['lanes']:
        with sc.group():
            for (x, z) in ln['dots']: sc.cyl((x, 0.015, z), 0.09, 0.012, ln['col'], rr=0.01)
        if ln['ship']:
            with sc.at((ln['ship'][0], -0.05, ln['ship'][1]), yaw=ln['yaw'], scale=1.1): A.boat(sc, L=1.3, col='#7a5638')
    for k, (nm, p) in enumerate(L['ports'].items()):
        for i in range(2):
            with sc.at((p[0] + (i - 0.5) * 0.7, -0.05, p[1] + (k % 2) * 0.3), yaw=0.8 * i + k, scale=0.8): A.boat(sc, L=1.1, col=['#8a6448', '#6f4f34'][i])
