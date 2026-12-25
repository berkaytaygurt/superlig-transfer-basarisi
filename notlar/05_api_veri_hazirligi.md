# API-Football verisi: hazırlık

*17 Aralık 2026 · Kod: `src/api_football.py`, `src/toplu_cek.py`, `src/api_tablo.py`, `src/api_veri.py`*

## Ne var?

53 lig, 2015–2026, 596 lig-sezonun 449'u çekildi. Kalanlar küçük liglerin 2015–2020 sezonları. Temizlenmiş tabloda 216.418 oyuncu-sezon satırı var. Bunlardan 73.807 sezon geçişi çıkıyor (önceki sezonda en az 900, sonrakinde en az 450 dakika). Geçişlerin 15.497'sinde oyuncu lig değiştiriyor ve 840'ı Süper Lig'e geliş. Bu 840 gelişin 681'inde iki tarafta da detaylı istatistik var.

Süper Lig'e yeni gelip ciddi süre alan oyuncuların önceki sezon verisi elimizde: 2024/25'te %92, 2025/26'da %95, 2026/27'de %92.

## Detaylı istatistik her ligde aynı yıldan başlamıyor

Pas, ikili mücadele, şut ve top kapma gibi istatistikler şu liglerde 2015'ten beri var: büyük 5 lig, Süper Lig, Championship, Hollanda, Portekiz ve Avusturya. İspanya Segunda, Fransa Ligue 2, 2. Bundesliga ve Rusya'da 2016'dan, Danimarka, İsviçre, İskoçya ve Serie B'de 2019'dan, Belçika ve TFF 1. Lig'de 2020'den başlıyor. Diğer liglerin çoğunda 2021–2023 arasında başlıyor. TFF 2. Lig, Azerbaycan, Fas, Slovenya, Avusturya 2. Liga ve İsviçre Challenge League'de hiç yok.

Bu yüzden kalan çekimin (küçük liglerin 2015–2020 sezonları) değeri düşük: o yıllarda bu liglerde sadece dakika, gol ve asist var.

## Veri tuzakları ve çözümleri

1. **Boş = 0.** API sıfırı çoğu zaman boş gönderiyor. Detaylı istatistiği olan lig-sezonlarda boş değerler 0 sayıldı. Detayı olmayan lig-sezonlarda boş bırakıldı.
2. **Kopya kayıtlar.** Sezon sonunda takım değiştiren oyuncunun istatistiği iki takımın altına kopyalanıyor (1.135 satır). Biri tutuldu, `takim_belirsiz` ile işaretlendi.
3. **Eksik maçlar.** Bazı oyuncularda maçların bir kısmı yok. 90 dakika başına oranlar bundan etkilenmiyor; toplamlar ve dakika payı için Transfermarkt kullanılacak.
4. **Pas isabeti.** Sezon toplamında çoğunlukla boş. Maç bazında var; gerekirse ayrıca çekilecek.
5. **Takvim yılı ligleri.** Brezilya, Arjantin, MLS, Japonya, Kore, Norveç ve İsveç'te takvim yılı y, Avrupa'nın (y−1)/y sezonundan sonraki dönem sayıldı.

## Takım gücü

API'de takım istatistiği çekmedik. Takım gücünü oyuncu toplamlarından hesapladık: takımın maç başına golü ve pası, lig ortalamasına oranla. Süper Lig 2024/25'te Galatasaray 1,90, Fenerbahçe 1,71, Adana Demirspor ve Bodrum 0,47. Pas oranı, topa sahip olmanın kaba bir göstergesi olarak kullanılacak.
