"""Masaüstü robot v0.4 — küre kafa + silindir gövde (STL üreteci).

Çalıştır:  python3 robot_v4.py          -> stl/*.stl + onizleme.png + çakışma raporu
Gerekenler: numpy, scikit-image, matplotlib  (OpenSCAD gerekmez)

İçerik
  Kafa : Raspberry Pi Camera Module 3 + 1.28" yuvarlak GC9A01 ekran, tilt servo (ST3215) içinde
  Boyun: pan servo kornasına oturan çatal; bir kolda tilt kornası, diğerinde M3 mil
  Gövde: Pi 5 + M.2 HAT+ (tabanda yatay), Bus Servo Adapter (A) kapağa asılı,
         GPIO karşısında pencere, Pi USB-C ile besleme, 12 V DC jak (bus servo), SD yuvası

"ÖLÇ" yazan değerler üretici çizimi/tahmin: parça elindeyken kumpasla doğrula.
Birim mm. Koordinat: +x sağ, -y ön (yüz), +z yukarı. Gövde tabanı z=0.
"""
import math, os, struct, sys
import numpy as np

RES = float(os.environ.get("RES", 0.35))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
B = 0.3            # tolerans
DUVAR = 2.4

# ---------------- Ölçüler -------------------------------------------------
# ST3215 (üretici: 45.2 x 24.7 x 35). Mil, uzun kenarın bir ucundan 11 mm'de (ÖLÇ).
SV_L, SV_W, SV_H = 45.2, 24.7, 35.0
SV_MIL_UC = 11.0            # ÖLÇ: mil merkezi -> yakın uç
SV_CIKINTI = 6.0            # ÖLÇ: servo üst yüzü -> korna dış yüzü
KORNA_D = 20.0              # baskı korna çapı (kafadaki delik Ø23)
KORNA_T = 5.5               # baskı korna kalınlığı (servo yüzü +0.5 -> kol iç yüzü)
SPLINE_D, SPLINE_L = 5.7, 3.5   # ÖLÇ: 25T/Ø5.9 mile sıkı geçme (metal diş plastiğe yol açar)
KORNA_DELIK_C = 14.0        # ÖLÇ: korna vida çemberi
KORNA_VIDA = 3.4            # M3 geçiş (kornada M3 insert)

# Pi 5 YATAY, M.2 HAT+ yanında DİK (PCIe şerit kablosuyla). Üstten bakış:
#   USB/Ethernet ucu -x (sol duvar), SD/PCIe ucu +x (HAT burada dik durur),
#   GPIO kenarı -y (ön), HDMI/USB-C kenarı +y (arka).
PI_X0, PI_X1 = -51.0, 34.0          # kart x aralığı (85)
PI_Y = 28.0                         # kart y: ±28 (56)
PI_Z = 9.0                          # kartın alt yüzü (ayak 6)
PI_AYAK = PI_Z - 3.0
PI_DELIK = [(PI_X1 - 3.5, -24.5), (PI_X1 - 3.5, 24.5), (PI_X1 - 61.5, -24.5), (PI_X1 - 61.5, 24.5)]   # (x, y)
PI_USBC_X = PI_X1 - 11.2            # USB-C: arka kenar, SD ucundan 11.2
PI_YIGIN = 26.0                     # ÖLÇ: kart + soğutucu + GPIO jumper boyu (kart altından)
GPIO_X = (PI_X1 - 58.5, PI_X1 - 6.5)   # ÖLÇ: 40 pin başlığın x aralığı
# M.2 HAT+ dik: kart düzlemi yz, 65 yüksek x 56.5 geniş; SSD + PCIe soketi Pi'ye (-x) bakar
HAT_X = 41.0                        # HAT kartının Pi'ye bakan yüzü
HAT_Z0, HAT_H, HAT_W = 11.0, 65.0, 56.5
HAT_BILESEN = 5.0                   # ÖLÇ: SSD + soket yüksekliği (Pi tarafında)
PLAKA_T = 3.0
BUS_Y = (40.0, 43.0)                # servo kartı taşıyıcı duvarı (arka)
BUS_KART = (-30, 10, 8, 40)         # ÖLÇ: Bus Servo Adapter (A) x0, x1, z0, z1
DC_ACI, DC_Z = 60.0, 50.0           # 12 V jak: sağ-arka duvar
M3_PILOT = 1.4                      # M3 vida doğrudan plastiğe (Ø2.8 kılavuz), insert YOK

# Gövde
G_R = 59.0                          # Ø118: yatay Pi + dik HAT sığsın
G_IC = G_R - DUVAR
G_UST = HAT_Z0 + HAT_H + 2 + SV_H + 0.5   # tüp üst kenarı = kapak alt yüzü: pan servo HAT'ın üstünde
K_T = 4.0                           # kapak kalınlığı
K_UST = G_UST + K_T                 # 89.5
KORNA_UST = K_UST + 1.5             # pan kornasının üst yüzü
SV_PAN_UST = KORNA_UST - SV_CIKINTI # pan servo üst yüzü
PLAKA_KULE_ACI = [45, 135, 225, 315]
KAPAK_KULE_ACI = [90, 220, 330]
KULE_R = 52.0

