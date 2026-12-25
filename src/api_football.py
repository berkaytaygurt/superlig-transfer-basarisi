"""API-Football (v3.football.api-sports.io) istemcisi.

- Anahtarı proje kökündeki .env dosyasından okur (API_FOOTBALL_KEY=...). Anahtar ekrana yazılmaz.
- Her cevabı veri/ham/api_football/ altına kaydeder. Aynı istek ikinci kez yapılmaz,
  yani yarıda kalan bir çekim kaldığı yerden devam eder ve kota boşa gitmez.
- Dakikalık sınıra takılmamak için istekler arasında bekler; günlük kota azalınca durur.

Kullanım:
    python src/api_football.py test          # hesap durumu + lig kapsamı + birkaç deneme isteği (~5 istek)
    python src/api_football.py ligler        # kapsanan ligleri ve oyuncu istatistiği bayraklarını listeler
    python src/api_football.py oyuncular 203 2024   # bir lig-sezonun tüm oyuncu istatistiklerini çeker
"""
from pathlib import Path
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request

KOK = Path(__file__).resolve().parents[1]
ONBELLEK = KOK / "veri" / "ham" / "api_football"
TABAN = "https://v3.football.api-sports.io"
BEKLEME_SN = 7          # ilk istekten sonra planın dakikalık sınırına göre kendini ayarlar
KOTA_YEDEGI = 3         # günlük kotanın bu kadarını hep boş bırak

_son_istek = 0.0
kalan_kota = None


def anahtar():
    env = KOK / ".env"
    if env.exists():
        for satir in env.read_text(encoding="utf-8").splitlines():
            if satir.startswith("API_FOOTBALL_KEY="):
                deger = satir.split("=", 1)[1].strip()
                if deger:
                    return deger
    sys.exit(".env dosyasında API_FOOTBALL_KEY boş. Anahtarı panelden kopyalayıp yapıştır.")


def _dosya(yol, parametre):
    ad = yol.strip("/").replace("/", "_")
    if parametre:
        ad += "__" + "_".join(f"{k}-{v}" for k, v in sorted(parametre.items()))
    if len(ad) > 120:
        ad = ad[:80] + "_" + hashlib.md5(ad.encode()).hexdigest()[:10]
    return ONBELLEK / f"{ad}.json"


def iste(yol, **parametre):
    """Önbellekte varsa oradan, yoksa API'den. Cevabın tamamını (dict) döner."""
    global _son_istek, kalan_kota, BEKLEME_SN
    dosya = _dosya(yol, parametre)
    if dosya.exists():
        return json.loads(dosya.read_text(encoding="utf-8"))
    if kalan_kota is not None and kalan_kota <= KOTA_YEDEGI:
        raise RuntimeError(f"Günlük kota bitti (kalan {kalan_kota}). Yarın kaldığı yerden devam eder.")
    bekle = BEKLEME_SN - (time.time() - _son_istek)
    if bekle > 0:
        time.sleep(bekle)
    url = TABAN + yol + ("?" + urllib.parse.urlencode(parametre) if parametre else "")
    istek = urllib.request.Request(url, headers={"x-apisports-key": anahtar()})
    with urllib.request.urlopen(istek, timeout=60) as r:
        veri = json.loads(r.read())
        k = r.headers.get("x-ratelimit-requests-remaining")
        kalan_kota = int(k) if k and k.isdigit() else kalan_kota
        dakika_siniri = r.headers.get("X-RateLimit-Limit")
        if dakika_siniri and dakika_siniri.isdigit():   # planın dakikalık sınırına göre bekleme süresi
            BEKLEME_SN = 60 / int(dakika_siniri) * 1.15
    _son_istek = time.time()
    hata = veri.get("errors")
    if hata:  # hata cevaplarını kaydetme ki sonra tekrar denenebilsin
        return veri
    dosya.parent.mkdir(parents=True, exist_ok=True)
    dosya.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
    return veri


def ligler():
    """Tüm ligler ve her sezonun kapsam bayrakları (tek istek)."""
    return iste("/leagues")["response"]


