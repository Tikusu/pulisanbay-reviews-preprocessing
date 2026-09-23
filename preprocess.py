import csv, re

GMAP_SRC = "apify_dataset_bDUJcCd3WFZkyVDpn.csv"
BOOKING_SRC = "apify_dataset_EPe3BrN01cPXzWGv1.csv"
AUDIT = "pulisan_beach_audit_main_table.csv"
OUT = "sentences_en.csv"

# reviews with an audit row are kept only when keputusan_final == 'Include'
audit = {r["reviewId"]: r["keputusan_final"].strip()
         for r in csv.DictReader(open(AUDIT, encoding="utf-8")) if r["reviewId"].strip()}


def place_name(search_string):
    seg = re.search(r"/place/([^/@]+)", search_string)
    return seg.group(1).replace("+", " ") if seg else search_string[:40]


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\|\||\n+", text) if s.strip()]


out = []
review_id = 0

# 1. Google Maps reviews
gmap_rows = list(csv.DictReader(open(GMAP_SRC, encoding="utf-8")))
gmap_en = [r for r in gmap_rows if r.get("originalLanguage") == "en" and r.get("text", "").strip()]

for r in gmap_en:
    if r["reviewId"] in audit and audit[r["reviewId"]] != "Include":
        continue
    for j, s in enumerate(split_sentences(r["text"])):
        out.append({
            "place": place_name(r["searchString"]),
            "stars": r.get("stars", "").strip(),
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
    for j, s in enumerate(split_sentences(full_text)):
        out.append({
            "place": r.get("hotelName", "").strip() or "The Pulisan",
            "stars": r.get("score", "").strip(),
            "review_id": review_id,
            "sentence_id": j,
            "sentence": s,
        })
    review_id += 1

# Write to csv
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["place", "stars", "review_id", "sentence_id", "sentence"])
    w.writeheader()
    w.writerows(out)

# self-check
assert len(out) > 0 and all(o["sentence"].strip() for o in out)
assert len({o["stars"] for o in out} - {"1", "2", "3", "4", "5", "8", "9", "10", ""}) == 0
assert any(o["place"] == "The Pulisan" and o["stars"] in {"8", "9", "10"} for o in out)
print(f"{review_id} reviews -> {len(out)} sentences -> {OUT}")
print("by place:", {p: sum(1 for o in out if o["place"] == p) for p in {o["place"] for o in out}})
