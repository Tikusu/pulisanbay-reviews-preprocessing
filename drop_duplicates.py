# Script to check and drop duplicates

import csv
import sys
from collections import defaultdict

FILE = "sentences_en.csv"
OUT_FILE = "sentences_en_clean.csv"


def find_duplicates(path=FILE):
  dupes = defaultdict(list)
  with open(path, encoding="utf-8") as f:
    for row in csv.DictReader(f):
      dupes[row["sentence"]].append((row["review_id"], row["sentence_id"], row["place"]))
  return {s: locs for s, locs in dupes.items() if len(locs) > 1}


def remove_duplicates(input_path=FILE, output_path=OUT_FILE):
  seen = set()
  unique_rows = []
  removed = 0

  with open(input_path, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for row in reader:
      s = row["sentence"].strip()
      if s in seen:
        removed += 1
        continue
      seen.add(s)
      unique_rows.append(row)

  with open(output_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(unique_rows)

  return len(unique_rows), removed


if __name__ == "__main__":
  dupes = find_duplicates()
  if not dupes:
    print("No duplicate sentences found.")
  else:
    print(f"Found {len(dupes)} duplicate sentence group(s):\n")
    for sentence, occurrences in sorted(dupes.items(), key=lambda x: len(x[1]), reverse=True):
      print(f"[{len(occurrences)}x] {sentence}")
      for r_id, s_id, place in occurrences:
        print(f"  - review_id: {r_id}, sentence_id: {s_id} ({place})")
      print()

  out_path = sys.argv[1] if len(sys.argv) > 1 else OUT_FILE
  kept, dropped = remove_duplicates(FILE, out_path)
  print(f"Deduplication: kept {kept}, dropped {dropped} duplicate(s) -> {out_path}")
