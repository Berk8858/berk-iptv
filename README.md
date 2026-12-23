# Berk IPTV

**Kodi 19+ (Matrix, Nexus, Omega) için bağımsız, açık kaynaklı M3U/M3U8 IPTV oynatıcı.**

Kendi yasal M3U/M3U8 kaynaklarınızı ekleyip kanallarınızı logolarıyla, gruplarıyla,
favorileriyle, arama ve son izlenenler özellikleriyle Kodi içinden izlersiniz.
Eklentinin içinde **hiçbir kanal, yayın adresi, playlist veya şifre yoktur**; her şey
cihazınızda kalır.

![Berk IPTV ana menü](docs/screenshots/03-ana-menu.jpg)

- **Kurulum ve kullanım kılavuzu (ekran görüntülü, ayrıntılı):** [`docs/KULLANIM.md`](docs/KULLANIM.md)
- **İndirilebilir paket:** [Releases](../../releases) sayfasındaki `plugin.video.berkiptv-1.2.0.zip`
  (geliştirici paketi `./build.sh` ile de oluşturabilir)
- **Lisans:** GPL-2.0-or-later (`LICENSE.txt`)

---

## Özellikler

- **Kaynak yönetimi:** Birden fazla M3U/M3U8 kaynağı ekleme, düzenleme, silme, tek tek veya
  toplu yenileme. `http://`, `https://`, `file://`, `special://`, `smb://`, `nfs://` ve yerel
  dosya yolları desteklenir; protokol yazmazsanız `http://` otomatik eklenir.
- **İsteğe bağlı HTTP Basic Auth:** kaynakla birlikte kullanıcı adı/şifre girebilirsiniz.
  Bilgiler yalnızca kaynağın kendi sunucusuna gönderilir.
- **M3U ayrıştırma:** `#EXTINF` alanları (`tvg-name`, `tvg-logo`, `tvg-id`, `tvg-chno`,
  `tvg-language`, `tvg-country`, `tvg-desc`, `group-title`), `#EXTGRP` ve `#EXTVLCOPT`
  (`http-user-agent`, `http-referrer`).
- **Kanal listesi:** kanal logoları, bilgi satırı (`grup · #no · dil · açıklama · kaynak`),
  sabit kanal kimlikleri (URL değişse de favori/son kaybolmaz).
- **Gruplar (3 bölüm):** **İçerik Türleri** (Haber, Spor, Belgesel, Genel, Çocuk, Müzik,
  Sinema…; M3U `group-title` değerleri `;` ile çoklu olabilir ve Türkçeleştirilir),
  **Ülkeler** (`tvg-country` veya `tvg-id` son eki: `Kanal.tr@HD` → Türkiye; ~100 ülke adı
  Türkçe) ve **Kaynak Grupları** (ham M3U grupları). iptv-org listeleriyle uyumlu.
- **Arama:** tüm kaynaklarda ad/açıklama/grup içinde Türkçe büyük-küçük harf uyumlu arama.
- **Favoriler:** OK tuşuyla ekle/çıkar ekranı, favori listesi, listede `★` işareti.
- **Son izlenenler:** son 12 kanal; listede izlendi/ilerleme işaretleri.
- **Oynatma:** HLS (`.m3u8`/`.m3u`) doğrudan Kodi oynatıcıda; header (`User-Agent`, `Referer`,
  Basic Auth) desteği. DASH (`.mpd`) için InputStream Adaptive (Kodi deposundan) önerilir.
- **Yayın sırasında kanal listesi (OSD):** İsteğe bağlı `keymap` ile kumandada `Info`/`Title`
  (klavyede `i`) tuşu, o an açtığınız listenin logolu kanal panelini açar; OK ile kanal
  değiştirilir, yayın kesilmez. Panel her Kodi temasının üzerinde açılır.
- **Yayın sırasında kanal geçişi:** `keymap` ile Yukarı/Aşağı önceki/sonraki kanal (sarmalı);
  açtığınız liste bağlamı (Tüm Kanallar, grup, favori, arama, kaynak) korunur.
- **Spektrum (ağ analizi):** `keymap` ile kumandada kırmızı tuş (klavyede `s`): sağ panelde
  canlı video arkasında anlık hız (Mbps), ortalama/tepe/TX, bağlantı türü, video bilgisi ve
  20 saniyelik bant genişliği grafiği. Linux/Android/LibreELEC'te ölçer; Windows/macOS'ta
  "ölçülemiyor" bilgisi verir.
