"""Her il için her marketten en yakın N şubeyi seçip config/subeler.csv'ye yazar.
Yılda bir kez (veya şube kapanınca) çalıştırılır; liste sabit kalır ki her gün aynı mağazalar izlensin."""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mf

KOK = pathlib.Path(__file__).resolve().parent.parent
MARKET_BASINA = 2

def main():
    satirlar = []
    for il in csv.DictReader(open(KOK / "config/iller.csv", encoding="utf-8")):
        subeler = mf.yakin_subeler(float(il["lat"]), float(il["lon"]), 10)
        sayac = {}
        for s in sorted(subeler, key=lambda x: x.get("distance", 0)):
            m = s["marketName"]
            if sayac.get(m, 0) >= MARKET_BASINA:
                continue
            sayac[m] = sayac.get(m, 0) + 1
            satirlar.append({"plaka": il["plaka"], "il": il["il"], "market": m, "sube_id": s["id"],
                             "sube_adi": s.get("sellerName", ""), "mesafe_m": round(s.get("distance", 0))})
        print(il["il"], sayac, flush=True)
    with open(KOK / "config/subeler.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)
    print("toplam şube:", len(satirlar))

if __name__ == "__main__":
    main()
