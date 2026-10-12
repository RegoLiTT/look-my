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
