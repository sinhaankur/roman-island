// engine3d.js: Roma in real-time 3D. The city's clay primitives become meshes, bent onto a tiny planet,
// lit like clay with soft shadows, seen from a third-person camera that can turn any way.
// The game keeps working in flat coordinates (x, y, z around the island centre); this file only draws them.
(function () {
  'use strict';
  const b64 = s => { const bin = atob(s), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u; };
  const srgb = c => Math.pow(c / 255, 2.2);

  // ------------------------------------------------------------------ growable buffers
  class Buf { constructor(T, n) { this.T = T; this.a = new T(n); this.n = 0; } push(...v) { if (this.n + v.length > this.a.length) { const b = new this.T(Math.max(this.a.length * 2, this.n + v.length)); b.set(this.a); this.a = b; } for (const x of v) this.a[this.n++] = x; } view() { return this.a.subarray(0, this.n); } }

  // ------------------------------------------------------------------ meshing the primitives
  class Mesher {
    constructor() { this.P = new Buf(Float32Array, 1 << 20); this.N = new Buf(Int8Array, 1 << 20); this.C = new Buf(Uint8Array, 1 << 20); this.M = new Buf(Uint8Array, 1 << 20); this.I = new Buf(Uint32Array, 1 << 21); this.vc = 0; }
    begin(col, meta) { this.col = col; this.meta = meta; this.base = this.vc; }
    v(x, y, z, nx, ny, nz) { const l = Math.hypot(nx, ny, nz) || 1; this.P.push(x, y, z); this.N.push(Math.round(nx / l * 127), Math.round(ny / l * 127), Math.round(nz / l * 127), 0); this.C.push(this.col[0], this.col[1], this.col[2], this.col[3]); this.M.push(this.meta[0], this.meta[1], this.meta[2], this.meta[3] || 0); return this.vc++; }
    t(a, b, c) { this.I.push(a, b, c); }
    q(a, b, c, d) { this.I.push(a, b, c, a, c, d); }
  }
  // unit icospheres
  const ICO = (() => { const out = []; const t = (1 + Math.sqrt(5)) / 2; let V = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(p => { const l = Math.hypot(...p); return p.map(x => x / l); });
    let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
    out.push({ V: V.slice(), F: F.slice() });
    for (let lv = 0; lv < 2; lv++) { const cache = {}, nv = V.slice(); const mid = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; if (cache[k] != null) return cache[k]; const p = [0, 1, 2].map(i => (nv[a][i] + nv[b][i]) / 2), l = Math.hypot(...p); nv.push(p.map(x => x / l)); return cache[k] = nv.length - 1; };
      const nf = []; for (const [a, b, c] of F) { const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); } V = nv; F = nf; out.push({ V: V.slice(), F: F.slice() }); }
    return out; })();

  function mat3(R) { return R; }   // row-major: R[0..2] is row 0. local->world: w = R * l
  function mulR(R, x, y, z) { return [R[0] * x + R[1] * y + R[2] * z, R[3] * x + R[4] * y + R[5] * z, R[6] * x + R[7] * y + R[8] * z]; }

  function buildCity(data, mesher) {
    const head = new Uint16Array(b64(data.head).buffer), vals = new Int16Array(b64(data.vals).buffer), clipsRaw = new Int16Array(b64(data.clips).buffer);
    const clipOf = {}, clipPlanes = [[0, 0, 0, 0]];
    for (let i = 0; i < clipsRaw.length; i += 5) { clipOf[clipsRaw[i]] = clipPlanes.length; clipPlanes.push([clipsRaw[i + 1] / 32767, clipsRaw[i + 2] / 32767, clipsRaw[i + 3] / 32767, clipsRaw[i + 4] / 500]); }
    const M = mesher; let o = 0;
    const tri = (V0, V1, V2) => M.t(V0, V1, V2);
    for (let i = 0; i < data.n; i++) {
      const t = head[i * 4], op = head[i * 4 + 1], m = head[i * 4 + 2], ov = head[i * 4 + 3], mat = data.mats[m] || [200, 200, 200, 0];
      const hole = op === 1, tk = texKind(mat), col = hole ? [Math.round(mat[0] * 0.55), Math.round(mat[1] * 0.55), Math.round(mat[2] * 0.55), 6] : [mat[0], mat[1], mat[2], mat[3]];
      const ci = clipOf[i] || 0; M.begin(col, [ov, ci & 255, tk, ci >> 8]);
      const P = () => [vals[o++] / 500, vals[o++] / 500, vals[o++] / 500], S = () => vals[o++] / 1000, Rq = () => { const r = []; for (let k = 0; k < 9; k++) r.push(vals[o++] / 32767); return r; };
      if (t === 0) { const c = P(), r = S(); sphere(M, c, [r, r, r], null, r > 0.25 ? 2 : r > 0.06 ? 1 : 0); }
      else if (t === 1) { const c = P(), R = Rq(), a = [S(), S(), S()]; sphere(M, c, a, R, Math.max(...a) > 0.25 ? 2 : 1); }
      else if (t === 2) { const a = P(), b = P(), r1 = S(), r2 = S(); roundCone(M, a, b, r1, r2); }
      else if (t === 3) { const c = P(), R = Rq(), a = [S(), S(), S()], rr = S(); box(M, c, R, a, hole ? 0 : rr); }
      else if (t === 4) { const c = P(), R = Rq(), r1 = S(), r2 = S(); torus(M, c, R, r1, r2); }
      else if (t === 5) { const c = P(), R = Rq(), r1 = S(), r2 = S(), rr = S(); cylinder(M, c, R, r1, r2, rr); }
      else if (t === 6) { const c = P(), R = Rq(), s = [vals[o++] / 1000, vals[o++] / 1000, vals[o++] / 1000], a = [S(), S(), S()], b = [S(), S(), S()], r1 = S(), r2 = S(), rr = S(); ccone(M, c, R, s, a, b, r1, r2, rr); }
    }
    return clipPlanes;
  }
  function sphere(M, c, rad, R, lv) {
    const S = ICO[lv], base = M.vc;
    for (const p of S.V) { let x = p[0] * rad[0], y = p[1] * rad[1], z = p[2] * rad[2], nx = p[0] / rad[0], ny = p[1] / rad[1], nz = p[2] / rad[2];
      if (R) { [x, y, z] = mulR(R, x, y, z); [nx, ny, nz] = mulR(R, nx, ny, nz); } M.v(c[0] + x, c[1] + y, c[2] + z, nx, ny, nz); }
    for (const f of S.F) M.t(base + f[0], base + f[1], base + f[2]);
  }
  function frame(dx, dy, dz) { const l = Math.hypot(dx, dy, dz) || 1, a = [dx / l, dy / l, dz / l], h = Math.abs(a[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    let u = [a[1] * h[2] - a[2] * h[1], a[2] * h[0] - a[0] * h[2], a[0] * h[1] - a[1] * h[0]]; const lu = Math.hypot(...u); u = u.map(x => x / lu); const v = [a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0]]; return [a, u, v, l]; }
  function roundCone(M, A, B, r1, r2) {
    const [ax, u, v, L] = frame(B[0] - A[0], B[1] - A[1], B[2] - A[2]), seg = Math.max(r1, r2) > 0.12 ? 14 : 8, base = M.vc, sl = (r1 - r2) / Math.max(L, 1e-4);
    for (let k = 0; k <= 1; k++) { const P = k ? B : A, r = k ? r2 : r1; for (let i = 0; i < seg; i++) { const ph = i / seg * Math.PI * 2, cx = Math.cos(ph), sx = Math.sin(ph), d = [u[0] * cx + v[0] * sx, u[1] * cx + v[1] * sx, u[2] * cx + v[2] * sx];
      M.v(P[0] + d[0] * r, P[1] + d[1] * r, P[2] + d[2] * r, d[0] + ax[0] * sl, d[1] + ax[1] * sl, d[2] + ax[2] * sl); } }
    for (let i = 0; i < seg; i++) { const j = (i + 1) % seg; M.q(base + i, base + j, base + seg + j, base + seg + i); }
    // ends: half-spheres when thick, flat caps when thin
    for (const [P, r, s] of [[A, r1, -1], [B, r2, 1]]) { if (r <= 0.0005) continue;
      if (r > 0.045) sphere(M, P, [r, r, r], null, r > 0.2 ? 1 : 0);
      else { const c0 = M.vc; M.v(P[0], P[1], P[2], ax[0] * s, ax[1] * s, ax[2] * s); const rb = s < 0 ? base : base + seg; for (let i = 0; i < seg; i++) { const j = (i + 1) % seg; if (s < 0) M.t(c0, rb + j, rb + i); else M.t(c0, rb + i, rb + j); } } }
  }
  function box(M, c, R, a, rr) {
    const faces = [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]];
    if (rr < 0.012) {
      for (const [ax, s] of faces) { const u = (ax + 1) % 3, w = (ax + 2) % 3, base = M.vc, n = [0, 0, 0]; n[ax] = s; const nw = mulR(R, n[0], n[1], n[2]);
        for (const [pu, pw] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const l = [0, 0, 0]; l[ax] = s * a[ax]; l[u] = pu * a[u]; l[w] = pw * a[w]; const p = mulR(R, l[0], l[1], l[2]); M.v(c[0] + p[0], c[1] + p[1], c[2] + p[2], nw[0], nw[1], nw[2]); }
        if (s > 0) M.q(base, base + 1, base + 2, base + 3); else M.q(base, base + 3, base + 2, base + 1); }
      return; }
    // rounded: a 4x4 grid on each face, edge rows pushed onto the rounding
    const g = [-1, -0.5, 0.5, 1], inner = a.map(x => Math.max(x - rr, 0.0005));
    for (const [ax, s] of faces) { const u = (ax + 1) % 3, w = (ax + 2) % 3, base = M.vc;
      for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const pu = g[i], pw = g[j], q = [0, 0, 0];
        const map = (p, k) => Math.abs(p) > 0.5 ? Math.sign(p) * (inner[k] + rr * 0.0) : p * 2 * inner[k] * 0.5;  // ring sits at the edge of the inner box
        q[ax] = s * inner[ax]; q[u] = map(pu, u); q[w] = map(pw, w);
        const d = [0, 0, 0]; d[ax] = s; if (Math.abs(pu) > 0.75) d[u] = Math.sign(pu); if (Math.abs(pw) > 0.75) d[w] = Math.sign(pw); const dl = Math.hypot(...d);
        const l = [q[0] + d[0] / dl * rr, q[1] + d[1] / dl * rr, q[2] + d[2] / dl * rr], p = mulR(R, l[0], l[1], l[2]), n = mulR(R, d[0], d[1], d[2]);
        M.v(c[0] + p[0], c[1] + p[1], c[2] + p[2], n[0], n[1], n[2]); }
      for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) { const k = base + j * 4 + i; if (s > 0) M.q(k, k + 1, k + 5, k + 4); else M.q(k, k + 4, k + 5, k + 1); } }
  }
  function cylinder(M, c, R, r, h, rr) {
    const seg = r > 0.2 ? 20 : r > 0.06 ? 12 : 8, base = M.vc, rr2 = Math.min(rr, r * 0.9, h * 0.9);
    const rings = rr2 > 0.01 ? [[0, -h, 0, -1], [r - rr2, -h, 0, -1], [r, -h + rr2, 0.7, -0.7], [r, h - rr2, 0.7, 0.7], [r - rr2, h, 0, 1], [0, h, 0, 1]] : [[0, -h, 0, -1], [r, -h, 0, -1], [r, -h, 1, 0], [r, h, 1, 0], [r, h, 0, 1], [0, h, 0, 1]];
    for (const [rad, y, nr, ny] of rings) for (let i = 0; i < seg; i++) { const ph = i / seg * Math.PI * 2, cx = Math.cos(ph), sz = Math.sin(ph), p = mulR(R, cx * rad, y, sz * rad), n = mulR(R, cx * nr, ny, sz * nr); M.v(c[0] + p[0], c[1] + p[1], c[2] + p[2], n[0], n[1], n[2]); }
    for (let k = 0; k < rings.length - 1; k++) { if (k === 1 && rr2 <= 0.01) continue; if (k === 3 && rr2 <= 0.01) continue; for (let i = 0; i < seg; i++) { const j = (i + 1) % seg, a0 = base + k * seg; M.q(a0 + i, a0 + seg + i, a0 + seg + j, a0 + j); } }
  }
  function torus(M, c, R, Rr, r) {
    const su = 18, sv = 8, base = M.vc;
    for (let i = 0; i < su; i++) for (let j = 0; j < sv; j++) { const u = i / su * Math.PI * 2, v = j / sv * Math.PI * 2, cu = Math.cos(u), suu = Math.sin(u), cv = Math.cos(v), svv = Math.sin(v);
      const l = [(Rr + r * cv) * cu, r * svv, (Rr + r * cv) * suu], n = [cv * cu, svv, cv * suu], p = mulR(R, ...l), nw = mulR(R, ...n); M.v(c[0] + p[0], c[1] + p[1], c[2] + p[2], nw[0], nw[1], nw[2]); }
    for (let i = 0; i < su; i++) for (let j = 0; j < sv; j++) { const i2 = (i + 1) % su, j2 = (j + 1) % sv; M.q(base + i * sv + j, base + i * sv + j2, base + i2 * sv + j2, base + i2 * sv + j); }
  }
  function ccone(M, c, R, s, A, B, r1, r2, rr) {
    const [ax, u, v, L] = frame(B[0] - A[0], B[1] - A[1], B[2] - A[2]), seg = Math.max(r1, r2) * Math.max(s[0], s[2]) > 0.5 ? 28 : 16, base = M.vc, sl = (r1 - r2) / Math.max(L, 1e-4);
    const W = (l) => { const q = [l[0] * s[0], l[1] * s[1], l[2] * s[2]], p = mulR(R, q[0], q[1], q[2]); return [c[0] + p[0], c[1] + p[1], c[2] + p[2]]; };
    const Nw = (n) => { const q = [n[0] / s[0], n[1] / s[1], n[2] / s[2]]; return mulR(R, q[0], q[1], q[2]); };
    // rings: bottom centre, bottom edge (cap normal), bottom edge (side normal), top edge (side), top edge (cap), top centre
    const ring = (P, r, nmode, sign) => { for (let i = 0; i < seg; i++) { const ph = i / seg * Math.PI * 2, cx = Math.cos(ph), sx = Math.sin(ph), d = [u[0] * cx + v[0] * sx, u[1] * cx + v[1] * sx, u[2] * cx + v[2] * sx];
      const l = [P[0] + d[0] * r, P[1] + d[1] * r, P[2] + d[2] * r], n = nmode ? [d[0] + ax[0] * sl, d[1] + ax[1] * sl, d[2] + ax[2] * sl] : [ax[0] * sign, ax[1] * sign, ax[2] * sign]; const w = W(l), nw = Nw(n); M.v(w[0], w[1], w[2], nw[0], nw[1], nw[2]); } };
    const cb = M.vc; { const w = W(A), nw = Nw([-ax[0], -ax[1], -ax[2]]); M.v(w[0], w[1], w[2], nw[0], nw[1], nw[2]); }
    const r0 = M.vc; ring(A, r1, false, -1); const r1i = M.vc; ring(A, r1, true, 0); const r2i = M.vc; ring(B, r2, true, 0); const r3i = M.vc; ring(B, r2, false, 1);
    const ct = M.vc; { const w = W(B), nw = Nw(ax); M.v(w[0], w[1], w[2], nw[0], nw[1], nw[2]); }
    for (let i = 0; i < seg; i++) { const j = (i + 1) % seg; M.t(cb, r0 + j, r0 + i); M.q(r1i + i, r1i + j, r2i + j, r2i + i); M.t(ct, r3i + i, r3i + j); }
  }

  // ------------------------------------------------------------------ the ground: a heightfield with its painted colours
  function buildGround(data, mesher) {
    const G = data.ground, n = G.n, half = G.half, h = new Uint16Array(b64(G.h).buffer), M = mesher, cell = 2 * half / n;
    const H = (i, j) => h[clampI(j, n) * n + clampI(i, n)] / 8000 - 3.0; function clampI(v, n) { return v < 0 ? 0 : v > n - 1 ? n - 1 : v; }
    M.begin([255, 255, 255, 7], [0, 0, 7]); const base = M.vc;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = -half + (i + 0.5) * cell, z = -half + (j + 0.5) * cell, y = H(i, j); const nx = (H(i - 1, j) - H(i + 1, j)) / (2 * cell), nz = (H(i, j - 1) - H(i, j + 1)) / (2 * cell); M.v(x, y, z, nx, 1, nz); }
    for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) { const k = base + j * n + i; if (H(i, j) < -2.5 && H(i + 1, j + 1) < -2.5 && H(i + 1, j) < -2.5 && H(i, j + 1) < -2.5) continue; M.q(k, k + n, k + n + 1, k + 1); }
    return { half: half };
  }

  function buildWorld(W, M) {
    const t = (1 + Math.sqrt(5)) / 2; let V = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(p => { const l = Math.hypot(...p); return p.map(x => x / l); });
    let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
    for (let lv = 0; lv < W.sub; lv++) { const cache = new Map(), nv = V.slice(); const mid = (a, b) => { const k = a < b ? a * 1e6 + b : b * 1e6 + a; let r = cache.get(k); if (r != null) return r; const p = [(nv[a][0] + nv[b][0]) / 2, (nv[a][1] + nv[b][1]) / 2, (nv[a][2] + nv[b][2]) / 2], l = Math.hypot(...p); nv.push([p[0] / l, p[1] / l, p[2] / l]); r = nv.length - 1; cache.set(k, r); return r; };
      const nf = []; for (const [a, b, c] of F) { const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); } V = nv; F = nf; }
    const h = new Uint16Array(b64(W.h).buffer), R = W.R, n = V.length, wp = new Float32Array(n * 3), nr = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const v = V[i], hh = h[i] / 10000 - 2, r = R + hh; wp[i * 3] = v[0] * r; wp[i * 3 + 1] = v[1] * r - R; wp[i * 3 + 2] = v[2] * r; }
    for (const [a, b, c] of F) { const ax = wp[b * 3] - wp[a * 3], ay = wp[b * 3 + 1] - wp[a * 3 + 1], az = wp[b * 3 + 2] - wp[a * 3 + 2], bx = wp[c * 3] - wp[a * 3], by = wp[c * 3 + 1] - wp[a * 3 + 1], bz = wp[c * 3 + 2] - wp[a * 3 + 2]; const nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; for (const k of [a, b, c]) { nr[k * 3] += nx; nr[k * 3 + 1] += ny; nr[k * 3 + 2] += nz; } }
    M.begin([255, 255, 255, 8], [0, 0, 8, 0]); const base = M.vc;
    for (let i = 0; i < n; i++) { const v = V[i], th = Math.acos(Math.max(-1, Math.min(1, v[1]))), hz = Math.hypot(v[0], v[2]), dx = hz > 1e-9 ? v[0] / hz : 1, dz = hz > 1e-9 ? v[2] / hz : 0; let nx = nr[i * 3], ny = nr[i * 3 + 1], nz = nr[i * 3 + 2]; const dd = nx * v[0] + ny * v[1] + nz * v[2]; if (dd < 0) { nx = -nx; ny = -ny; nz = -nz; }
      M.v(dx * th * R, h[i] / 10000 - 2, dz * th * R, nx, ny, nz); }
    for (const [a, b, c] of F) { const ha = h[a] / 10000 - 2, hb = h[b] / 10000 - 2, hc = h[c] / 10000 - 2; if (ha < -0.3 && hb < -0.3 && hc < -0.3) continue; M.t(base + a, base + b, base + c); }
  }
  // ------------------------------------------------------------------ shaders
  const BEND = `
uniform float uR;
vec3 bend(vec3 p) { float s = length(p.xz); float th = s / uR; vec2 d = s > 1e-5 ? p.xz / s : vec2(1.0, 0.0); float r = uR + p.y; return vec3(d.x * sin(th) * r, cos(th) * r - uR, d.y * sin(th) * r); }
vec3 bendN(vec3 p, vec3 n) { float s = length(p.xz); float th = s / uR; vec2 d = s > 1e-5 ? p.xz / s : vec2(1.0, 0.0); vec3 up = vec3(d.x * sin(th), cos(th), d.y * sin(th)), tr = vec3(d.x * cos(th), -sin(th), d.y * cos(th)), ta = vec3(-d.y, 0.0, d.x);
  return normalize(tr * dot(n.xz, d) + ta * dot(n.xz, vec2(-d.y, d.x)) + up * n.y); }`;
  const FADE_R = '(0.16 + 0.72 * t / Lp)';
  const VS = `#version 300 es
precision highp float;
in vec3 aPos; in vec3 aNor; in vec4 aCol; in vec4 aMeta;
uniform mat4 uVP; uniform mat4 uLVP; uniform int uMask; uniform float uGround;
out vec3 vW; out vec3 vN; out vec4 vCol; out vec3 vFlat; out vec4 vL; out float vClip; out float vKind; out vec3 vNF;
${BEND}
void main() {
  int ov = int(aMeta.x + 0.5);
  if (ov > 0 && ((uMask >> (ov - 1)) & 1) == 0) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); return; }
  vec3 w = bend(aPos); vW = w; vNF = aNor; vN = (aMeta.z > 7.5 && aMeta.z < 9.5) ? aNor : bendN(aPos, aNor); vCol = aCol; vFlat = aPos; vClip = aMeta.y + aMeta.w * 256.0; vKind = aMeta.z;
  vL = uLVP * vec4(w, 1.0); gl_Position = uVP * vec4(w, 1.0);
}`;
  const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 vW; in vec3 vN; in vec4 vCol; in vec3 vFlat; in vec4 vL; in float vClip; in float vKind; in vec3 vNF;
