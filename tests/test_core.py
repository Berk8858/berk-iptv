# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
"""Berk IPTV - saf yardimci fonksiyon testleri (unittest)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plugin.video.berkiptv"))
import core  # noqa: E402


SAMPLE_M3U = """\ufeff#EXTM3U
#EXTINF:-1 tvg-id="ch1" tvg-name="Alpha TV" tvg-logo="logo/alpha.png" tvg-chno="1" tvg-language="Turkish" group-title="News, World" tvg-desc="Morning show",Alpha TV
https://example.com/alpha/index.m3u8
#EXTVLCOPT:http-user-agent=SpecialAgent/1.0
#EXTVLCOPT:http-referrer=https://ref.example.com/
#EXTINF:-1 tvg-name="Beta" group-title="Music",Beta, The Channel
#EXTVLCOPT:http-user-agent=SpecialAgent/1.0
#EXTVLCOPT:http-referrer=https://ref.example.com/
https://example.com/beta.m3u8
#EXTINF:-1 tvg-name="Gamma" tvg-chno="3",Gamma TV
#EXTGRP:Local
http://example.com/gamma.ts
#EXTINF:-1 tvg-name="Alpha TV" tvg-logo="https://cdn.example.com/a.png" group-title="News, World",Alpha TV
https://example.com/alpha-backup/index.m3u8
#EXTINF:-1 tvg-name="Alpha TV",Alpha TV
https://example.com/alpha-third.m3u8
#EXTINF:-1 tvg-name="NoUrl",Skipped
#YORUM: satir atla
"""


class CoreTest(unittest.TestCase):
    def test_parse_extinf_quotes(self):
        attrs, title = core.parse_extinf(
            '#EXTINF:-1 tvg-name="A, B" group-title="News, World" tvg-chno=7,My Channel')
        self.assertEqual(title, "My Channel")
        self.assertEqual(attrs["tvg-name"], "A, B")
        self.assertEqual(attrs["group-title"], "News, World")
        self.assertEqual(attrs["tvg-chno"], "7")

    def test_parse_m3u_and_resolution(self):
        chans = core.parse_m3u(SAMPLE_M3U, "src1", "https://example.com/playlist/list.m3u")
        # son URL'siz satir atlanir
        self.assertEqual(len(chans), 5)
        self.assertEqual(chans[0]["ad"], "Alpha TV")
        self.assertEqual(chans[0]["grup"], "News, World")
        self.assertEqual(chans[0]["logo"], "https://example.com/playlist/logo/alpha.png")
        self.assertEqual(chans[0]["bilgi"], "News, World \u00b7 #1 \u00b7 Turkish \u00b7 Morning show")
        self.assertEqual(chans[1]["ad"], "Beta, The Channel")
        self.assertEqual(chans[1]["grup"], "Music")
        self.assertEqual(chans[1]["headers"]["User-Agent"], "SpecialAgent/1.0")
        self.assertEqual(chans[1]["headers"]["Referer"], "https://ref.example.com/")
        self.assertEqual(chans[2]["grup"], "Local")
        self.assertEqual(chans[3]["logo"], "https://cdn.example.com/a.png")

    def test_channel_id_stable_and_unique(self):
        a = core.channel_id("src1", "Alpha TV", "News, World", "ch1", 0)
        b = core.channel_id("src1", "Alpha TV", "News, World", "ch1", 0)
        c = core.channel_id("src1", "Alpha TV", "News, World", "ch1", 1)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        # URL degisince kimlik degismez (isim/grup/tvg-id sabit)
        self.assertEqual(len(a), 16)
        chans = core.parse_m3u(SAMPLE_M3U, "src1")
        self.assertEqual(chans[0]["id"], a)
        self.assertEqual(chans[3]["ad"], "Alpha TV")
        self.assertNotEqual(chans[0]["id"], chans[3]["id"])

    def test_groups_and_filters(self):
        chans = core.parse_m3u(SAMPLE_M3U, "src1")
        groups = core.group_counts(chans)
        self.assertEqual(groups, [{"grup": "Di\u011fer", "adet": 1},
                                  {"grup": "Local", "adet": 1},
                                  {"grup": "Music", "adet": 1},
                                  {"grup": "News, World", "adet": 2}])
        self.assertEqual(len(core.filter_channels(chans, query="alpha")), 3)
        self.assertEqual(len(core.filter_channels(chans, group="Music")), 1)
        self.assertEqual(len(core.filter_channels(chans, query="gamma")), 1)

    def test_headers(self):
        url = core.append_headers("https://example.com/a.m3u8",
                                  {"User-Agent": "Mozilla/5.0 Test", "Referer": "https://r.test/x?a=1&b=2"})
        self.assertTrue(url.startswith("https://example.com/a.m3u8|"))
        self.assertIn("User-Agent=Mozilla%2F5.0%20Test", url)
        self.assertIn("Referer=https%3A%2F%2Fr.test%2Fx%3Fa%3D1%26b%3D2", url)
        self.assertEqual(core.append_headers("https://x/y", {}), "https://x/y")
        self.assertEqual(core.basic_auth_header("user", "pass"), "Basic dXNlcjpwYXNz")
        self.assertEqual(core.basic_auth_header("", "pass"), "")
        self.assertTrue(core.same_host("https://cdn.example.com/a", "https://cdn.example.com/list.m3u"))
        self.assertFalse(core.same_host("https://other.com/a", "https://cdn.example.com/list.m3u"))

    def test_state(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "state.json")
            st = core.state_load(path)
            self.assertEqual(st, {"favoriler": [], "son": []})
            self.assertTrue(core.state_favorite_toggle(st, "a"))
            self.assertTrue(core.state_favorite_toggle(st, "b"))
            self.assertFalse(core.state_favorite_toggle(st, "a"))
            self.assertEqual(st["favoriler"], ["b"])
            core.state_save(path, st)
            self.assertEqual(core.state_load(path)["favoriler"], ["b"])
            for i in range(15):
                core.state_recent_add(st, "k%d" % i)
            self.assertEqual(len(st["son"]), 12)
            self.assertEqual(st["son"][0], "k14")
            core.state_recent_add(st, "k5")
            self.assertEqual(st["son"][0], "k5")
            self.assertEqual(len([x for x in st["son"] if x == "k5"]), 1)

    def test_sources(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sources.json")
            srcs = [{"id": "a", "ad": "A", "url": "https://example.com/a.m3u"}]
            core.sources_save(path, srcs)
            self.assertEqual(core.sources_load(path), srcs)
            self.assertNotEqual(core.make_source_id("A", "https://x", ["a"]), "a")
            self.assertEqual(core.validate_source_url("https://example.com/a.m3u"), "")
            self.assertEqual(core.validate_source_url("C:\\playlist\\tv.m3u"), "")
            self.assertNotEqual(core.validate_source_url("ftp://x"), "")
            self.assertNotEqual(core.validate_source_url(""), "")
            self.assertEqual(core.normalize_source_url("example.com/tv.m3u"),
                             "http://example.com/tv.m3u")
            self.assertEqual(core.normalize_source_url("  https://a.b/c.m3u "),
                             "https://a.b/c.m3u")
            self.assertEqual(core.normalize_source_url("localhost:19000/tv.m3u"),
                             "http://localhost:19000/tv.m3u")
            self.assertEqual(core.normalize_source_url("special://profile/tv.m3u"),
                             "special://profile/tv.m3u")
            self.assertEqual(core.normalize_source_url("C:\\tv.m3u"), "C:\\tv.m3u")
            self.assertEqual(core.normalize_source_url(""), "")

    def test_logo_and_misc(self):
        self.assertEqual(core.resolve_logo("//cdn.example.com/x.png"), "https://cdn.example.com/x.png")
        self.assertEqual(core.resolve_logo("/img/x.png", "https://example.com/a/b.m3u"),
                         "https://example.com/img/x.png")
        self.assertEqual(core.tr_lower("\u0130STANBUL I\u011fd\u0131r"), "istanbul \u0131\u011fd\u0131r")

    def test_categories_and_countries(self):
        self.assertEqual(core.kategoriler("Entertainment;Family;General"),
                         ["Entertainment", "Family", "General"])
        self.assertEqual(core.kategori_ad("News"), "Haber")
        self.assertEqual(core.kategori_goster("Movies;Religious"), "Sinema; Dini")
        self.assertEqual(core.kategori_ad("BilinmeyenTur"), "BilinmeyenTur")
        self.assertEqual(core.ulke_kodu({"tvg_id": "00sReplay.us@SD", "ulke": ""}), "us")
        self.assertEqual(core.ulke_kodu({"tvg_id": "x.tr@HD", "ulke": "TR"}), "tr")
        self.assertEqual(core.ulke_kodu({"tvg_id": "abc", "ulke": "Almanya"}), "de")
        self.assertEqual(core.ulke_ad("tr"), "Türkiye")
        self.assertEqual(core.ulke_ad(""), "Ülkesi belirtilmemiş")
        chans = [
            {"ad": "A", "grup": "News;General", "tvg_id": "a.us@HD", "ulke": "", "bilgi": ""},
            {"ad": "B", "grup": "Sports", "tvg_id": "b.tr@HD", "ulke": "", "bilgi": ""},
            {"ad": "C", "grup": "News", "tvg_id": "c.de@SD", "ulke": "", "bilgi": ""},
            {"ad": "D", "grup": "", "tvg_id": "d", "ulke": "", "bilgi": ""},
        ]
        kats = {k["tur"]: k["adet"] for k in core.kategori_counts(chans)}
        self.assertEqual(kats["News"], 2)
        self.assertEqual(kats["General"], 1)
        self.assertEqual(kats["Undefined"], 1)
        ulk = {u["kod"]: u["adet"] for u in core.ulke_counts(chans)}
        self.assertEqual(ulk["us"], 1)
        self.assertEqual(ulk["tr"], 1)
        self.assertEqual(ulk[""], 1)
        self.assertEqual([c["ad"] for c in core.filter_channels(chans, country="us")], ["A"])
        self.assertEqual([c["ad"] for c in core.filter_channels(chans, country="yok")], ["D"])
        self.assertEqual({c["ad"] for c in core.filter_channels(chans, category="News")}, {"A", "C"})
        self.assertEqual({c["ad"] for c in core.filter_channels(chans, query="haber")}, {"A", "C"})
        self.assertEqual([c["ad"] for c in core.filter_channels(chans, query="türkiye")], ["B"])

    def test_playlist_and_spectrum_helpers(self):
        self.assertTrue(core.playlist_ids_match(["a", "b"], ["a", "b"]))
        self.assertFalse(core.playlist_ids_match(["a"], ["a", "b"]))
        self.assertFalse(core.playlist_ids_match(["a", "b"], ["b", "a"]))
        self.assertEqual(core.parse_channel_id_from_url(
            "plugin://plugin.video.berkiptv/?mode=play&id=abc123&src=ornek"), "abc123")
        self.assertEqual(core.parse_channel_id_from_url("plugin://plugin.video.berkiptv/"), "")
        self.assertEqual(core.parse_channel_id_from_url(""), "")
        self.assertEqual(core.format_sayi(12.3456, 2), "12,35")
        self.assertEqual(core.format_sayi(None), "0,00")
        png = core.spektrum_png([0.0, 1.5, 4.2, 2.0], 5.0)
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertIn(b"IHDR", png[:40])
        self.assertEqual(int.from_bytes(png[16:20], "big"), 630)
        self.assertEqual(int.from_bytes(png[20:24], "big"), 315)
        # bos gecmis / sifir olcekle de gecerli PNG uretir
        png2 = core.spektrum_png([], 0)
        self.assertTrue(png2.startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