- **Önbellek:** 5 dakikalık yerel kanal listesi önbelleği; kaynak geçici olarak kapalıysa
  eski önbellek kullanılır (Kodi yeniden başlayana kadar).
- **Türkçe arayüz**, Kodi'nin kendi görünümünü kullanır (liste/kart/skin fark etmez),
  harici bağımlılık yoktur, telemetri veya internet bağlantısı (kaynağınız dışında) yoktur.

---

## Ekran Görüntüleri

Tamamı **Kodi 21.3** üzerinde, tamamen kurgusal bir demo kaynağıyla (yerel test yayını)
alınmıştır. Gerçek kanal, gerçek yayın adresi, kullanıcı adı veya şifre içermez.

| | |
|---|---|
| **İlk açılış** — kaynak yokken ana menü ve `Yardım / İlk Kaynak` kartı<br>![İlk açılış](docs/screenshots/01-ilk-acilis.jpg) | **Yardım / İlk Kaynak** — kısa başlangıç rehberi<br>![Yardım](docs/screenshots/02-yardim.jpg) |
| **Ana menü** — kaynaklar ekli, favori ve son izlenen sayaçları<br>![Ana menü](docs/screenshots/03-ana-menu.jpg) | **Kaynak ekle — adres** — M3U adresi girişi (protokol otomatik eklenir)<br>![Kaynak adresi](docs/screenshots/04-kaynak-ekle-url.jpg) |
| **Kaynak ekle — ad** — boş bırakılırsa otomatik ad<br>![Kaynak adı](docs/screenshots/05-kaynak-ekle-ad.jpg) | **Kaynak ekle — kullanıcı** — isteğe bağlı Basic Auth (gerekirse şifre sorulur)<br>![Kullanıcı adı](docs/screenshots/06-kaynak-ekle-kullanici.jpg) |
| **Tüm Kanallar** — logolar, favori `★`, izlendi `✓` ve medya bilgisi<br>![Tüm Kanallar](docs/screenshots/07-tum-kanallar.jpg) | **Gruplar** — v1.2.0’da İçerik Türleri / Ülkeler / Kaynak Grupları kartları (görsel önceki demo)<br>![Gruplar](docs/screenshots/08-gruplar.jpg) |
| **Grup içi** — `Haber` grubunun kanalları<br>![Haber grubu](docs/screenshots/09-grup-kanallari.jpg) | **Kanal Ara** — tüm kaynaklarda arama girdisi<br>![Arama](docs/screenshots/10-arama-dialog.jpg) |
| **Arama sonucu** — `tv` için 5 sonuç<br>![Arama sonucu](docs/screenshots/11-arama-sonucu.jpg) | **Oynatma** — HLS yayını ve Kodi OSD (kanal adı, süre, kumanda)<br>![Oynatma](docs/screenshots/12-oynatma.jpg) |
| **Favorileri Yönet** — OK ile favori ekle/çıkar<br>![Favorileri Yönet](docs/screenshots/13-favorileri-yonet.jpg) | **Favoriler** — yalnız favori kanallar, `★` ile<br>![Favoriler](docs/screenshots/14-favoriler.jpg) |
| **Son İzlenenler** — son 12 kanal, en yeni başta<br>![Son İzlenenler](docs/screenshots/15-son-izlenenler.jpg) | **Kaynakları Yönet** — toplu yenileme ve kaynaklar<br>![Kaynakları Yönet](docs/screenshots/16-kaynaklari-yonet.jpg) |
| **Kaynak işlemleri** — Yenile / Düzenle / Sil / Vazgeç<br>![Kaynak işlemleri](docs/screenshots/17-kaynak-aksiyon.jpg) | **Silme onayı** — yanlışlıkla silmeye karşı onay sorusu<br>![Silme onayı](docs/screenshots/18-kaynak-silme-onayi.jpg) |
| **Yayın sırasında kanal listesi** — `Info`/`i` tuşuyla açılan logolu panel (arka planda yayın sürer)<br>![Yayında kanal listesi](docs/screenshots/19-yayinda-kanal-listesi.jpg) | **Spektrum (ağ analizi)** — canlı hız, ortalama/tepe, bağlantı ve 20 sn bant genişliği grafiği<br>![Spektrum](docs/screenshots/20-spektrum.jpg) |

---

## Kurulum (zip ile)

