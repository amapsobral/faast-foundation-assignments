"""Functions for loading life expectancy data from disk."""
# pylint: disable=too-few-public-methods

from abc import ABC, abstractmethod
import pandas as pd

DEFAULT_DATA_FILE_PATH_TSV = "life_expectancy/data/eu_life_expectancy_raw.tsv"
DEFAULT_DATA_FILE_PATH_JSON = "life_expectancy/data/eurostat_life_expect.json"


class FileFormat:
    """Supported data file formats."""
    TSV = "tsv"
    JSON = "json"

class DataLoader(ABC):
    """Loads life expectancy data from a file path."""

    def __init__(self, file_path):
        self.file_path = file_path

    @abstractmethod
    def load_data(self) -> pd.DataFrame:
        """Load life expectancy data from a file."""

class TSVDataLoader(DataLoader):
    """Loader for TSV files."""

    def load_data(self) -> pd.DataFrame:
        return pd.read_csv(self.file_path, sep="\t")

class JSONDataLoader(DataLoader):
    """Loader for JSON files."""

    def load_data(self) -> pd.DataFrame:
        return pd.read_json(self.file_path)

class LoaderProcessor:
    """Selects the loader matching the file format."""

    def __init__(self, file_format: str, file_path: str | None = None):
        if file_format == FileFormat.TSV:
            self.loader = TSVDataLoader(file_path or DEFAULT_DATA_FILE_PATH_TSV)
        elif file_format == FileFormat.JSON:
            self.loader = JSONDataLoader(file_path or DEFAULT_DATA_FILE_PATH_JSON)
        else:
            raise ValueError(f"Unsupported file format: {file_format}")

    def process(self) -> pd.DataFrame:
        """Load the data with the selected loader."""
        return self.loader.load_data()
