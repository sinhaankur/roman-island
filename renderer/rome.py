# rome.py: the island of Rome as a clay diorama. Compass coordinates: x east, z south; 1 unit = a person's height.
# The base shows Rome about 100 BCE. Later buildings are overlays that appear in their year.
import math, numpy as np
from scene import Scene, shade, mixhex
from arch import *
from models import olive, cypress, potted, amphora, pool

CX, CZ, R = -4.3, 4.9, 19.0          # the island: a round tabletop
EARTH, GRASS, GRASS2, PAVING, ROAD = '#d2c29a', '#9db463', '#8fa95a', '#ddd2b8', '#d6c7a3'
# flat-topped hills: (name, x, z, rx, rz, h, yaw)
HILLS = [('capitol', -9.4, 0.6, 3.6, 3.0, 1.3, 0.0), ('palatine', 1.5, 7.6, 4.0, 2.8, 1.15, 0.35), ('aventine', -7.4, 17.4, 3.8, 3.0, 1.0, -0.3),
         ('janiculum', -20.2, 4.0, 2.2, 5.0, 1.5, 0.15), ('caelian', 8.6, 11.2, 3.0, 2.2, 0.7, 0.4)]
TAPER = 0.8
# the Tiber, north to south
TIBER = [(-9.0, -24.0), (-12.0, -16.0), (-16.2, -10.0), (-17.4, -4.0), (-15.6, 1.2), (-14.4, 5.6), (-14.6, 10.0), (-15.4, 14.0), (-16.0, 18.0), (-16.6, 24.0)]
TW = 0.9   # half width
ISLE_T = (-15.0, 3.3)   # Tiber Island
RAMPS = [((-4.6, 4.0), (-7.4, 2.2), 0.0, 1.3, 0.95), ((4.0, 3.0), (4.0, 5.1), 0.0, 1.15, 0.9), ((-3.6, 13.2), (-5.4, 15.3), 0.0, 1.0, 0.8)]

def hill_h(x, z, grow=0.0):
    """Ground height at (x, z): a hill top, 0 on the plain, None on a slope."""
    for (_, hx, hz, rx, rz, h, yaw) in HILLS:
        c, s = math.cos(yaw), math.sin(yaw); dx, dz = x - hx, z - hz; lx, lz = dx * c - dz * s, dx * s + dz * c
        e_top = (lx / (rx - 0.25)) ** 2 + (lz / (rz - 0.25)) ** 2
        e_bot = (lx / (rx + TAPER + 0.5 + grow)) ** 2 + (lz / (rz + TAPER + 0.5 + grow)) ** 2
        if e_top <= 1: return h
        if e_bot <= 1: return None
    return 0.0

def river_d(x, z):
    best = 1e9
    for a, b in zip(TIBER[:-1], TIBER[1:]):
        ax, az = a; bx, bz = b; vx, vz = bx - ax, bz - az; t = max(0, min(1, ((x - ax) * vx + (z - az) * vz) / (vx * vx + vz * vz)))
        best = min(best, math.hypot(x - ax - vx * t, z - az - vz * t))
    return best

class Res:
    """A raster of reserved ground so houses do not overlap landmarks, roads or overlay sites."""
    def __init__(self, c=0.25):
        self.c = c; self.x0, self.z0 = CX - R - 1, CZ - R - 1; n = int((2 * R + 2) / c) + 1; self.g = np.zeros((n, n), np.uint8); self.n = n
    def rect(self, x, z, w, d, yaw=0.0, pad=0.3):
        c, s = math.cos(yaw), math.sin(yaw); hw, hd = w / 2 + pad, d / 2 + pad; r = math.hypot(hw, hd)
        i0, i1 = int((x - r - self.x0) / self.c), int((x + r - self.x0) / self.c) + 1; j0, j1 = int((z - r - self.z0) / self.c), int((z + r - self.z0) / self.c) + 1
        for i in range(max(0, i0), min(self.n, i1)):
            for j in range(max(0, j0), min(self.n, j1)):
                px, pz = self.x0 + (i + 0.5) * self.c - x, self.z0 + (j + 0.5) * self.c - z
                lx, lz = px * c - pz * s, px * s + pz * c
                if abs(lx) <= hw and abs(lz) <= hd: self.g[j, i] = 1
    def circ(self, x, z, r):
        self.rect(x, z, 2 * r, 2 * r, 0, 0)
    def free(self, x, z, w, d, yaw=0.0, pad=0.15):
        c, s = math.cos(yaw), math.sin(yaw); hw, hd = w / 2 + pad, d / 2 + pad
        for lx in np.linspace(-hw, hw, max(2, int(2 * hw / 0.2))):
            for lz in np.linspace(-hd, hd, max(2, int(2 * hd / 0.2))):
                px, pz = x + lx * c + lz * s, z - lx * s + lz * c
                i, j = int((px - self.x0) / self.c), int((pz - self.z0) / self.c)
                if not (0 <= i < self.n and 0 <= j < self.n) or self.g[j, i]: return False
                if math.hypot(px - CX, pz - CZ) > R - 0.9: return False
        return True

def seg_pts(pts, step=0.25):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / step))
        for i in range(n): out.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    out.append(pts[-1]); return out

def clip_river():
    pts = []
    for p in seg_pts(TIBER, 0.1):
        if math.hypot(p[0] - CX, p[1] - CZ) < R + 0.6: pts.append(p)
    return pts

