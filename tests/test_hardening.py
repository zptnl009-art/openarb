import contextlib
import io
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from decimal import Decimal
from openarb.adapters import CsvSource
from openarb.cli import DEMO, main
from openarb.core import Quote, Settings, scan
from openarb.stress import stress_report

class HardeningTests(unittest.TestCase):
    def setUp(self):
        self.a = Quote(100,'A','ETH/USDC',99,100,10,10,10)
        self.b = Quote(100,'B','ETH/USDC',110,111,10,10,20)
        self.settings = Settings(1,0,0)

    def test_conflict_order_independent(self):
        conflict = replace(self.b,bid=105)
        for quotes in ([self.a,self.b,conflict],[conflict,self.b,self.a]):
            self.assertEqual(scan(quotes,self.settings,100),[])

    def test_exact_duplicate_is_safe(self):
        self.assertEqual(scan([self.a,self.b,self.b],self.settings,100),scan([self.a,self.b],self.settings,100))

    def test_fresh_observation_clears_old_conflict(self):
        old = replace(self.b,timestamp=99)
        conflict = replace(old,bid=105)
        self.assertEqual(len(scan([old,conflict,self.a,self.b],self.settings,100)),1)

    def test_decimal_bounds(self):
        for value in ('1e999999','1e-999999','1.12345678901234567890123456789'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                Settings(quantity=value)

    def test_bad_labels_and_timestamp(self):
        for kwargs in ({'venue':' A'},{'market':'ETH\nUSDC'},{'timestamp':253402300800}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):
                replace(self.a,**kwargs)

    def test_csv_rejects_bad_header_and_rows(self):
        header=DEMO.read_text().splitlines()[0]
        row=DEMO.read_text().splitlines()[1]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'quotes.csv'
            for content in (header+',venue\n'+row+',B\n',header+'\n'+row+',extra\n',header+'\n'+row.rsplit(',',1)[0]+'\n',header+'\n',header+'\n"unterminated'):
                with self.subTest(content=content):
                    p.write_text(content,encoding='utf-8')
                    with self.assertRaises(ValueError): CsvSource(p).quotes()

    def test_csv_utf8_bom(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'quotes.csv'
            p.write_text(DEMO.read_text(),encoding='utf-8-sig')
            self.assertEqual(CsvSource(p).quotes(),CsvSource(DEMO).quotes())

    def test_snapshot_bound(self):
        quotes=[replace(self.a,venue=f'Venue {i}') for i in range(201)]
        with self.assertRaises(ValueError): scan(quotes,self.settings,100)

class StressTests(unittest.TestCase):
    def test_combined_is_conservative(self):
        quotes=CsvSource(DEMO).quotes()
        report=stress_report(quotes,Settings(),10,5)
        cases=report['scenarios']
        self.assertEqual(cases['baseline']['qualified_routes'],3)
        self.assertLessEqual(cases['combined']['qualified_routes'],cases['higher_slippage']['qualified_routes'])
        self.assertLessEqual(cases['combined']['qualified_routes'],cases['higher_fixed_cost']['qualified_routes'])
        self.assertEqual(report['baseline_routes_surviving_combined'],cases['combined']['qualified_routes'])
        self.assertEqual(report,stress_report(list(reversed(quotes)),Settings(),10,5))

    def test_zero_increment_preserves_baseline(self):
        r=stress_report(CsvSource(DEMO).quotes(),Settings(),0,0)
        self.assertEqual(r['scenarios']['baseline'],r['scenarios']['combined'])
        self.assertEqual(r['survival_ratio'],Decimal(1))

    def test_no_candidates_has_no_ratio(self):
        r=stress_report([],Settings())
        self.assertIsNone(r['survival_ratio'])
        self.assertIsNone(r['scenarios']['combined']['best_indicative_net'])

    def test_invalid_increments(self):
        for slip,cost in ((-1,0),(0,-1),(10000,0)):
            with self.subTest(slip=slip,cost=cost),self.assertRaises(ValueError):
                stress_report([],Settings(),slip,cost)

    def test_cli_json(self):
        buffer=io.StringIO()
        with contextlib.redirect_stdout(buffer):
            main(['stress'])
        self.assertIn('combined',json.loads(buffer.getvalue())['scenarios'])
