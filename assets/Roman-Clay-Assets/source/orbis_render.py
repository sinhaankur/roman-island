# orbis_render.py: Rome on the real map of its world, as a tiny clay planet, for one year
import sys, json, math, time, subprocess, numpy as np, cv2
from PIL import Image
from scene import Scene, camera_vectors
import rome, orbis, countryside
import arch as A
size, ss, YEAR = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
PR, TOP, F = 32.0, 3.5, 0.7
_vx, _vz = orbis.ll_to_flat(16.5, 38.6); _dx, _dz = _vx - rome.CX, _vz - rome.CZ; _s = math.hypot(_dx, _dz); _th = _s / PR
_n = np.array((_dx / _s * math.sin(_th), math.cos(_th), _dz / _s * math.sin(_th)))
EL, AZ = math.degrees(math.asin(_n[1])), math.degrees(math.atan2(_n[0], _n[2]))
CX, CZ = rome.CX, rome.CZ
city, res = rome.build_base()
for (oid, y0, y1, fn, label) in rome.OVERLAYS:
    if y0 <= YEAR <= y1: fn(city)
# shrink the city about its centre
C = np.array((CX, 0.0, CZ))
def scale_prim(p):
    q = list(p); typ = int(q[0]); q[4] *= F
    c = np.array(q[5:8]); q[5:8] = list(C + (c - C) * F)
    a, b = np.array(q[20:23]), np.array(q[23:26])
    if typ == 2: q[20:23] = list(C + (a - C) * F); q[23:26] = list(C + (b - C) * F)
    else: q[20:23] = list(a * F); q[23:26] = list(b * F)
    q[26] *= F; q[27] *= F; q[28] *= F
    if q[29]: n = np.array(q[30:33]); q[33] = q[33] * F + (1 - F) * float(n @ C)
    q[34:37] = list(C + (np.array(q[34:37]) - C) * F); q[37:40] = list(C + (np.array(q[37:40]) - C) * F)
    return q
sc = Scene(); sc.mats, sc.mi = city.mats, city.mi; sc.prims = [scale_prim(p) for p in city.prims]; sc.gid = city.gid
# cities of the world, small clay models on the map
def place(nm):
    lo, la = [(a, b) for (q, a, b) in orbis.CITIES if q == nm][0]; return orbis.ll_to_flat(lo, la)
def inside(nm):
    lo, la = [(a, b) for (q, a, b) in orbis.CITIES if q == nm][0]
    return any(YEAR >= yr and lo0 <= lo <= lo1 and la0 <= la <= la1 for (lo0, la0, lo1, la1), yr, _ in orbis.PROV)
S = 0.42
def at(nm, dx=0, dz=0, scale=1.0, yaw=0.0):
    x, z = place(nm); return sc.at((x + dx * S, 0.14, z + dz * S), yaw=yaw, scale=S * scale)
with at('Athenae'):
    with sc.group(k=0.4): sc.ccone((0, -0.4, 0), (0, 1.0, 0), 2.6, 1.6, '#c9b08a', rr=0.3)
    with sc.at((0, 1.25, 0), scale=0.8): A.podium_temple(sc, w=1.5, d=2.4, pod=0.25, colh=0.9, peri=True, cap='doric')
with at('Alexandria'):
    with sc.group(k=0.02):
        sc.box((0, 0.7, 0), (0.55, 0.7, 0.55), '#efe7d8', rr=0.04); sc.cyl((0, 1.9, 0), 0.36, 0.5, '#efe7d8', rr=0.03); sc.cyl((0, 2.65, 0), 0.24, 0.25, '#efe7d8', rr=0.03); sc.sphere((0, 3.05, 0), 0.16, '#ffc85a', kind=4)
x, z = orbis.ll_to_flat(31.13, 29.98)   # Giza
with sc.at((x, 0.14, z), scale=S):
    for (dx, dz, sz) in ((0, 0, 1.6), (1.8, 1.2, 1.2), (-1.4, 1.6, 0.8)):
        with sc.group(): sc.ccone((dx, 0.0, dz), (dx, sz * 1.1, dz), sz, 0.02, '#e2c98c', rr=0.02)
