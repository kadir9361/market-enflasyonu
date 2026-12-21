"""Günlük fiyat toplama.

Her il için config/subeler.csv'deki sabit şubelerde, config/sepet.csv'deki her kalemi arar
ve bulunan her ürün-şube fiyatını data/gunluk/YYYY/YYYY-MM-DD.csv.gz dosyasına yazar.

Kullanım:  python scripts/topla.py [--iller 6,34,35] [--parca 1/4] [--sayfa 2]
"""
import argparse
import csv
import datetime as dt
import gzip
import pathlib
import sys
import time
import unicodedata
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mf

KOK = pathlib.Path(__file__).resolve().parent.parent
ALANLAR = ["tarih", "plaka", "il", "kod", "urun_id", "urun", "marka", "gramaj", "market",
           "sube_id", "fiyat", "birim_fiyat", "indirim", "indeks_zamani"]


def kucuk(s):
    return unicodedata.normalize("NFC", (s or "").replace("I", "ı").replace("İ", "i").lower())


def uygun(urun, kalem):
    baslik = kucuk(urun["title"])
    if not all(k in baslik for k in kucuk(kalem["arama"]).split()):
        return False
    return not any(h and kucuk(h) in baslik for h in kalem["haric"].split("|"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--iller", help="virgülle plaka listesi (varsayılan: hepsi)")
    ap.add_argument("--parca", help="i/n: illeri n parçaya böl, i. parçayı topla (paralel çalıştırma için)")
    ap.add_argument("--sayfa", type=int, default=2, help="kalem başına en fazla sayfa (25 ürün/sayfa)")
    ap.add_argument("--cikti", help="çıktı dosyası (varsayılan data/gunluk/YYYY/tarih.csv.gz)")
    a = ap.parse_args()

    bugun = dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date().isoformat()
    sepet = list(csv.DictReader(open(KOK / "config/sepet.csv", encoding="utf-8")))
    iller = {r["plaka"]: r for r in csv.DictReader(open(KOK / "config/iller.csv", encoding="utf-8"))}
    subeler = defaultdict(list)
    for r in csv.DictReader(open(KOK / "config/subeler.csv", encoding="utf-8")):
        subeler[r["plaka"]].append(r["sube_id"])
    secili = a.iller.split(",") if a.iller else list(iller)
    ek = ""
    if a.parca:
        i, n = map(int, a.parca.split("/"))
        secili = secili[i - 1::n]
        ek = f"-p{i}"
    if not secili:
        print("Bu parçaya düşen il yok.")
        return

    cikti = pathlib.Path(a.cikti) if a.cikti else KOK / f"data/gunluk/{bugun[:4]}/{bugun}{ek}.csv.gz"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    gecici = cikti.with_suffix(".tmp")
    basla, istek_sayisi, satir_sayisi, hatalar = time.time(), 0, 0, 0
    with gzip.open(gecici, "wt", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ALANLAR)
        w.writeheader()
        for plaka in secili:
            il = iller[plaka]
            lat, lon, deps = float(il["lat"]), float(il["lon"]), subeler[plaka]
            gorulen = set()
            for kalem in sepet:
                for sayfa in range(a.sayfa):
                    try:
                        d = mf.istek("v2/search", {
                            "keywords": kalem["arama"], "pages": sayfa, "size": 25,
                            "latitude": lat, "longitude": lon, "distance": 10, "depots": deps,
                            "main_category": kalem["kategori"].split("|"),
                        })
                    except Exception as e:  # tek bir istek bütün günü durdurmasın
                        hatalar += 1
                        print(f"HATA {il['il']} {kalem['kod']} s{sayfa}: {e}", flush=True)
                        break
                    istek_sayisi += 1
                    icerik = d.get("content") or []
                    for u in icerik:
                        if not uygun(u, kalem):
                            continue
                        for s in u.get("productDepotInfoList") or []:
                            anahtar = (kalem["kod"], u["id"], s["depotId"])
                            if anahtar in gorulen:
                                continue
                            gorulen.add(anahtar)
                            w.writerow({
                                "tarih": bugun, "plaka": plaka, "il": il["il"], "kod": kalem["kod"],
                                "urun_id": u["id"], "urun": u["title"], "marka": u.get("brand") or "",
                                "gramaj": u.get("refinedVolumeOrWeight") or "", "market": s["marketAdi"],
                                "sube_id": s["depotId"], "fiyat": s["price"],
                                "birim_fiyat": s.get("unitPriceValue") or "",
                                "indirim": int(bool(s.get("discount"))), "indeks_zamani": s.get("indexTime") or "",
                            })
                            satir_sayisi += 1
                    if (sayfa + 1) * 25 >= d.get("numberOfFound", 0) or not icerik:
                        break
            print(f"{il['il']}: toplam {satir_sayisi} satır, {istek_sayisi} istek, "
                  f"{(time.time() - basla) / 60:.1f} dk", flush=True)
    gecici.replace(cikti)
    print(f"Bitti: {cikti} ({satir_sayisi} satır, {istek_sayisi} istek, {hatalar} hata)")
    if satir_sayisi == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
