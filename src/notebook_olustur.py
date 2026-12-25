import sys
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# 01 · Veri keşfi: Süper Lig'e gelen transferler

Bu notebook projenin Aşama 0'ıdır. Amaç, transfermarkt-datasets ile "Süper Lig'e gelen oyuncu ilk sezonunda oynadı mı?" sorusunun çalışılıp çalışılamayacağını görmek. Ayrıca ilk korelasyonlara bakıyoruz.

Veri `src/indir.py` ile iniyor, analiz tablosunu `src/veri_hazirla.py` hazırlıyor. Hedef değişken **dakika payı**: transfer tarihinden sezon sonuna kadar, yeni kulübün Süper Lig maçlarında oyuncunun oynadığı dakikanın, kulübün o aralıktaki toplam lig dakikasına oranı. Hiç forma giymeyen oyuncu 0 alır, yani veriden düşmez.
""")

code("""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt

KOK = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
HAM = KOK / "veri" / "ham" / "tablolar"
t_tum = pd.read_parquet(KOK / "veri" / "islenmis" / "tr1_transferler.parquet")
comp = pd.read_csv(HAM / "competitions.csv")
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30)

# Grafik stili: tek seri mavi, ince işaretler, silik ızgara
MAVI, METIN, IKINCIL, IZGARA = "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"figure.dpi": 110, "axes.edgecolor": IZGARA, "axes.labelcolor": METIN,
    "xtick.color": IKINCIL, "ytick.color": IKINCIL, "axes.grid": True, "grid.color": IZGARA,
    "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10, "axes.axisbelow": True})
rng = np.random.default_rng(0)
""")

md("""
## 1. Veri setinde hangi ligler var?

Kaggle kopyasında 31 birinci lig var, **hiç ikinci lig yok**. Üstelik bunların sadece 14'ünde 2012'den beri tam geçmiş bulunuyor; diğer 17 lig 2024/25'te eklenmiş.
""")

code("""
games = pd.read_csv(HAM / "games.csv", usecols=["competition_id", "season"])
ligler = comp[comp.type == "domestic_league"][["competition_id", "country_name"]]
kapsam = (games[games.competition_id.isin(ligler.competition_id)]
          .groupby("competition_id").season.agg(ilk_sezon="min", son_sezon="max", sezon_sayisi="nunique"))
kapsam = ligler.set_index("competition_id").join(kapsam).sort_values(["ilk_sezon", "country_name"])
kapsam
""")

md("""
## 2. Transfer tablosu geçmiş yıllarda eksik

Bunu ölçmek için şuna bakıyoruz: bir sezonda Süper Lig'de yeni bir kulüpte forma giyen oyuncuların kaçının o kulübe transfer kaydı var? Oran eski yıllarda çok düşük. Kayıt yoksa, o yıllarda hiç oynamayan transferleri de göremeyiz. Bu yüzden ana örneklemi **2020/21 ve sonrası** ile sınırlıyoruz.
""")

code("""
tr = pd.read_csv(HAM / "transfers.csv", parse_dates=["transfer_date"])
a = pd.read_csv(HAM / "appearances.csv", usecols=["player_id", "player_club_id", "date", "competition_id"], parse_dates=["date"])
a = a[a.competition_id == "TR1"]
a["sezon"] = np.where(a.date.dt.month >= 7, a.date.dt.year, a.date.dt.year - 1)
ps = a[["player_id", "player_club_id", "sezon"]].drop_duplicates()
yeni = ps.merge(ps.assign(sezon=ps.sezon + 1), how="left", indicator=True, on=["player_id", "player_club_id", "sezon"])
yeni = yeni[yeni._merge == "left_only"].drop(columns="_merge")
tr["sezon"] = np.where(tr.transfer_date.dt.month >= 6, tr.transfer_date.dt.year, tr.transfer_date.dt.year - 1)
k = yeni.merge(tr[["player_id", "to_club_id", "sezon"]].drop_duplicates(), how="left", indicator=True,
               left_on=["player_id", "player_club_id", "sezon"], right_on=["player_id", "to_club_id", "sezon"])
kayit_orani = k.groupby("sezon")._merge.apply(lambda s: (s == "both").mean()).loc[2013:2025]

fig, ax = plt.subplots(figsize=(7, 2.8))
ax.bar(kayit_orani.index, kayit_orani.values, color=MAVI, width=0.6); ax.grid(axis="x", visible=False)
ax.set_ylim(0, 1); ax.yaxis.set_major_formatter(lambda v, _: f"%{v*100:.0f}")
ax.set_title("Süper Lig'de yeni kulübünde oynayanlardan transfer kaydı olanların oranı", loc="left", color=METIN, fontsize=10)
ax.set_xticks(kayit_orani.index); ax.set_xticklabels([f"{s%100:02d}/{(s+1)%100:02d}" for s in kayit_orani.index], fontsize=8)
for x, y in kayit_orani.items():
    if x in (2015, 2019, 2021, 2023, 2025): ax.text(x, y + .03, f"%{y*100:.0f}", ha="center", fontsize=8, color=METIN)
