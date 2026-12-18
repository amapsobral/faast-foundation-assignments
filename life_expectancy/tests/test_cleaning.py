"""Tests for the cleaning module"""
import pandas as pd
import pytest

from life_expectancy import cleaning, main
from life_expectancy import loading
from life_expectancy.loading import DEFAULT_DATA_FILE_PATH_TSV, TSVDataLoader
from life_expectancy.region import Region


def test_clean_data(eu_life_expectancy_raw, pt_life_expectancy_expected):
    """Run `TSVDataCleaner.clean` and compare the output to the expected output"""
    clean_df = cleaning.TSVDataCleaner().clean(eu_life_expectancy_raw)

    pd.testing.assert_frame_equal(
        clean_df, pt_life_expectancy_expected
    )

def test_clean_data_fr(eu_life_expectancy_expected):
    """Compare cleaned French data with the expected EU output."""
    raw_data = TSVDataLoader(DEFAULT_DATA_FILE_PATH_TSV).load_data()
    clean_df = cleaning.TSVDataCleaner().clean(raw_data, region=Region.FR)
    expected_fr = eu_life_expectancy_expected[
        eu_life_expectancy_expected["region"] == "FR"
    ].reset_index(drop=True)

    pd.testing.assert_frame_equal(clean_df, expected_fr)

def test_main(monkeypatch):
    """Test the main function of the cleaning module"""
    source = pd.DataFrame({
        "unit,sex,age,region": ["Y,T,TOTAL,FR"],
        "2020": ["82.5"],
    })
    saved = {}

    def fake_save_data(df, path):
        saved["df"] = df
        saved["path"] = path

    monkeypatch.setattr("sys.argv", ["cleaning", "--region", "FR"])
    monkeypatch.setattr(main.LoaderProcessor, "process", lambda self: source)
    monkeypatch.setattr(main, "save_data", fake_save_data)

    cleaned_df = main.main()

    assert saved["path"] == "life_expectancy/data/fr_life_expectancy.csv"
    assert saved["df"]["region"].tolist() == ["FR"]
    pd.testing.assert_frame_equal(cleaned_df, saved["df"])


def test_main_json_pipeline(
    monkeypatch,
    tmp_path,
    eu_life_expectancy_raw_json,
    pt_life_expectancy_json_expected,
):
    """Load JSON, clean it, and verify the CSV written by the complete pipeline."""
    source_path = tmp_path / "input.json"
    eu_life_expectancy_raw_json.to_json(source_path)
    output_dir = tmp_path / "life_expectancy" / "data"
    output_dir.mkdir(parents=True)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(loading, "DEFAULT_DATA_FILE_PATH_JSON", str(source_path))
    monkeypatch.setattr("sys.argv", ["cleaning", "--format", "json"])

    cleaned_df = main.main()
    saved_df = pd.read_csv(output_dir / "pt_life_expectancy.csv")

    pd.testing.assert_frame_equal(cleaned_df, pt_life_expectancy_json_expected)
    pd.testing.assert_frame_equal(saved_df, pt_life_expectancy_json_expected)


def test_main_rejects_invalid_region(monkeypatch, capsys):
    """Reject an unknown region with an argparse error."""
    monkeypatch.setattr("sys.argv", ["cleaning", "--region", "ZZ"])

    with pytest.raises(SystemExit) as exc_info:
        main.main()

    assert exc_info.value.code == 2
    assert "invalid region 'ZZ'" in capsys.readouterr().err


def test_clean_json_data(eu_life_expectancy_raw_json, pt_life_expectancy_json_expected):
    """JSON data is renamed to the TSV schema, filtered by region and sorted."""
    clean_df = cleaning.JSONDataCleaner().clean(eu_life_expectancy_raw_json)

    pd.testing.assert_frame_equal(clean_df, pt_life_expectancy_json_expected)


def test_cleaner_processor_picks_cleaner():
    """The processor selects the cleaner matching the format."""
    assert isinstance(cleaning.CleanerProcessor("tsv").cleaner, cleaning.TSVDataCleaner)
    assert isinstance(cleaning.CleanerProcessor("json").cleaner, cleaning.JSONDataCleaner)


def test_cleaner_processor_unsupported_format():
    """Unknown formats raise ValueError."""
    with pytest.raises(ValueError):
        cleaning.CleanerProcessor("csv")
