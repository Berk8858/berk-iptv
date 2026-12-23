# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
"""Berk IPTV - Kodi'den bagimsiz saf yardimci fonksiyonlar (Python 3)."""
import base64
import hashlib
import json
import os
import re
import unicodedata
import urllib.parse

ATTR_RE = re.compile(r'([A-Za-z0-9_-]+)\s*=\s*(?:"([^"]*)"|([^\s,]+))')


def tr_lower(text):
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    return text.replace("\u0130", "i").replace("I", "\u0131").lower()


def normalize_ascii(text):
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("\u0131", "i").replace("\u0130", "I")
    return text


def _find_unquoted_comma(text):
    in_quote = False
    for i, ch in enumerate(text):
        if ch == '"':
            in_quote = not in_quote
        elif ch == "," and not in_quote:
            return i
    return -1


def parse_extinf(line):
    if line.startswith("#EXTINF:"):
        body = line[len("#EXTINF:"):]
    else:
        body = line
    pos = _find_unquoted_comma(body)
    if pos >= 0:
        attr_text = body[:pos]
        title = body[pos + 1:].strip()
    else:
        attr_text = body
        title = ""
    attrs = {}
    for m in ATTR_RE.finditer(attr_text):
        key = m.group(1).lower()
        if m.group(2) is not None:
            val = m.group(2)
        else:
            val = m.group(3) or ""
        attrs[key] = val.strip()
    return attrs, title


def resolve_logo(logo, source_url=""):
    logo = (logo or "").strip()
    if not logo:
        return ""
    if logo.startswith("//"):
        return "https:" + logo
    if logo.startswith(("http://", "https://", "data:", "image/")):
        return logo
    if source_url and source_url.startswith(("http://", "https://")):
        try:
            return urllib.parse.urljoin(source_url, logo)
        except Exception:
            return logo
    return logo


def channel_id(source_id, name, group="", tvg_id="", occurrence=0):
    raw = "%s|%s|%s|%s|%d" % (source_id, name, group, tvg_id, int(occurrence))
    return hashlib.sha1(raw.encode("utf-8", "replace")).hexdigest()[:16]


def parse_m3u(text, source_id, source_url=""):
    """M3U/M3U8 metnini kanal sozlukleri listesine cevirir."""
    if not text:
        return []
    if text.startswith("\ufeff"):
        text = text[1:]
    channels = []
    attrs = {}
    title = ""
    group_extra = ""
    headers = {}
    occurrence = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            attrs, title = parse_extinf(line)
            group_extra = ""
            headers = {}
            continue
        if line.startswith("#EXTGRP:"):
            group_extra = line[len("#EXTGRP:"):].strip()
            continue
        if line.startswith("#EXTVLCOPT:"):
            opt = line[len("#EXTVLCOPT:"):]
            if "=" in opt:
                k, v = opt.split("=", 1)
                k = k.strip().lower()
                v = v.strip()
                if k in ("http-user-agent", "http-referrer") and v:
                    headers["User-Agent" if k == "http-user-agent" else "Referer"] = v
            continue
        if line.startswith("#"):
            continue
        if not attrs and not title:
            continue
        url = line
        name = (title or attrs.get("tvg-name") or attrs.get("name") or "").strip()
        if not name:
            name = "Kanal %d" % (len(channels) + 1)
        group = (attrs.get("group-title") or group_extra or "").strip()
        tvg_id = (attrs.get("tvg-id") or attrs.get("channel-id") or "").strip()
        no = (attrs.get("tvg-chno") or attrs.get("channel-number") or "").strip()
        lang = (attrs.get("tvg-language") or "").strip()
        country = (attrs.get("tvg-country") or "").strip()
        desc = (attrs.get("tvg-desc") or attrs.get("description") or "").strip()
        logo = resolve_logo(attrs.get("tvg-logo") or attrs.get("logo") or "", source_url)
        key = (name, group, tvg_id)
        occ = occurrence.get(key, 0)
        occurrence[key] = occ + 1
        kid = channel_id(source_id, name, group, tvg_id, occ)
        info_parts = []
        if group:
            info_parts.append(group)
        if no:
            info_parts.append("#" + no)
        if lang:
            info_parts.append(lang)
        elif country:
            info_parts.append(country)
        if desc:
            info_parts.append(desc)
        channels.append({
            "id": kid,
            "ad": name,
            "url": url,
            "logo": logo,
            "grup": group,
            "no": no,
            "dil": lang,
            "ulke": country,
            "tvg_id": tvg_id,
            "aciklama": desc,
            "bilgi": " \u00b7 ".join(info_parts),
            "headers": dict(headers),
            "kaynak": source_id,
        })
        attrs = {}
        title = ""
        group_extra = ""
        headers = {}
    return channels


