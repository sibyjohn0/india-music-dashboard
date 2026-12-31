#!/usr/bin/env python3
"""iim_radio_playlists.py -- keep the IIM Radio family of Spotify playlists in sync.

Besides the main IIM Radio playlist (one song per featured artist), this keeps:
  * genre and place playlists (IIM Radio: Hip-Hop, Mumbai, International, ...)
    built from the artist cards in artists/index.html, once a group has
    MIN_ARTISTS artists;
  * Fresh 10, the ten newest features, replaced on every run;
  * descriptions on every playlist, including the main one.

Each card's track is resolved once (track/album/artist link -> one track) and
cached in data/iim_radio_tracks.json, so later runs only touch playlist
endpoints for what changed. Spotify's Personal developer tier caps playlist
calls per account per day (see fetch_playlist_insights.py), so this script
reads each playlist once and writes only the difference.

State (playlist ids and urls, used by the site): data/iim_radio_playlists.json

Usage: python3 scripts/iim_radio_playlists.py [--dry-run]
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import iim_radio  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
CARDS = REPO / "artists" / "index.html"
TRACKS = REPO / "data" / "iim_radio_tracks.json"
STATE = REPO / "data" / "iim_radio_playlists.json"
MIN_ARTISTS = 8
FOOTER = "Picked on merit, never paid placements. Submit your music free: indiemusicindia.com/submit"

# key: (playlist name, what's inside, card filter)
GROUPS = {
    "indie-pop": ("IIM Radio: Indie Pop", "Indian indie pop", lambda c: c["genre"] in ("indie-pop", "pop", "indie", "electropop")),
    "hip-hop": ("IIM Radio: Hip-Hop", "Indian independent hip-hop and rap", lambda c: c["genre"] in ("hip-hop", "rap")),
    "rock": ("IIM Radio: Rock & Alt", "Indian indie rock, alt and metal", lambda c: c["genre"] in ("alt-rock", "indie-rock", "metal", "psychedelic-rock", "pop-rock")),
    "fusion": ("IIM Radio: Folk & Fusion", "Indian folk, classical fusion and acoustic", lambda c: c["genre"] in ("folk", "classical-fusion", "hindi-fusion")),
    "electronic": ("IIM Radio: Electronic", "Indian independent electronic music", lambda c: c["genre"] in ("electronic", "drum-bass", "electropop")),
    "r-b-soul": ("IIM Radio: R&B & Soul", "Indian independent R&B and soul", lambda c: c["genre"] == "r-b-soul"),
    "mumbai": ("IIM Radio: Mumbai", "Independent artists from Mumbai", lambda c: c["city"] == "mumbai"),
    "delhi": ("IIM Radio: Delhi NCR", "Independent artists from Delhi NCR", lambda c: c["city"] == "gurgaon"),
    "diaspora": ("IIM Radio: Indian Diaspora", "Indian diaspora artists from around the world", lambda c: c["city"] == "diaspora"),
    "international": ("IIM Radio: International", "Independent artists from outside India we've featured", lambda c: c["city"] == "international"),
}
FRESH = ("fresh-10", "IIM Radio: Fresh 10", "The ten newest independent artists featured on Indie Music India")


def cards():
    s = CARDS.read_text()
    out = []
    for m in re.finditer(r'<article class="city-card[^"]*" id="([a-z0-9-]+)" data-city="([^"]*)" data-genre="([^"]*)"[^>]*>(.*?)</article>', s, re.S):
        cid, city, genre, body = m.groups()
        link = re.search(r'href="(https://open\.spotify\.com/[^"]+)"', body)
        name = re.search(r'<h3 class="chart-name" title="([^"]*)"', body)
        out.append({"id": cid, "city": city, "genre": genre, "spotify": link.group(1) if link else "",
                    "name": name.group(1) if name else cid})
    return out  # newest first, same order as the page


def resolve(cs, dry):
    cache = json.loads(TRACKS.read_text()) if TRACKS.exists() else {}
    for c in cs:
        if c["id"] in cache or not c["spotify"]:
            continue
        kind, sid = iim_radio.spotify_ref(c["spotify"])
        if not sid:
            continue
        try:
            uri, label, _ = iim_radio.resolve_track(kind, sid, c["name"])
        except Exception as e:  # rate limit or missing release: try again next run
            print(f"  could not resolve {c['id']}: {e}")
            continue
        if uri:
            cache[c["id"]] = {"uri": uri, "label": label}
    TRACKS.write_text(json.dumps(cache, indent=1, ensure_ascii=False))  # track lookups don't use the playlist quota
    return cache


def items(pid):
    uris, offset = [], 0
    while True:
        page = iim_radio._api(f"/playlists/{pid}/items?limit=100&offset={offset}&fields=items(item(uri)),next")
        uris += [(it.get("item") or {}).get("uri") for it in page.get("items", [])]
        if not page.get("next"):
            return [u for u in uris if u]
        offset += 100


def describe(what, n):
    return f"{what}. {n} artists featured on Indie Music India, one song each. {FOOTER}"


def sync(key, name, desc, uris, state, dry, replace=False):
    rec = state.get(key)
    if dry:
        print(f"  {name}: {len(uris)} tracks ({'replace' if replace else 'add missing'}){'' if rec else ' [new playlist]'}")
        return
    if not rec:
        p = iim_radio._api("/me/playlists", "POST", {"name": name, "description": desc, "public": True})
        rec = state[key] = {"id": p["id"], "url": p["external_urls"]["spotify"], "name": name, "description": desc}
        have = []
        print(f"  created {name}: {rec['url']}")
    else:
        have = [] if replace else items(rec["id"])
        if rec.get("description") != desc or rec.get("name") != name:
            iim_radio._api(f"/playlists/{rec['id']}", "PUT", {"name": name, "description": desc})
            rec.update(name=name, description=desc)
    if replace:
        iim_radio._api(f"/playlists/{rec['id']}/items", "PUT", {"uris": uris[:100]})
        added = len(uris)
    else:
        missing = [u for u in uris if u not in set(have)]
        for i in range(0, len(missing), 100):
            iim_radio._api(f"/playlists/{rec['id']}/items", "POST", {"uris": missing[i:i + 100]})
        added = len(missing)
    rec["tracks"] = len(uris)
    print(f"  {name}: {added} {'set' if replace else 'added'}, {len(uris)} total")


def main():
    dry = "--dry-run" in sys.argv
    cs = cards()
    cache = resolve(cs, dry)
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    print(f"{len(cs)} artists, {len(cache)} with a resolved track")
    for key, (name, what, keep) in GROUPS.items():
        uris = list(dict.fromkeys(cache[c["id"]]["uri"] for c in cs if keep(c) and c["id"] in cache))
        if len(uris) < MIN_ARTISTS and key not in state:
            print(f"  {name}: {len(uris)} artists, waiting for {MIN_ARTISTS}")
            continue
        sync(key, name, describe(what, len(uris)), uris, state, dry)
    fresh = [cache[c["id"]]["uri"] for c in cs if c["id"] in cache][:10]
    sync(FRESH[0], FRESH[1], f"{FRESH[2]}, updated every week. {FOOTER}", fresh, state, dry, replace=True)
    # Main playlist: description only (iim_radio.add_to_radio owns its tracks).
    main_desc = (f"{len(cs) // 10 * 10}+ independent artists from India and beyond, one song each. "
                 "Curated by Indie Music India (indiemusicindia.com), picked on merit, never paid placements.")
    if not dry and state.get("main", {}).get("description") != main_desc:
        iim_radio._api(f"/playlists/{iim_radio.PLAYLIST_ID}", "PUT", {"description": main_desc})
        state["main"] = {"id": iim_radio.PLAYLIST_ID, "url": iim_radio.PLAYLIST_URL, "name": "IIM Radio", "description": main_desc}
    if not dry:
        STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
