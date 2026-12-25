# Süper Lig'de hoca: değişiklik, istikrar ve hoca tipi

*17 Aralık 2026 · Kod: `src/hoca.py`, `src/hoca_analiz.py` · Veri: Transfermarkt maç verisi, 2012/13–2025/26*

## Veri ve yöntem

14 sezonda 4.618 Süper Lig maçı var. Her maçta iki takımın hocası yazıyor. Hoca adlarındaki yazım farklarını birleştirdik (Ertugrul Saglam ile Ertuğrul Sağlam aynı kişi). Bir hoca ceza ya da hastalık yüzünden birkaç maç yokken yardımcısı takımı yönettiyse, bu maçları asıl hocaya saydık. Sonuçta 393 kalıcı hoca dönemi (en az 5 maç) ve 118 geçici dönem kaldı.

Her hocayı aldığı puanla değil, **beklenen puanı ne kadar aştığıyla** ölçtük. Beklenen puan, iki takımın kadro değerinden ve iç saha avantajından hesaplanıyor. Kadro değeri, sahaya çıkan oyuncuların sezon başındaki Transfermarkt değerinin, oynadıkları dakikaya göre ağırlıklı ortalaması. Bu beklenti sezon puanlarıyla 0,79 korelasyon gösteriyor. Yani kadro değeri sonucun büyük kısmını açıklıyor, hoca kalan kısımda fark yaratabilir.

## Hoca değiştirmek işe yarıyor mu?

221 sezon ortası hoca değişikliği var. Hoca genelde kötü bir seriden sonra gönderiliyor, ve kötü seriler hoca değişmese de kendiliğinden düzelir. Bu yüzden her değişikliği, aynı kötü gidişe girip hocayı değiştirmeyen takımlarla karşılaştırdık. Eşleştirmede önceki 10 maçta beklenenin ne kadar altında kalındığına ve sezonun kaçıncı maçında olunduğuna baktık.

| | Önceki 10 maç | Sonraki 10 maç |
|---|---|---|
| Hocayı değiştirenler | 0,95 puan/maç (beklenenin 0,33 altı) | 1,25 (0,03 altı) |
| Aynı gidişte değiştirmeyenler | 1,09 puan/maç (beklenenin 0,33 altı) | 1,34 (0,09 altı) |

İki grup da neredeyse aynı ölçüde düzeliyor. Değişikliğin kendi etkisi maç başına +0,03 puan. Bu, 10 maçta yaklaşık 0,3 puan demek ve istatistiksel olarak sıfırdan ayırt edilemiyor (%95 aralık −0,04 ile +0,10). Avrupa liglerindeki çalışmalar da benzer sonuç buluyor.

## Ne zaman fark ediyor?

| Durum | Değişiklik sayısı | Etki (puan/maç) | %95 aralık |
|---|---|---|---|
| Kadro değeri ligde ilk 4 olan takımlar | 30 | **−0,16** | −0,31 / −0,01 |
| Kadro değeri 5–10. sırada | 64 | **+0,11** | 0,00 / +0,22 |
| Kadro değeri 11. ve sonrası | 127 | +0,02 | −0,10 / +0,13 |
| Gelen hoca Süper Lig'i biliyor | 108 | +0,08 | −0,01 / +0,16 |
| Gelen hoca Süper Lig'de yeni | 32 | 0,00 | −0,16 / +0,16 |
| Önce geçici hocayla devam edildi | 63 | −0,05 | −0,16 / +0,06 |
| Sezonun ilk yarısında | 110 | +0,04 | −0,04 / +0,13 |
| Sezonun ikinci yarısında | 111 | +0,01 | −0,09 / +0,12 |

Büyük kulüplerde sezon ortasında hoca değiştirmek, değiştirmemekten kötü sonuç veriyor. Orta sıradaki takımlarda hafif bir fayda var. Süper Lig'i bilen bir hocayla hemen değişiklik, geçici hocayla beklemekten iyi görünüyor. Bunlar eğilim: grupları çok böldüğümüz için bir kısmı tesadüf olabilir. Özellikle büyük kulüpler grubunda sadece 30 değişiklik var.

## İstikrar

- **Sezona önceki hocayla başlamak:** Önceki sezonun performansı hesaba katılınca, yeni hocayla başlayan takımlardan farkı yok (+0,02 puan/maç, aralık −0,06 / +0,10).
- **Görev süresi:** 35. maçından sonraki hocalar beklenenin 0,05–0,07 üstünde. Ama bu büyük ölçüde iyi hocaların görevde kalmasından geliyor, kötüler zaten gönderiliyor. Yani "uzun kalan hoca başarılı" doğru, ama "hocayı tutarsan başarılı olursun" anlamına gelmiyor.
- **Ligi bilen ya da yeni hoca, sezon başında:** Lige yeni gelen hocalar beklenenin 0,13, ligi bilenler 0,06 üstünde. Fark küçük ve 39 dönemlik bir örneğe dayanıyor.

## Sağlamlık: pencere uzunluğu

Değişikliğin etkisini 5, 10 ve 15 maçlık pencerelerle tekrar ölçtük: −0,00, +0,03 ve +0,04 puan/maç. Üçü de sıfırdan ayırt edilemiyor. Sonuç pencere seçimine bağlı değil.

## Hangi takıma hangi hoca

Kalıcı hoca dönemlerinde maç başına "puan − beklenen" (2014 sonrası, ligi bilip bilmediği belli olanlar):

| Takım seviyesi | Ligi bilen hoca | Ligde yeni hoca |
|---|---|---|
| Büyük dörtlü | **+0,08** (28 dönem) | **−0,09** (24 dönem) |
| Orta sıra | −0,03 (68) | +0,08 (28) |
| Alt sıra | −0,01 (135) | +0,07 (54) |

