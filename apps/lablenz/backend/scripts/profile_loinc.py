"""
LOINC DATA PROFILER
    This script profiles the LOINC data from a CSV file.
    python -m scripts.profile_loinc path/to/LoincTable/Loinc.csv

"""
import csv
import argparse
import itertools


def main() -> None:
    # Initialize Parser
    parser = argparse.ArgumentParser(
        description="Command-Line tool to profile LOINC"
    )
    parser.add_argument(
        "csv_file",
        help="Path to LoincTable/Loinc.csv"
    )

    args = parser.parse_args()

    with open(args.csv_file, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        first_five_rows = itertools.islice(reader, 5)
        for row_index, row_dict in enumerate(first_five_rows, start=1):
            print(f"Row {row_index} : {row_dict}")


if __name__ == "__main__":
    main()