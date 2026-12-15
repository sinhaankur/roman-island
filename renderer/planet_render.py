# planet_render.py: Rome wrapped onto a little clay planet (for the Planet view's title and overview)
import sys, time, math, numpy as np, subprocess, cv2
from PIL import Image
from rome import build_base, CX, CZ, R as IR
from scene import camera_vectors
size, ss, PR, el = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
YEAR = int(sys.argv[7]) if len(sys.argv) > 7 else -90
AZ = 143.13; TOP = 3.5
sc, res = build_base()
if len(sys.argv) < 6 or sys.argv[5] != 'bare':
    import countryside; countryside.build(sc, year=YEAR)
    from rome import OVERLAYS
    for (oid, y0, y1, fn, label) in OVERLAYS:
        if y0 <= YEAR <= y1: fn(sc)
from rome import CX as _cx, CZ as _cz
sc.bounds = (_cx - 50, -2.2, _cz - 50, _cx + 50, 5.5, _cz + 50)
print('prims', len(sc.prims))
pc = np.array((CX, -PR, CZ)); fwd, right, up = camera_vectors(el, AZ)
px = size / (2 * (PR + TOP) * 1.04)
tgt = pc
name = f'out/planet_{size}_{YEAR}'
sc.write(name + '.txt', size, size, px, el, AZ, tuple(tgt), grid=int(sys.argv[6]) if len(sys.argv) > 6 else 360)
L = open(name + '.txt').read().split('\n'); L.insert(1, 'S %.4f %.4f %.4f %.4f %.5f %.5f %.5f' % (CX, CZ, PR, TOP, 0x5f / 255, 0x9e / 255, 0xa6 / 255)); open(name + '.txt', 'w').write('\n'.join(L))
t = time.time(); r = subprocess.run(['./clayp', name + '.txt', name + '.rgba', name + '.depth', str(ss)], capture_output=True, text=True); print(r.stderr.strip(), round(time.time() - t, 1), 's')
rgba = np.fromfile(name + '.rgba', np.uint8).reshape(size, size, 4)
Image.fromarray(rgba, 'RGBA').save(name + '.png')
bg = np.zeros((size, size, 3), np.uint8); bg[:] = (0xd6, 0xe3, 0xdc)
a = rgba[..., 3:4] / 255.0; out = (rgba[..., :3] * a + bg * (1 - a)).astype(np.uint8); Image.fromarray(out).save(name + '_check.jpg', quality=88)
