import json
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
import app
import providers as p

class Providers(unittest.TestCase):
    def test_severity(self):
        for classes, expected in [([], 'Indéterminée'), (['Emails'], 'Modérée'), (['Passwords'], 'Élevée'), (['Credit cards'], 'Critique')]:
            self.assertEqual(p.severity(classes)[0], expected)
    @patch('providers.request_json')
    def test_xon_metadata(self, request):
        request.return_value = {'ExposedBreaches': {'breaches_details': [{'breach':'Example', 'xposed_data':'Email addresses;Passwords', 'xposed_date':'2020', 'verified':'Yes'}]}}
        row = p.xon('a@example.com')[0]
        self.assertEqual(row['breach_date'], '2020')
        self.assertTrue(row['verified'])
        self.assertEqual(row['severity'], 'Élevée')
    @patch('providers.request_json')
    def test_empty_and_malformed(self, request):
        request.return_value = {'ExposedBreaches':None, 'BreachesSummary': {'site':''}}
        self.assertEqual(p.xon('a@example.com'), [])
        for value in [{}, {'ExposedBreaches':None}, {'ExposedBreaches':{'breaches_details':'oops'}}]:
            request.return_value = value
            with self.assertRaises(p.ProviderError): p.xon('a@example.com')
    @patch.dict('os.environ', {'HIBP_API_KEY':'a'*32})
    @patch('providers.request_json')
    def test_hibp(self, request):
        request.return_value = [{'Name':'Example','DataClasses':['Passwords'],'IsVerified':True,'IsFabricated':True}]
        row = p.hibp('a+b@example.com')[0]
        self.assertFalse(row['verified'])
        self.assertIn('%2B', request.call_args.args[0])
        request.return_value = None
        self.assertEqual(p.hibp('a@example.com'), [])
    def test_partial_failure(self):
        def fail(email): raise p.ProviderError('Quota')
        with patch.dict(p.PROVIDERS, {'xon':lambda e: [], 'hibp':fail}):
            result = p.lookup('a@example.com', ['xon','hibp'])
            self.assertEqual(result['status'], 'inconclusive')
            self.assertFalse(result['complete'])
    def test_transport_errors(self):
        for status in [401,403,429,500,302]:
            with patch('providers.build_opener') as opener:
                opener.return_value.open.side_effect = HTTPError('https://example.com',status,'error',{},None)
                with self.assertRaises(p.ProviderError): p.request_json('https://example.com')
    def test_validation(self):
        valid = dict(email='a@example.com', sources=['xon'], consent=True)
        self.assertEqual(app.validate(valid)[0], 'a@example.com')
        for change in [dict(email='bad'),dict(email='a\n@example.com'),dict(consent=False),dict(sources=[]),dict(sources=['fake']),dict(sources=[{}])]:
            with self.assertRaises(ValueError): app.validate({**valid, **change})

class HTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()
    def test_assets_and_headers(self):
        for path in ['/', '/app.js', '/style.css', '/api/session']:
            with urlopen(self.url+path) as response:
                self.assertEqual(response.status,200)
                self.assertEqual(response.headers['Cache-Control'],'no-store')
                self.assertIn("frame-ancestors 'none'",response.headers['Content-Security-Policy'])
    def test_host_and_origin(self):
        for headers in [{'Host':'evil.example'}, {'Origin':'https://evil.example'}]:
            with self.assertRaises(HTTPError) as exc: urlopen(Request(self.url,headers=headers))
            self.assertEqual(exc.exception.code,403)
    def test_token_and_consent(self):
        for body, headers, expected in [({}, {},403), ({'consent':False},{'X-LookMy-Token':app.TOKEN,'Content-Type':'application/json'},400)]:
            with self.assertRaises(HTTPError) as exc: urlopen(Request(self.url+'/api/check',data=json.dumps(body).encode(),headers=headers))
            self.assertEqual(exc.exception.code,expected)
    @patch('app.lookup', return_value={'findings':[], 'sources':[{'id':'xon','status':'ok','count':0}], 'complete':True,'status':'no_match'})
    def test_search_and_rate_limit(self, lookup):
        app.LAST = 0
        req = Request(self.url+'/api/check', data=json.dumps({'email':'a@example.com','sources':['xon'],'consent':True}).encode(),headers={'Content-Type':'application/json','X-LookMy-Token':app.TOKEN})
        with urlopen(req) as response: self.assertEqual(json.load(response)['status'],'no_match')
        with self.assertRaises(HTTPError) as exc: urlopen(req)
        self.assertEqual(exc.exception.code,429)
        self.assertEqual(lookup.call_count,1)

if __name__ == '__main__': unittest.main()
