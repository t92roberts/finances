from collections import defaultdict
from datetime import date, datetime
from dateutil.relativedelta import relativedelta


class Instrument:
    def __init__(self, name='', ticker='', isin='', currency='', risk_level='', risk_level_target=0.0, growth=0.0):
        self.name = name
        self.ticker = ticker
        self.isin = isin
        self.currency = currency
        self.risk_level = risk_level
        self.risk_level_target = risk_level_target
        self.growth = growth

    def __str__(self):
        return '| Name: ' + self.name + " | Ticker: " + self.ticker + " | ISIN: " + self.isin \
            + " | Currency: " + self.currency + " | Growth: " + \
            str(round(100 * self.growth, 2)) + "% |"


class Currency:
    def __init__(self, name=''):
        self.name = name

class Transaction:
    def __init__(self,
                 order="", direction="", depot="", isin="", ticker="", lots=0, datetime=datetime(9999, 12, 31, 23, 59, 59),
                 price=0.0, currency="", live_price=0.0,
                 exchange_rate=1.0, live_exchange_rate=1.0, brokerage=0.0):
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


class InvestmentDepot:
    def __init__(self, name='', id=''):
        self.name = name
        self.id = id

        self.transactions = set()

    def __str__(self):
        return "| Name: " + str(self.name) + " | ID: " + str(self.id) + " | Tax Rate: " + " | Transactions: " + str(len(self.transactions)) + " |"
    
    def calculate_instrument_values(self):
        instrument_values = defaultdict(lambda: defaultdict(float))

        for t in self.transactions:
            key = t.instrument

            invested = t.settled_value_settled_exchange_rate
            invested_todays_money = t.settled_value_live_exchange_rate
            live_value = t.live_value_live_exchange_rate
            instrument_values[key]['invested'] += invested
            instrument_values[key]['invested_todays_money'] += invested_todays_money
            instrument_values[key]['live_value'] += live_value

            fx_change = invested_todays_money - invested
            instrument_values[key]['fx_change'] += fx_change

            diff = live_value - invested
            instrument_values[key]['diff'] += diff

            diff_fx_adj = diff + fx_change
            instrument_values[key]['diff_fx_adj'] += diff_fx_adj
        
        return instrument_values

    def calculate_total_values(self):
        total_values = defaultdict(float)

        instrument_values = self.calculate_instrument_values()

        for values in instrument_values.values():
            for key, value in values.items():
                total_values[key] += value

        return total_values

    def add_transactions(self, transactions: list[Transaction]):
        # iterate through transactions, add if matching the depot id
        for t in transactions:
            if t.depot == self.id:
                self.transactions.add(t)
        
        # calculate instrument values and store in object
        self.instrument_values = self.calculate_instrument_values()

        for key in self.instrument_values.keys():
            self.instrument_values[key]['fx_change_perc'] = self.instrument_values[key]['fx_change'] / self.instrument_values[key]['invested']
            self.instrument_values[key]['diff_perc'] = self.instrument_values[key]['diff'] / self.instrument_values[key]['invested']
            self.instrument_values[key]['diff_fx_adj_perc'] = self.instrument_values[key]['diff_fx_adj'] / self.instrument_values[key]['live_value']

        self.total_values = self.calculate_total_values()

        self.total_values['fx_change_perc'] = self.total_values['fx_change'] / self.total_values['invested']
        self.total_values['diff_perc'] = self.total_values['diff'] / self.total_values['invested']
        self.total_values['diff_fx_adj_perc'] = self.total_values['diff_fx_adj'] / self.total_values['live_value']
    
    def instruments(self):
        instruments = set()

        for t in self.transactions:
            instruments.add(t.instrument)
        
        return instruments

    def print_instrument_values(self, rounding=2):
        output = "\n" + self.id + " (" + self.name + ")"

        for key in self.instrument_values.keys():
            output += \
                "\n\n" + key.name + " (" + key.ticker + ")" + \
                "\n| Invested: " + str(round(self.instrument_values[key]['invested'], rounding)) \
                + " | Live value: " + str(round(self.instrument_values[key]['live_value'], rounding)) \
                + " | Gain/Loss: " + str(round(self.instrument_values[key]['diff'], rounding)) + " (" + str(round(100 * self.instrument_values[key]['diff_perc'], rounding)) + "%)" \
                + "\n| Invested (FX adj): " + str(round(self.instrument_values[key]['invested_todays_money'], rounding)) \
                + " | FX Change: " + str(round(self.instrument_values[key]['fx_change'], rounding)) + " (" + str(round(100 * self.instrument_values[key]['fx_change_perc'], rounding)) + "%)" \
                + " | Gain/Loss (FX adj): " + str(round(self.instrument_values[key]['diff_fx_adj'], rounding)) + \
                " (" + str(round(100 * self.instrument_values[key]['diff_fx_adj_perc'], rounding)) + "%)"

        return output

    def print_total_values(self, rounding=2):
        output = "\n\n" + self.id + " (" + self.name + ")"

        output += \
            "\n| Invested: " + str(round(self.total_values['invested'], rounding)) \
            + " | Live value: " + str(round(self.total_values['live_value'], rounding)) \
            + " | Gain/Loss: " + str(round(self.total_values['diff'], rounding)) + " (" + str(round(100 * self.total_values['diff_perc'], rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(self.total_values['invested_todays_money'], rounding)) \
            + " | FX Change: " + str(round(self.total_values['fx_change'], rounding)) + " (" + str(round(100 * self.total_values['fx_change_perc'], rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(self.total_values['diff_fx_adj'], rounding)) + \
            " (" + str(round(100 * self.total_values['diff_fx_adj_perc'], rounding)) + "%)"

        return output


class InvestmentAccount:
    def calculate_instrument_values(self):
        instrument_values = defaultdict(lambda: defaultdict(float))

        for depot in self.depots:
            depot_instrument_values = depot.instrument_values

            for key in depot_instrument_values.keys():
                instrument_values[key]['invested'] += depot_instrument_values[key]['invested']
                instrument_values[key]['invested_todays_money'] += depot_instrument_values[key]['invested_todays_money']
                instrument_values[key]['live_value'] += depot_instrument_values[key]['live_value']
                instrument_values[key]['fx_change'] += depot_instrument_values[key]['fx_change']
                instrument_values[key]['diff'] += depot_instrument_values[key]['diff']
                instrument_values[key]['diff_fx_adj'] += depot_instrument_values[key]['diff_fx_adj']

        return instrument_values

    def calculate_total_values(self):
        total_values = defaultdict(float)

        instrument_values = self.calculate_instrument_values()

        for values in instrument_values.values():
            for key, value in values.items():
                total_values[key] += value

        return total_values
    
    def __init__(self, name='', depots={}):
        self.name = name
        self.depots = depots

        self.instrument_values = self.calculate_instrument_values()
        self.total_values = self.calculate_total_values()

    def print_instrument_values(self, rounding=2):
        instrument_values = defaultdict(lambda: defaultdict(float))

        depot_instrument_values = self.calculate_instrument_values()

        for ticker, value_keys in depot_instrument_values.items():
            for value_key, value in value_keys.items():
                instrument_values[ticker][value_key] += value

        output = "\n" + self.name

        for key in instrument_values.keys():
            instrument_values[key]['fx_change_perc'] = instrument_values[key]['fx_change'] / \
                instrument_values[key]['invested']
            instrument_values[key]['diff_perc'] = instrument_values[key]['diff'] / \
                instrument_values[key]['invested']
            instrument_values[key]['diff_fx_adj_perc'] = instrument_values[key]['diff_fx_adj'] / \
                instrument_values[key]['live_value']

            output += \
                "\n\n" + key.name + " (" + key.ticker + ")" + \
                "\n| Invested: " + str(round(instrument_values[key]['invested'], rounding)) \
                + " | Live value: " + str(round(instrument_values[key]['live_value'], rounding)) \
                + " | Gain/Loss: " + str(round(instrument_values[key]['diff'], rounding)) + " (" + str(round(100 * instrument_values[key]['diff_perc'], rounding)) + "%)" \
                + "\n| Invested (FX adj): " + str(round(instrument_values[key]['invested_todays_money'], rounding)) \
                + " | FX Change: " + str(round(instrument_values[key]['fx_change'], rounding)) + " (" + str(round(100 * instrument_values[key]['fx_change_perc'], rounding)) + "%)" \
                + " | Gain/Loss (FX adj): " + str(round(instrument_values[key]['diff_fx_adj'], rounding)) + \
                " (" + str(round(100 * instrument_values[key]['diff_fx_adj_perc'], rounding)) + "%)"

        return output

    def print_total_values(self, rounding=2):
        total_values = self.calculate_total_values()

        total_values['fx_change_perc'] = total_values['fx_change'] / \
            total_values['invested']
        total_values['diff_perc'] = total_values['diff'] / \
            total_values['invested']
        total_values['diff_fx_adj_perc'] = total_values['diff_fx_adj'] / \
            total_values['live_value']

        output = "\n\n" + self.name

        output += \
            "\n| Invested: " + str(round(total_values['invested'], rounding)) \
            + " | Live value: " + str(round(total_values['live_value'], rounding)) \
            + " | Gain/Loss: " + str(round(total_values['diff'], rounding)) + " (" + str(round(100 * total_values['diff_perc'], rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(total_values['invested_todays_money'], rounding)) \
            + " | FX Change: " + str(round(total_values['fx_change'], rounding)) + " (" + str(round(100 * total_values['fx_change_perc'], rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(total_values['diff_fx_adj'], rounding)) + \
            " (" + str(round(100 * total_values['diff_fx_adj_perc'], rounding)) + "%)"

        return output
    
    def instruments(self):
        instruments = set()

        for d in self.depots:
            instruments.update(d.instruments())
        
        return instruments
    
    def target_allocations(self, asset_type_allocations, investment_risk_type_allocations):
        investment_target_allocation = asset_type_allocations['investments']

        instruments = {i: i.risk_level_target for i in self.instruments()}

        instrument_target_allocations = {}

        for instrument, target_allocation in instruments.items():
            instrument_target_allocations[instrument] = investment_target_allocation * investment_risk_type_allocations[instrument.risk_level] * target_allocation

        return instrument_target_allocations


class CashAccount:
    def __init__(self, id='', name='', currency='', balance=0.0):
        self.id = id
        self.name = name
        self.currency = currency
        self.balance = balance

    def __str__(self):
        return "Cash: " + str(self.name) \
            + "\n| Balance: " + str(self.balance) + \
            " " + str(self.currency) + " |"

    def cash_values(self):
        return {Currency(name=self.currency): self.balance}


class Portfolio:
    def calculate_instrument_values(self):
        instrument_values = defaultdict(lambda: defaultdict(float))

        for investment_account in self.investment_accounts:
            investment_account_instrument_values = investment_account.instrument_values

            for key in investment_account_instrument_values.keys():
                instrument_values[key]['invested'] += investment_account_instrument_values[key]['invested']
                instrument_values[key]['invested_todays_money'] += investment_account_instrument_values[key]['invested_todays_money']
                instrument_values[key]['live_value'] += investment_account_instrument_values[key]['live_value']
                instrument_values[key]['fx_change'] += investment_account_instrument_values[key]['fx_change']
                instrument_values[key]['diff'] += investment_account_instrument_values[key]['diff']
                instrument_values[key]['diff_fx_adj'] += investment_account_instrument_values[key]['diff_fx_adj']
            
                instrument_values[key]['fx_change_perc'] = instrument_values[key]['fx_change'] / instrument_values[key]['invested']
                instrument_values[key]['diff_perc'] = instrument_values[key]['diff'] / instrument_values[key]['invested']
                instrument_values[key]['diff_fx_adj_perc'] = instrument_values[key]['diff_fx_adj'] / instrument_values[key]['live_value']

        return instrument_values

    def calculate_cash_values(self):
        cash_values = defaultdict(float)

        for cash_account in self.cash_accounts:
            for key, value in cash_account.cash_values().items():
                cash_values[key] += value

        return cash_values
    
    def calculate_total_investments_value(self):
        total_values = defaultdict(float)

        instrument_values = self.calculate_instrument_values()

        for values in instrument_values.values():
            for key, value in values.items():
                total_values[key] += value

        return total_values
    
    def calculate_cash_value(self):
        cash_value = 0

        for v in self.cash_values.values():
            cash_value += v
        
        return cash_value

    def calculate_net_worth(self):
        net_worth = 0

        instrument_values = self.calculate_total_investments_value()
        cash_values = self.calculate_cash_values()

        net_worth += instrument_values['live_value']

        for value in cash_values.values():
            net_worth += value

        return net_worth

    def calculate_asset_allocation(self):
        assets = defaultdict(float)
        total = 0

        for instrument, values in self.instrument_values.items():
            assets[instrument] += values['live_value']
            total += values['live_value']

        for currency, value in self.cash_values.items():
            assets[currency] += value
            total += value

        allocations = {}

        for key, value in assets.items():
            allocations[key] = (value, value / total)

        return allocations
    
    def calculate_asset_type_allocation(self):
        asset_type_allocation = {}

        asset_type_allocation['cash'] = self.cash_buffer / self.net_worth

        asset_type_allocation['investments'] = 1 - asset_type_allocation['cash']
        
        return asset_type_allocation
    
    def instruments(self):
        instruments = set()

        for ia in self.investment_accounts:
            instruments.update(ia.instruments())
        
        return instruments
    
    def calculate_target_investment_allocations(self):
        instrument_allocations = {i: i.risk_level_target for i in self.instruments()}

        target_allocations = {}

        for instrument, target_allocation in instrument_allocations.items():
            target_allocations[instrument] = self.asset_type_allocation['investments'] * self.investment_risk_type_allocations[instrument.risk_level] * target_allocation
        
        return target_allocations

    def targets_allocations(self):
        target_allocation = {}

        target_allocation['DKK'] = (self.net_worth * self.target_cash_allocation, self.target_cash_allocation)

        for instrument, target in self.target_investment_allocation.items():
            target_allocation[instrument.name] = (self.net_worth * target, target)
        
        return target_allocation

    def current_allocations(self):
        current_allocation = {}

        current_allocation['DKK'] = (self.cash_value, self.target_cash_allocation)

        for instrument, current in self.current_allocation.items():
            current_allocation[instrument.name] = current
        
        return current_allocation
    
    def calculate_summary(self):
        diff = {}
        target = self.targets_allocations()
        current = self.current_allocations()

        for asset_name in target.keys() & current.keys():
            target_value, target_allocation = target[asset_name]
            current_value, current_allocation = current[asset_name]

            abs_diff = abs(current_allocation - target_allocation)
            rel_diff = abs(current_allocation / target_allocation - 1)
            adapt_diff = abs(current_allocation - target_allocation) / (min(current_allocation, target_allocation) - current_allocation * target_allocation)

            values = {}
            values['target_value'] = target_value
            values['target_allocation'] = target_allocation
            values['current_value'] = current_value
            values['current_allocation'] = current_allocation
            values['absolute'] = abs_diff
            values['relative'] = rel_diff
            values['adaptive'] = adapt_diff

            diff[asset_name] = values
        
        return diff
    
    def __init__(self, name='', cash_accounts=list(), investment_accounts=list(), investment_risk_type_allocations=dict(), cash_buffer=0.0):
        self.name = name

        self.cash_accounts = cash_accounts
        self.investment_accounts = investment_accounts
        self.investment_risk_type_allocations = investment_risk_type_allocations
        self.cash_buffer = cash_buffer

        self.instrument_values = self.calculate_instrument_values()
        self.cash_values = self.calculate_cash_values()
        self.investments_value = self.calculate_total_investments_value()
        self.cash_value = self.calculate_cash_value()
        self.net_worth = self.calculate_net_worth()

        self.current_allocation = self.calculate_asset_allocation()
        self.asset_type_allocation = self.calculate_asset_type_allocation()
        self.target_cash_allocation = self.asset_type_allocation['cash']
        self.target_investment_allocation = self.calculate_target_investment_allocations()

        self.summary = self.calculate_summary()
    
    def print_instrument_values(self, rounding=2):
        output = "\n" + self.name

        for key in self.instrument_values.keys():
            output += \
                "\n\n" + key.name + " (" + key.ticker + ")" \
                "\n| Invested: " + str(round(self.instrument_values[key]['invested'], rounding)) \
                + " | Live value: " + str(round(self.instrument_values[key]['live_value'], rounding)) \
                + " | Gain/Loss: " + str(round(self.instrument_values[key]['diff'], rounding)) + " (" + str(round(100 * self.instrument_values[key]['diff_perc'], rounding)) + "%)" \
                + "\n| Invested (FX adj): " + str(round(self.instrument_values[key]['invested_todays_money'], rounding)) \
                + " | FX Change: " + str(round(self.instrument_values[key]['fx_change'], rounding)) + " (" + str(round(100 * self.instrument_values[key]['fx_change_perc'], rounding)) + "%)" \
                + " | Gain/Loss (FX adj): " + str(round(self.instrument_values[key]['diff_fx_adj'], rounding)) + \
                " (" + str(round(100 * self.instrument_values[key]['diff_fx_adj_perc'], rounding)) + "%)"

        return output

    def print_total_investments_value(self, rounding=2):
        output = "\n\n" + self.name

        output += \
            "\n| Invested: " + str(round(self.investments_value['invested'], rounding)) \
            + " | Live value: " + str(round(self.investments_value['live_value'], rounding)) \
            + " | Gain/Loss: " + str(round(self.investments_value['diff'], rounding)) + " (" + str(round(100 * self.investments_value['diff_perc'], rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(self.investments_value['invested_todays_money'], rounding)) \
            + " | FX Change: " + str(round(self.investments_value['fx_change'], rounding)) + " (" + str(round(100 * self.investments_value['fx_change_perc'], rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(self.investments_value['diff_fx_adj'], rounding)) + \
            " (" + str(round(100 * self.investments_value['diff_fx_adj_perc'], rounding)) + "%)"

        return output

    def print_cash_values(self, rounding=2):
        output = "\n" + self.name + " (cash)"

        for key, value in self.cash_values.items():
            output += \
                "\n| " + key.name + ": " + str(round(value, rounding))

        return output

    def print_asset_allocation(self, rounding=2):
        output = ""

        for instrument, value_tuple in self.current_allocation.items():
            value, allocation = value_tuple
            output += "\n" + instrument.name + ": " + \
                str(round(value, rounding)) + \
                " (" + str(round(100 * allocation, rounding)) + "%)"

        return output
    
    def print_target_allocations(self, rounding=2):
        output = "Cash: " + str(round(self.net_worth * self.target_cash_allocation, rounding)) + " (" + str(round(100 * self.target_cash_allocation, rounding)) + "%)"

        for instrument, target in self.target_investment_allocation.items():
            output += "\n" + instrument.name + ": " + str(round(self.net_worth * target, rounding)) + " (" + str(round(100 * target, rounding)) + "%)"

        return output
    
    def print_allocation_summary(self, rounding=2):
        output = ""

        for asset_name, summary in self.summary.items():
            output += "\n" + asset_name

            for stat, value in summary.items():
                if "_value" in stat:
                    output += "\n" + stat + ": " + str(round(value, rounding))
                else:
                    output += "\n" + stat + ": " + str(round(100 * value, rounding)) + "%"
            
            output += "\n"
        
        return output
    
    def print_lazy_rebalancing(self, rounding=2):
        output = ""

        for asset_name, summary in self.summary.items():
            output += "\n" \
                + asset_name \
                + "\t" + str(round(100 * summary['target_allocation'], rounding)) + "%" \
                + "\t" + str(round(summary['current_value'], rounding))
        
        return output


class Person:
    
    def numberOfDays(self, y, m):
        leap = 0
        if y % 400 == 0:
            leap = 1
        elif y % 100 == 0:
            leap = 0
        elif y % 4 == 0:
            leap = 1
        if m == 2:
            return 28 + leap

        if m in [1,3,5,7,8,10,12]:
            return 31
        return 30

    def __init__(self, name="", date_of_birth="9999-12-31", death_age=100.0):
        self.name = name
        self.date_of_birth = date.fromisoformat(date_of_birth)
        self.death_age = death_age

        self.age_delta = relativedelta(date.today(), self.date_of_birth)
        days_in_month = self.numberOfDays(self.date_of_birth.year, self.date_of_birth.month)
        self.age = self.age_delta.years + (self.age_delta.months / 12) + ((self.age_delta.days / days_in_month) / 12)
        self.death_date = self.date_of_birth + relativedelta(years=self.death_age)

        self.life_remaining = self.death_age - self.age
        self.progress = self.age / self.death_age
