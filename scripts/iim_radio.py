#!/usr/bin/env python3
"""iim_radio.py -- add a featured artist's track to the IIM Radio Spotify playlist.

Every featured submission also lands on "Indie Music India Radio"
(playlist 6O93d2mQY8MpPOK6hJlMru), which the site player and our emails
promote as the running playlist of the artists we feature.

Writes need a USER token (client-credentials can't modify playlists). The
refresh token comes from SPOTIFY_IIM_REFRESH_TOKEN (GitHub Actions secret) or,
locally, ~/.spotify-iim/token.json. Client id/secret come from the dedicated
"IIM Radio" app (SPOTIFY_IIM_CLIENT_ID / SPOTIFY_IIM_CLIENT_SECRET, or
~/.spotify-iim/app.json), so the daily pipeline's Spotify traffic can't
rate-limit playlist writes. Falls back to SPOTIFY_CLIENT_ID / SECRET.
New app or lost token: python scripts/iim_radio_auth.py

API gotchas (see project memory): artist top-tracks 403s on this app tier, so
an artist link resolves to the first track of their latest release; playlist
writes/reads use /items, not /tracks.

CLI:  python scripts/iim_radio.py <spotify url> [<spotify url> ...]
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import time
import urllib.request
from base64 import b64encode
from pathlib import Path

PLAYLIST_ID = "6O93d2mQY8MpPOK6hJlMru"
PLAYLIST_URL = f"https://open.spotify.com/playlist/{PLAYLIST_ID}"
LOCAL_TOKEN = Path.home() / ".spotify-iim" / "token.json"
LOCAL_ENV = Path.home() / "Downloads" / "music_db" / ".env"
LOCAL_APP = Path.home() / ".spotify-iim" / "app.json"

_token = None
_playlist_uris = None
_rate_limited_until = 0


def _env(key):
    val = os.environ.get(key)
    if val:
        return val
    if LOCAL_ENV.exists():
        for line in LOCAL_ENV.read_text().splitlines():
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def _app_creds():
    cid, secret = os.environ.get("SPOTIFY_IIM_CLIENT_ID"), os.environ.get("SPOTIFY_IIM_CLIENT_SECRET")
    if not (cid and secret) and LOCAL_APP.exists():
        app = json.loads(LOCAL_APP.read_text())
        cid, secret = app.get("client_id"), app.get("client_secret")
    if cid and secret:
        return cid, secret
    return _env("SPOTIFY_CLIENT_ID"), _env("SPOTIFY_CLIENT_SECRET")


def _refresh_token():
    rt = os.environ.get("SPOTIFY_IIM_REFRESH_TOKEN")
    if not rt and LOCAL_TOKEN.exists():
        rt = json.loads(LOCAL_TOKEN.read_text()).get("refresh_token")
    return rt


def _user_token():
    global _token
    if _token:
        return _token
    cid, secret, rt = _app_creds() + (_refresh_token(),)
    if not (cid and secret and rt):
        return None
    creds = b64encode(f"{cid}:{secret}".encode()).decode()
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=urllib.parse.urlencode({"grant_type": "refresh_token", "refresh_token": rt}).encode(),
        headers={"Authorization": f"Basic {creds}", "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        d = json.loads(r.read())
    _token = d["access_token"]
    if LOCAL_TOKEN.exists():
        saved = json.loads(LOCAL_TOKEN.read_text())
        saved["access_token"] = _token
        if d.get("refresh_token"):
            saved["refresh_token"] = d["refresh_token"]
        LOCAL_TOKEN.write_text(json.dumps(saved))
    return _token


def _api(path, method="GET", body=None):
    """Call the Web API. Waits out short 429s; a long one (Spotify can ban for
    ~45 min after a burst) is raised once and then short-circuits every later
    call, so a batch fails fast instead of hammering and extending the ban."""
    global _rate_limited_until
    for _ in range(3):
        if time.time() < _rate_limited_until:
            raise RuntimeError(f"Spotify rate limit, retry after {int(_rate_limited_until - time.time())}s")
        req = urllib.request.Request(
            "https://api.spotify.com/v1" + path,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Authorization": f"Bearer {_user_token()}", "Content-Type": "application/json"},
            method=method,
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                raw = r.read()
            time.sleep(0.3)  # stay well under the burst limit
            return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            wait = int(e.headers.get("Retry-After") or 5)
            if wait > 30:
                _rate_limited_until = time.time() + wait
                continue
            time.sleep(wait + 1)
    raise RuntimeError("Spotify rate limit, gave up after retries")


def spotify_ref(url):
    m = re.search(r"open\.spotify\.com/(?:intl-[a-z]+/)?(artist|track|album)/([A-Za-z0-9]+)", url or "")
    return (m.group(1), m.group(2)) if m else (None, None)


def resolve_track(kind, sid, hint=""):
    """Return (track_uri, label, artist_ids) for a Spotify artist/album/track id."""
    if kind == "track":
        t = _api(f"/tracks/{sid}")
        return t["uri"], f"{t['name']} by {', '.join(a['name'] for a in t['artists'])}", {a["id"] for a in t["artists"]}
    if kind == "album":
        album_id = sid
    else:
        # Spotify caps this endpoint at limit=10; fetch singles and albums
        # separately so a busy discography can't hide the newest release.
        albums = (_api(f"/artists/{sid}/albums?include_groups=single&limit=10")["items"]
                  + _api(f"/artists/{sid}/albums?include_groups=album&limit=10")["items"])
        if not albums:
            return None, None, set()
        albums.sort(key=lambda a: a.get("release_date", ""), reverse=True)
        album_id = albums[0]["id"]
        # Prefer the release the artist named in their submission (e.g. the bio
        # says "Aatishbaaziyan ..."), not just their newest one.
        hint_low = (hint or "").lower()
        for a in albums:
            name = a.get("name", "").lower().split(" (")[0].strip()
            if len(name) >= 4 and name in hint_low:
                album_id = a["id"]
                break
    tracks = _api(f"/albums/{album_id}/tracks?limit=1")["items"]
    if not tracks:
        return None, None, set()
    t = tracks[0]
    return t["uri"], f"{t['name']} by {', '.join(a['name'] for a in t['artists'])}", {a["id"] for a in t["artists"]}


def playlist_contents():
    """Set of track URIs and set of artist ids already on the playlist."""
    global _playlist_uris
    if _playlist_uris is not None:
        return _playlist_uris
    uris, artists, offset = set(), set(), 0
    while True:
        page = _api(f"/playlists/{PLAYLIST_ID}/items?limit=100&offset={offset}")
        for it in page.get("items", []):
            tr = it.get("track") or it.get("item") or {}
            if tr.get("uri"):
                uris.add(tr["uri"])
            for a in tr.get("artists", []):
                artists.add(a.get("id"))
        if not page.get("next"):
            break
        offset += 100
    _playlist_uris = (uris, artists)
    return _playlist_uris


def add_to_radio(spotify_url, hint=""):
    """Add one track for this artist/track link. Returns a short status string.

    Skips when the track, or any track by the same artist, is
    already on the playlist. Never raises: a failure here must not block a feature.
    """
    kind, sid = spotify_ref(spotify_url)
    if not sid:
        return "skipped: no Spotify link"
    try:
        if not _user_token():
            return "skipped: no Spotify user token configured"
        uris, artists = playlist_contents()
        if kind == "artist" and sid in artists:
            return "already on IIM Radio"
        uri, label, track_artists = resolve_track(kind, sid, hint)
        if not uri:
            return "skipped: no releases found on Spotify"
        if uri in uris or (kind != "artist" and track_artists & artists):
            return f"already on IIM Radio ({label})"
        _api(f"/playlists/{PLAYLIST_ID}/items", "POST", {"uris": [uri]})
        uris.add(uri)
        artists.update(track_artists)
        return f"added to IIM Radio: {label}"
    except Exception as e:
        return f"IIM Radio add failed: {e}"


if __name__ == "__main__":
    for u in sys.argv[1:]:
        print(u, "->", add_to_radio(u))
