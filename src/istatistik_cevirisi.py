"""Her istatistik için lig çevirisi: oyuncunun A ligindeki değeri Süper Lig'de ne olur?

Gol + asist modelinin (lig_cevirisi.py) genelleştirilmiş hâli. Sadece önemli ligler, sadece
iki tarafında da detaylı istatistik olan sezon geçişleri, kaleciler hariç.

Üç tür istatistik:
- Sayı (gol, şut, kilit pas, top kapma...): Poisson, 90 dakika ofset.
      log E[sayı_sonra] = log(dk_sonra/90) + b·log(önceki oran, büzülmüş) + yaş + pozisyon
                          + takım gücü (önce/sonra) + s[hedef_lig] - s[kaynak_lig]
  Çevrim katsayısı k(A -> B) = exp(s_B - s_A): aynı oyuncunun B'de kaç katı ürettiği.
- Oran (ikili mücadele kazanma, çalım başarısı): Binom, logit ölçeğinde aynı yapı.
  Lig farkı yüzde puan olarak raporlanır.
- Reyting: ağırlıklı doğrusal regresyon, lig farkı puan olarak.

Önceki değer "büzülmüş" alınır: az dakikası olan oyuncunun oranı pozisyon ortalamasına çekilir.
"""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm

warnings.filterwarnings("ignore", category=RuntimeWarning)
KOK = Path(__file__).resolve().parents[1]
ISLENMIS = KOK / "veri" / "islenmis"
REFERANS = 203  # Süper Lig

# Süper Lig'e en az 10 oyuncu gönderen ve detaylı istatistiği olan ligler (gelenlerin ~%92'si)
ONEMLI_LIGLER = {
    203: "Süper Lig", 204: "TFF 1. Lig",
    39: "Premier League", 40: "Championship", 140: "La Liga", 141: "Segunda",
    135: "Serie A", 136: "Serie B", 78: "Bundesliga", 79: "2. Bundesliga", 61: "Ligue 1", 62: "Ligue 2",
    94: "Portekiz", 144: "Belçika", 88: "Hollanda", 235: "Rusya", 207: "İsviçre", 197: "Yunanistan",
    307: "Suudi Arabistan", 179: "İskoçya", 218: "Avusturya", 106: "Polonya", 283: "Romanya",
}
# Sadece ligler arası katsayı tablosu için eklenen Avrupa dışı ligler (çeviri modellerinde yok)
EK_LIGLER = {71: "Brezilya", 128: "Arjantin", 253: "MLS"}
LIG_ADLARI = {**ONEMLI_LIGLER, **EK_LIGLER}

SAYI = {  # ad: (sütun, görünen ad)
    "gol": ("gol", "Gol"), "asist": ("asist", "Asist"), "sut": ("sut", "Şut"),
    "isabetli_sut": ("isabetli_sut", "İsabetli şut"), "kilit_pas": ("kilit_pas", "Kilit pas"),
    "pas": ("pas", "Pas"), "top_kapma": ("top_kapma", "Top kapma"), "araya_girme": ("araya_girme", "Araya girme"),
    "blok": ("blok", "Blok"), "ikili_kazanilan": ("ikili_kazanilan", "Kazanılan ikili"),
    "calim_basarili": ("calim_basarili", "Başarılı çalım"), "faul_kazanilan": ("faul_kazanilan", "Kazanılan faul"),
    "faul_yapilan": ("faul_yapilan", "Yapılan faul"),
}
ORAN = {"ikili_oran": ("ikili_kazanilan", "ikili", "İkili kazanma %"),
        "calim_oran": ("calim_basarili", "calim_deneme", "Çalım başarısı %")}
REYTING = {"reyting": "Reyting"}


def veri(gecis=None, ligler=ONEMLI_LIGLER):
    d = pd.read_parquet(ISLENMIS / "api_gecisler.parquet") if gecis is None else gecis
    d = d[d.lig_once.isin(ligler) & d.lig_sonra.isin(ligler) & d.iki_taraf_detayli
          & (d.pozisyon_once != "Kaleci")].copy()
    d["pozisyon"] = d.pozisyon_once
    d["yas"] = d.yas_once
    return d.reset_index(drop=True)


