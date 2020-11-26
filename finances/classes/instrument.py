import pandas as pd


class InstrumentReader:
    @staticmethod
    def clean(row, str_columns):
        for col in row.keys():
            if col in str_columns:
                row[col] = row[col].upper()

        return row
    
    @staticmethod
    def load(file_name: str) -> pd.DataFrame:
        df_instruments = pd.read_csv(file_name)
        df_instruments.columns = df_instruments.columns.str.upper()

        str_columns = ['TICKER', 'ISIN', 'INSTRUMENT_CURRENCY', 'INSTRUMENT_RISK_LEVEL', 'INSTRUMENT_TYPE']
        df_instruments.apply(InstrumentReader.clean, str_columns=str_columns, axis='columns')

        return df_instruments
