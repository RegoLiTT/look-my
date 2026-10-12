import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import validation
import transport
import providers as p

class Security(unittest.TestCase):
    def test_transport_errors(self):
        for status in [401,403,429,500,302]:
            with patch('transport.build_opener') as opener:
                opener.return_value.open.side_effect = HTTPError('https://example.com',status,'error',{},None)
                with self.assertRaises(p.ProviderError): transport.request_json('https://example.com')
    def test_validation(self):
        valid = dict(email='a@example.com', sources=['xon'], consent=True)
        self.assertEqual(validation.validate(valid)[0], 'a@example.com')
        for change in [dict(email='bad'),dict(email='a\n@example.com'),dict(consent=False),dict(sources=[]),dict(sources=['fake']),dict(sources=[{}])]:
            with self.assertRaises(ValueError): validation.validate({**valid, **change})

