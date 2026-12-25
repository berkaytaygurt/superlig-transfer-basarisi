# Süper Lig'e hangi oyuncu alınmalı?

Bir kulüp iki aday arasında kaldı: biri Ligue 1'de, diğeri La Liga'da oynuyor. İkisinin sayıları doğrudan kıyaslanamaz, çünkü ligler ve takımlar farklı. Bu proje her adayın istatistiklerini Süper Lig'deki karşılığına çevirir ve adayları aynı radarda gösterir.

![Greenwood ve Muriqi radarı](notlar/grafikler/radar_greenwood_muriqi.png)

*Örnek: 2025/26 sezonundaki performanslarına göre iki hücumcu. 90 değeri, "Süper Lig hücumcularının %90'ından iyi" demek.*

## Nasıl çalışıyor?

1. 53 ligden oyuncuların sezon istatistikleri toplandı. Modelde Süper Lig ve ona en çok oyuncu gönderen 22 lig kullanılıyor.
2. 16 istatistik için ayrı model var: gol, asist, şut, kilit pas, pas, ikili mücadele, çalım, top kapma, reyting ve diğerleri.
3. Her model oyuncunun önceki sezonuna, yaşına, pozisyonuna, eski ve yeni takımının gücüne bakıyor. İşe yaradığı istatistiklerde lig katsayısı da ekleniyor.
4. Sonuç, aynı pozisyondaki Süper Lig oyuncularına göre yüzdeliğe çevriliyor.

## Ne kadar tutuyor?

2025/26 ve 2026/27 sezonları test için saklandı, model bu sezonları görmeden tahmin yaptı. Lig değiştiren 2.134 oyuncuda, "geçen sezon ne yaptıysa aynısını yapar" demekten ortalama %11 daha az yanıldı. En iyi sonuç reytingte (%20), ikili mücadelede ise kazanç yok.

## Öne çıkan bulgular

- Oyuncunun önceki sezonu en önemli bilgi. Ondan sonra pozisyonu ve gittiği takım geliyor.
- Lig katsayısının etkisi sanıldığından küçük. En çok, oyuncu daha güçlü bir lige geçerken işe yarıyor.
- Süper Lig'de sezon ortasında hoca değiştirmenin puana etkisi sıfırdan ayırt edilemiyor (221 değişiklik).
- Hocanın yabancı ya da Türk olması da genel olarak fark yaratmıyor.

## Sınırlar

- Model sadece bir önceki sezona bakıyor. Bu yüzden Salah gibi yıldızları fazla düşük tahmin etti.
- Yedek kalan oyuncular için fazla iyimser.
- Koşu mesafesi, xG ve konum verisi yok.

## Dosyalar

| Klasör | İçinde ne var |
|---|---|
| `notlar/` | Her adımın yöntemi, sonucu ve grafikleri |
| `notebooks/` | Veri keşfi, oynayan ve oynamayan transferler, ilk lig modeli |
| `src/` | Veri çekme, modeller, testler, radar ve hoca analizi |

Başlıca kodlar: `istatistik_cevirisi.py` (çeviri modelleri), `radar.py` (karşılaştırma), `lig_testi.py` (saklanmış sezon testi), `lig_matrisi.py` (lig çiftleri), `hoca_analiz.py` ve `hoca_tipleri.py` (hocalar).

## Çalıştırma

Veri repoda yok. Transfer verisi [transfermarkt-datasets](https://github.com/dcaribou/transfermarkt-datasets) projesinden (CC0), maç istatistikleri API-Football'dan geliyor. API için `.env` dosyasına `API_FOOTBALL_KEY=...` yazmak gerekiyor.

```
pip install pandas numpy scipy statsmodels scikit-learn matplotlib pyarrow
python src/indir.py
python src/veri_hazirla.py
python src/toplu_cek.py
python src/api_tablo.py
python src/api_veri.py
python src/radar.py
```