plt.tight_layout(); plt.show()
""")

md("""
## 3. Örneklem

`veri_hazirla.py` şunları zaten çıkarıyor: altyapıdan A takıma çıkanlar, lig içi transferler, transfer anında Süper Lig'de olmayan kulüpler. Burada ayrıca **kiralıktan dönenleri** çıkarıyoruz, çünkü onlar yeni transfer değil. Kiralık bilgisi veride ayrı bir sütun olarak yok; transfer zincirinden (A→B, sonra B→A) çıkarıyoruz.
""")

code("""
t = t_tum[(t_tum.sezon >= 2020) & ~t_tum.kiralik_donus].copy()
t["kis"] = t.pencere.eq("kis")
t["once_kapsamda"] = t.from_lig.notna()

def kaynak_grubu(r):
    if r.serbest: return "Serbest (kulüpsüz)"
    if r.from_lig in ("GB1", "ES1", "IT1", "L1", "FR1"): return "Büyük 5 lig"
    if pd.notna(r.from_lig): return "Diğer kapsanan lig"
    return "Kapsam dışı · Türk oyuncu" if r.turk else "Kapsam dışı · yabancı"
t["kaynak"] = t.apply(kaynak_grubu, axis=1)

print(f"Tüm satırlar (2015-2025): {len(t_tum)}  |  2020+ ve kiralık dönüşü hariç: {len(t)}")
print(f"Önceki sezon dakikası hesaplanabilen: {t.once_veri_var.sum()}  ({t.once_veri_var.mean():.0%})")
print(f"İkinci sezon sonucu belli olan (2020-2024): {t.ikinci_sezon_oynadi.notna().sum()}")
t.groupby("sezon").size().rename("transfer").to_frame().T
""")

code("""
ozet = t.groupby("kaynak").agg(n=("satir", "size"), ort_pay=("sonra_dakika_payi", "mean"),
    hic_oynamadi=("sonra_dakika", lambda s: (s == 0).mean()),
    yari_ustu=("sonra_dakika_payi", lambda s: (s >= .5).mean()),
    once_veri=("once_veri_var", "mean")).sort_values("n", ascending=False)
ozet.style.format({"ort_pay": "{:.0%}", "hic_oynamadi": "{:.0%}", "yari_ustu": "{:.0%}", "once_veri": "{:.0%}"})
""")

md("""
## 4. Hedef değişkenin dağılımı ve hayatta kalma yanlılığı

Transfer Portal gibi çalışmalar sadece yeni takımında en az 1.000 dakika oynayanları inceliyor. Aşağıdaki sayı, bizim örneklemde bu eşiğin kaç transferi dışarıda bırakacağını gösteriyor.
""")

code("""
esik = (t.sonra_dakika >= 1000).mean()
print(f"Hiç forma giymeyen: {(t.sonra_dakika == 0).mean():.0%}")
print(f"İlk sezonda 1.000 dakikaya ulaşan: {esik:.0%}  ->  1.000 dk şartı örneklemin %{(1-esik)*100:.0f}'ini dışarıda bırakırdı")

fig, ax = plt.subplots(figsize=(7, 2.8))
ax.hist(t.sonra_dakika_payi, bins=np.linspace(0, 1, 21), color=MAVI, edgecolor="white", linewidth=2); ax.grid(axis="x", visible=False)
ax.xaxis.set_major_formatter(lambda v, _: f"%{v*100:.0f}")
ax.set_xlabel("İlk sezon dakika payı (transferden sezon sonuna)"); ax.set_ylabel("Transfer sayısı")
ax.set_title("Dakika payı dağılımı: %0–5 aralığında yığılma, sonrası neredeyse düz", loc="left", color=METIN, fontsize=10)
plt.tight_layout(); plt.show()
""")

md("""
## 5. Korelasyonlar

Her özellik için hedefle **Spearman sıra korelasyonu** ve 1.000 tekrarlı bootstrap ile %95 güven aralığı. İkili (evet/hayır) özellikler 0/1 olarak giriyor. Bazı özellikler sadece anlamlı oldukları alt grupta hesaplanıyor (örneğin "aynı uyruktan takım arkadaşı" sadece yabancılarda).
""")

code("""
from scipy.stats import spearmanr

def spearman_ga(x, y, B=1000):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y)); x, y = x[ok], y[ok]
    r = spearmanr(x, y).statistic
    idx = rng.integers(0, len(x), (B, len(x)))
    bs = [spearmanr(x[i], y[i]).statistic for i in idx]
    return r, *np.nanpercentile(bs, [2.5, 97.5]), len(x)

