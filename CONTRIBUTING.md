# Katkı Rehberi

Berk IPTV'ye katkı vermek istediğiniz için teşekkürler! Bu proje **GPL-2.0-or-later**
lisanslıdır ve kullanıcı geri bildirimleriyle gelişir. Küçük büyük her katkı (hata bildirimi,
çeviri, ekran görüntüsü, kod, dokümantasyon) değerlidir.

## Önce kurallar

- **Saygılı ve yapıcı olun.** Hata bildirimleri ve isteklerde açık, anlaşılır bir dil kullanın.
- **Kişisel bilgi paylaşmayın:** M3U adresleri, kullanıcı adları, şifreler, IP adresleri,
  gerçek yayın adresleri Issue/PR/commit içine girmemelidir. Örnekler için `ornek.invalid`,
  `example.com` veya `127.0.0.1` gibi yer tutucular kullanın; ekran görüntülerinde hassas
  alanları kapatın.
- **Yasal olmayan içerik yoktur:** Korsan yayın adresi, şifreli kaynak paylaşımı, DRM kırma
  veya yasal olmayan yayınlara yönlendirme kabul edilmez. Katkılar yalnızca yasal kullanımı
  kolaylaştıran oynatıcı özellikleriyle ilgilidir.
- **Kapsam:** Kodi 19+ (Python 3), cihaz/platform bağımsız, dış hesap/servis gerektirmeyen,
  telemetri içermeyen bir eklenti. Kaynak kodu yalnızca Kodi API'si ve Python standart
  kütüphanesini kullanır.

## Hata bildirimi

1. GitHub **Issues → New issue → Hata bildirimi** şablonunu doldurun.
2. Kodi sürümünü, cihazı/işletim sistemini, sorunu adım adım ve beklenen davranışı yazın.
3. Mümkünse Kodi log dosyasından `[BerkIPTV]` ve hata satırlarını ekleyin
   ([KULLANIM.md](docs/KULLANIM.md) §15'te log yolları yazılıdır). Logu paylaşmadan önce
   kişisel bilgileri maskeleyin.

## Yeni özellik / ilave isteği

- **Issues → New issue → Özellik / istek** şablonunu kullanın.
- İsteğin hangi durumda işe yarayacağını ve varsa nasıl çalışmasını beklediğinizi açıklayın.
- Bir istek sizde varsa mevcut kayda `👍` verin veya +1 yorumu bırakın; tekrar eden kayıt
  açmayın. Uygun istekler sürüm planına alınır.

## Geliştirme ortamı

Gerekenler: Python 3.10+ (yalnızca standart kütüphane; CI 3.12 ve 3.13 ile çalışır),
`git`, `zip`. Kodi kurulu olması gerekmez; testler Kodi API'sini taklit eder.

```bash
python3 -m unittest discover -s tests -v   # tüm testler
./build.sh                                  # testler + dist/plugin.video.berkiptv-<sürüm>.zip
```

Yapı:

- `plugin.video.berkiptv/core.py` — Kodi'den bağımsız saf yardımcılar (M3U ayrıştırma,
  filtreler, durum/kaynak dosyaları, header/URL yardımcıları). **Kodi API'si kullanmaz.**
- `plugin.video.berkiptv/default.py` — Kodi arayüzü, ağ/önbellek, oynatma, bağlam/playlist/stream.
  Kodi API'sini yalnızca burada ve panel modüllerinde kullanın (`xbmc`, `xbmcgui`, `xbmcplugin`,
  `xbmcvfs`, `xbmcaddon`).
- `plugin.video.berkiptv/osd_liste.py` — yayın sırasında logolu kanal listesi paneli
  (`WindowXMLDialog` + `resources/skins/Default/720p/DialogBerkIptvListe.xml`).
- `plugin.video.berkiptv/analiz.py` — Spektrum / ağ analizi paneli
  (`WindowXMLDialog` + `resources/skins/Default/720p/DialogBerkIptvAnaliz.xml`); grafik
  PNG'sini `core.spektrum_png` üretir.
- `plugin.video.berkiptv/resources/keymaps/berk-iptv.xml` — isteğe bağlı yayın içi kısayol
  tuşları (kullanıcı `userdata/keymaps/` altına kopyalar; eklenti kendi kuramaz).
