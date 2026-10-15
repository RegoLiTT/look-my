# Look My — Installation : lancement, ZIP et releases

FICHIER DE CONTEXTE GÉNÉRÉ. À donner à une IA sans accès au dépôt. Les sources officielles restent les fichiers indiqués ci-dessous.

## Mission et périmètre
Modifier le lancement, les archives autonomes et leur publication GitHub. Ne publier qu’après succès des deux plateformes.

Ne lis pas tout le dépôt par défaut. Travaille uniquement sur le périmètre fourni. Si une dépendance manque, demande le fichier ou le pack concerné et explique pourquoi. N’invente pas son contenu.

Le serveur est server.Handler et web/ doit rester embarqué. Demander securite si le bind ou les accès changent. Le pack suffit pour comprendre le packaging, mais construire exige le checkout complet.

## Livrable attendu
Rends un patch ou les fichiers complets modifiés avec leurs chemins exacts, les vérifications effectuées et les limites. Ne renvoie pas une simple modification de ce pack : il est régénéré depuis le code. L’utilisateur doit intégrer le patch aux sources puis relancer scripts/ai_packs.py.

## Vérifications
Workflow Windows/Linux : unittest, PyInstaller, smoke.py, package.py. Vérifier les assets et leurs checksums dans la release, sans annoncer un succès sur la seule création du workflow.

# Contrats minimaux entre modules

Application locale Python 3.10+, HTML/CSS/JS natifs. Aucun framework ou CDN. Windows/Linux. Les appels API ne partent qu’après recherche autorisée.

## Interface
Conserver les `id`, `name`, `data-step` et `data-field` existants : app.js/setup.js s’en servent comme points d’accroche. Garder app.js avant setup.js, scripts externes `defer`. Le formulaire check déclenche la recherche ; setup-form pilote la configuration. Un changement d’identifiant exige une mise à jour du JS associé, donc un périmètre INTERFACE.
Les profils ne sont pas des comptes isolés. Téléphone/pseudo non implémentés. Les données fournisseur sont rendues via textContent, jamais innerHTML.

## HTTP local
GET /api/session → {token}. Les requêtes sensibles passent X-LookMy-Token.
GET /api/settings → {version, completed, mode, profiles:[{name,email}], sources, remember, has_key}.
POST /api/settings ← {mode:'single'|'multiple', profiles, sources:['xon'|'hibp'], remember:boolean, key?:string, clear_key?:boolean} → préférences publiques sans clé.
POST /api/reset ← {} → préférences vierges (ne supprime pas une variable d’environnement externe).
POST /api/check ← {email, sources, consent:true} → {findings, sources, complete, status, checked_at}.
Erreur HTTP → {error:message sans secret}. Sans clé, HIBP échoue explicitement. La configuration ne teste pas l’abonnement.

## Résultats
lookup(email, selected) appelle uniquement les sources choisies. Chaque adaptateur renvoie une liste de métadonnées ou lève ProviderError avec message public. Pas d’erreur transformée en liste vide.
findings : {name,source,data_classes,breach_date,discovered_date,verified,records,domain,severity,reason,confidence,flags?}.
sources : {id,status:'ok'|'error',count? ,message?}. status global : matches, no_match ou inconclusive. complete = toutes les sources sélectionnées ont réussi. Aucun dédoublonnage intersources.
scoring.py normalise les métadonnées et estime la gravité ; transport.py borne les appels HTTPS et refuse les redirections. Les URL fournisseur restent fixes.

## Confidentialité / exécution
Bind 127.0.0.1, Host/Origin contrôlés, jeton aléatoire, CSP restrictive, no-store. Une recherche à la fois, minimum 6 s entre recherches. Clé en mémoire seulement ; profils persistés uniquement sur choix explicite. Ni logs sensibles ni historique. Ne jamais commiter de paramètres utilisateurs.
Les binaires embarquent web/ ; tout déplacement de ressources doit être coordonné avec le packaging et les routes statiques.


