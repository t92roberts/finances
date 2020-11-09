import pandas as pd
from datetime import date, datetime

class Transaction:
    def __init__(self, authorised_date: date, text: str, logged_date: date, amount: float, balance: float):
        self.authorised_date = authorised_date
        self.text = text
        self.logged_date = logged_date
        self.amount = amount
        self.balance = balance

class TransactionReader:
    @staticmethod
    def load(file_name=""):
        df_transactions = pd.read_csv(
            file_name,
            delimiter=";",
            decimal=',',
            encoding='mbcs',
            skip_blank_lines=True
        )

        return [Transaction(
            authorised_date=datetime.strptime(row['Bogført'], '%d-%m-%Y').date(),
            text=row['Tekst'],
            logged_date=datetime.strptime(row['Rentedato'], '%d-%m-%Y').date(),
            amount=row['Beløb'],
            balance=row['Saldo']
        ) for index, row in df_transactions.iterrows()]