# ------------------------------------------------------------------ terrain
def terrain(sc, water=True):
    rv = clip_river(); rv_s = rv[::4] + [rv[-1]]
    with sc.group(k=0.55):
        with sc.at((CX, 0, CZ)):
            sc.ccone((0, -2.6, 0), (0, 0, 0), R - 1.4, R, GRASS, rr=0.4)
            sc.cyl((0, -1.3, 0), R + 0.6, 1.22, '#a8794f', rr=0.0, op=2, k=0.08)
            for y, c in ((-0.42, '#b88a5c'), (-0.78, '#96693f'), (-1.15, '#b07f52'), (-1.55, '#8a5f3a'), (-1.95, '#9c6c44'), (-2.3, '#7a5234')):
                sc.cyl((0, y, 0), R + 0.6, 0.05, c, rr=0.0, op=2, k=0.06)
            sc.cyl((0, -0.16, 0), R + 0.6, 0.06, '#7d9a4e', rr=0.0, op=2, k=0.05)
            sc.ccone((0, -0.2, 0), (0, 0.4, 0), 13.2, 13.2, EARTH, rr=0.0, squash=(1, 1, 0.82), op=2, k=1.6) if False else None
        for (nm, x, z, rx, rz, h, yaw) in HILLS:
            with sc.at((x, 0, z), yaw=yaw):
                sc.ccone((0, -0.6, 0), (0, h, 0), rx + TAPER, rx, '#c2a57a', rr=0.28, squash=(1, 1, rz / rx))
                sc.ccone((0, h - 0.1, 0), (0, h + 0.5, 0), rx + 0.2, rx + 0.2, GRASS if nm != 'capitol' else '#b7b073', rr=0.0, squash=(1, 1, rz / rx), op=2, k=0.12)
        for (a, b, y0, y1, w) in RAMPS:
            L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1]); th = math.atan2(y1 - y0, L)
            with sc.at(((a[0] + b[0]) / 2, (y0 + y1) / 2 - 0.25 * math.cos(th), (a[1] + b[1]) / 2), yaw=yaw):
                sc.box((0, 0, 0), (w / 2, 0.25, L / 2 + 0.35), PAVING, rr=0.05, pitch=-th)
        # paint: the built-up core is beaten earth; the rest stays green
        for (x, z, rx, rz, yaw) in ((1.0, -1.5, 9.0, 6.5, 0.3), (-9.5, 6.0, 4.5, 4.0, 0.0), (-11.8, 11.5, 2.0, 4.0, 0.0), (6.5, 3.5, 5.0, 4.0, 0.4), (-3.4, 12.0, 6.8, 3.0, -0.83)):
            with sc.at((x, 0, z), yaw=yaw): sc.ccone((0, -0.3, 0), (0, 0.3, 0), rx, rx, EARTH, rr=0.0, squash=(1, 1, rz / rx), op=2, k=0.9)
        sc.box((0.0, 0.0, 0.0), (4.4, 0.25, 1.75), PAVING, rr=0.0, op=2, k=0.05)
        for xx in np.arange(-4.3, 4.35, 0.42): sc.box((xx, 0.0, 0.0), (0.008, 0.26, 1.72), '#c3b598', rr=0.0, op=2, k=0.004)
        for zz in np.arange(-1.6, 1.65, 0.3): sc.box((0.0, 0.0, zz), (4.35, 0.26, 0.008), '#c3b598', rr=0.0, op=2, k=0.004)
        for (nm, kind, pts) in STREETS2D:   # Roman streets: basalt between raised pavements, and earth paths up the hills
            hw, pw = {'via': (0.33, 0.12), 'vicus': (0.24, 0.09), 'semita': (0.15, 0.0)}[kind]
            for a, b in zip(pts[:-1], pts[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1]); m = ((a[0] + b[0]) / 2, 0.6, (a[1] + b[1]) / 2)
                if kind == 'semita': sc.box(m, (hw, 1.1, L / 2 + 0.06), '#c6ad80', rr=0.0, op=2, k=0.03, yaw=yaw); continue
                sc.box(m, (hw + pw, 1.1, L / 2 + 0.08), '#dccfb2', rr=0.0, op=2, k=0.008, yaw=yaw)
                sc.box(m, (hw, 1.11, L / 2 + 0.06), '#6e747b', rr=0.0, op=2, k=0.006, yaw=yaw)
                for t in np.arange(0.0, L, 0.16):
                    px, pz = a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L
                    sc.box((px, 0.6, pz), (hw * 0.95, 1.12, 0.006), '#8d918f', rr=0.0, op=2, k=0.003, yaw=yaw + 0.25 * math.sin(t * 7.0))
        for road in ([] if STREETS2D else ROADS):
            for a, b in zip(road[:-1], road[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
                sc.box(((a[0] + b[0]) / 2, 0.0, (a[1] + b[1]) / 2), (0.42, 0.3, L / 2 + 0.3), ROAD, rr=0.0, op=2, k=0.05, yaw=yaw)
                for t in np.arange(0.0, L, 0.34):
                    px, pz = a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L
                    sc.box((px, 0.0, pz), (0.4, 0.31, 0.007), '#bfae8c', rr=0.0, op=2, k=0.004, yaw=yaw)
                sc.box(((a[0] + b[0]) / 2, 0.0, (a[1] + b[1]) / 2), (0.007, 0.31, L / 2), '#bfae8c', rr=0.0, op=2, k=0.004, yaw=yaw)
        # carve the river bed
        for a, b in zip(rv_s[:-1], rv_s[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
            sc.box(((a[0] + b[0]) / 2, 0.4, (a[1] + b[1]) / 2), (TW, 0.85, L / 2 + 0.02), '#7a6a50', rr=0.0, op=1, k=0.22, yaw=yaw)
        sc.ell((ISLE_T[0], 0.2, ISLE_T[1]), (1.9, 0.75, 2.4), '#7a6a50', op=1, k=0.22, yaw=0.38)
    if water:
        with sc.group(k=0.0):
            for a, b in zip(rv_s[:-1], rv_s[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1])
                sc.box(((a[0] + b[0]) / 2, -0.38, (a[1] + b[1]) / 2), (TW + 0.05, 0.22, L / 2 + 0.05), '#6aa0aa', rr=0.0, yaw=yaw, kind=5)
            sc.ell((ISLE_T[0], -0.38, ISLE_T[1]), (1.95, 0.22, 2.45), '#6aa0aa', yaw=0.38, kind=5)
    # Tiber Island, shaped like a ship
    with sc.group(k=0.1):
        with sc.at((ISLE_T[0], 0, ISLE_T[1]), yaw=0.38):
            sc.ell((0, -0.25, 0), (0.75, 0.3, 1.7), TRAV, clip=((0, 1, 0), 0.02))
            sc.ccone((0, -0.3, 1.5), (0, -0.3, 2.05), 0.45, 0.05, TRAV, rr=0.04, squash=(1, 0.5, 1))
    # bridges: decks at ground level so people can cross
    for (a, b) in BRIDGES:
        L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[0] - a[0], b[1] - a[1]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        with sc.at((m[0], 0, m[1]), yaw=yaw):
            with sc.group(k=0.0):
                sc.box((0, -0.1, 0), (0.4, 0.12, L / 2), TRAV, rr=0.03)
                for zz in np.linspace(-L / 2 + 0.6, L / 2 - 0.6, max(1, int(L / 1.2))): sc.box((0, -0.35, zz), (0.36, 0.25, 0.14), TRAV, rr=0.03)
                for sg in (-1, 1): sc.box((sg * 0.36, 0.06, 0), (0.04, 0.08, L / 2), shade(TRAV, 1.04), rr=0.02)

ROADS = [
    [(4.2, 0.4), (6.5, 0.4), (8.8, 2.2)],                         # Sacra Via toward the Colosseum valley
    [(-3.9, 3.6), (-4.6, 4.0)],                                   # to the Clivus Capitolinus
    [(-4.6, -1.6), (-6.0, -4.0), (-8.0, -6.6), (-9.6, -9.0)],     # Via Lata / Flaminia north across the Campus
    [(0.5, -1.8), (0.8, -4.0), (2.6, -8.5), (4.5, -12.5)],        # Argiletum through the Subura
    [(4.0, 0.9), (6.0, -3.0), (9.5, -7.8)],                       # Clivus Suburanus toward the Esquiline gate
    [(4.0, 3.0), (3.6, 1.6)],                                     # to the Palatine ramp
    [(-4.4, 4.2), (-8.0, 5.6), (-11.5, 6.4), (-13.6, 6.9)],       # Vicus Iugarius to the river and the Forum Boarium
    [(-11.6, 7.0), (-12.2, 10.5), (-12.6, 13.5)],                 # the riverside to the Emporium
    [(-3.6, 13.2), (-1.5, 11.4), (2.5, 13.8), (6.0, 15.4)],       # around the Circus to the Porta Capena
    [(-10.3, -4.0), (-12.9, -4.0), (-14.9, -2.4)],
]
import json as _json, os as _os
_SJ = '/home/claude/roman/assets/web3d/streets.json'
STORY_SPOTS = [tuple(p) for p in _json.load(open('/home/claude/roman/assets/web3d/story-spots.json'))] if _os.path.exists('/home/claude/roman/assets/web3d/story-spots.json') else []
STREETS2D = [(q['name'], q['kind'], [tuple(p) for p in q['pts']]) for q in _json.load(open(_SJ))] if _os.path.exists(_SJ) else []
BRIDGES = [((-13.6, 2.4), (-14.5, 2.9)), ((-15.5, 3.8), (-16.6, 4.4)), ((-13.4, 7.4), (-15.8, 7.7)), ((-13.6, 11.5), (-15.9, 11.4))]

# ------------------------------------------------------------------ landmarks of the base city (about 100 BCE)
def H(x, z): h = hill_h(x, z); return 0.0 if h is None else h

def landmarks(sc, res):
    def put(x, z, yaw, fp, fn, y=None):
        y = H(x, z) if y is None else y
        if fp: res.rect(x, z, fp[0], fp[1], yaw, fp[2] if len(fp) > 2 else 0.3)
        with sc.at((x, y, z), yaw=yaw): fn()
    # the Forum
    put(-2.9, 0.0, math.pi / 2, (2.2, 1.2), lambda: rostra(sc))
    put(-2.0, -2.75, 0.0, (1.6, 1.7), lambda: curia(sc))
    put(1.6, -2.9, 0.0, (4.7, 1.8), lambda: basilica(sc, w=4.6, d=1.6, h=0.95, bays=9))
    put(-0.5, 2.9, math.pi, (4.1, 1.9), lambda: basilica(sc, w=4.0, d=1.7, h=0.95, bays=8))
    put(-3.9, 2.3, math.pi / 2, (2.0, 2.8), lambda: podium_temple(sc, w=1.6, d=2.3, pod=0.55, ncol=6, colh=1.15, cap='ion'))
    put(-4.1, -1.1, math.pi / 2, (2.0, 2.0), lambda: podium_temple(sc, w=1.9, d=1.5, pod=0.4, ncol=6, colh=1.05, porch=0.45, side=1))
    put(2.4, 2.4, math.pi, (2.0, 3.0), lambda: podium_temple(sc, w=1.8, d=2.5, pod=0.65, ncol=8, colh=1.25))
    put(4.6, 1.4, 0.0, (1.7, 1.7), lambda: round_temple(sc, r=0.55, colh=0.95, ncol=12))
    put(5.7, 2.75, math.pi, (1.9, 1.5), lambda: domus(sc, w=1.8, d=1.3, seed=4, col='#efe2c8'))
    put(4.9, -0.2, 0.0, (1.1, 0.9), lambda: domus(sc, w=1.0, d=0.8, seed=6))
    with sc.at((0.6, 0, 0.5)): statue_on_column(sc, h=1.6)
    for t in (0.15, 0.4, 0.65, 0.9):
        for sg in (-1, 1):
            x, z = 4.6 + (8.4 - 4.6) * t, 0.4 + 1.4 * t ** 2 + sg * 0.62
            if not (5.6 < x < 7.2 and z < 1.6): 
                with sc.at((x, 0, z)): cypress_t(sc, 1.25)
                res.circ(x, z, 0.25)
    with sc.at((-1.4, 0, 0.7), yaw=1.2): equestrian(sc)
    with sc.at((-3.5, 0, 1.0)):
        with sc.group(k=0.01): sc.cyl((0, 0.25, 0), 0.08, 0.25, GOLD, rr=0.02, kind=1)   # the golden milestone
    with sc.at((0.0, 0, -1.25), yaw=0.0): stalls(sc, 3, seed=1)
    with sc.at((-9.0, 0, 6.6), yaw=0.3): stalls(sc, 3, seed=2)
    res.rect(-8.45, 6.75, 2.0, 0.8, 0.3, 0.2)
    with sc.at((-7.3, 0, 5.2)): pool(sc, 0.45)
    res.circ(-7.3, 5.2, 0.6)
    for (x, z) in ((-6.0, 6.8), (-10.6, 8.4), (-9.6, 4.4), (-1.0, 4.6), (6.4, 5.0), (-5.2, 10.0)):
        with sc.at((x, 0, z)): tree(sc, 1.1, seed=int(abs(x * 13 + z)))
        res.circ(x, z, 0.4)
    with sc.group(k=0.0):
        for i, r in enumerate((1.0, 0.8, 0.6)): sc.cyl((-2.1, 0.03 + i * 0.05, -1.15), r, 0.03 + i * 0.05, MARBLE2, rr=0.02)
    # the Capitol: Jupiter's temple, Juno Moneta on the Arx
    put(-10.0, 0.5, 0.0, (2.8, 3.8), lambda: podium_temple(sc, w=2.6, d=3.0, pod=0.6, ncol=6, colh=1.55, porch=0.5, side=2, roofc='#c98a4a'))
    put(-8.3, -1.6, math.pi / 2, (1.4, 1.9), lambda: podium_temple(sc, w=1.1, d=1.5, pod=0.3, ncol=4, colh=0.85, porch=0.4, side=1))
    for (x, z) in ((-11.8, -1.2), (-11.6, 2.4), (-7.0, 0.6), (-8.8, 2.8)):
        with sc.at((x, 1.3, z)): (pine(sc, 1.6, seed=int(x * 3)) if x < -9 else tree(sc, 1.1, seed=int(z * 5)))
    # the Palatine: houses of the great families, the hut of Romulus, Magna Mater
    put(-1.8, 6.1, 0.3, (0.9, 0.9), lambda: hut(sc))
    put(-2.0, 8.4, 0.35 + math.pi / 2, (1.5, 2.0), lambda: podium_temple(sc, w=1.1, d=1.6, pod=0.35, ncol=4, colh=0.85, porch=0.4, side=1))
    put(-0.3, 6.4, 0.35 + math.pi, (2.0, 2.8), lambda: villa(sc, 1.8, 1.1, 1.5, seed=2))
    put(-0.1, 9.1, 0.35, (2.0, 2.8), lambda: villa(sc, 1.8, 1.1, 1.5, seed=5))
    for (x, z) in ((1.8, 6.4), (3.3, 9.4), (1.0, 8.4), (4.2, 7.2)):
        with sc.at((x, 1.15, z)): bush(sc, 0.25)
    for (x, z) in ((2.6, 7.8), (0.6, 7.3)):
        with sc.at((x, 1.15, z)): cypress(sc, 1.6)
    res.rect(2.9, 7.9, 3.6, 3.0, 0.35, 0.2)           # site of the imperial palace
    # the Circus Maximus
    put(-3.4, 12.0, -0.83, (12.4, 4.6, 0.2), lambda: circus(sc, L=11.0, W=2.4))
    # the Aventine: Diana's temple and houses
    put(-8.0, 16.8, -0.3, (1.6, 2.4), lambda: podium_temple(sc, w=1.4, d=1.9, pod=0.35, ncol=6, colh=0.95, porch=0.4, side=1))
    # Forum Boarium and the river port
    put(-12.2, 4.6, 0.0, (1.5, 1.5), lambda: round_temple(sc, r=0.5, colh=0.9, ncol=12, roofc='#c98a4a'))
    put(-12.7, 2.6, math.pi / 2 + 0.2, (1.4, 2.0), lambda: podium_temple(sc, w=1.0, d=1.6, pod=0.35, ncol=4, colh=0.8, cap='ion', porch=0.35, side=1))
    with sc.at((ISLE_T[0], 0.0, ISLE_T[1]), yaw=0.38):
        res.rect(ISLE_T[0], ISLE_T[1], 1.4, 3.4, 0.38, 0.0)
        with sc.at((0, 0, -0.3)): podium_temple(sc, w=0.8, d=1.1, pod=0.2, ncol=4, colh=0.6, porch=0.35, side=1)
        with sc.at((0, 0, 1.0)): statue_on_column(sc, h=0.8)
    put(-12.6, 12.4, 0.08, (1.0, 4.4), lambda: [insula(sc, w=0.9, d=1.3, floors=1, seed=7, col='#d9b48a') for _ in [0]] and None)
    with sc.at((-12.6, 0, 10.9), yaw=0.08): insula(sc, w=0.9, d=1.3, floors=1, seed=3, col='#d6ad82')
    with sc.at((-12.6, 0, 13.9), yaw=0.08): insula(sc, w=0.9, d=1.3, floors=1, seed=11, col='#dcb991')
    for i, (x, z) in enumerate(((-13.6, 10.4), (-13.6, 12.0), (-13.6, 13.5), (-13.0, 9.0))):
        with sc.at((x, 0, z)): amph_stack(sc, 5, seed=i)
    res.rect(-13.3, 11.5, 0.6, 5.0, 0.0, 0.1)
    # boats on the Tiber
    for (x, z, yaw, sail) in ((-15.0, 9.4, 0.05, True), (-15.6, 13.0, -0.1, False), (-16.6, -7.4, 0.35, True), (-14.5, 0.0, 0.6, False)):
        with sc.at((x, -0.16, z), yaw=yaw): boat(sc, 1.2, sail=sail)
    # temples of the Largo Argentina
    for i in range(4):
        put(-11.6 + i * 1.05, -2.6, math.pi, (0.95, 1.4), lambda i=i: podium_temple(sc, w=0.8, d=1.1, pod=0.25, ncol=4, colh=0.65, porch=0.35, side=1) if i != 1 else round_temple(sc, r=0.38, colh=0.65, ncol=10))
    # the Servian Wall across the Esquiline, with the Porta Esquilina
    W1 = [(-6.6, -11.6), (-2.0, -13.4), (3.0, -13.2)]; W2 = [(4.6, -12.6), (8.6, -10.0), (12.0, -6.2), (13.6, -1.0)]
    for pts in (W1, W2):
        for a, b in zip(pts[:-1], pts[1:]): wall_seg(sc, a, b, h=0.85, t=0.34); res.rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.5, math.hypot(b[0] - a[0], b[1] - a[1]), math.atan2(b[0] - a[0], b[1] - a[1]), 0.2)
        for p in pts: tower(sc, p[0], p[1], 0.55, 1.15); res.rect(p[0], p[1], 0.6, 0.6, 0, 0.2)
    # the Aqua Marcia, coming in from the hills
    aqueduct(sc, (14.1, 2.9), (11.6, -1.4), h=1.55, span=0.62); aqueduct(sc, (11.6, -1.4), (9.2, -5.0), h=1.55, span=0.62)
    res.rect(12.85, 0.75, 0.5, 5.0, math.atan2(-2.5, -4.3), 0.25); res.rect(10.4, -3.2, 0.5, 4.4, math.atan2(-2.4, -3.6), 0.25)
    # Colosseum valley before 80 CE: gardens with a pond (from 64 CE Nero's lake stood here)
    with sc.at((9.5, 0, 0.5)):
        with sc.group(k=0.02): sc.ccone((0, -0.06, 0), (0, 0.06, 0), 2.0, 2.0, TRAV, rr=0.03, squash=(1, 1, 0.75))
        with sc.group(): sc.ccone((0, -0.04, 0), (0, 0.04, 0), 1.85, 1.85, '#6aa0aa', rr=0.02, squash=(1, 1, 0.75), kind=5)
    res.rect(9.5, 0.5, 7.2, 6.0, 0.0, 0.2)
    # reserve the sites of later buildings
    for (x, z, w, d, yaw) in OVERLAY_SITES: res.rect(x, z, w, d, yaw, 0.15)
    for (nm, kind, pts) in STREETS2D:
        w_ = {'via': 0.95, 'vicus': 0.72, 'semita': 0.4}[kind]
        for a, b in zip(pts[:-1], pts[1:]): res.rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, w_, math.hypot(b[0] - a[0], b[1] - a[1]) + 0.2, math.atan2(b[0] - a[0], b[1] - a[1]), 0.05)
    for road in ([] if STREETS2D else ROADS):
        for a, b in zip(road[:-1], road[1:]): res.rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.75, math.hypot(b[0] - a[0], b[1] - a[1]) + 0.4, math.atan2(b[0] - a[0], b[1] - a[1]), 0.05)
    res.rect(0, 0, 8.8, 3.5, 0, 0.0)
    for (a, b, *_r) in RAMPS: res.rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.2, math.hypot(b[0] - a[0], b[1] - a[1]) + 1.0, math.atan2(b[0] - a[0], b[1] - a[1]), 0.1)

