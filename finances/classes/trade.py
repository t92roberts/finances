from datetime import datetime

import pandas as pd
from yahoo_fin import stock_info

class Trade:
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


class TradeReader:
    @staticmethod
    def load(file_name=''):
        df_trades = pd.read_csv(file_name)
        trades = []

        instrument_live_prices = {}
        live_exchange_rates = {}

        for index, row in df_trades.iterrows():
            # Cache currency exchange rates
            if row['currency'] not in live_exchange_rates:
                live_exchange_rates[row['currency']] = stock_info.get_live_price(row['currency'] + "DKK=X")
                print(row['currency'] + "DKK=X", live_exchange_rates[row['currency']])
            
            # Cache live instrument prices
            if row['ticker'] not in instrument_live_prices:
                instrument_live_prices[row['ticker']] = stock_info.get_live_price(row['ticker'])
                print(row['ticker'], instrument_live_prices[row['ticker']])

            trades.append(
                Trade(
                    order=row['order'], direction=row['direction'], depot=row['depot'], isin=row['isin'], ticker=row['ticker'],
                    lots=row['lots'], datetime=row['datetime'],
                    price=row['price'], currency=row['currency'], live_price=instrument_live_prices[row['ticker']],
                    exchange_rate=row['exchange_rate'], live_exchange_rate=live_exchange_rates[row['currency']],
                    brokerage=row['brokerage']
                )
            )
        
        return trades
