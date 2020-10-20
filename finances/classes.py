import json
from collections import defaultdict
from datetime import datetime
from statistics import median

from yahoo_fin import stock_info


class LivePriceMemoised:
    def __init__(self, ticker=''):
        self.ticker = ticker
        self.live_price = -1.0

    def __str__(self):
        return self.ticker + ":\t" + str(self.get())

    def get(self):
        if self.live_price == -1.0:
            self.live_price = stock_info.get_live_price(self.ticker)

        return self.live_price


class Instrument:
    def __init__(self, name='', ticker='', isin='', currency='', growth=0.0):
        self.name = name
        self.ticker = ticker
        self.isin = isin
        self.currency = currency
        self.growth = growth

    def __str__(self):
        return '| Name: ' + self.name + " | Ticker: " + self.ticker + " | ISIN: " + self.isin \
            + " | Currency: " + self.currency + " | Growth: " + \
            str(round(100 * self.growth, 2)) + "% |"

    def get_live_price(self):
        return stock_info.get_live_price(self.ticker)


class Transaction:
    def __init__(self, order="", direction="", depot="", isin="", lots=0, datetime=datetime(9999, 12, 31, 23, 59, 59), price=0.0, exchange_rate=0.0, brokerage=0.0):
        self.order = order
        self.direction = direction
        self.depot = depot
        self.isin = isin
        self.lots = lots
        self.datetime = datetime
        self.price = price
        self.exchange_rate = exchange_rate
        self.brokerage = brokerage

        self.instrument: Instrument

        if direction.lower() == "buy":
            self.value = lots * price
        elif direction.lower() == "sell":
            self.value = -lots * price

        self.value_with_costs = self.value + brokerage

        self.value_dkk = self.value * exchange_rate
        self.value_with_costs_dkk = self.value_dkk + \
            (brokerage * exchange_rate)

    def __str__(self):
        return "| Order: " + self.order + " | Direction: " + self.direction + " | ISIN: " + self.isin \
            + " | Lots: " + str(self.lots) + " | Datetime: " + str(self.datetime) + " | Price: " + str(self.price) \
            + " | Exchange rate: " + \
            str(self.exchange_rate) + ", Brokerage: " + \
            str(self.brokerage) + " |"

    def get_value_todays_money_dkk(self, live_prices):
        return self.value * live_prices['EURDKK=X']

    def get_live_value(self, live_price: float):
        return self.lots * live_price


class InvestmentDepot:
    def __init__(self, name='', id='', tax_rate=''):
        self.name = name
        self.id = id
        self.tax_rate = tax_rate

        self.transactions = []

    def __str__(self):
        return "| Name: " + self.name + " | ID: " + self.id + " | Tax Rate: " + self.tax_rate \
            + " | Transactions: " + str(len(self.transactions)) + " |"

    def add_transaction(self, transaction: Transaction):
        self.transactions.append(transaction)

    def get_instruments(self):
        instruments = set()

        for t in self.transactions:
            instruments.add(t.instrument)

        return list(instruments)

    def get_amount_invested(self):
        return sum(t.value for t in self.transactions)

    def get_amount_invested_dkk(self):  # without FX adjustment
        return sum(t.value_dkk for t in self.transactions)

    def get_amount_invested_todays_dkk(self, live_prices):  # with FX adjustment
        return sum(t.get_value_todays_money_dkk(live_prices) for t in self.transactions)

    def get_live_value(self, live_prices):
        return sum(t.lots * live_prices[t.instrument.ticker] for t in self.transactions)

    def get_live_value_dkk(self, live_prices):
        return sum(t.lots * live_prices[t.instrument.ticker] * live_prices['EURDKK=X'] for t in self.transactions)

    def get_summary_dkk(self, live_prices):
        invested_dkk = self.get_amount_invested_dkk()

        invested_todays_dkk = self.get_amount_invested_todays_dkk(live_prices)

        fx_change = invested_todays_dkk - invested_dkk

        live_value_dkk = self.get_live_value_dkk(live_prices)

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


class Account:
    def __init__(self, name='', depots={}):
        self.name = name
        self.depots = depots

    def get_summary_dkk(self, live_prices):
        total_invested_dkk = 0
        total_invested_todays_dkk = 0
        total_fx_change = 0
        total_live_value_dkk = 0

        for depot in self.depots.values():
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
