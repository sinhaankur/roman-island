# ground3d.py: the city floor for the 3D world, painted from the plan: grass, beaten earth, hills,
# Roman streets (basalt with raised pavements), footpaths, the Forum paving, the Tiber, and soft contact shade around every building.
import numpy as np, cv2, math, json, rome
from skimage.graph import route_through_array
import os as _os0
D = np.load(_os0.environ.get('GM', '/home/claude/roman/assets/out/ground_maps.npz')); HT, HF = D['ht'], D['hf']
NH, HALF, CX, CZ = 1024, 20.5, rome.CX, rome.CZ
N = 2048; S = N / (2 * HALF)                       # texture pixels per unit
def P(x, z, n=N): return ((x - CX + HALF) / (2 * HALF) * n, (z - CZ + HALF) / (2 * HALF) * n)
rng = np.random.default_rng(7)
up = lambda a: cv2.resize(a.astype(np.float32), (N, N), interpolation=cv2.INTER_LINEAR)
ht = HT.copy(); ht[ht < -50] = -2.6; htN = up(ht)
bld = ((HF - HT) > 0.22) & (HT > -50); bldN = up(bld) > 0.5
_r, _g, _b = [D['rgb'][..., i].astype(np.int32) for i in range(3)]
tree = bld & (_g > _r + 6) & (_g > _b + 6)                  # trees: green from above
house = bld & ~tree
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X = xx / S - HALF + CX; Zc = yy / S - HALF + CZ
inside = np.hypot(X - CX, Zc - CZ) < rome.R
# ------------------------------------------------------------------ the river, measured from its centre line
def seg_dist(pts):
    d = np.full((N, N), 1e9, np.float32)
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        vx, vz = bx - ax, bz - az; t = np.clip(((X - ax) * vx + (Zc - az) * vz) / (vx * vx + vz * vz + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(X - ax - vx * t, Zc - az - vz * t))
    return d
rd = seg_dist(rome.TIBER); isle = (((X - rome.ISLE_T[0]) * math.cos(0.38) - (Zc - rome.ISLE_T[1]) * math.sin(0.38)) / 1.9) ** 2 + (((X - rome.ISLE_T[0]) * math.sin(0.38) + (Zc - rome.ISLE_T[1]) * math.cos(0.38)) / 2.4) ** 2
water = ((rd < rome.TW) | (isle < 1.0)) & inside
# ------------------------------------------------------------------ streets: routed between waypoints across open ground
G = 512; gs = G / (2 * HALF)
def g(x, z): p = P(x, z, G); return (int(round(p[1])), int(round(p[0])))
bG = cv2.resize(bld.astype(np.uint8), (G, G), interpolation=cv2.INTER_NEAREST); bG = cv2.dilate(bG, np.ones((3, 3), np.uint8))
hG = cv2.resize(ht, (G, G)); gy_, gx_ = np.gradient(hG * gs); slope = np.hypot(gx_, gy_)
yyG, xxG = np.mgrid[0:G, 0:G]; XG = xxG / gs - HALF + CX; ZG = yyG / gs - HALF + CZ
rG = np.ones((G, G), np.float32) * 1e9
for (ax, az), (bx, bz) in zip(rome.TIBER[:-1], rome.TIBER[1:]):
    vx, vz = bx - ax, bz - az; t = np.clip(((XG - ax) * vx + (ZG - az) * vz) / (vx * vx + vz * vz), 0, 1); rG = np.minimum(rG, np.hypot(XG - ax - vx * t, ZG - az - vz * t))
cost = 1.0 + slope * 6.0
cost[bG > 0] = 400.0; cost[rG < rome.TW + 0.1] = 400.0; cost[np.hypot(XG - CX, ZG - CZ) > rome.R - 0.6] = 400.0
for (a, b) in rome.BRIDGES:                                  # bridges are the only way over the water
    p, q = g(*a), g(*b); n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]))) * 2 + 2
    for t in np.linspace(-0.25, 1.25, n): r_, c_ = int(round(p[0] + (q[0] - p[0]) * t)), int(round(p[1] + (q[1] - p[1]) * t)); cost[max(r_ - 2, 0):r_ + 3, max(c_ - 2, 0):c_ + 3] = 0.6
