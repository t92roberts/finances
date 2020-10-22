import json
import sys
from datetime import datetime
from statistics import median
import pytz

from classes import CashAccount, InvestmentAccount, Instrument, InvestmentDepot, Transaction

if len(sys.argv) == 5:
    transactions_file = sys.argv[1]
    instruments_file = sys.argv[2]
    depots_file = sys.argv[3]
    cash_account_file = sys.argv[4]
else:
    print("Error: requires 'main.py <transactions.json> <instruments.json> <depots.json> <cash_accounts.json>'")
    exit(0)

# Load and parse the cash accounts
f = open(cash_account_file)
lines = json.load(f)
f.close()

cash_accounts = {}

for l in lines['cash_accounts']:
    id = l['id']
    name = l['name']
    currency = l['currency']
    balance = l['balance']

    cash_accounts[name] = CashAccount(id=id, name=name, currency=currency, balance=balance)

# Load and parse the transactions into Transaction objects
f = open(transactions_file)
lines = json.load(f)
f.close()

transactions = {}

for l in lines['transactions']:
    order = l['order']
    direction = l['direction']
    self = l['depot']
    isin = l['isin']
    lots = int(l['lots'])
    datetime = datetime.strptime(l['datetime'], '%d-%m-%Y %H:%M:%S')
    price = float(l['price'])
    exchange_rate = float(l['exchange_rate'])
    brokerage = float(l['brokerage'])

    transactions[order] = Transaction(order, direction, self, isin, lots, datetime, price, exchange_rate, brokerage)

f = open(instruments_file)
lines = json.load(f)
f.close()

# Load and parse the instruments into Instrument objects
instruments = {}

for l in lines['instruments']:
    name = l['name']
    isin = l['isin']
    ticker = l['ticker']
    growth = l['growth']
    currency = l['currency']
    growth = median(growth)

    instruments[ticker] = Instrument(name=name, isin=isin, ticker=ticker, currency=currency, growth=growth)

# Load and parse the depots into InvestmentDepot objects
f = open(depots_file)
lines = json.load(f)
f.close()

depots = {}

for l in lines['depots']:
    name = l['name']
    id = l['id']

    depots[name] = InvestmentDepot(name=name, id=id)

# Add the instruments to the transactions, and the transactions to the depots
for d in depots.values():
    for t in transactions.values():
        for i in instruments.values():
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

for depot in account.depots.values():
    for i in depot.get_instruments():
        live_prices[i.ticker] = i.get_live_price()

print(account.print_summary_dkk(live_prices))