import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import blogger_health as audit

def response(code=200, text='<h1>Example</h1>'):
    return {'code': code, 'ms': 1, 'text': text, 'bytes': len(text)}

class AuditTests(unittest.TestCase):
    def run_audit(self, responses):
        with tempfile.TemporaryDirectory() as tmp, patch.object(sys, 'argv', ['audit', '--output', tmp]), patch.object(audit, 'fetch', side_effect=responses) as fetch, patch.object(audit.time, 'sleep'), contextlib.redirect_stdout(io.StringIO()):
            code = audit.main()
            return code, json.loads((Path(tmp) / 'latest.json').read_text()), fetch.call_count

    def test_home_rate_limit_stops_all_later_requests(self):
        code, report, calls = self.run_audit([{**response(429), 'retry_after': '120'}])
        self.assertEqual(calls, 1)
        self.assertEqual(code, 1)
        self.assertFalse(report['audit_complete'])
        self.assertEqual(report['retry_after'], '120')
        self.assertEqual(len(report['skipped_urls']), 3)
        self.assertIsNone(report['legal_pages_in_sitemap']['Privacy Policy'])

    def test_post_rate_limit_stops_remaining_posts(self):
        sitemap = '<urlset>' + ''.join('<url><loc>' + audit.BASE + '/2013/01/' + x + '.html</loc></url>' for x in ['a', 'b', 'c']) + '</urlset>'
        code, report, calls = self.run_audit([response(), response(text=sitemap), response(text='<urlset/>'), response(), response(), response(429)])
        self.assertEqual(calls, 6)
        self.assertEqual(code, 1)
        self.assertEqual(len(report['post_checks']), 2)
        self.assertEqual(report['skipped_urls'], [audit.BASE + '/2013/01/c.html'])

    def test_successful_fetches_remain_successful(self):
        code, report, calls = self.run_audit([response(), response(text='<urlset/>'), response(text='<urlset/>'), response()])
        self.assertEqual(code, 0)
        self.assertTrue(report['audit_complete'])
        self.assertEqual(calls, 4)

    def test_unavailable_sitemap_is_incomplete(self):
        code, report, calls = self.run_audit([response(), response(503), response(text='<urlset/>'), response()])
        self.assertEqual(code, 1)
        self.assertFalse(report['audit_complete'])

if __name__ == '__main__':
    unittest.main()
