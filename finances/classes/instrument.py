class Instrument:
    def __init__(self, name='', ticker='', isin='', currency='', risk_level='', risk_level_target=0.0, growth=0.0, live_price=0.0):
        self.name = name
        self.ticker = ticker
        self.isin = isin
        self.currency = currency
        self.risk_level = risk_level
        self.risk_level_target = risk_level_target
        self.growth = growth
        self.live_price = live_price

    def __str__(self):
        return '| Name: ' + self.name + " | Ticker: " + self.ticker + " | ISIN: " + self.isin \
            + " | Currency: " + self.currency + " | Growth: " + \
            str(round(100 * self.growth, 2)) + "% |"
