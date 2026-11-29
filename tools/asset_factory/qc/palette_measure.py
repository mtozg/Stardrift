"""NPC palet olcumu: prepared base dokusundaki piksel kumeleri (k-means, sRGB) ve hedef palete mesafe.
Kullanim: python qc/palette_measure.py <base.png> <grup: dost|tic|dus|tint>"""
import sys, numpy as np
from PIL import Image
T = {'dost': ('A9B7C4', '2F93D8'), 'tic': ('8E8672', 'E2A53B'), 'dus': ('5A4E52', 'C8323F'), 'tint': ('C9CBCD', 'E6E7E8')}
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
im = Image.open(sys.argv[1]).convert('RGB')
a = np.asarray(im).reshape(-1, 3).astype(float)
a = a[a.sum(1) > 40]
rng = np.random.default_rng(1)
s = a[rng.choice(len(a), min(60000, len(a)), replace=False)]
k = 6
c = s[rng.choice(len(s), k, replace=False)]
for _ in range(25):
    d = ((s[:, None] - c[None]) ** 2).sum(2); l = d.argmin(1)
    c = np.array([s[l == i].mean(0) if (l == i).any() else c[i] for i in range(k)])
share = np.bincount(l, minlength=k) / len(s)
body, acc = hx(T[sys.argv[2]][0]), hx(T[sys.argv[2]][1])
print('hedef govde #%s  vurgu #%s' % T[sys.argv[2]])
for i in np.argsort(-share):
    col = c[i]; print('  kume %%%4.1f  #%02x%02x%02x   govdeye d=%5.1f  vurguya d=%5.1f' % (share[i] * 100, *col.astype(int), np.linalg.norm(col - body), np.linalg.norm(col - acc)))
L = lambda x: (0.2126 * x[0] + 0.7152 * x[1] + 0.0722 * x[2])
print('  piksel ort. #%02x%02x%02x parlaklik %.0f (hedef govde %.0f)' % (*a.mean(0).astype(int), L(a.mean(0)), L(body)))
