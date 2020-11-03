from classes.currency import Currency

class CashAccount:
    def __init__(self, id='', name='', currency='', balance=0.0):
        self.id = id
        self.name = name
        self.currency = currency
        self.balance = balance

    def __str__(self):
        return "Cash: " + str(self.name) \
            + "\n| Balance: " + str(self.balance) + \
            " " + str(self.currency) + " |"

    def cash_values(self):
        return {Currency(name=self.currency): self.balance}
