"""config/sepet.csv'deki her kalem için marketfiyati'de en çok markette satılan ürünü bulur.
Sonuç config/urunler.csv'ye yazılır; elle gözden geçirilip gerekirse düzeltilir."""
import csv
import pathlib
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mf

KOK = pathlib.Path(__file__).resolve().parent.parent
IST = (41.0082, 28.9784)
ANK = (39.9208, 32.8541)


def kucuk(s):
    return unicodedata.normalize("NFC", s.replace("I", "ı").replace("İ", "i").lower())


def gramaj_norm(s):
    return kucuk(s or "").replace(" ", "").replace("lt", "l").replace("gr", "g").replace(",", ".")


def puan(urun, kalem):
    marketler = {d["marketAdi"] for d in urun["productDepotInfoList"]}
    p = len(marketler) * 10
    baslik = kucuk(urun["title"])
    kelimeler = [k for k in kucuk(kalem["arama"]).split() if not any(c.isdigit() for c in k) and k not in ("l", "g", "kg", "ml")]
    p += 5 * sum(k in baslik for k in kelimeler)
    if kalem["gramaj"]:
        p += 30 if gramaj_norm(urun.get("refinedVolumeOrWeight")) == gramaj_norm(kalem["gramaj"]) else -30
    return p, marketler


def main():
    subeler = [s["id"] for s in mf.yakin_subeler(*IST, 10)] + [s["id"] for s in mf.yakin_subeler(*ANK, 10)]
    cikti = []
    for kalem in csv.DictReader(open(KOK / "config/sepet.csv", encoding="utf-8")):
        sonuc = mf.ara(kalem["arama"], *IST, subeler, boyut=30)
        adaylar = sorted(((puan(u, kalem), u) for u in sonuc.get("content", [])), key=lambda x: -x[0][0])
        if not adaylar:
            print("BULUNAMADI", kalem["kod"], kalem["arama"], flush=True)
            continue
        (p, marketler), u = adaylar[0]
        cikti.append({"kod": kalem["kod"], "grup": kalem["grup"], "urun_id": u["id"], "urun": u["title"],
                      "marka": u.get("brand", ""), "gramaj": u.get("refinedVolumeOrWeight", ""),
                      "market_sayisi": len(marketler), "marketler": " ".join(sorted(marketler))})
        print(kalem["kod"], "->", u["title"], "|", u.get("refinedVolumeOrWeight"), "|", len(marketler), flush=True)
    with open(KOK / "config/urunler.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cikti[0]))
        w.writeheader()
        w.writerows(cikti)

if __name__ == "__main__":
    main()
