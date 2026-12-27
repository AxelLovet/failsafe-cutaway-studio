"""YouTube through its official APIs only (Data v3, Analytics v2), standard library only.
The credential is one JSON secret in YOUTUBE_OAUTH: {"client_id", "client_secret", "refresh_token"}. It is never printed."""
import json, os, re, time, urllib.error, urllib.parse, urllib.request

DATA_API, UPLOAD, ANALYTICS = "https://www.googleapis.com/youtube/v3/", "https://www.googleapis.com/upload/youtube/v3/", "https://youtubeanalytics.googleapis.com/v2/reports"
SCOPES = "https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/yt-analytics.readonly"
class AuthLost(RuntimeError): "The owner must sign in again."
class QuotaOut(RuntimeError): "Daily quota used up: try again after midnight Pacific time."
class Refused(RuntimeError): "YouTube will not take this request as it is."
class Network(RuntimeError): "Still unreachable after several attempts."

def send(req, timeout=60): return urllib.request.urlopen(req, timeout=timeout)
def problem(e):
    """Turn an HTTP error into what to do about it. Never includes request headers."""
    body = e.read().decode("utf-8", "replace")
    try: x = json.loads(body)["error"]; reason = x if isinstance(x, str) else (x.get("errors") or [{}])[0].get("reason", ""); msg = json.loads(body).get("error_description", "") if isinstance(x, str) else x.get("message", "")
    except (ValueError, KeyError, TypeError): reason, msg = "", body[:200]
    msg = re.sub(r"<[^>]+>", "", msg)[:300]; t = f"{e.code} {reason}: {msg}"
    if reason in ("quotaExceeded", "dailyLimitExceeded", "uploadLimitExceeded", "rateLimitExceeded", "userRateLimitExceeded") or e.code == 429: return QuotaOut(t)
    if e.code == 401 or reason in ("invalid_grant", "invalid_client", "authError", "unauthorized_client", "insufficientPermissions", "youtubeSignupRequired", "accessNotConfigured"): return AuthLost(t)
    return Network(t) if e.code >= 500 or e.code == 408 else Refused(t)

def attempt(make, tries=5, wait=4):
    """Network trouble and server errors are retried with growing pauses; refusals are not."""
    for i in range(tries):
        try:
            with send(make()) as r: return r.read(), r.headers
        except urllib.error.HTTPError as e: err = problem(e)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e: err = Network(f"{type(e).__name__}: {str(e)[:200]}")
        if not isinstance(err, Network) or i == tries - 1: raise err
        time.sleep(wait * 2 ** i)

