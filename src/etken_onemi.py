"""Piyasa değeri işe yarıyor mu ve hangi etken ne kadar önemli? Geri testle ölçer.

Her test sezonu (2022-2026) için modeller sadece önceki sezonlarla eğitilir. Değerlendirme,
Süper Lig'e başka ligden gelen oyuncular üzerinde yapılır (istatistik çevirisi geri testiyle aynı).

Önem: o etken modelden çıkarılınca hata yüzde kaç artıyor. Tam model = seçili model + piyasa değeri.

Çalıştırma: python src/etken_onemi.py  -> veri/islenmis/etken_onemi.csv
"""
import numpy as np
import pandas as pd

import istatistik_cevirisi as ic
import piyasa_degeri as pd_

CIKTI = ic.ISLENMIS / "etken_onemi.csv"
SEZONLAR = range(2022, 2027)


def kur(istat, **kw):
    return ic.Ceviri(istat, lig_etkisi=istat in ic.LIG_ETKILI, **kw)


def main():
    d = pd_.gecislere_ekle(ic.veri())
    tr = d[(d.lig_sonra == ic.REFERANS) & (d.lig_once != ic.REFERANS) & d.sezon_sonra.isin(SEZONLAR)]
    print(f"Piyasa değeri olan geçiş: eğitim %{d.deger_mn.notna().mean() * 100:.0f}, "
          f"Süper Lig'e gelenler %{tr.deger_mn.notna().mean() * 100:.0f}", flush=True)

    varyantlar = {"secili": {}, "tam": {"piyasa": True}}
    for g in ic.GRUPLAR:
        if g != "piyasa":
            varyantlar[f"-{g}"] = {"piyasa": True, "cikar": (g,)}
    varyantlar["-piyasa"] = varyantlar["secili"]   # tam modelden piyasa çıkarılınca seçili model kalır

    hatalar = []   # (istat, varyant, sezon, mutlak hata dizisi)
    for s in ic.tum_istatistikler():
        for T in SEZONLAR:
            egit, test = d[d.sezon_sonra < T], tr[tr.sezon_sonra == T]
            if test.empty:
                continue
            ref = kur(s)
            y = ref.gercek(test).to_numpy(float)
            aynen = ref.onceki_ham(test).to_numpy(float)
            ok = np.isfinite(y) & np.isfinite(aynen)
            hatalar.append((s, "aynen", T, np.abs(aynen - y)[ok]))
            onbellek = {}
            for ad, kw in varyantlar.items():
                if s not in ic.LIG_ETKILI and ad == "-lig":
                    kw = varyantlar["tam"]           # lig katsayısı zaten yok
                anahtar = repr(sorted(kw.items()))
                if anahtar not in onbellek:
                    m = kur(s, **kw).fit(egit)
                    onbellek[anahtar] = np.abs(np.asarray(m.tahmin(test), float) - y)[ok]
                hatalar.append((s, ad, T, onbellek[anahtar]))
        print("bitti:", ic.gorunen_ad(s), flush=True)

    satir = []
    for (s, v), grup in pd.DataFrame(hatalar, columns=["istat", "varyant", "sezon", "h"]).groupby(["istat", "varyant"]):
        h = np.concatenate(grup.h.to_list())
        satir.append((ic.gorunen_ad(s), v, len(h), h.mean()))
    t = pd.DataFrame(satir, columns=["istatistik", "varyant", "n", "MAE"])
    t = t.pivot(index="istatistik", columns="varyant", values="MAE")
    t.to_csv(CIKTI, encoding="utf-8")
    print(t.round(4).to_string())


if __name__ == "__main__":
    main()
