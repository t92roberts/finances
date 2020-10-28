import sys
from datetime import datetime

import pandas as pd
import pytz
from yahoo_fin import stock_info

from classes import (CashAccount, Instrument, InvestmentAccount,
                     InvestmentDepot, Portfolio, Transaction)

if len(sys.argv) == 5:
    instruments_file = sys.argv[1]
    transactions_file = sys.argv[2]
    depots_file = sys.argv[3]
    cash_account_file = sys.argv[4]
else:
    print("Error: requires 'main.py <instruments.csv> <transactions.csv> <depots.csv> <cash_accounts.csv>'")
    exit(0)

# Load and parse the instruments into Instrument objects
df_instruments = pd.read_csv(instruments_file)
instruments = [Instrument(
    name=row['name'], isin=row['isin'], ticker=row['ticker'],
    currency=row['currency'], growth=row['growth']
) for index, row in df_instruments.iterrows()]

# Load and parse the transactions into Transaction objects
df_transactions = pd.read_csv(transactions_file)
transactions = []

instrument_live_prices = {}
live_exchange_rates = {}

for index, row in df_transactions.iterrows():
    # Cache live instrument prices
    if row['ticker'] not in instrument_live_prices:
        instrument_live_prices[row['ticker']
                               ] = stock_info.get_live_price(row['ticker'])

    # Cache currency exchange rates
    if row['currency'] not in live_exchange_rates:
        live_exchange_rates[row['currency']] = stock_info.get_live_price(
            row['currency'] + "DKK=X")

    transactions.append(
        Transaction(
            order=row['order'], direction=row['direction'], depot=row['depot'], isin=row['isin'], ticker=row['ticker'],
            lots=row['lots'], datetime=row['datetime'],
            price=row['price'], currency=row['currency'], live_price=instrument_live_prices[row['ticker']],
            exchange_rate=row['exchange_rate'], live_exchange_rate=live_exchange_rates[row['currency']],
            brokerage=row['brokerage']
        )
    )

# Load and parse the cash accounts
df_cash_acccounts = pd.read_csv(cash_account_file)
cash_accounts = [CashAccount(id=row['id'], name=row['name'], currency=row['currency'],
                             balance=row['balance']) for index, row in df_cash_acccounts.iterrows()]

# Load and parse the depots into InvestmentDepot objects
df_depots = pd.read_csv(depots_file)
depots = [InvestmentDepot(name=row['name'], id=row['id'])
          for index, row in df_depots.iterrows()]

# Add the transactions to the investment depots
for d in depots:
    for t in transactions:
        for i in instruments:
            if t.isin == i.isin:
                t.instrument = i

        if t.depot == d.id:
            d.transactions.append(t)

investment_account = InvestmentAccount(
    name="Test Investment Account", depots=depots)

portfolio = Portfolio(name='Test Portfolio')
portfolio.cash_accounts = cash_accounts
portfolio.investment_accounts.append(investment_account)

#######################################################################################################
print("Run:", datetime.now(pytz.timezone('Europe/Copenhagen')
                           ).strftime('%a %d-%m-%Y %H:%M:%S %Z'))

print("\nDepot instrument values =====================================================================")
for d in depots:
    print(d.print_instrument_values())

print("\nDepot total values ==========================================================================")
for d in depots:
    print(d.print_total_values())

print("\nInvestment Account instrument values ========================================================")
print(investment_account.print_instrument_values())

print("\nInvestment Account total values =============================================================")
print(investment_account.print_total_values())

print("\nPortfolio instrument values =================================================================")
print(portfolio.print_instrument_values())

print("\nPortfolio total instrument values ===========================================================")
print(portfolio.print_total_instrument_values())

print("\nPortfolio cash values =======================================================================")
print(portfolio.print_cash_values())

print("\nPortfolio asset allocation ==================================================================")
print(portfolio.print_asset_allocation())

print("\nPortfolio net worth =========================================================================")
print("\nNet worth: " + str(round(portfolio.net_worth(), 2)) + " DKK")