# Boyun
BOYUN_T = 5.0
BOYUN_Z0 = KORNA_UST                # 91
KOL_IC = 39.5                       # kol iç yüzü (|x|)
KOL_T = 5.0
KOL_W = 24.0

# Kafa (orijin = tilt ekseni)
K_R = 53.0
K_IC = K_R - DUVAR
DUZ_X = 38.0                        # yan düzlükler
YUZ_Y = -38.0                       # yüz düzlüğü (Ø74)
BOLME_Y = -16.0                     # ön/arka kabuk ayrımı
EKSEN_Z = BOYUN_Z0 + BOYUN_T + K_R + 5.0      # 154
EKRAN_Z, EKRAN_PENCERE, EKRAN_KART, EKRAN_KALINLIK = -10.0, 33.0, 37.9, 4.0   # ölçüldü: kart Ø37.7-37.9
EKRAN_VIDA = [(-9.15, -22.5), (9.15, -22.5)]   # ölçüldü: 18.3 mm aralık, merkezden 22.5 mm aşağı (dil aşağı)
EKRAN_ON = 2.6                      # ÖLÇ: kartın önündeki cam+LCD kalınlığı (vida ayağı boyu)
KAM_Z = 23.0                        # lens merkezi
KAM_KART = (25.0, 24.0)             # en x boy
KAM_LENS_UST = 12.0                 # ölçüldü: lens kartın ortasında (soket kenarından 12 mm), soket AŞAĞIDA
KAM_DELIK = [(-10.5, 10.0), (10.5, 10.0), (-10.5, -2.5), (10.5, -2.5)]   # lense göre (x, z), soket aşağıda
KAM_KART_Y = -31.0                  # kartın ön yüzü
KAM_LENS_KARE = 12.4                # ölçüldü: lens bloğu 10.9 x 11.3 kare
# Tilt servo kafada: mil +x, korna dış yüzü x = KOL_IC, gövde yukarı uzanır
SV_T_YUZ = KOL_IC - SV_CIKINTI      # 33.5
KABLO_X = -25.0                     # kafadan inen kablo demeti (x)
KABLO_R = 24.0                      # boyun tablasındaki delik / kapaktaki yay yarığın yarıçapı
R608 = (8.0, 22.0, 7.0)             # 608ZZ: iç, dış, kalınlık
RUL_SAYI = 2
GOBEK_L = R608[2] * RUL_SAYI + 2.0   # sol kol göbeği: 2 rulman + 2 mm omuz
KAFA_VIDA = [(-28.0, 28.0), (-28.0, -28.0), (28.0, -28.0), (-14.0, 42.0)]  # (x, z); alt-orta ekran soketine boş

# ---------------- SDF temel parçalar ----------------------------------------
f32 = np.float32


def box(x, y, z, x0, x1, y0, y1, z0, z1):
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    hx, hy, hz = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2
    qx, qy, qz = np.abs(x - cx) - hx, np.abs(y - cy) - hy, np.abs(z - cz) - hz
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return out + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0)


def cyl(x, y, z, axis, c, r, a0, a1, r2=None):
    """Silindir/koni. axis 'x'|'y'|'z'; c = diğer iki eksendeki merkez; a0..a1 eksen aralığı."""
    if axis == "z":
        u, v, a = x - c[0], y - c[1], z
    elif axis == "y":
        u, v, a = x - c[0], z - c[1], y
    else:
        u, v, a = y - c[0], z - c[1], x
    rr = np.sqrt(u * u + v * v)
    if r2 is not None:
        t = np.clip((a - a0) / (a1 - a0), 0, 1)
        rad = r + (r2 - r) * t
    else:
        rad = r
    return np.maximum(rr - rad, np.maximum(a0 - a, a - a1))


def sphere(x, y, z, c, r):
    return np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r


U = np.minimum
def D(a, b): return np.maximum(a, -b)
I = np.maximum


def Un(*a):
    r = a[0]
    for b in a[1:]:
        r = np.minimum(r, b)
    return r


