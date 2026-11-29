# Robot gövdesi v0.4 — küre kafa + silindir gövde

`python3 robot_v4.py` → `stl/` içine 7 parça. `python3 kontrol.py` → çakışma raporu. `python3 onizleme.py` → `onizleme.png`.
Boy ≈ 232 mm, gövde Ø110 × 114, kafa Ø106.

## Parçalar ve baskı (STL'ler baskı yönünde gelir, döndürme gerekmez)
| Parça | Ne | Baskı | Destek |
|---|---|---|---|
| govde | Pi + HAT + servo kartı + pan servo bölmesi | baş aşağı (üst kenar tablada) | pencere köprüleri için ağaç (sadece tabladan) |
| alt_plaka | taban + dik Pi taşıyıcı + dik servo kartı taşıyıcı | düz | yok |
| kapak | pan servo kafesi | üst yüz tablada | yok |
| kelepce | pan servoyu alttan tutar | düz | yok |
| boyun | pan kornasına oturan çatal, solda 2 × 608ZZ göbeği | tabla aşağıda | yok |
| kafa_on | yüz: ekran + kamera | yüz tablada | yok/az |
| kafa_arka | tilt servo yuvası | ayrım yüzü tablada | ağaç (iç) |
| korna (2 adet) | servo miline sıkı geçen baskı korna, ortada M3 vida, 4 × M3 insert | düz | yok |
| mil_burcu | 608'lerin içinden geçen 8 mm mil (M3 vida ortasından) | flanş tablada | yok |

PLA veya PETG, 0.2 mm, 3 duvar, %20 dolgu.

## Gerekenler
- 2 × ST3215 (pan + tilt), 1 × Bus Servo Adapter (A), Pi 5 + Active Cooler + M.2 HAT+
- Camera Module 3 (uzun FFC ≥ 300 mm, Pi 5 için 22→15 pin), GC9A01 1.28" yuvarlak ekran
- 2 × 608ZZ + baskı **mil_burcu** (8 mm mil) + 1 × M3×20–25 vida (kafanın sol mili; M8 gerekmez)
- 12 V panel DC jak (Ø11 delik, ≤3 mm panel) — ÖLÇ
- M3 heat-set insert × 14 (gövde 4+3, kapak 2, kafa_on 4, kafa_arka 1); M3 vida: 4×8 (alt plaka), 3×8 (kapak), 2×10 (kelepçe), 4×16 (kafa)
- M2.5 × 10–12 × 4 (Pi, önden HAT direklerine)
- M2 × 10 vida + M2 somun × 4 (kamera: vida yüzden, somun kartın arkasında; kablo soketi AŞAĞIDA)
- M2 × 6 kendinden kılavuzlu × 2 (ekran: dildeki iki delik, 18.3 mm)
- Korna: metal korna yok → baskı korna × 2 (25T mile Ø5.7 sıkı geçme, ilk takışta mile bastırarak diş açılır) + 8 × M3 insert + 8 × M3×8 + 2 × M3×6 merkez vidası

## Yerleşim
- Pi 5 **dik**: uzun kenar yatay, kartın alt yüzü öne, HAT arkaya. USB/Ethernet sağda → GPIO ALTTA, USB-C ÜSTTE (yukarı bakar, düz kablo).
- Arka (+y), altta: GPIO penceresi (başlığın karşısı)
- Sağ (+x): USB + Ethernet — portların ucu gövde yüzeyine kadar gelir, açıkta
- Sol duvar, üstte: USB-C kablo deliği (Ø12). Sol (-x): microSD yarığı (cımbız)
- Sol-ön: 12 V DC jak. Önde dik duran servo kartı (cırt/zip ile)
- Pan servo Pi'nin üstünde, kapağa asılı.
- Kablolar: kafanın altındaki çıkıştan dümdüz boyun tablasındaki deliğe, oradan kapaktaki yay yarıktan gövdeye (pan ±109°).

## Montaj sırası
1. Insert'leri havyayla göm (gövde 7, kapak 2, kafa_on 4). 
2. Pi'yi alt plakadaki dik taşıyıcıya: M2.5 vidalar önden, HAT direklerine. Servo kartını öndeki taşıyıcıya bağla.
3. Plakayı gövdeye alttan M3 ile.
4. Pan servoyu kapak kafesine alttan sok, kelepçeyle tuttur. Kapağı gövdeye (3 × M3).
5. Boyunu pan kornasına (4 vida), korna merkez vidası boyundaki delikten. 2 × 608ZZ'yi sol göbeğe dışarıdan bastır.
6. Tilt servoyu kafa_arka'daki yuvaya önden sok; ekranı ve kamerayı kafa_on'a tak. Kabukları 4 × M3×16 ile arkadan birleştir.
7. Kafayı çatala: sağda korna (4 vida, merkez vidası koldaki delikten); solda mil_burcu dışarıdan rulmanlara, M3 vida burcun ortasından kafadaki insert'e. Kafa serbest dönecek kadar sık. Burç 608'e gevşek gelirse `BURC_D` değerini 7.95 yap.

## ÖLÇ (doğrula)
Servo mil konumu (uçtan 11 mm), mil çıkıntısı (korna yuvası 3.5 mm derin), ekran kartı çapı (Ø40) ve penceresi (Ø33),
kamera lens yüksekliği, Pi+HAT yığın yüksekliği (38 mm), SD yuvasının yeri, açılı USB-C fişinin boyu, DC jak deliği, kamera delik aralığı (21 × 12.5).
