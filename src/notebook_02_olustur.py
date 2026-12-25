"""notebooks/02_oynayan_oynamayan.ipynb dosyasını baştan yazar."""
import sys
from pathlib import Path
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# 02 · Oynayanlar ve oynamayanlar: nereden, hangi rolde, kaça geldiler?

Örneklem 01 ile aynı: 2020/21–2025/26, Süper Lig dışından gelen, kiralıktan dönüş ve altyapı hariç 977 transfer. Oyuncuları ilk sezon dakika paylarına göre üç gruba ayırıyoruz:

- **Oynamadı sayılır:** takımın lig dakikalarının %10'undan azı
- **Rotasyon:** %10–50
- **Düzenli:** %50 ve üstü
""")

code("""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt

KOK = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
t = pd.read_parquet(KOK / "veri" / "islenmis" / "tr1_transferler.parquet")
t = t[(t.sezon >= 2020) & ~t.kiralik_donus].copy()
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30)

GRUPLAR = ["Oynamadı (<%10)", "Rotasyon (%10–50)", "Düzenli (≥%50)"]
t["grup"] = pd.cut(t.sonra_dakika_payi, [-.01, .1, .5, 1.01], labels=GRUPLAR)
t["bonservis"] = t.transfer_fee.fillna(0)

B5 = ("GB1", "ES1", "IT1", "L1", "FR1")
def kaynak(r):
    if r.serbest: return "Serbest (kulüpsüz)"
    if r.from_lig in B5: return "Büyük 5 lig"
    if pd.notna(r.from_lig): return "Diğer kapsanan ligler"
    return "Veride olmayan lig · Türk" if r.turk else "Veride olmayan lig · yabancı"
t["kaynak"] = t.apply(kaynak, axis=1)

def onceki_rol(p):
    if pd.isna(p): return "Bilinmiyor (lig veride yok)"
    return "Yedek (<%25)" if p < .25 else ("Rotasyon (%25–60)" if p < .6 else "İlk 11 (≥%60)")
t["onceki_rol"] = t.once_dakika_payi.map(onceki_rol)
t["yeni_rol"] = pd.cut(t.kadro_deger_yuzdelik, [-.01, 1/3, 2/3, 1.01],
                       labels=["Alt üçte bir", "Orta üçte bir", "Üst üçte bir"]).astype(str).replace("nan", "Değer yok")
t["bonservis_bandi"] = pd.cut(t.bonservis, [-1, 0, 1e6, 3e6, 7e6, 1e9],
                              labels=["Bedelsiz / bilinmiyor", "1 M€'ya kadar", "1–3 M€", "3–7 M€", "7 M€ üstü"]).astype(str)

MAVILER = ["#84b9f3", "#257de0", "#0f4a96"]  # sıralı mavi: oynamadı → düzenli (doğrulandı)
METIN, IKINCIL, IZGARA = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"figure.dpi": 110, "axes.edgecolor": IZGARA, "xtick.color": IKINCIL, "ytick.color": IKINCIL,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
t.grup.value_counts().reindex(GRUPLAR).rename("transfer").to_frame().T
""")

md("""
## 1. Üç grubun profili

Ortanca değerler. "Kadrodaki değer yüzdeliği" oyuncunun yeni kulübündeki diğer oyunculardan kaçından daha değerli olduğunu gösterir. "Eski kulüpte dakika payı" sadece geldiği lig veride olanlar için hesaplanabiliyor.
""")

code("""
profil = t.groupby("grup", observed=True).agg(
    transfer=("satir", "size"), yas=("yas", "median"), piyasa_degeri_M=("market_value_in_eur", lambda s: s.median() / 1e6),
    turk_orani=("turk", "mean"), bedelli_orani=("bedelli", "mean"), muhtemel_kiralik=("muhtemel_kiralik_gelis", "mean"),
    kis_transferi=("pencere", lambda s: (s == "kis").mean()), buyuk_dort=("buyuk_dort", "mean"),
    eski_kulupte_pay=("once_dakika_payi", "median"), kadro_deger_yuzdeligi=("kadro_deger_yuzdelik", "median"))
yuzde = ["turk_orani", "bedelli_orani", "muhtemel_kiralik", "kis_transferi", "buyuk_dort", "eski_kulupte_pay", "kadro_deger_yuzdeligi"]
profil.style.format({**{c: "{:.0%}" for c in yuzde}, "yas": "{:.1f}", "piyasa_degeri_M": "{:.1f}"})
""")

md("""
## 2. Nereden, hangi rolde, kaça geldiler?