- `tests/test_core.py` — saf fonksiyon testleri (`unittest`).
- `tests/test_addon_smoke.py` — Kodi API taklitleriyle arayüz akışı ve menü testleri.
- `docs/` — kullanım kılavuzu, ekran görüntüleri, örnek M3U.

### Kod kuralları

- Yeni dosyaların başına SPDX başlığı koyun:
  ```python
  # SPDX-License-Identifier: GPL-2.0-or-later
  # Copyright (C) 2026 Berk IPTV contributors
  ```
- Mevcut kod düzenine uyun (4 boşluk girinti, `%` biçimlendirme, Türkçe kullanıcı metinleri,
  `\uXXXX` kaçışlarıyla ASCII kaynak dosyası).
- Kodi 19+ uyumu şarttır: `xbmcvfs.translatePath`, `xbmc.LOGINFO`, `urllib.request` /
  `urllib.parse`, Python 3 sözdizimi. Eski Python 2 API'leri (`xbmc.translatePath`,
  `urllib2`, `xbmc.LOGNOTICE`) kullanılmaz.
- Yeni bir davranış ekliyorsanız testini de ekleyin. Testlerde ağa çıkılmaz; gerçek M3U
  veya şifre kullanılmaz.
- Panel XML'lerinde renkleri hex (`FFFFFFFF` gibi) ve yaygın font adlarını (`font12`,
  `font13`, `font20`) kullanın; `special://home/addons/plugin.video.berkiptv/...` yolları zip
  kurulumuyla uyumludur. Panel görselleri eklenti içinde (`resources/`) durur, skin'e bağımlı
  olmamalıdır.
- Keymap değişikliklerinde kullanıcı dosyayı kendisi kopyalar; eklenti keymap'i zorla
  yükleyemez. Varsayılan tuşlar `docs/KULLANIM.md` 13. bölümde belgelidir.
- Kodi API'sinde olmayan/yeni sürümlere ait yöntemleri `try/except` ile geriye dönük uyumlu
  kullanın.
- Kullanıcıya gösterilen hata mesajları Türkçe ve anlaşılır olmalı; loglarda kaynak
  adresleri ve şifreler yazılmamalı.
- `./build.sh` zip dosyasını `plugin.video.berkiptv/` klasörünü kök altında tutacak şekilde
  üretir; zip içine test/dokümantasyon dosyası konulmaz.

### Yeni özellik önerirken

- Arayüz metinleri Türkçe olsun; Kodi'nin kendi görünüm ve skinlerinde çalışsın
  (ekran düzenini zorlamayın).
- Ek üçüncü taraf bağımlılığı eklemeyin (özellikle büyük kütüphaneler); gerekiyorsa stdlib
  tercih edin. Yeni bir Kodi eklentisi bağımlılığı gerekiyorsa `addon.xml`'e `<import>`
  ekleyin ve nedenini PR açıklamasına yazın.
- Cihaz bağımsızlığı: sabit IP/port/hostname, kişisel hesap, ücretli servis veya platforma
  özgü özellik eklemeyin.

## Pull Request akışı

1. Depoyu fork'layın ve `main` dalından yeni bir dal açın
   (`git checkout -b ozellik/kisa-aciklama`).
2. Değişikliği yapın, testleri çalıştırın: `python3 -m unittest discover -s tests -v`.
3. Gerekirse `./build.sh` ile zip'i üretip deneyin; zip'i **PR'a eklemeyin**
   (`dist/` `.gitignore`'da).
4. Commit'lerinizde kişisel bilgi/gerçek kaynak adresi bulunmasın. Açık ve anlaşılır commit
   mesajları yazın.
5. PR şablonundaki kontrol listesini doldurun. Değişikliklerin amacını ve varsa ekran
   görüntülerini PR açıklamasına ekleyin (hassas bilgileri kapatarak).

## Lisans

Katkılarınız projenin lisansı olan **GPL-2.0-or-later** altında yayımlanır. Katkı vererek
bu lisans koşullarına uygunluk beyan etmiş olursunuz.

Sorularınız için bir Issue açabilirsiniz. Katkılarınız için tekrar teşekkürler!
