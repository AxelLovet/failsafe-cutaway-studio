"""Evidence: a claim counts only if its quotation is really on the page it cites. Checked by program, not by the agent that wrote it."""
import difflib, html, io, ipaddress, re, socket, unicodedata, urllib.request
from html.parser import HTMLParser
from urllib.parse import urlsplit, quote as q_
from .core import DATA, digest

class _Text(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.o, s.skip = [], 0
    def handle_starttag(s, t, a): s.skip += t in ("script", "style", "noscript"); s.o.append(" " if t not in ("b", "i", "em", "strong", "a", "span", "sub", "sup") else "")
    def handle_endtag(s, t): s.skip = max(0, s.skip - (t in ("script", "style", "noscript")))
    def handle_data(s, d): s.skip or s.o.append(d)

def _public(url):
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname: raise ValueError("not a web address")
    if any(not ipaddress.ip_address(i[4][0].split("%")[0]).is_global for i in socket.getaddrinfo(u.hostname, u.port or 443)): raise ValueError("private address refused")
class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(s, req, fp, code, msg, headers, new): _public(new); return super().redirect_request(req, fp, code, msg, headers, new)

def page(url):
    """Readable text of a web page or PDF (cached)."""
    f = DATA / "cache/pages" / f"{digest(url)}.txt"
    if f.exists(): return f.read_text(encoding="utf-8")
    _public(url); r = urllib.request.build_opener(_Redirect).open(urllib.request.Request(q_(url, safe=":/?#[]@!$&'()*+,;=%~"), headers={"User-Agent": "Mozilla/5.0 (compatible; source-check/1.0)", "Accept": "text/html,application/pdf,*/*"}), timeout=30)
    raw = r.read(25_000_000)
    if raw[:5] == b"%PDF-":
        from pypdf import PdfReader
        t = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(raw)).pages[:200])
    else:
        p = _Text(); p.feed(raw.decode(r.headers.get_content_charset() or "utf-8", "replace")); t = "".join(p.o)
    if len(t.strip()) < 200: raise ValueError("page has no readable text")
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, encoding="utf-8"); return t

def tokens(t): return re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", html.unescape(t)).replace("\u00ad", "").lower())
def passage(text, quote, around=60):
    """The surrounding text if the quotation is present (small typographic differences allowed), otherwise None."""
    W, Q = re.findall(r"\S+", text), tokens(quote); idx = [(t, i) for i, w in enumerate(W) for t in tokens(w)]; T = [t for t, _ in idx]
    if len(Q) < 5: return None
    best = (0, 0)
    for s in {i - k for k in range(min(4, len(Q))) for i, t in enumerate(T) if t == Q[k]}:
        if s < 0: continue
        win = T[s:s + len(Q)]; hit = sum(a == b for a, b in zip(win, Q)) / len(Q)
        if .3 < hit < 1: hit = difflib.SequenceMatcher(None, win, Q, autojunk=False).ratio()
        if hit > best[0]: best = (hit, s)
        if hit == 1: break
    if best[0] < .94: return None
    a, b = idx[best[1]][1], idx[min(len(idx) - 1, best[1] + len(Q))][1]
    # figures must match exactly: '8' and '80' are one token apart but not the same fact
    near = T[max(0, best[1] - 3):best[1] + len(Q) + 3]
    return " ".join(W[max(0, a - around):b + around]) if all(t in near for t in Q if t.isdigit()) else None
def verify(claim):
    """(passage, None) or (None, reason)."""
    try: t = page(claim["url"])
    except Exception as e: return None, f"claim {claim['id']}: cannot read {claim['url']} ({type(e).__name__}: {str(e)[:80]}); use another source that opens without login"
    p = passage(t, claim["quote"]); return (p, None) if p else (None, f"claim {claim['id']}: this quotation is not on {claim['url']}; copy 6-35 consecutive words exactly as they appear on the page, or use another source")
