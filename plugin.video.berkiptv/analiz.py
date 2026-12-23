# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
"""Berk IPTV - yayın sırasında canlı ağ / bant genişliği analiz paneli (Kodi 19+, Python 3).

Ağ hızı /proc/net/dev sayaçlarından ölçülür (Linux, Android, LibreELEC/CoreELEC).
Windows ve macOS'ta bu sayaçlar bulunmadığı için panel açılır ama hız alanları
"ölçülemiyor" bilgisiyle boş kalır; kanal bilgisi ve kanal değiştirme çalışır.
"""
import glob
import math
import os
import threading
import time

import xbmc
import xbmcgui

import core

PROP_WIN = 10000
PNG_PREFIX = "berk_analiz_"


def _proc_var():
    return os.path.isfile("/proc/net/dev")


def _arayuz_bul():
    try:
        with open("/proc/net/route", "r") as f:
            for satir in f:
                p = satir.split()
                if len(p) > 2 and p[1] == "00000000":
                    return p[0]
    except Exception:
        pass
    try:
        with open("/proc/net/dev", "r") as f:
            for satir in f.read().splitlines()[2:]:
                if ":" in satir:
                    ad = satir.split(":", 1)[0].strip()
                    if ad and ad != "lo":
                        return ad
    except Exception:
        pass
    return "eth0"


def _arayuz_oku(ad):
    try:
        with open("/proc/net/dev", "r") as f:
            for satir in f.read().splitlines():
                if ":" not in satir:
                    continue
                bolum, veri = satir.split(":", 1)
                if bolum.strip() == ad:
                    p = veri.split()
                    return int(p[0]), int(p[8])
    except Exception:
        pass
    return 0, 0


def _toplam_oku():
    """/proc/net/dev: lo dahil tüm arayüzlerin toplam rx/tx baytları.
    Gerçek yayında dış ağ arayüzü (Wi-Fi/Ethernet/Tailscale) trafiği de bu toplamdadır;
    böylece aynı makinedeki yerel kaynaklardan gelen yayın da ölçülebilir."""
    rx = 0
    tx = 0
    try:
        with open("/proc/net/dev", "r") as f:
            for satir in f.read().splitlines():
                if ":" not in satir:
                    continue
                veri = satir.split(":", 1)[1].split()
                if len(veri) >= 9:
                    rx += int(veri[0])
                    tx += int(veri[8])
    except Exception:
        pass
    return rx, tx


def _baglanti_metni(ad):
    if not _proc_var():
        return "Ba\u011flant\u0131: bu cihazda a\u011f saya\u00e7lar\u0131 okunam\u0131yor (Linux/Android gerekli)"
    tur = "Kablolu"
    if ad.startswith("wl") or ad.startswith("wlan"):
        tur = "Kablosuz"
    elif not (ad.startswith("eth") or ad.startswith("en")):
        tur = ad
    hiz = ""
    try:
        with open("/sys/class/net/%s/speed" % ad, "r") as f:
            s = f.read().strip()
        if s and s not in ("-1", "2", "65535"):
            hiz = " \u00b7 %s Mbps" % s
    except Exception:
        pass
    sinyal = ""
    try:
        with open("/proc/net/wireless", "r") as f:
            for satir in f.read().splitlines():
                if satir.strip().startswith(ad + ":"):
                    p = satir.split(":", 1)[1].split()
                    if len(p) >= 2 and p[1] not in ("0", "0.0"):
                        try:
                            lvl = int(float(p[1]))
                            sinyal = " \u00b7 sinyal %d dBm" % lvl
                        except Exception:
                            pass
                    break
    except Exception:
        pass
    return "Ba\u011flant\u0131: %s (%s)%s%s" % (tur, ad, hiz, sinyal)


