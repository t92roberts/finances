import pandas as pd
from yahoo_fin import stock_info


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

        if row['DIRECTION'] in ['BUY', 'B', 'KØB', 'K']:
            lots_modifier = 1.0
        elif row['DIRECTION'] in ['SELL', 'S', 'SÆLGE']:
            lots_modifier = -1.0
        
        row['SETTLED_BROKERAGE'] = row['BROKERAGE'] * row['EXCHANGE_RATE']
        row['LIVE_BROKERAGE'] = row['BROKERAGE'] * row['LIVE_EXCHANGE_RATE']
        
        row['SETTLED_VALUE'] = lots_modifier * row['LOTS'] * row['PRICE']
        row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE'] = row['SETTLED_VALUE'] * row['EXCHANGE_RATE']
        row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE_SETTLED_BROKERAGE'] = row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE'] + row['SETTLED_BROKERAGE']

        row['LIVE_VALUE'] = lots_modifier * row['LOTS'] * row['LIVE_PRICE']
        row['SETTLED_VALUE_LIVE_EXCHANGE_RATE'] = row['SETTLED_VALUE'] * row['LIVE_EXCHANGE_RATE']
        row['SETTLED_VALUE_LIVE_EXCHANGE_RATE_LIVE_BROKERAGE'] = row['SETTLED_VALUE_LIVE_EXCHANGE_RATE'] + row['LIVE_BROKERAGE']

        row['LIVE_VALUE_LIVE_EXCHANGE_RATE'] = row['LIVE_VALUE'] * row['LIVE_EXCHANGE_RATE']
        row['LIVE_VALUE_LIVE_EXCHANGE_RATE_LIVE_BROKERAGE'] = row['LIVE_VALUE_LIVE_EXCHANGE_RATE'] + row['LIVE_BROKERAGE']

        row['FX_CHANGE'] = row['SETTLED_VALUE_LIVE_EXCHANGE_RATE'] - row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE']
        row['VALUE_DIFF'] = row['LIVE_VALUE_LIVE_EXCHANGE_RATE'] - row['SETTLED_VALUE_SETTLED_EXCHANGE_RATE']
        row['VALUE_DIFF_FX_ADJ'] = row['VALUE_DIFF'] + row['FX_CHANGE']
        
        return row

    @staticmethod
    def load(file_name: str) -> pd.DataFrame:
        df_trades = pd.read_csv(file_name)
        df_trades.columns = df_trades.columns.str.upper()

        str_columns = ['DIRECTION', 'ISIN', 'TICKER', 'CURRENCY']
        df_trades.apply(TradeReader.clean, str_columns=str_columns, axis='columns')

        live_fx_rates = dict()
        currencies = df_trades['CURRENCY'].unique()        
        live_prices = dict()
        tickers = df_trades['TICKER'].unique()

        for c in currencies:
            if c == "DKK":
                live_fx_rates[c] = 1.0
            else:
                live_fx_rates[c] = stock_info.get_live_price(c + "DKK=X")

        for i in tickers:
            live_prices[i] = stock_info.get_live_price(i)
        
        return df_trades.apply(TradeReader.add_live_values, live_prices=live_prices, live_fx_rates=live_fx_rates, axis='columns')
