  // ---------------------------------------------------------------- sound, made in the browser: no recordings
  startAudio() {
    if (this.au) { if (this.au.ctx.state === 'suspended') this.au.ctx.resume(); return; }
    try { const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; const ctx = new AC(), master = ctx.createGain(); master.gain.value = this.state.sound ? 0.8 : 0; master.connect(ctx.destination);
      const nb = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), d = nb.getChannelData(0); let last = 0; for (let i = 0; i < d.length; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.5; }
      const bed = (f, q, type) => { const src = ctx.createBufferSource(); src.buffer = nb; src.loop = true; const fl = ctx.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = ctx.createGain(); g.gain.value = 0; src.connect(fl); fl.connect(g); g.connect(master); src.start(); return g; };
      this.au = { ctx: ctx, master: master, nb: nb, crowd: bed(520, 0.7, 'lowpass'), water: bed(950, 0.9, 'bandpass'), wind: bed(260, 0.5, 'lowpass'), rain: bed(2600, 0.5, 'highpass'), note: 0, bird: 0, mel: 0 };
    } catch (e) { this.au = null; }
  }
  tone(f0, f1, dur, vol, type, pan, when) { const a = this.au; if (!a || !this.state.sound) return; try { const c = a.ctx, t = c.currentTime + (when || 0), o = c.createOscillator(), g = c.createGain(); o.type = type || 'sine'; o.frequency.setValueAtTime(f0, t); if (f1) o.frequency.exponentialRampToValueAtTime(f1, t + dur * 0.8); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let n = g; if (c.createStereoPanner && pan) { const p = c.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); g.connect(p); n = p; } o.connect(g); n.connect(a.master); o.start(t); o.stop(t + dur + 0.05); } catch (e) {} }
  tick(vol, f) { const a = this.au; if (!a || !this.state.sound) return; try { const c = a.ctx, s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime; s.buffer = a.nb; fl.type = 'bandpass'; fl.frequency.value = f || 1700; fl.Q.value = 1.2; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.07); s.connect(fl); fl.connect(g); g.connect(a.master); s.start(t, Math.random() * 1.5, 0.09); } catch (e) {} }
  blip(k) { this.tone(880 * (k || 1), 0, 0.05, 0.025, 'triangle'); }
  chime(k) { const base = [523, 587, 659][k || 0]; [1, 1.25, 1.5, 2].forEach((m, i) => this.tone(base * m, 0, 0.9, 0.06, 'triangle', 0, i * 0.09)); }
  honk() { this.tone(420, 360, 0.18, 0.06, 'square', 0, 0); this.tone(400, 340, 0.2, 0.05, 'square', 0, 0.22); }
  stepAudio(now) {
    const a = this.au; if (!a || !this.state.sound || a.ctx.state !== 'running') return; const av = this.av, c = a.ctx, T = c.currentTime;
    const dF = Math.hypot(av.x - SOUND.forum[0], av.z - SOUND.forum[1]), dM = Math.hypot(av.x - SOUND.market[0], av.z - SOUND.market[1]); let dR = 99; for (const q of SOUND.river) dR = Math.min(dR, Math.hypot(av.x - q[0], av.z - q[1]));
    const day = 1 - this.night;
    a.crowd.gain.setTargetAtTime((clamp(1 - dF / 9, 0, 1) * 0.32 + clamp(1 - dM / 5, 0, 1) * 0.22) * (0.35 + 0.65 * day), T, 0.4);
    a.water.gain.setTargetAtTime(clamp(1 - (dR - 1.5) / 4, 0, 1) * 0.2, T, 0.4); a.wind.gain.setTargetAtTime(0.05 + this.night * 0.05, T, 0.8); a.rain.gain.setTargetAtTime(this.rainA * 0.18, T, 0.6);
    // the lyre player: find him by ear
    const L = SPOT.lyre, dl = Math.hypot(av.x - L[0], av.z - L[2]), pan = clamp(((L[0] - av.x) * RH[0] + (L[2] - av.z) * RH[1]) / 6, -0.8, 0.8);
    if (now > a.note && dl < 14) { const MEL = [0, 3, 5, 7, 5, 3, 0, -2, 0, 7, 10, 7, 5, 3, 5, 0], step = MEL[a.mel % MEL.length], f = 293.66 * Math.pow(2, step / 12), v = 0.13 / (1 + dl * dl * 0.06);
      this.tone(f, f * 0.997, 1.4, v, 'triangle', pan); this.tone(f * 2, 0, 0.5, v * 0.25, 'sine', pan); a.mel++; a.note = now + (a.mel % 4 === 0 ? 760 : 380); this.notes = (this.notes || []).concat([{ t: now, x: (Math.random() - 0.5) * 0.4 }]).slice(-6); }
    // birdsong by day, away from the crowd
    if (now > a.bird) { a.bird = now + 2200 + Math.random() * 5000; if (day > 0.5 && this.rainA < 0.3 && dF > 4) { const f = 2400 + Math.random() * 1400, n = 2 + (Math.random() * 3 | 0); for (let i = 0; i < n; i++) this.tone(f, f * 1.35, 0.09, 0.03, 'sine', (Math.random() - 0.5) * 1.4, i * 0.12); } }
  }
  // ---------------------------------------------------------------- weather and the hour: day, dusk, night with lamps, rain
  stepMood(dt, now) {
    if (this.auto && !this.rm) { const P = 230000, p = ((now - this.cycleT) / P) % 1; this.nightGoal = p > 0.66 && p < 0.92 ? 1 : 0; }
    const k = this.rm ? 1 : dt * 0.22; this.night += clamp(this.nightGoal - this.night, -k, k);
    if (!this.rm && now > this.rainNext) { if (this.rainGoal) { this.rainGoal = 0; this.rainNext = now + 160000 + Math.random() * 90000; } else { this.rainGoal = 1; this.rainNext = now + 32000; } }
    this.rainA += clamp(this.rainGoal - this.rainA, -dt * 0.25, dt * 0.25);
    const av = this.av; av.wet = clamp((av.wet || 0) + (this.rainA > 0.3 ? dt * 0.15 : -dt * 0.035), 0, 1); this.folkWet = clamp((this.folkWet || 0) + (this.rainA > 0.3 ? dt * 0.12 : -dt * 0.03), 0, 1);
    if (Math.abs(this.night - this.nightGoal) > 0.001 || this.rainA > 0.001) this.dirty = true;
  }
  drawMood(now) {
    const ctx = this.cx, n = this.night, g = 4 * n * (1 - n), r = this.rainA, W = this.cv.width, H = this.cv.height, d = this.dpr, Z = this.Z * d; if (n < 0.01 && g < 0.02 && r < 0.01) return;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (g > 0.02) { ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = 'rgba(255,150,70,' + (g * 0.6).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); }
    if (r > 0.01) { ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = 'rgba(176,190,205,' + (r * 0.55).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H); }
    if (n > 0.01) {
      ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = 'rgb(' + (255 - 200 * n | 0) + ',' + (255 - 182 * n | 0) + ',' + (255 - 115 * n | 0) + ')'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter'; const glow = (x, y, rad, a) => { const q = ctx.createRadialGradient(x, y, 0, x, y, rad); q.addColorStop(0, 'rgba(255,186,96,' + a + ')'); q.addColorStop(0.45, 'rgba(255,140,60,' + a * 0.35 + ')'); q.addColorStop(1, 'rgba(255,120,40,0)'); ctx.fillStyle = q; ctx.beginPath(); ctx.arc(x, y, rad, 0, TAU); ctx.fill(); };
      const fl = this.rm ? 1 : 0.85 + 0.15 * Math.sin(now * 0.017) * Math.sin(now * 0.031);
      const me = this.toWarp(...this.pt(this.av.x, this.av.y + 0.55 + this.hop(this.av, now), this.av.z)); if (me) glow(me[0] * d, me[1] * d, 2.8 * Z * fl, (0.55 * n).toFixed(3));
      for (const f of SOUND.fires) { const w = this.toWarp(...this.pt(f[0], f[1] + 0.3, f[2])); if (w) glow(w[0] * d, w[1] * d, 1.6 * Z * fl, (0.5 * n).toFixed(3)); }
      ctx.globalCompositeOperation = 'source-over'; ctx.fillStyle = 'rgba(255,250,235,' + (n * 0.85).toFixed(3) + ')'; const st = this.stars || (this.stars = Array.from({ length: 70 }, (_, i) => [((i * 97) % 100) / 100, ((i * 61) % 37) / 100, (i % 3) + 1]));
      for (const s of st) { const tw = 0.6 + 0.4 * Math.sin(now * 0.002 + s[0] * 40); ctx.globalAlpha = n * tw; ctx.fillRect(s[0] * W, s[1] * H, s[2] * d * 0.7, s[2] * d * 0.7); } ctx.globalAlpha = 1;
    }
    if (r > 0.01) { ctx.globalCompositeOperation = 'source-over'; ctx.strokeStyle = 'rgba(235,242,255,' + (0.55 * r).toFixed(3) + ')'; ctx.lineWidth = d; ctx.beginPath(); const N2 = (160 * r) | 0, t = now * 0.9;
      for (let i = 0; i < N2; i++) { const x = ((i * 137.5 + t * 0.21) % (W + 60)) - 30, y = ((i * 89.3 + t * (0.9 + (i % 5) * 0.08)) % (H + 80)) - 40; ctx.moveTo(x, y); ctx.lineTo(x - 5 * d, y + 18 * d); } ctx.stroke(); }
    ctx.restore();
  }
  // ---------------------------------------------------------------- townsfolk who stop to talk, and who follow you
  stepGossip(now) {
    if (now < this.gossipT) return; this.gossipT = now + 5500; const y = this.state.year, pool = TALK.filter(t => y >= t[0] && y <= t[1]); if (!pool.length) return; const av = this.av;
    for (let i = 0; i < this.folk.length; i++) { const a = this.folk[i]; if (a.follow > now || Math.hypot(a.x - av.x, a.z - av.z) > 9 || (a.saidT && now - a.saidT < 7000)) continue;
      for (let j = i + 1; j < this.folk.length; j++) { const b = this.folk[j]; if (b.follow > now || Math.hypot(a.x - b.x, a.z - b.z) > 2.2) continue;
        const T = pool[(this.gIdx = ((this.gIdx || 0) + 1)) % pool.length]; a.wait = b.wait = 7.5; a.path = b.path = null; a.flip = ((b.x - a.x) * RH[0] + (b.z - a.z) * RH[1]) < 0; b.flip = !a.flip;
        a.said = T[2]; a.saidT = now; b.said = T[3]; b.saidT = now + 3100; return; } }
  }
  follow(f, dt, now) { const av = this.av, k = this.folk.indexOf(f), ox = Math.cos(k * 1.7) * 0.7, oz = Math.sin(k * 1.7) * 0.5, tx = av.x + ox, tz = av.z + oz, dx = tx - f.x, dz = tz - f.z, L = Math.hypot(dx, dz);
    if (L < 0.35) { f.moving = false; return; } const st = Math.min(L, 2.4 * dt), nx = f.x + dx / L * st, nz = f.z + dz / L * st;
    if (this.walkable(nx, nz)) { f.x = nx; f.z = nz; } else if (this.walkable(nx, f.z)) f.x = nx; else if (this.walkable(f.x, nz)) f.z = nz; f.dist += st; f.moving = true; f.flip = (dx * RH[0] + dz * RH[1]) < 0; f.y = this.hAt(f.x, f.z); }
  drawSign(ctx, o, now) {
    const Z = this.Z, b = this.pt(o.x, o.y, o.z), t = this.pt(o.x, o.y + 1.05, o.z), w = 1.25 * Z, h = 0.3 * Z, x0 = t[0] - w / 2, y0 = t[1] - h;
    ctx.fillStyle = '#8a6448'; ctx.fillRect(b[0] - 0.04 * Z, t[1], 0.08 * Z, b[1] - t[1]);
    ctx.save(); ctx.shadowColor = 'rgba(43,38,34,0.25)'; ctx.shadowBlur = 0.08 * Z; ctx.shadowOffsetY = 0.04 * Z; ctx.fillStyle = '#c99a62'; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + w - (o.dir > 0 ? 0 : h * 0.6), y0); if (o.dir > 0) ctx.lineTo(x0 + w + h * 0.5, y0 + h / 2); ctx.lineTo(x0 + w, y0 + h); ctx.lineTo(x0 + (o.dir < 0 ? 0 : h * 0.6), y0 + h); if (o.dir < 0) ctx.lineTo(x0 - h * 0.5, y0 + h / 2); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.fillStyle = '#3a2a20'; ctx.font = '800 ' + Math.max(7, 0.15 * Z).toFixed(1) + 'px "Avenir Next", Avenir, "Nunito Sans", system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(o.la, t[0], y0 + h / 2 + 0.5);
    return [x0 - h * 0.5, y0, x0 + w + h * 0.5, b[1]];
  }
