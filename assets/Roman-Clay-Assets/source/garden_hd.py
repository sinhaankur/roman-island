# The Garden of Epicurus as a clay diorama island (proof of the look)
import math, os, time, cv2, numpy as np
from scene import Scene, shade
from models import person, dog, olive, cypress, potted, house, wall_run, pergola, bed, table_with_meal, amphora, pool

sc = Scene()
# the island: earth block with strata, sandy ground on top
with sc.group(k=0.0):
    sc.box((0, -0.55, 0), (3.45, 0.55, 3.05), '#a8794f', rr=0.3)
    for y, c in ((-0.2, '#96693f'), (-0.46, '#b88a5c'), (-0.74, '#8a5f3a'), (-0.95, '#7a5234')): sc.box((0, y, 0), (3.7, 0.06, 3.3), c, rr=0.0, op=2, k=0.03)
with sc.group(): sc.box((0, -0.02, 0), (3.47, 0.04, 3.07), '#cdb98c', rr=0.05)
# a paved road along the front
with sc.group(): sc.box((0, 0.0, 2.62), (3.45, 0.03, 0.4), '#bfae8a', rr=0.03)
with sc.group():
    for i in range(15):
        for j in (-1, 0, 1): sc.box((-3.25 + i * 0.47 + (0.12 if j == 0 else 0), 0.028, 2.62 + j * 0.26), (0.21, 0.012, 0.11), '#d2c3a0' if (i + j) % 2 else '#c4b28c', rr=0.03)
# the garden plot inside the walls
GX, GZ = 2.7, 2.2
with sc.group(): sc.box((0, 0.01, -0.2), (GX - 0.12, 0.03, GZ - 0.12), '#8fa660', rr=0.04)
with sc.group(): sc.box((0.0, 0.03, 0.9), (0.38, 0.02, 1.1), '#d9c9a4', rr=0.03); sc.box((-0.3, 0.03, -0.45), (1.2, 0.02, 0.3), '#d9c9a4', rr=0.03)
# walls with a gate in front
y0 = 0
wall_run(sc, (-GX, -GZ - 0.2), (GX, -GZ - 0.2)); wall_run(sc, (-GX, -GZ - 0.2), (-GX, GZ - 0.2)); wall_run(sc, (GX, -GZ - 0.2), (GX, GZ - 0.2))
wall_run(sc, (-GX, GZ - 0.2), (-0.55, GZ - 0.2)); wall_run(sc, (0.55, GZ - 0.2), (GX, GZ - 0.2))
for x in (-0.55, 0.55):
    with sc.group(k=0.01): sc.box((x, 0.5, GZ - 0.2), (0.15, 0.5, 0.15), '#e9dcc0', rr=0.03); sc.box((x, 1.02, GZ - 0.2), (0.19, 0.04, 0.19), '#f5ecd8', rr=0.02)
with sc.group(): sc.box((0, 1.12, GZ - 0.2), (0.72, 0.06, 0.08), '#f5ecd8', rr=0.02)
with sc.group(): sc.box((0, 1.12, GZ - 0.12), (0.5, 0.035, 0.02), '#5a4630', rr=0.01)
# the house at the back right
with sc.at((1.35, 0, -1.35)): house(sc, w=2.2, d=1.4, h=1.2, door_x=-0.4)
# pergola with vines, beds, pool, table
with sc.at((-1.55, 0, -1.25)): pergola(sc, w=1.5, d=0.9)
with sc.at((-1.7, 0, 0.55)): bed(sc, 1.1, 0.6, 'cabbage')
with sc.at((-1.7, 0, 1.35)): bed(sc, 1.1, 0.6, 'leek')
with sc.at((1.55, 0, 0.75)): pool(sc, 0.48)
with sc.at((-0.25, 0, -0.35)): table_with_meal(sc)
with sc.at((2.3, 0, -0.15)): amphora(sc)
with sc.at((2.12, 0, -0.32), yaw=0.5): amphora(sc, '#b8693f')
# trees
for (x, z, s, sd) in ((-2.2, -1.85, 1.0, 1), (0.25, -1.75, 0.95, 2), (2.25, 1.6, 0.9, 3), (-0.9, 1.5, 0.8, 4)):
    with sc.at((x, 0, z), scale=s * 1.15): olive(sc, sd)
for (x, z) in ((-2.5, 1.85), (2.5, -2.0), (-2.5, -0.4)):
    with sc.at((x, 0, z)): cypress(sc, 2.1)
