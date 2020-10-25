import sys
from datetime import datetime
from statistics import median
import pytz
import pandas as pd

from classes import CashAccount, InvestmentAccount, Instrument, InvestmentDepot, Transaction

if len(sys.argv) == 5:
    transactions_file = sys.argv[1]
    instruments_file = sys.argv[2]
    depots_file = sys.argv[3]
    cash_account_file = sys.argv[4]
else:
    print("Error: requires 'main.py <transactions.csv> <instruments.csv> <depots.csv> <cash_accounts.csv>'")
    exit(0)

# Load and parse the transactions into Transaction objects
df_transactions = pd.read_csv(transactions_file)
transactions = [Transaction(
        order=row['order'], direction=row['direction'], depot=row['depot'], isin=row['isin'],
        lots=row['lots'], datetime=row['datetime'], price=row['price'],
        exchange_rate=row['exchange_rate'], brokerage=row['brokerage']) for index, row in df_transactions.iterrows()]

# Load and parse the instruments into Instrument objects
df_instruments = pd.read_csv(instruments_file)
instruments = [Instrument(name=row['name'], isin=row['isin'], ticker=row['ticker'], currency=row['currency'], growth=row['growth']) for index, row in df_instruments.iterrows()]

# Load and parse the cash accounts
df_cash_acccounts = pd.read_csv(cash_account_file)
cash_accounts = [CashAccount(id=row['id'], name=row['name'], currency=row['currency'], balance=row['balance']) for index, row in df_cash_acccounts.iterrows()]

# Load and parse the depots into InvestmentDepot objects
df_depots = pd.read_csv(depots_file)
depots = [InvestmentDepot(name=row['name'], id=row['id']) for index, row in df_depots.iterrows()]

# Add the instruments to the transactions, and the transactions to the depots
for d in depots:
    for t in transactions:
        for i in instruments:
            if i.isin == t.isin:
                t.set_instrument(i)

        if t.depot == d.id:
            d.add_transaction(t)

account = InvestmentAccount(name="Main Investment Account", depots=depots)

#######################################################################################################
print("Run:", datetime.now(pytz.timezone('Europe/Copenhagen')).strftime('%a %d-%m-%Y %H:%M:%S %Z'))

live_prices = {}
fx_rate = Instrument(name='EUR/DKK', ticker='EURDKK=X', currency='DKK')
live_prices[fx_rate.ticker] = fx_rate.get_live_price()

for depot in account.depots:
    for i in depot.get_instruments():
        live_prices[i.ticker] = i.get_live_price()

print(account.print_summary_dkk(live_prices))