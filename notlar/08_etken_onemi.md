# Piyasa değeri ve etkenlerin önemi

*17 Aralık 2026 · Kod: `src/piyasa_degeri.py`, `src/etken_onemi.py` · Sonuç: `veri/islenmis/etken_onemi.csv`*

## Piyasa değerini nasıl ekledik

API oyuncularını Transfermarkt oyuncularıyla doğum tarihi ve soyadı üzerinden eşleştirdik. 58.900 API oyuncusunun 32.200'ü eşleşti. Eşleşmeyenlerin çoğu, Transfermarkt verisinde oyuncu listesi olmayan liglerden. Önemli liglerdeki sezon geçişlerinin %84'ünde, Süper Lig'e gelenlerin %83'ünde piyasa değeri var.

Değer olarak yeni sezon başlamadan önceki (1 Temmuz) son Transfermarkt değerini aldık. Bu değer transfer kararı verilirken bilinen bilgidir. Değeri olmayan oyuncular için modele ayrı bir "değer yok" işareti girdi.

## Piyasa değeri performans tahminini iyileştirmedi

Geri test öncekiyle aynı: her test sezonu (2022–2026) için model sadece önceki sezonlarla eğitildi, Süper Lig'e başka ligden gelen 344 oyuncu üzerinde ölçüldü. Piyasa değeri eklenince hata 16 istatistiğin ortalamasında değişmedi. En iyi sonuç isabetli şutta %0,8 iyileşme. Pasta ise hata %2,3 arttı.

Sebebi şu: piyasa değeri büyük ölçüde oyuncunun geçmiş performansından oluşuyor. Model bu bilgiyi zaten istatistiklerden alıyor. Bu yüzden performans modeline piyasa değerini koymadık. Piyasa değeri asıl "oynar mı?" tarafında işe yarıyor: kadrodaki değer sırası, kulübün oyuncuya biçtiği rolü gösteriyor (bkz. not 02).

## Hangi etken ne kadar önemli

Her etkeni tek tek modelden çıkarıp hatanın yüzde kaç arttığına baktık.

| Etken | 16 istatistiğin ortalaması | En çok etkilediği istatistikler |
|---|---|---|
| Önceki sezon istatistiği | %22 | başarılı çalım %49, kilit pas %47, pas %42 |
| Pozisyon | %1,9 | ikili kazanma % ve şut %5 |
| Yeni takımın gücü | %1,3 | pas %13, asist %4, reyting %3 |
| Lig katsayısı | %0,4 | reyting %4, gol %1 |
| Eski takımın gücü | %0,2 | pas %5 |
| Kulüp değişimi, yaş, önceki dakika | ~%0 | — |

Sonuç açık: oyuncu yeni liginde büyük ölçüde geçen sezon yaptığını yapıyor. Lig ve takım düzeltmeleri küçük ama doğru yönde, ve bazı istatistiklerde belirgin. Pas sayısı takımın oyun tarzına çok bağlı. Reyting ise lige ve yeni takıma, önceki reytingten daha çok bağlı.

Bir uyarı: birbiriyle ilişkili etkenler tek tek çıkarılınca önemleri düşük görünür, çünkü biri çıkınca diğeri onun yerini tutar. Yaş ve önceki dakikanın ~%0 çıkması "hiç önemsiz" anlamına gelmiyor, "diğer girdiler bu bilgiyi zaten taşıyor" anlamına geliyor.
