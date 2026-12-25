"""Hoca dönemlerine API-Football'dan uyruk, yaş ve önceki iş bilgisi ekler.

Adımlar:
1. Transfermarkt kulüplerini API takımlarıyla eşleştirir (elle yazılmış tablo, eksikler aramayla).
2. Her takım için coachs?team=ID: o takımı çalıştırmış hocalar, uyrukları ve kariyerleri.
3. Her hoca dönemini, aynı takımın hoca listesinde soyadı tutan hocayla eşleştirir.
4. Önceki iş: kariyerde bu dönemden önce biten son iş. Takımın ülkesi ve milli takım olup olmadığı
   teams?id=ID ile bulunur.

Çalıştırma: python src/hoca_api.py -> veri/islenmis/hoca_donemleri_ek.parquet
"""
import re
import socket
import time
import urllib.error

import numpy as np
import pandas as pd

import api_football as af
from hoca import ISLENMIS, _ad_anahtari

# Transfermarkt kulüp id -> API takım id
TM_API = {
    524: 1008, 1506: 1000, 141: 645, 6890: 564, 3205: 1001, 820: 997, 825: 3572, 3216: 13382,
    449: 998, 19771: 995, 589: 1005, 20: 1003, 10484: 1004, 36: 611, 2381: 1002, 114: 549,
    2293: 607, 126: 1007, 2944: 780, 6: 3564, 11282: 996, 19789: 999, 1467: 994, 868: 1010,
    39722: 1009, 833: 3570, 2832: 3573, 7775: 3575, 6646: 3589, 11688: 3574, 3840: 3563,
    2375: 3566, 924: 3578, 24245: 3577, 3209: 3601, 152: 3603, 44006: 3583, 7160: 3588, 120: 7411,
}
ARANACAK = {2292: "Elazigspor", 2323: "Orduspor", 6894: "Erciyesspor", 20698: "Balikesirspor"}
BUYUK5_ULKE = {"England", "Spain", "Italy", "Germany", "France"}
# API'de uyruğu bulunamayan hocalar (elle, genel bilgi). Yarısına yakını yabancı; boş bırakmak kıyası bozar.
UYRUK_EL = {
    **dict.fromkeys(["İrfan Buz", "Mustafa Reşit Akçay", "Mustafa Er", "Hami Mandıralı", "Önder Karaveli",
                     "Sadi Tekelioğlu", "Hüseyin Çimşir", "Tahsin Tam", "Yusuf Şimşek", "Levent Acikgöz", "Cevat Güler",
                     "Nurullah Saglam", "Arda Turan", "Selçuk Şahin", "Orhan Ak", "Atila Gerin", "Önder Özen",
                     "Tayfur Havutçu"], "Türkiye"),
    **dict.fromkeys(["Michael Skibbe", "Christoph Daum", "Thorsten Fink"], "Germany"),
    **dict.fromkeys(["Roberto Carlos", "Claudio Taffarel"], "Brazil"),
    **dict.fromkeys(["Dick Advocaat", "Jan Olde Riekerink"], "Netherlands"),
    **dict.fromkeys(["Ole Gunnar Solskjaer", "Erling Moe"], "Norway"),
    "Jacky Bonnevay": "France", "Eddie Newton": "England", "Tony Popovic": "Australia",
    "Dan Petrescu": "Romania", "Radomir Djalovic": "Montenegro",
}


def iste(yol, **p):
    """Bağlantı koparsa bekleyip tekrar dener (önbellekteki cevaplar istek harcamaz)."""
    hata = None
    for bekle in (0, 5, 15, 30, 60, 120):
        time.sleep(bekle)
        try:
            v = af.iste(yol, **p)
            if v.get("errors"):          # kota ya da sınır hatası: boş cevap gibi geçmesin
                if "rateLimit" in v["errors"]:
                    hata = RuntimeError(str(v["errors"])); continue
                raise RuntimeError(f"API hatası ({yol} {p}): {v['errors']}")
            return v
        except (urllib.error.URLError, TimeoutError, ConnectionError, socket.gaierror, OSError) as e:
            hata = e
    raise hata