# ---------------- PARÇALAR (tasarım koordinatında) -------------------------
def govde(x, y, z):
    tup = D(cyl(x, y, z, "z", (0, 0), G_R, 0, G_UST), cyl(x, y, z, "z", (0, 0), G_IC, -1, G_UST + 1))
    sol = tup
    # alt plaka kuleleri (M3 heat-set insert, alttan vida) + üstte 45° destek konisi
    for a in PLAKA_KULE_ACI:
        cx, cy = KULE_R * math.cos(math.radians(a)), KULE_R * math.sin(math.radians(a))
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        k = cyl(x, y, z, "z", (cx, cy), 4.0, PLAKA_T, PLAKA_T + 7)
        # duvara bağlı 45° takoz (gövde baş aşağı basılınca desteksiz)
        along, lat = x * ca + y * sa, np.abs(x * sa - y * ca)
        web = I(I(cyl(x, y, z, "z", (0, 0), G_R - 1, PLAKA_T, 40), lat - 4), (KULE_R - 4) - along)
        web = I(web, (z - (PLAKA_T + 7)) - (along - (KULE_R - 4)))
        k = U(k, web)
        k = D(k, cyl(x, y, z, "z", (cx, cy), M3_PILOT, PLAKA_T - 1, PLAKA_T + 6.5))
        sol = U(sol, k)
    # kapak kuleleri (üstte, M3 insert yukarıdan) + altta 45° koni
    for a in KAPAK_KULE_ACI:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cx, cy = KULE_R * ca, KULE_R * sa
        k = U(cyl(x, y, z, "z", (cx, cy), 4.0, G_UST - 8, G_UST), cyl(x, y, z, "z", (cx, cy), 0.3, G_UST - 14, G_UST - 8, 4.0))
        web = I(cyl(x, y, z, "z", (0, 0), G_R - 1, G_UST - 8, G_UST), I(np.abs(x * sa - y * ca) - 3, -(x * ca + y * sa - KULE_R)))
        k = U(k, web)
        k = D(k, cyl(x, y, z, "z", (cx, cy), M3_PILOT, G_UST - 7.5, G_UST + 1))
        sol = U(sol, k)
    # DC jak: kavisli duvarda düz yatak (içte 3 mm panel)
    ca, sa = math.cos(math.radians(DC_ACI)), math.sin(math.radians(DC_ACI))
    rad = x * ca + y * sa
    def dc_cyl(r, a0, a1):   # radyal eksenli silindir
        lat = np.sqrt((x * sa - y * ca) ** 2 + (z - DC_Z) ** 2)
        return np.maximum(lat - r, np.maximum(a0 - rad, rad - a1))
    sol = U(sol, I(dc_cyl(9.0, G_IC - 4.5, 70), cyl(x, y, z, "z", (0, 0), G_R, 0, G_UST)))
    sol = D(sol, dc_cyl(9.5, G_IC - 1.5, 80))
    # --- açıklıklar ---
    kes = Un(
        # USB + Ethernet (sol, -x): kartın ucu duvara dayanır, portlar açıkta
        box(x, y, z, -75, PI_X0 + 1.5, -PI_Y - 1.5, PI_Y + 1.5, PI_Z - 2, PI_Z + 1.6 + 15),
        # USB-C güç (arka, +y): düz fiş arkadan çıkar
        box(x, y, z, PI_USBC_X - 7, PI_USBC_X + 7, PI_Y, 75, PI_Z - 1, PI_Z + 1.6 + 8.5),
        # microSD (sağ, +x): kartın altında, HAT'ın altından                 ÖLÇ
        box(x, y, z, PI_X1 - 2, 75, -8, 8, PLAKA_T + 0.5, PI_Z + 0.5),
        # GPIO penceresi (ön, -y): başlığın karşısı
        box(x, y, z, GPIO_X[0] - 2, GPIO_X[1] + 2, -75, -PI_Y - 10, PI_Z + 2, PI_Z + 1.6 + 26),
        # 12 V DC jak
        dc_cyl(5.5, 30, 80),
        # yan havalandırma (sağ, +x): HAT/SSD hizası
        *[I(box(x, y, z, 40, 75, -14, 14, zz - 1.3, zz + 1.3), x - 40) for zz in range(30, 71, 6)],
    )
    return D(sol, kes)


