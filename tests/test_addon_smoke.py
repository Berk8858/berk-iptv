# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
"""Berk IPTV - Kodi API taklitleriyle addon akis testi."""
import os
import shutil
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDON_DIR = os.path.join(ROOT, "plugin.video.berkiptv")

SAMPLE = """#EXTM3U
#EXTINF:-1 tvg-name="Alpha TV" tvg-logo="https://example.com/a.png" tvg-chno="1" group-title="Haber",Alpha TV
#EXTVLCOPT:http-user-agent=TestAgent/1.0
https://stream.example.com/alpha.m3u8
#EXTINF:-1 tvg-name="Beta TV" tvg-chno="2" group-title="Spor",Beta TV
https://stream.example.com/beta.m3u8
"""


class FakeListItem(object):
    def __init__(self, label="", label2="", path="", **kwargs):
        self.label = label
        self.label2 = label2
        self.path = path
        self.art = {}
        self.info = {}
        self.props = {}
        self.mime = ""
        self.content_lookup = None
        self.icon = ""

    def setLabel2(self, value):
        self.label2 = value

    def setIconImage(self, path):
        self.icon = path

    def setArt(self, art):
        self.art = art

    def setProperty(self, key, value):
        self.props[key] = value

    def setInfo(self, kind, info):
        self.info[kind] = info

    def setMimeType(self, mime):
        self.mime = mime

    def setContentLookup(self, value):
        self.content_lookup = value

    def setPath(self, path):
        self.path = path


class FakeDialog(object):
    inputs = []
    selects = []
    yesnos = []

    def __init__(self, *args, **kwargs):
        pass

    def input(self, heading, defaultt="", type=0, option=0, autoclose=0):
        if FakeDialog.inputs:
            return FakeDialog.inputs.pop(0)
        return ""

    def select(self, heading, options, **kwargs):
        if FakeDialog.selects:
            return FakeDialog.selects.pop(0)
        return 0

    def yesno(self, heading, message):
        if FakeDialog.yesnos:
            return FakeDialog.yesnos.pop(0)
        return False

    def ok(self, heading, message):
        return True

    def notification(self, heading, message, icon="", time=3000, sound=True):
        return True


class FakeAddon(object):
    def __init__(self):
        self.profile = None

    def getAddonInfo(self, key):
        if key == "id":
            return "plugin.video.berkiptv"
        if key == "path":
            return ADDON_DIR
        if key == "profile":
            return self.profile
        if key == "name":
            return "Berk IPTV"
        return ""

    def getSetting(self, key):
        return ""

    def setSetting(self, key, value):
        pass


def build_stubs(profile_dir):
    xbmc = types.ModuleType("xbmc")
    xbmc.LOGINFO = 1
    xbmc.LOGERROR = 4
    xbmc.logs = []
    xbmc.builtins = []
    xbmc.log = lambda msg, level=1: xbmc.logs.append(msg)
    xbmc.executebuiltin = lambda cmd: xbmc.builtins.append(cmd)
    xbmc.sleep = lambda ms: None
    xbmc.getCondVisibility = lambda cond: False
    xbmc.getInfoLabel = lambda label: ""

    xbmcaddon = types.ModuleType("xbmcaddon")
    fake_addon = FakeAddon()
    fake_addon.profile = profile_dir
    xbmcaddon.Addon = lambda *args, **kwargs: fake_addon

    xbmcgui = types.ModuleType("xbmcgui")
    xbmcgui.ListItem = FakeListItem
    xbmcgui.Dialog = FakeDialog
    xbmcgui.NOTIFICATION_INFO = "info"
    xbmcgui.NOTIFICATION_ERROR = "error"
    xbmcgui.INPUT_ALPHANUM = 0
    xbmcgui.ALPHANUM_HIDE_INPUT = 1
    xbmcgui.NOTIFICATION_INFO = "info"

    xbmcplugin = types.ModuleType("xbmcplugin")
    xbmcplugin.state = {"items": [], "resolved": None, "content": "", "category": ""}
    xbmcplugin.reset = lambda: xbmcplugin.state.update(
        {"items": [], "resolved": None, "content": "", "category": ""})
    xbmcplugin.addDirectoryItem = lambda handle, url, li, isFolder=False: (
        xbmcplugin.state["items"].append({"url": url, "li": li, "folder": isFolder}) or True)
    xbmcplugin.setContent = lambda handle, content: xbmcplugin.state.update({"content": content})
    xbmcplugin.setPluginCategory = lambda handle, cat: xbmcplugin.state.update({"category": cat})
    xbmcplugin.endOfDirectory = lambda handle, succeeded=True, cacheToDisc=True: True
    xbmcplugin.setResolvedUrl = lambda handle, success, li: xbmcplugin.state.update(
        {"resolved": {"success": success, "li": li}})

    xbmcvfs = types.ModuleType("xbmcvfs")
    xbmcvfs.translatePath = lambda path: path
    xbmcvfs.File = None

    return xbmc, xbmcaddon, xbmcgui, xbmcplugin, xbmcvfs


class AddonSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="berkiptv-test-")
        cls.profile = os.path.join(cls.tmp, "profile")
        os.makedirs(cls.profile, exist_ok=True)
        cls.m3u_path = os.path.join(cls.tmp, "sample.m3u")
        with open(cls.m3u_path, "w", encoding="utf-8") as f:
            f.write(SAMPLE)
        cls.stubs = build_stubs(cls.profile)
        for name, mod in zip(("xbmc", "xbmcaddon", "xbmcgui", "xbmcplugin", "xbmcvfs"), cls.stubs):
            sys.modules[name] = mod
        if ADDON_DIR not in sys.path:
            sys.path.insert(0, ADDON_DIR)
        sys.argv = ["plugin://plugin.video.berkiptv/", "1", ""]
        import importlib
        cls.addon = importlib.import_module("default")
        cls.core = importlib.import_module("core")
        cls.xbmc = cls.stubs[0]
        cls.xbmcgui = cls.stubs[2]
        cls.xbmcplugin = cls.stubs[3]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        FakeDialog.inputs = []
        FakeDialog.selects = []
        FakeDialog.yesnos = []
        self.xbmc.builtins = []
        self.xbmcplugin.reset()
        for path in (self.addon.SOURCES_PATH, self.addon.STATE_PATH):
            try:
                os.remove(path)
            except OSError:
                pass
        try:
            shutil.rmtree(self.addon.CACHE_DIR)
        except OSError:
            pass

    def test_01_menu_empty(self):
        self.addon.menu()
        labels = [it["li"].label for it in self.xbmcplugin.state["items"]]
        self.assertIn("T\u00fcm Kanallar", labels)
        self.assertIn("Gruplar", labels)
        self.assertIn("Yeni Kaynak Ekle", labels)
        self.assertIn("Yard\u0131m / \u0130lk Kaynak", labels)
        self.assertEqual(self.xbmcplugin.state["content"], "files")

    def test_02_add_source_and_list(self):
        FakeDialog.inputs = [self.m3u_path, "Test Kaynak", "", ""]
        self.addon.do_source_add()
        sources = self.core.sources_load(self.addon.SOURCES_PATH)
        self.assertEqual(len(sources), 1)
        updates = [b for b in self.xbmc.builtins if b.startswith("Container.Update")]
        self.assertTrue(any('plugin://plugin.video.berkiptv/"' in u for u in updates))
        self.assertEqual(sources[0]["id"], "test_kaynak")
        self.assertEqual(sources[0]["ad"], "Test Kaynak")
        self.assertTrue(os.path.isfile(self.addon.cache_path("test_kaynak")))
        self.xbmcplugin.reset()
        self.addon.do_channels(src="test_kaynak")
        self.assertEqual(len(self.xbmcplugin.state["items"]), 2)
        first = self.xbmcplugin.state["items"][0]
        self.assertEqual(first["li"].label, "Alpha TV")
        self.assertTrue(first["folder"] is False)
        self.assertIn("mode=play", first["url"])
        self.assertTrue(first["li"].icon.endswith("a.png"))

    def test_03_groups_search_favorites_and_play(self):
        FakeDialog.inputs = [self.m3u_path, "Test Kaynak", "", ""]
        self.addon.do_source_add()
        self.xbmcplugin.reset()
        self.addon.do_groups()
        labels = [it["li"].label for it in self.xbmcplugin.state["items"]]
        self.assertEqual(labels, ["Haber (1)", "Spor (1)"])
        self.xbmcplugin.reset()
        self.addon.do_channels(group="Spor")
        self.assertEqual([it["li"].label for it in self.xbmcplugin.state["items"]], ["Beta TV"])
        FakeDialog.inputs = ["alpha"]
        self.xbmcplugin.reset()
        self.addon.do_search()
        updates = [b for b in self.xbmc.builtins if b.startswith("Container.Update")]
        self.assertTrue(updates)
        self.assertIn("mode=channels", updates[-1])
        self.assertIn("q=alpha", updates[-1])
        self.xbmcplugin.reset()
        self.addon.do_channels(query="alpha")
        self.assertEqual([it["li"].label for it in self.xbmcplugin.state["items"]], ["Alpha TV"])

        channels = self.core.parse_m3u(SAMPLE, "test_kaynak")
        kid = channels[0]["id"]
        self.xbmcplugin.reset()
        self.addon.do_play(kid, "test_kaynak")
        resolved = self.xbmcplugin.state["resolved"]
        self.assertIsNotNone(resolved)
        self.assertTrue(resolved["success"])
        li = resolved["li"]
        self.assertIn("TestAgent%2F1.0", li.path)
        self.assertEqual(li.mime, "application/vnd.apple.mpegurl")
        state = self.core.state_load(self.addon.STATE_PATH)
        self.assertEqual(state["son"][0], kid)

        # favori toggle ve favoriler listesi
        self.addon.do_fav_toggle(kid)
        state = self.core.state_load(self.addon.STATE_PATH)
        self.assertIn(kid, state["favoriler"])
        self.xbmcplugin.reset()
        self.addon.do_channels(liste="favori")
        items = self.xbmcplugin.state["items"]
        self.assertEqual(len(items), 1)
        self.assertTrue(items[0]["li"].label.startswith("\u2605 "))

    def test_04_source_manage_actions(self):
        FakeDialog.inputs = [self.m3u_path, "Test Kaynak", "", ""]
        self.addon.do_source_add()
        self.xbmcplugin.reset()
        self.addon.do_source_manage()
        labels = [it["li"].label for it in self.xbmcplugin.state["items"]]
        self.assertIn("T\u00fcm Kaynaklar\u0131 Yenile", labels)
        self.assertIn("Test Kaynak", labels)
        # duzenle: ad degistir
        FakeDialog.selects = [1]
        FakeDialog.inputs = [self.m3u_path, "Yeni Ad", "", ""]
        self.xbmcplugin.reset()
        self.addon.do_source_action("test_kaynak")
        sources = self.core.sources_load(self.addon.SOURCES_PATH)
        self.assertEqual(sources[0]["ad"], "Yeni Ad")
        # sil
        FakeDialog.selects = [2]
        FakeDialog.yesnos = [True]
        self.xbmcplugin.reset()
        self.addon.do_source_action("test_kaynak")
        self.assertEqual(self.core.sources_load(self.addon.SOURCES_PATH), [])
        self.assertFalse(os.path.isfile(self.addon.cache_path("test_kaynak")))


if __name__ == "__main__":
    unittest.main()