yab = ~t.turk
ozellikler = {
    "Kadrodaki değer yüzdeliği":      (t.kadro_deger_yuzdelik, slice(None)),
    "Piyasa değeri (log)":            (t.log_deger, slice(None)),
    "Bonservis bedeli (log, bedelliler)": (t.log_bedel, t.bedelli),
    "Önceki yıl lig dakikası":        (t.once_tum_lig_dakika, t.once_veri_var),
    "Eski kulüpte dakika payı":       (t.once_dakika_payi, t.once_kapsamda),
    "Yaş":                            (t.yas, slice(None)),
    "Boy":                            (t.boy, slice(None)),
    "Kulübün kadro değeri (medyan)":  (np.log10(t.kadro_medyan_deger), slice(None)),
    "Büyük dört kulübüne geldi":      (t.buyuk_dort, slice(None)),
    "Türk oyuncu":                    (t.turk, slice(None)),
    "Daha önce Süper Lig'de oynamış": (t.once_tr1_oynadi, slice(None)),
    "Kış transferi":                  (t.kis, slice(None)),
    "Muhtemel kiralık geliş":         (t.muhtemel_kiralik_gelis, slice(None)),
    "Serbest oyuncu":                 (t.serbest, slice(None)),
    "İlk 120 günde TD değişti":       (t.td_degisti_120g, slice(None)),
    "Aynı uyruktan takım arkadaşı (yabancılar)": (t.ayni_uyruk_arkadas, yab),
    "Kulüpteki yabancı sayısı (yabancılar)":     (t.kulup_yabanci_sayisi, yab),
}
satirlar = []
for ad, (x, m) in ozellikler.items():
    r, lo, hi, n = spearman_ga(pd.Series(x)[m].astype(float), t.sonra_dakika_payi[m])
    satirlar.append((ad, r, lo, hi, n))
kor = pd.DataFrame(satirlar, columns=["özellik", "rho", "alt", "üst", "n"]).sort_values("rho")
kor.round(2).sort_values("rho", ascending=False).reset_index(drop=True)
""")

code("""
fig, ax = plt.subplots(figsize=(7.5, 5.2))
y = np.arange(len(kor))
ax.hlines(y, kor.alt, kor.üst, color=MAVI, linewidth=2)
ax.plot(kor.rho, y, "o", color=MAVI, markersize=7, markeredgecolor="white", markeredgewidth=1.5)
ax.axvline(0, color=IKINCIL, linewidth=1)
ax.set_yticks(y); ax.set_yticklabels([f"{a}  (n={n})" for a, n in zip(kor.özellik, kor.n)], fontsize=8.5)
ax.set_xlabel("İlk sezon dakika payı ile Spearman ρ  (%95 bootstrap aralığı)")
ax.set_title("Hangi özellik ilk sezon dakika payıyla birlikte hareket ediyor?", loc="left", color=METIN, fontsize=10)
ax.grid(axis="y", visible=False)
plt.tight_layout(); plt.show()
""")

md("""
## 6. Lig koridorları

Geldiği lige göre ilk sezon dakika payı. Sadece en az 15 transferi olan ligler gösteriliyor. Kapsam dışındaki kulüplerden gelenler (ikinci ligler, Afrika, Orta Doğu vb.) Türk ve yabancı diye ikiye ayrılıyor.
""")

code("""
ad = {"GB1": "İngiltere", "ES1": "İspanya", "IT1": "İtalya", "L1": "Almanya", "FR1": "Fransa", "PO1": "Portekiz",
      "NL1": "Hollanda", "BE1": "Belçika", "GR1": "Yunanistan", "RU1": "Rusya", "UKR1": "Ukrayna", "DK1": "Danimarka",
      "SC1": "İskoçya", "SER1": "Sırbistan", "SA1": "Suudi Arabistan", "C1": "İsviçre", "A1": "Avusturya"}
t["koridor"] = np.where(t.from_lig.notna(), t.from_lig.map(ad).fillna(t.from_lig),
                        np.where(t.turk, "Kapsam dışı · Türk", "Kapsam dışı · yabancı"))
kor_l = t.groupby("koridor").sonra_dakika_payi.agg(["size", "mean", "std"])
kor_l = kor_l[kor_l["size"] >= 15].sort_values("mean")
kor_l["ga"] = 1.96 * kor_l["std"] / np.sqrt(kor_l["size"])

