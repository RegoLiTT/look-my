"""Adaptateur xon: transforme uniquement les métadonnées de fuite."""
import re
from urllib.parse import quote
from errors import ProviderError
from transport import request_json
from scoring import record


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

