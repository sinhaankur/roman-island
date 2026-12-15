# orbis.py: the real Mediterranean, centred on Rome, as a heightfield for the tiny planet (fisheye: Rome huge, the world compressed)
import json, math, numpy as np, cv2
from PIL import Image, ImageDraw
from rome import CX, CZ, R as IR
ROME_LL = (12.4823, 41.8933)
A_, P_ = 0.059, 0.847             # flat distance beyond the city = A * km^P
IRP = 13.3                        # the city's radius on the planet (the walkable city is drawn at 0.7)
EARTH = 6371.0
LON0, LON1, LAT0, LAT1, RES = -45.0, 100.0, -25.0, 80.0, 0.05

def land_raster():
    W, H = int((LON1 - LON0) / RES), int((LAT1 - LAT0) / RES)
    im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    g = json.load(open('/tmp/ne/land50.geojson'))
    for f in g['features']:
        geo = f['geometry']; polys = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        for poly in polys:
            for k, ring in enumerate(poly):
                pts = [((x - LON0) / RES, (LAT1 - y) / RES) for x, y in ring]
                if len(pts) > 2: dr.polygon(pts, fill=255 if k == 0 else 0)
    return np.array(im, np.float32) / 255.0

def flat_to_ll(x, z):
    """flat scene coords -> (lon, lat, km from Rome). North is -z, east is +x."""
    dx, dz = x - CX, z - CZ; s = np.hypot(dx, dz); km = np.where(s > IRP, ((np.maximum(s - IRP, 0)) / A_) ** (1 / P_), 0.0)
    brg = np.arctan2(dx, -dz); d = km / EARTH; la1, lo1 = math.radians(ROME_LL[1]), math.radians(ROME_LL[0])
    la2 = np.arcsin(np.sin(la1) * np.cos(d) + np.cos(la1) * np.sin(d) * np.cos(brg))
    lo2 = lo1 + np.arctan2(np.sin(brg) * np.sin(d) * np.cos(la1), np.cos(d) - np.sin(la1) * np.sin(la2))
    return np.degrees(lo2), np.degrees(la2), km

def ll_to_flat(lon, lat):
    la1, lo1, la2, lo2 = math.radians(ROME_LL[1]), math.radians(ROME_LL[0]), math.radians(lat), math.radians(lon)
    d = math.acos(max(-1, min(1, math.sin(la1) * math.sin(la2) + math.cos(la1) * math.cos(la2) * math.cos(lo2 - lo1))))
    brg = math.atan2(math.sin(lo2 - lo1) * math.cos(la2), math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1))
    s = IRP + A_ * (d * EARTH) ** P_
    return CX + math.sin(brg) * s, CZ - math.cos(brg) * s

# provinces: lon/lat boxes and the year each became Roman (rough, for colouring the map by era)
PROV = [((6.5, 36.5, 18.6, 47.0), -270, 'Italia'), ((12.3, 36.6, 15.7, 38.4), -241, 'Sicilia'), ((8.0, 38.8, 9.9, 41.3), -238, 'Sardinia'),
        ((-9.6, 36.0, 3.4, 43.9), -197, 'Hispania'), ((19.0, 34.8, 29.0, 42.0), -146, 'Graecia'), ((7.6, 32.0, 11.6, 37.4), -146, 'Africa'),
        ((26.0, 35.8, 31.0, 41.5), -129, 'Asia'), ((-5.0, 42.5, 8.3, 51.2), -51, 'Gallia'), ((34.5, 31.0, 40.0, 37.5), -64, 'Syria'),
        ((24.5, 22.0, 35.0, 31.6), -30, 'Aegyptus'), ((-6.0, 49.8, 2.0, 55.5), 43, 'Britannia'), ((31.0, 36.0, 44.0, 41.5), -25, 'Anatolia'),
        ((11.6, 29.0, 25.0, 33.5), -46, 'Africa Nova'), ((-9.0, 30.0, 7.6, 36.2), 42, 'Mauretania'), ((13.0, 42.5, 29.0, 48.5), 9, 'Illyricum'),
        ((22.0, 43.5, 29.0, 48.3), 106, 'Dacia'), ((29.0, 41.0, 31.0, 41.6), -74, 'Bithynia')]
