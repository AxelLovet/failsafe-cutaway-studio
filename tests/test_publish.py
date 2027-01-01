"""Publishing against a pretend YouTube that speaks the real protocol: cuts, crashes, quota, refusals, duplicates."""
from datetime import datetime, timedelta, timezone
import io, json, re, urllib.error, urllib.parse
from email.message import Message
import pytest
from studio import publish, youtube

class Fake:
    """Enough of the Data API to notice a double upload."""
    def __init__(s): s.videos, s.part, s.calls, s.fail, s.verdict, s.handle, s.keep_private = {}, {}, [], [], ("processed", {}), "@failsafecutaway", False
    def reply(s, x=None, h=None):
        r = io.BytesIO(json.dumps(x or {}).encode()); r.headers = Message(); [r.headers.__setitem__(k, v) for k, v in (h or {}).items()]; r.__enter__ = lambda: r; return r
    def error(s, code, reason="", h=None): m = Message(); [m.__setitem__(k, v) for k, v in (h or {}).items()]; return urllib.error.HTTPError("u", code, "", m, io.BytesIO(json.dumps({"error": {"message": reason, "errors": [{"reason": reason}]}}).encode()))
    def send(s, q, timeout=0):
        u = q.full_url; m = q.get_method(); s.calls.append((m, u.split("?")[0].rsplit("/", 1)[-1])); body = q.data or b""; P = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(u).query))
        if s.fail and re.search(s.fail[0][0], f"{m} {u}"):
            f = s.fail.pop(0)[1]
            if callable(f): f(q)
            else: raise f
        if "oauth2" in u: return s.reply({"access_token": "t", "expires_in": 3600})
        if "/channels" in u: return s.reply({"items": [{"id": publish.RULES["channel_id"], "snippet": {"title": "F", "customUrl": s.handle}, "contentDetails": {"relatedPlaylists": {"uploads": "UU"}}}]})
        if "/playlistItems" in u: return s.reply({"items": [{"contentDetails": {"videoId": v}} for v in s.videos]})
        if "uploadType=resumable" in u: s.part = {"meta": json.loads(body), "data": b"", "n": int(q.headers["X-upload-content-length"])}; return s.reply({}, {"Location": "https://up/session"})
        if u == "https://up/session":
            s.part["data"] += body
            if len(s.part["data"]) < s.part["n"]: raise s.error(308, h={"Range": f"bytes=0-{len(s.part['data']) - 1}"} if s.part["data"] else {})
            if not s.part.get("id"): s.part["id"] = f"v{len(s.videos) + 1}"; s.videos[s.part["id"]] = s.part["meta"]
            return s.reply({"id": s.part["id"]})
        if "/videos" in u and m == "PUT":
            b = json.loads(body)
            if not s.keep_private: s.videos[b["id"]]["status"] = b["status"]
            return s.reply({})
        if "/videos" in u: return s.reply({"items": [{"id": i, "snippet": s.videos[i]["snippet"], "status": {**s.videos[i]["status"], "uploadStatus": s.verdict[0], **s.verdict[1]}} for i in P["id"].split(",") if i in s.videos]})
        return s.reply({})

@pytest.fixture()
def yt(tmp_path, monkeypatch):
    f = Fake(); prod = tmp_path / "productions"; prod.mkdir(); f.dir, f.films, f.said = prod, tmp_path / "films", []
    monkeypatch.setattr(youtube, "send", f.send); monkeypatch.setattr(youtube.time, "sleep", lambda s: None); monkeypatch.setattr(publish, "PROD", prod); monkeypatch.setattr(publish, "RULES", {**publish.RULES, "live": True}); monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(publish, "notify", lambda t, x: f.said.append((t, x))); monkeypatch.setenv("YOUTUBE_OAUTH", json.dumps(dict(client_id="a", client_secret="b", refresh_token="c")))
    def add(pid, at="1"):
        (prod / pid).mkdir(); publish.write(prod / pid / "status.json", {"subject": pid, "state": "ready", "film": "9", "updated": at}); d = f.films / pid; d.mkdir(parents=True); (d / "video.mp4").write_bytes(pid.encode() * 3_000_000); (d / "cover.jpg").write_bytes(b"j"); (d / "captions.srt").write_text("s")
        publish.write(d / "metadata.json", {"id": pid, "fingerprint": pid, "title": f"Title {pid}", "description": "d", "tags": ["x"], "category": "27"})
    f.clock = datetime(2027, 1, 10, 6, 5, tzinfo=timezone.utc); monkeypatch.setattr(publish, "now", lambda: f.clock)      # 07:05 in Switzerland
    f.add = add; f.state = lambda pid: publish.episodes()[pid]; f.go = lambda: publish.run(f.films); return f