Her satır bir oyuncu grubu; çubuk o grubun yüzde kaçının oynamadığını, rotasyonda kaldığını ya da düzenli oynadığını gösteriyor.
""")

code("""
paneller = [
    ("Nereden geldi?", "kaynak", ["Büyük 5 lig", "Diğer kapsanan ligler", "Veride olmayan lig · yabancı",
                                  "Veride olmayan lig · Türk", "Serbest (kulüpsüz)"]),
    ("Eski kulübünde nasıl bir roldeydi?", "onceki_rol", ["İlk 11 (≥%60)", "Rotasyon (%25–60)", "Yedek (<%25)",
                                                         "Bilinmiyor (lig veride yok)"]),
    ("Yeni kadroda değer olarak nerede?", "yeni_rol", ["Üst üçte bir", "Orta üçte bir", "Alt üçte bir"]),
    ("Ne kadar bonservis ödendi?", "bonservis_bandi", ["7 M€ üstü", "3–7 M€", "1–3 M€", "1 M€'ya kadar", "Bedelsiz / bilinmiyor"]),
]
oranlar = {}
fig, axes = plt.subplots(len(paneller), 1, figsize=(8.2, 8.4), sharex=True,
                         gridspec_kw={"height_ratios": [len(p[2]) for p in paneller], "hspace": .55})
for ax, (baslik, kol, sira) in zip(axes, paneller):
    ct = pd.crosstab(t[kol], t.grup, normalize="index").reindex(sira)[GRUPLAR]
    n = t[kol].value_counts().reindex(sira)
    oranlar[kol] = ct.assign(n=n)
    y = np.arange(len(sira))[::-1]
    sol = np.zeros(len(sira))
    for j, g in enumerate(GRUPLAR):
        v = ct[g].values
        ax.barh(y, v, left=sol, color=MAVILER[j], height=.62, edgecolor="white", linewidth=2, label=g)
        for yi, s, w in zip(y, sol, v):
            if w >= .1:
                ax.text(s + w / 2, yi, f"%{w*100:.0f}", ha="center", va="center", fontsize=8,
                        color=METIN if j == 0 else "white")
        sol += v
    ax.set_yticks(y); ax.set_yticklabels([f"{s}  (n={k})" for s, k in zip(sira, n)], fontsize=8.5)
    ax.set_title(baslik, loc="left", fontsize=10, color=METIN)
    ax.set_xlim(0, 1); ax.tick_params(axis="y", length=0); ax.grid(False)
axes[-1].xaxis.set_major_formatter(lambda v, _: f"%{v*100:.0f}")
axes[0].legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1.25), frameon=False, fontsize=8.5)
plt.show()
""")

md("""
## 3. Para nereye gitti?

Bonservisi bilinen transferlerin toplamı. Bedelsiz ya da bedeli bilinmeyen transferler 0 sayılıyor; yani bu tablo harcamanın alt sınırıdır.
""")

code("""
grup_para = t.groupby("grup", observed=True).bonservis.agg(toplam_M=lambda s: s.sum() / 1e6, bedelli=lambda s: (s > 0).sum())
grup_para["harcamadaki_pay"] = grup_para.toplam_M / grup_para.toplam_M.sum()
display(grup_para.style.format({"toplam_M": "{:.0f}", "harcamadaki_pay": "{:.0%}"}))

k = t.groupby("kaynak").agg(transfer=("satir", "size"), bedelli=("bedelli", "sum"),
                            toplam_M=("bonservis", lambda s: s.sum() / 1e6),
                            duzenli=("grup", lambda s: (s == GRUPLAR[2]).sum()),
                            oynamayana_M=("bonservis", lambda s: s[t.loc[s.index, "grup"] == GRUPLAR[0]].sum() / 1e6))
k["duzenli_oyuncu_basina_M"] = k.toplam_M / k.duzenli
k.sort_values("toplam_M", ascending=False).style.format(
    {"toplam_M": "{:.0f}", "oynamayana_M": "{:.1f}", "duzenli_oyuncu_basina_M": "{:.1f}"})
""")

md("""
## 4. İsimler: en pahalı transferler ve en pahalı oynamayanlar
""")

code("""
kol = ["player_name", "sezon", "pencere", "from_club_name", "to_club_name", "yas", "pozisyon", "bonservis",
       "once_dakika_payi", "kadro_deger_yuzdelik", "sonra_dakika_payi"]
bicim = {"bonservis": lambda v: f"{v/1e6:.1f} M€", "yas": "{:.0f}", "once_dakika_payi": "{:.0%}",
         "kadro_deger_yuzdelik": "{:.0%}", "sonra_dakika_payi": "{:.0%}"}
