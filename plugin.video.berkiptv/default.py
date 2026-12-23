# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
"""Berk IPTV - Kodi 19+ (Python 3) bagimsiz M3U/IPTV oynaticisi."""
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin
import xbmcvfs

import core

ADDON = xbmcaddon.Addon()
ADDON_ID = ADDON.getAddonInfo("id")
ADDON_PATH = ADDON.getAddonInfo("path")
HANDLE = int(sys.argv[1]) if len(sys.argv) > 1 else -1
URL = sys.argv[0] if sys.argv else ("plugin://" + ADDON_ID + "/")
BASE_URL = URL.split("?", 1)[0]
ARGS_RAW = (sys.argv[2] if len(sys.argv) > 2 else "").lstrip("?")

PROFILE = xbmcvfs.translatePath(ADDON.getAddonInfo("profile"))
try:
    os.makedirs(PROFILE, exist_ok=True)
except Exception:
    pass
SOURCES_PATH = os.path.join(PROFILE, "sources.json")
STATE_PATH = os.path.join(PROFILE, "state.json")
CACHE_DIR = os.path.join(PROFILE, "cache")
CACHE_TTL = 300
PROP_WIN = 10000


def log(msg):
    try:
        xbmc.log("[BerkIPTV] %s" % msg, getattr(xbmc, "LOGINFO", 1))
    except Exception:
        pass


def notify(msg):
    try:
        xbmcgui.Dialog().notification("Berk IPTV", msg, xbmcgui.NOTIFICATION_INFO, 3000)
    except Exception:
        pass


def ok_dialog(msg, heading="Berk IPTV"):
    try:
        xbmcgui.Dialog().ok(heading, msg)
    except Exception:
        pass


def icon_path(name):
    path = os.path.join(ADDON_PATH, "resources", "icons", name)
    if os.path.isfile(path):
        return path
    return "DefaultFolder.png"


def fanart_path():
    path = os.path.join(ADDON_PATH, "fanart.jpg")
    return path if os.path.isfile(path) else ""


def get_param(params, key, default=""):
    vals = params.get(key) or [default]
    try:
        return vals[0]
    except Exception:
        return default


def build_url(params):
    clean = {}
    for k, v in params.items():
        if v is None:
            continue
        if isinstance(k, bytes):
            k = k.decode("utf-8", "replace")
        if isinstance(v, bytes):
            v = v.decode("utf-8", "replace")
        clean[str(k)] = str(v)
    return BASE_URL + "?" + urllib.parse.urlencode(clean)


def redirect(params=None):
    """Aksiyon/diyalog modundan sonra pencereyi gercek bir liste URL'sine yonlendirir.
    Boylece Kodi'nin gecmis yigini diyalog URL'sini tutmaz; Geri dogru yere doner."""
    url = BASE_URL if not params else build_url(params)
    log("yonlendirme: %s" % url)
    try:
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
    except Exception:
        pass
    try:
        xbmc.sleep(200)
        # Kodi builtin: ikinci parametre "replace" gecmis girisini hedefle degistirir.
        xbmc.executebuiltin('Container.Update("%s", "replace")' % url)
    except Exception:
        pass


def cache_path(source_id):
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", source_id or "kaynak")
    return os.path.join(CACHE_DIR, "kanallar_%s.json" % safe)


def fetch_source_text(source, timeout=25):
    url = (source.get("url") or "").strip()
    if url.startswith(("http://", "https://")):
        headers = {"User-Agent": "Mozilla/5.0 (Berk IPTV)"}
        user = (source.get("kullanici") or "").strip()
        password = source.get("sifre") or ""
        if user:
            headers["Authorization"] = core.basic_auth_header(user, password)
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as e:
            raise RuntimeError("HTTP %s" % e.code)
        except urllib.error.URLError as e:
            raise RuntimeError("Bağlantı hatası: %s" % getattr(e, "reason", e))
        return decode_bytes(raw)
    try:
        if url.startswith("file://"):
            path = urllib.parse.unquote(urllib.parse.urlparse(url).path)
            with open(path, "rb") as f:
                raw = f.read()
        elif (url.startswith("special://") or url.startswith("smb://")
              or url.startswith("nfs://") or re.match(r"^[A-Za-z]:[\\/]", url)):
            f = xbmcvfs.File(url)
            try:
                raw = f.read()
            finally:
                f.close()
            if isinstance(raw, str):
                raw = raw.encode("utf-8")
        else:
            with open(url, "rb") as f:
                raw = f.read()
        return decode_bytes(raw)
    except Exception as e:
        raise RuntimeError("Yerel dosya okunamadı: %s" % e)