def takim_eslesmesi():
    es = dict(TM_API)
    for tm, ad in ARANACAK.items():
        r = [x for x in iste("/teams", search=ad)["response"] if str(x["team"].get("country")).startswith("T")
             and x["team"]["country"].lower() in ("turkey", "türkiye", "turkiye")]
        if r:
            es[tm] = r[0]["team"]["id"]
            print(f"  {ad} -> {r[0]['team']['name']} ({r[0]['team']['id']})")
    return es


def _aramalar(ad):
    """Soyadı için denenecek aramalar. API sadece ASCII kabul ediyor; 'Çalımbay' için 'mbay' gibi parça gerekir."""
    soyad, on = str(ad).split()[-1], str(ad).split()[0]
    parca = lambda x: max(re.findall(r"[A-Za-z]+", x), key=len, default="").lower()
    adaylar = [_ad_anahtari(soyad).replace("-", " "), parca(soyad), _ad_anahtari(on), parca(on)]
    return [x for x in dict.fromkeys(adaylar) if len(x) >= 4]      # API en az 4 karakter istiyor


def hocalar(api_takimlar, adlar):
    """Takım listelerinden ve soyadı aramasından gelen bütün hocalar + kariyerleri."""
    ham = {}
    for t in sorted(set(api_takimlar)):
        for c in iste("/coachs", team=t)["response"]:
            ham[c["id"]] = c
    for ad in sorted(set(adlar)):
        for q in _aramalar(ad):
            r = iste("/coachs", search=q)["response"]
            ham.update({c["id"]: c for c in r})
            if any(_ad_puani(ad, c) > 0 and c.get("nationality") for c in r):
                break
    kariyer = [dict(coach_id=c["id"], takim_id=k["team"]["id"], takim=k["team"]["name"],
                    baslangic=k.get("start"), bitis=k.get("end"))
               for c in ham.values() for k in c.get("career") or []]
    k = pd.DataFrame(kariyer).drop_duplicates()
    k["baslangic"] = pd.to_datetime(k.baslangic, errors="coerce")
    k["bitis"] = pd.to_datetime(k.bitis, errors="coerce")
    return ham, k


def _ad_puani(tm_ad, c):
    """0: aynı kişi değil. Soyadı tutmalı; ön ad ya tam ya da baş harfiyle tutmalı."""
    tm = _ad_anahtari(tm_ad).replace("-", " ").split()
    tam = _ad_anahtari(f"{c.get('firstname') or ''} {c.get('lastname') or ''}").replace("-", " ").split()
    kisa = _ad_anahtari(c.get("name") or "").replace("-", " ").split()
    if not tm or tm[-1] not in tam + kisa:
        return 0
    if len(tm) == 1 or tm[0] in tam + kisa:
        return 2
    return 1 if any(w.rstrip(".") == tm[0][0] for w in kisa[:1]) and not tam else 0


def hoca_eslestir(d, ham, k):
    """Hoca adı -> API kaydı. Aynı kişinin birden çok kaydı varsa uyruğu dolu ve kariyeri uzun olan seçilir."""
    kulup = k.groupby("coach_id").takim_id.agg(set)
    sonuc = {}
    for ad, takimlar in d.groupby("hoca").api_takim.agg(lambda x: set(x.dropna())).items():
        aday = [(bool(takimlar & kulup.get(i, set())), _ad_puani(ad, c), bool(c.get("nationality")),
                 len(c.get("career") or []), i) for i, c in ham.items() if _ad_puani(ad, c)]
        if aday:
            sonuc[ad] = max(aday)[-1]
    return d.hoca.map(sonuc)


def onceki_isler(d, k):
    onceki = []
    for _, r in d.iterrows():
        if pd.isna(r.coach_id):
            onceki.append((np.nan, np.nan, np.nan)); continue
        x = k[(k.coach_id == r.coach_id) & (k.baslangic < r.baslangic - pd.Timedelta(days=30))
              & ~((k.takim_id == r.api_takim) & (k.bitis.isna() | (k.bitis >= r.baslangic - pd.Timedelta(days=30))))]
        if x.empty:
            onceki.append((None, None, np.nan)); continue
        x = x.sort_values("baslangic").iloc[-1]
        ara = (r.baslangic - x.bitis).days if pd.notna(x.bitis) else np.nan
        onceki.append((x.takim_id, x.takim, ara))
    return pd.DataFrame(onceki, columns=["onceki_takim_id", "onceki_takim", "ara_gun"], index=d.index)


