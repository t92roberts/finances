from datetime import datetime

import pandas as pd
from yahoo_fin import stock_info

class FutureExpenseReader:
    @staticmethod
    def convert_to_dkk(row: pd.Series, fx_rates: dict) -> float:
        amount = row['AMOUNT']
        currency = row['CURRENCY'].upper()

        if row['DATE'] < datetime.today():
            print('Expense:', row['DESCRIPTION'], 'for', row['AMOUNT'], row['CURRENCY'], 'was due on', row['DATE'].date())

        if currency == 'DKK':
            return amount

        return amount * fx_rates[currency]

    @staticmethod
    def load(file_name: str) -> pd.DataFrame:
        parse_dates = ['DATE']
        date_parser = lambda d: datetime.strptime(d, "%d-%m-%Y")
        df_future_expenses = pd.read_csv(file_name, parse_dates=parse_dates, date_parser=date_parser)

        currencies = df_future_expenses['CURRENCY'].unique()

        fx_rates = {'DKK': 1.0}

        for c in currencies:
            c = c.upper()
            if c != 'DKK':
                fx_rates[c] = stock_info.get_live_price(c + "DKK=X")

        df_future_expenses['AMOUNT_DKK'] = df_future_expenses.apply(FutureExpenseReader.convert_to_dkk, fx_rates=fx_rates, axis='columns')

        return df_future_expenses
