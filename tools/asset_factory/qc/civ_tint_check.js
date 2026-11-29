/* Ziyaretci tuccar uTint carpisma kaniti (js/ DEGISMEZ, yalniz okunur).
   Kullanim (repo kokunden): node tools/asset_factory/qc/civ_tint_check.js
   1) js/game.js'teki CIVS ve civTint AYNEN cikarilip calistirilir (kopya degil).
   2) Eski golge (ShaderMaterial, uTint var) ve GLB (MeshStandardMaterial) yolunda civTint etkisi olculur.
   3) Palet rengi * ziyaretci carpani ve notr taban * carpan sayisal karsilastirilir. */
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..', '..', '..');
const THREE = require(path.join(root, 'vendor/three.min.js'))   /* oyunun kendi three r128 dosyasi */;
const src = fs.readFileSync(path.join(root, 'js/game.js'), 'utf8');
const cut = (re, what) => { const m = src.match(re); if (!m) throw new Error(what + ' bulunamadi'); return m[0]; };
const civsSrc = cut(/const CIVS = \[[\s\S]*?\n\];/, 'CIVS');
const fnSrc = cut(/function civTint\(n\)\{[^\n]*\}/, 'civTint');
const lineNo = s => src.slice(0, src.indexOf(s)).split('\n').length;
const { CIVS, civTint } = new Function('THREE', civsSrc + '\n' + fnSrc + '\nreturn { CIVS, civTint };')(THREE);
console.log('game.js satir: CIVS =', lineNo('const CIVS = ['), ', civTint =', lineNo('function civTint(n)'), ', uTint uniform (buildShip3D) =', lineNo("uniform vec3 uTint;"));
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

// A) eski prosedurel yol: ShaderMaterial uTint
const shaderMat = new THREE.ShaderMaterial({ uniforms: { uTint: { value: new THREE.Color(1, 1, 1) } } });
const gA = new THREE.Group(); gA.add(new THREE.Mesh(new THREE.BufferGeometry(), shaderMat));
civTint({ civ: CIVS[2], g: gA });
const v = shaderMat.uniforms.uTint.value;
ok(Math.abs(v.r - 0.9) < 1e-6 && Math.abs(v.g - 0.78) < 1e-6 && Math.abs(v.b - 1.32) < 1e-6, 'A) eski golge yolu: uTint (1,1,1) -> SYX (0.9,0.78,1.32): ' + [v.r, v.g, v.b].join(','));

// B) GLB yolu: MeshStandardMaterial (uniforms.uTint yok); klonlar malzemeyi paylasir (js/glb.js inst(): root.clone(true))
const amber = new THREE.MeshStandardMaterial({ color: new THREE.Color('#E2A53B') });
const proto = new THREE.Group(); proto.add(new THREE.Mesh(new THREE.BufferGeometry(), amber));
const c1 = proto.clone(true), c2 = proto.clone(true);
const before = amber.color.getHexString();
civTint({ civ: CIVS[0], g: c1 });
ok(amber.color.getHexString() === before, 'B) GLB yolu: civTint kehribar malzemeye DOKUNMUYOR (renk ' + before + ' -> ' + amber.color.getHexString() + '): palet bozulmaz, ama ziyaretci rengi de GLB uzerinde YOK');
ok(c1.children[0].material === c2.children[0].material, 'B) GLB klonlari malzemeyi PAYLASIR: uTint benzeri carpan dogrudan material.color\'a yazilirsa TUM kargo/tanker boyanir (yontem yanlis olur)');

// C) sayisal: carpan palet uzerinde
const srgb = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };   /* r128: hex dogrudan saklanir (renk yonetimi yok) */
const toHex = a => '#' + a.map(x => Math.round(Math.min(1, x) * 255).toString(16).padStart(2, '0')).join('');
const pal = { 'ticaret govde #8E8672': '#8E8672', 'ticaret vurgu #E2A53B': '#E2A53B', 'notr taban #C9CBCD': '#C9CBCD' };
console.log('\nCarpanli renk (sRGB, carpan sonuca dogrudan uygulanir):');
for (const [name, h] of Object.entries(pal)) {
  const s = srgb(h);
  console.log(' ' + name.padEnd(24) + CIVS.map(c => c.ab + ' ' + toHex(s.map((x, i) => x * c.tint[i]))).join('   '));
}
console.log(' hedef ziyaretci rengi    ' + CIVS.map(c => c.ab + ' ' + c.col).join('   '));
console.log(fails ? '\nSONUC: ' + fails + ' BASARISIZ' : '\nSONUC: hepsi PASS');
process.exit(fails ? 1 : 0);