for road in rome.ROADS:                                      # the streets the city already has are cheap to follow
    for a, b in zip(road[:-1], road[1:]): cv2.line(cost, (g(*a)[1], g(*a)[0]), (g(*b)[1], g(*b)[0]), 0.5, 5)
def route(pts):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        path, _ = route_through_array(cost, g(*a), g(*b), fully_connected=True, geometric=True); out += path if not out else path[1:]
    pl = np.array([(c / gs - HALF + CX, r / gs - HALF + CZ) for (r, c) in out])
    for _ in range(3):                                       # smooth: Chaikin corner cutting
        q = [pl[0]]
        for i in range(len(pl) - 1): q += [0.75 * pl[i] + 0.25 * pl[i + 1], 0.25 * pl[i] + 0.75 * pl[i + 1]]
        q.append(pl[-1]); pl = np.array(q)
    return pl
# name, kind (via = basalt street with pavements, vicus = narrower basalt, semita = earth footpath), waypoints
STREETS = [
 ('Sacra Via', 'via', [(-2.6, 1.1), (1.1, 0.8), (4.2, 0.4), (6.4, 0.4), (8.9, 2.2)]),
 ('Via Labicana', 'via', [(8.9, 2.2), (12.0, 1.4), (15.4, 0.2)]),
 ('Clivus Scauri', 'vicus', [(8.9, 2.2), (9.0, 7.7), (5.6, 9.8), (5.8, 12.9), (6.0, 15.2)]),
 ('Via Appia', 'via', [(6.0, 15.2), (8.9, 15.5), (10.1, 16.5)]),
 ('Vicus Iugarius', 'vicus', [(-2.6, 1.1), (-4.6, 2.8), (-8.0, 5.6), (-11.5, 6.4), (-13.4, 7.4)]),
 ('Vicus Tuscus', 'vicus', [(-4.6, 2.8), (-4.4, 5.4), (-4.0, 7.5)]),
 ('Via Ostiensis', 'via', [(-11.6, 7.0), (-12.2, 10.5), (-12.6, 13.5), (-11.6, 17.2), (-10.6, 19.8)]),
 ('Via Lata', 'via', [(-4.6, -1.6), (-6.0, -4.0), (-8.0, -6.6), (-9.6, -9.0), (-10.8, -11.0)]),
 ('Argiletum', 'via', [(0.6, -1.4), (0.8, -4.0), (2.6, -8.5), (4.0, -11.8)]),
 ('Clivus Suburanus', 'vicus', [(4.4, 0.4), (6.0, -3.0), (9.5, -7.8)]),
 ('Vicus ad Campum', 'vicus', [(-6.0, -4.0), (-10.3, -4.0), (-12.9, -4.0), (-14.9, -2.4)]),
 ('Clivus Palatinus', 'vicus', [(4.4, 0.6), (4.0, 3.0), (4.0, 5.1), (2.4, 6.6)]),
 ('Velabrum', 'vicus', [(-8.6, 6.4), (-6.2, 7.0), (-4.0, 7.5)]),
 ('Circus, south side', 'vicus', [(-8.2, 10.2), (-5.2, 14.0), (-2.4, 17.2)]),
 ('Clivus Publicius', 'semita', [(-9.0, 9.6), (-8.2, 14.0), (-7.4, 17.0)]),
 ('Via Aurelia', 'semita', [(-15.8, 7.7), (-18.0, 7.0), (-19.6, 5.2), (-20.0, 2.0), (-19.2, -1.2)]),
 ('Janiculum path', 'semita', [(-15.9, 11.4), (-18.2, 12.2), (-20.2, 13.0)]),
 ('Caelian path', 'semita', [(9.0, 7.7), (9.4, 10.6), (11.6, 12.4)]),
 ('Esquiline path', 'semita', [(6.0, -3.0), (9.0, -3.2), (12.4, -4.8)]),
 ('Subura lanes', 'semita', [(2.6, -8.5), (5.6, -9.6), (8.6, -9.0)]),
 ('Campus path', 'semita', [(-8.0, -6.6), (-11.0, -8.6), (-13.0, -10.4)]),
 ('Capitol path', 'semita', [(-6.2, 1.4), (-8.4, 2.2), (-10.6, 1.8)]),
 ('Palatine path', 'semita', [(2.4, 6.6), (0.4, 8.4), (-1.4, 9.0)]),
]
# the Circus Maximus: the ring of stands, filled in, so no street runs across the arena
_n, _lab, _st, _ = cv2.connectedComponentsWithStats(house.astype(np.uint8), 8)
_cx_, _cz_ = [int(v) for v in P(-3.4, 12.0, NH)]
_best = max(range(1, _n), key=lambda k: _st[k, 4] if (_st[k, 0] <= _cx_ <= _st[k, 0] + _st[k, 2] and _st[k, 1] <= _cz_ <= _st[k, 1] + _st[k, 3]) else -1)
circ = np.zeros((NH, NH), np.uint8); _pts = cv2.findNonZero((_lab == _best).astype(np.uint8)); cv2.fillPoly(circ, [cv2.convexHull(_pts)], 1)
print('circus component', _st[_best])
def in_circus(x, z):
    c, r = int((x - CX + HALF) / (2 * HALF) * NH), int((z - CZ + HALF) / (2 * HALF) * NH); return 0 <= r < NH and 0 <= c < NH and circ[r, c] > 0
