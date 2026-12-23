"""
Frame-y, the 3D living-masterpiece guide.

A golden picture frame with a painted portrait, a red beret, arms and legs.
It jumps, waves, thinks, celebrates with confetti, follows your pointer with
its eyes and pops up facts when you tap it, the floating palette or the brush.

Built with three.js (loaded from cdnjs). If WebGL or the CDN is unavailable,
a friendly 2D fallback is shown, so the app never breaks.
"""

import json

GUIDE_HTML = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  html, body { margin:0; height:100%; background:transparent; overflow:hidden;
    font-family:'Poppins','Segoe UI',system-ui,-apple-system,sans-serif; }
  #wrap { position:relative; width:100%; height:100%; border-radius:24px; overflow:hidden;
    background: radial-gradient(circle at 22% 30%, #4a2a8a 0%, #2a1766 45%, #170c3a 100%);
    border:2px solid rgba(212,160,23,.55); box-shadow:0 10px 40px rgba(0,0,0,.45), inset 0 0 60px rgba(212,160,23,.12);
    box-sizing:border-box; }
  #stars i { position:absolute; width:4px; height:4px; border-radius:50%; background:#ffe9a8;
    box-shadow:0 0 8px 2px rgba(255,214,102,.8); animation: tw 3s ease-in-out infinite; opacity:.2; }
  @keyframes tw { 0%,100%{opacity:.15} 50%{opacity:.95} }
  #c { position:absolute; inset:0; width:100%; height:100%; touch-action:manipulation; }
  #bubble { position:absolute; right:16px; top:16px; width:44%; max-width:380px; box-sizing:border-box;
    background:#fff8e7; color:#3b2a14; border:3px solid #d4a017; border-radius:20px; padding:12px 14px 10px;
    box-shadow:0 8px 24px rgba(0,0,0,.35); animation: pop .5s cubic-bezier(.2,1.4,.4,1); }
  #bubble:before { content:''; position:absolute; left:-16px; top:46px; border:9px solid transparent;
    border-right:14px solid #d4a017; }
  @keyframes pop { from{ transform:scale(.6); opacity:0 } to{ transform:scale(1); opacity:1 } }
  #chip { display:inline-block; background:linear-gradient(90deg,#d4a017,#f2c94c); color:#3b2a14;
    font-weight:700; font-size:11px; letter-spacing:.4px; border-radius:999px; padding:3px 10px; margin-bottom:6px; }
  #msg { font-size:14px; line-height:1.4; font-weight:600; min-height:42px; }
  #quote { font-size:12px; line-height:1.35; font-style:italic; color:#7a4b00; margin-top:6px; }
  #btns { display:flex; gap:8px; margin-top:8px; flex-wrap:wrap; }
  #btns button { cursor:pointer; border:2px solid #d4a017; background:#fff; color:#3b2a14; font-weight:700;
    font-size:12px; border-radius:999px; padding:5px 12px; transition:transform .15s, background .15s; }
  #btns button:hover { transform:translateY(-2px) scale(1.04); background:#ffe9a8; }
  #hint { position:absolute; left:50%; bottom:8px; transform:translateX(-50%); font-size:11px; color:#ffe9a8;
    background:rgba(0,0,0,.35); padding:3px 12px; border-radius:999px; white-space:nowrap; transition:opacity .6s; }
  #popup { position:absolute; inset:0; display:none; align-items:center; justify-content:center;
    background:rgba(10,5,30,.55); z-index:5; }
  #popcard { position:relative; width:78%; max-width:360px; background:#fff8e7; color:#3b2a14;
    border:3px solid #d4a017; border-radius:20px; padding:16px 18px; box-shadow:0 12px 40px rgba(0,0,0,.5);
    animation: pop .4s cubic-bezier(.2,1.4,.4,1); }
  #popcard h3 { margin:0 0 6px; font-size:17px; }
  #popcard p { margin:0; font-size:14px; line-height:1.45; }
  #popx { position:absolute; right:10px; top:6px; border:none; background:none; font-size:24px; cursor:pointer; color:#7a4b00; }
  #fallback { display:none; position:absolute; left:6%; top:40%; font-size:110px; cursor:pointer;
    animation: bounce 1.2s ease-in-out infinite; user-select:none; }
  @keyframes bounce { 0%,100%{ transform:translateY(0) } 50%{ transform:translateY(-24px) } }
  @media (max-width: 560px) {
    #bubble { left:10px; right:10px; top:10px; width:auto; max-width:none; padding:9px 12px 8px; }
    #bubble:before { display:none; }
    #msg { font-size:12.5px; min-height:0; }
    #quote { font-size:11px; }
    #fallback { left:36%; top:56%; font-size:90px; }
  }
