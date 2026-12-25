"""API-Football önbelleğindeki /players cevaplarını düz bir oyuncu-sezon tablosuna çevirir.

Her satır: bir oyuncunun bir lig-sezonda bir takımdaki istatistikleri.
"""
from pathlib import Path
import json
import re

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parents[1]
ONBELLEK = KOK / "veri" / "ham" / "api_football"


def _sayi(x):
    try:
        return float(x) if x is not None else np.nan
    except (TypeError, ValueError):
        return np.nan


def oyuncu_tablosu(lig, sezon):
    satirlar = []
    desen = re.compile(rf"^players__league-{lig}_page-(\d+)_season-{sezon}\.json$")
    for dosya in sorted(ONBELLEK.glob(f"players__league-{lig}_page-*_season-{sezon}.json")):
        if not desen.match(dosya.name):
            continue
        for kayit in json.loads(dosya.read_text(encoding="utf-8"))["response"]:
            p = kayit["player"]
            for s in kayit["statistics"]:
                if s["league"]["id"] != lig:
                    continue
                g, sh, go, pa = s["games"], s["shots"], s["goals"], s["passes"]
                ta, du, dr, fo, ca = s["tackles"], s["duels"], s["dribbles"], s["fouls"], s["cards"]
                satirlar.append({
                    "api_id": p["id"], "ad": p["name"], "isim": p.get("firstname"), "soyisim": p.get("lastname"),
                    "dogum": p.get("birth", {}).get("date"), "uyruk": p.get("nationality"),
                    "takim_id": s["team"]["id"], "takim": s["team"]["name"], "lig": lig, "sezon": sezon,
                    "pozisyon": g.get("position"), "mac": _sayi(g.get("appearences")), "ilk11": _sayi(g.get("lineups")),
                    "dk": _sayi(g.get("minutes")), "reyting": _sayi(g.get("rating")), "kaptan": g.get("captain"),
                    "sut": _sayi(sh.get("total")), "isabetli_sut": _sayi(sh.get("on")),
                    "gol": _sayi(go.get("total")), "asist": _sayi(go.get("assists")),
                    "yenilen": _sayi(go.get("conceded")), "kurtaris": _sayi(go.get("saves")),
                    "pas": _sayi(pa.get("total")), "kilit_pas": _sayi(pa.get("key")), "pas_isabet_ham": _sayi(pa.get("accuracy")),
                    "top_kapma": _sayi(ta.get("total")), "blok": _sayi(ta.get("blocks")), "araya_girme": _sayi(ta.get("interceptions")),
                    "ikili": _sayi(du.get("total")), "ikili_kazanilan": _sayi(du.get("won")),
                    "calim_deneme": _sayi(dr.get("attempts")), "calim_basarili": _sayi(dr.get("success")),
                    "calim_yenen": _sayi(dr.get("past")),
                    "faul_yapilan": _sayi(fo.get("committed")), "faul_kazanilan": _sayi(fo.get("drawn")),
                    "sari": _sayi(ca.get("yellow")), "kirmizi": _sayi(ca.get("red")),
                })
    d = pd.DataFrame(satirlar)
    if len(d):
        d["dogum"] = pd.to_datetime(d.dogum, errors="coerce")
        d = kopyalari_ayikla(d)
    return d


def kopyalari_ayikla(d):
    """API, sezon sonunda takım değiştiren oyuncunun sezon istatistiğini hem eski hem yeni
    takımının altına aynen kopyalıyor (ör. Uğurcan Çakır 2024/25: Trabzonspor ve Galatasaray).
    Aynı oyuncu-lig-sezonda istatistikleri birebir aynı olan satırlardan birini tutar ve
    hangi takımın doğru olduğu belli olmadığı için `takim_belirsiz` ile işaretler.
    Doğru takım sonra Transfermarkt'taki kulüple seçilebilir (aday takımlar: `aday_takimlar`)."""
    # Maç sayısı kopyalarda bazen farklı yazılıyor, o yüzden imzaya girmiyor
    imza = ["api_id", "lig", "sezon", "dk", "gol", "asist", "pas", "ikili", "reyting"]
    grup = d.groupby(imza, dropna=False)
    d = d.assign(aday_takimlar=grup.takim.transform(lambda s: " | ".join(s.fillna("?").astype(str))),
                 takim_belirsiz=grup.takim.transform("size") > 1)
    return d.drop_duplicates(imza).reset_index(drop=True)
