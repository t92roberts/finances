import sys
import unittest
from datetime import datetime

from classes import Account, Instrument, InvestmentDepot, Transaction

class TestTransaction(unittest.TestCase):
    def setUp(self):
        self.instrument = Instrument(name="test_instrument", ticker="test.de", isin="IE123456789", currency="EUR", growth=1.0)

        self.transaction = Transaction(order="0", direction="BUY", depot="12345", isin="IE123456789", lots=1,
                                        datetime=datetime(2020, 1, 1, 12, 0, 0), price=2.0, exchange_rate=3.0, brokerage=4.0)

    def test_get_settled_value(self):
        self.assertEqual(self.transaction.get_settled_value(), 1 * 2.0)

    def test_get_settled_value_settled_exchange_rate(self):
        self.assertEqual(self.transaction.get_settled_value_settled_exchange_rate(), 1 * 2.0 * 3.0)

    def test_get_settled_value_live_exchange_rate(self):
        self.assertEqual(self.transaction.get_settled_value_live_exchange_rate(live_exchange_rate=5.0), 1 * 2.0 * 5.0)

    def test_get_live_value(self):
        self.assertEqual(self.transaction.get_live_value(live_price=6.0), 1 * 6.0)
    
    def test_get_live_value_live_exchange_rate(self):
        self.assertEqual(self.transaction.get_live_value_live_exchange_rate(live_price=6.0, live_exchange_rate=5.0),
                        1 * 6.0 * 5.0)
    
    def test_set_instrument(self):
        self.assertIsNone(self.transaction.instrument)
        self.transaction.set_instrument(self.instrument)
        self.assertEqual(self.transaction.instrument, self.instrument)


class TestInvestmentDepot(unittest.TestCase):
    def setUp(self):
        self.instrument = Instrument(name="test_instrument", ticker="test.de", isin="IE123456789", currency="EUR", growth=1.0)

        self.transaction = Transaction(order="0", direction="BUY", depot="12345", isin="IE123456789", lots=1,
                                        datetime=datetime(2020, 1, 1, 12, 0, 0), price=2.0, exchange_rate=3.0, brokerage=4.0)

        self.depot = InvestmentDepot(name="test_depot", id="12345")

    def test_add_transaction(self):
        self.assertListEqual(self.depot.transactions, [])

        self.depot.add_transaction(self.transaction)
        self.assertListEqual(self.depot.transactions, [self.transaction])

    def test_get_instruments(self):
        self.assertListEqual(self.depot.transactions, [])
        self.assertIsNone(self.transaction.instrument)

        self.transaction.set_instrument(self.instrument)
        self.depot.add_transaction(self.transaction)
        self.assertListEqual(self.depot.get_instruments(), [self.instrument])
    
    def test_get_settled_value_settled_exchange_rate(self):
        self.depot.add_transaction(self.transaction)
        self.assertEqual(self.depot.get_settled_value_settled_exchange_rate(), 1 * 2.0 * 3.0)

    def test_get_settled_value_live_exchange_rate(self):
        self.depot.add_transaction(self.transaction)
        self.assertEqual(self.depot.get_settled_value_live_exchange_rate(live_exchange_rate=4.0), 1 * 2.0 * 4.0)

    def test_get_live_value_live_exchange_rate(self):
        self.transaction.set_instrument(self.instrument)
        self.depot.add_transaction(self.transaction)
        self.assertEqual(self.depot.get_live_value_live_exchange_rate(live_prices={self.instrument.ticker: 5.0}, live_exchange_rate=4.0), 1 * 5.0 * 4.0)