def group_counts(channels):
    counts = {}
    for ch in channels:
        g = (ch.get("grup") or "").strip() or "Di\u011fer"
        counts[g] = counts.get(g, 0) + 1
    return [{"grup": g, "adet": counts[g]} for g in sorted(counts, key=tr_lower)]


def filter_channels(channels, group="", query=""):
    result = channels
    if group:
        result = [c for c in result if ((c.get("grup") or "").strip() or "Di\u011fer") == group]
    if query:
        q = tr_lower(query.strip())
        if q:
            result = [c for c in result if q in tr_lower(c.get("ad") or "")
                      or q in tr_lower(c.get("bilgi") or "")
                      or q in tr_lower(c.get("grup") or "")]
    return result


def encode_headers(headers):
    parts = []
    for key in sorted(headers.keys(), key=lambda x: str(x).lower()):
        val = headers[key]
        if val is None:
            continue
        if isinstance(key, bytes):
            key = key.decode("utf-8", "replace")
        if isinstance(val, bytes):
            val = val.decode("utf-8", "replace")
        parts.append("%s=%s" % (urllib.parse.quote(str(key), safe=""),
                                urllib.parse.quote(str(val), safe="")))
    return "&".join(parts)


def append_headers(url, headers):
    if not url or not headers:
        return url
    enc = encode_headers(headers)
    if not enc:
        return url
    sep = "&" if "|" in url else "|"
    return url + sep + enc


def basic_auth_header(username, password):
    if not username:
        return ""
    raw = ("%s:%s" % (username, password or "")).encode("utf-8")
    return "Basic " + base64.b64encode(raw).decode("ascii")


def host_of(url):
    try:
        return (urllib.parse.urlparse(url).hostname or "").lower()
    except Exception:
        return ""


def same_host(url1, url2):
    h1 = host_of(url1)
    h2 = host_of(url2)
    return bool(h1 and h2 and h1 == h2)


def make_source_id(name, url, existing_ids=None):
    existing_ids = set(existing_ids or [])
    base = normalize_ascii(name or "").lower()
    base = re.sub(r"[^a-z0-9_-]+", "_", base).strip("_")
    if not base:
        try:
            host = host_of(url).replace(".", "_")
        except Exception:
            host = ""
        base = host or "kaynak"
    if not base:
        base = "kaynak"
    base = base[:32]
    if base not in existing_ids:
        return base
    n = 2
    while "%s_%d" % (base, n) in existing_ids:
        n += 1
    return "%s_%d" % (base, n)


def validate_source_url(url):
    url = (url or "").strip()
    if not url:
        return "Adres bo\u015f olamaz."
    if len(url) > 2000:
        return "Adres \u00e7ok uzun."
    if not (url.startswith("http://") or url.startswith("https://")
            or url.startswith("file://") or url.startswith("/")
            or url.startswith("special://") or url.startswith("smb://")
            or url.startswith("nfs://") or re.match(r"^[A-Za-z]:[\\/]", url)):
        return "Adres http://, https:// veya yerel dosya yolu olmal\u0131."
    return ""


def normalize_source_url(url):
    """Adresi temizler; protokol verilmemisse http:// ekler (ör. ornek.com/tv.m3u)."""
    url = (url or "").strip()
    if not url:
        return ""
    if (re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", url) or url.startswith("/")
            or re.match(r"^[A-Za-z]:[\\/]", url)):
        return url
    return "http://" + url


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data, private=False):
    folder = os.path.dirname(path)
    if folder:
        try:
            os.makedirs(folder, exist_ok=True)
        except Exception:
            pass
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    if private:
        try:
            os.chmod(tmp, 0o600)
        except Exception:
            pass
    os.replace(tmp, path)


def sources_load(path):
    data = load_json(path, [])
    if not isinstance(data, list):
        return []
    result = []
    for item in data:
        if isinstance(item, dict) and item.get("id") and item.get("url"):
            result.append(item)
    return result


def sources_save(path, sources):
    save_json(path, sources, private=True)


