# Aday karşılaştırma radarı

*17 Aralık 2026 · Kod: `src/radar.py`*

## Nasıl çalışıyor?

1. Adayın önceki sezon istatistikleri, istatistik çeviri modelleriyle Süper Lig ölçeğine çevriliyor. Hedef kulübün gücü ve oyun tarzı da hesaba katılıyor.
2. Her çevrilmiş değer, Süper Lig'de aynı pozisyondaki oyuncuların (2023/24–2025/26, en az 900 dakika) dağılımına göre yüzdeliğe çevriliyor. Örneğin 90, "Süper Lig hücumcularının %90'ından iyi" demek.
3. Adaylar aynı radarda çiziliyor. Eksenler pozisyona göre değişiyor: hücumcuda gol, asist, şut, kilit pas ve çalım; defansta top kapma, araya girme, blok ve ikili mücadele öne çıkıyor.

Bir uyarı: Çevrilmiş değerler "beklenen" değerler. Ortalamaya dönüş içerdikleri için uç değerler biraz ortaya çekiliyor; yani radar, uç oyuncuları gerçekte olduğundan biraz daha az uç gösterir.

## Örnek: Fenerbahçe için Greenwood mu, Muriqi mi?

İkisi de bu yaz Fenerbahçe'ye gelen hücumcular. Greenwood 2025/26'yı Marsilya'da (Ligue 1), Muriqi Mallorca'da (La Liga) oynadı.

![Greenwood ve Muriqi radarı](grafikler/radar_greenwood_muriqi.png)

Radar iki farklı profil gösteriyor. Greenwood pas, kilit pas, asist ve çalımda Süper Lig hücumcularının en iyi %10–20'sinde; yani oyunu kuran ve yaratan bir kanat. Muriqi ise gol, ikili mücadele kazanma oranı ve kazanılan faulde öne çıkıyor, çalım ve pasta ise zayıf; yani klasik bir santrfor. Gol ve şutta ikisi de en üst %10'da. Kulübün sorusu "hangisi daha iyi?" değil, "hangi rolü arıyoruz?" olmalı.

## İlk işaret: şimdiye kadar ne oldu?

İki oyuncu da bu sezon Fenerbahçe'de 14–15 maç oynadı (Greenwood 1.065, Muriqi 766 dakika). Bu çok küçük bir örneklem; aşağıdaki tablo bir test değil, sadece ilk işaret.

| Oyuncu | İstatistik (90 dk) | 2025/26 kendi liginde | Model beklentisi | 2026/27 şimdiye kadar |
|---|---|---|---|---|
| Greenwood | Gol | 0,58 | 0,66 | 0,85 |
| Greenwood | Asist | 0,26 | 0,26 | 0,42 |
| Greenwood | Kilit pas | 2,22 | 2,23 | 2,20 |
| Greenwood | Reyting | 7,37 | 7,29 | 7,90 |
| Muriqi | Gol | 0,66 | 0,75 | 0,94 |
| Muriqi | Kazanılan ikili | 6,55 | 5,46 | 5,05 |
| Muriqi | Pas | 20,3 | 27,0 | 22,3 |
| Muriqi | Reyting | 7,10 | 7,20 | 7,16 |

Model, ikisinin de gol üretiminin önceki ligine göre artacağını doğru yönde tahmin etti; gerçek artış ise daha büyük. Greenwood'un kilit pası ve Muriqi'nin reytingi neredeyse birebir tuttu. Muriqi'nin pas sayısında ise model fazla bekledi.
