"""Politique locale : origine, session, en-têtes et cadence des recherches."""
import secrets
import threading
import time

TOKEN = secrets.token_urlsafe(32)
CLIENT_TIMEOUT = 10
MAX_REQUEST_BYTES = 16384
RESPONSE_HEADERS = {
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
}


def trusted(headers, port):
    allowed = {f'127.0.0.1:{port}', f'localhost:{port}'}
    if headers.get('Host') not in allowed:
        return False
    origin = headers.get('Origin')
    if origin is not None and origin not in {'http://' + host for host in allowed}:
        return False
    return headers.get('Sec-Fetch-Site') != 'cross-site'


def valid_token(headers):
    return secrets.compare_digest(headers.get('X-LookMy-Token', ''), TOKEN)


class SearchGate:
    def __init__(self):
        self.lock = threading.Lock()
        self.last = 0.0

    def acquire(self):
        """Return a user-facing error or None while holding the lock."""
        if not self.lock.acquire(blocking=False):
            return 'Une recherche est déjà en cours.'
        if time.monotonic() - self.last < 6:
            self.lock.release()
            return 'Attendez 6 secondes entre deux recherches.'
        self.last = time.monotonic()
        return None

    def release(self):
        self.lock.release()


SEARCH_GATE = SearchGate()
