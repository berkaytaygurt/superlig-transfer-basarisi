# Araştırma ve ilk bulgular

*16 Aralık 2026 · Aşama 0 (veri keşfi) sonu*

Bu notta üç şey var: literatürde neyin yapıldığı ve neyin boş kaldığı, verinin bize gerçekte ne verdiği, ve ilk korelasyonlardan çıkan dersler. Sayıların hepsi `notebooks/01_veri_kesfi.ipynb` içinde tekrar üretilebiliyor.

---

## 1. Kısa özet

- **Proje yapılabilir.** 2020/21–2025/26 arasında Süper Lig'e dışarıdan gelen **977 temiz transfer** var. Bunların yaklaşık yarısında (%48) oyuncunun önceki sezon dakikası da hesaplanabiliyor. Bu sayı, özetteki "birkaç yüz" eşiğinin rahatça üstünde.
- **Hayatta kalma yanlılığı gerçek ve büyük.** Örneklemin **%50'si** ilk sezonunda 1.000 dakikaya ulaşamıyor. Yani Transfer Portal tarzı bir tasarım, transferlerin yarısını baştan dışarıda bırakırdı. Bizim hedefimiz bu yarıyı da tutuyor.
- **En güçlü sinyaller:** yaş (ρ = +0,36), oyuncunun yeni kadrodaki değer sırası (+0,35) ve Türk oyuncu olmak (−0,36). Basit bir doğrusal model bile 2024–2025 test sezonlarında hatayı %15 azaltıyor, ama açıklanan varyans düşük (R² = 0,18). Yani hem öğrenilecek sinyal var hem de iyileştirme payı büyük.
- **Geldiği lig, dakika payını şaşırtıcı derecede az belirliyor.** Bunun nedeni büyük ihtimalle seçim etkisi. Kulüpler güçlü ligden yedek oyuncu, zayıf ligden ilk 11 oyuncusu alıyor. Bu, projenin en ilginç sorularından biri haline geldi (bkz. 5.2).
- **Veride üç büyük tuzak var:** transfer tablosu 2021 öncesinde çok eksik, kulübün ligi "bugünkü" ligi olarak yazılı ve kiralıklar ayrı işaretlenmiyor. Üçünü de kodda ele aldık.

---

## 2. Literatürde ne var, ne eksik?

Proje özetindeki tabloya şu çalışmaları ekledik:

