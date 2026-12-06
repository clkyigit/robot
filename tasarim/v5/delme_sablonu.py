"""Basılmış alt plakaya fan çerçevesi ayak deliklerini açmak için şablon.
Şablon Pi'nin 4 ayağına geçer (delikleri ayaklara oturur), iki küçük delik matkap kılavuzudur."""
import numpy as np
from robot_v5 import PI_DELIK, FAN_AYAK, box, cyl, D, Un, mesh, write_stl
T = 2.0
def sablon(x, y, z):
    p = box(x, y, z, -53, 29, -39, 29, 0, T)
    kes = [cyl(x, y, z, "z", d, 3.45, -1, T + 1) for d in PI_DELIK]          # Pi ayaklarına geçer (Ø6.9)
    kes += [cyl(x, y, z, "z", a, 1.75, -1, T + 1) for a in FAN_AYAK]          # Ø3.5 matkap kılavuzu
    kes.append(box(x, y, z, -28, 12, -14, 18, -1, T + 1))                     # malzeme tasarrufu
    for a in FAN_AYAK:                                                         # ok işareti
        kes.append(box(x, y, z, a[0] - 0.6, a[0] + 0.6, a[1] + 3, a[1] + 9, T - 0.6, T + 1))
    return D(p, Un(*kes))
v, f, _ = mesh(sablon, ((-54, 30), (-40, 30), (-0.5, T + 0.5)), 0.15)
write_stl("stl/delme_sablonu.stl", v.astype(np.float32), f)
print("ok", len(f))
