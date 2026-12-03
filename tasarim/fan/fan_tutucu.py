"""Pi 5 üstüne 25x25x7 fan tutucu. Pi koordinatı: orijin kartın SD ucu + HDMI kenarı köşesi,
x kart boyunca (85), y GPIO'ya doğru (56), z kartın üst yüzünden yukarı.
Tutucu yalnız HDMI kenarındaki iki deliğe basar (GPIO kenarı jumper'lar için boş kalır).
Pi'yi alt plakaya bağlayan M2 vida tutucunun ayağından geçer (M2×12, baş ayak içine gömülür).
Fan: M2×12 + somun, kızaklı delikler (fan SoC'nin üstüne ±5 mm kaydırılabilir)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v4"))
from robot_v4 import box, cyl, U, D, Un, mesh, write_stl

DELIK = [(3.5, 3.5), (61.5, 3.5)]
FAN_C = (32.0, 26.0)        # ÖLÇ: SoC merkezi (kızak ±5 mm)
FAN, FAN_DELIK = 25.0, 8.5   # fan kenarı, delik yarı aralığı (ölçüldü: 17 mm)
Z0, T = 10.0, 3.0           # plaka alt yüzü (kart üstünden), kalınlık
Z1 = Z0 + T


def tutucu(x, y, z):
    fx, fy = FAN_C
    kopru = box(x, y, z, 0.5, 64.5, 0.5, 6.5, Z0, Z1)
    kasa = box(x, y, z, fx - FAN / 2 - 1, fx + FAN / 2 + 1, fy - FAN / 2 - 1, fy + FAN / 2 + 1, Z0, Z1)
    kol = Un(box(x, y, z, fx - FAN / 2 - 1, fx - FAN / 2 + 4, 3, fy, Z0, Z1),
             box(x, y, z, fx + FAN / 2 - 4, fx + FAN / 2 + 1, 3, fy, Z0, Z1))
    ayak = Un(*[cyl(x, y, z, "z", d, 3.0, 0, Z1) for d in DELIK])
    p = Un(kopru, kasa, kol, ayak)
    kes = [cyl(x, y, z, "z", (fx, fy), 11.5, Z0 - 1, Z1 + 1)]                      # hava deliği
    for d in DELIK:                                                                # M2 geçiş + gömme baş
        kes += [cyl(x, y, z, "z", d, 1.15, -1, Z1 + 1), cyl(x, y, z, "z", d, 2.2, 3.0, Z1 + 1)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = fx + sx * FAN_DELIK, fy + sy * FAN_DELIK
            kes.append(Un(box(x, y, z, cx - 5, cx + 5, cy - 1.15, cy + 1.15, Z0 - 1, Z1 + 1),
                          cyl(x, y, z, "z", (cx - 5, cy), 1.15, Z0 - 1, Z1 + 1),
                          cyl(x, y, z, "z", (cx + 5, cy), 1.15, Z0 - 1, Z1 + 1)))
    return D(p, Un(*kes))


if __name__ == "__main__":
    v, f, _ = mesh(tutucu, ((-0.5, 66), (-0.5, 41), (-0.5, Z1 + 0.5)), 0.2)
    v = np.stack([v[:, 0], -v[:, 1], Z1 - v[:, 2]], 1)          # baş aşağı: plaka tablada
    os.makedirs("stl", exist_ok=True)
    write_stl("stl/fan_tutucu.stl", v.astype(np.float32), f)
    e = v.max(0) - v.min(0); print(f"fan_tutucu {len(f)} üçgen {e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm")