def decode_bytes(raw):
    if isinstance(raw, str):
        return raw
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    for enc in ("utf-8", "cp1254", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def load_source_channels(source, force=False):
    source_id = source.get("id") or ""
    cpath = cache_path(source_id)
    now = time.time()
    if not force:
        data = core.load_json(cpath, {})
        if isinstance(data, dict) and isinstance(data.get("kanallar"), list):
            try:
                ts = float(data.get("ts") or 0)
            except Exception:
                ts = 0
            if now - ts < CACHE_TTL:
                return data["kanallar"]
    try:
        text = fetch_source_text(source)
        channels = core.parse_m3u(text, source_id, source.get("url", ""))
        if not channels:
            raise RuntimeError("M3U listesinde kanal bulunamadı")
        core.save_json(cpath, {"ts": now, "kaynak": source_id, "kanallar": channels}, private=True)
        return channels
    except Exception as e:
        data = core.load_json(cpath, {})
        if isinstance(data, dict) and isinstance(data.get("kanallar"), list) and data["kanallar"]:
            log("kaynak %s guncellenemedi, onbellek kullanildi: %s" % (source_id, e))
            return data["kanallar"]
        raise


def all_channels(force=False):
    sources = core.sources_load(SOURCES_PATH)
    channels = []
    errors = []
    for source in sources:
        try:
            items = load_source_channels(source, force=force)
        except Exception as e:
            errors.append("%s: %s" % (source.get("ad") or source.get("id"), e))
            continue
        source_name = source.get("ad") or source.get("id") or ""
        for ch in items:
            item = dict(ch)
            item["kaynak_ad"] = source_name
            item["kaynak_url"] = source.get("url") or ""
            channels.append(item)
    return channels, errors


def clear_source_cache(source_id):
    try:
        os.remove(cache_path(source_id))
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Gorunum yardimcilari
# ---------------------------------------------------------------------------
def channel_display(ch, show_source=False):
    """Kanal bilgi satırı: Türkçe içerik türü, #no, dil/ülke, açıklama, kaynak."""
    ad = ch.get("ad") or "Kanal"
    parca = []
    grup = (ch.get("grup") or "").strip()
    if grup:
        parca.append(core.kategori_goster(grup))
    no = (ch.get("no") or "").strip()
    if no:
        parca.append("#" + no)
    dil = (ch.get("dil") or "").strip()
    if dil:
        parca.append(dil)
    elif ch.get("ulke"):
        parca.append(core.ulke_goster(ch.get("ulke")))
    acik = (ch.get("aciklama") or "").strip()
    if acik:
        parca.append(acik)
    if show_source and ch.get("kaynak_ad"):
        parca.append(ch["kaynak_ad"])
    return ad, " \u00b7 ".join(parca)


def context_of(src="", group="", liste="", query="", ulke="", tur=""):
    ctx = {}
    if src:
        ctx["src"] = src
    if group:
        ctx["grup"] = group
    if liste:
        ctx["liste"] = liste
    if query:
        ctx["q"] = query
    if ulke:
        ctx["ulke"] = ulke
    if tur:
        ctx["tur"] = tur
    return ctx


def make_list_item(ad, bilgi="", logo="", path=None, playable=False, favori=False):
    etiket = ("\u2605 " + ad) if favori else ad
    try:
        if path:
            li = xbmcgui.ListItem(label=etiket, label2=bilgi, path=path)
        else:
            li = xbmcgui.ListItem(label=etiket, label2=bilgi)
    except TypeError:
        if path:
            li = xbmcgui.ListItem(etiket, bilgi, path=path)
        else:
            li = xbmcgui.ListItem(etiket, bilgi)
    try:
        li.setLabel2(bilgi)
    except Exception:
        pass
    resim = logo or icon_path("iptv.png")
    art = {"icon": resim, "thumb": resim}
    fanart = fanart_path()
    if fanart:
        art["fanart"] = fanart
    try:
        li.setArt(art)
    except Exception:
        pass
    try:
        # Kodi 19+: liste gorunumunde gri klasor yerine kanal logosunu/ikonu gosterir.
        li.setIconImage(resim)
    except Exception:
        pass
    if playable:
        try:
            li.setProperty("IsPlayable", "true")
        except Exception:
            pass
    return li


def add_menu_item(label, params, icon="", folder=True):
    li = make_list_item(label, "", icon_path(icon) if icon else icon_path("iptv.png"), playable=False)
    xbmcplugin.addDirectoryItem(HANDLE, build_url(params), li, isFolder=folder)


def context_channels(src="", group="", liste="", query="", ulke="", tur=""):
    """Bağlama göre kanalları aynı sırayla döndürür (playlist ve OSD paneli için)."""
    if liste in ("favori", "son"):
        channels, errors = all_channels()
        by_id = {ch.get("id"): ch for ch in channels if ch.get("id")}
        state = core.state_load(STATE_PATH)
        ids = state.get("favoriler" if liste == "favori" else "son") or []
        return [by_id[x] for x in ids if x in by_id], errors
    errors = []
    if src:
        source = next((s for s in core.sources_load(SOURCES_PATH) if s.get("id") == src), None)
        if not source:
            return [], []
        try:
            channels = load_source_channels(source)
        except Exception as e:
            return [], [str(e)]
    else:
        channels, errors = all_channels()
    if group:
        channels = core.filter_channels(channels, group=group)
    if ulke:
        channels = core.filter_channels(channels, country=ulke)
    if tur:
        channels = core.filter_channels(channels, category=tur)
    if query:
        channels = core.filter_channels(channels, query=query)
    return channels, errors


def stream_item_url(cid):
    """Playlist öğesi URL'si: oynatma sırasında playlist'e/bağlama dokunmayan mod."""
    return build_url({"mode": "stream", "id": cid})


def fill_playlist(channels, start_id=""):
    """Bağlam kanallarını oynatma listesine doldurur. Seçilen kanal listenin başına
    alınır (Kodi çalan öğeyi 1. sıra kabul eder); OSD'deki sonraki/önceki kanal ve
    zap bu sırayla ilerler."""
    try:
        pl = xbmc.PlayList(xbmc.PLAYLIST_VIDEO)
        pl.clear()
    except Exception:
        return
    ids = [c.get("id") or "" for c in channels if c.get("id")]
    if not ids:
        return
    if start_id in ids:
        idx = ids.index(start_id)
        channels = channels[idx:] + channels[:idx]
    for pos, ch in enumerate(channels):
        cid = ch.get("id") or ""
        if not cid:
            continue
        ad_p, bilgi_p = channel_display(ch, show_source=True)
        li = make_list_item(ad_p, bilgi_p, ch.get("logo") or "", playable=True)
        try:
            li.setInfo("video", {"title": ad_p, "plot": bilgi_p})
        except Exception:
            pass
        try:
            pl.add(stream_item_url(cid), li, pos)
        except Exception:
            try:
                pl.add(stream_item_url(cid), li)
            except Exception as e:
                log("playlist ekleme hatasi: %s" % e)


def playlist_channels():
    """Şu anki oynatma listesindeki kanalları (id sırasıyla) döndürür."""
    ids = []
    try:
        pl = xbmc.PlayList(xbmc.PLAYLIST_VIDEO)
        for i in range(pl.size()):
            kid = core.parse_channel_id_from_url(pl[i].getPath())
            if kid and kid not in ids:
                ids.append(kid)
    except Exception:
        pass
    if not ids:
        return []
    channels, errors = all_channels()
    by_id = {c.get("id"): c for c in channels if c.get("id")}
    return [by_id[x] for x in ids if x in by_id]


def set_play_props(ad, bilgi, aktif=None):
    """Spektrum paneli, OSD listesi ve zap için çalan kanal bilgisini yazar."""
    try:
        w = xbmcgui.Window(PROP_WIN)
        w.setProperty("berkiptv.ad", ad or "")
        w.setProperty("berkiptv.bilgi", bilgi or "")
        if aktif is not None:
            w.setProperty("berkiptv.aktif", aktif or "")
        w.setProperty("berkiptv", "1")
    except Exception:
        pass


def render_channels(channels, show_source=False, context_label="", favorite_ids=None, context=None):
    state = core.state_load(STATE_PATH)
    favs = set(favorite_ids if favorite_ids is not None else state.get("favoriler") or [])
    if not channels:
        ok_dialog("Kanal bulunamad\u0131.")
        xbmcplugin.endOfDirectory(HANDLE, succeeded=False, cacheToDisc=False)
        return
    for ch in channels:
        kid = ch.get("id") or ""
        if not kid:
            continue
        ad, bilgi = channel_display(ch, show_source=show_source)
        logo = ch.get("logo") or icon_path("iptv.png")
        li = make_list_item(ad, bilgi, logo, playable=True, favori=(kid in favs))
        try:
            li.setInfo("video", {"title": ad, "plot": bilgi})
        except Exception:
            pass
        params = {"mode": "play", "id": kid}
        if context:
            params.update(context)
        xbmcplugin.addDirectoryItem(
            HANDLE, build_url(params), li, isFolder=False)
    try:
        xbmcplugin.setPluginCategory(HANDLE, context_label or "Berk IPTV")
    except Exception:
        pass
    xbmcplugin.setContent(HANDLE, "videos")
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


def render_menu_cards(items):
    for label, label2, icon, params in items:
        li = make_list_item(label, label2, icon_path(icon), playable=False)
        if label2:
            try:
                li.setInfo("video", {"title": label, "plot": label2})
            except Exception:
                pass
        xbmcplugin.addDirectoryItem(HANDLE, build_url(params), li, isFolder=True)
    xbmcplugin.setContent(HANDLE, "files")
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


# ---------------------------------------------------------------------------
# Ekranlar
# ---------------------------------------------------------------------------
def menu():
    sources = core.sources_load(SOURCES_PATH)
    state = core.state_load(STATE_PATH)
    fav_n = len(state.get("favoriler") or [])
    son_n = len(state.get("son") or [])
    items = [
        ("T\u00fcm Kanallar", "", "kanallar.png", {"mode": "channels"}),
        ("Favoriler" + ((" (%d)" % fav_n) if fav_n else ""), "", "favori.png",
         {"mode": "channels", "liste": "favori"}),
        ("Son \u0130zlenenler" + ((" (%d)" % son_n) if son_n else ""), "", "son.png",
         {"mode": "channels", "liste": "son"}),
        ("Gruplar", "", "grup.png", {"mode": "groups"}),
        ("Kanal Ara", "", "arama.png", {"mode": "search"}),
        ("Favorileri Y\u00f6net", "", "favori.png", {"mode": "fav_manage"}),
        ("Yay\u0131n K\u0131sayollar\u0131", "Kanal listesi \u00b7 Spektrum \u00b7 kanal ge\u00e7i\u015fi",
         "iptv.png", {"mode": "shortcuts"}),
    ]
    for source in sources:
        items.append((source.get("ad") or source.get("id"), source.get("url") or "",
                      "kanallar.png", {"mode": "channels", "src": source.get("id")}))
    items.append(("Yeni Kaynak Ekle", "", "ekle.png", {"mode": "source_add"}))
    items.append(("Kaynaklar\u0131 Y\u00f6net", "", "sil.png", {"mode": "source_manage"}))
    if not sources:
        items.append(("Yard\u0131m / \u0130lk Kaynak", "M3U adresi ekleyerek ba\u015flay\u0131n", "iptv.png",
                      {"mode": "help"}))
    render_menu_cards(items)


def do_help():
    metin = ("Berk IPTV'ye ho\u015f geldiniz.\n\n"
             "1. 'Yeni Kaynak Ekle' ile M3U/M3U8 adresinizi girin.\n"
             "2. Gerekirse kullan\u0131c\u0131 ad\u0131 ve \u015fifrenizi ekleyin.\n"
             "3. T\u00fcm Kanallar veya Gruplar'dan izlemeye ba\u015flay\u0131n.\n\n"
             "Yaln\u0131zca yasal yay\u0131n kaynaklar\u0131n\u0131 kullan\u0131n.")
    try:
        xbmcgui.Dialog().textviewer("Berk IPTV - Yard\u0131m", metin)
    except Exception:
        ok_dialog(metin)
    redirect()


def keymap_hedef():
    """Kullanicinin Kodi profilindeki keymap dosyasi (userdata/keymaps)."""
    try:
        return os.path.join(xbmcvfs.translatePath("special://profile/keymaps"), "berk-iptv.xml")
    except Exception:
        return os.path.join(PROFILE, "keymaps", "berk-iptv.xml")


def keymap_kaynak():
    return os.path.join(ADDON_PATH, "resources", "keymaps", "berk-iptv.xml")


def keymap_kurulu():
    try:
        return os.path.isfile(keymap_hedef())
    except Exception:
        return False


def do_shortcuts():
    """Yayin icin kisayol tuslarini (kanal listesi, kanal gecisi, Spektrum) gosterir/kurar."""
    kurulu = keymap_kurulu()
    durum = "Kurulu (yay\u0131nda haz\u0131r)" if kurulu else "Kurulu de\u011fil"
    items = [
        ("K\u0131sayollar\u0131 Kur / G\u00fcncelle",
         "keymap dosyas\u0131n\u0131 Kodi profiline kopyalar", "ekle.png",
         {"mode": "shortcut_install"}),
        ("Tu\u015flar ve Kullan\u0131m",
         "Info/i = kanal listesi \u00b7 K\u0131rm\u0131z\u0131/s = Spektrum \u00b7 Yukar\u0131/A\u015fa\u011f\u0131 = kanal",
         "iptv.png", {"mode": "shortcut_info"}),
    ]
    if kurulu:
        items.append(("K\u0131sayollar\u0131 Kald\u0131r",
                      "profile/keymaps/berk-iptv.xml dosyas\u0131n\u0131 siler", "sil.png",
                      {"mode": "shortcut_remove"}))
    render_menu_cards(items)


def do_shortcut_install():
    src = keymap_kaynak()
    dst = keymap_hedef()
    if not os.path.isfile(src):
        ok_dialog("K\u0131sayol dosyas\u0131 eklenti i\u00e7inde bulunamad\u0131.")
        redirect({"mode": "shortcuts"})
        return
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, "rb") as f:
            veri = f.read()
        with open(dst, "wb") as f:
            f.write(veri)
        try:
            os.chmod(dst, 0o600)
        except Exception:
            pass
        xbmc.executebuiltin("Action(ReloadKeymaps)")
        notify("Yay\u0131n k\u0131sayollar\u0131 kuruldu: Info/i kanal listesi, K\u0131rm\u0131z\u0131/s Spektrum")
    except Exception as e:
        log("shortcut install hata: %s" % e)
        ok_dialog("K\u0131sayollar kurulamad\u0131:\n%s" % e)
    redirect({"mode": "shortcuts"})


