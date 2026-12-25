"""Ligler arası katsayı tablosu: A liginde bir istatistik, B liginde neye denk gelir?

Her istatistik için lig katsayılı çeviri modeli kurulur (22 önemli lig, Süper Lig, Brezilya,
Arjantin, MLS). Modelde takım gücü, yaş ve pozisyon ayrıca var; katsayı, aynı oyuncunun benzer
güçteki bir takımda lig değiştirince ne kadar değiştiğini gösterir.

Okuma:
- Sayı (gol, pas, top kapma...): çarpan. A'da 90 dk'da 1,00 yapan, B'de 'deger' kadar yapar.
- Oran (ikili kazanma %, çalım başarısı %): ortalama oyuncu için yüzde puan farkı.
- Reyting: puan farkı.
'guvenilir' sütunu: geri testte lig katsayısının tahmini iyileştirdiği istatistikler. Diğerlerinde
lig farkı tutarsız; o istatistikler daha çok takımın oyun tarzına bağlı.

Çalıştırma: python src/lig_matrisi.py  -> veri/islenmis/lig_cifti_katsayilari.csv
"""
import pandas as pd

import istatistik_cevirisi as ic

CIKTI = ic.ISLENMIS / "lig_cifti_katsayilari.csv"


def hesapla():
    d = ic.veri(ligler=ic.LIG_ADLARI)
    parcalar = []
    for s in ic.tum_istatistikler():
        m = ic.Ceviri(s, lig_etkisi=True).fit(d)
        for hedef in m.ligler + [ic.REFERANS]:
            k = m.katsayilar(hedef=hedef).rename(columns={"lig": "kaynak_id", "ad": "kaynak"})
            k["hedef_id"], k["hedef"] = hedef, ic.LIG_ADLARI[hedef]
            k["istatistik"], k["tur"] = ic.gorunen_ad(s), m.tur
            k["guvenilir"] = s in ic.LIG_ETKILI
            parcalar.append(k)
        print("bitti:", ic.gorunen_ad(s), flush=True)
    t = pd.concat(parcalar, ignore_index=True)
    return t[["istatistik", "tur", "guvenilir", "kaynak", "hedef", "deger", "alt", "ust",
              "dogrudan_gecis", "kaynak_id", "hedef_id"]]


def cevir(deger, istatistik, kaynak, hedef, tablo=None):
    """Tek bir değeri A liginden B ligine çevirir. istatistik: görünen ad ('Gol', 'Reyting'...)."""
    t = pd.read_csv(CIKTI) if tablo is None else tablo
    r = t[(t.istatistik == istatistik) & (t.kaynak == kaynak) & (t.hedef == hedef)].iloc[0]
    if r.tur == "sayi":
        return deger * r.deger
    if r.tur == "oran":
        return deger + r.deger / 100   # yaklaşık: ortalama oyuncu için yüzde puan farkı
    return deger + r.deger


if __name__ == "__main__":
    t = hesapla()
    t.to_csv(CIKTI, index=False, encoding="utf-8")
    print(f"{len(t):,} satır -> {CIKTI}")