## Hub local (contrat loopback-frame-v1)
Mode autonome inchangé. `--hub-origin http://127.0.0.1:<port>` autorise uniquement cette origine comme frame-ancestors et charge web/hub-theme.css puis web/embedded.css. Origin/Host, jeton et restrictions de recherche restent propres à Look My. GET /api/health → {id:'look-my', integration:'loopback-frame-v1'}. Avec --hub-origin, première ligne stdout JSON {event:'ready', port:<port réel>}. --hub-parent-pipe arrête le serveur quand stdin ferme. Aucun CORS ni clé transmise au hub.


## Code ciblé
Les empreintes permettent de détecter un contexte devenu ancien avant application d’un patch. Ne pas exécuter ces blocs en bloc : chaque section est un fichier distinct.


### `app.py`
SHA-256 : `3db873a45a0060c70857c7d909ccca0aea0b1063716ebc877707ef2d6951321b`

````python
"""Point d’entrée autonome ou intégré au hub, toujours en loopback."""
import argparse
import json
import threading
import webbrowser
from http.server import ThreadingHTTPServer
from server import Handler
import security


def main():
    parser = argparse.ArgumentParser(description="Look My — vérification locale de fuites par email")
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--hub-origin', help='Origine exacte du hub local autorisé à intégrer l’interface')
    parser.add_argument('--hub-parent-pipe', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.hub_origin and not security.valid_hub_origin(args.hub_origin):
        parser.error('Le hub doit utiliser http://127.0.0.1:<port>.')
    if not 0 <= args.port <= 65535:
        parser.error('Port invalide.')
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    except OSError:
        parser.exit(1, 'Port indisponible. Essayez : python app.py --port 8766\n')
    server.daemon_threads = True
    server.hub_origin = args.hub_origin
    if args.hub_origin:
        print(json.dumps({'event': 'ready', 'port': server.server_port}), flush=True)
    else:
        print(f'Look My : http://127.0.0.1:{server.server_port} — Ctrl+C pour arrêter.', flush=True)
    if not args.no_browser:
        webbrowser.open(f'http://127.0.0.1:{server.server_port}')
    if args.hub_parent_pipe:
        import sys
        def watch_parent():
            sys.stdin.buffer.read(1)
            server.shutdown()
        threading.Thread(target=watch_parent, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
````


### `Lancer-Windows.cmd`
SHA-256 : `854da7f0387ac068419b45d67211c2434ad03df244fea8dde9b9ea4b12dcf7bb`

````bat
@echo off
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 app.py
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python absent. Telechargez le ZIP portable depuis les Releases GitHub.
    start "" "https://github.com/RegoLiTT/look-my/releases/latest"
  ) else (
    python app.py
  )
)
pause
````


### `Lancer-Linux.sh`
SHA-256 : `df87397ffb5b12abcb82fc0413420c6e265c2bf452e7542b447fcec2c0132c76`

````sh
#!/bin/sh
cd -- "$(dirname -- "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  exec python3 app.py
fi
printf '%s\n' 'Python absent. Téléchargez le ZIP portable dans les Releases GitHub.'
````


### `scripts/package.py`
SHA-256 : `d34d24fe486f32859dae454c059a5d0117e456d9b1066618ca643130472e24bc`

````python
"""Run on each target OS after PyInstaller; allowlist package contents."""
from pathlib import Path
import hashlib
import os
import shutil
import sys
import zipfile

kind = 'windows' if sys.platform == 'win32' else 'linux'
folder = Path('dist/LookMy')
shutil.copy('LICENSE', folder / 'LICENSE.txt')
(folder / 'DEMARRER.txt').write_text('LOOK MY\n\nDécompressez entièrement ce dossier.\nWindows : double-cliquez sur LookMy.exe.\nLinux : lancez LookMy (si nécessaire : chmod +x LookMy).\nVotre navigateur ouvre le guide. Python est déjà inclus.\nGardez le dossier _internal à côté du programme.\nFermez la console ou utilisez Ctrl+C pour arrêter.\n\nProfils multiples = personnes suivies localement, pas comptes isolés.\nAucune clé API incluse. Le mode gratuit ne nécessite pas de clé.\n', encoding='utf-8')
archive = Path(f'dist/look-my-{kind}-x64.zip')
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for file in sorted(folder.rglob('*')):
        if file.is_file(): z.write(file, str(Path('LookMy') / file.relative_to(folder)))
