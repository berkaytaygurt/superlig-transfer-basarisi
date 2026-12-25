"""notebooks/03_lig_ceviri_modeli.ipynb dosyasını baştan yazar."""
import sys
from pathlib import Path
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# 03 · Lig çeviri modeli

Soru: Bir oyuncunun A ligindeki gol + asist üretimi, Süper Lig'de ne olur?

Model `src/lig_cevirisi.py` içinde. Oyuncu-sezon çiftlerinden (s → s+1) öğreniyor. Hem lig değiştirenleri hem aynı ligde kalanları kullanıyor: kalanlar, önceki üretimin ne kadarının sürdüğünü ve yaş etkisini öğretiyor; lig değiştirenler ise ligler arasındaki farkı öğretiyor. Her ligin tek bir katsayısı var ve Süper Lig referans. Böylece doğrudan transfer olmayan iki lig bile ara ligler üzerinden karşılaştırılabiliyor.

Hedef: sonraki sezondaki lig gol + asist sayısı (Poisson regresyonu, dakika ofset). Özellikler: önceki sezonun 90 dakikada gol + asisti, dakika, yaş, pozisyon, kulüp değişimi, eski ve yeni takımın göreli hücum gücü (maç başına golü / lig ortalaması), lig katsayıları. Standart hatalar oyuncuya göre kümelenmiş.
""")

code("""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import spearmanr
warnings.filterwarnings("ignore", category=UserWarning)

KOK = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(KOK / "src"))
import lig_cevirisi as lc

yol = KOK / "veri" / "islenmis" / "sezon_gecisleri.parquet"
d = pd.read_parquet(yol) if yol.exists() else lc.gecis_tablosu()
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)

MAVI, TURUNCU, METIN, IKINCIL, IZGARA = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"figure.dpi": 110, "axes.edgecolor": IZGARA, "xtick.color": IKINCIL, "ytick.color": IKINCIL,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 10, "axes.axisbelow": True})

print(f"Sezon çifti: {len(d)}  |  lig değiştiren: {d.lig_degisti.sum()}  |  Süper Lig'e gelen: {(d.lig_degisti & (d.lig_sonra == 'TR1')).sum()}"
      f"  |  Süper Lig'den giden: {(d.lig_degisti & (d.lig_once == 'TR1')).sum()}")
print(f"Lig: {d.lig_once.nunique()}  |  farklı lig çifti: {d[d.lig_degisti].groupby(['lig_once', 'lig_sonra']).ngroups}"
      f"  |  sezonlar: {d.sezon_sonra.min()}–{d.sezon_sonra.max()}  |  kaleciler hariç")
""")

md("""
## 1. Lig katsayıları

Katsayı, aynı oyuncunun o ligden Süper Lig'e geçince gol + asist üretiminin kaç katına çıktığını gösteriyor. 1'den büyükse Süper Lig'de daha çok üretiyor, yani lig Süper Lig'den daha zor.

İki versiyon var. **Takım gücü hesaba katılmadan** olan versiyon ham çevrim: gerçek transferlerde ortalama ne oluyor? **Aynı göreli takım gücünde** olan versiyon ise şunu soruyor: orta sıra takımdan orta sıra takıma geçen biri için lig farkı ne? İki versiyon arasındaki fark büyük; çünkü büyük liglerden gelenler genelde zayıf takımdan Süper Lig'in güçlü takımına geçiyor.
""")

code("""
m_ham = lc.CeviriModeli(takim_gucu=False).fit(d)
m = lc.CeviriModeli(takim_gucu=True).fit(d)
k = m.katsayilar().set_index("lig")
k_ham = m_ham.katsayilar().set_index("lig")
tablo = pd.DataFrame({"lig": k.ad,
    "ham_katsayi": k_ham.katsayi, "ham_alt": k_ham.alt, "ham_ust": k_ham.ust,
    "ayni_takim_gucunde": k.katsayi, "alt": k.alt, "ust": k.ust,
    "dogrudan_TR1_gecis": k.dogrudan_gecis, "ligin_tum_gecisleri": k.lig_gecis_toplam}).sort_values("ham_katsayi")