with at('Carthago'):
    if not (-146 <= YEAR < -44):
        with sc.group(k=0.05): sc.torus((0, 0.05, 0), 1.6, 0.35, '#e2d4b8')
        with sc.at((0, 0.1, 0)): A.round_temple(sc, r=0.45, colh=0.5, ncol=10)
    else:
        for i in range(5): a = i / 5 * 2 * math.pi; sc.box((math.cos(a) * 1.5, 0.12, math.sin(a) * 1.5), (0.4, 0.12, 0.3), '#8f8374', rr=0.05)
if YEAR >= 330:
    with at('Byzantium', scale=1.2):
        with sc.group(k=0.05): sc.box((0, 0.6, 0), (1.3, 0.6, 1.0), '#e7d6b6', rr=0.05)
        with sc.group(k=0.05): sc.sphere((0, 1.2, 0), 0.95, '#c9a45a', kind=1)
else:
    with at('Byzantium', scale=0.8): A.insula(sc, w=1.2, d=0.9, floors=2, seed=3)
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
with at('Ostia', scale=0.7): A.insula(sc, w=1.2, d=0.9, floors=2, seed=40)
for nm, lo, la in orbis.CITIES:
    if nm == 'Roma' or not inside(nm): continue
    x, z = orbis.ll_to_flat(lo, la); countryside.flag(sc, x + 0.55, z + 0.25, 0.14) if False else None
# heightfield for this year
m = orbis.build(YEAR, n=1280, half=78.0, out=f'out/orbis_{YEAR}')
sc.bounds = (CX - 78, -2.2, CZ - 78, CX + 78, 5.0, CZ + 78)
fwd, right, up = camera_vectors(EL, AZ); pc = np.array((CX, -PR, CZ))
px = size / (2 * (PR + TOP) * 1.03)
name = f'out/orbis_{size}_{YEAR}'
sc.write(name + '.txt', size, size, px, EL, AZ, tuple(pc), grid=560)
L = open(name + '.txt').read().split('\n')
L.insert(1, 'S %.4f %.4f %.4f %.4f %.5f %.5f %.5f' % (CX, CZ, PR, TOP, 0x5f / 255, 0x9e / 255, 0xa6 / 255))
L.insert(2, 'F %d %.5f %.5f %.6f %s' % (m['n'], m['x0'], m['z0'], m['cell'], f'out/orbis_{YEAR}'))
open(name + '.txt', 'w').write('\n'.join(L))
t = time.time(); r = subprocess.run(['./clayp', name + '.txt', name + '.rgba', name + '.depth', str(ss)], capture_output=True, text=True); print(r.stderr.strip()[-200:], round(time.time() - t, 1), 's')
rgba = np.fromfile(name + '.rgba', np.uint8).reshape(size, size, 4)
# where each city lands in the picture (for the labels in the game)
def screen(x, z, y=0.3):
    dx, dz = x - CX, z - CZ; s = math.hypot(dx, dz); th = s / PR; ux, uz = (dx / s, dz / s) if s > 1e-6 else (1, 0)
    p = pc + np.array((ux * math.sin(th), math.cos(th), uz * math.sin(th))) * (PR + y)
    vis = float(np.dot(p - pc, -fwd)) > 0
    d = p - pc; return [round(size / 2 + float(d @ right) * px, 1), round(size / 2 - float(d @ up) * px, 1), vis]
labels = {nm: screen(*orbis.ll_to_flat(lo, la)) + [inside(nm) or nm == 'Roma'] for nm, lo, la in orbis.CITIES}
json.dump(dict(size=size, year=YEAR, labels=labels), open(name + '.json', 'w'))
Image.fromarray(rgba, 'RGBA').save(name + '.png')
bg = np.zeros((size, size, 3), np.uint8); bg[:] = (0xd6, 0xe3, 0xdc); a = rgba[..., 3:4] / 255.0
Image.fromarray((rgba[..., :3] * a + bg * (1 - a)).astype(np.uint8)).save(name + '_check.jpg', quality=88)
