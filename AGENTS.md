# Look My — point d’entrée IA

Application web locale Windows/Linux, français accessible. Usage pour soi-même/personne consentante. Gratuit + API payantes facultatives. Aucun SaaS.

## Lecture minimale
1. Identifier le domaine demandé avec `ai/README.md` (petite table).
2. Lire `ai/CONTRATS.md`, puis **uniquement** les fichiers du domaine listés dans `ai/manifest.json`.
3. Si un pack `ai/packs/<domaine>.md` a déjà été fourni, il contient consignes, contrats et sources : ne pas tout relire.
4. Étendre le périmètre seulement si une dépendance concrète le nécessite ; expliquer laquelle. Pour un travail transversal ou une reprise générale, consulter docs/HANDOFF.md et README.md.

Ne pas lire tous les packs, README et toute la passation pour un changement de couleurs.

## Invariants communs
- Absence de résultat ≠ absence de fuite. Une erreur ne devient pas un résultat négatif.
- Ne pas inventer dates, certitude, couverture ou identité depuis un prénom.
- Sources visibles, doublons annoncés, pas de données brutes volées/secrets.
- Pas de recherche de masse ou contournement de quotas.
- Aucun secret/profil réel/rapport privé dans Git ; pas de logs sensibles ni historique.
- Profils sur disque seulement sur choix explicite ; clé en mémoire uniquement.
- Préserver loopback, Host/Origin, jeton, CSP et rendu textContent.

## Livraison
Tests ciblés du domaine, puis suite complète pour un changement transversal : `python -m unittest discover -s tests -v`.
Régénérer `python scripts/ai_packs.py`, vérifier `python scripts/ai_packs.py --check`, commiter packs et sources ensemble.
Ne pas modifier les packs manuellement. Adapter le manifeste si un fichier change de nom.
Ne jamais annoncer push, test Windows, visuel ou API réelle sans preuve. Mettre à jour la passation si l’architecture change.