def alt_plaka(x, y, z):
    p = cyl(x, y, z, "z", (0, 0), G_IC - B, 0, PLAKA_T)
    # Pi ayakları (M2.5 alttan, üstte somun)
    ayak = Un(*[cyl(x, y, z, "z", (px, py), 3.25, PLAKA_T - 0.01, PI_Z) for px, py in PI_DELIK])
    # HAT kızakları: iki dik U-ray, HAT yukarıdan kayarak oturur (vida yok)
    hx0, hx1 = HAT_X - 0.3, HAT_X + 1.6 + 0.3
    ray = Un(*[box(x, y, z, hx0 - 3, hx1 + 3, s * (HAT_W / 2 - 2.0) if s > 0 else -(HAT_W / 2 + 3.2),
                   (HAT_W / 2 + 3.2) if s > 0 else -(HAT_W / 2 - 2.0), PLAKA_T - 0.01, HAT_Z0 + HAT_H - 8) for s in (1, -1)])
    ray = D(ray, box(x, y, z, hx0, hx1, -(HAT_W / 2 + 0.6), HAT_W / 2 + 0.6, HAT_Z0, 200))   # kızak oluğu
    ray = D(ray, box(x, y, z, hx0 - 10, hx1 + 10, -(HAT_W / 2 - 2.0) - 0.01, HAT_W / 2 - 2.0 + 0.01, -1, 200))
    ray = I(ray, cyl(x, y, z, "z", (0, 0), G_IC - B, -1, 200))
    # servo kartı taşıyıcısı (arka, dik), cırt/zip yuvaları
    by0, by1 = BUS_Y
    duvar_bus = box(x, y, z, BUS_KART[0] - 4, BUS_KART[1] + 4, by0, by1, PLAKA_T - 0.01, BUS_KART[3] + 4)
    for zz in (BUS_KART[2] + 6, BUS_KART[3] - 6):
        for xx in (BUS_KART[0] + 6, BUS_KART[1] - 6):
            duvar_bus = D(duvar_bus, box(x, y, z, xx - 2, xx + 2, by0 - 1, by1 + 1, zz - 1.5, zz + 1.5))
    duvar_bus = U(duvar_bus, Un(*[box(x, y, z, xx - 1.5, xx + 1.5, by1 - 0.01, by1 + 6, PLAKA_T - 0.01, BUS_KART[3] - 4)
                                  for xx in (BUS_KART[0] - 2, BUS_KART[1] + 2)]))
    duvar_bus = I(duvar_bus, cyl(x, y, z, "z", (0, 0), G_IC - B, -1, 200))
    p = Un(p, ayak, ray, duvar_bus)
    kes = []
    for px, py in PI_DELIK:   # M2.5 alttan, baş gömülü
        kes += [cyl(x, y, z, "z", (px, py), 1.45, -1, PI_Z + 1), cyl(x, y, z, "z", (px, py), 2.8, -1, 1.6)]
    for a in PLAKA_KULE_ACI:    # M3 havşa
        cx, cy = KULE_R * math.cos(math.radians(a)), KULE_R * math.sin(math.radians(a))
        kes += [cyl(x, y, z, "z", (cx, cy), 1.7, -1, PLAKA_T + 1), cyl(x, y, z, "z", (cx, cy), 3.3, -0.01, 1.6, 1.7)]
    for i in range(6):          # havalandırma: Pi altı
        kes.append(box(x, y, z, PI_X0 + 10, PI_X1 - 12, -20 + i * 7, -17 + i * 7, -1, PLAKA_T + 1))
    for a in (30, 150, 270):    # lastik ayak yuvaları (Ø10)
        kes.append(cyl(x, y, z, "z", (44 * math.cos(math.radians(a)), 44 * math.sin(math.radians(a))), 5.25, -1, 1.0))
    return D(p, Un(*kes))


def pan_servo_kutu():   # servo gövdesi (tasarım koordinatı)
    return (-SV_MIL_UC, SV_L - SV_MIL_UC, -SV_W / 2, SV_W / 2, SV_PAN_UST - SV_H, SV_PAN_UST)


KELEPCE_X = 11.6
def yay_yarik(x, y, z):
    """Boyundaki kablo deliği pan ile döner; kapakta onu izleyen yay yarık (servo kafesi ve kelepçe kuleleri hariç)."""
    x0, x1, y0, y1, z0, z1 = pan_servo_kutu()
    halka = D(cyl(x, y, z, "z", (0, 0), KABLO_R + 5, G_UST - 1, K_UST + 1), cyl(x, y, z, "z", (0, 0), KABLO_R - 5, G_UST - 2, K_UST + 2))
    kafes = box(x, y, z, x0 - B - DUVAR - 1.5, x1 + B + DUVAR + 1.5, y0 - B - DUVAR - 1.5, y1 + B + DUVAR + 1.5, -100, 300)
    kule = Un(*[cyl(x, y, z, "z", (KELEPCE_X, s * 18.5), 3.8 + 1.5, -100, 300) for s in (-1, 1)])
    return D(D(halka, kafes), kule)


def kapak(x, y, z):
    k = cyl(x, y, z, "z", (0, 0), G_R, G_UST, K_UST)
    x0, x1, y0, y1, z0, z1 = pan_servo_kutu()
    kafes = D(box(x, y, z, x0 - B - DUVAR, x1 + B + DUVAR, y0 - B - DUVAR, y1 + B + DUVAR, z0 - 0.3, G_UST + 0.1),
              box(x, y, z, x0 - B, x1 + B, y0 - B, y1 + B, z0 - 5, G_UST - 0.01))
    # kelepçe kuleleri (servo altındaki şerit, 2x M3 insert)
    for s in (-1, 1):
        kafes = U(kafes, D(cyl(x, y, z, "z", (KELEPCE_X, s * 18.5), 3.8, z0 - 0.3, G_UST),
                           cyl(x, y, z, "z", (KELEPCE_X, s * 18.5), M3_PILOT, z0 - 1, z0 + 7)))
    k = Un(k, kafes)
    kes = [cyl(x, y, z, "z", (0, 0), 11.5, G_UST - 1, K_UST + 1),                       # korna + mil
           yay_yarik(x, y, z)]                                                            # kablo yay yarığı (pan dönerken)
    for a in KAPAK_KULE_ACI:
        cx, cy = KULE_R * math.cos(math.radians(a)), KULE_R * math.sin(math.radians(a))
        kes += [cyl(x, y, z, "z", (cx, cy), 1.7, G_UST - 1, K_UST + 1), cyl(x, y, z, "z", (cx, cy), 1.7, K_UST - 1.7, K_UST + 0.01, 3.4)]
    return D(k, Un(*kes))