# sites kept clear in the base for buildings added later: (x, z, w, d, yaw)
OVERLAY_SITES = [(-12.6, -6.6, 5.0, 4.6, 0.0), (-9.3, -6.6, 2.8, 3.4, 0.0), (-1.9, -5.4, 2.8, 3.6, 0.0), (1.6, -6.8, 3.0, 3.8, 0.0), (-8.6, -9.6, 3.4, 4.6, 0.0),
                 (6.4, 0.9, 1.6, 0.8, 0.0), (-3.6, -9.2, 4.6, 3.6, 0.0), (6.9, -1.0, 4.0, 2.4, 0.0), (-3.2, -1.6, 1.2, 1.6, 0.0), (5.4, -3.9, 2.8, 1.9, 0.0),
                 (8.6, 4.2, 1.6, 0.8, 0.0), (9.6, 9.0, 3.4, 1.8, 0.4), (-5.6, -12.4, 2.8, 2.8, 0.0), (-6.8, -6.6, 0.8, 0.8, 0.0)]

# ------------------------------------------------------------------ houses, trees and fields to fill the rest
def zone(x, z, h):
    if -16.5 < x < -7.6 and -12.5 < z < -1.6: return 'campus'
    if x < -16.0: return 'trans'
    if h and h > 0: return 'hill'
    if z < -12.6 or (x > 11.5 and z < 1) or (z > 18.5): return 'out'
    return 'town'

