"""Command-line entry point for cleaning life expectancy data."""

from argparse import ArgumentParser

from .cleaning import CleanerProcessor
from .loading import LoaderProcessor
from .saving import save_data
from .region import Region


DEFAULT_REGION = Region.PT


def main():
    """Load, clean, and save life expectancy data for the selected region."""
    parser = ArgumentParser(description="Clean the life expectancy dataset")
    parser.add_argument(
        "--region",
        default=DEFAULT_REGION.value,
        help="Region to filter for",
        type=str,
    )
    parser.add_argument(
        "--format",
        default="tsv",
        help="File format of the life expectancy data",
        type=str,
    )
    args = parser.parse_args()

    try:
        region = Region(args.region.upper())
    except ValueError:
        choices = ", ".join(region.value for region in Region)
        parser.error(f"invalid region {args.region!r}; choose from: {choices}")

    data = LoaderProcessor(args.format).process()
    cleaned_data = CleanerProcessor(args.format).process(data, region=region)
    save_data(
        cleaned_data,
        f"life_expectancy/data/{region.value.lower()}_life_expectancy.csv",
    )
    return cleaned_data


if __name__ == "__main__":  # pragma: no cover
    main()