def kelepce(x, y, z):   # pan servoyu alttan tutan şerit (kendi koordinatı: tabla z=0)
    p = box(x, y, z, -5, 5, -23, 23, 0, 3.5)
    for s in (-1, 1):
        p = D(p, cyl(x, y, z, "z", (0, s * 18.5), 1.7, -1, 5))
    return p


def boyun(x, y, z):
    z0, z1 = BOYUN_Z0, BOYUN_Z0 + BOYUN_T
    tabla = U(cyl(x, y, z, "z", (0, 0), 32, z0, z1), box(x, y, z, -KOL_IC - KOL_T, KOL_IC + KOL_T, -KOL_W / 2, KOL_W / 2, z0, z1))
    kol = Un(*[U(box(x, y, z, a, a + KOL_T, -KOL_W / 2, KOL_W / 2, z0, EKSEN_Z),
                 cyl(x, y, z, "x", (0, EKSEN_Z), KOL_W / 2, a, a + KOL_T)) for a in (KOL_IC, -KOL_IC - KOL_T)])
    # iç köşe takviyesi (45°)
    ax = np.abs(x)
    gus = I(I(box(ax, y, z, KOL_IC - 10, KOL_IC + 0.01, -KOL_W / 2, KOL_W / 2, z1 - 0.01, z1 + 10)
              , (z - z1) + (KOL_IC - ax) - 10), -ax + 0)
    gobek = cyl(x, y, z, "x", (0, EKSEN_Z), 16.0, -KOL_IC - GOBEK_L, -KOL_IC)       # sol: 2 x 608 göbeği
    p = Un(tabla, kol, gus, gobek)
    kes = [cyl(x, y, z, "z", (0, 0), 4.0, z0 - 1, z1 + 1),                                # korna merkez vidası
           box(x, y, z, -KABLO_R - 5, -KABLO_R + 5, -9, 9, z0 - 1, z1 + 1)]                # kablo deliği
    for i in range(4):
        a = math.radians(45 + 90 * i)
        cx, cy = KORNA_DELIK_C / 2 * math.cos(a), KORNA_DELIK_C / 2 * math.sin(a)
        kes += [cyl(x, y, z, "z", (cx, cy), KORNA_VIDA / 2, z0 - 1, z1 + 1), cyl(x, y, z, "z", (cx, cy), 3.0, z1 - 2, z1 + 1)]
    # sağ kol: tilt kornası
    kes.append(cyl(x, y, z, "x", (0, EKSEN_Z), 4.0, KOL_IC - 1, KOL_IC + KOL_T + 1))
    for i in range(4):
        a = math.radians(45 + 90 * i)
        cy, cz = KORNA_DELIK_C / 2 * math.cos(a), EKSEN_Z + KORNA_DELIK_C / 2 * math.sin(a)
        kes += [cyl(x, y, z, "x", (cy, cz), KORNA_VIDA / 2, KOL_IC - 1, KOL_IC + KOL_T + 1),
                cyl(x, y, z, "x", (cy, cz), 3.0, KOL_IC + KOL_T - 2, KOL_IC + KOL_T + 1)]
    # sol kol: 2 x 608ZZ dışarıdan basılır, içte 2 mm omuz; baskı mil burcu + M3 vida mil olur
    kes += [cyl(x, y, z, "x", (0, EKSEN_Z), R608[1] / 2 + 0.05, -KOL_IC - GOBEK_L - 1, -KOL_IC - 2),
            cyl(x, y, z, "x", (0, EKSEN_Z), 8.0, -KOL_IC - 3, -KOL_IC + 1)]
    return D(p, Un(*kes))


def tilt_servo_kutu():  # kafa koordinatı (orijin eksen): mil +x, gövde yukarı uzanır
    return (SV_T_YUZ - SV_H, SV_T_YUZ, -SV_W / 2, SV_W / 2, -SV_MIL_UC, SV_L - SV_MIL_UC)


