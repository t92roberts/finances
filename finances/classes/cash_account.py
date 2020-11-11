from classes.transaction import TransactionReader
import pandas as pd

from classes.currency import Currency

class CashAccount:
    def __init__(self, id: str, name: str, currency: str, balance: float):
        self.id = id
        self.name = name
        self.currency = currency
        self.balance = balance

    def cash_values(self) -> Currency:
        return {Currency(name=self.currency): self.balance}


class CashAccountReader:
    @staticmethod
    def load(cash_account_file: str, balance: float) -> CashAccount:
        df_cash_acccounts = pd.read_csv(cash_account_file)
        cash_account = df_cash_acccounts.iloc[0]

        return CashAccount(id=cash_account['id'], name=cash_account['name'], currency=cash_account['currency'], balance=balance)
