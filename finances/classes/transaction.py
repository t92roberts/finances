from datetime import datetime

class Transaction:
    def __init__(self,
                order="", direction="", depot="", isin="", ticker="", lots=0, datetime=datetime(9999, 12, 31, 23, 59, 59),
                price=0.0, currency="", live_price=0.0,
                exchange_rate=1.0, live_exchange_rate=1.0, brokerage=0.0
                ):
        self.order = order
        self.direction = direction
        self.depot = depot
        self.isin = isin
        self.ticker = ticker
        self.datetime = datetime
        self.brokerage = brokerage

        if self.direction.lower() in ['buy', 'b', 'køb', 'k']:
            self.lots = lots
        elif self.direction.lower() in ['sell', 's', 'sælge']:
            self.lots = -lots

        self.price = price
        self.currency = currency
        self.live_price = live_price

        self.exchange_rate = exchange_rate
        self.live_exchange_rate = live_exchange_rate

        self.settled_value = self.lots * self.price
        self.settled_value_settled_exchange_rate = self.settled_value * self.exchange_rate

        self.live_value = self.lots * self.live_price
        self.settled_value_live_exchange_rate = self.settled_value * self.live_exchange_rate

        self.live_value_live_exchange_rate = self.live_value * self.live_exchange_rate

    def __str__(self):
        return self.direction + " " + str(self.lots) + " * " + self.ticker + " @ " + str(self.price) + " " + self.currency + " (" + str(self.settled_value) + ") on " + str(self.datetime)
