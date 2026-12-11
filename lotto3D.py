import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Simulateur Lotto 3D",
    page_icon="🎱",
    layout="wide"
)

st.title("🎱 Simulateur Physique Lotto 3D (45 Boules)")
st.markdown("Maintenez le **clic gauche** (ou le doigt sur mobile) et glissez pour faire pivoter la sphère en 3D.")

html_code = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<style>
  body {
    margin: 0;
    padding: 0;
    background-color: #0f141e;
    color: #ffffff;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    overflow: hidden;
    user-select: none;
  }
  #ui-top {
    position: absolute;
    top: 15px;
    left: 15px;
    right: 15px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    pointer-events: none;
    z-index: 10;
  }
  #results-box {
    background: rgba(15, 20, 30, 0.85);
    border: 1px solid rgba(100, 180, 255, 0.3);
    border-radius: 12px;
    padding: 12px 18px;
    pointer-events: auto;
    min-width: 280px;
  }
  #results-title {
    font-size: 15px;
    font-weight: bold;
    color: #ffd700;
    margin-bottom: 8px;
  }
  #balls-tray {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    min-height: 38px;
    align-items: center;
  }
  .drawn-ball {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    font-size: 15px;
    color: #111;
    box-shadow: inset -3px -3px 6px rgba(0,0,0,0.4), 0 2px 5px rgba(0,0,0,0.5);
    position: relative;
  }
  .bonus-tag {
    position: absolute;
    bottom: -14px;
    font-size: 9px;
    color: #ffd700;
    text-transform: uppercase;
  }
  #buttons-box {
    display: flex;
    flex-direction: column;
    gap: 10px;
    pointer-events: auto;
  }
  button {
    padding: 10px 18px;
    font-size: 15px;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    transition: transform 0.1s, opacity 0.2s;
  }
  button:active { transform: scale(0.96); }
  #btn-draw {
    background-color: #0088ff;
    color: white;
    box-shadow: 0 4px 12px rgba(0, 136, 255, 0.4);
  }
  #btn-draw:hover { background-color: #0077e6; }
  #btn-reset {
    background-color: #ff8800;
    color: white;
  }
  #btn-reset:hover { background-color: #e67a00; }
  #ui-bottom {
    position: absolute;
    bottom: 15px;
    left: 15px;
    background: rgba(15, 20, 30, 0.85);
    border: 1px solid rgba(100, 180, 255, 0.3);
    border-radius: 12px;
    padding: 12px 18px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    z-index: 10;
  }
  .slider-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    font-size: 13px;
  }
  .slider-row label { width: 110px; color: #cbd5e1; }
  .slider-row input[type=range] { width: 140px; cursor: pointer; }
  .slider-row span { width: 55px; text-align: right; font-weight: bold; color: #38bdf8; }
</style>
<script src="https://cloudflare.com"></script>
</head>
<body>

<div id="ui-top">
  <div id="results-box">
    <div id="results-title">Numéros tirés (6 + 1 Bonus) :</div>
    <div id="balls-tray"><span style="color:#64748b; font-size:13px;">En attente du tirage...</span></div>
  </div>
  <div id="buttons-box">
    <button id="btn-draw" onclick="tirerUneBoule()">🎱 Donner un numéro</button>
    <button id="btn-reset" onclick="reinitialiser()">🔄 Réinitialiser</button>
  </div>
</div>

<div id="ui-bottom">
  <div class="slider-row">
    <label>Souffle Air :</label>
    <input type="range" id="slider-air" min="0" max="50" step="0.5" value="28">
    <span id="val-air">28.0</span>
  </div>
  <div class="slider-row">
    <label>Tournoiement :</label>
    <input type="range" id="slider-rot" min="0" max="3000" step="50" value="3000">
    <span id="val-rot">3000</span>
  </div>
  <div class="slider-row">
    <label>Vitesse Sim :</label>
    <input type="range" id="slider-speed" min="0.05" max="2.5" step="0.05" value="1.0">
    <span id="val-speed">1.0x</span>
  </div>
</div>

<script>
const sAir = document.getElementById('slider-air');
const sRot = document.getElementById('slider-rot');
const sSpeed = document.getElementById('slider-speed');
sAir.oninput = () => document.getElementById('val-air').innerText = parseFloat(sAir.value).toFixed(1);
sRot.oninput = () => document.getElementById('val-rot').innerText = sRot.value;
sSpeed.oninput = () => document.getElementById('val-speed').innerText = parseFloat(sSpeed.value).toFixed(2) + 'x';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f141e);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);
let camTheta = 0;
let camPhi = Math.PI / 2;
const camRadius = 17.5;

function updateCameraPosition() {
  camera.position.x = camRadius * Math.sin(camPhi) * Math.sin(camTheta);
  camera.position.y = camRadius * Math.cos(camPhi);
  camera.position.z = camRadius * Math.sin(camPhi) * Math.cos(camTheta);
  camera.lookAt(0, 0, 0);
}
updateCameraPosition();

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

const ambientLight = new THREE.AmbientLight(0xffffff, 0.65);
scene.add(ambientLight);
const dirLight = new THREE.DirectionalLight(0xffffff, 0.85);
dirLight.position.set(5, 10, 7);
scene.add(dirLight);

