import pandas as pd


class InvestmentDepotReader:
    @staticmethod
    def load(file_name: str) -> pd.DataFrame:
        df_depots = pd.read_csv(file_name)
        df_depots.columns = df_depots.columns.str.upper()

        return df_depots
