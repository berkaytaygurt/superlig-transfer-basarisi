"""Hoca tipleri: yabancı/Türk, ligi bilen/yeni, önceki iş, yaş. Önce hoca.py ve hoca_api.py çalıştırılmalı.

Ölçü: maç başına puan - kadro değerine göre beklenen puan. İki farklı ölçümle bakılır:
- bütün dönem (maç sayısıyla ağırlıklı): iyi giden hoca uzun kaldığı için başarılıları öne çıkarır
- ilk 10 maç: hocanın ne kadar kaldığından bağımsız
Regresyonlarda takım seviyesi ve sezon başı/ortası sabit tutulur; hatalar hocaya göre kümelenir.

Çalıştırma: python src/hoca_tipleri.py
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from hoca import ISLENMIS


def veri():
    d = pd.read_parquet(ISLENMIS / "hoca_donemleri_ek.parquet")
    m = pd.read_parquet(ISLENMIS / "hoca_maclar.parquet")
    ilk = m[m.donem_mac_no <= 10].groupby("donem_id").fark.agg(["mean", "size"])
    d["ilk10"], d["ilk10_mac"] = d.donem_id.map(ilk["mean"]), d.donem_id.map(ilk["size"])
    d.loc[d.hoca == "Leonardo", ["onceki_is", "yas"]] = ["bilinmiyor", np.nan]
    k = d[~d.gecici].copy()
    k["orta"] = k.sezon_ortasi.astype(float)
    k["uyruk_tip"] = np.where(k.yabanci == 1, "yabancı", "Türk")
    k["lig_tip"] = k.ligi_biliyor.map({1.0: "ligi bilen", 0.0: "ligde yeni"})
    k["yas_grubu"] = pd.cut(k.yas, [0, 42, 50, 58, 99], labels=["42 altı", "42-50", "50-58", "58 üstü"]).astype(object)
    return d, k


def fark(k, terim, y="fark", ek=" + orta + C(takim_grubu)"):
    w = k.mac if y == "fark" else k.ilk10_mac
    f = smf.wls(f"{y} ~ {terim}{ek}", k, weights=w).fit(cov_type="cluster", cov_kwds={"groups": k.hoca_anahtar.astype("category").cat.codes})
    t = pd.concat([f.params, f.conf_int()], axis=1).set_axis(["etki", "alt", "ust"], axis=1)
    return t[~t.index.str.contains(r"^Intercept|^orta$|^C\(takim_grubu\)")].round(3)


def tablo(k, by):
    return k.groupby(by).apply(lambda x: pd.Series({
        "donem": len(x), "hoca": x.hoca_anahtar.nunique(), "ort_mac": x.mac.mean(),
        "puan": np.average(x.puan_ort, weights=x.mac), "fark": np.average(x.fark, weights=x.mac),
        "ilk10": np.average(x.ilk10, weights=x.ilk10_mac)}), include_groups=False).round(2)


def main():
    pd.set_option("display.width", 180)
    d, k = veri()
    print("== Yabancı / Türk =="); print(tablo(k, "uyruk_tip")); print(tablo(k, ["takim_grubu", "uyruk_tip"]))
    print("bütün dönem\n", fark(k, "yabanci")); print("ilk 10 maç\n", fark(k, "yabanci", "ilk10"))
    b = k[k.lig_tip.notna()]
    print("\n== Uyruk x ligi bilme =="); print(tablo(b, ["uyruk_tip", "lig_tip"]))
    print("\n== Ligi bilme etkisi, takım seviyesine göre (ek = sadece sezon ortası) ==")
    for g, x in b.groupby("takim_grubu"):
        print(g, fark(x, "ligi_biliyor", ek=" + orta").values.tolist(), "| ilk10", fark(x, "ligi_biliyor", "ilk10", " + orta").values.tolist())
    x = b[(b.takim_grubu == "büyük dörtlü") & (b.hoca != "Okan Buruk")]
    print("büyük dörtlü, Okan Buruk hariç", fark(x, "ligi_biliyor", ek=" + orta").values.tolist())
    x = b[b.takim_grubu == "büyük dörtlü"]
    print("büyük dörtlü, uyruk ve ligi bilme birlikte\n", fark(x, "ligi_biliyor + yabanci", ek=" + orta"))
    o = k[k.onceki_is != "bilinmiyor"]
    print("\n== Önceki iş =="); print(tablo(o, "onceki_is").sort_values("fark"))
    print(fark(o, "C(onceki_is, Treatment('Süper Lig'))").to_string())
    y = k[k.yas_grubu.notna()]
    print("\n== Yaş =="); print(tablo(y, "yas_grubu"))
    print(fark(y, "C(yas_grubu, Treatment('42-50'))").to_string())

    print("\n== Sezon ortası değişiklik: gelen hocanın uyruğuna göre ==")
    w = pd.read_parquet(ISLENMIS / "hoca_degisim_pencereleri.parquet")
    w = w.merge(d[["takim_id", "baslangic", "yabanci", "gecici"]], left_on=["takim_id", "tarih"],
                right_on=["takim_id", "baslangic"], how="left")
    w = w[w.degisim | w.kontrol]
    w["tip"] = np.select([~w.degisim, w.gecici.fillna(False).astype(bool), w.yabanci == 1], ["yok", "geçici", "yabancı"], "Türk")
    f = smf.ols("sonra_fark ~ C(tip, Treatment('yok')) + once_fark + mac_no", w).fit(
        cov_type="cluster", cov_kwds={"groups": w.groupby(["takim_id", "sezon"]).ngroup()})
    print(w.tip.value_counts().drop("yok").to_dict())
    print(pd.concat([f.params, f.conf_int()], axis=1).filter(like="tip", axis=0).round(3).to_string())


if __name__ == "__main__":
    main()
