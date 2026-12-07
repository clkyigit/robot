# Robot v5 — alçak, tıknaz, iki gözlü

`python3 robot_v5.py` → `stl/` (10 parça) · `python3 kontrol5.py` → çakışma raporu · `python3 onizleme5.py` → önizleme.
Ölçüler: gövde 124 × 108 × 82, kafa 128 × 92 × 104, toplam boy ≈ 214 mm. Kafa ±30° eğilir, pan ±60°.

## Parçalar (STL'ler baskı yönünde)
| Parça | Renk önerisi | Baskı | Not |
|---|---|---|---|
| govde | beyaz | baş aşağı (üst kenar tablada) | pencere köprüleri desteksiz |
| alt_plaka | gri/beyaz | düz | Pi ayakları, HAT kızakları, servo kartı duvarı |
| kapak | turuncu | üst yüz tablada | pan servo kafesi |
| kelepce | — | düz | |
| boyun | turuncu | tabla aşağıda | sağ kulak korna, sol göbek 2 × 608 |
| korna × 2 | turuncu | düz | |
| mil_burcu | turuncu | flanş tablada, %100 dolgu | |
| segman | — | düz, %100 dolgu | |
| goz_tutucu × 2 | — | düz | ekranı arkadan tutar, 2 × M3×8 |
| fan_cerceve | — | üst yüz tablada | iki 25 mm fan, 8 delik (Ø2.0 kılavuz), alt plakaya 2 ayak (alttan M3×10) |
| kafa_on | beyaz | yüz tablada | iki göz + kamera, geçme dudağı |
| kafa_arka | beyaz | arka yüz tablada, ağaç destek (yalnız tabladan) | tilt servo cebi arka duvara dolu blokla bağlı, alt yarık |

## Yerleşim
- Gövde: Pi yatay (USB/Ethernet sol yüzde, düz duvara dayalı), M.2 HAT sağda dik (kızak), servo kartı arkada.
  Ön: GPIO penceresi (altta). Arka: USB-C, sağ-altta 12 V jak (servo beslemesi dışarıdan). Sağ: SD yarığı + havalandırma.
  Mikrofon ve hoparlör dışarıda, USB'den (sol yüz).
- Pan servo kapağın altında asılı (gövdesi sola uzanır). Boyun: kısa çatal, kulakları kafanın altındaki yarıktan girer.
- Kafa: iki ekran (göz, merkezler ±27 mm), kamera aralarının altında (soket aşağı). Tilt servo kafanın içinde.
- Sol pivot: 2 × 608ZZ boyunun göbeğinde (içten bastırılır). mil_burcu kafanın sol dış yüzünden girer, burun + rulmanlardan
  geçer; içeride segmanla kilitlenir. Rulmandan vida geçmez.
- Kablolar: kafanın alt yarığı → boyun tablasındaki arka delik → kapaktaki yay yarık → gövde.

## Vidalar (insert yok; M3 ölçüldü Ø2.8 → kılavuz delik Ø2.4)
4 × M3×8 havşa (alt plaka), 4 × M3×8 (kapak), 2 × M3×10 (kelepçe), 4 × M3×16 (kafa kabukları; arkadan uzun tornavidayla, kuleler ön-arka duvar boyunca), 8 × M3×8 (korna → boyun),
2 × M3×6 (korna merkez), 4 × M3×8 (göz tutucular).
Pi: 4 vida (ölçüldü Ø2.2–2.4, kılavuz Ø2.0), üstten ayaklara diş açar, kamera 4 × M2×10 + somun (v4'teki gibi).

## Montaj
1. Pi alt plakaya (üstten 4 × M2), HAT kızağa, servo kartı arka duvara. Plakayı gövdeye 4 × M3.
2. Pan servo kapak kafesine + kelepçe. Kapağı gövdeye 4 × M3. Kornayı pan servoya, boyunu kornaya 4 × M3.
3. 2 × 608'i boyunun sol göbeğine içten bastır.
4. Kafa_arka: tilt servoyu cebe sür, kornayı mile tak. Kafa_arka'yı yukarıdan boyuna indir (kulaklar alt yarıktan girer).
   Sağ kulağı kornaya 4 × M3 (içeriden). Solda mil_burcu'yu dışarıdan it, içeriden segmanı kanala tak.
5. Ekranları yuvalarına koy, arkadan göz_tutucu ile (2 × M3) sabitle; kamerayı M2 ile tak; kabloları alt yarıktan indir. Kafa_on'u dudağından geçir, 4 × M3×16.

## İki ekran bağlantısı
İki ekran SCL, SDA, DC, RST, VCC, GND'yi paylaşır; CS ayrı: 1. göz CS → pin 24 (CE0), 2. göz CS → pin 26 (CE1).
İki ekranla CS **bağlı olmalı**. Yazılım (face.py) şimdilik tek ekran sürüyor.

## ÖLÇ
SSD yüksekliği (5 mm), servo kartı ölçüsü, SD yuvası, ekran camı kalınlığı (2.6), Pi + soğutucu yüksekliği (26).
