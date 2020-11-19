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
        self.depots_file = args['depots_file']
        self.instruments_file = args['instruments_file']
        self.transactions_file = args['transactions_file']
        self.transaction_labeller = args['transaction_labeller']
        self.transactions_months = args['transactions_months']
        self.future_expenses_file = args['future_expenses_file']
    
    def targets(self, row, risk_targets):
        risk_level = row['INSTRUMENT_RISK_LEVEL']
        risk_level_target = risk_targets[risk_level]
        row['TARGET_ALLOCATION'] = risk_level_target * row['INSTRUMENT_TYPE_ALLOCATION']

        return row
    
    def run(self) -> dict:
        trades = TradeReader.load(self.trades_file)
        depots = InvestmentDepotReader.load(self.depots_file)
        instruments = InstrumentReader.load(self.instruments_file)
        person = PersonReader.load(self.person_file)
        transactions = TransactionReader.load(self.transactions_file, self.transaction_labeller, self.transactions_months)

        latest_balance = transactions.iloc[0]['BALANCE']
        person['CASH_BALANCE'] = latest_balance
        person['CASH_BALANCE_CURRENCY'] = 'DKK'

        #self.data = self.trades.merge(self.depots, how='left', left_on='DEPOT_ID', right_on='DEPOT_ID', suffixes=['_TRADE', '_DEPOT'])
        #self.data = self.data.merge(self.person, how='left', left_on='DEPOT_OWNER', right_on='PERSON_NAME', suffixes=['_DEPOT', '_PERSON'])
        #self.data = self.trades.merge(self.instruments, how='left', left_on='TICKER', right_on='TICKER', suffixes=['_TRADE', '_INSTRUMENT'])
        #print(self.data.columns)

        # Calculate current investment values
        instrument_live_values = trades.groupby(['TICKER'])['LIVE_VALUE_LIVE_EXCHANGE_RATE'].sum().reset_index()
        instrument_live_values.rename(columns = {'LIVE_VALUE_LIVE_EXCHANGE_RATE': 'LIVE_VALUE'}, inplace = True)

        # Calculate current cash value
        cash_values = person.loc[:,('CASH_BALANCE','CASH_BALANCE_CURRENCY')]
        cash_values.rename(columns = {'CASH_BALANCE_CURRENCY': 'TICKER', 'CASH_BALANCE': 'LIVE_VALUE'}, inplace = True)

        # Combine investments and cash
        current_values = pd.concat([instrument_live_values, cash_values], ignore_index=True)
        net_worth = current_values['LIVE_VALUE'].sum()

        # Cash target is the % of the cash buffer of the total net worth
        cash_target_allocation = person.iloc[0]['CASH_BUFFER'] / net_worth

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
        print(instrument_targets)

        # Calculate current % allocation of net worth
        current_values['CURRENT_ALLOCATION'] = current_values['LIVE_VALUE'] / net_worth

        final = instrument_targets.merge(current_values)
        final['TARGET_VALUE'] = net_worth * final['TARGET_ALLOCATION']
        final = final.merge(
            instruments[['TICKER', 'INSTRUMENT_SHORT_NAME']],
            how='left'
        )

        final = final[['INSTRUMENT_SHORT_NAME', 'TARGET_ALLOCATION', 'LIVE_VALUE', 'CURRENT_ALLOCATION', 'TARGET_VALUE']]
        final = final.sort_values(by='LIVE_VALUE', ascending=False).reset_index(drop=True)
        print(final)
        exit(0)

        self.future_expenses = FutureExpenseReader.load(self.future_expenses_file)
        future_expenses_amount = self.future_expenses['amount_dkk'].sum()
        
        # Subtract future expenses from cash buffer
        self.person.cash_buffer -= future_expenses_amount

        # Add instruments to trades
        for i in self.instruments:
            for t in self.trades:
                if t.isin == i.isin:
                    t.instrument = i

        # Add the trades to investment depots
        for d in self.depots:
            d.add_trades(self.trades)

        self.investment_accounts = [InvestmentAccount(name="Investment Account", depots=self.depots)]

        fx_rate = stock_info.get_live_price("EURDKK=X")
        self.portfolio = Portfolio(name='Portfolio', cash_account=self.cash_account, investment_accounts=self.investment_accounts, investment_risk_type_allocations=self.person.investment_risk_type_allocations, cash_buffer=self.person.cash_buffer, fx_rate=fx_rate)

        return {
            'instruments': self.instruments,
            'trades': self.trades,
            'depots': self.depots,
            'person': self.person,
            'transactions': self.transactions,
            'cash_account': self.cash_account,
            'investment_accounts': self.investment_accounts,
            'portfolio': self.portfolio
        }
