# Oynayanlar ve oynamayanlar: nereden, hangi rolde, kaça geldiler?

*16 Aralık 2026 · Kaynak: `notebooks/02_oynayan_oynamayan.ipynb`*

Örneklem: 2020/21–2025/26 arasında Süper Lig dışından gelen 977 transfer. Kiralıktan dönenler ve altyapıdan çıkanlar hariç. Oyuncuları ilk sezonda takımın lig dakikalarının yüzde kaçında oynadıklarına göre üç gruba ayırdık:

| Grup | Tanım | Transfer |
|---|---|---|
| Oynamadı sayılır | %10'dan az | 204 |
| Rotasyon | %10–50 | 389 |
| Düzenli | %50 ve üstü | 384 |

## 1. Tipik profiller

| | Oynamadı | Rotasyon | Düzenli |
|---|---|---|---|
| Ortanca yaş | 22,5 | 26,5 | 27,9 |
| Ortanca piyasa değeri | 0,5 M€ | 1,5 M€ | 1,8 M€ |
| Türk oyuncu oranı | %45 | %17 | %7 |
| Kış transferi oranı | %34 | %26 | %24 |
| Eski kulüpte dakika payı (ortanca) | %4 | %17 | %33 |
| Yeni kadroda değer yüzdeliği (ortanca) | %24 | %63 | %69 |

Kısacası **oynamayan tipik transfer**, genç, ucuz, eski takımında da pek oynamamış ve yeni kadronun en ucuz dörtte birinde yer alan bir oyuncu. Bu grubun neredeyse yarısı Türk ve üçte biri kış döneminde gelmiş. **Düzenli oynayan tipik transfer** ise 28 yaşında bir yabancı. Eski takımında çok oynamamış (%33), ama yeni kadronun en değerli üçte birinde yer alıyor.

![Oynayan ve oynamayanların profili](grafikler/oynayan_oynamayan_profili.png)

## 2. Nereden geldiler?

- **Büyük 5 ligden gelenlerin sadece %9'u oynamıyor**, %45'i düzenli oynuyor. Diğer kapsanan liglerden (Portekiz, Hollanda, Belçika, Yunanistan vb.) gelenler de neredeyse aynı: %12 oynamıyor, %48 düzenli.
- **Ligi veride olmayan kulüplerden gelen yabancılar** biraz daha riskli: %20'si oynamıyor, ama %41'i yine düzenli. Bu grup çok karışık. İçinde ikinci ligler (Championship, Ligue 2), Doğu Avrupa, Orta Doğu, Afrika ve Güney Amerika kulüpleri var.
- **Ligi veride olmayan kulüplerden gelen Türk oyuncular** en kötü grup: %61'i oynamıyor, sadece %12'si düzenli. Bunların çoğu TFF 1. Lig'den (Altınordu, Bursaspor, Eyüpspor, Gençlerbirliği vb.) gelen genç oyuncular.
- **Serbest (kulüpsüz) gelenler** az ama zayıf: %26 oynamıyor, sadece %23 düzenli.

## 3. Hangi rolde geldiler?

**Eski kulübündeki rol** önemli, ama beklendiği kadar değil. Eski takımında ilk 11 olanların %62'si Süper Lig'de de düzenli oynuyor ve sadece %5'i oynamıyor. Ancak eski takımında yedek olanların da %38'i burada düzenli oynuyor. Yani "orada yedekti, burada da oynamaz" demek yanlış. Burada da seçim etkisi görülüyor: Süper Lig kulüpleri büyük ligin yedeklerini ilk 11 için alıyor.

**Yeni kadrodaki değer sırası** ise çok daha keskin bir ayırıcı. Kadronun en ucuz üçte birine giren transferlerin **%46'sı oynamıyor**, en değerli üçte birine girenlerde bu oran **%7**. Kulübün o oyuncuya biçtiği rol, oyuncunun nereden geldiğinden daha çok şey söylüyor.

## 4. Ne kadar para harcandı?

Bonservisi bilinen transferlerin toplamı **731 milyon €**. Bedelsiz ya da bedeli bilinmeyenler 0 sayıldığı için bu bir alt sınır.

