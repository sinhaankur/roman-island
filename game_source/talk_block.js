  // ---------------------------------------------------------------- the comic dialogue box: typed lines, then choices
  say(name, lines, choices, after) { clearInterval(this.typI); this.dlgAfter = after || null; this.setState({ dlg: { name: name, lines: lines || [], i: 0, choices: choices || null }, typ: 0, sheet: 'dlg', emote: false }); if (lines && lines.length) this.typeOn(); }
  typeOn() { clearInterval(this.typI); this.typI = setInterval(() => { const d = this.state.dlg; if (!d) { clearInterval(this.typI); return; } const L = d.lines[d.i] || ''; if (this.state.typ >= L.length) { clearInterval(this.typI); return; } const t = Math.min(L.length, this.state.typ + 2); this.setState({ typ: t }); if (t % 8 === 0) this.blip(); }, 28); }
  dlgNext = () => { const d = this.state.dlg; if (!d) return; const L = d.lines[d.i] || ''; if (this.state.typ < L.length) { clearInterval(this.typI); this.setState({ typ: L.length }); return; } if (d.i < d.lines.length - 1) { this.setState({ dlg: Object.assign({}, d, { i: d.i + 1 }), typ: 0 }); this.typeOn(); return; } if (!d.choices) this.closeDlg(); };
  closeDlg = () => { clearInterval(this.typI); const f = this.dlgAfter; this.dlgAfter = null; this.setState({ dlg: null, sheet: null, talk: null }); if (f) f(); };
  short(p) { return p.name.split(' ').slice(-1)[0]; }
  takeLetter = () => { const L = this.letterFor(this.state.year); if (!L) return; const p = ROME.find(q => q.id === L.to), nm = p ? this.short(p) : '';
    this.say('COURIER', ['A letter for ' + nm + ', from ' + L.fromShort + '. Mind the seal.', 'Where to find him? ' + L.clue], [{ t: 'I will take it', go: () => { this.setStep(L, 1); this.closeDlg(); this.setState({ letter: L.id, sheet: 'letter' }); this.chime(0); }, coral: true }, { t: 'Not now', go: () => this.closeDlg() }]); };
  openTalk = id => { const p = ROME.find(q => q.id === id); if (!p) return; this.setState({ talk: id, hint: false, stamp: null }); this.say(this.short(p).toUpperCase(), [p.greet], this.talkChoices(p)); requestAnimationFrame(() => this.drawPortrait()); };
  talkChoices(p) { const L = LETTERS.find(l => l.to === p.id), ch = [], nm = this.short(p).toUpperCase(), back = t => () => { this.setState({ talk: p.id }); this.say(nm, [t], this.talkChoices(p)); };
    if (L && this.state.letter === L.id) ch.push({ t: '✉ Give the letter', go: () => this.give(L, p), coral: true });
    else if (L && this.step(L) === 2) ch.push({ t: 'Ask me your question again', go: () => this.quiz(L, p), coral: true });
    ch.push({ t: 'What is the world made of?', go: back(p.w) }, { t: 'How can we know anything?', go: back(p.k) }, { t: 'How should I live?', go: back(p.l) }, { t: 'How do you think?', go: back(p.m) }, { t: 'Goodbye', go: () => this.closeDlg() }); return ch; }
  give(L, p) { this.setStep(L, 2); this.setState({ letter: null }); this.chime(1); this.say(this.short(p).toUpperCase(), [L.reply, 'In plain words: ' + L.plain], null, () => { this.setState({ talk: p.id }); this.quiz(L, p); }); }
  quiz(L, p) { this.say(this.short(p).toUpperCase(), ['Before you go, a question. ' + L.q], L.choices.map(c => ({ t: c.t, go: () => this.answer(L, p, c) }))); }
  answer(L, p, c) { const nm = this.short(p).toUpperCase(); if (!c.ok) { this.say(nm, [c.r + ' Think again.'], L.choices.map(q => ({ t: q.t, go: () => this.answer(L, p, q) }))); return; }
    this.setStep(L, 3); this.setState({ stamp: L.id }); this.burst = { t: performance.now() }; this.chime(2); const N = this.nextLetter();
    this.say(nm, [c.r], (N ? [{ t: 'Next story: ' + N.title + ' · ' + YT(N.go) + ' →', go: () => { this.closeDlg(); this.jumpTo(N.go); }, coral: true }] : []).concat([{ t: 'Goodbye', go: () => this.closeDlg() }])); }
  // ---------------------------------------------------------------- emotes in Latin, and what people answer
  emote = i => { const E = EMOTES[i], now = performance.now(), av = this.av; av.said = E[0] + ' · ' + E[1]; av.saidT = now; this.setState({ emote: false }); this.walked(); this.blip(1.6); let n = 0;
    for (const f of this.folk) { if (n >= 2 || Math.hypot(f.x - av.x, f.z - av.z) > 4.5) continue; const R = EMO_REPLY[i][(f.say++) % EMO_REPLY[i].length]; f.said = R[0] + ' · ' + R[1]; f.saidT = now + 700 + n * 550; f.wait = Math.max(f.wait, 3); if (i === 2) f.follow = now + 15000; n++; }
    for (const p of this.people(this.state.year)) if (Math.hypot(p.spot[0] - av.x, p.spot[2] - av.z) < 4.5) this.pSaid = { id: p.id, t: p.hello[0] + ' · ' + p.hello[1], at: now + 900 };
    if (i === 0) for (const g of SPOT.geese) if (Math.hypot(g[0] - av.x, g[2] - av.z) < 6) { this.honk(); break; } };
  toggleEmote = () => this.setState({ emote: !this.state.emote });
  toggleSound = () => { const s = !this.state.sound; this.setState({ sound: s }); this.startAudio(); if (this.au) this.au.master.gain.setTargetAtTime(s ? 0.8 : 0, this.au.ctx.currentTime, 0.1); setTimeout(() => this.save(), 0); };
  toggleNight = () => { this.auto = false; this.nightGoal = this.nightGoal > 0.5 ? 0 : 1; this.setState({ nightOn: this.nightGoal > 0.5 }); };
  openTabella = () => this.setState({ sheet: 'tabella', emote: false });