def test_uploads_privately_then_releases_and_tells_once(yt):
    yt.add("aaa"); yt.go(); s = yt.state("aaa"); assert s["state"] == "published" and yt.videos["v1"]["status"]["privacyStatus"] == "public" and len(yt.videos) == 1 and yt.part["data"] == b"aaa" * 3_000_000
    assert yt.videos["v1"]["status"]["containsSyntheticMedia"] is True and yt.videos["v1"]["status"]["selfDeclaredMadeForKids"] is False
    assert yt.said == [("Vidéos publiées", "nouvelle vidéo : **Title aaa**\nhttps://youtube.com/shorts/v1")]; yt.go(); assert len(yt.said) == 1 and len(yt.videos) == 1

def test_nothing_is_public_before_activation(yt, monkeypatch):
    monkeypatch.setitem(publish.RULES, "live", False); yt.add("aaa"); yt.go(); yt.go(); assert yt.state("aaa")["state"] == "uploaded" and yt.videos["v1"]["status"]["privacyStatus"] == "private" and not yt.said

def test_network_cut_in_the_middle_resumes_the_same_upload(yt):
    def half(q): yt.part["data"] += q.data[:1000]; raise ConnectionResetError("cut")
    yt.add("aaa"); yt.fail = [("PUT https://up", half)]; yt.go(); assert len(yt.videos) == 1 and yt.part["data"] == b"aaa" * 3_000_000 and yt.state("aaa")["state"] == "published"

def test_answer_lost_after_the_last_byte_makes_no_second_video(yt):
    def all_but_answer(q):
        s = yt; s.part["data"] += q.data
        if len(s.part["data"]) == s.part["n"]: s.part["id"] = "v1"; s.videos["v1"] = s.part["meta"]
        raise TimeoutError()
    yt.add("aaa"); yt.fail = [("PUT https://up", all_but_answer)] * 2; yt.go(); assert list(yt.videos) == ["v1"] and yt.state("aaa")["youtube_id"] == "v1"

def test_crash_between_upload_and_note_is_recognised(yt, monkeypatch):
    yt.add("aaa"); real = publish.update; monkeypatch.setattr(publish, "update", lambda *a, **k: (_ for _ in ()).throw(KeyboardInterrupt()))
    with pytest.raises(KeyboardInterrupt): yt.go()
    monkeypatch.setattr(publish, "update", real); assert yt.state("aaa")["state"] == "ready" and len(yt.videos) == 1; yt.go(); assert len(yt.videos) == 1 and yt.state("aaa")["state"] == "published"

def test_quota_is_postponed_in_silence(yt):
    yt.add("aaa"); yt.fail = [("resumable", yt.error(403, "quotaExceeded"))]; yt.go(); assert yt.state("aaa")["state"] == "ready" and not yt.said and not yt.videos; yt.go(); assert yt.state("aaa")["state"] == "published"

def test_long_outage_alerts_once_then_recovers(yt):
    yt.add("aaa")
    for _ in range(5): yt.fail = [("oauth2", ConnectionError("down"))] * 5; yt.go()
    assert [t for t, _ in yt.said] == ["YouTube ou GitHub injoignable"] or [t for t, _ in yt.said] == ["Alertes du studio"]; yt.fail = []; yt.go(); assert yt.state("aaa")["state"] == "published" and json.loads((yt.dir / ".health.json").read_text())["failures"] == 0

def test_lost_sign_in_and_wrong_channel_alert_at_once(yt):
    yt.add("aaa"); yt.fail = [("oauth2", yt.error(401, "invalid_grant"))]; yt.go(); assert len(yt.said) == 1 and not yt.videos
    (yt.dir / ".health.json").unlink(); yt.said.clear(); yt.handle = "@someoneelse"; yt.go(); assert len(yt.said) == 1 and not yt.videos

