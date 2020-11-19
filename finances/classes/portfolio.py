from collections import defaultdict
from math import floor

class Portfolio:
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
