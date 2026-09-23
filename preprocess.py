import csv, re

GMAP_SRC = "apify_dataset_bDUJcCd3WFZkyVDpn.csv"
BOOKING_SRC = "apify_dataset_EPe3BrN01cPXzWGv1.csv"
AUDIT = "pulisan_beach_audit_main_table.csv"
OUT = "sentences_en.csv"
REVIEWS_OUT = "reviews_en.csv"

# reviews with an audit row are kept only when keputusan_final == 'Include'
audit = {r["reviewId"]: r["keputusan_final"].strip()
         for r in csv.DictReader(open(AUDIT, encoding="utf-8")) if r["reviewId"].strip()}


def place_name(search_string):
    seg = re.search(r"/place/([^/@]+)", search_string)
    return seg.group(1).replace("+", " ") if seg else search_string[:40]


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\|\||\n+", text) if s.strip()]


reviews = []
sentences = []
review_id = 0

# 1. Google Maps reviews
gmap_rows = list(csv.DictReader(open(GMAP_SRC, encoding="utf-8")))
gmap_en = [r for r in gmap_rows if r.get("originalLanguage") == "en" and r.get("text", "").strip()]

for r in gmap_en:
    if r["reviewId"] in audit and audit[r["reviewId"]] != "Include":
        continue
    place = place_name(r["searchString"])
    stars = r.get("stars", "").strip()
    text = r["text"].strip()
    reviews.append({
        "review_id": review_id,
        "place": place,
        "stars": stars,
        "text": text,
    })
    for j, s in enumerate(split_sentences(text)):
        sentences.append({
            "place": place,
            "stars": stars,
            "review_id": review_id,
            "sentence_id": j,
            "sentence": s,
        })
    review_id += 1

# 2. Booking.com reviews
booking_rows = list(csv.DictReader(open(BOOKING_SRC, encoding="utf-8")))
booking_en = [r for r in booking_rows if (r.get("language") == "en" or not r.get("language"))]

for r in booking_en:
    text_parts = [r[k].strip() for k in ("title", "positiveText", "negativeText") if r.get(k) and r[k].strip()]
    if not text_parts:
        continue
    full_text = "\n".join(text_parts)
    place = r.get("hotelName", "").strip() or "The Pulisan"
    stars = r.get("score", "").strip()
    reviews.append({
        "review_id": review_id,
        "place": place,
        "stars": stars,
        "text": full_text,
    })
    for j, s in enumerate(split_sentences(full_text)):
        sentences.append({
            "place": place,
            "stars": stars,
            "review_id": review_id,
            "sentence_id": j,
            "sentence": s,
        })
    review_id += 1

# Write to csv
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["place", "stars", "review_id", "sentence_id", "sentence"])
    w.writeheader()
    w.writerows(sentences)

with open(REVIEWS_OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["review_id", "place", "stars", "text"])
    w.writeheader()
    w.writerows(reviews)

# self-check
assert len(sentences) > 0 and all(o["sentence"].strip() for o in sentences)
assert len(reviews) == review_id and all(r["text"].strip() for r in reviews)
assert len({o["stars"] for o in sentences} - {"1", "2", "3", "4", "5", "8", "9", "10", ""}) == 0
assert any(o["place"] == "The Pulisan" and o["stars"] in {"8", "9", "10"} for o in sentences)
print(f"{len(reviews)} reviews -> {REVIEWS_OUT}")
print(f"{len(sentences)} sentences -> {OUT}")
print("by place:", {p: sum(1 for o in sentences if o["place"] == p) for p in {o["place"] for o in sentences}})
