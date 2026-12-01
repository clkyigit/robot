# Robot gövdesi v0.4 — küre kafa + silindir gövde

`python3 robot_v4.py` → `stl/` içine 7 parça. `python3 kontrol.py` → çakışma raporu. `python3 onizleme.py` → `onizleme.png`.
Boy ≈ 235 mm, gövde Ø118 × 118, kafa Ø106.

## Parçalar ve baskı (STL'ler baskı yönünde gelir, döndürme gerekmez)
| Parça | Ne | Baskı | Destek |
|---|---|---|---|
| govde | Pi + HAT + servo kartı + pan servo bölmesi | baş aşağı (üst kenar tablada) | pencere köprüleri için ağaç (sadece tabladan) |
| alt_plaka | taban + Pi ayakları + HAT kızakları + servo kartı duvarı | düz | yok |
| kapak | pan servo kafesi | üst yüz tablada | yok |
| kelepce | pan servoyu alttan tutar | düz | yok |
| boyun | pan kornasına oturan çatal, solda 2 × 608ZZ göbeği | tabla aşağıda | yok |
| kafa_on | yüz: ekran + kamera; kenarında arka kabuğa giren geçme dudağı | yüz tablada | yok/az |
| kafa_arka | tilt servo yuvası | ayrım yüzü tablada | ağaç (iç) |
| korna (2 adet) | servo miline sıkı geçen baskı korna, ortada M3 vida, 4 × M3 insert | düz | yok |
| mil_burcu | 608'lerin içinden geçen 8 mm mil (M3 vida ortasından) | flanş tablada | yok |

PLA veya PETG, 0.2 mm, 3 duvar, %20 dolgu.

## Gerekenler
- 2 × ST3215 (pan + tilt), 1 × Bus Servo Adapter (A), Pi 5 (+ soğutucu) + M.2 HAT+ (PCIe şerit kablosuyla)
- Camera Module 3 (Pi 5 için 22→15 pin kablo), GC9A01 1.28" yuvarlak ekran
- 2 × 608ZZ + baskı mil_burcu + baskı segman (kafanın sol mili; rulmandan vida geçmez)
- 12 V panel DC jak (Ø11 delik) — ÖLÇ
- **M3 vidalar doğrudan plastiğe (insert YOK, delikler Ø2.8):**
  4 × M3×8 havşa (alt plaka), 3 × M3×8 (kapak), 2 × M3×10 (kelepçe), 4 × M3×16 (kafa kabukları),
  8 × M3×8 (korna → boyun), 2 × M3×6 (korna merkez)
- M2.5 × 12 + somun × 4 (Pi: alttan, üstte somun)
- M2 × 10 + somun × 4 (kamera), M2 × 6 kendinden kılavuzlu × 2 (ekran)

## Yerleşim (gövde Ø118)
- Pi 5 **yatay**, alt plakadaki 4 ayakta. M.2 HAT+ USB'nin karşı ucunda **dik**, iki kızağa yukarıdan kayarak oturur (vida yok), PCIe şerit kablosuyla bağlı.
- Sol (-x): USB + Ethernet açıklığı. Ön (-y), altta: GPIO penceresi.
- Arka (+y): USB-C güç çıkışı (düz fiş), sağ-arkada 12 V DC jak. Sağ (+x), altta: microSD yarığı.
- Servo kartı arkadaki dik duvarda (cırt/zip). Pan servo HAT'ın üstünde, kapağa asılı.
- Kablolar: kafanın altından boyun tablasındaki delikten, kapaktaki yay yarıktan gövdeye (pan ±109°).

## Montaj sırası
1. Pi'yi alt plakaya: M2.5 vidalar alttan, üstte somun. HAT'ı kızaklara yukarıdan kaydır, PCIe kablosunu tak.
2. Servo kartını arka duvara bağla. Plakayı gövdeye alttan 4 × M3.
3. Pan servoyu kapak kafesine sok, kelepçeyle tuttur. Kapağı gövdeye 3 × M3.
4. Kornaları servolara bastır, merkez vidası. Boyunu pan kornasına 4 × M3. 608'leri sol göbeğe bastır.
5. Tilt servo kafa_arka'ya; ekran ve kamera kafa_on'a. Kabukları 4 × M3×16 ile birleştir.
6. Kafa_arka'yı çatala: sağda korna (4 × M3). Solda mil_burcu'yu dışarıdan rulmanlardan geçirip kafaya it; kafanın içinden segmanı burcun ucundaki kanala yandan geçir. Sonra kafa_on'u kapat.

## ÖLÇ (doğrula)
Servo mil konumu (uçtan 11 mm), mil çıkıntısı (korna yuvası 3.5 mm derin), ekran kartı çapı (Ø40) ve penceresi (Ø33),
kamera lens yüksekliği, Pi+HAT yığın yüksekliği (38 mm), SD yuvasının yeri, açılı USB-C fişinin boyu, DC jak deliği, kamera delik aralığı (21 × 12.5).
