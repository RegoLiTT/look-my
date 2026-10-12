import unittest
from unittest.mock import patch
import providers as p
import scoring

class Providers(unittest.TestCase):
    def test_severity(self):
        for classes, expected in [([], 'Indéterminée'), (['Emails'], 'Modérée'), (['Passwords'], 'Élevée'), (['Credit cards'], 'Critique')]:
            self.assertEqual(scoring.severity(classes)[0], expected)
    @patch('sources.xon.request_json')
    def test_xon_metadata(self, request):
        request.return_value = {'ExposedBreaches': {'breaches_details': [{'breach':'Example', 'xposed_data':'Email addresses;Passwords', 'xposed_date':'2020', 'verified':'Yes'}]}}
        row = p.xon('a@example.com')[0]
        self.assertEqual(row['breach_date'], '2020')
        self.assertTrue(row['verified'])
        self.assertEqual(row['severity'], 'Élevée')
    @patch('sources.xon.request_json')
    def test_empty_and_malformed(self, request):
        request.return_value = {'ExposedBreaches':None, 'BreachesSummary': {'site':''}}
        self.assertEqual(p.xon('a@example.com'), [])
        for value in [{}, {'ExposedBreaches':None}, {'ExposedBreaches':{'breaches_details':'oops'}}]:
            request.return_value = value
            with self.assertRaises(p.ProviderError): p.xon('a@example.com')
    @patch.dict('os.environ', {'HIBP_API_KEY':'a'*32})
    @patch('sources.hibp.request_json')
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

