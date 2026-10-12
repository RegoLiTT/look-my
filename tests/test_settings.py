import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import settings

class Settings(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)/'settings.json'
        self.patch = patch('settings.config_path',return_value=self.path)
        self.patch.start(); settings.CURRENT=None; settings.SESSION_KEY=''
    def tearDown(self):
        self.patch.stop(); self.tmp.cleanup(); settings.CURRENT=None; settings.SESSION_KEY=''
    def config(self, **changes):
        return dict(mode='single',profiles=[dict(name='Test',email='test@example.com')],sources=['xon'],remember=False,**changes)
    def test_first_run(self):
        self.assertFalse(settings.load()['completed'])
    def test_key_never_persisted_or_returned(self):
        result=settings.save(self.config(key='a'*32))
        self.assertTrue(result['has_key'])
        self.assertNotIn('key',result)
        self.assertNotIn('a'*32,self.path.read_text())
        self.assertNotIn('test@example.com',self.path.read_text())
    def test_optional_profiles_restore(self):
        config=self.config();config['remember']=True
        settings.save(config);settings.CURRENT=None
        self.assertTrue(settings.load()['completed'])
        self.assertEqual(settings.load()['profiles'][0]['name'],'Test')
    def test_private_profiles_not_restored(self):
        settings.save(self.config());settings.CURRENT=None
        self.assertFalse(settings.load()['completed'])
    def test_multiple_and_reset(self):
        config=self.config();config.update(mode='multiple',remember=True)
        config['profiles'].append(dict(name='Other',email='other@example.com'))
        self.assertEqual(len(settings.save(config)['profiles']),2)
        settings.reset();self.assertFalse(self.path.exists())
    def test_invalid_inputs(self):
        for field,value in [('mode','bad'),('profiles',[]),('sources',[]),('key','bad')]:
            config=self.config();config[field]=value
            with self.assertRaises(ValueError):settings.save(config)
    def test_disable_remember_removes_profiles(self):
        config=self.config();config['remember']=True;settings.save(config)
        config['remember']=False;settings.save(config)
        self.assertEqual(json.loads(self.path.read_text())['profiles'],[])
    def test_broken_config(self):
        self.path.write_text('{bad')
        self.assertFalse(settings.load()['completed'])
