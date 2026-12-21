# Market Enflasyonu

Türkiye'deki zincir marketlerin (A101, BİM, Migros, CarrefourSA, ŞOK, Hakmar, Tarım Kredi) fiyatlarını
81 ilde her gün toplayıp market enflasyonu hesaplamak için.

Veri kaynağı: [marketfiyati.org.tr](https://marketfiyati.org.tr) (TÜBİTAK). Sitenin kendi arayüzünün
kullandığı servis, günde bir kez ve istekler arasında bekleyerek kullanılır.

## Dosyalar

| Yol | Ne işe yarar |
| --- | --- |
| `config/sepet.csv` | İzlenen 125 kalem: arama kelimesi, sitedeki kategori, hariç tutulacak kelimeler |
| `config/iller.csv` | 81 il merkezinin koordinatları |
| `config/subeler.csv` | Her ilde her marketten en yakın 2 sabit şube (869 şube) |
| `scripts/topla.py` | Günlük toplama, çıktı `data/gunluk/YYYY/YYYY-MM-DD-pN.csv.gz` |
| `scripts/gecmisi_indir.py` | Bir kerelik: son ~90 günün market bazında fiyat geçmişi |
| `scripts/subeleri_sec.py` | Şube listesini yeniden oluşturur (yılda bir veya şube kapanınca) |
| `.github/workflows/gunluk.yml` | Her gün 10:00'da (TSİ) 4 paralel işte toplama |

## Günlük veri sütunları

`tarih, plaka, il, kod, urun_id, urun, marka, gramaj, market, sube_id, fiyat, birim_fiyat, indirim, indeks_zamani`

Bir kalem (ör. `se01` domates) altında o ildeki şubelerde bulunan tüm uygun ürünler kaydedilir.
Enflasyon hesabında aynı `urun_id` + `sube_id` çiftinin fiyat değişimleri kullanılacak.

## Elle çalıştırma

```
python scripts/topla.py --iller 6,34,35      # yalnızca Ankara, İstanbul, İzmir
python scripts/topla.py --parca 1/4          # illerin ilk çeyreği
```