# obstacles on the routing grid: houses (not trees), the Circus, the river except at bridges, the island's edge
hoG = cv2.resize(house.astype(np.uint8), (G, G), interpolation=cv2.INTER_NEAREST)
obst = (hoG > 0) | (rG < rome.TW + 0.05) | (np.hypot(XG - CX, ZG - CZ) > rome.R - 0.5)
obst |= cv2.resize(circ, (G, G), interpolation=cv2.INTER_NEAREST) > 0
# the plots of buildings that come in later ages: no street may cross them, so nothing is ever built over a street
ovm = np.zeros((G, G), np.uint8)
for (x_, z_, w_, d_, yaw_) in rome.OVERLAY_SITES:
    c_, s_ = math.cos(yaw_), math.sin(yaw_); hw_, hd_ = w_ / 2 + 0.1, d_ / 2 + 0.1
    pts_ = [P(x_ + lx * c_ + lz * s_, z_ - lx * s_ + lz * c_, G) for lx, lz in ((-hw_, -hd_), (hw_, -hd_), (hw_, hd_), (-hw_, hd_))]
    cv2.fillPoly(ovm, [np.array(pts_, np.float32).astype(np.int32)], 1)
obst |= ovm > 0
bridge = np.zeros((G, G), np.uint8)
for (a, b) in rome.BRIDGES:
    p, q = g(*a), g(*b); v = np.array(q) - np.array(p); a2, b2 = np.array(p) - v * 0.4, np.array(q) + v * 0.4
    cv2.line(bridge, (int(a2[1]), int(a2[0])), (int(b2[1]), int(b2[0])), 1, 6)
obst &= bridge == 0
dist = cv2.distanceTransform((~obst).astype(np.uint8), cv2.DIST_L2, 5) / gs      # units to the nearest obstacle
cost = 1.0 + 25.0 * np.exp(-dist / 0.22) + slope * 4.0; cost[obst] = 1e4
def free(r, c, m): return 0 <= r < G and 0 <= c < G and dist[r, c] >= m
def snap(x, z, m):
    r0, c0 = g(x, z)
    for rad in range(0, 40):
        best = None
        for dr in range(-rad, rad + 1):
            for dc in range(-rad, rad + 1):
                if max(abs(dr), abs(dc)) != rad: continue
                if free(r0 + dr, c0 + dc, m): d_ = dr * dr + dc * dc; best = (d_, r0 + dr, c0 + dc) if best is None or d_ < best[0] else best
        if best: return best[1], best[2]
    return r0, c0
def clear(a, b, m):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for t in np.linspace(0, 1, n + 1):
        r, c = int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t))
        if not (0 <= r < G and 0 <= c < G) or dist[r, c] < m: return False
    return True
