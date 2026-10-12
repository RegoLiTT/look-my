"""Métadonnées communes et gravité indicative, sans appel réseau."""
from errors import ProviderError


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