fig, ax = plt.subplots(figsize=(7.8, 5))
y = np.arange(len(tablo))
for kay, renk, kol, a, u, isim in [(-.14, MAVI, "ham_katsayi", "ham_alt", "ham_ust", "Takım gücü hesaba katılmadan"),
                                    (.14, TURUNCU, "ayni_takim_gucunde", "alt", "ust", "Aynı göreli takım gücünde")]:
    ax.hlines(y + kay, tablo[a], tablo[u], color=renk, linewidth=2)
    ax.plot(tablo[kol], y + kay, "o", color=renk, markersize=7, markeredgecolor="white", markeredgewidth=1.5, label=isim)
ax.axvline(1, color=IKINCIL, linewidth=1)
ax.text(1.005, len(tablo) - .45, "Süper Lig ile aynı", color=IKINCIL, fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([f"{l}  ({n} geçiş)" for l, n in zip(tablo.lig, tablo.ligin_tum_gecisleri)], fontsize=8.5)
ax.set_xlabel("Süper Lig'e çevrim katsayısı: aynı oyuncunun gol + asisti kaç katına çıkar (%95 aralık)")
ax.set_title("Hangi ligden gelen Süper Lig'de daha çok üretir?", loc="left", fontsize=10, color=METIN)
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=IZGARA)
ax.legend(loc="lower right", frameon=False, fontsize=8.5)
plt.tight_layout(); plt.show()
tablo.sort_values("ham_katsayi", ascending=False).round(2)
""")

code("""
ozet = m.params[[c for c in m.params.index if not c.startswith("lig_")]]
print("Diğer katsayılar (log ölçek):"); print(ozet.round(3).to_string())
print(f"\\nÖnceki üretimin kalıcılığı: önceki oran 2 katına çıkınca beklenen oran {2**ozet['log_oran_once']:.2f} katına çıkıyor (ortalamaya dönüş).")
print(f"Yeni takımın göreli hücum gücü 1,0'dan 1,5'e çıkınca beklenen oran {1.5**ozet['log_takim_sonra']:.2f} katına çıkıyor.")
print(f"Aşırı yayılım (Pearson χ²/df): {m.sonuc.pearson_chi2 / m.sonuc.df_resid:.2f}")
""")

md("""
## 2. Geri test: görmediği sezonları tahmin edebiliyor mu?

Kayan geri test: her test sezonu (2021–2025) için model sadece önceki sezonlarla eğitiliyor. Değerlendirme, o sezon Süper Lig'e başka ligden gelen ve en az 450 dakika oynayan oyuncular üzerinde. Kıyaslar:

- **Pozisyon ortalaması:** herkese Süper Lig'de o pozisyonun ortalamasını ver
- **Aynen devam:** önceki ligdeki oranı aynen taşı
- **Lig bilgisi yok:** aynı model, ama ligler arasında fark yokmuş gibi
""")

code("""
def degerlendir(p, T):
    p = np.asarray(p, float); g = (T.ga_sonra / T.dk_sonra * 90).values
    mu = p * T.dk_sonra.values / 90; y = T.ga_sonra.values
    sapma = 2 * np.mean(np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / np.maximum(mu, 1e-9)), 0) - (y - mu))
    return np.average(np.abs(p - g), weights=T.dk_sonra), sapma, spearmanr(p, g).statistic, mu.sum() / y.sum()

satir = []
for ts in range(2021, 2026):
    E, T = d[d.sezon_sonra < ts], d[(d.sezon_sonra == ts) & d.lig_degisti & (d.lig_sonra == "TR1")]
    poz = (E[E.lig_sonra == "TR1"].groupby("pozisyon").ga_sonra.sum() / E[E.lig_sonra == "TR1"].groupby("pozisyon").dk_sonra.sum() * 90)
    tah = {"Pozisyon ortalaması": T.pozisyon.map(poz),
           "Aynen devam": T.ga_once / T.dk_once * 90,
           "Lig bilgisi yok": lc.CeviriModeli(True, False).fit(E).oran(T),
           "Lig (takım gücü yok)": lc.CeviriModeli(False).fit(E).oran(T),
           "Lig + takım gücü": lc.CeviriModeli(True).fit(E).oran(T)}
    for ad, p in tah.items():
        satir.append((ts, ad, len(T), *degerlendir(p, T)))