> Zip **Kodi 19 veya üzeri** (Python 3) içindir. Kodi 18 ve öncesi (Python 2, örn. eski
> LibreELEC 8/9 cihazlar) desteklenmez.

1. **Unknown sources / Bilinmeyen kaynakları** açın:
   Kodi → **Ayarlar → Eklentiler → Bilinmeyen kaynaklar** (Kodi 19'da
   **Ayarlar → Sistem → Eklentiler → Bilinmeyen kaynaklar**) ve onay uyarısını kabul edin.
2. `plugin.video.berkiptv-1.2.0.zip` dosyasını indirin (Releases sayfasından veya repo
   kökünde `./build.sh` çalıştırıp `dist/` klasöründen).
3. Kodi ana ekranı → **Eklentiler (Add-ons) → Zip dosyasından yükle (Install from zip file)**
   → zip dosyasını seçin. Sağ üstte "Berk IPTV eklentisi kuruldu" bildirimi çıkar.
4. **Eklentiler → Video eklentileri → Berk IPTV** yolundan açın (Kodi ana ekranında
   **Videolar → Eklentiler → Berk IPTV** olarak da görünür).
5. **Yeni Kaynak Ekle** kartına girip M3U/M3U8 adresinizi girin. Hepsi bu!

> **İsteğe bağlı:** Yayın izlerken logolu kanal listesi, Yukarı/Aşağı ile kanal geçişi ve
> Spektrum paneli için `keymap` dosyasını kopyalayın:
> `plugin.video.berkiptv/resources/keymaps/berk-iptv.xml` → Kodi profilinizdeki
> `userdata/keymaps/berk-iptv.xml`. Platform yolları, tuşlar ve kendi tuşunuzu seçme:
> [`docs/KULLANIM.md`](docs/KULLANIM.md) → **13. bölüm**.

**Cihaza göre kısa notlar**

- **Android TV / TV Box / telefon:** zip'i cihaza indirin (tarayıcı veya *Downloader*
  uygulaması); Kodi → Eklentiler → Zip dosyasından yükle → indirilenler klasöründen seçin.
- **Windows / Linux / macOS:** zip'i İndirilenler'e indirin; Kodi → Eklentiler → Zip
  dosyasından yükle → dosyayı seçin.
- **LibreELEC / CoreELEC (Kodi 19+):** zip'i `/storage/downloads` klasörüne kopyalayın
  (SMB/paylaşım, SCP veya USB); Kodi → Eklentiler → Zip dosyasından yükle → *Downloads*.
- **Güncelleme:** yeni zip'i aynı şekilde kurun; kaynaklarınız ve favorileriniz korunur
  (eklenti verileri `addon_data/plugin.video.berkiptv/` altında tutulur).
- **Kaldırma:** Eklentiler → Eklentilerim → Video eklentileri → Berk IPTV → Kaldır.

Ayrıntılı anlatım, her ekranın açıklaması, sorun giderme ve SSS için:
**[`docs/KULLANIM.md`](docs/KULLANIM.md)**

---

## Kullanım özeti

1. **Yeni Kaynak Ekle** → M3U/M3U8 adresini yazın (örn. `ornek.com/tv.m3u` yeterlidir;
   `http://` eklenir). İsteğe bağlı kaynak adı, kullanıcı adı ve şifre girin.
2. **Tüm Kanallar**, **Gruplar** veya ana menüdeki kaynak kartından kanallara ulaşın;
   OK ile oynatın, **Geri** ile dönün.
3. **Kanal Ara** ile tüm kaynaklarda arayın.
4. **Favorileri Yönet** ekranında kanalın üzerine gelip **OK** ile favoriye ekleyin/çıkarın;
   **Favoriler** ve **Son İzlenenler** kartlarından hızlıca ulaşın.
5. **Kaynakları Yönet** ekranından kaynağı yenileyin, düzenleyin veya silin (silme onaylıdır).
6. **Yayın sırasında** (`keymap` kuruluysa): Yukarı/Aşağı = önceki/sonraki kanal; `Info`/`Title`
   (klavye `i`) = logolu kanal listesi; kırmızı tuş (klavye `s`) = Spektrum (ağ analizi). Geri
   tuşu paneli kapatır.

İlk 5 dakikada yapılan kaynak güncellemeleri önbellekten okunur; anında tazelemek için
**Kaynakları Yönet → Tüm Kaynakları Yenile** veya kaynak menüsünden **Kanalları Yenile**.