def state_load(path):
    data = load_json(path, {})
    if not isinstance(data, dict):
        data = {}
    fav = [str(x) for x in (data.get("favoriler") or []) if x]
    son = [str(x) for x in (data.get("son") or []) if x]
    return {"favoriler": fav, "son": son}


def state_save(path, state):
    save_json(path, {
        "favoriler": [str(x) for x in (state.get("favoriler") or []) if x],
        "son": [str(x) for x in (state.get("son") or []) if x],
    }, private=True)


def state_recent_add(state, kid, limit=12):
    if not kid:
        return state
    son = [kid] + [x for x in (state.get("son") or []) if x != kid]
    state["son"] = son[:limit]
    return state


def state_favorite_toggle(state, kid):
    if not kid:
        return None
    fav = list(state.get("favoriler") or [])
    if kid in fav:
        state["favoriler"] = [x for x in fav if x != kid]
        return False
    fav.append(kid)
    state["favoriler"] = fav
    return True


# ---------------------------------------------------------------------------
# Kanal gecisi (playlist) ve Spektrum paneli yardimcilari
# ---------------------------------------------------------------------------
def playlist_ids_match(mevcut, beklenen):
    """Playlist'teki kanal kimlikleri sirasi beklenen listeyle ayni mi?"""
    return [str(x or "") for x in (mevcut or [])] == [str(x or "") for x in (beklenen or [])]


def parse_channel_id_from_url(path):
    """plugin://.../?mode=play&id=... adresinden kanal kimligini cikarir."""
    try:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(path or "").query)
        return (q.get("id") or [""])[0]
    except Exception:
        return ""


def format_sayi(deger, basamak=2):
    """Türkçe ondalık virgüllü sayı metni (ör. 12,34)."""
    try:
        return ("%.*f" % (basamak, float(deger))).replace(".", ",")
    except Exception:
        return "0,00"


def spektrum_png(gecmis, olcek, gen=630, yuk=315):
    """Bant genisligi gecmisi (Mbps listesi) icin PNG baytlarini uretir (saf Python)."""
    import struct
    import zlib

    arka = bytes((9, 16, 28))
    izgara = bytes((20, 42, 64))
    cizgi = bytes((40, 78, 110))
    bar_say = 40
    sol = 15
    bar_g = 12
    bosluk = 3
    alt = 8
    ust = 14
    max_h = max(10, yuk - alt - ust)
    satirlar = [bytearray(arka * gen) for _ in range(yuk)]
    for oran in (0.25, 0.5, 0.75):
        yy = yuk - alt - int(max_h * oran)
        if 0 <= yy < yuk:
            satirlar[yy][sol * 3:(gen - sol) * 3] = izgara * (gen - 2 * sol)
    for yy in (yuk - alt, yuk - alt + 1):
        if 0 <= yy < yuk:
            satirlar[yy][sol * 3:(gen - sol) * 3] = cizgi * (gen - 2 * sol)
    stops = [(0.0, (0, 160, 230)), (0.5, (0, 215, 170)),
             (0.8, (245, 205, 70)), (1.0, (255, 100, 90))]
    palet = []
    for k in range(max_h + 1):
        t = k / float(max_h) if max_h else 0.0
        renk = stops[-1][1]
        for j in range(len(stops) - 1):
            a = stops[j]
            b = stops[j + 1]
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
                renk = tuple(int(a[1][i] + (b[1][i] - a[1][i]) * u) for i in range(3))
                break
        palet.append(bytes(renk) * bar_g)
    gecmis = list(gecmis or [])[-bar_say:]
    n = len(gecmis)
    offset = bar_say - n
    for i in range(bar_say):
        x_bolge = sol + i * (bar_g + bosluk)
        deger = gecmis[i - offset] if i >= offset else 0.0
        if deger <= 0 or olcek <= 0:
            continue
        h = int(round(deger / float(olcek) * max_h))
        h = max(2, min(max_h, h))
        x1 = x_bolge * 3
        x2 = (x_bolge + bar_g) * 3
        for k in range(h):
            yy = yuk - alt - 1 - k
            if yy < 0:
                break
            satirlar[yy][x1:x2] = palet[min(max_h, k)]
    raw = b"".join(b"\x00" + bytes(r) for r in satirlar)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", gen, yuk, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6))
            + chunk(b"IEND", b""))
