"""Süper Lig'e gelen transferler için analiz tablosunu hazırlar.

Kaynak: transfermarkt-datasets (Kaggle: davidcariboo/player-scores, CC0).
Çıktı: veri/islenmis/tr1_transferler.parquet  (her satır = Süper Lig kulübüne bir transfer)

Hedef değişken (dakika_payi):
    Transfer tarihinden sezon sonuna kadar, yeni kulübün Süper Lig maçlarında
    oyuncunun oynadığı dakika / (o aralıktaki kulüp lig maçı sayısı x 90).
    Hiç forma giymeyen oyuncu 0 alır; yani hayatta kalma yanlılığı yoktur.
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parents[1]
HAM = KOK / "veri" / "ham" / "tablolar"   # src/indir.py buraya indirir
CIKTI = KOK / "veri" / "islenmis"
HEDEF_LIG = "TR1"
SEZON_ARALIGI = range(2015, 2026)  # 2015/16 ... 2025/26
BUYUK_DORT = {"Galatasaray", "Fenerbahce", "Besiktas", "Trabzonspor"}
ALTYAPI = r"(?:\bU\d{2}\b|\bYth\b|\bYouth\b|\bII\b|\bB\b|Primavera|\bSub-\d{2}\b|Reserve|Jgd)"


def tablo_oku(ad, **kw):
    return pd.read_csv(HAM / f"{ad}.csv", **kw)


def sezon_bul(tarih):
    """Avrupa sezonu: Temmuz ve sonrası o yılın sezonu, öncesi bir önceki yılın."""
    return np.where(tarih.dt.month >= 7, tarih.dt.year, tarih.dt.year - 1)


def lig_dakika_payi(app, oyun, oyuncu_kulup_aralik):
    """Her satır için (player_id, club_id, bas, bit) aralığında lig dakika payını hesaplar.

    oyun: club_id, game_id, date, competition_id (kulübün kendi lig maçları)
    """
    r = oyuncu_kulup_aralik.copy()
    # kulübün aralıktaki lig maçı sayısı
    m = r[["satir", "club_id", "bas", "bit", "lig"]].merge(
        oyun, left_on=["club_id", "lig"], right_on=["club_id", "competition_id"]
    )
    m = m[(m.date >= m.bas) & (m.date <= m.bit)]
    mac = m.groupby("satir").game_id.nunique().rename("kulup_mac")
    # oyuncunun bu maçlardaki dakikası
    a = m[["satir", "game_id"]].merge(r[["satir", "player_id"]], on="satir")
    a = a.merge(app[["game_id", "player_id", "minutes_played", "goals", "assists"]],
                on=["game_id", "player_id"])
    dk = a.groupby("satir").agg(dakika=("minutes_played", "sum"),
                                mac_oynadi=("game_id", "nunique"),
                                gol=("goals", "sum"), asist=("assists", "sum"))
    out = r[["satir"]].set_index("satir").join(mac).join(dk)
    out[["dakika", "mac_oynadi", "gol", "asist"]] = out[["dakika", "mac_oynadi", "gol", "asist"]].fillna(0)
    out["dakika_payi"] = out.dakika / (out.kulup_mac * 90)
    return out


def main():
    if not (HAM / "appearances.csv").exists():
        sys.exit(f"Veri yok: {HAM}  ->  önce: python src/indir.py")
    CIKTI.mkdir(parents=True, exist_ok=True)

    comp = tablo_oku("competitions")
    clubs = tablo_oku("clubs")
    players = tablo_oku("players", parse_dates=["date_of_birth", "contract_expiration_date"])
    players["country_of_citizenship"] = players.country_of_citizenship.replace({"Türkiye": "Turkey"})
    tr = tablo_oku("transfers", parse_dates=["transfer_date"])
    games = tablo_oku("games", parse_dates=["date"])
    app = tablo_oku("appearances", parse_dates=["date"],
                    usecols=["game_id", "player_id", "player_club_id", "date",
                             "competition_id", "minutes_played", "goals", "assists"])
    cg = tablo_oku("club_games", usecols=["game_id", "club_id", "own_manager_name"])

    ligler = comp[comp["type"] == "domestic_league"]
    # Dikkat: 2024'te eklenen 17 ligde sadece maç sonucu var, oyuncu satırı (appearances) yok.
    # Önceki dakika/gol gibi oyuncu özellikleri sadece bu listedeki liglerden hesaplanabilir.
    oyuncu_ligleri = set(app.competition_id.unique()) & set(ligler.competition_id)

    # Her kulübün lig maçları (ev + deplasman)
    lig_oyun = pd.concat([
        games[["game_id", "date", "competition_id", "home_club_id"]].rename(columns={"home_club_id": "club_id"}),
        games[["game_id", "date", "competition_id", "away_club_id"]].rename(columns={"away_club_id": "club_id"}),
    ])
    lig_oyun = lig_oyun[lig_oyun.competition_id.isin(ligler.competition_id)]

    # --- Süper Lig'e gelen transferler ---
    # Not: clubs.domestic_competition_id kulübün BUGÜNKÜ ligi. Transfer anındaki ligi
    # kulübün o tarihlerde gerçekten oynadığı maçlardan buluyoruz.
    tr1_kulupler = lig_oyun[lig_oyun.competition_id == HEDEF_LIG].club_id.unique()
    tr["sezon"] = np.where(tr.transfer_date.dt.month >= 6, tr.transfer_date.dt.year,
                           tr.transfer_date.dt.year - 1)
    t = tr[tr.to_club_id.isin(tr1_kulupler) & tr.sezon.isin(SEZON_ARALIGI)].copy()
    t = t[~t.from_club_name.str.contains(ALTYAPI, regex=True, na=False)]  # altyapıdan A takıma çıkış
    t = t.reset_index(drop=True)
    t["satir"] = t.index
    t["pencere"] = np.where(t.transfer_date.dt.month.isin([6, 7, 8, 9]), "yaz", "kis")
    t["sezon_sonu"] = pd.to_datetime((t.sezon + 1).astype(str) + "-06-30")

    # Geldiği lig: eski kulübün transferden önceki 365 günde en çok maç oynadığı lig
    m = t[["satir", "from_club_id", "transfer_date"]].merge(
        lig_oyun, left_on="from_club_id", right_on="club_id")
    m = m[(m.date < m.transfer_date) & (m.date >= m.transfer_date - pd.Timedelta(days=365))]
    t["from_lig"] = t.satir.map(m.groupby("satir").competition_id.agg(lambda s: s.mode().iat[0]))

    # Hedef: yeni kulüpte sezon sonuna kadar lig dakika payı
    hedef_aralik = pd.DataFrame({"satir": t.satir, "player_id": t.player_id, "club_id": t.to_club_id,
                                 "bas": t.transfer_date, "bit": t.sezon_sonu, "lig": HEDEF_LIG})
    h = lig_dakika_payi(app, lig_oyun, hedef_aralik).add_prefix("sonra_")
    t = t.join(h, on="satir")
    # Kulüp o sezon Süper Lig'de değilse (ör. 1. Lig'deyken yapılan transfer) çıkar;
    # lig içi transferleri de çıkar (ayrı bir soru)
    t = t[t.sonra_kulup_mac.fillna(0) > 0]
    t = t[t.from_lig.ne(HEDEF_LIG)].copy()

    # Kiralık işaretleri (veride ayrı kiralık sütunu yok, transfer zincirinden çıkarıyoruz)
    geri = tr[["player_id", "from_club_id", "to_club_id", "transfer_date"]]
    k = t[["satir", "player_id", "from_club_id", "to_club_id", "transfer_date"]].merge(
        geri, left_on=["player_id", "from_club_id", "to_club_id"],
        right_on=["player_id", "to_club_id", "from_club_id"], suffixes=("", "_g"))
    fark = (k.transfer_date_g - k.transfer_date).dt.days
    t["kiralik_donus"] = t.satir.isin(k[(fark < 0) & (fark > -800)].satir)
    t["muhtemel_kiralik_gelis"] = t.satir.isin(k[(fark > 0) & (fark < 400)].satir)
    t["serbest"] = t.from_club_name.str.contains("Without Club", na=False)

    # Öncesi: eski kulüpte transferden önceki 365 günde lig dakika payı (lig kapsamdaysa)
    onceki = t[t.from_lig.isin(oyuncu_ligleri)]
    once_aralik = pd.DataFrame({"satir": onceki.satir, "player_id": onceki.player_id,
                                "club_id": onceki.from_club_id,
                                "bas": onceki.transfer_date - pd.Timedelta(days=365),
                                "bit": onceki.transfer_date - pd.Timedelta(days=1),
                                "lig": onceki.from_lig})
    o = lig_dakika_payi(app, lig_oyun, once_aralik).add_prefix("once_")
    t = t.join(o, on="satir")

    # İkinci sezon: bir sonraki sezon aynı kulüpte lig maçına çıktı mı?
    ikinci = pd.DataFrame({"satir": t.satir, "player_id": t.player_id, "club_id": t.to_club_id,
                           "bas": t.sezon_sonu + pd.Timedelta(days=1),
                           "bit": t.sezon_sonu + pd.DateOffset(years=1), "lig": HEDEF_LIG})
    i2 = lig_dakika_payi(app, lig_oyun, ikinci)
    t["ikinci_sezon_dakika_payi"] = t.satir.map(i2.dakika_payi)
    t["ikinci_sezon_oynadi"] = t.satir.map(i2.dakika > 0).astype(float)
    t.loc[t.sezon >= 2025, ["ikinci_sezon_dakika_payi", "ikinci_sezon_oynadi"]] = np.nan  # henüz bilinmiyor

    # --- Oyuncu özellikleri ---
    p = players.set_index("player_id")
    t["yas"] = (t.transfer_date - t.player_id.map(p.date_of_birth)).dt.days / 365.25
    t["pozisyon"] = t.player_id.map(p.position)
    t["alt_pozisyon"] = t.player_id.map(p.sub_position)
    t["uyruk"] = t.player_id.map(p.country_of_citizenship)
    t["boy"] = t.player_id.map(p.height_in_cm)
    t["ayak"] = t.player_id.map(p.foot)
    t["turk"] = t.uyruk.eq("Turkey")
    t["log_deger"] = np.log10(t.market_value_in_eur.where(t.market_value_in_eur > 0))
    t["bedelli"] = t.transfer_fee.fillna(0) > 0
    t["log_bedel"] = np.log10(t.transfer_fee.where(t.transfer_fee > 0))
    t["buyuk_dort"] = t.to_club_name.str.contains("|".join(BUYUK_DORT), case=False, na=False)
    t["from_kapsamda"] = t.from_lig.isin(ligler.competition_id)

    # Daha önce Süper Lig'de oynamış mı?
    tr1_app = app[app.competition_id == HEDEF_LIG][["player_id", "date"]]
    ilk_tr1 = tr1_app.groupby("player_id").date.min()
    t["once_tr1_oynadi"] = t.player_id.map(ilk_tr1) < t.transfer_date

    # Yeni kulüpte aynı uyruktan takım arkadaşı sayısı (transfer sezonunda lig maçına çıkanlar)
    tr1_sezon = app[app.competition_id == HEDEF_LIG].copy()
    tr1_sezon["sezon"] = sezon_bul(tr1_sezon.date)
    tr1_sezon = tr1_sezon[["player_id", "player_club_id", "sezon"]].drop_duplicates()
    tr1_sezon["uyruk"] = tr1_sezon.player_id.map(p.country_of_citizenship)
    ayni = t[["satir", "player_id", "to_club_id", "sezon", "uyruk"]].merge(
        tr1_sezon, left_on=["to_club_id", "sezon", "uyruk"],
        right_on=["player_club_id", "sezon", "uyruk"], suffixes=("", "_arkadas"))
    ayni = ayni[ayni.player_id != ayni.player_id_arkadas]
    t["ayni_uyruk_arkadas"] = t.satir.map(ayni.groupby("satir").size()).fillna(0)

    # Kulüpteki yabancı sayısı (o sezon lig maçına çıkan yabancılar)
    yab = tr1_sezon[tr1_sezon.uyruk.ne("Turkey")].groupby(["player_club_id", "sezon"]).size()
    t["kulup_yabanci_sayisi"] = [yab.get((c, s), 0) for c, s in zip(t.to_club_id, t.sezon)]

    # Teknik direktör değişimi: transferden sonraki ilk 120 günde kulübün TD'si değişti mi?
    cgm = cg.merge(games[["game_id", "date"]], on="game_id")
    cgm = cgm[cgm.club_id.isin(t.to_club_id.unique())].sort_values("date")
    td_degisti = []
    for c, d in zip(t.to_club_id, t.transfer_date):
        x = cgm[(cgm.club_id == c) & (cgm.date >= d) & (cgm.date <= d + pd.Timedelta(days=120))]
        td_degisti.append(x.own_manager_name.dropna().nunique() > 1 if len(x) else np.nan)
    t["td_degisti_120g"] = td_degisti

    # Öncesi (geniş): kapsanan TÜM liglerde son 365 gündeki lig dakikası.
    # Kiralıkta başka kulüpte oynayan oyuncu, eski kulübünde 0 görünmesin diye.
    lig_app = app[app.competition_id.isin(ligler.competition_id) & app.competition_id.ne(HEDEF_LIG)]
    x = t[["satir", "player_id", "transfer_date"]].merge(
        lig_app[["player_id", "date", "minutes_played"]], on="player_id")
    x = x[(x.date < x.transfer_date) & (x.date >= x.transfer_date - pd.Timedelta(days=365))]
    t["once_tum_lig_dakika"] = t.satir.map(x.groupby("satir").minutes_played.sum()).fillna(0)
    # Bu dakika ancak oyuncunun son 1 yılda kapsanan bir ligde kulübü varsa anlamlı
    t["once_veri_var"] = t.from_lig.isin(oyuncu_ligleri) | t.satir.isin(x.satir)
    t["from_lig_oyuncu_verisi"] = t.from_lig.isin(oyuncu_ligleri)

    # Göreli değer: oyuncunun piyasa değeri, yeni kulübünün o sezon lig maçına çıkan
    # diğer oyuncularının değerleri arasında kaçıncı yüzdelikte?
    pv = tablo_oku("player_valuations", parse_dates=["date"], usecols=["player_id", "date", "market_value_in_eur"])
    pv = pv.sort_values("date")
    kadro = tr1_sezon.rename(columns={"player_id": "arkadas_id", "player_club_id": "to_club_id"})
    kadro = t[["satir", "player_id", "to_club_id", "sezon", "transfer_date"]].merge(kadro, on=["to_club_id", "sezon"])
    kadro = kadro[kadro.arkadas_id != kadro.player_id].sort_values("transfer_date")
    kadro = pd.merge_asof(kadro, pv.rename(columns={"player_id": "arkadas_id", "date": "transfer_date"}),
                          on="transfer_date", by="arkadas_id", direction="backward")
    deger = t.set_index("satir").market_value_in_eur
    kadro["oyuncu_deger"] = kadro.satir.map(deger)
    kadro["daha_ucuz"] = kadro.market_value_in_eur < kadro.oyuncu_deger
    g = kadro.dropna(subset=["market_value_in_eur"]).groupby("satir")
    t["kadro_deger_yuzdelik"] = t.satir.map(g.daha_ucuz.mean())
    t.loc[t.market_value_in_eur.isna(), "kadro_deger_yuzdelik"] = np.nan
    t["kadro_medyan_deger"] = t.satir.map(g.market_value_in_eur.median())

    t.to_parquet(CIKTI / "tr1_transferler.parquet", index=False)
    ligler.to_csv(CIKTI / "kapsanan_ligler.csv", index=False)
    print(f"{len(t)} transfer yazıldı -> {CIKTI}")


if __name__ == "__main__":
    main()
