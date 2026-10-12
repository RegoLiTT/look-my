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
