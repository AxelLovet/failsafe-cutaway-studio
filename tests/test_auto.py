import json, sys, time
from datetime import datetime
import pytest
from studio import audio, author, auto, core, facts, guard, llm, pipeline, qc, soundbank, uploadkit

@pytest.fixture()
def lab(tmp_path, monkeypatch):
    """Own data and productions folders; no real agent, no wait."""
    prod = tmp_path / "productions"; prod.mkdir()
    for m in (core, llm, facts, author, auto, pipeline, uploadkit): monkeypatch.setattr(m, "DATA", tmp_path)
    for m in (author, auto): monkeypatch.setattr(m, "PROD", prod)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None); return tmp_path

def episode(lab, pid, **k): (lab / "productions" / pid).mkdir(); author.write(lab / "productions" / pid / "status.json", {"subject": pid, "state": "working", "origin": "auto", "resumes": 0, **k})

# --- agents
def test_quota_times():
    n = datetime(2026, 12, 27, 16, 5); f = lambda m: datetime.fromtimestamp(llm.retry_at(m, n))
    assert f("You've hit your usage limit. try again at 4:28 PM.") == datetime(2026, 12, 27, 16, 28, 30)
    assert f("try again at 3:00 AM") == datetime(2026, 12, 28, 3, 0, 30) and f("resets at 5pm").hour == 17
    assert f("try again at Jan 2nd, 2027 9:15 AM") == datetime(2027, 1, 2, 9, 15, 30) and f("try again in 2 hours 5 minutes") == datetime(2026, 12, 27, 18, 10, 30)
    assert f("usage limit") == datetime(2026, 12, 27, 17, 5)

def test_errors_are_classified():
    assert isinstance(llm.classify("You've hit your usage limit. Try again at 4:28 PM."), llm.Limited)
    assert isinstance(llm.classify("Not logged in · Please run /login"), llm.Unavailable) and type(llm.classify("stream disconnected")) is RuntimeError

def fake(monkeypatch, **p): monkeypatch.setattr(llm, "PROVIDERS", p); monkeypatch.setitem(llm.C, "providers", list(p))
def test_quota_uses_next_provider_then_cache(lab, monkeypatch):
    n = []
    def limited(*a): raise llm.Limited("quota", time.time() + 999)
    fake(monkeypatch, a=limited, b=lambda *a: (n.append(1), ({"x": "ok"}, {}))[1])
    assert llm.ask("p", "r", "q", {"x": str}) == {"x": "ok"} == llm.ask("p", "r", "q", {"x": str}) and len(n) == 1

def test_quota_is_waited_out(lab, monkeypatch):
    n, clock = [], [1000.]; monkeypatch.setattr(llm.time, "time", lambda: clock[0]); monkeypatch.setattr(llm.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    def once(*a):
        n.append(clock[0])
        if len(n) == 1: raise llm.Limited("quota", clock[0] + 600)
        return {"x": "ok"}, {}
    fake(monkeypatch, a=once); assert llm.ask("p", "r", "q", {"x": str})["x"] == "ok" and n[1] - n[0] >= 600

def test_long_quota_missing_login_and_bad_answers(lab, monkeypatch):
    def far(*a): raise llm.Limited("quota", time.time() + 9e5)
    def out(*a): raise llm.Unavailable("no login")
    fake(monkeypatch, a=far)
    with pytest.raises(llm.NoProvider): llm.ask("p", "r", "q", {"x": str})
    fake(monkeypatch, a=out)
    with pytest.raises(llm.NoProvider): llm.ask("p", "r", "q", {"x": str})
    clock = [1000.]; monkeypatch.setattr(llm.time, "time", lambda: clock[0]); monkeypatch.setattr(llm.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s)); n = []
    fake(monkeypatch, a=lambda *a: (n.append(1), ({"y": 1}, {}))[1])
    with pytest.raises(RuntimeError, match="failed 4 times"): llm.ask("p", "r", "q", {"x": str})
    assert len(n) == 4

def test_call_budget(lab, monkeypatch):
    fake(monkeypatch, a=lambda *a: ({"x": "ok"}, {})); monkeypatch.setitem(llm.C, "max_calls_per_episode", 2)
    llm.ask("p", "r", "1", {"x": str}); llm.ask("p", "r", "2", {"x": str})
    with pytest.raises(RuntimeError, match="budget"): llm.ask("p", "r", "3", {"x": str})

# --- evidence
PAGE = "The glass bulb contains a liquid which expands when it is heated to 68 °C, and the bulb shatters at once. Other text."
def test_quotations_must_be_on_the_page():
    assert facts.passage(PAGE, "contains a liquid which expands when it is heated to 68 °C")
    assert facts.passage(PAGE, "contains a liquid, which expands when it is heated to 68 °C;") 
    assert not facts.passage(PAGE, "contains a liquid which expands when it is heated to 78 °C")
    assert not facts.passage(PAGE, "the liquid boils and pushes the glass apart within seconds") and not facts.passage(PAGE, "the bulb")

