"""API oyuncularını Transfermarkt oyuncularıyla eşleştirir, geçişlere piyasa değeri ekler.

Eşleştirme: doğum tarihi aynı olmalı. Aynı gün doğan adaylar arasından soyadı tutan seçilir;
soyadı tutmuyorsa uyruk tutan tek aday kabul edilir.
Piyasa değeri: yeni sezon başlamadan önceki (1 Temmuz) son Transfermarkt değeri. Bu değer
transfer kararı verilirken bilinen bilgidir; yeni sezonun performansını içermez.

Çalıştırma: python src/piyasa_degeri.py  -> veri/islenmis/api_tm_eslesme.parquet
"""
from pathlib import Path
import re
import unicodedata

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parents[1]
ISLENMIS = KOK / "veri" / "islenmis"
TABLOLAR = KOK / "veri" / "ham" / "tablolar"
ESLESME = ISLENMIS / "api_tm_eslesme.parquet"

_OZEL = str.maketrans({"ı": "i", "ø": "o", "ß": "ss", "æ": "ae", "œ": "oe", "đ": "d", "ł": "l", "þ": "th"})


def _norm(s):
    s = str(s).lower().translate(_OZEL)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z ]", " ", s).split()


def _soyad_kelimeleri(api_ad):
    """'V. Osimhen' -> ['osimhen']; baş harfler atılır."""
    return [k for k in _norm(re.sub(r"\b\w\.", " ", str(api_ad))) if len(k) > 2]


def eslestir():
    o = pd.read_parquet(ISLENMIS / "api_oyuncu_sezon_temiz.parquet", columns=["api_id", "ad", "dogum", "uyruk"])
    api = o.dropna(subset=["dogum"]).drop_duplicates("api_id")
    api = api.assign(dogum=pd.to_datetime(api.dogum, errors="coerce").dt.normalize()).dropna(subset=["dogum"])
    tm = pd.read_csv(TABLOLAR / "players.csv", usecols=["player_id", "name", "date_of_birth", "country_of_citizenship"])
    tm["dogum"] = pd.to_datetime(tm.date_of_birth, errors="coerce").dt.normalize()
    tm = tm.dropna(subset=["dogum"])

    a = api.merge(tm, on="dogum")
    a["ad_tutar"] = [bool(set(_soyad_kelimeleri(x)) & set(_norm(y))) for x, y in zip(a.ad, a.name)]
    a["uyruk_tutar"] = a.uyruk.fillna("").str.lower() == a.country_of_citizenship.fillna("").str.lower()
    a["puan"] = a.ad_tutar * 2 + a.uyruk_tutar
    a = a[a.ad_tutar | a.uyruk_tutar]
    # Uyruk tek başına yetiyorsa, o gün doğan ve uyruğu tutan tek aday olmalı
    tek = a[~a.ad_tutar].groupby("api_id").player_id.transform("size") == 1
    a = a[a.ad_tutar | tek.reindex(a.index, fill_value=False)]
    a = a.sort_values("puan", ascending=False).drop_duplicates("api_id")
    # Bir TM oyuncusu birden fazla API oyuncusuna gitmesin
    a = a.drop_duplicates("player_id", keep=False)
    return a[["api_id", "player_id", "ad", "name", "ad_tutar"]].reset_index(drop=True)


def gecislere_ekle(d):
    """Geçiş tablosuna 'deger_mn' (milyon €) ve 'tm_id' ekler. Değer yoksa NaN."""
    es = pd.read_parquet(ESLESME)[["api_id", "player_id"]].rename(columns={"player_id": "tm_id"})
    d = d.drop(columns=[c for c in ("tm_id", "deger_mn") if c in d]).merge(es, on="api_id", how="left")
    d["_tarih"] = pd.to_datetime(dict(year=d.sezon_sonra.astype(int), month=7, day=1))
    v = pd.read_csv(TABLOLAR / "player_valuations.csv", usecols=["player_id", "date", "market_value_in_eur"])
    v = v.rename(columns={"player_id": "tm_id"}).assign(date=lambda x: pd.to_datetime(x.date))
    v = v.dropna().sort_values("date")
    sol = d[d.tm_id.notna()].assign(tm_id=lambda x: x.tm_id.astype(int)).sort_values("_tarih")
    m = pd.merge_asof(sol.reset_index()[["index", "tm_id", "_tarih"]], v, left_on="_tarih", right_on="date",
                      by="tm_id", direction="backward", tolerance=pd.Timedelta(days=400))
    d["deger_mn"] = np.nan
    d.loc[m["index"], "deger_mn"] = (m.market_value_in_eur / 1e6).values
    return d.drop(columns="_tarih")


if __name__ == "__main__":
    es = eslestir()
    es.to_parquet(ESLESME, index=False)
    o = pd.read_parquet(ISLENMIS / "api_oyuncu_sezon_temiz.parquet", columns=["api_id"]).api_id.nunique()
    print(f"Eşleşen oyuncu: {len(es):,} / {o:,} (%{len(es) / o * 100:.0f}); soyadı tutan %{es.ad_tutar.mean() * 100:.0f}")
