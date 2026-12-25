# Ligler arası katsayıların saklanmış sezonlarla testi

*17 Aralık 2026 · Kod: `src/lig_testi.py` · Hatalar: `veri/islenmis/lig_testi_hatalar.parquet`*

## Test nasıl kuruldu

İki sezonu test için sakladık: 2025/26 (tam sezon) ve 2026/27 (devam eden sezon, en az 450 dakika oynayanlar). Her test sezonu için modeller sadece önceki sezonlarla eğitildi, test sezonunu hiç görmedi. Test kümesi bu iki sezonda 26 lig arasında lig değiştiren bütün oyuncular: 2025/26'da 1.232, 2026/27'de 902, toplam 2.134 oyuncu. Kaleciler dahil değil.

Dört tahmini karşılaştırdık: oyuncunun geçen sezonki değerini aynen koruması, lig katsayısı olmayan model, bütün istatistiklerde lig katsayısı olan model ve her pozisyon için ayrı kurulmuş model.

## Genel sonuç

Model, "aynen devam" varsayımından ortalama %11 daha az hata yapıyor. Bu oran tam sezonda %14, devam eden sezonda %8. Devam eden sezonda oyuncuların az maçı olduğu için gerçek değerler daha oynak. İyileşme reytingte %20, pasta %18, isabetli şutta %17, golde %16, asistte %14. Kazanılan ikili mücadelede iyileşme yok.

Lig katsayılarının kendi katkısı küçük. Reytingte hatayı %3,5, kilit pasta %1,8, şut ve isabetli şutta yaklaşık %1,5 azaltıyor. Golde etkisi yok, asistte çok az zararı var. Pas ve top kapmada ise hatayı %6–7 artırıyor. Bu istatistiklerde zaten lig katsayısı kullanmıyoruz. Asıl kazanç, takım gücünün hesaba katılmasından ve geçen sezonun değerinin doğru okunmasından geliyor.

## Katmanlara göre

Güvenilir 5 istatistikte (gol, asist, isabetli şut, kilit pas, reyting) lig katsayılarının hatayı ne kadar azalttığı:

| Katman | Grup | Oyuncu | Lig katsayısının katkısı |
|---|---|---|---|
| Lig değişiminin yönü | Daha güçlü lige | 867 | %4,2 |
| | Benzer seviyede | 482 | %0,5 |
| | Daha zayıf lige | 785 | −%1,5 |
| Piyasa değeri | 10 M€ üstü | 315 | %4,0 |
| | 2–10 M€ | 706 | %1,5 |
| | 2 M€ altı | 697 | −%0,2 |
| Geldiği lig | Avrupa dışı (Brezilya, Arjantin, MLS) | 127 | %4,9 |
| | Diğer Avrupa | 1.346 | %1,5 |
| | Büyük 5 lig | 661 | %0,1 |
| Pozisyon | Hücum | 581 | %1,9 |
| | Orta saha | 701 | %1,2 |
| | Defans | 852 | %0,7 |

Lig katsayıları, oyuncu daha güçlü bir lige çıkınca işe yarıyor. Bu oyuncularda reyting tahmini "aynen devam"dan %36 daha iyi. Ama oyuncu daha zayıf bir lige inince katsayı tahmini bozuyor. Yani iniş ve çıkış simetrik değil: aynı katsayı iki yönde aynı şekilde çalışmıyor. Bu, Süper Lig için önemli, çünkü büyük 5 ligden gelenler bu gruba giriyor.

Katsayılar pahalı oyuncularda ve Avrupa dışından gelenlerde daha çok işe yarıyor. Ucuz oyuncularda etkisi yok.

Her pozisyon için ayrı model kurmak bir şey kazandırmadı (−%0,1 ile −%0,3). Tek model ve pozisyon girdisi yeterli.

## Sıradaki adım

Lig katsayısını iniş ve çıkış için ayrı öğrenmek ve aynı testle denemek.
