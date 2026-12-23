## Ne değişti?

Kısa açıklama: hangi sorunu çözer / hangi özelliği ekler? İlgili Issue varsa bağlantı: `#...`

## Nasıl test edildi?

- [ ] `python3 -m unittest discover -s tests -v` geçti
- [ ] Kodi (sürüm: …) üzerinde denendi: …
- [ ] Gerekirse `./build.sh` ile zip üretildi

## Kontrol listesi

- [ ] Yeni dosyalarda SPDX `GPL-2.0-or-later` başlığı var
- [ ] Yeni davranış için test eklendi/güncellendi
- [ ] Kodda kişisel bilgi, gerçek M3U adresi, şifre veya IP yok
- [ ] Kullanıcı metinleri Türkçe ve anlaşılır
- [ ] Kodi 19+ uyumlu API kullanıldı (Python 3, `xbmcvfs.translatePath`, `xbmc.LOGINFO`)
- [ ] Ekran düzeni zorlanmadı; farklı skin/görünümlerde çalışır