def fill(sc, res, seed=7):
    rnd = np.random.default_rng(seed); placed = []; n = 0
    for gx in np.arange(CX - R, CX + R, 1.1):
        for gz in np.arange(CZ - R, CZ + R, 1.0):
            x, z = gx + rnd.normal(0, 0.18), gz + rnd.normal(0, 0.18)
            if math.hypot(x - CX, z - CZ) > R - 1.0 or river_d(x, z) < TW + 0.8: continue
            if (x - ISLE_T[0]) ** 2 + (z - ISLE_T[1]) ** 2 < 6: continue
            h = hill_h(x, z, 0.3)
            if h is None: continue
            zn = zone(x, z, h); r = rnd.random()
            def tree_here():
                if res.free(x, z, 0.6, 0.6, 0, 0.05):
                    with sc.at((x + rnd.normal(0, 0.2), h, z + rnd.normal(0, 0.2))):
                        q = rnd.random()
                        (pine(sc, 1.4 + rnd.random() * 0.6, seed=n) if q < 0.4 else cypress_t(sc, 1.4 + rnd.random() * 0.6) if q < 0.65 else tree(sc, 1.0 + rnd.random() * 0.4, seed=n))
                    res.rect(x, z, 0.55, 0.55, 0, 0.12)
            if zn == 'campus':
                if r < 0.3: tree_here()
                elif r < 0.38 and res.free(x, z, 1.0, 1.0, 0, 0.05):
                    with sc.at((x, h, z)): flowers(sc, 0.9, 0.9, 10, seed=n + int(x * 7))
                continue
            if zn == 'out':
                if r < 0.3 and res.free(x, z, 1.2, 1.2, 0, 0.05):
                    for k in range(3):
                        with sc.at((x + (k - 1) * 0.6, h, z + (k % 2) * 0.4)): olive_tree(sc, 0.9 + rnd.random() * 0.2, seed=n + k)
                    res.rect(x, z, 1.6, 1.0, 0, 0.1); n += 1
                elif r < 0.55: tree_here()
                elif r < 0.62:
                    with sc.at((x, h, z)): bush(sc, 0.2 + rnd.random() * 0.1)
                continue
            if zn == 'trans' and r < 0.35: tree_here(); continue
            if zn == 'hill' and r < 0.3: tree_here(); continue
            sd_, sdist = street_dir(x, z) if STREETS2D else (None, 99)
            yaw = (math.atan2(sd_[0], sd_[1]) + rnd.integers(0, 4) * math.pi / 2 + rnd.normal(0, 0.02)) if sd_ else 0.2 + (rnd.integers(0, 4) * math.pi / 2)
            if zn == 'town' and STREETS2D and r < 0.22: tree_here(); continue      # gardens and courtyards behind the street fronts
            opts = []
            if zn == 'town': opts = [('ins', 1.2 + rnd.random() * 0.5, 1.0 + rnd.random() * 0.3, int(rnd.integers(2, 5))), ('ins', 1.0, 0.9, int(rnd.integers(2, 4))), ('dom', 1.5, 1.2, 0), ('ins', 0.8, 0.8, 2)]
            else: opts = [('vil', 1.8, 2.8, 0), ('dom', 1.6 + rnd.random() * 0.3, 1.3, 0), ('dom', 1.3, 1.1, 0), ('ins', 0.9, 0.85, 2)]
            if zn == 'town' and r < 0.25: opts = [opts[2]] + opts
            if zn == 'town' and r > 0.85: opts = [('vil', 1.7, 2.7, 0)] + opts
            for (kind, w, d, fl) in opts:
                if not res.free(x, z, w, d, yaw, 0.04): continue
                ok = all(hill_h(x + sx * w / 2, z + sz * d / 2, 0.3) == h for sx in (-1, 1) for sz in (-1, 1))
                if not ok: continue
                res.rect(x, z, w, d, yaw, 0.2); n += 1
                with sc.at((x, h, z), yaw=yaw):
                    if kind == 'ins': insula(sc, w, d, fl, seed=n)
                    elif kind == 'vil': villa(sc, w, 1.2, 1.5, seed=n)
                    else: domus(sc, w, d, seed=n)
                placed.append((x, z)); break
            else:
                if r < 0.4: tree_here()
    return placed

