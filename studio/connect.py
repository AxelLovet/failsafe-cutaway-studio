"""Run by the owner, once: connect the channel and put the credential on the clipboard for the GitHub secret YOUTUBE_OAUTH. Nothing secret is displayed or kept.
python -m studio.connect [client_secret.json]"""
import base64, hashlib, http.server, json, secrets, subprocess, sys, urllib.parse, urllib.request, webbrowser
from pathlib import Path
from . import publish
from .youtube import SCOPES, YouTube

def main():
    A = [a for a in sys.argv[1:] if a != "--ici"]; f = Path(A[0]) if A else max((Path.home() / "Downloads").glob("client_secret*.json"), key=lambda p: p.stat().st_mtime, default=None)
    if not f or not f.exists(): print("Fichier client_secret….json introuvable dans Téléchargements. Télécharge-le depuis Google, ou donne son chemin."); return 1
    c = next(iter(json.loads(f.read_text(encoding="utf-8")).values())); state, ver = secrets.token_urlsafe(16), secrets.token_urlsafe(64); got = {}
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(s):
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(s.path).query))
            if q.get("state") == state: got.update(q)
            s.send_response(200); s.send_header("Content-Type", "text/html; charset=utf-8"); s.end_headers(); s.wfile.write("<h2>C'est fait. Retourne dans le terminal.</h2>".encode())
        def log_message(s, *a): pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H); uri = f"http://127.0.0.1:{srv.server_port}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({"client_id": c["client_id"], "redirect_uri": uri, "response_type": "code", "scope": SCOPES, "access_type": "offline", "prompt": "consent select_account", "state": state, "code_challenge": base64.urlsafe_b64encode(hashlib.sha256(ver.encode()).digest()).rstrip(b"=").decode(), "code_challenge_method": "S256"})
    print("Une page Google s'ouvre. Choisis le compte de la chaîne, puis la chaîne Failsafe Cutaway, et autorise les deux droits demandés."); print(url) if "--ici" in sys.argv else webbrowser.open(url)
    while "code" not in got and "error" not in got: srv.handle_request()
    if "error" in got: print("Autorisation refusée :", got["error"]); return 1
    b = urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c["client_secret"], "code": got["code"], "code_verifier": ver, "grant_type": "authorization_code", "redirect_uri": uri}).encode()
    t = json.loads(urllib.request.urlopen(urllib.request.Request(c.get("token_uri", "https://oauth2.googleapis.com/token"), b), timeout=30).read())
    if "refresh_token" not in t or set(SCOPES.split()) - set(t["scope"].split()): print("Il manque un droit : relance et coche les deux cases."); return 1
    secret = json.dumps({"client_id": c["client_id"], "client_secret": c["client_secret"], "refresh_token": t["refresh_token"]}); ch = YouTube(secret).channel()
    if ch["id"] != publish.RULES["channel_id"]: print(f"Mauvaise chaîne : {ch['title']} {ch['handle']}. Relance et choisis {publish.RULES['handle']}."); return 1
    subprocess.run(["clip"], input=secret.encode("ascii"), check=True); print(f"\nChaîne vérifiée : {ch['title']} ({ch['handle']}).\nLe secret est dans le presse-papiers. Colle-le (Ctrl+V) dans le champ « Value » du secret YOUTUBE_OAUTH sur GitHub, puis « Add secret ».")
    input("Quand c'est enregistré, appuie sur Entrée : j'efface le presse-papiers et le fichier téléchargé. "); subprocess.run(["clip"], input=b" "); f.unlink(missing_ok=True); print("Nettoyé. C'est terminé."); return 0
if __name__ == "__main__": sys.exit(main())
