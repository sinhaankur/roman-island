# roma3d_world.py: the real Mediterranean around Rome for the 3D planet: heights on an icosphere, a colour map, a walk mask, the other cities
import json, math, base64, numpy as np, cv2
from PIL import Image
import orbis, rome
OUT = '/home/claude/roman/assets/web3d'
PR = 34.0                    # planet radius in world units (a person is 1 tall)
orbis.IRP = 20.0; orbis.A_ = 0.0235; orbis.P_ = 0.978   # the city keeps its true size; the world beyond is compressed
CX, CZ = rome.CX, rome.CZ
lr = orbis.land_raster()
def land_at(X, Z):
    lon, lat, km = orbis.flat_to_ll(X, Z); u = ((lon - orbis.LON0) / orbis.RES).astype(np.float32); v = ((orbis.LAT1 - lat) / orbis.RES).astype(np.float32)
    L = cv2.remap(lr, u, v, cv2.INTER_LINEAR, borderValue=0); s = np.hypot(X - CX, Z - CZ); L[s < 20.3] = 1.0; return L, lon, lat, km
# 1) colour and walk mask on a flat grid around the island centre
HALF, NC = 107.0, 1024
c = 2 * HALF / NC; xs = CX - HALF + (np.arange(NC) + 0.5) * c; X, Z = np.meshgrid(xs, CZ - HALF + (np.arange(NC) + 0.5) * c)
L, lon, lat, km = land_at(X, Z)
for nm, lo, la in orbis.CITIES:
    px, pz = orbis.ll_to_flat(lo, la); L = np.maximum(L, np.clip(1.6 - np.hypot(X - px, Z - pz) / 2.2, 0, 1))
