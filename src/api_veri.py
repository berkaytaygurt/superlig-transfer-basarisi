"""API-Football oyuncu verisini modele hazırlar.

oyuncu_sezon()  -> oyuncu x lig x sezon: toplamlar, 90 dk başına değerler, oranlar, takım gücü
gecisler()      -> s -> s+1 sezon çiftleri (ana lige göre), lig ve kulüp değişimi işaretli
kapsam()        -> hangi lig-sezonda detaylı istatistik var

Veri tuzakları ve çözümleri
- API sıfırı çoğu zaman boş (null) gönderiyor. Detaylı istatistiği olan lig-sezonlarda boş sayım = 0.
- Bazı lig-sezonlarda detaylı istatistik hiç yok (pas, ikili, şut...). Orada boşluk gerçekten "yok".
- Sezon sonunda takım değiştirenlerin istatistiği iki takımın altına kopyalanıyor: api_tablo ayıklıyor.
- Takvim yılıyla oynanan ligler (Brezilya, MLS, Japonya...) Avrupa sezonuyla hizalanıyor:
  takvim yılı y, Avrupa'nın (y-1)/y sezonundan hemen sonra gelen dönem sayılır -> donem = y - 1.
"""
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parents[1]
ISLENMIS = KOK / "veri" / "islenmis"

POZ = {"Attacker": "Hücum", "Forward": "Hücum", "Midfielder": "Orta saha", "Defender": "Defans", "Goalkeeper": "Kaleci"}
TAKVIM_LIGLERI = {71, 128, 253, 98, 292, 103, 113}
SAYIMLAR = ["gol", "asist", "sut", "isabetli_sut", "pas", "kilit_pas", "top_kapma", "blok", "araya_girme",
            "ikili", "ikili_kazanilan", "calim_deneme", "calim_basarili", "faul_yapilan", "faul_kazanilan",
            "sari", "kirmizi", "kurtaris", "yenilen"]
DETAY = ["pas", "ikili", "sut", "top_kapma"]   # bunlardan biri doluysa satırda detaylı veri var demektir


def oyuncu_sezon():
    t = pd.read_parquet(ISLENMIS / "api_oyuncu_sezon.parquet")
    t["pozisyon"] = t.pozisyon.map(POZ)
    t = t[t.pozisyon.notna() & (t.dk > 0)].copy()
    t["donem"] = np.where(t.lig.isin(TAKVIM_LIGLERI), t.sezon - 1, t.sezon)

    # 1) Lig-sezon detay bayrağı: 450+ dk oynayan saha oyuncularının %80'inden fazlasında detay dolu mu?
    s = t[(t.dk >= 450) & (t.pozisyon != "Kaleci")]
    detay = s.assign(d=s[DETAY].notna().any(axis=1)).groupby(["lig", "sezon"]).d.mean() > 0.8
    t["detay"] = t.set_index(["lig", "sezon"]).index.map(detay).fillna(False).astype(bool)

    # 2) Detaylı lig-sezonlarda boş sayım = 0. Gol ve asist her yerde boşsa 0.
    for k in SAYIMLAR:
        if k in ("gol", "asist", "sari", "kirmizi"):
            t[k] = t[k].fillna(0)
        elif k not in ("kurtaris", "yenilen"):
            t.loc[t.detay, k] = t.loc[t.detay, k].fillna(0)
            t.loc[~t.detay, k] = np.nan

    # 3) Takım gücü (oyuncu toplamlarından): maç başına gol ve pas, lig ortalamasına oranla
    tk = t.groupby(["lig", "sezon", "takim_id"]).agg(takim_gol=("gol", "sum"), takim_pas=("pas", "sum"),
                                                      takim_mac=("mac", "max"))
    tk["gol_mac"] = tk.takim_gol / tk.takim_mac
    tk["pas_mac"] = tk.takim_pas / tk.takim_mac
    ort = tk.groupby(["lig", "sezon"])[["gol_mac", "pas_mac"]].transform("mean")
    tk["takim_gol_goreli"] = (tk.gol_mac / ort.gol_mac).clip(0.3, 3)
    tk["takim_pas_goreli"] = (tk.pas_mac / ort.pas_mac).clip(0.3, 3)
    tk.loc[tk.takim_pas == 0, "takim_pas_goreli"] = np.nan
    t = t.join(tk[["takim_gol_goreli", "takim_pas_goreli"]], on=["lig", "sezon", "takim_id"])

    # 4) Aynı ligde sezon içinde kulüp değiştirenler: satırları topla
    t["_r"] = t.reyting * t.dk
    t["_tg"] = t.takim_gol_goreli * t.dk
    t["_tp"] = t.takim_pas_goreli * t.dk
    ilk = t.sort_values("dk", ascending=False).groupby(["api_id", "lig", "sezon"]).first()
    top = t.groupby(["api_id", "lig", "sezon"])[SAYIMLAR + ["dk", "mac", "ilk11", "_r", "_tg", "_tp"]].sum(min_count=1)
    o = ilk[["ad", "dogum", "uyruk", "pozisyon", "takim_id", "takim", "lig_ad", "donem", "detay", "takim_belirsiz"]].join(top)
    o["kulup_sayisi"] = t.groupby(["api_id", "lig", "sezon"]).size()
    o["reyting"] = o._r / o.dk.where(o._r.notna())
    o["takim_gol_goreli"] = o._tg / o.dk
    o["takim_pas_goreli"] = o._tp / o.dk
    o = o.drop(columns=["_r", "_tg", "_tp"]).reset_index()
    o["donem"] = o.donem.astype(int)
    o["yas"] = (pd.to_datetime(dict(year=o.donem, month=9, day=1)) - o.dogum).dt.days / 365.25

    # 5) 90 dakika başına ve oranlar
    for k in SAYIMLAR:
        o[f"{k}_90"] = o[k] / o.dk * 90
    o["ikili_oran"] = o.ikili_kazanilan / o.ikili.where(o.ikili > 0)
    o["calim_oran"] = o.calim_basarili / o.calim_deneme.where(o.calim_deneme > 0)
    o["isabetli_sut_oran"] = o.isabetli_sut / o.sut.where(o.sut > 0)
    o["ilk11_oran"] = o.ilk11 / o.mac.where(o.mac > 0)
    return o


