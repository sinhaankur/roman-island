import math, time, cv2, numpy as np
from scene import Scene
from models import person, dog
sc = Scene()
F = [dict(dress='himation', mantle='#7e9a5b', hair='#2a1f18', style='curly', beard=2, skin='#d6a078', pose='talk'),
     dict(dress='tunic', tunic='#efe4cf', clavi='#6a2f6a', hair='#4a3a2e', style='short', skin='#e0b18c', pose='walk', phase=0.9),
     dict(dress='dress', chiton='#e9dcc8', palla='#c98f74', hair='#5a3a28', style='bun', skin='#e0b18c'),
     dict(dress='toga', mantle='#5b84c4', hair='#4a3a2e', style='short', skin='#e0b18c', praetexta=True, stripes=True, attr='scroll'),
     dict(dress='himation', mantle='#8a8a86', chiton='#e6dcc8', hair='#8a8a86', style='bald', beard=2, skin='#d6a078', snub=True)]
for i, p in enumerate(F):
    with sc.at((i * 0.75 - 1.5, 0, 0), yaw=0.35): person(sc, p)
with sc.at((2.3, 0, 0.1), yaw=0.6): dog(sc)
# ground
with sc.group(): sc.box((0.2, -0.05, 0), (2.6, 0.05, 0.7), '#d8c49c', rr=0.03)
t = time.time(); rgba, dep, info = sc.render('people', 1000, 420, 230, el=26, az=30, target=(0.3, 0.45, 0)); print(info, round(time.time() - t, 1), 's')
bg = np.zeros((420, 1000, 3), np.uint8); bg[:] = (142, 165, 110)[::-1] if False else (150, 176, 172)
a = rgba[..., 3:4] / 255.0; out = (rgba[..., :3][..., ::-1] * a + bg * (1 - a)).astype(np.uint8)
cv2.imwrite('out/people.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 90])
