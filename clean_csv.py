import argparse
import csv
from pathlib import Path


def clean_csv_file(input_path: Path, output_path: Path) -> tuple[int, int]:
    seen = set()
    kept_rows = []
    total_rows = 0

    with input_path.open("r", newline="", encoding="utf-8", errors="replace") as infile:
        reader = csv.reader(infile)
        for row in reader:
            total_rows += 1
            cleaned = [cell.strip() for cell in row]
            # Skip completely empty rows
            if not any(cleaned):
                continue
            key = tuple(cleaned)
            if key in seen:
                continue
            seen.add(key)
            kept_rows.append(cleaned)

    with output_path.open("w", newline="", encoding="utf-8") as outfile:
        writer = csv.writer(outfile)
        writer.writerows(kept_rows)

    return total_rows, len(kept_rows)


def main():
    parser = argparse.ArgumentParser(description="Clean messy CSV files (trim spaces, drop empty & duplicate rows)")
    parser.add_argument("input_csv", type=str, help="Path to input CSV file")
    parser.add_argument("-o", "--output", type=str, default="cleaned_output.csv", help="Path to output CSV file")
    args = parser.parse_args()

    inp = Path(args.input_csv)
    out = Path(args.output)

    if not inp.exists():
        print(f"Input file not found: {inp}")
        return

    before_count, after_count = clean_csv_file(inp, out)
    print(f"Processed {before_count} rows -> saved {after_count} clean rows to {out}")


if __name__ == "__main__":
    main()