</style>
</head>
<body>
<div id="wrap">
  <div id="stars"></div>
  <canvas id="c"></canvas>
  <div id="fallback">🖼️</div>
  <div id="bubble">
    <div id="chip"></div>
    <div id="msg"></div>
    <div id="quote"></div>
    <div id="btns">
      <button id="tipBtn">💡 Tip</button>
      <button id="cheerBtn">✨ Cheer me on</button>
    </div>
  </div>
  <div id="hint">👆 Tap me, the palette or the brush!</div>
  <div id="popup"><div id="popcard"><button id="popx" aria-label="Close">×</button><h3 id="poptitle"></h3><p id="poptext"></p></div></div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function () {
  const S = __STATE__;
  const $ = (id) => document.getElementById(id);
  const wrap = $('wrap');

  // ---------- twinkling stars ----------
  for (let i = 0; i < 46; i++) {
    const d = document.createElement('i');
    d.style.left = Math.random() * 100 + '%';
    d.style.top = Math.random() * 100 + '%';
    d.style.animationDelay = (Math.random() * 3) + 's';
    d.style.transform = 'scale(' + (0.5 + Math.random() * 1.1) + ')';
    $('stars').appendChild(d);
  }

  // ---------- speech bubble ----------
  let typer = null;
  function say(text) {
    clearInterval(typer);
    const el = $('msg'); el.textContent = '';
    let i = 0;
    const speed = Math.max(10, Math.min(28, 2200 / Math.max(text.length, 1)));
    typer = setInterval(() => { el.textContent = text.slice(0, ++i); if (i >= text.length) clearInterval(typer); }, speed);
  }
  let qi = Math.floor(Math.random() * S.quotes.length);
  function showQuote() { $('quote').textContent = '✨ ' + S.quotes[qi % S.quotes.length]; qi++; }
  $('chip').textContent = S.chip;
  say(S.message);
  showQuote();

  // ---------- popup ----------
  function openPop(title, text) { $('poptitle').textContent = title; $('poptext').textContent = text; $('popup').style.display = 'flex'; }
  $('popx').onclick = () => { $('popup').style.display = 'none'; };
  $('popup').onclick = (e) => { if (e.target === $('popup')) $('popup').style.display = 'none'; };
  function hideHint() { $('hint').style.opacity = 0; }

  let tipI = 0, cheerI = 0;

  // ---------- fallback if three.js / WebGL is not available ----------
  function useFallback() {
    $('c').style.display = 'none';
    const fb = $('fallback'); fb.style.display = 'block';
    fb.onclick = () => { hideHint(); say(S.cheers[cheerI++ % S.cheers.length]); showQuote(); };
    $('tipBtn').onclick = () => { say(S.tips[tipI++ % S.tips.length]); };
    $('cheerBtn').onclick = () => { say(S.cheers[cheerI++ % S.cheers.length]); showQuote(); };
  }
  if (typeof THREE === 'undefined') { useFallback(); return; }
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas: $('c'), antialias: true, alpha: true }); }
  catch (e) { useFallback(); return; }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

  // ---------- scene ----------
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
  scene.add(new THREE.AmbientLight(0xffffff, 0.8));
  const dl = new THREE.DirectionalLight(0xfff1cc, 0.9); dl.position.set(3, 5, 6); scene.add(dl);
  const pl = new THREE.PointLight(0xffc857, 0.7, 25); pl.position.set(-3, 2, 5); scene.add(pl);

  // ---------- painted portrait texture (an original, simplified portrait) ----------
  function paintTexture() {
    const c = document.createElement('canvas'); c.width = 300; c.height = 400;
    const g = c.getContext('2d');
    const sky = g.createLinearGradient(0, 0, 0, 400);
    sky.addColorStop(0, '#6f8a73'); sky.addColorStop(0.55, '#b9b07a'); sky.addColorStop(1, '#4d4a2c');
    g.fillStyle = sky; g.fillRect(0, 0, 300, 400);
    g.fillStyle = '#5b7a78'; g.beginPath(); g.moveTo(0, 170);
    g.bezierCurveTo(60, 120, 110, 190, 170, 150); g.bezierCurveTo(220, 115, 260, 160, 300, 130);
    g.lineTo(300, 240); g.lineTo(0, 240); g.fill();
    g.strokeStyle = '#9fc2c4'; g.lineWidth = 6;
    g.beginPath(); g.moveTo(10, 238); g.bezierCurveTo(60, 200, 90, 262, 140, 228); g.stroke();
    g.beginPath(); g.moveTo(290, 218); g.bezierCurveTo(240, 190, 215, 252, 180, 228); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,0.2)'; g.lineWidth = 3;
    for (let i = 0; i < 10; i++) { g.beginPath(); g.arc(28 + i * 28, 58 + (i % 3) * 18, 9 + (i % 4) * 3, 0, Math.PI * 1.6); g.stroke(); }
    g.fillStyle = '#2b1d12'; g.beginPath(); g.moveTo(95, 130);
    g.bezierCurveTo(70, 200, 60, 300, 80, 400); g.lineTo(220, 400);
    g.bezierCurveTo(240, 300, 230, 200, 205, 130); g.bezierCurveTo(190, 60, 110, 60, 95, 130); g.fill();
    g.fillStyle = '#1d1a16'; g.beginPath(); g.moveTo(55, 400);
    g.bezierCurveTo(65, 300, 110, 268, 150, 268); g.bezierCurveTo(190, 268, 235, 300, 245, 400); g.fill();
    g.fillStyle = '#e3b78e'; g.fillRect(133, 190, 34, 90);
    g.beginPath(); g.moveTo(103, 288); g.bezierCurveTo(130, 326, 170, 326, 197, 288);
    g.bezierCurveTo(180, 266, 120, 266, 103, 288); g.fill();
    g.fillStyle = '#e8bf96'; g.beginPath(); g.ellipse(150, 145, 48, 60, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#e3b78e'; g.beginPath(); g.ellipse(150, 368, 40, 17, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#2b1d12'; g.beginPath(); g.moveTo(100, 122);
    g.bezierCurveTo(125, 92, 175, 92, 200, 122); g.bezierCurveTo(182, 106, 118, 106, 100, 122); g.fill();
    g.strokeStyle = 'rgba(60,40,10,0.22)'; g.lineWidth = 1;
    for (let i = 0; i < 26; i++) {
      const x = Math.random() * 300, y = Math.random() * 400;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + (Math.random() - .5) * 60, y + (Math.random() - .5) * 60); g.stroke();
    }
    const v = g.createRadialGradient(150, 200, 120, 150, 200, 290);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(30,18,5,0.55)');
    g.fillStyle = v; g.fillRect(0, 0, 300, 400);
    return new THREE.CanvasTexture(c);
  }

  // ---------- Frame-y the guide ----------
  const guide = new THREE.Group(); guide.userData.root = 'guide'; guide.userData.base = new THREE.Vector3();
  scene.add(guide);
  const gold = new THREE.MeshStandardMaterial({ color: 0xd4a017, metalness: 0.85, roughness: 0.28 });
  const darkGold = new THREE.MeshStandardMaterial({ color: 0x8a6508, metalness: 0.7, roughness: 0.4 });
  const W = 1.8, H = 2.3, T = 0.2, B = 0.15, IW = W - 2 * B, IH = H - 2 * B;
  function bar(w, h, d, x, y, z, mat) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); guide.add(m); return m;
  }
  bar(W, B, T, 0, H / 2 - B / 2, 0, gold); bar(W, B, T, 0, -H / 2 + B / 2, 0, gold);
  bar(B, H, T, -W / 2 + B / 2, 0, 0, gold); bar(B, H, T, W / 2 - B / 2, 0, 0, gold);
  bar(IW, 0.05, 0.12, 0, IH / 2 - 0.025, 0.02, darkGold); bar(IW, 0.05, 0.12, 0, -IH / 2 + 0.025, 0.02, darkGold);
  bar(0.05, IH, 0.12, -IW / 2 + 0.025, 0, 0.02, darkGold); bar(0.05, IH, 0.12, IW / 2 - 0.025, 0, 0.02, darkGold);
  [[-1, 1], [1, 1], [-1, -1], [1, -1]].forEach(([sx, sy]) => {
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 16), gold);
    s.position.set(sx * (W / 2 - 0.05), sy * (H / 2 - 0.05), 0.05); guide.add(s);
  });
  const portrait = new THREE.Mesh(new THREE.PlaneGeometry(IW, IH),
    new THREE.MeshStandardMaterial({ map: paintTexture(), roughness: 0.85 }));
  portrait.position.z = 0.03; guide.add(portrait);

  // eyes that follow the pointer
  const eyeWhite = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3 });
  const pupilMat = new THREE.MeshBasicMaterial({ color: 0x1a1209 });
  function makeEye(x) {
    const g = new THREE.Group(); g.position.set(x, 0.325, 0.07);
    const w = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 24), eyeWhite); w.scale.z = 0.5; g.add(w);
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.036, 16, 16), pupilMat); p.position.z = 0.03; g.add(p);
    guide.add(g); return { g, w, p };
  }
  const eyes = [makeEye(-0.115), makeEye(0.115)];
  const mouth = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.011, 8, 28, Math.PI),
    new THREE.MeshBasicMaterial({ color: 0x8e2f2f }));
  mouth.position.set(0, 0.135, 0.065); mouth.rotation.z = Math.PI; guide.add(mouth);
  [-0.2, 0.2].forEach((x) => {
    const ch = new THREE.Mesh(new THREE.CircleGeometry(0.05, 20),
      new THREE.MeshBasicMaterial({ color: 0xff8a8a, transparent: true, opacity: 0.35 }));
    ch.position.set(x, 0.2, 0.062); guide.add(ch);
  });

  // beret
  const beret = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), new THREE.MeshStandardMaterial({ color: 0xc0392b, roughness: 0.7 }));
  beret.scale.set(1, 0.38, 1); beret.position.set(-0.1, H / 2 + 0.1, 0); beret.rotation.z = 0.18; guide.add(beret);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.1, 8), new THREE.MeshStandardMaterial({ color: 0x7a1f16 }));
  stem.position.set(-0.07, H / 2 + 0.3, 0); guide.add(stem);

  // arms and legs
  const sleeve = new THREE.MeshStandardMaterial({ color: 0x4b3621 });
  const glove = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4 });
  const shoeMat = new THREE.MeshStandardMaterial({ color: 0xc0392b, roughness: 0.5 });
  function makeArm(side) {
    const piv = new THREE.Group(); piv.position.set(side * (W / 2 + 0.02), -0.1, 0);
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.55, 12), sleeve); arm.position.y = -0.27; piv.add(arm);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 16), glove); hand.position.y = -0.56; piv.add(hand);
    piv.rotation.z = side * 0.35; guide.add(piv); return piv;
  }
  const armL = makeArm(-1), armR = makeArm(1);
  function makeLeg(x) {
    const piv = new THREE.Group(); piv.position.set(x, -H / 2, 0);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.4, 10), sleeve); leg.position.y = -0.2; piv.add(leg);
    const shoe = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 12), shoeMat);
    shoe.scale.set(1, 0.6, 1.5); shoe.position.set(0, -0.42, 0.06); piv.add(shoe);
    guide.add(piv); return piv;
  }
  const legL = makeLeg(-0.4), legR = makeLeg(0.4);

  // ---------- floating props ----------
  const palette = new THREE.Group(); palette.userData.root = 'palette'; palette.userData.base = new THREE.Vector3();
  const pb = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.07, 40), new THREE.MeshStandardMaterial({ color: 0xe9c99a, roughness: 0.6 }));
  pb.scale.set(1.25, 1, 1); palette.add(pb);
  [0xe63946, 0xf4a261, 0xe9c46a, 0x2a9d8f, 0x457b9d, 0x9b5de5].forEach((col, i) => {
    const a = (i / 6) * Math.PI * 1.6 + 0.4;
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), new THREE.MeshStandardMaterial({ color: col, roughness: 0.4 }));
    s.position.set(Math.cos(a) * 0.62, 0.07, Math.sin(a) * 0.36); s.scale.y = 0.6; palette.add(s);
  });
  palette.rotation.x = 1.1; scene.add(palette);

  const brush = new THREE.Group(); brush.userData.root = 'brush'; brush.userData.base = new THREE.Vector3();
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 1.0, 12), new THREE.MeshStandardMaterial({ color: 0x7b4a22 })); brush.add(handle);
  const ferrule = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.2, 12), new THREE.MeshStandardMaterial({ color: 0xcfd3d6, metalness: 0.8, roughness: 0.3 }));
  ferrule.position.y = 0.6; brush.add(ferrule);
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.32, 12), new THREE.MeshStandardMaterial({ color: 0xe63946 }));
  tip.position.y = 0.86; brush.add(tip);
  brush.rotation.z = -0.7; scene.add(brush);

  // ---------- layout (desktop: guide left, bubble right; phone: guide low, bubble on top) ----------
  function layout() {
    const w = wrap.clientWidth || 600, h = wrap.clientHeight || 440;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    if (w > 560) {
      camera.position.set(0, 0.1, 7.2);
      guide.userData.base.set(-2.5, -0.05, 0); guide.userData.s = 1;
      palette.userData.base.set(-0.55, 1.15, 0); brush.userData.base.set(-0.7, -1.15, 0);
    } else {
      camera.position.set(0, -0.2, 9.8);
      guide.userData.base.set(0, -1.2, 0); guide.userData.s = 0.92;
      palette.userData.base.set(-2.0, -0.3, 0); brush.userData.base.set(2.1, -0.9, 0);
    }
    camera.lookAt(0, 0, 0); camera.updateProjectionMatrix();
  }
  layout();
  if (window.ResizeObserver) new ResizeObserver(layout).observe(wrap); else window.addEventListener('resize', layout);

  // ---------- confetti ----------
  const confetti = [];
  const confGeo = new THREE.PlaneGeometry(0.1, 0.16);
  const confCols = [0xe63946, 0xffd166, 0x06d6a0, 0x4cc9f0, 0xc77dff];
  function burst() {
    for (let i = 0; i < 70; i++) {
      const m = new THREE.Mesh(confGeo, new THREE.MeshBasicMaterial({ color: confCols[i % 5], side: THREE.DoubleSide }));
      m.position.set(guide.position.x + (Math.random() - 0.5) * 0.8, guide.position.y + 1.2, 0.3);
      m.userData.v = new THREE.Vector3((Math.random() - 0.5) * 4, 2 + Math.random() * 3, (Math.random() - 0.2) * 1.5);
      m.userData.r = new THREE.Vector3(Math.random() * 8, Math.random() * 8, Math.random() * 8);
      m.userData.life = 2.2 + Math.random();
      scene.add(m); confetti.push(m);
    }
  }

  // ---------- animation state ----------
  let anim = null, waveUntil = 0, shakeUntil = 0, mood = S.mood;
  const clock = new THREE.Clock();
  const pointer = new THREE.Vector2(0, 0);
  function doJump(n, h, spin) { anim = { left: n, total: n, t: 0, dur: 0.62, h: h, spin: spin }; }
  function wave(sec) { waveUntil = clock.elapsedTime + sec; }

  function animate() {
    requestAnimationFrame(animate);
    const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
    const b = guide.userData.base;
    let y = b.y + Math.sin(t * 2) * 0.04, sx = 1, sy = 1;
    let rz = Math.sin(t * 1.2) * 0.035, ry = pointer.x * 0.25;
    let lookY = pointer.y * 0.5, lookX = pointer.x * 0.5;
    let mouthScale = 1, mouthRot = Math.PI;

    if (mood === 'think') { rz += Math.sin(t * 3) * 0.1; lookY = 0.9; lookX = Math.sin(t * 2) * 0.6; mouthScale = 0.45; }
    if (mood === 'sad') { rz += 0.12; mouthRot = 0; if (t < shakeUntil) ry += Math.sin(t * 24) * 0.12; }
    if (mood === 'happy' || mood === 'cheer') { mouthScale = 1.3; }

    let legSwing = 0;
    if (anim) {
      anim.t += dt / anim.dur;
      const p = Math.min(anim.t, 1), hh = Math.sin(Math.PI * p);
      y += hh * anim.h;
      sy = 1 + 0.12 * hh - ((p < 0.12 || p > 0.88) ? 0.1 : 0);
      sx = 1 / Math.sqrt(sy);
      if (anim.spin) ry += p * Math.PI * 2;
      legSwing = hh * 0.6;
      if (anim.t >= 1) { anim.left--; anim.t = 0; if (anim.left <= 0) anim = null; }
    }
    const s = guide.userData.s;
    guide.position.set(b.x, y, 0);
    guide.rotation.set(0, ry, rz);
    guide.scale.set(s * sx, s * sy, s * sx);

    armR.rotation.z = (t < waveUntil) ? 2.4 + Math.sin(t * 9) * 0.4 : 0.35 + Math.sin(t * 1.5) * 0.05;
    armL.rotation.z = -0.35 - Math.sin(t * 1.5 + 1) * 0.05 - legSwing * 0.8;
    legL.rotation.x = legSwing; legR.rotation.x = -legSwing;

    mouth.scale.set(mouthScale, mouthScale, 1); mouth.rotation.z = mouthRot;
    const blink = (t % 3.7) < 0.12;
    eyes.forEach((e) => {
      e.w.scale.y = blink ? 0.1 : 1; e.p.scale.y = blink ? 0.1 : 1;
      e.p.position.x += (lookX * 0.03 - e.p.position.x) * 0.2;
      e.p.position.y += (lookY * 0.03 - e.p.position.y) * 0.2;
    });

    palette.position.set(palette.userData.base.x, palette.userData.base.y + Math.sin(t * 1.6) * 0.12, 0);
    palette.rotation.y = Math.sin(t) * 0.4 + (palette.userData.spin || 0);
    brush.position.set(brush.userData.base.x, brush.userData.base.y + Math.sin(t * 1.4 + 1) * 0.12, 0);
    brush.rotation.y = t * 0.8;
    if (palette.userData.spin) palette.userData.spin *= 0.94;

    for (let i = confetti.length - 1; i >= 0; i--) {
      const m = confetti[i], u = m.userData;
      u.v.y -= 6 * dt; m.position.addScaledVector(u.v, dt);
      m.rotation.x += u.r.x * dt; m.rotation.y += u.r.y * dt; m.rotation.z += u.r.z * dt;
      u.life -= dt;
      if (u.life <= 0) { scene.remove(m); m.material.dispose(); confetti.splice(i, 1); }
    }
    renderer.render(scene, camera);
  }

  // ---------- interaction ----------
  const raycaster = new THREE.Raycaster();
  const canvas = $('c');
  function setPointer(e) {
    const r = canvas.getBoundingClientRect();
    pointer.x = ((e.clientX - r.left) / r.width) * 2 - 1;
    pointer.y = -(((e.clientY - r.top) / r.height) * 2 - 1);
  }
  function hit() {
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects([guide, palette, brush], true);
    if (!hits.length) return null;
    let o = hits[0].object;
    while (o && !o.userData.root) o = o.parent;
    return o ? o.userData.root : null;
  }
  canvas.addEventListener('pointermove', (e) => { setPointer(e); canvas.style.cursor = hit() ? 'pointer' : 'default'; });
  canvas.addEventListener('pointerdown', (e) => {
    setPointer(e);
    const r = hit(); if (!r) return;
    hideHint();
    if (r === 'guide') {
      mood = 'cheer';
      say(S.cheers[cheerI++ % S.cheers.length]); showQuote();
      doJump(1, 1.1, Math.random() < 0.4); wave(2);
    } else if (r === 'palette') {
      palette.userData.spin = 6; openPop(S.facts.palette.title, S.facts.palette.text);
    } else if (r === 'brush') {
      doJump(1, 0.7, false); openPop(S.facts.brush.title, S.facts.brush.text);
    }
  });
  $('tipBtn').onclick = () => { hideHint(); say(S.tips[tipI++ % S.tips.length]); doJump(1, 0.8, false); };
  $('cheerBtn').onclick = () => { hideHint(); say(S.cheers[cheerI++ % S.cheers.length]); showQuote(); doJump(2, 0.9, true); burst(); wave(3); };

  // ---------- opening move based on mood ----------
  if (mood === 'wave') { doJump(1, 0.9, false); wave(4); }
  else if (mood === 'cheer') { doJump(2, 0.8, false); wave(3); }
  else if (mood === 'happy') { doJump(3, 1.0, true); wave(5); setTimeout(burst, 350); }
  else if (mood === 'sad') { shakeUntil = clock.elapsedTime + 1.2; }
  setTimeout(hideHint, 9000);
  animate();
})();
</script>
</body>
</html>
"""


def build_guide_html(state: dict) -> str:
    """Insert the guide's state (message, mood, tips, ...) into the HTML page safely."""
    payload = json.dumps(state, ensure_ascii=False).replace("</", "<\\/")
    return GUIDE_HTML.replace("__STATE__", payload)