# ------------------------------------------------------------------ street-first city: houses line the streets and face them
HALFW = {'via': 0.47, 'vicus': 0.35, 'semita': 0.2}
def street_frontage(sc, res, seed=11):
    rnd = np.random.default_rng(seed); n = 1000; placed = []
    for (nm, kind, pts) in STREETS2D:
        if kind == 'semita': continue
        P_ = np.array(pts, float); seg = np.hypot(*(P_[1:] - P_[:-1]).T); cum = np.concatenate([[0], np.cumsum(seg)]); tot = cum[-1]
        at = lambda d: (np.interp(d, cum, P_[:, 0]), np.interp(d, cum, P_[:, 1]))
        for side in (1, -1):
            d0 = 0.35 + rnd.random() * 0.3
            while d0 < tot - 0.6:
                x_, z_ = at(d0 + 0.6); zn = zone(x_, z_, hill_h(x_, z_, 0.3))
                if zn not in ('town', 'hill') and not (zn == 'campus' and kind == 'via'): d0 += 0.5; continue
                if kind == 'via' and zn in ('town', 'campus'): kd, w, dd, fl = ('ins', 0.95 + rnd.random() * 0.6, 0.9 + rnd.random() * 0.35, int(rnd.integers(2, 5)))
                elif zn == 'hill' and rnd.random() < 0.55: kd, w, dd, fl = ('dom', 1.35 + rnd.random() * 0.3, 1.15, 0)
                else: kd, w, dd, fl = ('ins', 0.8 + rnd.random() * 0.5, 0.8 + rnd.random() * 0.3, int(rnd.integers(2, 4)))
                a_, b_ = np.array(at(d0)), np.array(at(d0 + w)); u = b_ - a_; L = np.linalg.norm(u)
                if L < w * 0.93: d0 += 0.3; continue            # too sharp a bend for a straight house front
                u /= L; nrm = np.array((-u[1], u[0])) * side; off = HALFW[kind] + 0.2 + dd / 2
                c_ = (a_ + b_) / 2 + nrm * off; yaw = math.atan2(-nrm[0], -nrm[1])
                h = hill_h(c_[0], c_[1], 0.3)
                ok = h is not None and river_d(c_[0], c_[1]) > TW + 0.9 and res.free(c_[0], c_[1], w, dd, yaw, 0.0)
                if ok: ok = all(hill_h(c_[0] + sx * w / 2 * math.cos(yaw) + sz * dd / 2 * math.sin(yaw), c_[1] - sx * w / 2 * math.sin(yaw) + sz * dd / 2 * math.cos(yaw), 0.3) == h for sx in (-1, 1) for sz in (-1, 1))
                if not ok: d0 += 0.25; continue
                res.rect(c_[0], c_[1], w, dd, yaw, 0.05); n += 1
                with sc.at((c_[0], h, c_[1]), yaw=yaw):
                    if kd == 'ins': insula(sc, w, dd, fl, seed=n)
                    else: domus(sc, w, dd, seed=n)
                placed.append((c_[0], c_[1])); d0 += w + 0.05 + rnd.random() * 0.12
                if rnd.random() < 0.07: d0 += 0.5                   # now and then a gap: an alley into the block
    return placed