uniform int uDetail; uniform vec3 uFadeP; uniform float uFade;
uniform float uR; uniform vec3 uSun; uniform vec3 uCam; uniform highp sampler2D uClipTex; uniform sampler2D uWorldTex; uniform float uWHalf; uniform sampler2DShadow uShadow; uniform sampler2D uGroundTex; uniform float uHalf; uniform vec3 uSky; uniform vec3 uFogCol; uniform float uFog; uniform float uNight; uniform vec3 uLamp; uniform float uLampOn; uniform float uOver; uniform float uWet; uniform float uSnow; uniform float uFlash;
out vec4 o;
uniform int uTaps; uniform float uTexel;
float h12(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h12(i), h12(i + vec2(1.0, 0.0)), f.x), mix(h12(i + vec2(0.0, 1.0)), h12(i + vec2(1.0, 1.0)), f.x), f.y); }
float jointOf(vec2 fq, vec2 b) { return min(min(fq.x, 1.0 - fq.x) * b.x, min(fq.y, 1.0 - fq.y) * b.y); }
// the surface of each material, drawn from the position on the model (so it never swims): stone courses, bricks, tiles, slabs, plaster, wood, leaves
vec3 surf(vec3 base, int tk, vec3 nf, vec3 P, float dist, float px, out float jd) {
  // fade the pattern out by distance and wherever a pixel covers too much surface for it (no shimmer, no moire)
  jd = 0.0; float fade = (1.0 - smoothstep(7.0, 26.0, dist)) * (1.0 - smoothstep(0.012, 0.035, px)); if (fade <= 0.0) return base;
  bool vert = abs(nf.y) < 0.5; vec2 uv; if (vert) { vec2 t = normalize(vec2(-nf.z, nf.x) + 1e-5); uv = vec2(dot(P.xz, t), P.y); } else uv = P.xz;
  float n = vn2(uv * 5.0) * 0.6 + vn2(uv * 11.0) * 0.4, k = 1.0;
  if (tk == 10) { vec2 b = vec2(0.36, 0.17); float row = floor(uv.y / b.y); vec2 q = vec2(uv.x / b.x + 0.5 * mod(row, 2.0), uv.y / b.y); float j = 1.0 - smoothstep(0.004, 0.013, jointOf(fract(q), b)); jd = j * 0.8; k = (0.86 + 0.2 * h12(floor(q))) * (1.0 - 0.22 * j) * (0.94 + 0.1 * n); }
  else if (tk == 11) {
    if (!vert) { vec2 t = normalize(nf.xz + 1e-5); float a = dot(P.xz, vec2(-t.y, t.x)); k = (0.9 + 0.16 * h12(floor(vec2(a / 0.12, P.y / 0.09)))) * (0.9 + 0.14 * vn2(vec2(a, P.y) * 2.5)); }   // the tiles are modelled: only their colour varies, and the weather
    else { vec2 b = vec2(0.14, 0.055); float row = floor(uv.y / b.y); vec2 q = vec2(uv.x / b.x + 0.5 * mod(row, 2.0), uv.y / b.y); float m = 1.0 - smoothstep(0.004, 0.009, jointOf(fract(q), b)); base = mix(base * (0.88 + 0.22 * h12(floor(q))), vec3(0.6, 0.55, 0.47), m * 0.7 * fade); k = 0.95 + 0.08 * n; } }
  else if (tk == 12) { vec2 q = uv / 0.55; float j = 0.6 * (1.0 - smoothstep(0.003, 0.009, jointOf(fract(q), vec2(0.55)))), vein = smoothstep(0.97, 1.0, sin((uv.x * 1.3 + uv.y) * 5.0 + vn2(uv * 1.6) * 4.0) * 0.5 + 0.5); jd = j * 0.6; k = (1.0 - 0.16 * j) * (1.0 - 0.05 * vein) * (0.96 + 0.07 * h12(floor(q))) * (0.97 + 0.05 * n); }
  else if (tk == 13) { vec2 b = vec2(0.26, 0.2); float row = floor(uv.y / b.y); vec2 q = vec2(uv.x / b.x + 0.37 * row, uv.y / b.y); float j = 1.0 - smoothstep(0.006, 0.016, jointOf(fract(q), b)); jd = j; k = (0.86 + 0.22 * h12(floor(q))) * (1.0 - 0.35 * j) * (0.92 + 0.13 * n); }
  else if (tk == 14) { k = (0.88 + 0.15 * vn2(uv * 1.6) + 0.06 * vn2(uv * 6.0)) * mix(0.8, 1.0, smoothstep(0.0, 0.42, P.y)); }
  else if (tk == 15) { float g = sin((vert ? uv.y : uv.x) * 90.0 + vn2(uv * vec2(3.0, 30.0)) * 6.0) * 0.5 + 0.5, pl = fract((vert ? uv.x : uv.y) / 0.12); jd = 1.0 - smoothstep(0.0, 0.05, min(pl, 1.0 - pl)); k = (0.88 + 0.14 * g) * (1.0 - 0.25 * jd); }
  else if (tk == 3) { k = 0.8 + 0.32 * vn2(P.xz * 9.0 + P.y * 7.0); }
  jd *= fade; return base * mix(1.0, k, fade);
}
float shadow(vec4 L) { vec3 p = L.xyz / L.w * 0.5 + 0.5; if (p.x < 0.0 || p.y < 0.0 || p.x > 1.0 || p.y > 1.0 || p.z > 1.0) return 1.0; float z = p.z - 0.0015;
  if (uTaps <= 1) return texture(uShadow, vec3(p.xy, z));
  vec2 t = vec2(uTexel * 1.4);
  if (uTaps <= 4) { return 0.25 * (texture(uShadow, vec3(p.xy + vec2(-0.5, -0.5) * t, z)) + texture(uShadow, vec3(p.xy + vec2(0.5, -0.5) * t, z)) + texture(uShadow, vec3(p.xy + vec2(-0.5, 0.5) * t, z)) + texture(uShadow, vec3(p.xy + vec2(0.5, 0.5) * t, z))); }
  float s = 0.0; for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) s += texture(uShadow, vec3(p.xy + vec2(i, j) * t, z)); return s / 9.0; }
