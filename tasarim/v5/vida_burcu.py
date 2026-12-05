"""Geniş kalan M3 vida deliklerine baskı burç: delik Ø4'e büyütülür, burç (dış Ø4.1, boy 7) yapıştırılır,
M3 vida burcun içine diş açar. Üç iç çap: 2.0 / 2.1 / 2.2 — delik testinde hangisi tuttuysa onu tak."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v4"))
from robot_v4 import cyl, U, D, Un, mesh, write_stl
DIS, BOY, ADET = 4.1, 7.0, 10
for ic in (2.0, 2.1, 2.2):
    def parca(x, y, z, ic=ic):
        p = Un(*[D(cyl(x, y, z, "z", (7 * i, 0), DIS / 2, 0, BOY), cyl(x, y, z, "z", (7 * i, 0), ic / 2, -1, BOY + 1))
                 for i in range(ADET)])
        return p
    v, f, _ = mesh(parca, ((-3, 7 * ADET - 4), (-3, 3), (-0.5, BOY + 0.5)), 0.1)
    write_stl(f"stl/vida_burcu_ic{ic}.stl", v.astype(np.float32), f)
    print(ic, len(f))
