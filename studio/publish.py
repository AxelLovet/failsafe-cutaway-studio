"""Publish finished films, one step at a time, every step written down before the next:  ready -> uploaded (private) -> published.
python -m studio.publish plan      which film is needed now (no network, no key)
python -m studio.publish run       upload, wait for YouTube's own checks, release when allowed
python -m studio.publish stats     official statistics for the topic and script agents
Nothing becomes public unless config/publishing.json says live, and never while productions/.paused exists."""
import json, os, subprocess, sys, time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from .core import DATA, ROOT
from .youtube import AuthLost, Network, QuotaOut, Refused, YouTube

PROD = ROOT / "productions"; RULES = json.loads((ROOT / "config/publishing.json").read_text(encoding="utf-8"))
def now(): return datetime.now(timezone.utc)
def stamp(): return now().strftime("%Y-%m-%dT%H:%M:%SZ")
def age_h(t): return (now() - datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).total_seconds() / 3600
def read(p, default): return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default
def write(p, x): t = p.with_suffix(".tmp"); t.write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8"); t.replace(p)
def episodes(): return {d.name: read(d / "status.json", {}) for d in sorted(PROD.iterdir()) if (d / "status.json").exists()}
def update(pid, **k): p = PROD / pid / "status.json"; s = read(p, {}); s.update(k); write(p, s); save(); return s

def save():
    """Push the state at once: a crash after this line cannot cause a second upload."""
    if os.environ.get("GITHUB_ACTIONS"): subprocess.run(["bash", str(ROOT / ".github/save.sh")], check=True, cwd=ROOT)
def paused():
    """The owner's switch, read from the repository at the last moment, not from this copy."""
    if (PROD / ".paused").exists(): return True
    if not os.environ.get("GITHUB_ACTIONS"): return False
    subprocess.run(["git", "fetch", "-q", "origin", "main"], check=True, cwd=ROOT); return subprocess.run(["git", "cat-file", "-e", "origin/main:productions/.paused"], cwd=ROOT, capture_output=True).returncode == 0

# ---------------------------------------------------------------- notifications: a comment that mentions the owner = one e-mail or phone alert from GitHub
def notify(title, text):
    repo, tok = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN")
    if not repo or not tok: print(f"[notify] {title}: {text}"); return
    gh = lambda *a: subprocess.run(["gh", *a, "-R", repo], check=True, capture_output=True, text=True, encoding="utf-8").stdout.strip()
    n = next((i["number"] for i in json.loads(gh("issue", "list", "--state", "all", "--limit", "100", "--json", "number,title")) if i["title"] == title), None); text = f"@{repo.split('/')[0]} {text}"
    if n: gh("issue", "comment", str(n), "--body", text)
    else: gh("issue", "create", "--title", title, "--body", text)

# ---------------------------------------------------------------- pace: the owner's rule of 2026-12-28, applied without anyone
PACE = lambda: PROD / ".pace.json"
def pace():
    """Films per day now. 4 to start; 5 after two good days; one step down when things break, and no second climb without the owner."""
    return read(PACE(), {"per_day": RULES["start_per_day"], "ceiling": RULES["max_per_day"], "since": None, "why": "départ"})
def next_pace(p, E, h):
    """The new pace, or None. Good: nearly every planned film came out and no lasting trouble. Broken: 3 failures within 24 h, an open alert, or a 5-a-day trial that does not deliver."""
    n, since = p["per_day"], age_h(p["since"]); recent = [t for t in h.get("events", []) if age_h(t) < min(24, since)]; out = sum(age_h(s["published_at"]) < RULES["trial_h"] for s in E.values() if s.get("published_at")); want = n * RULES["trial_h"] / 24
    to = lambda k, why, top: {"per_day": k, "ceiling": top, "since": stamp(), "why": why}; alert = bool(h.get("alerted")) and age_h(h["alerted"]) <= since
    if (len(recent) >= 3 or alert) and n > RULES["min_per_day"]: return to(n - 1, f"{len(recent)} échecs en 24 h" if len(recent) >= 3 else "alerte en cours", n - 1)
    if since < RULES["trial_h"]: return None
    if n > RULES["start_per_day"] and out < .8 * want: return to(n - 1, f"{out} vidéos en 48 h pour {want:.0f} prévues", n - 1)
    if n < p["ceiling"] and not recent and out >= .85 * want: return to(n + 1, f"{out} vidéos en 48 h sans incident", p["ceiling"])
def adjust():
    p = pace()
    if not p["since"]: write(PACE(), {**p, "since": stamp()}); save(); return
    q = None if paused() else next_pace(p, episodes(), read(HEALTH(), {}))
    if q: write(PACE(), q); save(); print(f"[pace] {p['per_day']} -> {q['per_day']} a day: {q['why']}", flush=True)
