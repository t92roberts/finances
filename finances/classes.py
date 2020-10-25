import json
from collections import defaultdict
from datetime import datetime
from statistics import median

from yahoo_fin import stock_info


class Instrument:
    def __init__(self, name='', ticker='', isin='', currency='', growth=0.0):
        self.name = name
        self.ticker = ticker
        self.isin = isin
        self.currency = currency
        self.growth = growth

        self.live_price = -1.0

    def __str__(self):
        return '| Name: ' + self.name + " | Ticker: " + self.ticker + " | ISIN: " + self.isin \
            + " | Currency: " + self.currency + " | Growth: " + \
            str(round(100 * self.growth, 2)) + "% |"

    def get_live_price(self):
        if self.live_price == -1.0:
            self.live_price = stock_info.get_live_price(self.ticker)

        return self.live_price


class Transaction:
    def __init__(self, order="", direction="", depot="", isin="", lots=0, datetime=datetime(9999, 12, 31, 23, 59, 59), price=0.0, exchange_rate=1.0, brokerage=0.0):
        self.order = order
        self.direction = direction.lower()
        self.depot = depot
        self.isin = isin
        self.lots = lots
        self.datetime = datetime
        self.price = price
        self.exchange_rate = exchange_rate
        self.brokerage = brokerage

        self.instrument: Instrument = None

    def __str__(self):
        return "| Order: " + str(self.order) + " | Direction: " + str(self.direction) + " | Depot: " + str(self.depot) \
            + " | ISIN: " + str(self.isin) + " | Lots: " + str(self.lots) + " | Datetime: " + str(self.datetime) \
            + " | Price: " + str(self.price) + " | Exchange rate: " + str(self.exchange_rate) + ", Brokerage: " \
            + str(self.brokerage) + " |"

    def get_settled_value(self):
        if self.direction in ['buy', 'b', 'køb']:
            return self.lots * self.price
        elif self.direction in ['sell', 's', 'sælge']:
            return -self.lots * self.price

    def get_settled_value_settled_exchange_rate(self):
        return self.get_settled_value() * self.exchange_rate

    def get_settled_value_live_exchange_rate(self, live_exchange_rate: float):
        return self.get_settled_value() * live_exchange_rate

    def get_live_value(self, live_price: float):
        return self.lots * live_price

    def get_live_value_live_exchange_rate(self, live_price: float, live_exchange_rate: float):
        return self.get_live_value(live_price) * live_exchange_rate
    
    def set_instrument(self, instrument: Instrument):
        self.instrument = instrument


