"""Functions for cleaning the life expectancy dataset."""
# pylint: disable=too-few-public-methods
from abc import ABC, abstractmethod

import pandas as pd

from .loading import FileFormat
from .region import Region


class DataCleaner(ABC):
    """Cleans raw data into the common long schema and filters by region."""

    @abstractmethod
    def normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert raw data to columns: unit, sex, age, region, year, value."""

    def clean(self, df: pd.DataFrame, region: Region = Region.PT) -> pd.DataFrame:
        """Normalize the data, then filter for the region and sort by year."""
        long_df = self.normalize(df).dropna(subset=["year", "value"])
        long_df["year"] = long_df["year"].astype(int)
        return long_df[long_df["region"] == region.value].sort_values(
            "year",
            ascending=False
        ).reset_index(drop=True)


class TSVDataCleaner(DataCleaner):
    """Cleaner for the wide Eurostat TSV layout."""

    def normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        df_info = df.iloc[:, 0].str.split(",", expand=True)
        df_info.columns = ["unit", "sex", "age", "region"]

        wide_df = pd.concat([df_info, df.iloc[:, 1:]], axis=1)

        long_df = wide_df.melt(
            id_vars=["unit", "sex", "age", "region"],
            var_name="year",
            value_name="value",
        )

        long_df["year"] = pd.to_numeric(long_df["year"], errors="coerce")
        long_df["value"] = pd.to_numeric(
            long_df["value"].astype(str).str.extract(r"(\d+\.?\d*)")[0],
            errors="coerce",
        )
        return long_df


class JSONDataCleaner(DataCleaner):
    """Cleaner for the already-long Eurostat JSON layout."""

    def normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        long_df = df.rename(columns={"country": "region", "life_expectancy": "value"})
        return long_df[["unit", "sex", "age", "region", "year", "value"]]


class CleanerProcessor:
    """Selects the cleaner matching the file format."""

    def __init__(self, file_format: str):
        if file_format == FileFormat.TSV:
            self.cleaner = TSVDataCleaner()
        elif file_format == FileFormat.JSON:
            self.cleaner = JSONDataCleaner()
        else:
            raise ValueError(f"Unsupported file format: {file_format}")

    def process(self, df: pd.DataFrame, region: Region = Region.PT) -> pd.DataFrame:
        """Clean the data with the selected cleaner."""
        return self.cleaner.clean(df, region)
