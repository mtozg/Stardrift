#!/usr/bin/env python3
"""NPC grup paleti: mevcut NPC GLB'lerinin base/emissive dokusunu dost / ticaret / dusman paletine boyar.
Blender gerekmez: yalniz doku degisir, geometri, UV, ORM, normal, adlandirma ve baglanti noktalari ayni kalir.

Kullanim:  python npc_palette.py <girdi_klasoru> <cikti_klasoru> [--tur cargo,raider,...]
Girdi dosyalari:  sd_npc_<tur>.glb  (tur: raider brute reaver corvette courier cargo tanker mining)

Yontem (aydinlatma korunur): doku pikselleri uc sinifa ayrilir
  - govde ailesi (dusuk doygunluk: gri plaka, koyu gri, kahve lastik/toz): parlaklik / govde_ref * grup govde rengi
  - vurgu (doygun turuncu yama): parlaklik / vurgu_ref * grup vurgu rengi (kenarda yumusak gecis)
  - arka plan (siyah): dokunulmaz
Emissive dokusu: parlaklik korunur, renk grup isik rengine cekilir (pencere ve nav ayri maske olmadigindan hepsi ayni tona gider).
Palet: docs/NPC_RENK_ONERISI.md (dal claude/npc-renk-onerisi).
"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image

PALET = {
    'dost':    {'govde': '#A9B7C4', 'vurgu': '#2F93D8', 'isik': '#7FD8FF'},
    'ticaret': {'govde': '#8E8672', 'vurgu': '#E2A53B', 'isik': '#FFC477'},
    'dusman':  {'govde': '#5A4E52', 'vurgu': '#C8323F', 'isik': '#FF6B8A'},
}
GRUP = {'corvette': 'dost', 'cargo': 'ticaret', 'tanker': 'ticaret', 'courier': 'ticaret', 'mining': 'ticaret',
        'raider': 'dusman', 'brute': 'dusman', 'reaver': 'dusman'}


def hex2rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64) / 255.0


def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def glb_oku(yol):
    d = open(yol, 'rb').read(); off = 12; js = None; bn = b''
    while off < len(d):
        cl, ct = struct.unpack('<II', d[off:off + 8]); c = d[off + 8:off + 8 + cl]; off += 8 + cl
        if ct == 0x4E4F534A: js = json.loads(c)
        elif ct == 0x004E4942: bn = c
    return js, bn


def glb_yaz(yol, js, bn):
    j = json.dumps(js, separators=(',', ':'), ensure_ascii=False).encode('utf-8'); j += b' ' * (-len(j) % 4)
    bn = bn + b'\0' * (-len(bn) % 4)
    js['buffers'][0]['byteLength'] = len(bn)
    j = json.dumps(js, separators=(',', ':'), ensure_ascii=False).encode('utf-8'); j += b' ' * (-len(j) % 4)
    open(yol, 'wb').write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(j) + 8 + len(bn)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(bn), b'BIN\0') + bn)


def goruntu_al(js, bn, idx):
    bv = js['bufferViews'][js['images'][idx]['bufferView']]; o = bv.get('byteOffset', 0)
    return Image.open(io.BytesIO(bn[o:o + bv['byteLength']]))


def boya_base(img, pal):
    a = np.asarray(img.convert('RGB'), dtype=np.float64) / 255.0
    mx = a.max(2); mn = a.min(2); sat = (mx - mn) / np.maximum(mx, 1e-4)
    parlak = mx  # gorunen parlaklik (HSV V); golge ve AO bununla tasinir
    govde_m = (sat < 0.08) & (mx > 0.2)
    ref_g = float(np.median(parlak[govde_m])) if govde_m.any() else 0.55
    w = smooth(0.24, 0.40, sat) * (mx > 0.08)          # vurgu agirligi
    vurgu_m = (sat > 0.45) & (mx > 0.3)
    ref_v = float(np.median(parlak[vurgu_m])) if vurgu_m.any() else 0.7
    fg = parlak / ref_g; fg = np.where(fg > 1, 1 + (fg - 1) * 0.6, fg)       # parlak uclar yumusak sikisir
    fv = parlak / ref_v; fv = np.where(fv > 1, 1 + (fv - 1) * 0.6, fv)
    cg = hex2rgb(pal['govde']); cv = hex2rgb(pal['vurgu'])
    gv = cg[None, None, :] * fg[..., None]; vv = cv[None, None, :] * fv[..., None]   # sRGB'de carpim: golge/AO/panel cizgisi aynen tasinir
    out = gv * (1 - w[..., None]) + vv * w[..., None]
    out = np.where((mx <= 0.02)[..., None], a, out)                            # siyah arka plan sabit
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)), {'govde_ref': round(ref_g, 3), 'vurgu_ref': round(ref_v, 3), 'govde_px': int(govde_m.sum()), 'vurgu_px': int(vurgu_m.sum())}


def boya_emit(img, pal):
    a = np.asarray(img.convert('RGB'), dtype=np.float64) / 255.0
    mx = a.max(2); ci = hex2rgb(pal['isik']); ci = ci / ci.max()
    out = mx[..., None] * ci[None, None, :]
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))


def webp_bayt(img, q): b = io.BytesIO(); img.save(b, 'WEBP', quality=q, method=6); return b.getvalue()


def yeniden_yaz(js, bn, degis):
    """degis: {resim_indeksi: yeni_bayt}. Resim bufferView'lari sona eklenir (eskiler bosta kalir degil: tum tampon yeniden dizilir)."""
    parcalar = []; yeni = [dict(v) for v in js['bufferViews']]
    kullanan = {im['bufferView']: i for i, im in enumerate(js['images']) if 'bufferView' in im}
    out = bytearray()
    for i, v in enumerate(js['bufferViews']):
        o = v.get('byteOffset', 0); veri = bn[o:o + v['byteLength']]
        if i in kullanan and kullanan[i] in degis: veri = degis[kullanan[i]]
        out += b'\0' * (-len(out) % 4)
        yeni[i]['byteOffset'] = len(out); yeni[i]['byteLength'] = len(veri); out += veri
    js['bufferViews'] = yeni
    return js, bytes(out)


