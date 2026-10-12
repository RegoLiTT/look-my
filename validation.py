"""Validation des recherches, sans dépendance au serveur HTTP."""
import re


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

