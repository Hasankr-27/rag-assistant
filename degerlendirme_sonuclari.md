# Değerlendirme sonuçları

24 soru, ilk 5 parça.

| Ayar | Bulma | Seçim (doğrudan) | Seçim (farklı kelimeler) | Ret (notlarda yok) | Genel başarı | Soru başına süre |
|---|---|---|---|---|---|---|
| Sadece anlam araması | %85 (17/20) | %90 (9/10) | %30 (3/10) | %100 (4/4) | %67 (16/24) | 0.6 sn |
| Hibrit (anlam + BM25) | %80 (16/20) | %90 (9/10) | %40 (4/10) | %100 (4/4) | %71 (17/24) | 0.7 sn |
| Hibrit + sorgu genişletme | %85 (17/20) | %90 (9/10) | %60 (6/10) | %100 (4/4) | %79 (19/24) | 1.4 sn |

## Sadece anlam araması

| | Tür | Soru | Beklenen | Bulunan | Seçilen |
|---|---|---|---|---|---|
| ✓ | dogrudan | unsafe kod nedir | 11.hafta s.[2, 3] | 11.hafta s.11, 11.hafta s.3, 11.hafta s.3, 11.hafta s.2, 11.hafta s.12 | 11.hafta s.3, 11.hafta s.2 |
| ✓ | dogrudan | #define komutu ne işe yarar | 11.hafta s.[16] | 11.hafta s.16, 11.hafta s.17, 11.hafta s.26, 11.hafta s.18, 11.hafta s.32 | 11.hafta s.16 |
| ✓ | dogrudan | #undef ne yapar | 11.hafta s.[17] | 11.hafta s.17, 11.hafta s.18, 11.hafta s.22, 11.hafta s.27, 11.hafta s.32 | 11.hafta s.17 |
| ✓ | dogrudan | StreamReader sınıfı nedir | 11.hafta s.[70, 71] | 11.hafta s.70, 11.hafta s.73, 11.hafta s.71, 11.hafta s.72, 11.hafta s.74 | 11.hafta s.70, 11.hafta s.71 |
| ✓ | dogrudan | Directory sınıfı hangi isim alanında bulunur | 11.hafta s.[37] | 11.hafta s.37, 11.hafta s.52, 11.hafta s.51, 11.hafta s.40, 11.hafta s.45 | 11.hafta s.37 |
| ✓ | dogrudan | & operatörü ne işe yarar | 11.hafta s.[5] | 11.hafta s.5, 10.hafta s.56, 10.hafta s.54, 10.hafta s.39, 10.hafta s.18 | 11.hafta s.5 |
| ✓ | farkli | bellek adresini tutan değişken | 11.hafta s.[4, 5, 6, 7] | 11.hafta s.7, 11.hafta s.40, 11.hafta s.40, 11.hafta s.5, 11.hafta s.38 | 11.hafta s.7, 11.hafta s.5 |
| ✓ | farkli | kodun bazı kısımlarının derlenmemesini nasıl sağlarım | 11.hafta s.[15, 18, 19, 20] | 11.hafta s.3, 11.hafta s.18, 11.hafta s.34, 11.hafta s.34, 11.hafta s.30 | 11.hafta s.18, 11.hafta s.34 |
| ✗ | farkli | metin dosyasına satır satır yazı yazmak için ne kullanılır | 11.hafta s.[73, 74, 75] | 11.hafta s.84, 11.hafta s.66, 11.hafta s.79, 11.hafta s.74, 11.hafta s.78 | 11.hafta s.66 |
| ✓ | farkli | derleme sırasında programcıya uyarı mesajı göstermek | 11.hafta s.[28] | 11.hafta s.33, 11.hafta s.28, 11.hafta s.27, 11.hafta s.18, 11.hafta s.2 | 11.hafta s.28 |
| ✗ | farkli | kodu katlanabilir bölümlere ayırmak | 11.hafta s.[34] | 11.hafta s.66, 10.hafta s.10, 10.hafta s.13, 10.hafta s.48, 11.hafta s.29 | YOK |
| ✗ | farkli | bir dosyanın uzantısını nasıl değiştiririm | 11.hafta s.[58, 59, 60] | 11.hafta s.60, 11.hafta s.58, 11.hafta s.30, 11.hafta s.91, 11.hafta s.51 | YOK |
| ✓ | dogrudan | try catch nedir | 10.hafta s.[4, 7] | 10.hafta s.4, 10.hafta s.7, 10.hafta s.58, 10.hafta s.6, 10.hafta s.3 | 10.hafta s.4, 10.hafta s.7, 10.hafta s.3 |
| ✓ | dogrudan | finally bloğu ne işe yarar | 10.hafta s.[4, 7] | 10.hafta s.7, 10.hafta s.4, 10.hafta s.5, 11.hafta s.67, 11.hafta s.18 | 10.hafta s.7, 10.hafta s.5 |
| ✓ | dogrudan | ?? operatörü ne işe yarar | 10.hafta s.[56] | 10.hafta s.56, 11.hafta s.5, 10.hafta s.54, 10.hafta s.39, 10.hafta s.39 | 10.hafta s.56 |
| ✗ | dogrudan | şablon tiplerde kısıtlar nasıl tanımlanır | 10.hafta s.[46, 48] | 10.hafta s.40, 10.hafta s.49, 10.hafta s.42, 10.hafta s.44, 10.hafta s.40 | 10.hafta s.40, 10.hafta s.49, 10.hafta s.44, 10.hafta s.40 |
| ✗ | farkli | program çökmesin diye kullanılan koda ne denir | 10.hafta s.[2, 4] | 11.hafta s.18, 10.hafta s.4, 11.hafta s.27, 11.hafta s.33, 10.hafta s.10 | YOK |
| ✗ | farkli | sıfıra bölme hatası olunca program nasıl devam ettirilir | 10.hafta s.[10] | 10.hafta s.10, 10.hafta s.13, 10.hafta s.62, 10.hafta s.70, 11.hafta s.29 | 10.hafta s.13 |
| ✗ | farkli | değer tipli bir değişkene null atanabilir mi | 10.hafta s.[54, 56] | 10.hafta s.39, 10.hafta s.53, 10.hafta s.56, 10.hafta s.55, 10.hafta s.54 | 10.hafta s.53 |
| ✗ | farkli | bir şey olduğunda başka metotların haberdar edilmesi | 10.hafta s.[33] | 10.hafta s.30, 10.hafta s.32, 10.hafta s.66, 10.hafta s.31, 10.hafta s.28 | 10.hafta s.30, 10.hafta s.32, 10.hafta s.66, 10.hafta s.28 |
| ✓ | yok | Python'da liste nasıl sıralanır | notlarda yok | 11.hafta s.14, 11.hafta s.90, 11.hafta s.88, 11.hafta s.39, 10.hafta s.48 | YOK |
| ✓ | yok | SQL'de JOIN nedir | notlarda yok | 11.hafta s.80, 10.hafta s.62, 10.hafta s.68, 10.hafta s.72, 11.hafta s.88 | YOK |
| ✓ | yok | try catch performansı ne kadar etkiler | notlarda yok | 10.hafta s.6, 10.hafta s.7, 10.hafta s.4, 10.hafta s.58, 10.hafta s.10 | YOK |
| ✓ | yok | StreamReader ile dosyayı şifrelemek mümkün mü | notlarda yok | 11.hafta s.70, 11.hafta s.73, 11.hafta s.49, 11.hafta s.72, 11.hafta s.71 | YOK |