Path(str(archive)+'.sha256').write_text(hashlib.sha256(archive.read_bytes()).hexdigest()+'  '+archive.name+'\n')
print(archive)
````


### `scripts/smoke.py`
SHA-256 : `f34615b0d34404cbd45f27b0ebc38434b712fcbf46ba911ad634cb1c04f7b3fb`

````python
"""Verify the built executable serves the embedded UI and wizard API."""
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import urlopen, Request
from urllib.error import URLError

binary = Path('dist/LookMy/LookMy' + ('.exe' if sys.platform == 'win32' else '')).resolve()
with socket.socket() as sock:
    sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]
proc = subprocess.Popen([str(binary), '--no-browser', '--port',str(port)], stdout=subprocess.DEVNULL)
try:
    base = f'http://127.0.0.1:{port}'
    for _ in range(100):
        try:
            with urlopen(base,timeout=1) as response:
                assert b'setup.js' in response.read()
            break
        except URLError:
            if proc.poll() is not None: raise RuntimeError('Executable stopped')
            time.sleep(.1)
    else: raise RuntimeError('Executable startup timed out')
    with urlopen(base+'/api/session') as response: token=json.load(response)['token']
    with urlopen(Request(base+'/api/settings',headers={'X-LookMy-Token':token})) as response:
        assert 'completed' in json.load(response)
    for asset in ['/app.js','/setup.js','/style.css']:
        with urlopen(base+asset) as response: assert response.status == 200
finally:
    proc.terminate(); proc.wait(timeout=10)
print('Built application smoke test passed')
````


### `.github/workflows/release.yml`
SHA-256 : `32e936d310277898000ae1840f64872a0376ec0ae0a12e5789ccd39dee22ebc1`

````yaml
name: Build portable applications
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    strategy:
      fail-fast: false
      matrix:
        os: [windows-latest, ubuntu-22.04]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: python scripts/ai_packs.py --check
      - run: python -m unittest discover -s tests -v
      - run: python -m pip install pyinstaller==6.16.0
      - run: python -m PyInstaller --noconfirm --clean --onedir --name LookMy --add-data "web:web" app.py
      - run: python scripts/smoke.py
      - run: python scripts/package.py
      - uses: actions/upload-artifact@v4
        with:
          name: package-${{ matrix.os }}
          path: |
            dist/*.zip
            dist/*.sha256
  release:
    needs: build
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/download-artifact@v4
        with:
          pattern: package-*
          merge-multiple: true
          path: packages
      - name: Publish downloadable packages
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
          COMMIT_SHA: ${{ github.sha }}
          RUN_NUMBER: ${{ github.run_number }}
        shell: bash
        run: |
          gh release create "v0.2.${RUN_NUMBER}" packages/* --target "$COMMIT_SHA" --title "Look My portable v0.2.${RUN_NUMBER}" --notes "Windows x64 et Linux x64 (glibc 2.35+, par exemple Ubuntu 22.04+). Téléchargez le ZIP adapté, décompressez tout et lancez LookMy. Python est inclus. Guide au premier lancement : profils, sources, clé API facultative. Tests automatisés et démarrage des exécutables validés sur les runners ; API réelles et interface graphique non validées par cette construction."
````


### `hub-tool.json`
SHA-256 : `de4aaa70f9136519c46ceb2e2cccd728012aa15f9096e321ca6903831cd0d6a9`

````text
{
  "schema_version": 1,
  "id": "look-my",
  "name": "look my",
  "description": "Vérifiez l’exposition de votre adresse email dans les fuites connues.",
  "category": "Confidentialité",
  "version": "0.2.1+hub.1",
  "integration": "loopback-frame-v1",
  "entrypoint": "app.py",
  "repository": "https://github.com/RegoLiTT/look-my",
  "upstream_commit": "c0922863c1420be6217556059e7608e263249416"
}
````
