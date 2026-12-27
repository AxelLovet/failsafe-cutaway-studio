"""Shared state: configuration, SQLite memory, control flags, guarded subprocesses."""
import ctypes, hashlib, json, os, re, shutil, signal, sqlite3, subprocess, sys, time
from contextlib import contextmanager
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"): _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config/studio.json").read_text(encoding="utf-8"))
def _merge(a, b):
    for k, v in b.items(): a[k] = _merge(a.get(k, {}), v) if isinstance(v, dict) else v
    return a
PROFILE = os.environ.get("STUDIO_PROFILE")      # "cloud": config/cloud.json on top of the common settings
if PROFILE: _merge(CFG, json.loads((ROOT / f"config/{PROFILE}.json").read_text(encoding="utf-8")))
DATA = Path(os.environ.get("STUDIO_DATA", CFG["data_dir"]))
CFG["blender"] = os.environ.get("STUDIO_BLENDER", CFG["blender"])
LIMITS = CFG["limits"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, production TEXT, stage TEXT, agent TEXT, status TEXT,
  input_hash TEXT, attempts INTEGER DEFAULT 0, started REAL, finished REAL, seconds REAL, error TEXT);
CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, task TEXT, agent TEXT, status TEXT, started REAL, seconds REAL, cost_chf REAL, error TEXT);
CREATE TABLE IF NOT EXISTS decisions(id INTEGER PRIMARY KEY, ts REAL, title TEXT UNIQUE, choice TEXT, reason TEXT);
CREATE TABLE IF NOT EXISTS qc(id INTEGER PRIMARY KEY, ts REAL, production TEXT, version TEXT, lang TEXT, name TEXT, passed INTEGER, value TEXT, expected TEXT);
CREATE TABLE IF NOT EXISTS defects(id INTEGER PRIMARY KEY, ts REAL, production TEXT, version TEXT, source TEXT, severity TEXT, description TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS connectors(name TEXT PRIMARY KEY, ts REAL, need TEXT, license TEXT, last_push TEXT, stars INTEGER, verdict TEXT, reason TEXT);
"""

class Stopped(RuntimeError):
    """Raised when the owner has pressed STOP."""

def db():
    DATA.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DATA / "studio.db", timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.executescript(SCHEMA)
    return c

@contextmanager
def tx():
    c = db()
    try:
        with c:
            yield c
    finally:
        c.close()

# --- owner controls: plain files, so they work even if the dashboard is dead
def flag(name): return DATA / f"{name}.flag"
def set_flag(name, on):
    DATA.mkdir(parents=True, exist_ok=True)
    flag(name).write_text(str(time.time())) if on else flag(name).unlink(missing_ok=True)

def checkpoint():
    """Block while PAUSE is set; raise if STOP is set."""
    while True:
        if flag("STOP").exists(): raise Stopped("STOP flag is set")
        if not flag("PAUSE").exists(): return
        time.sleep(0.5)

class _MEM(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                ("total", "avail", "tpf", "apf", "tv", "av", "ax")]

def resources():
    if os.name != "nt":
        i = {l.split(":")[0]: int(l.split()[1]) / 2**20 for l in open("/proc/meminfo")}; return {"ram_free_gb": round(i["MemAvailable"], 1), "ram_total_gb": round(i["MemTotal"], 1), "disk_free_gb": round(shutil.disk_usage(DATA if DATA.exists() else ROOT).free / 2**30)}
    m = _MEM(); m.len = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    d = shutil.disk_usage(DATA if DATA.exists() else ROOT)
    return {"ram_free_gb": round(m.avail / 2**30, 1), "ram_total_gb": round(m.total / 2**30, 1), "disk_free_gb": round(d.free / 2**30)}

def check_resources():
    """Disk shortage is an error at once; low memory is usually another program, so wait for it."""
    end = time.time() + LIMITS.get("ram_wait_s", 0)
    while True:
        checkpoint(); r = resources()
        if r["disk_free_gb"] < LIMITS["min_free_disk_gb"]: raise RuntimeError(f"disk too low: {r}")
        if r["ram_free_gb"] >= LIMITS["min_free_ram_gb"]: return
        if time.time() > end: raise RuntimeError(f"RAM too low: {r}")
        time.sleep(5)

def run(cmd, timeout, log=None, progress=None, stall=None, stdin=None, secrets=False):
    """Run a child at below-normal priority, no window; STOP, timeout or stall kills its whole tree.
    progress() returns any value; if it stays unchanged for `stall` seconds the child is considered hung."""
    out = open(log, "ab") if log else subprocess.PIPE
    os_args = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS} if os.name == "nt" else {"start_new_session": True}
    if not secrets: os_args["env"] = {k: v for k, v in os.environ.items() if not re.search(r"TOKEN|SECRET|PASSWORD|API_?KEY|CREDENTIAL", k, re.I)}      # Blender runs agent-written scenes: it never sees a key
    inp = open(stdin, "rb") if stdin else subprocess.DEVNULL
    p = subprocess.Popen([str(c) for c in cmd], stdin=inp, stdout=out, stderr=subprocess.STDOUT, **os_args)
    t0, buf = time.time(), b""; seen, seen_t = None, time.time()
    try:
        while True:
            try:
                buf = p.communicate(timeout=1)[0] or b""
                break
            except subprocess.TimeoutExpired:
                if flag("STOP").exists(): raise Stopped("STOP flag is set")
                if progress:
                    v = progress()
                    if v != seen or flag("PAUSE").exists(): seen, seen_t = v, time.time()
                    elif time.time() - seen_t > stall: raise TimeoutError(f"{Path(str(cmd[0])).name} hung: no progress for {stall}s")
                if time.time() - t0 > timeout: raise TimeoutError(f"{Path(str(cmd[0])).name} exceeded {timeout}s")
    except BaseException:
        if os.name == "nt": subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else:
            try: os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError: pass
        p.wait()
        raise
    finally:
        if log: out.close()
        if stdin: inp.close()
    text = buf.decode("utf-8", "replace")
    if p.returncode: raise RuntimeError(f"{Path(str(cmd[0])).name} exit {p.returncode}: {text[-1500:]}")
    return text

def digest(*items):
    """Fingerprint of values; any Path, however deeply nested, counts by file content and not by name."""
    def flat(x):
        if isinstance(x, Path): return "file:" + hashlib.sha256(x.read_bytes()).hexdigest()
        if isinstance(x, dict): return {str(k): flat(v) for k, v in x.items()}
        return [flat(v) for v in x] if isinstance(x, (list, tuple)) else x
    return hashlib.sha256(json.dumps(flat(items), sort_keys=True, default=str).encode()).hexdigest()[:16]

def decide(title, choice, reason):
    with tx() as c:
        c.execute("INSERT INTO decisions(ts,title,choice,reason) VALUES(?,?,?,?) ON CONFLICT(title) DO UPDATE SET choice=excluded.choice, reason=excluded.reason",
                  (time.time(), title, choice, reason))