## Hibrit (anlam + BM25)

| | Tür | Soru | Beklenen | Bulunan | Seçilen |
|---|---|---|---|---|---|
| ✓ | dogrudan | unsafe kod nedir | 11.hafta s.[2, 3] | 11.hafta s.3, 11.hafta s.11, 11.hafta s.3, 11.hafta s.2, 11.hafta s.12 | 11.hafta s.3, 11.hafta s.2 |
| ✓ | dogrudan | #define komutu ne işe yarar | 11.hafta s.[16] | 11.hafta s.16, 11.hafta s.17, 11.hafta s.26, 11.hafta s.18, 11.hafta s.20 | 11.hafta s.16 |
| ✓ | dogrudan | #undef ne yapar | 11.hafta s.[17] | 11.hafta s.17, 11.hafta s.15, 11.hafta s.78, 11.hafta s.78, 11.hafta s.73 | 11.hafta s.17 |
| ✓ | dogrudan | StreamReader sınıfı nedir | 11.hafta s.[70, 71] | 11.hafta s.70, 11.hafta s.73, 11.hafta s.72, 11.hafta s.77, 11.hafta s.71 | 11.hafta s.70, 11.hafta s.72 |
| ✓ | dogrudan | Directory sınıfı hangi isim alanında bulunur | 11.hafta s.[37] | 11.hafta s.37, 11.hafta s.45, 11.hafta s.51, 11.hafta s.40, 11.hafta s.52 | 11.hafta s.37 |
| ✓ | dogrudan | & operatörü ne işe yarar | 11.hafta s.[5] | 11.hafta s.5, 10.hafta s.56, 10.hafta s.39, 10.hafta s.54, 10.hafta s.18 | 11.hafta s.5 |
| ✓ | farkli | bellek adresini tutan değişken | 11.hafta s.[4, 5, 6, 7] | 11.hafta s.7, 11.hafta s.5, 11.hafta s.7, 11.hafta s.41, 11.hafta s.4 | 11.hafta s.7, 11.hafta s.7 |
| ✓ | farkli | kodun bazı kısımlarının derlenmemesini nasıl sağlarım | 11.hafta s.[15, 18, 19, 20] | 11.hafta s.15, 11.hafta s.18, 11.hafta s.3, 11.hafta s.30, 11.hafta s.26 | 11.hafta s.15, 11.hafta s.18 |
| ✗ | farkli | metin dosyasına satır satır yazı yazmak için ne kullanılır | 11.hafta s.[73, 74, 75] | 11.hafta s.66, 11.hafta s.70, 11.hafta s.82, 11.hafta s.79, 11.hafta s.84 | 11.hafta s.70 |
| ✓ | farkli | derleme sırasında programcıya uyarı mesajı göstermek | 11.hafta s.[28] | 11.hafta s.28, 11.hafta s.33, 11.hafta s.15, 11.hafta s.2, 11.hafta s.26 | 11.hafta s.28, 11.hafta s.15 |
| ✓ | farkli | kodu katlanabilir bölümlere ayırmak | 11.hafta s.[34] | 10.hafta s.72, 11.hafta s.29, 11.hafta s.34, 10.hafta s.5, 10.hafta s.71 | 11.hafta s.34 |
| ✗ | farkli | bir dosyanın uzantısını nasıl değiştiririm | 11.hafta s.[58, 59, 60] | 11.hafta s.60, 11.hafta s.30, 11.hafta s.41, 11.hafta s.59, 11.hafta s.47 | 11.hafta s.30 |
| ✓ | dogrudan | try catch nedir | 10.hafta s.[4, 7] | 10.hafta s.7, 10.hafta s.4, 10.hafta s.6, 11.hafta s.92, 10.hafta s.3 | 10.hafta s.4, 10.hafta s.3 |
| ✓ | dogrudan | finally bloğu ne işe yarar | 10.hafta s.[4, 7] | 10.hafta s.7, 10.hafta s.5, 10.hafta s.4, 10.hafta s.10, 10.hafta s.6 | 10.hafta s.4 |
| ✓ | dogrudan | ?? operatörü ne işe yarar | 10.hafta s.[56] | 11.hafta s.5, 10.hafta s.56, 10.hafta s.39, 10.hafta s.54, 10.hafta s.39 | 10.hafta s.56 |
| ✗ | dogrudan | şablon tiplerde kısıtlar nasıl tanımlanır | 10.hafta s.[46, 48] | 10.hafta s.40, 10.hafta s.49, 10.hafta s.44, 10.hafta s.42, 10.hafta s.40 | 10.hafta s.40, 10.hafta s.49, 10.hafta s.44, 10.hafta s.40 |
| ✗ | farkli | program çökmesin diye kullanılan koda ne denir | 10.hafta s.[2, 4] | 11.hafta s.18, 11.hafta s.2, 10.hafta s.10, 11.hafta s.15, 11.hafta s.27 | YOK |
| ✗ | farkli | sıfıra bölme hatası olunca program nasıl devam ettirilir | 10.hafta s.[10] | 10.hafta s.10, 10.hafta s.13, 10.hafta s.62, 11.hafta s.29, 11.hafta s.45 | 10.hafta s.13 |
| ✗ | farkli | değer tipli bir değişkene null atanabilir mi | 10.hafta s.[54, 56] | 10.hafta s.39, 10.hafta s.53, 10.hafta s.56, 10.hafta s.55, 10.hafta s.39 | 10.hafta s.53 |
| ✗ | farkli | bir şey olduğunda başka metotların haberdar edilmesi | 10.hafta s.[33] | 10.hafta s.29, 10.hafta s.28, 10.hafta s.29, 10.hafta s.31, 10.hafta s.30 | 10.hafta s.28, 10.hafta s.29 |
| ✓ | yok | Python'da liste nasıl sıralanır | notlarda yok | 11.hafta s.90, 10.hafta s.73, 11.hafta s.88, 11.hafta s.39, 11.hafta s.89 | YOK |
| ✓ | yok | SQL'de JOIN nedir | notlarda yok | 11.hafta s.80, 10.hafta s.62, 10.hafta s.68, 10.hafta s.72, 11.hafta s.88 | YOK |
| ✓ | yok | try catch performansı ne kadar etkiler | notlarda yok | 10.hafta s.7, 10.hafta s.6, 10.hafta s.4, 11.hafta s.92, 10.hafta s.3 | YOK |
| ✓ | yok | StreamReader ile dosyayı şifrelemek mümkün mü | notlarda yok | 11.hafta s.70, 11.hafta s.49, 11.hafta s.73, 11.hafta s.72, 11.hafta s.63 | YOK |

