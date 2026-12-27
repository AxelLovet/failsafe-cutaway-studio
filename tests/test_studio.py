import json, os, subprocess, sys, threading, time, urllib.error, urllib.request
import numpy as np, pytest
from PIL import Image

@pytest.fixture()
def lab(tmp_path, monkeypatch):
    """Isolated data folder: tests never touch production state."""
    from studio import core, pipeline, dashboard
    for m in (core, pipeline, dashboard): monkeypatch.setattr(m, "DATA", tmp_path)
    monkeypatch.setitem(core.LIMITS, "retry_wait_s", 0)
    return tmp_path

def test_step_runs_once_then_reruns_on_change(lab):
    from studio.pipeline import step
    n, out = [], lab / "x"; fn = lambda: (n.append(1), out.write_text("ok"))
    assert step("p", "edit", "k", [1], out, fn) and not step("p", "edit", "k", [1], out, fn) and len(n) == 1
    assert step("p", "edit", "k", [2], out, fn) and len(n) == 2
    out.unlink(); assert step("p", "edit", "k", [2], out, fn) and len(n) == 3

def test_step_retries_are_bounded(lab):
    from studio.core import LIMITS
    from studio.pipeline import step
    n = []
    def bad(): n.append(1); raise ValueError("no")
    with pytest.raises(RuntimeError): step("p", "edit", "k", [1], lab / "x", bad)
    assert len(n) == LIMITS["max_attempts_per_task"]

def test_step_recovers_after_crash_left_running(lab):
    from studio.core import tx
    from studio.pipeline import step
    out = lab / "x"
    with pytest.raises(KeyboardInterrupt): step("p", "edit", "k", [1], out, lambda: (_ for _ in ()).throw(KeyboardInterrupt()))
    with tx() as c: assert c.execute("SELECT status FROM tasks").fetchone()[0] == "running"
    assert step("p", "edit", "k", [1], out, lambda: out.write_text("ok"))

def test_stop_blocks_new_work_and_kills_child_tree(lab):
    from studio import core
    child, kid, par = lab / "alive", lab / "kid.py", lab / "par.py"
    kid.write_text(f"import time\nwhile True:\n    open({str(child)!r}, 'w').write(str(time.time()))\n    time.sleep(.1)\n")
    par.write_text(f"import subprocess, sys\nsubprocess.run([sys.executable, {str(kid)!r}])\n")
    threading.Timer(2.5, core.set_flag, ("STOP", True)).start()
    with pytest.raises(core.Stopped): core.run([sys.executable, par], 30)
    a = child.read_text(); time.sleep(.7); assert child.read_text() == a          # grandchild is dead too
    with pytest.raises(core.Stopped): core.checkpoint()

def test_pause_holds_then_releases(lab):
    from studio import core
    core.set_flag("PAUSE", True); threading.Timer(.8, core.set_flag, ("PAUSE", False)).start(); t = time.time(); core.checkpoint(); assert time.time() - t > .7

def test_stall_and_timeout(lab):
    from studio import core
    with pytest.raises(TimeoutError, match="hung"): core.run([sys.executable, "-c", "import time;time.sleep(30)"], 30, progress=lambda: 1, stall=1)
    with pytest.raises(TimeoutError, match="exceeded"): core.run([sys.executable, "-c", "import time;time.sleep(30)"], 1)

def test_frozen_frames_are_dropped(tmp_path):
    from studio.render import drop_frozen
    r = np.random.default_rng(1); same = r.integers(0, 255, (96, 54, 3), np.uint8)
    for i in range(10): Image.fromarray(r.integers(0, 255, (96, 54, 3), np.uint8) if i < 5 else same).save(tmp_path / f"{i:05d}.png")
    assert drop_frozen(tmp_path) == 4 and len(list(tmp_path.glob("*.png"))) == 6 and drop_frozen(tmp_path) == 0

def test_fact_gate(monkeypatch):
    from studio import audio, pipeline
    P = audio.production("elevator"); pipeline.fact_gate("elevator")
    P["claims"]["otis"]["sources"] = []; monkeypatch.setattr(audio, "production", lambda _: P)
    with pytest.raises(RuntimeError, match="otis"): pipeline.fact_gate("elevator")

