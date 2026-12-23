# Berk IPTV — Kurulum ve Kullanım Kılavuzu

Bu kılavuz **Berk IPTV** eklentisinin Kodi 19+ (Matrix, Nexus, Omega) cihazlara nasıl
kurulacağını ve tüm özelliklerinin nasıl kullanılacağını ekran görüntüleriyle anlatır.

> **Ekran görüntüleri hakkında:** Görüntülerin tamamı **Kodi 21.3** üzerinde, tamamen kurgusal
> bir demo kaynağıyla (yerel test yayını) alınmıştır. Görünen kanal adları,
> logolar, adresler ve "Örnek IPTV (demo)" kaynakları gerçek değildir; gerçek yayın, kullanıcı
> adı veya şifre içermez. Görünen tema Kodi'nin kendi varsayılan temasıdır (Estuary); farklı
> Kodi temalarında düzen değişebilir.

## İçindekiler

1. [Berk IPTV nedir?](#1-berk-iptv-nedir)
2. [Sistem gereksinimleri](#2-sistem-gereksinimleri)
3. [Kurulum (zip dosyasından)](#3-kurulum-zip-dosyasından)
4. [Kaynak ekleme](#4-kaynak-ekleme)
5. [Ana menü](#5-ana-menü)
6. [Tüm Kanallar](#6-tüm-kanallar)
7. [Gruplar](#7-gruplar)
8. [Kanal arama](#8-kanal-arama)
9. [Kanal oynatma](#9-kanal-oynatma)
10. [Favoriler](#10-favoriler)
11. [Son İzlenenler](#11-son-izlenenler)
12. [Kaynakları Yönet](#12-kaynakları-yönet)
13. [Yayın sırasında: kanal geçişi, kanal listesi ve Spektrum](#13-yayın-sırasında-kanal-geçişi-kanal-listesi-ve-spektrum)
14. [Görünüm ve kullanım ipuçları](#14-görünüm-ve-kullanım-ipuçları)
15. [Sorun giderme ve SSS](#15-sorun-giderme-ve-sss)
16. [Gizlilik ve güvenlik](#16-gizlilik-ve-güvenlik)
17. [Yasal uyarı](#17-yasal-uyarı)
18. [Katkı, öneri ve yeni özellik istekleri](#18-katkı-öneri-ve-yeni-özellik-istekleri)

---

## 1. Berk IPTV nedir?

Berk IPTV, Kodi içinde çalışan bağımsız bir **M3U / M3U8 oynatıcısıdır**. Kendi yasal IPTV
kaynağınızın adresini eklentiye verirsiniz; eklenti kanal listesini indirir, kanalları
logolarıyla ve gruplarıyla gösterir ve seçtiğiniz kanalı Kodi'nin oynatıcısıyla oynatır.

- Eklentinin içinde **hiçbir kanal, yayın adresi, playlist veya şifre yoktur**.
- **Hesap, telemetri veya harici servis yoktur.** Yalnızca sizin eklediğiniz kaynağa bağlanır.
- **Cihaz bağımsızdır:** Kodi 19 veya üzeri çalışan Android TV, TV Box, telefon, Windows,
  Linux, macOS ve LibreELEC/CoreELEC cihazlarda aynı eklenti çalışır. Cihaza özel bir
  ayar/kod gerekmez.
- **Kod tabanı:** Python 3, yalnızca Kodi API'si ve standart kütüphane; GPL-2.0-or-later.

Özellikler: çoklu kaynak yönetimi, isteğe bağlı HTTP Basic Auth, logolu kanal listesi,
gruplar, arama, favoriler, son 12 izlenen kanal, 5 dakikalık önbellek ve çevrimdışı önbellek
kullanımı, HLS oynatma + header desteği, DASH (`.mpd`) desteği.

---

## 2. Sistem gereksinimleri

| Gereksinim | Açıklama |
|---|---|
| Kodi sürümü | **Kodi 19 "Matrix" veya üzeri** (20 "Nexus", 21 "Omega" dahil). Kodi 18 ve öncesi (Python 2) **desteklenmez**. |
| İşletim sistemi | Kodi'nin çalıştığı her platform: Android / Android TV, Windows, Linux, macOS, LibreELEC, CoreELEC, OSMC… |
| İnternet | Kaynağın bulunduğu sunucuya erişim (kaynak yerel dosyaysa gerekmez). |
| DASH (`.mpd`) yayınları | Kodi deposundan **InputStream Adaptive** eklentisi (çoğu Kodi kurulumunda hazır gelir). HLS (`.m3u8`) için ek bir şey gerekmez. |
| Yayın içi kısayollar (kanal listesi, kanal geçişi, Spektrum) | İsteğe bağlı: `resources/keymaps/berk-iptv.xml` dosyasını `userdata/keymaps/` altına kopyalayın (bkz. [13. bölüm](#13-yayın-sırasında-kanal-geçişi-kanal-listesi-ve-spektrum)). Ek paket gerekmez. |
| Spektrum hız ölçümü | Linux, Android ve LibreELEC/CoreELEC'te `/proc/net/dev` ile çalışır; Windows ve macOS'ta "ölçülemiyor" bilgisi verir (panel açılır, kanal bilgisi ve kanal geçişi çalışır). |
| Disk | Yaklaşık 0,3 MB (eklenti) + kaynak başına küçük bir kanal listesi önbelleği. |

---

## 3. Kurulum (zip dosyasından)

Eklenti tek bir zip dosyasıyla kurulur: `plugin.video.berkiptv-1.2.0.zip`. Bu dosyayı
[Releases](../../releases) sayfasından indirebilirsiniz. (Geliştiriciyseniz repo kökünde
`./build.sh` çalıştırarak `dist/` klasöründe yeniden üretebilirsiniz.)

### 3.1 Bilinmeyen kaynakları açma

Kodi, internetten veya elle kurulan zip'ler için bir güvenlik ayarı ister. Bir kere açmanız
yeterlidir:

1. Kodi ana ekran → **Ayarlar** (dişli simgesi).
2. **Eklentiler** bölümüne girin.
   - Kodi 21: **Ayarlar → Eklentiler → Bilinmeyen kaynaklar**.
   - Kodi 19/20: **Ayarlar → Sistem → Eklentiler → Bilinmeyen kaynaklar**.
3. Seçeneği açın ve çıkan uyarıyı onaylayın.

### 3.2 Zip dosyasını yükleme

1. `plugin.video.berkiptv-1.2.0.zip` dosyasını cihazın Kodi'nin erişebileceği bir konumuna indirin.
2. Kodi ana ekranından **Eklentiler (Add-ons)** bölümüne gidin.
3. Sol üstteki **Aç (Open)** / kutu simgesine basıp **Zip dosyasından yükle (Install from zip file)**
   seçeneğini seçin.
4. Zip dosyasını indirdiğiniz klasöre gidip dosyayı seçin.
5. Sağ üstte **"Berk IPTV eklentisi kuruldu"** bildirimini göreceksiniz.
6. **Eklentiler → Video eklentileri → Berk IPTV** yolundan açın. (Kodi ana ekranında
   **Videolar → Eklentiler → Berk IPTV** olarak da görünür.)

Zip dosyasının içinde en üstte `plugin.video.berkiptv/` klasörü bulunmalıdır. Farklı bir
klasör yapısıyla paketlenmiş zip'ler Kodi tarafından reddedilir.

**Cihaza göre notlar**

- **Android TV / TV Box / telefon:** Zip'i tarayıcı veya *Downloader* uygulamasıyla cihazın
  İndirilenler klasörüne indirin. Kodi'de **Zip dosyasından yükle** adımında İndirilenler'e
  gidin. (Kodi'nin dosya izinleri kapalıysa Android ayarlarından Kodi'ye dosya erişimi izni
  verin.)
- **Windows / Linux / macOS:** Zip'i normal şekilde indirin; **Zip dosyasından yükle**
  penceresinde İndirilenler klasörünü açıp seçin.
- **LibreELEC / CoreELEC:** Zip'i `/storage/downloads` klasörüne kopyalayın (paylaşım, SCP
  veya USB). Kodi'de **Zip dosyasından yükle → Downloads** yolundan seçin.
- Eklenti **Kodi 19 veya üzeri** bir cihazda çalışır. Kodi 18 ve öncesi cihazlarda
  (örneğin eski LibreELEC 8/9) Python 2 nedeniyle kurulamaz/çalışmaz.

### 3.3 İlk açılış

Eklentiyi ilk açtığınızda henüz kaynak olmadığı için ana menüde 9 kart görünür. En alttaki
**Yardım / İlk Kaynak** kartı kısa bir başlangıç rehberi açar:

![İlk açılış menüsü](screenshots/01-ilk-acilis.jpg)

![Yardım ekranı](screenshots/02-yardim.jpg)

İlk işiniz **Yeni Kaynak Ekle** kartından bir M3U/M3U8 kaynağı eklemektir
([Kaynak ekleme](#4-kaynak-ekleme)). Kaynak ekledikten sonra ana menüde kaynağınız bir kart
olarak görünür ve **Favoriler / Son İzlenenler** sayaçları dolmaya başlar.

### 3.4 Güncelleme ve kaldırma

- **Güncelleme:** Yeni sürümün zip dosyasını aynı yolla (**Zip dosyasından yükle**) kurun.
  Kodi eklentiyi günceller; kaynaklarınız, favorileriniz ve son izlenenleriniz
  `addon_data/plugin.video.berkiptv/` altında korunur.
- **Kaldırma:** **Eklentiler → Eklentilerim → Video eklentileri → Berk IPTV → Kaldır**.
  Kodi, eklenti verilerini de silmek isteyip istemediğinizi sorar. Kaynak bilgileriniz de
  silinecekse bunu bilerek onaylayın.

### 3.5 Uzaktan kumanda ve klavye

| İşlem | Kumanda / Klavye |
|---|---|
| Gezinme | Yön tuşları |
| Seç / oynat / onayla | OK / Enter |
| Geri | Back / Esc / Backspace |
| Kodi seçenekleri menüsü (görünüm, sıralama) | Menü tuşu / `C` / sağ tık |
| Çıkış | Kodi ana ekranına dön (Back) |

Ekran klavyesi Kodi tarafından açılır; kumandanın yön tuşları ve OK tuşuyla yazabilir veya
uyumlu cihazlarda klavye kullanabilirsiniz.

---

## 4. Kaynak ekleme

Ana menüde **Yeni Kaynak Ekle** kartına girin. Sırasıyla üç soru gelir:

**1) M3U adresi** — kaynağınızın playlist adresi:

![Kaynak adresi diyaloğu](screenshots/04-kaynak-ekle-url.jpg)

- Tam adres yazabilirsiniz: `https://ornek.com/tv.m3u`.
- Protokol yazmazsanız eklenti başına `http://` ekler:
  `ornek.com/tv.m3u` → `http://ornek.com/tv.m3u`.
- Yerel dosyalar da olur: `file:///...`, mutlak yol (`/storage/...`), `special://...`,
  `smb://...`, `nfs://...` veya Windows yolu (`C:\...`).

**2) Kaynak adı** — menüde görünecek isim (isteğe bağlı):

![Kaynak adı diyaloğu](screenshots/05-kaynak-ekle-ad.jpg)

- Boş bırakırsanız adresin alan adı otomatik ad olarak kullanılır.
- Aynı adresi ikinci kez eklemek isterseniz eklenti uyarır.

**3) Kullanıcı adı** — kaynağınız HTTP Basic Auth istiyorsa (isteğe bağlı):

![Kullanıcı adı diyaloğu](screenshots/06-kaynak-ekle-kullanici.jpg)

- Kullanıcı adını boş bırakırsanız şifre sorulmaz.
- Kullanıcı adı girerseniz ayrıca **Şifre** diyaloğu açılır (yazdığınız görünmez).
- Bu bilgiler yalnızca kaynak adresinin sunucusuna gönderilir ve cihazda
  `addon_data/plugin.video.berkiptv/sources.json` dosyasında (izinler `600`) saklanır.
- Listede yayın adresleri kaynakla aynı alan adındaysa Basic Auth bilgisi oynatma sırasında
  yayın isteklerine de eklenir.

Kaynak eklenince eklenti listeyi hemen indirir, kanal sayısını bildirim olarak gösterir
(ör. *"Kaynak eklendi: Örnek IPTV (demo) (14 kanal)"*) ve sizi ana menüye döndürür. Adres
okunamazsa açıklayıcı bir hata kutusu gösterilir; kaynak eklenmez.

**Desteklenen kaynak adresi türleri**

| Yazılan | Sonuç |
|---|---|
| `https://ornek.com/liste.m3u` | Doğrudan HTTPS |
| `ornek.com/liste.m3u` | `http://ornek.com/liste.m3u` |
| `http://127.0.0.1:8099/tv.m3u` | Yerel/özel ağ sunucusu |
| `/storage/downloads/tv.m3u` | Yerel mutlak dosya yolu |
| `file:///storage/downloads/tv.m3u` | Yerel dosya URL'si |
| `special://profile/tv.m3u` | Kodi özel yolu |
| `smb://sunucu/paylasim/tv.m3u` | SMB paylaşımı (Kodi ayarlarıyla) |
| `nfs://sunucu/dizin/tv.m3u` | NFS paylaşımı (Kodi ayarlarıyla) |

M3U dosyanızın biçimine dair küçük bir örnek: [`ornek.m3u`](ornek.m3u). (Bu dosya yalnızca
format örneğidir; adresleri bilerek çalışmayan `ornek.invalid` alan adına yazar.)

---

## 5. Ana menü

Kaynaklar eklendikten sonra ana menüde şu kartlar bulunur:

![Ana menü](screenshots/03-ana-menu.jpg)

| Kart | İşlev |
|---|---|
| **Tüm Kanallar** | Bütün kaynaklardaki bütün kanalların tek listesi |
| **Favoriler (N)** | Favori olarak işaretlediğiniz kanallar (N = adet) |
| **Son İzlenenler (N)** | Son izlediğiniz 12 kanal (en yeni başta) |
| **Gruplar** | Kaynaklardaki `group-title` grupları ve kanal sayıları |
| **Kanal Ara** | Tüm kaynaklarda ad/açıklama/grup araması |
| **Favorileri Yönet** | OK ile favori ekle/çıkar ekranı |
| **Kaynak kartı** *(her kaynak için bir kart)* | Yalnız o kaynağın kanalları |
| **Yeni Kaynak Ekle** | Yeni M3U/M3U8 kaynağı ekleme |
| **Kaynakları Yönet** | Kaynakları yenileme, düzenleme, silme |
| **Yardım / İlk Kaynak** | Yalnızca hiç kaynak yokken görünür; başlangıç rehberi |

- Bir kaynak **kaydedilirken** hata verirse veya sonradan tümüyle silinirse kartı menüde
  görünmez.
- Menüdeki kartlarda kaynak adının altında kaynak adresi yazılır.
- Favori ve son izlenen sayaçları siz kanal ekledikçe güncellenir.

---

## 6. Tüm Kanallar

**Tüm Kanallar** kartı bütün kaynakların kanallarını sırayla listeler. Kanal sayısı üstte
görünür (örn. `2 / 18`).

![Tüm Kanallar listesi](screenshots/07-tum-kanallar.jpg)

Ekranda gördükleriniz:

- **Seçili kanalın logosu** sol panelde büyük olarak gösterilir (kaynakta `tvg-logo` varsa).
- **Bilgi satırı:** `Grup · #KanalNo · Dil · Açıklama · Kaynak adı`. Bu alanlar M3U'daki
  `group-title`, `tvg-chno`, `tvg-language`, `tvg-desc` alanlarından gelir; boş olanlar atlanır.
- **`★` işareti:** kanal favorilerinizde.
- **`✓` işareti:** kanal daha önce izlendi (Kodi'nin izlendi işareti).
- **Alt bilgi çubuğu:** seçili kanalın akış bilgisi (süre, video kodu, çözünürlük, ses) —
  Kodi, akışı çözümleyebildiyse gösterilir.
- **Sağdaki ok işareti** (`>`): OK'a basınca oynatılır.

Bir kanalın üzerine gelip **OK** tuşuna basarak oynatabilirsiniz. Listede gezinmek için yön
tuşlarını, geri dönmek için **Back** tuşunu kullanın.

---

## 7. Gruplar

**Gruplar** kartı üç bölüm sunar: **İçerik Türleri**, **Ülkeler** ve **Kaynak Grupları (M3U)**.

### 7.1 İçerik Türleri (Haber, Spor, Belgesel…)

M3U dosyalarındaki `group-title` değerleri içerik türüdür; `;` ile birden fazla tür
olabilir (`Entertainment;Family;General`). Eklenti bunları ayırır ve Türkçeleştirir:
`News→Haber`, `Sports→Spor`, `Documentary→Belgesel`, `Movies→Sinema`, `Kids→Çocuk`,
`Music→Müzik`, `Religious→Dini`, `General→Genel`, `Undefined→Belirtilmemiş`,
`Education→Eğitim`, `Culture→Kültür`, `Series→Dizi`, `Comedy→Komedi`,
`Animation→Animasyon`, `Lifestyle→Yaşam`, `Classic→Klasik`, `Business→Ekonomi`,
`Shop→Alışveriş` ve daha fazlası.

**Gruplar → İçerik Türleri** ekranında her tür ve kanal sayısı listelenir (ör. `Haber (1088)`,
`Spor (547)`, `Belgesel (238)`). Bir türe girince başlık **Tür: Haber** olur ve yalnız o
türdeki kanallar listelenir; kanal geçişi (Yukarı/Aşağı), playlist ve OSD listesi bu filtre
içinde kalır.

### 7.2 Ülkeler (Türkiye, ABD, Almanya…)

Ülke kodu iki kaynaktan bulunur: M3U'daki `tvg-country` alanı (ör. `TR`) veya `tvg-id` son
eki (`Kanal.tr@HD` → `tr`). ~100 ülke kodu Türkçe adla gösterilir (Türkiye, ABD, Almanya,
Birleşik Krallık…); tanınmayan kodlar büyük harfle yazılır. Ülke bilgisi olmayan kanallar
**Ülkesi belirtilmemiş** satırında toplanır.

**Gruplar → Ülkeler** ekranında ülkeler ve kanal sayıları listelenir; bir ülkeye girince
başlık **Ülke: Türkiye** olur, yalnız o ülkenin kanalları gösterilir.

### 7.3 Kaynak Grupları (M3U)

M3U'daki ham `group-title` değerleri (Türkçe adla) ve kanal sayıları bu kartta listelenir.
Grup adı olmayan kanallar **Diğer** grubundadır.

### 7.4 Ortak davranış

- Kanal bilgi satırı artık Türkçe içerik türünü ve ülke adını gösterir
  (`Haber · #1 · Türkçe · ...` gibi).
- **Kanal Ara** araması Türkçe kategori ve ülke adlarıyla da eşleşir (ör. `haber`,
  `belgesel`, `türkiye`).
- Gruplar Türkçe alfabetik sırayla gösterilir.
- Aynı kanal adı/grup farklı kaynaklarda varsa ikisi de listede görünür; bilgi satırındaki
  kaynak adı hangisi olduğunu belirtir.
- **iptv-org** gibi büyük listelerde (`iptv/index.m3u`, 11.000+ kanal) içerik türleri ve
  ülkeler otomatik olarak bu ekranlarda oluşur.

![Gruplar (önceki demo görünümü; v1.2.0'da kartlar: İçerik Türleri / Ülkeler / Kaynak Grupları)](screenshots/08-gruplar.jpg)

---

## 8. Kanal arama

**Kanal Ara** kartına girince bir yazı alanı açılır:

![Kanal arama diyaloğu](screenshots/10-arama-dialog.jpg)

Aramak istediğiniz kelimeyi yazıp **OK**'e basın (veya klavyede Enter). Eklenti bütün
kaynaklarda kanal adı, açıklama ve grup adı içinde arar; Türkçe büyük/küçük harf farkını
(I/ı, İ/i) doğru şekilde yok sayar.

Örneğin `tv` araması, adında veya açıklamasında "tv" geçen bütün kanalları getirir:

![Arama sonuçları](screenshots/11-arama-sonucu.jpg)

- Sonuç ekranının başlığı **Arama: <kelime>** olur; sonuçlar seçili kanalın logosu ve bilgi
  satırıyla listelenir.
- Sonuç yoksa *"'kelime' için sonuç bulunamadı"* mesajı gösterilir ve menüye dönülür.
- Arama ekranından **Geri** ile doğrudan ana menüye dönersiniz.
- Aramayı iptal etmek için yazı alanı açıkken **Back / İptal** tuşuna basın.

---

## 9. Kanal oynatma

Bir kanalın üzerinde **OK**'e bastığınızda Kodi oynatıcı devreye girer ve yayın tam ekran
oynar. Kodi'nin kendi **OSD**'sini (kumandada OK veya OSD tuşu / `M`) açtığınızda kanalın adı,
süre çubuğu ve oynatma kontrolleri görünür:

![Kanal oynatma ve OSD](screenshots/12-oynatma.jpg)

- **HLS yayınları** (`.m3u8`, `.m3u`): Kodi'nin yerleşik oynatıcısı doğrudan oynatır.
  Eklenti bu adreslere `application/vnd.apple.mpegurl` ipucu ve gerekli başlıkları ekler.
- **DASH yayınları** (`.mpd`): Kodi'nin **InputStream Adaptive** eklentisine devredilir.
  InputStream Adaptive kurulu değilse Kodi uyarı verir; Kodi deposundan kurabilirsiniz
  (**Eklentiler → Bağımlılıklar** veya çoğu Kodi kurulumunda hazır gelir).
- **Header'lar:** M3U içindeki `#EXTVLCOPT:http-user-agent=...` ve
  `#EXTVLCOPT:http-referrer=...` değerleri `User-Agent` / `Referer` olarak yayına eklenir.
  Kaynakta kullanıcı adı/şifre girdiyseniz ve yayın adresi kaynakla aynı alan adındaysa
  `Authorization` başlığı da eklenir.
- Oynatmayı durdurmak için **Back** veya Durdur tuşunu kullanın; kanal listesine dönersiniz.
- Kanal başarıyla başlatıldığında **Son İzlenenler** listesine eklenir (en son izlenen başta
  olmak üzere en fazla 12 kanal).
- Yayın açılmazsa: kanal yayını yayında olmayabilir veya kaynak adresi değişmiş olabilir.
  **Kaynakları Yönet → Kaynak → Kanalları Yenile** ile listeyi tazeleyin. Ayrıca
  [Sorun giderme](#15-sorun-giderme-ve-sss) bölümüne bakın.

---

## 10. Favoriler

### Favorileri Yönet

**Favorileri Yönet** ekranı tüm kanalları listeler; favori olanların başında `★` vardır.
Bir kanalın üzerine gelip **OK**'e basmak:

- kanal favori değilse **favorilere ekler**,
- favoriyse **favorilerden çıkarır**.

![Favorileri Yönet](screenshots/13-favorileri-yonet.jpg)

İşlem sonrası kısa bir bildirim görürsünüz (*"Favorilere eklendi: ..."* /
*"Favorilerden çıkarıldı: ..."*) ve liste güncellenir. Ekranın başlığında hangi tuşun ne
yaptığı yazar: **OK: ekle/çıkar**.

### Favoriler

Ana menüdeki **Favoriler (N)** kartı yalnız favori kanallarınızı, eklediğiniz sırayla
gösterir:

![Favoriler](screenshots/14-favoriler.jpg)

Favoriler kanalın kalıcı kimliğine bağlıdır: aynı kanal listede adı değişse veya yayın adresi
güncellense bile favori kalır. Kaynağı silip aynı adres/adla yeniden eklerseniz favoriler
yeniden eşleşir.

---

## 11. Son İzlenenler

Oynatmaya başladığınız her kanal **Son İzlenenler (N)** listesine eklenir:

![Son İzlenenler](screenshots/15-son-izlenenler.jpg)

- En son izlenen kanal en üstte olur; liste en fazla **12** kanal tutar.
- Aynı kanalı tekrar izlemek listede yeni bir kopya oluşturmaz; kanal başa taşınır.
- Oynatma başlatıldığı anda listeye girer (yayının tamamen izlenmiş olması gerekmez).
- Favori kanallar bu listede de `★` ile görünür.

---

## 12. Kaynakları Yönet

Ana menüdeki **Kaynakları Yönet** kartı kaynaklarınızı yönetir:

![Kaynakları Yönet](screenshots/16-kaynaklari-yonet.jpg)

- En üstteki **Tüm Kaynakları Yenile** bütün kaynakların kanal listelerini önbelleği
  yok sayarak yeniden indirir ve sonucu bildirimle söyler
  (*"Kaynaklar yenilendi: X başarılı, Y hatalı"*).
- Altında her kaynak bir satır olarak listelenir; solda kaynak adresi görünür.
- Bir kaynağın üzerinde **OK**'e basınca işlem menüsü açılır:

![Kaynak işlemleri](screenshots/17-kaynak-aksiyon.jpg)

| Seçenek | Ne yapar |
|---|---|
| **Kanalları Yenile** | Yalnız bu kaynağın listesini önbelleği yok sayarak yeniden indirir. |
| **Düzenle** | Adı, adresini, kullanıcı adını ve şifresini değiştirmenize izin verir. Kaydetmeden önce yeni listenin indirilebilmesi kontrol edilir; hata olursa eski kayıt korunur. |
| **Sil** | Onay sorar; onaylarsanız kaynağı ve kanallarını listeden kaldırır (aşağıya bakın). |
| **Vazgeç** | Menüyü kapatır, değişiklik yapmaz. |

**Silme onayı:** Yanlışlıkla silmemek için önce bir onay kutusu çıkar. Varsayılan seçenek
**Hayır**'dır; silmek için **Evet**'i seçmelisiniz.

![Kaynağı silme onayı](screenshots/18-kaynak-silme-onayi.jpg)

Silme davranışı:

- Kaynağın kanal listesi önbelleği silinir; kanalları **Tüm Kanallar** ve **Gruplar**
  listelerinden kalkar.
- Favori/son izlenen kayıtları silinmez; o kanallar ilgili listede artık görünmez. Kaynağı
  aynı adres ve adla yeniden eklerseniz eşleşen favori/son kayıtları geri gelir.
- Kaynağın kullanıcı adı/şifresi de kayıtla birlikte silinir.

**Önbellek davranışı:** kanal listeleri 5 dakika süreyle cihazda saklanır. Bu süre içinde
listeyi açmak yeniden indirme yapmaz. Kaynak geçici olarak erişilemezse (internet yok,
sunucu kapalı) son başarılı liste kullanılmaya devam eder; Kodi yeniden başlatıldığında
önbellek denemesi sona erer ve kaynak yeniden denenmelidir. Hemen tazelemek için
**Kanalları Yenile** / **Tüm Kaynakları Yenile** kullanın.

---

## 13. Yayın sırasında: kanal geçişi, kanal listesi ve Spektrum

Yayını durdurmadan, ekrandan ayrılmadan kanal değiştirebilir, logolu kanal listesini
açabilir ve canlı ağ/bit hızı analizini görebilirsiniz. Bu üç özellik **isteğe bağlı bir
`keymap` dosyası** ile kumanda/klavye tuşlarına bağlanır (Kodi eklentileri kendi başına
kullanıcı keymap'i kuramaz).

### 13.1 Keymap dosyasını kurma (bir kere)

**En kolay yol:** Berk IPTV ana menüsündeki **Yayın Kısayolları** kartı → **Kısayolları Kur / Güncelle** (dosyayı Kodi profilinizdeki `keymaps` klasörüne eklenti kendisi kopyalar; ardından Kodi'yi yeniden başlatın). Aynı kartta tuşların listesi ve "Kısayolları Kaldır" da vardır.

Elle kurmak isterseniz dosya eklentinin içinde hazır: `plugin.video.berkiptv/resources/keymaps/berk-iptv.xml`.
GitHub'dan doğrudan da indirebilirsiniz:
`https://raw.githubusercontent.com/Berk8858/berk-iptv/main/plugin.video.berkiptv/resources/keymaps/berk-iptv.xml`

Dosyayı Kodi profilinizdeki **`userdata/keymaps/berk-iptv.xml`** konumuna kopyalayın
(`keymaps` klasörü yoksa oluşturun) ve Kodi'yi bir kez yeniden başlatın:

| Cihaz | Hedef klasör |
|---|---|
| Android / Android TV | `Android/data/org.xbmc.kodi/files/.kodi/userdata/keymaps/` |
| Windows | `%APPDATA%\Kodi\userdata\keymaps\` |
| Linux | `~/.kodi/userdata/keymaps/` |
| macOS | `~/Library/Application Support/Kodi/userdata/keymaps/` |
| LibreELEC / CoreELEC | `/storage/.kodi/userdata/keymaps/` |

Kurulu zip'in içinden de kopyalayabilirsiniz:
`addons/plugin.video.berkiptv/resources/keymaps/berk-iptv.xml`. Profil klasörünüzü Kodi'de
**Ayarlar → Dosya yöneticisi → Profil klasörü** ile bulabilirsiniz. Dosyayı silmek
kısayolları kaldırır; eklentinin diğer özellikleri etkilenmez.

### 13.2 Varsayılan tuşlar

| İşlev | Kumanda | Klavye |
|---|---|---|
| Önceki / sonraki kanal | Yukarı / Aşağı | Yukarı / Aşağı |
| Logolu kanal listesi | `Info` veya `Title` | `i` |
| Spektrum (ağ analizi) | Kırmızı tuş | `s` |
| Paneli kapat | Geri | Esc / Backspace |

Kumandanızda bu tuşlardan biri yoksa `berk-iptv.xml` içindeki etiketi kendi kumandanıza uyan
bir tuşla değiştirebilirsiniz (ör. kanal listesi için `<menu>` veya `<green>`, Spektrum için
`<yellow>`). Dosyadaki yorumlar hangi satırın ne yaptığını açıklar. Değişiklikten sonra Kodi'yi
yeniden başlatın.

### 13.3 Logolu kanal listesi (OSD)

Yayın sırasında `Info` / `i` tuşuna bastığınızda o an açtığınız listenin (Tüm Kanallar, bir
grup, Favoriler, Son İzlenenler, arama sonucu veya bir kaynak) kanalları logolu bir panelde
açılır:

![Yayın sırasında kanal listesi](screenshots/19-yayinda-kanal-listesi.jpg)

- Panelde kanal adı, altında bilgi satırı (`Grup · #No · Dil · Açıklama · Kaynak`) ve solda
  kanal logosu bulunur; favori kanallar `★` ile işaretlidir.
- Açıldığında o an oynayan kanal seçilidir; **Yukarı/Aşağı** ile gezinin, **OK** ile seçin.
  Seçilen kanal aynı listenin bağlamında oynatılmaya başlar; **Geri** paneli kapatır.
- Panel açıkken yayın arkada oynamaya devam eder; panel her Kodi temasının üzerinde açılır.
- Kanal listesi, oynatma listesindeki (playlist) sırayı gösterir; yukarı/aşağı kanal geçişi
  de aynı sırayı kullanır.

### 13.4 Kanal geçişi (Yukarı / Aşağı)

Yayın sırasında **Yukarı** bir sonraki, **Aşağı** bir önceki kanala geçer; listede
sarmalıdır (son kanaldan sonra ilk kanal). Geçişler oynatma listesi üzerinden yapılır:
kanalın yayını çözülür, **Son İzlenenler** güncellenir, açtığınız listenin bağlamı korunur
(ör. bir gruptan açtıysanız yalnız o gruptaki kanallar arasında dönersiniz).

> Not: Kodi'nin kendi OSD'sindeki "sonraki/önceki" düğmeleri eklenti oynatma listesinde
> güvenilir çalışmaz (aynı kanalı yeniden başlatabilir). Kanal değiştirmek için `keymap`
> tuşlarını (Yukarı/Aşağı) veya logolu kanal listesini kullanın.

### 13.5 Spektrum — ağ analizi paneli

Yayın sırasında kırmızı tuş (klavye `s`) sağ tarafta canlı bir analiz paneli açar; video
solda oynamaya devam eder:

![Spektrum paneli](screenshots/20-spektrum.jpg)

- **Kanal bilgisi:** kanal adı ve bilgi satırı.
- **Video bilgisi:** `720p · H264 · AAC · 2.0` gibi çözünürlük / video-ses kodekleri.
- **Anlık hız:** son yarım saniyede alınan veri (Mbps); altında ortalama, tepe değer ve
  gönderim hızı (TX).
- **Bağlantı:** kablolu/kablosuz ve arayüz adı (ör. `Kablosuz (wlp2s0)`), varsa bağlantı
  hızı ve sinyal dBm bilgisi.
- **Bant genişliği spektrumu:** son 20 saniyenin 40 örnekli sütun grafiği ve Mbps ölçeği;
  saniyede bir güncellenir.
- **Yayın bilgisi:** kanal adı + video bilgisi ve bu panel açıldığından beri alınan /
  gönderilen MB ile süre.
- **Kumanda:** Yukarı/Aşağı önceki/sonraki kanala geçer (panel açık kalır, kanal bilgisi
  güncellenir); **Geri** paneli kapatır, yayın devam eder.

**Ölçüm nasıl yapılır?** Hızlar Linux `/proc/net/dev` dosyasındaki tüm arayüzlerin toplam
alınan/gönderilen bayt sayacı farkından hesaplanır (Wi-Fi, Ethernet, VPN, loopback).
Bu yüzden yayın hangi ağ arayüzünden gelirse gelsin (veya aynı cihazdaki yerel bir kaynaktan
gelse bile) hız görünür. `Tepe` değeri HLS'in parça parça indirilmesi nedeniyle kısa süreli
sıçramalar gösterebilir. Windows ve macOS'ta `/proc/net/dev` yoktur; panel açılır ve
"Ölçülemiyor / Bu cihazda ağ sayaçları yok" bilgisi gösterilir, kanal bilgisi ve kanal
değiştirme yine çalışır.

**Teknik:** Panel `WindowXMLDialog` ile açılır; grafik PNG'leri `core.spektrum_png` ile saf
Python'da üretilir, `addon_data/plugin.video.berkiptv/analiz_cache/` altında tutulur ve panel
kapanınca silinir. `Info`/`i` kanal listesi paneli de aynı şekilde skin bağımsız çalışır.

---

## 14. Görünüm ve kullanım ipuçları

- **Görünüm Kodi'ye aittir.** Eklenti kendi görünümünü zorlamaz; Kodi'de seçtiğiniz görünüm
  (Liste, Büyük liste, Thumbnail/kart, Media Info…) geçerlidir. Görünümü değiştirmek için ana
  ekranda **Seçenekler/Options** veya kumandanızın **Menü** tuşuyla açılan menüden görünüm
  ayarını kullanabilirsiniz. Farklı skinlerde düzen görsel olarak değişse de eklenti aynı
  şekilde çalışır.
- **Kanal logoları** kaynakta `tvg-logo` olarak verilmişse indirilip gösterilir; yoksa telefon
  ekranı ikonu kullanılır.
- **Büyük listeler** (binlerce kanal) Kodi tarafından sayfalanır; arama ve gruplar tüm listeyi
  kapsar.
- **Türkçe karakterler:** M3U dosyanız UTF-8 (BOM'lu veya değil) değilse Windows-1254/Latin-1
  otomatik denendiği için bozulma en aza indirilir; yine de kaynağınızı UTF-8 olarak yayınlamak
  en sağlıklısıdır.
- **Aynı adlı kanallar:** farklı kaynaklarda aynı ad/grup olsa bile kanallar kaynak bazlı
  ayrı kimliklere sahiptir; ikisine de listede rastlarsınız.
- **Daha fazla kaynak:** istediğiniz kadar kaynak ekleyebilirsiniz; her kaynak menüde bir
  karttır ve **Tüm Kanallar / Gruplar / Arama** hepsini kapsar.

---

## 15. Sorun giderme ve SSS

**Ekran görüntülerindeki adresler gerçek mi?**
Hayır. Tüm kanal adları, logolar ve `http://127.0.0.1:19000/...` adresleri yalnızca bu
kılavuz için üretilmiş kurgusal örneklerdir. Eklentinizde kendi kaynağınızı kullanırsınız.

**Kurulumdan sonra eklentiyi bulamıyorum.**
Önce **Bilinmeyen kaynaklar** ayarının açık olduğundan emin olun. Zip'i doğru dosyadan
seçin: zip'in içinde en üstte `plugin.video.berkiptv/` klasörü bulunmalıdır. Kurulumdan
sonra **Eklentiler → Video eklentileri → Berk IPTV** yoluna bakın; Kodi ana ekranında
**Videolar → Eklentiler → Berk IPTV** de görünür. Görünmüyorsa Kodi'yi kapatıp yeniden açın.

**"Kaynak eklenemedi" veya "Kaynaklar okunamadı" hatası alıyorum.**
- Adresin tarayıcıda açıldığını doğrulayın (aynı ağdaysanız bilgisayardan deneyin).
- Kaynak HTTP hata kodu veriyorsa: `HTTP 401/403` kullanıcı adı/şifre gerekiyor veya yanlış;
  `HTTP 404` adres yanlış; `HTTP 5xx` kaynağın sunucusu sorunlu.
- M3U dosyasında en az bir geçerli `#EXTINF` ve yayın adresi olmalıdır; boş listede
  *"M3U listesinde kanal bulunamadı"* denir.
- Adresin başında/sonunda boşluk olmamasına dikkat edin (eklenti yine de kırpar).

**Kanal listesi değişmedi, yeni kanallarım görünmüyor.**
Kanal listesi 5 dakika önbellekte kalır. **Kaynakları Yönet → kaynağa gir → Kanalları Yenile**
veya **Tüm Kaynakları Yenile** deyin.

**Kanal listesi var ama yayın açılmıyor.**
- Yayın adresinin hâlâ geçerli olduğunu başka bir oynatıcıyla (VLC) deneyin.
- `.mpd` (DASH) yayınları için **InputStream Adaptive** eklentisinin kurulu olduğundan emin
  olun. `.m3u8` (HLS) için ek paket gerekmez.
- Kaynak yenilendikten sonra tekrar deneyin; kanal adı aynı kalıp yayın adresi değişmiş
  olabilir.
- Yayın başlatıldıktan hemen sonra kopuyorsa kaynağın kendisinde sorun olabilir.

**Türkçe karakterler bozuk görünüyor.**
Kaynak listenizi UTF-8 kodlamayla yayınlayın. Eklenti BOM'lu UTF-8, UTF-8, Windows-1254 ve
Latin-1 kodlamalarını sırayla dener; kaynağın bozuk gönderdiği metin düzeltilemez.

**Favori/son kayıtlarım kayboldu.**
Kaynağı silmek favori/son kayıtlarını silmez; ancak kanallar görünmez. Kaynağı aynı adres ve
adla yeniden ekleyin. Eklentiyi **verileriyle birlikte** kaldırdıysanız veya Kodi profilinizi
sıfırladıysanız kayıtlar da silinmiş olur.

**Kodi 18 kullanıyorum, kurulur mu?**
Hayır. Eklenti Python 3 (Kodi 19+) içindir. Kodi 18 "Leia" Python 2 kullanır ve bu eklenti
orada çalışmaz.

**Log nerede?**
Eklenti logları `[BerkIPTV]` etiketiyle Kodi günlük dosyasına yazılır:
- **Android:** `Android/data/org.xbmc.kodi/files/.kodi/temp/kodi.log`
- **Windows:** `%APPDATA%\Kodi\kodi.log` (veya `...\Kodi\temp\kodi.log`)
- **Linux:** `~/.kodi/temp/kodi.log`
- **LibreELEC / CoreELEC:** `/storage/.kodi/temp/kodi.log`
- **macOS:** `~/Library/Application Support/Kodi/temp/kodi.log`

Hata bildirirken bu dosyadaki `[BerkIPTV]` ve hata satırlarını (adres/şifre gibi kişisel
bilgileri maskeleyerek) eklemeniz sorunu çok hızlandırır.

**Eklenti açılmıyor / boş ekran geliyor.**
Kodi sürümünüzün 19 veya üzeri olduğunu doğrulayın; eklentiyi kaldırıp zip'i yeniden kurun.
Sorun sürüyorsa GitHub'da hata kaydı açın (aşağıdaki bölüm).

---

## 16. Gizlilik ve güvenlik

- **Hiçbir veri dışarı gönderilmez.** Eklenti hesap açmaz, analitik/telemetri toplamaz,
  reklam göstermez. Yalnızca sizin eklediğiniz kaynak adreslerine ve oralardaki yayın
  adreslerine bağlanır.
- **Kaynak bilgileri cihazda:** kaynak adresi, kullanıcı adı ve şifre Kodi profil klasöründe
  `addon_data/plugin.video.berkiptv/sources.json` (izinler `600`) içinde tutulur; başka bir
  yere kopyalanmaz. Bilgisayarınızda/cihazınızda bu dosyayı paylaşırken dikkat edin.
- **Önbellek:** kanal listeleri `addon_data/plugin.video.berkiptv/cache/` altında 5 dakikalık
  süreyle tutulur; favoriler ve son izlenenler `state.json` dosyasındadır.
- **Loglar:** eklenti günlükleri kaynak adresinizi veya şifrenizi içermez. Hata kaydı
  açarken yine de kendi Kodi logunuzu gözden geçirip kişisel bilgileri maskeleyin.
- **Güvenlik:** Yalnızca HTTPS kullanan ve güvendiğiniz kaynakları tercih edin. Kullanıcı adı
  ve şifreniz kaynağın sunucusuna gönderilir; kaynağın güvenilirliği sizin sorumluluğunuzdadır.

---

## 17. Yasal uyarı

Berk IPTV yalnızca bir oynatıcıdır; hiçbir yayın içeriği barındırmaz, bulmaz veya dağıtmaz.
Eklediğiniz kaynakların ve izlediğiniz yayınların bulunduğunuz ülkenin mevzuatına uygun
olmasından yalnızca siz sorumlusunuz. Yayın hakkına sahip olmadığınız veya yasal olarak
erişim yetkiniz bulunmayan içerikleri izlemeyin. Eklenti "olduğu gibi" sunulur; hiçbir
garanti verilmez.

---

## 18. Katkı, öneri ve yeni özellik istekleri

Bu proje kullanıcı geri bildirimleriyle gelişir. Katkı ve istekler için:

- **Hata bildirimi:** GitHub → **Issues → New issue → Hata bildirimi** şablonu
  (Kodi sürümü, cihaz/işletim sistemi, adımlar, log).
- **Yeni özellik / ilave isteği:** GitHub → **Issues → New issue → Özellik / istek** şablonu.
  Ne istediğinizi, hangi durumda işinize yarayacağını ve varsa örnek bir görüntüyü yazın.
  İstekler `👍` ile desteklenebilir; uygun olanlar sıradaki sürümlere eklenir.
- **Kod katkısı:** [`CONTRIBUTING.md`](../CONTRIBUTING.md) dosyasındaki adımlar (fork, test,
  zip, GPL başlıkları, kişisel veri içermeyen commit).
- **Duyuru / serbest tartışma:** GitHub **Discussions** açıksa oradan da yazabilirsiniz.

Lütfen Issue'larda M3U adresinizi, kullanıcı adınızı, şifrenizi, IP adreslerinizi
paylaşmayın; gerekirse `***` ile maskeleyin. Proje GPL-2.0-or-later lisanslıdır; katkılarınız
aynı lisansla yayımlanır.
