"""Adapters return breach metadata only; never leaked records or passwords."""
import json
import os
import re
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, build_opener, HTTPRedirectHandler


class ProviderError(Exception):
    pass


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


def severity(classes):
    text = " ".join(classes).lower()
    if any(x in text for x in ("credit card", "bank account", "passport", "social security", "health", "medical")):
        return "Critique", "Données financières, de santé ou d’identité sensibles signalées."
    if "password" in text:
        return "Élevée", "Des mots de passe ou informations associées sont signalés ; leur exploitabilité reste à vérifier."
    if classes:
        return "Modérée", "Données personnelles pouvant faciliter le phishing ou l’usurpation."
    return "Indéterminée", "Informations insuffisantes pour estimer la gravité."


def record(name, source, classes, date=None, added=None, verified=False, count=None, domain=None):
    if not isinstance(name, str) or not name or not isinstance(classes, list) or not all(isinstance(c, str) for c in classes):
        raise ProviderError("Format de réponse inattendu.")
    level, reason = severity(classes)
    return dict(name=name, source=source, data_classes=classes, breach_date=date,
                discovered_date=added, verified=verified, records=count, domain=domain,
                severity=level, reason=reason,
                confidence="Fuite vérifiée par la source" if verified else "Vérification non confirmée par la source")


def xon(email):
    data = request_json("https://api.xposedornot.com/v1/breach-analytics?email=" + quote(email, safe=""))
    if data is None:
        return []
    if not isinstance(data, dict) or "ExposedBreaches" not in data:
        raise ProviderError("Format XposedOrNot inattendu.")
    exposed = data["ExposedBreaches"]
    if exposed is None:
        summary = data.get("BreachesSummary")
        if not isinstance(summary, dict) or summary.get("site") != "":
            raise ProviderError("Réponse XposedOrNot incomplète.")
        return []
    if not isinstance(exposed, dict) or not isinstance(exposed.get("breaches_details"), list):
        raise ProviderError("Détails XposedOrNot invalides.")
    results = []
    for item in exposed["breaches_details"]:
        if not isinstance(item, dict) or not isinstance(item.get("xposed_data", ""), str):
            raise ProviderError("Détail XposedOrNot invalide.")
        results.append(record(item.get("breach"), "XposedOrNot", [v.strip() for v in item.get("xposed_data", "").split(";") if v.strip()],
                              date=item.get("xposed_date"), verified=item.get("verified") == "Yes",
                              count=item.get("xposed_records"), domain=item.get("domain")))
    return results


def hibp(email):
    from settings import api_key
    key = api_key().strip()
    if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ProviderError("Ouvrez Configurer et saisissez votre clé HIBP de 32 caractères hexadécimaux.")
    data = request_json("https://haveibeenpwned.com/api/v3/breachedAccount/" + quote(email, safe="") + "?truncateResponse=false", {"hibp-api-key": key})
    if data is None:
        return []
    if not isinstance(data, list):
        raise ProviderError("Format HIBP inattendu.")
    results = []
    for item in data:
        if not isinstance(item, dict):
            raise ProviderError("Détail HIBP invalide.")
        entry = record(item.get("Name"), "Have I Been Pwned", item.get("DataClasses", []),
                       date=item.get("BreachDate"), added=item.get("AddedDate"),
                       verified=item.get("IsVerified") is True, count=item.get("PwnCount"), domain=item.get("Domain"))
        entry["flags"] = [k for k in ("IsFabricated", "IsSpamList", "IsMalware", "IsStealerLog", "IsSensitive", "IsRetired") if item.get(k) is True]
        if item.get("IsFabricated") is True:
            entry["confidence"] = "Jeu de données signalé comme fabriqué : ne prouve pas une fuite de ce compte"
            entry["verified"] = False
        results.append(entry)
    return results


PROVIDERS = {"xon": xon, "hibp": hibp}


def lookup(email, selected):
    sources, findings = [], []
    for name in selected:
        try:
            rows = PROVIDERS[name](email)
            findings.extend(rows)
            sources.append(dict(id=name, status="ok", count=len(rows)))
        except ProviderError as exc:
            sources.append(dict(id=name, status="error", message=str(exc)))
    complete = all(s["status"] == "ok" for s in sources)
    return dict(findings=findings, sources=sources, complete=complete,
                status="matches" if findings else ("no_match" if complete else "inconclusive"))
