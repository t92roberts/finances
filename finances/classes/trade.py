import pandas as pd
from yahoo_fin import stock_info
from datetime import datetime


class TradeReader:
    @staticmethod
    def clean(row, str_columns):
        for col in row.keys():
            if col in str_columns:
                row[col] = row[col].upper()

        return row
    
    @staticmethod
    def add_live_values(row, live_prices, live_fx_rates):
        row['LIVE_PRICE'] = live_prices[row['TICKER']]
        row['LIVE_EXCHANGE_RATE'] = live_fx_rates[row['CURRENCY']]
        row['LIVE_PRICE_LIVE_EXCHANGE_RATE'] = row['LIVE_PRICE'] * row['LIVE_EXCHANGE_RATE']

        if row['DIRECTION'] in ['BUY', 'B', 'KØB', 'K']:
            lots_modifier = 1.0
        elif row['DIRECTION'] in ['SELL', 'S', 'SÆLGE']:
            lots_modifier = -1.0
        
        row['BROKERAGE_SETTLED_EXCHANGE_RATE'] = row['BROKERAGE'] * row['EXCHANGE_RATE']
        row['BROKERAGE_LIVE_EXCHANGE_RATE'] = row['BROKERAGE'] * row['LIVE_EXCHANGE_RATE']
        
        row['SETTLED_VALUE'] = lots_modifier * row['LOTS'] * row['PRICE']
        row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE'] = row['SETTLED_VALUE'] * row['EXCHANGE_RATE']

        row['LIVE_VALUE'] = lots_modifier * row['LOTS'] * row['LIVE_PRICE']
        row['SETTLED_VALUE_LIVE_EXCHANGE_RATE'] = row['SETTLED_VALUE'] * row['LIVE_EXCHANGE_RATE']

        row['LIVE_VALUE_LIVE_EXCHANGE_RATE'] = row['LIVE_VALUE'] * row['LIVE_EXCHANGE_RATE']

        row['FX_CHANGE'] = row['SETTLED_VALUE_LIVE_EXCHANGE_RATE'] - row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE']
        row['VALUE_DIFF'] = row['LIVE_VALUE_LIVE_EXCHANGE_RATE'] - row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE']
        row['VALUE_DIFF_FX_ADJ'] = row['VALUE_DIFF'] + row['FX_CHANGE']
        
        return row

    @staticmethod
    def load(file_name: str) -> pd.DataFrame:
        date_columns = ['DATETIME']
        date_parser = lambda d: datetime.strptime(d, "%d-%m-%Y %H:%M:%S")
        df_trades = pd.read_csv(file_name, parse_dates=date_columns, date_parser=date_parser)

        str_columns = ['DIRECTION', 'ISIN', 'TICKER', 'CURRENCY']
        df_trades.apply(TradeReader.clean, str_columns=str_columns, axis='columns')

        live_fx_rates = dict()
        currencies = df_trades['CURRENCY'].unique()   

        for c in currencies:
            if c == "DKK":
                live_fx_rates[c] = 1.0
            else:
                live_fx_rates[c] = stock_info.get_live_price(c + "DKK=X")

        live_prices = dict()
        tickers = df_trades['TICKER'].unique()
        
        for i in tickers:
            live_prices[i] = stock_info.get_live_price(i)
        
        return df_trades.apply(TradeReader.add_live_values, live_prices=live_prices, live_fx_rates=live_fx_rates, axis='columns')