def street_dir(x, z):
    best, bd = None, 1e9
    for (nm, kind, pts) in STREETS2D:
        for a, b in zip(pts[:-1], pts[1:]):
            vx, vz = b[0] - a[0], b[1] - a[1]; t = max(0.0, min(1.0, ((x - a[0]) * vx + (z - a[1]) * vz) / (vx * vx + vz * vz + 1e-9))); d = math.hypot(x - a[0] - vx * t, z - a[1] - vz * t)
            if d < bd: bd, best = d, (vx, vz)
    return best, bd

BOUNDS = (CX - R - 2, -3.2, CZ - R - 2, CX + R + 2, 7.5, CZ + R + 2)
def build_base(water=True, houses=True):
    sc = Scene(); sc.bounds = BOUNDS; res = Res()
    terrain(sc, water)
    landmarks(sc, res)
    for (x, z) in STORY_SPOTS: res.rect(x, z, 0.9, 0.9, 0, 0.0)
    # keep the old walking routes from the Forum to every hub, spot and the way home clear of new houses
    _cp = '/home/claude/roman/assets/web3d/corridors.json'
    if _os.path.exists(_cp):
        for pl in _json.load(open(_cp)):
            for a, b in zip(pl[:-1], pl[1:]): res.rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.75, math.hypot(b[0] - a[0], b[1] - a[1]) + 0.3, math.atan2(b[0] - a[0], b[1] - a[1]), 0.0)
    if houses: street_frontage(sc, res); fill(sc, res)
    return sc, res