| Grup | Toplam bonservis | Harcamadaki payı |
|---|---|---|
| Oynamadı | 70 M€ | %10 |
| Rotasyon | 261 M€ | %36 |
| Düzenli | 400 M€ | %55 |

Paranın yarıdan fazlası düzenli oynayanlara gitmiş. Ama **her 10 eurodan 1'i hiç oynamayan oyunculara** harcanmış. Bonservis arttıkça risk düşüyor: 1 M€'ya kadar ödenen transferlerin %32'si oynamıyor, 7 M€ üstündeki 24 transferin hiçbiri bu gruba düşmüyor. Bununla birlikte, düzenli oynayan 384 oyuncunun 281'i bedelsiz geldi ya da bedeli bilinmiyor. Yani pahalı transfer düzenli oynamayı garantiye yaklaştırıyor, ama düzenli oynayanların çoğu zaten bedava geliyor.

**Bir düzenli oyuncu kaça mal oldu?** Kaynağa göre toplam bonservisi, o kaynaktan gelen düzenli oyuncu sayısına böldük:

| Nereden | Toplam bonservis | Düzenli oyuncu | Düzenli oyuncu başına | Oynamayanlara giden |
|---|---|---|---|---|
| Büyük 5 lig | 327 M€ | 115 | 2,8 M€ | 13 M€ |
| Diğer kapsanan ligler | 231 M€ | 116 | 2,0 M€ | 20 M€ |
| Veride olmayan lig · yabancı | 152 M€ | 130 | 1,2 M€ | 23 M€ |
| Veride olmayan lig · Türk | 23 M€ | 16 | 1,4 M€ | 14 M€ |

En verimli koridor, veride ligi olmayan kulüplerden gelen yabancılar. Düzenli oyuncu başına 1,2 M€ ile büyük 5 ligin yarısından daha ucuz. Riskleri biraz daha yüksek ama fiyatları bunu fazlasıyla telafi ediyor. Türk alt lig transferlerinde ise harcanan 23 M€'nun 14 M€'su oynamayan oyunculara gitmiş.

**En pahalı oynamayanlar** çoğunlukla büyük kulüplerin geleceğe yatırım olarak aldığı gençler. Örneğin Mimović (Fenerbahçe, 6,7 M€, 20 yaş), Nhaga (Galatasaray, 6,5 M€, 18 yaş), Yusuf Demir (Galatasaray, 6 M€, 19 yaş) ve Oosterwolde (Fenerbahçe, 6 M€, 21 yaş). Bunlar klasik "başarısız transfer" değil, bilinçli bir bekleme. Bu yüzden modelde "geleceğe yatırım" profilini ayrı ele almak gerekebilir.

## 5. Oynayınca ne yaptılar?

### Sahada ne ürettiler?

İlk sezonunda en az 450 dakika (yaklaşık 5 maç) oynayan 696 transfer var. Bunlar ilk sezonlarında toplam 2.066 gol attı ve 1.334 asist yaptı. 90 dakikada gol + asist ortancası hücumcularda 0,45, orta sahalarda 0,19, defans oyuncularında 0,08.

Asıl ilginç olan, **dakikada görmediğimiz lig farkının üretimde görünmesi**. Büyük 5 ligden gelen hücumcular 90 dakikada ortanca 0,55 gol + asist üretiyor. Diğer kapsanan liglerden gelenler 0,43, ligi veride olmayan kulüplerden gelen yabancılar ise 0,36 üretiyor. Büyük 5 ile en alt grup arasındaki farkta güven aralıkları örtüşmüyor. Yani kulüpler herkese benzer dakika veriyor, ama güçlü ligden gelen oyuncu o dakikada daha çok üretiyor. Lig gücü burada, yani performans tarafında devreye giriyor.

![Hücumcularda üretim](grafikler/uretim_kaynaga_gore.png)

### Kaldılar mı?

| Grup | İkinci sezon lig maçına çıktı | Bir yıl içinde ayrıldı (kiralık hariç) |
|---|---|---|
| Oynamadı | %32 | %62 |
| Rotasyon | %39 | %43 |
| Düzenli | %63 | %29 |

