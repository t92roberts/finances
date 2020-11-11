from yahoo_fin import stock_info

from classes.cash_account import CashAccountReader
from classes.instrument import InstrumentReader
from classes.investment_account import InvestmentAccount
from classes.investment_depot import InvestmentDepotReader
from classes.person import PersonReader
from classes.portfolio import Portfolio
from classes.trade import TradeReader
from classes.transaction import TransactionReader

class PersonalFinanceManager:
    def __init__(self, args: dict):
        self.instruments_file = args['instruments_file']
        self.trades_file = args['trades_file']
        self.depots_file = args['depots_file']
        self.person_file = args['person_file']
        self.transactions_file = args['transactions_file']
        self.cash_account_file = args['cash_account_file']
        self.transaction_labeller = args['transaction_labeller']
        self.transactions_months = args['transactions_months']

    def run(self) -> dict:
        self.instruments = InstrumentReader.load(self.instruments_file)
        self.trades = TradeReader.load(self.trades_file)
        self.depots = InvestmentDepotReader.load(self.depots_file)
        self.person = PersonReader.load(self.person_file)
        self.transactions = TransactionReader.load(self.transactions_file, self.transaction_labeller, self.transactions_months)

        latest_balance = self.transactions[0].balance
        self.cash_account = CashAccountReader.load(self.cash_account_file, latest_balance)

        # Add instruments to trades
        for i in self.instruments:
            for t in self.trades:
                if t.isin == i.isin:
                    t.instrument = i

        # Add the trades to investment depots
        for d in self.depots:
            d.add_trades(self.trades)

        self.investment_accounts = [InvestmentAccount(name="Investment Account", depots=self.depots)]

        # Will eventually be replaced with a cash buffer based on monthly expenses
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
