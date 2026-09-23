import csv
from collections import defaultdict

FILE = "sentences_en.csv"


def find_duplicates(path=FILE):
    dupes = defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dupes[row["sentence"]].append((row["review_id"], row["sentence_id"], row["place"]))
    return {s: locs for s, locs in dupes.items() if len(locs) > 1}


if __name__ == "__main__":
    dupes = find_duplicates()
    if not dupes:
        print("No duplicate sentences found.")
    else:
        print(f"Found {len(dupes)} duplicate sentence(s):\n")
        for sentence, occurrences in sorted(dupes.items(), key=lambda x: len(x[1]), reverse=True):
            print(f"[{len(occurrences)}x] {sentence}")
            for r_id, s_id, place in occurrences:
                print(f"  - review_id: {r_id}, sentence_id: {s_id} ({place})")
            print()