def do_shortcut_remove():
    dst = keymap_hedef()
    try:
        onay = xbmcgui.Dialog().yesno("K\u0131sayollar\u0131 Kald\u0131r",
                                      "Yay\u0131n i\u00e7i k\u0131sayol tu\u015flar\u0131 (keymap) kald\u0131r\u0131ls\u0131n m\u0131?")
    except Exception:
        onay = False
    if onay:
        try:
            if os.path.isfile(dst):
                os.remove(dst)
            xbmc.executebuiltin("Action(ReloadKeymaps)")
            notify("Yay\u0131n k\u0131sayollar\u0131 kald\u0131r\u0131ld\u0131")
        except Exception as e:
            log("shortcut remove hata: %s" % e)
            ok_dialog("K\u0131sayollar kald\u0131r\u0131lamad\u0131:\n%s" % e)
    redirect({"mode": "shortcuts"})


def do_shortcut_info():
    metin = ("Yay\u0131n s\u0131ras\u0131nda k\u0131sayollar:\n\n"
             "Kumanda:\n"
             "  \u2022 Yukar\u0131 / A\u015fa\u011f\u0131: \u00f6nceki / sonraki kanal\n"
             "  \u2022 Info veya Title: logolu kanal listesi\n"
             "  \u2022 K\u0131rm\u0131z\u0131 tu\u015f: Spektrum (a\u011f analizi paneli)\n\n"
             "Klavye:\n"
             "  \u2022 Yukar\u0131 / A\u015fa\u011f\u0131: \u00f6nceki / sonraki kanal\n"
             "  \u2022 i: logolu kanal listesi\n"
             "  \u2022 s: Spektrum (a\u011f analizi paneli)\n\n"
             "Geri: a\u00e7\u0131k paneli kapat\u0131r, yay\u0131n devam eder.\n\n"
             "K\u0131sayollar profile/keymaps/berk-iptv.xml dosyas\u0131ndan gelir. "
             "Kurulu de\u011filse 'K\u0131sayollar\u0131 Kur / G\u00fcncelle' kart\u0131n\u0131 se\u00e7in; "
             "ard\u0131ndan Kodi'yi yeniden ba\u015flat\u0131n.")
    try:
        xbmcgui.Dialog().textviewer("Berk IPTV - Yay\u0131n K\u0131sayollar\u0131", metin)
    except Exception:
        ok_dialog(metin)
    redirect({"mode": "shortcuts"})


