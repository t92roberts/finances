import sys
from datetime import datetime
from statistics import median
import pytz
from yahoo_fin import stock_info
import pandas as pd

from classes import CashAccount, InvestmentAccount, Instrument, InvestmentDepot, Portfolio, Transaction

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
instruments = [Instrument(name=row['name'], isin=row['isin'], ticker=row['ticker'],
    currency=row['currency'], live_price=stock_info.get_live_price(row['ticker']))
    for index, row in df_instruments.iterrows()]

# Load and parse the transactions into Transaction objects
df_transactions = pd.read_csv(transactions_file)
transactions = [Transaction(
        order=row['order'], direction=row['direction'], depot=row['depot'], isin=row['isin'],
        lots=row['lots'], datetime=row['datetime'], price=row['price'],
        exchange_rate=row['exchange_rate'], brokerage=row['brokerage']) for index, row in df_transactions.iterrows()]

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
                t.live_price = i.live_price
        
        if t.depot == d.id:
            d.transactions.append(t)

investment_account = InvestmentAccount(name="Main Investment Account", depots=depots)

portfolio = Portfolio(name='Test')
portfolio.cash_accounts = cash_accounts
portfolio.investment_accounts.append(investment_account)

#######################################################################################################
print("Run:", datetime.now(pytz.timezone('Europe/Copenhagen')).strftime('%a %d-%m-%Y %H:%M:%S %Z'))

live_fx_rate = stock_info.get_live_price('EURDKK=X')
print(portfolio.print_summary(live_fx_rate, 2))