def produce_now():
    """Is it time to start another film? Below min_stock finished films, at once after the previous one; otherwise at the publishing rhythm.
    After a failure the slow rhythm applies, so that a persistent fault cannot eat the agent quota."""
    last = read(PROD / ".last-start.json", {}).get("at"); low = stock() < RULES["min_stock"] and not read(HEALTH(), {}).get("failures")
    return not last or age_h(last) >= (RULES["refill_h"] if low else 24 / pace()["per_day"] - .4)
def stock(): return sum(s["state"] in ("ready", "uploaded") and bool(s.get("film")) for s in episodes().values())

HEALTH = lambda: PROD / ".health.json"
def trouble(kind, msg, at_once=False):
    """Count failures; tell the owner once when it lasts, not at every attempt."""
    h = read(HEALTH(), {}); h.update(failures=h.get("failures", 0) + 1, events=[*h.get("events", []), stamp()][-20:], last=f"{stamp()} {kind}: {msg}"[:400])
    if (at_once or h["failures"] >= RULES["alert_after_failures"]) and not h.get("alerted"): notify("Alertes du studio", f"le studio a besoin de vous.\n\n**{kind}** : {msg[:500]}\n\nRien d'autre ne sera signalé tant que ce problème dure."); h["alerted"] = stamp()
    write(HEALTH(), h); save()
def healthy():
    """After a visit without trouble. A production fault is over only when a film has been finished since: a quiet visit to YouTube proves nothing about it."""
    h = read(HEALTH(), {})
    if "roduction" in h.get("last", "") and not any(s.get("ready_at", "") > h["last"][:20] for s in episodes().values()): return
    if h.get("failures") or h.get("alerted"): write(HEALTH(), {"failures": 0, "events": read(HEALTH(), {}).get("events", [])}); save()

# ---------------------------------------------------------------- fixed hours, Swiss time
def swiss(t):
    """UTC to Swiss clock time (European summer time rule; no time zone database needed)."""
    last = lambda m: (lambda d: d - timedelta(days=(d.weekday() + 1) % 7))(datetime(t.year, m, 31, 1, tzinfo=timezone.utc)); return t + timedelta(hours=2 if last(3) <= t < last(10) else 1)
