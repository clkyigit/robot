"""Pi 5 üstüne iki adet 25x25x7 fan (dip dibe) tutucu. Pi koordinatı: orijin kartın SD ucu + HDMI kenarı köşesi,
x kart boyunca (85), y GPIO'ya doğru (56), z kartın üst yüzünden yukarı.
Tutucu yalnız HDMI kenarındaki iki deliğe basar (GPIO kenarı jumper'lar için boş kalır).
Pi'yi alt plakaya bağlayan M2 vida tutucunun ayağından geçer (M2×12, baş ayak içine gömülür).
Fan: M2×12 + somun (alttaki altıgen yuvaya)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v4"))
from robot_v4 import box, cyl, U, D, Un, mesh, write_stl

DELIK = [(3.5, 3.5), (61.5, 3.5)]
FAN_C = (32.0, 26.0)        # ÖLÇ: iki fanın ortak merkezi (SoC civarı)
FANLAR = [(FAN_C[0] - 12.5, FAN_C[1]), (FAN_C[0] + 12.5, FAN_C[1])]   # dip dibe iki fan
FAN_DELIK_IC = 17.0         # ölçüldü: fan deliklerinin İÇ kenarları arası
FAN_DELIK_D = 2.5           # ÖLÇ: fan deliği çapı (25 mm fanlarda tipik)
FAN, FAN_DELIK = 25.0, (FAN_DELIK_IC + FAN_DELIK_D) / 2   # merkezden merkeze 19.5
Z0, T = 16.0, 3.0           # plaka alt yüzü (kart üstünden): kamera kablosu köprünün altından kıvrılır
Z1 = Z0 + T


def tutucu(x, y, z):
    fx, fy = FAN_C
    x0, x1 = fx - FAN - 1, fx + FAN + 1
    y0, y1 = fy - FAN / 2 - 1, fy + FAN / 2 + 1
    kopru = box(x, y, z, 0.5, 64.5, 0.5, 6.5, Z0, Z1)
    kasa = box(x, y, z, x0, x1, y0, y1, Z0, Z1)
    kol = Un(box(x, y, z, x0, x0 + 5, 3, fy, Z0, Z1), box(x, y, z, x1 - 5, x1, 3, fy, Z0, Z1),
             box(x, y, z, fx - 2.5, fx + 2.5, 3, fy, Z0, Z1))
    ayak = Un(*[cyl(x, y, z, "z", d, 3.0, 0, Z1) for d in DELIK])
    p = Un(kopru, kasa, kol, ayak)
    kes = []
    for d in DELIK:                                                                # M2 geçiş + gömme baş
        kes += [cyl(x, y, z, "z", d, 1.15, -1, Z1 + 1), cyl(x, y, z, "z", d, 2.2, 3.0, Z1 + 1)]
    for cxf, cyf in FANLAR:
        kes.append(cyl(x, y, z, "z", (cxf, cyf), 9.5, Z0 - 1, Z1 + 1))           # hava deliği
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = cxf + sx * FAN_DELIK, cyf + sy * FAN_DELIK
                kes.append(cyl(x, y, z, "z", (cx, cy), 1.3, Z0 - 1, Z1 + 1))    # M2 geçiş (Ø2.6, ±0.3 tolerans)
                ang = np.arctan2(y - cy, x - cx); rr = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
                hexd = rr * np.cos(((ang + np.pi / 6) % (np.pi / 3)) - np.pi / 6) - 2.1   # M2 somun yuvası
                kes.append(np.maximum(hexd, np.maximum((Z0 - 1) - z, z - (Z0 + 1.6))))
    return D(p, Un(*kes))

if __name__ == "__main__":
    v, f, _ = mesh(tutucu, ((-0.5, 66), (-0.5, 41), (-0.5, Z1 + 0.5)), 0.2)
    v = np.stack([v[:, 0], -v[:, 1], Z1 - v[:, 2]], 1)          # baş aşağı: plaka tablada
    os.makedirs("stl", exist_ok=True)
    write_stl("stl/fan_tutucu.stl", v.astype(np.float32), f)
    e = v.max(0) - v.min(0); print(f"fan_tutucu {len(f)} üçgen {e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm")
