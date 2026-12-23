# Değişiklik Günlüğü

Bu dosya Berk IPTV'nin sürümleri arasındaki kullanıcıya yönelik değişiklikleri listeler.
Sürümler `addon.xml` içindeki `version` ile aynıdır.

## 1.2.0 — 2026-12-23

### Gruplar ekranı: İçerik Türleri + Ülkeler + Kaynak Grupları

- **İçerik Türleri (Türkçe):** M3U `group-title` değerleri `;` ile çoklu olabilir
  (`Entertainment;Family;General`); parçalara ayrılır ve 40+ İngilizce/yerel kategori
  Türkçeleştirilir: News→Haber, Sports→Spor, Documentary→Belgesel, Movies→Sinema,
  Kids→Çocuk, Music→Müzik, Religious→Dini, General→Genel, Undefined→Belirtilmemiş,
  Education→Eğitim, Culture→Kültür, Series→Dizi, Comedy→Komedi, Animation→Animasyon…
- **Ülkeler:** Ülke kodu `tvg-country` alanından, yoksa `tvg-id` son ekinden çıkarılır
  (`00sReplay.us@SD` → ABD, `Kanal.tr@HD` → Türkiye); ~100 kod Türkçe ülke adına çevrilir.
  Ülkesi belirtilmeyenler ayrı bir satırda toplanır.
- **Kaynak Grupları (M3U):** Ham `group-title` grupları (Türkçe gösterimle) ayrı kartta.
- Gruplar ekranı artık üç kart: **İçerik Türleri**, **Ülkeler**, **Kaynak Grupları (M3U)**.
  Karttan seçilince "Tür: Haber" / "Ülke: Türkiye" başlıklı kanal listesi açılır; kanal
  geçişi, playlist ve OSD listesi aynı filtre bağlamında çalışır (`tur=News`, `ulke=tr`).
- Kanal bilgi satırı Türkçe içerik türü ve ülke adını gösterir; arama Türkçe kategori/ülke
  adlarıyla da eşleşir ("haber", "türkiye").
- iptv-org `iptv/index.m3u` (11.451 kanal) testi: 30 içerik türü, `tvg-id`'den 100+ ülke
  kodu; Gruplar ekranı ve filtreler gerçek Kodi 21'de doğrulandı.
- `core.py`: `kategoriler`, `kategori_ad`, `kategori_goster`, `ulke_kodu`, `ulke_ad`,
  `ulke_goster`, `kategori_counts`, `ulke_counts`; `filter_channels(country=, category=)`;
  `parse_m3u` kanala `ulke_kodu` ekler. Testler: 17.

## 1.1.1 — 2026-12-23

- **Yayın Kısayolları kartı (eklenti menüsünde görünür):** Berk IPTV ana menüsüne
  "Yayın Kısayolları" eklendi. Kart: keymap durumu (kurulu/değil), **Kısayolları Kur /
  Güncelle** (eklenti içindeki `berk-iptv.xml` dosyasını `special://profile/keymaps/`
  altına kopyalar, `Action(ReloadKeymaps)` dener), **Tuşlar ve Kullanım** (tam metin) ve
  kuruluysa onaylı **Kısayolları Kaldır**.
- Tuşlar: Kumanda Yukarı/Aşağı = kanal, Info/Title = logolu kanal listesi, Kırmızı =
  Spektrum; Klavye oklar = kanal, `i` = kanal listesi, `s` = Spektrum; Geri kapatır.
- Fedora Flatpak test profilinde eklenti addon.xml'i 1.0.0 kalmıştı (kod 1.1.0 idi) →
  profil 1.1.1 ile birlikte tamamen güncellendi; keymap klavye ok tuşlarıyla birlikte
  yenilendi.
- Testler: 16 (yeni: Kısayolları Kur/Kaldır akışı, keymap kopyalama).

## 1.1.0 — 2026-12-23

### Yeni özellikler

