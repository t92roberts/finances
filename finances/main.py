import sys
from datetime import datetime

import pytz
from yahoo_fin import stock_info

from classes.cash_account import CashAccountReader
from classes.instrument import InstrumentReader
from classes.investment_account import InvestmentAccount
from classes.investment_depot import InvestmentDepotReader
from classes.person import PersonReader
from classes.portfolio import Portfolio
from classes.trade import TradeReader

if len(sys.argv) == 7:
    instruments_file = sys.argv[1]
    trades_file = sys.argv[2]
    depots_file = sys.argv[3]
    person_file = sys.argv[4]
    cash_account_file = sys.argv[5]
    transactions_file = sys.argv[6]
else:
    print("Error: requires 'main.py <instruments.csv> <trades.csv> <depots.csv> <people.csv> <cash_accounts.csv> <transactions.csv>'")
    exit(0)

instruments = InstrumentReader.load(instruments_file)
trades = TradeReader.load(trades_file)
depots = InvestmentDepotReader.load(depots_file)
person = PersonReader.load(person_file)
cash_account = CashAccountReader.load(cash_account_file, transactions_file)

# Add instruments to trades
for i in instruments:
    for t in trades:
        if t.isin == i.isin:
            t.instrument = i

# Add the trades to investment depots
for d in depots:
    d.add_trades(trades)

investment_accounts = [InvestmentAccount(name="Investment Account", depots=depots)]

# Will eventually be replaced with a cash buffer based on monthly expenses
fx_rate = stock_info.get_live_price("EURDKK=X")
portfolio = Portfolio(name='Portfolio', cash_account=cash_account, investment_accounts=investment_accounts, investment_risk_type_allocations=person.investment_risk_type_allocations, cash_buffer=person.cash_buffer, fx_rate=fx_rate)

#######################################################################################################
print("\nRun:", datetime.now(pytz.timezone('Europe/Copenhagen')).strftime('%a %d-%m-%Y %H:%M:%S %Z'))

print("\nPortfolio: allocation ==============================================================================")
print(portfolio.print_allocation_summary())

print("\nPortfolio: live instrument values ==================================================================")
print(portfolio.print_instrument_values())

print("\nPortfolio: total investments =======================================================================")
print(portfolio.print_total_investments_value())

print("\nPortfolio: net worth ===============================================================================")
print(str(round(portfolio.net_worth, 2)) + " DKK")

print("\nLazy rebalancing ===================================================================================")
print(portfolio.print_lazy_rebalancing())
