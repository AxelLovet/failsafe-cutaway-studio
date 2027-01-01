"""One question to a headless agent, one JSON answer. Uses the owner's existing subscriptions through their official command lines; no paid API.
Answers are cached by content, so a resumed episode never asks (or pays quota) twice. A used-up quota is waited out, not treated as a failure."""
import json, os, re, shutil, time
from datetime import datetime, timedelta
from pathlib import Path
from .core import CFG, DATA, checkpoint, digest, run, tx

class Limited(RuntimeError):
    def __init__(s, msg, until): super().__init__(msg); s.until = until
class Unavailable(RuntimeError): "Not installed or not signed in: try the next provider."
class NoProvider(RuntimeError): "No provider can answer without the owner."

C = CFG["llm"]
def retry_at(msg, now=None):
    """Time given in a quota message ('try again at 4:28 PM', 'in 2 hours'), otherwise in one hour."""
    now = now or datetime.now(); m = re.search(r"(?:at|resets)\s+(?:(\w{3})\w*\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(?:\d{4},?\s+)?(?:at\s+)?)?(\d{1,2})(?::(\d\d))?\s*([ap])\.?m", msg, re.I)
    if m:
        h = int(m[3]) % 12 + (12 if m[5].lower() == "p" else 0); t = now.replace(hour=h, minute=int(m[4] or 0), second=30, microsecond=0)
        if m[1]:
            try: t = t.replace(month=datetime.strptime(m[1][:3].title(), "%b").month, day=int(m[2])); t = t if t > now - timedelta(days=60) else t.replace(year=t.year + 1)
            except ValueError: return (now + timedelta(hours=1)).timestamp()
            return t.timestamp()
        return (t if t > now else t + timedelta(days=1)).timestamp()
    d = [(float(a), b[0].lower()) for a, b in re.findall(r"(\d+)\s*(days?|hours?|minutes?|seconds?)", msg, re.I)]
    return (now + timedelta(seconds=sum(a * {"d": 86400, "h": 3600, "m": 60, "s": 1}[b] for a, b in d) + 30 if d else 3600)).timestamp()

def classify(msg):
    if re.search(r"usage limit|rate.?limit|quota|too many requests|\b429\b|hit your .*limit|limit reached", msg, re.I): return Limited(msg[-300:], retry_at(msg))
    if re.search(r"not logged in|log ?in|/login|unauthori[sz]ed|\b401\b|authenticat|expired", msg, re.I): return Unavailable(msg[-300:])
    return RuntimeError(msg[-600:])

def _exe(name, js):
    """The npm shim is a .cmd file, which mangles arguments: call its script with node instead."""
    p = os.environ.get(f"{name.upper()}_BIN") or shutil.which(name)
    if not p: raise Unavailable(f"{name} is not installed")
    s = Path(p).parent / "node_modules" / js
    return [shutil.which("node") or "node", str(s)] if s.exists() else [p]

def codex(d, schema, images, web, effort):
    out, log = d / "out.json", d / "events.jsonl"; w = d / "empty"; w.mkdir(exist_ok=True)
    cmd = [*_exe("codex", "@openai/codex/bin/codex.js"), "exec", "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", *[x for f in ("shell_tool", "unified_exec", "multi_agent", "plugins", "apps", "computer_use", "browser_use", "in_app_browser", "image_generation") for x in ("--disable", f)], "-C", w, "--output-schema", d / "schema.json", "-o", out,
           "-c", f'model_reasoning_effort="{effort}"', "-c", f'web_search="{"live" if web else "disabled"}"', "--json"]
    if C.get("codex_model"): cmd += ["-m", C["codex_model"]]
    for i in images: cmd += ["-i", i]
    err = None
    try: run([*cmd, "-"], C["timeout_s"], log=log, stdin=d / "prompt.txt")
    except RuntimeError as e:
        if type(e) is not RuntimeError: raise          # STOP
        err = e
    ev = []
    for l in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try: ev.append(json.loads(l))
        except ValueError: pass
    bad = [str(e.get("message") or (e.get("error") or {}).get("message")) for e in ev if e.get("type") in ("error", "turn.failed")]
    if err or not out.exists(): raise classify(" ".join(bad) or log.read_text(encoding="utf-8", errors="replace")[-600:] or str(err))
    u = next((e["usage"] for e in reversed(ev) if e.get("usage")), {})
    return json.loads(out.read_text(encoding="utf-8")), u

def claude(d, schema, images, web, effort):
    if web and images: raise ValueError("web access and file access are never given together")
    p = (d / "prompt.txt").read_text(encoding="utf-8")
    if images: p += "\n\nLook at these image files with the Read tool, in this order:\n" + "\n".join(str(i) for i in images)
    (d / "prompt_claude.txt").write_text(p, encoding="utf-8"); tools = ",".join((["WebSearch", "WebFetch"] if web else []) + (["Read"] if images else []))
    cmd = [*_exe("claude", "@anthropic-ai/claude-code/cli.js"), "-p", "--output-format", "json", "--json-schema", json.dumps(schema), "--tools", tools, "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence", "--effort", effort]
    if tools: cmd += ["--allowedTools", tools]
    if images: cmd += ["--add-dir", Path(images[0]).parent]
    m = C.get("claude_model") or {}; m = m.get(d.name.split("_")[1], m.get("default"))
    if m: cmd += ["--model", m] + (["--fallback-model", "sonnet"] if m != "sonnet" else [])
    try: t = run(cmd, C["timeout_s"], stdin=d / "prompt_claude.txt", secrets=True)
    except RuntimeError as e: raise e if type(e) is not RuntimeError else classify(str(e))
    r = json.loads(next(l for l in reversed(t.strip().splitlines()) if l.startswith("{")))
    if r.get("is_error") or not r.get("structured_output"): raise classify(str(r.get("result")))
    return r["structured_output"], r.get("usage", {})