class InvestmentDepot:
    def __init__(self, name='', id=''):
        self.name = name
        self.id = id

        self.transactions = []

    def __str__(self):
        return "| Name: " + str(self.name) + " | ID: " + str(self.id) + " | Tax Rate: " + " | Transactions: " + str(len(self.transactions)) + " |"

    def add_transaction(self, transaction: Transaction):
        self.transactions.append(transaction)

    def get_instruments(self):
        instruments = set()

        for t in self.transactions:
            instruments.add(t.instrument)

        return list(instruments)

    def get_settled_value_settled_exchange_rate(self):
        return sum(t.get_settled_value_settled_exchange_rate() for t in self.transactions)

    def get_settled_value_live_exchange_rate(self, live_exchange_rate: float):
        return sum(t.get_settled_value_live_exchange_rate(live_exchange_rate) for t in self.transactions)

    def get_live_value_live_exchange_rate(self, live_prices, live_exchange_rate: float):
        return sum(t.get_live_value_live_exchange_rate(live_prices[t.instrument.ticker], live_exchange_rate) for t in self.transactions)

    def get_summary_dkk(self, live_prices):
        invested_dkk = self.get_settled_value_settled_exchange_rate()

        invested_todays_dkk = self.get_settled_value_live_exchange_rate(live_prices['EURDKK=X'])

        fx_change = invested_todays_dkk - invested_dkk

        live_value_dkk = self.get_live_value_live_exchange_rate(live_prices, live_prices['EURDKK=X'])

        diff = live_value_dkk - invested_dkk

        diff_fx_adj = diff + fx_change

        fx_change_perc = fx_change / invested_dkk
        diff_perc = diff / invested_dkk
        diff_fx_adj_perc = diff_fx_adj / live_value_dkk

        return invested_dkk, invested_todays_dkk, fx_change, fx_change_perc, live_value_dkk, diff, diff_perc, diff_fx_adj, diff_fx_adj_perc

    def print_summary_dkk(self, live_prices, rounding=2):
        invested_dkk, invested_todays_dkk, fx_change, fx_change_perc, live_value_dkk, diff, diff_perc, diff_fx_adj, diff_fx_adj_perc = self.get_summary_dkk(
            live_prices=live_prices)

        return "\n" + self.name \
            + "\n| Invested: " + str(round(invested_dkk, rounding)) \
            + " | Live value: " + str(round(live_value_dkk, rounding)) \
            + " | Gain/Loss: " + str(round(diff, rounding)) + " (" + str(round(100 * diff_perc, rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(invested_todays_dkk, rounding)) \
            + " | FX Change: " + str(round(fx_change, rounding)) + " (" + str(round(100 * fx_change_perc, rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(diff_fx_adj, rounding)) + \
            " (" + str(round(100 * diff_fx_adj_perc, rounding)) + "%)"


class InvestmentAccount:
    def __init__(self, name='', depots={}):
        self.name = name
        self.depots = depots

    def get_summary_dkk(self, live_prices):
        total_invested_dkk = 0
        total_invested_todays_dkk = 0
        total_fx_change = 0
        total_live_value_dkk = 0

        for depot in self.depots:
            print(depot.print_summary_dkk(live_prices=live_prices))

            invested_dkk, invested_todays_dkk, fx_change, fx_change_perc, live_value_dkk, diff, diff_perc, diff_fx_adj, diff_fx_adj_perc = depot.get_summary_dkk(
                live_prices=live_prices)

            total_invested_dkk += invested_dkk
            total_invested_todays_dkk += invested_todays_dkk
            total_fx_change += fx_change
            total_live_value_dkk += live_value_dkk

        total_diff = total_live_value_dkk - total_invested_dkk
        total_diff_fx_adj = total_diff + total_fx_change

        total_fx_change_perc = total_fx_change / total_invested_dkk
        total_diff_perc = total_diff / total_invested_dkk
        total_diff_fx_adj_perc = total_diff_fx_adj / total_live_value_dkk

        return total_invested_dkk, total_invested_todays_dkk, total_fx_change, total_fx_change_perc, total_live_value_dkk, total_diff, total_diff_perc, total_diff_fx_adj, total_diff_fx_adj_perc

    def print_summary_dkk(self, live_prices, rounding=2):
        invested_dkk, invested_todays_dkk, fx_change, fx_change_perc, live_value_dkk, diff, diff_perc, diff_fx_adj, diff_fx_adj_perc = self.get_summary_dkk(
            live_prices=live_prices)

        return "\n" + self.name + " (total)" \
            + "\n| Invested: " + str(round(invested_dkk, rounding)) \
            + " | Live value: " + str(round(live_value_dkk, rounding)) \
            + " | Gain/Loss: " + str(round(diff, rounding)) + " (" + str(round(100 * diff_perc, rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(invested_todays_dkk, rounding)) \
            + " | FX Change: " + str(round(fx_change, rounding)) + " (" + str(round(100 * fx_change_perc, rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(diff_fx_adj, rounding)) + \
            " (" + str(round(100 * diff_fx_adj_perc, rounding)) + "%)"
    
class CashAccount:
    def __init__(self, id='', name='', currency='', balance=0.0):
        self.id = id
        self.name = name
        self.currency = currency
        self.balance = balance
    
    def __str__(self):
        return "| ID: " + str(self.id) + " (" + str(self.name) + ") | Balance: " + str(self.balance) + " " + str(self.currency) + " |"