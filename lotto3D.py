import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Simulateur Lotto 3D", layout="wide")
st.title("🎱 Simulateur Physique Lotto 3D")

html_code = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  body { margin: 0; background: #0f141e; color: white; font-family: sans-serif; overflow: hidden; user-select: none; }
  canvas { display: block; width: 100vw; height: 100vh; cursor: grab; }
  canvas:active { cursor: grabbing; }
  #top { position: absolute; top: 15px; left: 15px; right: 15px; display: flex; justify-content: space-between; pointer-events: none; }
  #res { background: rgba(15,20,30,0.85); border: 1px solid #38bdf8; border-radius: 10px; padding: 10px 15px; pointer-events: auto; }
  #tray { display: flex; gap: 8px; margin-top: 8px; min-height: 36px; align-items: center; }
  .ball { width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; color: #111; box-shadow: inset -2px -2px 5px rgba(0,0,0,0.4); }
  #btns { display: flex; flex-direction: column; gap: 8px; pointer-events: auto; }
  button { padding: 10px 16px; font-weight: bold; border: none; border-radius: 8px; cursor: pointer; color: white; }
  #bot { position: absolute; bottom: 15px; left: 15px; background: rgba(15,20,30,0.85); border: 1px solid #38bdf8; border-radius: 10px; padding: 10px 15px; font-size: 13px; }
</style>
</head>
<body>
<div id="top">
  <div id="res"><b style="color:#ffd700">Numéros tirés (6 + 1 Bonus) :</b><div id="tray">En attente...</div></div>
  <div id="btns">
    <button style="background:#0088ff" onclick="tirer()">🎱 Donner un numéro</button>
    <button style="background:#ff8800" onclick="init()">🔄 Réinitialiser</button>
  </div>
</div>
<div id="bot">
  Air : <input type="range" id="air" min="0" max="50" step="0.5" value="28"> <span id="vair">28</span><br>
  Rotation : <input type="range" id="rot" min="0" max="3000" step="50" value="3000"> <span id="vrot">3000</span><br>
  Vitesse : <input type="range" id="spd" min="0.1" max="2.5" step="0.1" value="1.0"> <span id="vspd">1.0</span>
</div>
<canvas id="cv"></canvas>
<script>
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const sAir = document.getElementById('air'), sRot = document.getElementById('rot'), sSpd = document.getElementById('spd');
sAir.oninput = () => document.getElementById('vair').innerText = sAir.value;
sRot.oninput = () => document.getElementById('vrot').innerText = sRot.value;
sSpd.oninput = () => document.getElementById('vspd').innerText = sSpd.value;

let W, H;
function resize() { W = cv.width = window.innerWidth; H = cv.height = window.innerHeight; }
window.onresize = resize; resize();

let balls = [], drawn = [], angY = 0, angX = 0, drag = false, px = 0, py = 0;
cv.onpointerdown = e => { drag = true; px = e.clientX; py = e.clientY; };
window.onpointerup = () => drag = false;
window.onpointermove = e => {
  if (!drag) return;
  angY += (e.clientX - px) * 0.01;
  angX = Math.max(-1.2, Math.min(1.2, angX + (e.clientY - py) * 0.01));
  px = e.clientX; py = e.clientY;
};

function init() {
  balls = []; drawn = [];
  document.getElementById('tray').innerHTML = 'En attente...';
  for (let i = 1; i <= 45; i++) {
    const a = i * 0.5, r = (i % 5) * 0.4;
    balls.push({
      n: i, col: `hsl(${(i * 8) % 360}, 85%, 55%)`,
      x: Math.cos(a) * r, y: -2 + i * 0.05, z: Math.sin(a) * r,
      vx: (Math.random() - 0.5) * 4, vy: 0, vz: (Math.random() - 0.5) * 4,
      spin: Math.random() * 6, act: true
    });
  }
}

function tirer() {
  const act = balls.filter(b => b.act);
  if (!act.length) return;
  let el = act.reduce((p, c) => (c.x*c.x + (c.y+5)*(c.y+5) + c.z*c.z) < (p.x*p.x + (p.y+5)*(p.y+5) + p.z*p.z) ? c : p);
  el.act = false; drawn.push(el);
  const tr = document.getElementById('tray');
  if (drawn.length === 1) tr.innerHTML = '';
  tr.innerHTML += `<div class="ball" style="background:${el.col}">${el.n}</div>`;
}

function proj(x, y, z) {
  let x1 = x * Math.cos(angY) - z * Math.sin(angY);
  let z1 = z * Math.cos(angY) + x * Math.sin(angY);
  let y2 = y * Math.cos(angX) - z1 * Math.sin(angX);
  let z2 = z1 * Math.cos(angX) + y * Math.sin(angX);
  let scale = 600 / (16 + z2);
  return { sx: W / 2 + x1 * scale, sy: H / 2 + y2 * scale, sc: scale, z: z2 };
}

let last = performance.now();
function loop(now) {
  requestAnimationFrame(loop);
  const dt = Math.min((now - last) / 1000, 0.03) * parseFloat(sSpd.value);
  last = now;
  const fA = parseFloat(sAir.value), fR = parseFloat(sRot.value);

  for (let i = 0; i < balls.length; i++) {
    let b = balls[i]; if (!b.act) continue;
    b.vy += 14 * dt;
    if (Math.hypot(b.x, b.z) < 2.4 && b.y > -3.4) {
      b.vy -= fA * Math.max(0.25, (5 + b.y) / 10) * 2 * dt;
      if (b.y < -1.2) { b.vx += (b.x * 2 + (Math.random() - 0.5) * 8) * dt; b.vz += (b.z * 2 + (Math.random() - 0.5) * 8) * dt; }
      b.spin += fR * 0.05 * dt;
    }
    b.vx *= 0.992; b.vy *= 0.992; b.vz *= 0.992; b.spin *= 0.98;
    b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;

    let d = Math.hypot(b.x, b.y, b.z);
    if (d > 4.62) {
      let nx = b.x / d, ny = b.y / d, nz = b.z / d;
      b.x = nx * 4.62; b.y = ny * 4.62; b.z = nz * 4.62;
      let dot = b.vx * nx + b.vy * ny + b.vz * nz;
      b.vx = (b.vx - 2 * dot * nx) * 0.88;
      b.vy = (b.vy - 2 * dot * ny) * 0.88;
      b.vz = (b.vz - 2 * dot * nz) * 0.88;
    }
    for (let j = i + 1; j < balls.length; j++) {
      let o = balls[j]; if (!o.act) continue;
      let dx = b.x - o.x, dy = b.y - o.y, dz = b.z - o.z, dist = Math.hypot(dx, dy, dz);
      if (dist > 0.001 && dist < 0.76) {
        let nx = dx / dist, ny = dy / dist, nz = dz / dist, ch = (0.76 - dist) * 0.5;
        b.x += nx * ch; b.y += ny * ch; b.z += nz * ch;
        o.x -= nx * ch; o.y -= ny * ch; o.z -= nz * ch;
        let imp = (b.vx - o.vx) * nx + (b.vy - o.vy) * ny + (b.vz - o.vz) * nz;
        if (imp < 0) {
          b.vx -= nx * imp * 0.92; b.vy -= ny * imp * 0.92; b.vz -= nz * imp * 0.92;
          o.vx += nx * imp * 0.92; o.vy += ny * imp * 0.92; o.vz += nz * imp * 0.92;
        }
      }
    }
  }

  ctx.clearRect(0, 0, W, H);
  // Dessin de la sphère 3D (anneaux)
  ctx.strokeStyle = 'rgba(56, 189, 248, 0.25)'; ctx.lineWidth = 1.5;
  for (let lat = -3; lat <= 3; lat += 1.5) {
    let r = Math.sqrt(25 - lat * lat); ctx.beginPath();
    for (let a = 0; a <= 6.4; a += 0.3) {
      let p = proj(Math.cos(a) * r, lat, Math.sin(a) * r);
      a === 0 ? ctx.moveTo(p.sx, p.sy) : ctx.lineTo(p.sx, p.sy);
    }
    ctx.stroke();
  }
  ctx.beginPath(); ctx.arc(W / 2, H / 2, 5 * (600 / 16), 0, Math.PI * 2); ctx.stroke();

  // Tri en profondeur (Z-buffer) et dessin des 45 boules
  let vis = balls.filter(b => b.act).map(b => ({ b, p: proj(b.x, b.y, b.z) })).sort((a, b) => b.p.z - a.p.z);
  for (let item of vis) {
    let { b, p } = item, r = 0.38 * p.sc;
    ctx.beginPath(); ctx.arc(p.sx, p.sy, r, 0, Math.PI * 2);
    ctx.fillStyle = b.col; ctx.fill();
    // Effet de tournoiement sur la pastille blanche du chiffre
    let visibilite = Math.abs(Math.cos(b.spin));
    if (visibilite > 0.35) {
      ctx.beginPath(); ctx.ellipse(p.sx, p.sy, r * 0.65 * visibilite, r * 0.65, b.spin * 0.2, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fill();
      if (fR < 1500 || b.spin < 2) {
        ctx.fillStyle = '#111'; ctx.font = `bold ${Math.max(8, Math.floor(r * 0.75))}px Arial`;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(b.n, p.sx, p.sy);
      }
    }
  }
}
init(); requestAnimationFrame(loop);
</script>
</body>
</html>"""

components.html(html_code, height=650)