def test_refused_video_is_left_and_the_next_one_goes(yt):
    yt.add("aaa"); yt.verdict = ("rejected", {"rejectionReason": "duplicate"}); yt.go(); assert yt.state("aaa")["state"] == "refused" and "duplicate" in yt.state("aaa")["reason"] and not yt.said
    yt.verdict = ("processed", {}); yt.add("bbb"); yt.go(); assert yt.state("bbb")["state"] == "published"

def test_video_kept_private_by_youtube_is_not_announced(yt): yt.keep_private = True; yt.add("aaa"); yt.go(); assert yt.state("aaa")["state"] == "refused" and not yt.said

def test_owner_switch_stops_everything(yt):
    yt.add("aaa"); (yt.dir / ".paused").write_text("x"); yt.go(); assert not yt.videos; (yt.dir / ".paused").unlink()
    yt.fail = [("GET .*/videos", lambda q: (yt.dir / ".paused").write_text("x"))]; yt.go(); assert yt.state("aaa")["state"] == "uploaded" and yt.videos["v1"]["status"]["privacyStatus"] == "private"

def test_same_film_twice_is_rejected(yt):
    yt.add("aaa"); yt.go(); yt.add("bbb"); m = yt.films / "bbb/metadata.json"; x = json.loads(m.read_text()); x["fingerprint"] = "aaa"; m.write_text(json.dumps(x)); yt.go(); assert yt.state("bbb")["state"] == "rejected" and len(yt.videos) == 1

def test_rhythm(yt, monkeypatch):
    for p in ("aaa", "bbb", "ccc"): yt.add(p, p)
    yt.go(); yt.go(); assert [yt.state(p)["state"] for p in ("aaa", "bbb", "ccc")] == ["published", "uploaded", "ready"]      # gap respected, one film waits privately
    publish.update("aaa", published_at="2020-01-01T00:00:00Z"); yt.go(); assert yt.state("bbb")["state"] == "published"

