import pandas as pd

from classes.instrument import InstrumentReader
from classes.person import PersonReader
from classes.trade import TradeReader
from classes.transaction import TransactionReader
from classes.future_expense import FutureExpenseReader

class PersonalFinanceManager:
    def __init__(self, args: dict):
        self.trades_file = args['trades_file']
        self.person_file = args['person_file']
        self.instruments_file = args['instruments_file']
        self.transactions_file = args['transactions_file']
        self.future_expenses_file = args['future_expenses_file']
        self.transaction_labeller = args['transaction_labeller']
        self.transactions_months = args['transactions_months']
    
    def targets(self, row, risk_targets):
        # Combine the target allocation % of each risk type with the target allocation % of each instrument in each risk type
        risk_level = row['INSTRUMENT_RISK_LEVEL']
        risk_level_target = risk_targets[risk_level]
        row['TARGET_ALLOCATION'] = risk_level_target * row['INSTRUMENT_TYPE_ALLOCATION']

        return row
    
    def rebalancing(self, row):
        row['+ BUY/- SELL'] = row['TARGET_VALUE'] - row['CURRENT_VALUE']
        row['LOTS'] = row['+ BUY/- SELL'] / row['LIVE_PRICE']

        # Taken from https://www.bogleheads.org/blog/2020/08/08/the-elusive-rebalancing-bonus-part-1/
        # Calculate how far asset allocations have deviated from the target allocation
        current_allocation = row['CURRENT_ALLOCATION']
        target_allocation = row['TARGET_ALLOCATION']

        row['ABSOLUTE_DIFF'] = current_allocation - target_allocation
        row['RELATIVE_DIFF'] = current_allocation / target_allocation - 1
        row['ADAPTIVE_DIFF'] = abs(current_allocation - target_allocation) / (min(current_allocation, target_allocation) - current_allocation * target_allocation)

        # Flag assets that have deviated past the threshold
        threshold = 0.15
        if row['ABSOLUTE_DIFF'] <= -threshold or row['RELATIVE_DIFF'] <= -threshold or row['ADAPTIVE_DIFF'] <= -threshold:
            row['REBALANCE'] = True
        elif row['ABSOLUTE_DIFF'] >= threshold or row['RELATIVE_DIFF'] >= threshold or row['ADAPTIVE_DIFF'] >= threshold:
            row['REBALANCE'] = True
        else:
            row['REBALANCE'] = False
        
        return row
    
    def multiply_percentages(self, row):
        # For better readability
        row['TARGET_ALLOCATION'] *= 100.0
        row['CURRENT_ALLOCATION'] *= 100.0
        row['ABSOLUTE_DIFF'] *= 100.0
        row['RELATIVE_DIFF'] *= 100.0
        row['ADAPTIVE_DIFF'] *= 100.0

        return row
    
    def run(self, override=None) -> dict:
        # Load the data files
        instruments = InstrumentReader.load(file_name=self.instruments_file)
        person = PersonReader.load(file_name=self.person_file)
        transactions = TransactionReader.load(file_name=self.transactions_file, transaction_labeller=self.transaction_labeller, months=self.transactions_months)

        print("Override:", override is not None)

        if override is None:
            # Get the latest cash balance from the latest transaction
            person['CASH_BALANCE'] = transactions.iloc[0]['BALANCE']
            person['CASH_BALANCE_CURRENCY'] = 'DKK'

            # Use the person's cash balance to create a cash value to combine with the investment instruments later
            cash_values = person.loc[:,('CASH_BALANCE','CASH_BALANCE_CURRENCY')]
            cash_values.rename(columns = {'CASH_BALANCE_CURRENCY': 'TICKER', 'CASH_BALANCE': 'CURRENT_VALUE'}, inplace = True)

            # Calculate the portfolio value using the trades and fetching live prices
            trades = TradeReader.load(file_name=self.trades_file)
            instrument_live_values = trades.groupby(['TICKER'])['LIVE_VALUE_LIVE_EXCHANGE_RATE'].sum().reset_index()
            instrument_live_values.rename(columns = {'LIVE_VALUE_LIVE_EXCHANGE_RATE': 'CURRENT_VALUE'}, inplace = True)

            # Get the live prices of investment instruments
            live_prices = trades.drop_duplicates(['TICKER', 'LIVE_PRICE_LIVE_EXCHANGE_RATE'])[['TICKER', 'LIVE_PRICE_LIVE_EXCHANGE_RATE']]
            live_prices.rename(columns = {'LIVE_PRICE_LIVE_EXCHANGE_RATE': 'LIVE_PRICE'}, inplace = True)
        else:
            person['CASH_BALANCE'] = override['CASH'].iloc[0]['BALANCE']
            person['CASH_BALANCE_CURRENCY'] = override['CASH'].iloc[0]['CURRENCY']

            # Use the person's cash balance to create a cash value to combine with the investment instruments later
            cash_values = person.loc[:,('CASH_BALANCE','CASH_BALANCE_CURRENCY')]
            cash_values.rename(columns = {'CASH_BALANCE_CURRENCY': 'TICKER', 'CASH_BALANCE': 'CURRENT_VALUE'}, inplace = True)

            # Calculate the portfolio value using the value overrides
            instrument_live_values = override['INSTRUMENTS'][['TICKER', 'CURRENT_VALUE']]
            current_values = pd.concat([instrument_live_values, cash_values], ignore_index=True)

            # Get the live prices of investment instruments
            live_prices = override['INSTRUMENTS'][['TICKER', 'LIVE_PRICE']]

        # Combine investments and cash
        current_values = pd.concat([instrument_live_values, cash_values], ignore_index=True)

        # Append the cash value to the live prices
        cash_row = {
            'TICKER': 'DKK',
            'LIVE_PRICE': 1.0
        }
        live_prices = live_prices.append(cash_row, ignore_index=True)
        
        net_worth = current_values['CURRENT_VALUE'].sum()
        
        # Get future expenses
        self.future_expenses = FutureExpenseReader.load(file_name=self.future_expenses_file)
        future_expenses_amount = self.future_expenses['AMOUNT_DKK'].sum()
        
        # Subtract future expenses from cash buffer
        cash_target_value = person.iloc[0]['CASH_BUFFER'] - future_expenses_amount

        # Cash target is the % of the cash buffer of the total net worth
        cash_target_allocation = cash_target_value / net_worth

        # Calculate investment targets based on the person's high/low risk appetite
        investment_target_allocation = 1 - cash_target_allocation
        investment_low_risk_target_allocation = investment_target_allocation * person.iloc[0]['LOW_RISK_ALLOCATION']
        investment_high_risk_target_allocation = investment_target_allocation * person.iloc[0]['HIGH_RISK_ALLOCATION']

        # Apply the risk targets to each instrument to calculate its target % of total net worth
        risk_targets = {
            "HIGH": investment_high_risk_target_allocation,
            "LOW": investment_low_risk_target_allocation
        }

        # Combine the investment targets with the risk level targets
        instrument_targets = instruments.apply(self.targets, risk_targets=risk_targets, axis='columns')
        instrument_targets = instrument_targets[['TICKER', 'TARGET_ALLOCATION', 'INSTRUMENT_SHORT_NAME']]

        # Add the cash target to the instrument targets
        cash_row = {
            'TICKER': 'DKK',
            'TARGET_ALLOCATION': cash_target_allocation,
            'INSTRUMENT_SHORT_NAME': 'Cash'
        }

        instrument_targets = instrument_targets.append(cash_row, ignore_index=True)

        # Calculate current allocation as a % of total net worth
        current_values['CURRENT_ALLOCATION'] = current_values['CURRENT_VALUE'] / net_worth

        final = instrument_targets.merge(current_values)
        final['TARGET_VALUE'] = net_worth * final['TARGET_ALLOCATION']

        # Merge instrument data
        final = final.merge(instruments[['TICKER', 'INSTRUMENT_SHORT_NAME']], how='left')
        final.rename(columns = {'INSTRUMENT_SHORT_NAME': 'ASSET'}, inplace = True)

        # Merge live prices
        final = final.merge(live_prices, how='left')

        # Calculate stats used in rebalancing the portfolio
        final = final.apply(self.rebalancing, axis='columns')
        final = final.apply(self.multiply_percentages, axis='columns')

        # Re-order the columns and sort by current value
        final = final[['ASSET', 'TARGET_ALLOCATION', 'CURRENT_VALUE', 'LIVE_PRICE', 'CURRENT_ALLOCATION', 'TARGET_VALUE', '+ BUY/- SELL', 'LOTS', 'ABSOLUTE_DIFF', 'RELATIVE_DIFF', 'ADAPTIVE_DIFF', 'REBALANCE']]
        final = final.sort_values(by=['CURRENT_VALUE'], ascending=False).reset_index(drop=True)

        return final
