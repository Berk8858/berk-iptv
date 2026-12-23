# Değişiklik Günlüğü

Bu dosya Berk IPTV'nin sürümleri arasındaki kullanıcıya yönelik değişiklikleri listeler.
Sürümler `addon.xml` içindeki `version` ile aynıdır.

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
