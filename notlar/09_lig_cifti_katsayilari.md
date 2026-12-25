# Ligler arası katsayılar: A liginde yapılan, B liginde neye denk gelir?

*17 Aralık 2026 · Kod: `src/lig_matrisi.py` · Sonuç: `veri/islenmis/lig_cifti_katsayilari.csv`*

Önceki katsayılar sadece "bir ligden Süper Lig'e" yönündeydi. Şimdi her lig çifti için var: 22 önemli lig, Süper Lig, ayrıca Brezilya, Arjantin ve MLS. 26 lig, 16 istatistik, 10.400 satır. Avrupa dışı üç lig sadece bu tabloda var, çeviri modellerine girmedi.

Model aynı: önceki değer, yaş, pozisyon, eski ve yeni takımın gücü sabit tutulur. Katsayı, aynı oyuncunun benzer güçte bir takımda lig değiştirince ne kadar değiştiğini gösterir. Gol, pas gibi sayılarda çarpan, oranlarda yüzde puan, reytingte puan farkıdır. `cevir(deger, istatistik, kaynak, hedef)` fonksiyonu tek bir değeri çevirir.

## Örnek: Brezilya'dan

| Hedef lig | Gol | Asist | Kilit pas | Reyting |
|---|---|---|---|---|
| Süper Lig | ×1,07 | ×0,87 | ×0,95 | −0,03 |
| Portekiz | ×1,09 | ×0,91 | ×0,94 | −0,02 |
| La Liga | ×0,91 | ×0,80 | ×0,77 | −0,15 |
| Premier League | ×0,89 | ×0,81 | ×0,79 | −0,16 |
| MLS | ×1,25 | ×1,10 | ×1,03 | +0,04 |

Brezilya reyting farkında Portekiz ve Belçika seviyesinde, Süper Lig'in biraz altında çıktı. Brezilya'dan Süper Lig'e doğrudan gelen oyuncu sadece 3. Katsayı çoğunlukla Brezilya ile Avrupa arasındaki 181 geçişten ve diğer ligler üzerinden öğreniliyor. Bu yüzden aralıklar geniş: gol çarpanı %95 güvenle 0,95 ile 1,21 arasında.

## Sınırlar

- **Güvenilir olanlar:** Gol, asist, isabetli şut, kilit pas ve reyting. Geri testte lig katsayısı sadece bunlarda tahmini iyileştirdi. Pas, top kapma, araya girme, ikili mücadele, çalım ve faul katsayıları tabloda var ama `guvenilir = False`. Bu istatistikler ligden çok takımın oyun tarzına bağlı.
- **Pas isabet oranı yok.** API'nin sezon toplamındaki alan karışık: bazı oyuncularda yüzde, bazılarında maç başına isabetli pas sayısı. Doğru oran için maç maç veri çekmek gerekiyor.
- **Koşu mesafesi yok.** API-Football fiziksel veri vermiyor. Bu veri sadece ücretli takip (tracking) sağlayıcılarında var.