L = cv2.GaussianBlur(L, (0, 0), 0.8)
green, sand, sea = np.array((157, 180, 99), np.float32), np.array((214, 196, 140), np.float32), np.array((95, 158, 166), np.float32)
s = np.hypot(X - CX, Z - CZ)
# ---- the height of the land, on the same grid: beaches that slope into the sea, rolling hills inland, ridged mountain ranges
rng = np.random.default_rng(4)
def octave(sig, seed): r = np.random.default_rng(seed).standard_normal((NC, NC)).astype(np.float32); g = cv2.GaussianBlur(r, (0, 0), sig); return g / (g.std() + 1e-6)
n1 = 0.55 * octave(26, 11) + 0.3 * octave(11, 12) + 0.15 * octave(4, 13); n2 = octave(9, 21); nfor = 0.6 * octave(14, 31) + 0.4 * octave(5, 32)
landM = (L > 0.5).astype(np.uint8); dco = cv2.distanceTransform(landM, cv2.DIST_L2, 5) * c
sm = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))
inland = sm(0.0, 3.5, dco); flatRome = sm(21.0, 27.0, s)
ridgeG = np.zeros_like(X)
for pts, ht in orbis.RIDGES:
    P = np.array([orbis.ll_to_flat(*q) for q in pts])
    for (a_, b_) in zip(P[:-1], P[1:]):
        ab = b_ - a_; tt = np.clip(((X - a_[0]) * ab[0] + (Z - a_[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.hypot(X - a_[0] - tt * ab[0], Z - a_[1] - tt * ab[1])
        ridgeG = np.maximum(ridgeG, ht * 2.6 * np.exp(-(d / 2.5) ** 2))
rn = 1 - np.abs(np.clip(n2 * 0.6, -1, 1))
Hl = 0.04 + 0.1 * sm(0.0, 1.5, dco) + 0.42 * inland * flatRome * np.clip(n1 * 0.5 + 0.5, 0, 1) ** 1.7 + ridgeG * (0.65 + 0.55 * rn) * sm(0.0, 2.0, dco) * flatRome
for nm, lo, la in orbis.CITIES:
    px, pz = orbis.ll_to_flat(lo, la); k = np.clip(1.6 - np.hypot(X - px, Z - pz) / 2.0, 0, 1); Hl = Hl * (1 - k) + 0.14 * k
Hl = np.where(s < 22.0, 0.14, Hl)
Hs = -0.7 + L * 1.4
Hgrid = np.where(L > 0.5, Hl, Hs).astype(np.float32)
# ---- colour
arid = np.clip((33.5 - lat) / 4.0, 0, 1); arid = np.maximum(arid, np.clip((lon - 36.0) / 4.0, 0, 1) * np.clip((36.5 - lat) / 3, 0, 1))
noise = cv2.GaussianBlur(rng.standard_normal((NC, NC)).astype(np.float32), (0, 0), 3)
col = green[None, None] * (1 - arid[..., None]) + sand[None, None] * arid[..., None]; col *= (1 + 0.07 * np.clip(noise, -1, 1))[..., None]
# forests in the temperate north, on the hills, away from towns and fields
forest = (sm(0.15, 0.55, nfor) * sm(37.0, 40.0, lat) * (1 - arid) * sm(0.5, 2.0, dco) * (1 - sm(0.7, 1.0, Hl)) * flatRome).astype(np.float32)
# farmland patchwork close to Rome, and fields near the other cities
cell = (np.floor((X - CX) / 0.9).astype(int) * 7919 + np.floor((Z - CZ) / 0.7).astype(int) * 104729) % 9
crops = np.array([(217, 182, 92), (226, 196, 110), (143, 174, 90), (168, 196, 106), (160, 122, 82), (127, 158, 78), (194, 176, 106), (157, 180, 99), (180, 160, 96)], np.float32)
near = np.zeros_like(X)
for nm, lo, la in orbis.CITIES: px, pz = orbis.ll_to_flat(lo, la); near = np.maximum(near, sm(6.0, 3.0, np.hypot(X - px, Z - pz)))
fm = np.clip(np.where((s > 20.0) & (km < 300), 1.0, 0.0) + near, 0, 1) * (L > 0.5) * (1 - sm(0.45, 0.7, Hl))
col = col * (1 - fm[..., None] * 0.65) + crops[cell] * fm[..., None] * 0.65; forest *= (1 - fm)
col = col * (1 - forest[..., None] * 0.75) + np.array((70, 112, 60), np.float32) * (1 + 0.12 * np.clip(noise, -1, 1))[..., None] * forest[..., None] * 0.75
# rock and snow on the mountains, sand on the shore
rock = sm(0.62, 1.0, Hl)[..., None]; col = col * (1 - rock) + np.array((150, 136, 116), np.float32) * (1 + 0.1 * np.clip(noise, -1, 1))[..., None] * rock
snow = (sm(1.3, 1.6, Hl) * sm(42.0, 44.0, lat) * np.clip(0.5 + 0.8 * n2, 0, 1))[..., None] * 0.85; col = col * (1 - snow) + np.array((238, 240, 244), np.float32) * snow
beach = (sm(0.5, 0.15, dco) * (L > 0.5))[..., None] * (s >= 20.5)[..., None]; col = col * (1 - beach * 0.8) + np.array((226, 210, 162), np.float32) * beach * 0.8
# Roman roads between cities, rivers
C = {nm: orbis.ll_to_flat(lo, la) for nm, lo, la in orbis.CITIES}
pix = lambda p: (int((p[0] - (CX - HALF)) / c), int((p[1] - (CZ - HALF)) / c))
rm = np.zeros((NC, NC), np.uint8); re_ = np.zeros((NC, NC), np.uint8)
for a_, b_ in orbis.ROADS: cv2.line(re_, pix(C[a_]), pix(C[b_]), 255, 4, cv2.LINE_AA); cv2.line(rm, pix(C[a_]), pix(C[b_]), 255, 2, cv2.LINE_AA)
lm = (L[..., None] > 0.5)
reb = (re_.astype(np.float32) / 255)[..., None] * lm; rmb = (rm.astype(np.float32) / 255)[..., None] * lm
col = col * (1 - reb * 0.55) + np.array((128, 112, 90), np.float32) * reb * 0.55; col = col * (1 - rmb * 0.85) + np.array((226, 212, 180), np.float32) * rmb * 0.85
g = json.load(open('/tmp/ne/rivers.geojson')); wm = np.zeros((NC, NC), np.uint8)
for f in g['features']:
    nm = (f['properties'].get('name') or '')
    if nm not in ('Nile', 'Rhône', 'Rhone', 'Rhine', 'Danube', 'Po', 'Ebro', 'Tigris', 'Euphrates', 'Loire', 'Seine', 'Thames', 'Tiber'): continue
    geo = f['geometry']; lines = geo['coordinates'] if geo['type'] == 'MultiLineString' else [geo['coordinates']]
    for Ln in lines: cv2.polylines(wm, [np.array([pix(orbis.ll_to_flat(x, y)) for x, y in Ln], np.int32)], False, 255, 3, cv2.LINE_AA)
wmb = cv2.GaussianBlur(wm.astype(np.float32) / 255, (0, 0), 0.7)[..., None] * lm
col = col * (1 - wmb * 0.9) + sea[None, None] * wmb * 0.9
# relief shading baked in (light from the same side as the sun)
gy, gx = np.gradient(cv2.GaussianBlur(Hgrid, (0, 0), 1.0), c)
nx, ny, nz = -gx, np.ones_like(gx), -gy; nl = np.sqrt(nx * nx + ny * ny + nz * nz); Ls = np.array((-0.55, 0.74, 0.42)); Ls /= np.linalg.norm(Ls)
shade = (nx * Ls[0] + ny * Ls[1] + nz * Ls[2]) / nl / Ls[1]; col *= np.clip(0.72 + 0.28 * shade, 0.55, 1.2)[..., None] ** 1.0
col = np.where((L < 0.5)[..., None], sea[None, None] * (0.92 + 0.08 * L[..., None]) + np.array((40, 40, 20), np.float32) * sm(0.2, 0.5, L)[..., None], col)
Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((2048, 2048), Image.BICUBIC).save(f'{OUT}/world-colour.jpg', quality=86)
walk = ((L > 0.55) & (wmb[..., 0] < 0.5) & (Hl < 1.15)).astype(np.uint8) * 255
Image.fromarray(walk).resize((512, 512), Image.NEAREST).save(f'{OUT}/world-walk.png', optimize=True)
# trees for the forests, as clay prims added to the city export (only on the half of the planet you can see from Rome)
ys_, xs_ = np.nonzero((forest > 0.45) & (s > 23) & (s < 85)); pick = np.random.default_rng(9).permutation(len(xs_))[:520]
json.dump([[round(float(xs[i]), 2), round(float(Hgrid[j, i]), 3), round(float(CZ - HALF + (j + 0.5) * c), 2)] for j, i in zip(ys_[pick], xs_[pick])], open(f'{OUT}/world-trees.json', 'w'))
# 2) heights on an icosphere (the engine builds the same sphere and reads one height per vertex)
t = (1 + 5 ** 0.5) / 2; V = [np.array(p, float) / np.linalg.norm(p) for p in [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]]]
F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
SUB = 6
for lv in range(SUB):
    cache = {}; nv = list(V)
    def mid(a, b):
        k = (a, b) if a < b else (b, a)
        if k in cache: return cache[k]
        p = (nv[a] + nv[b]) / 2; nv.append(p / np.linalg.norm(p)); cache[k] = len(nv) - 1; return cache[k]
    nf = []
    for (a, b, cc) in F: ab, bc, ca = mid(a, b), mid(b, cc), mid(cc, a); nf += [[a, ab, ca], [b, bc, ab], [cc, ca, bc], [ab, bc, ca]]
    V, F = nv, nf
V = np.array(V); th = np.arccos(np.clip(V[:, 1], -1, 1)); hz = np.hypot(V[:, 0], V[:, 2]); dx = np.where(hz > 1e-9, V[:, 0] / np.maximum(hz, 1e-9), 1); dz = np.where(hz > 1e-9, V[:, 2] / np.maximum(hz, 1e-9), 0)
fx, fz = CX + dx * th * PR, CZ + dz * th * PR
nn = len(fx); side = int(math.ceil(math.sqrt(nn))); pad = side * side - nn
fxx = np.concatenate([fx, np.full(pad, CX)]).reshape(side, side); fzz = np.concatenate([fz, np.full(pad, CZ)]).reshape(side, side)
u_ = ((fxx - (CX - HALF)) / c - 0.5).astype(np.float32); v_ = ((fzz - (CZ - HALF)) / c - 0.5).astype(np.float32)
hv = cv2.remap(Hgrid, u_, v_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()[:nn].astype(np.float64)
far = np.hypot(fx - CX, fz - CZ) > HALF * 0.98; Lv, lonv, latv, kmv = land_at(fxx, fzz); Lv = Lv.ravel()[:nn]
hv = np.where(far, np.where(Lv > 0.5, 0.14, -0.7 + Lv * 1.4), hv)
sv = np.hypot(fx - CX, fz - CZ); hv[sv < 18.6] = -0.6   # the city brings its own ground
hq = np.clip(np.round((hv + 2) * 10000), 0, 65535).astype(np.uint16)
# 3) the other cities, as small clay groups (prims built in Python, appended to the city export)
HG = cv2.resize(Hgrid, (256, 256), interpolation=cv2.INTER_AREA); hgq = np.clip(np.round((HG + 2) * 10000), 0, 65535).astype(np.uint16)
world = dict(R=PR, half=HALF, n=NC, sub=SUB, h=base64.b64encode(hq.tobytes()).decode(), hg=base64.b64encode(hgq.tobytes()).decode(), hgN=256, A=orbis.A_, P=orbis.P_, IRP=orbis.IRP,
             cities={nm: [round(C[nm][0] - CX, 3), round(C[nm][1] - CZ, 3)] for nm in C})
js = 'window.ROMA3D_WORLD = ' + json.dumps(world, separators=(',', ':')) + ';\n'
open(f'{OUT}/roma3d-world.js', 'w').write(js)
import os
print('verts', len(V), 'tris', len(F), 'js', len(js), 'colour', os.path.getsize(f'{OUT}/world-colour.jpg'), 'walk', os.path.getsize(f'{OUT}/world-walk.png'), {k: world['cities'][k] for k in ('Athenae', 'Carthago', 'Alexandria', 'Ostia')})
# ports and sea lanes: each port gets a point in open water near it; the lanes are dotted lines over the sea between them
def sea_at(px, pz):
    i, j = int((px - (CX - HALF)) / c), int((pz - (CZ - HALF)) / c)
    return 0 <= i < NC and 0 <= j < NC and L[j, i] < 0.3
def sea_point(nm):
    px, pz = C[nm]; best = None
    for r in np.arange(1.6, 6.0, 0.4):
        for a in np.linspace(0, 2 * math.pi, 36, endpoint=False):
            q = (px + math.cos(a) * r, pz + math.sin(a) * r)
            if sea_at(*q) and sea_at(q[0] + math.cos(a) * 0.8, q[1] + math.sin(a) * 0.8): best = q; break
        if best: break
    return best
LANES = [('Ostia', 'Alexandria', 'grain from Egypt', '#e0b44a'), ('Ostia', 'Carthago', 'grain and oil from Africa', '#d98a3a'), ('Ostia', 'Gades', 'olive oil and fish sauce from Spain', '#8aa04a'),
         ('Ostia', 'Massilia', 'wine from Gaul', '#9a3a5a'), ('Alexandria', 'Ephesus', 'papyrus, glass and spices from the East', '#3a8a9a'), ('Ostia', 'Athenae', 'marble, books and teachers from Greece', '#c8c0b0')]
ports = {nm: sea_point(nm) for nm in set(sum([[a, b] for a, b, _, _ in LANES], []))}
out = []
for a, b, what, colr in LANES:
    A_, B_ = ports[a], ports[b]
    if not A_ or not B_: continue
    Lg = math.hypot(B_[0] - A_[0], B_[1] - A_[1]); n = int(Lg / 1.0); dots = []
    for k in range(1, n):
        t = k / n; x = A_[0] + (B_[0] - A_[0]) * t; z = A_[1] + (B_[1] - A_[1]) * t
        if sea_at(x, z) and math.hypot(x - CX, z - CZ) > 21: dots.append([round(x, 2), round(z, 2)])
    yaw = math.atan2(B_[0] - A_[0], B_[1] - A_[1]); mid = dots[len(dots) * 2 // 5] if dots else None
    out.append(dict(a=a, b=b, what=what, col=colr, dots=dots, ship=mid, yaw=round(yaw, 3), pa=[round(A_[0], 2), round(A_[1], 2)]))
json.dump(dict(lanes=out, ports={k: [round(v[0], 2), round(v[1], 2)] for k, v in ports.items() if v}), open(f'{OUT}/world-lanes.json', 'w'))
print('lanes', [(o['a'], o['b'], len(o['dots'])) for o in out])