class AnalizPenceresi(xbmcgui.WindowXMLDialog):
    def __init__(self, *args, **kwargs):
        self._zap_fn = kwargs.pop("zap_fn", None)
        self._onbellek = kwargs.pop("onbellek", None)
        xbmcgui.WindowXMLDialog.__init__(self, *args, **kwargs)
        self._dur = False
        self._thread = None
        self._pngler = []
        self._sayac = 0
        self._gecmis = []
        self._proc_ok = False
        self._arayuz = "eth0"
        self._rx_onceki = 0
        self._tx_onceki = 0
        self._rx_baslangic = 0
        self._tx_baslangic = 0
        self._son_zaman = time.time()
        self._baslangic = self._son_zaman
        self._tepe = 0.0

    def onInit(self):
        self._dur = False
        self._pngler = []
        self._sayac = 0
        self._gecmis = []
        self._proc_ok = _proc_var()
        self._arayuz = _arayuz_bul() if self._proc_ok else ""
        self._rx_onceki, self._tx_onceki = _toplam_oku() if self._proc_ok else (0, 0)
        self._rx_baslangic, self._tx_baslangic = self._rx_onceki, self._tx_onceki
        self._son_zaman = time.time()
        self._baslangic = self._son_zaman
        self._tepe = 0.0
        try:
            w = xbmcgui.Window(PROP_WIN)
            ad = w.getProperty("berkiptv.ad") or xbmc.getInfoLabel("Player.Title") or "IPTV"
            bilgi = w.getProperty("berkiptv.bilgi") or "Canl\u0131 yay\u0131n"
            self._yaz(101, ad)
            self._yaz(102, bilgi)
            self._yaz(105, _baglanti_metni(self._arayuz))
            self._yaz(108, "Kanal: %s" % ad)
            self._yaz(109, "Al\u0131nan 0,0 MB  \u00b7  G\u00f6nderilen 0,0 MB  \u00b7  S\u00fcre 00:00")
            if not self._proc_ok:
                self._yaz(103, "\u00d6l\u00e7\u00fclemiyor")
                self._yaz(104, "Bu cihazda a\u011f saya\u00e7lar\u0131 yok (Linux/Android gerekli)")
        except Exception:
            pass
        self._thread = threading.Thread(target=self._dongu)
        self._thread.daemon = True
        self._thread.start()

    def _yaz(self, cid, metin):
        try:
            self.getControl(cid).setLabel(metin)
        except Exception:
            pass

    def _resim(self, cid, yol):
        try:
            self.getControl(cid).setImage(yol)
        except Exception:
            pass

    def _kapat(self):
        self._dur = True
        try:
            self.close()
        except Exception:
            pass

    def onAction(self, action):
        try:
            aid = action.getId()
        except Exception:
            aid = 0
        if aid in (9, 10, 92, 13):
            self._kapat()
            return
        if aid == 3 and self._zap_fn:
            try:
                self._zap_fn("next")
            except Exception:
                pass
        elif aid == 4 and self._zap_fn:
            try:
                self._zap_fn("prev")
            except Exception:
                pass

    def _png_temizle(self):
        for yol in list(self._pngler):
            try:
                os.remove(yol)
            except Exception:
                pass
        self._pngler = []
        try:
            if self._onbellek:
                for yol in glob.glob(os.path.join(self._onbellek, PNG_PREFIX + "*.png")):
                    try:
                        os.remove(yol)
                    except Exception:
                        pass
        except Exception:
            pass

    def _dongu(self):
        try:
            monitor = xbmc.Monitor()
            while not self._dur and not monitor.abortRequested():
                if monitor.waitForAbort(0.5):
                    break
                if self._dur:
                    break
                try:
                    self._guncelle()
                except Exception as e:
                    try:
                        xbmc.log("[BerkIPTV] spektrum guncelleme hatasi: %s" % e, xbmc.LOGERROR)
                    except Exception:
                        pass
        finally:
            self._png_temizle()

    def _guncelle(self):
        simdi = time.time()
        dt = simdi - self._son_zaman
        if dt <= 0.05:
            return
        if self._proc_ok:
            rx, tx = _toplam_oku()
        else:
            rx, tx = 0, 0
        rx_hiz = max(0.0, (rx - self._rx_onceki) * 8.0 / dt / 1000000.0)
        tx_hiz = max(0.0, (tx - self._tx_onceki) * 8.0 / dt / 1000000.0)
        self._rx_onceki, self._tx_onceki = rx, tx
        self._son_zaman = simdi
        self._gecmis.append(rx_hiz)
        if len(self._gecmis) > 40:
            self._gecmis = self._gecmis[-40:]
        if rx_hiz > self._tepe:
            self._tepe = rx_hiz
        tepe = max(self._tepe, max(self._gecmis) if self._gecmis else 0.0)
        ort = sum(self._gecmis) / float(len(self._gecmis)) if self._gecmis else 0.0
        olcek = max(5.0, math.ceil((max(tepe, 0.1) * 1.15) / 5.0) * 5.0)
        w = xbmcgui.Window(PROP_WIN)
        ad = w.getProperty("berkiptv.ad") or xbmc.getInfoLabel("Player.Title") or "IPTV"
        bilgi = w.getProperty("berkiptv.bilgi") or "Canl\u0131 yay\u0131n"
        self._yaz(101, ad)
        self._yaz(102, bilgi)
        parca = []
        try:
            res = xbmc.getInfoLabel("VideoPlayer.VideoResolution") or ""
            vc = xbmc.getInfoLabel("VideoPlayer.VideoCodec") or ""
            ac = xbmc.getInfoLabel("VideoPlayer.AudioCodec") or ""
            ach = xbmc.getInfoLabel("VideoPlayer.AudioChannels") or ""
            if res:
                parca.append("%sp" % res if res.isdigit() else res)
            if vc:
                parca.append(vc.upper() if len(vc) <= 5 else vc)
            if ac:
                parca.append(ac.upper() if len(ac) <= 5 else ac)
            if ach:
                try:
                    adet = int(float(ach))
                    ach = {1: "1.0", 2: "2.0", 6: "5.1", 8: "7.1"}.get(adet, ach)
                except Exception:
                    pass
                parca.append(ach)
        except Exception:
            pass
        if parca:
            self._yaz(106, " \u00b7 ".join(parca))
        else:
            self._yaz(106, "Canl\u0131 ak\u0131\u015f (HLS)")
        if self._proc_ok:
            self._yaz(103, "%s Mbps" % core.format_sayi(rx_hiz, 2))
            self._yaz(104, "Ortalama %s  \u00b7  Tepe %s Mbps  \u00b7  TX %s" % (
                core.format_sayi(ort, 2), core.format_sayi(tepe, 2), core.format_sayi(tx_hiz, 2)))
        else:
            self._yaz(103, "\u00d6l\u00e7\u00fclemiyor")
            self._yaz(104, "Bu cihazda a\u011f saya\u00e7lar\u0131 yok (Linux/Android gerekli)")
        self._yaz(105, _baglanti_metni(self._arayuz))
        self._yaz(502, "Son 20 sn  \u00b7  \u00d6l\u00e7ek %s Mbps" % core.format_sayi(olcek, 1))
        det = "Kanal: %s" % ad
        if parca:
            det += "  \u00b7  " + " \u00b7 ".join(parca)
        self._yaz(108, det)
        toplam_rx = (rx - self._rx_baslangic) / 1048576.0 if rx >= self._rx_baslangic else 0.0
        toplam_tx = (tx - self._tx_baslangic) / 1048576.0 if tx >= self._tx_baslangic else 0.0
        sure = int(simdi - self._baslangic)
        self._yaz(109, "Al\u0131nan %s MB  \u00b7  G\u00f6nderilen %s MB  \u00b7  S\u00fcre %02d:%02d" % (
            core.format_sayi(toplam_rx, 1), core.format_sayi(toplam_tx, 1), sure // 60, sure % 60))
        self._sayac += 1
        if self._proc_ok and (self._sayac == 1 or self._sayac % 2 == 0):
            try:
                if not self._onbellek:
                    return
                dosya = PNG_PREFIX + str(int(simdi * 1000)) + ".png"
                yol = os.path.join(self._onbellek, dosya)
                with open(yol, "wb") as f:
                    f.write(core.spektrum_png(self._gecmis, olcek))
                self._pngler.append(yol)
                while len(self._pngler) > 6:
                    eski = self._pngler.pop(0)
                    try:
                        os.remove(eski)
                    except Exception:
                        pass
                self._resim(500, yol)
            except Exception as e:
                try:
                    xbmc.log("[BerkIPTV] spektrum grafik hatasi: %s" % e, xbmc.LOGERROR)
                except Exception:
                    pass


def baslat(addon_path, zap_fn=None, onbellek=None):
    # Kodi, scriptPath olarak eklenti kokunu alir ve XML'i
    # resources/skins/<skin>/<res>/ altinda arar.
    pencere = AnalizPenceresi("DialogBerkIptvAnaliz.xml", addon_path, "Default", "720p",
                              zap_fn=zap_fn, onbellek=onbellek)
    pencere.doModal()
    del pencere
