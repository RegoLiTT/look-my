"""Non-secret preferences only. API keys stay in process memory."""
import json
import os
from pathlib import Path
import tempfile
import threading

GUARD = threading.RLock()
SESSION_KEY = ''
CURRENT = None

def config_path():
    if os.name == 'nt':
        root = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    else:
        root = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
    return root / 'look-my' / 'settings.json'

def defaults():
    return dict(version=1, completed=False, mode='single', profiles=[], sources=['xon'], remember=False)

def load():
    global CURRENT
    with GUARD:
        if CURRENT is None:
            try:
                raw = json.loads(config_path().read_text(encoding='utf-8'))
                CURRENT = clean(raw)
            except (OSError, ValueError, TypeError):
                CURRENT = defaults()
        return {**CURRENT, 'profiles':[dict(p) for p in CURRENT['profiles']], 'has_key':bool(SESSION_KEY or os.environ.get('HIBP_API_KEY'))}

def clean(data):
    if not isinstance(data, dict) or data.get('mode') not in ('single','multiple'):
        raise ValueError('Choisissez un ou plusieurs profils.')
    profiles = data.get('profiles')
    if not isinstance(profiles,list) or not 1 <= len(profiles) <= 20:
        raise ValueError('Ajoutez entre 1 et 20 profils.')
    if data['mode'] == 'single' and len(profiles) != 1:
        raise ValueError('Le mode individuel nécessite un seul profil.')
    sources = data.get('sources')
    if not isinstance(sources,list) or not sources or any(not isinstance(s,str) or s not in ('xon','hibp') for s in sources) or len(set(sources)) != len(sources):
        raise ValueError('Choisissez des sources valides.')
    from validation import validate
    result = []
    for profile in profiles:
        if not isinstance(profile,dict): raise ValueError('Profil invalide.')
        name = profile.get('name')
        if not isinstance(name,str) or not name.strip() or len(name) > 60:
            raise ValueError('Nom du profil requis, 60 caractères maximum.')
        email, _ = validate(dict(email=profile.get('email'), sources=sources, consent=True))
        result.append(dict(name=name.strip(),email=email))
    if data.get('remember') not in (True,False): raise ValueError('Préférence de sauvegarde invalide.')
    return dict(version=1, completed=True, mode=data['mode'], profiles=result, sources=sources, remember=data['remember'])

def save(data):
    global CURRENT, SESSION_KEY
    if not isinstance(data,dict): raise ValueError('Configuration invalide.')
    config = clean(data)
    key = data.get('key','')
    if not isinstance(key,str): raise ValueError('Clé invalide.')
    key = key.strip()
    if key:
        import re
        if not re.fullmatch(r'[a-fA-F0-9]{32}',key): raise ValueError('La clé HIBP doit contenir 32 caractères hexadécimaux.')
    with GUARD:
        # Atomic persistence; never write the API key.
        saved = {**config, 'profiles':config['profiles'] if config['remember'] else []}
        path = config_path()
        path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        fd, tmp = tempfile.mkstemp(dir=path.parent,prefix='.settings-')
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as stream:
                json.dump(saved,stream,ensure_ascii=False)
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        CURRENT = config
        if data.get('clear_key') is True: SESSION_KEY = ''
        if key: SESSION_KEY = key
        return load()

def reset():
    global CURRENT, SESSION_KEY
    with GUARD:
        config_path().unlink(missing_ok=True)
        CURRENT = defaults()
        SESSION_KEY = ''
        return load()

def api_key():
    with GUARD:
        return SESSION_KEY or os.environ.get('HIBP_API_KEY','')