void main() {
  int ci = int(vClip + 0.5); if (ci > 0) { vec4 c = texelFetch(uClipTex, ivec2(ci % 256, ci / 256), 0); if (dot(vFlat, c.xyz) > c.w + 0.002) discard; }
  int kind = int(vKind + 0.5), tk = kind; if (kind >= 10) kind = 0;
  // whatever stands between the camera and Lucius fades out (a screen-door pattern), so he is never lost behind a roof
  if (uFade > 0.0 && kind != 7 && kind != 8) { vec3 ab = uFadeP - uCam; float Lp = length(ab); vec3 dr = ab / Lp; float t = dot(vW - uCam, dr);
    if (t > 0.0 && t < Lp - 0.45) { float dd = length(vW - uCam - dr * t), rr = ${FADE_R}, a = (1.0 - smoothstep(rr * 0.5, rr, dd)) * uFade;
      if (a > 0.0) { ivec2 g = ivec2(gl_FragCoord.xy) & 3; int bi = (g.x & 1) * 8 + (g.y & 1) * 4 + (g.x >> 1) * 2 + (g.y >> 1); float bv = (float(((bi * 9) & 15)) + 0.5) / 16.0; if (bv < a * 0.88) discard; } } }
  // anything right in front of the lens melts away, so a wall behind the low camera never fills the picture
  if (uFade > 0.0 && kind != 7 && kind != 8) { float dc = length(vW - uCam); if (dc < 1.7) { ivec2 g2 = ivec2(gl_FragCoord.xy) & 3; int b2 = (g2.x & 1) * 8 + (g2.y & 1) * 4 + (g2.x >> 1) * 2 + (g2.y >> 1); if ((float((b2 * 9) & 15) + 0.5) / 16.0 < 1.0 - smoothstep(0.9, 1.7, dc)) discard; } }
  vec3 base = pow(vCol.rgb, vec3(2.2));
  if (kind == 8) { base = pow(texture(uWorldTex, (vFlat.xz + uWHalf) / (2.0 * uWHalf)).rgb, vec3(2.2)) * 0.8; }
  if (kind == 7) { base = pow(texture(uGroundTex, (vFlat.xz + uHalf) / (2.0 * uHalf)).rgb, vec3(2.2)) * 0.9; }
  float pxw = length(fwidth(vFlat)), jd = 0.0; if (uDetail > 0 && (tk >= 10 || tk == 3)) base = surf(base, tk, normalize(vNF), vFlat, length(vW - uCam), pxw, jd);
  vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N;
  vec3 V = normalize(uCam - vW), L = normalize(uSun), Hh = normalize(L + V);
  float wrap = kind == 3 ? 0.45 : kind == 4 ? 0.32 : 0.22, ndl = dot(N, L), dif = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
  float sh = shadow(vL);
  vec3 upP = normalize(vW + vec3(0.0, uR, 0.0));
  float hemi = 0.5 + 0.5 * dot(N, upP);
  float ao = (kind == 7 || kind == 8) ? 1.0 : (0.55 + 0.45 * smoothstep(0.36, 1.05, vFlat.y)) * (1.0 - 0.35 * jd);
  float upn = max(dot(N, upP), 0.0), flat_ = smoothstep(0.55, 0.9, upn);
  if (uSnow > 0.0 && kind != 2) base = mix(base, vec3(0.86, 0.89, 0.94), uSnow * flat_ * (kind == 8 ? 0.75 : 0.92));
  if (uWet > 0.0 && kind != 2) base *= 1.0 - 0.32 * uWet * flat_;
  vec3 keyC = vec3(1.0, 0.88, 0.72), skyC = uSky, bounce = vec3(0.5, 0.38, 0.25);
  float day = 1.0 - uNight;
  float sunK = 1.0 - 0.82 * uOver; sh = mix(sh, 1.0, 0.6 * uOver);
  vec3 lin = keyC * 2.3 * dif * sh * day * sunK + skyC * (0.55 + 0.45 * hemi) * 0.66 * ao * (0.75 * day + 0.3) * (1.0 + 0.55 * uOver) + vec3(0.7, 0.76, 1.0) * uFlash * 1.6 + bounce * max(-dot(N, upP), 0.0) * 0.5 * ao;
  if (kind == 4) lin += vec3(0.5, 0.16, 0.08) * 0.5 * clamp(1.0 - abs(ndl), 0.0, 1.0) * sh * day;
  if (uLampOn > 0.0) { float dl = length(vW - uLamp); lin += vec3(1.0, 0.62, 0.3) * uLampOn * 2.2 / (1.0 + dl * dl * 1.6) * clamp(dot(N, normalize(uLamp - vW)) * 0.7 + 0.3, 0.0, 1.0); }
  vec3 c = base * lin;
  float gloss = 24.0, ks = 0.035; if (kind == 1) { gloss = 60.0; ks = 0.55; } else if (kind == 2) { gloss = 140.0; ks = 0.9; } else if (kind == 5) { gloss = 90.0; ks = 0.7; } else if (kind == 3) ks = 0.02;
  c += vec3(1.0, 0.97, 0.9) * ks * pow(max(dot(N, Hh), 0.0), gloss) * sh * 2.0 * day * sunK;
  float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.0); c += skyC * fres * (0.2 + 1.1 * uWet * flat_);
  if (uWet > 0.0) c += vec3(0.9, 0.92, 0.95) * 0.5 * uWet * flat_ * pow(max(dot(reflect(-V, N), upP), 0.0), 18.0) * day;
  if (kind == 6) c = vec3(0.075, 0.058, 0.046) * (0.45 + 0.55 * day) * (0.75 + 0.25 * (1.0 - smoothstep(0.0, 1.2, vFlat.y)));   // openings: a deep warm shade inside, not a black hole
  c *= 0.8; c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
  c = pow(c, vec3(1.0 / 2.2)); c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 1.1 - 0.48 * uOver);
  float d = length(vW - uCam); float f = 1.0 - exp(-max(d - 12.0, 0.0) * uFog);
  o = vec4(mix(c, uFogCol, clamp(f, 0.0, 0.85 + 0.12 * uOver)), 1.0);
}`;
  const VS_SH = `#version 300 es
