"""marketfiyati.org.tr veri servisi için küçük istemci."""
import json
import time
import urllib.error
import urllib.request

API = "https://api.marketfiyati.org.tr/api"
UA = "market-enflasyonu/1.0 (kisisel arastirma projesi)"
BEKLEME = 0.5  # her istek arasında saniye


def istek(yol, govde, deneme=4):
    veri = json.dumps(govde).encode()
    for i in range(deneme):
        req = urllib.request.Request(
            f"{API}/{yol}", veri,
            {"Content-Type": "application/json", "User-Agent": UA},
        )
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                sonuc = json.load(r)
            time.sleep(BEKLEME)
            return sonuc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if i == deneme - 1:
                raise
            time.sleep(5 * (i + 1))


def yakin_subeler(lat, lon, mesafe=10):
    return istek("v2/nearest", {"latitude": lat, "longitude": lon, "distance": mesafe})


def ara(kelime, lat, lon, subeler, boyut=24, sayfa=0, mesafe=10):
    return istek("v2/search", {
        "keywords": kelime, "pages": sayfa, "size": boyut,
        "latitude": lat, "longitude": lon, "distance": mesafe, "depots": subeler,
    })


def fiyat_gecmisi(urun_id, subeler):
    return istek("v3/price-history", {"uniqueId": urun_id, "depots": subeler})
