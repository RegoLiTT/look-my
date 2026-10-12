"""Generate focused, offline AI context from an explicit source allowlist.

No config discovery, secrets or user data. Run from any working directory.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def build(name, spec):
    parts = [f"# Look My — {spec['title']}\n",
             "FICHIER DE CONTEXTE GÉNÉRÉ. À donner à une IA sans accès au dépôt. Les sources officielles restent les fichiers indiqués ci-dessous.\n",
             "## Mission et périmètre\n" + spec['goal'] + '\n',
             "Ne lis pas tout le dépôt par défaut. Travaille uniquement sur le périmètre fourni. Si une dépendance manque, demande le fichier ou le pack concerné et explique pourquoi. N’invente pas son contenu.\n",
             spec['boundary'] + '\n',
             "## Livrable attendu\nRends un patch ou les fichiers complets modifiés avec leurs chemins exacts, les vérifications effectuées et les limites. Ne renvoie pas une simple modification de ce pack : il est régénéré depuis le code. L’utilisateur doit intégrer le patch aux sources puis relancer scripts/ai_packs.py.\n",
             "## Vérifications\n" + spec['tests'] + '\n',
             (ROOT / 'ai/CONTRATS.md').read_text(encoding='utf-8'),
             '\n## Code ciblé\nLes empreintes permettent de détecter un contexte devenu ancien avant application d’un patch. Ne pas exécuter ces blocs en bloc : chaque section est un fichier distinct.\n']
    for relative in spec['files']:
        path = ROOT / relative
        raw = path.read_bytes()
        lang = {'.py':'python','.js':'javascript','.html':'html','.css':'css','.yml':'yaml','.sh':'sh','.cmd':'bat'}.get(path.suffix,'text')
        parts.append(f"\n### `{relative}`\nSHA-256 : `{hashlib.sha256(raw).hexdigest()}`\n\n````{lang}\n{raw.decode('utf-8').rstrip()}\n````\n")
    return '\n'.join(parts)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Fail if a tracked pack is stale')
    args = parser.parse_args()
    specs = json.loads((ROOT / 'ai/manifest.json').read_text(encoding='utf-8'))
    stale = []
    for name, spec in specs.items():
        content = build(name,spec)
        target = ROOT / 'ai/packs' / f'{name}.md'
        if args.check:
            if not target.exists() or target.read_text(encoding='utf-8') != content:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(content,encoding='utf-8',newline='\n')
    if stale:
        parser.exit(1,'Packs à régénérer : '+', '.join(stale)+'\nExécutez : python scripts/ai_packs.py\n')
    print('Packs IA à jour.' if args.check else '6 packs IA générés dans ai/packs/.')

if __name__ == '__main__':
    main()
