from collections import defaultdict
from classes.transaction import Transaction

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
