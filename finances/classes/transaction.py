import pandas as pd

from datetime import date, datetime
import calendar

class Transaction:
    def __init__(self, authorised_date: date, text: str, logged_date: date, amount: float, balance: float, label: str):
        self.authorised_date = authorised_date
        self.text = text
        self.logged_date = logged_date
        self.amount = amount
        self.balance = balance
        self.label = label

class TransactionReader:
    @staticmethod
    def add_months(source_date: date, months: int) -> date:
        month = source_date.month - 1 + months
        year = source_date.year + month // 12
        month = month % 12 + 1
        day = min(source_date.day, calendar.monthrange(year, month)[1])
        return date(year, month, day)

    @staticmethod
    def load(file_name: str, transaction_labeller, months: int) -> list[Transaction]:
        date_parser = lambda x: datetime.strptime(x, "%d-%m-%Y")

        df_transactions = pd.read_csv(file_name, delimiter=";", decimal=',', encoding='mbcs', parse_dates=['Bogført', 'Rentedato'], date_parser=date_parser, skip_blank_lines=True)

        lower_bound_date = TransactionReader.add_months(date.today(), -months)
        month_start = pd.Timestamp(lower_bound_date.year, lower_bound_date.month, 1)
        filter_mask = (df_transactions['Rentedato'] >= month_start) & (df_transactions['Rentedato'] <= pd.Timestamp.now())
        df_transactions = df_transactions[filter_mask]

        # Assign labels to expenses based on the transaction text
        df_transactions['Label'] = df_transactions.apply(transaction_labeller, axis='columns')
        
        return [Transaction(
            authorised_date=row['Bogført'].date(),
            text=row['Tekst'],
            logged_date=row['Rentedato'].date(),
            amount=row['Beløb'],
            balance=row['Saldo'],
            label=row['Label']
        ) for index, row in df_transactions.iterrows()]
