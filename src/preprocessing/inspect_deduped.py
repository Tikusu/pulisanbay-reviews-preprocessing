import csv
from collections import Counter

FILES = {
    "Reviews": "data/manual-preprocess/reviews_en_deduped.csv",
    "Sentences": "data/manual-preprocess/sentences_en_deduped.csv",
}

for label, path in FILES.items():
    print(f"=== {label} ({path}) ===")
    with open(path, encoding="utf-8") as f:
        counts = Counter((r["place"], r["review_origin"]) for r in csv.DictReader(f))

    places = sorted(set(p for p, _ in counts))
    origins = sorted(set(o for _, o in counts))

    for place in places:
        sub = {o: counts[(place, o)] for o in origins if counts[(place, o)]}
        breakdown = ", ".join(f"{o}: {cnt}" for o, cnt in sub.items())
        print(f"- {place}: {breakdown} (total: {sum(sub.values())})")

    print(f"Total: {sum(counts.values())}\n")
