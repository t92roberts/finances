from datetime import date

import pandas as pd
from yahoo_fin import stock_info

class FutureExpense:
    def __init__(self, date: date, description: str, amount: float, currency: str, amount_dkk: float):
        self.date = date
        self.description = description
        self.amount = amount
        self.currency = currency
        self.amount_dkk = amount_dkk

class FutureExpenseReader:
    @staticmethod
    def convert_to_dkk(row: pd.Series, fx_rates: dict) -> float:
        amount = row['AMOUNT']
        currency = row['CURRENCY'].upper()

        if currency == 'DKK':
            return amount

        return amount * fx_rates[currency]

    @staticmethod
    def load(file_name: str) -> pd.DataFrame:
        df_future_expenses = pd.read_csv(file_name)
        df_future_expenses.columns = df_future_expenses.columns.str.upper()
        currencies = df_future_expenses['CURRENCY'].unique()

        fx_rates = {'DKK': 1.0}

        for c in currencies:
            c = c.upper()
            if c != 'DKK':
                fx_rates[c] = stock_info.get_live_price(c + "DKK=X")

        df_future_expenses['AMOUNT_DKK'] = df_future_expenses.apply(FutureExpenseReader.convert_to_dkk, fx_rates=fx_rates, axis='columns')

        return df_future_expenses
