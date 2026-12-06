"""YouTube upload via the Data API v3 (free). Reads YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.

  python3 scripts/post/yt_upload.py VIDEO_PATH META_JSON

META_JSON: {"title": "...", "description": "...", "tags": [...], "privacy": "public|unlisted|private",
            "publishAt": "2026-12-07T12:30:00Z" (optional, needs privacy private), "thumbnail": "path.jpg" (optional)}
Prints one JSON line with the result.
"""
import json, os, sys, urllib.parse, urllib.request

CFG = json.load(open(os.path.join(os.path.dirname(__file__), "config.json")))
SECRETS = [os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")]


def scrub(s):
    for v in SECRETS:
        if v:
            s = s.replace(v, "***")
    return s


def access_token():
    cid, csec, rt = SECRETS
    data = urllib.parse.urlencode({"client_id": cid, "client_secret": csec, "refresh_token": rt,
                                   "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data, timeout=60) as r:
        return json.load(r)["access_token"]


def req(url, at, data=None, method="GET", headers=None):
    h = {"Authorization": "Bearer " + at}
    h.update(headers or {})
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        return urllib.request.urlopen(r, timeout=600)
    except urllib.error.HTTPError as e:
        raise SystemExit(json.dumps({"ok": False, "url": url.split("?")[0], "http": e.code,
                                     "error": scrub(e.read().decode(errors="replace"))}))


def main():
    path, meta = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
    for ch in "<>":
        meta["description"] = meta.get("description", "").replace(ch, "")
        meta["title"] = meta["title"].replace(ch, "")
    status = {"privacyStatus": meta.get("privacy", "public"), "selfDeclaredMadeForKids": False}
    if meta.get("publishAt"):
        status["privacyStatus"] = "private"
        status["publishAt"] = meta["publishAt"]
    body = {"snippet": {"title": meta["title"][:100], "description": meta.get("description", "")[:5000],
                        "tags": meta.get("tags", []), "categoryId": CFG["yt_category"],
                        "defaultLanguage": "hi", "defaultAudioLanguage": "hi"},
            "status": status}
    at = access_token()
    size = os.path.getsize(path)
    init = req("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", at,
               data=json.dumps(body).encode(), method="POST",
               headers={"Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4",
                        "X-Upload-Content-Length": str(size)})
    loc = init.headers["Location"]
    with open(path, "rb") as f:
        up = req(loc, at, data=f.read(), method="PUT", headers={"Content-Type": "video/mp4"})
    vid = json.load(up)["id"]
    out = {"ok": True, "video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}", "privacy": status["privacyStatus"]}
    if meta.get("thumbnail") and os.path.exists(meta["thumbnail"]):
        with open(meta["thumbnail"], "rb") as f:
            req(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", at, data=f.read(),
                method="POST", headers={"Content-Type": "image/jpeg"})
        out["thumbnail"] = True
    print(json.dumps(out))


if __name__ == "__main__":
    main()
