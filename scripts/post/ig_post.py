"""Instagram posting via the Graph API (free). Reads IG_TOKEN from the environment.

  python3 scripts/post/ig_post.py reel  VIDEO_URL CAPTION_FILE [--cover-ms 10500] [--dry-run]
  python3 scripts/post/ig_post.py story VIDEO_URL [--dry-run]

VIDEO_URL must be public (e.g. raw.githubusercontent.com). --dry-run uploads and processes the
video on Instagram but never publishes it. Prints one JSON line with the result.
"""
import json, os, sys, time, urllib.parse, urllib.request

CFG = json.load(open(os.path.join(os.path.dirname(__file__), "config.json")))
G, IG = CFG["graph"], CFG["ig_user_id"]
T = os.environ["IG_TOKEN"].strip()


def call(method, path, **params):
    params["access_token"] = T
    data = urllib.parse.urlencode(params).encode()
    url = f"{G}/{path}"
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise SystemExit(json.dumps({"ok": False, "step": path, "http": e.code, "error": body.replace(T, "***")}))


def wait_ready(cid, limit_s=600):
    t0 = time.time()
    while time.time() - t0 < limit_s:
        st = call("GET", cid, fields="status_code,status")
        code = st.get("status_code")
        if code == "FINISHED":
            return st
        if code in ("ERROR", "EXPIRED"):
            raise SystemExit(json.dumps({"ok": False, "step": "processing", "status": st}))
        time.sleep(10)
    raise SystemExit(json.dumps({"ok": False, "step": "processing", "error": "timed out"}))


def main():
    a = sys.argv[1:]
    kind, url = a[0], a[1]
    dry = "--dry-run" in a
    if kind == "reel":
        caption = open(a[2], encoding="utf-8").read().strip()
        p = {"media_type": "REELS", "video_url": url, "caption": caption, "share_to_feed": "true"}
        if "--cover-ms" in a:
            p["thumb_offset"] = a[a.index("--cover-ms") + 1]
    elif kind == "story":
        p = {"media_type": "STORIES", "video_url": url}
    else:
        raise SystemExit("kind must be reel or story")
    c = call("POST", f"{IG}/media", **p)
    cid = c["id"]
    st = wait_ready(cid)
    if dry:
        print(json.dumps({"ok": True, "dry_run": True, "kind": kind, "container": cid, "status": st.get("status_code")}))
        return
    pub = call("POST", f"{IG}/media_publish", creation_id=cid)
    mid = pub["id"]
    info = call("GET", mid, fields="permalink,timestamp") if kind == "reel" else {}
    print(json.dumps({"ok": True, "kind": kind, "media_id": mid, "permalink": info.get("permalink")}))


if __name__ == "__main__":
    main()
