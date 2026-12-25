"""Lig çeviri modeli: bir oyuncunun A ligindeki üretimi, B liginde ne olur?

Fikir
-----
Oyuncu-sezon çiftlerinden (s sezonu -> s+1 sezonu) öğreniyoruz. Hedef, s+1 sezonundaki
lig gol + asist sayısı. Poisson regresyonu, dakika ofset olarak giriyor:

    log E[GA_sonra] = log(dk_sonra / 90) + b*log(önceki oran) + yaş + pozisyon + ...
                      + s[hedef_lig] - s[kaynak_lig]

Her ligin tek bir "üretim kolaylığı" katsayısı (s) var; Süper Lig referans (s = 0).
Aynı ligde kalanlar için s farkı 0 olur; onlar önceki üretimin ne kadar sürdüğünü
(b) ve yaş etkisini öğretir. Lig değiştirenler ise s'leri öğretir. Böylece hiç doğrudan
transfer olmayan iki lig bile ara ligler üzerinden karşılaştırılabilir.

Çevrim katsayısı  k(A -> B) = exp(s_B - s_A).  Örneğin k = 1,6, "aynı oyuncu B'de
%60 daha fazla gol + asist üretir" demek.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

KOK = Path(__file__).resolve().parents[1]
HAM = KOK / "veri" / "ham" / "tablolar"
REFERANS = "TR1"
MIN_ONCE, MIN_SONRA = 900, 450
LIG_AD = {"GB1": "İngiltere", "ES1": "İspanya", "IT1": "İtalya", "L1": "Almanya", "FR1": "Fransa",
          "PO1": "Portekiz", "NL1": "Hollanda", "BE1": "Belçika", "GR1": "Yunanistan", "RU1": "Rusya",
          "UKR1": "Ukrayna", "DK1": "Danimarka", "SC1": "İskoçya", "TR1": "Türkiye"}


# ---------------------------------------------------------------------------
# Veri
# ---------------------------------------------------------------------------
def sezon_tablosu():
    """Oyuncu x sezon: ana ligi (en çok dakika), dakika, gol, asist, kulüp, takım gücü."""
    comp = pd.read_csv(HAM / "competitions.csv")
    ligler = set(comp[comp.type == "domestic_league"].competition_id)
    a = pd.read_csv(HAM / "appearances.csv", parse_dates=["date"],
                    usecols=["player_id", "player_club_id", "date", "competition_id",
                             "minutes_played", "goals", "assists"])
    a = a[a.competition_id.isin(ligler)]
    a["sezon"] = np.where(a.date.dt.month >= 7, a.date.dt.year, a.date.dt.year - 1)

    s = a.groupby(["player_id", "sezon", "competition_id"]).agg(
        dk=("minutes_played", "sum"), gol=("goals", "sum"), asist=("assists", "sum"),
        kulup=("player_club_id", lambda x: x.value_counts().index[0])).reset_index()
    s = s.sort_values("dk", ascending=False).drop_duplicates(["player_id", "sezon"])  # ana lig
    s["ga"] = s.gol + s.asist

    # Takım gücü: kulübün o sezon maç başına lig golü / ligin ortalaması
    g = pd.read_csv(HAM / "games.csv", usecols=["competition_id", "season", "home_club_id", "away_club_id",
                                                 "home_club_goals", "away_club_goals"])
    g = g[g.competition_id.isin(ligler)]
    tg = pd.concat([
        g.rename(columns={"home_club_id": "kulup", "home_club_goals": "gf"})[["competition_id", "season", "kulup", "gf"]],
        g.rename(columns={"away_club_id": "kulup", "away_club_goals": "gf"})[["competition_id", "season", "kulup", "gf"]]])
    tg = tg.groupby(["competition_id", "season", "kulup"]).gf.mean().rename("takim_gf").reset_index()
    tg["takim_gf_goreli"] = tg.takim_gf / tg.groupby(["competition_id", "season"]).takim_gf.transform("mean")
    s = s.merge(tg.rename(columns={"season": "sezon"}), on=["competition_id", "sezon", "kulup"], how="left")

    p = pd.read_csv(HAM / "players.csv", usecols=["player_id", "position", "date_of_birth"], parse_dates=["date_of_birth"])
    s = s.merge(p, on="player_id", how="left")
    s["yas"] = (pd.to_datetime(s.sezon.astype(str) + "-09-01") - s.date_of_birth).dt.days / 365.25
    return s


def gecis_tablosu(s=None):
    """s -> s+1 sezon çiftleri. Hem lig değiştirenler hem aynı ligde kalanlar."""
    if s is None:
        s = sezon_tablosu()
    once = s.add_suffix("_once").rename(columns={"player_id_once": "player_id", "sezon_once": "sezon"})
    sonra = s.add_suffix("_sonra").rename(columns={"player_id_sonra": "player_id", "sezon_sonra": "sezon"})
    sonra["sezon"] -= 1
    d = once.merge(sonra, on=["player_id", "sezon"])
    d = d[(d.dk_once >= MIN_ONCE) & (d.dk_sonra >= MIN_SONRA)]
    d = d[d.position_once.isin(["Attack", "Midfield", "Defender"])]
    d = d.rename(columns={"competition_id_once": "lig_once", "competition_id_sonra": "lig_sonra",
                          "position_once": "pozisyon", "yas_once": "yas"})
    d = d[d.yas.between(15, 45)]  # doğum tarihi eksik ya da hatalı olanlar
    d["sezon_sonra"] = d.sezon + 1
    d["lig_degisti"] = d.lig_once != d.lig_sonra
    d["kulup_degisti"] = d.kulup_once != d.kulup_sonra
    return d.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
class CeviriModeli:
    def __init__(self, takim_gucu=True, lig_etkisi=True, yari_omur=None):
        self.takim_gucu = takim_gucu
        self.lig_etkisi = lig_etkisi  # False: kıyas modeli (ligler arası fark yokmuş gibi)
        self.yari_omur = yari_omur    # sezon cinsinden; verilirse yakın sezonlar daha ağır basar

    def _X(self, d):
        X = pd.DataFrame(index=d.index)
        X["sabit"] = 1.0
        oran_once = d.ga_once / (d.dk_once / 90)
        X["log_oran_once"] = np.log(oran_once + 0.05)
        X["log_dk_once"] = np.log(d.dk_once / 90)
        X["yas"] = d.yas - 26
        X["yas2"] = (d.yas - 26) ** 2
        X["orta_saha"] = (d.pozisyon == "Midfield").astype(float)
        X["defans"] = (d.pozisyon == "Defender").astype(float)
        X["kulup_degisti"] = d.kulup_degisti.astype(float)
        if self.takim_gucu:
            X["log_takim_once"] = np.log(d.takim_gf_goreli_once.fillna(1).clip(.3, 3))
            X["log_takim_sonra"] = np.log(d.takim_gf_goreli_sonra.fillna(1).clip(.3, 3))
        for L in self.ligler:
            X[f"lig_{L}"] = (d.lig_sonra == L).astype(float) - (d.lig_once == L).astype(float)
        return X

    def fit(self, d):
        self.ligler = sorted((set(d.lig_once) | set(d.lig_sonra)) - {REFERANS}) if self.lig_etkisi else []
        X = self._X(d)
        self.kolonlar = X.columns
        agirlik = None
        if self.yari_omur:
            agirlik = 0.5 ** ((d.sezon_sonra.max() - d.sezon_sonra.values) / self.yari_omur)
        glm = sm.GLM(d.ga_sonra.values, X.values, family=sm.families.Poisson(),
                     offset=np.log(d.dk_sonra.values / 90), var_weights=agirlik)
        # Aynı oyuncunun birden çok sezonu var: oyuncuya göre kümelenmiş standart hata
        self.sonuc = glm.fit(cov_type="cluster", cov_kwds={"groups": d.player_id.values})
        self.params = pd.Series(self.sonuc.params, index=self.kolonlar)
        self.d_egitim = d
        return self

    def oran(self, d):
        """Beklenen 90 dakikada gol + asist."""
        X = self._X(d)[self.kolonlar]
        return np.exp(X.values @ self.params.values)

    def oran_araligi(self, d, alpha=0.05):
        """Beklenen oran ve %95 güven aralığı (ortalama için, delta yöntemi)."""
        X = self._X(d)[self.kolonlar].values
        eta = X @ self.params.values
        cov = self.sonuc.cov_params()
        se = np.sqrt(np.einsum("ij,jk,ik->i", X, cov, X))
        z = 1.959964
        return np.exp(eta), np.exp(eta - z * se), np.exp(eta + z * se)

    def gerceklesme_araligi(self, d, dakika=2000, q=(0.1, 0.9), n_sim=4000, seed=0):
        """Bir sezon `dakika` oynarsa gerçekleşecek 90 dk gol + asistin aralığı.
        Hem model belirsizliğini (katsayılar) hem şansı (aşırı yayılımlı Poisson) içerir."""
        rng = np.random.default_rng(seed)
        X = self._X(d)[self.kolonlar].values
        beta = rng.multivariate_normal(self.params.values, self.sonuc.cov_params(), n_sim)
        mu = np.exp(X @ beta.T) * dakika / 90                      # (aday, sim)
        phi = max(self.sonuc.pearson_chi2 / self.sonuc.df_resid, 1.01)
        r = mu / (phi - 1)                                         # var = phi * mu
        sayim = rng.negative_binomial(r, r / (r + mu))
        oran = sayim / (dakika / 90)
        return np.quantile(oran, q[0], axis=1), np.quantile(oran, q[1], axis=1)

    def katsayilar(self, hedef=REFERANS):
        """Her lig için  k(lig -> hedef) = exp(s_hedef - s_lig)  ve %95 aralık."""
        cov = pd.DataFrame(self.sonuc.cov_params(), index=self.kolonlar, columns=self.kolonlar)
        satir = []
        for L in self.ligler + [REFERANS]:
            if L == hedef:
                continue
            v = pd.Series(0.0, index=self.kolonlar)
            if hedef != REFERANS: v[f"lig_{hedef}"] += 1
            if L != REFERANS: v[f"lig_{L}"] -= 1
            m, se = v @ self.params, np.sqrt(v @ cov @ v)
            n_dogrudan = ((self.d_egitim.lig_once == L) & (self.d_egitim.lig_sonra == hedef)).sum()
            n_lig = (self.d_egitim.lig_degisti & ((self.d_egitim.lig_once == L) | (self.d_egitim.lig_sonra == L))).sum()
            satir.append((L, LIG_AD.get(L, L), np.exp(m), np.exp(m - 1.96 * se), np.exp(m + 1.96 * se), n_dogrudan, n_lig))
        return pd.DataFrame(satir, columns=["lig", "ad", "katsayi", "alt", "ust", "dogrudan_gecis", "lig_gecis_toplam"]
                            ).sort_values("katsayi", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Kullanım: adayları karşılaştır
# ---------------------------------------------------------------------------
def aday_satiri(lig, yas, pozisyon, dk, gol, asist, takim_goreli=1.0, hedef_lig=REFERANS, hedef_takim_goreli=1.0):
    """Bir adayı modelin beklediği biçime çevirir. Sonraki sezon için 90 dakikalık birim kullanılır."""
    return dict(lig_once=lig, lig_sonra=hedef_lig, yas=yas, pozisyon=pozisyon, dk_once=dk, ga_once=gol + asist,
                takim_gf_goreli_once=takim_goreli, takim_gf_goreli_sonra=hedef_takim_goreli,
                kulup_degisti=True, dk_sonra=90.0)


def karsilastir(model, adaylar, sezon_dakikasi=2000):
    """adaylar: {ad: aday_satiri(...)} sözlüğü.

    Döner: şimdiki 90 dk gol + asist, Süper Lig'de beklenen değer ve %95 güven aralığı
    (ortalama için), bir sezon `sezon_dakikasi` oynarsa %80 gerçekleşme aralığı,
    lig katsayısı ve o ligden doğrudan geçiş sayısı (az geçiş = daha az güven)."""
    d = pd.DataFrame(list(adaylar.values()), index=list(adaylar.keys()))
    oran, alt, ust = model.oran_araligi(d)
    g_alt, g_ust = model.gerceklesme_araligi(d, dakika=sezon_dakikasi)
    k = model.katsayilar(hedef=d.lig_sonra.iloc[0]).set_index("lig")
    return pd.DataFrame({
        "lig": d.lig_once.map(LIG_AD),
        "simdiki_ga90": d.ga_once / (d.dk_once / 90),
        "beklenen_ga90": oran, "beklenen_alt_%95": alt, "beklenen_ust_%95": ust,
        "sezon_gerceklesme_%10": g_alt, "sezon_gerceklesme_%90": g_ust,
        "lig_katsayisi": d.lig_once.map(k.katsayi),
        "bu_ligden_dogrudan_gecis": d.lig_once.map(k.dogrudan_gecis),
    }, index=d.index)
