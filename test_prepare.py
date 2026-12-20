import json
import unittest
from datetime import date
from pathlib import Path

from prepare import aggregate, cents

ORDERS = [(1, date(2022,1,1), 'North'), (2, date(2022,1,2), 'West')]


class DataChecks(unittest.TestCase):
    def test_nonadditive_orders_and_threshold(self):
        data = aggregate(ORDERS, [(1,'A',150,-100),(1,'B',180,-100.01),
                                  (1,'B',110,0),(2,'C',5,None)])
        self.assertEqual(data['orderCounts'], [['2022-01','North',1]])
        self.assertEqual(data['rows'][0][3:], [1,15000,-10000,1,0,10000,1])
        self.assertEqual(data['rows'][1][3:], [2,29000,-10001,1,1,10001,1])
        self.assertEqual(data['excluded'], {'ordersWithoutDetails':0, 'missingProfit':1})

    def test_integrity(self):
        with self.assertRaises(ValueError):
            aggregate(ORDERS*2, [])
        with self.assertRaises(ValueError):
            aggregate(ORDERS, [(3,'A',10,2)])
        with self.assertRaises(ValueError):
            cents("1.001")

    def test_published_totals(self):
        data = json.loads(Path(__file__).with_name('monthly.json').read_text())
        rows = data['rows']
        self.assertEqual(len({tuple(r[:3]) for r in rows}),len(rows))
        self.assertEqual(sum(c for _,_,c in data['orderCounts']),453)
        self.assertEqual(data['excluded'], {'ordersWithoutDetails':46, 'missingProfit':30})
        self.assertEqual(len({r[0] for r in rows}),17)
        for r in rows:
            self.assertTrue(0 <= r[7] <= r[6] <= r[3])
            self.assertTrue(0 < r[9] <= r[3])
        def totals(group):
            return [sum(row[i] for row in group) for i in range(3,9)]
        self.assertEqual(totals(rows),[1170,70936144,10935342,401,196,4018919])
        self.assertEqual(totals([r for r in rows if r[1:3] == ['North','Chairs']]),
                         [60,3456635,641362,20,7,157053])
        self.assertEqual(totals([r for r in rows if r[1:3] == ['East','Phones']]),
                         [60,3675663,338364,27,18,313663])


if __name__ == '__main__':
    unittest.main()