- **Ćwiklinski vd., 2021 (Entropy)** "başarılı transfer" için üç ayrı tanım yapıyor ve Random Forest ile sınıflandırıyor. Ancak veri seti sadece 46 oyuncudan oluşuyor; yani yöntem fikri var, ölçek yok. ([MDPI](https://www.mdpi.com/1099-4300/23/1/90))
- **Dieles, Mattsson ve Takes, 2024 (Applied Network Science)** Avrupa transfer piyasasını ağ olarak kuruyor ve kulübün ağdaki konumunu lig başarısıyla ilişkilendiriyor. Ligleri düğüm olarak alan bir gömme (embedding) çalışması değil, ama bizim "lig embedding'i" fikrimize en yakın yayın. ([DOAJ](https://doaj.org/article/236871e0b9f740c18028567f3b7e2f14))
- **GlickoSoccer**'ın verisi flashscore.com'dan geliyor ve yaklaşık 366.000 maçla 2010/11–2022/23 arasındaki birinci ve ikinci ligleri kapsıyor. Bu yüzden kod açık olsa da verisi açık değil. Aynı veriyi üretmek, flashscore'un kullanım şartlarına takılabilir. ([arXiv 2310.11459](https://arxiv.org/abs/2310.11459))
- **Uyum literatürü** (FIFPRO raporu, İngiltere'ye gelen oyuncuların otobiyografileri üzerine çalışmalar) dil, aile, medya baskısı ve teknik direktör desteğini öne çıkarıyor. Fakat bunlar nitel çalışmalar; etkiyi sayıyla ölçen bir çalışma bulamadık.

Taramamızda **iki boşluk** net olarak doğrulandı. Birincisi, transfer sonrası *dakika payını* hedef alan bir model yok; çalışmaların hepsi oynayanların performansına bakıyor. İkincisi, ligleri transfer ağından öğrenilen vektörlerle temsil eden bir çalışma çıkmadı. Bu ikisi projenin akademik katkısı olabilir. Tabii taramamız birkaç arama ile sınırlı; tez aşamasında Google Scholar'da "Cox proportional hazards football transfer" ve "graph embedding football leagues" gibi aramalarla tekrar kontrol etmek gerekiyor.

---

## 3. Veri erişimi: ne çalışıyor, ne çalışmıyor?

### transfermarkt-datasets (ana kaynak)

- **Lisans CC0**, rahat kullanılabilir. Ama altta yatan veri Transfermarkt'a ait; yayın yaparken bunu belirtmek iyi olur.
- **Resmi indirme linki (r2.dev) bu ağdan açılmıyor.** TLS seviyesinde hata veriyor, büyük ihtimalle servis sağlayıcı engeli. Buna karşılık **Kaggle'ın herkese açık linki hesap gerektirmeden çalışıyor** ve tabloları tek tek indirebiliyor. `src/indir.py` bunu yapıyor.
- **Güncelleme 6 Temmuz 2026'da durmuş.** Dolayısıyla 2025/26 sezonu tam, 2026/27 hiç yok. Canlı test için bu sezonun dakikalarını başka yoldan toplamamız gerekecek.
- **31 birinci lig var, hiç ikinci lig yok.** Bunların 14'ünde (Süper Lig, büyük 5, Portekiz, Hollanda, Belçika, İskoçya, Yunanistan, Danimarka, Rusya, Ukrayna) 2012'den beri tam geçmiş bulunuyor. Diğer 17 lig (Avusturya, İsviçre, Polonya, Çekya, Sırbistan, Romanya, Suudi Arabistan, Brezilya, MLS vb.) sadece 2024/25'ten itibaren veride. Üstelik bu 17 ligde **sadece maç sonuçları var, oyuncu istatistiği (dakika, gol, asist) hiç yok**. Yani oyuncu düzeyinde kullanılabilen lig sayısı aslında 14. Ayrıca 2. Bundesliga'dan veya TFF 1. Lig'den gelen bir oyuncunun önceki dakikası bu veride yok.

![Transfer kaydı kapsamı](grafikler/transfer_kaydi_kapsami.png)

### Üç tuzak

1. **Transfer tablosu eski yıllarda eksik.** Süper Lig'de yeni bir kulüpte forma giyen oyuncuların transfer kaydı olma oranı 2015/16'da %18, 2021/22'de %58, 2023/24'te %88. Transfer kaydı yoksa, o oyuncu hiç oynamadığında onu göremeyiz. Bu yüzden ana örneklemi 2020/21 ile başlattık. Not: bu oran sadece oynayanlar üzerinden ölçülebiliyor. Hiç oynamayanlar arasında kapsam daha da düşük olabilir; bu yüzden "hiç oynamayan %8" oranı büyük ihtimalle gerçeğin altında.
2. **Kulübün ligi, bugünkü ligi olarak yazılı.** Örneğin Hull City veri setinde "Premier League" kulübü görünüyor, ama transferlerin çoğu Championship'teyken yapılmış. Bu yüzden kulübün ligini transferden önceki 365 günde gerçekten oynadığı maçlardan buluyoruz.
3. **Kiralık bilgisi yok.** Bunu transfer zincirinden çıkarıyoruz: A→B transferinden sonra B→A geliyorsa ikincisi "kiralıktan dönüş", 400 gün içinde geri dönüş varsa ilki "muhtemel kiralık". 2015–2025 arasındaki 1.830 satırın 592'si kiralıktan dönüş çıktı. Bunlar yeni transfer olmadığı için ana analizden çıkarıldı.

### Diğer kaynaklar

| Kaynak | Durum | Ne için |
|---|---|---|
| Kaggle `game_lineups` tablosu (aynı veri seti) | İndirilebilir, henüz indirmedik | Yedek kulübesi bilgisi: "kadroda ama oynamadı" ile "kadroya hiç girmedi" ayrımı |
| ClubElo API (api.clubelo.com) | Bu ağdan zaman aşımı | Kulüp gücü için hazır Elo; başka ağdan denenmeli |
| Wyscout açık verisi (Pappalardo vd., 2019) | CC BY 4.0, figshare | 2017/18, 7 turnuva; Süper Lig yok. Event tabanlı özellik denemesi için |
| StatsBomb Open Data | Açık | Seçili turnuvalar; ileride gelişmiş metrik denemesi |
| TFF resmi sitesi (maç kâğıtları) | Kullanım şartları kontrol edilmeli | 2026/27 canlı testi ve 1. Lig dakikaları için en doğal kaynak |

---

## 4. İlk bulgular

Ana örneklem: 2020/21–2025/26, Süper Lig dışından Süper Lig kulübüne, kiralıktan dönüşler ve altyapıdan çıkanlar hariç, **977 transfer**.

### 4.1 Hedef değişken

İlk sezon dakika payının ortalaması %40. Transferlerin %8'i hiç forma giymiyor ve %0–5 aralığında belirgin bir yığılma var. Bu aralığın üstünde ise dağılım neredeyse düz. Bu şekil, hedefi tek bir regresyonla değil, iki parçalı modellemenin daha doğru olabileceğini gösteriyor (bkz. 5.1).

![Dakika payı dağılımı](grafikler/dakika_payi_dagilimi.png)

### 4.2 Korelasyonlar

![Korelasyonlar](grafikler/korelasyonlar.png)

Grafikten okunanlar şöyle:

- **Yaş pozitif (ρ = +0,36).** Kulüpler yaşlı ve deneyimli yabancıyı oynatmak için alıyor, genç oyuncuyu ise geleceğe yatırım olarak alıyor. İlişki doğrusal değil: yabancılarda 24 yaşından sonra artış neredeyse duruyor (%47 → %49 → %50).
- **Göreli değer, mutlak değerden daha anlamlı.** Oyuncunun yeni kadrodaki değer yüzdeliği +0,35, ham piyasa değeri ise +0,29. Kulübün kendi kadro değeri ise hiç ilişkili değil (ρ ≈ 0). Kısacası "pahalı oyuncu oynar" değil, "**kadrodakilerden daha değerli** oyuncu oynar". Büyük dört kulübüne gelmek tek başına bir şey söylemiyor.
- **Türk oyuncu olmak güçlü negatif (ρ = −0,36).** Bu kısmen yaştan geliyor, çünkü kapsam dışından gelen Türk oyuncuların yaş ortalaması 23. Ama aynı yaş grubunda da fark sürüyor. Örneğin 24–27 yaş arasında yabancıların ilk sezon payı %47, Türklerin %28. Muhtemel açıklama yabancı kuralı: 10+4 sınırı yüzünden yabancı kontenjanı kıt, bu yüzden kulüpler sadece oynatacağı yabancıyı alıyor. Türk oyuncu ise kadro derinliği ve yerli sayısı için de alınabiliyor.
- **Önceki dakika zayıf (+0,17).** Eski kulübünde çok oynamış olmak, Süper Lig'de oynamayı pek garanti etmiyor. Bu da seçim etkisinin bir işareti.
- **Beklediğimiz futbol dışı etkiler ilk bakışta yok.** Aynı uyruktan takım arkadaşının (−0,06) ve ilk 120 günde teknik direktör değişiminin (−0,03) güven aralıkları sıfırı kapsıyor. Ancak bu özellikler şu an kaba ölçülüyor. Örneğin "aynı dil" yerine "aynı uyruk" kullanıyoruz ve teknik direktör değişiminin oyuncunun aleyhine mi lehine mi olduğunu ayırmıyoruz. Bu yüzden "etkisi yok" demek için erken.
- **Kış transferi hafif negatif (−0,08)** ve **muhtemel kiralık hafif pozitif (+0,10).** Kiralık gelen oyuncuyu kulüp oynatmak için alıyor gibi görünüyor.

### 4.3 Lig koridorları

![Lig koridorları](grafikler/lig_koridorlari.png)

Kapsanan liglerden gelenler arasında fark küçük ve güven aralıkları büyük ölçüde örtüşüyor. Portekiz'den gelenler en yüksek ortalamaya sahip (%55, n = 53), Hollanda ve Almanya en düşük (%41–43). Asıl kopuş, kapsam dışından gelen Türk oyuncularda (%17).

Burada seçim etkisi açıkça görülüyor. Büyük 5 ligden gelenler, eski kulüplerinde dakikaların ortalama yalnızca **%25'inde** oynamış. Buna karşılık Süper Lig'deki yeni kadrolarında değer olarak **%71'lik dilimdeler** ve ilk sezonda %46 oynuyorlar. Yani tipik profil şu: "büyük ligde yedek, Süper Lig'de ilk 11". Lig gücü önemli değil demek değil bu; kulüpler lig farkını transfer kararında zaten hesaba katıyor demek.

### 4.4 Pozisyon ve ikinci sezon

- **Kaleciler ayrı bir dünya.** Gelen kalecilerin %27'si hiç oynamıyor; forvetlerde bu oran %3. Kaleci için ayrı model ya da en azından pozisyon etkileşimi gerekiyor.
- **İlk sezon, ikinci sezonu güçlü biçimde belirliyor.** İlk sezonunda hiç oynamayanların sadece %22'si ikinci sezon aynı kulüpte lig maçına çıkıyor; ilk sezonda %50–75 oynayanlarda bu oran %65. İkincil hedef değişken, birinciyle tutarlı çalışıyor.

### 4.5 Basit doğrusal model

On bir özellikli standart bir doğrusal model kurduk, 2020–2023 sezonlarıyla eğitip 2024–2025 sezonlarıyla test ettik (630 eğitim, 314 test transferi). Ortalama mutlak hata 0,236'dan 0,201'e indi, R² ise 0,18 oldu. Diğer değişkenler sabit tutulduğunda da yaş, göreli değer ve Türk oyuncu etkisi anlamlı kalıyor. Kış transferi ve teknik direktör değişimi ise anlamlılığın sınırında. Bu bir başlangıç çizgisi; asıl model bundan sonra kurulacak.

---

## 5. Ne yapabiliriz? (öncelik sırasıyla)

### 5.1 Hedefi iki parçalı modelle
Dağılım %0–5 aralığında yığıldığı için tek regresyon yerine iki soru sor: (a) Oyuncu düzenli forma giyecek mi (örneğin pay > %10)? (b) Giyecekse ne kadar? Bu "hurdle" yapısı hem daha doğru tahmin verir, hem de kulübün asıl sorusuna doğrudan cevaptır. Belirsizlik için (b)'ye kuantil regresyon ya da konformal aralık eklenebilir.

### 5.2 Seçim etkisini projenin merkezine al
"Lig gücü dakikayı az belirliyor" bulgusu aslında güçlü bir hikâye. Kulüpler lig farkını fiyatlıyor; o zaman soru "hangi ligden?" değil, "**o ligde nasıl bir rolde olan oyuncuyu** aldık?" olmalı. Bunun için önceki dakikayı lig gücüyle etkileştir ("Premier League'de %25 oynamak" ile "Belçika'da %25 oynamak" farklı şeyler). Lig gücü için başta UEFA ülke katsayısı ya da kendi Elo'muz yeterli.

### 5.3 Pozisyon rekabeti özelliği
Göreli değer şu an tüm kadroya göre hesaplanıyor. Bunu **aynı pozisyondaki** oyunculara göre yap: "gelen stoper, takımdaki diğer stoperlerden daha mı değerli, kaç rakibi var?" Bu muhtemelen en güçlü tek özellik olacak.

### 5.4 Yedek kulübesi verisiyle sıfırı ayrıştır
`game_lineups` tablosu ile "kadroda ama oynamadı" (teknik direktör tercihi) ile "kadroya hiç girmedi" (sakatlık, yabancı listesi, disiplin) birbirinden ayrılabilir. Bu, 10+4 kuralının etkisini ölçmenin de en temiz yolu.

### 5.5 Futbol dışı özellikleri doğru ölç
"Aynı uyruk" yerine ana dile göre grupla (Brezilya ile Portekiz aynı dil gibi). Teknik direktör değişiminde ise oyuncuyu alan teknik direktörün gidip gitmediğine bak. Bunlar şu an etkisiz göründüğü için, doğru ölçülünce de etkisiz çıkarlarsa bu da yayınlanabilir bir bulgu.

### 5.6 Lig embedding'leri (Aşama 3)
Transfer tablosunda 175.000'den fazla transfer var, ama kapsam dışı kulüplerin hangi ligde olduğu yazmıyor. Bu yüzden ağı ilk etapta 31 lig üzerinden kur; daha sonra kulüp→lig eşlemesini başka bir kaynakla genişlet.

### 5.7 Canlı test (2026/27)
Veri seti Temmuz 2026'da durduğu için bu sezonun ilk yarısı (Ağustos–Aralık) elle ya da TFF maç kâğıtlarından toplanmalı. Bizim veride yaz döneminde dışarıdan gelen temiz transfer sayısı sezona göre 55 ile 193 arasında değişiyor; yani elle toplamak mümkün. Tahminleri, sonuçlara bakmadan önce tarihli bir commit ile kaydet. Ocak 2027 transferleri için ise tahminleri baştan herkese açık paylaşma fikri hâlâ geçerli.

---

## 6. Sonraki adım önerisi

Önce 5.3 (pozisyon rekabeti) ve 5.4 (yedek kulübesi) ile özellik setini güçlendirip 5.1'deki iki parçalı modeli kurmak mantıklı. Bunlar mevcut veriyle hemen yapılabiliyor ve ilk modelin kalitesini en çok belirleyecek adımlar. Lig gücü ve embedding işi (5.2, 5.6) ikinci tura kalabilir.

---

## Kaynaklar

- Dinsdale & Gallagher, Transfer Portal — [arXiv 2201.11533](https://arxiv.org/abs/2201.11533)
- Shelopugin & Sirotkin, Glicko-2 lig puanları — [arXiv 2310.11459](https://arxiv.org/abs/2310.11459)
- Van Arem vd., açıklanabilir oyuncu gelişimi tahmini — [arXiv 2502.07528](https://arxiv.org/abs/2502.07528)
- Ćwiklinski, Giełczyk & Choraś, Who Will Score? (Entropy, 2021) — [MDPI](https://www.mdpi.com/1099-4300/23/1/90)
- Dieles, Mattsson & Takes, European player transfer network (Applied Network Science, 2024) — [DOAJ](https://doaj.org/article/236871e0b9f740c18028567f3b7e2f14)
- VAEP çevrim katsayıları — [thecomeonman.github.io](https://thecomeonman.github.io/PredictingTransferSuccesses)
- FIFPRO, Playing with Cultures — [PDF](https://media.fifpro.org/media/mxwpbrwi/fifpro-playing-with-cultures.pdf)
- İngiltere'ye gelen yabancı oyuncuların göç deneyimi (otobiyografi çalışması) — [Bournemouth Univ.](https://eprints.bournemouth.ac.uk/35374/3/Exploring%20Migration%20Experiences%20of%20Foreign%20Footballers%20to%20England%20through%20the%20use%20of%20autobiographies.pdf)
- Pappalardo vd., Wyscout açık veri seti (Scientific Data, 2019) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6817871)
- transfermarkt-datasets — [GitHub](https://github.com/dcaribou/transfermarkt-datasets) · [Kaggle](https://www.kaggle.com/datasets/davidcariboo/player-scores)
- TFF 2026-27 yabancı kuralı (10+4) — [Habertürk](https://www.haberturk.com/tff-yabanci-kuralini-resmen-acikladi-3886310-spor)
- ClubElo erişimi (soccerdata) — [belgeler](https://soccerdata.readthedocs.io/en/latest/datasources/ClubElo.html)
