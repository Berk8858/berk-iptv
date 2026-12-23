# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
"""Berk IPTV - yayın sırasında logolu kanal listesi paneli (Kodi 19+, Python 3)."""
import xbmcgui

BACK_IDS = (9, 10, 92, 13)
SELECT_ID = 7


class KanalListePenceresi(xbmcgui.WindowXMLDialog):
    def __init__(self, *args, **kwargs):
        self._kanallar = kwargs.pop("kanallar", []) or []
        self._secili = kwargs.pop("secili", 0)
        self._sonuc = -1
        xbmcgui.WindowXMLDialog.__init__(self, *args, **kwargs)

    def onInit(self):
        try:
            lst = self.getControl(50)
            lst.reset()
            for ch in self._kanallar:
                ad = ch.get("ad") or ""
                bilgi = ch.get("bilgi") or ""
                logo = ch.get("logo") or ""
                try:
                    li = xbmcgui.ListItem(label=ad, label2=bilgi)
                except TypeError:
                    li = xbmcgui.ListItem(ad, bilgi)
                try:
                    li.setLabel2(bilgi)
                except Exception:
                    pass
                try:
                    li.setArt({"icon": logo, "thumb": logo})
                except Exception:
                    pass
                try:
                    li.setIconImage(logo)
                except Exception:
                    pass
                lst.addItem(li)
            idx = self._secili if self._kanallar and 0 <= self._secili < len(self._kanallar) else 0
            try:
                lst.selectItem(idx)
            except Exception:
                pass
            try:
                self.setFocus(lst)
            except Exception:
                pass
        except Exception:
            pass

    def _kapat(self):
        try:
            self.close()
        except Exception:
            pass

    def onAction(self, action):
        try:
            aid = action.getId()
        except Exception:
            aid = 0
        if aid in BACK_IDS:
            self._sonuc = -1
            self._kapat()
            return
        if aid == SELECT_ID:
            try:
                self._sonuc = self.getControl(50).getSelectedPosition()
            except Exception:
                self._sonuc = -1
            self._kapat()

    def onClick(self, control):
        try:
            if int(control) == 50:
                self._sonuc = self.getControl(50).getSelectedPosition()
                self._kapat()
        except Exception:
            pass

    def sonuc(self):
        return self._sonuc


def sec(kanallar, secili, script_path):
    """Kanal listesi panelini açar; seçilen sırayı (0 tabanlı) veya -1 döndürür."""
    pencere = KanalListePenceresi("DialogBerkIptvListe.xml", script_path, "Default", "720p",
                                  kanallar=kanallar, secili=secili)
    pencere.doModal()
    sonuc = pencere.sonuc()
    del pencere
    return sonuc
