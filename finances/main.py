import sys
from datetime import datetime

import pandas as pd
import pytz
from yahoo_fin import stock_info

from classes.cash_account import CashAccount
from classes.instrument import Instrument
from classes.investment_account import InvestmentAccount
from classes.investment_depot import InvestmentDepot
from classes.person import Person
from classes.portfolio import Portfolio
from classes.transaction import Transaction

if len(sys.argv) == 6:
    instruments_file = sys.argv[1]
    transactions_file = sys.argv[2]
    depots_file = sys.argv[3]
    cash_account_file = sys.argv[4]
    person_file = sys.argv[5]
else:
    print("Error: requires 'main.py <instruments.csv> <transactions.csv> <depots.csv> <cash_accounts.csv> <people.csv>'")
    exit(0)

# Load and parse the instruments into Instrument objects
df_instruments = pd.read_csv(instruments_file)
instruments = [Instrument(
    name=row['name'], isin=row['isin'], ticker=row['ticker'], currency=row['currency'],
    risk_level=row['risk_level'], risk_level_target=row['risk_level_target'],
    growth=row['growth']
) for index, row in df_instruments.iterrows()]

# Load and parse the transactions into Transaction objects
df_transactions = pd.read_csv(transactions_file)
transactions = []

instrument_live_prices = {}
live_exchange_rates = {}

for index, row in df_transactions.iterrows():
    # Cache currency exchange rates
    if row['currency'] not in live_exchange_rates:
        live_exchange_rates[row['currency']] = stock_info.get_live_price(row['currency'] + "DKK=X")
    
    # Cache live instrument prices
    if row['ticker'] not in instrument_live_prices:
        live_price = stock_info.get_live_price(row['ticker'])
        instrument_live_prices[row['ticker']] = live_price

    transactions.append(
        Transaction(
            order=row['order'], direction=row['direction'], depot=row['depot'], isin=row['isin'], ticker=row['ticker'],
            lots=row['lots'], datetime=row['datetime'],
            price=row['price'], currency=row['currency'], live_price=instrument_live_prices[row['ticker']],
            exchange_rate=row['exchange_rate'], live_exchange_rate=live_exchange_rates[row['currency']],
            brokerage=row['brokerage']
        )
    )

# Load and parse the instruments into Instrument objects
df_instruments = pd.read_csv(instruments_file)
instruments = [Instrument(
    name=row['name'], isin=row['isin'], ticker=row['ticker'], currency=row['currency'],
    risk_level=row['risk_level'], risk_level_target=row['risk_level_target'],
    growth=row['growth'], live_price=instrument_live_prices[row['ticker']]
) for index, row in df_instruments.iterrows()]

# Add instruments to transactions
for t in transactions:
    for i in instruments:
        if t.isin == i.isin:
            t.instrument = i

# Load and parse the cash accounts
df_cash_acccounts = pd.read_csv(cash_account_file)
cash_accounts = [CashAccount(id=row['id'], name=row['name'], currency=row['currency'], balance=row['balance']) for index, row in df_cash_acccounts.iterrows()]

df_depots = pd.read_csv(depots_file)
depots = [InvestmentDepot(name=row['name'], id=row['id']) for index, row in df_depots.iterrows()]

# Add the transactions to investment depots
for d in depots:
    d.add_transactions(transactions)

investment_accounts = [InvestmentAccount(name="Investment Account", depots=depots)]

# Load and parse people into People objects
df_people = pd.read_csv(person_file)
people = [Person(name=row['name'], date_of_birth=row['date_of_birth'], death_age=row['death_age'], cash_buffer=row['cash_buffer']) for index, row in df_people.iterrows()]

person = people[0]

# Will eventually be replaced with a cash buffer based on monthly expenses
portfolio = Portfolio(name='Portfolio', cash_accounts=cash_accounts, investment_accounts=investment_accounts, investment_risk_type_allocations=person.investment_risk_type_allocations, cash_buffer=person.cash_buffer, fx_rate=live_exchange_rates['EUR'])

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
