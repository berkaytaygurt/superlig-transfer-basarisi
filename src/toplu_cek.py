"""Bütün ligler için oyuncu sezon istatistiklerini öncelik sırasıyla çeker.

- Önbellek sayesinde kaldığı yerden devam eder: aynı komutu her gün tekrar çalıştırmak yeter.
- Günlük kota bitince düzgünce durur (kota her gün 00:00 UTC = 03:00 TSİ'de yenilenir).
- İlerleme veri/ham/api_football_ilerleme.csv dosyasına yazılır.

Kullanım:  python src/toplu_cek.py            # çek
           python src/toplu_cek.py plan       # sadece ne çekileceğini ve tahmini istek sayısını göster
"""
from pathlib import Path
import csv
import json
import sys
import time
import urllib.error
import http.client

sys.path.insert(0, str(Path(__file__).resolve().parent))
import api_football as af

SEZONLAR = list(range(2026, 2014, -1))   # yeniden eskiye
# (öncelik, lig_id, açıklama)
LIGLER = [
    # 1 · Türkiye
    (1, 203, "Türkiye Süper Lig"), (1, 204, "Türkiye 1. Lig"), (1, 205, "Türkiye 2. Lig"),
    # 2 · Büyük 5 + ikinci ligleri, Süper Lig'in ana Avrupa koridorları
    (2, 39, "İngiltere Premier League"), (2, 40, "İngiltere Championship"),
    (2, 140, "İspanya La Liga"), (2, 141, "İspanya Segunda"),
    (2, 135, "İtalya Serie A"), (2, 136, "İtalya Serie B"),
    (2, 78, "Almanya Bundesliga"), (2, 79, "Almanya 2. Bundesliga"),
    (2, 61, "Fransa Ligue 1"), (2, 62, "Fransa Ligue 2"),
    (2, 88, "Hollanda Eredivisie"), (2, 144, "Belçika Pro League"), (2, 94, "Portekiz Primeira Liga"),
    (2, 218, "Avusturya Bundesliga"), (2, 207, "İsviçre Super League"), (2, 197, "Yunanistan Super League"),
    (2, 235, "Rusya Premier Liga"), (2, 333, "Ukrayna Premier Liga"), (2, 119, "Danimarka Superliga"),
    (2, 179, "İskoçya Premiership"),
    # 3 · Diğer kaynak ligler
    (3, 106, "Polonya Ekstraklasa"), (3, 345, "Çekya Liga"), (3, 286, "Sırbistan Super Liga"),
    (3, 210, "Hırvatistan HNL"), (3, 283, "Romanya Liga I"), (3, 103, "Norveç Eliteserien"),
    (3, 113, "İsveç Allsvenskan"), (3, 383, "İsrail Ligat Ha'al"), (3, 318, "Kıbrıs 1. Lig"),
    (3, 419, "Azerbaycan Premyer Liqa"), (3, 307, "Suudi Arabistan Pro League"), (3, 71, "Brezilya Serie A"),
    (3, 128, "Arjantin Liga Profesional"), (3, 253, "ABD MLS"), (3, 271, "Macaristan NB I"),
    (3, 172, "Bulgaristan First League"), (3, 332, "Slovakya Super Liga"), (3, 373, "Slovenya 1. SNL"),
    (3, 315, "Bosna Premijer Liga"), (3, 305, "Katar Stars League"), (3, 301, "BAE Pro League"),
    (3, 233, "Mısır Premier League"), (3, 200, "Fas Botola Pro"), (3, 98, "Japonya J1"),
    (3, 292, "Güney Kore K League 1"), (3, 89, "Hollanda Eerste Divisie"), (3, 145, "Belçika Challenger Pro"),
    (3, 95, "Portekiz Segunda Liga"), (3, 219, "Avusturya 2. Liga"), (3, 208, "İsviçre Challenge League"),
]
ILERLEME = af.KOK / "veri" / "ham" / "api_football_ilerleme.csv"


