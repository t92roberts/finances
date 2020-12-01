import pandas as pd

from datetime import date, datetime
import calendar


class TransactionReader:
    @staticmethod
    def add_months(source_date: date, months: int) -> date:
        month = source_date.month - 1 + months
        year = source_date.year + month // 12
        month = month % 12 + 1
        day = min(source_date.day, calendar.monthrange(year, month)[1])
        return date(year, month, day)

    @staticmethod
    def load(file_name: str, transaction_labeller, months: int) -> pd.DataFrame:
        date_columns = ['Bogført', 'Rentedato']
        date_parser = lambda d: datetime.strptime(d, "%d-%m-%Y")
        df_transactions = pd.read_csv(file_name, delimiter=";", decimal=',', encoding='mbcs', parse_dates=date_columns, date_parser=date_parser, skip_blank_lines=True)

        column_renaming = {
            'Bogført': 'AUTHORISED_DATE',
            'Tekst': 'TEXT',
            'Rentedato': 'LOGGED_DATE',
            'Beløb': 'AMOUNT',
            'Saldo': 'BALANCE'
            }
        df_transactions.rename(columns=column_renaming, inplace=True)

        lower_bound_date = TransactionReader.add_months(date.today(), -months)
        month_start = pd.Timestamp(lower_bound_date.year, lower_bound_date.month, 1)
        df_transactions = df_transactions[df_transactions['LOGGED_DATE'] >= month_start]

        # Assign labels to expenses based on the transaction text
        df_transactions['LABEL'] = df_transactions.apply(transaction_labeller, axis='columns')

        return df_transactions
