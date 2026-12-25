"""Süper Lig hoca analizi (2012/13-2025/26, Transfermarkt maç verisi).

1. Beklenen puan: her maç için iki takımın kadro değerinden (sahaya çıkan oyuncuların sezon başı
   piyasa değeri, dakika ağırlıklı) ve iç saha avantajından sıralı logit ile beklenen puan.
   Bir hocanın "farkı" = maç başına aldığı puan - beklenen puan.
2. Hoca dönemleri: aynı takımda aynı hocanın ardışık maçları. 5 maçtan kısa dönemler geçici sayılır.
3. Hoca değişikliğinin etkisi: sezon ortası değişiklikten önceki ve sonraki 10 maç. Kontrol grubu:
   aynı kötü gidişe girip hocayı değiştirmeyen takımlar (önceki 10 maçtaki farka göre eşleştirme).

Çalıştırma: python src/hoca.py -> veri/islenmis/hoca_maclar.parquet, hoca_donemleri.parquet
"""
from pathlib import Path
import re
import unicodedata

import numpy as np
import pandas as pd
from statsmodels.miscmodels.ordinal_model import OrderedModel

KOK = Path(__file__).resolve().parents[1]
TABLOLAR = KOK / "veri" / "ham" / "tablolar"
ISLENMIS = KOK / "veri" / "islenmis"
BUYUK4 = {141: "Galatasaray", 36: "Fenerbahçe", 114: "Beşiktaş", 449: "Trabzonspor"}
PENCERE, EN_AZ = 10, 6


def maclar():
    """Her maç iki satır: takımın gözünden."""
    g = pd.read_csv(TABLOLAR / "games.csv")
    g = g[g.competition_id == "TR1"].dropna(subset=["home_club_goals", "away_club_goals"])
    taraflar = []
    for t, r in [("home", "away"), ("away", "home")]:
        x = pd.DataFrame({
            "game_id": g.game_id, "sezon": g.season, "tarih": pd.to_datetime(g.date),
            "takim_id": g[f"{t}_club_id"], "takim": g[f"{t}_club_name"], "hoca": g[f"{t}_club_manager_name"],
            "rakip_id": g[f"{r}_club_id"], "ev": float(t == "home"),
            "atilan": g[f"{t}_club_goals"], "yenilen": g[f"{r}_club_goals"]})
        taraflar.append(x)
    m = pd.concat(taraflar, ignore_index=True)
    m["sonuc"] = np.sign(m.atilan - m.yenilen).astype(int) + 1        # 0 yenilgi, 1 beraberlik, 2 galibiyet
    m["puan"] = m.sonuc.map({0: 0, 1: 1, 2: 3})
    m = m.sort_values(["takim_id", "tarih"]).reset_index(drop=True)
    return hoca_adlarini_duzelt(m)


def _ad_anahtari(ad):
    s = str(ad).lower().translate(str.maketrans("ıçğöşü", "icgosu"))
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"^dr\.?\s+", "", re.sub(r"\s+", " ", s)).strip()


def hoca_adlarini_duzelt(m):
    """Yazım farklarını birleştirir (Ertugrul Saglam = Ertuğrul Sağlam). Boş adı ve aynı hocanın iki dönemi
    arasındaki kısa (5 maçtan az) vekâleti (ceza, hastalık) o hocaya sayar."""
    m = m.copy()
    m["hoca_anahtar"] = m.hoca.map(_ad_anahtari).where(m.hoca.notna())
    m["hoca_anahtar"] = m.groupby("takim_id").hoca_anahtar.ffill().bfill()
    for _ in range(5):
        run = (m.hoca_anahtar != m.groupby("takim_id").hoca_anahtar.shift()).cumsum()
        r = m.groupby(run).agg(takim=("takim_id", "first"), h=("hoca_anahtar", "first"), n=("puan", "size"))
        onceki, sonraki = r.groupby("takim").h.shift(), r.groupby("takim").h.shift(-1)
        arada = (r.n < 5) & (onceki == sonraki) & onceki.notna()
        if not arada.any():
            break
        m.loc[run.isin(r.index[arada]), "hoca_anahtar"] = run.map(onceki)[run.isin(r.index[arada])]
    gorunen = m.dropna(subset=["hoca"]).assign(k=lambda x: x.hoca.map(_ad_anahtari)).groupby("k").hoca.agg(
        lambda x: x.value_counts().index[0])
    m["hoca"] = m.hoca_anahtar.map(gorunen).fillna(m.hoca_anahtar)
    return m