def do_channels(src="", group="", liste="", query="", ulke="", tur=""):
    state = core.state_load(STATE_PATH)
    ctx = {}
    if liste in ("favori", "son"):
        channels, errors = all_channels()
        by_id = {ch.get("id"): ch for ch in channels if ch.get("id")}
        ids = state.get("favoriler" if liste == "favori" else "son") or []
        ordered = [by_id[x] for x in ids if x in by_id]
        if not ordered:
            if liste == "favori":
                ok_dialog("Hen\u00fcz favori kanal yok.\n\n'Favorileri Y\u00f6net' ekran\u0131ndan kanal ekleyebilirsiniz.")
            else:
                ok_dialog("Hen\u00fcz izlenen kanal yok.")
            xbmcplugin.endOfDirectory(HANDLE, succeeded=False, cacheToDisc=False)
            return
        context = "Favoriler" if liste == "favori" else "Son \u0130zlenenler"
        render_channels(ordered, show_source=True, context_label=context,
                        context={"liste": liste})
        return
    if src:
        ctx = context_of(src=src)
        source = next((s for s in core.sources_load(SOURCES_PATH) if s.get("id") == src), None)
        if not source:
            ok_dialog("Kaynak bulunamad\u0131.")
            xbmcplugin.endOfDirectory(HANDLE, succeeded=False, cacheToDisc=False)
            return
        try:
            channels = load_source_channels(source)
        except Exception as e:
            ok_dialog("Kaynak okunamad\u0131:\n%s" % e)
            xbmcplugin.endOfDirectory(HANDLE, succeeded=False, cacheToDisc=False)
            return
        show_source = False
        context = source.get("ad") or src
    else:
        channels, errors = all_channels()
        show_source = True
        context = "T\u00fcm Kanallar"
        if not channels and errors:
            ok_dialog("Kaynaklar okunamad\u0131:\n%s" % "\n".join(errors[:4]))
            xbmcplugin.endOfDirectory(HANDLE, succeeded=False, cacheToDisc=False)
            return
    if group:
        channels = core.filter_channels(channels, group=group)
        context = core.kategori_goster(group) or group
        ctx["grup"] = group
    if ulke:
        channels = core.filter_channels(channels, country=ulke)
        context = "Ülke: %s" % (core.ulke_ad(ulke) if ulke != "yok" else "Ülkesi belirtilmemiş")
        ctx["ulke"] = ulke
    if tur:
        channels = core.filter_channels(channels, category=tur)
        context = "Tür: %s" % (core.kategori_ad(tur) or tur)
        ctx["tur"] = tur
    if query:
        channels = core.filter_channels(channels, query=query)
        context = "Arama: %s" % query
        ctx["q"] = query
    render_channels(channels, show_source=show_source, context_label=context, context=ctx)