const RAYON_SPHERE = 5.0;
const RAYON_BOULE = 0.38;
const GRAVITE = -14.0;
const FRICTION = 0.65;
const AMORTISSEMENT = 0.992;
const VITESSE_MAX = 22.0;
const ROTATION_MAX = 3500.0;

const sphereGeo = new THREE.SphereGeometry(RAYON_SPHERE, 28, 20);
const wireMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8, wireframe: true, transparent: true, opacity: 0.22 });
const sphereMesh = new THREE.Mesh(sphereGeo, wireMat);
scene.add(sphereMesh);

const tubeGeo = new THREE.CylinderGeometry(0.65, 0.65, 1.4, 16, 1, true);
const tubeMat = new THREE.MeshBasicMaterial({ color: 0xffd700, wireframe: true, transparent: true, opacity: 0.5 });
const tubeMesh = new THREE.Mesh(tubeGeo, tubeMat);
tubeMesh.position.set(0, RAYON_SPHERE + 0.6, 0);
scene.add(tubeMesh);

function creerTextureBoule(numero, couleurHex) {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');

  ctx.fillStyle = couleurHex;
  ctx.fillRect(0, 0, 256, 128);

  const positions =;
  positions.forEach(x => {
    ctx.beginPath();
    ctx.arc(x, 64, 34, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    ctx.fillStyle = '#111111';
    ctx.font = 'bold 36px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(numero.toString(), x, 66);
  });

  return new THREE.CanvasTexture(canvas);
}

let boules = [];
let numerosTires = [];
const bouleGeo = new THREE.SphereGeometry(RAYON_BOULE, 20, 16);

function creerBoules() {
  boules.forEach(b => scene.remove(b.mesh));
  boules = [];
  numerosTires = [];
  document.getElementById('balls-tray').innerHTML = '<span style="color:#64748b; font-size:13px;">En attente du tirage...</span>';

  for (let i = 1; i <= 45; i++) {
    const hue = (i * 8) % 360;
    const couleurCss = `hsl(${hue}, 85%, 55%)`;
    const texture = creerTextureBoule(i, couleurCss);
    const mat = new THREE.MeshStandardMaterial({ map: texture, roughness: 0.3, metalness: 0.1 });
    const mesh = new THREE.Mesh(bouleGeo, mat);

    const angle = i * 0.5;
    const r = (i % 5) * 0.4;
    mesh.position.set(Math.cos(angle) * r, 2.0 + (i * 0.05), Math.sin(angle) * r);
    scene.add(mesh);

    boules.push({
      numero: i,
      couleur: couleurCss,
      mesh: mesh,
      vel: new THREE.Vector3((Math.random() - 0.5) * 4, 0, (Math.random() - 0.5) * 4),
      rotVel: new THREE.Vector3((Math.random() - 0.5) * 1000, (Math.random() - 0.5) * 1000, (Math.random() - 0.5) * 1000),
      active: true
    });
  }
}

function tirerUneBoule() {
  const actives = boules.filter(b => b.active);
  if (actives.length === 0) return;

  const sommet = new THREE.Vector3(0, RAYON_SPHERE, 0);
  let elue = actives[0];
  let minDist = elue.mesh.position.distanceTo(sommet);

  for (let b of actives) {
    const d = b.mesh.position.distanceTo(sommet);
    if (d < minDist) {
      minDist = d;
      elue = b;
    }
  }

  elue.active = false;
  scene.remove(elue.mesh);
  numerosTires.push(elue);

  const tray = document.getElementById('balls-tray');
  if (numerosTires.length === 1) tray.innerHTML = '';

  const ballDiv = document.createElement('div');
  ballDiv.className = 'drawn-ball';
  ballDiv.style.backgroundColor = elue.couleur;
  ballDiv.innerText = elue.numero;

  if (numerosTires.length === 7) {
    const tag = document.createElement('span');
    tag.className = 'bonus-tag';
    tag.innerText = 'Bonus';
    ballDiv.appendChild(tag);
  }
  tray.appendChild(ballDiv);
}

function reinitialiser() {
  creerBoules();
}

let isDragging = false;
let prevMouse = { x: 0, y: 0 };

renderer.domElement.addEventListener('pointerdown', (e) => {
  isDragging = true;
  prevMouse = { x: e.clientX, y: e.clientY };
});
window.addEventListener('pointerup', () => isDragging = false);
window.addEventListener('pointermove', (e) => {
  if (!isDragging) return;
  const dx = e.clientX - prevMouse.x;
  const dy = e.clientY - prevMouse.y;
  camTheta -= dx * 0.008;
  camPhi = Math.max(0.2, Math.min(Math.PI - 0.2, camPhi - dy * 0.008));
  updateCameraPosition();
  prevMouse = { x: e.clientX, y: e.clientY };
});

const clock = new THREE.Clock();
const degToRad = Math.PI / 180;

function limiterVecteur(v, maxVal) {
  const len = v.length();
  if (isNaN(len) || !isFinite(len)) return new THREE.Vector3(0, 0, 0);
  if (len > maxVal) v.normalize().multiplyScalar(maxVal);
  return v;
}

function animate() {
  requestAnimationFrame(animate);


