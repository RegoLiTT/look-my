import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
import security
from server import Handler


class HubEmbedding(unittest.TestCase):
    def test_origin_validation_and_default_protection(self):
        for origin in ['http://127.0.0.1:8740', 'http://127.0.0.1:65535']:
            self.assertTrue(security.valid_hub_origin(origin))
        for origin in ['https://evil.example', 'http://127.0.0.1:0', 'http://127.0.0.1:99999', 'http://127.0.0.1:8740/path', "http://127.0.0.1:8740; frame-ancestors *", 'http://localhost:8740']:
            self.assertFalse(security.valid_hub_origin(origin))
            with self.assertRaises(ValueError):
                security.response_headers(origin)
        self.assertIn("frame-ancestors 'none'", security.response_headers()['Content-Security-Policy'])
        self.assertIn('frame-ancestors http://127.0.0.1:8740', security.response_headers('http://127.0.0.1:8740')['Content-Security-Policy'])
        self.assertIn("frame-ancestors 'none'", security.RESPONSE_HEADERS['Content-Security-Policy'])

    def test_standalone_does_not_apply_embedding_theme(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        url = 'http://127.0.0.1:' + str(server.server_port)
        try:
            with urlopen(url) as response:
                self.assertNotIn(b'/embedded.css', response.read())
                self.assertIn("frame-ancestors 'none'", response.headers['Content-Security-Policy'])
            with self.assertRaises(HTTPError) as error:
                urlopen(url + '/embedded.css')
            self.assertEqual(error.exception.code, 404)
        finally:
            server.shutdown(); server.server_close(); thread.join()