def oyuncular(lig, sezon, en_fazla_sayfa=None):
    """Bir lig-sezondaki tüm oyuncuların sezon istatistikleri (sayfa başına 20 oyuncu)."""
    ilk = iste("/players", league=lig, season=sezon, page=1)
    if ilk.get("errors"):
        return ilk
    toplam = ilk["paging"]["total"]
    if en_fazla_sayfa:
        toplam = min(toplam, en_fazla_sayfa)
    cevap = list(ilk["response"])
    for sayfa in range(2, toplam + 1):
        v = iste("/players", league=lig, season=sezon, page=sayfa)
        if v.get("errors"):   # plan sınırı, kota vb.: sessizce devam etme, dur
            raise RuntimeError(f"lig {lig} sezon {sezon} sayfa {sayfa}: {v['errors']}")
        cevap += v["response"]
    return {"response": cevap, "sayfa": toplam}


def _test():
    durum = iste("/status")
    hesap = durum.get("response", {})
    if isinstance(hesap, dict):
        abon = hesap.get("subscription", {})
        istek = hesap.get("requests", {})
        print(f"Plan: {abon.get('plan')} · bitiş: {abon.get('end')} · bugün kullanılan: {istek.get('current')}/{istek.get('limit_day')}")
    else:
        print("Durum:", durum.get("errors"))

    hedef = [("Turkey", "Süper Lig"), ("Turkey", "1. Lig"), ("England", "Premier League"), ("England", "Championship"),
             ("Germany", "Bundesliga"), ("Germany", "2. Bundesliga"), ("Netherlands", "Eredivisie"),
             ("Belgium", "Jupiler Pro League"), ("Portugal", "Primeira Liga"), ("France", "Ligue 1"),
             ("Spain", "La Liga"), ("Italy", "Serie A"), ("Austria", "Bundesliga"), ("Switzerland", "Super League"),
             ("Poland", "Ekstraklasa"), ("Saudi-Arabia", "Pro League"), ("Brazil", "Serie A")]
    tum = ligler()
    print(f"\nToplam lig/kupa: {len(tum)}")
    print(f"{'ülke':<13}{'lig':<20}{'id':>5}  oyuncu istatistiği olan sezonlar")
    for ulke, ad in hedef:
        bul = [l for l in tum if l["country"]["name"] == ulke and l["league"]["name"] == ad]
        if not bul:
            print(f"{ulke:<13}{ad:<20}{'?':>5}  bulunamadı")
            continue
        l = bul[0]
        sezonlar = [s["year"] for s in l["seasons"] if s["coverage"].get("players") and
                    s["coverage"]["fixtures"].get("statistics_players")]
        print(f"{ulke:<13}{ad:<20}{l['league']['id']:>5}  {sezonlar}")

    print("\nÜcretsiz planın sezon erişimi (Süper Lig, sayfa 1):")
    for sezon in (2021, 2024, 2025, 2026):
        v = iste("/players", league=203, season=sezon, page=1)
        if v.get("errors"):
            print(f"  {sezon}: ERİŞİM YOK -> {v['errors']}")
        else:
            print(f"  {sezon}: erişim var, {v['paging']['total']} sayfa (~{v['paging']['total'] * 20} oyuncu)")
            if sezon == 2024 and v["response"]:
                o = max(v["response"], key=lambda x: (x["statistics"][0]["games"].get("minutes") or 0))
                print("  Örnek oyuncu:", o["player"]["name"], json.dumps(o["statistics"][0], ensure_ascii=False)[:900])
    print(f"\nKalan günlük kota: {kalan_kota}")


if __name__ == "__main__":
    komut = sys.argv[1] if len(sys.argv) > 1 else "test"
    if komut == "test":
        _test()
    elif komut == "ligler":
        for l in ligler():
            print(l["league"]["id"], l["country"]["name"], "|", l["league"]["name"])
    elif komut == "oyuncular":
        sonuc = oyuncular(int(sys.argv[2]), int(sys.argv[3]))
        print(sonuc.get("errors") or f"{len(sonuc['response'])} oyuncu, {sonuc['sayfa']} sayfa · kalan kota {kalan_kota}")
