import argparse
import csv
from pathlib import Path


def clean_csv(input_path: Path, output_path: Path) -> dict:
    with input_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = list(csv.reader(f))

    if not reader:
        output_path.write_text("", encoding="utf-8")
        return {"input_rows": 0, "kept_rows": 0, "removed_duplicates_or_blank": 0}

    header = [cell.strip() for cell in reader[0]]
    seen = set()
    cleaned_rows = [header]
    removed = 0

    for row in reader[1:]:
        trimmed = [cell.strip() for cell in row]
        if not any(trimmed):
            removed += 1
            continue
        key = tuple(trimmed)
        if key in seen:
            removed += 1
            continue
        seen.add(key)
        cleaned_rows.append(trimmed)

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(cleaned_rows)

    return {
        "input_rows": max(len(reader) - 1, 0),
        "kept_rows": max(len(cleaned_rows) - 1, 0),
        "removed_duplicates_or_blank": removed,
    }


def main():
    parser = argparse.ArgumentParser(description="Clean and deduplicate a CSV file.")
    parser.add_argument("input_csv", help="Path to input CSV file")
    parser.add_argument("-o", "--output", default="cleaned_output.csv", help="Path to output CSV file")
    args = parser.parse_args()

    stats = clean_csv(Path(args.input_csv), Path(args.output))
    print(f"Done -> Kept: {stats['kept_rows']} data rows | Removed blank/duplicate: {stats['removed_duplicates_or_blank']}")


if __name__ == "__main__":
    main()
