from classes.transaction import TransactionReader
import pandas as pd

from classes.currency import Currency

class CashAccount:
    def __init__(self, id: str, name: str, currency: str, transactions_file: str):
        self.id = id
        self.name = name
        self.currency = currency

        self.transactions = TransactionReader.load(transactions_file)
        
        # Get balance from latest transaction
        self.balance = self.transactions[0].balance

    def cash_values(self) -> Currency:
        return {Currency(name=self.currency): self.balance}


class CashAccountReader:
    @staticmethod
    def load(cash_account_file: str, transactions_file: str) -> CashAccount:
        df_cash_acccounts = pd.read_csv(cash_account_file)
        cash_account = df_cash_acccounts.iloc[0]

        return CashAccount(id=cash_account['id'], name=cash_account['name'], currency=cash_account['currency'], transactions_file=transactions_file)
