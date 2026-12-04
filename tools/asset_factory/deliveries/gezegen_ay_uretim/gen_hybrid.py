"""Hibrit hat: oyundaki ressam haritaları korunur (STD 1024x512), eksik katman eklenir: kabartma (normal) haritası. Lira (ay): tamamen yeni prosedürel albedo+normal (gen_planets.py lira).
Kullanım: python gen_hybrid.py <çıktı> """
import sys, os, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_planets as G
A = '/tmp/gezuret/assets/img/'; o = sys.argv[1]
def load(f, size=(1024, 512)): return Image.open(A + f).convert('RGB').resize(size, Image.LANCZOS)
def height_from(im, blur, land=None):
    a = np.array(im).astype(np.float32) / 255.0; l = a @ np.array([0.30, 0.55, 0.15], np.float32)
    l = np.array(Image.fromarray((l * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255.0
    return l, a
def save_n(nrm, name, size):
    Image.fromarray((np.clip(nrm, 0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS).save(f'{o}/{name}_normal_std.webp', 'WEBP', quality=90)
LON, LAT, P = G.grid(1024, 512)
for name, f, ns, blur, mode in (('veyra', 'pmap_0.webp', (1024, 512), 1.2, 'land'), ('marzan', 'pmap_mars.webp', (512, 256), 2.0, 'rock'), ('buzay', 'pmap_buzay.webp', (512, 256), 1.6, 'ice'), ('orrin', 'env_giant.webp', None, 0, None)):
    im = load(f); im.save(f'{o}/{name}_albedo_std.webp', 'WEBP', quality=86)
    if ns is None: continue
    h, a = height_from(im, blur)
    if mode == 'land':      # okyanus düz, kara kabartmalı (mavi baskın = su)
        water = np.clip((a[..., 2] - a[..., 0] - 0.04) * 8, 0, 1); h = h * (1 - water) + 0.30 * water
        h = h * 1.0
    if mode == 'rock': 
        hm, br = G.craters(P, LAT, 10, 160, 77, 0.35); h = h + hm * 0.15
    if mode == 'ice':
        hm, br = G.craters(P, LAT, 6, 90, 78, 0.3); h = h * 0.6 + hm * 0.2
    save_n(G.normal_from_h(h.astype(np.float32), 0.1 if mode != 'land' else 0.14, LAT), name, ns)
print('OK')