Büyük kulüplerde Süper Lig'i bilen hocalar, ligde yeni hocalardan maç başına yaklaşık 0,17 puan daha iyi. Bu, bir sezonda yaklaşık 6 puan eder. 

**Düzeltme (23 Aralık):** Güven aralıklarını hesaplayınca bu tablo ilk göründüğünden zayıf çıktı. Orta ve alt sıradaki farklar sıfırdan ayırt edilemiyor. Büyük dörtlüdeki fark bütün dönemde belirgin (+0,19, aralık +0,07 / +0,30). Ama sadece ilk 10 maça bakınca belirsizleşiyor (+0,10, aralık −0,10 / +0,30). Ayrıca büyük kulüplerde ligde yeni hocaların çoğu yabancı olduğu için, farkın ligi bilmekten mi uyruktan mı geldiği ayrılamıyor.

Büyük dörtlüde sezon başında göreve gelen hocalar beklenenin 0,16 üstünde, sezon ortasında gelenler 0,06 altında. Sezon ortası değişikliğin büyük kulüplerde işe yaramadığı bulgusuyla uyumlu.

## Hocalar arasındaki gerçek fark

Hocaların "puan − beklenen" değerleri şans payından arındırılınca, hocalar arasındaki gerçek farkın standart sapması maç başına 0,12 puan çıkıyor. Bu, bir sezonda yaklaşık 4 puan demek. Yani iyi bir hoca ile ortalama bir hoca arasındaki fark gerçek ama sınırlı; kadro değeri çok daha belirleyici.

Az maçı olan hocaların değeri ortalamaya doğru çekildi (ampirik Bayes; 107 maçlık bir hoca yarı yarıya çekiliyor). En az 60 Süper Lig maçı olan 47 hocadan, beklentiyi en çok aşanlar:

| Hoca | Maç | Puan/maç | Beklentinin üstü (düzeltilmiş) |
|---|---|---|---|
| Okan Buruk | 339 | 1,86 | +0,15 |
| Abdullah Avcı | 312 | 1,92 | +0,14 |
| Vincenzo Montella | 71 | 1,72 | +0,14 |
| Stanimir Stoilov | 70 | 1,50 | +0,13 |
| Sami Uğurlu | 92 | 1,44 | +0,11 |
| Rıza Çalımbay | 370 | 1,42 | +0,11 |
| Şenol Güneş | 241 | 1,95 | +0,11 |
| İlhan Palut | 217 | 1,40 | +0,10 |
| Hamza Hamzaoğlu | 251 | 1,38 | +0,10 |
| İsmail Kartal | 168 | 1,74 | +0,08 |

Tam liste `veri/islenmis/hoca_siralamasi.csv` dosyasında. Bu sıralama sadece lig maçlarına ve kadro değerine göre beklentiye bakıyor. Avrupa kupaları, oyun tarzı ve genç oyuncu gelişimi gibi işler bu ölçüye girmiyor.

## Yabancı mı, Türk mü?

*23 Aralık 2026 · Kod: `src/hoca_api.py`, `src/hoca_tipleri.py` · Veri: `veri/islenmis/hoca_donemleri_ek.parquet`*

Uyruk ve kariyer API-Football'dan geldi. API'de bulunamayan 32 hocanın uyruğunu elle doldurduk; bunların yarısına yakını yabancı olduğu için boş bırakmak kıyası bozardı.

| | Dönem | Puan/maç | Beklentiye göre | İlk 10 maçta |
|---|---|---|---|---|
| Türk | 310 | 1,38 | +0,02 | +0,01 |
| Yabancı | 83 | 1,41 | −0,03 | −0,08 |

Yabancı hocaların ham puanı biraz yüksek, çünkü daha güçlü kadrolarla çalışıyorlar. Kadro değeri hesaba katılınca fark tersine dönüyor, ama küçük ve sıfırdan ayırt edilemiyor (−0,05 puan/maç, aralık −0,12 / +0,03). Genel olarak uyruk belirleyici değil.

Büyük dörtlüde tablo biraz farklı: Türk hocalar +0,06 (40 dönem), yabancılar −0,09 (23 dönem). Yabancılar ilk 10 maçta beklentinin 0,23 altında. Örnek küçük ve sonuç sınırda.

## Hoca nereden getirilmeli?

| Önceki işi | Dönem | Beklentiye göre | Süper Lig'den gelene göre fark (%95 aralık) |
|---|---|---|---|
| Süper Lig | 181 | 0,00 | — |
| Türkiye alt lig | 68 | +0,01 | +0,01 (−0,09 / +0,12) |
| Büyük 5 lig ülkesi | 11 | +0,11 | +0,13 (−0,04 / +0,30) |
| Diğer yabancı ülke | 36 | +0,01 | +0,01 (−0,09 / +0,10) |
| Milli takım | 12 | +0,12 | +0,11 (−0,08 / +0,30) |
| Kayıtlı önceki işi yok (çoğu ilk işi) | 39 | +0,06 | +0,08 (−0,02 / +0,18) |

Hiçbir kaynak diğerlerinden kesin olarak iyi değil. Dönemlerin yarısından fazlasında hoca başka bir Süper Lig kulübünden geliyor, ve bu grup ortalamanın üstünde değil. Yaşın da etkisi yok.

## Sınırlar

- Uzun kalan hocalar zaten başarılı olanlar. Bu yüzden her kıyasa bir de ilk 10 maçla baktık.
- Önceki iş API kariyer kayıtlarından geliyor; bu kayıtlarda eksikler olabilir.
- Çok sayıda grup karşılaştırdık. Sınırda çıkan sonuçların bir kısmı tesadüf olabilir.
