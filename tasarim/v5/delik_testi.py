"""M3 kılavuz deliği testi: 7 kule, Ø1.8–2.4. Vidanın en iyi tutunduğu deliği seç."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v4"))
from robot_v4 import box, cyl, U, D, Un, mesh, write_stl
CAPLAR = [1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4]
def parca(x, y, z):
    p = box(x, y, z, 0, 10 * len(CAPLAR), 0, 12, 0, 2)
    p = U(p, Un(*[cyl(x, y, z, "z", (5 + 10 * i, 6), 4.5, 0, 10) for i in range(len(CAPLAR))]))
    kes = [cyl(x, y, z, "z", (5 + 10 * i, 6), d / 2, 1, 11) for i, d in enumerate(CAPLAR)]
    # numara çentikleri: 1..7 çentik (1 = Ø1.8)
    for i in range(len(CAPLAR)):
        for k in range(i + 1):
            kes.append(box(x, y, z, 1 + 10 * i + k * 1.2, 1.6 + 10 * i + k * 1.2, 0, 1.5, 1.4, 3))
    return D(p, Un(*kes))
v, f, _ = mesh(parca, ((-0.5, 70.5), (-0.5, 12.5), (-0.5, 10.5)), 0.15)
os.makedirs("stl", exist_ok=True)
write_stl("stl/delik_testi.stl", v.astype(np.float32), f)
print("delik_testi", len(f))
