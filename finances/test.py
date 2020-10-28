import sys
import unittest
from datetime import datetime

from classes import Instrument, InvestmentDepot, Transaction

class TestTransaction(unittest.TestCase):
    def setUp(self):
        # Transaction test data
        self.order_id = "0"
        self.direction = "BUY"
        self.depot = "12345"
        self.isin = "IE1234567890"
        self.ticker = "ABCD.EF"
        self.lots = 1
        self.datetime = datetime(2020, 1, 1, 12, 0, 0)
        self.price = 2.0
        self.currency = "EUR"
        self.live_price = 3.0
        self.exchange_rate = 4.0
        self.live_exchange_rate = 5.0
        self.brokerage = 6.0

        self.transaction = Transaction(
            order=self.order_id, direction=self.direction, depot=self.depot,
            isin=self.isin, ticker=self.ticker, lots=self.lots, datetime=self.datetime,
            price=self.price, currency=self.currency, live_price=self.live_price,
            exchange_rate=self.exchange_rate, live_exchange_rate=self.live_exchange_rate,
            brokerage=self.brokerage
            )
    
    def test_settled_value(self):
        self.assertEqual(self.transaction.settled_value, self.lots * self.price)
    
    def test_settled_value_settled_exchange_rate(self):
        self.assertEqual(self.transaction.settled_value_settled_exchange_rate, self.lots * self.price * self.exchange_rate)
    
    def test_live_value(self):
        self.assertEqual(self.transaction.live_value, self.lots * self.live_price)

    def test_settled_value_live_exchange_rate(self):
        self.assertEqual(self.transaction.settled_value_live_exchange_rate, self.lots * self.price * self.live_exchange_rate)
    
    def test_live_value_live_exchange_rate(self):
        self.assertEqual(self.transaction.live_value_live_exchange_rate, self.lots * self.live_price * self.live_exchange_rate)
