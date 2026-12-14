import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from openarb.adapters import CsvSource
from openarb.capture import COINBASE, KRAKEN, capture, normalize, csv_text, public_json
from openarb.core import Settings, scan

CB = {'bids':[['99','5',1]],'asks':[['100','4',1]]}
KR = {'error':[],'result':{'XETHZUSD':{'bids':[['110','3',100]],'asks':[['111','2',100]]}}}
def fake(url):
    return {COINBASE:CB,KRAKEN:KR}[url]

class CaptureTests(unittest.TestCase):
    def test_normalize_coinbase(self):
        q=normalize('Coinbase',CB,100,15)
        self.assertEqual((q.bid,q.ask_size,q.network),(Decimal('99'),Decimal('4'),'cex-custodial'))

    def test_normalize_kraken(self):
        q=normalize('Kraken',KR,100,25)
        self.assertEqual((q.bid_size,q.fee_bps),(Decimal('3'),Decimal('25')))

    def test_capture_round_trip(self):
        receipts=iter([100.1,101.2])
        times=iter([5,6])
        quotes,meta=capture(15,25,fetch=fake,wall=lambda:next(receipts),clock=lambda:next(times))
        self.assertEqual(meta['schema_version'],1)
        self.assertEqual([q.timestamp for q in quotes],[101,101])
        self.assertEqual(meta['sources'][0]['received_unix_seconds'],100.1)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'batch.csv'
            p.write_text(csv_text(quotes),encoding='utf-8')
            self.assertEqual(CsvSource(p).quotes(),quotes)
            self.assertEqual(len(scan(quotes,Settings(),101)),1)

    def test_slow_batch_rejected(self):
        times=iter([0,6])
        with self.assertRaises(ValueError):
            capture(0,0,fetch=fake,wall=lambda:100,clock=lambda:next(times))

    def test_clock_regression_rejected(self):
        times=iter([0,1])
        receipts=iter([101,100])
        with self.assertRaises(ValueError):
            capture(0,0,fetch=fake,wall=lambda:next(receipts),clock=lambda:next(times))

    def test_auction_rejected(self):
        with self.assertRaises(ValueError):
            normalize('Coinbase',{**CB,'auction_mode':True},100,0)

    def test_bad_books_rejected(self):
        for venue,body in [('Coinbase',{}),('Coinbase',{'bids':[],'asks':[]}),('Kraken',{'error':['failure']}),('Kraken',{'error':[],'result':{'BTCUSD':CB}})]:
            with self.subTest(venue=venue,body=body),self.assertRaises(ValueError):
                normalize(venue,body,100,0)

    def test_bad_fee_rejected_before_fetch(self):
        def unexpected(url):
            self.fail('network must not be called')
        with self.assertRaises(ValueError):
            capture(-1,0,fetch=unexpected)

    def test_endpoint_allowlist(self):
        with self.assertRaises(ValueError):
            public_json('https://example.com')
