"""Masaüstü robot v5 — alçak, tıknaz (Stack-chan tarzı). STL üreteci.

Çalıştır:  python3 robot_v5.py   -> stl/*.stl      kontrol: python3 kontrol5.py
Elde olanlar: Pi 5 + M.2 HAT+ (SSD), Camera Module 3, 2 x GC9A01 1.28" yuvarlak ekran,
2 x ST3215 + Bus Servo Adapter (A), 2 x 608ZZ, M3 vidalar (insert YOK), Bambu A1 Combo.

Görünüm: yuvarlatılmış kutu gövde (124 x 108 x 82) + kısa çatal boyun + geniş yuvarlatılmış kutu kafa
(128 x 92 x 104). Kafada iki göz (iki ekran) ve aralarının altında kamera ("burun").
Tilt servo kafanın içinde; çatal kulakları kafanın altındaki yarıktan girer. Sol pivot: 2 x 608ZZ
çatalın göbeğinde, baskı burç kafanın sol duvarından geçer, içeride segmanla kilitlenir (vida yok).
Birim mm. +x sağ, -y ön, +z yukarı.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v4"))
from robot_v4 import (B, DUVAR, M3_PILOT, R608, SV_L, SV_W, SV_H, SV_MIL_UC, SV_CIKINTI,  # noqa: E402
                      KORNA_D, KORNA_T, KORNA_DELIK_C, KORNA_VIDA, BURC_D, KANAL_W,
                      EKRAN_PENCERE, EKRAN_KART, EKRAN_KALINLIK, EKRAN_VIDA, EKRAN_ON,
                      KAM_DELIK, KAM_LENS_KARE, box, cyl, U, D, I, Un, f32,
                      mesh, write_stl, rot_x, to_bed, korna)

RES = float(os.environ.get("RES", 0.35))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")


def rrect2(x, y, hx, hy, r):
    """Yuvarlatılmış dikdörtgen (2B) mesafe."""
    qx, qy = np.abs(x) - (hx - r), np.abs(y) - (hy - r)
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r


def rbox(x, y, z, hx, hy, hz, r):
    """Her kenarı r ile yuvarlatılmış kutu (merkez orijin)."""
    qx, qy, qz = np.abs(x) - (hx - r), np.abs(y) - (hy - r), np.abs(z) - (hz - r)
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return out + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - r


# ---------------- Gövde ----------------
GW, GD, RC = 124.0, 108.0, 22.0          # dış en, derinlik, köşe yarıçapı
G_IC = (GW / 2 - DUVAR, GD / 2 - DUVAR, RC - DUVAR)
PLAKA_T = 3.0
PI_X0, PI_X1, PI_Y, PI_Z = -58.0, 27.0, 28.0, 9.0       # Pi yatay; USB/Ethernet sol duvara dayanır
PI_DELIK = [(PI_X1 - 3.5, -24.5), (PI_X1 - 3.5, 24.5), (PI_X1 - 61.5, -24.5), (PI_X1 - 61.5, 24.5)]
PI_USBC_X = PI_X1 - 11.2
PI_YIGIN = 26.0                          # ÖLÇ: kart + soğutucu + GPIO jumper
GPIO_X = (PI_X1 - 58.5, PI_X1 - 6.5)
HAT_X, HAT_Z0, HAT_H, HAT_W, HAT_BILESEN = 34.0, 11.0, 65.0, 56.5, 5.0
BUS_Y = (46.5, 49.5)                     # servo kartı duvarı (arka)
BUS_KART = (-34.5, 30.5, 20.0, 77.5)     # ölçüldü: servo kartı 65 en x 57.5 boy x 17 kalınlık; USB-C fişinin üstünde
BUS_T = 17.0
DC_X, DC_Z = 34.0, 12.0                  # 12 V jak: arka yüz, sağ-alt (servo kartının altında)
G_UST = HAT_Z0 + HAT_H + 2.0             # 78
K_T = 4.0
K_UST = G_UST + K_T                      # 82
KORNA_UST = K_UST + 1.5
SV_PAN_UST = KORNA_UST - SV_CIKINTI      # pan servo üst yüzü
KEL_X = -11.6
KOSE = [(sx * 50.7, sy * 42.7) for sx in (1, -1) for sy in (1, -1)]   # köşe vida kuleleri

# ---------------- Boyun / kafa ----------------
KOL_IC, KOL_T, KOL_W = 24.0, 5.0, 24.0   # çatal kulakları (|x|)
GOBEK = (KOL_IC + 2 * R608[2] + 2.0)     # sol göbek dış yüzü |x| = 40
BOYUN_Z0 = KORNA_UST
BOYUN_T = 5.0
TABLA_R = 44.0
KABLO_R = 36.0                           # boyundaki kablo deliği / kapaktaki yay yarık
AX = 134.0                               # tilt ekseni yüksekliği
HW, HD = 64.0, 46.0                      # kafa yarı en / yarı derinlik
HZ0, HZ1 = -24.0, 80.0                   # kafa alt/üst (eksene göre)
HR = 22.0                                # kafa köşe yarıçapı
H_IC = (HW - DUVAR, HD - DUVAR)
SV_T_YUZ = KOL_IC - KORNA_T              # tilt servo üst yüzü (x) = 18.5
GOZ = [(-27.0, 40.0), (27.0, 40.0)]      # göz merkezleri (x, z eksene göre)
KAM_Z = 6.0                              # kamera lens merkezi (z); soket AŞAĞI
YUZ_Y = -HD                              # yüz düzlemi
KAM_KART_Y = YUZ_Y + 7.0
BOLME_Y = -18.0                          # ön/arka kabuk
KAFA_VIDA = [(-57.0, 64.0), (57.0, 64.0), (-57.0, -14.0), (57.0, -14.0)]   # yan duvara yapışık (havada kalmasın)
TILT = 30.0
# İkili fan çerçevesi: alt plakaya iki ayakla (alttan M3), Pi'nin üstünde, SoC civarı
FAN_Y = 2.0                              # fanların y merkezi
FAN_XS = (-17.5, 7.5)                    # iki fanın x merkezi (dip dibe, 25 mm)
FAN_Z0, FAN_T = PI_Z + 1.6 + 15.0, 4.0   # çerçeve alt yüzü, kalınlık
FAN_DELIK_YARI, FAN_PILOT = 10.0, 0.8    # fan delikleri 20 mm aralık, Ø1.6 kılavuz (vida uyum testi)
FAN_AYAK = [(-48.0, -34.0), (24.0, -34.0)]   # ayaklar ön tarafta (GPIO önünde değil, yanlarında)
M2_PILOT = 0.7                           # Pi vidası kılavuz Ø1.4 (testte Ø1.5'e M3 bile tuttu)
M3_PILOT = 0.8                           # M3 (Ø2.8) kılavuz Ø1.6 (vida uyum testi, 1. sıra 1. kule)
M3_GECIS = 1.3                           # M3 geçiş Ø2.6 (testte Ø2.9 bile geniş geldi)
PLAKA_GECIS, PLAKA_PI = 1.2, 0.6         # alt plaka: M3 geçiş Ø2.4, Pi kılavuz Ø1.2 (daha dar istendi)
import robot_v4 as _v4  # noqa: E402
_v4.M3_PILOT = M3_PILOT                  # v4'ten gelen korna da aynı kılavuzu kullansın
_v4.SPLINE_D = 5.4                       # korna mil yuvası: delikler geniş basıldığı için 5.7 → 5.4
GOZ_BAR = (25.0, 3.0, 8.0)               # göz tutucu: vida aralığı yarısı, kalınlık, en
def goz_vidalar(gx, gz):                 # tutucu çapraz durur (köşelere ve kameraya değmesin)
    d = GOZ_BAR[0] / math.sqrt(2) * (1 if gx > 0 else -1)
    return [(gx + d, gz + abs(d)), (gx - d, gz - abs(d))]                              # kafa eğim sınırı ± (kontrol)


def pan_servo_kutu():   # gövdesi -x yönüne uzanır (HAT'tan uzak)
    return (-(SV_L - SV_MIL_UC), SV_MIL_UC, -SV_W / 2, SV_W / 2, SV_PAN_UST - SV_H, SV_PAN_UST)


def tilt_servo_kutu():  # kafa koordinatı: mil +x, gövde yukarı
    return (SV_T_YUZ - SV_H, SV_T_YUZ, -SV_W / 2, SV_W / 2, -SV_MIL_UC, SV_L - SV_MIL_UC)


# ================= GÖVDE =================
def govde(x, y, z):
    d2o = rrect2(x, y, GW / 2, GD / 2, RC)
    d2i = rrect2(x, y, *G_IC)
    # alt kenarı 6 mm yuvarlatılmış dış kabuk
    rf = 6.0
    wx, wy = d2o + rf, rf - z
    alt = np.where(z < rf, np.sqrt(np.maximum(wx, 0) ** 2 + np.maximum(wy, 0) ** 2) + np.minimum(np.maximum(wx, wy), 0) - rf, d2o)
    dis = I(I(alt, -z), z - G_UST)
    sol = D(dis, I(I(d2i, -1 - z), z - G_UST - 1))
    for cx, cy in KOSE:     # alt (plaka) ve üst (kapak) vida kuleleri, köşede duvara kaynaşık
        kule = U(cyl(x, y, z, "z", (cx, cy), 5.5, PLAKA_T, PLAKA_T + 8),               # r5.5: köşe duvarına kaynaşır
                 cyl(x, y, z, "z", (cx, cy), 5.5, PLAKA_T + 8, PLAKA_T + 14, 0.5))
        kule = U(kule, U(cyl(x, y, z, "z", (cx, cy), 5.5, G_UST - 8, G_UST),
                         cyl(x, y, z, "z", (cx, cy), 0.5, G_UST - 14, G_UST - 8, 5.5)))
        kule = D(kule, cyl(x, y, z, "z", (cx, cy), M3_PILOT, PLAKA_T - 1, PLAKA_T + 7.5))
        kule = D(kule, cyl(x, y, z, "z", (cx, cy), M3_PILOT, G_UST - 7.5, G_UST + 1))
        sol = U(sol, I(kule, d2o + 0.5))
    kes = Un(
        box(x, y, z, -90, PI_X0 + 2, -PI_Y - 1.5, PI_Y + 1.5, PI_Z - 2, PI_Z + 1.6 + 15),        # USB+Ethernet (sol)
        box(x, y, z, PI_USBC_X - 7, PI_USBC_X + 7, PI_Y, 90, PI_Z - 1, PI_Z + 1.6 + 8.5),         # USB-C (arka)
        box(x, y, z, PI_X1 - 2, 90, -8, 8, PLAKA_T + 0.5, PI_Z + 0.5),                            # microSD (sağ)
        box(x, y, z, GPIO_X[0] - 3, GPIO_X[1] + 3, -90, -PI_Y - 10, PI_Z + 2, PI_Z + 1.6 + 26),  # GPIO (ön)
        cyl(x, y, z, "y", (DC_X, DC_Z), 5.5, 30, 90),                                             # 12 V jak
        *[box(x, y, z, 50, 90, -16, 16, zz - 1.3, zz + 1.3) for zz in range(28, 71, 6)],         # sağ havalandırma
    )
    return D(sol, kes)


def alt_plaka(x, y, z):
    ic = rrect2(x, y, G_IC[0] - B, G_IC[1] - B, G_IC[2] - B)
    p = I(ic, I(-z, z - PLAKA_T))
    ayak = Un(*[cyl(x, y, z, "z", (px, py), 3.25, PLAKA_T - 0.01, PI_Z) for px, py in PI_DELIK])
    hx0, hx1 = HAT_X - 0.3, HAT_X + 1.6 + 0.3
    ray = Un(box(x, y, z, hx0 - 3, hx1 + 3, HAT_W / 2 - 2.0, HAT_W / 2 + 3.2, PLAKA_T - 0.01, HAT_Z0 + HAT_H - 8),
             box(x, y, z, hx0 - 3, hx1 + 3, -(HAT_W / 2 + 3.2), -(HAT_W / 2 - 2.0), PLAKA_T - 0.01, HAT_Z0 + HAT_H - 8))
    ray = D(ray, box(x, y, z, hx0, hx1, -(HAT_W / 2 + 0.6), HAT_W / 2 + 0.6, HAT_Z0, 200))
    by0, by1 = BUS_Y
    bus = box(x, y, z, BUS_KART[0] - 4, DC_X - 7, by0, by1, PLAKA_T - 0.01, BUS_KART[3])   # sağda DC jaka yer
    bus = D(bus, box(x, y, z, PI_USBC_X - 8, PI_USBC_X + 8, by0 - 1, by1 + 1, PLAKA_T, BUS_KART[2] - 1))   # USB-C kablosu geçer
    for zz in (BUS_KART[2] + 8, (BUS_KART[2] + BUS_KART[3]) / 2, BUS_KART[3] - 8):
        for xx in (BUS_KART[0] + 4, DC_X - 11):
            bus = D(bus, box(x, y, z, xx - 2, xx + 2, by0 - 1, by1 + 1, zz - 1.5, zz + 1.5))    # cırt/zip yuvaları
    bus = U(bus, Un(*[box(x, y, z, xx - 1.5, xx + 1.5, by1 - 0.01, by1 + 2, PLAKA_T - 0.01, BUS_KART[3] - 6)
                      for xx in (BUS_KART[0] - 2, DC_X - 8.5)]))                                   # arka kaburgalar
    p = Un(p, ayak, ray, bus)
    p = I(p, ic)
    kes = [cyl(x, y, z, "z", (px, py), PLAKA_PI, PLAKA_T - 2, PI_Z + 1) for px, py in PI_DELIK]   # M2 üstten, ayağa diş açar
    for cx, cy in KOSE:
        kes += [cyl(x, y, z, "z", (cx, cy), PLAKA_GECIS, -1, PLAKA_T + 1), cyl(x, y, z, "z", (cx, cy), 3.3, -0.01, 1.6, PLAKA_GECIS)]
    for cx, cy in FAN_AYAK:     # fan çerçevesi ayakları: M3 alttan
        kes += [cyl(x, y, z, "z", (cx, cy), PLAKA_GECIS, -1, PLAKA_T + 1), cyl(x, y, z, "z", (cx, cy), 3.3, -0.01, 1.6, PLAKA_GECIS)]
    for i in range(6):
        kes.append(box(x, y, z, PI_X0 + 12, PI_X1 - 12, -20 + i * 7, -17 + i * 7, -1, PLAKA_T + 1))
    for fx, fy in ((-40, -32), (40, -32), (-40, 32), (40, 32)):
        kes.append(cyl(x, y, z, "z", (fx, fy), 5.25, -1, 1.0))
    return D(p, Un(*kes))


# ================= KAPAK =================
def yay_yarik(x, y, z):
    x0, x1, y0, y1, z0, z1 = pan_servo_kutu()
    halka = D(cyl(x, y, z, "z", (0, 0), KABLO_R + 5, G_UST - 1, K_UST + 1), cyl(x, y, z, "z", (0, 0), KABLO_R - 5, G_UST - 2, K_UST + 2))
    halka = I(halka, -y + 5)                                   # yalnız arka yarı: pan ±65°
    kafes = box(x, y, z, x0 - B - DUVAR - 1.5, x1 + B + DUVAR + 1.5, y0 - B - DUVAR - 1.5, y1 + B + DUVAR + 1.5, -100, 300)
    return D(halka, kafes)


def kapak(x, y, z):
    d2 = rrect2(x, y, GW / 2, GD / 2, RC)
    rf = 3.0
    wx, wy = d2 + rf, z - (K_UST - rf)
    ust = np.where(z > K_UST - rf, np.sqrt(np.maximum(wx, 0) ** 2 + np.maximum(wy, 0) ** 2) + np.minimum(np.maximum(wx, wy), 0) - rf, d2)
    k = I(ust, I(G_UST - z, z - K_UST))
    x0, x1, y0, y1, z0, z1 = pan_servo_kutu()
    kafes = D(box(x, y, z, x0 - B - DUVAR, x1 + B + DUVAR, y0 - B - DUVAR, y1 + B + DUVAR, z0 - 0.3, G_UST + 0.1),
              box(x, y, z, x0 - B, x1 + B, y0 - B, y1 + B, z0 - 5, G_UST - 0.01))
    for s in (-1, 1):
        kafes = U(kafes, D(cyl(x, y, z, "z", (KEL_X, s * 18.5), 3.8, z0 - 0.3, G_UST),
                           cyl(x, y, z, "z", (KEL_X, s * 18.5), M3_PILOT, z0 - 1, z0 + 8)))
    k = U(k, kafes)
    kes = [cyl(x, y, z, "z", (0, 0), 11.5, G_UST - 1, K_UST + 1), yay_yarik(x, y, z)]
    for cx, cy in KOSE:
        kes += [cyl(x, y, z, "z", (cx, cy), M3_GECIS, G_UST - 1, K_UST + 1), cyl(x, y, z, "z", (cx, cy), M3_GECIS, K_UST - 1.7, K_UST + 0.01, 3.4)]
    return D(k, Un(*kes))


def kelepce(x, y, z):
    p = box(x, y, z, -5, 5, -23, 23, 0, 3.5)
    for s in (-1, 1):
        p = D(p, cyl(x, y, z, "z", (0, s * 18.5), M3_GECIS, -1, 5))
    return p


# ================= BOYUN (çatal) =================
def damla_x(x, y, z, cy, cz, r, a0, a1):
    """x ekseni boyunca 'damla' delik: yuvarlak + üstte 45° çatı (desteksiz basılır)."""
    yy, zz = y - cy, z - cz
    cat = np.maximum(np.abs(yy) + (zz) - r * math.sqrt(2), -zz)       # 45° çatı üçgeni
    return np.maximum(np.minimum(np.sqrt(yy * yy + zz * zz) - r, cat), np.maximum(a0 - x, x - a1))


def boyun(x, y, z):
    z0, z1 = BOYUN_Z0, BOYUN_Z0 + BOYUN_T
    tabla = cyl(x, y, z, "z", (0, 0), TABLA_R, z0, z1)
    kol = Un(box(x, y, z, KOL_IC, KOL_IC + KOL_T, -KOL_W / 2, KOL_W / 2, z0, AX),
             cyl(x, y, z, "x", (0, AX), KOL_W / 2, KOL_IC, KOL_IC + KOL_T),
             box(x, y, z, -KOL_IC - KOL_T, -KOL_IC, -KOL_W / 2, KOL_W / 2, z0, AX))
    gobek = cyl(x, y, z, "x", (0, AX), 15.0, -GOBEK, -KOL_IC)
    # göbek ayağı: altta dar (±7), yukarıda 45° açılıp göbeğe tam oturur (sarkma yok, kafa eğilince çarpmaz)
    zb = AX - 15 - 8
    gobek_alt = np.maximum(box(x, y, z, -GOBEK, -KOL_IC, -15, 15, z0, AX), np.abs(y) - 7 - np.maximum(z - zb, 0))
    ax_ = np.abs(x)
    gus = I(I(box(ax_, y, z, KOL_IC - 10, KOL_IC + 0.01, -KOL_W / 2, KOL_W / 2, z1 - 0.01, z1 + 10),
              (z - z1) + (KOL_IC - ax_) - 10), -ax_)
    p = Un(tabla, kol, gobek, gobek_alt, gus)
    kes = [cyl(x, y, z, "z", (0, 0), 4.0, z0 - 1, z1 + 1),
           box(x, y, z, -9, 9, KABLO_R - 5, KABLO_R + 5, z0 - 1, z1 + 1)]               # kablo deliği (arka)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        cx, cy = KORNA_DELIK_C / 2 * math.cos(a), KORNA_DELIK_C / 2 * math.sin(a)
        kes += [cyl(x, y, z, "z", (cx, cy), M3_GECIS, z0 - 1, z1 + 1), cyl(x, y, z, "z", (cx, cy), 3.0, z1 - 2, z1 + 1)]
    # sağ kulak: tilt kornası (vidalar kulağın dış yüzünden)
    kes.append(damla_x(x, y, z, 0, AX, 4.0, KOL_IC - 1, KOL_IC + KOL_T + 1))
    for i in range(4):
        a = math.radians(45 + 90 * i)
        cy, cz = KORNA_DELIK_C / 2 * math.cos(a), AX + KORNA_DELIK_C / 2 * math.sin(a)
        kes += [cyl(x, y, z, "x", (cy, cz), M3_GECIS, KOL_IC - 1, KOL_IC + KOL_T + 1),
                cyl(x, y, z, "x", (cy, cz), 3.0, KOL_IC + KOL_T - 2, KOL_IC + KOL_T + 1)]
    # sol göbek: 2 x 608 İÇ taraftan bastırılır, dışta 2 mm omuz
    kes += [damla_x(x, y, z, 0, AX, R608[1] / 2 + 0.05, -GOBEK + 2, -KOL_IC + 1),
            damla_x(x, y, z, 0, AX, 8.0, -GOBEK - 1, -GOBEK + 2.1)]
    return D(p, Un(*kes))


# ================= KAFA =================
NOSE_X1 = -GOBEK + 2.0 - 0.2              # kafa burnunun iç ucu: omuz deliğinden geçip dış rulmanın iç bileziğine dayanır


def kafa(x, y, z):
    """Kafa koordinatı: orijin tilt ekseni."""
    zc, hz = (HZ0 + HZ1) / 2, (HZ1 - HZ0) / 2
    dis = rbox(x, y, z - zc, HW, HD, hz, HR)
    ic = rbox(x, y, z - zc, HW - DUVAR, HD - DUVAR, hz - DUVAR, HR - DUVAR)
    k = D(dis, ic)
    # tilt servo cebi (önden sürülür)
    x0, x1, y0, y1, z0, z1 = tilt_servo_kutu()
    cep = D(box(x, y, z, x0 - B - DUVAR, x1 + B + DUVAR, y0 - B - DUVAR, y1 + B + DUVAR, z0 - B - DUVAR, z1 + B + DUVAR),
            box(x, y, z, x0 - B, x1 + B, y0 - B, y1 + B, z0 - B, z1 + B))
    cep = D(cep, box(x, y, z, -100, 100, -100, y0 - B, -100, 100))
    cep = D(cep, box(x, y, z, x1 - 0.01, 100, -12, 12, -12, 12))          # mil + korna tarafı açık
    # servonun arkasından kafanın arka duvarına kadar dolu blok: cep havada kalmasın, baskıda tabladan yükselsin
    cep = U(cep, box(x, y, z, x0 - B - DUVAR, x1 + B + DUVAR, y1 + B - 0.01, HD, z0 - B - DUVAR, z1 + B + DUVAR))
    cep = D(cep, box(x, y, z, x0 + 4, x1 - 4, -8, 8, z1 - 1, z1 + B + DUVAR + 1))   # üst uçta kablo yarığı
    # sol burun: rulmanın iç bileziğine dayanır
    burun = U(cyl(x, y, z, "x", (0, 0), 5.5, -HW + 1, NOSE_X1), cyl(x, y, z, "x", (0, 0), 10.0, -HW + 1, -HW + DUVAR + 6))
    # göz yatakları + ekran vida ayakları
    goz = []
    for gx, gz in GOZ:
        r = D(cyl(x, y, z, "y", (gx, gz), EKRAN_KART / 2 + 2.4, YUZ_Y + DUVAR - 0.01, YUZ_Y + DUVAR + EKRAN_KALINLIK),
              cyl(x, y, z, "y", (gx, gz), EKRAN_KART / 2 + B, YUZ_Y, YUZ_Y + DUVAR + EKRAN_KALINLIK + 1))
        r = U(r, Un(*[cyl(x, y, z, "y", v, 4.0, YUZ_Y + 1, YUZ_Y + DUVAR + EKRAN_KALINLIK) for v in goz_vidalar(gx, gz)]))
        goz.append(r)
    kam = Un(*[cyl(x, y, z, "y", (dx, KAM_Z + dz), 2.4, YUZ_Y + 1, KAM_KART_Y) for dx, dz in KAM_DELIK])
    kule = Un(*[cyl(x, y, z, "y", (px, pz), 5.0, YUZ_Y + 1, HD - 1) for px, pz in KAFA_VIDA])   # ön duvardan arka duvara
    k = Un(k, I(cep, ic - 0.5), burun, I(Un(*goz), dis), kam, I(kule, dis))
    kes = []
    for gx, gz in GOZ:   # ekranın altındaki pinli dil + soket için 25 x 20 dikdörtgen boşluk (yüz duvarı kapalı kalır)
        kes.append(box(x, y, z, gx - 12.5, gx + 12.5, YUZ_Y + DUVAR, YUZ_Y + DUVAR + 25, gz - 34, gz - 14))
    for gx, gz in GOZ:
        kes.append(cyl(x, y, z, "y", (gx, gz), EKRAN_PENCERE / 2, YUZ_Y - 5, YUZ_Y + DUVAR + 0.01))
        kes += [cyl(x, y, z, "y", v, M3_PILOT, YUZ_Y + DUVAR - 0.5, YUZ_Y + DUVAR + EKRAN_KALINLIK + 0.1) for v in goz_vidalar(gx, gz)]
    kes.append(box(x, y, z, -KAM_LENS_KARE / 2, KAM_LENS_KARE / 2, YUZ_Y - 5, KAM_KART_Y, KAM_Z - KAM_LENS_KARE / 2, KAM_Z + KAM_LENS_KARE / 2))
    for dx, dz in KAM_DELIK:   # M2 vida yüzden, somun kartın arkasında (v4'te denendi)
        kes += [cyl(x, y, z, "y", (dx, KAM_Z + dz), 1.15, YUZ_Y - 1, KAM_KART_Y + 1),
                cyl(x, y, z, "y", (dx, KAM_Z + dz), 2.1, YUZ_Y - 1, YUZ_Y + 1.2)]
    kes.append(cyl(x, y, z, "x", (0, 0), 4.0, -HW - 2, NOSE_X1 + 1))                    # burç deliği Ø8.0 (delikler geniş basılıyor)
    kes.append(box(x, y, z, -GOBEK - 2.5, KOL_IC + KOL_T + 2.5, -27, 27, HZ0 - 5, HZ0 + DUVAR + 0.5))   # alt yarık
    for px, pz in KAFA_VIDA:
        kes += [cyl(x, y, z, "y", (px, pz), M3_PILOT, BOLME_Y - 7.5, BOLME_Y),
                cyl(x, y, z, "y", (px, pz), PLAKA_GECIS, BOLME_Y - 0.1, BOLME_Y + 10.1),
                cyl(x, y, z, "y", (px, pz), 3.3, BOLME_Y + 10, 80)]
    return D(k, Un(*kes))


DUDAK_H, DUDAK_T, DUDAK_B = 3.0, 1.6, 0.25


def dudak(x, y, z):
    zc, hz = (HZ0 + HZ1) / 2, (HZ1 - HZ0) / 2
    ic = rbox(x, y, z - zc, HW - DUVAR, HD - DUVAR, hz - DUVAR, HR - DUVAR)
    ring = D(ic + DUDAK_B, ic + DUDAK_B + DUDAK_T)
    ring = I(ring, box(x, y, z, -100, 100, BOLME_Y - 0.01, BOLME_Y + DUDAK_H, -100, 100))
    taban = I(D(ic - 0.6, ic + DUDAK_B + DUDAK_T), box(x, y, z, -100, 100, BOLME_Y - 3, BOLME_Y + 0.01, -100, 100))
    ring = U(ring, taban)                                       # dudağın kökü kabuk duvarına kaynaşır
    ring = D(ring, Un(*[cyl(x, y, z, "y", (px, pz), 5.8, -100, 100) for px, pz in KAFA_VIDA]))
    ring = D(ring, box(x, y, z, -GOBEK - 3, KOL_IC + KOL_T + 3, -100, 100, -100, HZ0 + 6))   # alt yarık
    return ring


def kafa_on(x, y, z):   return U(I(kafa(x, y, z), y - BOLME_Y), dudak(x, y, z))
def kafa_arka(x, y, z): return I(kafa(x, y, z), BOLME_Y - y)


# ================= MİL BURCU + SEGMAN =================
BURC_ICINDE = -KOL_IC + 0.2               # segman kanalının başı (iç rulmanın iç yüzü)


def mil_burcu(x, y, z):   # flanş tablada, +z = kafanın içine doğru. Flanş kafanın sol dış yüzünde.
    L = BURC_ICINDE - (-HW)               # flanş iç yüzünden kanala
    p = Un(cyl(x, y, z, "z", (0, 0), 7.0, 0, 2.0),
           cyl(x, y, z, "z", (0, 0), BURC_D / 2, 1.99, 2.0 + L + KANAL_W + 1.5))
    return D(p, D(cyl(x, y, z, "z", (0, 0), 5, 2.0 + L, 2.0 + L + KANAL_W), cyl(x, y, z, "z", (0, 0), 3.0, 0, 100)))


def segman(x, y, z):      # iç bileziğe basar: dış çap 11.5 (608 iç bilezik ~Ø12)
    p = cyl(x, y, z, "z", (0, 0), 5.75, 0, KANAL_W - 0.2)
    p = D(p, cyl(x, y, z, "z", (0, 0), 3.15, -1, 5))
    p = D(p, box(x, y, z, -2.8, 2.8, -10, 0, -1, 5))
    return U(p, box(x, y, z, -1.5, 1.5, 5, 10, 0, KANAL_W - 0.2))


def goz_tutucu(x, y, z):  # 2 adet: ekranın arkasına yatar, iki ucundan M3×8 ile vidalanır
    a, t, w = GOZ_BAR
    p = U(box(x, y, z, -a, a, -w / 2, w / 2, 0, t), Un(*[cyl(x, y, z, "z", (s_ * a, 0), 4.0, 0, t) for s_ in (-1, 1)]))
    return D(p, Un(*[U(cyl(x, y, z, "z", (s_ * a, 0), M3_GECIS, -1, t + 1), cyl(x, y, z, "z", (s_ * a, 0), 3.0, t - 1.6, t + 1))
                     for s_ in (-1, 1)]))


def fan_cerceve(x, y, z):
    z0, z1 = FAN_Z0, FAN_Z0 + FAN_T
    fx0, fx1 = FAN_XS[0] - 13.5, FAN_XS[1] + 13.5
    fy0, fy1 = FAN_Y - 13.5, FAN_Y + 13.5
    ax0, ax1 = FAN_AYAK[0][0], FAN_AYAK[1][0]
    ay = FAN_AYAK[0][1]
    p = Un(box(x, y, z, fx0, fx1, fy0, fy1, z0, z1),                                   # fan çerçevesi
           box(x, y, z, ax0 - 4, ax1 + 4, ay - 4, ay + 4, z0, z1),                      # ön çubuk
           box(x, y, z, GPIO_X[0] - 6.5, GPIO_X[0] - 1.5, ay, fy0 + 6, z0, z1),         # kollar: GPIO jumperlarının yanından
           box(x, y, z, GPIO_X[1] + 1.5, GPIO_X[1] + 6.5, ay, fy0 + 6, z0, z1),
           box(x, y, z, GPIO_X[0] - 6.5, fx0 + 0.01, fy0, fy0 + 6, z0, z1),            # kolları çerçeveye bağlar
           box(x, y, z, fx1 - 0.01, GPIO_X[1] + 6.5, fy0, fy0 + 6, z0, z1),
           *[cyl(x, y, z, "z", a, 4.0, PLAKA_T, z1) for a in FAN_AYAK])               # ayaklar
    kes = [cyl(x, y, z, "z", a, FAN_PILOT, PLAKA_T - 1, PLAKA_T + 10) for a in FAN_AYAK]   # ayaklar da Ø1.8
    for cx in FAN_XS:
        kes.append(cyl(x, y, z, "z", (cx, FAN_Y), 9.5, z0 - 1, z1 + 1))                # hava deliği
        for sx in (-1, 1):
            for sy in (-1, 1):
                kes.append(cyl(x, y, z, "z", (cx + sx * FAN_DELIK_YARI, FAN_Y + sy * FAN_DELIK_YARI), FAN_PILOT, z0 - 1, z1 + 1))
    return D(p, Un(*kes))


# ================= Üretim =================
def flip_z(v, top):
    return np.stack([v[:, 0], -v[:, 1], top - v[:, 2]], 1)


HEAD_B = ((-HW - 1, HW + 1), (-HD - 1, BOLME_Y + DUDAK_H + 0.5), (HZ0 - 1, HZ1 + 1))
PARTS = {
    "govde":     (govde, ((-GW / 2 - 1, GW / 2 + 1), (-GD / 2 - 1, GD / 2 + 1), (-0.5, G_UST + 0.5)), lambda v: flip_z(v, G_UST)),
    "alt_plaka": (alt_plaka, ((-GW / 2, GW / 2), (-GD / 2, GD / 2), (-0.5, BUS_KART[3] + 0.5)), lambda v: v),
    "kapak":     (kapak, ((-GW / 2 - 1, GW / 2 + 1), (-GD / 2 - 1, GD / 2 + 1), (G_UST - SV_H - 10, K_UST + 0.5)), lambda v: flip_z(v, K_UST)),
    "kelepce":   (kelepce, ((-6, 6), (-24, 24), (-0.5, 4)), lambda v: v),
    "boyun":     (boyun, ((-GOBEK - 1, KOL_IC + KOL_T + 1), (-TABLA_R - 1, TABLA_R + 1), (BOYUN_Z0 - 0.5, AX + 16)), lambda v: v - np.array([0, 0, BOYUN_Z0])),
    "korna":     (korna, ((-11, 11), (-11, 11), (-0.5, KORNA_T + 0.5)), lambda v: v),
    "mil_burcu": (mil_burcu, ((-8, 8), (-8, 8), (-0.5, 50)), lambda v: v),
    "segman":    (segman, ((-7, 7), (-11, 11), (-0.5, 2.5)), lambda v: v),
    "fan_cerceve": (fan_cerceve, ((-53, 29), (-39, 17), (PLAKA_T - 0.5, FAN_Z0 + FAN_T + 0.5)),
                    lambda v: np.stack([v[:, 0], -v[:, 1], (FAN_Z0 + FAN_T) - v[:, 2]], 1)),
    "goz_tutucu": (goz_tutucu, ((-30, 30), (-5, 5), (-0.5, GOZ_BAR[1] + 0.5)), lambda v: v),
    "kafa_on":   (kafa_on, HEAD_B, lambda v: to_bed(rot_x(v, 90))),
    "kafa_arka": (kafa_arka, ((-HW - 1, HW + 1), (BOLME_Y - 0.5, HD + 1), (HZ0 - 1, HZ1 + 1)), lambda v: to_bed(rot_x(v, -90))),
}


def assembly_transform(name, v):
    if name.startswith("kafa"):
        return v + np.array([0, 0, AX])
    if name == "kelepce":
        z0 = pan_servo_kutu()[4]
        return np.stack([v[:, 0] + KEL_X, v[:, 1], (z0 - 0.3) - v[:, 2]], 1)
    if name == "mil_burcu":
        return np.stack([-HW - 2 + v[:, 2], v[:, 1], v[:, 0] + AX], 1)
    if name == "korna":
        return np.stack([SV_T_YUZ + v[:, 2], v[:, 1], v[:, 0] + AX], 1)
    return v


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[1:] or list(PARTS):
        fn, bounds, tf = PARTS[name]
        v, f, _ = mesh(fn, bounds, RES)
        pv = tf(v)
        write_stl(os.path.join(OUT, f"{name}.stl"), pv.astype(np.float32), f)
        e = pv.max(0) - pv.min(0)
        print(f"{name:10s} {len(f):8d} üçgen  {e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm", flush=True)
