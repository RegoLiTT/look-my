"""Orchestration des sources sélectionnées et résultats partiels."""
from errors import ProviderError
from sources.xon import xon
from sources.hibp import hibp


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