precision highp float; in vec3 aPos; in vec4 aMeta; uniform mat4 uLVP; uniform int uMask; ${BEND}
void main() { int ov = int(aMeta.x + 0.5); if (ov > 0 && ((uMask >> (ov - 1)) & 1) == 0) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); return; } gl_Position = uLVP * vec4(bend(aPos), 1.0); }`;
  const FS_SH = `#version 300 es
precision mediump float; void main() {}`;
  const VS_SEA = `#version 300 es
precision highp float; in vec3 aPos; uniform mat4 uVP; uniform float uR; out vec3 vW; void main() { vec3 w = aPos * (uR - 0.06) - vec3(0.0, uR, 0.0); vW = w; gl_Position = uVP * vec4(w, 1.0); }`;
  const FS_SEA = `#version 300 es
precision highp float; in vec3 vW; uniform vec3 uCam; uniform vec3 uSun; uniform float uR; uniform vec3 uFogCol; uniform float uFog; uniform float uNight; uniform float uTime; uniform float uOver; uniform float uWind; uniform float uFlash; out vec4 o;
void main() { vec3 N = normalize(vW + vec3(0.0, uR, 0.0)); float ch = 1.0 + 1.6 * uWind; float w = sin(vW.x * 2.1 * ch + uTime * 0.9 * ch) * sin(vW.z * 1.7 * ch - uTime * 0.7 * ch) + uWind * 0.6 * sin(vW.x * 7.3 - uTime * 2.6) * sin(vW.z * 6.1 + uTime * 2.1); N = normalize(N + vec3(w * 0.04, 0.0, w * 0.03) * (1.0 + uWind));
  vec3 V = normalize(uCam - vW), L = normalize(uSun), H = normalize(L + V); float day = 1.0 - uNight;
  vec3 base = mix(vec3(0.37, 0.62, 0.65), vec3(0.36, 0.45, 0.48), uOver); float dif = clamp(dot(N, L) * 0.5 + 0.5, 0.0, 1.0); vec3 c = base * (0.55 + 0.55 * dif) * (0.35 + 0.65 * day) * (1.0 - 0.18 * uOver) + vec3(0.7, 0.76, 1.0) * uFlash * 0.6;
  c += vec3(1.0) * pow(max(dot(N, H), 0.0), 80.0) * 0.5 * day * (1.0 - 0.9 * uOver); c += vec3(0.9) * uWind * smoothstep(0.55, 0.95, w) * 0.35; float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.0); c = mix(c, vec3(0.85, 0.93, 0.92) * (0.3 + 0.7 * day), fres * 0.5);
  float d = length(vW - uCam); float f = 1.0 - exp(-max(d - 12.0, 0.0) * uFog); o = vec4(mix(c, uFogCol, clamp(f, 0.0, 0.85)), 1.0); }`;
  // ambient occlusion: a depth-only pass of the world at half size, then the occlusion of each pixel from 8 to 12 samples
  // in the half-sphere over its surface, then multiplied over the picture (blurred a little) before the people are drawn
  const VS_DEP = `#version 300 es
precision highp float; in vec3 aPos; in vec4 aMeta; uniform mat4 uLVP; uniform int uMask; out vec3 vW; out float vK; ${BEND}
void main() { int ov = int(aMeta.x + 0.5); if (ov > 0 && ((uMask >> (ov - 1)) & 1) == 0) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); return; } vW = bend(aPos); vK = aMeta.z; gl_Position = uLVP * vec4(vW, 1.0); }`;
  const FS_DEP = `#version 300 es
precision highp float; in vec3 vW; in float vK; uniform vec3 uCam; uniform vec3 uFadeP; uniform float uFade;
void main() { int kind = int(vK + 0.5); if (uFade > 0.0 && kind != 7 && kind != 8 && length(vW - uCam) < 1.3) discard; if (uFade > 0.0 && kind != 7 && kind != 8) { vec3 ab = uFadeP - uCam; float Lp = length(ab); vec3 dr = ab / Lp; float t = dot(vW - uCam, dr);
  if (t > 0.0 && t < Lp - 0.45) { float dd = length(vW - uCam - dr * t), rr = ${FADE_R}; if ((1.0 - smoothstep(rr * 0.5, rr, dd)) * uFade > 0.4) discard; } } }`;
  const VS_Q = `#version 300 es
in vec2 aP; out vec2 vUV; void main() { vUV = aP * 0.5 + 0.5; gl_Position = vec4(aP, 0.0, 1.0); }`;
  const FS_AO = `#version 300 es
precision highp float; in vec2 vUV; uniform highp sampler2D uDepth; uniform mat4 uVP; uniform mat4 uIVP; uniform vec3 uCam; uniform int uN; uniform float uRad; uniform vec2 uTexel; uniform vec3 uFadeP; uniform float uFade; out vec4 o;
const float NEAR = 0.1, FAR = 200.0;
float lin(float z) { return 2.0 * NEAR * FAR / (FAR + NEAR - (z * 2.0 - 1.0) * (FAR - NEAR)); }
vec3 world(vec2 uv, float z) { vec4 p = uIVP * vec4(uv * 2.0 - 1.0, z * 2.0 - 1.0, 1.0); return p.xyz / p.w; }
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  float z = texture(uDepth, vUV).r; if (z >= 0.99999) { o = vec4(1.0); return; }
  vec3 P = world(vUV, z), Px = world(vUV + vec2(uTexel.x, 0.0), texture(uDepth, vUV + vec2(uTexel.x, 0.0)).r), Py = world(vUV + vec2(0.0, uTexel.y), texture(uDepth, vUV + vec2(0.0, uTexel.y)).r);
  vec3 N = normalize(cross(Px - P, Py - P)); if (dot(N, uCam - P) < 0.0) N = -N;
  float dP = lin(z); if (dP > 34.0) { o = vec4(1.0); return; }
  vec3 T = normalize(abs(N.y) < 0.9 ? cross(N, vec3(0.0, 1.0, 0.0)) : cross(N, vec3(1.0, 0.0, 0.0))), B = cross(N, T);
  float a0 = h(gl_FragCoord.xy) * 6.2832, occ = 0.0;
  for (int i = 0; i < 12; i++) { if (i >= uN) break; float fi = (float(i) + 0.5) / float(uN), a = a0 + float(i) * 2.39996, r = sqrt(fi) * 0.92, up = sqrt(1.0 - r * r);
    vec3 d = (T * cos(a) * r + B * sin(a) * r + N * up) * uRad * mix(0.35, 1.0, fi); vec3 Q = P + d + N * 0.02; vec4 q = uVP * vec4(Q, 1.0); vec2 uv = q.xy / q.w * 0.5 + 0.5;
    if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) continue; float dS = lin(texture(uDepth, uv).r);
    float range = smoothstep(0.0, 1.0, uRad / max(abs(dP - dS), 1e-4)); occ += step(dS, q.w - 0.025) * range; }
  float ao = 1.0 - occ / float(uN); ao = mix(1.0, ao, 1.0 - smoothstep(18.0, 34.0, dP));
  if (uFade > 0.0) { vec3 ab = uFadeP - uCam; float Lp = length(ab); vec3 dr = ab / Lp; float t = clamp(dot(P - uCam, dr), 0.0, Lp), dd = length(P - uCam - dr * t), rr = ${FADE_R}; ao = mix(ao, 1.0, (1.0 - smoothstep(rr * 0.6, rr * 1.5, dd)) * uFade); } o = vec4(vec3(pow(ao, 1.5)), 1.0);
}`;
  const FS_AOC = `#version 300 es
precision mediump float; in vec2 vUV; uniform sampler2D uAO; uniform vec2 uTexel; uniform float uK; out vec4 o;
void main() { float a = texture(uAO, vUV).r * 0.4 + 0.15 * (texture(uAO, vUV + uTexel * vec2(1.5, 1.5)).r + texture(uAO, vUV + uTexel * vec2(-1.5, 1.5)).r + texture(uAO, vUV + uTexel * vec2(1.5, -1.5)).r + texture(uAO, vUV + uTexel * vec2(-1.5, -1.5)).r);
  o = vec4(vec3(mix(1.0, a, uK)), 1.0); }`;
  const VS_SKY = `#version 300 es
in vec2 aP; out vec2 vP; void main() { vP = aP; gl_Position = vec4(aP, 0.9999, 1.0); }`;
  const FS_SKY = `#version 300 es