def _kanal_yok_dialog(errors):
    msg = "Kanal bulunamadı."
    if errors:
        msg += "\n\n" + "\n".join(errors[:3])
    ok_dialog(msg)
    xbmcplugin.endOfDirectory(HANDLE, succeeded=False, cacheToDisc=False)


def do_groups():
    """Gruplar ekranı: İçerik Türleri, Ülkeler ve ham M3U grupları."""
    channels, errors = all_channels()
    if not channels:
        _kanal_yok_dialog(errors)
        return
    kats = core.kategori_counts(channels)
    ulkeler = core.ulke_counts(channels)
    ulke_sayi = len([u for u in ulkeler if u["kod"]])
    items = [
        ("İçerik Türleri", "Haber, Spor, Belgesel… (%d tür)" % len(kats), "grup.png",
         {"mode": "categories"}),
        ("Ülkeler", "Türkiye, ABD, Almanya… (%d ülke)" % ulke_sayi, "grup.png",
         {"mode": "countries"}),
        ("Kaynak Grupları (M3U)", "Ham group-title listesi (%d)" % len(core.group_counts(channels)),
         "grup.png", {"mode": "groups_raw"}),
    ]
    render_menu_cards(items)


def do_groups_raw():
    channels, errors = all_channels()
    if not channels:
        _kanal_yok_dialog(errors)
        return
    groups = core.group_counts(channels)
    items = []
    for g in groups:
        goster = core.kategori_goster(g["grup"]) or g["grup"]
        items.append(("%s (%d)" % (goster, g["adet"]),
                      "%s grubu \u00b7 %d kanal" % (goster, g["adet"]), "grup.png",
                      {"mode": "channels", "grup": g["grup"]}))
    render_menu_cards(items)


def do_categories():
    channels, errors = all_channels()
    if not channels:
        _kanal_yok_dialog(errors)
        return
    items = []
    for k in core.kategori_counts(channels):
        ad = core.kategori_ad(k["tur"]) or k["tur"]
        items.append(("%s (%d)" % (ad, k["adet"]),
                      "İçerik türü \u00b7 %d kanal" % k["adet"], "grup.png",
                      {"mode": "channels", "tur": k["tur"]}))
    render_menu_cards(items)


def do_countries():
    channels, errors = all_channels()
    if not channels:
        _kanal_yok_dialog(errors)
        return
    items = []
    for u in core.ulke_counts(channels):
        ad = core.ulke_ad(u["kod"]) if u["kod"] else "Ülkesi belirtilmemiş"
        items.append(("%s (%d)" % (ad, u["adet"]),
                      "Ülke \u00b7 %d kanal" % u["adet"], "grup.png",
                      {"mode": "channels", "ulke": u["kod"] or "yok"}))
    render_menu_cards(items)


def do_search():
    query = xbmcgui.Dialog().input("Kanal ara", "")
    if not query or not query.strip():
        redirect()
        return
    query = query.strip()
    channels, errors = all_channels()
    if not channels and errors:
        ok_dialog("Kaynaklar okunamad\u0131:\n%s" % "\n".join(errors[:4]))
        redirect()
        return
    result = core.filter_channels(channels, query=query)
    if not result:
        ok_dialog("'%s' i\u00e7in sonu\u00e7 bulunamad\u0131." % query)
        redirect()
        return
    redirect({"mode": "channels", "q": query})