def kafa(x, y, z):
    """Tam kafa (kafa koordinatı)."""
    dis = I(I(sphere(x, y, z, (0, 0, 0), K_R), np.abs(x) - DUZ_X), YUZ_Y - y)
    ic = I(I(sphere(x, y, z, (0, 0, 0), K_IC), np.abs(x) - (DUZ_X - DUVAR)), (YUZ_Y + DUVAR) - y)
    k = D(dis, ic)
    ic_bolge = ic
    x0, x1, y0, y1, z0, z1 = tilt_servo_kutu()
    cep = D(box(x, y, z, x0 - B - DUVAR, DUZ_X - 0.5, y0 - B - DUVAR, y1 + B + DUVAR, z0 - B - DUVAR, z1 + B + DUVAR),
            box(x, y, z, x0 - B, x1 + B, y0 - B, y1 + B, z0 - B, z1 + B))
    cep = D(cep, box(x, y, z, -60, 60, -60, y0 - B, -60, 60))          # önden açık: servo önden girer
    cep = I(cep, sphere(x, y, z, (0, 0, 0), K_IC + 0.5))
    # sol mil yuvası (M3 insert) + dış pul
    # sol mil: iç bileziklere dayanan Ø11 burun; mil burcu + M3 vida dışarıdan buraya sıkılır
    mil = U(cyl(x, y, z, "x", (0, 0), 5.5, -KOL_IC + 0.3, -DUZ_X + 0.01),
            cyl(x, y, z, "x", (0, 0), 12.0, -DUZ_X + 0.5, -DUZ_X + DUVAR + 9))
    # ekran yatağı (ön duvarın arkası)
    ekran = D(cyl(x, y, z, "y", (0, EKRAN_Z), EKRAN_KART / 2 + 2.4, YUZ_Y + DUVAR - 0.01, YUZ_Y + DUVAR + EKRAN_KALINLIK),
              cyl(x, y, z, "y", (0, EKRAN_Z), EKRAN_KART / 2 + B, YUZ_Y, YUZ_Y + DUVAR + EKRAN_KALINLIK + 1))
    ekran = D(ekran, box(x, y, z, -13, 13, YUZ_Y, YUZ_Y + 20, EKRAN_Z - 32, EKRAN_Z - 14))   # kartın dili (pinler) aşağı
    ekran = U(ekran, Un(*[cyl(x, y, z, "y", (dx, EKRAN_Z + dz), 2.6, YUZ_Y + 1, YUZ_Y + DUVAR + EKRAN_ON) for dx, dz in EKRAN_VIDA]))
    ekran = I(ekran, ic_bolge + 0.01)
    # kamera ayakları (M2, kendinden kılavuzlu)
    kam = Un(*[cyl(x, y, z, "y", (dx, KAM_Z + dz), 2.4, YUZ_Y + 1, KAM_KART_Y) for dx, dz in KAM_DELIK])
    # birleştirme kuleleri (ayrım düzleminin iki yanında)
    kule = Un(*[cyl(x, y, z, "y", (px, pz), 4.0, BOLME_Y - 8, BOLME_Y + 10) for px, pz in KAFA_VIDA])
    k = Un(k, cep, mil, I(ekran, sphere(x, y, z, (0, 0, 0), K_R)), kam, kule)
    kes = [cyl(x, y, z, "y", (0, EKRAN_Z), EKRAN_PENCERE / 2, YUZ_Y - 5, YUZ_Y + DUVAR + 0.01),   # ekran penceresi
           box(x, y, z, -KAM_LENS_KARE / 2, KAM_LENS_KARE / 2, YUZ_Y - 5, KAM_KART_Y, KAM_Z - KAM_LENS_KARE / 2, KAM_Z + KAM_LENS_KARE / 2),  # kamera lens bloğu
           cyl(x, y, z, "x", (0, 0), 11.5, SV_T_YUZ - 0.5, DUZ_X + 1),                          # sağ: korna deliği
           cyl(x, y, z, "x", (0, 0), UC_R + 0.25, -KOL_IC - 3, -DUZ_X + DUVAR + 9.5)]             # sol: burç ucu geçer (vida yok)
    for dx, dz in EKRAN_VIDA:  # M2 kendinden kılavuzlu, arkadan (yüze çıkmaz)
        kes.append(cyl(x, y, z, "y", (dx, EKRAN_Z + dz), 0.9, YUZ_Y + 0.8, YUZ_Y + DUVAR + EKRAN_ON + 0.1))
    for dx, dz in KAM_DELIK:   # M2 vida yüzden, somun kartın arkasında
        kes += [cyl(x, y, z, "y", (dx, KAM_Z + dz), 1.15, YUZ_Y - 1, KAM_KART_Y + 1),
                cyl(x, y, z, "y", (dx, KAM_Z + dz), 2.1, YUZ_Y - 1, YUZ_Y + 1.2)]
    # kablo çıkışı: altta, sol milin hizasında -> dümdüz boyun tablasındaki deliğe (kamera FFC + ekran + servo)
    kes.append(box(x, y, z, KABLO_X - 5, KABLO_X + 5, -9, 9, -70, -36))
    # birleştirme vidaları: M3x16, arkadan; önde insert
    for px, pz in KAFA_VIDA:
        kes += [cyl(x, y, z, "y", (px, pz), M3_PILOT, BOLME_Y - 7.5, BOLME_Y),       # ön: M3 kılavuz
                cyl(x, y, z, "y", (px, pz), 1.7, BOLME_Y - 0.1, BOLME_Y + 10.1),  # arka: geçiş
                cyl(x, y, z, "y", (px, pz), 3.3, BOLME_Y + 10, 80)]               # vida başı kanalı
    # ekranın dilindeki kare soket (pin başlığı + dupont yuvaları) için arkada boşluk
    kes.append(box(x, y, z, -13, 13, YUZ_Y + DUVAR + EKRAN_ON + 1.0, -6, EKRAN_Z - 36, EKRAN_Z - 14))
    return D(k, Un(*kes))