precision highp float; in vec2 vP; uniform mat4 uIVP; uniform vec3 uCam; uniform float uR; uniform vec3 uSun; uniform vec3 uTop; uniform vec3 uBot; uniform float uOver; uniform float uNight; uniform float uTime; uniform float uFlash; uniform float uWind; uniform int uOct; out vec4 o;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { if (i >= uOct) break; s += a * vn(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
void main() {
  vec4 a = uIVP * vec4(vP, 1.0, 1.0); vec3 rd = normalize(a.xyz / a.w - uCam);
  vec3 up = normalize(uCam + vec3(0.0, uR, 0.0)), tx = normalize(cross(up, vec3(0.0, 0.0, 1.0))), tz = cross(tx, up);
  float e = dot(rd, up), t = clamp(e * 2.6 + 0.28, 0.0, 1.0), day = 1.0 - uNight;
  vec3 c = mix(uBot, uTop, pow(t, 0.75));
  vec3 L = normalize(uSun); float sd = max(dot(rd, L), 0.0);
  c += vec3(1.0, 0.86, 0.62) * (pow(sd, 5.0) * 0.16 + pow(sd, 700.0) * 1.4) * (1.0 - uOver) * day;
  vec2 uv = vec2(dot(rd, tx), dot(rd, tz)) / (max(e, 0.0) + 0.22) * 1.25 + vec2(uTime * (0.01 + 0.03 * uWind), uTime * 0.004);
  float cov = mix(0.64, 0.2, uOver), cl = 0.0, rim = 0.0;
  if (e > -0.06) { float n = fbm(uv); cl = smoothstep(cov, cov + 0.22 + 0.2 * uOver, n) * smoothstep(-0.06, 0.2, e); if (uOct >= 4) rim = smoothstep(cov, cov + 0.5, fbm(uv + normalize(vec2(dot(L, tx), dot(L, tz))) * 0.06)); }
  vec3 cc = mix(vec3(1.0, 0.985, 0.96), vec3(0.6, 0.63, 0.67), uOver) * mix(1.0, 0.82, rim) * (0.25 + 0.75 * day);
  cc += vec3(1.0, 0.88, 0.7) * pow(sd, 3.0) * 0.3 * (1.0 - uOver) * day;
  c = mix(c, cc, cl * 0.9);
  float st = uNight > 0.0 ? step(0.9975, h21(floor(vec2(atan(rd.z, rd.x) * 140.0, e * 220.0)))) * smoothstep(0.02, 0.2, e) : 0.0;
  c += vec3(1.0, 0.97, 0.9) * st * uNight * (1.0 - cl) * (1.0 - uOver) * 0.9;
  c += vec3(0.75, 0.8, 1.0) * uFlash * 0.55;
  o = vec4(c, 1.0);
}`;
  const VS_SPR = `#version 300 es
precision highp float; in vec3 aPos; in vec2 aUV; in float aShade; uniform mat4 uVP; uniform vec3 uCam; uniform float uBias; out vec2 vUV; out vec3 vW; out float vS;
// a figure is a flat card turned to the camera: half of it would push into a wall right behind it and be cut into strips.
// Its depth is taken from a point a little nearer the camera, so only things truly in front can hide it.
void main() { vUV = aUV; vW = aPos; vS = aShade; vec4 cp = uVP * vec4(aPos, 1.0); vec3 tc = uCam - aPos; float d = length(tc); vec4 cb = uVP * vec4(aPos + tc / max(d, 1e-4) * min(uBias, d * 0.5), 1.0); gl_Position = vec4(cp.xy, cb.z / cb.w * cp.w, cp.w); }`;
  const FS_SPR = `#version 300 es
precision highp float; in vec2 vUV; in vec3 vW; in float vS; uniform sampler2D uTex; uniform vec3 uCam; uniform vec3 uFogCol; uniform float uFog; uniform float uNight; uniform float uXray; out vec4 o;
void main() { vec4 t = texture(uTex, vUV); if (t.a < 0.5) discard; vec3 c = t.rgb * (vS > 0.0 ? vS : 1.0) * (1.0 - uNight * 0.62) + vec3(0.06, 0.05, 0.08) * uNight; if (uXray > 0.0) { o = vec4(mix(c, vec3(0.86, 0.38, 0.27), 0.6), 0.5); return; } float d = length(vW - uCam); float f = 1.0 - exp(-max(d - 12.0, 0.0) * uFog); o = vec4(mix(c, uFogCol, clamp(f, 0.0, 0.85)), 1.0); }`;
  const VS_DOT = `#version 300 es
precision highp float; in vec3 aPos; in float aA; uniform mat4 uVP; out float vA; void main() { vA = aA; gl_Position = uVP * vec4(aPos, 1.0); }`;
  const FS_DOT = `#version 300 es
precision highp float; in float vA; uniform vec4 uCol; out vec4 o; void main() { o = vec4(uCol.rgb, uCol.a * vA); }`;

  function compile(gl, vs, fs) { const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const info = gl.getActiveUniform(p, i), nm = info.name.replace(/\[0\]$/, ''); u[nm] = gl.getUniformLocation(p, info.name); } return { p: p, u: u }; }

  // ------------------------------------------------------------------ maths
  const V3 = { sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], mul: (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; } };
  function lookAt(e, c, up) { const z = V3.norm(V3.sub(e, c)), x = V3.norm(V3.cross(up, z)), y = V3.cross(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -V3.dot(x, e), -V3.dot(y, e), -V3.dot(z, e), 1]; }
  function persp(fov, asp, n, f) { const t = 1 / Math.tan(fov / 2); return [t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]; }
  function ortho(l, r, b, t, n, f) { return [2 / (r - l), 0, 0, 0, 0, 2 / (t - b), 0, 0, 0, 0, -2 / (f - n), 0, -(r + l) / (r - l), -(t + b) / (t - b), -(f + n) / (f - n), 1]; }
  function mm(a, b) { const o = new Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; }
  function xf(m, p) { const x = p[0], y = p[1], z = p[2]; const w = m[3] * x + m[7] * y + m[11] * z + m[15]; return [(m[0] * x + m[4] * y + m[8] * z + m[12]) / w, (m[1] * x + m[5] * y + m[9] * z + m[13]) / w, (m[2] * x + m[6] * y + m[10] * z + m[14]) / w, w]; }
  function inv(m) { const a = m, o = new Array(16); const [a00, a01, a02, a03, a10, a11, a12, a13, a20, a21, a22, a23, a30, a31, a32, a33] = a;
    const b00 = a00 * a11 - a01 * a10, b01 = a00 * a12 - a02 * a10, b02 = a00 * a13 - a03 * a10, b03 = a01 * a12 - a02 * a11, b04 = a01 * a13 - a03 * a11, b05 = a02 * a13 - a03 * a12, b06 = a20 * a31 - a21 * a30, b07 = a20 * a32 - a22 * a30, b08 = a20 * a33 - a23 * a30, b09 = a21 * a32 - a22 * a31, b10 = a21 * a33 - a23 * a31, b11 = a22 * a33 - a23 * a32;
    const det = b00 * b11 - b01 * b10 + b02 * b09 + b03 * b08 - b04 * b07 + b05 * b06, d = 1 / det;
    o[0] = (a11 * b11 - a12 * b10 + a13 * b09) * d; o[1] = (a02 * b10 - a01 * b11 - a03 * b09) * d; o[2] = (a31 * b05 - a32 * b04 + a33 * b03) * d; o[3] = (a22 * b04 - a21 * b05 - a23 * b03) * d; o[4] = (a12 * b08 - a10 * b11 - a13 * b07) * d; o[5] = (a00 * b11 - a02 * b08 + a03 * b07) * d; o[6] = (a32 * b02 - a30 * b05 - a33 * b01) * d; o[7] = (a20 * b05 - a22 * b02 + a23 * b01) * d;
    o[8] = (a10 * b10 - a11 * b08 + a13 * b06) * d; o[9] = (a01 * b08 - a00 * b10 - a03 * b06) * d; o[10] = (a30 * b04 - a31 * b02 + a33 * b00) * d; o[11] = (a21 * b02 - a20 * b04 - a23 * b00) * d; o[12] = (a11 * b07 - a10 * b09 - a12 * b06) * d; o[13] = (a00 * b09 - a01 * b07 + a02 * b06) * d; o[14] = (a31 * b01 - a30 * b03 - a32 * b00) * d; o[15] = (a20 * b03 - a21 * b01 + a22 * b00) * d; return o; }

  // quality tiers: 0 full, 1 lighter, 2 phone default, 3 emergency (no shadow map). dpr = render-scale cap for the 3D canvas
  const QT = [
    { dpr: 2,    sm: 2048, shadow: 1, taps: 9, oct: 5, seg: 12, xray: 1, sprD: 1.0, detail: 1, ao: 12 },
    { dpr: 1.5,  sm: 1024, shadow: 1, taps: 4, oct: 4, seg: 10, xray: 1, sprD: 0.8, detail: 1, ao: 8 },
    { dpr: 1.0,  sm: 1024, shadow: 1, taps: 1, oct: 3, seg: 8,  xray: 0, sprD: 0.6, detail: 1, ao: 0 },
    { dpr: 0.85, sm: 512,  shadow: 0, taps: 1, oct: 2, seg: 6,  xray: 0, sprD: 0.45, detail: 0, ao: 0 }];
  const TRIG = {}; const trig = n => TRIG[n] || (TRIG[n] = { c: Float32Array.from({ length: n + 1 }, (_, i) => Math.cos(i / n * Math.PI * 2)), s: Float32Array.from({ length: n + 1 }, (_, i) => Math.sin(i / n * Math.PI * 2)) });
  // surface patterns by material: the exact stone colours of the model kit, then terracotta, pale plaster, grey stone and wood by colour
  const STONE_RGB = {"203,179,138": 10, "226,212,184": 10, "216,204,180": 10, "239,231,216": 12, "230,220,203": 12, "184,101,63": 11, "214,202,176": 13, "221,210,184": 13, "201,154,114": 11, "234,217,185": 14, "239,224,194": 14, "228,201,161": 14, "242,230,207": 14, "220,195,154": 14, "233,210,184": 14, "232,207,174": 14, "217,185,148": 14, "231,214,182": 14, "228,211,179": 10, "226,210,178": 10, "224,207,168": 10, "230,213,180": 14};
  const texKind = mat => { const k = mat[3] | 0; if (k !== 0) return k; const r = mat[0], g = mat[1], b = mat[2], key = r + ',' + g + ',' + b; if (STONE_RGB[key]) return STONE_RGB[key]; if (r < 60 && g < 52 && b < 46) return 6;   // the dark inside of a doorway, window or arch
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), sat = (mx - mn) / (mx || 1), lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255;
    if (r > 140 && r - g > 35 && g - b > 10 && sat > 0.35) return 11; if (lum > 0.7 && sat < 0.25) return 14; if (lum > 0.2 && lum < 0.62 && sat < 0.16) return 13; if (r > g && g > b && sat > 0.28 && lum > 0.16 && lum < 0.55) return 15; return 0; };
  // ------------------------------------------------------------------ the engine
  class Roma3D {
    constructor(canvas, data, opt) {
      this.cv = canvas; this.data = data; this.R = opt.R || 28; this.ok = false; this.tier = Math.max(0, Math.min(3, opt.tier | 0)); this.q = QT[this.tier]; this.stat = { frames: 0, shadowRuns: 0, spr: 0, jsMs: 0 }; this.err = null; this.cx = data.centre[0]; this.cz = data.centre[1];
      const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' }); if (!gl) { this.err = 'WebGL 2 is not available'; return; } this.gl = gl;
      try { this.setup(opt); this.ok = true; } catch (e) { this.err = String(e && e.message || e); }
    }
    setup(opt) {
      const gl = this.gl, t0 = performance.now(), M = new Mesher();
      this.clips = buildCity(this.data, M); const g = buildGround(this.data, M); this.half = g.half;
      if (opt.world) { this.world = opt.world; this.R = opt.world.R; buildWorld(opt.world, M); }
      this.nTri = M.I.n / 3; this.nVert = M.vc;
      this.prog = compile(gl, VS, FS); this.progSh = compile(gl, VS_SH, FS_SH); this.progSea = compile(gl, VS_SEA, FS_SEA); this.progSky = compile(gl, VS_SKY, FS_SKY); this.progSpr = compile(gl, VS_SPR, FS_SPR); this.progDot = compile(gl, VS_DOT, FS_DOT); this.progAO = compile(gl, VS_Q, FS_AO); this.progDep = compile(gl, VS_DEP, FS_DEP); this.progAOC = compile(gl, VS_Q, FS_AOC);
      // the world mesh
      const vao = gl.createVertexArray(); gl.bindVertexArray(vao); const buf = (data, loc, n, type, norm) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, type, norm, 0, 0); };
      for (const p of [this.prog, this.progSh, this.progDep].filter(Boolean)) { gl.bindAttribLocation(p.p, 0, 'aPos'); gl.bindAttribLocation(p.p, 1, 'aNor'); gl.bindAttribLocation(p.p, 2, 'aCol'); gl.bindAttribLocation(p.p, 3, 'aMeta'); gl.linkProgram(p.p); }
      this.prog = this.relink(this.prog); this.progSh = this.relink(this.progSh); if (this.progDep) this.progDep = this.relink(this.progDep);
      buf(M.P.view(), 0, 3, gl.FLOAT, false); buf(M.N.view(), 1, 4, gl.BYTE, true); buf(M.C.view(), 2, 4, gl.UNSIGNED_BYTE, true); buf(M.M.view(), 3, 4, gl.UNSIGNED_BYTE, false);
      const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, M.I.view(), gl.STATIC_DRAW); this.vao = vao; this.nIdx = M.I.n; gl.bindVertexArray(null);
      // fix the colour channel: kind is carried in alpha (0..7), keep the raw byte so the shader sees colours 0..1 and the kind from meta
      // the sea: a fine sphere
      const S = ICO[2]; let V = S.V, F = S.F; for (let lv = 0; lv < 2; lv++) { const cache = {}, nv = V.slice(); const mid = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; if (cache[k] != null) return cache[k]; const p = [0, 1, 2].map(i => (nv[a][i] + nv[b][i]) / 2), l = Math.hypot(...p); nv.push(p.map(x => x / l)); return cache[k] = nv.length - 1; }; const nf = []; for (const [a, b, c] of F) { const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); } V = nv; F = nf; }
      this.seaVao = gl.createVertexArray(); gl.bindVertexArray(this.seaVao); gl.bindAttribLocation(this.progSea.p, 0, 'aPos'); gl.linkProgram(this.progSea.p); this.progSea = this.relink(this.progSea);
      buf(new Float32Array(V.flat()), 0, 3, gl.FLOAT, false); const sib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, sib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(F.flat()), gl.STATIC_DRAW); this.nSea = F.length * 3; gl.bindVertexArray(null);
      // sky quad
      this.skyVao = gl.createVertexArray(); gl.bindVertexArray(this.skyVao); gl.bindAttribLocation(this.progSky.p, 0, 'aP'); gl.linkProgram(this.progSky.p); this.progSky = this.relink(this.progSky); for (const k of ['progAO', 'progAOC']) { if (!this[k]) continue; gl.bindAttribLocation(this[k].p, 0, 'aP'); gl.linkProgram(this[k].p); this[k] = this.relink(this[k]); } buf(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), 0, 2, gl.FLOAT, false); gl.bindVertexArray(null);
      // sprites: a dynamic buffer
      this.sprVao = gl.createVertexArray(); gl.bindVertexArray(this.sprVao); for (const [i, n] of [[0, 'aPos'], [1, 'aUV'], [2, 'aShade']]) gl.bindAttribLocation(this.progSpr.p, i, n); gl.linkProgram(this.progSpr.p); this.progSpr = this.relink(this.progSpr);
      this.sprBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.sprBuf); gl.bufferData(gl.ARRAY_BUFFER, 4 * 6 * 6 * 400, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 24, 12); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 1, gl.FLOAT, false, 24, 20); gl.bindVertexArray(null);
      // soft round shadows under figures and the walk ring
      this.dotVao = gl.createVertexArray(); gl.bindVertexArray(this.dotVao); gl.bindAttribLocation(this.progDot.p, 0, 'aPos'); gl.bindAttribLocation(this.progDot.p, 1, 'aA'); gl.linkProgram(this.progDot.p); this.progDot = this.relink(this.progDot);
      this.dotBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.dotBuf); gl.bufferData(gl.ARRAY_BUFFER, 4 * 12000 * 4, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 16, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.FLOAT, false, 16, 12); gl.bindVertexArray(null);
      // shadow map
      this.shFb = gl.createFramebuffer(); this.allocShadow(this.q.sm);
      this.groundTex = this.tex(opt.ground); this.worldTex = opt.worldImg ? this.tex(opt.worldImg) : this.groundTex;
      { const cl = new Float32Array(256 * 4 * 4); this.clips.forEach((c, i) => cl.set(c, i * 4)); this.clipTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.clipTex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 256, 4, 0, gl.RGBA, gl.FLOAT, cl); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); } this.sprTex = opt.sprites ? this.tex(opt.sprites, true) : null; this.sprMeta = opt.spriteMeta || {}; this.sprW = opt.sprites ? opt.sprites.width : 1; this.sprH = opt.sprites ? opt.sprites.height : 1;
      this.mask = 0; this.cam = { x: 0, z: 0, y: 0, yaw: 0, dist: 8.5, pitch: 0.5, h: 0.9 }; this.buildMs = performance.now() - t0;
    }
    allocShadow(size) { const gl = this.gl; if (this.shTex) gl.deleteTexture(this.shTex); this.SM = size; this.shTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.shTex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, size, size);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.shFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.shTex, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); this.shKey = null; this.shCleared = false; }
    allocAO() { const gl = this.gl, w = Math.max(1, Math.ceil(this.cv.width / 2)), h = Math.max(1, Math.ceil(this.cv.height / 2)); if (this.aoW === w && this.aoH === h && this.aoDT) return; this.aoW = w; this.aoH = h;
      for (const t of [this.aoDT, this.aoCT]) if (t) gl.deleteTexture(t); if (!this.aoFb) { this.aoFb = gl.createFramebuffer(); this.aoFb2 = gl.createFramebuffer(); }
      const mk = (fmt, ifmt, ty, filt) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, ifmt, w, h, 0, fmt, ty, null); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; };
      this.aoDT = mk(gl.DEPTH_COMPONENT, gl.DEPTH_COMPONENT24, gl.UNSIGNED_INT, gl.NEAREST); this.aoCT = mk(gl.RGBA, gl.RGBA8, gl.UNSIGNED_BYTE, gl.LINEAR);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.aoFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.aoDT, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.aoFb2); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.aoCT, 0);
      this.aoOK = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null); if (!this.aoOK) { this.noAO = 'framebuffer'; try { console.warn('roma3d: ambient occlusion off (framebuffer)'); } catch (_) {} } }
    drawAO() { const gl = this.gl, q = this.q; if (!q.ao || this.noAO || !this.progDep) return; this.allocAO(); if (!this.aoOK) return;
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.aoFb); gl.viewport(0, 0, this.aoW, this.aoH); gl.depthMask(true); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.clear(gl.DEPTH_BUFFER_BIT);
      const pd = this.progDep, ud = pd.u; gl.useProgram(pd.p); gl.uniformMatrix4fv(ud.uLVP, false, this.VP); gl.uniform1i(ud.uMask, this.mask); gl.uniform1f(ud.uR, this.R); gl.uniform3fv(ud.uCam, this.eye); gl.uniform3fv(ud.uFadeP, this.fadeP || [0, 0, 0]); gl.uniform1f(ud.uFade, this.fadeK || 0); gl.bindVertexArray(this.vao); gl.drawElements(gl.TRIANGLES, this.nIdx, gl.UNSIGNED_INT, 0);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.aoFb2); gl.disable(gl.DEPTH_TEST); gl.useProgram(this.progAO.p); const u = this.progAO.u; gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, this.aoDT); gl.uniform1i(u.uDepth, 5);
      gl.uniformMatrix4fv(u.uVP, false, this.VP); gl.uniformMatrix4fv(u.uIVP, false, this.iVP); gl.uniform3fv(u.uCam, this.eye); gl.uniform1i(u.uN, q.ao); gl.uniform1f(u.uRad, 0.42); gl.uniform3fv(u.uFadeP, this.fadeP); gl.uniform1f(u.uFade, this.fadeK); gl.uniform2f(u.uTexel, 1 / this.aoW, 1 / this.aoH);
      gl.bindVertexArray(this.skyVao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); gl.enable(gl.DEPTH_TEST); this.aoReady = true; }
    blendAO(night) { const gl = this.gl; if (!this.q.ao || this.noAO || !this.aoReady || !this.aoOK) return; gl.disable(gl.DEPTH_TEST); gl.depthMask(false); gl.enable(gl.BLEND); gl.blendFunc(gl.DST_COLOR, gl.ZERO);
      gl.useProgram(this.progAOC.p); const u = this.progAOC.u; gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, this.aoCT); gl.uniform1i(u.uAO, 5); gl.uniform2f(u.uTexel, 1 / this.aoW, 1 / this.aoH); gl.uniform1f(u.uK, 0.9 - night * 0.3);
      gl.bindVertexArray(this.skyVao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND); gl.depthMask(true); gl.enable(gl.DEPTH_TEST); }
    setTier(t) { t = Math.max(0, Math.min(3, t | 0)); if (this.q === QT[t] && this.ok) return; const q = QT[t], big = q.sm !== (this.q && this.q.sm); this.tier = t; this.q = q; if (this.ok && big) this.allocShadow(q.sm); this.shKey = null; this.shCleared = false; if (this.w) this.resize(this.w, this.h, this.dpr0); }
    relink(p) { const gl = this.gl; const u = {}; const n = gl.getProgramParameter(p.p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const info = gl.getActiveUniform(p.p, i), nm = info.name.replace(/\[0\]$/, ''); u[nm] = gl.getUniformLocation(p.p, info.name); } return { p: p.p, u: u }; }
    tex(img, nearest) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; }
    setYear(y) { let m = 0; this.data.overlays.forEach((o, i) => { if (y >= o[1] && y <= o[2]) m |= 1 << i; }); this.mask = m; }
    // flat (relative to the island centre) -> world on the planet
    W(x, y, z) { const R = this.R, s = Math.hypot(x, z), th = s / R, dx = s > 1e-5 ? x / s : 1, dz = s > 1e-5 ? z / s : 0, r = R + y; return [dx * Math.sin(th) * r, Math.cos(th) * r - R, dz * Math.sin(th) * r]; }
    frameAt(x, z) { const R = this.R, s = Math.hypot(x, z), th = s / R, dx = s > 1e-5 ? x / s : 1, dz = s > 1e-5 ? z / s : 0; const up = [dx * Math.sin(th), Math.cos(th), dz * Math.sin(th)], tr = [dx * Math.cos(th), -Math.sin(th), dz * Math.cos(th)], ta = [-dz, 0, dx];
      // a flat direction (fx, fz) as a world tangent
      return { up: up, dir: (fx, fz) => V3.norm(V3.add(V3.mul(tr, fx * dx + fz * dz), V3.mul(ta, -fx * dz + fz * dx))) }; }
    // world -> flat
    F(w) { const R = this.R, p = [w[0], w[1] + R, w[2]], r = Math.hypot(p[0], p[1], p[2]), th = Math.acos(Math.max(-1, Math.min(1, p[1] / r))), hz = Math.hypot(p[0], p[2]), s = th * R; return hz > 1e-6 ? [p[0] / hz * s, r - R, p[2] / hz * s] : [0, r - R, 0]; }
    resize(w, h, dpr) { this.w = w; this.h = h; this.dpr0 = dpr; const e = Math.min(dpr, this.q.dpr); this.dpr = e; const cw = Math.round(w * e), ch = Math.round(h * e); if (this.cv.width !== cw) this.cv.width = cw; if (this.cv.height !== ch) this.cv.height = ch; }
    // the camera: behind and above the player, looking ahead along the planet
    updateCamera() {
      const c = this.cam, gx = c.x - this.cx, gz = c.z - this.cz, f = this.frameAt(gx, gz), P = this.W(gx, c.y, gz), fwd = f.dir(Math.cos(c.yaw), Math.sin(c.yaw)), up = f.up;
      const tgt = V3.add(P, V3.mul(up, c.h)), back = V3.add(V3.mul(fwd, -Math.cos(c.pitch)), V3.mul(up, Math.sin(c.pitch))), eye = V3.add(tgt, V3.mul(back, c.dist));
      this.eye = eye; this.tgt = tgt; this.up = up; this.fwd = fwd;
      const asp = this.w / this.h, fov = asp < 0.8 ? 1.0 : 0.86; this.V = lookAt(eye, V3.add(tgt, V3.mul(fwd, 1.6)), up); this.Pm = persp(fov, asp, 0.1, 200); this.VP = mm(this.Pm, this.V); this.iVP = inv(this.VP);
      this.right = V3.norm(V3.cross(fwd, up));
    }
    project(x, y, z) { if (!this.VP) { if (!this.w) return [0, 0, 2, false]; this.updateCamera(); } const w = this.W(x - this.cx, y, z - this.cz), p = xf(this.VP, w); return [(p[0] * 0.5 + 0.5) * this.w, (1 - (p[1] * 0.5 + 0.5)) * this.h, p[2], p[3] > 0 && p[2] < 1]; }
    facing(x, z) { const gx = x - this.cx, gz = z - this.cz, f = this.frameAt(gx, gz), P = this.W(gx, 0, gz); return V3.dot(f.up, V3.sub(this.eye, P)) > 0; }
    pick(sx, sy) { if (!this.iVP) return null; // a ray from the screen onto the ground sphere, back to flat coordinates
      const nx = sx / this.w * 2 - 1, ny = 1 - sy / this.h * 2, a = xf(this.iVP, [nx, ny, -1]), b = xf(this.iVP, [nx, ny, 1]), d = V3.norm(V3.sub(b, a)), C = [0, -this.R, 0], o = V3.sub(a, C), rg = this.R + 0.4;
      const B = V3.dot(o, d), Q = V3.dot(o, o) - rg * rg, disc = B * B - Q; if (disc < 0) return null; const t = -B - Math.sqrt(disc); if (t < 0) return null; const w = V3.add(a, V3.mul(d, t)), f = this.F(w); return [f[0] + this.cx, f[2] + this.cz]; }
    render(sprites, env) {
      const gl = this.gl; if (!this.ok) return; this.now = env.time || 0; this.updateCamera();
      const night = env.night || 0, sunDir = V3.norm([-0.55 * (1 - night * 0.5), 0.74, 0.42]);
      // shadow pass: an orthographic box around the player, along the sun. It draws only the static world, so it is
      // redrawn only when the box moves to a new lattice cell (the box is snapped to whole texels), the sun or a mask changes.
      const t0 = performance.now(), q = this.q, c = this.cam; this.stat.frames++;
      if (q.shadow) {
        const nq = Math.round(night * 25) / 25, L = V3.norm([-0.55 * (1 - nq * 0.5), 0.74, 0.42]), P = this.W(c.x - this.cx, c.y, c.z - this.cz), lEye = V3.add(P, V3.mul(L, 40)), lUp = Math.abs(L[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], ext = 16;
        const m = mm(ortho(-ext, ext, -ext, ext, 1, 90), lookAt(lEye, P, lUp)), o0 = xf(m, [0, 0, 0]), sxy = 2 * 8 / this.SM, sz = 1 / 89, ix = Math.round(o0[0] / sxy), iy = Math.round(o0[1] / sxy), iz = Math.round(o0[2] / sz);
        const key = ix + ',' + iy + ',' + iz + ',' + L[0].toFixed(4) + ',' + L[1].toFixed(4) + ',' + this.mask + ',' + this.R + ',' + this.SM;
        if (key !== this.shKey) {
          this.shKey = key; m[12] += ix * sxy - o0[0]; m[13] += iy * sxy - o0[1]; m[14] += iz * sz - o0[2]; this.LVP = m; this.stat.shadowRuns++;
          gl.bindFramebuffer(gl.FRAMEBUFFER, this.shFb); gl.viewport(0, 0, this.SM, this.SM); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);
          gl.useProgram(this.progSh.p); gl.uniformMatrix4fv(this.progSh.u.uLVP, false, this.LVP); gl.uniform1i(this.progSh.u.uMask, this.mask); gl.uniform1f(this.progSh.u.uR, this.R); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3.0);
          gl.bindVertexArray(this.vao); gl.drawElements(gl.TRIANGLES, this.nIdx, gl.UNSIGNED_INT, 0); gl.disable(gl.POLYGON_OFFSET_FILL);
          gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height);
        }
      } else {
        if (!this.shCleared) { this.shCleared = true; gl.depthMask(true); gl.bindFramebuffer(gl.FRAMEBUFFER, this.shFb); gl.clear(gl.DEPTH_BUFFER_BIT); gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
        if (!this.LVP) this.LVP = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
        gl.viewport(0, 0, this.cv.width, this.cv.height);
      }
      const sky = env.sky || [[0.34, 0.56, 0.86], [0.7, 0.81, 0.9]], top = sky[0].map(v => v * (1 - night * 0.82)), bot = sky[1].map(v => v * (1 - night * 0.75)), fog = bot;
      this.fadeP = this.W(c.x - this.cx, (c.y || 0) + 0.45, c.z - this.cz); this.fadeK = env.fade == null ? (c.dist < 30 ? 1 : 0) : env.fade;
      this.aoReady = false; if (q.ao) this.drawAO();
      // set every state the passes rely on, each frame: a cached (or absent) shadow pass no longer does it for them
      gl.depthMask(true); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND);
      gl.clearColor(bot[0], bot[1], bot[2], 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const fogD = env.fog != null ? env.fog : 0.022;
      // the world
      gl.useProgram(this.prog.p); const u = this.prog.u; gl.uniformMatrix4fv(u.uVP, false, this.VP); gl.uniformMatrix4fv(u.uLVP, false, this.LVP); gl.uniform1i(u.uMask, this.mask); gl.uniform1f(u.uR, this.R);
      gl.uniform3fv(u.uSun, sunDir); gl.uniform3fv(u.uCam, this.eye); gl.uniform3fv(u.uSky, [0.52 * (1 - night * 0.6), 0.64 * (1 - night * 0.55), 0.74 * (1 - night * 0.4)]); gl.uniform3fv(u.uFogCol, fog); gl.uniform1f(u.uFog, fogD); gl.uniform1f(u.uNight, night); gl.uniform1f(u.uHalf, this.half); gl.uniform1i(u.uTaps, q.shadow ? q.taps : 1); gl.uniform1i(u.uDetail, q.detail); gl.uniform3fv(u.uFadeP, this.fadeP); gl.uniform1f(u.uFade, this.fadeK); gl.uniform1f(u.uTexel, 1 / this.SM);
      const lp = env.lamp ? this.W(env.lamp[0] - this.cx, env.lamp[1], env.lamp[2] - this.cz) : [0, 0, 0]; gl.uniform3fv(u.uLamp, lp); gl.uniform1f(u.uLampOn, env.lamp ? night : 0); gl.uniform1f(u.uOver, env.over || 0); gl.uniform1f(u.uWet, env.wet || 0); gl.uniform1f(u.uSnow, env.snow || 0); gl.uniform1f(u.uFlash, env.flash || 0);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.shTex); gl.uniform1i(u.uShadow, 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.groundTex); gl.uniform1i(u.uGroundTex, 1); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, this.clipTex); gl.uniform1i(u.uClipTex, 3); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, this.worldTex); gl.uniform1i(u.uWorldTex, 4); gl.uniform1f(u.uWHalf, this.world ? this.world.half : 100);
      gl.bindVertexArray(this.vao); gl.drawElements(gl.TRIANGLES, this.nIdx, gl.UNSIGNED_INT, 0);
      // the sea
      gl.useProgram(this.progSea.p); const us = this.progSea.u; gl.uniformMatrix4fv(us.uVP, false, this.VP); gl.uniform1f(us.uR, this.R); gl.uniform3fv(us.uCam, this.eye); gl.uniform3fv(us.uSun, sunDir); gl.uniform3fv(us.uFogCol, fog); gl.uniform1f(us.uFog, fogD); gl.uniform1f(us.uNight, night); gl.uniform1f(us.uTime, (env.time || 0) / 1000); gl.uniform1f(us.uOver, env.over || 0); gl.uniform1f(us.uWind, env.wind || 0); gl.uniform1f(us.uFlash, env.flash || 0);
      gl.bindVertexArray(this.seaVao); gl.drawElements(gl.TRIANGLES, this.nSea, gl.UNSIGNED_INT, 0);
      // the sky last, only where nothing was drawn (the depth test skips every covered pixel)
      gl.depthFunc(gl.LEQUAL); gl.depthMask(false); gl.useProgram(this.progSky.p); { const k = this.progSky.u; gl.uniform3fv(k.uTop, top); gl.uniform3fv(k.uBot, bot); gl.uniformMatrix4fv(k.uIVP, false, this.iVP); gl.uniform3fv(k.uCam, this.eye); gl.uniform1f(k.uR, this.R); gl.uniform3fv(k.uSun, sunDir); gl.uniform1f(k.uOver, env.over || 0); gl.uniform1f(k.uNight, night); gl.uniform1f(k.uTime, (env.time || 0) / 1000); gl.uniform1f(k.uFlash, env.flash || 0); gl.uniform1f(k.uWind, env.wind || 0); gl.uniform1i(k.uOct, q.oct); } gl.bindVertexArray(this.skyVao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true); gl.depthFunc(gl.LESS);
      this.blendAO(night);
      // soft contact shadows and the walk ring
      this.drawDots(sprites, env, night);
      // the people: camera-facing cards, standing up along the planet's surface
      this.drawSprites(sprites, fog, fogD, night);
      this.stat.jsMs += (performance.now() - t0 - this.stat.jsMs) * 0.05;
    }
    drawDots(sprites, env, night) {
      const gl = this.gl, R = this.R, cxo = this.cx, czo = this.cz, VP = this.VP, eye = this.eye, seg = this.q.seg, T = trig(seg), T16 = trig(16);
      const buf = this.dotArr || (this.dotArr = new Float32Array(12000 * 4)), cap = buf.length - 16 * 12 * 4, maxD = (60 + this.cam.dist * 1.3) * this.q.sprD, maxD2 = maxD * maxD; let n = 0;
      // a soft round patch lying on the planet at (x, y, z): a fan (or a ring) in the local tangent plane, no allocations
      const disc = (x, y, z, r, a, ring, TT, ns) => { const gx = x - cxo, gz = z - czo, sd = Math.hypot(gx, gz), th = sd / R, sn = Math.sin(th), cs = Math.cos(th), dx = sd > 1e-5 ? gx / sd : 1, dz = sd > 1e-5 ? gz / sd : 0;
        const upx = dx * sn, trx = dx * cs, trz = dz * cs, try_ = -sn, rr = R + y + 0.012, Px = upx * rr, Py = cs * rr - R, Pz = dz * sn * rr;
        const a1 = dx, b1 = -dz, a2 = dz, b2 = dx; // e1 = tr*dx + ta*(-dz), e2 = tr*dz + ta*dx, with ta = (-dz, 0, dx)
        const e1X = trx * a1 + (-dz) * b1, e1Y = try_ * a1, e1Z = trz * a1 + dx * b1, e2X = trx * a2 + (-dz) * b2, e2Y = try_ * a2, e2Z = trz * a2 + dx * b2;
        for (let i = 0; i < ns; i++) { const c0 = TT.c[i] * r, s0 = TT.s[i] * r, c1 = TT.c[i + 1] * r, s1 = TT.s[i + 1] * r;
          const p0x = Px + e1X * c0 + e2X * s0, p0y = Py + e1Y * c0 + e2Y * s0, p0z = Pz + e1Z * c0 + e2Z * s0, p1x = Px + e1X * c1 + e2X * s1, p1y = Py + e1Y * c1 + e2Y * s1, p1z = Pz + e1Z * c1 + e2Z * s1;
          if (ring) { const k = 0.82, q0x = Px + (e1X * c0 + e2X * s0) * k, q0y = Py + (e1Y * c0 + e2Y * s0) * k, q0z = Pz + (e1Z * c0 + e2Z * s0) * k, q1x = Px + (e1X * c1 + e2X * s1) * k, q1y = Py + (e1Y * c1 + e2Y * s1) * k, q1z = Pz + (e1Z * c1 + e2Z * s1) * k;
            buf.set([q0x, q0y, q0z, a, p0x, p0y, p0z, a, p1x, p1y, p1z, a, q0x, q0y, q0z, a, p1x, p1y, p1z, a, q1x, q1y, q1z, a], n); n += 24; }
          else { buf[n] = Px; buf[n + 1] = Py; buf[n + 2] = Pz; buf[n + 3] = a; buf[n + 4] = p0x; buf[n + 5] = p0y; buf[n + 6] = p0z; buf[n + 7] = 0; buf[n + 8] = p1x; buf[n + 9] = p1y; buf[n + 10] = p1z; buf[n + 11] = 0; n += 12; } } };
      const aS = 0.32 * (1 - night * 0.5);
      for (const o of sprites) { if (o.fly || o.sign) continue; if (n > cap) break;
        // only shadows that can be seen: near enough, and in front of the camera
        const gx = o.x - cxo, gz = o.z - czo, sd = Math.hypot(gx, gz), th = sd / R, sn = Math.sin(th), rr = R + o.y, dxn = sd > 1e-5 ? gx / sd : 1, dzn = sd > 1e-5 ? gz / sd : 0, px = dxn * sn * rr, py = Math.cos(th) * rr - R, pz = dzn * sn * rr;
        const ex = px - eye[0], ey = py - eye[1], ez = pz - eye[2]; if (!o.me && ex * ex + ey * ey + ez * ez > maxD2) continue;
        const cw = VP[3] * px + VP[7] * py + VP[11] * pz + VP[15]; if (cw <= 0) continue; const r = o.shadowR || 0.26, qx = VP[0] * px + VP[4] * py + VP[8] * pz + VP[12], qy = VP[1] * px + VP[5] * py + VP[9] * pz + VP[13], mg = r * 3 * (this.Pm[0] + this.Pm[5]); if (Math.abs(qx) > cw + mg || Math.abs(qy) > cw + mg) continue;
        disc(o.x, o.y, o.z, r, aS, false, T, seg); }
      gl.useProgram(this.progDot.p); gl.uniformMatrix4fv(this.progDot.u.uVP, false, VP); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      gl.bindVertexArray(this.dotVao); gl.bindBuffer(gl.ARRAY_BUFFER, this.dotBuf);
      if (n) { gl.bufferSubData(gl.ARRAY_BUFFER, 0, buf, 0, n); gl.uniform4fv(this.progDot.u.uCol, [0.17, 0.13, 0.1, 1]); gl.drawArrays(gl.TRIANGLES, 0, n / 4); }
      for (const [pt, r] of [[env.ring, 0.38], [env.goal, 0.3]]) { if (!pt) continue; n = 0; disc(pt[0], pt[1], pt[2], r, 0.9, true, T16, 16); gl.bufferSubData(gl.ARRAY_BUFFER, 0, buf, 0, n); gl.uniform4fv(this.progDot.u.uCol, [0.85, 0.29, 0.22, 1]); gl.drawArrays(gl.TRIANGLES, 0, n / 4); }
      gl.depthMask(true); gl.disable(gl.BLEND);
    }
    drawSprites(sprites, fog, fogD, night) {
      const gl = this.gl; if (!this.sprTex) return; const R = this.R, cxo = this.cx, czo = this.cz, VP = this.VP, eye = this.eye, rt = this.right, Pm0 = this.Pm[0], Pm5 = this.Pm[5], q = this.q;
      const A = this.sprArr || (this.sprArr = new Float32Array(400 * 36)), cap = 400 * 36, tt = (this.now || 0) / 1000, maxD = (60 + this.cam.dist * 1.3) * q.sprD, maxD2 = maxD * maxD, sw = this.w, sh_ = this.h, iw = 1 / this.sprW, ih = 1 / this.sprH; let nf = 0, meOff = -1, shown = 0;
      for (const o of sprites) { const m = this.sprMeta[o.spr]; if (!m) continue;
        const gx = o.x - cxo, gz = o.z - czo, sd = Math.hypot(gx, gz), th = sd / R, sn = Math.sin(th), cs = Math.cos(th), dxn = sd > 1e-5 ? gx / sd : 1, dzn = sd > 1e-5 ? gz / sd : 0, upx = dxn * sn, upy = cs, upz = dzn * sn, rr = R + o.y + (o.up || 0) + (o.bob || 0), Px = upx * rr, Py = cs * rr - R, Pz = upz * rr;
        const k = (o.k || 1) / m[6], ex = Px - eye[0], ey = Py - eye[1], ez = Pz - eye[2];
        // off-screen or far away: no geometry, no tap box
        let seen = true; if (!o.me) { if (ex * ex + ey * ey + ez * ez > maxD2) seen = false; else { const rad = Math.max(m[2], m[3]) * k, cyp = Py + upy * m[5] * k * 0.5, cxp = Px + upx * m[5] * k * 0.5, czp = Pz + upz * m[5] * k * 0.5, cw = VP[3] * cxp + VP[7] * cyp + VP[11] * czp + VP[15];
          if (cw < -rad) seen = false; else if (cw > 0) { const qx = VP[0] * cxp + VP[4] * cyp + VP[8] * czp + VP[12], qy = VP[1] * cxp + VP[5] * cyp + VP[9] * czp + VP[13]; if (Math.abs(qx) > cw + rad * Pm0 || Math.abs(qy) > cw + rad * Pm5) seen = false; } } }
        if (!seen || nf + 36 > cap) { o.bb = null; continue; }
        const rd = rt[0] * upx + rt[1] * upy + rt[2] * upz; let rx = rt[0] - upx * rd, ry = rt[1] - upy * rd, rz = rt[2] - upz * rd; const rl = Math.hypot(rx, ry, rz) || 1; rx /= rl; ry /= rl; rz /= rl;
        const br = o.breath ? Math.sin(tt * 2.3 + (o.br || 0)) : 0, sy = 1 + br * 0.016 - (o.squash || 0), sxk = 1 - br * 0.009 + (o.squash || 0) * 0.6, x0 = -m[4] * k * sxk, x1 = (m[2] - m[4]) * k * sxk, y0 = (m[5] - m[3]) * k * sy, y1 = m[5] * k * sy, lean = (o.lean || 0) * (o.flip ? -1 : 1), fl = o.flip ? -1 : 1;
        const wb = o.walkBob || 0, Bx = Px + upx * wb, By = Py + upy * wb, Bz = Pz + upz * wb;
        const u0 = m[0] * iw, u1 = (m[0] + m[2]) * iw, v0 = m[1] * ih, v1 = (m[1] + m[3]) * ih, sh = o.wet ? 1 - o.wet * 0.25 : 1;
        // corners a (x0,y1) b (x1,y1) c (x1,y0) d (x0,y0)
        const cx0 = x0 * fl, cx1 = x1 * fl; const ax = Bx + rx * (cx0 + lean * y1) + upx * y1, ay = By + ry * (cx0 + lean * y1) + upy * y1, az = Bz + rz * (cx0 + lean * y1) + upz * y1,
          bx = Bx + rx * (cx1 + lean * y1) + upx * y1, by = By + ry * (cx1 + lean * y1) + upy * y1, bz = Bz + rz * (cx1 + lean * y1) + upz * y1,
          ccx = Bx + rx * (cx1 + lean * y0) + upx * y0, ccy = By + ry * (cx1 + lean * y0) + upy * y0, ccz = Bz + rz * (cx1 + lean * y0) + upz * y0,
          dx = Bx + rx * (cx0 + lean * y0) + upx * y0, dy = By + ry * (cx0 + lean * y0) + upy * y0, dz = Bz + rz * (cx0 + lean * y0) + upz * y0;
        if (o.me) meOff = nf / 6; A.set([ax, ay, az, u0, v0, sh, bx, by, bz, u1, v0, sh, ccx, ccy, ccz, u1, v1, sh, ax, ay, az, u0, v0, sh, ccx, ccy, ccz, u1, v1, sh, dx, dy, dz, u0, v1, sh], nf); nf += 36; shown++;
        // screen box, for taps and labels (null if any corner is behind the camera)
        let x_lo = 1e9, y_lo = 1e9, x_hi = -1e9, y_hi = -1e9, ok = true; for (let i = 0; i < 4; i++) { const X = i === 0 ? ax : i === 1 ? bx : i === 2 ? ccx : dx, Y = i === 0 ? ay : i === 1 ? by : i === 2 ? ccy : dy, Z = i === 0 ? az : i === 1 ? bz : i === 2 ? ccz : dz, w = VP[3] * X + VP[7] * Y + VP[11] * Z + VP[15]; if (w <= 0) { ok = false; break; }
          const sx = ((VP[0] * X + VP[4] * Y + VP[8] * Z + VP[12]) / w * 0.5 + 0.5) * sw, sy2 = (1 - ((VP[1] * X + VP[5] * Y + VP[9] * Z + VP[13]) / w * 0.5 + 0.5)) * sh_; if (sx < x_lo) x_lo = sx; if (sx > x_hi) x_hi = sx; if (sy2 < y_lo) y_lo = sy2; if (sy2 > y_hi) y_hi = sy2; }
        o.bb = ok ? [x_lo, y_lo, x_hi, y_hi] : null; }
      this.stat.spr = shown; if (!nf) return; const n = nf / 6;
      gl.useProgram(this.progSpr.p); const u = this.progSpr.u; gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform3fv(u.uCam, eye); gl.uniform1f(u.uBias, 0.22); gl.uniform3fv(u.uFogCol, fog); gl.uniform1f(u.uFog, fogD); gl.uniform1f(u.uNight, night);
      gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.sprTex); gl.uniform1i(u.uTex, 2); gl.bindVertexArray(this.sprVao); gl.bindBuffer(gl.ARRAY_BUFFER, this.sprBuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, A, 0, nf); gl.uniform1f(u.uXray, 0); gl.drawArrays(gl.TRIANGLES, 0, n);
      // Lucius again, pulled further toward the camera, so a wall right behind him never slices him; the others keep a small pull so they do not show through walls
      if (meOff >= 0 && meOff + 6 <= n) { gl.uniform1f(u.uBias, 0.6); gl.drawArrays(gl.TRIANGLES, meOff, 6); }
      // the player, seen through walls: drawn again only where something stands in front of him (skipped on the lower tiers)
      if (q.xray && meOff >= 0 && meOff + 6 <= n) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthFunc(gl.GREATER); gl.depthMask(false); gl.uniform1f(u.uXray, 1); gl.drawArrays(gl.TRIANGLES, meOff, 6); gl.depthFunc(gl.LESS); gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform1f(u.uXray, 0); }
    }
    fwdFlat() { return [0, 0, 0]; }
  }
  window.Roma3D = Roma3D;
})();