PROVIDERS = {"codex": codex, "claude": claude}

def strict(s):
    """Shorthand to JSON Schema: {'a': str, 'b': [str], 'c': ('x','y')}; every key is required."""
    if s is str: return {"type": "string"}
    if s in (int, float): return {"type": {int: "integer", float: "number"}[s]}
    if s is bool: return {"type": "boolean"}
    if isinstance(s, tuple): return {"type": "string", "enum": list(s)}
    if isinstance(s, list): return {"type": "array", "items": strict(s[0])}
    return {"type": "object", "properties": {k: strict(v) for k, v in s.items()}, "required": list(s), "additionalProperties": False}

def conforms(s, x):
    if isinstance(s, dict): return isinstance(x, dict) and all(k in x and conforms(v, x[k]) for k, v in s.items())
    if isinstance(s, list): return isinstance(x, list) and all(conforms(s[0], v) for v in x)
    if isinstance(s, tuple): return x in s
    return isinstance(x, (int, float) if s is float else s)

def budget_start():
    """Calls wasted by a fault of the studio itself may be left out of the daily count, once, by giving the moment it was repaired."""
    t = C.get("calls_count_from"); return datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp() if t else 0
def ask(prod, role, prompt, shape, images=(), web=False):
    images = [Path(i) for i in images]; key = digest(role, prompt, repr(shape), images, web); cache = DATA / "cache/llm" / f"{role}_{key}.json"
    if cache.exists(): return json.loads(cache.read_text(encoding="utf-8"))
    with tx() as c: used = c.execute("SELECT COUNT(*) FROM runs WHERE task LIKE ? AND status='done' AND started>?", (f"{prod}/llm/%", time.time() - 86400)).fetchone()[0]
    with tx() as c: today = c.execute("SELECT COUNT(*) FROM runs WHERE task LIKE '%/llm/%' AND status='done' AND started>?", (max(time.time() - 86400, budget_start()),)).fetchone()[0]
    if today >= C.get("max_calls_per_day", 10**9): raise NoProvider(f"own daily limit of {today} agent calls reached")
    if used >= C["max_calls_per_episode"]: raise RuntimeError(f"agent call budget of the day used up ({used}) for {prod}")
    d = DATA / "cache/llm" / f"call_{role}_{key}"; d.mkdir(parents=True, exist_ok=True); (d / "prompt.txt").write_text(prompt, encoding="utf-8"); (d / "schema.json").write_text(json.dumps(strict(shape)), encoding="utf-8")
    effort = C["effort"].get(role, C["effort"]["default"]); tries = 0; dead = {}; waited_from = time.time()
    while True:
        limits = []
        for name in C["providers"]:
            if name in dead: continue
            checkpoint(); t0 = time.time(); (d / "events.jsonl").unlink(missing_ok=True); (d / "out.json").unlink(missing_ok=True); err = None
            try:
                x, u = PROVIDERS[name](d, strict(shape), images, web, effort)
                if not conforms(shape, x): raise RuntimeError("answer does not follow the requested structure")
            except Limited as e: err = e; limits.append(e.until)
            except Unavailable as e: err = e; dead[name] = str(e)
            except (RuntimeError, TimeoutError, OSError, ValueError, StopIteration) as e:
                checkpoint(); err = e; tries += 1
            with tx() as c: c.execute("INSERT INTO runs(task,agent,status,started,seconds,cost_chf,error) VALUES(?,?,?,?,?,0,?)", (f"{prod}/llm/{role}", name, "done" if not err else "waiting" if isinstance(err, Limited) else "failed", t0, time.time() - t0, str(err)[-500:] if err else json.dumps(u)))
            if not err:
                tmp = cache.with_suffix(".tmp"); tmp.write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8"); tmp.replace(cache); shutil.rmtree(d, ignore_errors=True)
                print(f"[{role}] {name} {time.time() - t0:.0f}s {u.get('input_tokens', '?')} in / {u.get('output_tokens', '?')} out", flush=True); return x
            print(f"[{role}] {name}: {type(err).__name__} {str(err)[:200]}", flush=True)
        if len(dead) == len(C["providers"]): raise NoProvider(f"no agent available: {dead}")
        if tries >= 4: raise RuntimeError(f"{role}: agents failed {tries} times, last: {err}")
        until = min(limits) if limits else time.time() + 20 * max(1, tries)
        if until - waited_from > C["max_wait_s"]: raise NoProvider(f"quota used up until {datetime.fromtimestamp(until):%d.%m %H:%M}")
        if limits: print(f"[{role}] quota: waiting until {datetime.fromtimestamp(until):%H:%M}", flush=True)
        while time.time() < until: checkpoint(); time.sleep(1)