- **Yayın sırasında logolu kanal listesi (OSD):** Kumandada `Info` / `Title`, klavyede `i`
  tuşuyla açılan, skin bağımsız `WindowXMLDialog` paneli. Kanal logoları, `★` favori işareti,
  seçili kanal, bilgi satırı; Yukarı/Aşağı ile gezinme, OK ile seçip oynatma, Geri ile kapatma.
  Yayın kesilmez; panel her temanın üzerinde açılır.
- **Yayın sırasında kanal geçişi:** Yukarı/Aşağı tuşlarıyla önceki/sonraki kanal (sarmalı).
  Açtığınız liste bağlamı (Tüm Kanallar, grup, favori, son izlenenler, arama, kaynak) oynatma
  listesi olarak korunur; seçilen kanal listenin başına alınır; geçişler listeye dokunmadan
  `mode=stream` ile çözülür.
- **Spektrum (ağ analizi) paneli:** Kumandada kırmızı tuş, klavyede `s` ile sağda açılan
  panel: kanal adı/bilgisi, video kodu/çözünürlük/ses, anlık hız (Mbps), ortalama/tepe/TX,
  bağlantı türü ve arayüz, 20 saniyelik bant genişliği grafiği (saf Python PNG), alınan/
  gönderilen MB ve süre. Yukarı/Aşağı ile kanal değiştirilir, Geri ile kapatılır; video
  arkada oynamaya devam eder. Hız `/proc/net/dev` toplamından ölçülür (Linux, Android,
  LibreELEC/CoreELEC); Windows/macOS'ta "ölçülemiyor" bilgisi verilir, kanal bilgisi ve
  kanal değiştirme yine çalışır.
- **İsteğe bağlı keymap dosyası:** `resources/keymaps/berk-iptv.xml` (kullanıcı
  `userdata/keymaps/` altına kopyalar). Kılavuzda platform yolları, tuş tablosu ve kendi
  tuşunu seçme anlatılır. Varsayılanlar: kumanda Yukarı/Aşağı = kanal, Info/Title = kanal
  listesi, Kırmızı = Spektrum; klavye Yukarı/Aşağı = kanal, `i` = kanal listesi, `s` = Spektrum.
- Yeni saf yardımcılar: `core.spektrum_png`, `core.format_sayi`,
  `core.parse_channel_id_from_url`, `core.playlist_ids_match`.

### Arayüz ve düzeltmeler

