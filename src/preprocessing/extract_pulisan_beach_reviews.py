import csv

SRC = "data/raw/apify_dataset_bDUJcCd3WFZkyVDpn.csv"
OUT = "data/pulisan-beach/pulisan_beach_reviews.csv"
COLS = ["reviewId", "reviewOrigin", "reviewImageUrls", "text", "stars"]

rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
out = [r for r in rows
       if r.get("title") == "Pulisan Beach"
       and r.get("originalLanguage") == "en"
       and r.get("text", "").strip()]

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in out:
        w.writerow({c: r.get(c, "") for c in COLS})

# self-check
assert out and all(r.get("text", "").strip() for r in out)
assert all(r.get("originalLanguage") == "en" for r in out)
assert all(r.get("title") == "Pulisan Beach" for r in out)
print(f"{len(out)} rows -> {OUT}")
