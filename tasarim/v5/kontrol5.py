"""v5 çakışma kontrolü (mm³, ≈0 olmalı)."""
import math
import numpy as np
from robot_v5 import *

R = 0.5
def grid(x0, x1, y0, y1, z0, z1):
    return (np.arange(x0, x1, R, dtype=f32)[:, None, None], np.arange(y0, y1, R, dtype=f32)[None, :, None],
            np.arange(z0, z1, R, dtype=f32)[None, None, :])
def ov(a, b, g, s=0.2):
    x, y, z = g
    sh = np.broadcast_shapes(x.shape, y.shape, z.shape)
    return ((np.broadcast_to(a(x, y, z), sh) < 0) & (np.broadcast_to(b(x, y, z), sh) < -s)).sum() * R ** 3
def kafa_m(x, y, z, e=0.0):
    a = math.radians(-e); c, s_ = math.cos(a), math.sin(a); zz = z - AX
    return kafa(x, c * y - s_ * zz, s_ * y + c * zz)

x0, x1, y0, y1, z0, z1 = pan_servo_kutu()
tx0, tx1, ty0, ty1, tz0, tz1 = tilt_servo_kutu()
H = lambda f: (lambda x, y, z: f(x, y, z - AX))
dummies = {
    "Pi kartı": lambda x, y, z: D(box(x, y, z, PI_X0, PI_X1, -PI_Y, PI_Y, PI_Z, PI_Z + 1.6), Un(*[cyl(x, y, z, "z", d, 1.35, 0, 30) for d in PI_DELIK])),
    "Pi üst": lambda x, y, z: box(x, y, z, PI_X0 + 18, PI_X1 - 7, -PI_Y + 7, PI_Y - 7, PI_Z + 1.6, FAN_Z0 - 0.5),
    "GPIO jumper": lambda x, y, z: box(x, y, z, GPIO_X[0], GPIO_X[1], -PI_Y, -PI_Y + 6, PI_Z + 1.6, PI_Z + 1.6 + 24),
    "fanlar": lambda x, y, z: Un(*[box(x, y, z, cx - 12.5, cx + 12.5, FAN_Y - 12.5, FAN_Y + 12.5, FAN_Z0 + FAN_T, FAN_Z0 + FAN_T + 7) for cx in FAN_XS]),
    "USB/Eth": lambda x, y, z: box(x, y, z, PI_X0 - 2.5, PI_X0 + 20, -PI_Y + 1, PI_Y - 1, PI_Z + 1.6, PI_Z + 15),
    "USB-C fişi": lambda x, y, z: box(x, y, z, PI_USBC_X - 5.5, PI_USBC_X + 5.5, PI_Y - 1, PI_Y + 22, PI_Z + 1.6, PI_Z + 8),
    "HAT kartı": lambda x, y, z: box(x, y, z, HAT_X, HAT_X + 1.6, -HAT_W / 2, HAT_W / 2, HAT_Z0, HAT_Z0 + HAT_H),
    "HAT bileşen": lambda x, y, z: box(x, y, z, HAT_X - HAT_BILESEN, HAT_X, -HAT_W / 2 + 3, HAT_W / 2 - 3, HAT_Z0 + 1, HAT_Z0 + HAT_H - 1),
    "servo kartı": lambda x, y, z: box(x, y, z, BUS_KART[0], BUS_KART[1], BUS_Y[0] - BUS_T, BUS_Y[0], BUS_KART[2], BUS_KART[3]),
    "DC jak": lambda x, y, z: cyl(x, y, z, "y", (DC_X, DC_Z), 6, GD / 2 - DUVAR - 15, GD / 2 - DUVAR - 0.1),
    "pan servo": lambda x, y, z: box(x, y, z, x0, x1, y0, y1, z0, z1),
    "pan korna": lambda x, y, z: cyl(x, y, z, "z", (0, 0), KORNA_D / 2, z1, KORNA_UST),
    "tilt servo": H(lambda x, y, z: box(x, y, z, tx0, tx1, ty0, ty1, tz0, tz1)),
    "tilt korna": H(lambda x, y, z: cyl(x, y, z, "x", (0, 0), KORNA_D / 2, tx1, KOL_IC)),
    "2x608": H(lambda x, y, z: cyl(x, y, z, "x", (0, 0), R608[1] / 2, -GOBEK + 2, -KOL_IC)),
    "segman": H(lambda x, y, z: cyl(x, y, z, "x", (0, 0), 5.75, BURC_ICINDE, BURC_ICINDE + 2)),
    "göz kartları": H(lambda x, y, z: Un(*[cyl(x, y, z, "y", g, EKRAN_KART / 2, YUZ_Y + DUVAR, YUZ_Y + DUVAR + EKRAN_KALINLIK) for g in GOZ])),
    "göz soketleri": H(lambda x, y, z: Un(*[box(x, y, z, gx - 11, gx + 11, YUZ_Y + DUVAR + EKRAN_ON + 1.6, YUZ_Y + 26, gz - 34, gz - 16) for gx, gz in GOZ])),
    "kamera": H(lambda x, y, z: D(box(x, y, z, -12.5, 12.5, KAM_KART_Y, KAM_KART_Y + 1.2, KAM_Z - 12, KAM_Z + 12),
                                   Un(*[cyl(x, y, z, "y", (dx, KAM_Z + dz), 1.1, -100, 100) for dx, dz in KAM_DELIK]))),
    "kamera somunları": H(lambda x, y, z: Un(*[cyl(x, y, z, "y", (dx, KAM_Z + dz), 2.3, KAM_KART_Y + 1.2, KAM_KART_Y + 2.8) for dx, dz in KAM_DELIK])),
    "göz tutucular": H(lambda x, y, z: Un(*[cyl(x, y, z, "y", (a[0] + (b[0] - a[0]) * t / 10, a[1] + (b[1] - a[1]) * t / 10), 4.0,
                                               YUZ_Y + DUVAR + EKRAN_KALINLIK, YUZ_Y + DUVAR + EKRAN_KALINLIK + 3)
                                           for gx, gz in GOZ for a, b in [goz_vidalar(gx, gz)] for t in range(11)])),
    "kamera lensi": H(lambda x, y, z: box(x, y, z, -5.65, 5.65, YUZ_Y + 0.5, KAM_KART_Y, KAM_Z - 5.65, KAM_Z + 5.65)),
}
gb = grid(-63, 63, -55, 55, -1, K_UST + 2)
gk = grid(-66, 66, -48, 48, AX + HZ0 - 2, AX + HZ1 + 2)
alt = {"govde": govde, "alt_plaka": alt_plaka, "kapak": kapak, "boyun": boyun, "fan_cerceve": fan_cerceve}
print("Bileşen -> parça:")
bad = 0
for n, f in dummies.items():
    kafada = n.startswith(("tilt", "2x", "segman", "göz", "kamera"))
    parts = {"kafa": lambda x, y, z: kafa_m(x, y, z), "boyun": boyun} if kafada else alt
    for pn, pf in parts.items():
        v = ov(pf, f, gk if kafada else gb)
        if v > 0.5:
            bad += 1; print(f"  ! {n} ∩ {pn}: {v:.1f}")
print("  temiz" if not bad else f"  {bad} çakışma")
print("Parça-parça:")
g = grid(-63, 63, -55, 55, -1, AX + 20)
for a, b in (("govde", "alt_plaka"), ("govde", "kapak"), ("kapak", "boyun"), ("alt_plaka", "kapak"), ("fan_cerceve", "alt_plaka"), ("fan_cerceve", "govde"), ("fan_cerceve", "kapak")):
    print(f"  {a} ∩ {b}: {ov(alt[a], alt[b], g, 0):.1f}")
print("Kafa eğimi -> boyun / kapak:")
g = grid(-66, 66, -60, 60, G_UST - 2, AX + HZ1 + 2)
for e in (-TILT, -15, 0, 15, TILT):
    print(f"  {e:+3.0f}°: boyun {ov(lambda x, y, z: kafa_m(x, y, z, e), boyun, g, 0):.1f}  kapak {ov(lambda x, y, z: kafa_m(x, y, z, e), kapak, g, 0):.1f}")
gd = grid(-66, 66, BOLME_Y - 2, BOLME_Y + 5, AX + HZ0 - 2, AX + HZ1 + 2)
print(f"Dudak ∩ kafa_arka: {ov(H(kafa_arka), H(dudak), gd, 0):.1f}")
