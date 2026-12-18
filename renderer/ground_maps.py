# ground_maps.py: top-down height maps of the city (terrain alone, and terrain with buildings), for painting the 3D ground
import numpy as np, os, rome
from scene import Scene
NH, HALF = 1024, 20.5
tsc = Scene(); tsc.bounds = rome.BOUNDS; rome.terrain(tsc, True)
os.environ['NOSH'] = '1'
_, dt, _ = tsc.render('gm_t', NH, NH, NH / (2 * HALF), el=90.0, az=0.0, target=(rome.CX, 0.0, rome.CZ), ss=1, grid=220, light=(0.0, 1.0, 0.0))
NH_ = bool(os.environ.get('NOHOUSES'))
full, res = rome.build_base(houses=not NH_)
rgba, df, _ = full.render('gm_f', NH, NH, NH / (2 * HALF), el=90.0, az=0.0, target=(rome.CX, 0.0, rome.CZ), ss=1, grid=260, light=(0.0, 1.0, 0.0))
np.savez_compressed('out/ground_maps_nh.npz' if NH_ else 'out/ground_maps.npz', ht=60.0 - dt, hf=60.0 - df, rgb=rgba[..., :3], a=rgba[..., 3])
print('ok', dt.shape)
