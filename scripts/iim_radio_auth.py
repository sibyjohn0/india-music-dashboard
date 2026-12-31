#!/usr/bin/env python3
"""iim_radio_auth.py -- one-time login that lets iim_radio.py edit the IIM Radio playlist.

Run locally after creating the "IIM Radio" app at developer.spotify.com with the
redirect URI http://127.0.0.1:8888/callback. Reads the app's id/secret from
~/.spotify-iim/app.json ({"client_id": ..., "client_secret": ...}), opens the
Spotify consent page in your browser, catches the redirect on 127.0.0.1:8888,
and saves the refresh token to ~/.spotify-iim/token.json.

Usage: python3 scripts/iim_radio_auth.py
"""
import json
import secrets
import urllib.parse
import urllib.request
import webbrowser
from base64 import b64encode
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

DIR = Path.home() / ".spotify-iim"
REDIRECT = "http://127.0.0.1:8888/callback"
SCOPES = "playlist-modify-public playlist-modify-private playlist-read-private"


def main():
    app = json.loads((DIR / "app.json").read_text())
    cid, secret = app["client_id"], app["client_secret"]
    state = secrets.token_urlsafe(16)
    url = "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode(
        {"client_id": cid, "response_type": "code", "redirect_uri": REDIRECT, "scope": SCOPES, "state": state})
    got = {}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Done. You can close this tab and go back to Claude.")

        def log_message(self, *a):
            pass

    print("Opening Spotify in your browser. If it doesn't open, visit:\n" + url)
    webbrowser.open(url)
    srv = HTTPServer(("127.0.0.1", 8888), H)
    while "code" not in got and "error" not in got:
        srv.handle_request()
    if got.get("error") or got.get("state") != state:
        raise SystemExit(f"Login failed: {got.get('error', 'state mismatch')}")
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=urllib.parse.urlencode({"grant_type": "authorization_code", "code": got["code"],
                                     "redirect_uri": REDIRECT}).encode(),
        headers={"Authorization": "Basic " + b64encode(f"{cid}:{secret}".encode()).decode(),
                 "Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    tok = json.loads(urllib.request.urlopen(req, timeout=20).read())
    (DIR / "token.json").write_text(json.dumps(tok))
    print("Saved refresh token to ~/.spotify-iim/token.json")


if __name__ == "__main__":
    main()
