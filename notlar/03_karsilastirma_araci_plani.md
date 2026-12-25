# Karşılaştırma aracı: "A liginden X mi, B liginden Y mi?"

*16 Aralık 2026*

## 1. Asıl soru

Projenin asıl amacı tek bir oyuncuyu puanlamak değil, **benzer profildeki adayları karşılaştırmak**. Kulübün masasındaki soru şu: "Sol kanat arıyoruz. Elimizde Eredivisie'den X ve Belçika'dan Y var; ikisi de 24 yaşında, ikisi de geçen sezon düzenli oynadı. Hangisi bizde oynar ve daha çok üretir?"

Bu soruyu cevaplamak için araç her aday için üç şey vermeli:

1. **Oynar mı?** Bizim kadromuzda düzenli forma giyme olasılığı. Bu, oyuncunun kendisine ve kadromuzdaki pozisyon rakiplerine bağlı.
2. **Oynarsa ne üretir?** Oyuncunun kendi ligindeki istatistiklerinin Süper Lig'e "çevrilmiş" hâli. Örneğin hücumcu için 90 dakikada gol + asist.
3. **Benzer oyuncular ne yaptı?** Bu profile benzeyip daha önce Süper Lig'e gelen oyuncuların listesi ve akıbetleri. Scout'un en kolay güveneceği kısım bu, çünkü tahmini somut örneklerle destekliyor.

Ve her cevap bir belirsizlik aralığıyla gelmeli. Az transfer olan bir lig çiftinde aralık geniş olur, bu da kulübe "burada riskin büyük" diye söyler.

Çıktı aşağı yukarı şöyle görünecek (sayılar yer tutucu):

| | Aday X (Eredivisie) | Aday Y (Belçika) |
|---|---|---|
| Düzenli oynama olasılığı | %__ (%__–%__) | %__ (%__–%__) |
| Beklenen 90 dk gol + asist (Süper Lig) | __ (__–__) | __ (__–__) |
| En benzer 10 transferden düzenli oynayan | __ / 10 | __ / 10 |
| Kadromuzda aynı pozisyondaki rakip | __ oyuncu | __ oyuncu |
| Belirsizlik notu | bu lig çiftinden __ transfer var | bu lig çiftinden __ transfer var |

## 2. Elimizdeki kanıt

**Önceki ligdeki üretim, Süper Lig'deki üretimi güçlü biçimde belirliyor.** Önceki kulübünde en az 900, Süper Lig'de en az 450 dakika oynayan 119 hücumcu ve orta saha oyuncusu var. Bu oyuncularda iki taraftaki 90 dakikada gol + asist arasındaki sıra korelasyonu 0,63. Yani "çeviri" yapılabilir bir şey.

**Çevrim katsayıları liglere göre farklı.** İlk kaba hesap (toplam gol + asist / toplam dakika oranı):

| Geldiği lig | Oyuncu | Süper Lig'deki üretim / önceki üretim |
|---|---|---|
| İtalya | 21 | 1,65 |
| Fransa | 17 | 1,62 |
| İngiltere | 16 | 1,59 |
| Belçika | 9 | 1,27 |
| Portekiz | 19 | 0,91 |

Büyük liglerden gelen oyuncular Süper Lig'de yaklaşık %60 daha fazla üretiyor. Belçika'dan gelenlerde artış daha az; Portekiz'den gelenler ise daha az üretiyor. Portekiz'deki sayıların, büyük üç kulübün ligi domine etmesi yüzünden şişik olması muhtemel. Ancak her ligde sadece 9–21 oyuncu var, bu yüzden bu katsayılar şimdilik sadece fikir veriyor.

**Çözüm: tüm ligler arası geçişlerden öğrenmek.** Sadece Süper Lig'e gelenlere bakarsak veri az kalıyor. Oysa bir oyuncunun Belçika'dan Hollanda'ya ya da Hollanda'dan Almanya'ya geçişi de ligler arasındaki farkı anlatıyor. Veride, oyuncu düzeyinde istatistiği olan 14 lig arasında **3.941 sezon geçişi** var (önceki sezon en az 900, sonraki sezon en az 450 dakika). Bunların 490'ı Süper Lig'e geliş, 225'i Süper Lig'den gidiş; toplam 178 farklı lig çifti var. Bu ağ üzerinde her lige bir güç katsayısı (sonra da çok boyutlu bir "lig karakteri" vektörü) öğrenilebilir. Böylece hiç doğrudan transfer olmayan bir lig çifti bile ara ligler üzerinden karşılaştırılabilir. Proje özetindeki "lig embedding'i" fikri tam olarak burada işe yarıyor.

## 3. Veri sınırı ve çözüm yolları