def do_fav_manage():
    channels, errors = all_channels()
    if not channels:
        msg = "Kanal bulunamad\u0131."
        if errors:
            msg += "\n\n" + "\n".join(errors[:3])
        ok_dialog(msg)
        redirect()
        return
    state = core.state_load(STATE_PATH)
    favs = set(state.get("favoriler") or [])
    for ch in channels:
        kid = ch.get("id") or ""
        if not kid:
            continue
        ad, bilgi = channel_display(ch, show_source=True)
        logo = ch.get("logo") or icon_path("iptv.png")
        li = make_list_item(ad, bilgi, logo, playable=False, favori=(kid in favs))
        try:
            li.setInfo("video", {"title": ad, "plot": bilgi})
        except Exception:
            pass
        xbmcplugin.addDirectoryItem(
            HANDLE, build_url({"mode": "fav_toggle", "id": kid}), li, isFolder=True)
    try:
        xbmcplugin.setPluginCategory(HANDLE, "Favorileri Y\u00f6net - OK: ekle/\u00e7\u0131kar")
    except Exception:
        pass
    xbmcplugin.setContent(HANDLE, "videos")
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


def do_fav_toggle(kid):
    if not kid:
        redirect()
        return
    channels, errors = all_channels()
    channel = next((c for c in channels if c.get("id") == kid), None)
    if not channel:
        ok_dialog("Kanal bulunamad\u0131.")
        redirect({"mode": "fav_manage"})
        return
    state = core.state_load(STATE_PATH)
    eklendi = core.state_favorite_toggle(state, kid)
    core.state_save(STATE_PATH, state)
    ad = channel.get("ad") or "Kanal"
    notify(("Favorilere eklendi: " if eklendi else "Favorilerden \u00e7\u0131kar\u0131ld\u0131: ") + ad)
    redirect({"mode": "fav_manage"})


def stream_channel(channel, kid):
    """Kanalı çözüp Kodi oynatıcısına verir (liste tıklaması ve playlist geçişi)."""
    source = next((s for s in core.sources_load(SOURCES_PATH) if s.get("id") == channel.get("kaynak")), {})
    stream_url = channel.get("url") or ""
    if not stream_url:
        xbmcgui.Dialog().notification("Berk IPTV", "Yay\u0131n adresi yok", xbmcgui.NOTIFICATION_ERROR, 3000)
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    headers = dict(channel.get("headers") or {})
    user = (source.get("kullanici") or "").strip()
    if user and core.same_host(stream_url, source.get("url") or ""):
        headers["Authorization"] = core.basic_auth_header(user, source.get("sifre") or "")
    clean_lower = stream_url.split("|", 1)[0].split("?", 1)[0].lower()
    is_dash = clean_lower.endswith(".mpd")
    if is_dash:
        full_url = stream_url
    else:
        full_url = core.append_headers(stream_url, headers)
    try:
        li = xbmcgui.ListItem(path=full_url)
    except TypeError:
        li = xbmcgui.ListItem()
        li.setPath(full_url)
    ad = channel.get("ad") or "IPTV"
    bilgi = channel_display(channel, show_source=True)[1]
    try:
        li.setInfo("video", {"title": ad, "plot": bilgi})
    except Exception:
        pass
    logo = channel.get("logo") or icon_path("iptv.png")
    try:
        li.setArt({"icon": logo, "thumb": logo})
    except Exception:
        pass
    if is_dash:
        try:
            li.setMimeType("application/dash+xml")
            li.setContentLookup(False)
            if headers:
                li.setProperty("inputstream.adaptive.stream_headers", core.encode_headers(headers))
        except Exception:
            pass
    elif clean_lower.endswith((".m3u8", ".m3u")):
        try:
            li.setMimeType("application/vnd.apple.mpegurl")
            li.setContentLookup(False)
        except Exception:
            pass
    set_play_props(ad, bilgi, kid)
    try:
        state = core.state_load(STATE_PATH)
        core.state_recent_add(state, kid)
        core.state_save(STATE_PATH, state)
    except Exception:
        pass
    xbmcplugin.setResolvedUrl(HANDLE, True, li)


def do_play(kid, src="", grup="", liste="", q="", ulke="", tur=""):
    if not kid:
        xbmcgui.Dialog().notification("Berk IPTV", "Ge\u00e7ersiz kanal", xbmcgui.NOTIFICATION_ERROR, 3000)
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    channels, errors = context_channels(src=src, group=grup, liste=liste, query=q,
                                        ulke=ulke, tur=tur)
    channel = next((c for c in channels if c.get("id") == kid), None)
    if channel is None and src:
        source = next((s for s in core.sources_load(SOURCES_PATH) if s.get("id") == src), None)
        if source:
            try:
                channels = load_source_channels(source, force=True)
                channel = next((c for c in channels if c.get("id") == kid), None)
            except Exception as e:
                log("oynat zorla yenileme hata: %s" % e)
    if channel is None:
        channels, errors = all_channels()
        channel = next((c for c in channels if c.get("id") == kid), None)
    if not channel:
        xbmcgui.Dialog().notification("Berk IPTV", "Kanal bulunamad\u0131", xbmcgui.NOTIFICATION_ERROR, 3000)
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    # Bağlam oynatma listesi (kanal geçişi ve OSD kanal listesi bu listeyi kullanır)
    try:
        fill_playlist(channels, kid)
    except Exception as e:
        log("playlist hata: %s" % e)
    stream_channel(channel, kid)


def do_stream(kid):
    """Oynatma listesinden çalınan kanalı çözer; listeye/bağlama dokunmaz."""
    if not kid:
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    channels, errors = all_channels()
    channel = next((c for c in channels if c.get("id") == kid), None)
    if channel is None:
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    stream_channel(channel, kid)


def active_playlist_index(pl):
    """Playlist'te çalan kanalın sırası (berkiptv.aktif property'sinden)."""
    ids = []
    try:
        for i in range(pl.size()):
            ids.append(core.parse_channel_id_from_url(pl[i].getPath()))
    except Exception:
        return 0, []
    try:
        aktif = xbmcgui.Window(PROP_WIN).getProperty("berkiptv.aktif") or ""
    except Exception:
        aktif = ""
    if aktif in ids:
        return ids.index(aktif), ids
    try:
        pos = int(pl.position)
    except Exception:
        pos = 0
    if pos < 0 or pos >= len(ids):
        pos = 0
    return pos, ids


