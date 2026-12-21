"""Bir kerelik: marketfiyati'nin sunduğu son ~90 günlük fiyat geçmişini indirir.

Bir günlük toplama dosyasındaki ürün kimliklerini alır, her ürün için tüm şubelerde
market bazında günlük fiyat serisini çeker ve data/gecmis/fiyat_gecmisi.csv.gz'ye yazar.
Not: Bu seri il bazında değil, market bazındadır (marketfiyati şubeleri birleştiriyor).

Kullanım:  python scripts/gecmisi_indir.py "data/gunluk/2026/2026-12-21-p*.csv.gz"
"""
import csv
import glob
import gzip
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mf

KOK = pathlib.Path(__file__).resolve().parent.parent


def main(kaynaklar):
    urunler = {}
    for kaynak in kaynaklar:
        with gzip.open(kaynak, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                urunler.setdefault(r["urun_id"], r["kod"])
    subeler = [r["sube_id"] for r in csv.DictReader(open(KOK / "config/subeler.csv", encoding="utf-8"))]
    cikti = KOK / "data/gecmis/fiyat_gecmisi.csv.gz"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with gzip.open(cikti, "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tarih", "kod", "urun_id", "market", "fiyat"])
        for i, (uid, kod) in enumerate(sorted(urunler.items())):
            try:
                seriler = mf.fiyat_gecmisi(uid, subeler)
            except Exception as e:
                print("HATA", uid, e, flush=True)
                continue
            for s in seriler or []:
                for nokta in s.get("series", []):
                    w.writerow([nokta["name"], kod, uid, s["name"], nokta["value"]])
                    n += 1
            if i % 100 == 0:
                print(f"{i}/{len(urunler)} ürün, {n} satır", flush=True)
    print("Bitti:", cikti, n, "satır")


if __name__ == "__main__":
    main(sorted(glob.glob(sys.argv[1])))