Şu anki en büyük sınır **lig kapsamı**. transfermarkt-datasets'te 31 lig var ama oyuncu istatistiği sadece 14'ünde bulunuyor. 2024'te eklenen 17 ligde (Avusturya, İsviçre, Polonya, Çekya, Sırbistan, Suudi Arabistan, Brezilya vb.) sadece maç sonuçları var. İkinci ligler ise hiç yok. Oysa Süper Lig'in sık alışveriş yaptığı koridorların önemli bir kısmı tam bu ligler.

| Seçenek | Kapsam | Hukuki durum | Değerlendirme |
|---|---|---|---|
| **API-Football** | 1.000+ lig ve kupa, oyuncu sezon istatistikleri | Lisanslı API; ücretsiz planda günlük 100 istek ve sadece son sezonlar, ücretli plan aylık yaklaşık 19 $ | En temiz yol. Önce ücretsiz planla Süper Lig ve 2. Bundesliga kapsamını test etmeye değer. Rakip siteler küçük liglerde oyuncu verisinin eksik olabileceğini söylüyor, bu da kontrol edilmeli. |
| **FBref** | Birçok lig ve ikinci lig için dakika, gol, asist (gelişmiş metrikler Ocak 2026'da kalktı) | Kullanım şartları, kazınmış veriyle araç veya site yapılmasını izinsiz yasaklıyor ve hız sınırı uyguluyor | Bizim hedefimizde bir arayüz olduğu için izin almadan kullanmak riskli. Sadece araştırma için sınırlı kullanım ya da Sports Reference'tan izin istemek mümkün. |
| **Kaggle "All Football Players – Stats per season"** | Yaklaşık 300.000 satır, 175 turnuva; CC0 | Yükleyen CC0 diyor, ama asıl kaynak belirsiz | 2020'de güncellenmeyi bırakmış. Geçmiş yıllarda ikinci ligler için ek veri olarak işe yarayabilir. |
| **Elle toplama** | İstenen her şey | Sorun yok | 2026/27 Süper Lig testi için zaten yapılacak. Adaylar az olduğu sürece karşılaştırma aracının girdisi de elle girilebilir. |

**API-Football'da doğrulanan alanlar** (dokümanın GitHub kopyasından, 16 Aralık 2026). Bunlar oyuncu başına, hem maç bazında hem lig-sezon bazında geliyor:

- **Reyting:** pozisyona göre hesaplanan maç ve sezon reytingi.
- **Oyun:** dakika, pozisyon, kaptanlık, yedekten girme.
- **Hücum:** şut ve isabetli şut, gol, asist, çalım (deneme/başarılı), kazanılan penaltı.
- **Pas:** toplam pas, kilit pas, isabet yüzdesi.
- **Savunma:** top kapma, blok, araya girme, ikili mücadele (toplam/kazanılan), çalım yeme.
- **Disiplin:** yapılan ve kazanılan faul, kartlar.
- **Kaleci:** kurtarış, yenilen gol, kurtarılan penaltı.

Ayrıca bir **sakatlık/ceza** endpoint'i var (Nisan 2021'den beri). Bununla "oynamadı çünkü sakattı" ile "teknik direktör oynatmadı" ayrılabilir. Her ligin hangi veriyi gerçekten sağladığı, `leagues` endpoint'indeki `coverage.players` ve `statistics_players` bayraklarından okunabiliyor.

