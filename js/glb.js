/* Stardrift GLB yükleyici (prototip hazırlığı). VARSAYILAN KAPALI: yalnız adrese ?glb=1 eklenince (ya da localStorage sd_glb=1) index.html tarafından yüklenir; ?glb=0 kapatır.
   Kapalıyken bu dosya hiç indirilmez ve oyun bugünkü gibi çalışır. Model bulunamaz/yüklenemezse oyun mevcut kabuk modelle (çizimden üretilen 3B, sprite) devam eder.
   Sözleşme (docs/GLB_YUKLEYICI.md): burun +Z, yukarı +Y, uzunluk 1,0 birim; çapa düğümleri ANCH_ENG_*, ANCH_NAV_*, ANCH_MUZ_*; LOD0/LOD1 grupları;
   asteroit: AST_<tür>_<n> ve PICK_<tür>. Model listesi: models/glb/index.json (yoksa hiçbir şey denenmez). */
(function(){
  'use strict';
  var T = window.THREE; if (!T || window.__glb) return;
  var v = '?v=' + (window.SD_VERSION || '');
  var G = window.__glb = { index: {}, stats: { yuklenen: 0, basarisiz: 0, npc: 0, kayaOrnek: 0, kayaKumeleri: 0, lodDegisim: 0, istasyon: 0 }, kapali: false };
  var cache = {}, RETRY = 60000;

  // ---------- model listesi ----------
  G.ready = fetch('models/glb/index.json' + v).then(function(r){ return r.ok ? r.json() : {}; }).catch(function(){ return {}; }).then(function(j){ G.index = j || {}; G.indexOk = true; return G.index; });

  // ---------- yükleyici (tek örnek, gerekirse GLTFLoader betiği tembel yüklenir) ----------
  var loaderP = null;
  function loader(){
    return loaderP || (loaderP = new Promise(function(res, rej){
      var go = function(){ try { res(new T.GLTFLoader()); } catch (e) { rej(e); } };
      if (T.GLTFLoader) return go();
      var s = document.createElement('script'); s.src = 'vendor/GLTFLoader.js' + v; s.onload = go; s.onerror = function(){ loaderP = null; rej(new Error('GLTFLoader yüklenemedi')); }; document.head.appendChild(s);
    }));
  }
  function url(key){
    var m = G.index[key]; if (!m) return null;
    return ((m.urlM && matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 600) ? m.urlM : m.url) + v;
  }
  function byName(root, name){ var r = null; root.traverse(function(o){ if (!r && o.name === name) r = o; }); return r; }
  function prep(key, gltf){
    var root = gltf.scene; root.updateMatrixWorld(true);
    var anch = { eng: [], nav: [], muz: [] }, rm = [];
    root.traverse(function(o){
      if (/^ANCH_(ENG|NAV|MUZ)_/.test(o.name)){ var p = new T.Vector3(); o.getWorldPosition(p); anch[o.name.slice(5, 8).toLowerCase()].push(p); rm.push(o); }
    });
    rm.forEach(function(o){ if (o.parent) o.parent.remove(o); });
    var lod0 = byName(root, 'LOD0') || root, lod1 = byName(root, 'LOD1');
    var m = G.index[key] || {};
    return { key: key, root: root, lod0: lod0, lod1: lod1, anch: anch, rot: m.rot || null, s: m.s || 1, gltf: gltf };
  }
  /* karanlık görünüm düzeltmesi: GLB malzemelerine oyunun uzay yansıma haritası verilir (yalnız bu modeller; sahne ortamı değişmez). Dosyada kendi haritası varsa dokunulmaz. Metallik yalnız metalik doku yoksa düşürülür. */
  /* gemi/NPC malzeme ayrıntı geçişi: normal harita ×1,5 (panel derinliği), AO ×1,4, anizotropik filtre 8 (açılı bakışta doku netliği); önbellekteki malzemede bir kez */
  function detayMat(root){
    root.traverse(function(o){ if (!o.isMesh || !o.material) return; (Array.isArray(o.material) ? o.material : [o.material]).forEach(function(m){
      if (!m.isMeshStandardMaterial || m.userData.sdDetay) return; m.userData.sdDetay = 1;
      if (m.normalMap && m.normalScale) m.normalScale.multiplyScalar(1.5);
      if (m.aoMap) m.aoMapIntensity = 1.4;
      ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap'].forEach(function(k){ if (m[k]) m[k].anisotropy = 8; });
      m.needsUpdate = true; }); });
  }
  function envVer(root){
    var env = window.__spaceEnv && window.__spaceEnv(); if (!env) return;
    root.traverse(function(o){ if (!o.isMesh || !o.material) return; (Array.isArray(o.material) ? o.material : [o.material]).forEach(function(m){ if (m.isMeshStandardMaterial && !m.envMap){ m.envMap = env; m.envMapIntensity = 1.2; if (!m.metalnessMap) m.metalness = Math.min(m.metalness, 0.4); m.needsUpdate = true; } }); });   /* tam metal (1,0) + koyu uzay haritası = simsiyah: yansıma haritası + metalliği 0,4'e indirme (oyun içi 4 değişken denemesinde okunur biçim veren en sade ayar) */
  }
  /* kaya: metal değil (ORM haritasındaki metal kanalı yüzünden koyu/siyah çıkıyordu): metalik 0, mat; doku (renk) aynen kalır. 1.69.6: asıl siyahlık nedeni örnek renk özniteliğinin boş doğmasıydı (imFor); eski telafi (yansıma x3, düz parlak emisyon) kaldırıldı: yansıma 1,2 ve çok hafif emisyon, doku ayrıntısı görünür */
  function kayaMat(root, key){
    var kivilcim = key === 'ast_hurda';   /* 1.69.34 istisna (Mehmet onayı): hurdanın kıvılcım (emit) dokusu korunur, ışıma dosyadaki gibi kalır */
    root.traverse(function(o){ if (!o.isMesh || !o.material) return; (Array.isArray(o.material) ? o.material : [o.material]).forEach(function(m){ if (!m.isMeshStandardMaterial) return; m.metalness = 0.02; m.metalnessMap = null; m.roughness = 1; m.envMapIntensity = 1.2; if (kivilcim && m.emissiveMap){ m.needsUpdate = true; return; } m.emissiveMap = null; m.emissive.setHex(0x0d0f14); m.emissiveIntensity = 1; m.needsUpdate = true; }); });
  }
  G.loaded = function(key){ var c = cache[key]; return !!(c && c.done); };
  G.load = function(key){
    return G.ready.then(function(){
      if (!G.index[key]) return Promise.reject(new Error('model listede yok: ' + key));
      var c = cache[key];
      if (c){ if (c.p) return c.p; if (c.fail && performance.now() - c.fail < RETRY) return Promise.reject(c.err); }
      c = cache[key] = {};
      c.p = loader().then(function(L){ return new Promise(function(res, rej){ L.load(url(key), function(g){ try { var p = prep(key, g); envVer(p.root); if (/^(ship|npc)_/.test(key)) detayMat(p.root); if (/^ast_/.test(key)) kayaMat(p.root, key); G.stats.yuklenen++; c.done = true; res(p); } catch (e) { rej(e); } }, undefined, rej); }); })
        .catch(function(e){ G.stats.basarisiz++; c.p = null; c.fail = performance.now(); c.err = e; try { console.warn('[glb] ' + key + ': ' + ((e && e.message) || e)); } catch (x) {} throw e; });
      return c.p;
    });
  };
  function inst(p){ var r = p.root.clone(true); if (p.rot) r.rotation.set(p.rot[0] || 0, p.rot[1] || 0, p.rot[2] || 0); return r; }

  // ---------- NPC ----------
  var npcs = [];
  // game.js dressNpcs sonunda çağırır: GLB hazırsa kabuk modelin yerine geçer; yoksa hiçbir şey olmaz
  var NPC_AD = { brute: 'npc_kurt', reaver: 'npc_yagmaci', raider: 'npc_akbaba', corvette: 'npc_korvet', courier: 'npc_kurye', cargo: 'npc_kargo', tanker: 'npc_tanker', mining: 'npc_madenci' };   /* NPC modelleri Türkçe adla da bulunur (Asset Factory adı); 1.69.7 Kurt/Yağmacı, 1.69.12 diğer altı tür. Model yoksa eski görünüm */
  G.npc = function(n, def){
    var key = 'npc_' + n.type;
    G.ready.then(function(){ if (!G.index[key] && NPC_AD[n.type] && G.index[NPC_AD[n.type]]) key = NPC_AD[n.type]; if (!G.index[key]) return; return G.load(key); }).then(function(p){
      if (!p || !n.g.parent || n._glb) return;
      var L = def.L, r = inst(p), fb = [];
      r.scale.setScalar(L * p.s); n.g.children.forEach(function(c){ if (!c.isSprite && !c.userData.glb && c !== n.flameG) fb.push(c); });   /* motor alevi modelle birlikte görünür kalır */
      r.userData.glb = true; n.g.add(r);
      var a = p.anch.eng[0]; if (a && n.eng) n.eng.position.set(a.x * L, a.y * L, a.z * L);
      /* 1.69.17: NPC motor alevi modelin motor çapalarına (ANCH_ENG) kurulur; eski kabuğun alevi kabukla birlikte gizlendiği için 3B NPC'lerde iz yoktu */
      if (p.anch.eng.length && window.__npcGlbFlames) window.__npcGlbFlames(n, p.anch.eng.map(function(e){ return e.clone().multiplyScalar(L); }));
      a = p.anch.nav[0]; if (a && n.nav) n.nav.position.set(a.x * L, a.y * L, a.z * L);
      n._glb = { r: r, lod0: null, lod1: null, fb: fb, mode: -1, L: L, p: p };
      // klonda LOD gruplarını bul (ad ile)
      n._glb.lod0 = byName(r, 'LOD0') || r; n._glb.lod1 = byName(r, 'LOD1');
      npcs.push(n); G.stats.npc++; setMode(n, 0, true);
    }).catch(function(){});
  };
  function setMode(n, mode, force){
    var g = n._glb; if (!g || (g.mode === mode && !force)) return;
    g.mode = mode; G.stats.lodDegisim++;
    if (g.lod1 && g.lod1 !== g.lod0){ g.lod0.visible = mode === 0; g.lod1.visible = mode === 1; } else { g.lod0.visible = mode <= 1; }
    g.r.visible = mode <= 1;
    for (var i = 0; i < g.fb.length; i++) g.fb[i].visible = mode === 2;
  }

  // ---------- asteroit örnekleme ----------
  var rocks = [], ims = {}, ROCK_K = 1.35, CAP = 128, rockProto = {};
  function rockModel(type){
    if (rockProto[type] !== undefined) return rockProto[type];
    rockProto[type] = null;
    G.ready.then(function(){ var k = 'ast_' + type; if (!G.index[k]) return; return G.load(k); }).then(function(p){
      if (!p) return; var vars = [];
      p.root.traverse(function(o){ if (o.isMesh && new RegExp('^AST_' + type + '_\\d+(_LOD0)?$').test(o.name)) vars.push(o); });   /* 1.69.22: AF v2 adlandırması AST_<tür>_<n>_LOD0 da kabul (LOD1 şimdilik kullanılmaz) */
      if (!vars.length) return;
      var out = vars.map(function(o){ o.geometry.computeBoundingSphere(); var bs = o.geometry.boundingSphere; return { geo: o.geometry, mat: o.material, rad: Math.max(0.001, bs.radius), name: o.name }; });
      rockProto[type] = out;
    }).catch(function(){});
    return null;
  }
  // game.js rockMesh sprite'ı oluşturunca çağırır: sprite yedek olarak kalır, yakındayken gizlenir ve örnekli model çizilir
  G.rock = function(sp, type, r){ rocks.push({ o: sp, type: type, r: r, vi: Math.random() }); rockModel(type); };
  function imFor(type, vi, parent){
    var protos = rockProto[type]; if (!protos) return null; var i = Math.min(protos.length - 1, Math.floor(vi * protos.length)), id = type + '#' + i;
    var e = ims[id];
    if (!e){ var pr = protos[i]; var m = new T.InstancedMesh(pr.geo, pr.mat, CAP); m.frustumCulled = false; m.instanceColor = new T.InstancedBufferAttribute(new Float32Array(CAP * 3).fill(1), 3); m.count = 0;   /* 1.69.6: renk özniteliği count=0 iken setColorAt ile boş (0 uzunlukta) doğuyordu: kayalar siyah çarpılıyordu. Önce beyazla doldur */ m.name = 'AST_inst_' + id; parent.add(m); e = ims[id] = { m: m, rad: pr.rad, n: 0 }; G.stats.kayaKumeleri++; }
    return e;
  }

  // ---------- kırılan kaya parçaları: cevher alınan parça (PICK_<tür>) ve enkaz (prop_debris0..3) ----------
  // parent'a (sprite/mesh) çocuk olarak eklenir; parent'ın kendi görünümü GLB hazırsa gizlenir. size: dünya boyutu (parent ölçeğine göre göreli).
  var pickProto = {};
  function pickOf(type){
    return G.load('ast_' + type).then(function(p){
      if (pickProto[type]) return pickProto[type];
      var n = byName(p.root, 'PICK_' + type) || byName(p.root, 'ORE_' + type + '_1'); if (!n) return null;   /* 1.69.22: AF v2'de cevher parçası ORE_<tür>_1 */
      var c = n.clone(true); c.position.set(0, 0, 0); c.rotation.set(0, 0, 0); c.scale.set(1, 1, 1);
      /* 1.69.21-22: cevher parçası krom gibi parlıyordu (kaya malzemesindeki parlak pürüzlülük haritası + 1,2 uzay yansıması). Parçaya ayrı malzeme (büyük kaya değişmez): metalik 0, pürüzlülük 0,8 (harita yok), yansıma 0,3; renk 1,2 kat ve renk dokusu 0,35 kendi ışığıyla (kontrast ve ayırt edici renk); sis etkisi kapalı (uzakta küçük parça bulanıklaşmasın). */
      c.traverse(function(o){ if (!o.isMesh || !o.material) return; var m = o.material.clone(); m.metalness = 0; m.metalnessMap = null; m.roughness = 0.8; m.roughnessMap = null; m.envMapIntensity = 0.3; m.flatShading = false; m.fog = false; m.color.multiplyScalar(1.2); if (m.map){ m.emissiveMap = m.map; m.emissive.setRGB(1, 1, 1); m.emissiveIntensity = 0.35; } m.needsUpdate = true; o.material = m; });
      var bb = new T.Box3().setFromObject(c), sz = bb.getSize(new T.Vector3()), mx = Math.max(sz.x, sz.y, sz.z, 1e-4), ctr = bb.getCenter(new T.Vector3());
      var w = new T.Group(); c.position.sub(ctr); w.add(c); w.userData.unit = 1 / mx; return (pickProto[type] = w);
    });
  }
  function hideVis(o){ if (o.isSprite || o.isMesh){ if (!invis) invis = new T.MeshBasicMaterial({ visible: false }); if (o.isSprite) o.material.visible = false; else { o.userData.glbMat = o.material; o.material = invis; } } }
  G.pick = function(parent, type, size){
    if (G.kapali || !G.index['ast_' + type]) return;
    pickOf(type).then(function(w){ if (!w || !parent) return; var r = w.clone(true), ps = parent.scale, u = size * w.userData.unit; r.scale.set(u / ps.x, u / ps.y, u / ps.z); r.userData.glb = true;   // parent ölçeği iptal edilir: dünya boyutu = size
       r.traverse(function(o){ o.userData.shared = true; }); parent.add(r); hideVis(parent);
       parent.children.forEach(function(c){ if (c.isSprite && c !== r && c.material && !c.userData.glbDim){ c.userData.glbDim = 1; c.material.opacity = Math.min(c.material.opacity, 0.12); c.scale.multiplyScalar(0.7); } });   /* 1.69.22: cevher halesi 0,35'ten 0,12'ye (Mehmet: hale parçayı bulanıklaştırıyordu). 1.69.9: renk halesi model üstünde bulanıklık yapıyordu; model varken hale sönük ve küçük */
     }).catch(function(){});
  };
  var debrisN = ['debris0', 'debris1', 'debris2', 'debris3'];
  G.debris = function(parent, type, size){   // type: 'hurda' ise enkaz çeşitleri, değilse o cevherin PICK parçası
    if (G.kapali) return;
    if (type === 'hurda'){ var k = debrisN[(Math.random() * debrisN.length) | 0]; if (!G.index['prop_' + k]) return;
      G.load('prop_' + k).then(function(p){ if (!p || !parent) return; var r = inst(p), ps = parent.scale, u = size * p.s; r.scale.set(u / ps.x, u / ps.y, u / ps.z); r.userData.glb = true; r.traverse(function(o){ o.userData.shared = true; }); parent.add(r); hideVis(parent); }).catch(function(){}); }
    else G.pick(parent, type, size);
  };

  // ---------- küçük nesneler (prop): roket, kaçak yük, sonda, buz devi, monolit, ini, uydu, lav kayası, enkaz ----------
  // Sözleşme (AF): ölçek = EN BÜYÜK boyut 1,0; merkez orijin; yukarı +Y; uzun eksen +Z; çapa yok. Anahtar: prop_<ad> (sd_prop_<ad>.glb).
  // spec: { pos: Vector3 (yerel), rot: Euler, size: en büyük boyut (dünya birimi), hide: [Mesh] (kabuk parçaları, GLB hazırsa görünmez olur) }
  var invis = null;
  G.prop = function(key, parent, spec){
    var k = 'prop_' + key;
    G.ready.then(function(){ if (!G.index[k]) return; return G.load(k); }).then(function(p){
      if (!p || !parent || G.kapali) return;
      var r = inst(p); r.userData.glb = true; r.scale.setScalar(spec.size * p.s);
      if (spec.pos) r.position.copy(spec.pos); if (spec.rot) r.rotation.copy(spec.rot); if (spec.yaw) r.rotation.y += spec.yaw;
      var l1 = byName(r, 'LOD1'), l0 = byName(r, 'LOD0'); if (l1 && l0 && l1 !== l0) l1.visible = false;
      r.traverse(function(o){ o.userData.shared = true; });
      parent.add(r); G.stats.prop = (G.stats.prop || 0) + 1; (G.props || (G.props = [])).push({ key: key, obj: r });   // props: test için konum listesi
      (spec.hide || []).forEach(function(o){ if (!o) return; if (o.isMesh){ if (!invis) invis = new T.MeshBasicMaterial({ visible: false }); o.userData.glbMat = o.material; o.material = invis; } else o.visible = false; });
      if (spec.done) spec.done(r);
    }).catch(function(){});
  };

  // ---------- oyuncu gemisi (hangar, sinema, hiper atlama: mkShip grubu) ----------
  // game.js mkShip sonunda çağırır: GLB hazırsa kabuk gövdenin yerine geçer; yoksa hiçbir şey olmaz. Boyut: oyundaki gemi boyu (SPECS3D len; GLB L=1).
  G.ship = function(g, id, len){
    var key = 'ship_' + id;
    /* 1.69.6 (hangar "önce eski, sonra yeni" titremesi): model henüz inmediyse kabuk gövde ilk karede görünüyordu, sonra GLB gelince değişiyordu. Artık GLB'li bir gemide kabuk, model gelene (ya da yüklenemeyene / 6 sn dolana) kadar gizli kalır. Listede olmayan gemi (Kaşif) hiç gizlenmez. */
    var th0 = g.userData.thr, keep0 = new Set(), hid = [], done = false;
    if (th0){ th0.parts.forEach(function(q){ keep0.add(q.outer); keep0.add(q.inner); keep0.add(q.halo); keep0.add(q.hot); }); if (th0.pl) keep0.add(th0.pl); }
    function bekle(){ g.children.forEach(function(c){ if (!keep0.has(c) && c.visible){ c.visible = false; hid.push(c); } }); }
    function geriGoster(){ if (done) return; done = true; hid.forEach(function(c){ if (!g.userData.glb) c.visible = true; }); hid = []; }
    if (!G.kapali && (!G.indexOk || G.index[key])){ bekle(); setTimeout(geriGoster, G.loaded && G.loaded(key) ? 6000 : 1200); }   /* 1.69.8: model henüz inmemişse (yavaş bağlantı) gemi 6 sn görünmez kalıyordu; artık 1,2 sn sonra eski gövde görünür, model gelince değişir */
    G.ready.then(function(){ if (!G.index[key]){ geriGoster(); return; } return G.load(key); }).then(function(p){
      if (!p || g.userData.glb || g.userData.gone){ if (!p) geriGoster(); return; }
      done = true;
      var r = inst(p); r.scale.setScalar(len * p.s); r.userData.glb = true;
      r.rotation.y = window.__glbShipYaw !== undefined ? window.__glbShipYaw : Math.PI / 2;   /* 1.69.16: oyun gövdesinin burnu +X (sinema +X'te ilerler); AF modeli burun +Z → +90 derece. Eski π değeri gemiyi koridorda yan (yamuk) gösteriyordu */   // AF modeli burun +Z, oyun gövdesi tersi: 180 derece (1.70.0: Kaşif de aynı sözleşmede; eski 0 istisnası kaldırıldı)
      r.traverse(function(o){ o.userData.shared = true; });   // game.js hgFree önbellekteki geometri/malzemeyi atmasın
      var th = g.userData.thr, keep = new Set(); if (th){ th.parts.forEach(function(q){ keep.add(q.outer); keep.add(q.inner); keep.add(q.halo); keep.add(q.hot); }); if (th.pl) keep.add(th.pl); }
      var fb = []; g.children.forEach(function(c){ if (keep.has(c)) return; fb.push(c); c.visible = false; });
      g.add(r);
      // motor alevi: kabuk gövdenin nozul konumları yerine modelin ANCH_ENG çapaları (yön: modelde -Z = kuyruk)
      if (th && p.anch.eng.length){
        var Y = new T.Vector3(0, 1, 0), ang = r.rotation.y, d = new T.Vector3(0, 0, -1).applyAxisAngle(Y, ang), rot = Math.atan2(d.z, -d.x) + (window.__glbFlameFlip ? Math.PI : 0);   // alev yerel -X yönüne uzar (kabuk gövdede kuyruk -X)
        while (th.addPart && th.parts.length < p.anch.eng.length) th.addPart(th.parts[0].outer.position.clone(), th.parts[0].r);   // kabukta çapadan az meme varsa (Şahin: 1 meme, 2 çapa) eksik motorlara alev eklenir
        th.parts.forEach(function(q, i){
          var a = p.anch.eng[i], os = [q.outer, q.inner, q.halo, q.hot];
          os.forEach(function(o){ o.visible = !!a; }); if (!a) return;
          var v = a.clone().multiplyScalar(len * p.s).applyAxisAngle(Y, ang); q.r = Math.max(0.02, len * 0.045);
          q.outer.position.copy(v); q.inner.position.copy(v); q.halo.position.copy(v); q.hot.position.copy(v);
          q.outer.rotation.y = q.inner.rotation.y = rot;
        });
        if (th.pl && p.anch.eng[0]) th.pl.position.copy(p.anch.eng[0].clone().multiplyScalar(len * p.s).applyAxisAngle(Y, ang)).addScaledVector(d, len * 0.1);
      } g.userData.glb = { r: r, fb: fb, p: p, lod0: byName(r, 'LOD0') || r, lod1: byName(r, 'LOD1') };
      if (g.userData.glb.lod1 && g.userData.glb.lod1 !== g.userData.glb.lod0) g.userData.glb.lod1.visible = false;
      G.stats.gemi = (G.stats.gemi || 0) + 1;
    }).catch(function(){ geriGoster(); });
  };

  // ---------- hangar giriş koridoru ve kapı (stationAnim sineması) ----------
  // game.js sinema sahnesi kurulurken çağırır: GLB koridor (6 segment) ve kapı hazırsa kabuk parçaları (corr) gizlenir, yerlerine modeller konur.
  // Koridor modeli: boy +Z (0..XSEG), oyunda boy +X: 90 derece. Kapı: SD_hangar_kapi altında FRAME, DOOR_L, DOOR_R (kayma extras'ta; bu sürümde kapalı konumda sabit).
  /* hangar modelleri kenetlenme animasyonu başlamadan hazır olsun (animasyon ~4 sn; ilk yüklemede prosedürel kabuk görünüp sonra değişmesin) */
  G.ready.then(function(){ setTimeout(function(){ Object.keys(G.index || {}).forEach(function(k){ if (/^hangar_(koridor|kapi)_/.test(k)) G.load(k).catch(function(){}); }); }, 1200); });   /* 1.69.42: koridorlar önce (telefonda ilk kenetlenmede eski koridor görünmesin) */
  G.ready.then(function(){ setTimeout(function(){ Object.keys(G.index || {}).forEach(function(k){ if (/^(prop_rocket_guided|ship_)/.test(k)) G.load(k).catch(function(){});   /* 1.69.8: oyuncu gemileri de önyüklenir (Gemiler sekmesinde Şahin vb. beklemeden görünsün) */ }); }, 4000); });
  G.hangar = function(scene, key, corr, LEN, SEG){
    var kk = 'hangar_koridor_' + key, kd = 'hangar_kapi_' + key;
    G.ready.then(function(){ if (!G.index[kk]) return; return Promise.all([G.load(kk), G.index[kd] ? G.load(kd) : null]); }).then(function(a){
      if (!a || !a[0] || scene.userData.gone) return;
      var n = Math.max(1, Math.round(LEN / SEG)), root = new T.Group(); root.userData.glb = true;
      for (var i = 0; i < n; i++){ var c = inst(a[0]); c.rotation.y = Math.PI / 2; c.position.x = i * SEG; root.add(c); }
      if (a[1]){ var d = inst(a[1]); d.rotation.y = Math.PI / 2; d.position.x = LEN - 0.34; root.add(d); }
      root.traverse(function(o){ o.userData.shared = true; });   // sinema temizliği önbellek geometrisini atmasın
      root.traverse(function(o){ if (o.isMesh && o.material){ o.material.envMapIntensity = 0.25; o.material.needsUpdate = true; } }); scene.children.forEach(function(l){ if (l.isLight && !l.userData.hgDim){ l.userData.hgDim = 1; l.intensity *= 0.45; } });   /* GLB koridorda sahne ışığı prosedürel kabuğa göre ayarlıydı; fazla parlak/bakır görünüyordu */ scene.add(root); corr.forEach(function(o){ if (o) o.visible = false; });
      G.stats.hangar = (G.stats.hangar || 0) + 1;
    }).catch(function(){});
  };

  // ---------- istasyon ----------
  var stations = [];
  G.station = function(st, key, w, prev){
    G.ready.then(function(){ if (!G.index['st_' + key]) return; return G.load('st_' + key); }).then(function(p){
      if (!p || !st.group || st._glb) return;
      var r = inst(p); r.scale.setScalar(w * p.s); st.group.add(r);
      st._glb = { r: r, prev: prev, lod0: byName(r, 'LOD0') || r, lod1: byName(r, 'LOD1'), mode: -1 };
      stations.push(st); G.stats.istasyon++; setSt(st, 0, true);
    }).catch(function(){});
  };
  function setSt(st, mode, force){
    var g = st._glb; if (!g || (g.mode === mode && !force)) return; g.mode = mode; G.stats.lodDegisim++;
    if (g.lod1 && g.lod1 !== g.lod0){ g.lod0.visible = mode === 0; g.lod1.visible = mode === 1; } else g.lod0.visible = mode <= 1;
    g.r.visible = mode <= 1; if (g.prev) g.prev.visible = mode === 2;
  }

  // ---------- kare başına iş (game.js EXTRA'dan): LOD seçimi ve asteroit matrisleri ----------
  var acc = 0, tmpP = new T.Vector3(), tmpV = new T.Vector3(), tmpQ = new T.Quaternion(), tmpE = new T.Euler(), tmpM = new T.Matrix4(), tmpS = new T.Vector3(), tmpC = new T.Color();
  G.frame = function(dt, camera){
    if (G.kapali || !camera) return;
    var q = window.__qLevel, low = q === 0;   // "Performans" kalitesinde mesafeler kısalır
    var cp = camera.getWorldPosition(tmpP);   /* kamera oyuncu gemisinin çocuğu olabilir: dünya konumu */
    // NPC ve istasyon LOD'u: 0,1 sn'de bir
    acc += dt;
    if (acc > 0.1){
      acc = 0;
      for (var i = npcs.length - 1; i >= 0; i--){
        var n = npcs[i]; if (!n.g.parent){ npcs.splice(i, 1); continue; }
        var d = n.g.position.distanceTo(cp) / n._glb.L, m = n._glb.mode, k = low ? 0.5 : 1;
        var t0 = 12 * k * (m === 0 ? 1.1 : 0.9), t1 = 40 * k * (m === 2 ? 0.9 : 1.1);
        setMode(n, d < t0 ? 0 : (d < t1 ? 1 : 2));
      }
      for (var j = 0; j < stations.length; j++){
        var st = stations[j], dd = st.group.getWorldPosition(tmpV).distanceTo(cp), mm = st._glb.mode;
        setSt(st, dd < (mm === 0 ? 3300 : 3000) ? 0 : (dd < (mm === 2 ? 9000 : 10000) ? 1 : 2));
      }
    }
    // asteroit: her karede örnek matrisleri (230 kaya, ucuz)
    if (rocks.length || G.stats.kayaOrnek){   /* kayalar bitince örnek sayıları da sıfırlanır (hayalet örnek kalmasın) */
      var range = low ? 600 : 1200, key;
      for (key in ims){ ims[key].n = 0; }
      for (var r = rocks.length - 1; r >= 0; r--){
        var o = rocks[r].o;
        if (!o.parent){ rocks.splice(r, 1); continue; }
        if (!rockProto[rocks[r].type]){ o.visible = true; continue; }
        var dist = o.position.distanceTo(cp), e = dist < range ? imFor(rocks[r].type, rocks[r].vi, o.parent) : null;
        if (!e || e.n >= CAP){ o.visible = true; continue; }
        o.visible = false;
        tmpE.copy(o.rotation); tmpQ.setFromEuler(tmpE);
        var sc = rocks[r].r * ROCK_K / e.rad; tmpS.set(sc, sc, sc);
        tmpM.compose(o.position, tmpQ, tmpS); e.m.setMatrixAt(e.n, tmpM);
        if (o.material && o.material.color){ tmpC.copy(o.material.color); e.m.setColorAt(e.n, tmpC); }
        e.n++;
      }
      var tot = 0;
      for (key in ims){ var x = ims[key]; x.m.count = x.n; x.m.instanceMatrix.needsUpdate = true; if (x.m.instanceColor) x.m.instanceColor.needsUpdate = true; tot += x.n; }
      G.stats.kayaOrnek = tot;
    }
  };

  // test/tanı için kısa durum
  G.kayaMalzemeleri = function(){ return Object.keys(ims).map(function(k){ return ims[k].m.material; }); };   // yalnız test için
  G.durum = function(){
    var modes = [0, 0, 0]; npcs.forEach(function(n){ if (n._glb) modes[n._glb.mode] = (modes[n._glb.mode] || 0) + 1; });
    return { npcGlb: npcs.length, lod: modes, kayaOrnek: G.stats.kayaOrnek, kayaKumeleri: G.stats.kayaKumeleri, yuklenen: G.stats.yuklenen, basarisiz: G.stats.basarisiz, istasyon: stations.length, model: Object.keys(G.index) };
  };
})();
