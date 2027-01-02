#!/usr/bin/env python3
"""把 GLB 内嵌成单文件 HTML 3D 查看页(可旋转/缩放/视角切换/高亮)"""
import base64, os

BASE = os.path.dirname(os.path.abspath(__file__))
glb = open(os.path.join(BASE, "qinning_school.glb"), "rb").read()
b64 = base64.b64encode(glb).decode()

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>秦宁中学 3D 查看</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9db3c4;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
  #app{position:fixed;inset:0}
  canvas{display:block;touch-action:none}
  #title{position:fixed;top:12px;left:14px;color:#16324a;background:rgba(255,255,255,.82);
    padding:8px 14px;border-radius:12px;font-size:15px;font-weight:600;line-height:1.45;pointer-events:none}
  #title small{display:block;font-size:12px;font-weight:400;color:#4a6076}
  #bar{position:fixed;left:0;right:0;bottom:0;display:flex;gap:8px;justify-content:center;flex-wrap:wrap;
    padding:12px 10px calc(12px + env(safe-area-inset-bottom))}
  button{border:0;border-radius:999px;padding:10px 16px;font-size:14px;background:rgba(255,255,255,.9);
    color:#16324a;box-shadow:0 2px 8px rgba(0,0,0,.18);cursor:pointer}
  button.on{background:#c0392b;color:#fff}
  #hl.on{background:#e67e22}
  #loading{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;color:#16324a;font-size:16px}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}
</script>
</head>
<body>
<div id="app"></div>
<div id="loading">模型加载中…</div>
<div id="title">陕西师范大学吴忠市秦宁中学<small>单指拖动旋转 · 双指缩放 · 比例近似，非测绘</small></div>
<div id="bar">
  <button data-view="all" class="on">全景</button>
  <button data-view="top">俯视</button>
  <button data-view="west">西侧两楼</button>
  <button data-view="gate">校门主楼</button>
  <button data-view="clock">钟楼</button>
  <button id="hl">高亮新楼+连廊+铺地</button>
  <button id="night">夜景</button>
</div>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const B64 = "__GLB_B64__";
const bin = atob(B64);
const bytes = new Uint8Array(bin.length);
for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('app').appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9db3c4);
scene.fog = new THREE.Fog(0x9db3c4, 700, 1400);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.5, 3000);
camera.position.set(270, 230, 310);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0, -15);
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 20;
controls.maxDistance = 900;
controls.enableDamping = true;

const hemi = new THREE.HemisphereLight(0xdfeaf5, 0x6a7a5a, 1.15);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff2dd, 2.2);
sun.position.set(220, 320, 140);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -260; sun.shadow.camera.right = 260;
sun.shadow.camera.top = 260; sun.shadow.camera.bottom = -260;
sun.shadow.camera.far = 1000;
scene.add(sun);

const saved = [];
let model = null;
new GLTFLoader().parse(bytes.buffer, '', (gltf) => {
  model = gltf.scene;
  model.traverse((o) => {
    if (o.isMesh) {
      const isCloud = o.name.includes('云朵');
      o.castShadow = !isCloud;
      o.receiveShadow = !isCloud;
      if (o.material) {
        o.material = o.material.clone();
        saved.push([o, o.material.color ? o.material.color.getHex() : 0xffffff]);
      }
    }
  });
  scene.add(model);
  document.getElementById('loading').remove();
}, (err) => {
  document.getElementById('loading').textContent = '模型加载失败，请检查网络后刷新';
});

const views = {
  all:   [[270, 230, 310], [0, 0, -15]],
  top:   [[0, 460, 1], [0, 0, -20]],
  west:  [[-82, 95, 125], [-82, 6, -52]],
  gate:  [[0, 42, 195], [0, 14, -12]],
  clock: [[-118, 58, 128], [-48, 16, 10]]
};
let tween = null;
function goView(name) {
  const [p, t] = views[name];
  tween = {
    p0: camera.position.clone(), p1: new THREE.Vector3(...p),
    t0: controls.target.clone(), t1: new THREE.Vector3(...t),
    start: performance.now(), dur: 900
  };
  document.querySelectorAll('[data-view]').forEach(b =>
    b.classList.toggle('on', b.dataset.view === name));
}
document.querySelectorAll('[data-view]').forEach(b =>
  b.addEventListener('click', () => goView(b.dataset.view)));

let highlighted = false;
document.getElementById('hl').addEventListener('click', (e) => {
  highlighted = !highlighted;
  e.currentTarget.classList.toggle('on', highlighted);
  for (const [o, hex] of saved) {
    if (!o.material.color) continue;
    if (!highlighted) { o.material.color.setHex(hex); continue; }
    if (o.name.includes('新建教学楼')) o.material.color.setHex(0xe67e22);
    else if (o.name.includes('两楼连廊') || o.name.includes('两楼间铺地')) o.material.color.setHex(0x16a3a3);
  }
});


let night = false;
document.getElementById('night').addEventListener('click', (e) => {
  night = !night;
  e.currentTarget.classList.toggle('on', night);
  e.currentTarget.textContent = night ? '白天' : '夜景';
  const bg = night ? 0x0b1626 : 0x9db3c4;
  scene.background.setHex(bg);
  scene.fog.color.setHex(bg);
  document.body.style.background = night ? '#0b1626' : '#9db3c4';
  hemi.intensity = night ? 0.22 : 1.15;
  hemi.color.setHex(night ? 0x8fb4e0 : 0xdfeaf5);
  hemi.groundColor.setHex(night ? 0x1a2432 : 0x6a7a5a);
  sun.intensity = night ? 0.35 : 2.2;
  sun.color.setHex(night ? 0xbdd4ff : 0xfff2dd);
  if (model) model.traverse((o) => {
    if (o.name && o.name.includes('云朵')) { o.visible = !night; return; }
    if (!o.isMesh || !o.material || !o.material.emissive) return;
    const n = o.material.name || '';
    if (n.includes('窗户灯光')) o.material.emissiveIntensity = night ? 2.4 : 0.55;
    else if (n.includes('灯头')) o.material.emissiveIntensity = night ? 3.2 : 0.6;
  });
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

renderer.setAnimationLoop(() => {
  if (tween) {
    const k = Math.min(1, (performance.now() - tween.start) / tween.dur);
    const e = 1 - Math.pow(1 - k, 3);
    camera.position.lerpVectors(tween.p0, tween.p1, e);
    controls.target.lerpVectors(tween.t0, tween.t1, e);
    if (k >= 1) tween = null;
  }
  controls.update();
  renderer.render(scene, camera);
});
</script>
</body>
</html>
"""

out = os.path.join(BASE, "qinning-3d-viewer.html")
open(out, "w", encoding="utf-8").write(html.replace("__GLB_B64__", b64))
print("SAVED", out, os.path.getsize(out))