def test_private_addresses_are_refused():
    for u in ("http://127.0.0.1/x", "file:///c:/x", "http://192.168.1.1/", "http://[::1]/"):
        with pytest.raises(ValueError): facts._public(u)

# --- generated code
def test_guard_blocks_everything_but_geometry():
    assert not guard.problems(guard.HEADER + "A = 1\ndef shot_a(D, E):\n    box((1, 1, 1), (0, 0, 0), SAFE())\n")
    for bad in ("import os", "from os import *", "def f(): open('x')", "def f(): ().__class__", "def f(): bpy.ops.wm.quit_blender()", "def f(): kit.bpy", "def f():\n while True: pass", "box((1,1,1),(0,0,0),None)", "def f(): '{0.x}'.format(1)", "def f(: pass", "from kit import bpy", "def f(): eval('1')"): assert guard.problems(bad), bad

def test_guard_tolerates_harmless_variable_names():
    ok = guard.HEADER + "def shot_a(D, E):\n    fx, fz = 1, 2\n    box((fx, fz, 1), (0, 0, 0), SAFE())\n"; assert not guard.problems(ok)
    c = guard.tidy("def f(input):\n    type = input\n    return type"); assert not guard.problems(c) and "type_ = input_" in c
    assert guard.problems(guard.tidy("def f(): open('x')")) and guard.problems(guard.tidy("def f(): return kit.bpy"))

def test_patches_touch_only_their_function():
    c = "X = 1\n\ndef a():\n    return 1\n\ndef b(): return 2\n"; m = guard.merge(c, [{"function": "a", "code": "def a():\n    return 5\n"}, {"function": "c", "code": "def c(): return 3"}])
    assert guard.functions(m) == {"a": "def a():\n    return 5", "b": "def b(): return 2", "c": "def c(): return 3"} and m.startswith("X = 1")
    with pytest.raises(ValueError): guard.merge(c, [{"function": "a", "code": "def b(): pass"}])

def test_earlier_episodes_pass_no_double_topic():
    past = author.statuses(); assert past["elevator"]["state"] == "published"
    assert author.duplicate("Glass bulb fire sprinklers", past) == "sprinkler" and author.duplicate("Elevator governor brake", past) == "elevator" and not author.duplicate("Garden hose vacuum breaker", {k: past[k] for k in ("elevator", "window", "sprinkler")})

def script():
    s = [{"id": i, "vo": " ".join(["plain"] * 11) + " end.", "claims": ["c"], "picture": "", "mood": "tense", "events": [{"name": "go", "word": "end"}], "sfx": [{"sound": "boom", "at": "go", "gain": .5}]} for i in ("hook", "b2", "c3", "d4", "e5", "f6", "close")]
    s[0]["vo"] = " ".join(["plain"] * 9) + " end."
    return {"title": "A title that is long enough", "shots": s, "claims": [{"id": "c", "text": "t", "url": "https://a.org/x", "quote": "q"}, {"id": "d", "text": "t", "url": "https://b.org/x", "quote": "q"}], "description": "d", "hashtags": ["a"], "cover": ["ONE", "TWO"]}
def test_last_line_must_be_finished(): S = script(); S["shots"][-1]["vo"] = S["shots"][-1]["vo"].replace("end.", "end when"); assert any("complete sentence" in e for e in author.script_errors(S))

def test_the_opening_must_be_short():
    S = script(); S["shots"][0]["vo"] = " ".join(["plain"] * 11) + " end."; assert any("first sentence" in e for e in author.script_errors(S))
    S = script(); S["shots"][0]["vo"] = "Short start. " + " ".join(["plain"] * 15) + " end."; assert any("hook narration" in e for e in author.script_errors(S))

def test_redo_rebuilds_only_the_shots_asked_for_and_only_once(lab, monkeypatch):
    episode(lab, "ep", redo={"shots": ["hook"], "why": "dull"}); seen = []
    monkeypatch.setattr(author, "repair", lambda pid, code, D, im, shots, ok: seen.append(([d["shot"] for d in D], ok)) or "new"); monkeypatch.setattr(author, "store", lambda p, c: None)
    assert author.redo("ep", "old", ["hook", "b", "close"]) == ("new", ["b", "close"]) and seen == [(["hook"], ["b", "close"])]
    assert author.redo("ep", "new", ["hook", "b", "close"]) == ("new", ["b", "close"]) and len(seen) == 1
    episode(lab, "plain"); assert author.redo("plain", "x", ["hook"]) == ("x", [])