def slot(out):
    """Seconds to wait for the hour being served (0 when it has struck), or None: no hour is near, or it already had its film.
    A film that is late by more than late_min waits for the next hour, so nothing comes out in the middle of the night."""
    t = now(); here = swiss(t).replace(tzinfo=None)
    for h in RULES["hours"][str(pace()["per_day"])]:
        away = (datetime.combine(here.date(), datetime.strptime(h, "%H:%M").time()) - here).total_seconds()
        if -60 * RULES["late_min"] <= away <= 60 * RULES["early_min"]:
            used = any((t - datetime.strptime(o, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).total_seconds() <= 60 - away for o in out); return None if used else max(0, away)

# ---------------------------------------------------------------- what is due
def due(E, live=None):
    """(action, episode): release an uploaded film when the rhythm allows it, otherwise prepare the next one."""
    live = RULES["live"] if live is None else live; out = [s["published_at"] for s in E.values() if s.get("published_at")]
    up = sorted((s["uploaded_at"], p) for p, s in E.items() if s["state"] == "uploaded"); ready = sorted((s.get("updated", ""), p) for p, s in E.items() if s["state"] == "ready" and s.get("film") and age_h(s.get("retry_after", "2000-01-01T00:00:00Z")) >= 0)
    if up and live and slot(out) is not None: return "release", up[0][1]
    if ready and not up: return "upload", ready[0][1]      # one private film waits at a time
    return None, None

def meta_of(pid, M):
    """Exactly what YouTube receives. The hidden tag identifies the episode if a crash loses the video number."""
    return ({"title": M["title"][:100], "description": M["description"], "tags": [*M["tags"], tag(pid)], "categoryId": M["category"], "defaultLanguage": "en", "defaultAudioLanguage": "en"}, status_of("private"))
def tag(pid): return f"failsafe-{pid}"[:60]
def status_of(privacy): return {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True, "license": "youtube", "embeddable": True}

def connect():
    y = YouTube(); c = y.channel()
    if (RULES["channel_id"] and c["id"] != RULES["channel_id"]) or c["handle"].lower() != RULES["handle"].lower(): raise AuthLost(f"connected to {c['handle'] or c['title']}, expected {RULES['handle']}")
    return y, c

def already(y, c, pid, title):
    """The film if the channel already has it, whatever happened to our notes."""
    old = episodes().get(pid, {}).get("replaces", [])      # earlier cuts the owner had redone: they stay private and are never released
    return next((v["id"] for v in y.recent(c["uploads"]) if v["id"] not in old and (tag(pid) in v["snippet"].get("tags", []) or v["snippet"]["title"].strip().lower() == title.strip().lower())), None)

def upload(y, c, pid, folder):
    M = read(folder / "metadata.json", None); others = [p for p, s in episodes().items() if p != pid and s.get("fingerprint") == M["fingerprint"]]
    if others: update(pid, state="rejected", reason=f"same film as {others[0]}"); return
    vid = already(y, c, pid, M["title"])
    if vid: print(f"[publish] {pid} is already on the channel: {vid}, not sent again", flush=True)
    else:
        if paused(): print("[publish] suspended by the owner"); return
        sn, st = meta_of(pid, M); vid = y.upload(folder / "video.mp4", sn, st); print(f"[publish] {pid} uploaded privately: {vid}", flush=True)
    update(pid, state="uploaded", youtube_id=vid, uploaded_at=stamp(), fingerprint=M["fingerprint"])
    for what, f, name in (("cover", y.cover, "cover.jpg"), ("captions", y.captions, "captions.srt")):
        try: f(vid, folder / name)
        except (Refused, QuotaOut) as e: print(f"[publish] {what} not set: {e}", flush=True)      # useful, not essential

def checked(y, vid, wait_s=1500):
    """YouTube's verdict on the file. True when it may be shown, False when still processing; Refused when it will never be."""
    end = time.time() + wait_s
    while True:
        v = y.video(vid)
        if not v: raise Refused("the video no longer exists on YouTube")
        s = v["status"]
        if s["uploadStatus"] in ("failed", "rejected", "deleted"): raise Refused(f"{s['uploadStatus']}: {s.get('rejectionReason') or s.get('failureReason') or 'no reason given'}")
        if s["uploadStatus"] == "processed": return True
        if time.time() > end: return False
        time.sleep(30)

def refused(pid, why):
    """Never insist on a film YouTube refuses: it stays private or absent, the next one takes its place."""
    update(pid, state="refused", reason=why[:300]); print(f"[publish] {pid} refused: {why}", flush=True)
    if sum(s["state"] == "refused" for s in list(sorted(episodes().values(), key=lambda s: s.get("uploaded_at") or s.get("updated", "")))[-3:]) >= 2: trouble("Vidéos refusées par YouTube", f"deux refus récents, dernier : {pid} ({why})", True)

def release(y, pid):
    s = episodes()[pid]; vid = s["youtube_id"]
    if not checked(y, vid): print("[publish] YouTube is still processing; next look will do"); return
    w = slot([x["published_at"] for x in episodes().values() if x.get("published_at")])
    if w is None: return      # the checks took too long: next hour
    if w: print(f"[publish] {pid} waits {w / 60:.0f} min for its hour", flush=True); time.sleep(w)
    if paused(): print("[publish] suspended by the owner"); return
    y.set_status(vid, status_of("public"))
    for _ in range(12):      # YouTube may go on showing the old state for a while
        v = y.video(vid)
        if v["status"]["privacyStatus"] == "public": break
        time.sleep(10)
    if v["status"]["privacyStatus"] != "public": raise Refused("YouTube kept the video private")
    update(pid, state="published", published_at=stamp()); link = f"https://youtube.com/shorts/{vid}"; print(f"[publish] {pid} is public: {link}", flush=True)
    notify("Vidéos publiées", f"nouvelle vidéo : **{v['snippet']['title']}**\n{link}")

def run(folder):
    if not os.environ.get("YOUTUBE_OAUTH"): print("[publish] YouTube is not connected yet"); return
    if paused(): print("[publish] suspended by the owner"); return
    try:
        y, c = connect()
        for visit in range(2):      # an upload may be released in the same visit
            act, pid = due(episodes())
            if act == "upload":
                if visit and not (folder / pid / "metadata.json").exists(): break      # the next film was not fetched for this visit: next look
                if not (folder / pid / "metadata.json").exists(): raise Network(f"the film of {pid} could not be fetched")
                try: upload(y, c, pid, folder / pid); checked(y, episodes()[pid].get("youtube_id") or "-") if episodes()[pid]["state"] == "uploaded" else None
                except Refused as e: refused(pid, str(e))
            elif act == "release":
                try: release(y, pid)
                except Refused as e: refused(pid, str(e))
        healthy()
    except QuotaOut as e: print(f"[publish] quota used up, postponed: {e}", flush=True)
    except AuthLost as e: trouble("Connexion YouTube perdue", str(e), True)
    except Network as e: trouble("YouTube ou GitHub injoignable", str(e))

# ---------------------------------------------------------------- statistics
def stats(out):
    """Official figures per film. Kept out of the public repository; the agents read a summary."""
    y, _ = connect(); E = {s["youtube_id"]: (p, s) for p, s in episodes().items() if s.get("youtube_id") and s["state"] == "published"}; today = date.today().isoformat(); rows = []
    if not E: return
    base = {r["video"]: r for r in y.report("views,engagedViews,averageViewPercentage,averageViewDuration,likes,comments,shares,subscribersGained", "2026-12-01", today, dimensions="video", sort="-views", maxResults=200)}
    for vid, (pid, s) in E.items():
        r = base.get(vid)
        if not r: continue
        curve = y.report("audienceWatchRatio", "2026-12-01", today, dimensions="elapsedVideoTimeRatio", filters=f"video=={vid}") if r["views"] >= 100 else []
        at = lambda x: next((c["audienceWatchRatio"] for c in curve if c["elapsedVideoTimeRatio"] >= x), None); rows.append({**r, "pid": pid, "subject": s["subject"], "published": s.get("published_at") or s.get("published"), "keep_10pct": at(.1), "keep_50pct": at(.5), "keep_95pct": at(.95)})
    out.parent.mkdir(parents=True, exist_ok=True); write(out, {"at": stamp(), "videos": rows}); print(f"[stats] {len(rows)} films measured", flush=True)

def lessons(path=None):
    """What the figures allow us to say, for the agents. Silent until there is enough to compare."""
    f = Path(path or os.environ.get("STUDIO_STATS", DATA / "stats/stats.json")); V = [v for v in read(f, {"videos": []})["videos"] if v["views"] >= 200]
    if len(V) < 3: return ""
    k = lambda v: (v["engagedViews"] / max(1, v["views"])) * v["averageViewPercentage"]; V.sort(key=k, reverse=True); pc = lambda x: "?" if x is None else f"{100 * x:.0f}%"
    L = [f"- {v['subject']}: {v['views']} views, {pc(v['engagedViews'] / max(1, v['views']))} stayed past the first moment, {v['averageViewPercentage']:.0f}% watched on average, still watching at 10/50/95% of the film: {pc(v['keep_10pct'])}/{pc(v['keep_50pct'])}/{pc(v['keep_95pct'])}, {1000 * v['subscribersGained'] / v['views']:.1f} subscribers and {1000 * (v['likes'] + v['comments'] + v['shares']) / v['views']:.0f} reactions per 1000 views" for v in V[:20]]
    return f"\nOFFICIAL YOUTUBE FIGURES of our films, best first. {'Only ' + str(len(V)) + ' films: treat this as a weak hint, not a rule.' if len(V) < 8 else 'Look for what the best third shares in subject, opening and pace.'} Learn from strong openings and from where viewers leave; do not copy a film, and keep one idea in three clearly exploratory.\n" + "\n".join(L) + "\n"

def watchdog():
    """Called often: a studio that has silently produced nothing for days is a persistent error too."""
    E = episodes(); t = [s["ready_at"] for s in E.values() if s.get("ready_at")]
    if t and not paused() and stock() < RULES["min_stock"] and min(map(age_h, t)) > RULES["alert_after_idle_h"] and not read(HEALTH(), {}).get("alerted"): trouble("Aucune production récente", f"aucun film terminé depuis {min(map(age_h, t)):.0f} h. Dernier problème noté : {read(HEALTH(), {}).get('last', 'aucun')}", True)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        act, pid = (None, None) if paused() else due(episodes()); print(json.dumps({"act": act or "", "pid": pid or "", "run": str(episodes()[pid].get("film", "")) if act == "upload" else ""}))
    elif cmd == "run": run(Path(sys.argv[2]))
    elif cmd == "watchdog": watchdog()
    elif cmd == "pace": adjust()
    elif cmd == "time": sys.exit(0 if produce_now() else 1)
    elif cmd == "started": write(PROD / ".last-start.json", {"at": sys.argv[2]})
    elif cmd == "unfinished": sys.exit(0 if any(s["state"] == "working" and s.get("step") in ("final", "deliver") for s in episodes().values()) else 1)      # only the film is missing: no agent needed
    elif cmd == "enough": sys.exit(0 if stock() >= RULES["max_waiting"] else 1)
    elif cmd == "hello": notify("Vidéos publiées", "ceci est un test de notification du studio. Vous recevrez un message comme celui-ci à chaque vidéo publiée.")
    elif cmd == "ok": healthy()
    elif cmd == "failed": trouble("Production interrompue", " ".join(sys.argv[2:]) or "voir le journal du passage")
    elif cmd == "stats":
        try: stats(Path(sys.argv[2]))
        except (QuotaOut, Network, Refused) as e: print(f"[stats] not available now: {e}")
        except AuthLost as e: trouble("Connexion YouTube perdue", str(e), True)
