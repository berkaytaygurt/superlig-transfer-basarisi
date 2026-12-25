"""transfermarkt-datasets tablolarını Kaggle'ın herkese açık linkinden indirir.

Kaggle hesabı gerekmez. Resmi R2 linki (pub-...r2.dev) bu ağdan TLS hatası veriyor,
bu yüzden Kaggle kopyası kullanılıyor: kaggle.com/datasets/davidcariboo/player-scores (CC0)
Kullanım:  python src/indir.py
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import shutil
import urllib.request

BASE = "https://www.kaggle.com/api/v1/datasets/download/davidcariboo/player-scores/"
HEDEF = Path(__file__).resolve().parents[1] / "veri" / "ham" / "tablolar"
TABLOLAR = ["competitions", "clubs", "players", "transfers", "games", "club_games", "appearances",
            "player_valuations", "game_events", "game_lineups"]
# game_events: gol, kart, oyuncu değişikliği (dakikalı); game_lineups: ilk 11, yedek, kaptan


def indir(ad):
    hedef = HEDEF / f"{ad}.csv"
    if hedef.exists():
        return ad, "zaten var"
    gecici = hedef.with_suffix(".part")
    with urllib.request.urlopen(BASE + f"{ad}.csv", timeout=120) as r, open(gecici, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(gecici, hedef)
    return ad, f"{hedef.stat().st_size / 1e6:.1f} MB"


if __name__ == "__main__":
    HEDEF.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        for ad, durum in ex.map(indir, TABLOLAR):
            print(ad, durum)
