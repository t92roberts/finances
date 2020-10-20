import sys

import unittest
from datetime import datetime
from classes import Account, Instrument, InvestmentDepot, LivePriceMemoised, Transaction


class TestTransaction(unittest.TestCase):
    def setUp(self):
        self.order = "0"
        self.direction = "BUY"
        self.depot = "12345"
        self.isin = "IE123456789"
        self.lots = 1
        self.datetime = datetime(2020, 1, 1, 12, 0, 0)
        self.price = 2.0
        self.exchange_rate = 3.0
        self.brokerage = 4.0

        self.transaction = Transaction(order=self.order, direction=self.direction, depot=self.depot, isin=self.isin, lots=self.lots,
                                       datetime=self.datetime, price=self.price, exchange_rate=self.exchange_rate, brokerage=self.brokerage)

    def test_value(self):
        self.assertEqual(self.transaction.value, self.lots * self.price)

    def test_value_with_costs(self):
        self.assertEqual(self.transaction.value_with_costs,
                         self.lots * self.price + self.brokerage)

    def test_value_dkk(self):
        self.assertEqual(self.transaction.value_dkk,
                         self.lots * self.price * self.exchange_rate)

    def test_value_with_costs_dkk(self):
        self.assertEqual(self.transaction.value_with_costs_dkk, self.lots *
                         self.price * self.exchange_rate + self.brokerage * self.exchange_rate)


if __name__ == '__main__':
    unittest.main()
