import sys
import unittest
from datetime import datetime

from classes import Account, Instrument, InvestmentDepot, Transaction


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

        self.live_price = 5.0
        self.live_exchange_rate = 6.0

        self.transaction = Transaction(order=self.order, direction=self.direction, depot=self.depot, isin=self.isin, lots=self.lots,
                                        datetime=self.datetime, price=self.price, exchange_rate=self.exchange_rate, brokerage=self.brokerage)

    def test_get_settled_value(self):
        self.assertEqual(self.transaction.get_settled_value(),
                        self.lots * self.price)

    def test_get_settled_value_settled_exchange_rate(self):
        self.assertEqual(self.transaction.get_settled_value_settled_exchange_rate(),
                        self.lots * self.price * self.exchange_rate)

    def test_get_settled_value_live_exchange_rate(self):
        self.assertEqual(self.transaction.get_settled_value_live_exchange_rate(self.live_exchange_rate),
                        self.lots * self.price * self.live_exchange_rate)

    def test_get_live_value(self):
        self.assertEqual(self.transaction.get_live_value(self.live_price), self.lots * self.live_price)
    
    def test_get_live_value_live_exchange_rate(self):
        self.assertEqual(self.transaction.get_live_value_live_exchange_rate(self.live_price, self.live_exchange_rate),
                        self.lots * self.live_price * self.live_exchange_rate)


class TestInvestmentDepot(unittest.TestCase):
    def setUp(self):
        self.test_depot = InvestmentDepot(
            name='test_depot', id='id', tax_rate='normal')

        self.order = "0"
        self.direction = "BUY"
        self.depot = "12345"
        self.isin = "IE123456789"
        self.lots = 1
        self.datetime = datetime(2020, 1, 1, 12, 0, 0)
        self.price = 2.0
        self.exchange_rate = 3.0
        self.brokerage = 4.0

        self.live_price = 5.0
        self.live_exchange_rate = 6.0

        self.transaction_0 = Transaction(order=self.order, direction=self.direction, depot=self.depot, isin=self.isin, lots=self.lots,
                                        datetime=self.datetime, price=self.price, exchange_rate=self.exchange_rate, brokerage=self.brokerage)

        self.transaction_1 = Transaction(order=self.order, direction=self.direction, depot=self.depot, isin=self.isin, lots=self.lots,
                                        datetime=self.datetime, price=self.price, exchange_rate=self.exchange_rate, brokerage=self.brokerage)

        self.test_instrument = Instrument(
            name='test_instrument', isin='IE123456789', ticker='test.de', currency='EUR', growth=1.0)

        self.transaction_0.instrument = self.test_instrument
        self.transaction_1.instrument = self.test_instrument

    def test_add_transaction(self):
        self.test_depot.add_transaction(self.transaction_0)
        self.test_depot.add_transaction(self.transaction_1)

        self.assertEqual(len(self.test_depot.transactions), 2)
        self.assertEqual(self.test_depot.transactions[0], self.transaction_0)
        self.assertEqual(self.test_depot.transactions[1], self.transaction_1)

    def test_get_instruments(self):
        self.test_depot.add_transaction(self.transaction_0)
        self.test_depot.add_transaction(self.transaction_1)

        self.assertEqual(len(self.test_depot.get_instruments()), 1)