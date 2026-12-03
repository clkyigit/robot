"""GC9A01 ekran testi: yüz servisini durdurur, farklı ayarlarla ekranı düz renge boyar.
Hangi adımda renk görünürse onu söyle. Kullanım: python3 ~/robot-repo/pi/ekran_test.py
Bitince: sudo systemctl start robot-face
"""
import subprocess
import time

import face

subprocess.run(["sudo", "systemctl", "stop", "robot-face"], check=False)
time.sleep(1)

YUZ = False
RENK = {"KIRMIZI": 0xF800, "YEŞİL": 0x07E0, "MAVİ": 0x001F, "BEYAZ": 0xFFFF}


BUS = 0


def dene(adim, dc, rst, hz, mode):
    face.DC, face.RST = dc, rst
    face.SPI_HZ = hz
    print(f"\n[{adim}] DC=GPIO{dc} RST=GPIO{rst} {hz // 1000000 or hz / 1e6} MHz mod{mode}", flush=True)
    try:
        d = face.GC9A01.__new__(face.GC9A01)
        import lgpio
        import spidev
        d.lg = lgpio
        d.h = d._open_chip()
        for pin, val in ((dc, 0), (rst, 1), (face.BL, 0)):
            lgpio.gpio_claim_output(d.h, pin, val)
        d.spi = spidev.SpiDev()
        d.spi.open(BUS, 0)
        d.spi.max_speed_hz = hz
        d.spi.mode = mode
        d.reset()
        for cmd, data in face.INIT:
            d.command(cmd, data)
        d.command(0x36, [0x08])
        d.command(0x21)
        d.command(0x11)
        time.sleep(0.15)
        d.command(0x29)
        if YUZ:
            print("   ekranda YÜZ olmalı (10 sn)", flush=True)
            anim = face.Animator()
            t_end = time.time() + 10
            while time.time() < t_end:
                d.show(anim.frame(time.time()))
                time.sleep(0.06)
            d.close()
            return
        for ad, c in RENK.items():
            print(f"   ekran şimdi {ad} olmalı", flush=True)
            d.write_ram(bytes([c >> 8, c & 0xFF]) * (240 * 240))
            time.sleep(1.5)
        d.close()
    except Exception as e:  # noqa: BLE001
        print("   HATA:", e, flush=True)


import sys
YUZ = "--yuz" in sys.argv
HZ = int(sys.argv[sys.argv.index("--hz") + 1]) if "--hz" in sys.argv else 8_000_000
GOZ = int(sys.argv[sys.argv.index("--goz") + 1]) if "--goz" in sys.argv else 1
# 1. göz: SPI0 (CS pin 24), DC GPIO25 (pin 22), RST GPIO27 (pin 13)
# 2. göz: SPI1 (CS pin 12), DC GPIO5 (pin 29), RST GPIO6 (pin 31)   -> dtoverlay=spi1-1cs gerekir
GDC, GRST = (25, 27) if GOZ == 1 else (5, 6)
BUS = 0 if GOZ == 1 else 1
print(f"{GOZ}. göz test ediliyor (spidev{BUS}.0, DC GPIO{GDC}, RST GPIO{GRST})", flush=True)
if "--surekli" in sys.argv or YUZ:          # kablo oynatma testi: 8 MHz, her turda baştan kurar
    tur = 0
    while True:
        tur += 1
        dene(f"tur {tur}", GDC, GRST, HZ, 0)

adim = 0
for dc, rst in ((GDC, GRST), (GRST, GDC)):          # DC ve RST kabloları yer değiştirmiş olabilir
    for hz, mode in ((1_000_000, 0), (1_000_000, 3), (8_000_000, 0)):
        adim += 1
        dene(adim, dc, rst, hz, mode)
print("\nBitti. Hangi adımda renk gördün? Yüzü geri açmak için: sudo systemctl start robot-face")
