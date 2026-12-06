"""Vida uyum testi: elindeki vidalara göre delik çapını seçmek için tek parça.
Sıralar (plakanın sol kenarındaki çentik sayısı = sıra no), her sırada çap SOLDAN SAĞA büyür.
  Sıra 1 (1 çentik): M3 kılavuz (vida diş açıp tutmalı)  Ø1.6 1.7 1.8 1.9 2.0 2.1 2.2 2.3 2.4
  Sıra 2 (2 çentik): M3 geçiş (vida boşta, rahat geçmeli) Ø2.9 3.0 3.1 3.2 3.4 3.6
  Sıra 3 (3 çentik): Pi vidası kılavuz (Ø2.2–2.4 vida)   Ø1.5 1.6 1.7 1.8 1.9 2.0 2.1
Her sıranın en soldaki kulesinin yanında küçük bir nokta var."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v4"))
from robot_v4 import box, cyl, U, D, Un, mesh, write_stl
SIRALAR = [[1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4],
           [2.9, 3.0, 3.1, 3.2, 3.4, 3.6],
           [1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1]]
ARA, X0, H = 11.0, 10.0, 10.0
def parca(x, y, z):
    W = X0 + ARA * 9
    p = box(x, y, z, 0, W, 0, 12 * len(SIRALAR) + 2, 0, 2)
    kuleler, kes = [], []
    for r, caplar in enumerate(SIRALAR):
        cy = 7 + 12 * r
        for i, d in enumerate(caplar):
            cx = X0 + ARA * i
            kuleler.append(cyl(x, y, z, "z", (cx, cy), 4.5, 0, H))
            kes.append(cyl(x, y, z, "z", (cx, cy), d / 2, 1, H + 1))
        kes.append(cyl(x, y, z, "z", (X0 - 6.3, cy + 3.5), 0.8, 1.2, 3))          # sıra başı noktası
        for k in range(r + 1):                                                    # sol kenarda sıra çentikleri
            kes.append(box(x, y, z, -1, 1.6, cy - 4 + k * 2.2, cy - 3 + k * 2.2, -1, 3))
    return D(U(p, Un(*kuleler)), Un(*kes))
v, f, _ = mesh(parca, ((-0.5, X0 + ARA * 9 + 0.5), (-0.5, 12 * len(SIRALAR) + 2.5), (-0.5, H + 0.5)), 0.12)
write_stl("stl/vida_uyum_testi.stl", v.astype(np.float32), f)
e = v.max(0) - v.min(0); print(len(f), e.round())