# Etken önemi testinde birlikte çıkarılan girdiler ("lig" ayrıca lig katsayılarını kapatır)
GRUPLAR = {
    "onceki": ["onceki"], "dakika": ["log_dk_once"], "yas": ["yas", "yas2"],
    "pozisyon": ["orta_saha", "defans"], "kulup": ["kulup_degisti"],
    "eski_takim": ["takim_gol_once", "takim_pas_once"], "yeni_takim": ["takim_gol_sonra", "takim_pas_sonra"],
    "piyasa": ["log_deger", "deger_yok"], "lig": [],
}


class Ceviri:
    """tur: 'sayi', 'oran' ya da 'reyting'."""

    def __init__(self, istat, lig_etkisi=True, piyasa=False, cikar=()):
        """piyasa: Transfermarkt piyasa değerini girdi olarak ekler (geçişlerde 'deger_mn' gerekir).
        cikar: GRUPLAR'dan çıkarılacak girdi grupları (etken önemi testi için)."""
        self.istat = istat
        self.tur = "sayi" if istat in SAYI else "oran" if istat in ORAN else "reyting"
        self.lig_etkisi = lig_etkisi and "lig" not in cikar
        self.piyasa = piyasa
        self.cikar = tuple(cikar)

    # --- önceki değerin büzülmüş hâli ---
    def _onceki(self, d):
        if self.tur == "sayi":
            k = SAYI[self.istat][0]
            m = d.pozisyon.map(self.poz_ort)
            oran = (d[f"{k}_once"] + 3 * m) / (d.dk_once / 90 + 3)
            return np.log(oran + 1e-3)
        if self.tur == "oran":
            b, n, _ = ORAN[self.istat]
            m = d.pozisyon.map(self.poz_ort)
            p = (d[f"{b}_once"] + 20 * m) / (d[f"{n}_once"] + 20)
            return np.log(p / (1 - p))
        return d.reyting_once

    def _X(self, d):
        X = pd.DataFrame(index=d.index)
        X["sabit"] = 1.0
        X["onceki"] = self._onceki(d)
        X["log_dk_once"] = np.log(d.dk_once / 90)
        X["yas"] = d.yas - 26
        X["yas2"] = (d.yas - 26) ** 2
        X["orta_saha"] = (d.pozisyon == "Orta saha").astype(float)
        X["defans"] = (d.pozisyon == "Defans").astype(float)
        X["kulup_degisti"] = d.kulup_degisti.astype(float)
        for y in ("once", "sonra"):
            X[f"takim_gol_{y}"] = np.log(d[f"takim_gol_goreli_{y}"].fillna(1).clip(.3, 3))
            X[f"takim_pas_{y}"] = np.log(d[f"takim_pas_goreli_{y}"].fillna(1).clip(.3, 3))
        if self.piyasa:
            X["log_deger"] = np.log(d.deger_mn.clip(lower=0.025)).fillna(0)   # 1 M€ = 0
            X["deger_yok"] = d.deger_mn.isna().astype(float)
        for L in self.ligler:
            X[f"lig_{L}"] = (d.lig_sonra == L).astype(float) - (d.lig_once == L).astype(float)
        return X.drop(columns=[k for g in self.cikar for k in GRUPLAR.get(g, ()) if k in X])

    def _uygun(self, d):
        if self.tur == "sayi":
            k = SAYI[self.istat][0]
            return d[d[f"{k}_once"].notna() & d[f"{k}_sonra"].notna()]
        if self.tur == "oran":
            b, n, _ = ORAN[self.istat]
            return d[(d[f"{n}_once"] > 0) & (d[f"{n}_sonra"] >= 10)]
        return d[d.reyting_once.notna() & d.reyting_sonra.notna()]

    def fit(self, d):
        d = self._uygun(d)
        if self.tur == "sayi":
            k = SAYI[self.istat][0]
            self.poz_ort = d.groupby("pozisyon")[f"{k}_once"].sum() / (d.groupby("pozisyon").dk_once.sum() / 90)
        elif self.tur == "oran":
            b, n, _ = ORAN[self.istat]
            self.poz_ort = d.groupby("pozisyon")[f"{b}_once"].sum() / d.groupby("pozisyon")[f"{n}_once"].sum()
        self.ligler = sorted((set(d.lig_once) | set(d.lig_sonra)) - {REFERANS}) if self.lig_etkisi else []
        X = self._X(d)
        self.kolonlar = X.columns
        grup = {"groups": d.api_id.values}
        if self.tur == "sayi":
            k = SAYI[self.istat][0]
            m = sm.GLM(d[f"{k}_sonra"].values, X.values, family=sm.families.Poisson(),
                       offset=np.log(d.dk_sonra.values / 90))
        elif self.tur == "oran":
            b, n, _ = ORAN[self.istat]
            y = np.column_stack([d[f"{b}_sonra"].values, (d[f"{n}_sonra"] - d[f"{b}_sonra"]).values])
            m = sm.GLM(y, X.values, family=sm.families.Binomial())
        else:
            m = sm.WLS(d.reyting_sonra.values, X.values, weights=d.dk_sonra.values / 90)
        self.sonuc = m.fit(cov_type="cluster", cov_kwds=grup)
        self.params = pd.Series(self.sonuc.params, index=self.kolonlar)
        self.d = d
        return self

    def tahmin(self, d):
        """Sayı: 90 dk başına; oran: 0-1; reyting: puan."""
        eta = self._X(d)[self.kolonlar].values @ self.params.values
        if self.tur == "sayi":
            return np.exp(eta)
        if self.tur == "oran":
            return 1 / (1 + np.exp(-eta))
        return eta

    def gercek(self, d):
        if self.tur == "sayi":
            k = SAYI[self.istat][0]
            return d[f"{k}_sonra"] / d.dk_sonra * 90
        if self.tur == "oran":
            b, n, _ = ORAN[self.istat]
            return d[f"{b}_sonra"] / d[f"{n}_sonra"]
        return d.reyting_sonra

    def onceki_ham(self, d):
        """'Aynen devam' kıyası: önceki sezonun değeri."""
        if self.tur == "sayi":
            k = SAYI[self.istat][0]
            return d[f"{k}_once"] / d.dk_once * 90
        if self.tur == "oran":
            b, n, _ = ORAN[self.istat]
            return d[f"{b}_once"] / d[f"{n}_once"]
        return d.reyting_once

    def katsayilar(self, hedef=REFERANS):
        """Her lig için lig -> hedef farkı. Sayı: çarpan; oran: yüzde puan (ortalama oyuncuda); reyting: puan."""
        cov = pd.DataFrame(self.sonuc.cov_params(), index=self.kolonlar, columns=self.kolonlar)
        p_ort = None
        if self.tur == "oran":
            b, n, _ = ORAN[self.istat]
            p_ort = self.d[f"{b}_sonra"].sum() / self.d[f"{n}_sonra"].sum()
        satir = []
        for L in self.ligler + [REFERANS]:
            if L == hedef:
                continue
            v = pd.Series(0.0, index=self.kolonlar)
            if hedef != REFERANS: v[f"lig_{hedef}"] += 1
            if L != REFERANS: v[f"lig_{L}"] -= 1
            m, se = float(v @ self.params), float(np.sqrt(v @ cov @ v))
            if self.tur == "sayi":
                deger, alt, ust = np.exp(m), np.exp(m - 1.96 * se), np.exp(m + 1.96 * se)
            elif self.tur == "oran":
                lo = np.log(p_ort / (1 - p_ort))
                f = lambda z: (1 / (1 + np.exp(-(lo + z))) - p_ort) * 100
                deger, alt, ust = f(m), f(m - 1.96 * se), f(m + 1.96 * se)
            else:
                deger, alt, ust = m, m - 1.96 * se, m + 1.96 * se
            n_g = ((self.d.lig_once == L) & (self.d.lig_sonra == hedef)).sum()
            satir.append((L, LIG_ADLARI.get(L, L), deger, alt, ust, n_g))
        return pd.DataFrame(satir, columns=["lig", "ad", "deger", "alt", "ust", "dogrudan_gecis"])


def tum_istatistikler():
    return list(SAYI) + list(ORAN) + list(REYTING)


# Geri testte (2022-2026, Süper Lig'e gelenler) lig katsayısının işe yaradığı istatistikler.
# Diğerlerinde (pas, top kapma, araya girme, ikili, çalım, faul) lig katsayısı sonucu kötüleştirdi:
# bunlar ligden çok takımın oyun tarzına bağlı; o etki takım gücü değişkenleriyle zaten modelde.
LIG_ETKILI = {"gol", "asist", "isabetli_sut", "kilit_pas", "reyting"}


def secili_model(istat):
    return Ceviri(istat, lig_etkisi=istat in LIG_ETKILI)


def hepsini_kur(d=None):
    d = veri() if d is None else d
    return {s: secili_model(s).fit(d) for s in tum_istatistikler()}


def gorunen_ad(istat):
    return SAYI[istat][1] if istat in SAYI else ORAN[istat][2] if istat in ORAN else REYTING[istat]