# ------------------------------------------------------------------ overlays: buildings added later, with their years
def ov_pompey(sc):
    with sc.at((-13.0, 0, -6.6), yaw=math.pi / 2): theatre(sc, R=2.1)
    with sc.at((-9.6, 0, -6.6), yaw=math.pi / 2): portico_square(sc, w=3.2, d=2.6, colh=0.75, open_front=False, garden=True)
    for (x, z) in ((-10.2, -6.0), (-9.0, -7.2), (-10.2, -7.2), (-9.0, -6.0)):
        with sc.at((x, 0, z)): tree(sc, 0.9, seed=int(x * 7 + z))
def ov_caesar(sc):
    with sc.at((-1.9, 0, -5.4), yaw=0.0): portico_square(sc, w=2.4, d=3.4, colh=0.75, open_front=True, garden=False)
    with sc.at((-1.9, 0, -6.6), yaw=0.0): podium_temple(sc, w=1.2, d=1.4, pod=0.4, ncol=6, colh=0.85, porch=0.45, side=1)
def ov_augustus(sc):
    with sc.at((1.6, 0, -6.6), yaw=0.0): portico_square(sc, w=2.8, d=3.4, colh=0.85, open_front=True, garden=False)
    with sc.at((1.6, 0, -7.6), yaw=0.0): podium_temple(sc, w=1.6, d=1.6, pod=0.5, ncol=8, colh=1.15, porch=0.45, side=1)
    with sc.group(k=0.0): sc.box((1.6, 1.0, -8.55), (1.6, 1.0, 0.12), TUFA, rr=0.03)
def ov_agrippa(sc):
    with sc.at((-8.6, 0, -9.6), yaw=0.0): podium_temple(sc, w=2.2, d=2.0, pod=0.3, ncol=8, colh=1.15, porch=0.4, side=1, roofc=BRONZE)
def ov_pantheon(sc):
    with sc.at((-8.6, 0, -8.9), yaw=math.pi): pantheon(sc, R=1.3)
def ov_colosseum(sc):
    with sc.at((9.5, 0, 0.5)): colosseum(sc, A=3.2, B=2.65, h=2.2)
    with sc.at((7.4, 0, 3.0)):
        with sc.group(k=0.02): sc.ccone((0, 0, 0), (0, 0.7, 0), 0.22, 0.12, TRAV, rr=0.03)
def ov_titus(sc):
    with sc.at((6.4, 0, 0.9), yaw=math.pi / 2): arch(sc, w=1.2, d=0.55, h=1.25)
def ov_trajan(sc):
    with sc.at((-3.6, 0, -8.8), yaw=0.0): portico_square(sc, w=4.2, d=2.2, colh=0.8, open_front=True, garden=False)
    with sc.at((-3.6, 0, -10.3), yaw=0.0): basilica(sc, w=4.2, d=1.2, h=0.8, bays=9)
    with sc.at((-3.6, 0, -11.3)): statue_on_column(sc, h=2.6)
def ov_venus(sc):
    with sc.at((6.9, 0, -1.0), yaw=math.pi / 2): podium_temple(sc, w=2.0, d=3.6, pod=0.35, ncol=8, colh=1.2, porch=0.25, side=1, peri=True)
