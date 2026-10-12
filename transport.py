"""Transport HTTPS des fournisseurs : délais, tailles, redirections, erreurs."""
import json
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler
from errors import ProviderError


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_json(url, headers=None):
    req = Request(url, headers={"User-Agent": "LookMy/0.1 (personal breach check)", **(headers or {})})
    try:
        with build_opener(NoRedirect).open(req, timeout=15) as response:
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ProviderError("Réponse trop volumineuse.")
            return json.loads(raw)
    except HTTPError as exc:
        if exc.code == 404:
            return None
        if exc.code == 429:
            raise ProviderError("Quota atteint. Réessayez plus tard selon les limites du fournisseur.") from None
        if exc.code in (401, 403):
            raise ProviderError("Accès refusé : vérifiez la clé, l’abonnement ou les restrictions du fournisseur.") from None
        raise ProviderError(f"Service indisponible (HTTP {exc.code}).") from None
    except (URLError, socket.timeout, TimeoutError, OSError):
        raise ProviderError("Service injoignable ou délai dépassé.") from None
    except (ValueError, UnicodeError):
        raise ProviderError("Réponse du fournisseur illisible.") from None

