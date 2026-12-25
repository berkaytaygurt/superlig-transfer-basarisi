"""Hoca analizinin tabloları. Önce src/hoca.py çalıştırılmalı.

Çalıştırma: python src/hoca_analiz.py
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from hoca import ISLENMIS


def agirlikli(g, by):
    return g.groupby(by).apply(lambda x: pd.Series({
        "donem": len(x), "mac": x.mac.sum(),
        "fark": np.average(x.fark, weights=x.mac), "puan": np.average(x.puan_ort, weights=x.mac)}),
        include_groups=False).round(2)


def degisim_etkisi(r, formul="sonra_fark ~ degisim + once_fark + mac_no", terim="degisim"):
    r = r.assign(degisim=r.degisim.astype(float))
    f = smf.ols(formul, r).fit(cov_type="cluster", cov_kwds={"groups": r.grup})
    alt, ust = f.conf_int().loc[terim]
    return pd.Series({"olay": int(r.degisim.sum()), "etki": f.params[terim], "alt": alt, "ust": ust}).round(3)


def pencere_testi(m, d):
    """Değişiklik etkisi farklı pencere uzunluklarıyla (5, 10, 15 maç) aynı mı?"""
    import hoca
    sonuc = {}
    for p in (5, 10, 15):
        hoca.PENCERE, hoca.EN_AZ = p, max(3, int(p * 0.6))
        o = hoca.degisim_olaylari(m, d)
        o["grup"] = o.takim_id.astype(str) + "_" + o.sezon.astype(str)
        sonuc[f"{p} maç"] = degisim_etkisi(o[o.degisim | o.kontrol])
    hoca.PENCERE, hoca.EN_AZ = 10, 6
    return pd.DataFrame(sonuc).T


def seviye_ve_tip(k):
    """Kalıcı hoca dönemleri: takım seviyesi x ligi bilme, sezon başı/ortası ayrı (maç sayısıyla ağırlıklı)."""
    x = k[k.ligi_biliyor.notna()].copy()
    x["ligi"] = np.where(x.ligi_biliyor == 1, "ligi bilen", "ligde yeni")
    x["zaman"] = np.where(x.sezon_ortasi, "sezon ortası", "sezon başı")
    return agirlikli(x, ["takim_grubu", "ligi"]), agirlikli(x, ["zaman", "takim_grubu"])


def en_iyi_hocalar(m, en_az_mac=60):
    """Hoca başına maç başı fark, az maçlı hocalar ortalamaya çekilerek (ampirik Bayes)."""
    h = m.dropna(subset=["fark"]).groupby("hoca_anahtar").agg(
        hoca=("hoca", "first"), mac=("fark", "size"), fark=("fark", "mean"), puan=("puan", "mean"),
        takimlar=("takim", lambda s: ", ".join(s.value_counts().index[:3])))
    hata_var = m.fark.var()
    gercek_var = max(np.average(h.fark ** 2, weights=h.mac) - hata_var * len(h) / h.mac.sum(), 1e-4)
    k = hata_var / gercek_var
    h["fark_duzeltilmis"] = h.fark * h.mac / (h.mac + k)
    print(f"Hocalar arası gerçek fark (std): {np.sqrt(gercek_var):.3f} puan/maç; çekme katsayısı k = {k:.0f} maç")
    return h[h.mac >= en_az_mac].sort_values("fark_duzeltilmis", ascending=False)


def main():
    m = pd.read_parquet(ISLENMIS / "hoca_maclar.parquet")
    d = pd.read_parquet(ISLENMIS / "hoca_donemleri.parquet")
    o = pd.read_parquet(ISLENMIS / "hoca_degisim_pencereleri.parquet")
    k = d[~d.gecici]

    print("== Hoca değişikliğinin etkisi (puan/maç, kontrol: aynı gidişte değiştirmeyenler) ==")
    o = o.merge(d[["takim_id", "baslangic", "ligi_biliyor", "gecici"]], left_on=["takim_id", "tarih"],
                right_on=["takim_id", "baslangic"], how="left")
    o["grup"] = o.takim_id.astype(str) + "_" + o.sezon.astype(str)
    o["seviye"] = np.select([o.kadro_sira <= 4, o.kadro_sira <= 10], ["kadro değeri ilk 4", "5-10. sıra"], "11. ve sonrası")
    r = o[o.degisim | o.kontrol]
    sonuc = {"hepsi": degisim_etkisi(r)}
    for s in ["kadro değeri ilk 4", "5-10. sıra", "11. ve sonrası"]:
        sonuc[s] = degisim_etkisi(r[r.seviye == s])
    sonuc["sezonun ilk yarısı"] = degisim_etkisi(r[r.mac_no <= 17])
    sonuc["sezonun ikinci yarısı"] = degisim_etkisi(r[r.mac_no > 17])
    tip = np.where(~r.degisim, "yok", np.where(r.gecici, "önce geçici hoca",
                   np.where(r.ligi_biliyor == 1, "ligi bilen", np.where(r.ligi_biliyor == 0, "ligde yeni", "bilinmiyor"))))
    r = r.assign(tip=tip)
    for t in ["ligi bilen", "ligde yeni", "önce geçici hoca"]:
        x = r[(r.tip == t) | (r.tip == "yok")]
        sonuc[f"gelen: {t}"] = degisim_etkisi(x)
    print(pd.DataFrame(sonuc).T.to_string())

    print("\n== Hoca dönemleri: maç başına puan - beklenen (kalıcı hocalar) ==")
    print(agirlikli(k[k.ligi_biliyor.notna()], ["sezon_ortasi", "ligi_biliyor"]))
    print(agirlikli(k, ["takim_grubu"]))

    print("\n== Görev süresine göre ==")
    m["sure"] = pd.cut(m.donem_mac_no, [0, 10, 20, 34, 68, 999], labels=["1-10", "11-20", "21-34", "35-68", "69+"])
    print(m.groupby("sure", observed=True).agg(mac=("fark", "size"), fark=("fark", "mean")).round(2))

    print("\n== Sezona önceki hocayla başlamak ==")
    m["sezon_mac_no"] = m.groupby(["takim_id", "sezon"]).cumcount() + 1
    ss = m.groupby(["takim_id", "sezon"]).agg(ilk=("hoca_anahtar", "first"), son=("hoca_anahtar", "last"),
                                               sezon_fark=("fark", "mean")).reset_index()
    ss = ss.sort_values(["takim_id", "sezon"])
    ss["onceki_son"] = ss.groupby("takim_id").son.shift()
    ss["onceki_fark"] = ss.groupby("takim_id").sezon_fark.shift()
    ss = ss[ss.groupby("takim_id").sezon.shift() == ss.sezon - 1]
    ss["devam"] = (ss.ilk == ss.onceki_son).astype(float)
    f = smf.ols("sezon_fark ~ devam + onceki_fark", ss).fit(cov_type="HC1")
    print(ss.groupby("devam").sezon_fark.agg(["size", "mean"]).round(2))
    print("devam etkisi (önceki sezona göre düzeltilmiş):", round(f.params.devam, 3), f.conf_int().loc["devam"].round(3).tolist())

    print("\n== Pencere uzunluğu testi ==")
    print(pencere_testi(m, d).to_string())

    print("\n== Takım seviyesi ve hoca tipi ==")
    a, b = seviye_ve_tip(k)
    print(a.to_string()); print(b.to_string())

    print("\n== En iyi hocalar (en az 60 Süper Lig maçı) ==")
    h = en_iyi_hocalar(m)
    h.to_csv(ISLENMIS / "hoca_siralamasi.csv", encoding="utf-8")
    pd.set_option("display.width", 200)
    print(h.head(12).round(3).to_string())
    print("...")
    print(h.tail(5).round(3).to_string())
    print(f"Listede {len(h)} hoca")


if __name__ == "__main__":
    main()
