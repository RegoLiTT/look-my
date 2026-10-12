"""Routes HTTP : relie l’interface aux services, sans règles de sécurité inline."""
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from providers import lookup
from validation import validate
import security
import settings

ROOT = Path(__file__).parent / "web"


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(security.CLIENT_TIMEOUT)

    def log_message(self, *args):
        pass  # Never log emails, keys, request paths or results.

    def reply(self, code, body, mime="application/json; charset=utf-8"):
        raw = json.dumps(body, ensure_ascii=False).encode() if isinstance(body, dict) else body
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(raw)))
        for name, value in security.RESPONSE_HEADERS.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(raw)

    def trusted(self):
        return security.trusted(self.headers, self.server.server_port)

    def do_GET(self):
        if not self.trusted():
            return self.reply(403, {"error": "Origine refusée."})
        if self.path == "/api/session":
            return self.reply(200, {"token": security.TOKEN})
        if self.path == "/api/settings":
            if not security.valid_token(self.headers):
                return self.reply(403, {"error": "Session refusée."})
            return self.reply(200, settings.load())
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css"), "/setup.js": ("setup.js", "text/javascript")}
        if self.path not in files:
            return self.reply(404, {"error": "Introuvable."})
        file, mime = files[self.path]
        self.reply(200, (ROOT / file).read_bytes(), mime + "; charset=utf-8")

    def do_POST(self):
        if not self.trusted() or not security.valid_token(self.headers):
            return self.reply(403, {"error": "Session refusée. Rechargez la page."})
        if self.path not in ("/api/check", "/api/settings", "/api/reset"):
            return self.reply(404, {"error": "Introuvable."})
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply(415, {"error": "JSON requis."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= security.MAX_REQUEST_BYTES:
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
        error = security.SEARCH_GATE.acquire()
        if error:
            return self.reply(429, {"error": error})
        try:
            result = lookup(email, selected)
            result["checked_at"] = datetime.now(timezone.utc).isoformat()
            self.reply(200, result)
        finally:
            security.SEARCH_GATE.release()

