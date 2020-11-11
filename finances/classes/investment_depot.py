from collections import defaultdict

import pandas as pd

from classes.trade import Trade

class InvestmentDepot:
    def __init__(self, name: str, id: str):
        self.name = name
        self.id = id

        self.trades = set()

    def calculate_instrument_values(self) -> defaultdict(lambda: defaultdict(float)):
        instrument_values = defaultdict(lambda: defaultdict(float))

        for t in self.trades:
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

    def calculate_total_values(self) -> defaultdict(float):
        total_values = defaultdict(float)

        instrument_values = self.calculate_instrument_values()

        for values in instrument_values.values():
            for key, value in values.items():
                total_values[key] += value

        return total_values

    def add_trades(self, trades: list[Trade]) -> None:
        # iterate through trades, add if matching the depot id
        for t in trades:
            if t.depot == self.id:
                self.trades.add(t)
        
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
    
    def instruments(self) -> set:
        instruments = set()

        for t in self.trades:
            instruments.add(t.instrument)
        
        return instruments


class InvestmentDepotReader:
    @staticmethod
    def load(file_name: str) -> list[InvestmentDepot]:
        df_depots = pd.read_csv(file_name)

        return [InvestmentDepot(name=row['name'], id=row['id']) for index, row in df_depots.iterrows()]
