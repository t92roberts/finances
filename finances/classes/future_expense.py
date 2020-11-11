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
    def load(file_name: str) -> list[FutureExpense]:
        df_expenses = pd.read_csv(file_name)

        expenses = []
        live_exchange_rates = {'DKK': 1.0}

        for index, row in df_expenses.iterrows():
            currency = row['currency'].upper()
            if currency not in live_exchange_rates:
                live_exchange_rates[currency] = stock_info.get_live_price(currency + "DKK=X")
            
            amount_dkk = row['amount'] * live_exchange_rates[currency]
        
            expenses.append(
                FutureExpense(date=row['date'], description=row['description'], amount=row['amount'], currency=row['currency'], amount_dkk=amount_dkk)
            )
        
        return expenses