## Hibrit + sorgu genişletme

| | Tür | Soru | Beklenen | Bulunan | Seçilen |
|---|---|---|---|---|---|
| ✓ | dogrudan | unsafe kod nedir | 11.hafta s.[2, 3] | 11.hafta s.3, 11.hafta s.3, 11.hafta s.11, 11.hafta s.2, 11.hafta s.33 | 11.hafta s.3, 11.hafta s.11 |
| ✓ | dogrudan | #define komutu ne işe yarar | 11.hafta s.[16] | 11.hafta s.16, 11.hafta s.26, 11.hafta s.18, 11.hafta s.20, 11.hafta s.17 | 11.hafta s.16 |
| ✓ | dogrudan | #undef ne yapar | 11.hafta s.[17] | 11.hafta s.17, 11.hafta s.15, 11.hafta s.78, 11.hafta s.78, 11.hafta s.73 | 11.hafta s.17 |
| ✓ | dogrudan | StreamReader sınıfı nedir | 11.hafta s.[70, 71] | 11.hafta s.70, 11.hafta s.73, 11.hafta s.49, 11.hafta s.72, 11.hafta s.77 | 11.hafta s.70, 11.hafta s.72 |
| ✓ | dogrudan | Directory sınıfı hangi isim alanında bulunur | 11.hafta s.[37] | 11.hafta s.37, 11.hafta s.40, 11.hafta s.45, 11.hafta s.51, 11.hafta s.37 | 11.hafta s.37 |
| ✓ | dogrudan | & operatörü ne işe yarar | 11.hafta s.[5] | 11.hafta s.5, 10.hafta s.56, 10.hafta s.54, 10.hafta s.39, 10.hafta s.18 | 11.hafta s.5 |
| ✓ | farkli | bellek adresini tutan değişken | 11.hafta s.[4, 5, 6, 7] | 11.hafta s.7, 11.hafta s.2, 11.hafta s.14, 11.hafta s.5, 11.hafta s.7 | 11.hafta s.7, 11.hafta s.7 |
| ✓ | farkli | kodun bazı kısımlarının derlenmemesini nasıl sağlarım | 11.hafta s.[15, 18, 19, 20] | 11.hafta s.15, 11.hafta s.30, 11.hafta s.24, 11.hafta s.26, 11.hafta s.34 | 11.hafta s.15, 11.hafta s.24 |
| ✗ | farkli | metin dosyasına satır satır yazı yazmak için ne kullanılır | 11.hafta s.[73, 74, 75] | 11.hafta s.45, 11.hafta s.66, 11.hafta s.49, 11.hafta s.48, 11.hafta s.46 | 11.hafta s.66, 11.hafta s.49 |
| ✓ | farkli | derleme sırasında programcıya uyarı mesajı göstermek | 11.hafta s.[28] | 11.hafta s.28, 11.hafta s.33, 11.hafta s.15, 11.hafta s.27, 11.hafta s.18 | 11.hafta s.28, 11.hafta s.15 |
| ✓ | farkli | kodu katlanabilir bölümlere ayırmak | 11.hafta s.[34] | 10.hafta s.72, 10.hafta s.71, 11.hafta s.15, 11.hafta s.34, 10.hafta s.5 | 11.hafta s.34 |
| ✗ | farkli | bir dosyanın uzantısını nasıl değiştiririm | 11.hafta s.[58, 59, 60] | 11.hafta s.60, 11.hafta s.47, 11.hafta s.55, 11.hafta s.30, 11.hafta s.46 | YOK |
| ✓ | dogrudan | try catch nedir | 10.hafta s.[4, 7] | 10.hafta s.7, 10.hafta s.4, 10.hafta s.6, 10.hafta s.3, 11.hafta s.92 | 10.hafta s.4, 10.hafta s.3 |
| ✓ | dogrudan | finally bloğu ne işe yarar | 10.hafta s.[4, 7] | 10.hafta s.7, 10.hafta s.5, 10.hafta s.4, 10.hafta s.3, 10.hafta s.10 | 10.hafta s.4, 10.hafta s.3, 10.hafta s.10 |
| ✓ | dogrudan | ?? operatörü ne işe yarar | 10.hafta s.[56] | 10.hafta s.56, 11.hafta s.5, 10.hafta s.54, 10.hafta s.39, 10.hafta s.39 | 10.hafta s.56 |
| ✗ | dogrudan | şablon tiplerde kısıtlar nasıl tanımlanır | 10.hafta s.[46, 48] | 10.hafta s.49, 10.hafta s.40, 10.hafta s.44, 10.hafta s.42, 10.hafta s.41 | 10.hafta s.49, 10.hafta s.40, 10.hafta s.44, 10.hafta s.42, 10.hafta s.41 |
| ✓ | farkli | program çökmesin diye kullanılan koda ne denir | 10.hafta s.[2, 4] | 10.hafta s.5, 10.hafta s.13, 10.hafta s.10, 10.hafta s.2, 10.hafta s.4 | 10.hafta s.4 |
| ✓ | farkli | sıfıra bölme hatası olunca program nasıl devam ettirilir | 10.hafta s.[10] | 10.hafta s.13, 10.hafta s.10, 10.hafta s.5, 11.hafta s.29, 10.hafta s.59 | 10.hafta s.10, 10.hafta s.5 |
| ✗ | farkli | değer tipli bir değişkene null atanabilir mi | 10.hafta s.[54, 56] | 10.hafta s.53, 10.hafta s.39, 10.hafta s.56, 10.hafta s.54, 10.hafta s.54 | 10.hafta s.39 |
| ✗ | farkli | bir şey olduğunda başka metotların haberdar edilmesi | 10.hafta s.[33] | 10.hafta s.28, 10.hafta s.29, 10.hafta s.31, 10.hafta s.30, 10.hafta s.66 | 10.hafta s.28, 10.hafta s.29, 10.hafta s.30 |
| ✓ | yok | Python'da liste nasıl sıralanır | notlarda yok | 11.hafta s.14, 11.hafta s.90, 10.hafta s.73, 10.hafta s.72, 11.hafta s.31 | YOK |
| ✓ | yok | SQL'de JOIN nedir | notlarda yok | 11.hafta s.87, 10.hafta s.72, 10.hafta s.62, 11.hafta s.80, 11.hafta s.88 | YOK |
| ✓ | yok | try catch performansı ne kadar etkiler | notlarda yok | 10.hafta s.7, 10.hafta s.6, 10.hafta s.3, 10.hafta s.4, 10.hafta s.5 | YOK |
| ✓ | yok | StreamReader ile dosyayı şifrelemek mümkün mü | notlarda yok | 11.hafta s.70, 11.hafta s.49, 11.hafta s.73, 11.hafta s.72, 11.hafta s.77 | YOK |
