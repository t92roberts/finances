import sys

from datetime import datetime
from statistics import median
import json
from classes import Account, Instrument, InvestmentDepot, LivePriceMemoised, Transaction

if len(sys.argv) == 4:
    transactions_file = sys.argv[1]
    instruments_file = sys.argv[2]
    depots_file = sys.argv[3]
else:
    print("Error: requires 'main.py <transactions.json> <instruments.json> <depots.json>'")
    exit(0)

# Load and parse transactions into Transaction objects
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

    transactions[order] = Transaction(
        order, direction, self, isin, lots, datetime, price, exchange_rate, brokerage)

f = open(instruments_file)
lines = json.load(f)
f.close()

# Load and parse instruments into Instrument objects
instruments = {}

for l in lines['instruments']:
    name = l['name']
    isin = l['isin']
    ticker = l['ticker']
    growth = l['growth']
    currency = l['currency']
    growth = median(growth)

    instruments[ticker] = Instrument(
        name=name, isin=isin, ticker=ticker, currency=currency, growth=growth)

# Load and parse depots into InvestmentDepot objects
f = open(depots_file)
lines = json.load(f)
f.close()

depots = {}

for l in lines['depots']:
    name = l['name']
    id = l['id']
    tax_rate = l['tax_rate']

    depots[name] = InvestmentDepot(name=name, id=id, tax_rate=tax_rate)

# Add the instruments to the transactions, and the transactions to the depots
for d in depots.values():
    for t in transactions.values():
        for i in instruments.values():
            if i.isin == t.isin:
                t.instrument = i

        if t.depot == d.id:
            d.add_transaction(t)

account = Account(name="Main Account", depots=depots)

#######################################################################################################
live_prices = {}
fx_rate = LivePriceMemoised('EURDKK=X')
live_prices[fx_rate.ticker] = LivePriceMemoised(fx_rate.ticker).get()

for depot in account.depots.values():
    instruments = depot.get_instruments()

    for i in instruments:
        live_prices[i.ticker] = LivePriceMemoised(i.ticker).get()

print(account.print_summary_dkk(live_prices))