- Kodi 21'de `setResolvedUrl` sonrası oynatma listesi bağlamı için `mode=stream` modeli
  (WeTek'teki yaklaşımın Kodi 19+ uyarlaması): liste öğeleri tıklanınca bağlam listesi
  doldurulur, kanal geçişleri listeden çözülür. `Player.play(playlist, startpos=...)` ile
  zap/panel seçimi çalışır.
- Panel XML'leri `resources/skins/Default/720p/` altında, görseller `resources/` içinde;
  renkler hex, fontlar `font12`/`font13`/`font20` — tüm Kodi temalarında okunur.
- Kanal listesi paneli ve Spektrum paneli `WindowXMLDialog` ile açılır; ekran görüntüleri
  Kodi 21.3'te gerçek oynatma sırasında alındı.

### Dokümantasyon ve test

- **2 yeni ekran görüntüsü (toplam 20):** `19-yayinda-kanal-listesi.jpg`,
  `20-spektrum.jpg`.
- `docs/KULLANIM.md`: yeni **13. bölüm** (kanal geçişi, kanal listesi, Spektrum, keymap
  kurulumu ve tuş tablosu, platform notları); README galerisi/özellikleri/İngilizce özet.
- Otomatik testler: **15** test (playlist/stream bağlamı, zap, `mode=stream`, Spektrum PNG,
  sayı biçimi, URL'den kanal kimliği).

## 1.0.0 — 2026-12-23

İlk herkese açık sürüm (Kodi 19+, Python 3, GPL-2.0-or-later).

### Özellikler

- **M3U/M3U8 kaynakları:** `http://`, `https://`, `file://`, yerel yollar, `special://`,
  `smb://`, `nfs://`; protokol yazılmayan adreslere `http://` otomatik eklenir.
- **İsteğe bağlı HTTP Basic Auth:** kaynak başına kullanıcı adı/şifre; yayın adresi kaynakla
  aynı alan adındaysa oynatma isteklerine de eklenir. Bilgiler cihazda `sources.json`
  (izinler `600`) içinde tutulur.
- **M3U ayrıştırma:** `tvg-id`, `tvg-name`, `tvg-logo`, `tvg-chno`, `tvg-language`,
  `tvg-country`, `tvg-desc`, `group-title`; `#EXTGRP`; `#EXTVLCOPT` (`http-user-agent`,
  `http-referrer`); BOM, UTF-8, Windows-1254 ve Latin-1 kodlama denemeleri; göreli logo
  adreslerini kaynak adresine göre çözme.
- **Kanal listesi:** logolar, bilgi satırı (`grup · #no · dil · açıklama · kaynak`),
  medya akış bilgisi, favori `★` ve izlendi `✓` işaretleri.
- **Gruplar:** `group-title` değerlerine göre gruplar, kanal sayıları ve grup açıklaması.
- **Kanal arama:** tüm kaynaklarda ad/açıklama/grup içinde Türkçe büyük-küçük harf uyumlu
  arama.
- **Favoriler:** `Favorileri Yönet` ekranında OK ile ekle/çıkar; `Favoriler` listesi;
  kanalın kalıcı kimliğine bağlı.
- **Son izlenenler:** son 12 kanal, en yeni başta; oynatma başarıyla başlatılınca eklenir.
- **Kaynak yönetimi:** ekle, düzenle (kaydetmeden önce doğrulama), sil (onaylı ve varsayılan
  Hayır), Kanalları Yenile, Tüm Kaynakları Yenile.
- **Önbellek:** kaynak başına 5 dakikalık kanal listesi önbelleği; kaynak geçici olarak
  erişilemezse son başarılı liste kullanılır.
- **Oynatma:** HLS (`.m3u8`/`.m3u`) için MIME ipucu ve header'lar; DASH (`.mpd`) için
  InputStream Adaptive devri.
- **Türkçe arayüz**, kendi Kodi görünümünüzü kullanır (görünüm/skin zorlamaz), platform
  bağımsız (Kodi 19+), telemetri yok.

### Arayüz ve navigasyon

- Aksiyon/diyalog ekranlarından (`Yeni Kaynak Ekle`, `Favorileri Yönet`, `Kanal Ara`,
  `Kaynak işlemleri`, `Yardım`) sonra liste ekranına `Container.Update(..., "replace")` ile
  yönlendirme: Geri tuşu artık diyaloğu tekrar açmaz, doğru menüye döner (Kodi 21'de
  doğrulandı).
- `Yardım / İlk Kaynak` metni kaydırılabilir metin görüntüleyicide açılır; uzun rehber
  kesilmez.
- Favorileri Yönet, Kaynakları Yönet ve Gruplar ekranlarında seçili öğenin açıklaması
  (`plot`) gösterilir; boş "bilgi yok" görünümü oluşmaz.
- URL girişi boş başlar; kullanıcı doğrudan adresini yazar/yapıştırır.

### Dokümantasyon ve test

- **18 gerçek ekran görüntüsü** (`docs/screenshots/`) — Kodi 21.3 üzerinde kurgusal bir
  demo kaynağıyla, tüm özellikleri kapsayacak şekilde.
- **Türkçe kurulum ve kullanım kılavuzu:** `docs/KULLANIM.md` (zip kurulumu, platform
  notları, kaynak ekleme, tüm ekranlar, SSS, sorun giderme, gizlilik, yasal uyarı, katkı).
- `README.md` (Türkçe + kısa İngilizce), `CONTRIBUTING.md`, GitHub Issue şablonları
  (hata bildirimi, özellik isteği), PR şablonu, örnek `docs/ornek.m3u`.
- Otomatik testler: 12 `unittest` testi (M3U ayrıştırma, gruplar/filtreler, header/Basic
  Auth, durum, kaynak doğrulama, Kodi API taklitleriyle arayüz akışı) ve GitHub Actions CI.