### M3U örneği

Repo içinde kurgusal, çalışmayan adreslerden oluşan küçük bir format örneği vardır:
[`docs/ornek.m3u`](docs/ornek.m3u). Gerçek kaynağınızı kendiniz eklemelisiniz.

---

## Uyumluluk ve test durumu

- **Hedef:** Kodi 19 "Matrix", 20 "Nexus", 21 "Omega" ve sonrası (Python 3).
- **Geliştirme/test ortamı:** Bu sürüm **Kodi 21.3 (Linux, Flatpak)** üzerinde gerçek arayüzle
  uçtan uca test edilmiştir: kaynak ekleme (protokolsüz adres dahil), kanal/grup listeleri,
  arama, HLS oynatma, favori ekleme, son izlenenler, kaynak düzenleme/silme, tüm yönlendirme ve
  Geri tuşu davranışları, yayın sırasında kanal listesi paneli, kanal geçişi, Spektrum paneli,
  `keymap` kısayolları ve ekran görüntüleri (20 adet).
- Otomatik testler: `python3 -m unittest discover -s tests -v` (**15 test**) — M3U ayrıştırma,
  gruplar/filtreler, header/Basic Auth, favori/son durumu, kaynak doğrulama, playlist/stream
  bağlamı, zap, Spektrum PNG üretimi, Kodi API taklitleriyle addon akışı. CI:
  `.github/workflows/tests.yml`.
- Kodi 19/20 ve farklı işletim sistemleri/skinler için API uyumludur; ancak her cihazda ayrı
  ayrı denenmemiştir. Farklı bir sürüm veya cihazda deneyip sonucu bildirirseniz (çalıştı /
  çalışmadı + Kodi sürümü + cihaz) README'deki uyumluluk notunu güncelleriz.
  → [Issue açın](../../issues/new/choose)

---

## Katkı, öneri ve yeni özellik istekleri

Bu proje **kullanıcı geri bildirimiyle** büyür. Bir hata bulursanız, bir özellik ister
veya kodla katkı vermek isterseniz:

- **Hata bildirimi:** [Hata şablonu](../../issues/new?template=hata-bildirimi.yml) —
  Kodi sürümü, cihaz/işletim sistemi, adımlar ve mümkünse `kodi.log` satırları.
- **Yeni özellik / ilave isteği:** [Özellik şablonu](../../issues/new?template=ozellik-istegi.yml) —
  ne istediğinizi ve hangi durumda işinize yarayacağını yazmanız yeterli. İstekler
  `👍` ile desteklenebilir; uygun olanlar sıradaki sürümlere eklenir.
- **Kod katkısı:** [`CONTRIBUTING.md`](CONTRIBUTING.md) — fork, testler (`./build.sh`),
  GPL-2.0-or-later başlığı, kişisel veri içermeyen commit'ler.
- **Güvenlik/gizlilik:** Lütfen Issue'larda M3U adresinizi, kullanıcı adınızı, şifrenizi, IP
  adreslerinizi paylaşmayın; hassas bilgileri `***` ile maskeleyin.

### Konuşulması planlanan / istek bekleyen başlıklar

- Kişiler/cihazlar arası farklı görünüm seçenekleri (kart/liste tercihini hatırlama)
- EPG (XMLTV) desteği ve program rehberi
- Kayıt (DVR) / zamanlanmış kayıt
- Kanal sıralama, yeniden adlandırma, gizleme
- Catch-up / arşiv yayınları

> Yeni özellikler eklenirken mevcut kaynakların, favorilerin ve ayarların korunmasına özen
> gösterilir; kaldırma/silme içeren değişikliklerde kullanıcı onayı istenir.

---

## Geliştirme

Sadece Python 3 standart kütüphanesi (testler ve `build.sh` için). Kodi'nin kendisi gerekmez.

```bash
python3 -m unittest discover -s tests -v   # testler (Kodi API taklitleriyle)
./build.sh                                  # testler + dist/plugin.video.berkiptv-<sürüm>.zip
```

Proje yapısı:

