"""Aday karşılaştırma radarı.

Adımlar:
1. Adayın önceki sezon istatistiklerini istatistik_cevirisi modelleriyle Süper Lig ölçeğine çevir
   (hedef kulübün gücü ve oyun tarzı dahil).
2. Her çevrilmiş değeri, Süper Lig'de aynı pozisyondaki oyuncuların (2023/24-2025/26, en az 900 dk)
   dağılımına göre yüzdeliğe çevir.
3. İki ya da üç adayı aynı radarda çiz.

Not: Çevrilmiş değerler "beklenen" değerlerdir; ortalamaya dönüş içerdikleri için uç değerler
biraz ortaya çekilir. Radar bu yüzden uçları gerçekte olduğundan daha az uç gösterir.
"""
from functools import lru_cache
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import istatistik_cevirisi as ic

KOK = Path(__file__).resolve().parents[1]
ISLENMIS = KOK / "veri" / "islenmis"
SUPER_LIG = 203

# Pozisyona göre radar eksenleri (istatistik, yüksek mi iyi?)
EKSENLER = {
    "Hücum": ["gol", "asist", "sut", "isabetli_sut", "kilit_pas", "calim_basarili", "calim_oran",
              "faul_kazanilan", "ikili_kazanilan", "ikili_oran", "pas", "reyting"],
    "Orta saha": ["gol", "asist", "sut", "kilit_pas", "pas", "calim_basarili", "ikili_kazanilan",
                  "ikili_oran", "top_kapma", "araya_girme", "faul_kazanilan", "reyting"],
    "Defans": ["top_kapma", "araya_girme", "blok", "ikili_kazanilan", "ikili_oran", "pas", "kilit_pas",
               "calim_basarili", "gol", "asist", "faul_yapilan", "reyting"],
}
TERS = {"faul_yapilan"}   # düşük olan iyi: yüzdelik ters çevrilir
RENKLER = ["#257de0", "#f47230", "#00b894"]   # kategorik sıra 1-3 (doğrulanmış palet)
METIN, IKINCIL, IZGARA = "#191919", "#666666", "#d9d9d9"


@lru_cache(maxsize=1)
def oyuncular():
    return pd.read_parquet(ISLENMIS / "api_oyuncu_sezon_temiz.parquet")


@lru_cache(maxsize=1)
def modeller():
    return ic.hepsini_kur()


def oyuncu_bul(ad, donem=None, takim=None):
    """İsimle (ve istenirse dönem/takımla) oyuncunun ana lig sezonunu bulur."""
    o = oyuncular()
    s = o[o.ad.str.contains(ad, case=False, regex=False)]
    if takim:
        s = s[s.takim.str.contains(takim, case=False, regex=False)]
    if donem is not None:
        s = s[s.donem == donem]
    if s.empty:
        raise ValueError(f"Bulunamadı: {ad}")
    return s.sort_values(["donem", "dk"], ascending=False).iloc[0]


def takim_gucu(takim, sezon=None):
    """Süper Lig kulübünün göreli hücum gücü ve pas hacmi (son sezon ya da verilen sezon)."""
    o = oyuncular()
    s = o[(o.lig == SUPER_LIG) & o.takim.str.contains(takim, case=False, regex=False)]
    sezon = sezon or s.sezon.max()
    s = s[s.sezon == sezon]
    w = s.dk
    return float(np.average(s.takim_gol_goreli, weights=w)), float(np.average(s.takim_pas_goreli, weights=w))


def _model_girdisi(satir, hedef_gol, hedef_pas):
    r = {f"{k}_once": satir[k] for k in ic.SAYI}
    r.update({"ikili_once": satir.ikili, "calim_deneme_once": satir.calim_deneme,
              "dk_once": satir.dk, "yas": satir.yas, "pozisyon": satir.pozisyon, "kulup_degisti": True,
              "lig_once": satir.lig, "lig_sonra": SUPER_LIG, "reyting_once": satir.reyting,
              "takim_gol_goreli_once": satir.takim_gol_goreli, "takim_pas_goreli_once": satir.takim_pas_goreli,
              "takim_gol_goreli_sonra": hedef_gol, "takim_pas_goreli_sonra": hedef_pas, "dk_sonra": 90.0})
    return pd.DataFrame([r])


def cevir(satir, hedef_gol=1.0, hedef_pas=1.0):
    """Adayın Süper Lig'de beklenen istatistikleri (sayılar 90 dk başına, oranlar 0-1, reyting puan)."""
    girdi = _model_girdisi(satir, hedef_gol, hedef_pas)
    return pd.Series({s: float(m.tahmin(girdi)[0]) for s, m in modeller().items()})