CITIES = [('Roma', 12.48, 41.89), ('Ostia', 12.29, 41.75), ('Neapolis', 14.25, 40.85), ('Syracusae', 15.29, 37.07), ('Carthago', 10.32, 36.85),
          ('Athenae', 23.73, 37.98), ('Alexandria', 29.92, 31.2), ('Byzantium', 28.98, 41.01), ('Antiochia', 36.16, 36.2), ('Massilia', 5.37, 43.3),
          ('Gades', -6.29, 36.53), ('Tarraco', 1.25, 41.12), ('Lugdunum', 4.83, 45.76), ('Londinium', -0.1, 51.51), ('Ierusalem', 35.21, 31.77),
          ('Ephesus', 27.34, 37.94), ('Mediolanum', 9.19, 45.46), ('Ravenna', 12.2, 44.42), ('Treveri', 6.64, 49.75), ('Lutetia', 2.35, 48.86)]
ROADS = [('Roma', 'Neapolis'), ('Neapolis', 'Syracusae'), ('Roma', 'Ravenna'), ('Roma', 'Mediolanum'), ('Mediolanum', 'Lugdunum'), ('Lugdunum', 'Massilia'),
         ('Massilia', 'Tarraco'), ('Tarraco', 'Gades'), ('Lugdunum', 'Lutetia'), ('Lutetia', 'Londinium'), ('Lugdunum', 'Treveri'), ('Byzantium', 'Ephesus'),
         ('Byzantium', 'Antiochia'), ('Antiochia', 'Ierusalem'), ('Ierusalem', 'Alexandria'), ('Ravenna', 'Byzantium'), ('Athenae', 'Byzantium')]
RIDGES = [  # mountain chains, lon/lat polylines and a height
    ([(5.9, 44.2), (7.0, 45.9), (8.5, 46.4), (10.5, 46.6), (12.5, 46.9), (14.5, 47.0)], 0.55), ([(9.3, 44.4), (11.5, 43.9), (13.3, 42.5), (14.8, 41.3), (16.0, 39.7)], 0.3),
    ([(-1.8, 43.0), (0.5, 42.7), (2.5, 42.5)], 0.4), ([(-9.0, 30.8), (-5.0, 31.5), (-1.0, 33.0), (3.0, 34.6)], 0.38), ([(30.5, 37.0), (33.5, 37.2), (36.5, 38.0)], 0.38),
    ([(21.0, 41.8), (22.0, 39.5), (22.5, 38.6)], 0.28), ([(20.5, 47.8), (24.0, 47.7), (26.0, 46.0), (24.0, 45.4)], 0.32), ([(43.0, 43.0), (46.0, 42.0)], 0.5)]

def grid(n=1280, half=78.0):
    c = 2 * half / n; xs = CX - half + (np.arange(n) + 0.5) * c; zs = CZ - half + (np.arange(n) + 0.5) * c
    X, Z = np.meshgrid(xs, zs); return X, Z, c

