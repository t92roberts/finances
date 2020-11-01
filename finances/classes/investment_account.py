from collections import defaultdict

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