def kendi_liginde(satir):
    """Aynı istatistiklerin adayın kendi ligindeki ham değerleri."""
    d = {s: satir[f"{s}_90"] for s in ic.SAYI}
    d.update({"ikili_oran": satir.ikili_oran, "calim_oran": satir.calim_oran, "reyting": satir.reyting})
    return pd.Series(d)


@lru_cache(maxsize=4)
def referans(pozisyon, sezonlar=(2023, 2024, 2025), min_dk=900):
    """Süper Lig'de aynı pozisyondaki oyuncuların gerçek değerleri."""
    o = oyuncular()
    r = o[(o.lig == SUPER_LIG) & o.sezon.isin(sezonlar) & (o.dk >= min_dk) & (o.pozisyon == pozisyon) & o.detay]
    d = {s: r[f"{s}_90"] for s in ic.SAYI}
    d.update({"ikili_oran": r.ikili_oran, "calim_oran": r.calim_oran, "reyting": r.reyting})
    return pd.DataFrame(d)


def yuzdelik(degerler, pozisyon):
    ref = referans(pozisyon)
    out = {}
    for s, v in degerler.items():
        x = ref[s].dropna()
        p = (x < v).mean() * 100 + (x == v).mean() * 50
        out[s] = 100 - p if s in TERS else p
    return pd.Series(out)


def karsilastir(adaylar, hedef_takim=None):
    """adaylar: {etiket: oyuncu satırı}. Döner: (tablo, yüzdelikler)."""
    hg, hp = takim_gucu(hedef_takim) if hedef_takim else (1.0, 1.0)
    tablo, yuzde = {}, {}
    for etiket, satir in adaylar.items():
        c = cevir(satir, hg, hp)
        tablo[(etiket, "kendi liginde")] = kendi_liginde(satir)
        tablo[(etiket, "Süper Lig beklenen")] = c
        yuzde[etiket] = yuzdelik(c, satir.pozisyon)
    tablo = pd.DataFrame(tablo)
    tablo.index = [ic.gorunen_ad(s) for s in tablo.index]
    return tablo, pd.DataFrame(yuzde)


def radar_ciz(yuzdeler, pozisyon, baslik, dosya=None, alt_baslik=None):
    eksen = EKSENLER[pozisyon]
    etiketler = [ic.gorunen_ad(s) + (" (az iyi)" if s in TERS else "") for s in eksen]
    acilar = np.linspace(0, 2 * np.pi, len(eksen), endpoint=False)
    fig, ax = plt.subplots(figsize=(7.4, 7.4), subplot_kw={"polar": True})
    ax.set_theta_offset(np.pi / 2); ax.set_theta_direction(-1)
    ax.set_ylim(0, 100); ax.set_yticks([25, 50, 75]); ax.set_yticklabels(["25", "50", "75"], color=IKINCIL, fontsize=8)
    ax.set_xticks(acilar); ax.set_xticklabels([])
    for a, e in zip(acilar, etiketler):   # etiketleri çemberin dışına, açıya göre hizalı yaz
        x = np.sin(a)
        ha = "center" if abs(x) < 0.15 else ("left" if x > 0 else "right")
        ax.text(a, 113, e, ha=ha, va="center", fontsize=9, color=METIN)
    ax.grid(color=IZGARA, linewidth=0.8); ax.spines["polar"].set_color(IZGARA)
    for (etiket, seri), renk in zip(yuzdeler.items(), RENKLER):
        v = seri.reindex(eksen).values
        v = np.append(v, v[0]); a = np.append(acilar, acilar[0])
        ax.plot(a, v, color=renk, linewidth=2, label=etiket)
        ax.fill(a, v, color=renk, alpha=0.12)
        ax.scatter(acilar, v[:-1], color=renk, s=28, zorder=3, edgecolors="white", linewidths=1.2)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=len(yuzdeler), frameon=False, fontsize=9)
    fig.suptitle(baslik, x=0.02, ha="left", fontsize=11, color=METIN, y=0.98)
    if alt_baslik:
        fig.text(0.02, 0.935, alt_baslik, ha="left", fontsize=8.5, color=IKINCIL)
    plt.tight_layout(rect=(0, 0, 1, 0.93))
    if dosya:
        fig.savefig(dosya, dpi=150, bbox_inches="tight")
    return fig