def test_alignment_interpolates_misheard_words():
    from studio.audio import align
    w = align("the brake cable held", [("the", 0, .2), ("break", .2, .5), ("cable", .5, .9), ("held", 1., 1.3)], 1.4)
    assert [x[0] for x in w] == ["the", "brake", "cable", "held"] and w[1][1:] == (.2, .5) and all(a[1] <= b[1] for a, b in zip(w, w[1:]))

def test_caption_groups_and_wer():
    from studio.edit import groups
    from studio.qc import wer
    g = groups([(w, 0, 0) for w in "First, most have four to eight steel cables.".split()])
    assert all(len(x) <= 3 and len(" ".join(w[0] for w in x)) <= 14 for x in g) and sum(map(len, g)) == 8
    assert wer("a b c d".split(), "a x c".split()) == .5

def test_only_shots_that_use_the_edited_code_are_invalidated(tmp_path):
    from studio.pipeline import shot_source
    p = tmp_path / "s.py"; src = "X=1\ndef deep(): 1\ndef helper(): deep()\ndef shot_a(D,E): helper()\ndef shot_b(D,E): 1\n"
    p.write_text(src); a, b = shot_source(p, "a"), shot_source(p, "b")
    p.write_text(src.replace("deep(): 1", "deep(): 2")); assert shot_source(p, "a") != a and shot_source(p, "b") == b
    p.write_text(src.replace("X=1", "X=2")); assert shot_source(p, "b") != b

def test_dashboard_controls_and_isolation(lab):
    from studio import core, dashboard
    s = dashboard.ThreadingHTTPServer(("127.0.0.1", 0), dashboard.H); u = f"http://127.0.0.1:{s.server_port}"; threading.Thread(target=s.serve_forever, daemon=True).start()
    def go(path, h={}, m="GET"):
        try: return urllib.request.urlopen(urllib.request.Request(u + path, headers=h, method=m), timeout=5).status
        except urllib.error.HTTPError as e: return e.code
    assert go("/api/state") == 200 and go("/api/state", {"Host": "evil.test"}) == 403
    assert go("/api/stop", {}, "POST") == 403 and not core.flag("STOP").exists()
    assert go("/api/stop", {"X-Studio": "1"}, "POST") == 200 and core.flag("STOP").exists()
    assert go("/api/resume", {"X-Studio": "1"}, "POST") == 200 and not core.flag("STOP").exists()
    (lab / "output/p").mkdir(parents=True); (lab / "output/p/v.mp4").write_bytes(b"x" * 100)
    assert go("/media/p/v.mp4?t=1.5") == 200 and go("/media/p/v.mp4", {"Range": "bytes=10-"}) == 206
    assert go("/media/..%2Fstudio.db") == 404; s.shutdown()

def test_nothing_can_publish_and_no_secrets():
    from studio.core import CFG, LIMITS, ROOT
    assert CFG["publishing"]["enabled"] is False and LIMITS["budget_chf"] == 0
    import re
    for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines():
        p = ROOT / f
        if p.suffix in (".py", ".json", ".md", ".html"): assert not re.search(r"sk-[A-Za-z0-9]{20}|AIza[\w-]{30}|-----BEGIN [A-Z]", p.read_text(encoding="utf-8")), f

def test_rerendered_frames_change_the_edit_fingerprint(tmp_path):
    from studio.pipeline import frames_digest
    f = tmp_path / "00000.png"; f.write_bytes(b"abc"); a = frames_digest(tmp_path); assert a == frames_digest(tmp_path)
    f.write_bytes(b"abd"); os.utime(f, ns=(1, 1)); assert frames_digest(tmp_path) != a

def test_digest_uses_file_content_even_when_nested(tmp_path):
    from studio.core import digest
    f = tmp_path / "a.py"; f.write_text("1"); a = digest([{"k": [f]}]); f.write_text("2"); assert digest([{"k": [f]}]) != a
