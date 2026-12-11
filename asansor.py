# Asansör Simülasyonu - 4 katlı bina
# Kırmızı LED: asansörün bulunduğu kat | Yeşil LED: kapı açık
# Öncelik basma sırasına göre değil, katların konum sırasına göredir.
from time import sleep

# ---- PIN AYARLARI (BCM numaraları) ----
KAT_PINLERI   = [17, 27, 22, 23]   # Kat 1, Kat 2, Kat 3, Kat 4 kırmızı LED'leri
KAPI_PIN      = 24                 # Yeşil kapı LED'i
BUTON_PINLERI = [5, 6, 13, 19]     # Buton 1, Buton 2, Buton 3, Buton 4

KAT_ARASI_SURE = 1.0   # bir kattan diğerine geçiş (saniye)
KAPI_GECIKME   = 1.0   # kata varınca kapı açılmadan önce bekleme (saniye)
KAPI_SURESI    = 2.0   # kapının açık kalma süresi (saniye)

# ---- Kütüphane: önce gpiozero, yoksa RPi.GPIO ----
try:
    from gpiozero import LED, Button
    _ledler = {p: LED(p) for p in KAT_PINLERI + [KAPI_PIN]}
    _butonlar = {p: Button(p) for p in BUTON_PINLERI}   # dahili pull-up

    def led_yaz(pin, acik):
        if acik:
            _ledler[pin].on()
        else:
            _ledler[pin].off()

    def basili_mi(pin):
        return _butonlar[pin].is_pressed

except ImportError:
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    for p in KAT_PINLERI + [KAPI_PIN]:
        GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)
    for p in BUTON_PINLERI:
        GPIO.setup(p, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    def led_yaz(pin, acik):
        GPIO.output(pin, GPIO.HIGH if acik else GPIO.LOW)

    def basili_mi(pin):
        return GPIO.input(pin) == GPIO.LOW   # buton GND'ye bağlı

# ---- Asansör durumu ----
konum = 0          # 0 = Kat 1 ... 3 = Kat 4
yon = 1            # 1 = yukarı, -1 = aşağı
cagrilar = set()   # çağrılan katlar


def butonlari_oku():
    for i, pin in enumerate(BUTON_PINLERI):
        if basili_mi(pin) and i not in cagrilar:
            cagrilar.add(i)
            print("Çağrı: Kat", i + 1)


def bekle(saniye):
    # Beklerken de butonları dinle (hareket ve kapı açıkken çağrı alınır)
    gecen = 0.0
    while gecen < saniye:
        butonlari_oku()
        sleep(0.05)
        gecen += 0.05


def kat_goster(kat):
    # Sadece bulunulan katın kırmızı LED'i yanar
    for i, pin in enumerate(KAT_PINLERI):
        led_yaz(pin, i == kat)


def durak_sirasi():
    # Asansörün çağrılan katlara uğrayacağı sıra (önce gittiği yön, sonra geri)
    ileri = [k for k in cagrilar if (k - konum) * yon > 0]
    geri = [k for k in cagrilar if (k - konum) * yon < 0]
    ileri.sort(key=lambda k: abs(k - konum))
    geri.sort(key=lambda k: abs(k - konum))
    return ileri + geri


def kapi_ac():
    print("Kat", konum + 1, "- asansör durdu, kapı açılıyor...")
    bekle(KAPI_GECIKME)          # yeşil LED hemen yanmasın
    print("Kat", konum + 1, "- kapı açıldı")
    led_yaz(KAPI_PIN, True)
    bekle(KAPI_SURESI)
    led_yaz(KAPI_PIN, False)
    print("Kat", konum + 1, "- kapı kapandı")


kat_goster(konum)
print("Asansör hazır, Kat 1'de bekliyor.")

while True:
    butonlari_oku()

    # Bulunduğu kat çağrıldıysa kapıyı aç
    if konum in cagrilar:
        cagrilar.discard(konum)
        kapi_ac()
        continue

    # Çağrı yoksa bekle
    if not cagrilar:
        sleep(0.05)
        continue

    # Gittiği yönde çağrı kalmadıysa yön değiştir
    if not any((k - konum) * yon > 0 for k in cagrilar):
        yon = -yon

    # Durulacak katları yaz
    sira = " -> ".join("Kat " + str(k + 1) for k in durak_sirasi())
    yon_yazi = "yukarı" if yon == 1 else "aşağı"
    print("Kat", konum + 1, "->", "Kat", konum + yon + 1,
          "(" + yon_yazi + ") | Durulacak katlar:", sira)

    # Bir kat ilerle; yoldaki çağrılan katlarda durur
    bekle(KAT_ARASI_SURE)
    konum += yon
    kat_goster(konum)
    if konum not in cagrilar:
        print("Kat", konum + 1, "- geçiliyor (durmuyor)")