def test_script_rules():
    assert author.script_errors(script()) == []
    S = script(); S["shots"][1].update(vo="It weighs forty tons & 3 more.", claims=[]); S["shots"][2]["events"][0]["word"] = "absent"; S["shots"][3]["claims"] = ["ghost"]; S["claims"].pop(); E = " ".join(author.script_errors(S))
    for x in ("symbols", "number without a claim", "absent", "ghost", "two different sites", "events" if False else "event word"): assert x in E

# --- quality gate and orchestration
def test_failed_measurements_block_the_package(lab):
    o = lab / "output/p"; o.mkdir(parents=True); (o / "p_en_final.qc.json").write_text(json.dumps({"passed": False, "checks": [{"name": "loudness", "passed": False, "value": "-30", "expected": "-14"}]}))
    assert pipeline.failures("p")[0]["name"] == "loudness"
    with pytest.raises(RuntimeError, match="quality"): uploadkit.kit("elevator", "en", lab / "x") if (lab / "output/elevator").mkdir() or (lab / "output/elevator/elevator_en_final.qc.json").write_text('{"passed": false}') else None

def test_unfinished_episode_comes_first_and_is_finally_abandoned(lab, monkeypatch):
    monkeypatch.setattr(author, "pick_topic", lambda w=None: "new"); episode(lab, "old"); episode(lab, "done", state="ready"); assert auto.next_episode() == "old"
    auto.update("old", resumes=3); assert auto.next_episode() == "new" and author.statuses()["old"]["state"] == "rejected"

def test_each_step_is_skipped_after_a_crash(lab, monkeypatch):
    log = []; crash = [True]; episode(lab, "ep")
    monkeypatch.setattr(author, "make_script", lambda p, s: log.append("script")); monkeypatch.setattr(author, "build_scenes", lambda p: log.append("scenes"))
    def film(p):
        log.append("film")
        if crash.pop() if crash else False: raise OSError("power cut")
    monkeypatch.setattr(author, "draft_film", lambda p: log.append("draft")); monkeypatch.setattr(author, "final_film", film); monkeypatch.setattr(auto, "deliver", lambda p: lab / "ready"); monkeypatch.setattr(pipeline, "soften_ending", lambda p: None)
    assert auto.one() == lab / "ready" and log == ["script", "scenes", "draft", "film", "film"]; s = author.statuses()["ep"]; assert s["state"] == "ready" and s["resumes"] == 1

def test_rejected_topic_moves_on_but_not_forever(lab, monkeypatch):
    n = []
    def pick(w=None): n.append(1); episode(lab, f"e{len(n)}"); return f"e{len(n)}"
    def no(p, s): raise author.Rejected("bad")
    monkeypatch.setattr(author, "pick_topic", pick); monkeypatch.setattr(author, "make_script", no)
    with pytest.raises(RuntimeError, match="3 topics"): auto.one()
    assert {s["state"] for s in author.statuses().values()} == {"rejected"}

def test_missing_quota_leaves_the_episode_untouched(lab, monkeypatch):
    episode(lab, "ep")
    def no(p, s): raise llm.NoProvider("quota")
    monkeypatch.setattr(author, "make_script", no)
    with pytest.raises(llm.NoProvider): auto.one()
    assert author.statuses()["ep"]["state"] == "working" and author.statuses()["ep"]["resumes"] == 0

def test_only_one_studio_at_a_time(lab):
    a = auto.lock(); assert a and auto.lock() is None; a.close(); b = auto.lock(); assert b; b.close()

def test_every_named_sound_exists():
    for n in soundbank.NAMES:
        if n != "none": x = soundbank.synth(audio._S, n, 1.2); assert len(x) and audio.np.isfinite(x).all() and abs(x).max() > .01, n

def test_accepted_shots_cannot_be_changed_by_a_repair(lab, monkeypatch):
    """A changed shared helper is copied for the repaired shot; the accepted one keeps the original, also through an intermediate helper."""
    code = guard.HEADER + "def part(): return 1\n\ndef unit(): return part()\n\ndef shot_a(D, E): unit()\n\ndef shot_b(D, E): unit()\n"; n = []
    monkeypatch.setattr(llm, "ask", lambda *a, **k: n.append(1) or {"patches": [{"function": "part", "code": "def part(): return 2"}]})
    monkeypatch.setattr(author, "brief", lambda p: ""); monkeypatch.setattr(author, "toolbox", lambda: ""); (lab / "cache/p").mkdir(parents=True)
    F = guard.functions(author.repair("p", code, [], [], ["a", "b"], ["a"])); assert len(n) == 1
    assert F["part"] == "def part(): return 1" and F["shot_a"] == "def shot_a(D, E): unit()" and F["part_v2"] == "def part_v2(): return 2" and F["unit_v2"] == "def unit_v2(): return part_v2()" and F["shot_b"] == "def shot_b(D, E): unit_v2()"