def do_zap(direction):
    """Oynatma sırasında önceki/sonraki kanala geçer (playlist bağlamı içinde)."""
    try:
        pl = xbmc.PlayList(xbmc.PLAYLIST_VIDEO)
        n = pl.size()
        if n < 2:
            return
        pos, ids = active_playlist_index(pl)
        yeni = (pos + 1) % n if direction == "next" else (pos - 1) % n
        try:
            xbmc.Player().play(pl, startpos=yeni)
        except TypeError:
            xbmc.Player().play(pl, None, False, yeni)
    except Exception as e:
        log("zap hata: %s" % e)


def do_osd_liste():
    """Yayın sırasında logolu kanal listesi panelini açar."""
    channels = playlist_channels()
    if not channels:
        notify("Oynat\u0131lan kanal listesi bulunamad\u0131")
        return
    state = core.state_load(STATE_PATH)
    favs = set(state.get("favoriler") or [])
    goster = []
    for ch in channels:
        ad, bilgi = channel_display(ch, show_source=True)
        if (ch.get("id") or "") in favs:
            ad = "\u2605 " + ad
        goster.append({"id": ch.get("id") or "", "ad": ad, "bilgi": bilgi,
                       "logo": ch.get("logo") or icon_path("iptv.png")})
    pl = xbmc.PlayList(xbmc.PLAYLIST_VIDEO)
    secili, ids = active_playlist_index(pl)
    if secili < 0 or secili >= len(goster):
        secili = 0
    try:
        import osd_liste
        ret = osd_liste.sec(goster, secili, ADDON_PATH)
    except Exception as e:
        log("osd liste hata: %s" % e)
        return
    if ret is None or ret < 0 or ret >= len(goster) or ret == secili:
        return
    try:
        try:
            xbmc.Player().play(pl, startpos=ret)
        except TypeError:
            xbmc.Player().play(pl, None, False, ret)
    except Exception as e:
        log("osd liste oynatma hata: %s" % e)


def do_spektrum():
    """Yayın sırasında ağ / bant genişliği analiz panelini açar."""
    try:
        import analiz
        onbellek = os.path.join(PROFILE, "analiz_cache")
        try:
            os.makedirs(onbellek, exist_ok=True)
        except Exception:
            pass
        analiz.baslat(ADDON_PATH, zap_fn=do_zap, onbellek=onbellek)
    except Exception as e:
        log("spektrum hata: %s" % e)
        notify("Spektrum paneli a\u00e7\u0131lamad\u0131")


def _ask_input(heading, default="", hidden=False):
    dlg = xbmcgui.Dialog()
    if hidden:
        try:
            return dlg.input(heading, default, type=xbmcgui.INPUT_ALPHANUM,
                             option=xbmcgui.ALPHANUM_HIDE_INPUT)
        except Exception:
            pass
    try:
        return dlg.input(heading, default)
    except Exception:
        return ""


def _ask_source_fields(source=None):
    source = source or {}
    url = _ask_input("M3U adresi (ör. https://ornek.com/tv.m3u)",
                     source.get("url") or "")
    if not url or not url.strip():
        return None
    url = core.normalize_source_url(url)
    err = core.validate_source_url(url)
    if err:
        ok_dialog(err)
        return None
    ad = _ask_input("Kaynak ad\u0131 (bo\u015f: otomatik)", source.get("ad") or "")
    ad = (ad or "").strip()
    user = _ask_input("Kullan\u0131c\u0131 ad\u0131 (varsa)", source.get("kullanici") or "")
    user = (user or "").strip()
    password = ""
    if user:
        password = _ask_input("\u015eifre", source.get("sifre") or "", hidden=True)
        password = password or ""
    if not ad:
        ad = core.host_of(url) or "IPTV Kayna\u011f\u0131"
    return {"ad": ad, "url": url, "kullanici": user, "sifre": password}


def do_source_add():
    fields = _ask_source_fields()
    if fields is None:
        redirect()
        return
    sources = core.sources_load(SOURCES_PATH)
    for s in sources:
        if (s.get("url") or "").rstrip("/") == fields["url"].rstrip("/"):
            ok_dialog("Bu adres zaten ekli: %s" % (s.get("ad") or s.get("id")))
            redirect()
            return
    sid = core.make_source_id(fields["ad"], fields["url"], [s.get("id") for s in sources])
    new_source = {"id": sid, "ad": fields["ad"], "url": fields["url"]}
    if fields["kullanici"]:
        new_source["kullanici"] = fields["kullanici"]
    if fields["sifre"]:
        new_source["sifre"] = fields["sifre"]
    try:
        channels = load_source_channels(new_source, force=True)
    except Exception as e:
        ok_dialog("Kaynak eklenemedi:\n%s" % e)
        redirect()
        return
    sources.append(new_source)
    core.sources_save(SOURCES_PATH, sources)
    notify("Kaynak eklendi: %s (%d kanal)" % (new_source["ad"], len(channels)))
    redirect()


