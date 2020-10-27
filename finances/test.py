import sys
import unittest
from datetime import datetime

from classes import Instrument, InvestmentDepot, Transaction

class TestTransaction(unittest.TestCase):
    def setUp(self):
        # Instrument test data
        self.instrument_name = "test_instrument"
        self.ticker = "test.de"
        self.isin = "IE123456789"
        self.instrument_currency = "EUR"
        self.growth = 1.0
        self.live_price = 2.0

        self.instrument = Instrument(name=self.instrument_name, ticker=self.ticker, isin=self.isin, currency=self.instrument_currency, growth=self.growth)
        self.instrument.live_price = self.live_price

        # Transaction test data
        self.order_id = "0"
        self.direction = "BUY"
        self.depot = "12345"
        self.lots = 3
        self.datetime = datetime(2020, 1, 1, 12, 0, 0)
        self.price = 4.0
        self.exchange_rate = 5.0
        self.brokerage = 6.0
        self.live_exchange_rate = 7.0

        self.transaction = Transaction(order=self.order_id, direction=self.direction, depot=self.depot, isin=self.isin, lots=self.lots,
                                        datetime=self.datetime, price=self.price, exchange_rate=self.exchange_rate, brokerage=self.brokerage)
        
        self.transaction.instrument = self.instrument

    def test_settled_value(self):
        self.assertEqual(
            self.transaction.settled_value,
            self.lots * self.price
            )
    
    def test_settled_value_settled_exchange_rate(self):
        self.assertEqual(
            self.transaction.settled_value_settled_exchange_rate,
            self.lots * self.price * self.exchange_rate
            )
    
    def test_get_live_value(self):
        self.assertEqual(
            self.transaction.get_live_value(),
            self.lots * self.live_price
            )

    def test_get_settled_value_live_exchange_rate(self):
        self.assertEqual(
            self.transaction.get_settled_value_live_exchange_rate(self.live_exchange_rate),
            self.lots * self.price * self.live_exchange_rate
            )
    
    def test_get_live_value_live_exchange_rate(self):
        self.assertEqual(
            self.transaction.get_live_value_live_exchange_rate(self.live_exchange_rate),
            self.lots * self.live_price * self.live_exchange_rate
            )


class TestInvestmentDepot(unittest.TestCase):
    def setUp(self):
        # Instrument test data
        self.instrument_name = "test_instrument"
        self.ticker = "test.de"
        self.isin = "IE123456789"
        self.instrument_currency = "EUR"
        self.growth = 1.0
        self.live_price = 2.0

        self.instrument = Instrument(name=self.instrument_name, ticker=self.ticker, isin=self.isin, currency=self.instrument_currency, growth=self.growth)
        self.instrument.live_price = self.live_price

        # Transaction test data
        self.order_id = "0"
        self.direction = "BUY"
        self.depot = "12345"
        self.lots = 3
        self.datetime = datetime(2020, 1, 1, 12, 0, 0)
        self.price = 4.0
        self.exchange_rate = 5.0
        self.brokerage = 6.0
        self.live_exchange_rate = 7.0

        self.transaction = Transaction(order=self.order_id, direction=self.direction, depot=self.depot, isin=self.isin, lots=self.lots,
                                        datetime=self.datetime, price=self.price, exchange_rate=self.exchange_rate, brokerage=self.brokerage)
        
        self.transaction.instrument = self.instrument

        self.depot = InvestmentDepot(name="test_depot", id=self.depot)
    
    def test_get_settled_value_settled_exchange_rate(self):
        self.depot.transactions.append(self.transaction)

        self.assertEqual(
            self.depot.get_settled_value_settled_exchange_rate(),
            self.lots * self.price * self.exchange_rate
            )

    def test_get_settled_value_live_exchange_rate(self):
        self.depot.transactions.append(self.transaction)

        self.assertEqual(
            self.depot.get_settled_value_live_exchange_rate(self.live_exchange_rate),
            self.lots * self.price * self.live_exchange_rate
            )

    def test_get_live_value_live_exchange_rate(self):
        self.depot.transactions.append(self.transaction)

        self.assertEqual(
            self.depot.get_live_value_live_exchange_rate(self.live_exchange_rate),
            self.lots * self.live_price * self.live_exchange_rate
            )