fig, ax = plt.subplots(figsize=(7.5, 4))
y = np.arange(len(kor_l))
ax.hlines(y, kor_l["mean"] - kor_l.ga, kor_l["mean"] + kor_l.ga, color=MAVI, linewidth=2)
ax.plot(kor_l["mean"], y, "o", color=MAVI, markersize=7, markeredgecolor="white", markeredgewidth=1.5)
ax.axvline(t.sonra_dakika_payi.mean(), color=IKINCIL, linewidth=1, linestyle="--")
ax.text(t.sonra_dakika_payi.mean(), len(kor_l) - .4, " genel ortalama", color=IKINCIL, fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([f"{i}  (n={n})" for i, n in zip(kor_l.index, kor_l["size"])], fontsize=8.5)
ax.xaxis.set_major_formatter(lambda v, _: f"%{v*100:.0f}")
ax.set_xlabel("Ortalama ilk sezon dakika payı (%95 güven aralığı)")
ax.set_title("Geldiği lige göre ilk sezon dakika payı", loc="left", color=METIN, fontsize=10)
ax.grid(axis="y", visible=False)
plt.tight_layout(); plt.show()
""")

md("""
## 7. Pozisyon ve ikinci sezon

Kaleciler genelde ya hep oynar ya hiç oynamaz; bu yüzden pozisyon ayrı modellenmeli olabilir. İkinci sezon tutunma oranı da ilk sezon payıyla birlikte veriliyor.
""")

code("""
poz = t.groupby("pozisyon").agg(n=("satir", "size"), ort_pay=("sonra_dakika_payi", "mean"),
    hic_oynamadi=("sonra_dakika", lambda s: (s == 0).mean()))
display(poz.style.format({"ort_pay": "{:.0%}", "hic_oynamadi": "{:.0%}"}))

i2 = t[t.ikinci_sezon_oynadi.notna()].copy()
i2["ilk_sezon_dilim"] = pd.cut(i2.sonra_dakika_payi, [-.01, 0, .25, .5, .75, 1],
                               labels=["0", "%1-25", "%25-50", "%50-75", "%75-100"])
i2.groupby("ilk_sezon_dilim", observed=True).agg(n=("satir", "size"),
    ikinci_sezon_oynadi=("ikinci_sezon_oynadi", "mean")).style.format({"ikinci_sezon_oynadi": "{:.0%}"})
""")

md("""
## 8. Birlikte bakınca: basit doğrusal model

Korelasyonlar birbirine karışıyor; örneğin büyük kulüpler hem pahalı oyuncu alıyor hem de geniş kadroları var. Burada standartlaştırılmış özelliklerle doğrusal regresyon kuruyoruz. Katsayılar bootstrap ile %95 aralıkla veriliyor. Tahmin gücünü görmek için de zamana göre bölüyoruz: 2020–2023 ile eğit, 2024–2025 ile test et.
""")

code("""
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error

d = t.copy()
d["yas_kare"] = (d.yas - 26) ** 2
d["once_dk"] = d.once_tum_lig_dakika.where(d.once_veri_var, 0)
X_ad = ["kadro_deger_yuzdelik", "yas", "yas_kare", "once_veri_var", "once_dk", "turk", "once_tr1_oynadi",
        "buyuk_dort", "kis", "muhtemel_kiralik_gelis", "td_degisti_120g"]
d = d.dropna(subset=X_ad + ["sonra_dakika_payi"])
X = d[X_ad].astype(float); X = (X - X.mean()) / X.std(); yv = d.sonra_dakika_payi.values

katsayi = []
for _ in range(500):
    i = rng.integers(0, len(d), len(d))
    katsayi.append(LinearRegression().fit(X.values[i], yv[i]).coef_)
katsayi = np.array(katsayi)
tablo = pd.DataFrame({"katsayı": LinearRegression().fit(X, yv).coef_,
                      "alt": np.percentile(katsayi, 2.5, 0), "üst": np.percentile(katsayi, 97.5, 0)}, index=X_ad)
display(tablo.sort_values("katsayı").round(3))

egit, test = d.sezon <= 2023, d.sezon >= 2024
m = LinearRegression().fit(X[egit], yv[egit]); p = np.clip(m.predict(X[test]), 0, 1)
print(f"Eğitim n={egit.sum()}, test n={test.sum()}")
print(f"Test R2 = {r2_score(yv[test], p):.2f}   MAE = {mean_absolute_error(yv[test], p):.3f}")
print(f"Kıyas (herkese eğitim ortalaması): MAE = {mean_absolute_error(yv[test], np.full(test.sum(), yv[egit].mean())):.3f}")
""")

md("""
## 9. Bu notebook'tan çıkan kararlar

Sonuçların yorumu ve sonraki adımlar `notlar/01_arastirma_ve_ilk_bulgular.md` dosyasında.
""")

nb = nbf.v4.new_notebook(); nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
from pathlib import Path
hedef = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "notebooks" / "01_veri_kesfi.ipynb"
nbf.write(nb, hedef)
print("yazildi", hedef)
