from datetime import date
from dateutil.relativedelta import relativedelta

import pandas as pd

def numberOfDays(y, m):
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


class Person:
    def __init__(self, name="", date_of_birth="9999-12-31", death_age=100.0, cash_buffer=0.0):
        self.name = name
        self.date_of_birth = date.fromisoformat(date_of_birth)
        self.death_age = death_age
        self.cash_buffer = cash_buffer

        self.age_delta = relativedelta(date.today(), self.date_of_birth)
        days_in_month = numberOfDays(self.date_of_birth.year, self.date_of_birth.month)
        self.age = self.age_delta.years + (self.age_delta.months / 12) + ((self.age_delta.days / days_in_month) / 12)

        self.progress = self.age / self.death_age

        self.investment_risk_type_allocations = {
            'low': self.progress,
            'high': 1 - self.progress
        }


class PersonReader:
    @staticmethod
    def load(file_name=''):
        df_people = pd.read_csv(file_name)
        person = df_people.iloc[0]
        return Person(name=person['name'], date_of_birth=person['date_of_birth'], death_age=person['death_age'], cash_buffer=person['cash_buffer'])
