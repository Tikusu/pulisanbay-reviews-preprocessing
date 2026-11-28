import csv, re
from collections import Counter

rows = list(csv.DictReader(open("data/raw/apify_dataset_bDUJcCd3WFZkyVDpn.csv", encoding="utf-8")))
en = [r for r in rows if r["originalLanguage"] == "en" and r["text"].strip()]

# ABSA needs sentence units, not reviews
sents = [s for r in en for s in re.split(r"(?<=[.!?])\s+", r["text"]) if s.strip()]

print("reviews:", len(en), "| sentences:", len(sents))
print("dups:", sum(c - 1 for c in Counter(r["text"] for r in en).values() if c > 1))
print("stars:", dict(Counter(r["stars"] for r in en)))

# aspect seed coverage — does vocab even mention aspects you care about?
# temporary aspects, not final
SEEDS = ["beach", "view", "food", "staff", "service", "price", "room", "clean", "water", "location"]
cov = Counter(a for a in SEEDS for s in sents if a in s.lower())
print("aspect coverage (sentences):", cov.most_common())