BURC_L = GOBEK_L - 0.3                 # flanş iç yüzünden kafa burnuna (16.3)
BURC_D = 8.05                        # denendi: 608 içine tam oturuyor (7.85 ve 7.95 gevşekti)
UC_R = 3.0                           # burcun kafaya giren ucu (Ø6)
KAFA_DELIK_L = (-DUZ_X + DUVAR + 9) - (-KOL_IC + 0.3)   # kafa burnu + iç göbek boyu (12.6)
KANAL_W, KANAL_R = 2.0, 2.2          # uçtaki segman kanalı


def mil_burcu(x, y, z):   # kendi koordinatı: flanş tablada, mil +z. Vida YOK: ucu segmanla kafaya kilitlenir
    z_mil = 2.0 + BURC_L                     # rulman bölümünün sonu = kafa burnu yüzü
    z_kanal = z_mil + KAFA_DELIK_L + 0.2     # kafanın iç göbek yüzü (+0.2 boşluk)
    p = Un(cyl(x, y, z, "z", (0, 0), 6.0, 0, 2.0),
           cyl(x, y, z, "z", (0, 0), BURC_D / 2, 2.0 - 0.01, z_mil),
           cyl(x, y, z, "z", (0, 0), UC_R, z_mil - 0.01, z_kanal + KANAL_W + 1.5))
    return D(p, D(cyl(x, y, z, "z", (0, 0), 5, z_kanal, z_kanal + KANAL_W), cyl(x, y, z, "z", (0, 0), KANAL_R, 0, 100)))


def segman(x, y, z):      # E-klips: düz basılır, kafanın içinde kanala yandan itilir
    p = cyl(x, y, z, "z", (0, 0), 6.5, 0, KANAL_W - 0.2)
    p = D(p, cyl(x, y, z, "z", (0, 0), KANAL_R + 0.15, -1, 5))
    p = D(p, box(x, y, z, -2.0, 2.0, -10, 0, -1, 5))          # ağız: Ø4.4 kanala 4.0'lık ağızdan zorla geçer
    p = U(p, box(x, y, z, -1.5, 1.5, 6, 11, 0, KANAL_W - 0.2))  # tutma dili
    return p


def korna(x, y, z):   # 2 adet bas. Kendi koordinatı: servo tarafı z=0, dış yüz z=KORNA_T
    p = cyl(x, y, z, "z", (0, 0), KORNA_D / 2, 0, KORNA_T)
    kes = [cyl(x, y, z, "z", (0, 0), SPLINE_D / 2, -1, SPLINE_L),                 # 25T mil (sıkı geçme)
           cyl(x, y, z, "z", (0, 0), 1.7, -1, KORNA_T + 1),                       # M3 merkez vidası
           cyl(x, y, z, "z", (0, 0), 3.2, KORNA_T - 2.5, KORNA_T + 1)]            # vida başı
    for i in range(4):
        a = math.radians(45 + 90 * i)
        kes.append(cyl(x, y, z, "z", (KORNA_DELIK_C / 2 * math.cos(a), KORNA_DELIK_C / 2 * math.sin(a)), M3_PILOT, -1, KORNA_T + 1))
    return D(p, Un(*kes))


DUDAK_H, DUDAK_T, DUDAK_B = 3.0, 1.6, 0.25   # geçme dudağı: boy, kalınlık, boşluk


def dudak(x, y, z):
    """Ön kabuğun kenarından arka kabuğun içine giren halka: kabuklar vidalanmadan önce birbirine oturur."""
    ic = I(I(sphere(x, y, z, (0, 0, 0), K_IC), np.abs(x) - (DUZ_X - DUVAR)), (YUZ_Y + DUVAR) - y)
    ring = D(ic + DUDAK_B, ic + DUDAK_B + DUDAK_T)
    ring = I(ring, box(x, y, z, -100, 100, BOLME_Y - 0.01, BOLME_Y + DUDAK_H, -100, 100))
    x0, x1, y0, y1, z0, z1 = tilt_servo_kutu()          # arka kabuktaki servo cebi duvarlarına değmesin
    ring = D(ring, box(x, y, z, x0 - B - DUVAR - 0.6, 100, -100, 100, z0 - B - DUVAR - 0.6, z1 + B + DUVAR + 0.6))
    ring = D(ring, box(x, y, z, KABLO_X - 6, KABLO_X + 6, -100, 100, -100, -34))      # kablo çıkışı
    ring = D(ring, Un(*[cyl(x, y, z, "y", (px, pz), 4.8, -100, 100) for px, pz in KAFA_VIDA]))   # vida kuleleri
    return ring


def kafa_on(x, y, z):   return U(I(kafa(x, y, z), y - BOLME_Y), dudak(x, y, z))
def kafa_arka(x, y, z): return I(kafa(x, y, z), BOLME_Y - y)