```
plugin.video.berkiptv/
  addon.xml            Kodi tanımı (xbmc.python 3.0.0, GPL-2.0-or-later)
  default.py           Kodi arayüzü, bağlam/playlist/stream, arayüz akışı
  osd_liste.py         yayın sırasında logolu kanal listesi paneli (WindowXMLDialog)
  analiz.py            Spektrum / ağ analizi paneli (video + canlı grafik)
  core.py              saf Python yardımcılar (M3U ayrıştırma, durum, header, PNG)
  resources/icons/     eklenti ikonları (16:9 PNG)
  resources/skins/Default/720p/  panel XML'leri (DialogBerkIptvListe, DialogBerkIptvAnaliz)
  resources/keymaps/berk-iptv.xml  isteğe bağlı yayın içi kısayol tuşları
  resources/*.png      panel / satır görselleri
  icon.png / fanart.jpg
docs/
  KULLANIM.md          Türkçe kurulum ve kullanım kılavuzu (13. bölüm: yayın içi özellikler)
  screenshots/         20 ekran görüntüsü (Kodi 21.3)
  ornek.m3u            kurgusal format örneği
tests/
  test_core.py         ayrıştırma, header, durum, kaynak doğrulama, Spektrum PNG
  test_addon_smoke.py  Kodi taklitleriyle arayüz, playlist/zap akışı
```

---

## Gizlilik ve yasal uyarı

- **Telemetri yok, hesap yok, harici servis yok.** Eklenti yalnızca sizin eklediğiniz kaynak
  adreslerine ve yayın adreslerine bağlanır.
- **Kaynak bilgileri cihazda kalır:** kaynak adresi, kullanıcı adı ve şifre Kodi profil
  klasöründeki `addon_data/plugin.video.berkiptv/sources.json` dosyasında (izinler `600`)
  tutulur. Paylaşılan cihazlarda bu durumu göz önünde bulundurun.
- **İçerik yok:** Bu eklentide hiçbir kanal, yayın adresi, playlist, logo veya şifre
  gömülü değildir. Ekran görüntülerindeki kanallar ve adresler tamamen kurgusaldır.
- **Yasal sorumluluk sizde:** Yalnızca bulunduğunuz ülkenin mevzuatına uygun, yayın hakkına
  sahip olduğunuz veya yasal olarak erişebildiğiniz kaynakları kullanın. Eklenti "olduğu
  gibi" sunulur, hiçbir garanti verilmez.
- Kodi ve Kodi logosu Kodi Vakfı'nın ticari markalarıdır; bu proje Kodi Vakfı veya herhangi
  bir IPTV sağlayıcısıyla bağlantılı değildir.

## Lisans

Bu proje **GNU Genel Kamu Lisansı sürüm 2 veya sonrası (GPL-2.0-or-later)** ile lisanslanmıştır.
Ayrıntılar: [`LICENSE.txt`](LICENSE.txt). Tüm kaynak dosyaları SPDX başlığı taşır:

```
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
```

Ikonlar ve görseller bu proje için üretilmiştir; üçüncü taraf kod, font, skin veya Kodi
varlığı içermez.

---

## English (short)

**Berk IPTV** is a standalone IPTV player add-on for **Kodi 19+ (Python 3)**. It reads
M3U/M3U8 playlists that you add yourself (HTTP/HTTPS or local file, optional Basic Auth),
with channel logos, groups (Turkish content categories, countries and raw M3U groups), search, favorites, recently watched channels, source management,
5-minute cache with stale fallback, and HLS playback with headers (DASH via InputStream
Adaptive). An optional `keymap` adds an in-player channel list and zapping (Up/Down), plus a
**Spectrum** bandwidth panel (live rate, average/peak, 20 s graph; `/proc/net/dev` on
Linux/Android/LibreELEC, shows "not measurable" on Windows/macOS). It bundles **no channels,
streams, playlists or credentials** and uses **no telemetry**. Only use sources you are
legally allowed to access.

**Install:** enable *Unknown sources* in Kodi settings → **Add-ons → Install from zip file**
→ select `plugin.video.berkiptv-1.2.0.zip` → open **Add-ons → Video add-ons → Berk IPTV**.
Optional in-player shortcuts: copy `plugin.video.berkiptv/resources/keymaps/berk-iptv.xml`
to `userdata/keymaps/`.

**Screenshots / guide:** see the gallery above and [`docs/KULLANIM.md`](docs/KULLANIM.md)
(Turkish, with screenshots). **Contributions / feature requests:** open an issue using the
templates in `.github/ISSUE_TEMPLATE/`. **License:** GPL-2.0-or-later (`LICENSE.txt`).
Tested on Kodi 21.3; written for the Kodi 19+ API.