def ov_palace(sc):
    with sc.at((2.9, 1.15, 7.9), yaw=0.35):
        with sc.group(k=0.0):
            sc.box((0, 0.7, 0), (1.7, 0.7, 1.4), '#e9d6b4', rr=0.04)
            sc.box((0, 0.75, 0), (0.85, 0.9, 0.7), HOLE, rr=0.03, op=1, k=0.03)
            for x in np.linspace(-1.4, 1.4, 8): sc.box((x, 0.95, 1.4), (0.07, 0.15, 0.05), HOLE, rr=0.02, op=1, k=0.01)
        with sc.group(): sc.box((0, 0.05, 0), (0.8, 0.04, 0.66), '#9fb06a', rr=0.02)
        with sc.at((0, 0.08, 0)):
            for (x, z) in ((-0.5, -0.3), (0.5, 0.3)):
                with sc.at((x, 0, z)): bush(sc, 0.18)
            with sc.group(): sc.cyl((0, 0.05, 0), 0.25, 0.04, '#6aa0aa', rr=0.02, kind=5)
        for sg in (-1, 1):
            with sc.at((sg * 1.27, 0, 0)): roof(sc, 0.86, 2.8, 1.4, 0.2, ROOF, eave=0.06) if False else None
        with sc.at((0, 0, -1.05), yaw=0): roof(sc, 3.4, 0.7, 1.4, 0.18, ROOF, eave=0.06)
        with sc.at((0, 0, 1.05), yaw=0): roof(sc, 3.4, 0.7, 1.4, 0.18, ROOF, eave=0.06)
        for sg in (-1, 1):
            with sc.at((sg * 1.27, 0, 0), yaw=math.pi / 2): roof(sc, 1.4, 0.86, 1.4, 0.2, ROOF, eave=0.06)
        for x in np.linspace(-1.5, 1.5, 9): column(sc, x, 1.55, 0.0, 0.8, 0.05, MARBLE, 'cor')
        with sc.group(k=0.0): sc.box((0, 0.86, 1.55), (1.62, 0.06, 0.16), MARBLE, rr=0.02)
def ov_severus(sc):
    with sc.at((-3.2, 0, -1.6), yaw=math.pi / 2): arch(sc, w=1.4, d=0.6, h=1.35, three=True)
def ov_maxentius(sc):
    with sc.at((5.4, 0, -3.9), yaw=0.0):
        with sc.group(k=0.0):
            sc.box((0, 0.9, 0), (1.35, 0.9, 0.85), BRICK, rr=0.03)
            arcade_face(sc, 2.7, 1.8, 0.0, 0.85, 3, 0.62, 1.4, depth=0.45, k=0.03)
            sc.box((0, 1.95, 0), (0.9, 0.3, 0.6), BRICK, rr=0.03)
        with sc.at((0, 0, 0), yaw=math.pi / 2): roof(sc, 1.2, 1.8, 2.25, 0.22, ROOF, eave=0.05)
def ov_constantine(sc):
    with sc.at((8.6, 0, 4.2), yaw=0.0): arch(sc, w=1.5, d=0.6, h=1.35, three=True)
def ov_lateran(sc):
    with sc.at((9.6, 0.7, 9.0), yaw=0.4):
        with sc.group(k=0.0):
            sc.box((0, 0.6, 0), (1.5, 0.6, 0.75), '#e4cfa8', rr=0.03); sc.box((0, 1.25, 0), (1.5, 0.2, 0.42), '#e4cfa8', rr=0.03)
            sc.cyl((-1.5, 0.6, 0), 0.5, 0.6, '#e4cfa8', rr=0.03, clip=((1, 0, 0), 0.0))
            for x in np.linspace(-1.2, 1.2, 7): sc.box((x, 1.3, 0.42), (0.05, 0.1, 0.05), HOLE, rr=0.02, op=1, k=0.01)
        with sc.at((0, 0, 0)): roof(sc, 3.0, 0.84, 1.45, 0.2, ROOF, eave=0.05)
        for sg in (-1, 1):
            with sc.group(k=0.0): sc.box((0, 1.22, sg * 0.6), (1.55, 0.03, 0.2), ROOF, rr=0.01, pitch=sg * 0.35)
        with sc.at((1.75, 0, 0), yaw=math.pi / 2): podium_temple(sc, w=1.4, d=0.4, pod=0.05, ncol=4, colh=0.75, porch=0.9, side=0) if False else None
def ov_mausoleum(sc):
    with sc.at((-5.6, 0, -12.4)):
        with sc.group(k=0.05):
            sc.cyl((0, 0.35, 0), 1.25, 0.35, TRAV, rr=0.03); sc.ccone((0, 0.7, 0), (0, 1.25, 0), 1.05, 0.5, '#7f9a57', rr=0.1, kind=3)
            sc.cyl((0, 1.4, 0), 0.32, 0.25, TRAV, rr=0.02)
        with sc.group(k=0.03): sc.ell((0, 1.85, 0), (0.08, 0.2, 0.08), BRONZE, kind=1)
        for i in range(8):
            a = i * math.pi / 4;
            with sc.at((math.cos(a) * 0.82, 0.95, math.sin(a) * 0.82)): cypress(sc, 0.8)
def ov_marcuscol(sc):
    with sc.at((-6.8, 0, -6.6)): statue_on_column(sc, h=2.2)

# id, first year, last year, builder, label
OVERLAYS = [
    ('pompey', -55, 9999, ov_pompey, 'Theatre of Pompey'), ('caesar', -46, 9999, ov_caesar, 'Forum of Caesar'), ('mausoleum', -28, 9999, ov_mausoleum, 'Mausoleum of Augustus'),
    ('agrippa', -25, 125, ov_agrippa, "Agrippa's Pantheon"), ('augustus', -2, 9999, ov_augustus, 'Forum of Augustus'), ('colosseum', 80, 9999, ov_colosseum, 'Colosseum'),
    ('titus', 81, 9999, ov_titus, 'Arch of Titus'), ('palace', 92, 9999, ov_palace, 'Palace of the emperors'), ('trajan', 112, 9999, ov_trajan, "Trajan's Forum and Column"),
    ('pantheon', 126, 9999, ov_pantheon, 'Pantheon'), ('venus', 135, 9999, ov_venus, 'Temple of Venus and Rome'), ('marcuscol', 193, 9999, ov_marcuscol, 'Column of Marcus Aurelius'),
    ('severus', 203, 9999, ov_severus, 'Arch of Septimius Severus'), ('maxentius', 312, 9999, ov_maxentius, 'Basilica of Maxentius'), ('constantine', 315, 9999, ov_constantine, 'Arch of Constantine'),
    ('lateran', 324, 9999, ov_lateran, 'Lateran basilica'),
]
