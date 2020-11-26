import pandas as pd

from classes.instrument import InstrumentReader
from classes.investment_depot import InvestmentDepotReader
from classes.person import PersonReader
from classes.portfolio import Portfolio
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
        risk_level = row['INSTRUMENT_RISK_LEVEL']
        risk_level_target = risk_targets[risk_level]
        row['TARGET_ALLOCATION'] = risk_level_target * row['INSTRUMENT_TYPE_ALLOCATION']

        return row
    
    def run(self) -> dict:
        trades = TradeReader.load(self.trades_file)
        instruments = InstrumentReader.load(self.instruments_file)
        person = PersonReader.load(self.person_file)
        transactions = TransactionReader.load(self.transactions_file, self.transaction_labeller, self.transactions_months)

        latest_balance = transactions.iloc[0]['BALANCE']
        person['CASH_BALANCE'] = latest_balance
        person['CASH_BALANCE_CURRENCY'] = 'DKK'

        # Calculate current investment values
        instrument_live_values = trades.groupby(['TICKER'])['LIVE_VALUE_LIVE_EXCHANGE_RATE'].sum().reset_index()
        instrument_live_values.rename(columns = {'LIVE_VALUE_LIVE_EXCHANGE_RATE': 'CURRENT_VALUE'}, inplace = True)

        # Get live prices
        live_prices = trades.drop_duplicates(['TICKER', 'LIVE_PRICE_LIVE_EXCHANGE_RATE'])[['TICKER', 'LIVE_PRICE_LIVE_EXCHANGE_RATE']]
        live_prices.rename(columns = {'LIVE_PRICE_LIVE_EXCHANGE_RATE': 'LIVE_PRICE'}, inplace = True)
        cash_row = {
            'TICKER': 'DKK',
            'LIVE_PRICE': 1.0
        }
        live_prices = live_prices.append(cash_row, ignore_index=True)

        # Calculate current cash value
        cash_values = person.loc[:,('CASH_BALANCE','CASH_BALANCE_CURRENCY')]
        cash_values.rename(columns = {'CASH_BALANCE_CURRENCY': 'TICKER', 'CASH_BALANCE': 'CURRENT_VALUE'}, inplace = True)

        # Combine investments and cash
        current_values = pd.concat([instrument_live_values, cash_values], ignore_index=True)
        net_worth = current_values['CURRENT_VALUE'].sum()

        # Get future expenses
        self.future_expenses = FutureExpenseReader.load(self.future_expenses_file)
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

        # Calculate current % allocation of net worth
        current_values['CURRENT_ALLOCATION'] = current_values['CURRENT_VALUE'] / net_worth

        final = instrument_targets.merge(current_values)
        final['TARGET_VALUE'] = net_worth * final['TARGET_ALLOCATION']
        final = final.merge(
            instruments[['TICKER', 'INSTRUMENT_SHORT_NAME']],
            how='left'
        )

        final = final.merge(
            live_prices,
            how='left'
        )

        final.rename(columns = {'INSTRUMENT_SHORT_NAME': 'ASSET'}, inplace = True)

        final['+ BUY/- SELL'] = final['TARGET_VALUE'] - final['CURRENT_VALUE']
        final['LOTS'] = final['+ BUY/- SELL'] / final['LIVE_PRICE']

        final = final[['ASSET', 'TARGET_ALLOCATION', 'CURRENT_VALUE', 'LIVE_PRICE', 'CURRENT_ALLOCATION', 'TARGET_VALUE', '+ BUY/- SELL', 'LOTS']]
        return final.sort_values(by=['CURRENT_VALUE'], ascending=False).reset_index(drop=True)