Oynamayanların üçte ikisi bir yıl içinde gidiyor; düzenli oynayanların ise üçte ikisi ikinci sezon da kulüpte oynuyor.

### Piyasa değerleri nasıl değişti?

Transfer anındaki değer ile bir yıl sonraki değeri karşılaştırdık. Burada yaş her şeyi değiştiriyor:

| Grup | 24 yaş ve altı | 25 yaş ve üstü |
|---|---|---|
| Oynamadı | değer aynı kaldı (1,00x) | %40 düştü (0,60x) |
| Rotasyon | %19 arttı (1,19x) | %29 düştü (0,71x) |
| Düzenli | **%85 arttı (1,85x)** | %8 düştü (0,92x) |

Genç ve düzenli oynayan bir transferin değeri bir yılda neredeyse ikiye katlanıyor. Buna karşılık 25 yaş üstündeki transferlerin değeri düzenli oynasalar bile hafifçe düşüyor. Bu, Süper Lig'in tipik "deneyimli yabancı" profilinin yaş eğrisinin aşağı inen kısmında olmasından kaynaklanıyor.

### Kâr ederek satıldılar mı?

Bonservisle alınan 261 transferin yalnızca %13'ü sonradan bonservisle satıldı. Ancak satılanlar kârlı: bu 59 oyuncu için toplam 115 M€ ödendi, satışlardan 248 M€ geldi. Satılanların 35'i ilk sezonunda düzenli oynamıştı.

En kârlı satışlar şaşırtıcı biçimde ilk sezonunda çok oynamayan gençlerden geliyor. Örneğin Sacha Boey (5,7 M€'ya geldi, ilk sezon %31 oynadı, Bayern'e 30 M€'ya gitti), Kerem Aktürkoğlu (bedelsiz geldi, ilk sezon %23, Benfica'ya 13,1 M€) ve Oğuz Aydın (1,1 M€, ilk sezon %17, Fenerbahçe'ye 6 M€). Buna karşılık Min-jae Kim (%80 oynadı, 3 M€ → Napoli'ye 19 M€) ve Attila Szalai (%89, 3,9 M€ → Hoffenheim'a 12,3 M€) ilk sezonda da düzenli oynamıştı.

Bu da şunu gösteriyor: **ilk sezon dakika payı, genç oyuncunun değerini tam yakalamıyor.** "Geleceğe yatırım" profilindeki oyuncular için ikinci sezon dakikası ya da değer değişimi daha doğru bir başarı ölçüsü olabilir.

## 6. Dikkat edilecekler

- **Oynamayanların içinde sakatlar da var.** Şu an "teknik direktör oynatmadı" ile "sakattı" ya da "yabancı listesine yazılmadı" ayrılamıyor. Yedek kulübesi verisi (`game_lineups`) ile bu kısmen ayrılabilir.
- **Kaleciler ayrı.** Gelen kalecilerin %38'i oynamıyor, %38'i düzenli oynuyor. Arası neredeyse yok.
- **Bonservis bilgisi eksik.** 977 transferin 148'inde bedel bilinmiyor; bunlar tabloda bedelsiz görünüyor.

## 7. Modele etkisi

Bu bulgular dört şeyi destekliyor. Birincisi, kadrodaki değer sırası (tercihen pozisyona göre) modelin ana özelliği olmalı. İkincisi, "geleceğe yatırım" profili (genç, büyük kulüp, kadronun alt kısmı) ayrı bir grup gibi davranıyor; bunu bir etkileşim ya da ayrı bir sınıf olarak modellemek gerekebilir. Üçüncüsü, kaynak kategorisi tek başına zayıf ama Türk alt lig koridoru net biçimde ayrışıyor; bu koridor ayrı bir değişken olarak girmeli. Dördüncüsü, lig gücü dakikayı değil üretimi belirliyor. Bu yüzden projeyi iki hedefle kurmak mantıklı: "oynar mı?" (dakika payı) ve "oynarsa ne üretir?" (90 dakikada gol + asist, pozisyona göre). Lig gücü asıl ikinci hedefte işe yarayacak.
