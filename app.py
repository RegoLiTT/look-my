"""Local-only, dependency-free web entry point. Python 3.10+."""
import argparse
import json
import re
import secrets
import threading
import time
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from providers import lookup
import settings

ROOT = Path(__file__).parent / "web"
TOKEN = secrets.token_urlsafe(32)
LOCK = threading.Lock()
LAST = 0.0


def validate(data):
    if not isinstance(data, dict) or data.get("consent") is not True:
        raise ValueError("Confirmez votre autorisation avant de rechercher.")
    email = data.get("email")
    if not isinstance(email, str):
        raise ValueError("Adresse email requise.")
    email = email.strip()
    if len(email) > 254 or not re.fullmatch(r"[^\s@\x00-\x1f\x7f]+@[^\s@\x00-\x1f\x7f]+\.[^\s@\x00-\x1f\x7f]+", email):
        raise ValueError("Adresse email invalide.")
    selected = data.get("sources")
    if not isinstance(selected, list) or not selected or len(selected) > 2 or any(not isinstance(v, str) or v not in ("xon", "hibp") for v in selected) or len(set(selected)) != len(selected):
        raise ValueError("Sélectionnez une ou deux sources valides.")
    return email, selected


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def log_message(self, *args):
        pass  # Never log emails, keys, request paths or results.

    def reply(self, code, body, mime="application/json; charset=utf-8"):
        raw = json.dumps(body, ensure_ascii=False).encode() if isinstance(body, dict) else body
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(raw)

    def trusted(self):
        port = self.server.server_port
        allowed = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if self.headers.get("Host") not in allowed:
            return False
        origin = self.headers.get("Origin")
        if origin is not None and origin not in {"http://" + host for host in allowed}:
            return False
        return self.headers.get("Sec-Fetch-Site") not in ("cross-site",)

    def do_GET(self):
        if not self.trusted():
            return self.reply(403, {"error": "Origine refusée."})
        if self.path == "/api/session":
            return self.reply(200, {"token": TOKEN})
        if self.path == "/api/settings":
            if not secrets.compare_digest(self.headers.get("X-LookMy-Token", ""), TOKEN):
                return self.reply(403, {"error": "Session refusée."})
            return self.reply(200, settings.load())
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css"), "/setup.js": ("setup.js", "text/javascript")}
        if self.path not in files:
            return self.reply(404, {"error": "Introuvable."})
        file, mime = files[self.path]
        self.reply(200, (ROOT / file).read_bytes(), mime + "; charset=utf-8")

    def do_POST(self):
        global LAST
        if not self.trusted() or not secrets.compare_digest(self.headers.get("X-LookMy-Token", ""), TOKEN):
            return self.reply(403, {"error": "Session refusée. Rechargez la page."})
        if self.path not in ("/api/check", "/api/settings", "/api/reset"):
            return self.reply(404, {"error": "Introuvable."})
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply(415, {"error": "JSON requis."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16384:
                raise ValueError("Requête trop volumineuse ou vide.")
            data = json.loads(self.rfile.read(size))
            if self.path in ("/api/settings", "/api/reset"):
                try:
                    result = settings.reset() if self.path == "/api/reset" else settings.save(data)
                    return self.reply(200, result)
                except ValueError as exc:
                    return self.reply(400, {"error": str(exc)})
                except OSError:
                    return self.reply(500, {"error": "Impossible d’enregistrer les préférences sur cet ordinateur."})
            email, selected = validate(data)
        except (ValueError, UnicodeError):
            return self.reply(400, {"error": "Requête invalide : vérifiez l’email, les sources et le consentement."})
        if not LOCK.acquire(blocking=False):
            return self.reply(429, {"error": "Une recherche est déjà en cours."})
        try:
            if time.monotonic() - LAST < 6:
                return self.reply(429, {"error": "Attendez 6 secondes entre deux recherches."})
            LAST = time.monotonic()
            result = lookup(email, selected)
            result["checked_at"] = datetime.now(timezone.utc).isoformat()
            self.reply(200, result)
        finally:
            LOCK.release()


def main():
    parser = argparse.ArgumentParser(description="Look My — vérification locale de fuites par email")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        parser.exit(1, "Port indisponible. Essayez : python app.py --port 8766\n")
    print(f"Look My : http://127.0.0.1:{server.server_port} — Ctrl+C pour arrêter.")
    if not args.no_browser:
        webbrowser.open(f"http://127.0.0.1:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