# ---------------- Üretim -------------------------------------------------------
def evaluate(fn, bounds, res=RES):
    (x0, x1), (y0, y1), (z0, z1) = bounds
    xs = np.arange(x0, x1 + res, res, dtype=f32)
    ys = np.arange(y0, y1 + res, res, dtype=f32)
    zs = np.arange(z0, z1 + res, res, dtype=f32)
    vol = np.empty((len(xs), len(ys), len(zs)), dtype=np.float16)
    step = max(1, int(4e6 // (len(ys) * len(zs))))
    for i in range(0, len(xs), step):
        X = xs[i:i + step, None, None]
        v = fn(X, ys[None, :, None], zs[None, None, :])
        vol[i:i + step] = np.clip(np.broadcast_to(v, (len(X), len(ys), len(zs))), -50, 50).astype(np.float16)
    return vol, (xs, ys, zs)


def mesh(fn, bounds, res=RES, step=1):
    from skimage.measure import marching_cubes
    vol, (xs, ys, zs) = evaluate(fn, bounds, res)
    v, f, _, _ = marching_cubes(vol.astype(np.float32), 0.0, spacing=(res, res, res), step_size=step)
    v += np.array([xs[0], ys[0], zs[0]], dtype=np.float32)
    return v, f, vol


def write_stl(path, v, f):
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    data = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    data["n"], data["v"] = n, tri
    with open(path, "wb") as fh:
        fh.write(b"robot v0.4".ljust(80, b" "))
        fh.write(struct.pack("<I", len(f)))
        fh.write(data.tobytes())


def rot_x(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.stack([v[:, 0], c * v[:, 1] - s * v[:, 2], s * v[:, 1] + c * v[:, 2]], 1)


def flip_z(v, top):   # baş aşağı (x ekseni etrafında 180°)
    return np.stack([v[:, 0], -v[:, 1], top - v[:, 2]], 1)


def to_bed(v):
    return v - np.array([0, 0, v[:, 2].min()])


PARTS = {
    # ad: (fonksiyon, sınırlar, baskı yönü dönüşümü)
    "govde":     (govde, ((-G_R - 1, G_R + 1), (-G_R - 1, G_R + 1), (-0.5, G_UST + 0.5)), lambda v: flip_z(v, G_UST)),
    "alt_plaka": (alt_plaka, ((-G_IC, G_IC), (-G_IC, G_IC), (-0.5, HAT_Z0 + HAT_H)), lambda v: v),
    "kapak":     (kapak, ((-G_R - 1, G_R + 1), (-G_R - 1, G_R + 1), (G_UST - SV_H - 10, K_UST + 0.5)), lambda v: flip_z(v, K_UST)),
    "kelepce":   (kelepce, ((-6, 6), (-24, 24), (-0.5, 4)), lambda v: v),
    "boyun":     (boyun, ((-KOL_IC - GOBEK_L - 1, KOL_IC + KOL_T + 1), (-33, 33), (BOYUN_Z0 - 0.5, EKSEN_Z + KOL_W / 2 + 0.5)),
                  lambda v: v - np.array([0, 0, BOYUN_Z0])),
    "mil_burcu": (mil_burcu, ((-7, 7), (-7, 7), (-0.5, 40)), lambda v: v),
    "segman":    (segman, ((-7, 7), (-11, 12), (-0.5, 2.5)), lambda v: v),
    "korna":     (lambda x, y, z: korna(x, y, z), ((-11, 11), (-11, 11), (-0.5, KORNA_T + 0.5)), lambda v: v),
    "kafa_on":   (kafa_on, ((-K_R - 1, K_R + 1), (YUZ_Y - 0.5, BOLME_Y + DUDAK_H + 0.5), (-K_R - 1, K_R + 1)),
                  lambda v: to_bed(rot_x(v, 90))),   # yüz tablada
    "kafa_arka": (kafa_arka, ((-K_R - 1, K_R + 1), (BOLME_Y - 0.5, K_R + 1), (-K_R - 1, K_R + 1)),
                  lambda v: to_bed(rot_x(v, 90))),
}


def assembly_transform(name, v):   # tasarım koordinatından montaj koordinatına (eğim 0)
    if name.startswith("kafa"):
        return v + np.array([0, 0, EKSEN_Z])
    if name == "mil_burcu":   # flanş dışta (-x), mil kafaya doğru (+x)
        return np.stack([-KOL_IC - GOBEK_L - 2 + v[:, 2], v[:, 1], v[:, 0] + EKSEN_Z], 1)
    if name == "kelepce":
        x0, x1, y0, y1, z0, z1 = pan_servo_kutu()
        return np.stack([v[:, 0] + KELEPCE_X, v[:, 1], (z0 - 0.3) - v[:, 2]], 1)
    return v


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:] or list(PARTS)
    for name in only:
        fn, bounds, tf = PARTS[name]
        v, f, _ = mesh(fn, bounds)
        pv = tf(v)
        write_stl(os.path.join(OUT, f"{name}.stl"), pv.astype(np.float32), f)
        ext = pv.max(0) - pv.min(0)
        print(f"{name:10s} {len(f):8d} üçgen  baskı ölçüsü {ext[0]:.0f} x {ext[1]:.0f} x {ext[2]:.0f} mm", flush=True)
