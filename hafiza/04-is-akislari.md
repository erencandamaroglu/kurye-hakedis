# 04 - İş Akışları

## Hakediş ve bakiye

- **Hakediş** = saat × saatlik ücret + km × km ücreti + ek.
- **Bakiye** = hakedişler + prim − ödemeler − avans − kesinti ± devir.
- Artı bakiye: personele ödenecek. Eksi bakiye: fazla ödeme veya avans.

| Tür | Bakiyeye etkisi |
|---|---|
| Günlük kayıt | + hakediş, − o gün ödenen |
| Ödeme, avans, kesinti | − |
| Prim | + |
| Devir | işaretine göre; eksi tutar yalnızca burada girilir |

## Tarihli ücret

Gün, o tarihte geçerli son ücretle hesaplanır. Zamda mevcut satır değiştirilmez, yeni tarihli satır eklenir. Mevcut satırı değiştirmek **geçmiş hakedişleri de değiştirir**. Ücreti olmayan tarihte hakediş 0 çıkar; Günlük Giriş kırmızı uyarı gösterir.

## Günlük giriş

Bir günün bütün aktif personeli tek tabloda. Boş satır kaydedilmez; dolu kayıt boşaltılırsa silinir. Gün sonu bakiyesi = önceki günler + o günün cari hareketleri + hakediş − ödenen. "Ödenen = Hakediş" seçili satırlara ya da herkese uygulanır.

## Cari ekstresi

Seçilen ayda ilk satır devreden bakiyedir. Aynı gün önce günlük kayıt, sonra cari hareketler sıralanır. Yazdırılan ekstrede imza alanı vardır.

## Yedek

| Ne zaman | Dosya eki |
|---|---|
| Günün ilk açılışı (son 90 saklanır) | `-otomatik` |
| Ayarlar → Şimdi yedekle | `-elle` |
| Personel silmeden önce | `-silme-oncesi` |
| Geri yüklemeden önce | `-geri-yukleme-oncesi` |
| Program güncellemesinden önce | `-guncelleme-oncesi` |

Yalnızca `-otomatik` yedekler kendiliğinden silinir.
