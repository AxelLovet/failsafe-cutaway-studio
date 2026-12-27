"""Owner's control room. Local only: python -m studio.dashboard  ->  http://127.0.0.1:8787"""
import json, mimetypes, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
from .core import CFG, DATA, LIMITS, ROOT, db, flag, resources, set_flag

PORT = 8787
def rows(q, *a):
    c = db()
    try: return [dict(r) for r in c.execute(q, a)]
    finally: c.close()

def progress():
    out = []
    for t in rows("SELECT id,production,started FROM tasks WHERE status='running' AND stage='render'"):
        kind, shot = t["id"].split("/")[-1].split("-", 1); tl = json.loads((DATA / "cache" / t["production"] / "timeline.json").read_text())
        n = next(s["frames"] for s in tl["shots"] if s["id"] == shot); ds = sorted((DATA / "cache" / t["production"] / kind).glob(shot + "_*"), key=lambda p: p.stat().st_mtime)
        fr = list(ds[-1].glob("[0-9]*.png")) if ds else []
        out.append({"shot": shot, "kind": kind, "done": len(fr), "total": n, "idle": round(time.time() - max((f.stat().st_mtime for f in fr), default=time.time()))})
    return out

def state():
    ag = json.loads((ROOT / "studio/agents.json").read_text(encoding="utf-8")); st = {r["agent"]: r for r in rows("SELECT agent, COUNT(*) runs, SUM(status='failed') failed, ROUND(SUM(seconds)) seconds FROM runs GROUP BY agent")}
    live = {r["agent"] for r in rows("SELECT DISTINCT agent FROM tasks WHERE status='running'")}
    for a in ag: a.update(st.get(a["id"], {"runs": 0, "failed": 0, "seconds": 0})); a["active"] = a["id"] in live
    O = DATA / "output"; vids = []
    for v in sorted(O.glob("*/*.mp4"), key=lambda p: -p.stat().st_mtime):
        q = v.with_suffix("").with_suffix(".qc.json"); Q = json.loads(q.read_text(encoding="utf-8")) if q.exists() else None
        vids.append({"name": v.stem, "url": "/media/" + v.relative_to(O).as_posix(), "mb": round(v.stat().st_size / 1e6, 1), "ts": v.stat().st_mtime, "qc": Q})
    pk = [json.loads(p.read_text(encoding="utf-8")) for p in O.glob("*/package.json")]
    return {"stop": flag("STOP").exists(), "pause": flag("PAUSE").exists(), "resources": resources(), "limits": LIMITS, "publishing": CFG["publishing"], "agents": ag, "progress": progress(), "videos": vids,
            "packages": [i for p in pk for i in p["items"]], "tasks": rows("SELECT id,agent,status,attempts,seconds,error,started FROM tasks ORDER BY started DESC LIMIT 60"),
            "errors": rows("SELECT task,agent,status,started,error FROM runs WHERE status!='done' ORDER BY id DESC LIMIT 12"), "decisions": rows("SELECT * FROM decisions ORDER BY id"),
            "connectors": rows("SELECT * FROM connectors ORDER BY verdict,name"),
            "defects": rows("SELECT * FROM defects ORDER BY id DESC"), "cost": rows("SELECT ROUND(SUM(seconds)/3600,2) hours, SUM(cost_chf) chf FROM runs")[0]}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def local(self): return self.headers.get("Host") in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")   # blocks DNS rebinding
    def send(self, code, body, ct="application/json", extra=()):
        if not isinstance(body, bytes): body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store")
        for k, v in extra: self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if not self.local(): return self.send(403, {})
        if self.path == "/": return self.send(200, (ROOT / "studio/dashboard.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/state": return self.send(200, state())
        if self.path.startswith("/media/"): return self.media()
        self.send(404, {})
    def media(self):
        base = (DATA / "output").resolve(); p = (base / unquote(self.path.split("?")[0][7:])).resolve()
        if base not in p.parents or p.suffix not in (".mp4", ".jpg") or not p.is_file(): return self.send(404, {})
        size = p.stat().st_size; m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")); a = int(m[1]) if m else 0; b = min(int(m[2]) if m and m[2] else size - 1, size - 1, a + 4_000_000 if m else size)
        if a >= size: return self.send(416, {})
        with open(p, "rb") as f: f.seek(a); d = f.read(b - a + 1)
        try: self.send(206 if m else 200, d, mimetypes.guess_type(p.name)[0], [("Accept-Ranges", "bytes")] + ([("Content-Range", f"bytes {a}-{b}/{size}")] if m else []))
        except ConnectionError: pass
    def do_POST(self):
        # custom header forces a CORS preflight, so other web pages cannot press these buttons
        if not self.local() or self.headers.get("X-Studio") != "1": return self.send(403, {})
        act = {"/api/stop": ("STOP", True), "/api/pause": ("PAUSE", True), "/api/resume": None}
        if self.path not in act: return self.send(404, {})
        if self.path == "/api/resume": set_flag("STOP", False); set_flag("PAUSE", False)
        else: set_flag(*act[self.path])
        self.send(200, {"ok": True})

if __name__ == "__main__":
    print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
