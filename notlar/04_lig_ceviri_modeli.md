# Lig çeviri modeli: ilk sürüm

*16 Aralık 2026 · Kod: `src/lig_cevirisi.py` · Notebook: `notebooks/03_lig_ceviri_modeli.ipynb`*

## 1. Ne yaptık?

Bir oyuncunun A ligindeki gol + asist üretiminin Süper Lig'de neye dönüşeceğini tahmin eden bir model kurduk. Model sadece Süper Lig'e gelenlerden değil, **14 lig arasındaki bütün oyuncu-sezon geçişlerinden** öğreniyor. Aynı ligde kalan oyuncular, önceki üretimin ne kadarının sürdüğünü ve yaşın etkisini öğretiyor. Lig değiştiren oyuncular ise ligler arasındaki farkı öğretiyor. Her ligin tek bir katsayısı var. Böylece Danimarka'dan Süper Lig'e çok az doğrudan geçiş olsa bile, Danimarka→Hollanda→Süper Lig gibi zincirler üzerinden karşılaştırma yapılabiliyor.

Veri: 2013–2025 arasında **31.354 sezon çifti**. Bunların 3.716'sında oyuncu lig değiştirmiş, 465'i Süper Lig'e geliş, 215'i Süper Lig'den gidiş. Toplam 177 farklı lig çifti var. Kaleciler dahil değil. Önceki sezonda en az 900, sonraki sezonda en az 450 dakika şartı var.

## 2. Lig katsayıları

![Lig çevrim katsayıları](grafikler/lig_cevrim_katsayilari.png)

Katsayı, aynı oyuncu o ligden Süper Lig'e geçince gol + asist üretiminin kaç katına çıktığını gösteriyor. 1'den büyükse oyuncu Süper Lig'de daha çok üretiyor; yani o lig Süper Lig'den daha zor.

**Takım gücü hesaba katılmadan** (mavi), sıralama sezgiyle çok uyumlu:

- **Büyük 5 lig Süper Lig'den zor:** İngiltere 1,53, İspanya 1,36, İtalya 1,28, Fransa 1,18, Almanya 1,16.
- **Rusya, Ukrayna ve Portekiz neredeyse Süper Lig seviyesinde:** 0,98–1,02.
- **Belçika, Hollanda, Danimarka ve Yunanistan Süper Lig'den kolay:** 0,87–0,91. Yani Eredivisie'de 90 dakikada 0,50 üreten bir oyuncu Süper Lig'de yaklaşık 0,45 üretir.
- **İskoçya en kolay lig:** 0,81.

**Aynı göreli takım gücünde** (turuncu), katsayılar 1'e yaklaşıyor. Bu şu anlama geliyor: büyük liglerden gelenlerin Süper Lig'deki artışının önemli bir kısmı lig farkından değil, **zayıf takımdan güçlü takıma geçmekten** geliyor. Premier League'in alt sıralarındaki bir takımdan Galatasaray'a geçen oyuncu, daha çok topa sahip olan bir takımda oynuyor.

Bu turuncu katsayıları lig sıralaması olarak okumamak gerekiyor. Örneğin İskoçya ve Yunanistan'da birkaç kulüp ligi domine ediyor, bu yüzden oradaki "orta sıra takım" Süper Lig'deki orta sıra takımla aynı şey değil. Lig sıralaması için mavi katsayılar daha anlamlı. Tahminde ise turuncu versiyonu kullanıyoruz, çünkü orada takım bağlamı ayrıca giriyor.

Diğer etkiler:

- **Ortalamaya dönüş güçlü.** Önceki oran 2 katına çıkınca beklenen oran sadece 1,49 katına çıkıyor. Yani bir sezon çok iyi oynayan oyuncunun bir kısmı şans.
- **Yeni takımın gücü çok önemli.** Takımın göreli hücum gücü 1,0'dan 1,5'e çıkınca (orta sıradan büyük kulübe) beklenen üretim 1,39 katına çıkıyor.
- **Pozisyon farkı beklendiği gibi.** Orta saha oyuncusu aynı profildeki hücumcuya göre yaklaşık %28, defans oyuncusu yaklaşık %54 daha az gol + asist üretiyor.

## 3. Geri test

Her test sezonu (2021–2025) için model sadece önceki sezonlarla eğitildi. Değerlendirme, o sezon Süper Lig'e başka bir ligden gelen ve en az 450 dakika oynayan 195 oyuncu üzerinde yapıldı.

