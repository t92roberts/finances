from datetime import date
from dateutil.relativedelta import relativedelta

import pandas as pd

def numberOfDays(y: int, m: int) -> int:
        leap = 0
        if y % 400 == 0:
            leap = 1
        elif y % 100 == 0:
            leap = 0
        elif y % 4 == 0:
            leap = 1
        if m == 2:
            return 28 + leap

        if m in [1,3,5,7,8,10,12]:
            return 31
        return 30


class PersonReader:
    @staticmethod
    def prep_data(row: pd.Series, str_columns: list[str]) -> pd.Series:
        for col in row.keys():
            if col in str_columns:
                row[col] = row[col].upper()

        row['AGE_DELTA'] = relativedelta(date.today(), row['DATE_OF_BIRTH'])
        days_in_month = numberOfDays(row['DATE_OF_BIRTH'].year, row['DATE_OF_BIRTH'].month)
        row['AGE'] = row['AGE_DELTA'].years + (row['AGE_DELTA'].months / 12) + ((row['AGE_DELTA'].days / days_in_month) / 12)

        row['LOW_RISK_ALLOCATION'] = row['AGE'] / row['DEATH_AGE']
        row['HIGH_RISK_ALLOCATION'] = 1 - row['LOW_RISK_ALLOCATION']

        return row

    @staticmethod
    def load(file_name: str) -> pd.DataFrame:
        df_people = pd.read_csv(file_name)
        df_people.columns = df_people.columns.str.upper()

        date_columns = ['DATE_OF_BIRTH']
        str_columns = ['CASH_BUFFER_CURRENCY']

        for col in date_columns:
            df_people[col] = pd.to_datetime(df_people[col], format='%Y-%m-%d')
        
        return df_people.apply(PersonReader.prep_data, str_columns=str_columns, axis='columns')
