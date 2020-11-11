import pandas as pd
from yahoo_fin import stock_info

class Instrument:
    def __init__(self, name: str, ticker: str, isin: str, currency: str, risk_level: str, risk_level_target: float, growth: float, live_price: float):
        self.name = name
        self.ticker = ticker
        self.isin = isin
        self.currency = currency
        self.risk_level = risk_level
        self.risk_level_target = risk_level_target
        self.growth = growth
        self.live_price = live_price

class InstrumentReader:
    @staticmethod
    def load(file_name: str) -> list[Instrument]:
        df_instruments = pd.read_csv(file_name)

        return [Instrument(
            name=row['name'], isin=row['isin'], ticker=row['ticker'], currency=row['currency'],
            risk_level=row['risk_level'], risk_level_target=row['risk_level_target'],
            growth=row['growth'], live_price=stock_info.get_live_price(row['ticker'])
        ) for index, row in df_instruments.iterrows()]