def do_source_manage():
    sources = core.sources_load(SOURCES_PATH)
    if not sources:
        notify("Kay\u0131tl\u0131 kaynak yok")
        redirect()
        return
    li = make_list_item("T\u00fcm Kaynaklar\u0131 Yenile", "\u00d6nbelle\u011fi temizleyip yeniden indir",
                        icon_path("iptv.png"), playable=False)
    try:
        li.setInfo("video", {"title": "T\u00fcm Kaynaklar\u0131 Yenile",
                             "plot": "T\u00fcm kaynaklar\u0131n kanal listesini yeniden indirir."})
    except Exception:
        pass
    xbmcplugin.addDirectoryItem(HANDLE, build_url({"mode": "source_refresh_all"}), li, isFolder=True)
    for source in sources:
        ad = source.get("ad") or source.get("id")
        url = source.get("url") or ""
        li = make_list_item(ad, url, icon_path("kanallar.png"), playable=False, favori=False)
        try:
            li.setInfo("video", {"title": ad, "plot": "Kaynak adresi: %s" % url})
        except Exception:
            pass
        xbmcplugin.addDirectoryItem(
            HANDLE, build_url({"mode": "source_action", "src": source.get("id")}), li, isFolder=True)
    try:
        xbmcplugin.setPluginCategory(HANDLE, "Kaynaklar\u0131 Y\u00f6net")
    except Exception:
        pass
    xbmcplugin.setContent(HANDLE, "files")
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=False)


def do_source_action(sid):
    sources = core.sources_load(SOURCES_PATH)
    source = next((s for s in sources if s.get("id") == sid), None)
    if not source:
        ok_dialog("Kaynak bulunamad\u0131.")
        redirect({"mode": "source_manage"})
        return
    ad = source.get("ad") or source.get("id")
    options = ["Kanallar\u0131 Yenile", "D\u00fczenle", "Sil", "Vazge\u00e7"]
    try:
        secim = xbmcgui.Dialog().select(ad, options)
    except Exception:
        secim = -1
    if secim == 0:
        try:
            channels = load_source_channels(source, force=True)
            notify("Kanallar yenilendi: %s (%d)" % (ad, len(channels)))
        except Exception as e:
            ok_dialog("Kaynak yenilenemedi:\n%s" % e)
    elif secim == 1:
        fields = _ask_source_fields(source)
        if fields is not None:
            updated = dict(source)
            updated["ad"] = fields["ad"]
            updated["url"] = fields["url"]
            if fields["kullanici"]:
                updated["kullanici"] = fields["kullanici"]
            else:
                updated.pop("kullanici", None)
            if fields["sifre"]:
                updated["sifre"] = fields["sifre"]
            else:
                updated.pop("sifre", None)
            try:
                channels = load_source_channels(updated, force=True)
                for i, s in enumerate(sources):
                    if s.get("id") == sid:
                        sources[i] = updated
                        break
                core.sources_save(SOURCES_PATH, sources)
                notify("Kaynak g\u00fcncellendi: %s (%d)" % (updated["ad"], len(channels)))
            except Exception as e:
                ok_dialog("Kaynak g\u00fcncellenemedi:\n%s" % e)
    elif secim == 2:
        try:
            onay = xbmcgui.Dialog().yesno("Kayna\u011f\u0131 Sil",
                                          "%s kayna\u011f\u0131 silinsin mi?\nKanallar\u0131 listeden kalkar." % ad)
        except Exception:
            onay = False
        if onay:
            yeni = [s for s in sources if s.get("id") != sid]
            core.sources_save(SOURCES_PATH, yeni)
            clear_source_cache(sid)
            notify("Kaynak silindi: %s" % ad)
    redirect({"mode": "source_manage"})


def do_source_refresh_all():
    sources = core.sources_load(SOURCES_PATH)
    ok = 0
    fail = 0
    for source in sources:
        try:
            load_source_channels(source, force=True)
            ok += 1
        except Exception:
            fail += 1
    notify("Kaynaklar yenilendi: %d ba\u015far\u0131l\u0131, %d hatal\u0131" % (ok, fail))
    redirect({"mode": "source_manage"})


def main():
    params = urllib.parse.parse_qs(ARGS_RAW)
    mode = get_param(params, "mode", "")
    if mode in ("", "menu"):
        menu()
    elif mode == "help":
        do_help()
    elif mode == "channels":
        do_channels(src=get_param(params, "src", ""),
                    group=get_param(params, "grup", ""),
                    liste=get_param(params, "liste", ""),
                    query=get_param(params, "q", ""),
                    ulke=get_param(params, "ulke", ""),
                    tur=get_param(params, "tur", ""))
    elif mode == "groups":
        do_groups()
    elif mode == "groups_raw":
        do_groups_raw()
    elif mode == "categories":
        do_categories()
    elif mode == "countries":
        do_countries()
    elif mode == "search":
        do_search()
    elif mode == "fav_manage":
        do_fav_manage()
    elif mode == "shortcuts":
        do_shortcuts()
    elif mode == "shortcut_install":
        do_shortcut_install()
    elif mode == "shortcut_remove":
        do_shortcut_remove()
    elif mode == "shortcut_info":
        do_shortcut_info()
    elif mode == "fav_toggle":
        do_fav_toggle(get_param(params, "id", ""))
    elif mode == "play":
        do_play(get_param(params, "id", ""),
                src=get_param(params, "src", ""),
                grup=get_param(params, "grup", ""),
                liste=get_param(params, "liste", ""),
                q=get_param(params, "q", ""),
                ulke=get_param(params, "ulke", ""),
                tur=get_param(params, "tur", ""))
    elif mode == "stream":
        do_stream(get_param(params, "id", ""))
    elif mode == "zap":
        do_zap(get_param(params, "dir", "next"))
    elif mode == "osd_liste":
        do_osd_liste()
    elif mode == "spektrum":
        do_spektrum()
    elif mode == "source_add":
        do_source_add()
    elif mode == "source_manage":
        do_source_manage()
    elif mode == "source_action":
        do_source_action(get_param(params, "src", ""))
    elif mode == "source_refresh_all":
        do_source_refresh_all()
    else:
        menu()


if __name__ == "__main__":
    main()
