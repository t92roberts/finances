from collections import defaultdict

class InvestmentAccount:
    def calculate_instrument_values(self) -> defaultdict(lambda: defaultdict(float)):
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

    def calculate_total_values(self) -> defaultdict(float):
        total_values = defaultdict(float)

        instrument_values = self.calculate_instrument_values()

        for values in instrument_values.values():
            for key, value in values.items():
                total_values[key] += value

        return total_values
    
    def __init__(self, name: str, depots: dict):
        self.name = name
        self.depots = depots

        self.instrument_values = self.calculate_instrument_values()
        self.total_values = self.calculate_total_values()
    
    def instruments(self) -> set:
        instruments = set()

        for d in self.depots:
            instruments.update(d.instruments())
        
        return instruments
