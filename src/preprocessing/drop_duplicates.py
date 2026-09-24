import csv
import re
import sys
from collections import defaultdict

TARGETS = [
    ("data/raw/sentences_en.csv", "data/processed/sentences_en_clean.csv"),
    ("data/raw/reviews_en.csv", "data/processed/reviews_en_clean.csv"),
]


def normalize(text):
    return re.sub(r"[\s|]+", " ", text).strip()


def find_duplicates(path):
    dupes = defaultdict(list)
    display = {}
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        col = "sentence" if "sentence" in reader.fieldnames else "text"
        for row in reader:
            raw = row[col].strip()
            key = normalize(raw)
            display.setdefault(key, raw.replace("\n", " ")[:90])
            loc = f"review_id: {row['review_id']}"
            if "sentence_id" in row:
                loc += f", sentence_id: {row['sentence_id']}"
            elif "review_origin" in row:
                loc += f", origin: {row['review_origin']}"
            loc += f" ({row.get('place', '')})"
            dupes[key].append(loc)
    return {display[k]: locs for k, locs in dupes.items() if len(locs) > 1}


def remove_duplicates(input_path, output_path):
    seen = set()
    unique_rows = []
    removed = 0

    with open(input_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        col = "sentence" if "sentence" in reader.fieldnames else "text"
        fieldnames = reader.fieldnames
        for row in reader:
            key = normalize(row[col])
            if key in seen:
                removed += 1
                continue
            seen.add(key)
            unique_rows.append(row)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(unique_rows)

    return len(unique_rows), removed


def process(input_path, output_path):
    print(f"=== {input_path} ===")
    dupes = find_duplicates(input_path)
    if not dupes:
        print("No duplicates found.")
    else:
        print(f"Found {len(dupes)} duplicate group(s):\n")
        for sample, locs in sorted(dupes.items(), key=lambda x: len(x[1]), reverse=True):
            print(f"[{len(locs)}x] {sample}...")
            for loc in locs:
                print(f"  - {loc}")
            print()

    kept, dropped = remove_duplicates(input_path, output_path)
    print(f"Deduplication: kept {kept}, dropped {dropped} -> {output_path}\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        in_file = sys.argv[1]
        out_file = sys.argv[2] if len(sys.argv) > 2 else in_file.replace(".csv", "_clean.csv")
        process(in_file, out_file)
    else:
        for in_file, out_file in TARGETS:
            process(in_file, out_file)
