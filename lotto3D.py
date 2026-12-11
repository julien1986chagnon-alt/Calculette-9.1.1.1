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
  #top { position: absolute; top: 15px; left: 15px; right: 15px; display: flex; justify-content: space-between; pointer-events: none; }
  #res { background: rgba(15,20,30,0.85); border: 1px solid #38bdf8; border-radius: 10px; padding: 10px 15px; pointer-events: auto; }
  #tray { display: flex; gap: 8px; margin-top: 8px; min-height: 36px; align-items: center; }
  .ball { width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; color: #111; }
  #btns { display: flex; flex-direction: column; gap: 8px; pointer-events: auto; }
  button { padding: 10px 16px; font-weight: bold; border: none; border-radius: 8px; cursor: pointer; color: white; }
  #bot { position: absolute; bottom: 15px; left: 15px; background: rgba(15,20,30,0.85); border: 1px solid #38bdf8; border-radius: 10px; padding: 10px 15px; font-size: 13px; }
</style>

Julien Christian Robert Chagnon <julien1986chagnon@gmail.com>
14:05 (il y a 0 minute)
À moi
<script>
const s = document.createElement('script');
s.src = ['https:', '', 'cdnjs.cloudflare' + '.com', 'ajax', 'libs', 'three.js', 'r128', 'three.min.js'].join('/');
s.onload = () => { init(); anim(); };
document.head.appendChild(s);
</script>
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
<script>
const sAir=document.getElementById('air'), sRot=document.getElementById('rot'), sSpd=document.getElementById('spd');
sAir.oninput=()=>document.getElementById('vair').innerText=sAir.value;
sRot.oninput=()=>document.getElementById('vrot').innerText=sRot.value;
sSpd.oninput=()=>document.getElementById('vspd').innerText=sSpd.value;

const scene=new THREE.Scene(); scene.background=new THREE.Color(0x0f141e);
const cam=new THREE.PerspectiveCamera(45, window.innerWidth/window.innerHeight, 0.1, 100);
let th=0, ph=Math.PI/2, rad=17.5;
function uCam(){ cam.position.set(rad*Math.sin(ph)*Math.sin(th), rad*Math.cos(ph), rad*Math.sin(ph)*Math.cos(th)); cam.lookAt(0,0,0); }
uCam();
const ren=new THREE.WebGLRenderer({antialias:true}); ren.setSize(window.innerWidth, window.innerHeight); document.body.appendChild(ren.domElement);
scene.add(new THREE.AmbientLight(0xffffff, 0.7));
const dl=new THREE.DirectionalLight(0xffffff, 0.8); dl.position.set(5,10,7); scene.add(dl);
scene.add(new THREE.Mesh(new THREE.SphereGeometry(5,24,18), new THREE.MeshBasicMaterial({color:0x38bdf8, wireframe:true, transparent:true, opacity:0.25})));

function mkTex(n, c){
  const cv=document.createElement('canvas'); cv.width=128; cv.height=64; const x=cv.getContext('2d');
  x.fillStyle=c; x.fillRect(0,0,128,64);
  [32,96].forEach(p=>{ x.beginPath(); x.arc(p,32,18,0,7); x.fillStyle='#fff'; x.fill(); x.fillStyle='#000'; x.font='bold 18px Arial'; x.textAlign='center'; x.textBaseline='middle'; x.fillText(n,p,33); });
  return new THREE.CanvasTexture(cv);
}

let balls=[], drawn=[];
const geo=new THREE.SphereGeometry(0.38,16,12);
function init(){
  balls.forEach(b=>scene.remove(b.m)); balls=[]; drawn=[];
  document.getElementById('tray').innerHTML='En attente...';
  for(let i=1;i<=45;i++){
    const c=`hsl(${(i*8)%360},85%,55%)`;
    const m=new THREE.Mesh(geo, new THREE.MeshStandardMaterial({map:mkTex(i,c)}));
    m.position.set(Math.cos(i*0.5)*(i%5)*0.4, 2+i*0.05, Math.sin(i*0.5)*(i%5)*0.4);
    scene.add(m);
    balls.push({n:i, c:c, m:m, v:new THREE.Vector3((Math.random()-0.5)*4,0,(Math.random()-0.5)*4), r:new THREE.Vector3(500,500,500), act:true});
  }
}

function tirer(){
  const a=balls.filter(b=>b.act); if(!a.length) return;
  const top=new THREE.Vector3(0,5,0);
  let el=a.reduce((p,c)=>c.m.position.distanceTo(top)<p.m.position.distanceTo(top)?c:p);
  el.act=false; scene.remove(el.m); drawn.push(el);
  const tr=document.getElementById('tray'); if(drawn.length===1) tr.innerHTML='';
  tr.innerHTML+=`<div class="ball" style="background:${el.c}">${el.n}</div>`;
}

let dr=false, pr={x:0,y:0};
ren.domElement.onpointerdown=e=>{dr=true; pr={x:e.clientX,y:e.clientY};};
window.onpointerup=()=>dr=false;
window.onpointermove=e=>{ if(!dr)return; th-=(e.clientX-pr.x)*0.008; ph=Math.max(0.2,Math.min(2.9,ph-(e.clientY-pr.y)*0.008)); uCam(); pr={x:e.clientX,y:e.clientY}; };

const clk=new THREE.Clock();
function anim(){
  requestAnimationFrame(anim);
  const dt=Math.min(clk.getDelta(),0.03)*parseFloat(sSpd.value), fA=parseFloat(sAir.value), fR=parseFloat(sRot.value);
  for(let i=0;i<balls.length;i++){
    const b=balls[i]; if(!b.act) continue;
    b.v.y-=14*dt;
    if(Math.hypot(b.m.position.x,b.m.position.z)<2.4 && b.m.position.y<3.4){
      b.v.y+=fA*Math.max(0.25,(5-b.m.position.y)/10)*2*dt;
      if(b.m.position.y>1.2){ b.v.x+=(b.m.position.x*2+(Math.random()-0.5)*8)*dt; b.v.z+=(b.m.position.z*2+(Math.random()-0.5)*8)*dt; }
      b.r.x+=(Math.random()-0.5)*6*fR*dt; b.r.y+=(Math.random()-0.5)*6*fR*dt; b.r.z+=(Math.random()-0.5)*6*fR*dt;
    }
    b.v.multiplyScalar(0.992).clampLength(0,22); b.r.multiplyScalar(0.985).clampLength(0,3500);
    b.m.position.addScaledVector(b.v,dt);
    b.m.rotation.x+=b.r.x*0.0174*dt; b.m.rotation.y+=b.r.y*0.0174*dt; b.m.rotation.z+=b.r.z*0.0174*dt;
    if(b.m.position.length()>4.62){
      const n=b.m.position.clone().normalize(); b.m.position.copy(n).multiplyScalar(4.62);
      const vn=n.clone().multiplyScalar(b.v.dot(n)); b.v.sub(vn.multiplyScalar(2)).multiplyScalar(0.88);
    }
    for(let j=i+1;j<balls.length;j++){
      const o=balls[j]; if(!o.act) continue;
      const d=b.m.position.clone().sub(o.m.position), l=d.length();
      if(l>0.001 && l<0.76){
        const n=d.normalize(), ch=0.76-l; b.m.position.addScaledVector(n,ch*0.5); o.m.position.addScaledVector(n,-ch*0.5);
        const vr=b.v.clone().sub(o.v), imp=vr.dot(n);
        if(imp<0){ b.v.addScaledVector(n,-imp*0.92); o.v.addScaledVector(n,imp*0.92); }
      }
    }
  }
  ren.render(scene,cam);
}
</script>
</body>
</html>"""

components.html(html_code, height=650)