def isle(girdi, cikti, tur):
    pal = PALET[GRUP[tur]]
    js, bn = glb_oku(girdi)
    m = js['materials'][0]
    bi = js['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['extensions']['EXT_texture_webp']['source']
    ei = js['textures'][m['emissiveTexture']['index']]['extensions']['EXT_texture_webp']['source']
    base, olc = boya_base(goruntu_al(js, bn, bi), pal)
    em = boya_emit(goruntu_al(js, bn, ei), pal)
    js, bn = yeniden_yaz(js, bn, {bi: webp_bayt(base, 88), ei: webp_bayt(em, 90)})
    for n in js['nodes']:
        if n['name'].startswith('SD_') and 'extras' in n: n['extras']['palet'] = {'grup': GRUP[tur], **pal}
    glb_yaz(cikti, js, bn)
    return {'tur': tur, 'grup': GRUP[tur], 'bayt': os.path.getsize(cikti), **olc}


if __name__ == '__main__':
    gir, cik = sys.argv[1], sys.argv[2]; os.makedirs(cik, exist_ok=True)
    turler = list(GRUP)
    if '--tur' in sys.argv: turler = sys.argv[sys.argv.index('--tur') + 1].split(',')
    rap = []
    for t in turler:
        r = isle(os.path.join(gir, 'sd_npc_%s.glb' % t), os.path.join(cik, 'sd_npc_%s.glb' % t), t); rap.append(r); print(json.dumps(r, ensure_ascii=False))
    json.dump(rap, open(os.path.join(cik, 'palet_rapor.json'), 'w'), ensure_ascii=False, indent=1)
