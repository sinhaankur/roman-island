// clay.c: a small signed-distance-field renderer for clay dioramas and sprites.
// Reads a scene text file, writes RGBA (8-bit, straight alpha) and a depth buffer (float32).
// Scene lines:
//   C W H pxPerUnit elevationDeg azimuthDeg tx ty tz      orthographic camera
//   L lx ly lz                                           direction toward the key light (world)
//   M r g b kind                                         material (sRGB 0..1); kind 0 clay, 1 metal, 2 gloss, 3 foliage, 4 skin, 5 water
//   P type op grp mat k  c3 R9 s3 a3 b3 r1 r2 rr clip cn3 cd  bmin3 bmax3
// type: 0 sphere 1 ellipsoid 2 roundcone 3 roundbox 4 torus 5 cylinder 6 cappedcone
// op: 0 union (smooth k within group), 1 subtract (smooth k), 2 paint (colour only, soft k)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>

typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 r = { x, y, z }; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline v3 vmul(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float len(v3 a) { return sqrtf(dot(a, a)); }
static inline v3 nrm(v3 a) { float l = len(a); return l > 0 ? mul(a, 1.f / l) : a; }
static inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline v3 mixv(v3 a, v3 b, float t) { return add(a, mul(sub(b, a), t)); }
static inline float maxf(float a, float b) { return a > b ? a : b; }
static inline float minf(float a, float b) { return a < b ? a : b; }

typedef struct { int type, op, grp, mat; float k; v3 c; float R[9]; v3 s; float smin; v3 a, b; float r1, r2, rr; int clip; v3 cn; float cd; v3 bmin, bmax; } Prim;
typedef struct { v3 col; int kind; } Mat;
static Prim *P; static int NP; static Mat M[256]; static int NM;
static int W, H; static float PX, EL, AZ; static v3 TGT, LDIR;
// acceleration grid
static int GX, GY, GZ; static v3 G0; static float GC; static float GRES = 96.f; static int HAVEB = 0; static v3 BLO, BHI; static float MARG = 0.42f; static int **cell; static int *ncell;

static int PL = 0; static v3 PC; static float PR = 20.f, PTOP = 4.f; static int OCEAN = -1;
static int HN = 0; static float HX0, HZ0, HC; static float *HH; static unsigned char *HCOL;  // a heightfield of the land, with its colours
static inline float hfH(float x, float z) { float u = (x - HX0) / HC - 0.5f, v = (z - HZ0) / HC - 0.5f; if (u < 0 || v < 0 || u >= HN - 1 || v >= HN - 1) return -1.f; int i = (int)u, j = (int)v; float a = u - i, b = v - j; const float *r0 = HH + (long)j * HN + i, *r1 = r0 + HN; return (r0[0] * (1 - a) + r0[1] * a) * (1 - b) + (r1[0] * (1 - a) + r1[1] * a) * b; }
static inline v3 hfC(float x, float z) { float u = (x - HX0) / HC - 0.5f, v = (z - HZ0) / HC - 0.5f; if (u < 0) u = 0; if (v < 0) v = 0; if (u > HN - 1.001f) u = HN - 1.001f; if (v > HN - 1.001f) v = HN - 1.001f; int i = (int)u, j = (int)v; float a = u - i, b = v - j; v3 c = V(0, 0, 0); float w[4] = { (1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b }; long id[4] = { (long)j * HN + i, (long)j * HN + i + 1, (long)(j + 1) * HN + i, (long)(j + 1) * HN + i + 1 };
  for (int k = 0; k < 4; k++) { const unsigned char *q = HCOL + id[k] * 3; c = add(c, mul(V(q[0] / 255.f, q[1] / 255.f, q[2] / 255.f), w[k])); } return c; }
static float sd_local(const Prim *p, v3 q) {
  switch (p->type) {
  case 0: return len(q) - p->r1;
  case 1: { v3 r = p->a; float k0 = len(V(q.x / r.x, q.y / r.y, q.z / r.z)), k1 = len(V(q.x / (r.x * r.x), q.y / (r.y * r.y), q.z / (r.z * r.z))); return k1 > 1e-9f ? k0 * (k0 - 1.f) / k1 : -minf(r.x, minf(r.y, r.z)); }
  case 2: { // round cone a..b radii r1, r2 (IQ)
    v3 ba = sub(p->b, p->a); float l2 = dot(ba, ba), rr = p->r1 - p->r2, a2 = l2 - rr * rr, il2 = 1.f / l2;
    v3 pa = sub(q, p->a); float y = dot(pa, ba), z = y - l2; v3 xv = sub(mul(pa, l2), mul(ba, y)); float x2 = dot(xv, xv), y2 = y * y * l2, z2 = z * z * l2;
    float k = (rr > 0 ? 1.f : rr < 0 ? -1.f : 0.f) * rr * rr * x2;
    if ((z > 0 ? 1.f : -1.f) * a2 * z2 > k) return sqrtf(x2 + z2) * il2 - p->r2;
    if ((y > 0 ? 1.f : -1.f) * a2 * y2 < k) return sqrtf(x2 + y2) * il2 - p->r1;
    return (sqrtf(maxf(x2 * a2 * il2, 0.f)) + y * rr) * il2 - p->r1; }
  case 3: { v3 d = V(fabsf(q.x) - p->a.x + p->rr, fabsf(q.y) - p->a.y + p->rr, fabsf(q.z) - p->a.z + p->rr); return len(V(maxf(d.x, 0), maxf(d.y, 0), maxf(d.z, 0))) + minf(maxf(d.x, maxf(d.y, d.z)), 0.f) - p->rr; }
  case 4: { float qx = sqrtf(q.x * q.x + q.z * q.z) - p->r1; return sqrtf(qx * qx + q.y * q.y) - p->r2; }
  case 5: { float dx = sqrtf(q.x * q.x + q.z * q.z) - p->r1 + p->rr, dy = fabsf(q.y) - p->r2 + p->rr; return minf(maxf(dx, dy), 0.f) + sqrtf(maxf(dx, 0) * maxf(dx, 0) + maxf(dy, 0) * maxf(dy, 0)) - p->rr; }
  case 6: { // capped cone (IQ) with rounding
    float ra = p->r1 - p->rr, rb = p->r2 - p->rr; v3 ba = sub(p->b, p->a), pa = sub(q, p->a); float rba = rb - ra, baba = dot(ba, ba), papa = dot(pa, pa), paba = dot(pa, ba) / baba;
    float x = sqrtf(maxf(papa - paba * paba * baba, 0.f)), cax = maxf(0.f, x - ((paba < 0.5f) ? ra : rb)), cay = fabsf(paba - 0.5f) - 0.5f, kk = rba * rba + baba, f = clampf((rba * (x - ra) + paba * baba) / kk, 0.f, 1.f);
    float cbx = x - ra - f * rba, cby = paba - f, s = (cbx < 0.f && cay < 0.f) ? -1.f : 1.f;
    return s * sqrtf(minf(cax * cax + cay * cay * baba, cbx * cbx + cby * cby * baba)) - p->rr; }
  }
  return 1e9f;
}
static inline float sd_prim(const Prim *p, v3 w) {
  v3 d = sub(w, p->c); const float *R = p->R; // q = R^T d / s
  v3 q = V(R[0] * d.x + R[3] * d.y + R[6] * d.z, R[1] * d.x + R[4] * d.y + R[7] * d.z, R[2] * d.x + R[5] * d.y + R[8] * d.z);
  q = V(q.x / p->s.x, q.y / p->s.y, q.z / p->s.z);
  float r = sd_local(p, q) * p->smin;
  if (p->clip) { float c = dot(w, p->cn) - p->cd, k = 0.008f, h = clampf(0.5f - 0.5f * (c - r) / k, 0.f, 1.f); r = mixf(c, r, h) + k * h * (1.f - h); }
  return r;
}
static inline int fl1(float v) { v = v < -4.f ? -4.f : v > 1e6f ? 1e6f : v; return (int)floorf(v); }
static inline void cellOf(v3 p, int *ix, int *iy, int *iz) { *ix = fl1((p.x - G0.x) / GC); *iy = fl1((p.y - G0.y) / GC); *iz = fl1((p.z - G0.z) / GC); }
// distance (and colour when col != 0) at w
static float mapf(v3 w, v3 *col, int *hitMat) {
  int ix, iy, iz; cellOf(w, &ix, &iy, &iz);
  if (ix < 0 || iy < 0 || iz < 0 || ix >= GX || iy >= GY || iz >= GZ) {
    // outside the grid: distance to the grid box
    v3 lo = G0, hi = add(G0, V(GX * GC, GY * GC, GZ * GC)); v3 dd = V(maxf(maxf(lo.x - w.x, w.x - hi.x), 0), maxf(maxf(lo.y - w.y, w.y - hi.y), 0), maxf(maxf(lo.z - w.z, w.z - hi.z), 0));
    return len(dd) + 0.01f; }
  int id = (iz * GY + iy) * GX + ix, n = ncell[id]; const int *L = cell[id];
  float best = MARG, gd = 1e9f; v3 gc = V(0, 0, 0); int grp = -1, gm = -1, bestGrp = -1, bestMat = -1; v3 bestCol = V(0, 0, 0);
  for (int i = 0; i <= n; i++) {
    const Prim *p = i < n ? &P[L[i]] : 0;
    if (!p || p->grp != grp) { // close the group
      if (grp >= 0 && gd < best) { best = gd; bestGrp = grp; bestCol = gc; bestMat = gm; }
      if (!p) break; grp = p->grp; gd = 1e9f; gm = p->mat; gc = M[p->mat].col; }
    if (p->op == 2) continue;
    float d = sd_prim(p, w);
    if (p->op == 0) {
      if (p->k < 1e-5f) { if (d < gd) { gd = d; if (col) { gc = M[p->mat].col; gm = p->mat; } } }
      else { float h = clampf(0.5f + 0.5f * (d - gd) / p->k, 0.f, 1.f); float nd = mixf(d, gd, h) - p->k * h * (1.f - h); if (col) { gc = mixv(M[p->mat].col, gc, h); if (h < 0.5f) gm = p->mat; } gd = nd; }
    } else { float b = -d; if (p->k < 1e-5f) gd = maxf(gd, b); else { float h = clampf(0.5f - 0.5f * (b - gd) / p->k, 0.f, 1.f); gd = mixf(b, gd, h) + p->k * h * (1.f - h); } }
  }
  if (col && bestGrp >= 0) { // paints of the winning group
    for (int i = 0; i < n; i++) { const Prim *p = &P[L[i]]; if (p->op != 2 || p->grp != bestGrp) continue; float d = sd_prim(p, w), s = maxf(p->k, 0.002f), t = clampf(0.5f - 0.5f * d / s, 0.f, 1.f); t = t * t * (3 - 2 * t); if (t > 0) { bestCol = mixv(bestCol, M[p->mat].col, t); if (t > 0.5f) bestMat = p->mat; } }
    *col = bestCol; if (hitMat) *hitMat = bestMat; }
  return best;
}
static float map(v3 w, v3 *col, int *hitMat) {
  if (!PL) return mapf(w, col, hitMat);
  v3 d = sub(w, PC); float r = len(d), hz = sqrtf(d.x * d.x + d.z * d.z), th = atan2f(hz, d.y);
  float hx = hz > 1e-6f ? d.x / hz : 1.f, hzz = hz > 1e-6f ? d.z / hz : 0.f, s = PR * th;
  v3 f = V(PC.x + hx * s, r - PR, PC.z + hzz * s);
  float k = th > 1e-4f ? minf(1.f, sinf(th) / th * r / PR) : 1.f; k = maxf(k, 0.35f);
  v3 c1; int m1 = -1; float df = mapf(f, col ? &c1 : 0, col ? &m1 : 0) * k * 0.9f;
  float dsea = r - PR;  // the sea: a plain sphere at flat height 0
  if (HN) { float dh = (f.y - hfH(f.x, f.z)) * 0.6f * k; if (dh < df && dh < dsea) { if (col) { v3 c = hfC(f.x, f.z); *col = V(powf(c.x, 2.2f), powf(c.y, 2.2f), powf(c.z, 2.2f)); if (hitMat) *hitMat = 254; } return dh; } }
  if (dsea < df) { if (col) { *col = M[OCEAN].col; if (hitMat) *hitMat = OCEAN; } return dsea; }
  if (col) { *col = c1; if (hitMat) *hitMat = m1; }
  return df;
}
static float mapq(v3 w) { // for shadows and occlusion: empty cells do not count as near geometry
  if (!PL) return mapf(w, 0, 0);
  v3 d = sub(w, PC); float r = len(d), hz = sqrtf(d.x * d.x + d.z * d.z), th = atan2f(hz, d.y);
  float hx = hz > 1e-6f ? d.x / hz : 1.f, hzz = hz > 1e-6f ? d.z / hz : 0.f, s = PR * th;
  v3 f = V(PC.x + hx * s, r - PR, PC.z + hzz * s); float dsea = r - PR;
  float k0 = th > 1e-4f ? maxf(minf(1.f, sinf(th) / th * r / PR), 0.35f) : 1.f; if (HN) dsea = minf(dsea, (f.y - hfH(f.x, f.z)) * 0.6f * k0);
  { int ix, iy, iz; cellOf(f, &ix, &iy, &iz); if (ix < 0 || iy < 0 || iz < 0 || ix >= GX || iy >= GY || iz >= GZ) return dsea; }
  float raw = mapf(f, 0, 0);
  if (raw >= MARG * 0.999f) return dsea;
  float k = th > 1e-4f ? minf(1.f, sinf(th) / th * r / PR) : 1.f; k = maxf(k, 0.35f);
  return minf(raw * k * 0.9f, dsea);
}
static inline int outB(v3 q) { if (PL) return len(sub(q, PC)) > PR + PTOP; return q.x < G0.x || q.y < G0.y || q.z < G0.z || q.x > G0.x + GX * GC || q.y > G0.y + GY * GC || q.z > G0.z + GZ * GC; }
static v3 normal(v3 p) {
  const float e = 0.0012f; v3 k1 = V(1, -1, -1), k2 = V(-1, -1, 1), k3 = V(-1, 1, -1), k4 = V(1, 1, 1);
  return nrm(add(add(mul(k1, map(add(p, mul(k1, e)), 0, 0)), mul(k2, map(add(p, mul(k2, e)), 0, 0))), add(mul(k3, map(add(p, mul(k3, e)), 0, 0)), mul(k4, map(add(p, mul(k4, e)), 0, 0)))));
}
static float softShadow(v3 ro, v3 rd) {
  float res = 1.f, t = 0.02f;
  for (int i = 0; i < 96 && t < 14.f; i++) { v3 q = add(ro, mul(rd, t)); if (outB(q)) break; float h = mapq(q); if (h < 0.0008f) return 0.f; res = minf(res, h / minf(t / 9.f, MARG * 0.75f)); t += clampf(h, 0.012f, 0.35f); }
  return clampf(res, 0.f, 1.f);
}
static float ambOcc(v3 p, v3 n) {
  float occ = 0.f, sca = 1.f;
  for (int i = 1; i <= 6; i++) { float h = 0.02f + 0.055f * i, d = mapq(add(p, mul(n, h))); occ += (h - d) * sca; sca *= 0.72f; }
  return clampf(1.f - 1.9f * occ, 0.f, 1.f);
}
static inline float s2l(float c) { return c <= 0.04045f ? c / 12.92f : powf((c + 0.055f) / 1.055f, 2.4f); }
static inline float l2s(float c) { c = clampf(c, 0, 1); return c <= 0.0031308f ? c * 12.92f : 1.055f * powf(c, 1.f / 2.4f) - 0.055f; }
static inline float tonemap(float x) { // soft filmic shoulder
  const float a = 2.51f, b = 0.03f, c = 2.43f, d = 0.59f, e = 0.14f; return clampf((x * (a * x + b)) / (x * (c * x + d) + e), 0.f, 1.f); }

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: clay scene.txt out.rgba out.depth [ss] [out.pos]\n"); return 1; }
  int SS = argc > 4 ? atoi(argv[4]) : 2;
  FILE *f = fopen(argv[1], "r"); if (!f) return 1;
  int cap = 1024; P = malloc(sizeof(Prim) * cap); char line[4096];
  LDIR = nrm(V(-0.5f, 0.8f, 0.4f));
  while (fgets(line, sizeof line, f)) {
    if (line[0] == 'C') sscanf(line + 1, "%d %d %f %f %f %f %f %f", &W, &H, &PX, &EL, &AZ, &TGT.x, &TGT.y, &TGT.z);
    else if (line[0] == 'G') sscanf(line + 1, "%f", &GRES);
    else if (line[0] == 'F') { char fn[512]; sscanf(line + 1, "%d %f %f %f %511s", &HN, &HX0, &HZ0, &HC, fn); char p2[600]; snprintf(p2, 600, "%s.h", fn); FILE *fh = fopen(p2, "rb"); HH = malloc(sizeof(float) * HN * HN); fread(HH, sizeof(float), (size_t)HN * HN, fh); fclose(fh); snprintf(p2, 600, "%s.c", fn); fh = fopen(p2, "rb"); HCOL = malloc((size_t)HN * HN * 3); fread(HCOL, 1, (size_t)HN * HN * 3, fh); fclose(fh); M[254].col = V(0.5f, 0.5f, 0.5f); M[254].kind = 3; }
    else if (line[0] == 'S') { float r, g, b; sscanf(line + 1, "%f %f %f %f %f %f %f", &PC.x, &PC.z, &PR, &PTOP, &r, &g, &b); PC.y = -PR; PL = 1; OCEAN = 255; M[255].col = V(s2l(r), s2l(g), s2l(b)); M[255].kind = 0; }
    else if (line[0] == 'B') { sscanf(line + 1, "%f %f %f %f %f %f", &BLO.x, &BLO.y, &BLO.z, &BHI.x, &BHI.y, &BHI.z); HAVEB = 1; }
    else if (line[0] == 'L') { sscanf(line + 1, "%f %f %f", &LDIR.x, &LDIR.y, &LDIR.z); LDIR = nrm(LDIR); }
    else if (line[0] == 'M') { float r, g, b; int k; sscanf(line + 1, "%f %f %f %d", &r, &g, &b, &k); M[NM].col = V(s2l(r), s2l(g), s2l(b)); M[NM].kind = k; NM++; }
    else if (line[0] == 'P') {
      if (NP == cap) { cap *= 2; P = realloc(P, sizeof(Prim) * cap); }
      Prim *p = &P[NP]; float v[40]; int n = 0; char *s = line + 1, *e;
      for (; n < 40; n++) { v[n] = strtof(s, &e); if (e == s) break; s = e; }
      if (n < 40) { fprintf(stderr, "bad prim line (%d values)\n", n); continue; }
      p->type = (int)v[0]; p->op = (int)v[1]; p->grp = (int)v[2]; p->mat = (int)v[3]; p->k = v[4]; p->c = V(v[5], v[6], v[7]); for (int i = 0; i < 9; i++) p->R[i] = v[8 + i];
      p->s = V(v[17], v[18], v[19]); p->smin = minf(p->s.x, minf(p->s.y, p->s.z)); p->a = V(v[20], v[21], v[22]); p->b = V(v[23], v[24], v[25]); p->r1 = v[26]; p->r2 = v[27]; p->rr = v[28];
      p->clip = (int)v[29]; p->cn = V(v[30], v[31], v[32]); p->cd = v[33]; p->bmin = V(v[34], v[35], v[36]); p->bmax = V(v[37], v[38], v[39]);
      NP++; }
  }
  fclose(f);
  // grid over the union of bounds
  v3 lo = V(1e9, 1e9, 1e9), hi = V(-1e9, -1e9, -1e9);
  for (int i = 0; i < NP; i++) { lo = V(minf(lo.x, P[i].bmin.x), minf(lo.y, P[i].bmin.y), minf(lo.z, P[i].bmin.z)); hi = V(maxf(hi.x, P[i].bmax.x), maxf(hi.y, P[i].bmax.y), maxf(hi.z, P[i].bmax.z)); }
  if (HAVEB) { lo = BLO; hi = BHI; }
  v3 ext = sub(hi, lo); float mx = maxf(ext.x, maxf(ext.y, ext.z)); GC = mx / GRES; if (GC < 0.02f) GC = 0.02f;
  G0 = sub(lo, V(GC, GC, GC)); GX = (int)ceilf(ext.x / GC) + 2; GY = (int)ceilf(ext.y / GC) + 2; GZ = (int)ceilf(ext.z / GC) + 2;
  long NC = (long)GX * GY * GZ; ncell = calloc(NC, sizeof(int)); cell = calloc(NC, sizeof(int *)); int *capc = calloc(NC, sizeof(int));
  for (int i = 0; i < NP; i++) {
    float m = MARG + GC + P[i].k + 0.01f; int x0, y0, z0, x1, y1, z1; cellOf(sub(P[i].bmin, V(m, m, m)), &x0, &y0, &z0); cellOf(add(P[i].bmax, V(m, m, m)), &x1, &y1, &z1);
    #define CLI(v, n) v = v < 0 ? 0 : v > (n) - 1 ? (n) - 1 : v
    CLI(x0, GX); CLI(y0, GY); CLI(z0, GZ); CLI(x1, GX); CLI(y1, GY); CLI(z1, GZ);
    for (int z = z0; z <= z1; z++) for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { long id = ((long)z * GY + y) * GX + x; if (ncell[id] == capc[id]) { capc[id] = capc[id] ? capc[id] * 2 : 8; cell[id] = realloc(cell[id], sizeof(int) * capc[id]); } cell[id][ncell[id]++] = i; }
  }
  // camera
  float el = EL * (float)M_PI / 180.f, az = AZ * (float)M_PI / 180.f;
  v3 fwd = V(-cosf(el) * sinf(az), -sinf(el), -cosf(el) * cosf(az)), right = V(cosf(az), 0, -sinf(az)), up = V(-sinf(el) * sinf(az), cosf(el), -sinf(el) * cosf(az));
  int RW = W * SS, RH = H * SS; float px = PX * SS;
  unsigned char *out8 = calloc((size_t)W * H * 4, 1); float *outD = calloc((size_t)W * H, sizeof(float)), *outP = calloc((size_t)W * H * 3, sizeof(float));
  v3 keyC = V(1.0f, 0.90f, 0.76f), skyC = V(0.52f, 0.64f, 0.74f), bounce = V(0.42f, 0.34f, 0.24f);
  v3 glo = G0, ghi = add(G0, V(GX * GC, GY * GC, GZ * GC));
  #pragma omp parallel for schedule(dynamic, 1)
  for (int jo = 0; jo < H; jo++) {
    for (int io = 0; io < W; io++) {
      float ar = 0, ag = 0, ab = 0, aa = 0, dm = 1e9f; v3 pm = V(0, 0, 0);
      for (int sy = 0; sy < SS; sy++) for (int sx2 = 0; sx2 < SS; sx2++) {
      int j = jo * SS + sy, i = io * SS + sx2;
      float sx = (i + 0.5f - RW * 0.5f) / px, syy = (RH * 0.5f - j - 0.5f) / px;
      v3 ro = add(add(TGT, mul(right, sx)), mul(up, syy)); ro = sub(ro, mul(fwd, PL ? 200.f : 60.f));
      float t0 = 0, t1 = 1e9;
      { float o[3] = { ro.x, ro.y, ro.z }, d[3] = { fwd.x, fwd.y, fwd.z }, l[3] = { glo.x, glo.y, glo.z }, h[3] = { ghi.x, ghi.y, ghi.z };
        for (int a = 0; a < 3; a++) { if (fabsf(d[a]) < 1e-8f) { if (o[a] < l[a] || o[a] > h[a]) t0 = 1e9; continue; } float ta = (l[a] - o[a]) / d[a], tb = (h[a] - o[a]) / d[a]; if (ta > tb) { float s = ta; ta = tb; tb = s; } t0 = maxf(t0, ta); t1 = minf(t1, tb); } }
      if (PL) { v3 oc = sub(ro, PC); float bq = dot(oc, fwd), cq = dot(oc, oc) - (PR + PTOP) * (PR + PTOP), disc = bq * bq - cq; if (disc < 0) continue; float sq = sqrtf(disc); t0 = maxf(-bq - sq, 0.f); t1 = -bq + sq; }
      if (t0 > t1) continue;
      float t = t0; int hit = 0; v3 p;
      for (int s = 0; s < (PL ? 700 : 400) && t < t1; s++) { p = add(ro, mul(fwd, t)); float d = map(p, 0, 0); if (d < 0.0007f) { hit = 1; break; } t += d * 0.92f; }
      if (!hit) continue;
      for (int r = 0; r < 3; r++) { float d = map(p, 0, 0); p = add(p, mul(fwd, d)); t += d; }
      v3 base; int mi = 0; map(p, &base, &mi); v3 n = normal(p); int kind = M[mi].kind;
      v3 L = LDIR, Vw = mul(fwd, -1.f), Hh = nrm(add(L, Vw));
      float ndl = dot(n, L), wrap = kind == 3 ? 0.45f : kind == 4 ? 0.32f : 0.22f;
      float dif = clampf((ndl + wrap) / (1.f + wrap), 0.f, 1.f);
      float sh = getenv("NOSH") ? 1.f : ndl > -0.25f ? softShadow(add(p, mul(n, 0.006f)), L) : 0.f;
      float ao = getenv("NOAO") ? 1.f : ambOcc(p, n);
      float hemi = 0.5f + 0.5f * n.y;
      v3 lin = add(mul(keyC, 2.05f * dif * sh), add(mul(skyC, (0.62f + 0.38f * hemi) * 0.78f * ao), mul(bounce, maxf(-n.y, 0.f) * 0.5f * ao)));
      if (kind == 4) lin = add(lin, mul(V(0.5f, 0.16f, 0.08f), 0.5f * clampf(1.f - fabsf(ndl), 0, 1) * sh));
      v3 c = vmul(base, lin);
      float fres = powf(1.f - clampf(dot(n, Vw), 0, 1), 4.f);
      float gloss = 24.f, ks = 0.035f;
      if (kind == 1) { gloss = 60.f; ks = 0.55f; } else if (kind == 2) { gloss = 140.f; ks = 0.9f; } else if (kind == 5) { gloss = 90.f; ks = 0.7f; } else if (kind == 3) { ks = 0.02f; }
      float spec = ks * powf(maxf(dot(n, Hh), 0.f), gloss) * sh;
      v3 specC = kind == 1 ? mixv(V(1, 1, 1), base, 0.6f) : V(1, 0.97f, 0.9f);
      c = add(c, mul(specC, spec * 2.2f));
      c = add(c, mul(skyC, fres * 0.22f * ao));
      if (kind == 5) c = mixv(c, mul(skyC, 1.1f), 0.25f + 0.4f * fres);
      ar += l2s(tonemap(c.x * 0.8f)); ag += l2s(tonemap(c.y * 0.8f)); ab += l2s(tonemap(c.z * 0.8f)); aa += 1.f;
      if (t < dm) { dm = t; pm = p; }
      }
      size_t q = (size_t)jo * W + io; float nn = (float)(SS * SS);
      out8[q * 4 + 3] = (unsigned char)lroundf(clampf(aa / nn, 0, 1) * 255.f);
      if (aa > 0) { out8[q * 4] = (unsigned char)lroundf(clampf(ar / aa, 0, 1) * 255.f); out8[q * 4 + 1] = (unsigned char)lroundf(clampf(ag / aa, 0, 1) * 255.f); out8[q * 4 + 2] = (unsigned char)lroundf(clampf(ab / aa, 0, 1) * 255.f); }
      outD[q] = dm; outP[q * 3] = pm.x; outP[q * 3 + 1] = pm.y; outP[q * 3 + 2] = pm.z;
    }
  }
  FILE *o = fopen(argv[2], "wb"); fwrite(out8, 1, (size_t)W * H * 4, o); fclose(o);
  FILE *od = fopen(argv[3], "wb"); fwrite(outD, sizeof(float), (size_t)W * H, od); fclose(od);
  if (argc > 5) { FILE *op = fopen(argv[5], "wb"); fwrite(outP, sizeof(float), (size_t)W * H * 3, op); fclose(op); }
  fprintf(stderr, "prims %d grid %dx%dx%d cell %.3f\n", NP, GX, GY, GZ, GC);
  return 0;
}