print("En pahalı 15 transfer ve ilk sezon payları")
display(t.sort_values("bonservis", ascending=False)[kol].head(15).style.format(bicim, na_rep="–").hide(axis="index"))
print("Bonservis ödenip oynamayan (<%10) en pahalı 10 transfer")
t[t.grup == GRUPLAR[0]].sort_values("bonservis", ascending=False)[kol].head(10).style.format(bicim, na_rep="–").hide(axis="index")
""")

md("""
## 5. Oynamayanlara yakından bakış
""")

code("""
o = t[t.grup == GRUPLAR[0]]
print(f"Oynamayan {len(o)} oyuncunun %{o.turk.mean()*100:.0f}'i Türk, ortanca yaşı {o.yas.median():.1f}.")
print(f"Kış transferi oranı: oynamayanlarda %{(o.pencere=='kis').mean()*100:.0f}, düzenlilerde %{(t[t.grup==GRUPLAR[2]].pencere=='kis').mean()*100:.0f}")
print(f"Oynamayan yabancılar ({(~o.turk).sum()} kişi): ortanca kadro değer yüzdeliği %{o[~o.turk].kadro_deger_yuzdelik.median()*100:.0f}, "
      f"ortanca maç sayısı {o[~o.turk].sonra_mac_oynadi.median():.0f}")
pd.crosstab(t.pozisyon, t.grup, normalize="index").style.format("{:.0%}")
""")

md("""
## 6. Oynayınca ne yaptılar?

Dört soruya bakıyoruz: (a) Sahada ne ürettiler (90 dakika başına gol + asist)? (b) İkinci sezon kaldılar mı? (c) Piyasa değerleri bir yılda nasıl değişti? (d) Kulüp onları sonra para kazanarak sattı mı?

Üretim için ilk sezonunda en az 450 dakika (yaklaşık 5 maç) oynayanları alıyoruz; daha azında oranlar çok oynak.
""")

code("""
HAM = KOK / "veri" / "ham" / "tablolar"
t["ga90"] = (t.sonra_gol + t.sonra_asist) / t.sonra_dakika * 90
oynayan = t[t.sonra_dakika >= 450]
print(f"En az 450 dakika oynayan: {len(oynayan)}  |  toplam gol {t.sonra_gol.sum():.0f}, asist {t.sonra_asist.sum():.0f}")
display(oynayan.groupby("pozisyon").agg(oyuncu=("satir", "size"), ga90_ortanca=("ga90", "median"),
                                        gol=("sonra_gol", "sum"), asist=("sonra_asist", "sum")).round(2))

def ortanca_ga(x, B=2000):
    bs = [np.median(rng.choice(x, len(x))) for _ in range(B)]
    return np.median(x), *np.percentile(bs, [2.5, 97.5])
rng = np.random.default_rng(0)
sira = ["Büyük 5 lig", "Diğer kapsanan ligler", "Veride olmayan lig · yabancı"]
f = oynayan[oynayan.pozisyon == "Attack"]
ga = pd.DataFrame([(k, len(f[f.kaynak == k].ga90), *ortanca_ga(f[f.kaynak == k].ga90.values)) for k in sira],
                  columns=["kaynak", "n", "ortanca", "alt", "üst"])

fig, ax = plt.subplots(figsize=(7.5, 2.4))
y = np.arange(len(ga))[::-1]
ax.hlines(y, ga.alt, ga.üst, color=MAVILER[1], linewidth=2)
ax.plot(ga.ortanca, y, "o", color=MAVILER[1], markersize=8, markeredgecolor="white", markeredgewidth=1.5)
for yi, v in zip(y, ga.ortanca): ax.text(v, yi + .22, f"{v:.2f}", ha="center", fontsize=8.5, color=METIN)
ax.set_yticks(y); ax.set_yticklabels([f"{k}  (n={n})" for k, n in zip(ga.kaynak, ga.n)], fontsize=8.5)
ax.set_xlabel("Hücum oyuncuları: 90 dakikada gol + asist (ortanca, %95 bootstrap aralığı)")
ax.set_title("Dakikada fark yok, üretimde var: büyük 5 ligden gelen hücumcular daha üretken", loc="left", fontsize=10, color=METIN)
ax.grid(axis="x", color=IZGARA); ax.set_ylim(-.6, len(ga) - .3); ax.tick_params(axis="y", length=0)
plt.tight_layout(); plt.show()
""")

code("""
# (b) İkinci sezon ve bir yıl içinde ayrılma
tr = pd.read_csv(HAM / "transfers.csv", parse_dates=["transfer_date"])
cikis = t[["satir", "player_id", "to_club_id", "transfer_date"]].merge(
    tr[["player_id", "from_club_id", "transfer_date", "transfer_fee", "to_club_name"]].rename(columns={
        "from_club_id": "to_club_id", "transfer_date": "cikis", "transfer_fee": "satis", "to_club_name": "gittigi"}),
    on=["player_id", "to_club_id"])
