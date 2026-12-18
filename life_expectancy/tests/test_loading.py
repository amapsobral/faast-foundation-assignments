"""Tests for loading data"""

import pandas as pd
import pytest

from life_expectancy.loading import (
    FileFormat,
    JSONDataLoader,
    LoaderProcessor,
    TSVDataLoader,
)


def test_tsv_loader(eu_life_expectancy_raw, tmp_path):
    """Test loading the raw fixture from a temporary TSV file."""
    source_path = tmp_path / "eu_life_expectancy_raw.tsv"
    eu_life_expectancy_raw.to_csv(source_path, sep="\t", index=False)

    loaded = TSVDataLoader(str(source_path)).load_data()

    pd.testing.assert_frame_equal(loaded, eu_life_expectancy_raw)


def test_json_loader(tmp_path):
    """Test loading a temporary JSON file."""
    expected = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    source_path = tmp_path / "data.json"
    expected.to_json(source_path)

    loaded = JSONDataLoader(str(source_path)).load_data()

    pd.testing.assert_frame_equal(loaded, expected)


@pytest.mark.parametrize(
    "file_format, loader_cls",
    [(FileFormat.TSV, TSVDataLoader), (FileFormat.JSON, JSONDataLoader)],
)
def test_loader_processor_picks_loader(file_format, loader_cls):
    """The processor selects the loader matching the format."""
    assert isinstance(LoaderProcessor(file_format).loader, loader_cls)


def test_loader_processor_process(eu_life_expectancy_raw, tmp_path):
    """The processor loads data from a custom path."""
    source_path = tmp_path / "raw.tsv"
    eu_life_expectancy_raw.to_csv(source_path, sep="\t", index=False)

    loaded = LoaderProcessor(FileFormat.TSV, str(source_path)).process()

    pd.testing.assert_frame_equal(loaded, eu_life_expectancy_raw)


def test_loader_processor_unsupported_format():
    """Unknown formats raise ValueError."""
    with pytest.raises(ValueError):
        LoaderProcessor("csv")