def kadro_degeri():
    """Takım-sezon: sahaya çıkan oyuncuların sezon başı (1 Ağustos) değerinin dakika ağırlıklı ortalaması."""
    a = pd.read_csv(TABLOLAR / "appearances.csv", usecols=["game_id", "player_id", "player_club_id",
                                                          "competition_id", "minutes_played"])
    a = a[a.competition_id == "TR1"]
    s = pd.read_csv(TABLOLAR / "games.csv", usecols=["game_id", "season"])
    a = a.merge(s, on="game_id")
    a = a.groupby(["season", "player_club_id", "player_id"], as_index=False).minutes_played.sum()
    a["tarih"] = pd.to_datetime(dict(year=a.season, month=8, day=1))
    v = pd.read_csv(TABLOLAR / "player_valuations.csv", usecols=["player_id", "date", "market_value_in_eur"])
    v = v.assign(date=pd.to_datetime(v.date)).dropna().sort_values("date")
    a = pd.merge_asof(a.sort_values("tarih"), v, left_on="tarih", right_on="date", by="player_id",
                      direction="backward", tolerance=pd.Timedelta(days=400))
    a["deger"] = a.market_value_in_eur.fillna(50_000).clip(lower=50_000) / 1e6
    k = a.groupby(["season", "player_club_id"]).apply(
        lambda x: np.average(x.deger, weights=x.minutes_played), include_groups=False)
    k = k.rename("kadro_deger").reset_index().rename(columns={"season": "sezon", "player_club_id": "takim_id"})
    k["kadro_goreli"] = k.kadro_deger / k.groupby("sezon").kadro_deger.transform("mean")
    k["kadro_sira"] = k.groupby("sezon").kadro_deger.rank(ascending=False)
    return k


def beklenen_puan(m, k):
    m = m.merge(k[["sezon", "takim_id", "kadro_deger", "kadro_goreli", "kadro_sira"]], on=["sezon", "takim_id"], how="left")
    r = k[["sezon", "takim_id", "kadro_deger"]].rename(columns={"takim_id": "rakip_id", "kadro_deger": "rakip_deger"})
    m = m.merge(r, on=["sezon", "rakip_id"], how="left")
    m["guc_farki"] = np.log(m.kadro_deger / m.rakip_deger)
    ok = m.guc_farki.notna()
    model = OrderedModel(m.loc[ok, "sonuc"], m.loc[ok, ["guc_farki", "ev"]], distr="logit").fit(method="bfgs", disp=False)
    p = np.asarray(model.predict(m.loc[ok, ["guc_farki", "ev"]]))
    m.loc[ok, "beklenen"] = 3 * p[:, 2] + p[:, 1]
    m["fark"] = m.puan - m.beklenen
    return m.sort_values(["takim_id", "tarih"]).reset_index(drop=True), model


def donemler(m):
    m = m.copy()
    m["yeni_donem"] = (m.hoca_anahtar != m.groupby("takim_id").hoca_anahtar.shift()) | (m.takim_id != m.takim_id.shift())
    m["donem_id"] = m.yeni_donem.cumsum()
    m["donem_mac_no"] = m.groupby("donem_id").cumcount() + 1
    m["sezon_mac_no"] = m.groupby(["takim_id", "sezon"]).cumcount() + 1
    d = m.groupby("donem_id").agg(
        takim_id=("takim_id", "first"), takim=("takim", "first"), hoca=("hoca", "first"),
        hoca_anahtar=("hoca_anahtar", "first"),
        baslangic=("tarih", "first"), bitis=("tarih", "last"), sezon=("sezon", "first"),
        ilk_sezon_mac_no=("sezon_mac_no", "first"), mac=("puan", "size"),
        puan_ort=("puan", "mean"), beklenen_ort=("beklenen", "mean"), fark=("fark", "mean"),
        kadro_goreli=("kadro_goreli", "first"), kadro_sira=("kadro_sira", "first")).reset_index()
    d["gecici"] = d.mac < 5
    d["sezon_ortasi"] = d.ilk_sezon_mac_no > 1
    # Daha önce Süper Lig'de maç yönetmiş mi (2012'den beri). İlk iki sezon için bilinmiyor.
    ilk = m.groupby("hoca_anahtar").tarih.min()
    d["ligi_biliyor"] = (d.baslangic > d.hoca_anahtar.map(ilk)).astype(float)
    d.loc[d.baslangic < "2014-07-01", "ligi_biliyor"] = np.nan
    d["takim_grubu"] = np.select([d.takim_id.isin(BUYUK4), d.kadro_sira <= 10], ["büyük dörtlü", "orta sıra"], "alt sıra")
    return m, d