gt = pd.DataFrame(satir, columns=["sezon", "model", "n", "MAE", "sapma", "spearman", "kalibrasyon"])
genel = gt.groupby("model", sort=False).apply(lambda g: pd.Series({
    "oyuncu": g.n.sum(), "MAE_ga90": np.average(g.MAE, weights=g.n), "spearman": g.spearman.mean()}), include_groups=False)
display(genel.round(3))
print("Lig + takım gücü modelinin sezonlara göre toplam tahmin / gerçekleşen oranı:")
print(gt[gt.model == "Lig + takım gücü"].set_index("sezon").kalibrasyon.round(2).to_dict())
""")

md("""
## 3. Kullanım: adayları karşılaştır

Örnek: kanat arayan bir kulüp. Dört aday var. Üçü kâğıt üstünde aynı: 24 yaş, 2.500 dakika, 8 gol 6 asist (90 dakikada 0,50), orta sıra bir takımda. Tek farkları ligleri. Dördüncüsü Premier League'de alt sıra bir takımda yedek: 1.200 dakika, 2 gol 2 asist (90 dakikada 0,30).

Bunlar gerçek oyuncu değil, profil örneği. Tahmin iki farklı hedef kulüp için yapılıyor: orta sıra bir Süper Lig kulübü (göreli hücum gücü 1,0) ve büyük bir kulüp (1,5).

**Beklenen** değer ortalama içindir. **Sezon gerçekleşme aralığı** ise oyuncu 2.000 dakika oynarsa gerçek sezonunun %80 ihtimalle düşeceği aralıktır; şans payı burada görünüyor.
""")

code("""
A = lc.aday_satiri
adaylar = {
    "X · Hollanda, orta sıra":        A("NL1", 24, "Attack", 2500, 8, 6, takim_goreli=1.0),
    "Y · Belçika, orta sıra":         A("BE1", 24, "Attack", 2500, 8, 6, takim_goreli=1.0),
    "Z · Portekiz, orta sıra":        A("PO1", 24, "Attack", 2500, 8, 6, takim_goreli=1.0),
    "W · İngiltere, alt sıra, yedek": A("GB1", 24, "Attack", 1200, 2, 2, takim_goreli=0.75),
}
for hedef, guc in [("Orta sıra Süper Lig kulübü", 1.0), ("Büyük Süper Lig kulübü", 1.5)]:
    print(hedef)
    sonuc = lc.karsilastir(m, {k: {**v, "takim_gf_goreli_sonra": guc} for k, v in adaylar.items()})
    display(sonuc.style.format({c: "{:.2f}" for c in sonuc.columns if c not in ("lig", "bu_ligden_dogrudan_gecis")}))
""")

md("""
## 4. Sınırlar

- Sadece 14 lig: oyuncu istatistiği olan ligler. İkinci ligler ve 2024'te eklenen 17 lig yok.
- Sadece gol + asist. Defans oyuncuları ve kaleciler için bu ölçü anlamsız; onlar için başka hedef gerekiyor.
- Lig katsayıları zaman içinde sabit varsayılıyor. Dönemlere ayrı bakınca küçük kaymalar var, ama yakın sezonlara ağırlık vermek geri testi iyileştirmedi.
- Bu model "oynarsa ne üretir?" sorusunu cevaplıyor. "Oynar mı?" ayrı model.
""")

nb = nbf.v4.new_notebook(); nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
hedef = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "notebooks" / "03_lig_ceviri_modeli.ipynb"
nbf.write(nb, hedef)
print("yazildi", hedef)
