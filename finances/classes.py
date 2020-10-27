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

        if self.direction in ['buy', 'b', 'køb', 'k']:
            self.lots = lots
        elif self.direction in ['sell', 's', 'sælge']:
            self.lots = -lots
        
        self.datetime = datetime
        self.price = price
        self.exchange_rate = exchange_rate
        self.brokerage = brokerage

        self.settled_value = self.lots * self.price
        self.settled_value_settled_exchange_rate = self.settled_value * self.exchange_rate

    def __str__(self):
        return "| Order: " + str(self.order) + " | Direction: " + str(self.direction) + " | Depot: " + str(self.depot) \
            + " | ISIN: " + str(self.isin) + " | Lots: " + str(self.lots) + " | Datetime: " + str(self.datetime) \
            + " | Price: " + str(self.price) + " | Exchange rate: " + str(self.exchange_rate) + ", Brokerage: " \
            + str(self.brokerage) + " |"

    def get_live_value(self):
        return self.lots * self.instrument.live_price

    def get_settled_value_live_exchange_rate(self, live_exchange_rate: float):
        return self.settled_value * live_exchange_rate

    def get_live_value_live_exchange_rate(self, live_exchange_rate: float):
        return self.get_live_value() * live_exchange_rate


class InvestmentDepot:
    def __init__(self, name='', id=''):
        self.name = name
        self.id = id

        self.transactions = []

    def __str__(self):
        return "| Name: " + str(self.name) + " | ID: " + str(self.id) + " | Tax Rate: " + " | Transactions: " + str(len(self.transactions)) + " |"

    def get_instruments(self):
        instruments = set()

        for t in self.transactions:
            instruments.add(t.instrument)

        return list(instruments)

    def get_settled_value_settled_exchange_rate(self):
        return sum(t.settled_value_settled_exchange_rate for t in self.transactions)

    def get_settled_value_live_exchange_rate(self, live_exchange_rate: float):
        return sum(t.get_settled_value_live_exchange_rate(live_exchange_rate) for t in self.transactions)

    def get_live_value_live_exchange_rate(self, live_exchange_rate: float):
        return sum(t.get_live_value_live_exchange_rate(live_exchange_rate) for t in self.transactions)

    def get_summary(self, live_fx_rate=1.0):
        invested_dkk = self.get_settled_value_settled_exchange_rate()

        invested_todays_dkk = self.get_settled_value_live_exchange_rate(live_fx_rate)

        fx_change = invested_todays_dkk - invested_dkk

        live_value_dkk = self.get_live_value_live_exchange_rate(live_fx_rate)

        diff = live_value_dkk - invested_dkk

        diff_fx_adj = diff + fx_change

        fx_change_perc = fx_change / invested_dkk
        diff_perc = diff / invested_dkk
        diff_fx_adj_perc = diff_fx_adj / live_value_dkk

        summary = {}
        summary['invested_dkk'] = invested_dkk
        summary['invested_todays_dkk'] = invested_todays_dkk
        summary['fx_change'] = fx_change
        summary['fx_change_perc'] = fx_change_perc
        summary['live_value_dkk'] = live_value_dkk
        summary['diff'] = diff
        summary['diff_perc'] = diff_perc
        summary['diff_fx_adj'] = diff_fx_adj
        summary['diff_fx_adj_perc'] = diff_fx_adj_perc

        return summary

    def print_summary(self, live_fx_rate=1.0, rounding=2):
        summary = self.get_summary(live_fx_rate)

        return "\n" + self.name \
            + "\n| Invested: " + str(round(summary['invested_dkk'], rounding)) \
            + " | Live value: " + str(round(summary['live_value_dkk'], rounding)) \
            + " | Gain/Loss: " + str(round(summary['diff'], rounding)) + " (" + str(round(100 * summary['diff_perc'], rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(summary['invested_todays_dkk'], rounding)) \
            + " | FX Change: " + str(round(summary['fx_change'], rounding)) + " (" + str(round(100 * summary['fx_change_perc'], rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(summary['diff_fx_adj'], rounding)) + \
            " (" + str(round(100 * summary['diff_fx_adj_perc'], rounding)) + "%)"


class InvestmentAccount:
    def __init__(self, name='', depots={}):
        self.name = name
        self.depots = depots

    def get_summary(self, live_fx_rate=1.0):
        summary = {}
        summary['invested_dkk'] = 0
        summary['invested_todays_dkk'] = 0
        summary['fx_change'] = 0
        summary['live_value_dkk'] = 0

        for depot in self.depots:
            depot_summary = depot.get_summary(live_fx_rate)

            summary['invested_dkk'] += depot_summary['invested_dkk']
            summary['invested_todays_dkk'] += depot_summary['invested_todays_dkk']
            summary['fx_change'] += depot_summary['fx_change']
            summary['live_value_dkk'] += depot_summary['live_value_dkk']

        summary['diff'] = summary['live_value_dkk'] - summary['invested_dkk']
        summary['diff_fx_adj'] = summary['diff'] + summary['fx_change']

        summary['fx_change_perc'] = summary['fx_change'] / summary['invested_dkk']
        summary['diff_perc'] = summary['diff'] / summary['invested_dkk']
        summary['diff_fx_adj_perc'] = summary['diff_fx_adj'] / summary['live_value_dkk']

        return summary

    def print_summary(self, live_fx_rate=1.0, rounding=2):
        for depot in self.depots:
            print(depot.print_summary(live_fx_rate=live_fx_rate, rounding=rounding))
        
        summary = self.get_summary(live_fx_rate)

        return "\n" + self.name + " (total)" \
            + "\n| Invested: " + str(round(summary['invested_dkk'], rounding)) \
            + " | Live value: " + str(round(summary['live_value_dkk'], rounding)) \
            + " | Gain/Loss: " + str(round(summary['diff'], rounding)) + " (" + str(round(100 * summary['diff_perc'], rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(summary['invested_todays_dkk'], rounding)) \
            + " | FX Change: " + str(round(summary['fx_change'], rounding)) + " (" + str(round(100 * summary['fx_change_perc'], rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(summary['diff_fx_adj'], rounding)) + \
            " (" + str(round(100 * summary['diff_fx_adj_perc'], rounding)) + "%)"


class CashAccount:
    def __init__(self, id='', name='', currency='', balance=0.0):
        self.id = id
        self.name = name
        self.currency = currency
        self.balance = balance
    
    def __str__(self):
        return "Cash: " + str(self.name) \
            + "\n| Balance: " + str(self.balance) + " " + str(self.currency) + " |"


class Portfolio:
    def __init__(self, name=''):
        self.name = name

        self.cash_accounts = []
        self.investment_accounts = []
    
    def get_summary(self, live_fx_rate=1.0):
        summary = {'cash_value': 0}

        for cash_account in self.cash_accounts:
            summary['cash_value'] += cash_account.balance

        summary['invested_dkk'] = 0
        summary['invested_todays_dkk'] = 0
        summary['fx_change'] = 0
        summary['live_value_dkk'] = 0

        for investment_account in self.investment_accounts:
            investment_account_summary = investment_account.get_summary(live_fx_rate)

            summary['invested_dkk'] += investment_account_summary['invested_dkk']
            summary['invested_todays_dkk'] += investment_account_summary['invested_todays_dkk']
            summary['fx_change'] += investment_account_summary['fx_change']
            summary['live_value_dkk'] += investment_account_summary['live_value_dkk']

        summary['diff'] = summary['live_value_dkk'] - summary['invested_dkk']
        summary['diff_fx_adj'] = summary['diff'] + summary['fx_change']

        summary['fx_change_perc'] = summary['fx_change'] / summary['invested_dkk']
        summary['diff_perc'] = summary['diff'] / summary['invested_dkk']
        summary['diff_fx_adj_perc'] = summary['diff_fx_adj'] / summary['live_value_dkk']

        return summary

    def print_summary(self, live_fx_rate=1.0, rounding=2):
        for cash_account in self.cash_accounts:
            print(cash_account)

        for investment_account in self.investment_accounts:
            print(investment_account.print_summary(live_fx_rate=live_fx_rate, rounding=rounding))
        
        summary = self.get_summary(live_fx_rate)

        return "\n" + self.name + " (portfolio)" \
            + "\n| Cash: " + str(round(summary['cash_value'], rounding)) \
            + " | Invested: " + str(round(summary['invested_dkk'], rounding)) \
            + " | Live value: " + str(round(summary['live_value_dkk'], rounding)) \
            + " | Gain/Loss: " + str(round(summary['diff'], rounding)) + " (" + str(round(100 * summary['diff_perc'], rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(summary['invested_todays_dkk'], rounding)) \
            + " | FX Change: " + str(round(summary['fx_change'], rounding)) + " (" + str(round(100 * summary['fx_change_perc'], rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(summary['diff_fx_adj'], rounding)) + \
            " (" + str(round(100 * summary['diff_fx_adj_perc'], rounding)) + "%)"