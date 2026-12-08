import unittest
from quant_radar.engines import analyze_ohlcv
class EngineTests(unittest.TestCase):
    def test_score_bounded_and_explainable(self):
        candles=[]
        for i in range(30):
            p=100+i*.01
            candles.append([i,p,p+.2,p-.2,p,1000+(i%5)*50])
        r=analyze_ohlcv(candles,{"priceChangePercent":2,"quoteVolume":1000000})
        self.assertGreaterEqual(r["score"],0); self.assertLessEqual(r["score"],100)
        self.assertEqual(r["tier"],"SILVER" if r["score"]>=45 else "WATCH") if r["score"]<60 else self.assertIn(r["tier"],["GREEN","GOLD"])
        self.assertEqual(len(r["reasons"]),4)
    def test_late_move_rejected(self):
        candles=[[i,100,101,99,100,1000] for i in range(30)]
        r=analyze_ohlcv(candles,{"priceChangePercent":25,"quoteVolume":1000000})
        self.assertTrue(r["late_move"]); self.assertEqual(r["tier"],"REJECTED")
if __name__=="__main__": unittest.main()