def takim_bilgisi(ids):
    """Önceki takımın ülkesi: önce elimizdeki oyuncu verisinden, yoksa API'den."""
    o = pd.read_parquet(ISLENMIS / "api_oyuncu_sezon_temiz.parquet", columns=["takim_id", "lig_ad"]).drop_duplicates("takim_id")
    bilinen = o.set_index("takim_id").lig_ad.str.split().str[0].map(
        {"Türkiye": "Turkey", "İngiltere": "England", "İspanya": "Spain", "İtalya": "Italy",
         "Almanya": "Germany", "Fransa": "France"}).fillna("Diğer").to_dict()
    satir = []
    for t in sorted({int(i) for i in ids if pd.notna(i)}):
        if t in bilinen:
            satir.append(dict(onceki_takim_id=t, ulke=bilinen[t], milli=False)); continue
        r = iste("/teams", id=t)["response"]
        if r:
            u = r[0]["team"].get("country")
            satir.append(dict(onceki_takim_id=t, ulke="Turkey" if u == "Türkiye" else u, milli=bool(r[0]["team"].get("national"))))
    return pd.DataFrame(satir)


def main():
    d = pd.read_parquet(ISLENMIS / "hoca_donemleri.parquet")
    es = takim_eslesmesi()
    d["api_takim"] = d.takim_id.map(es)
    kalici = d[~d.gecici]
    ham, k = hocalar(d.api_takim.dropna().astype(int), kalici.hoca)
    d["coach_id"] = hoca_eslestir(d, ham, k)
    d["uyruk"] = d.coach_id.map({i: c.get("nationality") for i, c in ham.items()}).replace("Turkey", "Türkiye")
    d["api_ad"] = d.coach_id.map({i: c.get("name") for i, c in ham.items()})
    d["uyruk"] = d.uyruk.fillna(d.hoca.map(UYRUK_EL))
    d["hoca_dogum"] = pd.to_datetime(d.coach_id.map({i: (c.get("birth") or {}).get("date") for i, c in ham.items()}),
                                     errors="coerce")
    d["yas"] = (d.baslangic - d.hoca_dogum).dt.days / 365.25
    d = d.join(onceki_isler(d, k))
    d = d.merge(takim_bilgisi(d.loc[~d.gecici, "onceki_takim_id"]), on="onceki_takim_id", how="left")
    # Önceki kulüp o işin bittiği sezonda Süper Lig'de miydi?
    m = pd.read_parquet(ISLENMIS / "hoca_maclar.parquet", columns=["takim_id", "sezon"]).drop_duplicates()
    superlig = set(zip(m.takim_id.map(es), m.sezon))
    bitis = d.baslangic - pd.to_timedelta(d.ara_gun.fillna(0).clip(lower=0), unit="D")
    sezon = bitis.dt.year - (bitis.dt.month < 7)
    ust = [(t, max(s, 2012)) in superlig for t, s in zip(d.onceki_takim_id, sezon)]
    d["onceki_is"] = np.select(
        [d.coach_id.isna() | d.hoca.isin(UYRUK_EL), d.onceki_takim.isna(), d.milli == True,
         (d.ulke == "Turkey") & np.array(ust), d.ulke == "Turkey", d.ulke.isin(BUYUK5_ULKE), d.ulke.notna()],
        ["bilinmiyor", "kayıtlı önceki işi yok", "milli takım", "Süper Lig", "Türkiye alt lig",
         "büyük 5 lig ülkesi", "diğer yabancı ülke"], "bilinmiyor")
    d["yabanci"] = np.where(d.uyruk.isna(), np.nan, (d.uyruk != "Türkiye").astype(float))
    d.to_parquet(ISLENMIS / "hoca_donemleri_ek.parquet", index=False)
    x = d[~d.gecici]
    print(f"Kalıcı dönem {len(x)}, uyruğu bulunan %{x.uyruk.notna().mean() * 100:.0f}; yabancı {int(x.yabanci.sum())}")
    print(x.onceki_is.value_counts().to_string())
    print("Uyruğu bulunamayan:", x[x.uyruk.isna()].hoca.value_counts().to_dict())


if __name__ == "__main__":
    main()