def gecisler(o=None, min_once=900, min_sonra=450):
    """Ardışık iki dönemde oyuncunun ana ligi (en çok dakika). Kaleciler dahil; modelde ayrılır."""
    if o is None:
        o = oyuncu_sezon()
    ana = o.sort_values("dk", ascending=False).drop_duplicates(["api_id", "donem"])
    once = ana.add_suffix("_once").rename(columns={"api_id_once": "api_id", "donem_once": "donem"})
    sonra = ana.add_suffix("_sonra").rename(columns={"api_id_sonra": "api_id", "donem_sonra": "donem"})
    sonra["donem"] -= 1
    d = once.merge(sonra, on=["api_id", "donem"])
    d = d[(d.dk_once >= min_once) & (d.dk_sonra >= min_sonra) & d.yas_once.between(15, 45)]
    d["lig_degisti"] = d.lig_once != d.lig_sonra
    d["kulup_degisti"] = d.takim_id_once != d.takim_id_sonra
    d["iki_taraf_detayli"] = d.detay_once & d.detay_sonra
    return d.reset_index(drop=True)


def kapsam(o=None):
    if o is None:
        o = oyuncu_sezon()
    s = o[o.dk >= 450]
    k = s.groupby(["lig_ad", "sezon"]).agg(oyuncu=("api_id", "size"), detay=("detay", "first"),
                                            reyting_dolu=("reyting", lambda x: x.notna().mean()))
    return k.reset_index()


if __name__ == "__main__":
    o = oyuncu_sezon()
    o.to_parquet(ISLENMIS / "api_oyuncu_sezon_temiz.parquet", index=False)
    d = gecisler(o)
    d.to_parquet(ISLENMIS / "api_gecisler.parquet", index=False)
    print(f"oyuncu-sezon: {len(o)} | detaylı: {o.detay.mean():.0%} | geçiş: {len(d)} | lig değiştiren: {d.lig_degisti.sum()}"
          f" | iki tarafı detaylı lig değiştiren: {(d.lig_degisti & d.iki_taraf_detayli).sum()}"
          f" | Süper Lig'e gelen: {(d.lig_degisti & (d.lig_sonra == 203)).sum()}"
          f" (iki tarafı detaylı: {(d.lig_degisti & (d.lig_sonra == 203) & d.iki_taraf_detayli).sum()})")