def route2(pts, m):
    cells = [snap(x, z, m) for (x, z) in pts]; path = []
    for a, b in zip(cells[:-1], cells[1:]):
        p, _ = route_through_array(cost, a, b, fully_connected=True, geometric=True); path += p if not path else p[1:]
    out = [path[0]]; i = 0                                    # pull the string: longest straight runs that stay clear
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not clear(path[i], path[j], m * 0.85): j -= 1
        out.append(path[j]); i = j
    pl = np.array([(c / gs - HALF + CX, r / gs - HALF + CZ) for (r, c) in out])
    q = [pl[0]]                                               # round the corners a little
    for k in range(1, len(pl) - 1):
        a, b, c = pl[k - 1], pl[k], pl[k + 1]; la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b); cut = min(0.35, la * 0.3, lc * 0.3)
        q += [b + (a - b) / (la + 1e-9) * cut, b, b + (c - b) / (lc + 1e-9) * cut] if cut > 0.05 else [b]
    q.append(pl[-1]); pl = np.array(q)
    seg = []
    for a, b in zip(pl[:-1], pl[1:]):
        n = max(2, int(np.linalg.norm(b - a) / 0.05)); seg += [tuple(a + (b - a) * t) for t in np.linspace(0, 1, n)][(1 if seg else 0):]
    return np.array(seg)
WID = dict(via=(0.33, 0.12), vicus=(0.24, 0.09), semita=(0.15, 0.0))
lines = []
import os
if os.environ.get('FIXED') and rome.STREETS2D:   # the streets are fixed now (the city was laid out along them): resample, do not re-route
    for (nm, kind, pts) in rome.STREETS2D:
        P_ = np.array(pts, float); seg = []
        for a, b in zip(P_[:-1], P_[1:]):
            n = max(2, int(np.linalg.norm(b - a) / 0.05)); seg += [tuple(a + (b - a) * t) for t in np.linspace(0, 1, n)][(1 if seg else 0):]
        lines.append((nm, kind, np.array(seg)))
else:
    for (nm, kind, pts) in STREETS:
        hw, pw = WID[kind]; lines.append((nm, kind, route2(pts, hw + pw)))
bD = cv2.dilate(house.astype(np.uint8), np.ones((3, 3), np.uint8))
def hit(x, z):
    c, r = int((x - CX + HALF) / (2 * HALF) * NH), int((z - CZ + HALF) / (2 * HALF) * NH)
    return (0 <= r < NH and 0 <= c < NH and bD[r, c]) or in_circus(x, z)
   # half width of the paving, pavement width
def mask_of(pl, hw):
    m = np.zeros((N, N), np.uint8); pts = np.array([P(x, z) for (x, z) in pl]) * 8
    cv2.polylines(m, [pts.astype(np.int32)], False, 255, max(1, int(round(hw * 2 * S))), cv2.LINE_AA, shift=3); return m.astype(np.float32) / 255
paveM = np.zeros((N, N), np.float32); walkM = np.zeros((N, N), np.float32); pathM = np.zeros((N, N), np.float32)
for (nm, kind, pl) in lines:
    hw, pw = WID[kind]
    if kind == 'semita': pathM = np.maximum(pathM, mask_of(pl, hw))
    else: walkM = np.maximum(walkM, mask_of(pl, hw + pw)); paveM = np.maximum(paveM, mask_of(pl, hw))
for M_ in (paveM, walkM, pathM): M_[water | ~inside] = 0
# ------------------------------------------------------------------ colours
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
def noise(scale, seed):
    r = np.random.default_rng(seed); n = r.random((int(N / scale) + 2, int(N / scale) + 2)).astype(np.float32); return cv2.resize(n, (N, N), interpolation=cv2.INTER_CUBIC)
n1, n2, n3 = noise(96, 1), noise(24, 2), noise(6, 3)
col = np.zeros((N, N, 3), np.float32)
grassA, grassB, grassC = hexc('#8fae58'), hexc('#7d9f4c'), hexc('#a3b766')
t = np.clip(n1 * 1.3 - 0.15, 0, 1)[..., None]; col[:] = grassA * (1 - t) + grassB * t
t2 = np.clip(n2 - 0.55, 0, 1)[..., None] * 1.6; col = col * (1 - t2) + grassC * t2
# beaten earth in the built-up core (the same ellipses the clay city uses)
earth = np.zeros((N, N), np.float32)
for (x, z, rx, rz, yaw) in ((1.0, -1.5, 9.0, 6.5, 0.3), (-9.5, 6.0, 4.5, 4.0, 0.0), (-11.8, 11.5, 2.0, 4.0, 0.0), (6.5, 3.5, 5.0, 4.0, 0.4), (-3.4, 12.0, 6.8, 3.0, -0.83)):
    c_, s_ = math.cos(yaw), math.sin(yaw); u = ((X - x) * c_ - (Zc - z) * s_) / rx; v = ((X - x) * s_ + (Zc - z) * c_) / rz; earth = np.maximum(earth, np.clip((1.0 - np.hypot(u, v)) * 4 + (n2 - 0.5) * 1.2, 0, 1))
