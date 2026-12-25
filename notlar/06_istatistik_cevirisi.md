# Her istatistik için lig çevirisi

*17 Aralık 2026 · Kod: `src/istatistik_cevirisi.py`*

## Ne yaptık?

Bir oyuncunun önceki ligindeki 16 istatistiğini Süper Lig ölçeğine çeviren modeller kurduk. Sadece önemli ligler var: Süper Lig'e en az 10 oyuncu göndermiş 22 lig ve Süper Lig. Bunlar gelenlerin %92'sini kapsıyor. Veri, iki tarafında da detaylı istatistik olan 39.400 sezon geçişi. Bunların 8.200'ünde oyuncu lig değiştiriyor, 600'ü Süper Lig'e geliş. Kaleciler dahil değil.

Her model şunlara bakıyor: oyuncunun önceki değeri (az dakikası varsa pozisyon ortalamasına doğru çekilmiş hâli), yaş, pozisyon, kulüp değişimi, eski ve yeni takımın hücum gücü ve pas hacmi. Bazı istatistiklerde lig katsayısı da var.

## Geri test

Her test sezonu (2022–2026) için model sadece önceki sezonlarla eğitildi. Değerlendirme, Süper Lig'e başka ligden gelen 344 oyuncu üzerinde yapıldı. Kıyas: "oyuncu önceki sezondaki değerini aynen korur" varsayımı.

| İstatistik | Lig katsayısı | Hatadaki iyileşme |
|---|---|---|
| Reyting | var | %26 |
| Asist | var | %23 |
| Pas | yok | %20 |
| Gol | var | %15 |
| Çalım başarısı % | yok | %15 |
| İsabetli şut | var | %12 |
| Araya girme | yok | %12 |
| İkili kazanma % | yok | %12 |
| Şut | yok | %11 |
| Blok | yok | %11 |
| Kazanılan faul | yok | %11 |
| Kilit pas | var | %8 |
| Başarılı çalım | yok | %8 |
| Top kapma | yok | %7 |
| Kazanılan ikili | yok | %7 |
| Yapılan faul | yok | %7 |

## Önemli bulgu: lig katsayısı her istatistikte işe yaramıyor

Lig katsayısı sadece hücum istatistiklerinde (gol, asist, isabetli şut, kilit pas) ve reytingte tahmini iyileştirdi. Pas, top kapma, araya girme, ikili mücadele, çalım ve faulde ise sonucu %5–12 kötüleştirdi. Katsayıları sadece son 3 sezondan öğrenmek de bunu düzeltmedi.

Yorumumuz şu: bu istatistikler ligden çok takımın oyun tarzına bağlı. Topa çok sahip olan bir takımda pas artar, top kapma ve araya girme azalır. Model bu etkiyi zaten eski ve yeni takımın pas hacmi üzerinden yakalıyor. Bu yüzden bu istatistiklerde lig katsayısını kullanmadık.

Bir uyarı: hangi istatistikte lig katsayısı kullanılacağını aynı geri testin sonucuna bakarak seçtik. Bu, tablodaki iyileşme oranlarını biraz iyimser gösterebilir. Canlı test (2026/27) bunu bağımsız olarak kontrol edecek.

Bir de katsayıların bir kısmı gerçek oyun farkından değil, liglerin istatistiği farklı kaydetmesinden gelebilir. Hedefimiz oyuncuyu Süper Lig oyuncularıyla aynı ölçekte karşılaştırmak olduğu için bu sorun değil: çeviri ikisini birden düzeltiyor.

## Sıradaki adım

Radar: bir adayın istatistiklerini bu modellerle Süper Lig ölçeğine çevirip, Süper Lig'de aynı pozisyondaki oyunculara göre yüzdelik olarak çizmek. İki aday yan yana.
