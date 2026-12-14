import unittest
from threading import Thread
from http.server import ThreadingHTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError
import json
from openarb.server import make_handler
from openarb.adapters import CsvSource
from openarb.cli import DEMO
from openarb.core import Settings

class ServerTests(unittest.TestCase):
    def test_api_and_html(self):
        with ThreadingHTTPServer(('127.0.0.1',0),make_handler(CsvSource(DEMO).quotes(),Settings(),'Synthetic demo')) as s:
            t=Thread(target=s.serve_forever,daemon=True);t.start()
            try:
                url=f'http://127.0.0.1:{s.server_port}'
                with urlopen(url+'/api/replay',timeout=5) as r:
                    d=json.load(r);self.assertEqual(d['mode'],'simulation');self.assertEqual(len(d['frames']),3)
                with urlopen(url,timeout=5) as r:
                    self.assertIn(b'OpenArb',r.read())
                with self.assertRaises(HTTPError) as cm:
                    urlopen(Request(url,headers={'Host':'evil.example'}),timeout=5)
                self.assertEqual(cm.exception.code,403)
            finally:
                s.shutdown();t.join()
