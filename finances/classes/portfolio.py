from collections import defaultdict
from math import floor

class Portfolio:
    def calculate_asset_allocation(self) -> dict:
        assets = defaultdict(float)
        total = 0.0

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
    
    def calculate_asset_type_allocation(self) -> dict:
        asset_type_allocation = {}

        asset_type_allocation['cash'] = self.cash_buffer / self.net_worth

        asset_type_allocation['investments'] = 1 - asset_type_allocation['cash']
        
        return asset_type_allocation
    
    def calculate_target_investment_allocations(self) -> dict:
        instrument_allocations = {i: i.risk_level_target for i in self.instruments()}

        target_allocations = {}

        for instrument, target_allocation in instrument_allocations.items():
            target_allocations[instrument] = self.asset_type_allocation['investments'] * self.investment_risk_type_allocations[instrument.risk_level] * target_allocation
        
        return target_allocations

    def targets_allocations(self) -> dict:
        target_allocation = {}

        target_allocation['DKK'] = (self.net_worth * self.target_cash_allocation, self.target_cash_allocation)

        for instrument, target in self.target_investment_allocation.items():
            target_allocation[instrument.name] = (self.net_worth * target, target)
        
        return target_allocation

    def current_allocations(self) -> dict:
        current_allocation = {}

        current_allocation['DKK'] = (self.cash_value, self.target_cash_allocation)

        for instrument, current in self.current_allocation.items():
            current_allocation[instrument.name] = current
        
        return current_allocation
    
    def calculate_summary(self) -> dict:
        diff = {}
        target = self.targets_allocations()
        current = self.current_allocations()
        live_prices = {i.name: i.live_price for i in self.instruments()}

        for asset_name in target.keys() & current.keys():
            target_value, target_allocation = target[asset_name]
            current_value, current_allocation = current[asset_name]

            abs_diff = current_allocation - target_allocation
            rel_diff = current_allocation / target_allocation - 1
            adapt_diff = abs(current_allocation - target_allocation) / (min(current_allocation, target_allocation) - current_allocation * target_allocation)

            trade_cost = 29

            values = {}
            if asset_name == 'DKK':
                values['live_price'] = 1.0
                values['live_price_dkk'] = 1.0
                values['+buy/-sell'] = target_value - current_value - (3 * trade_cost)  # rebalancing 3 instruments
            else:
                values['live_price'] = live_prices[asset_name]
                values['live_price_dkk'] = live_prices[asset_name] * self.fx_rate
                values['+buy/-sell'] = target_value - current_value - trade_cost

            values['lots'] = floor(values['+buy/-sell'] / values['live_price_dkk'])
            values['target_value'] = target_value
            values['target_allocation'] = target_allocation
            values['current_value'] = current_value
            values['current_allocation'] = current_allocation
            
            values['absolute'] = abs_diff
            values['relative'] = rel_diff
            values['adaptive'] = adapt_diff

            diff[asset_name] = values
        
        return diff
    
    def __init__(self, name: str, investment_accounts: list, investment_risk_type_allocations: dict, cash_buffer: float, fx_rate: float):
        self.name = name
        self.investment_accounts = investment_accounts
        self.investment_risk_type_allocations = investment_risk_type_allocations
        self.cash_buffer = cash_buffer
        self.fx_rate = fx_rate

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
    
    def print_instrument_values(self, rounding=2) -> str:
        output = ""

        for key in self.instrument_values.keys():
            output += \
                "\n" + key.name + " (" + key.ticker + ")" \
                "\n| Invested: " + str(round(self.instrument_values[key]['invested'], rounding)) \
                + " | Live value: " + str(round(self.instrument_values[key]['live_value'], rounding)) \
                + " | Gain/Loss: " + str(round(self.instrument_values[key]['diff'], rounding)) + " (" + str(round(100 * self.instrument_values[key]['diff_perc'], rounding)) + "%)" \
                + "\n| Invested (FX adj): " + str(round(self.instrument_values[key]['invested_todays_money'], rounding)) \
                + " | FX Change: " + str(round(self.instrument_values[key]['fx_change'], rounding)) + " (" + str(round(100 * self.instrument_values[key]['fx_change_perc'], rounding)) + "%)" \
                + " | Gain/Loss (FX adj): " + str(round(self.instrument_values[key]['diff_fx_adj'], rounding)) + \
                " (" + str(round(100 * self.instrument_values[key]['diff_fx_adj_perc'], rounding)) + "%)"

        return output

    def print_total_investments_value(self, rounding=2) -> str:
        output = \
            "\n| Invested: " + str(round(self.investments_value['invested'], rounding)) \
            + " | Live value: " + str(round(self.investments_value['live_value'], rounding)) \
            + " | Gain/Loss: " + str(round(self.investments_value['diff'], rounding)) + " (" + str(round(100 * self.investments_value['diff_perc'], rounding)) + "%)" \
            + "\n| Invested (FX adj): " + str(round(self.investments_value['invested_todays_money'], rounding)) \
            + " | FX Change: " + str(round(self.investments_value['fx_change'], rounding)) + " (" + str(round(100 * self.investments_value['fx_change_perc'], rounding)) + "%)" \
            + " | Gain/Loss (FX adj): " + str(round(self.investments_value['diff_fx_adj'], rounding)) + \
            " (" + str(round(100 * self.investments_value['diff_fx_adj_perc'], rounding)) + "%)"

        return output
    
    def print_allocation_summary(self, rounding=2) -> str:
        output = ""

        for asset_name, summary in self.summary.items():
            output += "\n\n" + asset_name

            for stat, value in summary.items():
                if stat in ['target_allocation', 'current_allocation', 'absolute', 'relative', 'adaptive']:
                    output += "\n" + stat + ": " + str(round(100 * value, rounding)) + "%"
                else:
                    output += "\n" + stat + ": " + str(round(value, rounding))
        
        return output
    
    def print_lazy_rebalancing(self, rounding=2) -> str:
        output = "\nhttp://optimalrebalancing.tk/index.html"
        output += "\n\nAmount: " + str(round(-self.summary['DKK']['+buy/-sell'], rounding)) + "\n"

        for asset_name, summary in self.summary.items():
            output += "\n" \
                + asset_name \
                + "\t" + str(round(100 * summary['target_allocation'], rounding)) + "%" \
                + "\t" + str(round(summary['current_value'], rounding)) \
                + "\t" + str(round(summary['live_price_dkk'], rounding))
        
        return output
