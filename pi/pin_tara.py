"""Hangi Pi pinine bir şey bağlı? Tüm GPIO'lara zayıf aşağı-çekme verip seviyeyi okur.
Ekran modülündeki çekme dirençleri bağlı olduğu pinleri 'YÜKSEK' gösterir.
Kullanım: sudo systemctl stop robot-face; python3 ~/robot-repo/pi/pin_tara.py
Bitince yeniden başlatmak en temizi: sudo reboot
"""
import re
import subprocess

# BCM GPIO -> fiziksel pin (40'lık başlık)
FIZ = {2: 3, 3: 5, 4: 7, 17: 11, 27: 13, 22: 15, 10: 19, 9: 21, 11: 23, 5: 29, 6: 31, 13: 33, 19: 35, 26: 37,
       14: 8, 15: 10, 18: 12, 23: 16, 24: 18, 25: 22, 8: 24, 7: 26, 0: 27, 1: 28, 12: 32, 16: 36, 20: 38, 21: 40}
BEKLENEN = {13: "RST", 19: "SDA", 23: "SCL", 22: "DC", 24: "CS"}


def oku(g: int) -> str:
    out = subprocess.run(["pinctrl", "get", str(g)], capture_output=True, text=True).stdout
    return "YÜKSEK" if re.search(r"\|\s*hi", out) else "alçak"


def tur(cek: str) -> dict:
    for g in FIZ:      # giriş yap + zayıf çekme (SPI/çıkış ayarlarını da bozar: bitince reboot)
        subprocess.run(["pinctrl", "set", str(g), "ip", cek], capture_output=True)
    import time
    time.sleep(0.2)
    return {g: oku(g) for g in FIZ}


asagi = tur("pd")      # bağlantısız pin: alçak. Ekranda yukarı çekme direnci varsa: YÜKSEK
yukari = tur("pu")     # bağlantısız pin: YÜKSEK. Ekranda aşağı çekme direnci varsa: alçak
print(f"{'pin':>4} {'GPIO':>5}  aşağı-çek  yukarı-çek  yorum            olması gereken")
for g, p in sorted(FIZ.items(), key=lambda kv: kv[1]):
    a, y = asagi[g], yukari[g]
    yorum = "BAĞLI (yukarı çekili)" if a == "YÜKSEK" and y == "YÜKSEK" else \
            "BAĞLI (aşağı çekili)" if a == "alçak" and y == "alçak" else ""
    print(f"{p:>4} {g:>5}  {a:9}  {y:10}  {yorum:22} {BEKLENEN.get(p, '')}")
print("\nBitince: sudo reboot  (pinler eski ayarına dönsün)")
