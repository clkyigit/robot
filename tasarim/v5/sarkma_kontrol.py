"""Baskı yönünde sarkan (desteksiz basılamayacak) yüzeyleri bulur: aşağı bakan, 50°'den yatık, tablada olmayan yüzler."""
import sys
import numpy as np
import robot_v5 as R
from robot_v4 import mesh
for name in sys.argv[1:]:
    fn, b, tf = R.PARTS[name]
    v, f, _ = mesh(fn, b, 0.5)
    v = tf(v); v = v - np.array([0, 0, v[:, 2].min()])
    t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1) / 2
    nz = n[:, 2] / (np.linalg.norm(n, axis=1) + 1e-9); zc = t[:, :, 2].mean(1)
    bad = (nz < -np.cos(np.radians(40))) & (zc > 0.6)
    print(f"{name}: sarkan alan {a[bad].sum():.0f} mm²")
    if bad.any():
        c = t[bad].mean(1); h, e = np.histogram(c[:, 2], bins=8, weights=a[bad])
        for i in np.argsort(h)[::-1][:3]:
            if h[i] > 5: print(f"   z {e[i]:.0f}-{e[i+1]:.0f} mm: {h[i]:.0f} mm²")
