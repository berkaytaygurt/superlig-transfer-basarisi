"""Ligler arası katsayıların saklanmış sezonlarla testi.

Test sezonları: 2025/26 (tam sezon) ve 2026/27 (devam eden sezon, en az 450 dk). Her test sezonu için
modeller sadece önceki sezonlarla eğitilir; test sezonunu hiç görmez. Test kümesi: 26 lig arasında
lig değiştiren bütün oyuncular (sadece Süper Lig'e gelenler değil).

Karşılaştırılan tahminler:
- aynen:   oyuncu önceki sezondaki değerini aynen korur
- ligsiz:  model, lig katsayısı yok (takım gücü, yaş, pozisyon var)
- ligli:   model + lig katsayıları (bütün istatistiklerde)
- secili:  lig katsayısı sadece geri testte işe yarayan 5 istatistikte (şu an kullanılan model)
- poz_ayri: ligli model, her pozisyon için ayrı kurulmuş (katmanlı model denemesi)

Sonra hatalar katmanlara ayrılır: pozisyon, yaş, piyasa değeri, lig değişiminin yönü, kaynak lig grubu.

Çalıştırma: python src/lig_testi.py  -> veri/islenmis/lig_testi_hatalar.parquet
"""
import numpy as np
import pandas as pd

import istatistik_cevirisi as ic
import piyasa_degeri as pdg

CIKTI = ic.ISLENMIS / "lig_testi_hatalar.parquet"
TEST_SEZONLARI = (2025, 2026)
BUYUK5 = {39, 140, 135, 78, 61}
AVRUPA_DISI = set(ic.EK_LIGLER)


def lig_gucu(egit):
    """Reyting modelinin lig katsayıları: lige gelince reyting ne kadar değişir (Süper Lig = 0)."""
    m = ic.Ceviri("reyting", lig_etkisi=True).fit(egit)
    g = {L: m.params[f"lig_{L}"] for L in m.ligler}
    g[ic.REFERANS] = 0.0
    return g


def katmanlar(test, guc):
    k = pd.DataFrame(index=test.index)
    k["pozisyon"] = test.pozisyon
    k["yas"] = pd.cut(test.yas, [0, 23.5, 29.5, 99], labels=["23 ve altı", "24-29", "30 ve üstü"])
    k["piyasa_degeri"] = pd.cut(test.deger_mn, [0, 2, 10, 1e4], labels=["2 M€ altı", "2-10 M€", "10 M€ üstü"])
    k["piyasa_degeri"] = k.piyasa_degeri.cat.add_categories("bilinmiyor").fillna("bilinmiyor")
    fark = test.lig_sonra.map(guc) - test.lig_once.map(guc)   # + : reyting artar, yani daha kolay lige
    k["yon"] = np.select([fark < -0.04, fark > 0.04], ["daha güçlü lige", "daha zayıf lige"], "benzer seviyede")
    k["kaynak"] = np.select([test.lig_once.isin(BUYUK5), test.lig_once.isin(AVRUPA_DISI)],
                            ["büyük 5 lig", "Avrupa dışı"], "diğer Avrupa")
    k["hedef"] = np.where(test.lig_sonra == ic.REFERANS, "Süper Lig'e", "diğer liglere")
    return k


def main():
    d = pdg.gecislere_ekle(ic.veri(ligler=ic.LIG_ADLARI))
    satirlar, katman = [], []
    for T in TEST_SEZONLARI:
        egit = d[d.sezon_sonra < T]
        test = d[(d.sezon_sonra == T) & d.lig_degisti]
        guc = lig_gucu(egit)
        katman.append(katmanlar(test, guc).assign(sezon=T))
        print(f"Test {T}: eğitim {len(egit):,} geçiş, test {len(test):,} lig değiştiren oyuncu", flush=True)
        for s in ic.tum_istatistikler():
            ref = ic.Ceviri(s)
            y = ref.gercek(test).to_numpy(float)
            ok = np.isfinite(y) & np.isfinite(ref.onceki_ham(test).to_numpy(float))
            t = test[ok]
            tahmin = {"aynen": ref.onceki_ham(t).to_numpy(float)}
            ligsiz = ic.Ceviri(s, lig_etkisi=False).fit(egit)
            ligli = ic.Ceviri(s, lig_etkisi=True).fit(egit)
            tahmin["ligsiz"] = np.asarray(ligsiz.tahmin(t), float)
            tahmin["ligli"] = np.asarray(ligli.tahmin(t), float)
            tahmin["secili"] = tahmin["ligli"] if s in ic.LIG_ETKILI else tahmin["ligsiz"]
            p = np.full(len(t), np.nan)
            for poz in t.pozisyon.unique():
                m = ic.Ceviri(s, lig_etkisi=True, cikar=("pozisyon",)).fit(egit[egit.pozisyon == poz])
                sec = (t.pozisyon == poz).to_numpy()
                p[sec] = np.asarray(m.tahmin(t[sec]), float)
            tahmin["poz_ayri"] = p
            for v, tah in tahmin.items():
                satirlar.append(pd.DataFrame({"sezon": T, "istatistik": ic.gorunen_ad(s), "varyant": v,
                                              "satir": t.index, "hata": np.abs(tah - y[ok])}))
            print("  bitti:", ic.gorunen_ad(s), flush=True)
    h = pd.concat(satirlar, ignore_index=True)
    k = pd.concat(katman)
    k = k[~k.index.duplicated()]
    h = h.join(k.drop(columns="sezon"), on="satir")
    h.to_parquet(CIKTI, index=False)
    print(f"{len(h):,} satır -> {CIKTI}")


if __name__ == "__main__":
    main()
