import unittest
from decimal import Decimal as D
from dataclasses import replace
from openarb.core import Quote,Settings,scan
from openarb.adapters import CsvSource
from openarb.cli import DEMO
from openarb.replay import replay

class ScannerTests(unittest.TestCase):
    def setUp(self):
        self.buy = Quote(100,'A','ETH/USDC',99,100,10,10,10)
        self.sell = Quote(100,'B','ETH/USDC',110,111,10,10,20,kind='dex')
        self.s = Settings(2,0,1)

    def test_fee_math(self):
        r, = scan([self.buy,self.sell],self.s,100)
        self.assertEqual(r.gross,D('20'))
        self.assertEqual(r.fees,D('0.64'))
        self.assertEqual(r.net,D('18.36'))
        self.assertEqual(r.net_bps,D('918'))

    def test_slippage(self):
        r, = scan([self.buy,self.sell],Settings(2,100,1),100)
        self.assertEqual(r.slippage,D('4.20'))
        self.assertEqual(r.net,D('14.1624'))

    def test_unprofitable_after_costs(self):
        self.assertEqual(scan([self.buy,self.sell],Settings(2,0,30),100),[])

    def test_zero_profit_rejected(self):
        self.assertEqual(scan([self.buy,self.sell],Settings(2,0,'19.36'),100),[])

    def test_depth(self):
        self.assertEqual(scan([self.buy,replace(self.sell,bid_size=1)],self.s,100),[])

    def test_stale_future_skew(self):
        for t in (60,101,90):
            with self.subTest(t=t):
                self.assertEqual(scan([self.buy,replace(self.sell,timestamp=t)],self.s,100),[])

    def test_cross_network(self):
        self.assertEqual(scan([self.buy,replace(self.sell,network='arbitrum')],self.s,100),[])

    def test_cross_market(self):
        self.assertEqual(scan([self.buy,replace(self.sell,market='ETH/USD')],self.s,100),[])

    def test_deduplicates_venue(self):
        self.assertEqual(len(scan([self.buy,replace(self.buy,timestamp=99),self.sell],self.s,100)),1)

    def test_invalid_values(self):
        for value in ('NaN','Infinity','-1','0'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                Settings(quantity=value)
        with self.assertRaises(ValueError): replace(self.buy,ask=1)

    def test_demo_replay(self):
        frames=replay(CsvSource(DEMO).quotes(),Settings())
        self.assertEqual([len(rows) for _,rows in frames],[2,0,1])
        self.assertEqual(frames[0][1][0].buy,'Demo CEX A')

if __name__=='__main__': unittest.main()