for (x, z) in ((-0.75, 2.2), (0.75, 2.2), (0.9, 0.2)):
    with sc.at((x, 0, z)): potted(sc)
# people: Epicurus talking at the table, a friend, Metrodorus-like young man, an old friend with a scroll; Lucius coming in with Fidus
with sc.at((0.45, 0, -0.25), yaw=-1.9): person(sc, dict(dress='himation', mantle='#7e9a5b', hair='#2a1f18', style='curly', beard=2, skin='#d6a078', pose='talk'))
with sc.at((-0.25, 0, 0.35), yaw=2.8): person(sc, dict(dress='dress', chiton='#ece2d0', palla='#c98f74', hair='#5a3a28', style='bun', skin='#e0b18c'))
with sc.at((-0.95, 0, -0.35), yaw=1.4): person(sc, dict(dress='tunic', tunic='#8197ad', hair='#3a2a20', style='short', skin='#c68b5e', attr='cup'))
with sc.at((-0.3, 0, -1.0), yaw=0.2, scale=0.97): person(sc, dict(dress='himation', mantle='#6f8a4e', chiton='#e6dcc8', hair='#8a8a86', style='short', beard=2, skin='#e0b18c', attr='scroll'))
with sc.at((0.05, 0, 2.45), yaw=math.pi + 0.15): person(sc, dict(dress='tunic', tunic='#efe4cf', clavi='#6a2f6a', hair='#4a3a2e', style='short', skin='#e0b18c', pose='walk', phase=0.9))
with sc.at((-0.45, 0, 2.6), yaw=math.pi - 0.3, scale=0.95): dog(sc, phase=1.2)

with sc.at((2.55, 0, 2.55), yaw=0.3): person(sc, dict(dress='toga', mantle='#c99a2e', hair='#5a4632', style='short', skin='#e0b18c', pose='walk', phase=2.4))
with sc.at((-2.4, 0, 2.6), yaw=-1.2): person(sc, dict(dress='dress', chiton='#d9cfb8', palla='#7f93a8', hair='#3a2a20', style='bun', skin='#c68b5e', pose='walk', phase=0.3, attr='jar'))
for (x, z) in ((-3.05, -2.6), (3.05, 1.9)):
    with sc.at((x, 0, z)): cypress(sc, 1.9)
with sc.at((3.0, 0, -0.5), scale=1.0): olive(sc, 7)
W, H = 2400, 1650
t = time.time(); rgba, dep, info = sc.render('garden_hd', W, H, 267, el=33, az=36, target=(0.05, 0.1, 0.2), light=(-0.55, 0.9, 0.35), ss=2); print(info, round(time.time() - t, 1), 's')
# background: soft teal with a faint sea glow, island shadow, tilt-shift blur, vignette
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
top, bot = np.array((0x86, 0xb8, 0xb4), np.float32), np.array((0x5a, 0x8f, 0x8d), np.float32)
bg = (top[None, None] * (1 - yy[..., None] / H) + bot[None, None] * (yy[..., None] / H))
a = rgba[..., 3].astype(np.float32) / 255
sh = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 18], [0, 1, 46]]), (W, H)), (0, 0), 22) * 0.38
bg = bg * (1 - sh[..., None]) + np.array((0x2e, 0x55, 0x55), np.float32) * sh[..., None]
img = rgba[..., :3][..., ::-1].astype(np.float32); bgr = bg[..., ::-1]
out = img * a[..., None] + bgr * (1 - a[..., None])
blur = cv2.GaussianBlur(out, (0, 0), 4.8); band = np.clip((np.abs(yy - H * 0.52) - H * 0.26) / (H * 0.22), 0, 1)[..., None]
out = out * (1 - band) + blur * band
vig = 1 - 0.22 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1)
out = np.clip(out * vig[..., None], 0, 255).astype(np.uint8)
D = '/home/claude/roman/pack/Roman-Clay-Assets/scenes'; os.makedirs(D, exist_ok=True)
cv2.imwrite(D + '/garden-of-epicurus-poster.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 93])
from PIL import Image
al = rgba[..., 3]; yy, xx = np.nonzero(al > 2); crop = rgba[max(yy.min() - 20, 0):yy.max() + 20, max(xx.min() - 20, 0):xx.max() + 20]
Image.fromarray(crop, 'RGBA').save(D + '/garden-of-epicurus-transparent.png'); print('saved')