@pytest.mark.skipif(sys.platform != "win32", reason="Windows job objects")
def test_exit_code_survives_and_children_die_with_the_studio(tmp_path):
    import subprocess
    beat, go = tmp_path / "beat", "from studio import auto; auto.tie_children(); "
    assert subprocess.run([sys.executable, "-c", go + "import sys; sys.exit(3)"], cwd=core.ROOT).returncode == 3
    kid = f"import time\nwhile True:\n    open({str(beat)!r}, 'w').write(str(time.time())); time.sleep(.1)"
    subprocess.run([sys.executable, "-c", go + f"import subprocess, sys, time, os; subprocess.Popen([sys.executable, '-c', {kid!r}]); time.sleep(2); os._exit(9)"], cwd=core.ROOT)
    time.sleep(.5); a = beat.read_text(); time.sleep(.6); assert beat.read_text() == a

def test_a_correct_script_is_never_lost_and_dead_pages_are_remembered(lab, monkeypatch):
    seen, k = [], [0]
    def ask(prod, role, prompt, shape, images=(), web=False):
        if role == "editor": return {"problems": [{"shot": "hook", "problem": "dull", "suggestion": "s"}]}
        seen.append(prompt); k[0] += 1; return {**script(), "title": f"Version number {k[0]}"}
    monkeypatch.setattr(llm, "ask", ask); monkeypatch.setattr(author, "script_prompt", lambda s: "base"); monkeypatch.setattr(pipeline, "fact_gate", lambda p: None); put = []; monkeypatch.setattr(author, "install_script", lambda p, S: put.append(S["title"]) or [])
    monkeypatch.setattr(author, "evidence_errors", lambda p, S: [] if S["title"].endswith("2") else ["claim c: cannot read https://a.org/x (403); use another"])
    assert author.make_script("p", {})["title"] == "Version number 2" and put[-1] == "Version number 2" and "https://a.org/x" in seen[-1].split("Do not cite")[1]

def test_render_parts_cover_every_frame_once(lab, monkeypatch):
    d = lab / "cache/p"; d.mkdir(parents=True); (d / "timeline.json").write_text(json.dumps({"shots": [{"id": "a", "frames": 7, "duration": 1}, {"id": "b", "frames": 12, "duration": 1}]})); got = []
    monkeypatch.setattr(pipeline, "shot_dir", lambda pid, s, *a: d / s["id"]); monkeypatch.setattr(pipeline.render, "job", lambda p, s, D, out, only, *a: (s, out, only))
    def fake_render(j, log=None):
        j[1].mkdir(exist_ok=True); got.extend((j[0], f) for f in j[2]); [(j[1] / f"{f:05d}.png").write_bytes(b"x") for f in j[2]]
    monkeypatch.setattr(pipeline.render, "render", fake_render)
    for i in range(4): pipeline.render_part("p", i, 4)
    assert sorted(got) == [("a", f) for f in range(7)] + [("b", f) for f in range(12)]

def test_generated_code_never_sees_a_key(lab, monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "x1"); c = [sys.executable, "-c", "import os; print(os.environ.get('CLAUDE_CODE_OAUTH_TOKEN'))"]
    assert "None" in core.run(c, 20) and "x1" in core.run(c, 20, secrets=True)

def test_cloud_finish_never_starts_a_new_topic(lab, monkeypatch):
    monkeypatch.setattr(author, "pick_topic", lambda w=None: pytest.fail("new topic")); episode(lab, "ep", step="final")
    def no(p): raise author.Rejected("bad")
    monkeypatch.setattr(author, "final_film", no); monkeypatch.setattr(pipeline, "soften_ending", lambda p: None)
    with pytest.raises(RuntimeError, match="rejected"): auto.finish()
    assert author.statuses()["ep"]["state"] == "rejected" and auto.waiting() is None

def test_a_broken_studio_stops_instead_of_burning_topics(lab, monkeypatch):
    n = []
    def pick(w=None): n.append(1); episode(lab, f"e{len(n)}"); return f"e{len(n)}"
    def no(p, s): raise TypeError("open() got an unexpected keyword argument")
    monkeypatch.setattr(author, "pick_topic", pick); monkeypatch.setattr(author, "make_script", no)
    with pytest.raises(RuntimeError, match="studio itself"): auto.one()
    S = author.statuses(); assert len(S) == 2 and S["e2"]["state"] == "working" and S["e2"]["resumes"] == 0
    with pytest.raises(RuntimeError, match="studio itself"): auto.one()
    assert len(author.statuses()) == 2

def test_listening_model_accepts_the_installed_audio_library(tmp_path):
    from faster_whisper.audio import decode_audio
    audio.sf.write(tmp_path / "x.wav", [0.0] * 1600, 16000); assert len(decode_audio(str(tmp_path / "x.wav"))) > 1000
