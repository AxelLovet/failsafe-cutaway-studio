"""R&D on MCP connectors: find candidates, gather objective facts, record a verdict. Never installs or runs anything it finds.
python -m studio.connectors <keyword> [keyword...]"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from .core import tx

COPYLEFT = ("GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-3.0")
VERDICTS = ("integrated", "deferred", "rejected", "watch")

def get(url):
    r = urllib.request.Request(url, headers={"User-Agent": "mcp-connector-survey", "Accept": "application/json"})
    with urllib.request.urlopen(r, timeout=15) as f: return json.load(f)

def clean(s, n=160):
    """Descriptions are written by strangers and will be read by agents: one short printable line, nothing else."""
    return "".join(c for c in re.sub(r"\s+", " ", str(s or "")) if c.isprintable())[:n]

def search(keyword, limit=8):
    """Official MCP registry plus GitHub, normalised."""
    q, out = urllib.parse.quote(keyword), []
    try:
        for x in get(f"https://registry.modelcontextprotocol.io/v0/servers?search={q}&limit={limit}&version=latest").get("servers", []):
            s = x.get("server", x); out.append({"source": "registry", "name": clean(s["name"], 90), "repo": clean((s.get("repository") or {}).get("url"), 120), "runs": "local" if s.get("packages") else "remote", "description": clean(s.get("description"))})
    except (urllib.error.URLError, TimeoutError, ValueError) as e: out.append({"source": "registry", "error": clean(e)})
    try:
        for d in get(f"https://api.github.com/search/repositories?q={q}+mcp+in:name,description&sort=stars&per_page={limit}").get("items", []):
            out.append({"source": "github", "name": d["full_name"], "repo": d["html_url"], "runs": "unknown", "description": clean(d["description"])})
    except (urllib.error.URLError, TimeoutError, ValueError) as e: out.append({"source": "github", "error": clean(e)})
    return out

def assess(repo):
    """Objective screening of owner/name. Passing it only means 'worth reading the code', never 'safe'."""
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo): raise ValueError("expected owner/name")
    d = get(f"https://api.github.com/repos/{repo}"); lic = (d.get("license") or {}).get("spdx_id") or "none"
    age = (time.time() - time.mktime(time.strptime(d["pushed_at"][:10], "%Y-%m-%d"))) / 86400; flags = []
    if lic in ("none", "NOASSERTION"): flags.append("no clear licence: commercial use not granted")
    if lic in COPYLEFT: flags.append(f"{lic}: fine as a separate program, do not copy code in")
    if age > 180: flags.append(f"no push for {age:.0f} days")
    if d["archived"]: flags.append("archived")
    if d["stargazers_count"] < 50: flags.append("little used")
    return {"name": d["full_name"], "license": lic, "last_push": d["pushed_at"][:10], "stars": d["stargazers_count"], "flags": flags, "next": "read the code: network calls, process execution, credentials, terms of service"}

def verdict(name, need, choice, reason, facts=None):
    if choice not in VERDICTS: raise ValueError(f"verdict must be one of {VERDICTS}")
    f = facts or {}
    with tx() as c: c.execute("INSERT OR REPLACE INTO connectors VALUES(?,?,?,?,?,?,?,?)", (name, time.time(), need, f.get("license"), f.get("last_push"), f.get("stars"), choice, reason))

if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(f"\n{k}"); [print("  ", r.get("name"), "|", r.get("runs"), "|", r.get("description") or r.get("error")) for r in search(k)]
