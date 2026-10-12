import json
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
import server
import security
import providers as p

class HTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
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
        for body, headers, expected in [({}, {},403), ({'consent':False},{'X-LookMy-Token':security.TOKEN,'Content-Type':'application/json'},400)]:
            with self.assertRaises(HTTPError) as exc: urlopen(Request(self.url+'/api/check',data=json.dumps(body).encode(),headers=headers))
            self.assertEqual(exc.exception.code,expected)
    @patch('server.lookup', return_value={'findings':[], 'sources':[{'id':'xon','status':'ok','count':0}], 'complete':True,'status':'no_match'})
    def test_search_and_rate_limit(self, lookup):
        security.SEARCH_GATE.last = 0
        req = Request(self.url+'/api/check', data=json.dumps({'email':'a@example.com','sources':['xon'],'consent':True}).encode(),headers={'Content-Type':'application/json','X-LookMy-Token':security.TOKEN})
        with urlopen(req) as response: self.assertEqual(json.load(response)['status'],'no_match')
        with self.assertRaises(HTTPError) as exc: urlopen(req)
        self.assertEqual(exc.exception.code,429)
        self.assertEqual(lookup.call_count,1)

if __name__ == '__main__': unittest.main()