| Yöntem | 90 dk gol + asist hatası (MAE) | Sıra korelasyonu |
|---|---|---|
| Pozisyon ortalaması | 0,159 | 0,72 |
| Aynen devam (önceki oranı taşı) | 0,172 | 0,66 |
| Model, lig bilgisi yok | 0,131 | 0,76 |
| Model, lig var ama takım gücü yok | 0,142 | 0,74 |
| **Model, lig + takım gücü** | **0,127** | **0,77** |

Model hatayı pozisyon ortalamasına göre %20, "aynen devam" varsayımına göre %26 azaltıyor. Ama burada dürüst olmak gerekiyor. Takım bağlamı, ligden daha çok iş görüyor; lig bilgisi bunun üstüne sadece %3'lük bir iyileşme ekliyor. Takım gücü olmadan lig eklemek ise sonucu kötüleştiriyor. Yani "hangi ligden geliyor?" sorusu, "hangi takımdan hangi takıma geçiyor?" sorusuyla birlikte sorulmalı.

Bir de kalibrasyon sorunu var. Sezonlara göre toplam tahmin / gerçekleşen oranı 0,79 ile 1,07 arasında oynuyor. Model bazı sezonlar Süper Lig'e gelenlerin üretimini eksik tahmin ediyor. Yakın sezonlara daha çok ağırlık vermeyi denedik, ama işe yaramadı. Bu yüzden bunu kalıcı bir kayma değil, sezondan sezona değişen gürültü olarak görüyoruz.

## 4. Kullanım örneği

Kanat arayan bir kulüp düşünelim. Üç aday kâğıt üstünde aynı: 24 yaş, 2.500 dakika, 8 gol 6 asist (90 dakikada 0,50), orta sıra bir takımda oynuyorlar. Tek farkları ligleri. Dördüncü aday Premier League'de alt sıra bir takımda yedek: 1.200 dakika, 2 gol 2 asist (0,30). Bunlar gerçek oyuncular değil, profil örnekleri.

| Aday | Şimdi | Orta sıra Süper Lig kulübünde beklenen | Büyük kulüpte beklenen | Bir sezonda %80 gerçekleşme aralığı (orta sıra) |
|---|---|---|---|---|
| X · Hollanda | 0,50 | 0,45 (0,42–0,48) | 0,62 | 0,23–0,68 |
| Y · Belçika | 0,50 | 0,45 (0,42–0,48) | 0,63 | 0,23–0,68 |
| Z · Portekiz | 0,50 | 0,50 (0,47–0,53) | 0,70 | 0,27–0,72 |
| W · İngiltere, yedek | 0,30 | 0,47 (0,44–0,50) | 0,66 | 0,27–0,72 |

Buradan üç ders çıkıyor:

1. **Aynı kâğıt istatistiği, farklı lig, farklı beklenti.** Portekiz'den gelen aday, Hollanda ve Belçika'dan gelenlere göre yaklaşık %10 daha fazla üretir.
2. **Büyük ligin yedeği, küçük ligin yıldızıyla yarışabilir.** W'nin bugünkü üretimi diğerlerinin üçte ikisi kadar, ama Süper Lig'de beklentisi neredeyse aynı. Bu, notlardaki seçim etkisi bulgusunun sayısal karşılığı.
3. **Şans payı büyük.** Beklenen değerler arasındaki 0,05'lik farklar, bir sezonluk gerçekleşme aralığının (0,23–0,68) yanında küçük kalıyor. Araç bu yüzden tek bir sayı değil, aralık göstermeli. Kulübe söylenecek şey "X, Y'den kesin daha iyi" değil, "Z biraz önde, ama fark sezon şansının içinde" olmalı.

## 5. Sınırlar ve sonraki adımlar

- **Lig kapsamı:** Model şimdilik sadece oyuncu istatistiği olan 14 ligi biliyor. İkinci ligler, Avusturya, İsviçre, Polonya, Suudi Arabistan gibi koridorlar için API-Football ile veri genişletmek gerekiyor.
- **Sadece gol + asist:** Defans oyuncuları ve kaleciler için bu ölçü anlamsız. Onlar için dakika payı (oynar mı?) ve takım sonuçları gibi başka hedefler gerekiyor.
- **Tek boyutlu lig:** Her ligin tek katsayısı var. Sonraki adım, gol ve asist için ya da pozisyona göre ayrı katsayılar öğrenmek, yani ligin "karakterini" çok boyutlu temsil etmek. Proje özetindeki lig embedding'i fikri buraya oturuyor.
- **Araçta eksik iki parça:** "Oynar mı?" modelini ve benzer oyuncu aramasını bu modelle aynı karşılaştırma tablosunda birleştirmek.
