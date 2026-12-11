# Asansör Simülasyonu — Raspberry Pi

4 katlı bir binadaki asansörün Raspberry Pi ile simülasyonu.

- Asansör hangi kattaysa o katın **kırmızı LED'i** yanar, diğerleri söner.
- Asansör bir katta durunca kısa bir beklemeden sonra kapı açılır ve **yeşil LED** yanar. Yeşil LED sönünce asansör çağrılan diğer katlara gider.
- Asansör katlara butona basılma sırasıyla değil, **katların konum sırasıyla** uğrar: bir yöne giderken yol üstündeki bütün çağrılarda durur, o yönde çağrı kalmayınca geri döner (SCAN / asansör algoritması).
- Her kat için 1 buton vardır.

## Malzemeler

- 1 × Raspberry Pi
- 2 × Breadboard
- 4 × Kırmızı LED (Kat 1–4)
- 1 × Yeşil LED (Kapı)
- 5 × 220 Ω direnç
- 4 × Buton (4 bacaklı)
- Jumper kablolar

## Bağlantılar

| Bileşen | GPIO (BCM) | Fiziksel pin |
|---|---|---|
| Kat 1 LED | GPIO17 | 11 |
| Kat 2 LED | GPIO27 | 13 |
| Kat 3 LED | GPIO22 | 15 |
| Kat 4 LED | GPIO23 | 16 |
| Kapı LED (yeşil) | GPIO24 | 18 |
| Buton 1 | GPIO5 | 29 |
| Buton 2 | GPIO6 | 31 |
| Buton 3 | GPIO13 | 33 |
| Buton 4 | GPIO19 | 35 |
| GND | — | 6 |

- **LED:** GPIO → LED uzun bacak (+) → LED kısa bacak (−) → 220 Ω direnç → GND
- **Buton:** GPIO → buton → GND (Pi'nin dahili pull-up direnci kullanılır)

## Çalıştırma

```bash
python3 asansor.py
```

Durdurmak için `Ctrl + C`.

## Örnek çıktı

Asansör Kat 1'deyken önce Buton 4'e, sonra Buton 2'ye basıldığında:

```
Kat 1 -> Kat 2 (yukarı) | Durulacak katlar: Kat 2 -> Kat 4
Kat 2 - asansör durdu, kapı açılıyor...
Kat 2 - kapı açıldı
Kat 2 - kapı kapandı
Kat 2 -> Kat 3 (yukarı) | Durulacak katlar: Kat 4
Kat 3 - geçiliyor (durmuyor)
Kat 3 -> Kat 4 (yukarı) | Durulacak katlar: Kat 4
Kat 4 - asansör durdu, kapı açılıyor...
```