def is_listesi():
    """Kapsamda oyuncu verisi olan (lig, sezon) çiftleri, öncelik sırasıyla."""
    tum = {l["league"]["id"]: l for l in af.ligler()}
    isler = []
    for oncelik, lig, ad in LIGLER:
        l = tum.get(lig)
        acik = {s["year"] for s in l["seasons"] if s["coverage"].get("players")} if l else set()
        isler += [(oncelik, lig, ad, s) for s in SEZONLAR if s in acik]
    return sorted(isler, key=lambda x: (x[0], -x[3], LIGLER.index(next(t for t in LIGLER if t[1] == x[1]))))


def onbellekte_mi(lig, sezon):
    ilk = af._dosya("/players", {"league": lig, "season": sezon, "page": 1})
    if not ilk.exists():
        return False
    toplam = json.loads(ilk.read_text(encoding="utf-8"))["paging"]["total"]
    return all(af._dosya("/players", {"league": lig, "season": sezon, "page": p}).exists() for p in range(1, toplam + 1))


def yaz(satir):
    yeni = not ILERLEME.exists()
    with open(ILERLEME, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(["zaman", "lig", "ad", "sezon", "durum", "oyuncu", "sayfa", "kalan_kota"])
        w.writerow(satir)


def main():
    isler = is_listesi()
    bekleyen = [i for i in isler if not onbellekte_mi(i[1], i[3])]
    print(f"{len(isler)} lig-sezon, bekleyen {len(bekleyen)} (tahmini ~{len(bekleyen) * 33} istek)", flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "plan":
        return
    for oncelik, lig, ad, sezon in bekleyen:
        ag_bekleme = 0      # bu lig-sezonda ağ kopmasıyla geçen toplam süre (sn)
        ag_hata = 0         # üst üste ağ hatası sayısı
        deneme = 0
        while deneme < 3:
            try:
                s = af.oyuncular(lig, sezon)
                if s.get("errors"):
                    raise RuntimeError(str(s["errors"]))
                yaz([time.strftime("%H:%M:%S"), lig, ad, sezon, "tamam", len(s["response"]), s["sayfa"], af.kalan_kota])
                print(f"{time.strftime('%H:%M:%S')} {ad} {sezon}: {len(s['response'])} oyuncu, {s['sayfa']} sayfa · kalan {af.kalan_kota}", flush=True)
                break
            except RuntimeError as e:
                m = str(e)
                if "kota" in m.lower() or "request limit" in m.lower() or "'requests'" in m:
                    print("Günlük kota doldu, durduruluyor. Yarın aynı komutla devam eder.", flush=True)
                    yaz([time.strftime("%H:%M:%S"), lig, ad, sezon, "kota bitti", "", "", af.kalan_kota])
                    return
                if "ratelimit" in m.lower().replace(" ", "") or "too many" in m.lower():
                    time.sleep(60); deneme += 1; continue
                yaz([time.strftime("%H:%M:%S"), lig, ad, sezon, f"hata: {m[:150]}", "", "", af.kalan_kota])
                print(f"{ad} {sezon}: HATA {m[:150]}", flush=True)
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError,
                    http.client.HTTPException, json.JSONDecodeError) as e:
                # Bağlantı koptu: sonraki lige geçme, internet gelene kadar aynı yerde bekle
                if ag_bekleme >= 30 * 60:
                    print(f"Bağlantı 30 dakikadır yok, durduruluyor. Aynı komutla kaldığı yerden devam eder.", flush=True)
                    yaz([time.strftime("%H:%M:%S"), lig, ad, sezon, "ağ yok, durdu", "", "", af.kalan_kota])
                    return
                bekle = min(30 * 2 ** ag_hata, 300)   # 30 sn, 1 dk, 2 dk, 4 dk, sonra hep 5 dk
                print(f"{time.strftime('%H:%M:%S')} {ad} {sezon}: bağlantı yok ({str(e)[:60]}), {bekle} sn bekleniyor", flush=True)
                time.sleep(bekle)
                ag_bekleme += bekle
                ag_hata += 1
    print("Bitti.", flush=True)


if __name__ == "__main__":
    main()
