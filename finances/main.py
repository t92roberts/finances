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
from classes.transaction import TransactionReader

if len(sys.argv) == 6:
    instruments_file = sys.argv[1]
    transactions_file = sys.argv[2]
    depots_file = sys.argv[3]
    cash_account_file = sys.argv[4]
    person_file = sys.argv[5]
else:
    print("Error: requires 'main.py <instruments.csv> <transactions.csv> <depots.csv> <cash_accounts.csv> <people.csv>'")
    exit(0)

instruments = InstrumentReader.load(instruments_file)
transactions = TransactionReader.load(transactions_file)
depots = InvestmentDepotReader.load(depots_file)
cash_accounts = CashAccountReader.load(cash_account_file)
people = PersonReader.load(person_file)

person = people[0]

# Add instruments to transactions
for t in transactions:
    for i in instruments:
        if t.isin == i.isin:
            t.instrument = i

# Add the transactions to investment depots
for d in depots:
    d.add_transactions(transactions)

investment_accounts = [InvestmentAccount(name="Investment Account", depots=depots)]

# Will eventually be replaced with a cash buffer based on monthly expenses
fx_rate = stock_info.get_live_price("EURDKK=X")
portfolio = Portfolio(name='Portfolio', cash_accounts=cash_accounts, investment_accounts=investment_accounts, investment_risk_type_allocations=person.investment_risk_type_allocations, cash_buffer=person.cash_buffer, fx_rate=fx_rate)

#######################################################################################################
print("\nRun:", datetime.now(pytz.timezone('Europe/Copenhagen')).strftime('%a %d-%m-%Y %H:%M:%S %Z'))

rounding = 2

print("\nPortfolio: live instrument values ============================================================")
print(portfolio.print_instrument_values())

print("\nPortfolio: total investments =================================================================")
print(portfolio.print_total_investments_value())

print("\nPortfolio: net worth =========================================================================")
print(str(round(portfolio.net_worth, rounding)) + " DKK")

print("\nLive summary ================================================")
print(portfolio.print_allocation_summary())

print("\nLazy rebalancing ================================================")
print(portfolio.print_lazy_rebalancing(rounding=4))
