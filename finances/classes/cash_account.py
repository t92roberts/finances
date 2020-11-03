import pandas as pd

from classes.currency import Currency

class CashAccount:
    def __init__(self, id='', name='', currency='', balance=0.0):
        self.id = id
        self.name = name
        self.currency = currency
        self.balance = balance

    def cash_values(self):
        return {Currency(name=self.currency): self.balance}


class CashAccountReader:
    @staticmethod
    def load(file_name=''):
        df_cash_acccounts = pd.read_csv(file_name)
        return [CashAccount(id=row['id'], name=row['name'], currency=row['currency'], balance=row['balance']) for index, row in df_cash_acccounts.iterrows()]
