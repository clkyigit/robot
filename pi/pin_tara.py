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


for g in FIZ:
    subprocess.run(["pinctrl", "set", str(g), "pd"], capture_output=True)
print(f"{'pin':>4} {'GPIO':>5}  seviye   ekran için olması gereken")
for g, p in sorted(FIZ.items(), key=lambda kv: kv[1]):
    s = oku(g)
    print(f"{p:>4} {g:>5}  {s:7}  {BEKLENEN.get(p, '')}")
print("\nNot: 2 ve 3 numaralı GPIO'lar (pin 3, 5) kartta kendi çekme direnci olduğu için hep YÜKSEK görünür.")