class YouTube:
    def __init__(s, secret=None):
        try: s.c = json.loads(secret or os.environ["YOUTUBE_OAUTH"]); s.c["refresh_token"], s.c["client_id"], s.c["client_secret"]
        except (KeyError, ValueError): raise AuthLost("the YOUTUBE_OAUTH secret is missing or incomplete") from None
        s.t, s.until = None, 0
    def token(s):
        if time.time() > s.until:
            b = urllib.parse.urlencode({**{k: s.c[k] for k in ("client_id", "client_secret", "refresh_token")}, "grant_type": "refresh_token"}).encode()
            x = json.loads(attempt(lambda: urllib.request.Request("https://oauth2.googleapis.com/token", b))[0]); s.t, s.until = x["access_token"], time.time() + x.get("expires_in", 3600) - 120
        return s.t
    def call(s, path, params, body=None, method=None, base=DATA_API, data=None, headers={}):
        def make():
            d = data if data is not None else json.dumps(body).encode() if body is not None else None
            return urllib.request.Request(base + path + ("?" if path or base == ANALYTICS else "") + urllib.parse.urlencode(params), d, {"Authorization": "Bearer " + s.token(), **({"Content-Type": "application/json"} if body is not None else {}), **headers}, method=method)
        r = attempt(make)[0]; return json.loads(r) if r.strip() else {}
    def channel(s):
        x = s.call("channels", {"part": "snippet,contentDetails,status", "mine": "true"}).get("items") or []
        if not x: raise AuthLost("this Google account has no YouTube channel")
        return {"id": x[0]["id"], "handle": x[0]["snippet"].get("customUrl", ""), "title": x[0]["snippet"]["title"], "uploads": x[0]["contentDetails"]["relatedPlaylists"]["uploads"]}
    def recent(s, uploads, pages=2):
        """Latest uploads of the channel, private ones included."""
        ids, tok = [], None
        for _ in range(pages):
            try: x = s.call("playlistItems", {"part": "contentDetails", "playlistId": uploads, "maxResults": 50, **({"pageToken": tok} if tok else {})})
            except Refused as e:
                if "playlistNotFound" in str(e): return []      # empty channel
                raise
            ids += [i["contentDetails"]["videoId"] for i in x.get("items", [])]; tok = x.get("nextPageToken")
            if not tok: break
        return [v for k in range(0, len(ids), 50) for v in s.call("videos", {"part": "snippet,status", "id": ",".join(ids[k:k + 50]), "maxResults": 50}).get("items", [])]
    def video(s, vid): return next(iter(s.call("videos", {"part": "snippet,status,processingDetails", "id": vid}).get("items", [])), None)
    def upload(s, path, snippet, status, chunk=8 * 2 ** 20):
        """Resumable upload: after a cut, YouTube is asked how much it has and the rest is sent."""
        n = os.path.getsize(path)
        def start(): return urllib.request.Request(UPLOAD + "videos?uploadType=resumable&part=snippet,status", json.dumps({"snippet": snippet, "status": status}).encode(), {"Authorization": "Bearer " + s.token(), "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Length": str(n), "X-Upload-Content-Type": "video/mp4"})
        uri, at, bad = attempt(start)[1]["Location"], 0, 0
        with open(path, "rb") as f:
            while True:
                f.seek(at); part = f.read(chunk) if at is not None else b""; h = {"Authorization": "Bearer " + s.token(), "Content-Range": f"bytes {at}-{at + len(part) - 1}/{n}"}
                try:
                    with send(urllib.request.Request(uri, part, h, method="PUT"), 300) as r: return json.loads(r.read())["id"]
                except urllib.error.HTTPError as e:
                    if e.code == 308: got = e.headers.get("Range"); at, bad = int(got.split("-")[1]) + 1 if got else 0, 0; continue
                    err = problem(e)
                    if not isinstance(err, Network): raise err
                except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e: err = Network(f"{type(e).__name__}: {str(e)[:200]}")
                bad += 1
                if bad > 6: raise err
                time.sleep(min(60, 3 * 2 ** bad))
                try:
                    with send(urllib.request.Request(uri, b"", {"Authorization": "Bearer " + s.token(), "Content-Range": f"bytes */{n}"}, method="PUT")) as r: return json.loads(r.read())["id"]      # it had arrived after all
                except urllib.error.HTTPError as e:
                    if e.code == 308: got = e.headers.get("Range"); at = int(got.split("-")[1]) + 1 if got else 0
                except (urllib.error.URLError, TimeoutError, ConnectionError, OSError): pass
    def set_status(s, vid, status): s.call("videos", {"part": "status"}, {"id": vid, "status": status}, "PUT")
    def cover(s, vid, path): s.call("thumbnails/set", {"videoId": vid}, base=UPLOAD, data=open(path, "rb").read(), headers={"Content-Type": "image/jpeg"})
    def captions(s, vid, path, lang="en"):
        b = "failsafe-part"; meta = json.dumps({"snippet": {"videoId": vid, "language": lang, "name": "", "isDraft": False}})
        d = f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n--{b}\r\nContent-Type: application/octet-stream\r\n\r\n".encode() + open(path, "rb").read() + f"\r\n--{b}--".encode()
        s.call("captions", {"part": "snippet", "uploadType": "multipart"}, base=UPLOAD, data=d, headers={"Content-Type": f"multipart/related; boundary={b}"})
    def report(s, metrics, start, end, **k):
        x = s.call("", {"ids": "channel==MINE", "startDate": start, "endDate": end, "metrics": metrics, **k}, base=ANALYTICS); return [dict(zip([h["name"] for h in x.get("columnHeaders", [])], r)) for r in x.get("rows") or []]