Maliyet hesabı şöyle: `players` endpoint'i sayfa başına 20 oyuncu döndürüyor. Bir lig-sezon yaklaşık 500–700 oyuncu olduğu için 25–35 istek tutuyor. Ücretsiz planda günde 100 istek var, yani günde yaklaşık 3 lig-sezon çekilebiliyor. Ücretsiz planın hangi sezonları açtığı resmi olarak doğrulanamadı; üçüncü taraf bir kaynak 2022–2024 diyor. Bu yüzden ilk iş, ücretsiz anahtarla kapsamı test etmek. Resmi doküman sitesi Cloudflare doğrulaması yüzünden otomatik okunamadı; bilgiler [GitHub'daki kopyadan](https://gist.github.com/sandalsoft/f210944efd03750e3c40a43d3d3888fa) alındı.

**API-Football kapsam testi (16 Aralık 2026, ücretsiz anahtarla).** Oyuncu istatistiği olan sezonlar (sezon 2024 = 2024/25):

| Lig | Sezonlar |
|---|---|
| Süper Lig | 2015–2026 |
| TFF 1. Lig | 2019–2026 |
| Premier League, La Liga, Serie A, Bundesliga, Ligue 1 | 2014/2015–2026 |
| Championship | 2015–2026 |
| 2. Bundesliga | 2016–2026 |
| Eredivisie, Primeira Liga, Avusturya | 2015–2026 |
| Belçika | 2020–2026 |
| İsviçre | 2019–2026 |
| Polonya | 2021–2026 |
| Suudi Arabistan | 2016–2026 |
| Brezilya | 2015–2026 |

Ücretsiz plan sadece 2022–2024 sezonlarını açıyor. 2025/26 ve şu anki 2026/27 sezonu için ücretli plan gerekiyor. Süper Lig'de bir sezon 52 sayfa, yani yaklaşık 1.040 oyuncu (kadrodaki herkes) tutuyor.

Veri notu: sezon toplamlarında `passes.accuracy` yüzde değil, maç başına ortalama isabetli pas sayısı gibi görünüyor. Örneğin bir oyuncuda 30 maçta 1.555 pas ve "accuracy" 44; bu da yaklaşık %85 isabet demek. Kullanmadan önce doğrulanmalı.

**Profesyonel veri seçenekleri.** Ücretsiz API'lerin reytingleri kendi algoritmalarına dayanıyor ve küçük liglerde kapsamları dengesiz. Bu yüzden profesyonel kalitede veriye giden yollar da not edildi:

- **Kulüp veya üniversite üzerinden Wyscout.** Hudl'ın genel bir ücretsiz öğrenci planı resmi olarak doğrulanamadı. Ama Süper Lig kulüplerinin analiz birimleri ve bazı üniversitelerin spor bilimleri bölümleri lisans sahibi olabiliyor. Bir kulüple tez veya staj anlaşması en gerçekçi yol.
- **Opta Forum 2026 araştırma çağrısı.** Stats Perform'un yarışmasında finalistlere tracking verisi veriliyor. Örnek veri seti optaforum@statsperform.com adresine "Opta Forum 2026 data request" konulu e-postayla istenebiliyor.
- **StatsBomb açık verisi.** Büyük 5 ligin 2015/16 sezonu tamamen açık: 1.826 maç, yaklaşık 6 milyon olay. Profesyonel kalite ama eski ve Süper Lig yok. Yöntemi geliştirmek için ideal.

Son satır önemli. Aracın **girdisi** az sayıda aday olduğu için elle girilebilir: kulüp zaten adayların istatistiklerini biliyor. Asıl veri ihtiyacı, **modeli eğitmek** için geçmiş geçişlerde. Bu yüzden önce 14 ligle modeli kurup sonra API-Football ile kapsamı genişletmek mantıklı.

## 4. Yol haritası

1. **Lig çeviri modeli.** 14 lig arasındaki 3.941 geçişle, önceki üretimden sonraki üretimi tahmin eden bir model kur. İçinde yaş, pozisyon, dakika ve lig katsayıları olsun. Gol ve asist sayı olduğu için Poisson ya da negatif binom regresyonu uygun. Çıktı: her lig için bir katsayı ve güven aralığı.
2. **Oynar mı modeli.** Önceki notlardaki iki parçalı yapı. Ana özellikler: kadrodaki değer sırası (pozisyona göre), yaş, yabancı/yerli, kış transferi.
3. **Benzer oyuncu araması.** Transfer öncesi özelliklerle (yaş, pozisyon, lig, dakika payı, üretim, piyasa değeri) en yakın geçmiş transferleri bul ve akıbetlerini göster.
4. **Karşılaştırma fonksiyonu.** İki ya da daha fazla adayı alıp yukarıdaki tabloyu üreten tek bir fonksiyon. Önce notebook içinde, sonra basit bir arayüzde.
5. **Kapsamı genişlet.** API-Football ile eksik ligleri ve ikinci ligleri ekle; lig katsayılarını yeniden öğren.
6. **Test.** Tarihsel geri test (örneğin 2023–2025 transferleri) ve 2026/27 Süper Lig canlı testi.

## Kaynaklar

- Sports Reference veri kullanım politikası — [sports-reference.com/data_use.html](https://www.sports-reference.com/data_use.html)
- Sports Reference bot trafiği sayfası — [sports-reference.com/bot-traffic.html](https://www.sports-reference.com/bot-traffic.html)
- FBref'in gelişmiş verisini kaybetmesi — [Awful Announcing](https://awfulannouncing.com/soccer/sports-reference-pulls-advanced-data-agreement-violation-dispute.html)
- API-Football — [api-football.com](https://api-football.com) · [başlangıç rehberi](https://www.api-football.com/news/post/how-to-get-started-with-api-football-the-complete-beginners-guide)
- API-Football hakkında rakip karşılaştırması — [TheStatsAPI](https://www.thestatsapi.com/blog/thestatsapi-vs-api-football)
- Kaggle "All Football Players – Stats per season" — [katalog sayfası](https://baselight.app/u/kaggle/dataset/sarangpurandare_83k_football_players_103_stats_per_season)
- worldfootballR (FBref ve Transfermarkt için R paketi) — [GitHub](https://github.com/JaseZiv/worldfootballR)