def test_pace_follows_the_owner_rule(yt):
    from datetime import timedelta
    ago = lambda h: (publish.now() - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ"); E = lambda k: {str(i): {"state": "published", "published_at": ago(1 + i * 47 / max(1, k))} for i in range(k)}; P = lambda n, top, h: {"per_day": n, "ceiling": top, "since": ago(h)}; f = lambda *a: (lambda q: q and (q["per_day"], q["ceiling"]))(publish.next_pace(*a))
    assert f(P(4, 5, 47), E(8), {}) is None and f(P(4, 5, 49), E(8), {}) == (5, 5)              # two good days: 5
    assert f(P(4, 5, 49), E(5), {}) is None                                                   # not enough films: stay
    assert f(P(5, 5, 49), E(10), {}) is None and f(P(5, 5, 49), E(7), {}) == (4, 4)            # trial kept, or given up
    bad = {"events": [ago(1), ago(2), ago(3)]}; assert f(P(5, 5, 10), E(3), bad) == (4, 4) and f(P(4, 4, 10), E(3), bad) == (3, 3) and f(P(3, 3, 10), E(3), bad) is None
    assert f(P(4, 4, 90), E(8), {}) is None                                                   # no second climb
    assert f(P(4, 4, .5), E(3), bad) is None                                                  # old failures do not count twice

def test_lessons_stay_silent_then_modest(tmp_path):
    v = lambda i, w: dict(subject=f"s{i}", views=1000, engagedViews=700, averageViewPercentage=w, keep_10pct=.9, keep_50pct=None, keep_95pct=.4, subscribersGained=3, likes=20, comments=1, shares=2); f = tmp_path / "s.json"
    f.write_text(json.dumps({"videos": [v(1, 50), v(2, 60)]})); assert publish.lessons(f) == ""; f.write_text(json.dumps({"videos": [v(1, 50), v(2, 90), v(3, 60)]})); t = publish.lessons(f); assert "weak hint" in t and t.index("s2") < t.index("s3") < t.index("s1")

def test_release_followed_by_a_film_not_fetched_yet_is_no_failure(yt):
    import shutil
    yt.add("aaa"); yt.add("bbb", "2"); shutil.rmtree(yt.films / "bbb"); yt.go(); assert yt.state("aaa")["state"] == "published" and yt.state("bbb")["state"] == "ready" and not (yt.dir / ".health.json").exists()
    publish.update("aaa", published_at="2020-01-01T00:00:00Z"); yt.go(); assert json.loads((yt.dir / ".health.json").read_text())["failures"] == 1      # really missing: counted

def test_a_film_being_redone_is_neither_released_nor_mistaken_for_the_new_cut(monkeypatch):
    monkeypatch.setattr(publish, "episodes", lambda: {"p": {"state": "ready", "replaces": ["OLD"]}})
    class Y:
        def __init__(s, *ids): s.ids = ids
        def recent(s, u): return [{"id": i, "snippet": {"title": "Same title", "tags": [publish.tag("p")]}} for i in s.ids]
    assert publish.already(Y("OLD"), {"uploads": "u"}, "p", "Same title") is None and publish.already(Y("OLD", "NEW"), {"uploads": "u"}, "p", "Same title") == "NEW"
    assert publish.due({"p": {"state": "held", "uploaded_at": "2020-01-01T00:00:00Z", "film": "1"}}, live=True) == (None, None)

def test_swiss_clock():
    U = lambda *a: datetime(*a, tzinfo=timezone.utc)
    assert publish.swiss(U(2027, 1, 10, 6)).hour == 7 and publish.swiss(U(2027, 7, 10, 5)).hour == 7
    assert publish.swiss(U(2027, 3, 28, 0, 59)).hour == 1 and publish.swiss(U(2027, 3, 28, 1)).hour == 3 and publish.swiss(U(2027, 10, 31, 0, 59)).hour == 2 and publish.swiss(U(2027, 10, 31, 1)).hour == 2

def test_fixed_hours(yt):
    def at(h, m, out=()): yt.clock = datetime(2027, 1, 10, h - 1, m, tzinfo=timezone.utc); return publish.slot(list(out))
    assert at(5, 54) is None and at(5, 55) == 35 * 60 and at(6, 30) == 0 and at(8, 0) == 0 and at(8, 1) is None and at(3, 0) is None and at(12, 20) == 600 and at(23, 10) is None
    assert at(7, 0, ["2027-01-10T05:30:00Z"]) is None and at(7, 0, ["2027-01-09T20:30:00Z"]) == 0 and at(12, 10, ["2027-01-10T06:55:00Z"]) == 1200

def test_a_full_day_brings_out_four_films_at_their_hours(yt, monkeypatch):
    def nap(s): yt.clock += timedelta(seconds=s)
    monkeypatch.setattr(publish.time, "sleep", nap); [yt.add(f"e{i}", str(i)) for i in range(6)]; yt.clock = datetime(2027, 1, 9, 23, 10, tzinfo=timezone.utc); end = yt.clock + timedelta(days=1)
    while yt.clock < end: yt.go(); yt.clock += timedelta(minutes=29)
    assert sorted(s["published_at"][11:16] for s in publish.episodes().values() if s.get("published_at")) == ["05:30", "11:30", "16:30", "20:30"]

def test_production_follows_the_stock(yt):
    def last(h): publish.write(yt.dir / ".last-start.json", {"at": (yt.clock - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")}); return publish.produce_now()
    assert not last(1.4) and last(1.6); yt.add("aaa"); assert last(1.6)                        # empty or one film: refill at once
    yt.add("bbb"); assert publish.stock() == 2 and not last(5.5) and last(5.7)                 # enough: normal rhythm
    publish.update("bbb", state="published"); assert last(1.6); publish.write(yt.dir / ".health.json", {"failures": 1}); assert not last(1.6) and last(5.7)      # a fault slows it down

def test_slow_answer_after_release_is_not_a_refusal(yt, monkeypatch):
    real = publish.YouTube.video; n = []
    def late(s, vid):
        v = real(s, vid)
        if v["status"]["privacyStatus"] == "public": n.append(1); v["status"]["privacyStatus"] = "private" if len(n) < 4 else "public"
        return v
    monkeypatch.setattr(publish.YouTube, "video", late); yt.add("aaa"); yt.go(); assert yt.state("aaa")["state"] == "published" and len(n) == 4

def test_a_production_fault_is_not_forgotten_by_a_quiet_visit(yt):
    h = lambda: json.loads((yt.dir / ".health.json").read_text())
    for _ in range(3): publish.trouble("Production interrompue", "x"); publish.healthy()
    assert h()["failures"] == 3 and len(yt.said) == 1; yt.clock += timedelta(hours=1); publish.trouble("Production interrompue", "x"); assert len(yt.said) == 1
    yt.clock += timedelta(hours=1); yt.add("aaa"); publish.update("aaa", ready_at=publish.stamp()); publish.healthy(); assert h()["failures"] == 0 and "alerted" not in h()