houseN = cv2.resize(house.astype(np.uint8), (N, N), interpolation=cv2.INTER_NEAREST); yard = cv2.GaussianBlur(cv2.dilate(houseN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(0.9 * S), int(0.9 * S)))).astype(np.float32), (0, 0), 0.25 * S)
earth = np.maximum(earth, np.clip(yard * 1.3 + (n2 - 0.5) * 0.5, 0, 1) * np.where(htN < 0.35, 1.0, 0.75))
earthC = hexc('#c4ab7e') * (0.92 + 0.16 * n3[..., None])
col = col * (1 - earth[..., None] * 0.9) + earthC * earth[..., None] * 0.9
# hills: their slopes are a warmer, drier green
hs = np.clip((htN - 0.15) * 1.4, 0, 1)[..., None]; col = col * (1 - hs * 0.35) + hexc('#a6a35e') * hs * 0.35
# the Forum: travertine slabs
fz = (np.abs(X) < 4.4) & (np.abs(Zc) < 1.75); trav = hexc('#e2d6bc') * (0.94 + 0.1 * n3[..., None])
slab = ((np.mod(X + 4.4, 0.42) < 0.02) | (np.mod(Zc + 1.75, 0.3) < 0.02)) & fz
col[fz] = trav[fz]; col[slab] *= 0.93
# streets: polygonal basalt (each stone its own shade) inside raised travertine pavements
pts = np.zeros((N, N), np.uint8); k = int(N * N / (0.11 * S) ** 2); ys, xs = rng.integers(0, N, k), rng.integers(0, N, k); pts[ys, xs] = 1
dist, lab = cv2.distanceTransformWithLabels(1 - pts, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
shade = rng.random(lab.max() + 1).astype(np.float32)[lab]
edge = (cv2.Laplacian(lab.astype(np.float32), cv2.CV_32F) != 0).astype(np.float32); edge = cv2.GaussianBlur(edge, (3, 3), 0.6)
basalt = hexc('#5d646b')[None, None, :] * (0.82 + 0.32 * shade[..., None]); basalt = basalt * (1 - edge[..., None] * 0.55) + hexc('#a39d90') * edge[..., None] * 0.55
side = np.clip(walkM - paveM, 0, 1)[..., None]; col = col * (1 - side) + trav * side
curb = np.clip(cv2.GaussianBlur(walkM, (0, 0), 1.0) - walkM, 0, 1)[..., None] + np.clip(cv2.GaussianBlur(paveM, (0, 0), 1.0) - paveM, 0, 1)[..., None]
col = col * (1 - curb * 0.5)
pm = paveM[..., None]; col = col * (1 - pm) + basalt * pm
path = pathM[..., None]; pathC = hexc('#cdb689') * (0.9 + 0.18 * n3[..., None]); col = col * (1 - path * 0.92) + pathC * path * 0.92
# the Tiber: green-brown water, darker in the channel, with stone banks
wd = np.clip(1 - rd / rome.TW, 0, 1); wC = hexc('#5f8f8a') * (1 - 0.25 * wd[..., None]) + hexc('#4a7570') * 0.25 * wd[..., None]
rip = (np.sin(Zc * 9 + n2 * 6) > 0.93)[..., None] * 0.12; wC = wC * (1 + rip)
bank = ((rd >= rome.TW) & (rd < rome.TW + 0.22) & inside)[..., None]; col = np.where(bank, hexc('#b8aa8c') * (0.9 + 0.15 * n3[..., None]), col)
col = np.where(water[..., None], wC, col)
# light from the north-west across the terrain, then shade where walls meet the ground
gy, gx = np.gradient(cv2.GaussianBlur(htN, (0, 0), 3) * S); nl = np.clip(1 + (-gx * 0.6 - gy * 0.6) * 0.06, 0.7, 1.25); col *= nl[..., None]
bm = bldN.astype(np.float32); ao = cv2.GaussianBlur(bm, (0, 0), 0.07 * S); ao2 = cv2.GaussianBlur(bm, (0, 0), 0.22 * S)
col *= (1 - np.clip(ao * 0.38 + ao2 * 0.12, 0, 0.45))[..., None]
col[~inside] = (150, 110, 70)
col = np.clip(col, 0, 255).astype(np.uint8)
cv2.imwrite('/home/claude/roman/assets/web3d/rome-ground.jpg', cv2.cvtColor(col, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 84])
# street names for signs in the game, and the lines for the nav grid
EN = {'Sacra Via': 'the Sacred Way', 'Via Labicana': 'the road east to Labici', 'Clivus Scauri': 'the slope of Scaurus', 'Via Appia': 'the Appian Way, to Capua', 'Vicus Iugarius': 'the street of the yoke-makers',
      'Vicus Tuscus': 'the Etruscan street', 'Via Ostiensis': 'the road to Ostia and the sea', 'Via Lata': 'the Broad Way, north', 'Argiletum': 'the street of booksellers', 'Clivus Suburanus': 'the slope up through the Subura',
      'Clivus Palatinus': 'the slope up the Palatine', 'Velabrum': 'the low ground by the river', 'Clivus Publicius': 'the slope up the Aventine', 'Via Aurelia': 'the road west, over the Janiculum'}
signs = []
for (nm, kind, pl) in lines:
    if nm not in EN: continue
    hw = WID[kind][0] + WID[kind][1] + 0.12; mid = len(pl) // 2; cand = sorted(range(4, len(pl) - 4), key=lambda q: abs(q - mid)); p_ = None
    def clear_at(x, z): return all(not hit(x + ox, z + oz) for ox in (-0.18, 0, 0.18) for oz in (-0.18, 0, 0.18)) and not water[int(P(x, z)[1]) % N, int(P(x, z)[0]) % N]
    for k in cand[::3]:
        a_, b_ = pl[max(k - 3, 0)], pl[min(k + 3, len(pl) - 1)]; d_ = np.array(b_) - np.array(a_); d_ /= (np.linalg.norm(d_) + 1e-9); nx, nz = -d_[1], d_[0]
        for sg in (1, -1):
            q_ = (pl[k][0] + nx * hw * sg, pl[k][1] + nz * hw * sg)
            if clear_at(*q_): p_ = q_; break
        if p_: break
    if not p_: continue
    signs.append(dict(p=[round(float(p_[0]), 2), round(float(p_[1]), 2)], to=[round(float(pl[k][0]), 2), round(float(pl[k][1]), 2)], la=nm.upper().replace('U', 'V'), en=EN[nm], street=True))
json.dump(signs, open('/home/claude/roman/assets/web3d/street-signs.json', 'w'), ensure_ascii=False)
json.dump([dict(name=nm, kind=kind, pts=[[round(float(x), 2), round(float(z), 2)] for (x, z) in pl[::6]]) for (nm, kind, pl) in lines], open('/home/claude/roman/assets/web3d/streets.json', 'w'))
cv2.imwrite('/tmp/ground_prev.png', cv2.cvtColor(cv2.resize(col, (1024, 1024), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
pl_ = cv2.cvtColor(cv2.resize(D['rgb'], (1024, 1024)), cv2.COLOR_RGB2BGR); pl_[house] = (pl_[house] * 0.45).astype(np.uint8)
for (nm, kind, pl) in lines:
    pp = np.array([P(x, z, 1024) for (x, z) in pl]).astype(np.int32); cv2.polylines(pl_, [pp], False, (0, 0, 230) if kind != 'semita' else (0, 160, 255), 2)
    for (x, z) in pl:
        if hit(x, z): cv2.circle(pl_, tuple(np.array(P(x, z, 1024)).astype(int)), 3, (255, 0, 255), -1)
    q = np.array(P(*pl[len(pl) // 2], 1024)).astype(int); cv2.putText(pl_, nm, tuple(q), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1)
for gg in range(-24, 26, 2):
    x0 = int(P(gg, 0, 1024)[0]); cv2.putText(pl_, str(gg), (x0 - 6, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 0), 1); cv2.line(pl_, (x0, 0), (x0, 1024), (200, 200, 200), 1)
    z0 = int(P(0, gg, 1024)[1]); cv2.putText(pl_, str(gg), (2, z0 + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 0), 1); cv2.line(pl_, (0, z0), (1024, z0), (200, 200, 200), 1)
cv2.imwrite('/tmp/streets_plan.png', pl_)
print('ok')
