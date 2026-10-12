"""Adaptateur hibp: transforme uniquement les métadonnées de fuite."""
import re
from urllib.parse import quote
from errors import ProviderError
from transport import request_json
from scoring import record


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