def build(year, n=1280, half=78.0, out='out/orbis'):
    lr = land_raster(); X, Z, c = grid(n, half); lon, lat, km = flat_to_ll(X, Z)
    u = (lon - LON0) / RES; v = (LAT1 - lat) / RES
    land = cv2.remap(lr, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    s = np.hypot(X - CX, Z - CZ)
    land[s < IRP + 0.6] = 1.0
    land = cv2.GaussianBlur(land, (0, 0), 1.2)
    # height: low land, soft coasts, mountains along the ridges, a little noise
    h = np.where(land > 0.5, 0.1 + (land - 0.5) * 0.12, -0.9 + land * 1.9)
    hill = np.zeros_like(h)
    for pts, ht in RIDGES:
        P = [ll_to_flat(*q) for q in pts]
        m = np.zeros((n, n), np.uint8)
        cv2.polylines(m, [np.array([[(px - (CX - half)) / c, (pz - (CZ - half)) / c] for px, pz in P], np.int32)], False, 255, thickness=max(2, int(1.3 / c)))
        dist = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5) * c
        hill = np.maximum(hill, ht * np.exp(-(dist / 1.1) ** 2))
    rng = np.random.default_rng(3); noise = cv2.GaussianBlur(rng.standard_normal((n, n)).astype(np.float32), (0, 0), 6) * 3.0
    h = h + (hill + np.clip(noise, -0.04, 0.08) * 0.6 * (km > 60)) * (land > 0.5)
    h[s < IRP + 0.6] = 0.12
    h = h.astype(np.float32)
    # colours: green north, sand south and east, the empire vivid, the rest pale
    green, sand = np.array((157, 180, 99), np.float32), np.array((216, 196, 138), np.float32)
    arid = np.clip(((33.5 - lat) / 4.0), 0, 1); arid = np.maximum(arid, np.clip((lon - 36.0) / 4.0, 0, 1) * np.clip((36.5 - lat) / 3, 0, 1))
    col = green[None, None] * (1 - arid[..., None]) + sand[None, None] * arid[..., None]
    col = col * (1 + 0.06 * np.clip(noise, -1, 1)[..., None])
    roman = np.zeros((n, n), bool); roman[s < IRP + 1.5] = True
    for (lo0, la0, lo1, la1), yr, nm in PROV:
        if year >= yr: roman |= (lon >= lo0) & (lon <= lo1) & (lat >= la0) & (lat <= la1)
    roman |= (km < 260) & (year >= -338)   # Latium
    if year < -338: roman &= km < 60
    pale = col * 0.5 + np.array((218, 216, 200), np.float32)[None, None] * 0.5
    rs = cv2.GaussianBlur(roman.astype(np.float32), (0, 0), 1.5)[..., None]
    col = col * rs + pale * (1 - rs)
    # a faint red border where the empire ends, on land
    edge = cv2.morphologyEx(roman.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    # roads between cities that are inside the empire
    C = {nm: ll_to_flat(lo, la) for nm, lo, la in CITIES}
    def inside(nm):
        lo, la = [(a, b) for (q, a, b) in CITIES if q == nm][0]
        return any(year >= yr and lo0 <= lo <= lo1 and la0 <= la <= la1 for (lo0, la0, lo1, la1), yr, _ in PROV) or nm in ('Roma', 'Ostia')
    rm = np.zeros((n, n), np.uint8)
    for a, b in ROADS:
        if inside(a) and inside(b):
            pa, pb = C[a], C[b]; cv2.line(rm, (int((pa[0] - (CX - half)) / c), int((pa[1] - (CZ - half)) / c)), (int((pb[0] - (CX - half)) / c), int((pb[1] - (CZ - half)) / c)), 255, 2)
    rmb = cv2.GaussianBlur(rm.astype(np.float32) / 255, (0, 0), 0.7)[..., None] * (land[..., None] > 0.5)
    col = col * (1 - rmb * 0.8) + np.array((232, 220, 190), np.float32)[None, None] * rmb * 0.8
    # rivers: Nile, Rhone, Rhine, Danube, Po, Ebro (from Natural Earth)
    g = json.load(open('/tmp/ne/rivers.geojson')); wm = np.zeros((n, n), np.uint8)
    for f in g['features']:
        nm = (f['properties'].get('name') or '')
        if nm not in ('Nile', 'Rhône', 'Rhone', 'Rhine', 'Danube', 'Po', 'Ebro', 'Tigris', 'Euphrates', 'Loire', 'Seine', 'Thames'): continue
        geo = f['geometry']; lines = geo['coordinates'] if geo['type'] == 'MultiLineString' else [geo['coordinates']]
        for L in lines:
            P = [ll_to_flat(x, y) for x, y in L]; cv2.polylines(wm, [np.array([[(px - (CX - half)) / c, (pz - (CZ - half)) / c] for px, pz in P], np.int32)], False, 255, 2)
    wmb = cv2.GaussianBlur(wm.astype(np.float32) / 255, (0, 0), 0.8)[..., None] * (land[..., None] > 0.5)
    col = col * (1 - wmb * 0.9) + np.array((95, 158, 166), np.float32)[None, None] * wmb * 0.9
    # Italy close to Rome: a farmland patchwork
    rngf = np.random.default_rng(9); fm = (s > IRP + 0.6) & (km < 260) & (land > 0.5)
    cell = (np.floor((X - CX) / 0.9).astype(int) * 7919 + np.floor((Z - CZ) / 0.7).astype(int) * 104729) % 9
    crops = np.array([(217, 182, 92), (226, 196, 110), (143, 174, 90), (168, 196, 106), (160, 122, 82), (127, 158, 78), (194, 176, 106), (157, 180, 99), (180, 160, 96)], np.float32)
    col = np.where(fm[..., None], col * 0.35 + crops[cell] * 0.65, col)
    col = np.clip(col, 0, 255).astype(np.uint8)
    h.tofile(out + '.h'); col.tofile(out + '.c')
    Image.fromarray(col).resize((640, 640)).save(out + '_colour.jpg', quality=85)
    return dict(n=n, x0=CX - half, z0=CZ - half, cell=c, cities={nm: C[nm] for nm in C})
