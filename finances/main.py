import sys
from datetime import datetime

import pandas as pd
import pytz
from yahoo_fin import stock_info

from classes import (CashAccount, Instrument, InvestmentAccount, InvestmentDepot, Person, Portfolio, Transaction)

if len(sys.argv) == 5:
    instruments_file = sys.argv[1]
    transactions_file = sys.argv[2]
    depots_file = sys.argv[3]
    cash_account_file = sys.argv[4]
else:
    print("Error: requires 'main.py <instruments.csv> <transactions.csv> <depots.csv> <cash_accounts.csv>'")
    exit(0)

# Load and parse the instruments into Instrument objects
print("\nLoading instruments...")
df_instruments = pd.read_csv(instruments_file)
instruments = [Instrument(
    name=row['name'], isin=row['isin'], ticker=row['ticker'], currency=row['currency'],
    risk_level=row['risk_level'], risk_level_target=row['risk_level_target'],
    growth=row['growth']
) for index, row in df_instruments.iterrows()]
print("Done.")

# Load and parse the transactions into Transaction objects
print("\nLoading transactions...")
df_transactions = pd.read_csv(transactions_file)
transactions = []

instrument_live_prices = {}
live_exchange_rates = {}

print("\Adding live market prices to transactions...")
for index, row in df_transactions.iterrows():
    # Cache currency exchange rates
    if row['currency'] not in live_exchange_rates:
        live_exchange_rates[row['currency']] = stock_info.get_live_price(row['currency'] + "DKK=X")
        print(row['currency'] + "/DKK: " + str(live_exchange_rates[row['currency']]) + " DKK")
    
    # Cache live instrument prices
    if row['ticker'] not in instrument_live_prices:
        live_price = stock_info.get_live_price(row['ticker'])
        instrument_live_prices[row['ticker']] = live_price
        print(row['ticker'] + ": " + str(instrument_live_prices[row['ticker']] * live_exchange_rates[row['currency']]) + " DKK")

    transactions.append(
        Transaction(
            order=row['order'], direction=row['direction'], depot=row['depot'], isin=row['isin'], ticker=row['ticker'],
            lots=row['lots'], datetime=row['datetime'],
            price=row['price'], currency=row['currency'], live_price=instrument_live_prices[row['ticker']],
            exchange_rate=row['exchange_rate'], live_exchange_rate=live_exchange_rates[row['currency']],
            brokerage=row['brokerage']
        )
    )
print("Done.")

print("\nAdding instruments to transactions...")
# Add instruments to transactions
for t in transactions:
    for i in instruments:
        if t.isin == i.isin:
            t.instrument = i
print("Done.")

print("\nLoading cash accounts...")
# Load and parse the cash accounts
df_cash_acccounts = pd.read_csv(cash_account_file)
cash_accounts = [CashAccount(id=row['id'], name=row['name'], currency=row['currency'],
                             balance=row['balance']) for index, row in df_cash_acccounts.iterrows()]
print("Done.")

print("\nLoading investment depots...")
# Load and parse the depots into InvestmentDepot objects
df_depots = pd.read_csv(depots_file)
depots = [InvestmentDepot(name=row['name'], id=row['id']) for index, row in df_depots.iterrows()]
print("Done.")

print("\nAdding transactions to investment depots...")
# Add the transactions to investment depots
for d in depots:
    d.add_transactions(transactions)
print("Done.")

investment_accounts = [InvestmentAccount(name="Investment Account", depots=depots)]

portfolios = [Portfolio(name='Portfolio', cash_accounts=cash_accounts, investment_accounts=investment_accounts)]

#######################################################################################################
print("\nRun:", datetime.now(pytz.timezone('Europe/Copenhagen')
                           ).strftime('%a %d-%m-%Y %H:%M:%S %Z'))
print("\n=============================================================================================")

rounding = 2

for d in depots:
    print("\nDepot instrument values =====================================================================")
    print(d.print_instrument_values())
    print("\nDepot total values ==========================================================================")
    print(d.print_total_values())

for ia in investment_accounts:
    print("\nInvestment Account instrument values ========================================================")
    print(ia.print_instrument_values())
    print("\nInvestment Account total values =============================================================")
    print(ia.print_total_values())

for p in portfolios:
    print("\nPortfolio instrument values =================================================================")
    print(p.print_instrument_values())
    print("\nPortfolio total investments value ===========================================================")
    print(p.print_total_investments_value())
    print("\nPortfolio cash values =======================================================================")
    print(p.print_cash_values())
    print("\nPortfolio net worth =========================================================================")
    print(str(round(p.net_worth, rounding)) + " DKK")
    print("\nLive portfolio current asset allocations ====================================================")
    print(p.print_asset_allocation())

person = Person(name="Test", date_of_birth="1990-01-01", death_age=100.0)

investment_risk_type_allocations = {
    'low': person.progress,
    'high': 1 - person.progress
}

# Will eventually be replaced with a cash buffer based on monthly expenses
cash_buffer = 0
for p in portfolios:
    cash_buffer += p.cash_value

print("\nLive portfolio target allocations ================================================")
for p in portfolios:
    portfolio_target_allocations = p.target_allocations(cash_buffer=cash_buffer)
    for k, v in portfolio_target_allocations.items():
        print(k + ": " + str(round(100 * v, rounding)) + "% (" + str(round(p.net_worth * v, rounding)) + ")")

    for ia in investment_accounts:
        ia_target_allocations = ia.target_allocations(portfolio_target_allocations=portfolio_target_allocations, investment_risk_type_allocations=investment_risk_type_allocations)
        for k, v in ia_target_allocations.items():
            if k.name == "DKK":
                print(k.name + ": " + str(round(100 * v, rounding)) + "% (" + str(round(p.net_worth * v - cash_buffer, rounding)) + ")")
            else:
                print(k.name + ": " + str(round(100 * v, rounding)) + "% (" + str(round(p.net_worth * v, rounding)) + ")")