def degisim_olaylari(m, d):
    """Her takım-sezon-maç için önceki ve sonraki 10 maçın ortalama farkı; sezon ortası değişiklikler işaretli."""
    satir = []
    gercek_degisim = set(d.loc[d.sezon_ortasi, "donem_id"])
    onceki_uzun = d.set_index("donem_id").mac.shift(1) >= 5     # bir önceki dönem geçici değil
    for (_, _), x in m.groupby(["takim_id", "sezon"]):
        f, dn, yeni = x.fark.to_numpy(), x.donem_id.to_numpy(), x.yeni_donem.to_numpy()
        for i in range(EN_AZ, len(x) - EN_AZ + 1):
            on, son = f[max(0, i - PENCERE):i], f[i:i + PENCERE]
            degisim = bool(yeni[i]) and dn[i] in gercek_degisim and bool(onceki_uzun.get(dn[i], False))
            # kontrol: o an ve önceki 10 maçta değişiklik yok. Sonraki maçlarda olabilir: "şimdi değiştirmemek"
            # ile kıyaslıyoruz. Geleceğe şart koymak (sonra da değişmesin) kontrolü iyimser yapar.
            temiz = not yeni[max(0, i - PENCERE) + 1:i + 1].any()
            satir.append(dict(takim_id=x.takim_id.iloc[0], takim=x.takim.iloc[0], sezon=x.sezon.iloc[0],
                              mac_no=i + 1, tarih=x.tarih.iloc[i], degisim=degisim, kontrol=temiz,
                              once_fark=np.nanmean(on), sonra_fark=np.nanmean(son),
                              once_puan=x.puan.iloc[max(0, i - PENCERE):i].mean(),
                              sonra_puan=x.puan.iloc[i:i + PENCERE].mean(),
                              kadro_sira=x.kadro_sira.iloc[0]))
    return pd.DataFrame(satir)


def eslestir(o, k=5, seed=0):
    """Her değişiklik için önceki farkı ve sezondaki zamanı en yakın k kontrol anı."""
    ev, kt = o[o.degisim], o[o.kontrol & ~o.degisim]
    sec = []
    for _, e in ev.iterrows():
        uzak = (kt.once_fark - e.once_fark).abs() / 0.1 + (kt.mac_no - e.mac_no).abs() / 5
        sec.append(kt.loc[uzak.nsmallest(k).index].assign(olay=e.name))
    return ev, pd.concat(sec)


if __name__ == "__main__":
    m, model = beklenen_puan(maclar(), kadro_degeri())
    print(model.summary().tables[1])
    ts = m.groupby(["sezon", "takim"]).agg(puan=("puan", "sum"), beklenen=("beklenen", "sum"))
    print(f"Sezon puanı ile beklenen puan korelasyonu: {ts.corr().iloc[0, 1]:.2f}")
    m, d = donemler(m)
    m.to_parquet(ISLENMIS / "hoca_maclar.parquet", index=False)
    d.to_parquet(ISLENMIS / "hoca_donemleri.parquet", index=False)
    o = degisim_olaylari(m, d)
    o.to_parquet(ISLENMIS / "hoca_degisim_pencereleri.parquet", index=False)
    ev, kt = eslestir(o)
    print(f"Sezon ortası hoca değişikliği: {len(ev)}")
    import statsmodels.formula.api as smf
    r = o[o.degisim | o.kontrol].assign(degisim=lambda x: x.degisim.astype(float),
                                        grup=lambda x: x.takim_id.astype(str) + "_" + x.sezon.astype(str))
    ols = smf.ols("sonra_fark ~ degisim + once_fark + mac_no", r).fit(cov_type="cluster", cov_kwds={"groups": r.grup})
    b, (alt, ust) = ols.params.degisim, ols.conf_int().loc["degisim"]
    print(f"Değişikliğin etkisi (regresyon): {b:+.2f} puan/maç, %95 aralık {alt:+.2f} / {ust:+.2f}")
    for ad, x in [("Hoca değiştirenler", ev), ("Aynı gidişte değiştirmeyenler", kt)]:
        print(f"{ad:32s} önceki 10 maç: {x.once_puan.mean():.2f} puan/maç (fark {x.once_fark.mean():+.2f})  "
              f"sonraki 10 maç: {x.sonra_puan.mean():.2f} (fark {x.sonra_fark.mean():+.2f})")