cikis = cikis[cikis.cikis > cikis.transfer_date].sort_values("cikis").drop_duplicates("satir").set_index("satir")
t["cikis"] = t.satir.map(cikis.cikis); t["satis"] = t.satir.map(cikis.satis); t["gittigi"] = t.satir.map(cikis.gittigi)
t["bir_yilda_gitti"] = ((t.cikis - t.transfer_date).dt.days <= 400).astype(float)
t.loc[t.transfer_date > pd.Timestamp("2025-07-06"), "bir_yilda_gitti"] = np.nan   # henüz bir yıl geçmedi
kalici = ~t.muhtemel_kiralik_gelis   # kiralıklar zaten geri döndüğü için hariç
display(pd.DataFrame({
    "ikinci_sezon_lig_macina_cikti": t[t.ikinci_sezon_oynadi.notna()].groupby("grup", observed=True).ikinci_sezon_oynadi.mean(),
    "bir_yil_icinde_ayrildi (kiralık hariç)": t[kalici].groupby("grup", observed=True).bir_yilda_gitti.mean(),
}).style.format("{:.0%}"))
""")

code("""
# (c) Piyasa değeri: transfer anı -> 12 ay sonra (en yakın önceki değerleme, en fazla 120 gün eski)
pv = pd.read_csv(HAM / "player_valuations.csv", parse_dates=["date"], usecols=["player_id", "date", "market_value_in_eur"]).sort_values("date")
q = t[["satir", "player_id", "transfer_date"]].assign(hedef=lambda d: d.transfer_date + pd.Timedelta(days=365)).sort_values("hedef")
q = pd.merge_asof(q, pv.rename(columns={"date": "hedef", "market_value_in_eur": "deger_12ay"}), on="hedef",
                  by="player_id", direction="backward", tolerance=pd.Timedelta(days=120))
t["deger_12ay"] = t.satir.map(q.set_index("satir").deger_12ay)
t.loc[t.transfer_date + pd.Timedelta(days=365) > pd.Timestamp("2026-07-01"), "deger_12ay"] = np.nan
t["deger_carpani"] = t.deger_12ay / t.market_value_in_eur
t["yas_grubu"] = np.where(t.yas <= 24, "24 yaş ve altı", "25 yaş ve üstü")
deger = t.pivot_table(index="grup", columns="yas_grubu", values="deger_carpani", observed=True,
                      aggfunc=[lambda s: np.exp(np.log(s).median()), lambda s: (s > 1).mean(), "count"])
deger.columns = [f"{a} · {b}" for a, b in zip(np.repeat(["ortanca çarpan", "değeri artan", "n"], 2), deger.columns.get_level_values(1))]
deger.style.format({c: ("{:.2f}x" if "çarpan" in c else "{:.0%}" if "artan" in c else "{:.0f}") for c in deger.columns})
""")

code("""
# (d) Sonra bonservisle satıldı mı?
t["bedelli_satildi"] = t.satis.fillna(0) > 0
s = t[t.bedelli_satildi]
print(f"Bonservisle satılan: {len(s)} oyuncu  |  alış toplamı {s.transfer_fee.fillna(0).sum()/1e6:.0f} M€, "
      f"satış toplamı {s.satis.sum()/1e6:.0f} M€")
print(f"Bunların {(s.grup == GRUPLAR[2]).sum()}'i ilk sezon düzenli, {(s.grup == GRUPLAR[0]).sum()}'i oynamadı grubundaydı.")
print(f"Bonservisle alınanların %{t[t.transfer_fee > 0].bedelli_satildi.mean()*100:.0f}'i sonra bonservisle satıldı.")
s = s.assign(kar=s.satis - s.transfer_fee.fillna(0)).sort_values("kar", ascending=False)
s[["player_name", "from_club_name", "to_club_name", "transfer_fee", "satis", "gittigi", "sonra_dakika_payi"]].head(10).style.format(
    {"transfer_fee": lambda v: f"{v/1e6:.1f} M€", "satis": lambda v: f"{v/1e6:.1f} M€", "sonra_dakika_payi": "{:.0%}"},
    na_rep="–").hide(axis="index")
""")

nb = nbf.v4.new_notebook(); nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
hedef = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "notebooks" / "02_oynayan_oynamayan.ipynb"
nbf.write(nb, hedef)
print("yazildi", hedef)
